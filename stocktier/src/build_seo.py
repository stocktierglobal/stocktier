#!/usr/bin/env python3
"""Stocktier Global — SEO 정적 랜딩 페이지 · sitemap.xml · robots.txt 빌더.

global_latest.json 을 읽어
  - 전체 종목(KR + US) 개별 정적 HTML: site/kr/{ticker}/index.html, site/us/{ticker}/index.html
  - site/sitemap.xml (홈 1 + 가이드/정책 6 + 종목 N URL)
  - site/robots.txt
를 생성하고, 생성 결과(페이지 수·필수 태그·사이트맵·깨진 내부 링크)를 표준 라이브러리만으로 검증한다.
종목 수·URL 수는 global_latest.json 의 실제 종목 수에서 동적으로 계산하므로 유니버스가 늘어나도 검증이 깨지지 않는다.

사용법:
    python3 stocktier/src/build_seo.py
    (run.py --check 통과 후 자동 실행)
"""
from __future__ import annotations

import html
import json
import os
import posixpath
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import urlsplit

from ga4 import GA4_BLOCK, has_single_ga4, strip_ga4
from adsense import ADSENSE_BLOCK, ADSENSE_CLIENT, ADS_TXT_BLOCK, ADS_TXT_LINE, has_single_adsense, strip_adsense

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
DATA_JSON = os.path.join(SITE, "data", "global_latest.json")
DOMAIN = "https://stocktierglobal.com"
GUIDE_SLUGS = ["methodology", "glossary", "about", "privacy", "terms", "disclaimer"]
GUIDE_TITLES = {
    "methodology": "산출 방법론",
    "glossary": "지표 용어사전",
    "about": "소개",
    "privacy": "개인정보처리방침",
    "terms": "이용약관",
    "disclaimer": "투자 유의·면책",
}
GUIDE_TITLES_EN = {
    "methodology": "Methodology",
    "glossary": "Glossary",
    "about": "About",
    "privacy": "Privacy",
    "terms": "Terms",
    "disclaimer": "Disclaimer",
}
FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E"
           "%3Crect width='24' height='24' rx='6' fill='%23FACC15'/%3E"
           "%3Crect x='4' y='13' width='4' height='7' rx='1' fill='%230B0C10'/%3E"
           "%3Crect x='10' y='8' width='4' height='12' rx='1' fill='%230B0C10'/%3E"
           "%3Crect x='16' y='4' width='4' height='16' rx='1' fill='%230B0C10'/%3E%3C/svg%3E")
BRAND_MARK = ('<span class="brand-mark" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true">'
              '<rect x="3" y="13.5" width="4.2" height="7.5" rx="1.1" fill="#0B0C10"/>'
              '<rect x="9.9" y="8.5" width="4.2" height="12.5" rx="1.1" fill="#0B0C10"/>'
              '<rect x="16.8" y="3" width="4.2" height="18" rx="1.1" fill="#0B0C10"/></svg></span>')

AXIS_KO = {"trend": "추세·위치", "rs": "지수 대비 상대강도", "flow": "수급·거래량", "momentum": "모멘텀", "value": "가치"}
AXIS_EN = {"trend": "Trend & position", "rs": "Relative strength vs index", "flow": "Volume & Flow", "momentum": "Momentum", "value": "Valuation"}
AXIS_KO_US = dict(AXIS_KO, flow="거래대금·자금유입")
AXIS_EN_US = dict(AXIS_EN, flow="Volume & Flow")


def e(v):
    return html.escape(str(v if v is not None else ""), quote=True)


