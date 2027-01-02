#!/usr/bin/env python3
"""핵심 투자 포인트 문구 라이브러리 (한/영/일/중/인도네시아) — #추세·#수급·#가치·#지표해석 4줄."""
from __future__ import annotations

import i18n_ja_zh as i18n
import i18n_id as i18n_id


def short_price(v, currency="KRW"):
    if v is None:
        return "-"
    v = float(v)
    if currency == "USD":
        if v >= 1000:
            return f"${v:,.0f}"
        return f"${v:,.2f}"
    if currency == "JPY":
        if v >= 1e4:
            return f"¥{v / 1e4:.1f}万".replace(".0万", "万")
        return f"¥{v:,.0f}"
    if currency == "HKD":
        if v >= 1000:
            return f"HK${v:,.0f}"
        return f"HK${v:,.2f}"
    if currency == "TWD":
        return f"NT${v:,.0f}" if v >= 1000 else f"NT${v:,.2f}"
    if currency == "INR":
        return f"₹{v:,.0f}" if v >= 1000 else f"₹{v:,.2f}"
    if currency == "CAD":
        return f"C${v:,.0f}" if v >= 1000 else f"C${v:,.2f}"
    if currency == "AUD":
        return f"A${v:,.0f}" if v >= 1000 else f"A${v:,.2f}"
    if currency == "IDR":
        return f"Rp {v / 1e6:.1f}jt".replace(".0jt", "jt") if v >= 1e6 else f"Rp {v:,.0f}"
    if currency == "EUR":
        return f"€{v:,.0f}" if v >= 1000 else f"€{v:,.2f}"
    if currency == "GBP":
        return f"£{v:,.0f}" if v >= 1000 else f"£{v:,.2f}"
    if currency == "CHF":
        return f"CHF {v:,.0f}" if v >= 1000 else f"CHF {v:,.2f}"
    if currency in ("DKK", "SEK", "NOK"):
        return f"kr {v:,.0f}" if v >= 1000 else f"kr {v:,.2f}"
    if v >= 1e8:
        return f"{v / 1e8:.1f}억원".replace(".0억", "억")
    if v >= 10000:
        s = f"{v / 10000:.1f}"
        if s.endswith(".0"):
            s = s[:-2]
        return f"{s}만원"
    return f"{v:,.0f}원"


def _full_price(v, currency="KRW"):
    """축약 없는 풀 가격 표기(한국어) — 3,943원 · ¥8,500 · HK$37.00 · $138.00."""
    if v is None:
        return "-"
    v = float(v)
    if currency == "USD":
        return f"${v:,.2f}"
    if currency == "HKD":
        return f"HK${v:,.2f}"
    if currency == "JPY":
        return f"¥{v:,.0f}"
    if currency == "TWD":
        return f"NT${v:,.2f}"
    if currency == "INR":
        return f"₹{v:,.2f}"
    if currency == "CAD":
        return f"C${v:,.2f}"
    if currency == "AUD":
        return f"A${v:,.2f}"
    if currency == "IDR":
        return f"Rp {v:,.0f}"
    if currency == "EUR":
        return f"€{v:,.2f}"
    if currency == "GBP":
        return f"£{v:,.2f}"
    if currency == "CHF":
        return f"CHF {v:,.2f}"
    if currency in ("DKK", "SEK", "NOK"):
        return f"kr {v:,.2f}"
    return f"{v:,.0f}원"


def full_price_en(v, currency="KRW"):
    if v is None:
        return "-"
    if currency == "KRW":
        return f"₩{float(v):,.0f}"
    return _full_price(v, currency)


def full_price_ja(v, currency="KRW"):
    if v is None:
        return "-"
    if currency == "KRW":
        return f"{float(v):,.0f}ウォン"
    return _full_price(v, currency)


def full_price_zh(v, currency="KRW"):
    if v is None:
        return "-"
    if currency == "KRW":
        return f"{float(v):,.0f}韩元"
    return _full_price(v, currency)


def full_price_id(v, currency="KRW"):
    if v is None:
        return "-"
    if currency == "KRW":
        return f"₩{float(v):,.0f}"
    return _full_price(v, currency)


def short_price_ja(v, currency="KRW"):
    if v is None:
        return "-"
    v = float(v)
    if currency == "KRW":
        if v >= 1e8:
            return f"{v / 1e8:.1f}億ウォン".replace(".0億", "億")
        if v >= 1e4:
            return f"{v / 1e4:.1f}万ウォン".replace(".0万", "万")
        return f"{v:,.0f}ウォン"
    return short_price(v, currency)


def short_price_zh(v, currency="KRW"):
    if v is None:
        return "-"
    v = float(v)
    if currency == "KRW":
        if v >= 1e8:
            return f"{v / 1e8:.1f}亿韩元".replace(".0亿", "亿")
        if v >= 1e4:
            return f"{v / 1e4:.1f}万韩元".replace(".0万", "万")
        return f"{v:,.0f}韩元"
    return short_price(v, currency)


