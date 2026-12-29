#!/usr/bin/env python3
"""StockTier — '심플 한줄평' (one-liner) 분류기 + 문구 테이블 (주식 · ETF 공용).

한 곳(이 파일)에서 상태 분기 규칙과 5개국어 문구를 관리하고,
  · 본 사이트 정적 상세 페이지(build_seo.stock_page) → stock_one_liner()
  · ETF 정적 상세 페이지(etf_build.detail_page) → etf_one_liner()
  · 본 사이트 인터랙티브 상세 모달(site/_src/script.js) → build_template.py 가 js_snippet() 을 script.js 자리표시자에 주입
에 함께 쓴다.

톤 규칙
  · 숫자·지표 설명을 반복하지 않는 짧은 1줄 평가.
  · 금지어: entry signal · Entry Zone · BUY (매매 신호·주문 권유 표현 절대 금지).
"""
from __future__ import annotations

import json

LANGS5 = ("ko", "en", "ja", "zh", "id")

# 한줄평 라벨 (모달·상세 상단 캡션)
LABEL = {
    "ko": "한 줄평",
    "en": "One-liner",
    "ja": "ひとこと評価",
    "zh": "一句话点评",
    "id": "Ringkasan singkat",
}

# 분기 상태별 5개국어 1줄평 — 짧고 심플한 톤(숫자·지표 반복 없음)
TEXTS = {
    # ---- 주식·ETF 공통 ----
    "upgrade_jump": {
        "ko": "거래량 붙으며 상위권으로 치고 올라온 흐름, 단기 숨 고르기만 체크",
        "en": "Climbing fast on volume — watch for a brief breather before any follow-through",
        "ja": "出来高を伴って上位へ駆け上がった流れ、短期的な一服だけ確認を",
        "zh": "成交量放大、快速冲进上位区间，只需留意短线喘口气",
        "id": "Naik cepat dengan volume — cukup perhatikan jeda singkat sebelum lanjut",
    },
    "s_extended": {
        "ko": "힘은 센데 이미 많이 올라서 추격 시 윗꼬리 물리기 쉬움",
        "en": "Strong trend, but already extended — chasing here risks getting wicked",
        "ja": "勢いは強いがすでに上がりすぎ、追いかけると上ヒゲを食らいやすい",
        "zh": "力度很强但已涨了不少，追击容易吃到上影线",
        "id": "Tren kuat tapi sudah tinggi — mengejar di sini rawan kena sumbu atas",
    },
    "sa_support": {
        "ko": "큰 추세는 살아있고 지지 참고대 부근으로 눈길이 가는 구간",
        "en": "Primary trend intact and now testing its support zone — worth a close look",
        "ja": "大きなトレンドは維持、サポート参考帯付近で注目したい局面",
        "zh": "主趋势仍在，已到支撑参考区附近，值得重点留意",
        "id": "Tren utama masih hidup dan kini di sekitar zona support — layak dicermati",
    },
    "downgrade": {
        "ko": "등급이 한 칸 내려앉은 흐름, 반등이 나와도 추세 회복부터 확인이 먼저",
        "en": "Knocked down a tier — even on a bounce, check that the trend has recovered first",
        "ja": "格付が一段下がった流れ、反発してもトレンド回復の確認が先",
        "zh": "等级下滑一档，即便反弹也要先确认趋势是否恢复",
        "id": "Tier turun satu tingkat — meski memantul, pastikan dulu trennya pulih",
    },
    "s_strong": {
        "ko": "추세와 수급이 모두 앞서가는 자리, 흔들림만 관리하면 되는 구간",
        "en": "Trend and flow both lead the pack — just manage the wobble from here",
        "ja": "トレンドも需給も先行する位置、揺れの管理だけ意識したい局面",
        "zh": "趋势与资金流都处于前列，只需管理好波动",
        "id": "Tren dan arus sama-sama terdepan — cukup kelola gejolaknya",
    },
    "a_extended": {
        "ko": "흐름은 좋지만 단기 과열 기색, 추격보다 호흡을 보는 편이 낫겠음",
        "en": "Good trend but stretched short-term — better to catch your breath than chase",
        "ja": "流れは良いが短期的にやや過熱、追うより一呼吸置きたい",
        "zh": "走势不错但短线略过热，比起追击更宜先缓一缓",
        "id": "Tren bagus tapi jangka pendek agak panas — lebih baik menunggu napas",
    },
    "a_steady": {
        "ko": "흐름은 양호하게 버티는 중, 거래량이 받쳐주는지 한 번 더 보면 좋은 구간",
        "en": "Holding up well — worth one more look at whether volume backs it up",
        "ja": "流れは良好に維持、出来高が支えているかもう一度確認したい局面",
        "zh": "走势保持良好，值得再确认成交量是否跟上",
        "id": "Bertahan dengan baik — layak cek lagi apakah volume ikut mendukung",
    },
    "b_support": {
        "ko": "지지 참고대 부근까지 내려왔지만, 방향 확인 전엔 성급한 판단은 이르다",
        "en": "Back near the support zone, but too early to call it until direction clears up",
        "ja": "サポート参考帯付近まで下がったが、方向確認前に早計は禁物",
        "zh": "已回落到支撑参考区附近，方向确认前不宜操之过急",
        "id": "Sudah dekat zona support, tapi terlalu dini sebelum arahnya jelas",
    },
    "b_mixed": {
        "ko": "방향은 아직 반반, 수급이 한쪽으로 쏠리는지 확인이 먼저",
        "en": "Setup is still split — wait for flow to pick a side",
        "ja": "方向感はまだ半々、需給がどちらかに寄るか確認が先",
        "zh": "方向仍五五开，先看资金流往哪边靠拢",
        "id": "Arah masih imbang — tunggu arus memilih satu sisi dulu",
    },
    "c_downtrend": {
        "ko": "이름값만 보고 들어가기엔 아직 바닥 다진 신호 부족",
        "en": "Big name alone isn't enough yet — no clear base or reversal footprint",
        "ja": "知名度だけで入るにはまだ底固めの兆しが足りない",
        "zh": "只看名气还太早，低位筑底信号仍不足",
        "id": "Nama besar saja belum cukup — belum ada jejak pembentukan dasar",
    },
    "c_weak": {
        "ko": "약세 흐름이 이어지는 자리, 회복 신호가 보일 때까지는 지켜보는 쪽",
        "en": "Still stuck in a weak drift — better to watch until a recovery sign shows",
        "ja": "弱さが続く局面、回復の兆しが見えるまで様子見が無難",
        "zh": "弱势仍在延续，见到回暖信号前先观望更稳妥",
        "id": "Masih terombang-ambing lemah — lebih aman menunggu tanda pemulihan",
    },
    "new_listing": {
        "ko": "상장 이력이 짧은 종목, 추세가 자리 잡을 시간을 조금 더 두고 볼 구간",
        "en": "Short trading history — give the trend a bit more time to settle",
        "ja": "上場からの期間が短く、トレンドが固まるまで少し時間を見たい局面",
        "zh": "上市时间尚短，先给趋势多一点站稳的时间",
        "id": "Riwayat perdagangan masih singkat — beri waktu trennya mapan dulu",
    },
    # ---- ETF 특성 ----
    "etf_leverage": {
        "ko": "레버리지·인버스는 변동성 잠식이 커서 장기 보유와는 거리 있음",
        "en": "Leverage or inverse — volatility decay makes it a short-term tool at best",
        "ja": "レバレッジ・インバースは変動性の目減りが大きく、長期保有向きではない",
        "zh": "杠杆·反向产品波动损耗大，不适合长期持有",
        "id": "Leverage atau inverse — peluruhan volatilitas membuatnya hanya untuk jangka pendek",
    },
    "etf_cash_sa": {
        "ko": "현금성·단기채라 변동성은 낮지만 자본 차익 성격과는 다름",
        "en": "Cash-like or short-term bond — low volatility, not built for capital gains",
        "ja": "現金・短期債タイプで変動は低いが、値上がり益向けの性格ではない",
        "zh": "现金类·短债品种波动低，但并非追求资本利得的产品",
        "id": "Seperti kas atau obligasi jangka pendek — volatilitas rendah, bukan untuk capital gain",
    },
    "etf_cash": {
        "ko": "현금성·단기채라 등급보다는 이자·파킹 용도로 보는 상품",
        "en": "Cash-like or short-term bond — think of it as a parking spot, not a growth play",
        "ja": "現金・短期債タイプで、格付より利息・一時避難の用途で見る商品",
        "zh": "现金类·短债品种，比起分级更适合当利息·停泊用途来看",
        "id": "Seperti kas atau obligasi jangka pendek — lebih sebagai tempat parkir dana",
    },
    "etf_bond_sa": {
        "ko": "금리 흐름을 타는 채권형, 주식처럼 오르내리지 않는다는 점 참고",
        "en": "Driven by rates rather than equities — a different engine from stocks",
        "ja": "金利の流れに沿う債券型、株式とは値動きの理由が違う点に留意",
        "zh": "跟随利率走势的债券型，与股票涨跌逻辑不同需留意",
        "id": "Obligasi yang digerakkan suku bunga — mesinnya berbeda dari saham",
    },
    "etf_bond_weak": {
        "ko": "금리가 버텨주지 못한 채권형, 방향 확인 전엔 지켜보는 편",
        "en": "Rates aren't lending a hand — better to watch until the direction clears",
        "ja": "金利が追い風になっていない債券型、方向確認までは様子見が無難",
        "zh": "利率未能给力的债券型，方向确认前先观望更稳妥",
        "id": "Suku bunga belum menopang — lebih baik menunggu arahnya jelas",
    },
    "etf_commodity": {
        "ko": "원자재 가격에 그대로 얹혀가는 상품, 주식과 움직이는 이유가 다름",
        "en": "Moves with the commodity itself — a different driver from equities",
        "ja": "商品価格にそのまま連動する商品、株式とは動く理由が違う",
        "zh": "直接跟随商品价格的产品，与股票涨跌的驱动因素不同",
        "id": "Bergerak mengikuti harga komoditas — pemicunya berbeda dari saham",
    },
    "etf_dividend_sa": {
        "ko": "배당·인컴 성격이 짙은 흐름, 시세 차익보다 꾸준함 쪽으로 보는 상품",
        "en": "Leans on dividends and income — judge it by consistency, not just price",
        "ja": "配当・インカムの性格が強い流れ、値上がりより安定感で見る商品",
        "zh": "股息·收益属性更明显，比起价差更看重持续性",
        "id": "Kental unsur dividen dan pendapatan — nilainya dari konsistensi, bukan sekadar harga",
    },
    "etf_s_strong": {
        "ko": "자산군 안에서 추세·수급이 가장 앞선 자리, 핵심 축으로 볼 수 있는 구간",
        "en": "Top of its asset class on trend and flow — a reasonable core sleeve",
        "ja": "資産クラス内でトレンド・需給が最も先行、中核として見られる局面",
        "zh": "在同资产类别中趋势与资金流领先，可作为核心配置看待",
        "id": "Teratas di kelas asetnya untuk tren dan arus — layak jadi porsi inti",
    },
    "etf_a_steady": {
        "ko": "자산군 안에서 양호한 흐름, 거래대금이 받쳐주는지 한 번 더 보면 좋은 구간",
        "en": "Solid within its asset class — worth one more check on volume support",
        "ja": "資産クラス内で良好な流れ、売買代金の支えをもう一度確認したい局面",
        "zh": "在同类资产中表现良好，值得再确认成交量能否跟上",
        "id": "Cukup baik di kelas asetnya — layak cek lagi dukungan volumenya",
    },
}

