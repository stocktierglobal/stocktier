#!/usr/bin/env python3
"""스톡티어 글로벌(Stocktier Global) — KR 80 + US 181 데일리 파이프라인.

사용법:
    python3 stocktier/run.py --market kr --check     # 한국 80종목 스코어링 + 검증 + 글로벌 빌드
    python3 stocktier/run.py --market us --check     # 미국 181종목/ETF 스코어링 + 검증 + 글로벌 빌드
    python3 stocktier/run.py --market all --check    # 한국 + 미국 전체

산출물:
    stocktier/site/data/kr_latest.json
    stocktier/site/data/us_latest.json
    stocktier/site/data/global_latest.json   (KR + US + 등급 변동 통합)
    stocktier/site/index.html, mini-apps/stocktier/*  (build_site)
"""
from __future__ import annotations

import argparse
import copy
import csv
import json
import os
import sys
import time

import yaml

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

import phrases as phrase_lib  # noqa: E402
import scoring  # noqa: E402

SERVICE = "스톡티어 글로벌 (Stocktier Global)"
SERVICE_EN = "Stocktier Global"
SITE = "stocktierglobal.com"
DISCLAIMER = ("본 페이지는 공개 시세 기반 정량 계산 참고치이며 매매 추천·투자 자문이 아닙니다. "
              "최종 판단과 책임은 투자자 본인에게 있습니다.")
DISCLAIMER_EN = ("Reference figures are quantitative calculations from public market data, not investment advice or a recommendation. "
                 "Final decisions and responsibility rest with the investor.")
DISCLAIMER_LEV = ("레버리지·인버스 ETF는 일간 수익률 추종 상품으로 변동성 감쇠(복리/일할) 위험이 있으며 장기 보유에 부적합할 수 있음.")
DISCLAIMER_LEV_EN = ("Leveraged/inverse ETFs track daily returns: volatility decay (daily compounding) risk may make them unsuitable for long-term holding.")


