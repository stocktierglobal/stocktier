#!/usr/bin/env python3
"""스톡티어 글로벌(StockTier Global) 정량 스코어링 엔진 — v6 기준.

지원 모델
  1) five  : 일반 주식 5축 100점 (추세 25 · 상대강도 25 · 수급/거래대금 25 · 모멘텀 15 · 가치 10)
  2) etf4  : 일반 ETF·레버리지/인버스 ETF 4축 100점
             (추세 30 · 기대지수 대비 상대강도 30 · 거래대금·자금유입 25 · RSI/변동성 모멘텀 15)

특수 규칙
  - 레버리지·인버스 ETF: 최대 B등급 상한, 이탈폭 상한(지지 평균 대비 -8%), 일간 수익률 감쇠 경고 문구
  - 신규 상장(120거래일 미만): 산출 불가한 장기 지표(60·120일선 등)는 오류 없이 누락 처리,
    가용 단기 지표로 환산하거나 중립(50% 수준) 처리, 안내 문구 표기
  - 모든 판정 문구는 한국어(state) + 영어(state_en) 쌍으로 제공
"""
from __future__ import annotations

import math

GRADE_RANK = {"S": 3, "A": 2, "B": 1, "C": 0}
RANK_GRADE = {3: "S", 2: "A", 1: "B", 0: "C"}

GB_LABEL = {
    "Technology": ("기술", "Technology"),
    "Communication Services": ("커뮤니케이션 서비스", "Communication Services"),
    "Consumer Cyclical": ("경기소비재", "Consumer Cyclical"),
    "Consumer Defensive": ("필수소비재", "Consumer Defensive"),
    "Financial Services": ("금융", "Financial Services"),
    "Healthcare": ("헬스케어", "Healthcare"),
    "Industrials": ("산업재", "Industrials"),
    "Energy": ("에너지", "Energy"),
    "Basic Materials": ("소재", "Basic Materials"),
    "Real Estate": ("부동산", "Real Estate"),
    "Utilities": ("유틸리티", "Utilities"),
}


def parse_num(v):
    """'5.78배', '3.27%', '31,809원' 같은 문자열에서 숫자 추출. 결측은 None."""
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).replace(",", "").replace("배", "").replace("%", "").replace("원", "").strip()
    if s in ("", "-", "N/A", "N", "n/a"):
        return None
    try:
        return float(s)
    except Exception:
        return None


def cap_grade(grade, cap):
    return RANK_GRADE[min(GRADE_RANK[grade], GRADE_RANK[cap])]


def downgrade_grade(grade):
    return RANK_GRADE[max(GRADE_RANK[grade] - 1, 0)]


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


# --------------------------------------------------------------------------
# 1) 추세·위치
# --------------------------------------------------------------------------
def _bollinger_state(ind):
    """(점수키, 판정, 판정_en) — 볼린저밴드(20,2)·거래량."""
    close, open_, bb_mid, bb_lower = ind["close"], ind["open"], ind["bb_mid"], ind["bb_lower"]
    if bb_mid is None or bb_lower is None:
        return "na", "밴드 미산출(데이터 부족) → 중립", "Not available (insufficient data) → neutral"
    above_mid = close > bb_mid
    touched_lower = bool(ind["low"] <= bb_lower or
                         (ind["n"] >= 2 and ind["lows"][-2] <= ind["bb_lower_series"][-2]))
    bull = close > open_
    vol_ratio = ind["vol_ratio"] or 0.0
    if above_mid and ind["bb_upper_expanding"]:
        return "above_mid_expanding", "중심선 위 + 상단 확장", "Above midline, upper band expanding"
    if touched_lower and bull and vol_ratio >= 1.0:
        return "lower_bounce_vol", "하단 지지 후 양봉+거래량", "Lower-band bounce with bullish candle and volume"
    if above_mid:
        return "above_mid_plain", "중심선 위(확장 없음)", "Above midline (no expansion)"
    if close < bb_lower and not bull:
        return "below_lower_bearish", "하단 이탈 후 음봉 지속", "Below lower band, bearish candle continues"
    return "below_mid_neutral", "중심선 아래·하단 위", "Below midline, above lower band"


def score_trend(ind, cfg):
    """일반 주식 추세·위치 (25 = 이평선 구조 12 + 볼린저 13)."""
    c = cfg["trend"]
    close, ma20, ma60, ma120 = ind["close"], ind["ma20"], ind["ma60"], ind["ma120"]
    has60 = ma60 is not None
    has120 = ma120 is not None
    bullish_align = bool(has120 and close > ma20 > ma60 > ma120)

    if not has60:
        # 신규 상장: 60·120일선 미산출 → 가용 단기 지표(20일선) 기준 환산
        if close >= ma20 and ind["ma20_up5"]:
            structure, sstate, sstate_en = c["structure"]["mid_up_ma20_support"], \
                "상장 초기 — 60·120일선 미산출, 20일선 우상향·지지로 환산", \
                "New listing — no 60/120-day MA; converted from rising 20-day MA support"
        elif close >= ma20:
            structure, sstate, sstate_en = 4, \
                "상장 초기 — 60·120일선 미산출, 20일선 위 기준 환산", \
                "New listing — no 60/120-day MA; converted from price above 20-day MA"
        else:
            structure, sstate, sstate_en = 0, \
                "상장 초기 — 60·120일선 미산출, 20일선 아래", \
                "New listing — no 60/120-day MA; below 20-day MA"
    elif bullish_align and ind["ma60_up5"]:
        structure, sstate, sstate_en = c["structure"]["aligned_ma60_up"], \
            "20·60·120일선 정배열 + 60일선 우상향", "Aligned 20>60>120-day MAs with 60-day MA rising"
    elif (ind["ma60_up5"] or ind["ma20_up5"]) and close >= ma20:
        structure, sstate, sstate_en = c["structure"]["mid_up_ma20_support"], \
            "중기 우상향 + 20일선 지지", "Mid-term uptrend with 20-day MA support"
    elif bullish_align:
        structure, sstate, sstate_en = c["structure"]["reverse"], \
            "정배열이지만 60일선 우상향 아님", "Aligned MAs but 60-day MA not rising"
    elif has60 and close < ma20 < ma60 and (not has120 or ma60 < ma120):
        structure, sstate, sstate_en = c["structure"]["reverse"], \
            "역배열(현재가<20일<60일" + ("<120일" if has120 else "") + ")", \
            "Bearish alignment (price<20-day<60-day" + ("<120-day" if has120 else "") + ")"
    else:
        structure, sstate, sstate_en = c["structure"]["reverse"], "이평선 혼조", "Mixed moving-average structure"

    bkey, bstate, bstate_en = _bollinger_state(ind)
    if bkey == "na":
        boll = round(c["bollinger"]["above_mid_expanding"] * 0.5)
    else:
        boll = c["bollinger"][bkey]

    detail = {
        "structure": structure, "structure_state": sstate, "structure_state_en": sstate_en,
        "bollinger": boll, "bollinger_state": bstate, "bollinger_state_en": bstate_en,
        "bullish_align": bullish_align,
    }
    return structure + boll, detail


def score_trend_etf(ind, cfg):
    """일반 ETF 추세 30 = 이평선 구조 18 + 볼린저 12."""
    c = cfg["etf"]["trend"]
    close, ma20, ma60, ma120 = ind["close"], ind["ma20"], ind["ma60"], ind["ma120"]
    has60 = ma60 is not None
    has120 = ma120 is not None
    bullish_align = bool(has120 and close > ma20 > ma60 > ma120)

    if bullish_align and ind["ma60_up5"]:
        structure, sstate, sstate_en = c["structure"]["aligned_ma60_up"], \
            "20·60·120일선 정배열 + 60일선 우상향", "Aligned 20>60>120-day MAs with 60-day MA rising"
    elif bullish_align:
        structure, sstate, sstate_en = c["structure"]["aligned"], \
            "20·60·120일선 정배열(60일선 기울기 평탄)", "Aligned 20>60>120-day MAs (60-day MA flat)"
    elif (ind["ma60_up5"] or ind["ma20_up5"]) and close >= ma20:
        structure, sstate, sstate_en = c["structure"]["mid_up_ma20_support"], \
            "중기 우상향 + 20일선 지지", "Mid-term uptrend with 20-day MA support"
    elif close >= ma20:
        structure, sstate, sstate_en = c["structure"]["above_ma20"], \
            "20일선 위(기울기 혼조)", "Above 20-day MA (mixed slope)"
    elif has60 and close < ma20 < ma60 and (not has120 or ma60 < ma120):
        structure, sstate, sstate_en = c["structure"]["reverse"], \
            "역배열(현재가<20일<60일" + ("<120일" if has120 else "") + ")", \
            "Bearish alignment (price<20-day<60-day" + ("<120-day" if has120 else "") + ")"
    else:
        structure, sstate, sstate_en = c["structure"]["reverse"], "이평선 혼조/역배열", "Mixed / bearish MA structure"

    bkey, bstate, bstate_en = _bollinger_state(ind)
    if bkey == "na":
        boll = round(c["bollinger"]["above_mid_expanding"] * 0.5)
    else:
        boll = c["bollinger"][bkey]

    return structure + boll, {
        "structure": structure, "structure_state": sstate, "structure_state_en": sstate_en,
        "bollinger": boll, "bollinger_state": bstate, "bollinger_state_en": bstate_en,
        "bullish_align": bullish_align,
    }


