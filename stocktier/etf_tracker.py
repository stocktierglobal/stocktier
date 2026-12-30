#!/usr/bin/env python3
"""StockTier ETF 검증 기록 트래커 — 지지 참고대 진입 정량 검증 기록 (본 사이트 signal_tracker/tracker.py 와 동일 로직).

  python3 etf_tracker.py --update            # 정산 · 신규 진입 포착 → state + site/etf/data/track_record.json
  python3 etf_tracker.py --update --dry-run  # 저장 없이 결과만 출력
  python3 etf_tracker.py --update --reset    # 누적 상태를 비우고 최신 데이터 기준으로 새로 시작

규칙 (본 사이트 /track-record/ 와 동일):
  · 유니버스: 9개국 535 ETF — US 120 · KR 60 · AU 50 · CA 50 · HK 30 · EU 60 · IN 45 · JP 60 · TW 60 (etf_universe.py)
  · 진입     : 최신 종가가 지지 참고대 구간(support_min <= close <= support_max) 안에 들어온 ETF 를 OPEN 으로 신규 등록
               (상장 120거래일 이상 · 등급 S/A/B/C 유효 · 진입가 = 그날 종가)
  · 목표/이탈: 목표 상단 target_price = 종가 × 1.10 (+10%) · 하방 이탈 exit_price = 종가 × 0.90 (−10%)
  · 정산     : 종가 >= target_price → WIN · 종가 <= exit_price → LOSS
               관찰 시작 후 일반 ETF 120일 · 레버리지·인버스 60일 경과 → EXPIRED (종가 정산)
  · 같은날   : 데이터 기준일(base_date) == 진입일이면 당일 정산 스킵 · 청산된 당일 재진입 금지
  · 중복     : 같은 market:ticker 가 OPEN 이면 중복 진입 금지

과거 전수 시드(스냅샷 125거래일) 방식은 폐기했다. 상태는 data/processed/etf_tracker_signals.json 에 누적하고
공개 데이터는 site/etf/data/track_record.json (본 사이트 track_record.json 과 같은 구조) 로 쓴다.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import etf_universe as U  # noqa: E402

try:  # KR 영문명(정적 페이지와 동일 표) — 없으면 한글명을 그대로 쓴다
    from etf_build import KR_EN_NAMES as _KR_EN  # noqa: E402
except Exception:  # noqa: BLE001
    _KR_EN = {}

KST = dt.timezone(dt.timedelta(hours=9))
DATA_DIR = os.path.join(ROOT, "site", "etf", "data")
STATE = os.path.join(ROOT, "data", "processed", "etf_tracker_signals.json")
OUT = os.path.join(DATA_DIR, "track_record.json")
TR_NEW = os.path.join(DATA_DIR, "tr_new.json")

MARKETS = [("us", "미국"), ("au", "호주"), ("ca", "캐나다"), ("hk", "홍콩"), ("eu", "유럽"), ("in", "인도"), ("jp", "일본"), ("kr", "한국"), ("tw", "대만")]
GRADES = ["S", "A", "B", "C"]
STATUSES = ["OPEN", "WIN", "LOSS", "EXPIRED"]
EXPIRE_DEFAULT = U.HORIZON_DEFAULT      # 120일 (일반 ETF)
EXPIRE_LEVERAGE = U.HORIZON_LEVERAGE    # 60일 (레버리지·인버스)
MIN_HISTORY_DAYS = 120

FX_TO_USD = {"USD": 1.0, "KRW": 1.0 / 1400.0, "AUD": 0.6522, "CAD": 0.6960, "HKD": 0.12759, "INR": 0.010695,
             "JPY": 0.0061487, "TWD": 0.030292, "EUR": 1.0676, "GBP": 1.27, "CHF": 1.13}
SYMBOL = {"USD": "$", "KRW": "₩", "AUD": "A$", "CAD": "C$", "HKD": "HK$", "INR": "₹", "JPY": "¥", "TWD": "NT$", "EUR": "€", "GBP": "£", "CHF": "CHF "}

RULES = {
    "entry": "v8 TrendFlow 등급 ETF(상장 120거래일 이상) · support_min <= close <= support_max (종가 기준, 관찰 시작가 = 해당 종가)",
    "win": "close >= upper reference (관찰 시작 종가 × 1.10, +10%)",
    "loss": "close <= downside reference (관찰 시작 종가 × 0.90, −10%)",
    "expired": f"관찰 시작일로부터 일반 ETF {EXPIRE_DEFAULT}일 · 레버리지·인버스 {EXPIRE_LEVERAGE}일 경과 (WIN/LOSS 미해당 시, 종가 정산)",
    "same_day": "데이터 기준일(base_date) == 관찰 시작일이면 당일 정산 스킵",
    "dedupe": "같은 market:ticker 가 OPEN 이면 중복 관찰 금지 · 정산된 당일 재관찰 금지",
    "return_pct": "(정산가 또는 현재가 - 기준가) / 기준가 * 100",
    "win_rate": "WIN / (WIN + LOSS) * 100 (EXPIRED 제외)",
}


# --------------------------------------------------------------------------
# utilities
# --------------------------------------------------------------------------
def now_kst() -> dt.datetime:
    return dt.datetime.now(KST)


def iso_now() -> str:
    return now_kst().isoformat(timespec="seconds")


def parse_date(value):
    if not value:
        return None
    try:
        return dt.date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def pct(price, entry) -> float:
    return round((float(price) / float(entry) - 1.0) * 100.0, 2)


def _num_or_none(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    if f != f or f <= 0:  # NaN guard, non-positive → 없음
        return None
    return f


def to_usd_market_cap(aum, currency):
    cap = _num_or_none(aum)
    rate = FX_TO_USD.get(str(currency or "").upper())
    if cap is None or not rate:
        return None
    return int(round(cap * rate))


def atomic_write_text(path: str, text: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(text)
    os.replace(tmp, path)


def load_signals(path: str = STATE) -> dict:
    if not os.path.exists(path):
        return {
            "version": 1,
            "created_at": None,
            "updated_at": None,
            "rules": RULES,
            "expire_days": {"default": EXPIRE_DEFAULT, "leverage": EXPIRE_LEVERAGE},
            "market_dates": {},
            "signals": [],
        }
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    data.setdefault("signals", [])
    data.setdefault("market_dates", {})
    data["rules"] = RULES
    data["expire_days"] = {"default": EXPIRE_DEFAULT, "leverage": EXPIRE_LEVERAGE}
    return data


def load_markets(data_dir: str = DATA_DIR):
    """returns {mk: {"meta": dict, "base_date": str|None, "stocks": {ticker: stock}}}"""
    market_data = {}
    for mk, _name in MARKETS:
        p = os.path.join(data_dir, f"{mk}_latest.json")
        if not os.path.exists(p):
            market_data[mk] = None
            continue
        try:
            with open(p, encoding="utf-8") as fh:
                raw = json.load(fh)
        except Exception as exc:  # noqa: BLE001
            print(f"[warn] {os.path.basename(p)} 읽기 실패: {exc}", file=sys.stderr)
            market_data[mk] = None
            continue
        meta = raw.get("meta") or {}
        stocks = {}
        for st in raw.get("stocks") or []:
            ticker = st.get("ticker")
            if ticker:
                stocks[str(ticker)] = st
        base_date = meta.get("base_date")
        if not base_date and stocks:
            dates = [d for d in (parse_date(s.get("base_date")) for s in stocks.values()) if d]
            if dates:
                base_date = max(dates).isoformat()
        market_data[mk] = {"meta": meta, "base_date": base_date, "stocks": stocks}
    return market_data


def localized_names(sig: dict, stock: dict | None) -> dict:
    st = stock or {}
    ticker = sig.get("ticker")
    mk = sig.get("market")
    ko = st.get("name") or sig.get("name") or ticker
    if mk == "kr":
        en = st.get("name_en") or _KR_EN.get(ticker) or sig.get("name_en") or ko
    else:
        en = st.get("name_en") or st.get("name") or sig.get("name_en") or sig.get("name") or ticker
    return {"ko": ko, "en": en, "ja": en, "zh": en, "id": en}


def _valid_levels(close, smin, smax) -> bool:
    try:
        close = float(close)
        smin = float(smin)
        smax = float(smax)
    except (TypeError, ValueError):
        return False
    if not all(v == v for v in (close, smin, smax)):  # NaN guard
        return False
    if smin <= 0 or smax <= 0 or close <= 0:
        return False
    if smin > smax:
        return False
    return smin <= close <= smax


def _decimals(st: dict) -> int:
    d = st.get("decimals")
    if d is None:
        d = 2 if (st.get("currency") or "USD") == "USD" else 0
    return int(d)


def enrich_signals(signals, market_data):
    """모든 신호에 최신 데이터의 순자산(AUM · 현지 통화 · USD 환산 근사)과 시장 내 순위를 채운다."""
    for sig in signals:
        md = market_data.get(sig.get("market"))
        stock = (md.get("stocks") or {}).get(sig.get("ticker")) if md else None
        if stock is None:
            sig.setdefault("market_cap", None)
            sig.setdefault("market_cap_usd", None)
            sig.setdefault("rank", None)
            continue
        sig["market_cap"] = _num_or_none(stock.get("aum"))
        sig["market_cap_usd"] = to_usd_market_cap(stock.get("aum"), stock.get("aum_currency") or stock.get("currency") or sig.get("currency"))
        sig["rank"] = stock.get("rank")
        sig["group"] = stock.get("group") or sig.get("group")
        sig["cat"] = stock.get("cat") or sig.get("cat")
    return signals


# --------------------------------------------------------------------------
# core step: settlement + new support-zone entries
# --------------------------------------------------------------------------
def apply_step(signals: list, market_data: dict, now_iso: str):
    events = {"wins": [], "losses": [], "expired": [], "new": [], "missing": []}
    market_dates = {}

    open_idx = {}
    for sig in signals:
        if sig.get("status") == "OPEN":
            open_idx[(sig["market"], sig["ticker"])] = sig

    def close_position(sig, status, price, bdate_s, days, reason):
        sig["status"] = status
        sig["exit_date"] = bdate_s
        sig["exit_close"] = price
        sig["exit_reason"] = reason
        sig["days_held"] = days
        sig["return_pct"] = pct(price, sig["entry_price"])
        sig["last_price"] = price
        sig["last_date"] = bdate_s
        open_idx.pop((sig["market"], sig["ticker"]), None)

    # ---- 1. settle existing OPEN signals ----
    for sig in signals:
        if sig.get("status") != "OPEN":
            continue
        md = market_data.get(sig["market"])
        if not md:
            continue
        if md.get("base_date"):
            market_dates.setdefault(sig["market"], md["base_date"])
        entry_d = parse_date(sig.get("entry_date"))
        stock = md["stocks"].get(sig["ticker"])
        horizon = int(sig.get("horizon_days") or EXPIRE_DEFAULT)

        if stock is None:
            market_d = parse_date(md.get("base_date"))
            if entry_d and market_d and (market_d - entry_d).days >= horizon:
                price = sig.get("last_price", sig.get("entry_price"))
                close_position(sig, "EXPIRED", price, md.get("base_date"), (market_d - entry_d).days,
                               f"종목이 최신 데이터에 없고 {horizon}일 경과")
                events["expired"].append(sig)
            else:
                sig["missing_in_latest"] = True
                events["missing"].append(sig)
            continue

        sig["missing_in_latest"] = False
        bdate_s = stock.get("base_date") or md.get("base_date")
        bdate_d = parse_date(bdate_s)
        if not bdate_d or not entry_d:
            continue
        if bdate_d <= entry_d:
            continue  # 당일(또는 더 오래된 데이터) 정산 스킵

        close = stock.get("close")
        if close is None:
            continue
        try:
            close = float(close)
        except (TypeError, ValueError):
            continue

        days = (bdate_d - entry_d).days
        sig["last_price"] = close
        sig["last_date"] = bdate_s
        sig["days_held"] = days
        sig["best_price"] = max(float(sig.get("best_price") or sig["entry_price"]), close)
        sig["worst_price"] = min(float(sig.get("worst_price") or sig["entry_price"]), close)

        target = sig.get("target_price")
        exitp = sig.get("exit_price")
        if target is not None and close >= float(target):
            close_position(sig, "WIN", close, bdate_s, days, "종가 ≥ 기준 상단")
            events["wins"].append(sig)
        elif exitp is not None and close <= float(exitp):
            close_position(sig, "LOSS", close, bdate_s, days, "종가 ≤ 하방 이탈")
            events["losses"].append(sig)
        elif days >= horizon:
            close_position(sig, "EXPIRED", close, bdate_s, days, f"{horizon}일 경과")
            events["expired"].append(sig)
        else:
            sig["return_pct"] = pct(close, sig["entry_price"])

    # same-day re-entry guard: (market, ticker) -> exit_date
    closed_on = {}
    existing_ids = {s.get("id") for s in signals}
    for sig in signals:
        if sig.get("status") != "OPEN" and sig.get("exit_date"):
            closed_on[(sig["market"], sig["ticker"])] = sig["exit_date"]

    # ---- 2. capture new support-zone entries ----
    for mk, mname in MARKETS:
        md = market_data.get(mk)
        if not md:
            continue
        if md.get("base_date"):
            market_dates[mk] = md["base_date"]
        for ticker, st in md["stocks"].items():
            lv = st.get("levels") or {}
            close = st.get("close")
            smin = lv.get("support_min")
            smax = lv.get("support_max")
            if not _valid_levels(close, smin, smax):
                continue
            grade = st.get("grade")
            if grade not in GRADES:
                continue
            if int(st.get("history_days") or 0) < MIN_HISTORY_DAYS:
                continue
            key = (mk, ticker)
            if key in open_idx:
                continue  # already OPEN
            bdate_s = st.get("base_date") or md.get("base_date")
            if closed_on.get(key) == bdate_s:
                continue  # closed today → no same-day re-entry
            sig_id = f"{mk}:{ticker}:{bdate_s}"
            if sig_id in existing_ids:
                continue
            existing_ids.add(sig_id)

            decimals = _decimals(st)
            currency = st.get("currency") or ("USD" if mk == "us" else "KRW")
            entry_price = float(close)
            target_price = round(entry_price * 1.10, decimals) if decimals else int(round(entry_price * 1.10))
            exit_price = round(entry_price * 0.90, decimals) if decimals else int(round(entry_price * 0.90))
            if not (target_price > entry_price > exit_price > 0):
                continue
            group = st.get("group")
            horizon = EXPIRE_LEVERAGE if group in U.LEVERAGE_GROUPS else EXPIRE_DEFAULT
            support_avg = lv.get("support_avg")
            if support_avg is None:
                support_avg = (float(smin) + float(smax)) / 2.0
            name_ko = st.get("name") or ticker
            name_en = (_KR_EN.get(ticker) if mk == "kr" else st.get("name")) or name_ko

            sig = {
                "id": sig_id,
                "market": mk,
                "market_name": mname,
                "ticker": ticker,
                "name": name_ko,
                "name_en": name_en,
                "group": group,
                "cat": st.get("cat"),
                "exchange": mk.upper(),
                "grade": grade,
                "score": st.get("score"),
                "currency": currency,
                "symbol": SYMBOL.get(currency, ""),
                "decimals": int(decimals),
                "market_cap": _num_or_none(st.get("aum")),
                "market_cap_usd": to_usd_market_cap(st.get("aum"), st.get("aum_currency") or currency),
                "rank": st.get("rank"),
                "entry_date": bdate_s,
                "entry_price": entry_price,
                "support_min": float(smin),
                "support_max": float(smax),
                "support_avg": float(support_avg),
                "target_price": float(target_price),
                "exit_price": float(exit_price),
                "horizon_days": int(horizon),
                "status": "OPEN",
                "last_price": entry_price,
                "last_date": bdate_s,
                "return_pct": 0.0,
                "best_price": entry_price,
                "worst_price": entry_price,
                "days_held": 0,
                "exit_date": None,
                "exit_close": None,
                "exit_reason": None,
                "missing_in_latest": False,
                "created_at": now_iso,
            }
            signals.append(sig)
            open_idx[key] = sig
            events["new"].append(sig)

    return events, market_dates


# --------------------------------------------------------------------------
# statistics
# --------------------------------------------------------------------------
def _mean(values):
    return round(sum(values) / len(values), 2) if values else None


def compute_stats(items: list) -> dict:
    total = len(items)
    win = sum(1 for s in items if s.get("status") == "WIN")
    loss = sum(1 for s in items if s.get("status") == "LOSS")
    expired = sum(1 for s in items if s.get("status") == "EXPIRED")
    open_n = sum(1 for s in items if s.get("status") == "OPEN")
    closed = win + loss + expired
    wl = win + loss

    closed_rets = [float(s["return_pct"]) for s in items if s.get("status") != "OPEN" and s.get("return_pct") is not None]
    open_rets = [float(s["return_pct"]) for s in items if s.get("status") == "OPEN" and s.get("return_pct") is not None]
    win_rets = [float(s["return_pct"]) for s in items if s.get("status") == "WIN" and s.get("return_pct") is not None]
    loss_rets = [float(s["return_pct"]) for s in items if s.get("status") == "LOSS" and s.get("return_pct") is not None]

    return {
        "total": total,
        "open": open_n,
        "win": win,
        "loss": loss,
        "expired": expired,
        "closed": closed,
        "win_rate": round(win / wl * 100.0, 1) if wl else None,
        "avg_return_closed": _mean(closed_rets),
        "avg_return_open": _mean(open_rets),
        "avg_win": _mean(win_rets),
        "avg_loss": _mean(loss_rets),
    }


def compute_summary(signals: list) -> dict:
    by_grade = {g: compute_stats([s for s in signals if s.get("grade") == g]) for g in GRADES}
    by_market = {mk: compute_stats([s for s in signals if s.get("market") == mk]) for mk, _ in MARKETS}
    return {"overall": compute_stats(signals), "by_grade": by_grade, "by_market": by_market}


# --------------------------------------------------------------------------
# payload
# --------------------------------------------------------------------------
def _signal_sort_key(s: dict):
    """기본 정렬 키 — 순자산 USD 환산(근사) 내림차순. 없으면 뒤로 → 상태·등급·점수 순."""
    cap = s.get("market_cap_usd")
    try:
        cap_f = float(cap) if cap is not None else None
    except (TypeError, ValueError):
        cap_f = None
    if cap_f is not None and cap_f > 0:
        return (0, -cap_f, 0, 0, 0.0, s.get("market", ""), s.get("ticker", ""))
    order_status = {st: i for i, st in enumerate(STATUSES)}
    order_grade = {g: i for i, g in enumerate(GRADES)}
    return (1, 0.0, order_status.get(s.get("status"), 9), order_grade.get(s.get("grade"), 9),
            -float(s.get("score") or 0), s.get("market", ""), s.get("ticker", ""))


def sort_signals(signals: list) -> list:
    return sorted(signals, key=_signal_sort_key)


def tracking_start_date(signals: list, fallback: str) -> str:
    dates = []
    for sig in signals:
        ca = sig.get("created_at")
        if ca:
            d = parse_date(str(ca)[:10])
            if d:
                dates.append(d)
    return min(dates).isoformat() if dates else fallback


def track_record_signal(sig: dict, stock: dict | None) -> dict:
    return {
        "id": sig.get("id"),
        "market": sig.get("market"),
        "ticker": sig.get("ticker"),
        "grade": sig.get("grade"),
        "score": sig.get("score"),
        "status": sig.get("status"),
        "names": localized_names(sig, stock),
        "group": sig.get("group"),
        "cat": sig.get("cat"),
        "exchange": sig.get("exchange"),
        "currency": sig.get("currency"),
        "symbol": sig.get("symbol"),
        "decimals": sig.get("decimals"),
        "entry_date": sig.get("entry_date"),
        "entry_price": sig.get("entry_price"),
        "target_price": sig.get("target_price"),
        "exit_price": sig.get("exit_price"),
        "support_min": sig.get("support_min"),
        "support_max": sig.get("support_max"),
        "horizon_days": sig.get("horizon_days"),
        "last_price": sig.get("last_price"),
        "last_date": sig.get("last_date"),
        "exit_close": sig.get("exit_close"),
        "exit_date": sig.get("exit_date"),
        "days_held": sig.get("days_held"),
        "return_pct": sig.get("return_pct"),
        "exit_reason": sig.get("exit_reason"),
        "market_cap": sig.get("market_cap"),
        "market_cap_usd": sig.get("market_cap_usd"),
        "rank": sig.get("rank"),
        "missing_in_latest": bool(sig.get("missing_in_latest")),
    }


def build_track_record(signals: list, summary: dict, market_dates: dict, generated_at: str,
                       market_data: dict | None = None, universe: dict | None = None) -> dict:
    ordered = sort_signals(signals)
    md = market_data or {}
    items = []
    for sig in ordered:
        m = md.get(sig.get("market"))
        stock = (m.get("stocks") or {}).get(sig.get("ticker")) if m else None
        items.append(track_record_signal(sig, stock))
    return {
        "version": 1,
        "generated_at": generated_at,
        "generated_label": generated_at.replace("T", " ")[:16] + " KST",
        "start_date": tracking_start_date(signals, generated_at[:10]),
        "expire_days": EXPIRE_DEFAULT,
        "leverage_expire_days": EXPIRE_LEVERAGE,
        "horizons": {"default": EXPIRE_DEFAULT, "leverage": EXPIRE_LEVERAGE},
        "fx_to_usd": FX_TO_USD,
        "market_dates": {mk: (market_dates or {}).get(mk) for mk, _ in MARKETS},
        "universe": universe or {},
        "rules": RULES,
        "summary": summary,
        "signals": items,
    }


def write_track_record(payload: dict, out_path: str = OUT) -> bool:
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "\n"
    old = open(out_path, encoding="utf-8").read() if os.path.exists(out_path) else None
    changed = old != text
    if changed:
        atomic_write_text(out_path, text)
    return changed


def build_tr_new(track_payload: dict) -> dict:
    """오늘 검증 기록 '신규' 진입 인덱스 (홈 숏컷 배너 · 🎯 배지용) — 본 사이트 build_site.py 와 동일 규칙."""
    md = track_payload.get("market_dates") or {}
    new_keys = []
    for s in track_payload.get("signals") or []:
        mk = str(s.get("market", "")).lower()
        is_new = bool(md.get(mk) and s.get("entry_date") == md.get(mk)) or \
            (s.get("status") == "OPEN" and int(s.get("days_held") or 0) == 0)
        if is_new:
            new_keys.append(f"{mk.upper()}:{s.get('ticker')}")
    date = max([v for v in md.values() if v] or [""])
    return {"date": date, "n": len(new_keys), "keys": new_keys}


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------
def run(data_dir: str = DATA_DIR, state_path: str = STATE, out_path: str = OUT,
        tr_new_path: str = TR_NEW, dry_run: bool = False, reset: bool = False, quiet: bool = False):
    stamp = now_kst()
    now_iso = stamp.isoformat(timespec="seconds")

    data = load_signals(state_path)
    if reset:
        data = {
            "version": 1, "created_at": None, "updated_at": None, "rules": RULES,
            "expire_days": {"default": EXPIRE_DEFAULT, "leverage": EXPIRE_LEVERAGE},
            "market_dates": {}, "signals": [],
        }
    data = copy.deepcopy(data)
    market_data = load_markets(data_dir)
    missing_mk = [mk for mk, _ in MARKETS if market_data.get(mk) is None]

    signals = data["signals"]
    events, market_dates = apply_step(signals, market_data, now_iso)
    enrich_signals(signals, market_data)

    for mk, _ in MARKETS:
        if mk not in market_dates and data["market_dates"].get(mk):
            market_dates[mk] = data["market_dates"][mk]

    summary = compute_summary(signals)
    data["signals"] = signals
    data["market_dates"] = {mk: market_dates.get(mk) for mk, _ in MARKETS}
    data["updated_at"] = now_iso
    if not data.get("created_at"):
        data["created_at"] = now_iso
    data["last_run"] = {
        "at": now_iso,
        "new": len(events["new"]),
        "new_by_grade": {g: sum(1 for s in events["new"] if s["grade"] == g) for g in GRADES},
        "win": len(events["wins"]),
        "loss": len(events["losses"]),
        "expired": len(events["expired"]),
        "open": summary["overall"]["open"],
    }

    universe = {
        "total": sum(len(md["stocks"]) for md in market_data.values() if md),
        "by_market": {mk: (len(market_data[mk]["stocks"]) if market_data.get(mk) else 0) for mk, _ in MARKETS},
    }
    track_payload = build_track_record(signals, summary, data["market_dates"], now_iso,
                                       market_data=market_data, universe=universe)
    new_idx = build_tr_new(track_payload)

    changed = False
    if not dry_run:
        atomic_write_text(state_path, json.dumps(data, ensure_ascii=False, indent=1))
        changed = write_track_record(track_payload, out_path)
        atomic_write_text(tr_new_path, json.dumps(new_idx, ensure_ascii=False, separators=(",", ":")))

    if not quiet:
        o = summary["overall"]
        print(f"📊 ETF 지지 참고대 검증 기록 트래커 — {stamp.strftime('%Y-%m-%d %H:%M')} KST")
        print("데이터 기준일: " + " · ".join(f"{mk} {data['market_dates'].get(mk) or '–'}" for mk, _ in MARKETS))
        print(f"[정산] WIN {len(events['wins'])} · LOSS {len(events['losses'])} · EXPIRED {len(events['expired'])}")
        for s in events["wins"] + events["losses"] + events["expired"]:
            print(f"  · {s['status']:<7} {s['market']} {s['ticker']} {s.get('name', '')} · "
                  f"{s['entry_price']} → {s.get('exit_close')} ({s.get('return_pct')}%, {s.get('days_held')}일)")
        new = events["new"]
        bg = {g: sum(1 for s in new if s["grade"] == g) for g in GRADES}
        print(f"[신규 진입] {len(new)}건 (S {bg['S']} · A {bg['A']} · B {bg['B']} · C {bg['C']})")
        for s in new:
            print(f"  · {s['market']} {s['ticker']} {s.get('name', '')} [{s['grade']}] 종가 {s['entry_price']} "
                  f"(지지 {s['support_min']}~{s['support_max']}) · 목표 {s['target_price']} · 이탈 {s['exit_price']} · 만기 {s['horizon_days']}일")
        print(f"[누적] 전체 {o['total']} · OPEN {o['open']} · 청산 {o['closed']} (승 {o['win']} / 패 {o['loss']} / 만료 {o['expired']}) · "
              f"승률 {o['win_rate']} · 청산 평균 {o['avg_return_closed']} · 진행 평균 {o['avg_return_open']}")
        if missing_mk:
            print(f"[warn] 데이터 파일 없음: {', '.join(missing_mk)}")
        print(f"track_record: changed={'true' if changed else 'false'} → {os.path.relpath(out_path, ROOT)}")
        print(f"tr_new: {new_idx['n']}종목 → {os.path.relpath(tr_new_path, ROOT)}")
    return {"events": events, "summary": summary, "market_dates": data["market_dates"],
            "changed": changed, "signals": signals, "tr_new": new_idx}


def main(argv=None):
    ap = argparse.ArgumentParser(description="StockTier ETF 지지 참고대 진입 검증 기록 트래커")
    ap.add_argument("--update", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--reset", action="store_true", help="누적 상태를 비우고 최신 데이터로 새로 시작")
    ap.add_argument("--data-dir", default=DATA_DIR)
    ap.add_argument("--state", default=STATE)
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--tr-new", default=TR_NEW)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)
    if not args.update:
        print("usage: etf_tracker.py --update [--dry-run] [--reset]")
        sys.exit(1)
    run(data_dir=args.data_dir, state_path=args.state, out_path=args.out, tr_new_path=args.tr_new,
        dry_run=args.dry_run, reset=args.reset, quiet=args.quiet)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