def fmt_score(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return "-"
    return str(int(f)) if f == int(f) else f"{f:.1f}"


def fmt_price(v, currency):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return "-"
    if currency == "KRW":
        return f"{f:,.0f}원"
    if currency == "JPY":
        return f"¥{f:,.0f}"
    if currency == "HKD":
        return f"HK${f:,.2f}"
    if currency == "TWD":
        return f"NT${f:,.2f}"
    if currency == "INR":
        return f"₹{f:,.2f}"
    if currency == "CAD":
        return f"C${f:,.2f}"
    if currency == "AUD":
        return f"A${f:,.2f}"
    if currency == "IDR":
        return f"Rp {f:,.0f}"
    if currency == "EUR":
        return f"€{f:,.2f}"
    if currency == "GBP":
        return f"£{f:,.2f}"
    if currency == "CHF":
        return f"CHF {f:,.2f}"
    if currency in ("DKK", "SEK", "NOK"):
        return f"kr {f:,.2f}"
    return f"${f:,.2f}"


def fmt_price_plain(v, currency):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return "-"
    if currency == "KRW":
        return f"{f:,.0f}"
    if currency == "JPY":
        return f"¥{f:,.0f}"
    if currency == "HKD":
        return f"HK${f:,.2f}"
    if currency == "TWD":
        return f"NT${f:,.2f}"
    if currency == "INR":
        return f"₹{f:,.2f}"
    if currency == "CAD":
        return f"C${f:,.2f}"
    if currency == "AUD":
        return f"A${f:,.2f}"
    if currency == "IDR":
        return f"Rp {f:,.0f}"
    if currency == "EUR":
        return f"€{f:,.2f}"
    if currency == "GBP":
        return f"£{f:,.2f}"
    if currency == "CHF":
        return f"CHF {f:,.2f}"
    if currency in ("DKK", "SEK", "NOK"):
        return f"kr {f:,.2f}"
    return f"{f:,.2f}"


def fmt_price_en(v, currency):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return "-"
    if currency == "KRW":
        return f"{f:,.0f} KRW"
    if currency == "JPY":
        return f"¥{f:,.0f} JPY"
    if currency == "HKD":
        return f"HK${f:,.2f} HKD"
    if currency == "TWD":
        return f"NT${f:,.2f} TWD"
    if currency == "INR":
        return f"₹{f:,.2f} INR"
    if currency == "CAD":
        return f"C${f:,.2f} CAD"
    if currency == "AUD":
        return f"A${f:,.2f} AUD"
    if currency == "IDR":
        return f"Rp {f:,.0f} IDR"
    if currency == "EUR":
        return f"€{f:,.2f} EUR"
    if currency == "GBP":
        return f"£{f:,.2f} GBP"
    if currency == "CHF":
        return f"CHF {f:,.2f}"
    if currency in ("DKK", "SEK", "NOK"):
        return f"kr {f:,.2f} {currency}"
    return f"${f:,.2f}"


def signed_change(v, currency):
    try:
        f = float(v or 0)
    except (TypeError, ValueError):
        f = 0.0
    sgn = "+" if f > 0 else ("-" if f < 0 else "")
    a = abs(f)
    if currency == "KRW":
        return f"{sgn}{a:,.0f}원"
    if currency == "JPY":
        return f"{sgn}¥{a:,.0f}"
    if currency == "HKD":
        return f"{sgn}HK${a:,.2f}"
    if currency == "TWD":
        return f"{sgn}NT${a:,.2f}"
    if currency == "INR":
        return f"{sgn}₹{a:,.2f}"
    if currency == "CAD":
        return f"{sgn}C${a:,.2f}"
    if currency == "AUD":
        return f"{sgn}A${a:,.2f}"
    if currency == "IDR":
        return f"{sgn}Rp {a:,.0f}"
    if currency == "EUR":
        return f"{sgn}€{a:,.2f}"
    if currency == "GBP":
        return f"{sgn}£{a:,.2f}"
    if currency == "CHF":
        return f"{sgn}CHF {a:,.2f}"
    if currency in ("DKK", "SEK", "NOK"):
        return f"{sgn}kr {a:,.2f}"
    return f"{sgn}${a:,.2f}"


def title_label(name, ticker):
    return name if ticker in name else f"{name}({ticker})"


def fmt_pct(v, signed=True):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return "-"
    return f"{f:+.2f}%" if signed else f"{f:.2f}%"


def cls_of(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return "flat"
    return "up" if f > 0 else ("down" if f < 0 else "flat")


def arrow_of(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return ""
    return "▲" if f > 0 else ("▼" if f < 0 else "")


MARKET_LABEL = {
    "KR": ("한국", "Korea", "韓国", "韩国"),
    "US": ("미국", "United States", "米国", "美国"),
    "JP": ("일본", "Japan", "日本", "日本"),
    "HK": ("홍콩/중국", "Hong Kong / China", "香港・中国", "香港/中国"),
    "TW": ("대만", "Taiwan", "台湾", "台湾"),
    "IN": ("인도", "India", "インド", "印度"),
    "CA": ("캐나다", "Canada", "カナダ", "加拿大"),
    "AU": ("호주", "Australia", "オーストラリア", "澳大利亚"),
    "EU": ("유럽", "Europe", "欧州", "欧洲"),
    "ID": ("인도네시아", "Indonesia", "インドネシア", "印度尼西亚"),
}
ALL_MARKETS = ("KR", "US", "JP", "HK", "TW", "IN", "CA", "AU", "EU", "ID")


def names_of(s, mk):
    if mk == "KR":
        en = s.get("name_en") or s.get("name") or s["ticker"]
        return {"ko": s.get("name") or en, "en": en, "ja": en, "zh": en}
    en = s.get("name_en") or s.get("name") or s["ticker"]
    return {"ko": s.get("name_ko") or en, "en": en,
            "ja": s.get("name_ja") or en, "zh": s.get("name_zh") or en}


def header_html(prefix, active=None):
    def nav(slug, label_ko, label_en, href):
        cur = ' aria-current="page"' if active == slug else ""
        return (f'<a href="{href}"{cur}><span data-lang="ko">{e(label_ko)}</span>'
                f'<span data-lang="en">{e(label_en)}</span></a>')
    return f'''<header class="site-head">
  <div class="wrap head-row">
    <a class="brand" href="{prefix}index.html" aria-label="Stocktier Global 홈" data-aria-ko="Stocktier Global 홈" data-aria-en="Stocktier Global home">
      {BRAND_MARK}
      <span class="brand-text"><span class="wordmark"><span class="wm-main">STOCKTIER</span><span class="wm-global">GLOBAL</span></span><span class="site-url">stocktierglobal.com</span></span>
    </a>
    <nav class="site-nav" aria-label="Site menu" data-aria-ko="사이트 메뉴" data-aria-en="Site menu">
      {nav("board", "티어보드", "Tier board", prefix + "index.html")}
      {nav("methodology", "방법론", "Methodology", prefix + "methodology/")}
      {nav("glossary", "용어사전", "Glossary", prefix + "glossary/")}
      {nav("about", "소개", "About", prefix + "about/")}
    </nav>
    <div class="lang-switch" role="group" aria-label="Language">
      <button type="button" data-set-lang="en" aria-pressed="true">EN</button>
      <button type="button" data-set-lang="ko" aria-pressed="false">KO</button>
      <button type="button" data-set-lang="ja" aria-pressed="false">JA</button>
      <button type="button" data-set-lang="zh" aria-pressed="false">ZH</button>
      <button type="button" data-set-lang="id" aria-pressed="false">ID</button>
    </div>
  </div>
</header>'''


def footer_html(prefix):
    links = [("index.html", "티어보드", "Tier board")]
    for slug in GUIDE_SLUGS:
        links.append((slug + "/", GUIDE_TITLES[slug], GUIDE_TITLES_EN[slug]))
    parts = []
    for href, ko, en in links:
        parts.append(f'<a href="{prefix}{href}"><span data-lang="ko">{e(ko)}</span><span data-lang="en">{e(en)}</span></a>')
    nav = '<span class="dot">·</span>'.join(parts)
    nav += '<span class="dot">·</span><a href="https://x.com/Stocktierglobal" target="_blank" rel="noopener noreferrer">𝕏 @Stocktierglobal</a>'
    return f'''<footer class="site-foot">
  <div class="wrap">
    <nav class="foot-nav" aria-label="Footer">
      {nav}
    </nav>
    <p class="foot-disc"><span data-lang="ko">본 페이지는 공개 시세 기반 정량 계산 참고치이며 매매 추천·투자 자문이 아닙니다. 최종 판단과 책임은 투자자 본인에게 있습니다.</span><span data-lang="en">Reference figures are quantitative calculations from public market data, not investment advice or a recommendation. Final decisions and responsibility rest with the investor.</span></p>
    <div class="foot-copy"><span>© 2026 Stocktier Global · stocktierglobal.com</span></div>
  </div>
</footer>'''


def price_bi(v, cur):
    """정적 페이지(한/영 한 문서)용 가격 — 원화는 한국어 '원' / 영어 'KRW'를 각각 표시."""
    if cur == "KRW":
        return f'<span data-lang="ko">{e(fmt_price(v, cur))}</span><span data-lang="en">{e(fmt_price_en(v, cur))}</span>'
    return e(fmt_price(v, cur))


def levels_html(s, mk):
    lv = s["levels"]
    cur = s["currency"]
    name_ko = names_of(s, mk)["ko"]
    sup_avg_plain = fmt_price(lv["support_avg"], cur)
    sup_avg = price_bi(lv["support_avg"], cur)
    sup_single = round(float(lv["support_min"])) == round(float(lv["support_max"]))
    if sup_single:
        sup_rng_ko = fmt_price(lv["support_min"], cur)
        sup_rng_en = fmt_price_en(lv["support_min"], cur)
    else:
        sup_rng_ko = f'{fmt_price(lv["support_min"], cur)} ~ {fmt_price(lv["support_max"], cur)}'
        sup_rng_en = f'{fmt_price_en(lv["support_min"], cur)} – {fmt_price_en(lv["support_max"], cur)}'
    res = price_bi(lv["resistance"], cur)
    ex = price_bi(lv["exit"], cur)
    pct_res_sup = fmt_pct(lv.get("pct_to_resistance_from_support"))
    pct_ex_sup = fmt_pct(lv.get("pct_to_exit_from_support"))
    pct_res_close = fmt_pct(lv.get("pct_to_resistance_from_close"))
    pct_ex_close = fmt_pct(lv.get("pct_to_exit_from_close"))
    rr = lv.get("risk_reward")
    rr_txt = f"{float(rr):.2f}" if rr is not None else "-"
    rrc = lv.get("risk_reward_from_close")
    rrc_txt = f"{float(rrc):.2f}" if rrc is not None else "-"
    basis_ko = e(lv.get("support_basis") or "")
    basis_en = e(lv.get("support_basis_en") or lv.get("support_basis") or "")
    res_ko = e(lv.get("resistance_basis") or "")
    res_en = e(lv.get("resistance_basis_en") or lv.get("resistance_basis") or "")
    capped_ko = " · 이탈폭 상한 적용" if lv.get("exit_capped") else ""
    capped_en = " · exit-distance cap applied" if lv.get("exit_capped") else ""
    return f'''<div class="levels" aria-label="Reference price levels">
        <div class="lv-card sup">
          <div class="lv-k"><span data-lang="ko">지지 참고대</span><span data-lang="en">Support zone</span></div>
          <div class="lv-v">{sup_avg}</div>
          <div class="lv-s"><span data-lang="ko">{e(sup_rng_ko)} · {basis_ko}</span><span data-lang="en">{e(sup_rng_en)} · {basis_en}</span></div>
        </div>
        <div class="lv-card res">
          <div class="lv-k"><span data-lang="ko">상단 저항 참고선</span><span data-lang="en">Resistance line</span></div>
          <div class="lv-v">{res}</div>
          <div class="lv-s"><span data-lang="ko">{res_ko} · 현재가 대비 {pct_res_close}</span><span data-lang="en">{res_en} · vs current price {pct_res_close}</span></div>
        </div>
        <div class="lv-card exit">
          <div class="lv-k"><span data-lang="ko">하방 이탈 참고선</span><span data-lang="en">Downside exit line</span></div>
          <div class="lv-v">{ex}</div>
          <div class="lv-s"><span data-lang="ko">현재가 대비 {pct_ex_close}{capped_ko}</span><span data-lang="en">vs current price {pct_ex_close}{capped_en}</span></div>
        </div>
      </div>
      <p class="lv-note"><span data-lang="ko">지지 참고대 평균 <b>{e(sup_avg_plain)}</b> 대비: 저항 {pct_res_sup}·이탈 {pct_ex_sup} · 현재가 대비: 저항 {pct_res_close}·이탈 {pct_ex_close} · 1차 손익비 <b>{e(rr_txt)}</b> (지지평균 기준 · 현재가 기준 {e(rrc_txt)}) · <a href="../../methodology/#levels">산식 보기</a></span><span data-lang="en">Vs support-zone average <b>{e(fmt_price_en(lv["support_avg"], cur))}</b>: resistance {pct_res_sup}, exit {pct_ex_sup} · vs current price: resistance {pct_res_close}, exit {pct_ex_close} · Initial R/R <b>{e(rr_txt)}</b> (from support average · from close {e(rrc_txt)}) · <a href="../../methodology/#en-levels">formula</a></span></p>'''


def breakdown_html(s, mk):
    etf = s.get("model") == "etf4"
    keys = ["trend", "rs", "flow", "momentum"] if etf else ["trend", "rs", "flow", "momentum", "value"]
    labels_ko = AXIS_KO_US if (mk == "US" and not etf) else AXIS_KO
    labels_en = AXIS_EN_US if (mk == "US" and not etf) else AXIS_EN
    rows = []
    for k in keys:
        b = s["breakdown"].get(k, 0)
        mx = s["breakdown_max"].get(k, 0)
        rows.append(
            f'<tr><td><span data-lang="ko">{e(labels_ko[k])}</span><span data-lang="en">{e(labels_en[k])}</span></td>'
            f'<td class="num">{fmt_score(b)} / {fmt_score(mx)}</td></tr>')
    rows.append(
        f'<tr><td><b><span data-lang="ko">총점</span><span data-lang="en">Total</span></b></td>'
        f'<td class="num"><b>{fmt_score(s["score"])} / {fmt_score(sum(s["breakdown_max"].values()))}</b></td></tr>')
    return ('<div class="table-wrap"><table><thead><tr>'
            '<th><span data-lang="ko">평가 축</span><span data-lang="en">Axis</span></th>'
            '<th class="num"><span data-lang="ko">점수 / 배점</span><span data-lang="en">Score / Max</span></th>'
            '</tr></thead><tbody>' + "".join(rows) + '</tbody></table></div>')


def points_html(s):
    out = []
    for key in ("trend", "flow", "value", "indicators"):
        ko = s["phrases"]["ko"].get(key, {})
        en = s["phrases"]["en"].get(key, {})
        out.append(
            '<div class="point">'
            f'<span class="pt-tag" data-lang="ko">{e(ko.get("tag", ""))}</span><span class="pt-tag" data-lang="en">{e(en.get("tag", ""))}</span>'
            f'<span class="pt-text" data-lang="ko">{e(ko.get("text", ""))}</span><span class="pt-text" data-lang="en">{e(en.get("text", ""))}</span>'
            '</div>')
    return '<div class="points">' + "".join(out) + '</div>'


def notices_html(s):
    parts = []
    notes_ko = s.get("notes") or []
    notes_en = s.get("notes_en") or []
    notices_ko = s.get("notices") or []
    notices_en = s.get("notices_en") or []
    if notices_ko or notices_en:
        li_ko = "".join(f"<li>{e(x)}</li>" for x in notices_ko)
        li_en = "".join(f"<li>{e(x)}</li>" for x in notices_en)
        parts.append(f'<div class="callout warn" data-lang="ko"><b>투자 유의 안내</b><ul>{li_ko}</ul></div>')
        parts.append(f'<div class="callout warn" data-lang="en"><b>Notices</b><ul>{li_en}</ul></div>')
    if notes_ko or notes_en:
        li_ko = "".join(f"<li>{e(x)}</li>" for x in notes_ko)
        li_en = "".join(f"<li>{e(x)}</li>" for x in notes_en)
        parts.append(f'<div class="callout info" data-lang="ko"><b>적용된 게이트·보정</b><ul>{li_ko}</ul></div>')
        parts.append(f'<div class="callout info" data-lang="en"><b>Gates &amp; adjustments applied</b><ul>{li_en}</ul></div>')
    return "".join(parts)


def gate_badges(s):
    """방어 게이트 강등·상한 배지 목록 (key, ko, en) — notes/notes_en/flags 에서 파생."""
    out, seen = [], set()
    notes_ko = s.get("notes") or []
    notes_en = s.get("notes_en") or []

    def add(key, ko, en):
        if key not in seen:
            seen.add(key)
            out.append((key, ko, en))

    def cap(key, ko_name, en_name, grade):
        add(key, f"⚠ {ko_name} (최대 {grade})", f"⚠ {en_name} (max {grade})")

    for i in range(max(len(notes_ko), len(notes_en))):
        ko = str(notes_ko[i]) if i < len(notes_ko) else ""
        en = str(notes_en[i]) if i < len(notes_en) else ""
        m = (re.search(r"손익비.+?강등\s*\(\s*([SABC])\s*→\s*([SABC])\s*\)", ko)
             or re.search(r"risk/reward.+?downgraded.+?\(\s*([SABC])\s*(?:→|->)\s*([SABC])\s*\)", en, re.I))
        if m:
            add("rr", f"⚠ 손익비 강등 ({m.group(1)}→{m.group(2)})", f"⚠ R/R Gate ({m.group(1)}→{m.group(2)})")
            continue
        if re.match(r"^S\s*게이트 미충족", ko) or re.match(r"^S gate not met", en, re.I):
            cap("s", "S게이트 상한", "S Gate Cap", "A")
            continue
        m = re.search(r"^상대강도.+?최대\s*([SABC])", ko) or re.search(r"^Relative strength.+?capped at\s*([SABC])", en, re.I)
        if m:
            cap("rs", "상대강도 상한", "RS Cap", m.group(1))
            continue
        m = re.search(r"역배열.*최대\s*([SABC])", ko) or re.search(r"Bearish alignment.*capped at\s*([SABC])", en, re.I)
        if m:
            cap("bear", "역배열 상한", "Bear Align Cap", m.group(1))
            continue
        m = re.search(r"볼린저 하단 터치.*최대\s*([SABC])", ko) or re.search(r"lower Bollinger band.*capped at\s*([SABC])", en, re.I)
        if m:
            cap("bb", "볼린저 하한 상한", "Lower Band Cap", m.group(1))
            continue
        m = re.search(r"레버리지·인버스.*최대\s*([SABC])", ko) or re.search(r"Leveraged/inverse.*capped at grade\s*([SABC])", en, re.I)
        if m:
            cap("lev", "레버리지 상한", "Leverage Cap", m.group(1))
            continue
        if re.search(r"급등|과열", ko) or re.search(r"surge|overheat", en, re.I):
            add("surge", "⚠ 당일 급등", "⚠ Daily surge")
            continue
    if (s.get("flags") or {}).get("surge"):
        add("surge", "⚠ 당일 급등", "⚠ Daily surge")
    return out


def related_html(s, mk, stocks):
    others = [x for x in stocks if x["ticker"] != s["ticker"]]
    others.sort(key=lambda x: x.get("rank") or 9999)
    picks = others[:12]
    out = []
    for x in picks:
        nm = names_of(x, mk)
        ko = nm["ko"]
        en = nm["en"]
        if en and en != ko:
            name_html = f'<span data-lang="ko">{e(ko)}</span><span data-lang="en">{e(en)}</span>'
        else:
            name_html = f'<span data-lang="ko">{e(ko)}</span>'
        out.append(
            f'<a href="../{e(x["ticker"])}/"><span class="g {e(x["grade"])}">{e(x["grade"])}</span>'
            f'{name_html}<span class="quiet">{e(x["ticker"])} · {fmt_score(x["score"])}</span></a>')
    return "".join(out)


def stock_page(s, mk, meta, stocks):
    cur = s["currency"]
    dec = s.get("decimals", 0)
    nm = names_of(s, mk)
    ticker = s["ticker"]
    dir_ = mk.lower()
    base_date = s.get("base_date") or meta.get("base_date") or ""
    base_label_ko = meta.get("base_label") or f"{base_date} 정규장 종가 기준"
    base_label_en = meta.get("base_label_en") or f"As of {base_date} regular session close"
    count = meta.get("count") or len(stocks)
    rank = s.get("rank")
    score = fmt_score(s["score"])
    grade = s["grade"]
    theme_ko = s.get("theme") or ""
    theme_en = s.get("theme_en") or ""
    close_px = fmt_price(s["close"], cur)
    chg_cls = cls_of(s.get("change_pct"))
    chg_txt = f'{e(fmt_price(s.get("change"), cur))} ({e(fmt_pct(s.get("change_pct")))})'
    chg_signed = f'{e(signed_change(s.get("change"), cur))} ({fmt_pct(s.get("change_pct"))})'

    mlab = MARKET_LABEL.get(mk, MARKET_LABEL["US"])
    market_ko, market_en = mlab[0], mlab[1]
    dir_l = mk.lower()
    if mk == "KR":
        group_ko = s.get("market") or "KR"
        group_en = s.get("market") or "KR"
        board_url = "../../index.html?market=kr"
        detail_url = f"../../index.html?market=kr&amp;stock={e(ticker)}"
        bench_ko = s.get("benchmark_name") or "지수"
    else:
        gl = s.get("group_label") or [s.get("group") or mk, s.get("group") or mk]
        group_en = gl[0] if len(gl) > 0 else mk
        group_ko = gl[1] if len(gl) > 1 else group_en
        board_url = f"../../index.html?market={dir_l}"
        detail_url = f"../../index.html?market={dir_l}&amp;stock={e(ticker)}"
        bench_ko = s.get("benchmark_name") or "지수"
    bench_en = s.get("benchmark_name_en") or bench_ko
    industry_ko = s.get("industry") or s.get("sector") or ""
    industry_en = s.get("industry_en") or s.get("sector_en") or s.get("sector") or industry_ko
    badges = [f'<span class="badge"><span data-lang="ko">{e(market_ko)} · {e(group_ko)}</span><span data-lang="en">{e(market_en)} · {e(group_en)}</span></span>']
    exch = s.get("exchange") or ""
    if exch and exch != group_ko and not exch.startswith(group_ko + " "):
        badges.append(f'<span class="badge">{e(exch)}</span>')
    if industry_ko:
        badges.append(f'<span class="badge"><span data-lang="ko">{e(industry_ko)}</span><span data-lang="en">{e(industry_en)}</span></span>')
    for gkey, gko, gen in gate_badges(s):
        badges.append(f'<span class="badge gate {e(gkey)}"><span data-lang="ko">{e(gko)}</span><span data-lang="en">{e(gen)}</span></span>')
    if s.get("flags", {}).get("leveraged"):
        badges.append('<span class="badge warn"><span data-lang="ko">레버리지·인버스 · 최대 B</span><span data-lang="en">Leveraged / inverse · cap B</span></span>')
    if s.get("flags", {}).get("new_listing"):
        badges.append('<span class="badge warn"><span data-lang="ko">신규 상장 결측 보정</span><span data-lang="en">New listing adjusted</span></span>')
    if s.get("grade_changed") and s.get("prev"):
        d = "up" if (s["prev"].get("score", 0) < s["score"]) else "down"
        ar = "▲" if d == "up" else "▼"
        badges.append(f'<span class="badge brand">{ar} {e(s["prev"].get("grade"))}→{e(grade)} <span data-lang="ko">등급 변동</span><span data-lang="en">tier move</span></span>')

    label_ko = title_label(nm["ko"], ticker)
    label_en = title_label(nm["en"], ticker)
    title_ko = f'{label_ko} {grade}등급 {score}점 · 지지·저항·이탈 참고선 | Stocktier Global'
    title_en = f'{label_en} {grade} tier, {score} pts · Support · Resistance · Exit | Stocktier Global'
    desc_ko = (f'{base_label_ko} {label_ko} 정량 스코어 {grade}등급 {score}점. '
               f'지지 참고대 {fmt_price(s["levels"]["support_avg"], cur)}, 상단 저항 {fmt_price(s["levels"]["resistance"], cur)}, '
               f'하방 이탈 {fmt_price(s["levels"]["exit"], cur)}, 1차 손익비 {s["levels"].get("risk_reward")}. '
               + ('추세·수급·가치 핵심 포인트와 5대 축 점수 요약.' if mk == "KR" else '추세·거래대금·가치 핵심 포인트와 5대 축 점수 요약.'))
    desc_en = (f'{nm["en"]} ({ticker}) scored {grade} tier, {score} pts on the {base_date} close. '
               f'Support zone {fmt_price_en(s["levels"]["support_avg"], cur)}, resistance {fmt_price_en(s["levels"]["resistance"], cur)}, '
               f'downside exit {fmt_price_en(s["levels"]["exit"], cur)}, risk/reward {s["levels"].get("risk_reward")}. '
               f'Key trend, volume & flow and valuation points.')
    if len(desc_ko) > 300:
        desc_ko = desc_ko[:297] + "…"
    if len(desc_en) > 300:
        desc_en = desc_en[:297] + "…"
    canonical = f"{DOMAIN}/{dir_}/{ticker}/"
    # OG/Twitter: market language first — US/JP/HK default to English, KR to Korean
    is_kr = (mk == "KR")
    og_title = title_ko if is_kr else title_en
    og_desc = desc_ko if is_kr else desc_en
    og_locale = "ko_KR" if is_kr else "en_US"
    og_alts = ("en_US", "ja_JP", "zh_CN") if is_kr else ("ko_KR", "ja_JP", "zh_CN")
    og_image = DOMAIN + "/og-cover.png"
    og_image_alt = (f'{nm["ko"]} ({ticker}) {grade}등급 {score}점 — Stocktier Global 스코어카드' if is_kr
                    else f'{nm["en"]} ({ticker}) {grade} tier, {score} pts — Stocktier Global scorecard')
    ld = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "name": title_ko,
        "description": desc_ko,
        "url": canonical,
        "inLanguage": ["ko", "en"],
        "dateModified": base_date,
        "isPartOf": {"@type": "WebSite", "name": "Stocktier Global", "url": DOMAIN + "/"},
        "about": {"@type": "Thing", "name": f'{nm["ko"]} ({ticker})'},
    }
    bc = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Stocktier Global", "item": DOMAIN + "/"},
            {"@type": "ListItem", "position": 2, "name": f'{market_ko} ({mk})', "item": f"{DOMAIN}/?market={dir_}"},
            {"@type": "ListItem", "position": 3, "name": f'{nm["ko"]} ({ticker})', "item": canonical},
        ],
    }

    html_doc = f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#090A0D">
{GA4_BLOCK}
{ADSENSE_BLOCK}
<title data-ko="{e(title_ko)}" data-en="{e(title_en)}">{e(title_ko)}</title>
<meta name="description" content="{e(desc_ko)}" data-ko="{e(desc_ko)}" data-en="{e(desc_en)}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{e(canonical)}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Stocktier Global">
<meta property="og:title" content="{e(og_title)}">
<meta property="og:description" content="{e(og_desc)}">
<meta property="og:url" content="{e(canonical)}">
<meta property="og:locale" content="{og_locale}">
<meta property="og:locale:alternate" content="{og_alts[0]}">
<meta property="og:locale:alternate" content="{og_alts[1]}">
<meta property="og:locale:alternate" content="{og_alts[2]}">
<meta property="og:image" content="{e(og_image)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(og_image_alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@Stocktierglobal">
<meta name="twitter:title" content="{e(og_title)}">
<meta name="twitter:description" content="{e(og_desc)}">
<meta name="twitter:image" content="{e(og_image)}">
<meta name="twitter:image:alt" content="{e(og_image_alt)}">
<link rel="icon" href="{FAVICON}">
<link rel="stylesheet" href="../../assets/site.css">
<script src="../../assets/site.js" defer></script>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(bc, ensure_ascii=False)}</script>
</head>
<body>
{header_html("../../")}
<main class="wrap narrow">
  <nav class="crumb" aria-label="Breadcrumb">
    <a href="../../index.html">Stocktier Global</a><span aria-hidden="true">/</span>
    <a href="{board_url}"><span data-lang="ko">{e(market_ko)} 티어보드</span><span data-lang="en">{e(market_en)} tier board</span></a><span aria-hidden="true">/</span>
    <span data-lang="ko">{e(nm["ko"])}</span><span data-lang="en">{e(nm["en"])}</span>
  </nav>

  <section class="stock-hero" aria-label="Stock summary">
    <div>
      <div class="stock-title">
        <h1><span data-lang="ko">{e(nm["ko"])}</span><span data-lang="en">{e(nm["en"])}</span></h1>
        <span class="stock-ticker">{e(ticker)}</span>
      </div>
      <div class="stock-badges">{''.join(badges)}</div>
      <div class="stock-price-row">
        <span class="stock-price">{e(close_px)}</span>
        <span class="stock-chg {chg_cls}">{e(arrow_of(s.get("change_pct")))} {e(chg_signed)}</span>
      </div>
      <div class="stock-sub"><span data-lang="ko">{e(base_label_ko)} · 시장 내 {rank}/{count}위 · 벤치마크 {e(bench_ko)}</span><span data-lang="en">{e(base_label_en)} · rank {rank} of {count} · benchmark {e(bench_en)}</span></div>
    </div>
    <div class="grade-box" aria-label="Quant tier and score">
      <span class="grade lg {e(grade)}">{e(grade)}</span>
      <span class="score">{e(score)}<small>/100</small></span>
      <span class="theme"><span data-lang="ko">{e(theme_ko)}</span><span data-lang="en">{e(theme_en)}</span></span>
    </div>
  </section>

  <h2><span data-lang="ko">지지 · 저항 · 이탈 참고선</span><span data-lang="en">Support · Resistance · Exit</span></h2>
  {levels_html(s, mk)}

  <h2><span data-lang="ko">축별 점수</span><span data-lang="en">Score breakdown</span></h2>
  {breakdown_html(s, mk)}
  {notices_html(s)}

  <h2><span data-lang="ko">4대 핵심 포인트</span><span data-lang="en">Four key points</span></h2>
  {points_html(s)}

  <div class="cta-box">
    <a class="btn primary" href="{detail_url}">
      <span data-lang="ko">티어보드에서 {e(nm["ko"])} 스코어카드 열기 →</span><span data-lang="en">Open the {e(nm["en"])} scorecard in the tier board →</span>
    </a>
    <div class="btn-row">
      <a class="btn ghost" href="{board_url}"><span data-lang="ko">{e(market_ko)} 전체 티어보드 보기</span><span data-lang="en">Full {e(market_en)} tier board</span></a>
      <a class="btn ghost" href="../../methodology/"><span data-lang="ko">산출 방법론 보기</span><span data-lang="en">Scoring methodology</span></a>
    </div>
    <noscript><p class="quiet"><span data-lang="ko">버튼으로 이동하려면 브라우저에서 JavaScript를 허용해 주세요. 주소창에 stocktierglobal.com/?market={dir_}&amp;stock={e(ticker)} 를 입력해도 됩니다.</span><span data-lang="en">Enable JavaScript to use the buttons, or open stocktierglobal.com/?market={dir_}&amp;stock={e(ticker)} directly.</span></p></noscript>
  </div>

  <h2><span data-lang="ko">{e(market_ko)} 같은 시장 종목</span><span data-lang="en">More {e(market_en)} names</span></h2>
  <div class="rel-list">{related_html(s, mk, stocks)}</div>

  <p class="quiet" style="font-size:12.5px;margin-top:22px"><span data-lang="ko">이 페이지는 {base_date} 정규장 종가 기준 자동 생성된 정적 요약입니다. 점수·등급은 정량 참고치이며 매매 추천·투자 자문이 아닙니다. 용어가 낯설다면 <a href="../../glossary/">지표 용어사전</a>을, 전체 규칙은 <a href="../../methodology/">산출 방법론</a>을 참고하세요.</span><span data-lang="en">This is an automatically generated static summary as of the {base_date} regular close. Scores and tiers are quantitative reference figures, not investment advice. See the <a href="../../glossary/">glossary</a> and <a href="../../methodology/">methodology</a> for details.</span></p>