# --------------------------------------------------------------------------
# 2) 지수 대비 상대강도
# --------------------------------------------------------------------------
def _index_ret_on(index_by_date, stock_bars, offset_from_end, days):
    """stock_bars 의 (끝에서 offset_from_end 번째) 날짜 기준 days 거래일 지수 수익률."""
    i = len(stock_bars) - 1 - offset_from_end
    j = i - days
    if j < 0:
        return None
    d_now = stock_bars[i]["localDate"]
    d_prev = stock_bars[j]["localDate"]
    if d_now not in index_by_date or d_prev not in index_by_date:
        return None
    return index_by_date[d_now] / index_by_date[d_prev] - 1.0


def rs_max_score(cfg, model):
    return cfg["etf"]["rs"]["index_down_match"] if model == "etf4" else cfg["rs"]["index_down_stock_up"]


def score_rs(ind, stock_bars, index_by_date, cfg, model="five", invert=False, bench_label=("지수", "benchmark")):
    r = cfg["etf"]["rs"] if model == "etf4" else cfg["rs"]
    max_score = r["index_down_match"] if model == "etf4" else r["index_down_stock_up"]
    closes = ind["closes"]
    if len(closes) < 21:
        half = max_score * 0.5
        return half, {
            "ret10_pct": None, "ret20_pct": None, "idx10_pct": None, "idx20_pct": None,
            "excess10_pp": None, "excess20_pp": None, "excess_avg_pp": None,
            "state": "상장 초기로 10·20일 상대수익률 미산출 → 중립(50%)",
            "state_en": "Insufficient history for 10/20-day excess return → neutral (50%)",
            "note": "", "note_en": "", "invert": invert,
            "benchmark_label": bench_label[0], "benchmark_label_en": bench_label[1],
        }
    ret10 = closes[-1] / closes[-11] - 1.0
    ret20 = closes[-1] / closes[-21] - 1.0
    idx10 = _index_ret_on(index_by_date, stock_bars, 0, 10)
    idx20 = _index_ret_on(index_by_date, stock_bars, 0, 20)
    if idx10 is None or idx20 is None:
        half = max_score * 0.5
        return half, {
            "ret10_pct": round(ret10 * 100, 2), "ret20_pct": round(ret20 * 100, 2),
            "idx10_pct": None, "idx20_pct": None, "excess10_pp": None, "excess20_pp": None,
            "excess_avg_pp": None,
            "state": "벤치마크 지수 일봉 결측 → 상대강도 중립(50%)",
            "state_en": "Benchmark index data missing → RS neutral (50%)",
            "note": "", "note_en": "", "invert": invert,
            "benchmark_label": bench_label[0], "benchmark_label_en": bench_label[1],
        }
    # 인버스 ETF: 기초지수의 역방향을 기준으로 초과수익 계산
    eff_idx10 = -idx10 if invert else idx10
    eff_idx20 = -idx20 if invert else idx20
    ex10 = (ret10 - eff_idx10) * 100.0
    ex20 = (ret20 - eff_idx20) * 100.0
    ex = (ex10 + ex20) / 2.0

    if invert:
        if (idx20 < 0 and ret20 > 0) or (idx10 < 0 and ret10 > 0):
            score, state, state_en = max_score, "기초지수 하락 중 인버스 상승(방향 일치)", "Underlying index falling, inverse product rising (direction match)"
        elif ex >= r["outperform_threshold_pp"]:
            score, state, state_en = r["outperform_3pp"], "기초지수 역방향 대비 +3%p 이상 아웃퍼폼", "Outperforming the inverted benchmark by +3%p or more"
        elif ex <= r["underperform_threshold_pp"]:
            score, state, state_en = r["underperform"], "기초지수 역방향 대비 부진", "Underperforming the inverted benchmark"
        else:
            score, state, state_en = r["inline_2pp"], "기초지수 역방향과 ±2%p 동조", "In line with the inverted benchmark (±2%p)"
    else:
        if (idx20 < 0 and ret20 > 0) or (idx10 < 0 and ret10 > 0):
            score, state, state_en = max_score, "지수 하락 중 종목 상승", "Rising while the index falls"
        elif ex >= r["outperform_threshold_pp"]:
            score, state, state_en = r["outperform_3pp"], "+3%p 이상 아웃퍼폼", "Outperforming the index by +3%p or more"
        elif ex <= r["underperform_threshold_pp"]:
            score, state, state_en = r["underperform"], "지수보다 더 하락", "Falling more than the index"
        else:
            score, state, state_en = r["inline_2pp"], "±2%p 동조", "In line with the index (±2%p)"
    note, note_en = "", ""

    # 하루 급등은 2거래일 이상 유지 시에만 인정
    if ind["change_pct"] is not None and ind["change_pct"] >= r["surge_pct"] and score > r["surge_cap"]:
        ret10p = closes[-2] / closes[-12] - 1.0 if len(closes) >= 13 else None
        ret20p = closes[-2] / closes[-22] - 1.0 if len(closes) >= 23 else None
        idx10p = _index_ret_on(index_by_date, stock_bars, 1, 10)
        idx20p = _index_ret_on(index_by_date, stock_bars, 1, 20)
        confirmed = False
        if None not in (ret10p, ret20p, idx10p, idx20p):
            e10 = -idx10p if invert else idx10p
            e20 = -idx20p if invert else idx20p
            ex_p = ((ret10p - e10) * 100.0 + (ret20p - e20) * 100.0) / 2.0
            cond_top = (idx20p < 0 and ret20p > 0) or (idx10p < 0 and ret10p > 0)
            confirmed = (ex_p >= r["outperform_threshold_pp"]) or cond_top
        if not confirmed:
            note = f"당일 +{ind['change_pct']:.1f}% 급등(전일 기준 아웃퍼폼 미확인) → 상대강도 {r['surge_cap']}점 상한"
            note_en = f"Surged +{ind['change_pct']:.1f}% today without prior-day confirmation → RS capped at {r['surge_cap']}"
            score = r["surge_cap"]
            state += " (급등 1일차 — 2거래일 유지 확인 필요)"
            state_en += " (first-day surge — needs 2-day confirmation)"

    detail = {
        "ret10_pct": round(ret10 * 100, 2), "ret20_pct": round(ret20 * 100, 2),
        "idx10_pct": round(idx10 * 100, 2), "idx20_pct": round(idx20 * 100, 2),
        "excess10_pp": round(ex10, 2), "excess20_pp": round(ex20, 2),
        "excess_avg_pp": round(ex, 2), "state": state, "state_en": state_en,
        "note": note, "note_en": note_en, "invert": invert,
        "benchmark_label": bench_label[0], "benchmark_label_en": bench_label[1],
    }
    return score, detail


# --------------------------------------------------------------------------
# 3) 수급·거래량 (KR) / 거래대금·자금유입 (US·ETF)
# --------------------------------------------------------------------------
def score_flow_kr(ind, integration, cfg):
    """한국 주식 수급·거래량 25 = 외인·기관 순매수 15 + 거래량 10."""
    f = cfg["flow"]
    deal = integration.get("dealTrendInfos") or []
    days = deal[:5]
    both = solo = f_consec = 0
    f_sum = o_sum = i_sum = 0.0
    for d in days:
        fq = parse_num(d.get("foreignerPureBuyQuant")) or 0.0
        oq = parse_num(d.get("organPureBuyQuant")) or 0.0
        iq = parse_num(d.get("individualPureBuyQuant")) or 0.0
        f_sum += fq
        o_sum += oq
        i_sum += iq
        if fq > 0 and oq > 0:
            both += 1
        if (fq > 0) != (oq > 0):
            solo += 1
    for d in days:
        fq = parse_num(d.get("foreignerPureBuyQuant")) or 0.0
        if fq > 0:
            f_consec += 1
        else:
            break

    if both >= f["both_buy_days"]:
        supply, sstate, sstate_en = f["both_buy_score"], f"외인·기관 동반 순매수 {both}일", f"Institutional & foreign net buying on {both} of 5 days"
    elif both + solo >= f["both_buy_days"]:
        supply, sstate, sstate_en = f["single_buy_score"], f"순매수 {both + solo}일(동반 {both}일)", f"Net buying on {both + solo} of 5 days (both {both})"
    else:
        supply, sstate, sstate_en = f["net_sell_score"], "순매도 우위", "Net selling dominates"

    ratio = ind["vol_ratio"] or 0.0
    bull = ind["close"] > ind["open"]
    if ratio >= f["volume_surge_ratio"]:
        vol_score = f["volume_surge_bull_score"] if bull else f["volume_surge_bear_score"]
        vstate, vstate_en = ("급증 양봉", "Volume surge, bullish candle") if bull else ("급증 음봉(투매)", "Volume surge, bearish candle (selling)")
    elif ratio >= f["volume_mid_ratio"]:
        vol_score, vstate, vstate_en = f["volume_mid_score"], "보통 거래량", "Normal volume"
    else:
        vol_score, vstate, vstate_en = f["volume_dry_score"], "거래량 급감", "Volume drying up"

    detail = {
        "model": "kr_supply",
        "both_buy_days": both, "single_buy_days": solo, "foreign_consec_buy": f_consec,
        "foreign_net_sum": f_sum, "organ_net_sum": o_sum, "individual_net_sum": i_sum,
        "supply_state": sstate, "supply_state_en": sstate_en, "supply_score": supply,
        "volume_state": vstate, "volume_state_en": vstate_en, "volume_score": vol_score,
        "volume_ratio_pct": round(ratio * 100, 1), "n_days": len(days),
        "tv_trend_ratio_pct": None, "tv_state": "", "tv_state_en": "", "tv_score": 0,
    }
    return supply + vol_score, detail


