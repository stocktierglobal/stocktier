#!/usr/bin/env python3
"""핵심 투자 포인트 문구 라이브러리 (한/영) — #추세·#수급·#가치·#지표해석 4줄."""
from __future__ import annotations


def short_price(v, currency="KRW"):
    if v is None:
        return "-"
    v = float(v)
    if currency == "USD":
        if v >= 1000:
            return f"${v:,.0f}"
        return f"${v:,.2f}"
    if v >= 1e8:
        return f"{v / 1e8:.1f}억".replace(".0억", "억")
    if v >= 10000:
        s = f"{v / 10000:.1f}"
        if s.endswith(".0"):
            s = s[:-2]
        return f"{s}만"
    return f"{v:,.0f}"


def _b(ko, en):
    return {"ko": ko, "en": en}


def _tag_key(phrases, scored, keys=("trend", "flow", "value", "indicators")):
    return keys


def trend_phrase(ind, scored, model="five", kind="stock"):
    d = scored["details"]["trend"]
    close, ma20, ma60, ma120 = ind["close"], ind["ma20"], ind["ma60"], ind["ma120"]
    high60, dd = ind["high60"], ind["drawdown_60"]
    chg = ind["change_pct"] or 0.0
    has60, has120 = ma60 is not None, ma120 is not None

    if not has60:
        return _b("상장 초기 — 20일선 기준 단기 추세로 판단(60·120일선 미산출)",
                  "New listing — assessed on 20-day MA only (60/120-day MAs unavailable)")
    if d["bullish_align"] and ind["ma60_up5"]:
        return _b("20·60·120일선 정배열, 60일선 우상향 유지", "Aligned 20/60/120-day MAs with rising 60-day MA")
    if d["bollinger"] in (8, 6) and d.get("touched_lower"):
        return _b("볼린저 하단 지지 후 양봉 전환", "Bollinger lower-band support with bullish reversal")
    if ind["bb_lower"] is not None and close < ind["bb_lower"] and close < ind["open"]:
        return _b("하단 이탈 후 약세 지속, 반등 확인 전", "Below lower band, weakness continues — no reversal yet")
    if d.get("bear_align") or (has60 and close < ma20 < ma60 and (not has120 or ma60 < ma120) and not ind["ma60_up5"]):
        if has120:
            return _b("60·120일선 하락 역배열, 장기 추세 약세", "Bearish 60/120-day alignment — long-term downtrend")
        return _b("60일선 하락·역배열, 장기 추세 약세(120일선 미산출)", "Bearish alignment with falling 60-day MA (120-day MA unavailable)")
    if high60 and close >= high60 * 0.97:
        return _b(f"60일 고점 {short_price(high60)} 대비 {dd:+.1f}%, 저항 테스트 구간",
                  f"{dd:+.1f}% vs 60-day high — testing resistance")
    if d["structure"] >= 12 and not ind["bb_upper_expanding"]:
        return _b("20·60·120일선 정배열 유지, 볼린저 상단 확장은 둔화", "Aligned 20/60/120-day MAs; upper-band expansion slowing")
    if d.get("above_mid") and ind["bb_upper_expanding"]:
        return _b("볼린저 중심선 위, 상단 방향 확장 구간", "Above Bollinger midline with expanding upper band")
    if close > ma20 and ma20 is not None and ind["low"] <= ma20 * 1.01:
        return _b("20일선 위에서 지지 확인 중", "Holding above the 20-day MA")
    if abs(chg) >= 7:
        kind_txt = "급등" if chg > 0 else "급락"
        kind_en = "surge" if chg > 0 else "plunge"
        return _b(f"당일 {chg:+.1f}% {kind_txt}, 2거래일 유지 여부 확인 필요",
                  f"{chg:+.1f}% {kind_en} today — needs 2-day confirmation")
    if ind["high20"] and close and (ind["high20"] - ind["low20"]) / close <= 0.10:
        return _b(f"최근 20일 {short_price(ind['low20'])}~{short_price(ind['high20'])} 박스권 내 등락",
                  f"Range-bound between {short_price(ind['low20'])} and {short_price(ind['high20'])} over 20 days")
    if dd is not None and dd <= -10:
        line = "20일선" if close >= ma20 else ("60일선" if has60 and close >= ma60 else "120일선")
        line_en = "20-day" if close >= ma20 else ("60-day" if has60 and close >= ma60 else "120-day")
        return _b(f"고점 대비 {dd:.1f}% 조정, {line} 안착 여부 확인 중",
                  f"Down {abs(dd):.1f}% from high — watching for a hold of the {line_en} MA")
    if close > ma20:
        return _b("20일선 위에서 지지 확인 중", "Holding above the 20-day MA")
    return _b("뚜렷한 추세 신호 없음, 방향 확인 필요", "No clear trend signal — direction unconfirmed")