</main>
{footer_html("../../")}
</body>
</html>
'''
    return {
        "html": html_doc,
        "canonical": canonical,
        "title": title_ko,
        "description": desc_ko,
        "path": os.path.join(SITE, dir_, ticker, "index.html"),
        "url": canonical,
    }


def build_sitemap(pages):
    """홈 1 + 가이드 6 + 종목 N(동적) URL."""
    lastmod_by_url = {}
    for p in pages:
        lastmod_by_url[p["url"]] = p.get("lastmod") or ""
    entries = []
    home_lastmod = max([v for v in lastmod_by_url.values() if v] or [""]) if lastmod_by_url else ""
    entries.append((DOMAIN + "/", home_lastmod, "daily", "1.0"))
    for slug in GUIDE_SLUGS:
        priority = "0.5" if slug in ("methodology", "glossary", "about") else "0.3"
        entries.append((f"{DOMAIN}/{slug}/", home_lastmod, "monthly", priority))
    for p in sorted(pages, key=lambda x: x["url"]):
        entries.append((p["url"], p.get("lastmod") or home_lastmod, "daily", "0.7"))
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lastmod, freq, pri in entries:
        lines.append("  <url>")
        lines.append(f"    <loc>{html.escape(loc)}</loc>")
        if lastmod:
            lines.append(f"    <lastmod>{html.escape(lastmod)}</lastmod>")
        lines.append(f"    <changefreq>{freq}</changefreq>")
        lines.append(f"    <priority>{pri}</priority>")
        lines.append("  </url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n", [x[0] for x in entries]


def build(global_json_path=None):
    global_json_path = global_json_path or DATA_JSON
    with open(global_json_path, encoding="utf-8") as f:
        data = json.load(f)
    markets = data.get("markets") or {}
    meta_all = (data.get("meta") or {}).get("markets") or {}
    order = (data.get("meta") or {}).get("market_order") or [k for k in ALL_MARKETS if k in markets]

    pages = []
    counts = {}
    for mk in order:
        if mk not in ALL_MARKETS:
            continue
        stocks = (markets.get(mk) or {}).get("stocks") or []
        meta = dict(meta_all.get(mk) or {})
        meta.setdefault("count", len(stocks))
        mk_pages = []
        for s in stocks:
            pg = stock_page(s, mk, meta, stocks)
            pg["lastmod"] = s.get("base_date") or meta.get("base_date") or ""
            mk_pages.append(pg)
        counts[mk] = len(mk_pages)
        pages.extend(mk_pages)

    for pg in pages:
        os.makedirs(os.path.dirname(pg["path"]), exist_ok=True)
        with open(pg["path"], "w", encoding="utf-8") as f:
            f.write(pg["html"])

    sitemap_xml, sitemap_urls = build_sitemap(pages)
    with open(os.path.join(SITE, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap_xml)
    robots = "User-agent: *\nAllow: /\n\nSitemap: https://stocktierglobal.com/sitemap.xml\n"
    with open(os.path.join(SITE, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(robots)
    with open(os.path.join(SITE, "ads.txt"), "w", encoding="utf-8") as f:
        f.write(ADS_TXT_BLOCK)

    print(f"  SEO: 종목 페이지 {len(pages)}개 (" + " · ".join(f"{mk} {counts.get(mk, 0)}" for mk in order if mk in counts) + f") · sitemap {len(sitemap_urls)} URL · robots.txt · ads.txt")
    ok, checks = validate_site(data, pages, sitemap_urls)
    print("\n=== SEO 정적 페이지 검증 ===")
    for name, passed, detail in checks:
        print(f"  [{'PASS' if passed else 'FAIL'}] {name}: {detail}")
    print(f"  결과: {'ALL PASS' if ok else 'FAIL'}")
    if not ok:
        raise SystemExit(1)
    return {"pages": len(pages), "counts": counts, "sitemap_urls": len(sitemap_urls)}


# ---------------------------------------------------------------------------
# 표준 라이브러리 검증
# ---------------------------------------------------------------------------
class _Collector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []      # (tag, attr, value)
        self.metas = []
        self.titles = []
        self._in_title = False
        self._title_buf = []
        self.ids = []
        self.has_ko = False
        self.has_en = False

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if "id" in d:
            self.ids.append(d["id"])
        if d.get("data-lang") == "ko":
            self.has_ko = True
        if d.get("data-lang") == "en":
            self.has_en = True
        if tag == "meta":
            self.metas.append(d)
        if tag in ("a", "link", "script", "img"):
            for attr in ("href", "src"):
                if attr in d and d[attr] is not None:
                    self.links.append((tag, attr, d[attr]))
        if tag == "title":
            self._in_title = True
            self._title_buf = []

    def handle_endtag(self, tag):
        if tag == "title" and self._in_title:
            self._in_title = False
            self.titles.append("".join(self._title_buf).strip())

    def handle_data(self, data):
        if self._in_title:
            self._title_buf.append(data)


def _parse_html(path):
    with open(path, encoding="utf-8") as f:
        txt = f.read()
    p = _Collector()
    p.feed(txt)
    return txt, p


def _url_to_file(url):
    path = urlsplit(url).path
    if path in ("", "/"):
        return os.path.join(SITE, "index.html")
    rel = path.lstrip("/")
    if path.endswith("/"):
        rel += "index.html"
    return os.path.join(SITE, *rel.split("/"))


def _check_local_link(page_dir, href):
    """상대경로 링크가 실제 파일(또는 index.html)로 존재하는지 확인. 외부/앵커 링크는 None."""
    if not href:
        return None
    h = href.strip()
    if h.startswith(("#", "http://", "https://", "mailto:", "tel:", "data:", "javascript:")):
        return None
    p = urlsplit(h).path
    if not p:
        return None
    if p.startswith("/"):
        target = os.path.normpath(os.path.join(SITE, p.lstrip("/")))
    else:
        target = os.path.normpath(os.path.join(page_dir, p))
    if os.path.isdir(target):
        target = os.path.join(target, "index.html")
    elif h.split("?")[0].endswith("/"):
        target = os.path.join(target, "index.html")
    return target


def validate_site(data, pages, sitemap_urls):
    checks = []
    ok_all = True

    def add(name, ok, detail):
        nonlocal ok_all
        checks.append((name, ok, detail))
        ok_all &= ok

    expected_total = sum(len((data.get("markets") or {}).get(k, {}).get("stocks") or []) for k in ALL_MARKETS)
    add("종목 페이지 수 (10개 시장)", expected_total > 0 and len(pages) == expected_total,
        f"{len(pages)}/{expected_total} (" + " · ".join(f"{mk} {sum(1 for p in pages if '/' + mk.lower() + '/' in p['url'])}" for mk in ALL_MARKETS) + ")")

    # 1) 종목 페이지 필수 요소
    bad_canon, bad_meta, bad_og, bad_body, bad_cta, bad_ga, bad_ads, titles, descs = [], [], [], [], [], [], [], {}, {}
    dup_titles, dup_desc = [], []
    for p in pages:
        path = p["path"]
        if not os.path.exists(path):
            bad_canon.append(p["url"])
            continue
        txt, c = _parse_html(path)
        if not has_single_ga4(txt):
            bad_ga.append(p["url"])
        if not has_single_adsense(txt):
            bad_ads.append(p["url"])
        metas = {m.get("name") or m.get("property"): (m.get("content") or "") for m in c.metas if m.get("name") or m.get("property")}
        canonical = ""
        for t, a, v in c.links:
            if t == "link" and a == "href" and v.startswith("https://") and v.endswith("/"):
                canonical = v
                break
        if canonical != p["canonical"]:
            bad_canon.append(p["url"])
        if not metas.get("description") or len(metas.get("description", "")) < 40:
            bad_meta.append(p["url"])
        if not (metas.get("og:title") and metas.get("og:description") and metas.get("og:url") == p["canonical"]):
            bad_og.append(p["url"])
        if not (c.has_ko and c.has_en) or "data-lang" not in txt:
            bad_body.append(p["url"])
        if "index.html?market=" not in txt or "stock=" not in txt:
            bad_cta.append(p["url"])
        t = p["title"]
        d = p["description"]
        if t in titles:
            dup_titles.append(t)
        titles[t] = p["url"]
        if d in descs:
            dup_desc.append(d)
        descs[d] = p["url"]
    add("고유 title·description", not dup_titles and not dup_desc,
        f"title {len(titles)}종·description {len(descs)}종 (중복 title {len(dup_titles)} · description {len(dup_desc)})")
    add("canonical URL", not bad_canon, f"{len(pages) - len(bad_canon)}/{len(pages)} 일치" + (f", 이상 {bad_canon[:3]}" if bad_canon else ""))
    add("meta description · Open Graph", not bad_meta and not bad_og,
        f"description {len(pages) - len(bad_meta)}/{len(pages)} · OG {len(pages) - len(bad_og)}/{len(pages)}")
    add("한/영 정적 본문(JS 없이 읽힘)", not bad_body, f"{len(pages) - len(bad_body)}/{len(pages)} 완비")
    add("메인 앱 CTA 링크", not bad_cta, f"{len(pages) - len(bad_cta)}/{len(pages)} 포함")
    add("GA4 태그 삽입(종목 페이지 · G-6FMZCMGSNY)", not bad_ga,
        f"{len(pages) - len(bad_ga)}/{len(pages)} 페이지에 블록 정확히 1개" + (f", 이상 {bad_ga[:3]}" if bad_ga else ""))
    add("AdSense 스크립트 삽입(종목 페이지 · ca-pub-5013525445530690)", not bad_ads,
        f"{len(pages) - len(bad_ads)}/{len(pages)} 페이지에 블록 정확히 1개" + (f", 이상 {bad_ads[:3]}" if bad_ads else ""))

    # 2) 가이드/정책 페이지 6개
    missing_guides = []
    bad_ga_guides = []
    bad_ads_guides = []
    for slug in GUIDE_SLUGS:
        gp = os.path.join(SITE, slug, "index.html")
        if not os.path.exists(gp):
            missing_guides.append(slug)
            continue
        txt, c = _parse_html(gp)
        if not has_single_ga4(txt):
            bad_ga_guides.append(slug)
        if not has_single_adsense(txt):
            bad_ads_guides.append(slug)
        metas = {m.get("name"): (m.get("content") or "") for m in c.metas if m.get("name")}
        lang4 = all(f'data-set-lang="{lg}"' in txt for lg in ("ko", "en", "ja", "zh", "id"))
        if not (c.titles and metas.get("description") and c.has_ko and c.has_en and lang4 and f"https://stocktierglobal.com/{slug}/" in txt):
            missing_guides.append(slug)
    add("가이드·정책 페이지 6개", not missing_guides,
        "methodology · glossary · about · privacy · terms · disclaimer" if not missing_guides else f"누락/불완비: {missing_guides}")
    add("GA4 태그 삽입(가이드·정책 6페이지)", not bad_ga_guides,
        f"{len(GUIDE_SLUGS) - len(bad_ga_guides)}/{len(GUIDE_SLUGS)} 페이지에 블록 정확히 1개" + (f", 이상 {bad_ga_guides}" if bad_ga_guides else ""))
    add("AdSense 스크립트 삽입(가이드·정책 6페이지)", not bad_ads_guides,
        f"{len(GUIDE_SLUGS) - len(bad_ads_guides)}/{len(GUIDE_SLUGS)} 페이지에 블록 정확히 1개" + (f", 이상 {bad_ads_guides}" if bad_ads_guides else ""))

    # 3) sitemap
    sm_path = os.path.join(SITE, "sitemap.xml")
    sm_ok, sm_detail = False, "sitemap.xml 없음"
    if os.path.exists(sm_path):
        try:
            tree = ET.parse(sm_path)
            ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
            locs = [x.text for x in tree.getroot().findall("s:url/s:loc", ns)]
            expected = [DOMAIN + "/"] + [f"{DOMAIN}/{slug}/" for slug in GUIDE_SLUGS] + [p["canonical"] for p in pages]
            missing = [u for u in expected if u not in locs]
            missing_files = [u for u in locs if not os.path.exists(_url_to_file(u))]
            sm_ok = len(locs) == len(expected) and not missing and not missing_files and len(set(locs)) == len(locs)
            sm_detail = f"{len(locs)} URL (홈 1 + 가이드 {len(GUIDE_SLUGS)} + 종목 {len(pages)})" + \
                        (f" · 누락 {len(missing)}" if missing else "") + \
                        (f" · 파일 없음 {missing_files[:3]}" if missing_files else "")
        except Exception as ex:  # noqa
            sm_detail = f"파싱 오류: {ex}"
    add(f"sitemap.xml ({1 + len(GUIDE_SLUGS) + len(pages)} URL · 파일 존재)", sm_ok, sm_detail)

    rb_path = os.path.join(SITE, "robots.txt")
    rb_txt = open(rb_path, encoding="utf-8").read() if os.path.exists(rb_path) else ""
    add("robots.txt · Sitemap 지정", os.path.exists(rb_path) and "Sitemap: https://stocktierglobal.com/sitemap.xml" in rb_txt,
        "User-agent: * · Allow: / · Sitemap 연결" if rb_txt else "없음")

    adstxt_path = os.path.join(SITE, "ads.txt")
    adstxt_txt = open(adstxt_path, encoding="utf-8").read() if os.path.exists(adstxt_path) else ""
    adstxt_lines = [ln.strip() for ln in adstxt_txt.splitlines() if ln.strip()]
    add("ads.txt · AdSense 게시자 직거래 라인", adstxt_lines == [ADS_TXT_LINE],
        adstxt_lines[0] if adstxt_lines == [ADS_TXT_LINE] else f"없음/불일치: {adstxt_txt.strip()[:80] or '파일 없음'}")

    # 4) 깨진 내부 링크 (전체 종목 + 가이드 6 페이지)
    broken = []
    page_files = [p["path"] for p in pages] + [os.path.join(SITE, s, "index.html") for s in GUIDE_SLUGS]
    checked = 0
    for pf in page_files:
        if not os.path.exists(pf):
            continue
        _, c = _parse_html(pf)
        for tag, attr, val in c.links:
            if tag == "link" and attr == "href" and (val.startswith("https://") or val.startswith("data:")):
                continue
            tgt = _check_local_link(os.path.dirname(pf), val)
            if tgt is None:
                continue
            checked += 1
            if not os.path.exists(tgt):
                broken.append((os.path.relpath(pf, SITE), val))
    add("내부 링크 무결성", not broken,
        f"{checked}개 상대 링크 확인 · 깨진 링크 {len(broken)}" + (f" (예: {broken[:3]})" if broken else ""))

    # 5) 메인 index.html 연동 확인(푸터 내비 · query 진입 · 미니앱 런타임 구분)
    site_idx = os.path.join(SITE, "index.html")
    mini_idx = os.path.normpath(os.path.join(ROOT, "..", "mini-apps", "stocktier", "index.html"))
    site_txt = open(site_idx, encoding="utf-8").read() if os.path.exists(site_idx) else ""
    mini_txt = open(mini_idx, encoding="utf-8").read() if os.path.exists(mini_idx) else ""
    foot_ok = ('id="footNav"' in site_txt and "renderFootNav" in site_txt and "parseQuery" in site_txt
               and 'name="st-runtime" content="site"' in site_txt
               and all(f"FLAGS" in site_txt and x in site_txt for x in ("CN/HK", "DEFAULT_LOCALE", "LANGS")))
    mini_ok = ('name="st-runtime" content="mini"' in mini_txt and "openSiteInfo" in mini_txt
               and 'id="footNav"' in mini_txt and len(mini_txt) == len(strip_adsense(strip_ga4(site_txt))))
    add("메인 사이트 푸터 내비 · query 진입", foot_ok, "footNav · renderFootNav · parseQuery · st-runtime=site")
    add("미니앱 빌드 · 푸터 모달 전환", mini_ok, "mini-apps/stocktier/index.html · st-runtime=mini · openSiteInfo · GA4·AdSense 제외")
    site_ga = has_single_ga4(site_txt)
    mini_ga = "G-6FMZCMGSNY" in mini_txt or "googletagmanager.com/gtag/js" in mini_txt
    add("GA4 태그 삽입(홈 index.html · 미니앱 제외)", site_ga and not mini_ga,
        f"홈 블록 정확히 1개 {'OK' if site_ga else 'FAIL'} · 미니앱 사본 {'포함됨(FAIL)' if mini_ga else '0개(OK)'}")
    site_ads = has_single_adsense(site_txt)
    mini_ads = ADSENSE_CLIENT in mini_txt or "pagead2.googlesyndication.com" in mini_txt
    add("AdSense 스크립트 삽입(홈 index.html · 미니앱 제외)", site_ads and not mini_ads,
        f"홈 블록 정확히 1개 {'OK' if site_ads else 'FAIL'} · 미니앱 사본 {'포함됨(FAIL)' if mini_ads else '0개(OK)'}")
    return ok_all, checks


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else None)