def short_price_en(v, currency="KRW"):
    """영문 문구용 축약 가격 — '만'·'万' 같은 한자·한국어 단위 없이 통화 기호와 K/M/B로 표기."""
    if v is None:
        return "-"
    v = float(v)
    if currency == "KRW":
        if v >= 1e12:
            return f"₩{v / 1e12:.1f}T".replace(".0T", "T")
        if v >= 1e9:
            return f"₩{v / 1e9:.1f}B".replace(".0B", "B")
        if v >= 1e6:
            return f"₩{v / 1e6:.1f}M".replace(".0M", "M")
        if v >= 1e3:
            return f"₩{v / 1e3:.1f}K".replace(".0K", "K")
        return f"₩{v:,.0f}"
    if currency == "JPY":
        if v >= 1e6:
            return f"¥{v / 1e6:.1f}M".replace(".0M", "M")
        if v >= 1e3:
            return f"¥{v / 1e3:.1f}K".replace(".0K", "K")
        return f"¥{v:,.0f}"
    if currency == "HKD":
        return f"HK${v:,.0f}" if v >= 1000 else f"HK${v:,.2f}"
    if currency == "TWD":
        return f"NT${v:,.0f}" if v >= 1000 else f"NT${v:,.2f}"
    if currency == "INR":
        return f"₹{v:,.0f}" if v >= 1000 else f"₹{v:,.2f}"
    if currency == "CAD":
        return f"C${v:,.0f}" if v >= 1000 else f"C${v:,.2f}"
    if currency == "AUD":
        return f"A${v:,.0f}" if v >= 1000 else f"A${v:,.2f}"
    if currency == "IDR":
        if v >= 1e6:
            return f"Rp {v / 1e6:.1f}M".replace(".0M", "M")
        if v >= 1e3:
            return f"Rp {v / 1e3:.1f}K".replace(".0K", "K")
        return f"Rp {v:,.0f}"
    if currency == "EUR":
        return f"€{v:,.0f}" if v >= 1000 else f"€{v:,.2f}"
    if currency == "GBP":
        return f"£{v:,.0f}" if v >= 1000 else f"£{v:,.2f}"
    if currency == "CHF":
        return f"CHF {v:,.0f}" if v >= 1000 else f"CHF {v:,.2f}"
    if currency in ("DKK", "SEK", "NOK"):
        return f"kr {v:,.0f}" if v >= 1000 else f"kr {v:,.2f}"
    return f"${v:,.0f}" if v >= 1000 else f"${v:,.2f}"


def short_price_id(v, currency="KRW"):
    """인도네시아어 문구용 축약 가격."""
    if v is None:
        return "-"
    v = float(v)
    if currency == "IDR":
        if v >= 1e9:
            return f"Rp {v / 1e9:.1f} miliar".replace(".0 miliar", " miliar")
        if v >= 1e6:
            return f"Rp {v / 1e6:.1f} juta".replace(".0 juta", " juta")
        if v >= 1e3:
            return f"Rp {v / 1e3:.1f}rb".replace(".0rb", "rb")
        return f"Rp {v:,.0f}"
    return short_price_en(v, currency)


def _b(ko, en, ja=None, zh=None, id_=None):
    return {"ko": ko, "en": en, "ja": ja if ja is not None else en, "zh": zh if zh is not None else en,
            "id": id_ if id_ is not None else en}


def _tr(en):
    ja, zh = i18n.tr(en)
    if ja is None:
        return en, en
    return ja, zh


def _tr_id(en):
    v = i18n_id.tr_id(en)
    return v if v is not None else en


