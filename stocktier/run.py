#!/usr/bin/env python3
"""스톡티어 글로벌(Stocktier Global) — KR 80 + US 181 + JP 50 + HK 50 데일리 파이프라인.

사용법:
    python3 stocktier/run.py --market kr --check     # 한국 80종목 스코어링 + 검증 + 글로벌 빌드
    python3 stocktier/run.py --market us --check     # 미국 181종목/ETF 스코어링 + 검증 + 글로벌 빌드
    python3 stocktier/run.py --market jp --check     # 일본 50종목 스코어링 + 검증 + 글로벌 빌드
    python3 stocktier/run.py --market hk --check     # 홍콩/중국 50종목 스코어링 + 검증 + 글로벌 빌드
    python3 stocktier/run.py --market all --check    # 한국 + 미국 + 일본 + 홍콩/중국 전체

산출물:
    stocktier/site/data/kr_latest.json
    stocktier/site/data/us_latest.json
    stocktier/site/data/jp_latest.json
    stocktier/site/data/hk_latest.json
    stocktier/site/data/global_latest.json   (KR + US + JP + HK + 등급 변동 통합)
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
import i18n_ja_zh  # noqa: E402

SERVICE = "스톡티어 글로벌 (Stocktier Global)"
SERVICE_EN = "Stocktier Global"
SITE = "stocktierglobal.com"
DISCLAIMER = ("본 페이지는 공개 시세 기반 정량 계산 참고치이며 매매 추천·투자 자문이 아닙니다. "
              "최종 판단과 책임은 투자자 본인에게 있습니다.")
DISCLAIMER_EN = ("Reference figures are quantitative calculations from public market data, not investment advice or a recommendation. "
                 "Final decisions and responsibility rest with the investor.")
DISCLAIMER_LEV = ("레버리지·인버스 ETF는 일간 수익률 추종 상품으로 변동성 감쇠(복리/일할) 위험이 있으며 장기 보유에 부적합할 수 있음.")
DISCLAIMER_LEV_EN = ("Leveraged/inverse ETFs track daily returns: volatility decay (daily compounding) risk may make them unsuitable for long-term holding.")
DISCLAIMER_JA = "本ページは公開相場に基づく定量的な計算の参考値であり、売買推奨・投資助言ではありません。最終判断と責任は投資家ご本人にあります。"
DISCLAIMER_ZH = "本页面为基于公开行情的量化计算参考值，不构成买卖推荐或投资建议。最终判断与责任由投资者本人承担。"
DISCLAIMER_LEV_JA = "レバレッジ・インバースETFは日次リターン追随型の商品で、ボラティリティ減衰（複利・日割り）リスクがあり、長期保有に不向きな場合があります。"
DISCLAIMER_LEV_ZH = "杠杆/反向ETF为每日收益追踪产品，存在波动损耗（复利/按日）风险，可能不适合长期持有。"

REGION = {"US": ("미국", "US", "米国", "美国"), "JP": ("일본", "Japan", "日本", "日本"), "HK": ("홍콩/중국", "Hong Kong/China", "香港・中国", "香港/中国")}
DECIMALS = {"KRW": 0, "JPY": 0, "USD": 2, "HKD": 2}
TZ_TEXT = {"US": ("(ET)", "ET", "米国東部時間", "美东时间"), "JP": ("(JST)", "JST", "日本時間", "日本时间"), "HK": ("(HKT)", "HKT", "香港時間", "香港时间")}

DATA_NOTE = {
    "US": {
        "ko": "미국 정규장(ET) 종가 기준 · 지수는 S&P 500·NASDAQ·DOW 일봉 종가. 미국 주식 수급은 일별 투자자별 순매수 데이터가 제한되어 거래대금·자금유입(5일 추세)으로 대체. ETF는 4축 배점, 레버리지·인버스는 최대 B등급·이탈폭 상한·감쇠 경고 적용.",
        "en": "US regular-session (ET) closes; indices are S&P 500, NASDAQ and DOW daily closes. For US stocks, investor-level net flow is limited so trading value and 5-day fund-flow trend are used instead. ETFs use the 4-axis model; leveraged/inverse ETFs are capped at grade B with an exit-distance cap and decay warning.",
        "ja": "米国通常取引（ET）終値基準 · 指数はS&P 500・NASDAQ・DOWの日足終値。米国株の需給は投資家別の日次純買いデータが限られるため、売買代金・資金流入（5日トレンド）で代替。ETFは4軸配点、レバレッジ・インバースは上限B評価・離脱幅上限・減衰警告を適用。",
        "zh": "以美股常规交易时段（美东时间）收盘价为准 · 指数为标普500、纳斯达克、道指日线收盘。美股因缺少每日投资者分类净买入数据，改用成交额与5日资金流向趋势替代。ETF采用4轴评分，杠杆/反向ETF最高B级并适用跌幅上限与损耗警示。",
    },
    "JP": {
        "ko": "도쿄 정규장(JST) 종가 기준 · 지수는 닛케이 225 일봉 종가. 일본 주식 수급은 일별 투자자별 순매수 데이터가 제한되어 거래대금·자금유입(5일 추세)으로 대체. 5축 100점, 거래대금·자금유입 25점.",
        "en": "Tokyo regular-session (JST) closes; the index is the Nikkei 225 daily close. For Japanese stocks, investor-level net flow is limited so trading value and 5-day fund-flow trend are used instead. 5-axis 100 points with Volume & Flow 25.",
        "ja": "東京通常取引（JST）終値基準 · 指数は日経平均株価の日足終値。日本株の需給は投資家別の日次純買いデータが限られるため、売買代金・資金流入（5日トレンド）で代替。5軸100点、売買代金・資金流入25点。",
        "zh": "以东京常规交易时段（日本时间）收盘价为准 · 指数为日经225日线收盘。日本股票因缺少每日投资者分类净买入数据，改用成交额与5日资金流向趋势替代。5轴100分，成交额与资金流向占25分。",
    },
    "HK": {
        "ko": "홍콩 정규장(HKT) 종가 기준 · 지수는 항셍지수·항셍중국기업지수 일봉 종가. 중국·홍콩 주식 수급은 일별 투자자별 순매수 데이터가 제한되어 거래대금·자금유입(5일 추세)으로 대체. 반일 거래일(오전장)은 거래량을 정규장 기준으로 환산. 5축 100점, 거래대금·자금유입 25점.",
        "en": "Hong Kong regular-session (HKT) closes; indices are the Hang Seng Index and Hang Seng China Enterprises Index daily closes. For HK/China stocks, investor-level net flow is limited so trading value and 5-day fund-flow trend are used instead. Half-day sessions are normalised to full-session volume. 5-axis 100 points with Volume & Flow 25.",
        "ja": "香港通常取引（HKT）終値基準 · 指数はハンセン指数・ハンセン中国企業指数の日足終値。香港・中国株の需給は投資家別の日次純買いデータが限られるため、売買代金・資金流入（5日トレンド）で代替。半日取引日は出来高を通常取引日ベースに換算。5軸100点、売買代金・資金流入25点。",
        "zh": "以香港常规交易时段（香港时间）收盘价为准 · 指数为恒生指数与恒生中国企业指数日线收盘。香港/中国股票因缺少每日投资者分类净买入数据，改用成交额与5日资金流向趋势替代。半日市成交额已按全日基准换算。5轴100分，成交额与资金流向占25分。",
    },
    "KR": {
        "ko": "일봉 OHLCV 기준 정규장 종가 · 지수는 코스피·코스닥 지수 일봉 종가. 등급 변동(T-1)의 수급은 최근 5거래일 스냅샷에서 당일을 제외한 4거래일 기준, 밸류에이션은 최신 펀더멘털을 동일 적용.",
        "en": "Regular-session closing prices from daily OHLCV; indices are KOSPI/KOSDAQ daily closes. T-1 Volume & Flow uses 4 sessions (latest 5-day snapshot excluding T); valuation uses the latest fundamentals.",
        "ja": "日足OHLCVに基づく通常取引終値 · 指数はKOSPI・KOSDAQ指数の日足終値。格付変動（T-1）の需給は直近5営業日スナップショットから当日を除く4営業日基準、バリュエーションは最新ファンダメンタルを同様に適用。",
        "zh": "基于日线OHLCV的常规交易时段收盘价 · 指数为KOSPI、KOSDAQ指数日线收盘。等级变动（T-1）的资金供需按最近5个交易日快照中剔除当日的4个交易日计算，估值沿用最新基本面数据。",
    },
}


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
def make_entry(meta, scored, prev_scored, bars, currency="KRW", indicator_nd=1, decimals=None, region="KR"):
    ind = scored["ind"]
    det = scored["details"]
    lv = scored["levels"]
    n = len(bars)
    close = float(bars[-1]["closePrice"])
    prev_close = float(bars[-2]["closePrice"]) if n >= 2 else close
    if decimals is None:
        decimals = DECIMALS.get(currency, 2)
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

    # ---- 일본어(ja) · 중국어(zh) 문구 ----
    t = i18n_ja_zh.translate_scored(scored)
    sector_en = meta.get("sector_en") or meta.get("sector") or ""
    sector_ja, sector_zh = i18n_ja_zh.sector_tr(sector_en)
    ind_ja, ind_zh = i18n_ja_zh.industry_tr(meta.get("industry_en") or meta.get("industry"), meta.get("industry"))
    peer_ja, peer_zh = i18n_ja_zh.peer_label_tr(det["value"].get("peer_label_en"), det["value"].get("peer_label"), region)

    flow = dict(det["flow"])
    flow.update({
        "supply_state_ja": t["supply_state_ja"], "supply_state_zh": t["supply_state_zh"],
        "volume_state_ja": t["volume_state_ja"], "volume_state_zh": t["volume_state_zh"],
        "tv_state_ja": t["tv_state_ja"], "tv_state_zh": t["tv_state_zh"],
    })
    levels = dict(lv)
    levels.update({
        "support_basis_ja": t["support_basis_ja"], "support_basis_zh": t["support_basis_zh"],
        "resistance_basis_ja": t["resistance_basis_ja"], "resistance_basis_zh": t["resistance_basis_zh"],
    })
    rs = dict(det["rs"])
    rs["benchmark_label_ja"] = meta.get("benchmark_name_ja") or rs.get("benchmark_label_en")
    rs["benchmark_label_zh"] = meta.get("benchmark_name_zh") or rs.get("benchmark_label_en")
    rs["state_ja"] = t["rs_state_ja"]; rs["state_zh"] = t["rs_state_zh"]
    rs["note_ja"] = t["rs_note_ja"]; rs["note_zh"] = t["rs_note_zh"]

    entry = {
        "ticker": meta["ticker"], "name": meta["name"], "name_en": meta.get("name_en") or meta["name"],
        "name_ko": meta.get("name_ko") or meta.get("name_en") or meta["name"],
        "name_ja": meta.get("name_ja") or meta.get("name_en") or meta["name"],
        "name_zh": meta.get("name_zh") or meta.get("name_en") or meta["name"],
        "market_key": meta["market_key"], "market": meta["market"], "group": meta.get("group"),
        "kind": meta["kind"], "model": scored["model"],
        "exchange": meta.get("exchange") or meta["market"],
        "sector": meta.get("sector") or "", "sector_en": meta.get("sector_en") or meta.get("sector") or "",
        "sector_ja": sector_ja, "sector_zh": sector_zh,
        "industry": meta.get("industry") or meta.get("sector") or "",
        "industry_en": meta.get("industry_en") or meta.get("industry") or meta.get("sector_en") or "",
        "industry_ja": ind_ja, "industry_zh": ind_zh,
        "currency": currency, "decimals": decimals,
        "base_date": base_date, "prev_date": prev_date,
        "close": round(close, decimals) if decimals else int(round(close)),
        "change": round(close - prev_close, decimals) if decimals else int(round(close - prev_close)),
        "change_pct": round((close / prev_close - 1) * 100, 2) if prev_close else 0.0,
        "prev_close": round(prev_close, decimals) if decimals else int(round(prev_close)),
        "grade": scored["grade"], "score": scored["total"],
        "theme": scored["theme"], "theme_en": scored["theme_en"],
        "theme_ja": scored.get("theme_ja") or scored["theme_en"], "theme_zh": scored.get("theme_zh") or scored["theme_en"],
        "prev": prev_info,
        "grade_changed": bool(prev_info and prev_info["grade_changed"]),
        "breakdown": scored["breakdown"], "breakdown_max": scored["breakdown_max"],
        "levels": levels,
        "indicators": indicators,
        "valuation": {
            "per": det["value"]["per"], "pbr": det["value"]["pbr"], "eps": det["value"]["eps"],
            "div_yield": det["value"]["div_yield"], "cns_per": det["value"]["cns_per"],
            "industry_per": det["value"]["industry_per"], "industry_pbr": det["value"]["industry_pbr"],
            "peer_label": det["value"]["peer_label"], "peer_label_en": det["value"]["peer_label_en"],
            "peer_label_ja": peer_ja, "peer_label_zh": peer_zh,
            "basis": det["value"]["basis"], "rel_per": det["value"]["rel_per"], "rel_pbr": det["value"]["rel_pbr"],
            "rel": det["value"]["rel"], "value_state": det["value"]["state"], "value_state_en": det["value"]["state_en"],
            "value_state_ja": t["value_state_ja"], "value_state_zh": t["value_state_zh"],
        },
        "flow": flow,
        "rs": rs,
        "signals": {
            "trend": {"structure": det["trend"]["structure"],
                      "structure_state": det["trend"]["structure_state"], "structure_state_en": det["trend"]["structure_state_en"],
                      "structure_state_ja": t["structure_state_ja"], "structure_state_zh": t["structure_state_zh"],
                      "bollinger": det["trend"]["bollinger"],
                      "bollinger_state": det["trend"]["bollinger_state"], "bollinger_state_en": det["trend"]["bollinger_state_en"],
                      "bollinger_state_ja": t["bollinger_state_ja"], "bollinger_state_zh": t["bollinger_state_zh"],
                      "bullish_align": det["trend"]["bullish_align"]},
            "rs": {"state": det["rs"]["state"], "state_en": det["rs"]["state_en"],
                   "state_ja": t["rs_state_ja"], "state_zh": t["rs_state_zh"],
                   "note": det["rs"]["note"], "note_en": det["rs"]["note_en"],
                   "note_ja": t["rs_note_ja"], "note_zh": t["rs_note_zh"]},
            "flow": {"model": det["flow"]["model"],
                     "supply_state": det["flow"]["supply_state"], "supply_state_en": det["flow"]["supply_state_en"],
                     "supply_state_ja": t["supply_state_ja"], "supply_state_zh": t["supply_state_zh"],
                     "volume_state": det["flow"]["volume_state"], "volume_state_en": det["flow"]["volume_state_en"],
                     "volume_state_ja": t["volume_state_ja"], "volume_state_zh": t["volume_state_zh"],
                     "tv_state": det["flow"]["tv_state"], "tv_state_en": det["flow"]["tv_state_en"],
                     "tv_state_ja": t["tv_state_ja"], "tv_state_zh": t["tv_state_zh"],
                     "supply_score": det["flow"]["supply_score"], "volume_score": det["flow"]["volume_score"],
                     "tv_score": det["flow"]["tv_score"]},
            "momentum": {"rsi": det["momentum"]["rsi"], "state": det["momentum"]["state"], "state_en": det["momentum"]["state_en"],
                         "state_ja": t["momentum_state_ja"], "state_zh": t["momentum_state_zh"],
                         "rebound": det["momentum"]["rebound"], "note": det["momentum"]["note"], "note_en": det["momentum"]["note_en"],
                         "note_ja": t["momentum_note_ja"], "note_zh": t["momentum_note_zh"],
                         "vol_cap_applied": det["momentum"].get("vol_cap_applied", False)},
            "value": {"state": det["value"]["state"], "state_en": det["value"]["state_en"],
                      "state_ja": t["value_state_ja"], "state_zh": t["value_state_zh"]},
        },
        "phrases": phrase_lib.build_phrases(ind, scored, currency=currency, region=region,
                                           bench=(meta.get("benchmark_name_ja"), meta.get("benchmark_name_zh"))),
        "notes": scored["notes"], "notes_en": scored["notes_en"],
        "notes_ja": t["notes_ja"], "notes_zh": t["notes_zh"],
        "notices": scored["notices"], "notices_en": scored["notices_en"],
        "notices_ja": t["notices_ja"], "notices_zh": t["notices_zh"],
        "flags": scored["flags"],
        "missing": scored["missing"],
        "history_days": n,
        "market_cap": meta.get("market_cap"), "trading_value": meta.get("trading_value"),
        "market_cap_eok": meta.get("market_cap_eok"), "trading_value_eok": meta.get("trading_value_eok"),
        "benchmark": meta.get("benchmark"),
        "benchmark_name": meta.get("benchmark_name"), "benchmark_name_en": meta.get("benchmark_name_en"),
        "benchmark_name_ja": meta.get("benchmark_name_ja"), "benchmark_name_zh": meta.get("benchmark_name_zh"),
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
                "name_ko": s.get("name_ko"), "name_ja": s.get("name_ja"), "name_zh": s.get("name_zh"),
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

        en_name = names_en.get(ticker, r["name"])
        meta = {
            "ticker": ticker, "name": r["name"], "name_en": en_name,
            "name_ko": r["name"], "name_ja": en_name, "name_zh": en_name,
            "market_key": "KR", "market": mkt, "group": mkt, "kind": "stock",
            "exchange": mkt,
            "sector": '', "sector_en": '',
            "industry": industry.get("name") or "", "industry_en": scoring.kr_industry_en(industry.get("name")) or "",
            "market_cap": int(float(r["market_cap_eok"] or 0)) * 100_000_000,
            "trading_value": int(float(r["trading_value_eok"] or 0)) * 100_000_000,
            "market_cap_eok": int(float(r["market_cap_eok"] or 0)),
            "trading_value_eok": int(float(r["trading_value_eok"] or 0)),
            "benchmark": bench, "benchmark_name": bn.get("name_ko") or bn.get("name"), "benchmark_name_en": bn.get("name") or bench,
            "benchmark_name_ja": bn.get("name_en") or bn.get("name") or bench,
            "benchmark_name_zh": bn.get("name_en") or bn.get("name") or bench,
            "source": {"provider": "NAVER Finance", "basic_traded_at": basic.get("localTradedAt"),
                       "basic_market_status": basic.get("marketStatus"),
                       "deal_trend_dates": [d.get("bizdate") for d in integration.get("dealTrendInfos", [])]},
        }
        e = make_entry(meta, scored, prev_scored, bars, currency="KRW", indicator_nd=1, region="KR")
        e["industry_code"] = ic
        stocks.append(e)

    # 기준일은 설정 파일의 고정값이 아니라 실제 최신 봉 거래일을 따른다 (휴장일에는 직전 거래일 유지).
    all_dates = [s["base_date"] for s in stocks] + [i["date"] for i in indices_out]
    base_date = max(set(all_dates), key=lambda d: (all_dates.count(d), d)) if all_dates else market_cfg["base_date"]
    dn = DATA_NOTE["KR"]
    meta_out = {
        "key": "KR", "market_key": "KR", "market": market_cfg["market"],
        "name": "한국 (KR)", "name_en": "Korea (KR)", "name_ja": "韓国 (KR)", "name_zh": "韩国 (KR)",
        "market_name": market_cfg.get("name", "국내주식"), "market_name_en": "Korea Stocks",
        "market_name_ja": "韓国株", "market_name_zh": "韩国股票",
        "currency": market_cfg.get("currency", "KRW"), "currency_symbol": "₩", "decimals": 0,
        "base_date": base_date, "base_label": f"{base_date} 정규장 종가 기준",
        "base_label_en": f"As of {base_date} regular session close (KST)",
        "base_label_ja": f"{base_date} 大引け（KST）基準",
        "base_label_zh": f"截至 {base_date} 收盘（韩国时间）",
        "timezone": market_cfg.get("timezone"), "model": "five",
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "scoring_version": cfg.get("version", ""),
        "weights": cfg["weights"],
        "groups": [{"key": u["market"], "name": u["market"], "name_en": u["market"], "name_ja": u["market"], "name_zh": u["market"],
                    "expect": u["expect"], "rule": u["rule"]}
                   for u in market_cfg["universe"]],
        "universe_rules": [{"market": u["market"], "expect": u["expect"], "rule": u["rule"]} for u in market_cfg["universe"]],
        "grade_scale": grade_scale(cfg),
        "disclaimer": DISCLAIMER, "disclaimer_en": DISCLAIMER_EN, "disclaimer_ja": DISCLAIMER_JA, "disclaimer_zh": DISCLAIMER_ZH,
        "data_note": dn["ko"], "data_note_en": dn["en"], "data_note_ja": dn["ja"], "data_note_zh": dn["zh"],
    }
    return finalize_market(stocks, indices_out, meta_out, market_cfg, cfg)


# --------------------------------------------------------------------------
# 해외시장 (US · JP · HK)
# --------------------------------------------------------------------------
def build_overseas(cfg, market_cfg, key):
    """미국(US)·일본(JP)·홍콩/중국(HK) 공통 빌더 — Yahoo Finance 수집 데이터(data/raw_{market})를 사용한다."""
    rows = load_universe(market_cfg)
    raw = os.path.join(ROOT, "data", f"raw_{key.lower()}")
    peers = load_json(os.path.join(raw, "peers.json"))
    report = load_json(os.path.join(raw, "fetch_report.json"))
    overrides_path = os.path.join(ROOT, "config", "universe", f"{key.lower()}_overrides.csv")
    overrides_list = load_csv(overrides_path) if os.path.exists(overrides_path) else []
    overrides = {r["ticker"]: r for r in overrides_list}
    session = load_json(os.path.join(raw, "session.json")) if os.path.exists(os.path.join(raw, "session.json")) else {}

    currency = market_cfg.get("currency") or ("USD" if key == "US" else "JPY")
    decimals = market_cfg.get("decimals", DECIMALS.get(currency, 2))
    indicator_nd = 0 if decimals == 0 else 2
    symbol = market_cfg.get("currency_symbol") or ("$" if currency == "USD" else "")
    reg = REGION.get(key, ("미국", "US", "米国", "美国"))
    rko, ren = reg[0], reg[1]
    bench_cfg = market_cfg.get("benchmarks") or {}
    group_by_key = {g["key"]: g for g in market_cfg["groups"]}

    index_by_date = {}
    indices_out = []
    for ix in market_cfg["indices"]:
        code = ix["code"].strip("^")
        bars = load_json(os.path.join(raw, "index", f"{code}.json"))
        closes = [float(b["closePrice"]) for b in bars]
        index_by_date[ix["code"]] = {b["localDate"]: float(b["closePrice"]) for b in bars}
        close, prev = closes[-1], closes[-2]
        indices_out.append({
            "code": ix["code"], "key": ix.get("key", code),
            "name": ix.get("name_ko") or ix["name"], "name_ko": ix.get("name_ko") or ix["name"],
            "name_en": ix.get("name_en") or ix["name"],
            "name_ja": ix.get("name_ja") or ix.get("name_en") or ix["name"],
            "name_zh": ix.get("name_zh") or ix.get("name_en") or ix["name"],
            "close": round(close, 2), "change": round(close - prev, 2),
            "change_pct": round((close / prev - 1) * 100, 2) if prev else 0.0,
            "date": fmt_date(bars[-1]["localDate"]), "currency": currency,
        })
    # 벤치마크 지수 일봉 (^NDX, ^SOX, ^HSCE 등 indices 밖 벤치마크 포함)
    for code in bench_cfg:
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
        # 조기 폐장(반일 거래) 보정: 최신 거래일 정규장이 짧으면 정규장 기준으로 거래량 환산
        sess = session.get(t) or {}
        vol_factor = 1.0
        if sess.get("early_close") and sess.get("session_hours") and bars and bars[-1]["localDate"] == sess.get("date"):
            vol_factor = sess.get("volume_factor") or round((sess.get("standard_hours") or 6.5) / sess["session_hours"], 3)
            bars = copy.deepcopy(bars)
            bars[-1]["accumulatedTradingVolume"] = int(round((bars[-1].get("accumulatedTradingVolume") or 0) * vol_factor))
        bench = r["benchmark"]
        bn = bench_cfg.get(bench, {"name": bench, "name_ko": bench})
        kind = r["kind"]
        bench_name = (bn.get("name_ko") or bn.get("name") or bench, bn.get("name") or bn.get("name_en") or bench)
        us_ctx = {"fundamentals": fund, "peers": peers, "sector": fund.get("sector"),
                  "benchmark_name": bench_name, "region": (rko, ren)}
        scored = scoring.score_market(kind, bars, index_by_date[bench], cfg, us=us_ctx)
        prev_scored = None
        if len(bars) >= 22:
            prev_scored = scoring.score_market(kind, bars[:-1], index_by_date[bench], cfg, us=us_ctx)
        vol_today = int(bars[-1].get("accumulatedTradingVolume") or 0)
        tv_today = float(bars[-1]["closePrice"]) * vol_today
        kind_label = scoring_kind_label(kind, key)
        g = group_by_key.get(r["group"], {})
        en_name = r.get("name_en") or r["name"]
        meta = {
            "ticker": t, "name": r["name"], "name_en": en_name,
            "name_ko": r.get("name_ko") or r["name"],
            "name_ja": r.get("name_ja") or en_name,
            "name_zh": r.get("name_zh") or en_name,
            "market_key": key, "market": r["exchange"], "group": r["group"], "kind": kind,
            "exchange": r["exchange"] + " · " + key,
            "sector": fund.get("sector") or kind_label[0], "sector_en": fund.get("sector") or kind_label[0],
            "industry": fund.get("industry") or kind_label[1], "industry_en": fund.get("industry") or kind_label[1],
            "market_cap": fund.get("marketCap"), "trading_value": round(tv_today, 0),
            "market_cap_eok": None, "trading_value_eok": None,
            "benchmark": bench, "benchmark_name": bench_name[0], "benchmark_name_en": bench_name[1],
            "benchmark_name_ja": bn.get("name_ja") or bench_name[1], "benchmark_name_zh": bn.get("name_zh") or bench_name[1],
            "source": {"provider": "Yahoo Finance", "history_days": report["tickers"][t]["history_days"],
                       "first_date": report["tickers"][t]["first_date"], "status": report["tickers"][t]["status"],
                       "override": overrides.get(t),
                       "session_hours": sess.get("session_hours"), "volume_factor": vol_factor},
        }
        e = make_entry(meta, scored, prev_scored, bars, currency=currency, indicator_nd=indicator_nd, decimals=decimals, region=key)
        e["name_ko"] = meta["name_ko"]
        e["invert"] = (r.get("invert") == "1")
        e["group_label"] = [g.get("name_en") or r["group"], g.get("name") or r["group"],
                            g.get("name_ja") or g.get("name_en") or r["group"], g.get("name_zh") or g.get("name_en") or r["group"]]
        stocks.append(e)

    # 기준일은 실제 최신 봉 거래일을 따른다 (조기 폐장일·휴장일에도 최신 종가일 유지).
    all_dates = [s["base_date"] for s in stocks] + [i["date"] for i in indices_out]
    base_date = max(set(all_dates), key=lambda d: (all_dates.count(d), d)) if all_dates else market_cfg["base_date"]
    tz_lab, tz_code, tz_ja, tz_zh = TZ_TEXT.get(key, ("(ET)", "ET", "米国東部時間", "美东时间"))
    dn = DATA_NOTE.get(key, DATA_NOTE["US"])
    meta_out = {
        "key": key, "market_key": key, "market": market_cfg["market"],
        "name": f"{rko} ({key})", "name_en": f"{ren} ({key})",
        "name_ja": f"{reg[2]} ({key})", "name_zh": f"{reg[3]} ({key})",
        "market_name": market_cfg.get("name"), "market_name_en": market_cfg.get("name_en"),
        "market_name_ja": market_cfg.get("name_ja"), "market_name_zh": market_cfg.get("name_zh"),
        "currency": currency, "currency_symbol": symbol, "decimals": decimals,
        "base_date": base_date,
        "base_label": f"{base_date} 정규장 종가 기준 {tz_lab}",
        "base_label_en": f"As of {base_date} regular session close {tz_lab}",
        "base_label_ja": f"{base_date} 大引け（{tz_code}）基準",
        "base_label_zh": f"截至 {base_date} 收盘（{tz_zh}）",
        "timezone": market_cfg.get("timezone"), "model": "hybrid",
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "scoring_version": cfg.get("version", ""),
        "weights": cfg["weights"],
        "etf_weights": cfg["etf"]["weights"],
        "groups": [{"key": g["key"], "name": g["name"], "name_en": g.get("name_en") or g["name"],
                    "name_ja": g.get("name_ja") or g.get("name_en") or g["name"],
                    "name_zh": g.get("name_zh") or g.get("name_en") or g["name"],
                    "expect": g["expect"], "rule": g["rule"]} for g in market_cfg["groups"]],
        "universe_rules": [{"market": u["market"], "expect": u["expect"], "rule": u["rule"]} for u in market_cfg["universe"]],
        "grade_scale": grade_scale(cfg),
        "disclaimer": DISCLAIMER, "disclaimer_en": DISCLAIMER_EN, "disclaimer_ja": DISCLAIMER_JA, "disclaimer_zh": DISCLAIMER_ZH,
        "leverage_warning": DISCLAIMER_LEV, "leverage_warning_en": DISCLAIMER_LEV_EN,
        "leverage_warning_ja": DISCLAIMER_LEV_JA, "leverage_warning_zh": DISCLAIMER_LEV_ZH,
        "overrides": overrides_list,
        "data_note": dn["ko"], "data_note_en": dn["en"], "data_note_ja": dn["ja"], "data_note_zh": dn["zh"],
        "peers": peers.get("sectors", {}),
    }
    return finalize_market(stocks, indices_out, meta_out, market_cfg, cfg)


def scoring_kind_label(kind, key="US"):
    if kind == "etf":
        return ("Index / Dividend / Sector ETF", "ETF — index, dividend, sector basket")
    if kind == "lev":
        return ("Leveraged ETF", "Daily 3x leveraged ETF")
    if kind == "inv":
        return ("Inverse ETF", "Daily -3x inverse ETF")
    return ("US Stock", "US equity") if key == "US" else ("Stock", "Equity")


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
                    "theme_en": cfg["grade_theme_en"][g],
                    "theme_ja": (cfg.get("grade_theme_ja") or {}).get(g, cfg["grade_theme_en"][g]),
                    "theme_zh": (cfg.get("grade_theme_zh") or {}).get(g, cfg["grade_theme_en"][g])})
    return out


# --------------------------------------------------------------------------
# 산출물
# --------------------------------------------------------------------------
MARKET_ORDER = ["KR", "US", "JP", "HK"]


def _paths():
    site_data = os.path.join(ROOT, "site", "data")
    os.makedirs(site_data, exist_ok=True)
    out = {k: os.path.join(site_data, f"{k.lower()}_latest.json") for k in MARKET_ORDER}
    out["GLOBAL"] = os.path.join(site_data, "global_latest.json")
    return out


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
    for k in MARKET_ORDER:
        if os.path.exists(paths[k]):
            markets[k] = load_json(paths[k])
    order = [k for k in MARKET_ORDER if k in markets]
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
            "disclaimer_ja": DISCLAIMER_JA, "disclaimer_zh": DISCLAIMER_ZH,
            "leverage_warning": DISCLAIMER_LEV, "leverage_warning_en": DISCLAIMER_LEV_EN,
            "leverage_warning_ja": DISCLAIMER_LEV_JA, "leverage_warning_zh": DISCLAIMER_LEV_ZH,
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

    # 7) 4개국어(ko·en·ja·zh) 문구 완성도
    langs = ("ko", "en", "ja", "zh")
    bad_lang = [s["ticker"] for s in stocks
                if not s.get("name_en") or not s.get("name_ko") or not s.get("name_ja") or not s.get("name_zh")
                or not s.get("theme_en") or not s.get("theme_ja") or not s.get("theme_zh")
                or not all(s["phrases"].get(lg, {}).get(k, {}).get("text") for lg in langs for k in ("trend", "flow", "value", "indicators"))
                or not s["signals"]["trend"].get("structure_state_en") or not s["signals"]["trend"].get("structure_state_ja") or not s["signals"]["trend"].get("structure_state_zh")
                or not s["signals"]["rs"].get("state_en") or not s["signals"]["rs"].get("state_ja") or not s["signals"]["rs"].get("state_zh")
                or not s["valuation"].get("value_state_ja") or not s["valuation"].get("value_state_zh")]
    add("4개국어(ko·en·ja·zh) 문구 완성도", not bad_lang, f"{len(stocks) - len(bad_lang)}/{len(stocks)} 완비" +
        (f", 이상: {bad_lang[:5]}" if bad_lang else ""))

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
    if market_key in ("JP", "HK"):
        # 1년 일봉 완전성(거래정지·장기 누락 없음) + 펀더멘털 조회 안정성
        short = [f"{s['ticker']}({s['history_days']}일)" for s in stocks if s["history_days"] < 230]
        no_fund = [s["ticker"] for s in stocks if not (s.get("market_cap") and s["valuation"].get("pbr") is not None
                                                        and s["valuation"].get("eps") is not None)]
        add("1년 일봉 완전성(거래일 ≥230·거래정지 없음)", not short,
            f"{len(stocks) - len(short)}/{len(stocks)} 완전" + (f", 이상: {short[:5]}" if short else ""))
        add("펀더멘털 조회 안정(시총·PBR·EPS)", not no_fund,
            f"{len(stocks) - len(no_fund)}/{len(stocks)} 확보" + (f", 이상: {no_fund[:5]}" if no_fund else ""))
    return ok_all, checks


def fmt_price(v, currency):
    if currency == "KRW":
        return f"{v:,.0f}원"
    if currency == "JPY":
        return f"¥{v:,.0f}"
    if currency == "HKD":
        return f"HK${v:,.2f}"
    return f"${v:,.2f}"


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
        px = fmt_price(s["close"], s["currency"])
        print(f"  {s['rank']:2d}. [{s['grade']}] {s['ticker']:<9} {s['name']:<16} {s['score']:>4}점  "
              f"(추세 {b['trend']:>2}·상대 {b['rs']:>2}·수급 {b['flow']:>2}·모멘텀 {b['momentum']:>2}·가치 {b['value']:>2})  "
              f"{px:>12} {s['change_pct']:+6.2f}%  {s['market']}")
    mv = out["tier_movers"]
    print(f"\n  등급 변동(T-1→T): {len(mv)}종목 (상향 {m['tier_movers_count']['up']} · 하향 {m['tier_movers_count']['down']})")
    for x in mv[:30]:
        ar = "▲" if x["direction"] == "up" else "▼"
        print(f"  {ar} {x['ticker']:<9} {x['name']:<16} {x['prev_tier']}→{x['tier']}  ({x['prev_score']}→{x['score']}, {x['score_delta']:+})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--market", default="kr", choices=["kr", "us", "jp", "hk", "all"])
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    cfg = load_yaml("config/scoring.yaml")
    targets = MARKET_ORDER if args.market == "all" else [args.market.upper()]
    outs = {}
    all_ok = True
    for key in targets:
        market_cfg = load_yaml(f"config/markets/{key.lower()}.yaml")
        out = build_kr(cfg, market_cfg) if key == "KR" else build_overseas(cfg, market_cfg, key)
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