def trading_value_trend(ind):
    """최근 5거래일 거래대금 평균 ÷ 직전 20거래일 평균 (n<25면 None)."""
    closes, vols = ind["closes"], ind["vols"]
    n = len(closes)
    if n < 25:
        return None
    tv = [closes[i] * vols[i] for i in range(n)]
    recent = sum(tv[-5:]) / 5.0
    base = sum(tv[-25:-5]) / 20.0
    if base <= 0:
        return None
    return recent / base


def score_flow_volume(ind, cfg, model="five"):
    """미국 주식·ETF 거래대금·자금유입 25 = 거래대금 급증도 15 + 5일 자금유입 추세 10."""
    f = (cfg["etf"]["flow"] if model == "etf4" else cfg["flow_volume"])
    ratio = ind["vol_ratio"] or 0.0
    bull = ind["close"] > ind["open"]
    if ratio >= f["volume_surge_ratio"]:
        if bull:
            vol_score, vstate, vstate_en = f["volume_surge_bull_score"], "거래대금 급증 양봉", "Turnover surge, bullish candle"
        else:
            vol_score, vstate, vstate_en = f["volume_surge_bear_score"], "거래대금 급증 음봉(매물 출회)", "Turnover surge, bearish candle (distribution)"
    elif ratio >= f["volume_high_ratio"]:
        vol_score, vstate, vstate_en = f["volume_high_score"], "거래대금 증가", "Turnover above average"
    elif ratio >= f["volume_mid_ratio"]:
        vol_score, vstate, vstate_en = f["volume_mid_score"], "보통 거래대금", "Normal turnover"
    else:
        vol_score, vstate, vstate_en = f["volume_dry_score"], "거래대금 급감(관심 감소)", "Turnover drying up (low interest)"

    tvt = trading_value_trend(ind)
    if tvt is None:
        tv_score = round(f["tv_strong_score"] * 0.5)
        tvs, tvs_en = "거래대금 추세 미산출(상장 초기) → 중립", "Turnover trend unavailable (new listing) → neutral"
    elif tvt >= f["tv_strong_ratio"]:
        tv_score, tvs, tvs_en = f["tv_strong_score"], f"5일 거래대금 20일 평균 대비 {tvt * 100:.0f}% — 자금 유입", f"5-day turnover {tvt * 100:.0f}% of 20-day average — inflow"
    elif tvt >= f["tv_mid_ratio"]:
        tv_score, tvs, tvs_en = f["tv_mid_score"], f"5일 거래대금 20일 평균 대비 {tvt * 100:.0f}% — 완만한 유입", f"5-day turnover {tvt * 100:.0f}% of 20-day average — mild inflow"
    elif tvt >= f["tv_weak_ratio"]:
        tv_score, tvs, tvs_en = f["tv_weak_score"], f"5일 거래대금 20일 평균 대비 {tvt * 100:.0f}% — 중립", f"5-day turnover {tvt * 100:.0f}% of 20-day average — neutral"
    else:
        tv_score, tvs, tvs_en = 0, f"5일 거래대금 20일 평균 대비 {tvt * 100:.0f}% — 자금 이탈", f"5-day turnover {tvt * 100:.0f}% of 20-day average — outflow"

    detail = {
        "model": "volume",
        "both_buy_days": None, "single_buy_days": None, "foreign_consec_buy": None,
        "foreign_net_sum": None, "organ_net_sum": None, "individual_net_sum": None,
        "supply_state": None, "supply_state_en": None, "supply_score": 0,
        "volume_state": vstate, "volume_state_en": vstate_en, "volume_score": vol_score,
        "volume_ratio_pct": round(ratio * 100, 1), "n_days": 0,
        "tv_trend_ratio_pct": round(tvt * 100, 1) if tvt is not None else None,
        "tv_state": tvs, "tv_state_en": tvs_en, "tv_score": tv_score,
    }
    return vol_score + tv_score, detail


# --------------------------------------------------------------------------
# 4) 모멘텀
# --------------------------------------------------------------------------
def score_momentum(ind, cfg, model="five"):
    m = cfg["momentum"]
    rsi = ind["rsi"]
    if rsi is None:
        half = round(m["good_score"] * 0.5)
        return half, {"rsi": None, "rebound": False, "state": "RSI 미산출(데이터 부족) → 중립",
                      "state_en": "RSI unavailable (insufficient data) → neutral", "note": "", "note_en": "", "vol_cap_applied": False}
    rs = ind["rsi_series"]
    prev_rsi = rs[-2] if len(rs) >= 2 else None
    close, prev_close = ind["close"], ind["prev_close"]

    rebound = False
    if prev_rsi is not None:
        if prev_rsi <= m["oversold"] < rsi:
            rebound = True
        recent = [x for x in rs[-6:-1] if x is not None]
        touched_os = (rsi <= m["oversold"]) or (recent and min(recent) <= m["oversold"])
        if touched_os and rsi > prev_rsi and prev_close is not None and close > prev_close:
            rebound = True

    if m["good_low"] <= rsi <= m["good_high"]:
        score, state, state_en = m["good_score"], "RSI 50~68 건전 구간", "RSI 50–68 healthy zone"
    elif rsi >= m["overheat"]:
        score, state, state_en = m["caution_score"], "RSI 75+ 과열", "RSI 75+ overheated"
    elif m["mild_high_low"] <= rsi <= m["mild_high_high"]:
        score, state, state_en = m["mild_score"], "RSI 69~74", "RSI 69–74"
    elif m["mild_low"] <= rsi <= m["mild_high"]:
        score, state, state_en = m["mild_score"], "RSI 35~49", "RSI 35–49"
    elif m["oversold"] < rsi < m["mild_low"]:
        score, state, state_en = (m["good_score"], "RSI 30 이하 탈출 반등", "Rebound off RSI ≤30") if rebound \
            else (m["caution_score"], "RSI 30~35 약세", "RSI 30–35 weak")
    else:
        score, state, state_en = (m["good_score"], "RSI 30 이하 탈출 반등", "Rebound off RSI ≤30") if rebound \
            else (m["caution_score"], "RSI 30 이하 과매도 지속", "RSI ≤30 oversold persists")

    note, note_en = "", ""
    if ind["change_pct"] is not None and ind["change_pct"] >= m["surge_pct"] and score > m["surge_cap"]:
        score = m["surge_cap"]
        note = f"당일 +{ind['change_pct']:.1f}% 급등 → 모멘텀 상한 {m['surge_cap']}"
        note_en = f"Surged +{ind['change_pct']:.1f}% today → momentum capped at {m['surge_cap']}"

    vol_cap = False
    if model == "etf4":
        em = cfg["etf"]["momentum"]
        if ind["atr_pct"] is not None and ind["atr_pct"] >= em["high_vol_atr_pct"] and score > em["high_vol_cap"]:
            score = em["high_vol_cap"]
            vol_cap = True
            note = (note + " · " if note else "") + f"ATR(14) {ind['atr_pct']:.1f}% 고변동성 → 모멘텀 상한 {em['high_vol_cap']}"
            note_en = (note_en + " · " if note_en else "") + f"ATR(14) {ind['atr_pct']:.1f}% high volatility → momentum capped at {em['high_vol_cap']}"

    detail = {"rsi": round(rsi, 1), "rebound": rebound, "state": state, "state_en": state_en,
              "note": note, "note_en": note_en, "vol_cap_applied": vol_cap}
    return score, detail