def trend_phrase(ind, scored, model="five", kind="stock", currency="KRW"):
    d = scored["details"]["trend"]
    close, ma20, ma60, ma120 = ind["close"], ind["ma20"], ind["ma60"], ind["ma120"]
    high60, dd = ind["high60"], ind["drawdown_60"]
    chg = ind["change_pct"] or 0.0
    has60, has120 = ma60 is not None, ma120 is not None

    if not has60:
        return _b("상장 초기 — 20일선 기준 단기 추세로 판단(60·120일선 미산출)",
                  "New listing — assessed on 20-day MA only (60/120-day MAs unavailable)",
                  "新規上場 — 20日線基準の短期トレンドで判断（60・120日線未算出）",
                  "新上市 — 以20日均线为基础判断短期趋势（未计算60/120日均线）",
                  "IPO baru — dinilai dari tren jangka pendek MA 20 hari (MA 60/120 hari belum tersedia)")
    if d["bullish_align"] and ind["ma60_up5"]:
        return _b("20·60·120일선 정배열, 60일선 우상향 유지", "Aligned 20/60/120-day MAs with rising 60-day MA",
                  "20・60・120日線の順配列、60日線の上向きを維持", "20/60/120日均线多头排列，60日均线保持上行",
                  "MA 20/60/120 hari tersusun naik, MA 60 hari terus menanjak")
    if d["bollinger"] in (8, 6) and d.get("touched_lower"):
        return _b("볼린저 하단 지지 후 양봉 전환", "Bollinger lower-band support with bullish reversal",
                  "ボリンジャー下バンドで下支え後、陽線に転換", "布林带下轨获支撑后转阳线",
                  "Didukung pita bawah Bollinger lalu beralih ke candle bullish")
    if ind["bb_lower"] is not None and close < ind["bb_lower"] and close < ind["open"]:
        return _b("하단 이탈 후 약세 지속, 반등 확인 전", "Below lower band, weakness continues — no reversal yet",
                  "下バンド割れ後も弱含み継続、反発確認前", "跌破下轨后弱势延续，反弹尚未确认",
                  "Jatuh di bawah pita bawah, kelemahan berlanjut — pembalikan belum terlihat")
    if d.get("bear_align") or (has60 and close < ma20 < ma60 and (not has120 or ma60 < ma120) and not ind["ma60_up5"]):
        if has120:
            return _b("60·120일선 하락 역배열, 장기 추세 약세", "Bearish 60/120-day alignment — long-term downtrend",
                      "60・120日線下落の逆配列、長期トレンドは弱気", "60/120日均线下行空头排列，长期趋势偏弱",
                      "Susunan bearish MA 60/120 hari menurun — tren jangka panjang lemah")
        return _b("60일선 하락·역배열, 장기 추세 약세(120일선 미산출)",
                  "Bearish alignment with falling 60-day MA (120-day MA unavailable)",
                  "60日線下落・逆配列、長期トレンドは弱気（120日線未算出）",
                  "60日均线下行且空头排列，长期趋势偏弱（未计算120日均线）",
                  "Susunan bearish dengan MA 60 hari menurun (MA 120 hari belum tersedia)")
    if high60 and close >= high60 * 0.97:
        return _b(f"60일 고점 {short_price(high60, currency)} 대비 {dd:+.1f}%, 저항 테스트 구간",
                  f"{dd:+.1f}% vs 60-day high — testing resistance",
                  f"60日高値 {short_price_ja(high60, currency)} 比 {dd:+.1f}%、レジスタンス試しの局面",
                  f"较60日高点 {short_price_zh(high60, currency)} {dd:+.1f}%，处于测试阻力区间",
                  f"{dd:+.1f}% dari tertinggi 60 hari — menguji resistance")
    if d["structure"] >= 12 and not ind["bb_upper_expanding"]:
        return _b("20·60·120일선 정배열 유지, 볼린저 상단 확장은 둔화",
                  "Aligned 20/60/120-day MAs; upper-band expansion slowing",
                  "20・60・120日線の順配列を維持、上バンドの拡大は鈍化",
                  "维持20/60/120日均线多头排列，布林上轨扩张放缓",
                  "MA 20/60/120 hari tetap tersusun naik; pelebaran pita atas melambat")
    if d.get("above_mid") and ind["bb_upper_expanding"]:
        return _b("볼린저 중심선 위, 상단 방향 확장 구간", "Above Bollinger midline with expanding upper band",
                  "ボリンジャー中心線の上、上バンドが上方向へ拡大", "位于布林中轨上方，上轨向上扩张",
                  "Di atas garis tengah Bollinger dengan pita atas melebar")
    if close > ma20 and ma20 is not None and ind["low"] <= ma20 * 1.01:
        return _b("20일선 위에서 지지 확인 중", "Holding above the 20-day MA",
                  "20日線の上でサポートを確認中", "在20日均线上方确认支撑",
                  "Bertahan di atas MA 20 hari")
    if abs(chg) >= 7:
        kind_txt = "급등" if chg > 0 else "급락"
        kind_en = "surge" if chg > 0 else "plunge"
        kind_ja = "急騰" if chg > 0 else "急落"
        kind_zh = "大涨" if chg > 0 else "大跌"
        kind_id = "melonjak" if chg > 0 else "terjun"
        return _b(f"당일 {chg:+.1f}% {kind_txt}, 2거래일 유지 여부 확인 필요",
                  f"{chg:+.1f}% {kind_en} today — needs 2-day confirmation",
                  f"本日 {chg:+.1f}% の{kind_ja}、2営業日続くか要確認",
                  f"当日 {chg:+.1f}% {kind_zh}，需确认能否延续两个交易日",
                  f"{chg:+.1f}% {kind_id} hari ini — perlu konfirmasi 2 hari")
    if ind["high20"] and close and (ind["high20"] - ind["low20"]) / close <= 0.10:
        return _b(f"최근 20일 {short_price(ind['low20'], currency)}~{short_price(ind['high20'], currency)} 박스권 내 등락",
                  f"Range-bound between {short_price_en(ind['low20'], currency)} and {short_price_en(ind['high20'], currency)} over 20 days",
                  f"直近20日は {short_price_ja(ind['low20'], currency)}〜{short_price_ja(ind['high20'], currency)} のボックス圏内で推移",
                  f"近20日于 {short_price_zh(ind['low20'], currency)}~{short_price_zh(ind['high20'], currency)} 箱体内波动",
                  f"Bergerak dalam kisaran {short_price_id(ind['low20'], currency)}–{short_price_id(ind['high20'], currency)} selama 20 hari")
    if dd is not None and dd <= -10:
        line = "20일선" if close >= ma20 else ("60일선" if has60 and close >= ma60 else "120일선")
        line_en = "20-day" if close >= ma20 else ("60-day" if has60 and close >= ma60 else "120-day")
        line_ja = line.replace("일선", "日線")
        line_zh = line.replace("20일선", "20日均线").replace("60일선", "60日均线").replace("120일선", "120日均线")
        line_id = line_en.replace("day", "hari")
        return _b(f"고점 대비 {dd:.1f}% 조정, {line} 안착 여부 확인 중",
                  f"Down {abs(dd):.1f}% from high — watching for a hold of the {line_en} MA",
                  f"高値比 {dd:.1f}% 調整、{line_ja}への定着を確認中",
                  f"较高点回落 {abs(dd):.1f}%，关注能否在{line_zh}企稳",
                  f"Turun {abs(dd):.1f}% dari puncak — menanti ketahanan di MA {line_id}")
    if close > ma20:
        return _b("20일선 위에서 지지 확인 중", "Holding above the 20-day MA",
                  "20日線の上でサポートを確認中", "在20日均线上方确认支撑",
                  "Bertahan di atas MA 20 hari")
    return _b("뚜렷한 추세 없음, 방향 확인 필요", "No clear trend — direction unconfirmed",
              "明確なトレンドなし、方向の確認が必要", "无明显趋势，方向有待确认",
              "Tren belum jelas — arah perlu dikonfirmasi")