_RANK = {"S": 3, "A": 2, "B": 1, "C": 0}


def _num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    if f != f or f in (float("inf"), float("-inf")):
        return None
    return f


def _rank(g):
    return _RANK.get(str(g or "").upper(), -1)


def _is_extended(close, sup_avg, pos250, rsi, high250):
    """상단/고점 부근(과열) 판정 — 250일 위치 80%+ · RSI 70+ · 250일 고점 98%+ · 지지 평균 위 +7%."""
    if close is None:
        return False
    if pos250 is not None and pos250 >= 80:
        return True
    if rsi is not None and rsi >= 70:
        return True
    if high250 is not None and high250 > 0 and close >= high250 * 0.98:
        return True
    if sup_avg is not None and sup_avg > 0 and close >= sup_avg * 1.07:
        return True
    return False


def classify_stock(s):
    """주식 1줄평 상태 키 — 규칙 순서가 곧 우선순위다."""
    g = str(s.get("grade") or "").upper()
    prev = s.get("prev") or {}
    pg = str(prev.get("grade") or "").upper()
    changed = bool(s.get("grade_changed"))
    lv = s.get("levels") or {}
    ind = s.get("indicators") or {}
    feat = ((s.get("v8") or {}).get("features")) or {}
    flags = s.get("flags") or {}
    close = _num(s.get("close"))
    sup_avg = _num(lv.get("support_avg"))
    sup_max = _num(lv.get("support_max"))
    rsi = _num(ind.get("rsi"))
    pos250 = _num(feat.get("pos250"))
    high250 = _num(ind.get("high250"))
    near_sup = close is not None and sup_max is not None and close <= sup_max * 1.005
    extended = _is_extended(close, sup_avg, pos250, rsi, high250)
    abv200 = feat.get("abv200")
    if flags.get("new_listing"):
        return "new_listing"
    if changed and g in ("S", "A") and pg in ("B", "C"):
        return "upgrade_jump"
    if changed and pg and g and _rank(pg) > _rank(g):
        return "downgrade"
    if g == "S":
        if extended:
            return "s_extended"
        if near_sup:
            return "sa_support"
        return "s_strong"
    if g == "A":
        if extended:
            return "a_extended"
        if near_sup:
            return "sa_support"
        return "a_steady"
    if g == "B":
        if near_sup:
            return "b_support"
        return "b_mixed"
    # C 티어(및 그 외) — 하락 추세 vs 약세 지속
    if (abv200 is not None and abv200 == 0) or flags.get("bear_align"):
        return "c_downtrend"
    return "c_weak"


