#!/usr/bin/env python3
"""
스톡티어 글로벌(StockTier Global) 10개국 지지선 진입 신호 포워드 테스트 트래커.

정본(canonical) 위치: stocktier_repo/signal_tracker/tracker.py — GitHub Actions(stocktier/run.py --check == ALL PASS 직후
자동 호출)와 피클 스케줄이 같은 상태 파일(stocktier/data/processed/signal_tracker_signals.json)을 공유한다.
모든 경로는 이 저장소 안의 상대 경로로만 해석한다.

매 실행마다:
  1) stocktier/site/data/{mk}_latest.json (10개 시장, 저장소 기준 상대 경로)을 읽는다.
  2) 기존 OPEN 신호를 최신 종가 기준으로 정산한다.
       - WIN     : close >= target_price (저항선)
       - LOSS    : close <= exit_price (이탈선)
       - EXPIRED : 진입일로부터 60일 경과 (WIN/LOSS에 해당하지 않을 때)
       - 데이터 기준일(base_date)이 진입일과 같거나 이전이면 당일 정산을 건너뛴다.
  3) 신규 지지선 진입 신호를 포착한다.
       - v8 TrendFlow: 일반주식(kind=stock) · 상장 120거래일 이상 · 목표 +10% / 이탈 −10% / 최대 보유 60일
       - support_min <= close <= support_max
       - 같은 market:ticker 가 이미 OPEN 이면 중복 진입하지 않는다.
       - 그날 청산된 종목은 같은 날 재진입하지 않는다.
  4) stocktier/data/processed/signal_tracker_signals.json 에 저장하고,
     mini-apps/signal-tracker/index.html 에 DATA 를 주입해 렌더링하며(로컬 스케줄),
     공개 검증 페이지(/track-record/)용 stocktier/site/data/track_record.json 도 함께 갱신한다.
     GitHub Actions 에서는 `--no-render`로 실행해 signals · runs · track_record.json 만 갱신한다.
     (둘 다 일일 커밋의 `git add stocktier/data/processed stocktier/site` 범위 안에 들어간다.)
  5) 종목 기본 정렬 기준은 시가총액 USD 환산(근사) 내림차순이다.

사용법 (저장소 루트에서):
  python3 signal_tracker/tracker.py              # 정산 · 포착 · 저장 · 렌더링 · track_record.json
  python3 signal_tracker/tracker.py --dry-run    # 저장/렌더링 없이 결과만 출력
  python3 signal_tracker/tracker.py --no-render  # signals.json · runs.jsonl · track_record.json 만 갱신 (GitHub Actions)
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import shutil
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

KST = timezone(timedelta(hours=9))

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DEFAULT_DATA_DIR = ROOT / "stocktier" / "site" / "data"
DEFAULT_CACHE_DIR = HERE / "data_cache"
LIVE_DATA_BASE = "https://stocktierglobal.com/data"
DEFAULT_SIGNALS_PATH = ROOT / "stocktier" / "data" / "processed" / "signal_tracker_signals.json"
DEFAULT_RUNS_PATH = ROOT / "stocktier" / "data" / "processed" / "signal_tracker_runs.jsonl"
DEFAULT_TEMPLATE_PATH = HERE / "template.html"
DEFAULT_HTML_OUT = ROOT / "mini-apps" / "signal-tracker" / "index.html"
DEFAULT_TRACK_RECORD_OUT = DEFAULT_DATA_DIR / "track_record.json"
# 정본 경로 요약 (저장소 루트 = HERE.parent):
#   데이터    : <repo>/stocktier/site/data/{mk}_latest.json → track_record.json (같은 폴더)
#   누적 상태 : <repo>/stocktier/data/processed/signal_tracker_signals.json (GitHub Actions와 피클 스케줄이 함께 사용·커밋)
#   실행 로그 : <repo>/stocktier/data/processed/signal_tracker_runs.jsonl
#   템플릿    : <repo>/signal_tracker/template.html
#   미니앱    : <repo>/mini-apps/signal-tracker/index.html (기본값, --no-render 시 미사용)

MARKETS = [
    ("us", "미국"),
    ("kr", "한국"),
    ("jp", "일본"),
    ("hk", "홍콩"),
    ("tw", "대만"),
    ("in", "인도"),
    ("eu", "유럽"),
    ("ca", "캐나다"),
    ("au", "호주"),
    ("id", "인도네시아"),
]
MARKET_NAME = dict(MARKETS)
GRADES = ["S", "A", "B", "C"]
STATUSES = ["OPEN", "WIN", "LOSS", "EXPIRED"]
EXPIRE_DAYS = 60

# 시가총액 USD 환산용 고정 참고 환율 (1 단위 통화 = ? USD). 실시간 환율이 아닌 근사치다.
FX_TO_USD = {
    "USD": 1.0,
    "KRW": 1.0 / 1400.0,
    "JPY": 1.0 / 150.0,
    "HKD": 1.0 / 7.8,
    "TWD": 1.0 / 32.0,
    "INR": 1.0 / 85.0,
    "EUR": 1.16,
    "CAD": 1.0 / 1.38,
    "AUD": 1.0 / 1.52,
    "IDR": 1.0 / 16200.0,
    "DKK": 1.0 / 6.9,
    "GBP": 1.32,
    "CHF": 1.25,
    "SEK": 1.0 / 10.5,
    "NOK": 1.0 / 10.5,
}

SYMBOL_FALLBACK = {
    "KRW": "₩",
    "USD": "$",
    "JPY": "¥",
    "HKD": "HK$",
    "TWD": "NT$",
    "INR": "₹",
    "EUR": "€",
    "CAD": "C$",
    "AUD": "A$",
    "IDR": "Rp",
}

RULES = {
    "entry": "v8 TrendFlow 일반주식(상장 120거래일 이상) · support_min <= close <= support_max (종가 기준, 관찰 시작가 = 해당 종가)",
    "win": "close >= upper reference (관찰 시작 종가 × 1.10, +10%)",
    "loss": "close <= downside reference (관찰 시작 종가 × 0.90, −10%)",
    "expired": f"관찰 시작일로부터 {EXPIRE_DAYS}일 경과 (WIN/LOSS 미해당 시, 종가 정산)",
    "same_day": "데이터 기준일(base_date) == 관찰 시작일이면 당일 정산 스킵",
    "dedupe": "같은 market:ticker 가 OPEN 이면 중복 관찰 금지 · 정산된 당일 재관찰 금지",
    "return_pct": "(정산가 또는 현재가 - 기준가) / 기준가 * 100",
    "win_rate": "WIN / (WIN + LOSS) * 100 (EXPIRED 제외)",
}


# --------------------------------------------------------------------------
# utilities
# --------------------------------------------------------------------------
def now_kst() -> datetime:
    return datetime.now(KST)


def iso_now() -> str:
    return now_kst().isoformat(timespec="seconds")


def parse_date(value):
    if not value:
        return None
    try:
        return date.fromisoformat(str(value)[:10])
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


def to_usd_market_cap(market_cap, currency):
    """현지 통화 시가총액을 고정 참고 환율로 USD 근사치(정수)로 바꾼다."""
    cap = _num_or_none(market_cap)
    rate = FX_TO_USD.get(str(currency or "").upper())
    if cap is None or not rate:
        return None
    return int(round(cap * rate))


def atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def load_signals(path: Path) -> dict:
    if not path.exists():
        return {
            "version": 1,
            "created_at": None,
            "updated_at": None,
            "rules": RULES,
            "expire_days": EXPIRE_DAYS,
            "market_dates": {},
            "signals": [],
        }
    data = json.loads(path.read_text(encoding="utf-8"))
    data.setdefault("signals", [])
    data.setdefault("market_dates", {})
    data["rules"] = RULES
    data["expire_days"] = EXPIRE_DAYS
    return data


def refresh_data(cache_dir: Path, base_url: str = LIVE_DATA_BASE, fallback_dir: Path = DEFAULT_DATA_DIR, timeout: int = 25):
    """라이브 사이트의 10개 시장 JSON을 cache_dir 에 내려받는다. 실패한 시장은 이전 캐시 → 로컬 repo 파일 순으로 대체."""
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    ok, failed = [], []
    for mk, _name in MARKETS:
        url = f"{base_url.rstrip('/')}/{mk}_latest.json"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "stocktier-signal-tracker/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
            parsed = json.loads(raw)
            if not parsed.get("stocks"):
                raise ValueError("stocks 비어 있음")
            atomic_write_text(cache_dir / f"{mk}_latest.json", raw.decode("utf-8"))
            ok.append(mk)
        except Exception as exc:  # noqa: BLE001
            failed.append(f"{mk}: {exc}")
            cached = cache_dir / f"{mk}_latest.json"
            fallback = Path(fallback_dir) / f"{mk}_latest.json"
            if not cached.exists() and fallback.exists():
                shutil.copyfile(fallback, cached)
    return ok, failed


def load_markets(data_dir: Path):
    """returns {mk: {"meta": dict, "base_date": str|None, "stocks": {ticker: stock}}} (missing market = None)"""
    market_data = {}
    for mk, _name in MARKETS:
        p = Path(data_dir) / f"{mk}_latest.json"
        if not p.exists():
            market_data[mk] = None
            continue
        try:
            raw = json.loads(p.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001 - corrupt file must not stop other markets
            print(f"[warn] {p.name} 읽기 실패: {exc}", file=sys.stderr)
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


def signal_key(sig: dict) -> str:
    return f"{sig['market']}:{sig['ticker']}"


def _valid_levels(close, smin, smax, target, exitp) -> bool:
    try:
        close = float(close)
        smin = float(smin)
        smax = float(smax)
        target = float(target)
        exitp = float(exitp)
    except (TypeError, ValueError):
        return False
    if not all(v == v for v in (close, smin, smax, target, exitp)):  # NaN guard
        return False
    if smin <= 0 or smax <= 0 or target <= 0 or exitp <= 0 or close <= 0:
        return False
    if smin > smax:
        return False
    if not (smin <= close <= smax):
        return False
    if not (target > close and exitp < close):
        return False
    return True


def enrich_signals(signals, market_data):
    """모든 신호에 최신 데이터의 시가총액(현지 통화 · USD 환산 근사)과 시장 내 순위를 채운다."""
    for sig in signals:
        md = market_data.get(sig.get("market"))
        stock = (md.get("stocks") or {}).get(sig.get("ticker")) if md else None
        if stock is None:
            sig.setdefault("market_cap", None)
            sig.setdefault("market_cap_usd", None)
            sig.setdefault("rank", None)
            continue
        sig["market_cap"] = _num_or_none(stock.get("market_cap"))
        sig["market_cap_usd"] = to_usd_market_cap(
            stock.get("market_cap"), stock.get("currency") or sig.get("currency")
        )
        sig["rank"] = stock.get("rank")
    return signals


# --------------------------------------------------------------------------
# core step: settlement + new signals
# --------------------------------------------------------------------------
def apply_step(signals: list, market_data: dict, now_iso: str):
    """signals 를 제자리에서 갱신하고 (events, market_dates) 를 돌려준다."""
    events = {
        "wins": [],
        "losses": [],
        "expired": [],
        "new": [],
        "missing": [],
    }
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

        if stock is None:
            # 유니버스에서 빠진 종목: 시장 기준일로 만료만 판정
            market_d = parse_date(md.get("base_date"))
            if entry_d and market_d and (market_d - entry_d).days >= EXPIRE_DAYS:
                price = sig.get("last_price", sig.get("entry_price"))
                close_position(
                    sig, "EXPIRED", price, md.get("base_date"),
                    (market_d - entry_d).days, f"종목이 최신 데이터에 없고 {EXPIRE_DAYS}일 경과",
                )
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
            # 당일(또는 더 오래된 데이터) 정산 스킵
            continue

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
            close_position(sig, "LOSS", close, bdate_s, days, "종가 ≤ 이탈가")
            events["losses"].append(sig)
        elif days >= EXPIRE_DAYS:
            close_position(sig, "EXPIRED", close, bdate_s, days, f"{EXPIRE_DAYS}일 경과")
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
            target = lv.get("resistance")
            exitp = lv.get("exit")
            if not _valid_levels(close, smin, smax, target, exitp):
                continue
            grade = st.get("grade")
            if grade not in GRADES:
                continue
            # v8 TrendFlow 트래커 진입 자격 — 일반주식(kind=stock) · 상장 120거래일 이상
            if (st.get("kind") or "stock") != "stock":
                continue
            if int(st.get("history_days") or 0) < 120:
                continue
            key = (mk, ticker)
            if key in open_idx:
                continue  # already OPEN
            bdate_s = st.get("base_date") or md.get("base_date")
            if closed_on.get(key) == bdate_s:
                continue  # closed today → no same-day re-entry

            entry_price = float(close)
            sig_id = f"{mk}:{ticker}:{bdate_s}"
            if sig_id in existing_ids:
                continue
            existing_ids.add(sig_id)

            currency = st.get("currency") or ""
            decimals = st.get("decimals")
            if decimals is None:
                decimals = 2 if entry_price < 1000 else 0
            support_avg = lv.get("support_avg")
            if support_avg is None:
                support_avg = round((float(smin) + float(smax)) / 2.0, int(decimals))

            sig = {
                "id": sig_id,
                "market": mk,
                "market_name": mname,
                "ticker": ticker,
                "name": st.get("name_ko") or st.get("name") or ticker,
                "name_en": st.get("name_en") or st.get("name") or ticker,
                "exchange": st.get("market"),
                "grade": grade,
                "score": st.get("score"),
                "currency": currency,
                "symbol": st.get("currency_symbol") or SYMBOL_FALLBACK.get(currency, ""),
                "decimals": int(decimals),
                "market_cap": _num_or_none(st.get("market_cap")),
                "market_cap_usd": to_usd_market_cap(st.get("market_cap"), currency),
                "rank": st.get("rank"),
                "entry_date": bdate_s,
                "entry_price": entry_price,
                "support_min": float(smin),
                "support_max": float(smax),
                "support_avg": float(support_avg),
                "target_price": float(target),
                "exit_price": float(exitp),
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
    return {
        "overall": compute_stats(signals),
        "by_grade": by_grade,
        "by_market": by_market,
    }


# --------------------------------------------------------------------------
# rendering
# --------------------------------------------------------------------------
def _signal_sort_key(s: dict):
    """기본 정렬 키 — 시가총액 USD 환산(근사) 내림차순. 시총이 없으면 뒤로 보내고 상태·등급·점수 순."""
    cap = s.get("market_cap_usd")
    try:
        cap_f = float(cap) if cap is not None else None
    except (TypeError, ValueError):
        cap_f = None
    if cap_f is not None and cap_f > 0:
        return (0, -cap_f, 0, 0, 0.0, s.get("market", ""), s.get("ticker", ""))
    order_status = {st: i for i, st in enumerate(STATUSES)}
    order_grade = {g: i for i, g in enumerate(GRADES)}
    return (
        1, 0.0,
        order_status.get(s.get("status"), 9),
        order_grade.get(s.get("grade"), 9),
        -float(s.get("score") or 0),
        s.get("market", ""),
        s.get("ticker", ""),
    )


def sort_signals(signals: list) -> list:
    return sorted(signals, key=_signal_sort_key)


def localized_names(sig: dict, stock: dict | None) -> dict:
    st = stock or {}
    ko = st.get("name_ko") or st.get("name") or sig.get("name") or sig.get("ticker")
    en = st.get("name_en") or st.get("name") or sig.get("name_en") or sig.get("name") or sig.get("ticker")
    return {
        "ko": ko,
        "en": en,
        "ja": st.get("name_ja") or en,
        "zh": st.get("name_zh") or en,
        "id": st.get("name_id") or en,
    }


def build_payload(signals: list, summary: dict, market_dates: dict, generated_at: str, universe: dict | None = None,
                  market_data: dict | None = None) -> dict:
    ordered = sort_signals(signals)
    md = market_data or {}
    items = []
    for sig in ordered:
        m = md.get(sig.get("market"))
        stock = (m.get("stocks") or {}).get(sig.get("ticker")) if m else None
        item = dict(sig)
        item["names"] = localized_names(sig, stock)
        items.append(item)
    return {
        "generated_at": generated_at,
        "generated_label": generated_at.replace("T", " ")[:16] + " KST",
        "start_date": tracking_start_date(signals, generated_at[:10]),
        "expire_days": EXPIRE_DAYS,
        "market_dates": market_dates,
        "universe": universe or {},
        "summary": summary,
        "signals": items,
    }


def tracking_start_date(signals: list, fallback: str) -> str:
    """최초 포착일(KST 기준, created_at 앞 10자리) — 공개 페이지의 'OO부터 수집 중' 시작일."""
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
                       market_data: dict | None = None, universe: dict | None = None,
                       start_date: str | None = None) -> dict:
    """공개 /track-record/ 페이지가 읽는 데이터(track_record.json)."""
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
        "start_date": start_date or tracking_start_date(signals, generated_at[:10]),
        "expire_days": EXPIRE_DAYS,
        "fx_to_usd": FX_TO_USD,
        "market_dates": {mk: (market_dates or {}).get(mk) for mk, _ in MARKETS},
        "universe": universe or {},
        "rules": RULES,
        "summary": summary,
        "signals": items,
    }


def write_track_record(payload: dict, out_path) -> bool:
    out_path = Path(out_path)
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n"
    old = out_path.read_text(encoding="utf-8") if out_path.exists() else None
    changed = old != text
    if changed:
        atomic_write_text(out_path, text)
    return changed


def render_html(payload: dict, template_path: Path = DEFAULT_TEMPLATE_PATH, out_path: Path = DEFAULT_HTML_OUT) -> bool:
    template_path = Path(template_path)
    out_path = Path(out_path)
    tpl = template_path.read_text(encoding="utf-8")
    if "__SIGNALS_DATA__" not in tpl:
        raise RuntimeError(f"템플릿에 __SIGNALS_DATA__ 자리표시자가 없습니다: {template_path}")
    blob = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    blob = blob.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    html = tpl.replace("__SIGNALS_DATA__", blob)
    old = out_path.read_text(encoding="utf-8") if out_path.exists() else None
    changed = old != html
    if changed:
        atomic_write_text(out_path, html)
    return changed


# --------------------------------------------------------------------------
# report
# --------------------------------------------------------------------------
def _fmt_num(v, decimals):
    if v is None:
        return "–"
    d = int(decimals or 0)
    try:
        return f"{float(v):,.{d}f}"
    except (TypeError, ValueError):
        return str(v)


def _fmt_pct(v):
    if v is None:
        return "–"
    return f"{v:+.2f}%"


def _fmt_rate(v):
    if v is None:
        return "–"
    return f"{v:.1f}%"


def _fmt_price(v, sig):
    return f"{sig.get('symbol', '')}{_fmt_num(v, sig.get('decimals'))}"


def _line_new(sig):
    return (
        f"{sig['market_name']} {sig['ticker']} {sig['name']} [{sig['grade']}] · "
        f"종가 {_fmt_price(sig['entry_price'], sig)} (지지 {_fmt_num(sig['support_min'], sig['decimals'])}~{_fmt_num(sig['support_max'], sig['decimals'])}) · "
        f"목표 {_fmt_price(sig['target_price'], sig)} · 이탈 {_fmt_price(sig['exit_price'], sig)}"
    )


def _line_closed(sig):
    return (
        f"{sig['market_name']} {sig['ticker']} {sig['name']} [{sig['grade']}] · "
        f"{_fmt_price(sig['entry_price'], sig)} → {_fmt_price(sig.get('exit_close'), sig)} "
        f"({_fmt_pct(sig.get('return_pct'))}, {sig.get('days_held', 0)}일, {sig.get('exit_reason') or ''})"
    )


def build_report(events, market_dates, summary, stamp: datetime | None = None) -> str:
    stamp = stamp or now_kst()
    lines = [f"📊 지지선 수익률 트래커 — {stamp.strftime('%Y-%m-%d %H:%M')} KST"]
    lines.append("데이터 기준일: " + " · ".join(f"{mk} {market_dates.get(mk) or '–'}" for mk, _ in MARKETS))

    n_win, n_loss, n_exp = len(events["wins"]), len(events["losses"]), len(events["expired"])
    lines.append(f"[정산] WIN {n_win} · LOSS {n_loss} · EXPIRED {n_exp}")
    for s in events["wins"]:
        lines.append("  · WIN   " + _line_closed(s))
    for s in events["losses"]:
        lines.append("  · LOSS  " + _line_closed(s))
    for s in events["expired"]:
        lines.append("  · EXP   " + _line_closed(s))
    if events["missing"]:
        lines.append(f"  · 최신 데이터에 없는 OPEN 종목 {len(events['missing'])}건: " + ", ".join(signal_key(s) for s in events["missing"]))

    new = events["new"]
    by_grade = {g: sum(1 for s in new if s["grade"] == g) for g in GRADES}
    by_mk = {mk: sum(1 for s in new if s["market"] == mk) for mk, _ in MARKETS}
    lines.append(
        f"[신규 진입] {len(new)}건 (S {by_grade['S']} · A {by_grade['A']} · B {by_grade['B']} · C {by_grade['C']})"
    )
    mk_txt = " · ".join(f"{mk} {by_mk[mk]}" for mk, _ in MARKETS if by_mk[mk])
    if mk_txt:
        lines.append("  시장별: " + mk_txt)
    sa = [s for s in new if s["grade"] in ("S", "A")]
    if sa:
        lines.append(f"  S/A 신규 {len(sa)}건:")
        for s in sa:
            lines.append("   - " + _line_new(s))

    o = summary["overall"]
    lines.append(
        f"[누적] 전체 {o['total']} · OPEN {o['open']} · 청산 {o['closed']} (승 {o['win']} / 패 {o['loss']} / 만료 {o['expired']}) · "
        f"승률 {_fmt_rate(o['win_rate'])} · 청산 평균 {_fmt_pct(o['avg_return_closed'])} · 진행 평균 {_fmt_pct(o['avg_return_open'])}"
    )
    for g in GRADES:
        st = summary["by_grade"][g]
        lines.append(
            f"  {g}: 진입 {st['total']} · 진행 {st['open']} · 승 {st['win']} / 패 {st['loss']} / 만료 {st['expired']} · "
            f"승률 {_fmt_rate(st['win_rate'])} · 평균 {_fmt_pct(st['avg_return_closed'])}"
        )
    lines.append("  시장별: " + " · ".join(
        f"{mk} {summary['by_market'][mk]['total']}" for mk, _ in MARKETS
    ))

    reasons = []
    if sa:
        reasons.append(f"new_SA:{len(sa)}")
    if n_win:
        reasons.append(f"WIN:{n_win}")
    if n_loss:
        reasons.append(f"LOSS:{n_loss}")
    notify = bool(reasons)
    lines.append(
        f"MESSAGE_HINT: notify={'true' if notify else 'false'} reasons={','.join(reasons) or '-'} "
        f"weekly_day={'true' if stamp.weekday() == 0 else 'false'} expired_today={n_exp}"
    )
    return "\n".join(lines)


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------
def run(data_dir=DEFAULT_DATA_DIR, signals_path=DEFAULT_SIGNALS_PATH, template_path=DEFAULT_TEMPLATE_PATH,
        html_out=DEFAULT_HTML_OUT, runs_path=DEFAULT_RUNS_PATH, dry_run=False, render=True,
        stamp: datetime | None = None, quiet=False, track_record_out=DEFAULT_TRACK_RECORD_OUT):
    stamp = stamp or now_kst()
    now_iso = stamp.isoformat(timespec="seconds")

    data = copy.deepcopy(load_signals(Path(signals_path)))
    market_data = load_markets(Path(data_dir))
    missing_mk = [mk for mk, _ in MARKETS if market_data.get(mk) is None]

    signals = data["signals"]
    events, market_dates = apply_step(signals, market_data, now_iso)
    enrich_signals(signals, market_data)

    # 시장 데이터를 못 읽은 시장은 이전 기록된 기준일을 유지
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

    report = build_report(events, market_dates, summary, stamp=stamp)
    if missing_mk:
        report += f"\n[warn] 데이터 파일 없음: {', '.join(missing_mk)}"

    rendered_changed = False
    track_record_changed = False
    if not dry_run:
        atomic_write_text(Path(signals_path), json.dumps(data, ensure_ascii=False, indent=1))
        run_record = {
            "at": now_iso,
            "market_dates": data["market_dates"],
            "new": data["last_run"]["new_by_grade"],
            "new_total": len(events["new"]),
            "win": len(events["wins"]),
            "loss": len(events["losses"]),
            "expired": len(events["expired"]),
            "open_end": summary["overall"]["open"],
            "signals_end": summary["overall"]["total"],
        }
        rp = Path(runs_path)
        rp.parent.mkdir(parents=True, exist_ok=True)
        with rp.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(run_record, ensure_ascii=False) + "\n")
        universe = {
            "total": sum(len(md["stocks"]) for md in market_data.values() if md),
            "by_market": {mk: (len(market_data[mk]["stocks"]) if market_data.get(mk) else 0) for mk, _ in MARKETS},
        }
        if render:
            payload = build_payload(signals, summary, data["market_dates"], stamp.isoformat(timespec="seconds"),
                                    universe=universe, market_data=market_data)
            rendered_changed = render_html(payload, template_path=Path(template_path), out_path=Path(html_out))
        track_payload = build_track_record(
            signals, summary, data["market_dates"], stamp.isoformat(timespec="seconds"),
            market_data=market_data, universe=universe,
        )
        track_record_changed = write_track_record(track_payload, Path(track_record_out))

    if not quiet:
        print(report)
        if dry_run:
            print("render: dry-run (저장/렌더링 안 함)")
        else:
            if render:
                print(f"render: changed={'true' if rendered_changed else 'false'} → {html_out}")
            else:
                print("render: --no-render")
            print(f"track_record: changed={'true' if track_record_changed else 'false'} → {track_record_out}")
    return {
        "events": events,
        "summary": summary,
        "market_dates": data["market_dates"],
        "report": report,
        "rendered_changed": rendered_changed,
        "track_record_changed": track_record_changed,
        "signals": signals,
        "missing_markets": missing_mk,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="스톡티어 글로벌 10개국 지지선 수익률 트래커")
    parser.add_argument("--dry-run", action="store_true", help="signals.json / HTML 을 쓰지 않고 결과만 출력")
    parser.add_argument("--no-render", action="store_true", help="signals.json 만 갱신하고 HTML 렌더링은 하지 않음")
    parser.add_argument("--refresh", action="store_true", help="라이브(https://stocktierglobal.com/data/)에서 10개 시장 JSON을 받아 signal_tracker/data_cache 에 저장한 뒤 그것으로 실행")
    parser.add_argument("--cache-dir", default=str(DEFAULT_CACHE_DIR))
    parser.add_argument("--data-dir", default=str(DEFAULT_DATA_DIR))
    parser.add_argument("--signals", default=str(DEFAULT_SIGNALS_PATH))
    parser.add_argument("--template", default=str(DEFAULT_TEMPLATE_PATH))
    parser.add_argument("--html-out", default=str(DEFAULT_HTML_OUT))
    parser.add_argument("--runs", default=str(DEFAULT_RUNS_PATH))
    parser.add_argument("--track-record-out", default=str(DEFAULT_TRACK_RECORD_OUT), help="공개 /track-record/ 페이지용 track_record.json 경로")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)

    data_dir = args.data_dir
    if args.refresh:
        ok, failed = refresh_data(Path(args.cache_dir))
        print(f"[refresh] 라이브 데이터 {len(ok)}/{len(MARKETS)}개 시장 갱신")
        for f in failed:
            print(f"[warn] refresh 실패(이전 캐시/로컬 파일로 대체): {f}", file=sys.stderr)
        data_dir = args.cache_dir

    result = run(
        data_dir=data_dir,
        signals_path=args.signals,
        template_path=args.template,
        html_out=args.html_out,
        runs_path=args.runs,
        track_record_out=args.track_record_out,
        dry_run=args.dry_run,
        render=not args.no_render,
        quiet=args.quiet,
    )
    return 0 if not result["missing_markets"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