# --------------------------------------------------------------------------
# 5) 가치
# --------------------------------------------------------------------------
def score_value(per, pbr, eps, divy, cns_per, ind_per, ind_pbr, cfg, peer_label, peer_label_en, basis):
    v = cfg["value"]
    rel_per = (per / ind_per) if (per and per > 0 and ind_per) else None
    rel_pbr = (pbr / ind_pbr) if (pbr and pbr > 0 and ind_pbr) else None

    if per is None or per <= 0 or pbr is None or pbr <= 0 or (eps is not None and eps <= 0):
        score, state, state_en = v["neutral"], "적자·미산출 중립", "Neutral (loss-making / not available)"
        rel = None
    else:
        rels = [x for x in (rel_per, rel_pbr) if x is not None]
        rel = sum(rels) / len(rels) if rels else None
        if rel is None:
            score, state, state_en = v["neutral"], "데이터 없음 중립", "Neutral (no comparison data)"
        elif rel <= v["rel_undervalued"]:
            score, state, state_en = v["undervalued"], "저평가", "Undervalued"
        elif rel >= v["rel_overvalued"]:
            score, state, state_en = v["overvalued"], "고평가", "Overvalued"
        else:
            score, state, state_en = v["fair"], "보통", "Fair"
    if per is None or per <= 0:
        state_en = "Neutral (loss-making / P/E n/a)" if state.startswith("적자") else state_en

    detail = {"per": per, "pbr": pbr, "eps": eps, "div_yield": divy, "cns_per": cns_per,
              "industry_per": ind_per, "industry_pbr": ind_pbr,
              "peer_label": peer_label, "peer_label_en": peer_label_en, "basis": basis,
              "rel_per": round(rel_per, 3) if rel_per else None,
              "rel_pbr": round(rel_pbr, 3) if rel_pbr else None,
              "rel": round(rel, 3) if rel else None, "state": state, "state_en": state_en}
    return score, detail


# KR 업종명(네이버 증권 KSIC 명칭) → 영문 업종명 (영문 문구·정적 페이지의 한국어 업종명 누수 방지)
KR_INDUSTRY_EN = {
    "제약": "Pharmaceuticals",
    "생명과학도구및서비스": "Life Sciences Tools & Services",
    "화장품": "Cosmetics",
    "IT서비스": "IT Services",
    "식품": "Food Products",
    "자동차부품": "Auto Parts",
    "화학": "Chemicals",
    "자동차": "Automobiles",
    "복합기업": "Industrials Conglomerates",
    "창업투자": "Venture Capital",
    "반도체와반도체장비": "Semiconductors & Semiconductor Equipment",
    "건설": "Construction & Engineering",
    "전자장비와기기": "Electronic Equipment & Instruments",
    "전기제품": "Electrical Products",
    "우주항공과국방": "Aerospace & Defense",
    "생물공학": "Biotechnology",
    "소프트웨어": "Software",
    "건강관리기술": "Health Care Technology",
    "건축자재": "Building Materials",
    "통신장비": "Communications Equipment",
    "기계": "Machinery",
    "양방향미디어와서비스": "Interactive Media & Services",
    "은행": "Banks",
    "철강": "Steel",
    "항공사": "Airlines",
    "전기장비": "Electrical Equipment",
    "전자제품": "Consumer Electronics",
    "석유와가스": "Oil, Gas & Consumable Fuels",
    "손해보험": "Property & Casualty Insurance",
    "증권": "Capital Markets",
    "비철금속": "Nonferrous Metals",
    "상업서비스와공급품": "Commercial Services & Supplies",
    "항공화물운송과물류": "Air Freight & Logistics",
    "생명보험": "Life Insurance",
    "무선통신서비스": "Wireless Telecommunication Services",
    "다각화된통신서비스": "Diversified Telecommunication Services",
    "조선": "Shipbuilding",
}


def kr_industry_en(name):
    """KR 업종 한글 명칭 → 영문 명칭(사전에 없으면 원문 유지)."""
    if not name:
        return ""
    return KR_INDUSTRY_EN.get(name, name)


def score_value_kr(integration, industry, cfg):
    ti = {x["code"]: x["value"] for x in integration.get("totalInfos", [])}
    per = parse_num(ti.get("per"))
    pbr = parse_num(ti.get("pbr"))
    eps = parse_num(ti.get("eps"))
    divy = parse_num(ti.get("dividendYieldRatio"))
    cns_per = parse_num(ti.get("cnsPer"))
    ind_per = (industry or {}).get("per_avg")
    ind_pbr = (industry or {}).get("pbr_avg")
    ind_name = (industry or {}).get("name") or "업종"
    label = ind_name + " 업종 평균(시총 상위 15종목)"
    label_en = (kr_industry_en((industry or {}).get("name")) or "Industry") + " industry average (top 15 by market cap)"
    return score_value(per, pbr, eps, divy, cns_per, ind_per, ind_pbr, cfg, label, label_en, "kr_industry")


def score_value_us(fund, peers, sector_en, cfg, region=("미국", "US")):
    """해외 주식(US·JP·HK) 가치 축 — 섹터 시총 가중 조화평균 대비 PER·PBR 비교."""
    per = fund.get("trailingPE")
    pbr = fund.get("priceToBook")
    eps = fund.get("trailingEps")
    divy = fund.get("dividendYield")
    divy_pct = round(divy * 100, 2) if isinstance(divy, (int, float)) else None
    rko, ren = region
    sec = peers.get("sectors", {}).get(sector_en) if sector_en else None
    if sec:
        ind_per, ind_pbr = sec.get("per_avg"), sec.get("pbr_avg")
        n = len(sec.get("members") or [])
        if n >= 2:
            label = f"{GB_LABEL.get(sector_en, (sector_en, sector_en))[0]} 섹터({n}종목) 평균"
            label_en = f"{sector_en} sector average ({n} stocks)"
        else:
            label, label_en = f"{rko} 종목 전체 평균(섹터 구성 1종목)", f"{ren} universe average (single-stock sector)"
    else:
        ind_per, ind_pbr = peers.get("universe_per_avg"), peers.get("universe_pbr_avg")
        label, label_en = f"{rko} 종목 전체 평균", f"{ren} universe average"
    return score_value(per, pbr, eps, divy_pct, fund.get("forwardPE"), ind_per, ind_pbr, cfg, label, label_en, "us_sector")


# --------------------------------------------------------------------------
# 참고 가격대 (v5 5장 / v6 4장)
# --------------------------------------------------------------------------
def round_price(v, decimals=0):
    """통화 소수 자리에 맞춘 가격 반올림 (KRW·JPY·IDR 0자리, 그 외 2자리)."""
    dec = int(decimals or 0)
    if dec > 0:
        return round(float(v), dec)
    return int(round(float(v)))


def _ceil_price(v, decimals=0):
    """최소 거리·하한 보장용 올림 (소수 자리 유지)."""
    dec = int(decimals or 0)
    if dec > 0:
        q = 10 ** dec
        return math.ceil(float(v) * q - 1e-9) / q
    return math.ceil(float(v) - 1e-9)