def classify_etf(it):
    """ETF 1줄평 상태 키 — 자산군 특성(레버리지·현금성·채권·원자재·배당)을 먼저 본다."""
    g = str(it.get("grade") or "").upper()
    prev = it.get("prev") or {}
    pg = str(prev.get("grade") or "").upper()
    changed = bool(it.get("grade_changed"))
    flags = it.get("flags") or {}
    grp = str(it.get("group") or "")
    cat = str(it.get("cat") or "")
    lv = it.get("levels") or {}
    ind = it.get("indicators") or {}
    feat = ((it.get("v8") or {}).get("features")) or {}
    close = _num(it.get("close"))
    sup_avg = _num(lv.get("support_avg"))
    sup_max = _num(lv.get("support_max"))
    rsi = _num(ind.get("rsi"))
    pos250 = _num(feat.get("pos250"))
    high250 = _num(ind.get("high250"))
    near_sup = close is not None and sup_max is not None and close <= sup_max * 1.005
    extended = _is_extended(close, sup_avg, pos250, rsi, high250)
    if flags.get("leveraged") or cat == "inverse":
        return "etf_leverage"
    if cat == "cash":
        return "etf_cash_sa" if g in ("S", "A") else "etf_cash"
    if flags.get("commodity") or "commodity" in grp or cat == "commodity":
        return "etf_commodity"
    if flags.get("bond") or "bond" in grp or "bond" in cat:
        return "etf_bond_sa" if g in ("S", "A") else "etf_bond_weak"
    if changed and g in ("S", "A") and pg in ("B", "C"):
        return "upgrade_jump"
    if changed and pg and g and _rank(pg) > _rank(g):
        return "downgrade"
    if g == "S":
        if extended:
            return "s_extended"
        if near_sup:
            return "sa_support"
        if cat == "dividend":
            return "etf_dividend_sa"
        return "etf_s_strong"
    if g == "A":
        if extended:
            return "a_extended"
        if near_sup:
            return "sa_support"
        if cat == "dividend":
            return "etf_dividend_sa"
        return "etf_a_steady"
    if g == "B":
        if near_sup:
            return "b_support"
        return "b_mixed"
    abv200 = feat.get("abv200")
    if abv200 is not None and abv200 == 0:
        return "c_downtrend"
    return "c_weak"