def flow_phrase(ind, scored):
    d = scored["details"]["flow"]
    chg = ind["change_pct"] or 0.0
    if d.get("model") == "volume":
        vr = d["volume_ratio_pct"]
        vs_ja, vs_zh = _tr(d["volume_state_en"])
        vs_id = _tr_id(d["volume_state_en"])
        parts_ko = [f"거래대금 20일 평균 대비 {vr:.0f}% ({d['volume_state']})"]
        parts_en = [f"Turnover {vr:.0f}% of 20-day average ({d['volume_state_en']})"]
        parts_ja = [f"売買代金は20日平均比 {vr:.0f}%・{vs_ja}"]
        parts_zh = [f"成交额为20日平均的 {vr:.0f}%・{vs_zh}"]
        parts_id = [f"Nilai transaksi {vr:.0f}% dari rata-rata 20 hari ({vs_id})"]
        if d.get("tv_trend_ratio_pct") is not None:
            tv_ja_full, tv_zh_full = _tr(d["tv_state_en"])
            tv_id_full = _tr_id(d["tv_state_en"])
            parts_ko.append(f"5일 자금흐름 {d['tv_trend_ratio_pct']:.0f}% ({d['tv_state'].split('— ')[-1]})")
            parts_en.append(f"5-day flow trend {d['tv_trend_ratio_pct']:.0f}% ({d['tv_state_en'].split('— ')[-1]})")
            parts_ja.append(f"5日資金フロー {d['tv_trend_ratio_pct']:.0f}%（{tv_ja_full.split('— ')[-1]}）")
            parts_zh.append(f"5日资金流向 {d['tv_trend_ratio_pct']:.0f}%（{tv_zh_full.split('— ')[-1]}）")
            parts_id.append(f"tren arus 5 hari {d['tv_trend_ratio_pct']:.0f}% ({tv_id_full.split(' — ')[-1].split('— ')[-1]})")
        return _b(" · ".join(parts_ko), " · ".join(parts_en), " · ".join(parts_ja), " · ".join(parts_zh), " · ".join(parts_id))
    if d["both_buy_days"] >= 3:
        return _b(f"최근 5거래일 중 {d['both_buy_days']}일 외국인·기관 동반 순매수",
                  f"Foreign & institutional net buying together on {d['both_buy_days']} of the last 5 sessions",
                  f"直近5営業日のうち{d['both_buy_days']}日、外国人・機関が同時に純買い",
                  f"近5个交易日中有{d['both_buy_days']}日外资与机构同步净买入",
                  f"Beli bersih gabungan asing & institusi pada {d['both_buy_days']} dari 5 sesi terakhir")
    if d["foreign_consec_buy"] >= 3:
        return _b(f"외국인 {d['foreign_consec_buy']}거래일 연속 순매수", f"Foreign investors net bought {d['foreign_consec_buy']} sessions in a row",
                  f"外国人が{d['foreign_consec_buy']}営業日連続で純買い", f"外资连续{d['foreign_consec_buy']}个交易日净买入",
                  f"Asing beli bersih {d['foreign_consec_buy']} sesi berturut-turut")
    if d["organ_net_sum"] > 0 and d["foreign_net_sum"] < 0:
        return _b("기관 순매수 우위, 외국인은 순매도", "Institutions net buyers; foreign investors net sellers",
                  "機関は純買い優勢、外国人は純売り", "机构净买入占优，外资净卖出",
                  "Institusi beli bersih; asing jual bersih")
    if d["foreign_net_sum"] < 0 and d["organ_net_sum"] < 0 and d.get("individual_net_sum", 0) > 0:
        return _b("외국인·기관 순매도 우위, 개인은 매수 중", "Foreign & institutional selling; retail buying",
                  "外国人・機関は純売り優勢、個人は買い", "外资与机构净卖出占优，散户在买入",
                  "Asing & institusi jual bersih; ritel membeli")
    if d["volume_ratio_pct"] >= 140 and chg >= 0:
        return _b(f"거래량 20일 평균 대비 {d['volume_ratio_pct']:.0f}%, 상승 동반", f"Volume {d['volume_ratio_pct']:.0f}% of 20-day average, accompanying a rise",
                  f"出来高は20日平均比 {d['volume_ratio_pct']:.0f}%、上昇を伴う", f"成交量为20日平均的 {d['volume_ratio_pct']:.0f}%，伴随上涨",
                  f"Volume {d['volume_ratio_pct']:.0f}% dari rata-rata 20 hari, mengiringi kenaikan")
    if d["volume_ratio_pct"] >= 140:
        return _b("거래량 급증 동반 하락, 매물 출회 구간", "Volume surge on a decline — distribution",
                  "出来高急増を伴う下落、売り出しの局面", "放量下跌，抛压释放阶段",
                  "Volume melonjak saat harga turun — fase distribusi")
    if d["volume_ratio_pct"] < 80:
        return _b(f"거래량 20일 평균 대비 {d['volume_ratio_pct']:.0f}%, 관심 감소 구간", f"Volume {d['volume_ratio_pct']:.0f}% of 20-day average — fading interest",
                  f"出来高は20日平均比 {d['volume_ratio_pct']:.0f}%、関心低下の局面", f"成交量为20日平均的 {d['volume_ratio_pct']:.0f}%，关注度下降",
                  f"Volume {d['volume_ratio_pct']:.0f}% dari rata-rata 20 hari — minat meredup")
    if d["both_buy_days"] + d["single_buy_days"] >= 3:
        return _b(f"최근 5거래일 중 {d['both_buy_days'] + d['single_buy_days']}일 순매수(동반 {d['both_buy_days']}일)",
                  f"Net buying on {d['both_buy_days'] + d['single_buy_days']} of 5 sessions (both {d['both_buy_days']})",
                  f"直近5営業日のうち{d['both_buy_days'] + d['single_buy_days']}日純買い（同時 {d['both_buy_days']}日）",
                  f"近5个交易日中有{d['both_buy_days'] + d['single_buy_days']}日净买入（同步 {d['both_buy_days']} 日）",
                  f"Beli bersih {d['both_buy_days'] + d['single_buy_days']} dari 5 sesi (gabungan {d['both_buy_days']} hari)")
    return _b("외인·기관 수급 혼조, 거래량 보통", "Mixed institutional/foreign flows; normal volume",
              "外国人・機関の需給は混在、出来高は平常", "外资与机构资金流向不一，成交量一般",
              "Arus institusi/asing campuran; volume normal")