def compute_levels(ind, grade, cfg, surge=False, leveraged=False, decimals=None):
    lv = cfg["levels"]
    close = ind["close"]
    dec = int(decimals or 0)
    atr = ind["atr"] or (close * 0.02)
    ma5, ma20, ma60 = ind["ma5"], ind["ma20"], ind["ma60"]
    bbm, bbu, bbl = ind["bb_mid"], ind["bb_upper"], ind["bb_lower"]
    high60, low20 = ind["high60"], ind["low20"]
    if ma20 is None:
        ma20 = close
    if bbm is None:
        bbm = ma20
    if bbu is None:
        bbu = close
    if bbl is None:
        bbl = min(ind["low20"] or close, close)

    # 지지대 폭을 종목 변동성(14일 ATR 비율)에 연동: 0.8×ATR/close, 최소 2.0% ~ 최대 3.5%
    band_min = lv.get("support_band_min", 0.02)
    band_max = lv.get("support_band_max", 0.035)
    band_mult = lv.get("support_band_atr_mult", 0.8)
    atr_pct = (atr / close) if close else 0.02
    band_pct = min(band_max, max(band_min, atr_pct * band_mult))

    if close >= ma20:
        sup_min = max(bbm, close - lv["support_pullback_atr"] * atr)
        sup_max = min(close, ma5 if ma5 is not None else close)
        if surge:
            sup_max = min(ma5 if ma5 is not None else close, close)
        # 지지대 폭이 band_pct를 넘지 않도록 상한을 둔다 (round_price 규칙 준수)
        sup_max = min(sup_max, round_price(sup_min * (1.0 + band_pct), dec))
        sup_max = max(sup_max, round_price(sup_min, dec))
        support_basis, support_basis_en = "20일선·볼린저 중심선 인근", "Near 20-day MA / Bollinger midline"
    else:
        # 20일선 아래: 현재가(close)를 상단으로 잡지 않고 하단 지지(볼린저 하단·20일 저점) 대비 +band_pct 폭만 잡는다
        sup_min = max(bbl, low20 if low20 is not None else close)
        sup_max = max(round_price(sup_min * (1.0 + band_pct), dec), round_price(sup_min, dec))
        support_basis, support_basis_en = "최근 20일 최저가·볼린저 하단 인근", "Near 20-day low / lower Bollinger band"
    if sup_min > sup_max:
        sup_min = sup_max
    sup_min = round_price(sup_min, dec)
    sup_max = round_price(sup_max, dec)
    if sup_min > sup_max:
        sup_min = sup_max
    sup_avg = (sup_min + sup_max) / 2.0

    raw_exit = min(sup_min, bbl) - lv["exit_atr_mult"] * atr
    raw_pct = raw_exit / sup_avg - 1.0
    clamp_min = lv["lev_exit_clamp_min"] if leveraged else lv["exit_clamp_min"]
    pct = max(clamp_min, min(lv["exit_clamp_max"], raw_pct))
    exit_capped = raw_pct < clamp_min
    exit_price = sup_avg * (1.0 + pct)
    R = sup_avg - exit_price

    # 최소 익절 거리 보장: 현재가 대비 +3.0% 이상 & 지지 평균 기준 손익비 1.0 이상
    min_gain_pct = float(lv.get("resistance_min_gain_pct", 0.03))
    floor_res = _ceil_price(max(close * (1.0 + min_gain_pct), sup_avg + 1.0 * R), dec)
    floor_basis = f"최소 +{min_gain_pct * 100:g}% 기준 상단"
    floor_basis_en = f"Min +{min_gain_pct * 100:g}% upper reference"

    if grade in ("S", "A"):
        cap_val = max(bbu, high60 if high60 is not None else bbu)
        target_raw = sup_avg + lv["resistance_sa_r"] * R
        min_target = sup_avg + lv.get("resistance_sa_min_r", 1.5) * R
        if cap_val >= target_raw:
            resistance, res_basis, res_basis_en = target_raw, f"{lv['resistance_sa_r']:.0f}R 기준 상단", f"{lv['resistance_sa_r']:.0f}R upper reference"
        elif cap_val >= min_target:
            resistance = cap_val
            if high60 is not None and high60 >= bbu:
                res_basis, res_basis_en = "60일 고점 기준", "60-day high"
            else:
                res_basis, res_basis_en = "볼린저 상단 기준", "Upper Bollinger band"
        else:
            # 60일 전고점·볼린저 상단이 1.5R도 안 될 만큼 가깝다(고점 부근·저변동성) → 1.5R 목표 사용
            resistance, res_basis, res_basis_en = min_target, f"{lv.get('resistance_sa_min_r', 1.5):.1f}R 기준 상단", f"{lv.get('resistance_sa_min_r', 1.5):.1f}R upper reference"
        if resistance < floor_res:
            if min_target >= floor_res:
                resistance, res_basis, res_basis_en = min_target, f"{lv.get('resistance_sa_min_r', 1.5):.1f}R 기준 상단", f"{lv.get('resistance_sa_min_r', 1.5):.1f}R upper reference"
            else:
                resistance, res_basis, res_basis_en = floor_res, floor_basis, floor_basis_en
    else:
        # 최소 익절 거리(floor_res)에 못 미치는 20일선·60일선은 건너뛴다 (예: 현재가 +0.05%인 20일선)
        cands = [x for x in (bbm, ma60) if x is not None and x >= floor_res]
        target_raw = sup_avg + lv["resistance_bc_r"] * R
        if cands:
            cap_val = min(cands)
            if cap_val < target_raw:
                resistance = cap_val
                res_basis, res_basis_en = ("볼린저 중심선 기준", "Bollinger midline") if cap_val == bbm else ("60일선 기준", "60-day MA")
            else:
                resistance, res_basis, res_basis_en = target_raw, f"{lv['resistance_bc_r']:.1f}R 기준 상단", f"{lv['resistance_bc_r']:.1f}R upper reference"
        else:
            resistance, res_basis, res_basis_en = target_raw, f"{lv['resistance_bc_r']:.1f}R 기준 상단", f"{lv['resistance_bc_r']:.1f}R upper reference"
        if resistance < floor_res:
            resistance, res_basis, res_basis_en = floor_res, floor_basis, floor_basis_en
    if resistance <= close:
        resistance = max(floor_res, close * (1.0 + min_gain_pct))
        res_basis, res_basis_en = floor_basis, floor_basis_en

    pct_to_res = (resistance / sup_avg - 1.0) * 100.0
    pct_to_exit = (exit_price / sup_avg - 1.0) * 100.0
    rr = (resistance - sup_avg) / (sup_avg - exit_price) if sup_avg > exit_price else -1.0
    # 화면에 표시되는 반올림 가격 기준(현재가 대비 거리·현재가 기준 손익비) — 표시 가격과 %가 서로 맞도록
    res_out, exit_out = round_price(resistance, dec), round_price(exit_price, dec)
    rr_from_close = (res_out - close) / (close - exit_out) if close > exit_out else -1.0
    return {
        "support_min": round_price(sup_min, dec), "support_max": round_price(sup_max, dec), "support_avg": round_price(sup_avg, dec),
        "support_basis": support_basis, "support_basis_en": support_basis_en,
        "resistance": res_out, "resistance_basis": res_basis, "resistance_basis_en": res_basis_en,
        "exit": exit_out, "exit_capped": bool(exit_capped),
        "exit_cap_pct": round(clamp_min * 100, 1),
        "pct_to_resistance_from_support": round(pct_to_res, 1),
        "pct_to_exit_from_support": round(pct_to_exit, 1),
        "pct_to_resistance_from_close": round((res_out / close - 1) * 100, 2),
        "pct_to_exit_from_close": round((exit_out / close - 1) * 100, 2),
        "risk_reward": round(rr, 2), "risk_reward_from_close": round(rr_from_close, 2),
        "R": round(R, dec if dec else 1),
        "support_band_pct": round(band_pct * 100, 2),
    }


# --------------------------------------------------------------------------
# 종합 평가 — v8 TrendFlow (+10% / -10% / 60일)
# --------------------------------------------------------------------------
V8_FEATURES = ("abv200", "pos250", "a50", "vr5", "tvt", "dayvol")
V8_VOLUME_FEATURES = ("vr5", "tvt", "dayvol")


def v8_apply_volume_median(feats, medians):
    """v8-trendflow-1.2 (변형 A) — 거래량 3피처(vr5·tvt·dayvol)를 당일 시장(같은 시장 유니버스 전체) 중앙값으로 나눈 사본.

    백테스트(backtest_v8_stability.md §1-2): x̃[t,i] = x[t,i] / median_j(x[t,j]) → z 는 Train 통계로 표준화.
    중앙값이 없거나 0 이하면 원값을 유지한다.
    """
    out = dict(feats)
    if not medians:
        return out
    for ft in V8_VOLUME_FEATURES:
        x = out.get(ft)
        m = medians.get(ft)
        if x is None or m is None or m <= 0:
            continue
        try:
            out[ft] = float(x) / float(m)
        except (TypeError, ValueError):
            continue
    return out


def v8_feature_inputs(v8_block):
    """v8 블록(features·features_adj)에서 v8_score_calc 입력 6피처를 재구성한다.

    거래량 3피처는 중앙값 보정값(features_adj)이 있으면 그것을 쓴다(변형 A). 그 외 피처는 features 그대로.
    """
    v8_block = v8_block or {}
    f = dict(v8_block.get("features") or {})
    fa = v8_block.get("features_adj") or {}
    for ft in V8_VOLUME_FEATURES:
        if fa.get(ft) is not None:
            f[ft] = fa[ft]
    return {k: f.get(k) for k in V8_FEATURES}


def v8_features(ind):
    """v8 TrendFlow 6개 보편 피처.

    ① abv200 : 종가 > 200일선 (1/0 · 200일선 미산출 시 0)
    ② pos250 : 250일 고저 범위 내 종가 위치(%) — 250거래일 미만은 가용 전체 구간
    ③ a50    : 50일선 > 200일선 (1/0)
    ④ vr5    : 5일 평균 거래량 ÷ 20일 평균 거래량 (당일 포함)
    ⑤ tvt    : 5일 평균 거래대금 ÷ 직전 20일 평균 거래대금
    ⑥ dayvol : 당일 거래량 ÷ 직전 20일 평균 거래량 (지표 vol_ratio)
    """
    closes, highs, lows, vols = ind["closes"], ind["highs"], ind["lows"], ind["vols"]
    n = len(closes)
    close = closes[-1]
    ma50 = (sum(closes[-50:]) / 50.0) if n >= 50 else None
    ma200 = (sum(closes[-200:]) / 200.0) if n >= 200 else None
    f = {}
    f["abv200"] = 1.0 if (ma200 is not None and close > ma200) else 0.0
    f["a50"] = 1.0 if (ma50 is not None and ma200 is not None and ma50 > ma200) else 0.0
    w = min(n, 250)
    if w >= 20:
        hh = max(highs[-w:])
        ll = min(lows[-w:])
        f["pos250"] = ((close - ll) / (hh - ll) * 100.0) if hh > ll else 50.0
        low250, high250 = ll, hh
    else:
        f["pos250"] = None
        low250 = high250 = None
    v5 = sum(vols[-5:]) / 5.0 if n >= 5 else None
    v20 = sum(vols[-20:]) / 20.0 if n >= 20 else None
    f["vr5"] = (v5 / v20) if (v5 is not None and v20 and v20 > 0) else None
    if n >= 25:
        tv5 = sum(closes[-5 + j] * vols[-5 + j] for j in range(5)) / 5.0
        tv20 = sum(closes[-25 + j] * vols[-25 + j] for j in range(20)) / 20.0
        f["tvt"] = (tv5 / tv20) if tv20 > 0 else None
    else:
        f["tvt"] = None
    f["dayvol"] = ind.get("vol_ratio")
    extra = {"ma50": ma50, "ma200": ma200, "low250": low250, "high250": high250, "w250": w}
    return f, extra