def flow_phrase(ind, scored):
    d = scored["details"]["flow"]
    chg = ind["change_pct"] or 0.0
    if d.get("model") == "volume":
        vr = d["volume_ratio_pct"]
        parts_ko = [f"거래대금 20일 평균 대비 {vr:.0f}% ({d['volume_state']})"]
        parts_en = [f"Trading value {vr:.0f}% of 20-day average ({d['volume_state_en']})"]
        if d.get("tv_trend_ratio_pct") is not None:
            parts_ko.append(f"5일 자금흐름 {d['tv_trend_ratio_pct']:.0f}% ({d['tv_state'].split('— ')[-1]})")
            parts_en.append(f"5-day flow trend {d['tv_trend_ratio_pct']:.0f}% ({d['tv_state_en'].split('— ')[-1]})")
        return _b(" · ".join(parts_ko), " · ".join(parts_en))
    if d["both_buy_days"] >= 3:
        return _b(f"최근 5거래일 중 {d['both_buy_days']}일 외국인·기관 동반 순매수",
                  f"Foreign & institutional net buying together on {d['both_buy_days']} of the last 5 sessions")
    if d["foreign_consec_buy"] >= 3:
        return _b(f"외국인 {d['foreign_consec_buy']}거래일 연속 순매수", f"Foreign investors net bought {d['foreign_consec_buy']} sessions in a row")
    if d["organ_net_sum"] > 0 and d["foreign_net_sum"] < 0:
        return _b("기관 순매수 우위, 외국인은 순매도", "Institutions net buyers; foreign investors net sellers")
    if d["foreign_net_sum"] < 0 and d["organ_net_sum"] < 0 and d.get("individual_net_sum", 0) > 0:
        return _b("외국인·기관 순매도 우위, 개인은 매수 중", "Foreign & institutional selling; retail buying")
    if d["volume_ratio_pct"] >= 140 and chg >= 0:
        return _b(f"거래량 20일 평균 대비 {d['volume_ratio_pct']:.0f}%, 상승 동반", f"Volume {d['volume_ratio_pct']:.0f}% of 20-day average, accompanying a rise")
    if d["volume_ratio_pct"] >= 140:
        return _b("거래량 급증 동반 하락, 매물 출회 구간", "Volume surge on a decline — distribution")
    if d["volume_ratio_pct"] < 80:
        return _b(f"거래량 20일 평균 대비 {d['volume_ratio_pct']:.0f}%, 관심 감소 구간", f"Volume {d['volume_ratio_pct']:.0f}% of 20-day average — fading interest")
    if d["both_buy_days"] + d["single_buy_days"] >= 3:
        return _b(f"최근 5거래일 중 {d['both_buy_days'] + d['single_buy_days']}일 순매수(동반 {d['both_buy_days']}일)",
                  f"Net buying on {d['both_buy_days'] + d['single_buy_days']} of 5 sessions (both {d['both_buy_days']})")
    return _b("외인·기관 수급 혼조, 거래량 보통", "Mixed institutional/foreign flows; normal volume")