def value_phrase(ind, scored, model="five", region="KR"):
    v = scored["details"]["value"]
    if model == "etf4":
        return _b("ETF — 개별 기업 실적이 아닌 지수·바스켓 지표 기준(가치 축 미적용)",
                  "ETF — index/basket indicators, not company earnings (valuation axis not applied)",
                  "ETF — 個別企業の業績ではなく指数・バスケット指標基準（バリュエーション軸は非適用）",
                  "ETF — 以指数/篮子指标为准，非个股业绩（不适用估值轴）",
                  "ETF — indikator indeks/keranjang, bukan laba perusahaan (axis valuasi tidak diterapkan)")
    per, pbr, divy = v.get("per"), v.get("pbr"), v.get("div_yield")
    ind_per, ind_pbr = v.get("industry_per"), v.get("industry_pbr")
    rel_per, rel_pbr = v.get("rel_per"), v.get("rel_pbr")
    peer = v.get("peer_label") or "업종"
    peer_ja, peer_zh = i18n.peer_label_tr(v.get("peer_label_en"), v.get("peer_label"), region)
    peer_id = i18n_id.peer_label_tr_id(v.get("peer_label_en"), v.get("peer_label"), region)

    if per is None or per <= 0:
        if v.get("eps") is not None and v["eps"] <= 0:
            return _b("적자 구간, PER 산출 제한 · 가치 50 중립", "Loss-making — P/E not applicable; valuation neutral (50)",
                      "赤字局面のためPER算出制限 · バリュエーション50は中立", "亏损区间，PER无法计算 · 估值50中性",
                      "Merugi — PER tidak berlaku; valuasi netral (50 poin)")
        return _b("밸류에이션 데이터 부족 · 가치 50 중립", "Valuation data unavailable — neutral (50)",
                  "バリュエーションデータ不足 · バリュエーション50は中立", "估值数据不足 · 估值50中性",
                  "Data valuasi tidak tersedia — netral (50 poin)")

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

    def seg_ja(label, val, ind_val, rel):
        if rel is None or not ind_val:
            return f"{label} {val:.2f}倍"
        gap = (1 - rel) * 100.0
        if rel <= 0.95:
            return f"{label} {val:.2f}倍、平均より {gap:.0f}%低い"
        if rel >= 1.05:
            return f"{label} {val:.2f}倍、平均より {-gap:.0f}%高い"
        return f"{label} {val:.2f}倍、平均並み"

    def seg_zh(label, val, ind_val, rel):
        if rel is None or not ind_val:
            return f"{label} {val:.2f}倍"
        gap = (1 - rel) * 100.0
        if rel <= 0.95:
            return f"{label} {val:.2f}倍，低于平均 {gap:.0f}%"
        if rel >= 1.05:
            return f"{label} {val:.2f}倍，高于平均 {-gap:.0f}%"
        return f"{label} {val:.2f}倍，与平均持平"

    def seg_id(label, val, ind_val, rel):
        if rel is None or not ind_val:
            return f"{label} {val:.2f}x"
        gap = (1 - rel) * 100.0
        if rel <= 0.95:
            return f"{label} {val:.2f}x, {gap:.0f}% di bawah rata-rata"
        if rel >= 1.05:
            return f"{label} {val:.2f}x, {-gap:.0f}% di atas rata-rata"
        return f"{label} {val:.2f}x, sejalan dengan rata-rata"

    if pbr is None or pbr <= 0:
        return _b(seg_ko("PER", per, ind_per, rel_per) + " · PBR 미산출",
                  seg_en("P/E", per, ind_per, rel_per) + " · P/B n/a",
                  seg_ja("PER", per, ind_per, rel_per) + " · PBR未算出",
                  seg_zh("PER", per, ind_per, rel_per) + " · PBR未计算",
                  seg_id("PER", per, ind_per, rel_per) + " · PBR n/a")
    dev_per = abs((rel_per or 1) - 1)
    dev_pbr = abs((rel_pbr or 1) - 1)
    pk = seg_ko("PER", per, ind_per, rel_per) if dev_per >= dev_pbr else seg_ko("PBR", pbr, ind_pbr, rel_pbr)
    pe = seg_en("P/E", per, ind_per, rel_per) if dev_per >= dev_pbr else seg_en("P/B", pbr, ind_pbr, rel_pbr)
    pj = seg_ja("PER", per, ind_per, rel_per) if dev_per >= dev_pbr else seg_ja("PBR", pbr, ind_pbr, rel_pbr)
    pz = seg_zh("PER", per, ind_per, rel_per) if dev_per >= dev_pbr else seg_zh("PBR", pbr, ind_pbr, rel_pbr)
    pi = seg_id("PER", per, ind_per, rel_per) if dev_per >= dev_pbr else seg_id("PBR", pbr, ind_pbr, rel_pbr)
    ko_parts, en_parts, ja_parts, zh_parts, id_parts = [pk], [pe], [pj], [pz], [pi]
    if divy is not None and divy >= 1.5:
        ko_parts.append(f"배당수익률 {divy:.2f}%")
        en_parts.append(f"dividend yield {divy:.2f}%")
        ja_parts.append(f"配当利回り {divy:.2f}%")
        zh_parts.append(f"股息率 {divy:.2f}%")
        id_parts.append(f"imbal hasil dividen {divy:.2f}%")
    elif dev_per >= 0.05 or dev_pbr >= 0.05:
        ko_parts.append(seg_ko("PBR", pbr, ind_pbr, rel_pbr) if dev_per >= dev_pbr else seg_ko("PER", per, ind_per, rel_per))
        en_parts.append(seg_en("P/B", pbr, ind_pbr, rel_pbr) if dev_per >= dev_pbr else seg_en("P/E", per, ind_per, rel_per))
        ja_parts.append(seg_ja("PBR", pbr, ind_pbr, rel_pbr) if dev_per >= dev_pbr else seg_ja("PER", per, ind_per, rel_per))
        zh_parts.append(seg_zh("PBR", pbr, ind_pbr, rel_pbr) if dev_per >= dev_pbr else seg_zh("PER", per, ind_per, rel_per))
        id_parts.append(seg_id("PBR", pbr, ind_pbr, rel_pbr) if dev_per >= dev_pbr else seg_id("PER", per, ind_per, rel_per))
    ko = " · ".join(ko_parts)
    en = " · ".join(en_parts)
    ja = " · ".join(ja_parts)
    zh = " · ".join(zh_parts)
    idt = " · ".join(id_parts)
    # 비교 기준 라벨 (KR: 업종 / 해외: 섹터)
    ko += f" ({peer} 기준)"
    en += f" (vs {v.get('peer_label_en') or 'peer average'})"
    ja += f"（{peer_ja}基準）"
    zh += f"（较{peer_zh}）"
    idt += f" (vs {peer_id})"
    return _b(ko, en, ja, zh, idt)