def stock_one_liner(s):
    """(상태 키, {lang: 문구}) — 주식."""
    key = classify_stock(s)
    return key, TEXTS[key]


def etf_one_liner(it):
    """(상태 키, {lang: 문구}) — ETF."""
    key = classify_etf(it)
    return key, TEXTS[key]


def js_snippet():
    """template.html 인라인 스크립트에 주입할 JS — 문구·라벨 테이블(단일 원천)."""
    data = {"label": LABEL, "texts": TEXTS}
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return (
        "/* oneliner.js — src/oneliner.py 에서 build_template.py 가 자동 주입 (직접 고치지 말 것) */\n"
        "  var OL_DATA = " + js + ";\n"
        "  function olLabel() { return (OL_DATA.label && (OL_DATA.label[state.lang] || OL_DATA.label.en)) || 'One-liner'; }\n"
        "  function olText(key) { var row = OL_DATA.texts[key] || OL_DATA.texts.b_mixed || OL_DATA.texts.c_weak; return row ? (row[state.lang] || row.en) : ''; }\n"
    )


if __name__ == "__main__":
    import os
    import sys
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sys.path.insert(0, os.path.join(root, "src"))
    import collections

    d = json.load(open(os.path.join(root, "site", "data", "global_latest.json"), encoding="utf-8"))
    cs = collections.Counter()
    for mk, m in d["markets"].items():
        for s in m.get("stocks") or []:
            cs[classify_stock(s)] += 1
    print("STOCK states:", dict(cs))
    ce = collections.Counter()
    for mk in ("us", "kr", "au", "ca", "hk", "eu", "in", "jp", "tw"):
        p = os.path.join(root, "site", "etf", "data", f"{mk}_latest.json")
        if not os.path.exists(p):
            continue
        for s in json.load(open(p, encoding="utf-8")).get("stocks") or []:
            ce[classify_etf(s)] += 1
    print("ETF states:", dict(ce))
    unused = [k for k in TEXTS if k not in cs and k not in ce]
    print("unused keys:", unused)