def value_phrase(ind, scored, model="five"):
    v = scored["details"]["value"]
    if model == "etf4":
        return _b("ETF — 개별 기업 실적이 아닌 지수·바스켓 지표 기준(가치 축 미적용)",
                  "ETF — index/basket indicators, not company earnings (valuation axis not applied)")
    per, pbr, divy = v.get("per"), v.get("pbr"), v.get("div_yield")
    ind_per, ind_pbr = v.get("industry_per"), v.get("industry_pbr")
    rel_per, rel_pbr = v.get("rel_per"), v.get("rel_pbr")
    peer = v.get("peer_label") or "업종"

    if per is None or per <= 0:
        if v.get("eps") is not None and v["eps"] <= 0:
            return _b("적자 구간, PER 산출 제한 · 가치 5점 중립", "Loss-making — PER not applicable; valuation neutral (5 pts)")
        return _b("밸류에이션 데이터 부족 · 가치 5점 중립", "Valuation data unavailable — neutral (5 pts)")

    def seg_ko(label, val, ind_val, rel):
        if rel is None or not ind_val:
            return f"{label} {val:.2f}배"
        gap = (1 - rel) * 100.0
        if rel <= 0.95:
            return f"{label} {val:.2f}배, 평균 대비 {gap:.0f}% 낮음"
        if rel >= 1.05:
            return f"{label} {val:.2f}배, 평균 대비 {-gap:.0f}% 높음"
        return f"{label} {val:.2f}배, 평균 수준"

    def seg_en(label, val, ind_val, rel):
        if rel is None or not ind_val:
            return f"{label} {val:.2f}x"
        gap = (1 - rel) * 100.0
        if rel <= 0.95:
            return f"{label} {val:.2f}x, {gap:.0f}% below peer average"
        if rel >= 1.05:
            return f"{label} {val:.2f}x, {-gap:.0f}% above peer average"
        return f"{label} {val:.2f}x, in line with peers"

    if pbr is None or pbr <= 0:
        return _b(seg_ko("PER", per, ind_per, rel_per) + " · PBR 미산출", seg_en("PER", per, ind_per, rel_per) + " · PBR n/a")
    dev_per = abs((rel_per or 1) - 1)
    dev_pbr = abs((rel_pbr or 1) - 1)
    pk = seg_ko("PER", per, ind_per, rel_per) if dev_per >= dev_pbr else seg_ko("PBR", pbr, ind_pbr, rel_pbr)
    pe = seg_en("PER", per, ind_per, rel_per) if dev_per >= dev_pbr else seg_en("PBR", pbr, ind_pbr, rel_pbr)
    ko_parts, en_parts = [pk], [pe]
    if divy is not None and divy >= 1.5:
        ko_parts.append(f"배당수익률 {divy:.2f}%")
        en_parts.append(f"dividend yield {divy:.2f}%")
    elif dev_per >= 0.05 or dev_pbr >= 0.05:
        ko_parts.append(seg_ko("PBR", pbr, ind_pbr, rel_pbr) if dev_per >= dev_pbr else seg_ko("PER", per, ind_per, rel_per))
        en_parts.append(seg_en("PBR", pbr, ind_pbr, rel_pbr) if dev_per >= dev_pbr else seg_en("PER", per, ind_per, rel_per))
    ko = " · ".join(ko_parts)
    en = " · ".join(en_parts)
    # 비교 기준 라벨 (KR: 업종 / US: 섹터)
    ko += f" ({peer} 기준)"
    en += f" (vs {v.get('peer_label_en') or 'peer average'})"
    return _b(ko, en)