def indicators_phrase(ind, scored, currency="KRW", model="five", bench=None):
    lv = scored["levels"]
    lev = bool(scored.get("flags", {}).get("leveraged"))
    cap_note = " (상한 적용)" if (lev and lv.get("exit_capped")) else ""
    cap_note_en = " (capped)" if (lev and lv.get("exit_capped")) else ""
    cap_note_ja = "（上限適用）" if (lev and lv.get("exit_capped")) else ""
    cap_note_zh = "（已适用上限）" if (lev and lv.get("exit_capped")) else ""
    cap_note_id = " (dibatasi)" if (lev and lv.get("exit_capped")) else ""
    d_rs = scored["details"]["rs"]
    d_mom = scored["details"]["momentum"]
    sp = lambda x: _full_price(x, currency)  # noqa: E731
    sp_en = lambda x: full_price_en(x, currency)  # noqa: E731
    sp_ja = lambda x: full_price_ja(x, currency)  # noqa: E731
    sp_zh = lambda x: full_price_zh(x, currency)  # noqa: E731
    sp_id = lambda x: full_price_id(x, currency)  # noqa: E731
    rb_ja, rb_zh = _tr(lv["resistance_basis_en"])
    rb_id = _tr_id(lv["resistance_basis_en"])
    rb_ko = lv["resistance_basis"].replace(" 기준", "")
    rb_en = lv["resistance_basis_en"]
    # 지지 하단 == 지지 상단(단일가)이면 범위 'A~A' 대신 단일 가격만 표기
    single = round(float(lv["support_min"])) == round(float(lv["support_max"]))
    res_c = lv.get("pct_to_resistance_from_close")
    exit_c = lv.get("pct_to_exit_from_close")

    def _pc(v):
        return f"{v:+.2f}%" if abs(v) < 0.1 else f"{v:+.1f}%"
    res_c_t = _pc(res_c) if res_c is not None else ""
    exit_c_t = _pc(exit_c) if exit_c is not None else ""
    ko = [
        (f"지지 {sp(lv['support_min'])}" if single else f"지지 {sp(lv['support_min'])}~{sp(lv['support_max'])}"),
        f"저항 {sp(lv['resistance'])}({rb_ko})",
        f"이탈 {sp(lv['exit'])}" + cap_note,
        f"지지평균 대비 저항 {lv['pct_to_resistance_from_support']:+.1f}%·이탈 {lv['pct_to_exit_from_support']:+.1f}%"
        + (f", 현재가 대비 저항 {res_c_t}·이탈 {exit_c_t}" if res_c is not None and exit_c is not None else "")
        + " (기준가 대비 ±10% 참조 구간)",
    ]
    en = [
        (f"Support {sp_en(lv['support_min'])}" if single else f"Support {sp_en(lv['support_min'])}–{sp_en(lv['support_max'])}"),
        f"Resistance {sp_en(lv['resistance'])} ({rb_en})",
        f"Downside ref {sp_en(lv['exit'])}" + cap_note_en,
        f"vs support avg: resistance {lv['pct_to_resistance_from_support']:+.1f}%, downside ref {lv['pct_to_exit_from_support']:+.1f}%"
        + (f"; vs current price: resistance {res_c_t}, downside ref {exit_c_t}" if res_c is not None and exit_c is not None else "")
        + " (±10% reference band from close)",
    ]
    ja = [
        (f"サポート {sp_ja(lv['support_min'])}" if single else f"サポート {sp_ja(lv['support_min'])}〜{sp_ja(lv['support_max'])}"),
        f"レジスタンス {sp_ja(lv['resistance'])}（{rb_ja}）",
        f"下値参考 {sp_ja(lv['exit'])}" + cap_note_ja,
        f"サポート平均比：レジスタンス {lv['pct_to_resistance_from_support']:+.1f}%・下値参考 {lv['pct_to_exit_from_support']:+.1f}%"
        + (f"、現在値比：レジスタンス {res_c_t}・下値参考 {exit_c_t}" if res_c is not None and exit_c is not None else "")
        + "（終値比 ±10% 参考レンジ）",
    ]
    zh = [
        (f"支撑 {sp_zh(lv['support_min'])}" if single else f"支撑 {sp_zh(lv['support_min'])}~{sp_zh(lv['support_max'])}"),
        f"阻力 {sp_zh(lv['resistance'])}（{rb_zh}）",
        f"下行参考 {sp_zh(lv['exit'])}" + cap_note_zh,
        f"较支撑均值：阻力 {lv['pct_to_resistance_from_support']:+.1f}%·下行参考 {lv['pct_to_exit_from_support']:+.1f}%"
        + (f"；较现价：阻力 {res_c_t}·下行参考 {exit_c_t}" if res_c is not None and exit_c is not None else "")
        + "（较收盘价 ±10% 参考区间）",
    ]
    idt = [
        (f"Support {sp_id(lv['support_min'])}" if single else f"Support {sp_id(lv['support_min'])}–{sp_id(lv['support_max'])}"),
        f"Resistance {sp_id(lv['resistance'])} ({rb_id})",
        f"Referensi bawah {sp_id(lv['exit'])}" + cap_note_id,
        f"vs rata-rata support: resistance {lv['pct_to_resistance_from_support']:+.1f}%, referensi bawah {lv['pct_to_exit_from_support']:+.1f}%"
        + (f"; vs harga saat ini: resistance {res_c_t}, referensi bawah {exit_c_t}" if res_c is not None and exit_c is not None else "")
        + " (rentang referensi ±10% dari penutupan)",
    ]
    # 변동성 라벨 3단계 — vol_badge_html 과 같은 경계(고변동성 ≥ 6% · 중간 변동성 3~6% · 저변동성 < 3%)
    if ind["atr_pct"] is not None and ind["atr_pct"] >= 6.0:
        ko.append(f"ATR(14) {ind['atr_pct']:.1f}%로 변동성 큼")
        en.append(f"ATR(14) {ind['atr_pct']:.1f}% — high volatility")
        ja.append(f"ATR(14) {ind['atr_pct']:.1f}% でボラティリティが高い")
        zh.append(f"ATR(14) {ind['atr_pct']:.1f}%，波动较大")
        idt.append(f"ATR(14) {ind['atr_pct']:.1f}% — volatilitas tinggi")
    elif ind["atr_pct"] is not None and ind["atr_pct"] >= 3.0:
        ko.append(f"ATR(14) {ind['atr_pct']:.1f}%로 중간 변동성")
        en.append(f"ATR(14) {ind['atr_pct']:.1f}% — medium volatility")
        ja.append(f"ATR(14) {ind['atr_pct']:.1f}% で中ボラティリティ")
        zh.append(f"ATR(14) {ind['atr_pct']:.1f}%，波动中等")
        idt.append(f"ATR(14) {ind['atr_pct']:.1f}% — volatilitas sedang")
    if ind["rsi"] is not None and ind["rsi"] >= 70:
        ko.append(f"RSI(14) {ind['rsi']:.1f} 과열 경계")
        en.append(f"RSI(14) {ind['rsi']:.1f} — overbought watch")
        ja.append(f"RSI(14) {ind['rsi']:.1f} 過熱警戒")
        zh.append(f"RSI(14) {ind['rsi']:.1f} 超买警戒")
        idt.append(f"RSI(14) {ind['rsi']:.1f} — waspada overbought")
    elif d_mom.get("rebound"):
        ko.append(f"RSI(14) 30 이하에서 {ind['rsi']:.1f}로 회복")
        en.append(f"RSI(14) recovered to {ind['rsi']:.1f} from ≤30")
        ja.append(f"RSI(14) 30以下から {ind['rsi']:.1f} へ回復")
        zh.append(f"RSI(14) 从30以下回升至 {ind['rsi']:.1f}")
        idt.append(f"RSI(14) pulih ke {ind['rsi']:.1f} dari ≤30")
    if d_rs.get("excess10_pp") is not None and d_rs.get("excess20_pp") is not None:
        bench_ko = d_rs.get("benchmark_label") or "지수"
        bench_en = d_rs.get("benchmark_label_en") or "benchmark"
        bench_ja = (bench[0] if bench and bench[0] else bench_en)
        bench_zh = (bench[1] if bench and bench[1] else bench_en)
        bench_id = (bench[2] if bench and len(bench) > 2 and bench[2] else bench_en)
        ko.append(f"{bench_ko} 대비 10일 {d_rs['excess10_pp']:+.1f}%p·20일 {d_rs['excess20_pp']:+.1f}%p")
        en.append(f"vs {bench_en}: 10-day {d_rs['excess10_pp']:+.1f}%p, 20-day {d_rs['excess20_pp']:+.1f}%p")
        ja.append(f"{bench_ja}比 10日 {d_rs['excess10_pp']:+.1f}%p・20日 {d_rs['excess20_pp']:+.1f}%p")
        zh.append(f"较{bench_zh} 10日 {d_rs['excess10_pp']:+.1f}%p·20日 {d_rs['excess20_pp']:+.1f}%p")
        idt.append(f"vs {bench_id}: 10 hari {d_rs['excess10_pp']:+.1f}%p, 20 hari {d_rs['excess20_pp']:+.1f}%p")
    return _b(" · ".join(ko), " · ".join(en), " · ".join(ja), " · ".join(zh), " · ".join(idt))



