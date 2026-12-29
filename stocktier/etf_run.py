#!/usr/bin/env python3
"""Stocktier ETF — v8 TrendFlow 변형 A(95:5) 엔진 (9개국 535종목: US 120 · KR 60 · AU 50 · CA 50 · HK 30 · EU 60 · IN 45 · JP 60 · TW 60).

  python3 etf_run.py --market us --check     # 미국 120종목 산출·검증 → site/etf/data/us_latest.json
  python3 etf_run.py --market kr --check     # 한국 60종목 산출·검증 → site/etf/data/kr_latest.json
  python3 etf_run.py --market au --check     # 호주 50종목 (ca · hk · eu · in · jp · tw 동일)
  python3 etf_run.py --market all --check

데이터:
  · 가격 일봉: Yahoo Finance (yfinance) — 2015-01-01~ (200일선·250일 범위 워밍업)
  · US 보수율 `netExpenseRatio` · 배당률 `dividendYield`: Yahoo Finance info
  · KR 보수율 `totalFee` · 배당률 `dividendYieldTtm`: Naver 통합 API (m.stock.naver.com/api/stock/{code}/integration)
  · 7개국 보수율·배당률·순자산: config/etf_meta_global.json (AU reviewetf · JP JPX · TW CMoney · IN etfbees · CA stockanalysis + Yahoo 단위 정규화)
    — 런던 상장 ETF의 펜스(GBp) 시세는 파운드(GBP)로 환산(×0.01), 순자산은 aum_currency 기준 현지 통화 숫자.
  · 메타 캐시(US·KR): data/processed/etf_meta_us.json · etf_meta_kr.json (조회 실패 시 직전 캐시 유지)

점수 (자산군 내 상대평가 — 그룹별 Train 동결 z 통계·경계, etf_universe.GROUP_PARAMS):
  TrendFlow 6피처 z 평균 → 100·sigmoid(2.2·z̄) − 8·penalty (200일선 아래 & 250일 위치 30~60%)
  최종 = clamp(0.95·TrendFlow + 0.05·보조3축, 0, 100), 보조3축 = (RS + RSI + 가치[보수율·배당률 순위]) / 3
  등급 = 그룹 경계 [S, A, B] (레버리지·인버스는 최대 B 상한)
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np
import pandas as pd
import yaml

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import etf_universe as U  # noqa: E402
import indicators as IND  # noqa: E402

SITE = os.path.join(ROOT, "site")
OUT_DIR = os.path.join(SITE, "etf", "data")
PROC = os.path.join(ROOT, "data", "processed")
START = "2015-01-01"
UA = {"User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Mobile Safari/604.1"}
NOW_KST = dt.timezone(dt.timedelta(hours=9))


def trim_intraday_kr(frames):
    """KR 장중(15:35 KST 이전)에는 당일 미확정 봉을 제외한다 (확정 종가 기준일만 사용)."""
    now_k = dt.datetime.now(NOW_KST)
    if now_k.strftime("%H:%M") >= "15:35":
        return frames
    today = now_k.strftime("%Y-%m-%d")
    out = {}
    for sym, f in frames.items():
        if len(f) and str(f["date"].values[-1]) == today:
            out[sym] = f.iloc[:-1].reset_index(drop=True)
        else:
            out[sym] = f
    return out


def _load_cfg():
    with open(os.path.join(ROOT, "config", "scoring.yaml"), encoding="utf-8") as f:
        return yaml.safe_load(f)


def _r(v, nd=2):
    if v is None:
        return None
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(x):
        return None
    return round(x, nd) if nd else int(round(x))


def _round_price(v, dec):
    if v is None:
        return None
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(x):
        return None
    return round(x, dec) if dec else int(round(x))


# ---------------------------------------------------------------------------
# 1) 데이터 수집
# ---------------------------------------------------------------------------
def _load_daily_dir(dir_path, symbol):
    nm = symbol.replace("^", "IDX_") + ".csv"
    p = os.path.join(dir_path, "daily", nm)
    if not os.path.exists(p):
        p = os.path.join(dir_path, nm)
    if not os.path.exists(p):
        return None
    df = pd.read_csv(p)
    if len(df) == 0:
        return None
    df = df.rename(columns={"date": "date"})
    return df


def fetch_daily(symbols, offline_dir=None):
    """symbols: Yahoo 심볼 목록 → {symbol: DataFrame(date, open, high, low, close, adj_close, volume)}"""
    out = {}
    if offline_dir:
        for s in symbols:
            df = _load_daily_dir(offline_dir, s)
            if df is not None:
                out[s] = df
        return out
    import yfinance as yf
    todo = list(dict.fromkeys(symbols))
    end = (dt.datetime.now(NOW_KST) + dt.timedelta(days=1)).strftime("%Y-%m-%d")
    for i in range(0, len(todo), 20):
        chunk = todo[i:i + 20]
        try:
            df = yf.download(chunk, start=START, end=end, auto_adjust=False, actions=False,
                             group_by="ticker", threads=True, progress=False)
        except Exception as e:  # noqa: BLE001
            print(f"  [warn] download chunk fail: {e}", flush=True)
            continue
        for s in chunk:
            try:
                sub = df[s] if isinstance(df.columns, pd.MultiIndex) else df
            except Exception:  # noqa: BLE001
                sub = None
            if sub is None or len(sub) == 0:
                continue
            sub = sub.dropna(subset=["Close"]).copy()
            if len(sub) == 0:
                continue
            sub.index = pd.to_datetime(sub.index).tz_localize(None)
            d = pd.DataFrame({
                "date": sub.index.strftime("%Y-%m-%d"),
                "open": sub["Open"].values, "high": sub["High"].values, "low": sub["Low"].values,
                "close": sub["Close"].values, "adj_close": sub["Adj Close"].values if "Adj Close" in sub.columns else sub["Close"].values,
                "volume": sub["Volume"].fillna(0).values if "Volume" in sub.columns else 0.0,
            })
            out[s] = d
        time.sleep(0.4)
    return out


def _fix_stray_rows(df):
    """Yahoo가 가끔 0거래량·다른 통화 스케일의 행을 섞는다 (예: 3472.HK 12-18·12-28 519.76 vs 4,080 — 위안 카운터 시세).
    직전 종가와 40% 이상 어긋나고 거래량이 0인 행은 전일 종가 기준으로 비례 보정한다."""
    if df is None or len(df) < 3:
        return df
    c = df["close"].astype(float).values.copy()
    v = df["volume"].astype(float).values if "volume" in df.columns else None
    n = len(c)
    fixed = 0
    df = df.copy()
    for i in range(1, n):
        prev = c[i - 1]
        if not (prev > 0) or not (c[i] > 0):
            continue
        if abs(c[i] / prev - 1.0) <= 0.4 or (v is not None and v[i] != 0):
            continue
        nxt = c[i + 1] if i + 1 < n else None
        if nxt is not None and not (abs(nxt / prev - 1.0) < 0.4):
            continue
        f = prev / c[i]
        for col in ("open", "high", "low", "close", "adj_close"):
            if col in df.columns:
                df.iloc[i, df.columns.get_loc(col)] = float(df.iloc[i][col]) * f
        c[i] = prev
        fixed += 1
    if fixed:
        print(f"  [fix] Yahoo 이상 행 {fixed}개 보정 ({df['date'].iloc[0]}~{df['date'].iloc[-1]})", flush=True)
    return df


def _yf_info(t):
    import yfinance as yf
    for k in range(3):
        try:
            return yf.Ticker(t).info or {}
        except Exception:  # noqa: BLE001
            time.sleep(1.2 * (k + 1))
    return {}


def _naver_integration(code):
    url = f"https://m.stock.naver.com/api/stock/{code}/integration"
    for k in range(3):
        try:
            req = urllib.request.Request(url, headers=UA)
            return json.loads(urllib.request.urlopen(req, timeout=20).read().decode("utf-8"))
        except Exception:  # noqa: BLE001
            time.sleep(0.8 * (k + 1))
    return {}


def _parse_naver(d):
    out = {}
    if not isinstance(d, dict):
        return out
    ki = d.get("etfKeyIndicator") or {}
    if ki:
        out["totalFee"] = ki.get("totalFee")
        out["dividendYieldTtm"] = ki.get("dividendYieldTtm")
        out["issuerName"] = ki.get("issuerName")
        out["marketValue"] = ki.get("marketValue")
        out["nav"] = ki.get("nav")
    for it in (d.get("totalInfos") or []):
        if isinstance(it, dict) and it.get("code") in ("fundPay", "etfBaseIdx", "issueName"):
            out[it["code"]] = it.get("value")
    out["stockName"] = d.get("stockName")
    out["stockEndType"] = d.get("stockEndType")
    return out


def _parse_aum_krw(txt):
    """'21조 3,657억' → 원 단위 숫자."""
    if not txt:
        return None
    s = str(txt).replace(",", "")
    total = 0.0
    try:
        if "조" in s:
            a, rest = s.split("조", 1)
            total += float(a.strip()) * 1e12
            s = rest
        if "억" in s:
            b, rest = s.split("억", 1)
            total += float(b.strip()) * 1e8
        if total == 0:
            total = float(s.strip())
        return total
    except Exception:  # noqa: BLE001
        return None


US_META_FIELDS = ["netExpenseRatio", "dividendYield", "totalAssets", "shortName", "longName", "category", "fundFamily"]


def load_metadata(market, offline_dir=None, refresh=True):
    """US: Yahoo info / KR: Naver 통합 API / 7개국: config/etf_meta_global.json 메타."""
    market = market.upper()
    if market not in ("US", "KR"):
        return U.market_meta(market)
    os.makedirs(PROC, exist_ok=True)
    cache_path = os.path.join(PROC, "etf_meta_us.json" if market == "US" else "etf_meta_kr.json")
    cache = {}
    if os.path.exists(cache_path):
        try:
            cache = json.load(open(cache_path, encoding="utf-8"))
        except Exception:  # noqa: BLE001
            cache = {}
    ids = U.ids_of(market)
    fresh = {}
    if offline_dir:
        mn = "meta_us.json" if market == "US" else "meta_kr.json"
        src = os.path.join(offline_dir, "meta", mn)
        if not os.path.exists(src):
            src = os.path.join(offline_dir, mn)
        if os.path.exists(src):
            raw = json.load(open(src, encoding="utf-8"))
            if market == "US":
                for t in ids:
                    if t in raw and raw[t]:
                        fresh[t] = {k: raw[t].get(k) for k in US_META_FIELDS}
            else:
                for c in ids:
                    if c in raw and raw[c].get("naver"):
                        fresh[c] = {"naver": raw[c]["naver"]}
    elif refresh:
        if market == "US":
            todo = [t for t in ids]
            with ThreadPoolExecutor(max_workers=4) as ex:
                futs = {ex.submit(_yf_info, t): t for t in todo}
                for i, f in enumerate(as_completed(futs), 1):
                    t = futs[f]
                    try:
                        info = f.result()
                    except Exception:  # noqa: BLE001
                        info = {}
                    if info:
                        fresh[t] = {k: info.get(k) for k in US_META_FIELDS}
                    if i % 25 == 0:
                        print(f"  [meta US] {i}/{len(todo)}", flush=True)
        else:
            for i, c in enumerate(ids, 1):
                d = _naver_integration(c)
                nv = _parse_naver(d)
                if nv:
                    fresh[c] = {"naver": nv}
                if i % 20 == 0:
                    print(f"  [meta KR] {i}/{len(ids)}", flush=True)
                time.sleep(0.1)

    # 유니버스에서 빠진 티커의 캐시 잔여 항목은 정리한다
    merged = {k: v for k, v in cache.items() if k in set(ids)}
    for k, v in fresh.items():
        old = merged.get(k) or {}
        if market == "US":
            nv = dict(old)
            for f, val in v.items():
                if val is not None:
                    nv[f] = val
            merged[k] = nv
        else:
            nv = dict(old.get("naver") or {})
            for f, val in (v.get("naver") or {}).items():
                if val is not None:
                    nv[f] = val
            merged[k] = {"naver": nv}
    json.dump(merged, open(cache_path, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    return merged


# ---------------------------------------------------------------------------
# 2) 지표·피처
# ---------------------------------------------------------------------------
def build_frame(df):
    """일봉 DataFrame → 지표·v8 피처 시계열 DataFrame (오래된→최신).

    점수 피처는 백테스트 패널(build_panel.py)과 동일하게 배당 재투자 조정 계열(adj) 기준:
      · 추세(ma·abv200·a50·pos250) · RSI · 수익률(r10·r20…)은 adj_close, 고가·저가는 adj/close 보정 계열
      · 거래량·거래대금(vr5·tvt·dayvol)은 실제 거래량과 종가×거래량
      · 레인지 바·ATR·볼린저 등 표시용 지표는 실제 가격(close·high·low) 기준
    """
    df = df.drop_duplicates(subset=["date"]).sort_values("date").reset_index(drop=True)
    c = df["close"].astype(float)
    h = df["high"].astype(float)
    l = df["low"].astype(float)
    v = df["volume"].astype(float)
    adj = df["adj_close"].astype(float)
    n = len(df)
    divf = adj / c
    ha = h * divf
    la = l * divf
    out = pd.DataFrame({"date": df["date"].values, "close": c.values, "high": h.values, "low": l.values,
                        "volume": v.values, "adj_close": adj.values})
    # ── 점수용: 조정 계열
    ma5 = adj.rolling(5).mean()
    ma20 = adj.rolling(20).mean()
    ma50 = adj.rolling(50, min_periods=50).mean()
    ma60 = adj.rolling(60).mean()
    ma120 = adj.rolling(120).mean()
    ma200 = adj.rolling(200, min_periods=200).mean()
    out["ma5"], out["ma20"], out["ma50"], out["ma60"], out["ma120"], out["ma200"] = ma5.values, ma20.values, ma50.values, ma60.values, ma120.values, ma200.values
    out["abv200"] = np.where(ma200.notna(), (adj > ma200).astype(float), 0.0)
    out["a50"] = np.where((ma50.notna() & ma200.notna()), (ma50 > ma200).astype(float), 0.0)
    hh = ha.rolling(250, min_periods=20).max()
    ll = la.rolling(250, min_periods=20).min()
    with np.errstate(divide="ignore", invalid="ignore"):
        pos = np.where(hh > ll, (adj - ll) / (hh - ll) * 100.0, 50.0)
    pos = np.where(hh.notna() & ll.notna(), pos, np.nan)
    out["pos250"] = pos
    out["low250"], out["high250"] = ll.values, hh.values
    vol = v.where(v > 0)
    out["vr5"] = (vol.rolling(5, min_periods=5).mean() / vol.rolling(20, min_periods=20).mean()).values
    dv = c * v
    out["tvt"] = (dv.rolling(5, min_periods=5).mean() / dv.shift(5).rolling(20, min_periods=20).mean()).values
    out["dayvol"] = (vol / vol.shift(1).rolling(20, min_periods=20).mean()).values
    out["vol20_avg"] = v.shift(1).rolling(20).mean().values
    out["vol_ratio"] = (v / v.shift(1).rolling(20).mean()).values
    out["r10"] = (adj / adj.shift(10) - 1.0).values
    out["r20"] = (adj / adj.shift(20) - 1.0).values
    out["r60"] = (adj / adj.shift(60) - 1.0).values
    out["r120"] = (adj / adj.shift(120) - 1.0).values
    # ── 표시용: 실제 가격
    out["high60"] = h.rolling(60, min_periods=1).max().values
    out["low20"] = l.rolling(20, min_periods=1).min().values
    out["high20"] = h.rolling(20, min_periods=1).max().values
    out["change_pct"] = (c / c.shift(1) - 1.0).values * 100.0
    out["prev_close"] = c.shift(1).values
    closes = c.tolist(); highs = h.tolist(); lows = l.tolist()
    adj_closes = adj.tolist()
    rsi = IND.rsi_series(adj_closes, 14)
    atr = IND.atr_series(highs, lows, closes, 14)
    bmid, bup, blo = IND.bollinger(closes, 20, 2.0)
    out["rsi"] = rsi
    out["atr"] = atr
    out["bb_mid"] = bmid
    out["bb_upper"] = bup
    out["bb_lower"] = blo
    out["atr_pct"] = (out["atr"] / out["close"])
    out["nhist"] = np.arange(1, n + 1)
    return out


def _avg_tie_rank_score(vals, higher_better):
    """None/NaN 제외 평균동순위 0~100 (결측은 50)."""
    n = len(vals)
    out = [50.0] * n
    idx = [i for i, x in enumerate(vals) if x is not None and math.isfinite(float(x))]
    if len(idx) < 2:
        return out
    order = sorted(idx, key=lambda i: float(vals[i]) if higher_better else -float(vals[i]))
    k = len(order)
    pos = 0
    while pos < k:
        j = pos
        while j + 1 < k and float(vals[order[j + 1]]) == float(vals[order[pos]]):
            j += 1
        avg = (pos + j) / 2.0
        sc = avg / (k - 1) * 100.0
        for ii in range(pos, j + 1):
            out[order[ii]] = sc
        pos = j + 1
    return out


def _sigmoid(x):
    return 1.0 / (1.0 + math.exp(-x))


def _clip(x, lo, hi):
    return max(lo, min(hi, x))


def compute_market(market, frames, metas, cfg):
    """market: 활성 9개국 코드 → {meta, indices, stocks, tier_movers}."""
    market = market.upper()
    info = U.MARKET_INFO[market]
    entries = U.market_universe(market)
    params = U.GROUP_PARAMS
    bench_map = info["bench"]
    currency = info["currency"]
    decimals = int(info["decimals"])
    key_attr = info["key"]

    def ekey(e):
        return e["ticker"] if key_attr == "ticker" else e["code"]

    def ecur(e):
        return e.get("currency") or currency

    # 각 종목 프레임의 마지막 행(T)과 직전 행(T-1)
    cur = {}
    prev = {}
    for e in entries:
        key = ekey(e)
        fr = frames.get(key)
        if fr is None or len(fr) < 30:
            continue
        cur[key] = fr.iloc[-1].to_dict()
        prev[key] = fr.iloc[-2].to_dict() if len(fr) >= 2 else None
    # 벤치마크 마지막 2행 (프레임 dict 키는 심볼 그대로)
    bframes = {}
    for g, b in bench_map.items():
        fr = frames.get(b)
        if fr is not None and len(fr) >= 25:
            bframes[b] = (fr.iloc[-1].to_dict(), fr.iloc[-2].to_dict())

    base_dates = sorted({str(v["date"]) for v in cur.values()})
    base_date = base_dates[-1] if base_dates else ""
    prev_dates = sorted({str(v["date"]) for v in prev.values() if v})
    prev_date = prev_dates[-1] if prev_dates else ""

    # 그룹별 분류
    groups = {}
    for e in entries:
        key = ekey(e)
        if key in cur:
            groups.setdefault(e["group"], []).append(e)

    scored_T, scored_prev = {}, {}
    vol_medians_T, vol_medians_prev = {}, {}

    def score_one_set(items, row_of, bench_rows, group):
        """그룹 종목 리스트·행 dict → {key: scoring dict}."""
        p = params[group]
        stats = p["stats"]
        ids = [ekey(e) for e in items]
        rows = {k: row_of[k] for k in ids if k in row_of and row_of[k] is not None}
        ids = [k for k in ids if k in rows]
        # 변형 A: 거래량 3피처 그룹 일별 중앙값 정규화
        med = {}
        for f in U.VOLUME_FEATURES:
            vals = [float(rows[k][f]) for k in ids if rows[k].get(f) is not None and math.isfinite(float(rows[k][f]))]
            med[f] = float(np.median(vals)) if vals else None
        # 가치 점수: 보수율(낮을수록↑) + 배당률(높을수록↑) 그룹 내 순위
        fees, dys = [], []
        for k in ids:
            m = metas.get(k) or {}
            if market == "US":
                fees.append(m.get("netExpenseRatio"))
                dys.append(m.get("dividendYield"))
            elif market == "KR":
                nv = m.get("naver") or {}
                fees.append(nv.get("totalFee"))
                dys.append(nv.get("dividendYieldTtm"))
            else:
                fees.append(m.get("fee"))
                dys.append(m.get("dividend_yield"))
        fees = [float(x) if x is not None else None for x in fees]
        dys = [float(x) if x is not None else None for x in dys]
        fee_sc = _avg_tie_rank_score(fees, higher_better=False)
        dy_sc = _avg_tie_rank_score(dys, higher_better=True)
        val_sc = {k: 0.5 * fee_sc[i] + 0.5 * dy_sc[i] for i, k in enumerate(ids)}

        out = {}
        for k in ids:
            r = rows[k]
            x = {}
            for f in ("abv200", "pos250", "a50"):
                x[f] = float(r[f]) if r.get(f) is not None and math.isfinite(float(r[f])) else None
            for f in U.VOLUME_FEATURES:
                x[f] = float(r[f]) if r.get(f) is not None and math.isfinite(float(r[f])) else None
            z = {}
            for f in U.V8_FEATURES:
                xv = x[f]
                if f in U.VOLUME_FEATURES:
                    if xv is not None and med.get(f):
                        xv = xv / med[f]
                if xv is None:
                    z[f] = None
                    continue
                mu, sd = stats[f]
                if not sd:
                    z[f] = None
                    continue
                z[f] = _clip((xv - float(mu)) / float(sd), -2.5, 2.5)
            zsum = sum(z[f] for f in U.V8_FEATURES if z[f] is not None)
            zbar = zsum / 6.0
            base = 100.0 * _sigmoid(2.2 * zbar)
            pos = x["pos250"]
            penalty = 8.0 if (x["abv200"] == 0.0 and pos is not None and 30.0 <= pos < 60.0) else 0.0
            tf = _clip(base - penalty, 0.0, 100.0)
            # 보조 3축
            b = bench_rows.get(bench_map[group])
            ex10 = ex20 = None
            if b is not None:
                if r.get("r10") is not None and b.get("r10") is not None and math.isfinite(float(r["r10"])):
                    ex10 = (float(r["r10"]) - float(b["r10"])) * 100.0
                if r.get("r20") is not None and b.get("r20") is not None and math.isfinite(float(r["r20"])):
                    ex20 = (float(r["r20"]) - float(b["r20"])) * 100.0
            if ex10 is not None and ex20 is not None:
                rs = _clip(50.0 + (ex10 + ex20) / 2.0 * 5.0, 0.0, 100.0)
            elif ex10 is not None or ex20 is not None:
                rs = _clip(50.0 + (ex10 if ex10 is not None else ex20) * 5.0, 0.0, 100.0)
            else:
                rs = 50.0
            rsi = r.get("rsi")
            mom = _clip(float(rsi), 0.0, 100.0) if (rsi is not None and math.isfinite(float(rsi))) else 50.0
            val = _clip(val_sc[k], 0.0, 100.0)
            aux = (rs + mom + val) / 3.0
            score_f = _clip(0.95 * tf + 0.05 * aux, 0.0, 100.0)
            score = round(score_f, 1)
            thr = p["thr"]
            grade = "S" if score >= thr[0] else "A" if score >= thr[1] else "B" if score >= thr[2] else "C"
            grade_raw = grade
            capped = False
            if group in U.LEVERAGE_GROUPS and grade in ("S", "A"):
                grade = "B"
                capped = True
            subs = {}
            for f in U.V8_FEATURES:
                zz = z[f]
                subs[f] = round(100.0 / (1.0 + math.exp(-2.2 * zz)), 1) if zz is not None else 50.0
            trend = (subs["abv200"] + subs["pos250"] + subs["a50"]) / 3.0
            flow = (subs["vr5"] + subs["tvt"] + subs["dayvol"]) / 3.0
            out[k] = {
                "score": score, "grade": grade, "grade_raw": grade_raw, "capped": capped,
                "tf": tf, "base": base, "penalty": penalty, "zbar": zbar, "z": z,
                "features": x, "features_adj": {f: (x[f] / med[f] if (x[f] is not None and med.get(f)) else x[f]) for f in U.VOLUME_FEATURES},
                "vol_medians": med, "subs": subs,
                "aux": {"rs": round(rs, 2), "mom": round(mom, 2), "val": round(val, 2), "aux": round(aux, 2),
                        "ex10": _r(ex10, 2), "ex20": _r(ex20, 2)},
                "unified": [
                    {"key": "trend", "score": round(trend, 1), "weight": 47.5, "parts": ["abv200", "pos250", "a50"]},
                    {"key": "flow", "score": round(flow, 1), "weight": 47.5, "parts": ["vr5", "tvt", "dayvol"]},
                    {"key": "rs", "score": round(rs, 1), "weight": 1.67},
                    {"key": "mom", "score": round(mom, 1), "weight": 1.67},
                    {"key": "val", "score": round(val, 1), "weight": 1.66},
                ],
                "value_parts": {"fee": fees[ids.index(k)], "dividend_yield": dys[ids.index(k)]},
            }
        return out, med

    for g, items in groups.items():
        st, med = score_one_set(items, cur, {b: bf[0] for b, bf in bframes.items()}, g)
        scored_T.update(st)
        vol_medians_T[g] = med
        sp, _ = score_one_set(items, prev, {b: bf[1] for b, bf in bframes.items()}, g)
        scored_prev.update(sp)
        vol_medians_prev[g] = _

    # 종목 레코드 조립
    stocks = []
    for e in entries:
        key = ekey(e)
        if key not in scored_T:
            continue
        r = cur[key]
        sc = scored_T[key]
        pv = scored_prev.get(key) or {}
        close = float(r["close"])
        atr_pct = r.get("atr_pct")
        atr_pct = float(atr_pct) if (atr_pct is not None and math.isfinite(float(atr_pct))) else 0.02
        band = _clip(2.0 * atr_pct, 0.02, 0.12)
        exit_line = close * (1.0 - band)
        upper_line = close * (1.0 + band)
        low20 = float(r["low20"]) if r.get("low20") is not None and math.isfinite(float(r["low20"])) else close
        bbl = r.get("bb_lower")
        bbl = float(bbl) if (bbl is not None and math.isfinite(float(bbl))) else low20
        if bbl <= 0:  # 분할·데이터 이상으로 볼린저 하단이 0 이하이면 20일 최저가로 대체
            bbl = low20
        sup_lo, sup_hi = min(low20, bbl), max(low20, bbl)
        sup_avg = (sup_lo + sup_hi) / 2.0
        m = metas.get(key) or {}
        scur = ecur(e)
        sdec = 0 if scur == "KRW" else 2
        sup_lo_r, sup_hi_r = _round_price(sup_lo, sdec), _round_price(sup_hi, sdec)
        exit_r = _round_price(exit_line, sdec)
        # 지지 참고대 하단이 이탈선보다 아래/같으면 → 이탈선을 지지 참고대 하단 × (1 − band)로 내린다.
        # 반올림 경계에서도 하방 이탈(range.low) < 지지 참고대 하단(support_low)을 보장한다.
        if sup_lo_r is not None and exit_r is not None and exit_r >= sup_lo_r:
            step = 1.0 if not sdec else 10.0 ** (-sdec)
            exit_r = _round_price(sup_lo_r * (1.0 - band), sdec)
            if exit_r >= sup_lo_r:
                exit_r = _round_price(sup_lo_r - step, sdec)
        upper_r = _round_price(upper_line, sdec)
        acur = None
        if market == "US":
            fee = m.get("netExpenseRatio"); dy = m.get("dividendYield"); aum = m.get("totalAssets"); acur = "USD"
        elif market == "KR":
            nv = m.get("naver") or {}
            fee = nv.get("totalFee"); dy = nv.get("dividendYieldTtm"); aum = _parse_aum_krw(nv.get("marketValue")); acur = "KRW"
        else:
            fee = m.get("fee"); dy = m.get("dividend_yield"); aum = m.get("aum"); acur = m.get("aum_currency")
        flags = {
            "leveraged": e["group"] in U.LEVERAGE_GROUPS,
            "bond": e["group"] in U.BOND_GROUPS,
            "commodity": e["group"] in U.COMMODITY_GROUPS,
            "capped": sc["capped"],
        }
        badges = []
        if flags["bond"]:
            badges.append("bond_relative")
        if flags["commodity"]:
            badges.append("commodity_risk")
        if flags["leveraged"]:
            badges.append("leverage_risk")
            badges.append("leverage_cap")
        if sc["capped"]:
            badges.append("captured")
        prev_obj = None
        if pv:
            pd_date = prev_dates[-1] if prev_dates else ""
            prev_obj = {
                "date": pd_date, "grade": pv["grade"], "score": pv["score"],
                "delta": round(sc["score"] - pv["score"], 1),
                "grade_changed": pv["grade"] != sc["grade"],
            }
        rec = {
            "ticker": key, "market": market, "name": e["name"], "group": e["group"], "cat": e["cat"],
            "currency": scur, "decimals": sdec, "aum_currency": acur,
            "base_date": str(r["date"]), "prev_date": prev_obj["date"] if prev_obj else "",
            "close": _round_price(close, sdec), "prev_close": _round_price(r.get("prev_close"), sdec),
            "change": _round_price(close - float(r["prev_close"]), sdec) if r.get("prev_close") is not None else None,
            "change_pct": _r(r.get("change_pct"), 2),
            "grade": sc["grade"], "score": sc["score"], "grade_raw": sc["grade_raw"], "capped": sc["capped"],
            "prev": prev_obj, "grade_changed": bool(prev_obj and prev_obj["grade_changed"]),
            "expense_ratio": _r(fee, 4), "dividend_yield": _r(dy, 2),
            "aum": aum, "aum_text": (m.get("naver") or {}).get("marketValue") if market == "KR" else None,
            "v8": {"score": round(sc["tf"], 2), "base": round(sc["base"], 2), "penalty": sc["penalty"],
                   "zbar": round(sc["zbar"], 3), "z": {k: (round(v, 3) if v is not None else None) for k, v in sc["z"].items()},
                   "features": {k: _r(v, 4) for k, v in sc["features"].items()},
                   "features_adj": {k: _r(v, 4) for k, v in sc["features_adj"].items()},
                   "vol_medians": {k: _r(v, 4) for k, v in sc["vol_medians"].items()},
                   "subs": sc["subs"]},
            "aux": sc["aux"], "unified": sc["unified"],
            "levels": {
                "support_min": sup_lo_r, "support_max": sup_hi_r,
                "support_avg": _round_price(sup_avg, sdec),
                "resistance": upper_r, "exit": exit_r,
                "band_pct": round(band * 100.0, 2),
            },
            "range": {
                "low": exit_r, "high": upper_r,
                "band_pct": round(band * 100.0, 2),
                "support_low": sup_lo_r, "support_high": sup_hi_r,
                "support_avg": _round_price(sup_avg, sdec), "now": _round_price(close, sdec),
                "low20": _round_price(low20, sdec), "bb_lower": _round_price(bbl, sdec),
            },
            "indicators": {
                "rsi": _r(r.get("rsi"), 1), "atr": _r(r.get("atr"), 4 if market == "US" else 2), "atr_pct": _r(r.get("atr_pct") * 100.0 if r.get("atr_pct") is not None else None, 2),
                "ma5": _round_price(r.get("ma5"), sdec), "ma20": _round_price(r.get("ma20"), sdec),
                "ma50": _round_price(r.get("ma50"), sdec), "ma60": _round_price(r.get("ma60"), sdec),
                "ma120": _round_price(r.get("ma120"), sdec), "ma200": _round_price(r.get("ma200"), sdec),
                "vol_ratio": _r(r.get("vol_ratio"), 2),
                "bb_mid": _round_price(r.get("bb_mid"), sdec), "bb_lower": _round_price(bbl, sdec), "bb_upper": _round_price(r.get("bb_upper"), sdec),
                "high60": _round_price(r.get("high60"), sdec), "low20": _round_price(low20, sdec),
                "high20": _round_price(r.get("high20"), sdec),
                "low250": _round_price(r.get("low250"), sdec), "high250": _round_price(r.get("high250"), sdec),
                "drawdown_60": _r((close / float(r["high60"]) - 1.0) * 100.0 if r.get("high60") else None, 2),
            },
            "history_days": int(r.get("nhist") or 0),
            "flags": flags, "badges": badges,
            "benchmark": bench_map[e["group"]],
        }
        stocks.append(rec)

    # 정렬: 점수 내림차순 → AUM 내림차순 → 티커
    stocks.sort(key=lambda s: (-(s["score"] or 0), -(s["aum"] or 0), s["ticker"]))
    for i, s in enumerate(stocks, 1):
        s["rank"] = i

    # 등급 분포·변동
    dist = {"S": 0, "A": 0, "B": 0, "C": 0}
    for s in stocks:
        dist[s["grade"]] = dist.get(s["grade"], 0) + 1
    movers = []
    for s in stocks:
        pv = s.get("prev")
        if pv and pv["grade"] != s["grade"]:
            movers.append({
                "ticker": s["ticker"], "name": s["name"], "group": s["group"],
                "prev_tier": pv["grade"], "tier": s["grade"],
                "direction": "up" if U.GRADE_RANK[s["grade"]] < U.GRADE_RANK[pv["grade"]] else "down",
                "prev_score": pv["score"], "score": s["score"], "score_delta": pv["delta"], "group": s["group"],
            })
    movers.sort(key=lambda m: (-abs(m.get("score_delta") or 0), m["ticker"]))

    # 지수 요약 (v8 추세 3지표 등급 — 본 사이트 지수와 동일 규칙)
    indices = []
    idx_defs = info["indices"]
    for ix in idx_defs:
        fr = frames.get(ix["symbol"])
        if fr is None or len(fr) < 60:
            continue
        rr = fr.iloc[-1]
        closes = fr["close"].tolist(); highs = fr["high"].tolist(); lows = fr["low"].tolist()
        n = len(closes); close = closes[-1]
        ma50 = sum(closes[-50:]) / 50.0 if n >= 50 else None
        ma200 = sum(closes[-200:]) / 200.0 if n >= 200 else None
        abv = 1.0 if (ma200 is not None and close > ma200) else 0.0
        a50 = 1.0 if (ma50 is not None and ma200 is not None and ma50 > ma200) else 0.0
        w = min(n, 250)
        hh = max(highs[-w:]); ll = min(lows[-w:])
        pos = (close - ll) / (hh - ll) * 100.0 if hh > ll else 50.0
        v8 = cfg["v8"]; st = v8["z_stats"]["default"]
        k = float(v8.get("k", 2.2)); clipv = float(v8.get("clip", 2.5)); pen_pts = float(v8.get("penalty", 8.0))
        zs = {}
        for f, xv in (("abv200", abv), ("pos250", pos), ("a50", a50)):
            mu, sd = st[f]
            zs[f] = max(-clipv, min(clipv, (xv - float(mu)) / float(sd))) if sd else 0.0
        zbar = sum(zs.values()) / 3.0
        base = 100.0 / (1.0 + math.exp(-zbar * k))
        penalty = pen_pts if (abv == 0.0 and 30.0 <= pos < 60.0) else 0.0
        sc_ix = max(0.0, min(100.0, base - penalty))
        th = v8["thresholds"]["default"]
        g_ix = "S" if sc_ix >= th["S"] else "A" if sc_ix >= th["A"] else "B" if sc_ix >= th["B"] else "C"
        indices.append({
            "symbol": ix["symbol"], "name": ix["name"], "name_ko": ix.get("name_ko") or ix["name"],
            "date": str(rr["date"]), "close": _r(rr["close"], 2), "change_pct": _r(rr.get("change_pct"), 2),
            "grade": g_ix, "score": round(sc_ix, 1), "abv200": int(abv), "a50": int(a50), "pos250": round(pos, 1),
            "ma50": _r(ma50, 2), "ma200": _r(ma200, 2),
        })

    group_counts = {g: sum(1 for s in stocks if s["group"] == g) for g in info["groups"]}
    cat_counts = {}
    for s in stocks:
        cat_counts[s["cat"]] = cat_counts.get(s["cat"], 0) + 1

    meta = {
        "market": market, "name": info["name"],
        "base_date": base_date, "prev_date": prev_date,
        "generated_at": dt.datetime.now(NOW_KST).strftime("%Y-%m-%dT%H:%M:%S+09:00"),
        "generated_label": dt.datetime.now(NOW_KST).strftime("%Y-%m-%d %H:%M KST"),
        "count": len(stocks), "universe_count": len(entries),
        "distribution": dist, "group_counts": group_counts, "cat_counts": cat_counts,
        "tier_movers_count": {"up": sum(1 for m in movers if m["direction"] == "up"),
                              "down": sum(1 for m in movers if m["direction"] == "down")},
        "score_model": "etf-v8-trendflow-A-95:5", "engine_version": "v8-trendflow-1.2-etf-A",
        "horizon_days": U.HORIZON_DEFAULT, "leverage_horizon_days": U.HORIZON_LEVERAGE,
        "currency": currency,
        "avg_score": round(sum(s["score"] for s in stocks) / len(stocks), 1) if stocks else None,
    }
    meta["data_quality"] = {
        "daily_ok": len(stocks),
        "fee_ok": sum(1 for s in stocks if s.get("expense_ratio") is not None),
        "div_ok": sum(1 for s in stocks if s.get("dividend_yield") is not None),
        "aum_ok": sum(1 for s in stocks if s.get("aum")),
    }
    return {"meta": meta, "indices": indices, "stocks": stocks, "tier_movers": movers}


# ---------------------------------------------------------------------------
# 3) 검증 (--check)
# ---------------------------------------------------------------------------
def run_check(out, market):
    checks = []

    def add(name, ok, detail):
        checks.append((name, bool(ok), detail))

    m = out["meta"]; stocks = out["stocks"]
    info = U.MARKET_INFO[market]
    target = int(info["target"])
    ids = U.ids_of(market)
    got = [s["ticker"] for s in stocks]
    add(f"유니버스 완전성 ({market} {target}/{target})", len(stocks) == target and set(got) == set(ids) and len(got) == len(set(got)),
        f"{len(stocks)}/{target} · 고유 티커 {len(set(got))}")

    short = [f"{s['ticker']}({s['history_days']}일)" for s in stocks if s["history_days"] < 250 or s["indicators"].get("ma200") is None]
    add("일봉 데이터 충분(250거래일+ · 200일선 산출)", not short, f"{len(stocks) - len(short)}/{len(stocks)} 충분" + (f", 이상: {short[:5]}" if short else ""))

    no_fee = [s["ticker"] for s in stocks if s.get("expense_ratio") is None]
    no_dy = [s["ticker"] for s in stocks if s.get("dividend_yield") is None]
    if market == "US":
        src_txt = "Yahoo netExpenseRatio"; src_txt2 = "Yahoo dividendYield"
    elif market == "KR":
        src_txt = "Naver totalFee"; src_txt2 = "Naver dividendYieldTtm"
    else:
        src_txt = "config/etf_meta_global.json 보수율(src_fee 보완)"; src_txt2 = "배당률"
    if market == "IN":
        # IN은 배당률 원천 공백(Yahoo 메타 전무 · etfbees 배당 없음) → 표시 — 고정
        add(f"보수율 100% ({src_txt}) · 배당률은 원천 공백(— 표시)", not no_fee,
            f"보수율 {len(stocks) - len(no_fee)}/{len(stocks)} · 배당률 {len(stocks) - len(no_dy)}/{len(stocks)} (IN은 — 표시)")
    elif market in ("US", "KR"):
        add(f"보수율·배당률 100% ({src_txt} · {src_txt2})", not no_fee and not no_dy,
            f"보수율 {len(stocks) - len(no_fee)}/{len(stocks)} · 배당률 {len(stocks) - len(no_dy)}/{len(stocks)}" + (f", 이상: {(no_fee + no_dy)[:5]}" if (no_fee or no_dy) else ""))
    else:
        dy_ok = (len(stocks) - len(no_dy)) >= 0.8 * len(stocks)
        add(f"보수율 100% ({src_txt}) · 배당률 80%+ (원천 공백은 —)", not no_fee and dy_ok,
            f"보수율 {len(stocks) - len(no_fee)}/{len(stocks)} · 배당률 {len(stocks) - len(no_dy)}/{len(stocks)}" + (f", 보수율 이상: {no_fee[:5]}" if no_fee else ""))

    # v8 점수·등급 재계산 정합
    bad = []
    for s in stocks:
        v = s["v8"]; g = s["group"]; thr = U.GROUP_PARAMS[g]["thr"]
        z = v["z"]
        zbar = sum((z[f] if z[f] is not None else 0.0) for f in U.V8_FEATURES) / 6.0
        base = 100.0 / (1.0 + math.exp(-2.2 * zbar))
        f = v["features"]
        pos = f.get("pos250")
        pen = 8.0 if (f.get("abv200") == 0.0 and pos is not None and 30.0 <= pos < 60.0) else 0.0
        tf = max(0.0, min(100.0, base - pen))
        aux = (s["aux"]["rs"] + s["aux"]["mom"] + s["aux"]["val"]) / 3.0
        sc = round(max(0.0, min(100.0, 0.95 * tf + 0.05 * aux)), 1)
        gg = "S" if sc >= thr[0] else "A" if sc >= thr[1] else "B" if sc >= thr[2] else "C"
        if g in U.LEVERAGE_GROUPS and gg in ("S", "A"):
            gg = "B"
        if abs(sc - s["score"]) > 0.101 or gg != s["grade"]:
            bad.append((s["ticker"], sc, s["score"], gg, s["grade"]))
    add("v8 95:5 점수·등급 재계산 정합(그룹 경계 · 레버리지 B상한)", not bad, f"{len(stocks) - len(bad)}/{len(stocks)} 정상" + (f", 이상: {bad[:3]}" if bad else ""))

    # 5대 통합 막대
    ubad = []
    for s in stocks:
        un = s.get("unified") or []
        keys = [u.get("key") for u in un]
        if keys != ["trend", "flow", "rs", "mom", "val"] or abs(sum(float(u.get("weight", 0)) for u in un) - 100.0) > 0.05 \
                or any(not (0 <= float(u.get("score", -1)) <= 100) for u in un):
            ubad.append(s["ticker"])
    add("5대 통합 점수 막대(추세 47.5 · 흐름 47.5 · RS/MOM/VAL 5 · 합계 100)", not ubad, f"{len(stocks) - len(ubad)}/{len(stocks)} 정상" + (f", 이상: {ubad[:5]}" if ubad else ""))

    # 레버리지 상한
    lev_bad = [s["ticker"] for s in stocks if s["group"] in U.LEVERAGE_GROUPS and (s["grade"] in ("S", "A") or not s["flags"]["leveraged"]
                                                                                or "leverage_risk" not in s["badges"] or "leverage_cap" not in s["badges"])]
    n_lev = sum(1 for s in stocks if s["group"] in U.LEVERAGE_GROUPS)
    n_cap = sum(1 for s in stocks if s.get("capped"))
    add("레버리지·인버스 최대 B 상한 + 감쇠 경고 배지", not lev_bad, f"레버리지 {n_lev}종목 중 S·A {len(lev_bad)} · B상한 적용 {n_cap}종목" + (f", 이상: {lev_bad[:5]}" if lev_bad else ""))

    # 배지
    bbad = [s["ticker"] for s in stocks if (s["group"] in U.BOND_GROUPS) != ("bond_relative" in s["badges"])
            or (s["group"] in U.COMMODITY_GROUPS) != ("commodity_risk" in s["badges"])]
    add("자산군 배지(채권형 내 상대 등급 · 원자재 변동성 주의)", not bbad, f"채권 {sum(1 for s in stocks if s['group'] in U.BOND_GROUPS)} · 원자재 {sum(1 for s in stocks if s['group'] in U.COMMODITY_GROUPS)}" + (f", 이상: {bbad[:5]}" if bbad else ""))

    # 분포
    d = m["distribution"]
    add("등급 분포 합 = 종목 수", sum(d.values()) == len(stocks), f"S {d['S']} · A {d['A']} · B {d['B']} · C {d['C']} (합 {sum(d.values())})")

    # 등급 변동 정합
    no_prev = [s["ticker"] for s in stocks if not s.get("prev") or not s["prev"].get("grade")]
    bad_delta = [s["ticker"] for s in stocks if s.get("prev") and abs((s["score"] - s["prev"]["score"]) - s["prev"]["delta"]) > 1e-6]
    exp_movers = {(s["ticker"], s["prev"]["grade"], s["grade"]) for s in stocks if s.get("prev") and s["prev"]["grade"] != s["grade"]}
    got_movers = {(x["ticker"], x["prev_tier"], x["tier"]) for x in out["tier_movers"]}
    add("등급 변동(T-1 vs T) 산출", not no_prev and not bad_delta and exp_movers == got_movers,
        f"전일 비교 {len(stocks) - len(no_prev)}/{len(stocks)} · 변동 {len(out['tier_movers'])}종목(상향 {m['tier_movers_count']['up']}·하향 {m['tier_movers_count']['down']})" + (f", 이상: {(no_prev + bad_delta)[:5]}" if (no_prev or bad_delta) else ""))

    # 기준일 (시장 최신 거래일). 휴장·미거래로 7일 이내 이전 봉인 종목은 허용 (카드에는 종목별 기준일 표시)
    bd = m["base_date"]
    bdd = dt.date.fromisoformat(bd) if bd else None
    bad_date = []
    stale = []
    for s in stocks:
        try:
            sd = dt.date.fromisoformat(str(s["base_date"]))
        except Exception:  # noqa: BLE001
            bad_date.append(s["ticker"]); continue
        if bdd is None or sd > bdd or (bdd - sd).days > 7:
            bad_date.append(s["ticker"])
        elif sd < bdd:
            stale.append(f"{s['ticker']}({s['base_date']})")
    add(f"기준일 일치({bd} · 7일 이내 미거래 허용)", not bad_date and bool(bd),
        f"일봉 {len(stocks) - len(bad_date)}/{len(stocks)} · 최신 {len(stocks) - len(stale)}/{len(stocks)}" + (f" · 이전 봉: {stale[:5]}" if stale else ""))

    # 레인지 바 — 하방 이탈 < 지지 참고대 하단 < 현재가 < 상단 저항 순서까지 검증
    rbad = []
    for s in stocks:
        rg = s["range"]; L = s["levels"]
        if not (2.0 <= rg["band_pct"] <= 12.0 + 1e-9) or not (rg["low"] < rg["now"] < rg["high"]) or rg["support_low"] > rg["support_high"] \
                or not (rg["low"] < rg["support_low"]) or not (L["exit"] < L["support_min"]) or L["exit"] != rg["low"]:
            rbad.append(s["ticker"])
    add("레인지 바 참고선(±clip(2×ATR%, 2%, 12%) · 하방 이탈 < 지지 참고대 하단 · 20일 최저~볼린저 하단)", not rbad, f"{len(stocks) - len(rbad)}/{len(stocks)} 정상" + (f", 이상: {rbad[:5]}" if rbad else ""))

    # 지수
    ix_ok = all(i.get("grade") in "SABC" and i.get("score") is not None for i in out["indices"])
    add("지수 요약 트렌드 등급", ix_ok and len(out["indices"]) >= 1, ", ".join(f"{i['name']} {i['grade']} {i['score']}" for i in out["indices"]))

    ok = all(c[1] for c in checks)
    return ok, checks


# ---------------------------------------------------------------------------
# 4) 실행
# ---------------------------------------------------------------------------
def run_market(market, offline_dir=None, refresh=True, cfg=None, frames=None, metas=None):
    cfg = cfg or _load_cfg()
    market = market.upper()
    info = U.MARKET_INFO[market]
    ids = U.ids_of(market)
    symbols = ids if market != "KR" else [c + ".KS" for c in ids]
    idx_syms = [i["symbol"] for i in info["indices"]]
    bench = list(info["bench"].values())
    need = list(dict.fromkeys(symbols + idx_syms + bench))
    meta_map = U.market_meta(market) if market not in ("US", "KR") else {}
    pence = {t for t, m in meta_map.items() if m.get("pence")}   # GBp 시세 → GBP ×0.01
    if frames is None:
        print(f"[{market}] 일봉 {len(need)}심볼 다운로드…", flush=True)
        raw = fetch_daily(need, offline_dir=offline_dir)
        frames = {}
        for sym, df in raw.items():
            if len(df) < 30:
                continue
            df = _fix_stray_rows(df)
            if sym in pence:
                df = df.copy()
                for col in ("open", "high", "low", "close", "adj_close"):
                    if col in df.columns:
                        df[col] = df[col].astype(float) * 0.01
            if market == "KR" and sym.endswith(".KS") and not sym.startswith("^"):
                frames[sym[:-3]] = build_frame(df)
            else:
                frames[sym] = build_frame(df)
        # 벤치마크(US 종목 심볼 포함)는 원 심볼 키로도 접근 가능해야 함
        if market == "US":
            for sym, df in raw.items():
                if sym not in frames:
                    frames[sym] = build_frame(df)
    # KR 장중(15:35 KST 이전)에는 당일 미확정 봉을 제외하고 직전 확정 종가를 기준일로 쓴다
    if market == "KR":
        frames = trim_intraday_kr(frames)
    if metas is None:
        metas = load_metadata(market, offline_dir=offline_dir, refresh=refresh)
        # metas 키: US ticker / KR code / 7개국 ticker
    return compute_market(market, frames, metas, cfg)


def save_market(out, market):
    os.makedirs(OUT_DIR, exist_ok=True)
    p = os.path.join(OUT_DIR, f"{market.lower()}_latest.json")
    payload = json.dumps(out, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    with open(p, "w", encoding="utf-8") as f:
        f.write(payload)
    return p


def print_summary(out):
    m = out["meta"]
    print(f"\n[Stocktier ETF] {m['name']} · {m['base_date']} · {m['count']}종목 · 평균 {m['avg_score']}점")
    for ix in out["indices"]:
        print(f"  {ix['name']}: {ix['close']:,.2f} ({ix['change_pct']:+.2f}%)  [{ix['grade']} {ix['score']}점 · 200일선 {ix['abv200']} · 범위 {ix['pos250']} · 50>200 {ix['a50']}]")
    d = m["distribution"]
    print(f"  등급 분포: S {d['S']} · A {d['A']} · B {d['B']} · C {d['C']}")
    print("  상위 12종목:")
    for s in out["stocks"][:12]:
        print(f"   {s['rank']:3d}. [{s['grade']}] {s['ticker']:<8} {s['name'][:28]:<28} {s['score']:>5}점  ({s['group']})  {s['close']} {s['change_pct']:+.2f}%")
    mv = out["tier_movers"]
    print(f"  등급 변동(T-1→T): {len(mv)}종목 (상향 {m['tier_movers_count']['up']} · 하향 {m['tier_movers_count']['down']})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--market", default="all", choices=[m.lower() for m in U.ACTIVE_MARKETS] + ["all"])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--offline-dir", default=None, help="개발용: 기존 CSV 캐시 폴더 사용")
    ap.add_argument("--no-refresh", action="store_true", help="메타 재조회 없이 캐시 사용")
    args = ap.parse_args()

    cfg = _load_cfg()
    targets = [m.lower() for m in U.ACTIVE_MARKETS] if args.market == "all" else [args.market]
    all_ok = True
    outs = {}
    for mk in targets:
        out = run_market(mk, offline_dir=args.offline_dir, refresh=not args.no_refresh, cfg=cfg)
        p = save_market(out, mk.upper())
        print_summary(out)
        print(f"  저장: {os.path.relpath(p, os.path.dirname(ROOT))} ({os.path.getsize(p) / 1024:.0f} KB)")
        outs[mk] = out
    if args.check:
        for mk in targets:
            ok, checks = run_check(outs[mk], mk.upper())
            print(f"\n=== --check 자동 검증 [{mk.upper()} ETF] ===")
            for name, passed, detail in checks:
                print(f"  [{'PASS' if passed else 'FAIL'}] {name}: {detail}")
            print(f"  결과: {'ALL PASS' if ok else 'FAIL'}")
            all_ok &= ok
        if not all_ok:
            sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