def indicators_phrase(ind, scored, currency="KRW", model="five"):
    lv = scored["levels"]
    lev = bool(scored.get("flags", {}).get("leveraged"))
    cap_note = " (상한 적용)" if (lev and lv.get("exit_capped")) else ""
    cap_note_en = " (capped)" if (lev and lv.get("exit_capped")) else ""
    d_rs = scored["details"]["rs"]
    d_mom = scored["details"]["momentum"]
    sp = lambda x: short_price(x, currency)  # noqa: E731
    ko = [
        f"지지 {sp(lv['support_min'])}~{sp(lv['support_max'])}",
        f"저항 {sp(lv['resistance'])}({lv['resistance_basis'].replace(' 기준', '')})",
        f"이탈 {sp(lv['exit'])}" + cap_note,
        f"지지평균 대비 저항 {lv['pct_to_resistance_from_support']:+.1f}%·이탈 {lv['pct_to_exit_from_support']:+.1f}%(손익비 {lv['risk_reward']:.2f})",
    ]
    en = [
        f"Support {sp(lv['support_min'])}–{sp(lv['support_max'])}",
        f"Resistance {sp(lv['resistance'])} ({lv['resistance_basis_en']})",
        f"Exit {sp(lv['exit'])}" + cap_note_en,
        f"vs support avg: resistance {lv['pct_to_resistance_from_support']:+.1f}%, exit {lv['pct_to_exit_from_support']:+.1f}% (R/R {lv['risk_reward']:.2f})",
    ]
    if ind["atr_pct"] is not None and ind["atr_pct"] >= 3.0:
        ko.append(f"ATR(14) {ind['atr_pct']:.1f}%로 변동성 큼")
        en.append(f"ATR(14) {ind['atr_pct']:.1f}% — high volatility")
    if ind["rsi"] is not None and ind["rsi"] >= 70:
        ko.append(f"RSI(14) {ind['rsi']:.1f} 과열 경계")
        en.append(f"RSI(14) {ind['rsi']:.1f} — overbought watch")
    elif d_mom.get("rebound"):
        ko.append(f"RSI(14) 30 이하에서 {ind['rsi']:.1f}로 회복")
        en.append(f"RSI(14) recovered to {ind['rsi']:.1f} from ≤30")
    if d_rs.get("excess10_pp") is not None and d_rs.get("excess20_pp") is not None:
        bench = d_rs.get("benchmark_label") or "지수"
        bench_en = d_rs.get("benchmark_label_en") or "benchmark"
        ko.append(f"{bench} 대비 10일 {d_rs['excess10_pp']:+.1f}%p·20일 {d_rs['excess20_pp']:+.1f}%p")
        en.append(f"vs {bench_en}: 10-day {d_rs['excess10_pp']:+.1f}%p, 20-day {d_rs['excess20_pp']:+.1f}%p")
    return _b(" · ".join(ko), " · ".join(en))


def build_phrases(ind, scored, currency="KRW"):
    model = scored.get("model", "five")
    if model == "etf4":
        tags_ko = ["#추세", "#자금흐름", "#ETF", "#지표해석"]
        tags_en = ["#Trend", "#Flow", "#ETF", "#Levels"]
    elif scored.get("kind") == "stock" and scored["details"]["flow"].get("model") == "volume":
        tags_ko = ["#추세", "#거래대금", "#가치", "#지표해석"]
        tags_en = ["#Trend", "#Flow", "#Valuation", "#Levels"]
    else:
        tags_ko = ["#추세", "#수급", "#가치", "#지표해석"]
        tags_en = ["#Trend", "#Flow", "#Valuation", "#Levels"]

    tr = trend_phrase(ind, scored, model=model)
    fl = flow_phrase(ind, scored)
    va = value_phrase(ind, scored, model=model)
    it = indicators_phrase(ind, scored, currency=currency, model=model)
    keys = ["trend", "flow", "value", "indicators"]
    ko_objs = {k: {"tag": tags_ko[i], "text": [tr, fl, va, it][i]["ko"]} for i, k in enumerate(keys)}
    en_objs = {k: {"tag": tags_en[i], "text": [tr, fl, va, it][i]["en"]} for i, k in enumerate(keys)}
    return {"ko": ko_objs, "en": en_objs}