def _v8_num(v, nd=2, dash="–"):
    return dash if v is None else f"{float(v):.{nd}f}"


def v8_trend_phrase(f):
    """v8 TrendFlow 추세 3피처(200일선 위·50>200·250일 범위 위치)."""
    abv = bool(f.get("abv200"))
    a50 = bool(f.get("a50"))
    pos = f.get("pos250")
    pos_txt = {lg: (f"{pos:.0f}%" if pos is not None else ("n/a")) for lg in ("ko", "en", "ja", "zh", "id")}
    poslab = {"ko": "250일 고저 범위 내", "en": "of the 250-day range", "ja": "250日高安レンジ内", "zh": "250日高低区间内", "id": "rentang 250 hari"}
    ko = f"200일선 {'위' if abv else '아래'} · 50일선 {'>' if a50 else '<'} 200일선 · {poslab['ko']} {pos_txt['ko']}"
    en = f"{'Above' if abv else 'Below'} 200-day MA · 50-day MA {'>' if a50 else '<'} 200-day MA · {pos_txt['en']} {poslab['en']}"
    ja = f"200日線の{'上' if abv else '下'} · 50日線 {'>' if a50 else '<'} 200日線 · {poslab['ja']} {pos_txt['ja']}"
    zh = f"200日均线{'上方' if abv else '下方'} · 50日均线 {'>' if a50 else '<'} 200日均线 · {poslab['zh']} {pos_txt['zh']}"
    idt = f"{'Di atas' if abv else 'Di bawah'} MA 200 hari · MA 50 {'>' if a50 else '<'} MA 200 · posisi {poslab['id']} {pos_txt['id']}"
    return _b(ko, en, ja, zh, idt)