def load_yaml(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_csv(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def load_universe(market_cfg):
    rows = []
    for u in market_cfg["universe"]:
        for r in load_csv(os.path.join(ROOT, u["file"])):
            r["market"] = u["market"]
            rows.append(r)
    return rows


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def fmt_date(yyyymmdd):
    s = str(yyyymmdd)
    return f"{s[0:4]}-{s[4:6]}-{s[6:8]}"


def _r(v, nd):
    if v is None:
        return None
    return round(float(v), nd)


# --------------------------------------------------------------------------
# 공통 엔트리 빌더
# --------------------------------------------------------------------------
def make_entry(meta, scored, prev_scored, bars, currency="KRW", indicator_nd=1):
    ind = scored["ind"]
    det = scored["details"]
    lv = scored["levels"]
    n = len(bars)
    close = float(bars[-1]["closePrice"])
    prev_close = float(bars[-2]["closePrice"]) if n >= 2 else close
    decimals = 0 if currency == "KRW" else 2
    base_date = fmt_date(bars[-1]["localDate"])
    prev_date = fmt_date(bars[-2]["localDate"]) if n >= 2 else base_date

    prev_info = None
    if prev_scored is not None:
        delta = round(scored["total"] - prev_scored["total"], 2)
        prev_info = {
            "date": prev_date, "grade": prev_scored["grade"], "score": prev_scored["total"],
            "delta": delta, "grade_changed": prev_scored["grade"] != scored["grade"],
        }

    indicators = {
        "ma5": _r(ind["ma5"], indicator_nd), "ma20": _r(ind["ma20"], indicator_nd),
        "ma60": _r(ind["ma60"], indicator_nd), "ma120": _r(ind["ma120"], indicator_nd),
        "bb_mid": _r(ind["bb_mid"], indicator_nd), "bb_upper": _r(ind["bb_upper"], indicator_nd),
        "bb_lower": _r(ind["bb_lower"], indicator_nd),
        "rsi": _r(ind["rsi"], 1), "atr": _r(ind["atr"], indicator_nd),
        "atr_pct": _r(ind["atr_pct"], 2), "vol_ratio": _r(ind["vol_ratio"], 3),
        "high60": _r(ind["high60"], indicator_nd), "low20": _r(ind["low20"], indicator_nd),
        "high20": _r(ind["high20"], indicator_nd),
        "drawdown_60_pct": _r(ind["drawdown_60"], 1),
        "history_days": n,
        "missing": scored["missing"],
    }

    entry = {
        "ticker": meta["ticker"], "name": meta["name"], "name_en": meta.get("name_en") or meta["name"],
        "market_key": meta["market_key"], "market": meta["market"], "group": meta.get("group"),
        "kind": meta["kind"], "model": scored["model"],
        "exchange": meta.get("exchange") or meta["market"],
        "sector": meta.get("sector") or "", "sector_en": meta.get("sector_en") or meta.get("sector") or "",
        "industry": meta.get("industry") or meta.get("sector") or "",
        "industry_en": meta.get("industry_en") or meta.get("industry") or meta.get("sector_en") or "",
        "currency": currency, "decimals": decimals,
        "base_date": base_date, "prev_date": prev_date,
        "close": round(close, decimals) if decimals else int(round(close)),
        "change": round(close - prev_close, decimals) if decimals else int(round(close - prev_close)),
        "change_pct": round((close / prev_close - 1) * 100, 2) if prev_close else 0.0,
        "prev_close": round(prev_close, decimals) if decimals else int(round(prev_close)),
        "grade": scored["grade"], "score": scored["total"],
        "theme": scored["theme"], "theme_en": scored["theme_en"],
        "prev": prev_info,
        "grade_changed": bool(prev_info and prev_info["grade_changed"]),
        "breakdown": scored["breakdown"], "breakdown_max": scored["breakdown_max"],
        "levels": lv,
        "indicators": indicators,
        "valuation": {
            "per": det["value"]["per"], "pbr": det["value"]["pbr"], "eps": det["value"]["eps"],
            "div_yield": det["value"]["div_yield"], "cns_per": det["value"]["cns_per"],
            "industry_per": det["value"]["industry_per"], "industry_pbr": det["value"]["industry_pbr"],
            "peer_label": det["value"]["peer_label"], "peer_label_en": det["value"]["peer_label_en"],
            "basis": det["value"]["basis"], "rel_per": det["value"]["rel_per"], "rel_pbr": det["value"]["rel_pbr"],
            "rel": det["value"]["rel"], "value_state": det["value"]["state"], "value_state_en": det["value"]["state_en"],
        },
        "flow": det["flow"],
        "rs": det["rs"],
        "signals": {
            "trend": {"structure": det["trend"]["structure"],
                      "structure_state": det["trend"]["structure_state"], "structure_state_en": det["trend"]["structure_state_en"],
                      "bollinger": det["trend"]["bollinger"],
                      "bollinger_state": det["trend"]["bollinger_state"], "bollinger_state_en": det["trend"]["bollinger_state_en"],
                      "bullish_align": det["trend"]["bullish_align"]},
            "rs": {"state": det["rs"]["state"], "state_en": det["rs"]["state_en"],
                   "note": det["rs"]["note"], "note_en": det["rs"]["note_en"]},
            "flow": {"model": det["flow"]["model"],
                     "supply_state": det["flow"]["supply_state"], "supply_state_en": det["flow"]["supply_state_en"],
                     "volume_state": det["flow"]["volume_state"], "volume_state_en": det["flow"]["volume_state_en"],
                     "tv_state": det["flow"]["tv_state"], "tv_state_en": det["flow"]["tv_state_en"],
                     "supply_score": det["flow"]["supply_score"], "volume_score": det["flow"]["volume_score"],
                     "tv_score": det["flow"]["tv_score"]},
            "momentum": {"rsi": det["momentum"]["rsi"], "state": det["momentum"]["state"], "state_en": det["momentum"]["state_en"],
                         "rebound": det["momentum"]["rebound"], "note": det["momentum"]["note"], "note_en": det["momentum"]["note_en"],
                         "vol_cap_applied": det["momentum"].get("vol_cap_applied", False)},
            "value": {"state": det["value"]["state"], "state_en": det["value"]["state_en"]},
        },
        "phrases": phrase_lib.build_phrases(ind, scored, currency=currency),
        "notes": scored["notes"], "notes_en": scored["notes_en"],
        "notices": scored["notices"], "notices_en": scored["notices_en"],
        "flags": scored["flags"],
        "missing": scored["missing"],
        "history_days": n,
        "market_cap": meta.get("market_cap"), "trading_value": meta.get("trading_value"),
        "market_cap_eok": meta.get("market_cap_eok"), "trading_value_eok": meta.get("trading_value_eok"),
        "benchmark": meta.get("benchmark"),
        "benchmark_name": meta.get("benchmark_name"), "benchmark_name_en": meta.get("benchmark_name_en"),
        "source": meta.get("source", {}),
    }
    return entry


def finalize_market(stocks, indices, meta, market_cfg, cfg):
    stocks.sort(key=lambda s: (-s["score"], -(s.get("market_cap") or 0), s["ticker"]))
    for i, s in enumerate(stocks, 1):
        s["rank"] = i
    dist = {"S": 0, "A": 0, "B": 0, "C": 0}
    for s in stocks:
        dist[s["grade"]] += 1
    movers = []
    for s in stocks:
        p = s.get("prev")
        if p and p["grade"] != s["grade"]:
            movers.append({
                "market_key": s["market_key"], "ticker": s["ticker"], "name": s["name"], "name_en": s["name_en"],
                "market": s["market"], "grade": s["grade"], "score": s["score"],
                "prev_grade": p["grade"], "prev_score": p["score"], "score_delta": p["delta"],
                "prev_tier": p["grade"], "tier": s["grade"],
                "direction": "up" if scoring.GRADE_RANK[s["grade"]] > scoring.GRADE_RANK[p["grade"]] else "down",
                "close": s["close"], "change_pct": s["change_pct"], "currency": s["currency"],
                "base_date": s["base_date"], "prev_date": p["date"], "kind": s["kind"],
            })
    movers.sort(key=lambda m: (0 if m["direction"] == "up" else 1, -abs(scoring.GRADE_RANK[m["tier"]] - scoring.GRADE_RANK[m["prev_tier"]]), -abs(m["score_delta"])))
    meta = dict(meta)
    meta["distribution"] = dist
    meta["count"] = len(stocks)
    meta["tier_movers_count"] = {"up": sum(1 for m in movers if m["direction"] == "up"),
                                 "down": sum(1 for m in movers if m["direction"] == "down")}
    return {"meta": meta, "indices": indices, "stocks": stocks, "tier_movers": movers}


# --------------------------------------------------------------------------
# KR
# --------------------------------------------------------------------------
def build_kr(cfg, market_cfg):
    rows = load_universe(market_cfg)
    names_en = {r["ticker"]: r["name_en"] for r in load_csv(os.path.join(ROOT, "config", "universe", "kr_names_en.csv"))}
    raw = os.path.join(ROOT, "data", "raw")

    index_series, index_by_date, indices_out = {}, {}, []
    for ix in market_cfg["indices"]:
        bars = load_json(os.path.join(raw, "index", f"{ix['code']}_day.json"))
        closes = [float(b["closePrice"]) for b in bars]
        index_by_date[ix["code"]] = {b["localDate"]: float(b["closePrice"]) for b in bars}
        close, prev = closes[-1], closes[-2]
        indices_out.append({
            "code": ix["code"], "key": ix["code"], "name": ix.get("name_ko") or ix["name"],
            "name_ko": ix.get("name_ko") or ix["name"], "name_en": ix.get("name_en") or ix["name"],
            "close": round(close, 2), "change": round(close - prev, 2),
            "change_pct": round((close / prev - 1) * 100, 2) if prev else 0.0,
            "date": fmt_date(bars[-1]["localDate"]), "currency": "KRW",
        })

    stocks = []
    for r in rows:
        ticker, mkt = r["ticker"], r["market"]
        bars = load_json(os.path.join(raw, "daily", f"{ticker}.json"))
        integration = load_json(os.path.join(raw, "integration", f"{ticker}.json"))
        basic = load_json(os.path.join(raw, "basic", f"{ticker}.json"))
        ic = integration.get("industryCode")
        ind_path = os.path.join(raw, "industry", f"{ic}.json")
        industry = load_json(ind_path) if (ic and os.path.exists(ind_path)) else {}
        bench = market_cfg["benchmark"][mkt]
        bench_names = market_cfg.get("benchmarks", {})
        bn = bench_names.get(bench, {"name": bench, "name_ko": bench})
        scored = scoring.score_market("stock", bars, index_by_date[bench], cfg,
                                      kr={"integration": integration, "industry": industry, "basic": basic})

        # T-1(직전 거래일) 평가 — 같은 엔진. 수급은 최근 스냅샷에서 당일을 제외한 4거래일 기준
        prev_scored = None
        if len(bars) >= 22:
            integration_prev = dict(integration)
            deal = integration.get("dealTrendInfos") or []
            integration_prev["dealTrendInfos"] = deal[1:6]
            prev_scored = scoring.score_market("stock", bars[:-1], index_by_date[bench], cfg,
                                               kr={"integration": integration_prev, "industry": industry, "basic": basic})

        meta = {
            "ticker": ticker, "name": r["name"], "name_en": names_en.get(ticker, r["name"]),
            "market_key": "KR", "market": mkt, "group": mkt, "kind": "stock",
            "exchange": mkt,
            "sector": '', "sector_en": '',
            "industry": industry.get("name") or "", "industry_en": industry.get("name") or "",
            "market_cap": int(float(r["market_cap_eok"] or 0)) * 100_000_000,
            "trading_value": int(float(r["trading_value_eok"] or 0)) * 100_000_000,
            "market_cap_eok": int(float(r["market_cap_eok"] or 0)),
            "trading_value_eok": int(float(r["trading_value_eok"] or 0)),
            "benchmark": bench, "benchmark_name": bn.get("name_ko") or bn.get("name"), "benchmark_name_en": bn.get("name") or bench,
            "source": {"provider": "NAVER Finance", "basic_traded_at": basic.get("localTradedAt"),
                       "basic_market_status": basic.get("marketStatus"),
                       "deal_trend_dates": [d.get("bizdate") for d in integration.get("dealTrendInfos", [])]},
        }
        e = make_entry(meta, scored, prev_scored, bars, currency="KRW", indicator_nd=1)
        e["industry_code"] = ic
        stocks.append(e)

    # 기준일은 설정 파일의 고정값이 아니라 실제 최신 봉 거래일을 따른다 (휴장일에는 직전 거래일 유지).
    all_dates = [s["base_date"] for s in stocks] + [i["date"] for i in indices_out]
    base_date = max(set(all_dates), key=lambda d: (all_dates.count(d), d)) if all_dates else market_cfg["base_date"]
    meta_out = {
        "key": "KR", "market_key": "KR", "market": market_cfg["market"],
        "name": "한국 (KR)", "name_en": "Korea (KR)",
        "market_name": market_cfg.get("name", "국내주식"), "market_name_en": "Korea Stocks",
        "currency": market_cfg.get("currency", "KRW"), "currency_symbol": "₩", "decimals": 0,
        "base_date": base_date, "base_label": f"{base_date} 정규장 종가 기준",
        "base_label_en": f"As of {base_date} regular session close (KST)",
        "timezone": market_cfg.get("timezone"), "model": "five",
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "scoring_version": cfg.get("version", ""),
        "weights": cfg["weights"],
        "groups": [{"key": u["market"], "name": u["market"], "name_en": u["market"], "expect": u["expect"], "rule": u["rule"]}
                   for u in market_cfg["universe"]],
        "universe_rules": [{"market": u["market"], "expect": u["expect"], "rule": u["rule"]} for u in market_cfg["universe"]],
        "grade_scale": grade_scale(cfg),
        "disclaimer": DISCLAIMER, "disclaimer_en": DISCLAIMER_EN,
        "data_note": "일봉 OHLCV 기준 정규장 종가 · 지수는 코스피·코스닥 지수 일봉 종가. 등급 변동(T-1)의 수급은 최근 5거래일 스냅샷에서 당일을 제외한 4거래일 기준, 밸류에이션은 최신 펀더멘털을 동일 적용.",
        "data_note_en": "Regular-session closing prices from daily OHLCV; indices are KOSPI/KOSDAQ daily closes. T-1 flow uses 4 sessions (latest 5-day snapshot excluding T); valuation uses the latest fundamentals.",
    }
    return finalize_market(stocks, indices_out, meta_out, market_cfg, cfg)


# --------------------------------------------------------------------------
# US
# --------------------------------------------------------------------------
def build_us(cfg, market_cfg):
    rows = load_universe(market_cfg)
    raw = os.path.join(ROOT, "data", "raw_us")
    peers = load_json(os.path.join(raw, "peers.json"))
    report = load_json(os.path.join(raw, "fetch_report.json"))
    overrides_path = os.path.join(ROOT, "config", "universe", "us_overrides.csv")
    overrides_list = load_csv(overrides_path) if os.path.exists(overrides_path) else []
    overrides = {r["ticker"]: r for r in overrides_list}
    session = load_json(os.path.join(raw, "session.json")) if os.path.exists(os.path.join(raw, "session.json")) else {}

    index_by_date = {}
    indices_out = []
    for ix in market_cfg["indices"]:
        code = ix["code"].strip("^")
        bars = load_json(os.path.join(raw, "index", f"{code}.json"))
        closes = [float(b["closePrice"]) for b in bars]
        index_by_date[ix["code"]] = {b["localDate"]: float(b["closePrice"]) for b in bars}
        close, prev = closes[-1], closes[-2]
        indices_out.append({
            "code": ix["code"], "key": ix["key"], "name": ix.get("name_ko") or ix["name"],
            "name_ko": ix.get("name_ko") or ix["name"], "name_en": ix["name"],
            "close": round(close, 2), "change": round(close - prev, 2),
            "change_pct": round((close / prev - 1) * 100, 2) if prev else 0.0,
            "date": fmt_date(bars[-1]["localDate"]), "currency": "USD",
        })
    # 벤치마크 지수 일봉 (^NDX, ^SOX 포함)
    for code in (market_cfg.get("benchmarks") or {}):
        if code in index_by_date:
            continue
        safe = code.strip("^")
        p = os.path.join(raw, "index", f"{safe}.json")
        if os.path.exists(p):
            bars = load_json(p)
            index_by_date[code] = {b["localDate"]: float(b["closePrice"]) for b in bars}

    stocks = []
    for r in rows:
        t = r["ticker"]
        bars = load_json(os.path.join(raw, "daily", f"{t}.json"))
        fund = load_json(os.path.join(raw, "fundamentals", f"{t}.json"))
        # 조기 폐장(반일 거래) 보정: 최신 거래일 정규장이 6시간 미만이면 6.5시간 기준으로 거래량 환산
        sess = session.get(t) or {}
        vol_factor = 1.0
        if sess.get("early_close") and sess.get("session_hours") and bars and bars[-1]["localDate"] == sess.get("date"):
            vol_factor = round(6.5 / sess["session_hours"], 3)
            bars = copy.deepcopy(bars)
            bars[-1]["accumulatedTradingVolume"] = int(round((bars[-1].get("accumulatedTradingVolume") or 0) * vol_factor))
        bench = r["benchmark"]
        bn = (market_cfg.get("benchmarks") or {}).get(bench, {"name": bench, "name_ko": bench})
        kind = r["kind"]
        scored = scoring.score_market(kind, bars, index_by_date[bench], cfg,
                                     us={"fundamentals": fund, "peers": peers, "sector": fund.get("sector"),
                                         "benchmark_name": (bn.get("name_ko") or bn.get("name"), bn.get("name") or bench)})
        prev_scored = None
        if len(bars) >= 22:
            prev_scored = scoring.score_market(kind, bars[:-1], index_by_date[bench], cfg,
                                               us={"fundamentals": fund, "peers": peers, "sector": fund.get("sector"),
                                                   "benchmark_name": (bn.get("name_ko") or bn.get("name"), bn.get("name") or bench)})
        vol_today = int(bars[-1].get("accumulatedTradingVolume") or 0)
        tv_today = float(bars[-1]["closePrice"]) * vol_today
        kind_label = scoring_kind_label(kind)
        meta = {
            "ticker": t, "name": r["name"], "name_en": r["name"],
            "market_key": "US", "market": r["exchange"], "group": r["group"], "kind": kind,
            "exchange": r["exchange"] + " · US",
            "sector": fund.get("sector") or kind_label[0], "sector_en": fund.get("sector") or kind_label[0],
            "industry": fund.get("industry") or kind_label[1], "industry_en": fund.get("industry") or kind_label[0],
            "market_cap": fund.get("marketCap"), "trading_value": round(tv_today, 0),
            "market_cap_eok": None, "trading_value_eok": None,
            "benchmark": bench, "benchmark_name": bn.get("name_ko") or bn.get("name"), "benchmark_name_en": bn.get("name") or bench,
            "source": {"provider": "Yahoo Finance", "history_days": report["tickers"][t]["history_days"],
                       "first_date": report["tickers"][t]["first_date"], "status": report["tickers"][t]["status"],
                       "override": overrides.get(t),
                       "session_hours": sess.get("session_hours"), "volume_factor": vol_factor},
        }
        e = make_entry(meta, scored, prev_scored, bars, currency="USD", indicator_nd=2)
        e["name_ko"] = r["name_ko"]
        e["invert"] = r["invert"] == "1"
        e["group_label"] = scoring_group_label(r["group"])
        stocks.append(e)

    # 기준일은 실제 최신 봉 거래일을 따른다 (미국 조기 폐장일·휴장일에도 최신 종가일 유지).
    all_dates = [s["base_date"] for s in stocks] + [i["date"] for i in indices_out]
    base_date = max(set(all_dates), key=lambda d: (all_dates.count(d), d)) if all_dates else market_cfg["base_date"]
    meta_out = {
        "key": "US", "market_key": "US", "market": market_cfg["market"],
        "name": "미국 (US)", "name_en": "United States (US)",
        "market_name": market_cfg.get("name", "미국 주식·ETF"), "market_name_en": market_cfg.get("name_en", "US Stocks & ETFs"),
        "currency": market_cfg.get("currency", "USD"), "currency_symbol": "$", "decimals": 2,
        "base_date": base_date, "base_label": f"{base_date} 정규장 종가 기준 (ET)",
        "base_label_en": f"As of {base_date} regular session close (ET)",
        "timezone": market_cfg.get("timezone"), "model": "hybrid",
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "scoring_version": cfg.get("version", ""),
        "weights": cfg["weights"],
        "etf_weights": cfg["etf"]["weights"],
        "groups": [{"key": g["key"], "name": g["name"], "name_en": g["name_en"], "expect": g["expect"], "rule": g["rule"]}
                   for g in market_cfg["groups"]],
        "universe_rules": [{"market": u["market"], "expect": u["expect"], "rule": u["rule"]} for u in market_cfg["universe"]],
        "grade_scale": grade_scale(cfg),
        "disclaimer": DISCLAIMER, "disclaimer_en": DISCLAIMER_EN,
        "leverage_warning": DISCLAIMER_LEV, "leverage_warning_en": DISCLAIMER_LEV_EN,
        "overrides": overrides_list,
        "data_note": "미국 정규장(ET) 종가 기준 · 지수는 S&P 500·NASDAQ·DOW 일봉 종가. 미국 주식 수급은 일별 투자자별 순매수 데이터가 제한되어 거래대금·자금유입(5일 추세)으로 대체. ETF는 4축 배점, 레버리지·인버스는 최대 B등급·이탈폭 상한·감쇠 경고 적용.",
        "data_note_en": "US regular-session (ET) closes; indices are S&P 500, NASDAQ and DOW daily closes. For US stocks, investor-level net flow is limited so trading value and 5-day fund-flow trend are used instead. ETFs use the 4-axis model; leveraged/inverse ETFs are capped at grade B with an exit-distance cap and decay warning.",
        "peers": peers.get("sectors", {}),
    }
    return finalize_market(stocks, indices_out, meta_out, market_cfg, cfg)


def scoring_kind_label(kind):
    if kind == "etf":
        return ("Index / Dividend / Sector ETF", "ETF — index, dividend, sector basket")
    if kind == "lev":
        return ("Leveraged ETF", "Daily 3x leveraged ETF")
    if kind == "inv":
        return ("Inverse ETF", "Daily -3x inverse ETF")
    return ("US Stock", "US equity")


def scoring_group_label(g):
    return {
        "etf": ("지수·배당·섹터 ETF", "Index · Dividend · Sector ETF"),
        "lev": ("레버리지·인버스 ETF", "Leveraged · Inverse ETF"),
        "ai": ("AI·반도체·메모리·파운드리", "AI · Semiconductors · Memory · Foundry"),
        "big": ("빅테크·플랫폼·고변동 성장주", "Big Tech · Platforms · High-Vol Growth"),
        "bal": ("균형형 섹터 주도주", "Balanced Sector Leaders"),
    }.get(g, (g, g))


def grade_scale(cfg):
    out = []
    for g in ("S", "A", "B", "C"):
        out.append({"grade": g, "min": cfg["grades"][g], "theme": cfg["grade_theme"][g],
                    "theme_en": cfg["grade_theme_en"][g]})
    return out


# --------------------------------------------------------------------------
# 산출물
# --------------------------------------------------------------------------
def _paths():
    site_data = os.path.join(ROOT, "site", "data")
    os.makedirs(site_data, exist_ok=True)
    return {
        "KR": os.path.join(site_data, "kr_latest.json"),
        "US": os.path.join(site_data, "us_latest.json"),
        "GLOBAL": os.path.join(site_data, "global_latest.json"),
    }


def write_market(out, market_key):
    paths = _paths()
    payload = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
    with open(paths[market_key], "w", encoding="utf-8") as f:
        f.write(payload)
    proc_dir = os.path.join(ROOT, "data", "processed")
    os.makedirs(proc_dir, exist_ok=True)
    with open(os.path.join(proc_dir, f"{market_key.lower()}_scored.json"), "w", encoding="utf-8") as f:
        f.write(payload)
    return paths[market_key]


def write_global(cfg):
    paths = _paths()
    markets = {}
    for k in ("KR", "US"):
        if os.path.exists(paths[k]):
            markets[k] = load_json(paths[k])
    order = [k for k in ("KR", "US") if k in markets]
    movers = []
    for k in order:
        movers.extend(markets[k].get("tier_movers", []))
    movers.sort(key=lambda m: (0 if m["direction"] == "up" else 1, -abs(scoring.GRADE_RANK[m["tier"]] - scoring.GRADE_RANK[m["prev_grade"]]), -abs(m["score_delta"])))
    g = {
        "meta": {
            "service": SERVICE, "service_en": SERVICE_EN, "site": SITE,
            "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "scoring_version": cfg.get("version", ""),
            "market_order": order,
            "markets": {k: markets[k]["meta"] for k in order},
            "disclaimer": DISCLAIMER, "disclaimer_en": DISCLAIMER_EN,
            "leverage_warning": DISCLAIMER_LEV, "leverage_warning_en": DISCLAIMER_LEV_EN,
        },
        "markets": {k: {"indices": markets[k]["indices"], "stocks": markets[k]["stocks"],
                        "tier_movers": markets[k].get("tier_movers", [])} for k in order},
        "tier_movers": movers,
    }
    with open(paths["GLOBAL"], "w", encoding="utf-8") as f:
        json.dump(g, f, ensure_ascii=False, separators=(",", ":"))
    return paths["GLOBAL"]


# --------------------------------------------------------------------------
# 검증
# --------------------------------------------------------------------------
def run_check(out, cfg, market_cfg, market_key):
    checks = []
    ok_all = True
    stocks = out["stocks"]
    base_date = out["meta"]["base_date"]
    uni = load_universe(market_cfg)

    def add(name, ok, detail):
        nonlocal ok_all
        checks.append((name, ok, detail))
        ok_all &= ok

    # 1) 종목 수 · 유니버스 일치
    expect_total = sum(u["expect"] for u in market_cfg["universe"])
    if market_key == "KR":
        uni_keys = {(u.get("market"), u["ticker"]) for u in uni}
        out_keys = {(s["market"], s["ticker"]) for s in stocks}
    else:
        uni_keys = {u["ticker"] for u in uni}
        out_keys = {s["ticker"] for s in stocks}
    uniq = len({s["ticker"] for s in stocks}) == len(stocks)
    ok = len(stocks) == expect_total == len(uni) and uni_keys == out_keys and uniq
    if market_key == "KR":
        exp = {u["market"]: u["expect"] for u in market_cfg["universe"]}
        by = {}
        for s in stocks:
            by[s["market"]] = by.get(s["market"], 0) + 1
        detail = f"KOSPI {by.get('KOSPI', 0)}/{exp.get('KOSPI')} + KOSDAQ {by.get('KOSDAQ', 0)}/{exp.get('KOSDAQ')} = {len(stocks)}"
    else:
        exp = {g["key"]: g["expect"] for g in market_cfg["groups"]}
        by = {}
        for s in stocks:
            by[s["group"]] = by.get(s["group"], 0) + 1
        detail = " · ".join(f"{k} {by.get(k, 0)}/{v}" for k, v in exp.items()) + f" = {len(stocks)}"
    add(f"종목 수 {expect_total}/{expect_total} 및 유니버스 CSV 일치", ok, detail)

    # 2) 종가 유효성
    bad = [s["ticker"] for s in stocks if not (s["close"] and s["close"] > 0)]
    add("종가 유효성(>0)", not bad, f"{len(stocks) - len(bad)}/{len(stocks)} 유효" + (f", 이상: {bad}" if bad else ""))

    # 3) 기준일 일치
    bad_date = [s["ticker"] for s in stocks if s["base_date"] != base_date]
    bad_idx = [i["code"] for i in out["indices"] if i["date"] != base_date]
    extra = ""
    ok = not bad_date and not bad_idx
    if market_key == "KR":
        bad_deal = [s["ticker"] for s in stocks if not s["source"].get("deal_trend_dates")
                    or s["source"]["deal_trend_dates"][0] != base_date.replace("-", "")]
        ok = ok and not bad_deal
        extra = f", 수급 최신일 {len(stocks) - len(bad_deal)}/{len(stocks)}"
    add(f"기준일 일치({base_date})", ok,
        f"일봉 {len(stocks) - len(bad_date)}/{len(stocks)}, 지수 {len(out['indices']) - len(bad_idx)}/{len(out['indices'])}{extra}")

    # 4) 점수·등급 정합성
    w = cfg["weights"] if market_key == "KR" else None
    bad_score = []
    for s in stocks:
        bm = s["breakdown_max"]
        sum_ok = abs(sum(s["breakdown"].values()) - s["score"]) < 1e-6
        over = any(s["breakdown"][k] > bm[k] + 1e-9 for k in s["breakdown"])
        max_total = sum(bm.values())
        if not (0 <= s["score"] <= max_total + 1e-9 and sum_ok and not over and s["grade"] in "SABC"):
            bad_score.append(s["ticker"])
    add("점수·등급 정합성(축 합계=총점, 축≤배점)", not bad_score, f"{len(stocks) - len(bad_score)}/{len(stocks)} 정상" +
        (f", 이상: {bad_score}" if bad_score else ""))

    # 5) 등급 분포
    d = out["meta"]["distribution"]
    add("등급 분포", True, f"S {d['S']} · A {d['A']} · B {d['B']} · C {d['C']} (합 {sum(d.values())})")

    # 6) 등급 변동(T-1 vs T)
    no_prev = [s["ticker"] for s in stocks if not s.get("prev") or not s["prev"].get("grade")]
    bad_delta = [s["ticker"] for s in stocks if s.get("prev") and abs((s["score"] - s["prev"]["score"]) - s["prev"]["delta"]) > 1e-6]
    bad_prev_date = [s["ticker"] for s in stocks if s.get("prev") and s["prev"]["date"] >= base_date]
    exp_movers = {(s["ticker"], s["prev"]["grade"], s["grade"]) for s in stocks if s.get("prev") and s["prev"]["grade"] != s["grade"]}
    got_movers = {(m["ticker"], m["prev_tier"], m["tier"]) for m in out["tier_movers"]}
    ok = not no_prev and not bad_delta and not bad_prev_date and exp_movers == got_movers
    add("등급 변동(T-1 vs T) 산출", ok,
        f"전일 점수 보유 {len(stocks) - len(no_prev)}/{len(stocks)}, 변동 {len(out['tier_movers'])}종목"
        f"(상향 {out['meta']['tier_movers_count']['up']}·하향 {out['meta']['tier_movers_count']['down']})" +
        (f", 이상: {no_prev + bad_delta + bad_prev_date}" if (no_prev or bad_delta or bad_prev_date) else ""))

    # 7) 한/영 문구 완성도
    bad_lang = [s["ticker"] for s in stocks
                if not s.get("name_en") or not s.get("theme_en")
                or not all(s["phrases"]["en"][k]["text"] and s["phrases"]["ko"][k]["text"] for k in ("trend", "flow", "value", "indicators"))
                or not s["signals"]["trend"].get("structure_state_en")
                or not s["signals"]["rs"].get("state_en")]
    add("한/영 문구 완성도", not bad_lang, f"{len(stocks) - len(bad_lang)}/{len(stocks)} 완비")

    if market_key == "US":
        lev = [s for s in stocks if s["kind"] in ("lev", "inv")]
        bad_lev = [s["ticker"] for s in lev if s["grade"] not in ("B", "C")]
        warn_ok = all(any("감쇠" in n for n in s["notices"]) for s in lev)
        add("레버리지·인버스 최대 B 상한·감쇠 경고", not bad_lev and warn_ok,
            f"대상 {len(lev)}종목 · 상한 위반 {len(bad_lev)} · 경고 문구 {sum(1 for s in lev if any('감쇠' in n for n in s['notices']))}/{len(lev)}")
        nl = [s for s in stocks if s["flags"]["new_listing"]]
        nl_ok = all(any("상장 초기" in n for n in s["notices"]) for s in nl)
        add("신규 상장 결측 보정·안내", nl_ok,
            ", ".join(f"{s['ticker']}({s['history_days']}거래일, missing={','.join(s['missing']) or '없음'})" for s in nl) or "대상 없음")
        etf = [s for s in stocks if s["model"] == "etf4"]
        etf_ok = all(s["breakdown_max"]["value"] == 0 and s["breakdown"]["value"] == 0 for s in etf)
        add("ETF 4축 배점(가치 축 제외)", etf_ok, f"4축 모델 {len(etf)}종목 · 가치 축 0/0")
        ov = os.path.join(ROOT, "config", "universe", "us_overrides.csv")
        add("overrides.csv 기록", os.path.exists(ov), f"{len(out['meta'].get('overrides', []))}행")
    return ok_all, checks


def print_summary(out, market_key):
    m = out["meta"]
    print(f"\n[{SERVICE}] {m['name']} · {m['base_label']} · {m['count']}종목")
    for ix in out["indices"]:
        print(f"  {ix['name']}: {ix['close']:,.2f} ({ix['change_pct']:+.2f}%)")
    d = m["distribution"]
    print(f"  등급 분포: S {d['S']} · A {d['A']} · B {d['B']} · C {d['C']}")
    print("\n  상위 15종목:")
    for s in out["stocks"][:15]:
        b = s["breakdown"]
        unit = "원" if s["currency"] == "KRW" else "$"
        px = f"{s['close']:,.0f}원" if s["currency"] == "KRW" else f"${s['close']:,.2f}"
        print(f"  {s['rank']:2d}. [{s['grade']}] {s['ticker']:<6} {s['name']:<16} {s['score']:>4}점  "
              f"(추세 {b['trend']:>2}·상대 {b['rs']:>2}·수급 {b['flow']:>2}·모멘텀 {b['momentum']:>2}·가치 {b['value']:>2})  "
              f"{px:>12} {s['change_pct']:+6.2f}%  {s['market']}")
    mv = out["tier_movers"]
    print(f"\n  등급 변동(T-1→T): {len(mv)}종목 (상향 {m['tier_movers_count']['up']} · 하향 {m['tier_movers_count']['down']})")
    for x in mv[:30]:
        ar = "▲" if x["direction"] == "up" else "▼"
        print(f"  {ar} {x['ticker']:<6} {x['name']:<16} {x['prev_tier']}→{x['tier']}  ({x['prev_score']}→{x['score']}, {x['score_delta']:+})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--market", default="kr", choices=["kr", "us", "all"])
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    cfg = load_yaml("config/scoring.yaml")
    targets = ["KR", "US"] if args.market == "all" else [args.market.upper()]
    outs = {}
    all_ok = True
    for key in targets:
        market_cfg = load_yaml(f"config/markets/{key.lower()}.yaml")
        out = build_kr(cfg, market_cfg) if key == "KR" else build_us(cfg, market_cfg)
        p = write_market(out, key)
        outs[key] = (out, market_cfg, p)
        print_summary(out, key)
        print(f"\n  저장: {os.path.relpath(p, os.path.dirname(ROOT))}")

    gpath = write_global(cfg)
    print(f"  저장: {os.path.relpath(gpath, os.path.dirname(ROOT))}")

    import build_site
    build_site.build(gpath)

    def run_seo():
        import build_seo
        return build_seo.build(gpath)

    if args.check:
        for key in targets:
            out, market_cfg, _ = outs[key]
            ok, checks = run_check(out, cfg, market_cfg, key)
            print(f"\n=== --check 자동 검증 [{key}] ===")
            for name, passed, detail in checks:
                print(f"  [{'PASS' if passed else 'FAIL'}] {name}: {detail}")
            print(f"  결과: {'ALL PASS' if ok else 'FAIL'}")
            all_ok &= ok
        if all_ok:
            # --check 통과 후에만 SEO 정적 페이지(sitemap·robots 포함)를 생성·검증한다.
            run_seo()
        else:
            print("\n  --check 실패로 build_seo.py 실행을 건너뜁니다.")
            sys.exit(1)
        sys.exit(0 if all_ok else 1)

    run_seo()


if __name__ == "__main__":
    main()