def v8_score_calc(feats, cfg, group="default"):
    """z-표준화 평균 → 100*sigmoid(2.2*z_bar) − 8*penalty (v8 TrendFlow)."""
    v8 = cfg["v8"]
    stats = v8["z_stats"][group]
    k = float(v8.get("k", 2.2))
    clip = float(v8.get("clip", 2.5))
    penalty_pts = float(v8.get("penalty", 8.0))
    zs, zsum = {}, 0.0
    for ft in V8_FEATURES:
        x = feats.get(ft)
        mu, sd = stats[ft]
        try:
            xv = float(x) if x is not None else None
        except (TypeError, ValueError):
            xv = None
        if xv is None or not math.isfinite(xv) or not sd:
            zs[ft] = None
            continue
        z = max(-clip, min(clip, (xv - float(mu)) / float(sd)))
        zs[ft] = z
        zsum += z
    zbar = zsum / float(len(V8_FEATURES))
    base = 100.0 / (1.0 + math.exp(-(zbar * k)))
    pos = feats.get("pos250")
    lo = float(v8.get("penalty_pos250_min", 30.0))
    hi = float(v8.get("penalty_pos250_max", 60.0))
    penalty = penalty_pts if (feats.get("abv200") == 0.0 and pos is not None and lo <= pos < hi) else 0.0
    score = max(0.0, min(100.0, base - penalty))
    subs = {}
    for ft in V8_FEATURES:
        z = zs[ft]
        subs[ft] = round(100.0 / (1.0 + math.exp(-(2.2 * z))), 1) if z is not None else 50.0
    return {"score": score, "base": base, "penalty": penalty, "zbar": zbar, "z": zs, "subs": subs}


# --------------------------------------------------------------------------
# 지수 추세 등급 (v8 추세 3지표) — 10개국 모든 지수 공통
#   일본·홍콩·대만·인도·유럽·호주·인니 지수는 Yahoo 거래량이 0으로 오므로
#   거래량 3지표(vr5·tvt·dayvol)를 제외한 추세 3지표(abv200·pos250·a50)만 사용한다.
#   z_stats·등급 경계는 v8.z_stats.default / v8.thresholds.default (73.88 / 64.77 / 33.73).
#   ※ 종목 카운트·트래커에는 포함하지 않는다(지수 전용).
# --------------------------------------------------------------------------
V8_INDEX_FEATURES = ("abv200", "pos250", "a50")


def v8_index_features(bars):
    """지수 일봉 → v8 추세 3지표(abv200, pos250, a50).

    bars: [{'localDate','openPrice','highPrice','lowPrice','closePrice',...}, ...] 오래된→최신.
    유럽 일부 지수(STOXX 600·Euro Stoxx 50)는 종가만 주고 고가·저가가 0이므로
    그런 봉은 고가·저가를 종가로 대체한다.
    """
    closes = [float(b["closePrice"]) for b in bars]
    highs, lows = [], []
    for b in bars:
        c = float(b["closePrice"])
        h = float(b.get("highPrice") or 0.0)
        l = float(b.get("lowPrice") or 0.0)
        if h <= 0 or h < c:
            h = c
        if l <= 0 or l > c:
            l = c
        highs.append(h)
        lows.append(l)
    n = len(closes)
    close = closes[-1]
    ma50 = (sum(closes[-50:]) / 50.0) if n >= 50 else None
    ma200 = (sum(closes[-200:]) / 200.0) if n >= 200 else None
    f = {}
    f["abv200"] = 1.0 if (ma200 is not None and close > ma200) else 0.0
    f["a50"] = 1.0 if (ma50 is not None and ma200 is not None and ma50 > ma200) else 0.0
    w = min(n, 250)
    if w >= 20:
        hh = max(highs[-w:])
        ll = min(lows[-w:])
        f["pos250"] = ((close - ll) / (hh - ll) * 100.0) if hh > ll else 50.0
        low250, high250 = ll, hh
    else:
        f["pos250"] = None
        low250 = high250 = None
    extra = {"ma50": ma50, "ma200": ma200, "low250": low250, "high250": high250, "w250": w, "n": n}
    return f, extra


def v8_index_score_calc(feats, cfg):
    """지수 추세 등급 — 추세 3지표 z-표준화(clip ±2.5) → 100*sigmoid(2.2*zbar) − 8*penalty.
    zbar = sum(z)/3 · penalty = 8 when (종가 <= 200일선 and 30 <= pos250 < 60).
    등급 경계는 v8.thresholds.default (10개국 지수 공통)."""
    v8 = cfg["v8"]
    stats = v8["z_stats"]["default"]
    k = float(v8.get("k", 2.2))
    clip = float(v8.get("clip", 2.5))
    penalty_pts = float(v8.get("penalty", 8.0))
    zs, zsum = {}, 0.0
    for ft in V8_INDEX_FEATURES:
        x = feats.get(ft)
        mu, sd = stats[ft]
        try:
            xv = float(x) if x is not None else None
        except (TypeError, ValueError):
            xv = None
        if xv is None or not math.isfinite(xv) or not sd:
            zs[ft] = None
            continue
        z = max(-clip, min(clip, (xv - float(mu)) / float(sd)))
        zs[ft] = z
        zsum += z
    zbar = zsum / float(len(V8_INDEX_FEATURES))
    base = 100.0 / (1.0 + math.exp(-(zbar * k)))
    pos = feats.get("pos250")
    lo = float(v8.get("penalty_pos250_min", 30.0))
    hi = float(v8.get("penalty_pos250_max", 60.0))
    penalty = penalty_pts if (feats.get("abv200") == 0.0 and pos is not None and lo <= pos < hi) else 0.0
    score = max(0.0, min(100.0, base - penalty))
    th = v8["thresholds"]["default"]
    grade = "S" if score >= th["S"] else "A" if score >= th["A"] else "B" if score >= th["B"] else "C"
    return {"score": score, "base": base, "penalty": penalty, "zbar": zbar, "z": zs,
            "grade": grade, "thresholds": {"S": th["S"], "A": th["A"], "B": th["B"]}}


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


def v8_aux_scores(rs_d, mom_d, val_d, kind, cfg):
    """v8 95:5 통합 보조 3축 (각 0~100) — 상대강도(RS) · 모멘텀(MOM) · 가치(VAL).

    · rs_score  = clamp(50 + (ex10 + ex20)/2 × 5, 0, 100)   — 지수 대비 10·20일 평균 초과수익(%p)
    · mom_score = clamp(RSI(14), 0, 100)                      — 미산출 시 50 중립
    · val_score = clamp((2.2 − rel) × 50, 15, 95)             — rel = (PER/업종PER + PBR/업종PBR)/2
                  (rel 0.5→85 · 1.0→60 · 1.5→35 · 1.9 이상→하한 15 · 100 미만)
                  ETF · 적자 · 비교 데이터 없음 → 50 중립
    · aux_score = (rs_score + mom_score + val_score) / 3
    """
    a = (cfg.get("v8") or {}).get("aux") or {}
    rs_base = float(a.get("rs_base", 50.0))
    rs_slope = float(a.get("rs_slope", 5.0))
    ex = (rs_d or {}).get("excess_avg_pp")
    rs_score = _clamp(rs_base + float(ex) * rs_slope, 0.0, 100.0) if ex is not None else 50.0
    rsi = (mom_d or {}).get("rsi")
    mom_score = _clamp(float(rsi), 0.0, 100.0) if rsi is not None else float(a.get("mom_missing", 50.0))
    rel = (val_d or {}).get("rel")
    if kind != "stock" or rel is None:
        val_score = float(a.get("val_neutral", 50.0))
    else:
        pivot = float(a.get("val_pivot", 2.2))
        scale = float(a.get("val_scale", 50.0))
        val_lo = float(a.get("val_min", 15.0))
        val_hi = float(a.get("val_max", 95.0))
        val_score = _clamp((pivot - float(rel)) * scale, val_lo, val_hi)
    aux = (rs_score + mom_score + val_score) / 3.0
    return {"rs": round(rs_score, 2), "mom": round(mom_score, 2), "val": round(val_score, 2), "aux": round(aux, 2)}