def v8_flow_phrase(f):
    """v8 TrendFlow 거래량·거래대금 3피처(5/20 거래량·5/20 거래대금 추세·당일 거래량 비율)."""
    vr, tv, dv = f.get("vr5"), f.get("tvt"), f.get("dayvol")
    a, b, c = _v8_num(vr), _v8_num(tv), _v8_num(dv)
    ko = f"5일/20일 거래량 비율 {a} · 5일/20일 거래대금 추세 {b} · 당일 거래량 비율 {c}"
    en = f"5d/20d volume ratio {a} · 5d/20d turnover trend {b} · today's volume ratio {c}"
    ja = f"5日/20日出来高比 {a} · 5日/20日売買代金トレンド {b} · 当日出来高比 {c}"
    zh = f"5日/20日成交量比 {a} · 5日/20日成交额趋势 {b} · 当日成交量比 {c}"
    idt = f"rasio volume 5h/20h {a} · tren nilai transaksi 5h/20h {b} · rasio volume hari ini {c}"
    return _b(ko, en, ja, zh, idt)

def build_phrases(ind, scored, currency="KRW", region="KR", bench=None):
    model = scored.get("model", "five")
    if model == "v8":
        tags = [("#추세", "#Trend", "#トレンド", "#趋势", "#Tren"), ("#거래량·대금", "#Volume & Value", "#出来高・売買代金", "#成交量·成交额", "#Volume & Nilai"),
                ("#가치", "#Valuation", "#バリュエーション", "#估值", "#Valuasi"), ("#지표해석", "#Levels", "#指標解説", "#指标解读", "#Level")]
        vf = (scored.get("v8") or {}).get("features") or {}
        texts = [v8_trend_phrase(vf), v8_flow_phrase(vf),
                 value_phrase(ind, scored, model="five", region=region),
                 indicators_phrase(ind, scored, currency=currency, model="five", bench=bench)]
        keys = ["trend", "flow", "value", "indicators"]
        out = {"ko": {}, "en": {}, "ja": {}, "zh": {}, "id": {}}
        for i, k in enumerate(keys):
            out["ko"][k] = {"tag": tags[i][0], "text": texts[i]["ko"]}
            out["en"][k] = {"tag": tags[i][1], "text": texts[i]["en"]}
            out["ja"][k] = {"tag": tags[i][2], "text": texts[i]["ja"]}
            out["zh"][k] = {"tag": tags[i][3], "text": texts[i]["zh"]}
            out["id"][k] = {"tag": tags[i][4], "text": texts[i]["id"]}
        return out
    if model == "etf4":
        tags = [("#추세", "#Trend", "#トレンド", "#趋势", "#Tren"), ("#자금흐름", "#Volume & Flow", "#資金フロー", "#资金流向", "#Arus Volume"),
                ("#ETF", "#ETF", "#ETF", "#ETF", "#ETF"), ("#지표해석", "#Levels", "#指標解説", "#指标解读", "#Level")]
    elif scored.get("kind") == "stock" and scored["details"]["flow"].get("model") == "volume":
        tags = [("#추세", "#Trend", "#トレンド", "#趋势", "#Tren"), ("#거래대금", "#Volume & Flow", "#売買代金", "#成交额", "#Nilai Transaksi"),
                ("#가치", "#Valuation", "#バリュエーション", "#估值", "#Valuasi"), ("#지표해석", "#Levels", "#指標解説", "#指标解读", "#Level")]
    else:
        tags = [("#추세", "#Trend", "#トレンド", "#趋势", "#Tren"), ("#수급", "#Volume & Flow", "#需給", "#供需", "#Arus"),
                ("#가치", "#Valuation", "#バリュエーション", "#估值", "#Valuasi"), ("#지표해석", "#Levels", "#指標解説", "#指标解读", "#Level")]

    tr = trend_phrase(ind, scored, model=model, currency=currency)
    fl = flow_phrase(ind, scored)
    va = value_phrase(ind, scored, model=model, region=region)
    it = indicators_phrase(ind, scored, currency=currency, model=model, bench=bench)
    keys = ["trend", "flow", "value", "indicators"]
    texts = [tr, fl, va, it]
    out = {"ko": {}, "en": {}, "ja": {}, "zh": {}, "id": {}}
    for i, k in enumerate(keys):
        out["ko"][k] = {"tag": tags[i][0], "text": texts[i]["ko"]}
        out["en"][k] = {"tag": tags[i][1], "text": texts[i]["en"]}
        out["ja"][k] = {"tag": tags[i][2], "text": texts[i]["ja"]}
        out["zh"][k] = {"tag": tags[i][3], "text": texts[i]["zh"]}
        out["id"][k] = {"tag": tags[i][4], "text": texts[i]["id"]}
    return out