def v8_unified_bars(subs, aux_parts, cfg):
    """카드·스코어카드 5줄 통일 가로 막대 — 각 0~100 점수와 가중치(%)

    1) 장기 추세 위치  = (abv200 + pos250 + a50) / 3     가중치 47.5%
    2) 거래량·대금 흐름 = (vr5 + tvt + dayvol) / 3       가중치 47.5%
    3) 상대강도(RS) · 4) 모멘텀(MOM) · 5) 가치(VAL)      각 가중치 5/3% (1.67 / 1.67 / 1.66)
    """
    mix = (cfg.get("v8") or {}).get("mix") or {}
    tf_w = float(mix.get("tf_weight", 0.95))
    aux_w = float(mix.get("aux_weight", 0.05))
    trend = (subs.get("abv200", 50.0) + subs.get("pos250", 50.0) + subs.get("a50", 50.0)) / 3.0
    flow = (subs.get("vr5", 50.0) + subs.get("tvt", 50.0) + subs.get("dayvol", 50.0)) / 3.0
    w_aux = aux_w / 3.0 * 100.0
    return [
        {"key": "trend", "score": round(trend, 1), "weight": round(tf_w / 2.0 * 100.0, 1),
         "parts": ["abv200", "pos250", "a50"]},
        {"key": "flow", "score": round(flow, 1), "weight": round(tf_w / 2.0 * 100.0, 1),
         "parts": ["vr5", "tvt", "dayvol"]},
        {"key": "rs", "score": round(aux_parts["rs"], 1), "weight": round(w_aux, 2)},
        {"key": "mom", "score": round(aux_parts["mom"], 1), "weight": round(w_aux, 2)},
        {"key": "val", "score": round(aux_parts["val"], 1), "weight": round(100.0 - 2 * round(w_aux, 2) - 2 * round(tf_w / 2.0 * 100.0, 1), 2)},
    ]


def v8_index_score(bars, cfg):
    """지수 일봉 → indices 항목에 저장할 추세 점수·등급·3지표 묶음."""
    feats, extra = v8_index_features(bars)
    calc = v8_index_score_calc(feats, cfg)
    pos = feats.get("pos250")
    return {
        "score": round(calc["score"], 1), "grade": calc["grade"],
        "abv200": int(feats["abv200"]), "a50": int(feats["a50"]),
        "pos250": round(pos, 2) if pos is not None else None,
        "ma50": round(extra["ma50"], 2) if extra["ma50"] is not None else None,
        "ma200": round(extra["ma200"], 2) if extra["ma200"] is not None else None,
        "zbar": round(calc["zbar"], 3), "penalty": calc["penalty"],
        "z": {k: (round(v, 3) if v is not None else None) for k, v in calc["z"].items()},
        "history_days": extra["n"],
    }


def exit_below_support(support_min, exit_pct, decimals=0):
    """지지 참고대 하단 기준 하방 이탈가 — support_min × (1 − exit_pct).

    지지 참고대 하단이 종가 기준 이탈선보다 위/같으면(즉 support_min <= exit_raw)
    이탈선을 이 함수로 다시 잡는다. 반올림 경계에서도 exit < support_min 을 보장한다.
    """
    dec = int(decimals or 0)
    step = 1.0 if not dec else 10.0 ** (-dec)
    sup = float(support_min)
    out = round_price(sup * (1.0 - float(exit_pct)), dec)
    if out >= sup:
        out = round_price(sup - step, dec)
    return out


def compute_levels_v8(ind, cfg, decimals=None):
    """v8 가격 기준: 목표 = 종가 * 1.10 · 이탈 = 종가 * 0.90 · 손익비 1.00.
    지지 참고대(support_min/max/avg)는 5일·20일선 기반 산식을 참고용으로 유지한다.
    지지 참고대 하단이 이탈선보다 아래/같으면 이탈 = 지지 참고대 하단 × (1 − exit_pct)로 내려
    모든 종목에서 하방 이탈 < 지지 참고대 하단 순서를 보장한다."""
    v8 = cfg["v8"]
    dec = int(decimals or 0)
    close = ind["close"]
    lv = compute_levels(ind, "B", cfg, surge=False, leveraged=False, decimals=dec)
    tgt_pct = float(v8.get("target_pct", 10.0)) / 100.0
    ex_pct = float(v8.get("exit_pct", 10.0)) / 100.0
    res_out = round_price(close * (1.0 + tgt_pct), dec)
    if res_out <= close:
        res_out = _ceil_price(close * (1.0 + tgt_pct), dec)
    # 이탈가 = 종가 −(목표 − 종가) 대칭 반올림 → 손익비 정확히 1.00 (±10% 틱 오차만)
    exit_out = round_price(2.0 * close - res_out, dec)
    if exit_out >= close:
        exit_out = round_price(close * (1.0 - ex_pct), dec)
    sup_min_v = float(lv["support_min"])
    if sup_min_v <= exit_out:
        exit_out = exit_below_support(sup_min_v, ex_pct, dec)
    sup_avg = (sup_min_v + float(lv["support_max"])) / 2.0
    rr = (tgt_pct / ex_pct) if ex_pct > 0 else 1.0  # v8 고정 브래킷: 목표 +10% / 이탈 -10% → 손익비 1.00
    pct_to_res = (res_out / sup_avg - 1.0) * 100.0 if sup_avg else 0.0
    pct_to_exit = (exit_out / sup_avg - 1.0) * 100.0 if sup_avg else 0.0
    out = dict(lv)
    out.update({
        "resistance": res_out,
        "resistance_basis": f"종가 +{tgt_pct * 100:.0f}% 기준 상단",
        "resistance_basis_en": f"+{tgt_pct * 100:.0f}% upper reference from close",
        "exit": exit_out, "exit_capped": False, "exit_cap_pct": round(ex_pct * 100, 1),
        "pct_to_resistance_from_support": round(pct_to_res, 1),
        "pct_to_exit_from_support": round(pct_to_exit, 1),
        "pct_to_resistance_from_close": round((res_out / close - 1) * 100, 2),
        "pct_to_exit_from_close": round((exit_out / close - 1) * 100, 2),
        "risk_reward": round(rr, 2), "risk_reward_from_close": round(rr, 2),
        "R": round(close - exit_out, dec if dec else 1),
        "target_pct": round(tgt_pct * 100, 1), "exit_pct": round(-ex_pct * 100, 1),
        "max_hold_days": int(v8.get("max_hold_days", 60)),
    })
    return out


def score_market(kind, bars, index_by_date, cfg, kr=None, us=None, decimals=None, vol_medians=None, ind=None):
    """v8 TrendFlow 종합 평가 (모든 종류의 주식·ETF 공통).

    kind: "stock" | "etf" | "lev" | "inv"
    kr  : {"integration":..., "industry":..., "basic":...}  (KR 주식)
    us  : {"fundamentals":..., "peers":..., "sector":..., "benchmark_name":(ko,en), "region":...}
    vol_medians: {"vr5": m, "tvt": m, "dayvol": m} — 그 봉 날짜의 같은 시장 거래량 3피처 중앙값 (v8-trendflow-1.2 변형 A)
    ind : 미리 계산한 compute_indicators(bars) 결과 (없으면 여기서 계산)
    """
    if ind is None:
        from indicators import compute_indicators
        ind = compute_indicators(bars)
    n = ind["n"]
    group = "kr" if kr is not None else "default"
    invert = kind == "inv"
    leveraged = kind in ("lev", "inv")
    new_listing = n < 120
    notes, notes_en, notices, notices_en = [], [], [], []

    feats, extra = v8_features(ind)
    v8_cfg = cfg.get("v8") or {}
    vol_norm = bool(v8_cfg.get("volume_median_norm", False)) and bool(vol_medians)
    adj_feats = v8_apply_volume_median(feats, vol_medians) if vol_norm else feats
    calc = v8_score_calc(adj_feats, cfg, group)
    tf_score_raw = calc["score"]

    # --- 보조 3축(상대강도 RS · 모멘텀 MOM · 가치 VAL) → 95:5 통합 점수 ---
    bench_label = (us or {}).get("benchmark_name") or ("지수", "benchmark")
    rs_score, rs_d = score_rs(ind, bars, index_by_date, cfg, model="five", invert=invert, bench_label=bench_label)
    if kr is not None:
        flow_score, flow_d = score_flow_kr(ind, kr.get("integration") or {}, cfg)
    else:
        flow_score, flow_d = score_flow_volume(ind, cfg, model="five")
    mom_score, mom_d = score_momentum(ind, cfg, model="five")
    if kind != "stock":
        val_score, val_d = 0, {
            "per": None, "pbr": None, "eps": None, "div_yield": None, "cns_per": None,
            "industry_per": None, "industry_pbr": None,
            "peer_label": "개별주 PER/PBR 미적용(ETF)", "peer_label_en": "P/E / P/B not applied (ETF)",
            "basis": "etf", "rel_per": None, "rel_pbr": None, "rel": None,
            "state": "ETF — 개별 기업 실적이 아닌 지수·바스켓 지표 기준", "state_en": "ETF — index/basket indicators, not company earnings",
        }
    elif kr is not None:
        val_score, val_d = score_value_kr(kr["integration"], kr.get("industry"), cfg)
    else:
        val_score, val_d = score_value_us((us or {}).get("fundamentals") or {}, (us or {}).get("peers") or {},
                                          (us or {}).get("sector"), cfg,
                                          region=(us or {}).get("region") or ("미국", "US"))
    aux_parts = v8_aux_scores(rs_d, mom_d, val_d, kind, cfg)
    mix = cfg["v8"].get("mix") or {}
    tf_w = float(mix.get("tf_weight", 0.95))
    aux_w = float(mix.get("aux_weight", 0.05))
    score_raw = _clamp(tf_w * tf_score_raw + aux_w * aux_parts["aux"], 0.0, 100.0)
    total = round(score_raw, 1)
    th = cfg["v8"]["thresholds"][group]
    grade = "S" if score_raw >= th["S"] else "A" if score_raw >= th["A"] else "B" if score_raw >= th["B"] else "C"

    if calc["penalty"] > 0:
        notes.append(f"200일선 아래 + 250일 범위 내 위치 30~60% 구간 → -{calc['penalty']:.0f}점 페널티")
        notes_en.append(f"Below 200-day MA and 30–60% position in the 250-day range → −{calc['penalty']:.0f} penalty")
    cap = cfg["v8"].get("leverage_grade_cap", "B")
    if leveraged and GRADE_RANK[grade] > GRADE_RANK[cap]:
        notes.append(f"레버리지·인버스 ETF → 최대 {cap}등급 상한")
        notes_en.append(f"Leveraged/inverse ETF → capped at grade {cap}")
        grade = cap_grade(grade, cap)

    abv = feats.get("abv200") == 1.0
    a50 = feats.get("a50") == 1.0
    pos = feats.get("pos250")
    s_ko, s_en = ("200일선 위", "Above 200-day MA") if abv else ("200일선 아래", "Below 200-day MA")
    a_ko, a_en = ("50일선 > 200일선", "50-day MA > 200-day MA") if a50 else ("50일선 < 200일선", "50-day MA < 200-day MA")
    if pos is not None:
        b_ko, b_en = f"250일 범위 내 위치 {pos:.0f}%", f"Position in 250-day range {pos:.0f}%"
    else:
        b_ko, b_en = "250일 범위 미산출(상장 초기)", "250-day range unavailable (short history)"
    ma20, ma60, ma120 = ind.get("ma20"), ind.get("ma60"), ind.get("ma120")
    bullish_align = bool(ma120 is not None and ma20 is not None and ma60 is not None and ind["close"] > ma20 > ma60 > ma120)
    bear_align = bool(ma120 is not None and ma20 is not None and ma60 is not None and ind["close"] < ma20 < ma60 < ma120)
    trend_d = {
        "structure": calc["subs"]["abv200"], "structure_state": f"{s_ko} · {a_ko}", "structure_state_en": f"{s_en} · {a_en}",
        "bollinger": calc["subs"]["pos250"], "bollinger_state": b_ko, "bollinger_state_en": b_en,
        "bullish_align": bullish_align,
    }

    levels = compute_levels_v8(ind, cfg, decimals)

    if leveraged:
        notices.append("일간 수익률 추종 상품으로 변동성 감쇠(복리/일할) 위험이 있으며 장기 보유에 부적합할 수 있음")
        notices_en.append("Daily-reset product: volatility decay (daily compounding) risk — may be unsuitable for long-term holding")
    if kind != "stock":
        notices.append("개별 기업 실적이 아닌 지수·바스켓 지표 기준 참고선")
        notices_en.append("Reference lines based on index/basket indicators, not individual company earnings")
    if new_listing:
        if n < 60:
            notices.append(f"상장 초기 데이터로 일부 장기 지표 산출 제한 (상장 후 {n}거래일 — 60·120일선 미산출)")
            notices_en.append(f"Limited history: {n} trading days since listing — 60/120-day MAs unavailable")
        elif n < 120:
            notices.append(f"상장 초기 데이터로 일부 장기 지표 산출 제한 (상장 후 {n}거래일 — 120일선 미산출)")
            notices_en.append(f"Limited history: {n} trading days since listing — 120-day MA unavailable")
        notes.append("신규 상장: 결측 장기 지표는 중립(0)으로 처리")
        notes_en.append("New listing: missing long-term features are treated as neutral (0)")

    missing = []
    for key, need in (("ma5", 5), ("ma20", 20), ("ma50", 50), ("ma60", 60), ("ma120", 120), ("ma200", 200)):
        if ind.get(key) is None:
            missing.append(key)

    breakdown = {k: calc["subs"][k] for k in V8_FEATURES}
    breakdown_max = {k: 100 for k in V8_FEATURES}
    unified = v8_unified_bars(calc["subs"], aux_parts, cfg)

    return {
        "ind": ind, "model": "v8", "kind": kind,
        "total": total, "grade": grade,
        "theme": cfg["grade_theme"][grade], "theme_en": cfg["grade_theme_en"][grade],
        "theme_ja": (cfg.get("grade_theme_ja") or {}).get(grade, cfg["grade_theme_en"][grade]),
        "theme_zh": (cfg.get("grade_theme_zh") or {}).get(grade, cfg["grade_theme_en"][grade]),
        "theme_id": (cfg.get("grade_theme_id") or {}).get(grade, cfg["grade_theme_en"][grade]),
        "breakdown": breakdown, "breakdown_max": breakdown_max,
        "unified": unified,
        "details": {"trend": trend_d, "rs": rs_d, "flow": flow_d, "momentum": mom_d, "value": val_d}, "aux": aux_parts, "tf_score": round(tf_score_raw, 2),
        "levels": levels,
        "notes": notes, "notes_en": notes_en,
        "notices": notices, "notices_en": notices_en,
        "missing": missing,
        "history_days": n,
        "v8": {
            "engine": cfg.get("version", "v8-trendflow-1.2"),
            "z_ref": group,
            "z": {ft: (round(z, 3) if z is not None else None) for ft, z in calc["z"].items()},
            "z_bar": round(calc["zbar"], 3), "base_score": round(calc["base"], 1), "penalty": calc["penalty"],
            "tf_score": round(tf_score_raw, 2), "aux_score": aux_parts["aux"],
            "aux": {"rs": aux_parts["rs"], "mom": aux_parts["mom"], "val": aux_parts["val"]},
            "mix": {"tf_weight": tf_w, "aux_weight": aux_w}, "final_score": round(score_raw, 2),
            "unified": unified,
            "features": {
                "abv200": int(feats["abv200"]),
                "pos250": round(pos, 2) if pos is not None else None,
                "a50": int(feats["a50"]),
                "vr5": round(feats["vr5"], 4) if feats.get("vr5") is not None else None,
                "tvt": round(feats["tvt"], 4) if feats.get("tvt") is not None else None,
                "dayvol": round(feats["dayvol"], 4) if feats.get("dayvol") is not None else None,
                "ma50": round(extra["ma50"], 2) if extra["ma50"] is not None else None,
                "ma200": round(extra["ma200"], 2) if extra["ma200"] is not None else None,
                "low250": round(extra["low250"], 2) if extra["low250"] is not None else None,
                "high250": round(extra["high250"], 2) if extra["high250"] is not None else None,
            },
            # 변형 A(v8-trendflow-1.2): 거래량 3피처 중앙값 보정 — 표시용 features 는 원값, 점수는 features_adj 로 계산
            "vol_median_norm": vol_norm,
            "vol_median": ({ft: round(float(vol_medians[ft]), 4) for ft in V8_VOLUME_FEATURES
                           if vol_medians.get(ft) is not None} if vol_norm else None),
            "features_adj": ({ft: (round(float(adj_feats[ft]), 4) if adj_feats.get(ft) is not None else None)
                              for ft in V8_VOLUME_FEATURES} if vol_norm else None),
            "thresholds": {"S": th["S"], "A": th["A"], "B": th["B"]},
            "target_pct": float(cfg["v8"].get("target_pct", 10.0)),
            "exit_pct": -float(cfg["v8"].get("exit_pct", 10.0)),
            "max_hold_days": int(cfg["v8"].get("max_hold_days", 60)),
        },
        "flags": {
            "surge": False, "bullish_align": bullish_align, "bear_align": bear_align,
            "leveraged": leveraged, "inverse": invert,
            "new_listing": new_listing, "short_history": n < 120, "exit_capped": False,
        },
    }


# 하위 호환 래퍼 (KR 파이프라인 기존 시그니처)
def score_stock(entry, bars, index_by_date, integration, basic, industry, cfg):
    return score_market("stock", bars, index_by_date, cfg, kr={"integration": integration, "industry": industry, "basic": basic})
