#!/usr/bin/env python3
"""StockTier Global — SEO 정적 랜딩 페이지 · sitemap.xml · robots.txt 빌더.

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
from zh_hant import to_traditional  # 중국어 간체→번체(繁體) 간이 변환 (홍콩/중국 시장 정적 페이지용)
import langsplit  # 다국어 data-lang -> EN 기본 HTML + /data/i18n/{key}.json 언어팩
import ko_terms  # 영문 섹터·업종 → 한국어 표기(한국어 페이지 잔존 영문 정리)
import oneliner  # 심플 한줄평 — 상태 분류·5개국어 문구 (src/oneliner.py 단일 원천)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
DATA_JSON = os.path.join(SITE, "data", "global_latest.json")
I18N_DIR = os.path.join(SITE, "data", "i18n")


def i18n_key(*parts):
    """페이지 → 언어팩 파일 키 (영소문자·숫자·하이픈만)."""
    return re.sub(r"[^a-z0-9]+", "-", "-".join(str(p) for p in parts).lower()).strip("-")


def add_i18n_meta(html_text, key):
    if 'name="st-i18n"' in html_text:
        return html_text
    meta = f'<meta name="st-i18n" content="/data/i18n/{key}.json">\n'
    return html_text.replace("</head>", meta + "</head>", 1)


def split_page_html(html_text, key):
    """EN 기본 HTML로 분리하고 번역은 /data/i18n/{key}.json에 저장. 이미 분리된 HTML은 그대로 둔다."""
    if 'data-i18n="' in html_text:
        return html_text
    new_html, tr, _st = langsplit.split_html(html_text)
    langsplit.write_json(os.path.join(I18N_DIR, key + ".json"), tr)
    return new_html


def load_i18n_pack(key):
    p = os.path.join(I18N_DIR, key + ".json")
    if not os.path.exists(p):
        return {}
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f) or {}
    except Exception:  # noqa: BLE001
        return {}


def pack_text(pack):
    """언어팩 안의 모든 번역 문자열을 평문으로 합친다(언어별 내용 존재 검증용)."""
    out = []
    for k, v in (pack or {}).items():
        if isinstance(v, dict):
            out.extend(str(x) for x in v.values())
        elif isinstance(v, list):
            out.extend(str(x) for x in v)
        else:
            out.append(str(v))
    return " ".join(out)
DOMAIN = "https://stocktierglobal.com"
GUIDE_SLUGS = ["methodology", "glossary", "about", "contact", "privacy", "terms", "disclaimer"]
GUIDE_TITLES = {
    "methodology": "산출 방법론",
    "glossary": "지표 용어사전",
    "about": "소개",
    "contact": "문의",
    "privacy": "개인정보처리방침",
    "terms": "이용약관",
    "disclaimer": "투자 유의·면책",
}
CHARTTIER_PATH = "/charttier/"
CHARTTIER_URL = DOMAIN + CHARTTIER_PATH
TRACK_RECORD_PATH = "/track-record/"
TRACK_RECORD_URL = DOMAIN + TRACK_RECORD_PATH
PULSE_URL = DOMAIN + "/pulse/"   # StockTier Market Pulse (마켓보드) — 항상 sitemap 에 포함
TRACK_RECORD_LABELS = {
    "ko": "검증 기록",
    "en": "Track Record",
    "ja": "実績",
    "zh": "战绩",
    "id": "Rekam Jejak",
}
TRACK_RECORD_BADGE = {
    "ko": "추적중",
    "en": "TRACKING",
    "ja": "追跡中",
    "zh": "追踪中",
    "id": "Melacak",
}
GUIDE_TITLES_EN = {
    "methodology": "Methodology",
    "glossary": "Glossary",
    "about": "About",
    "contact": "Contact",
    "privacy": "Privacy",
    "terms": "Terms",
    "disclaimer": "Disclaimer",
}
CONTACT_LABELS = {"ko": "문의", "en": "Contact", "ja": "お問い合わせ", "zh": "联系我们", "id": "Kontak"}
FAVICON = ('<link rel="icon" href="/favicon.ico?v=2" sizes="any">\n'
           '<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png?v=2">\n'
           '<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png?v=2">\n'
           '<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png?v=2">\n'
           '<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png?v=2">\n'
           '<link rel="manifest" href="/manifest.webmanifest?v=2">')
THEME_EARLY = ("<script>(function(){try{var t=localStorage.getItem('stg_theme');"
               "var d=document.documentElement.getAttribute('data-theme-default')||'light';"
               "document.documentElement.setAttribute('data-theme',(t==='light'||t==='dark')?t:d);}catch(e){}})();</script>")
BRAND_MARK = ('<span class="brand-mark has-logo" aria-hidden="true">'
              '<img src="/logo.png" alt="" width="30" height="30" decoding="async"></span>')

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
    "EU": ("유럽 (영국·스위스 포함)", "Europe (incl. UK/CH)", "欧州（英国・スイス含む）", "欧洲（含英国·瑞士）"),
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


LANGS4 = ("ko", "en", "ja", "zh")

# 정적 페이지 4개 언어 공통 UI 문구 (ko / en / ja / zh)
UI = {
    "ko": {
        "nav_board": "티어보드", "nav_etf": "ETF 티어", "nav_guides": "가이드", "nav_methodology": "방법론", "nav_glossary": "용어사전", "nav_about": "소개",
        "anchor_home": "StockTier Global 홈", "anchor_menu": "사이트 메뉴",
        "foot_disc": "본 페이지는 공개 시세 기반 정량 계산 참고치이며 매매 추천·투자 자문이 아닙니다. 최종 판단과 책임은 투자자 본인에게 있습니다.",
        "h_levels": "지지 · 저항 · 이탈 참고선", "lv_support": "지지 참고대", "lv_resistance": "상단 저항 참고선", "lv_exit": "하방 이탈 참고선",
        "lv_avg": "평균 {v}", "sub_res": "{basis} · 현재가 대비 {pct}", "sub_exit": "현재가 대비 {pct}{capped}",
        "capped": " · 이탈폭 상한 적용", "rr_word": "±10% 참조 구간",
        "note": "지지 참고대 평균 <b>{avg}</b> 대비: 저항 {res}·이탈 {exit} · 현재가 대비: 저항 {rc}·이탈 {ec} · 기준가 대비 ±10% 참조 구간(연구 기준 상단 +10%·하단 −10%, 지지 참고대 하단이 그보다 아래면 하방 이탈은 지지 참고대 하단 기준) · <a href=\"../../methodology/#levels\">산식 보기</a>",
        "h_breakdown": "5대 통합 점수 구성 (95:5 가중)", "th_axis": "통합 지표", "th_score": "점수 / 100 · 가중치", "total": "통합 점수",
        "h_points": "4대 핵심 포인트",
        "cta_open": "티어보드에서 {name} 스코어카드 열기 →", "cta_board": "{market} 전체 티어보드 보기", "cta_method": "산출 방법론 보기",
        "noscript": "버튼으로 이동하려면 브라우저에서 JavaScript를 허용해 주세요. 주소창에 stocktierglobal.com/?market={dir}&amp;stock={ticker} 를 입력해도 됩니다.",
        "h_related": "{market} 같은 시장 종목",
        "quiet": "이 페이지의 수치는 {date} 정규장 종가 기준입니다. 점수·등급은 정량 참고치이며 매매 추천·투자 자문이 아닙니다. 용어가 낯설다면 <a href=\"../../glossary/\">지표 용어사전</a>을, 전체 규칙은 <a href=\"../../methodology/\">산출 방법론</a>을 참고하세요.",
        "rank": "시장 내 {rank}/{count}위 · 벤치마크 {bench}",
        "notices_b": "투자 유의 안내", "gates_b": "적용된 게이트·보정",
        "lev": "레버리지·인버스 · 최대 B", "new": "신규 상장 결측 보정",
        "move": "{ar} {prev}→{grade} 등급 변동",
        "title": "{label} 오늘의 종목 등급: {grade}등급 ({score}/100) · 지지·저항 | StockTier Global",
        "desc": "{date} 종가 {close} 기준 {label} 정량 등급 {grade}등급({score}/100). 지지 {sup}·저항 {res}·하방 참고 {exit}. 정량 신호이며 투자 자문이 아닙니다.",
        "pts_kr": "추세·거래량·가치 핵심 포인트와 v8 TrendFlow 95:5 통합 점수 요약.", "pts_other": "추세·거래량·가치 핵심 포인트와 v8 TrendFlow 95:5 통합 점수 요약.",
        "og_alt": "StockTier Global 스코어카드",
    },
    "en": {
        "nav_board": "Tier Board", "nav_etf": "ETF Tiers", "nav_guides": "Guides", "nav_methodology": "Methodology", "nav_glossary": "Glossary", "nav_about": "About",
        "anchor_home": "StockTier Global home", "anchor_menu": "Site menu",
        "foot_disc": "Reference figures are quantitative calculations from public market data, not investment advice or a recommendation. Final decisions and responsibility rest with the investor.",
        "h_levels": "Support · Resistance · Downside reference", "lv_support": "Support zone", "lv_resistance": "Resistance line", "lv_exit": "Downside reference line",
        "lv_avg": "Avg {v}", "sub_res": "{basis} · vs current price {pct}", "sub_exit": "vs current price {pct}{capped}",
        "capped": " · downside-reference cap applied", "rr_word": "±10% reference band",
        "note": "Vs support-zone average <b>{avg}</b>: resistance {res}, downside ref {exit} · vs current price: resistance {rc}, downside ref {ec} · ±10% reference band from the close (study upper +10% / lower −10%; if the support zone's lower bound sits below the downside reference line, the downside reference is measured from the support-zone low) · <a href=\"../../methodology/#en-levels\">formula</a>",
        "h_breakdown": "5 unified scores (95:5 weights)", "th_axis": "Unified score", "th_score": "Score / 100 · weight", "total": "Total",
        "h_points": "Four key points",
        "cta_open": "Open the {name} scorecard in the tier board →", "cta_board": "Full {market} tier board", "cta_method": "Scoring methodology",
        "noscript": "Enable JavaScript to use the buttons, or open stocktierglobal.com/?market={dir}&amp;stock={ticker} directly.",
        "h_related": "More {market} names",
        "quiet": "Figures shown are as of the {date} regular close. Scores and tiers are quantitative reference figures, not investment advice. See the <a href=\"../../glossary/\">glossary</a> and <a href=\"../../methodology/\">methodology</a> for details.",
        "rank": "rank {rank} of {count} · benchmark {bench}",
        "notices_b": "Notices", "gates_b": "Gates &amp; adjustments applied",
        "lev": "Leveraged / inverse · cap B", "new": "New listing adjusted",
        "move": "{ar} {prev}→{grade} tier move",
        "title": "{label} Stock Rating Today: {grade} Tier ({score}/100), Support & Resistance | StockTier Global",
        "desc": "{name} ({ticker}) closed {close} on {date}: {grade} tier, {score}/100. Support {sup}, resistance {res}, downside ref {exit}. Quantitative signal, not investment advice.",
        "desc_short": "{name} ({ticker}) closed {close} on {date}: {grade} tier, {score}/100. Support {sup}, resistance {res}. Quantitative signal, not investment advice.",
        "pts_kr": "Key trend, volume & flow and valuation points, with v8 TrendFlow 95:5 unified scores.", "pts_other": "Key trend, volume & flow and valuation points, with v8 TrendFlow 95:5 unified scores.",
        "og_alt": "StockTier Global scorecard",
    },
    "ja": {
        "nav_board": "ティアボード", "nav_etf": "ETFティア", "nav_guides": "ガイド", "nav_methodology": "方法論", "nav_glossary": "用語集", "nav_about": "紹介",
        "anchor_home": "StockTier Global ホーム", "anchor_menu": "サイトメニュー",
        "foot_disc": "本ページは公開相場に基づく定量的な計算の参考値であり、売買推奨・投資助言ではありません。最終判断と責任は投資家ご本人にあります。",
        "h_levels": "サポート・レジスタンス・下値参考線", "lv_support": "サポート参考帯", "lv_resistance": "上値抵抗参考線", "lv_exit": "下値参考線",
        "lv_avg": "平均 {v}", "sub_res": "{basis} · 現在値比 {pct}", "sub_exit": "現在値比 {pct}{capped}",
        "capped": " · 下値参考幅上限適用", "rr_word": "±10% 参考レンジ",
        "note": "サポート参考帯平均 <b>{avg}</b> 比：レジスタンス {res}・下値参考 {exit} · 現在値比：レジスタンス {rc}・下値参考 {ec} · 終値比 ±10% 参考レンジ（研究基準上限 +10%・下限 −10%、サポート参考帯の下限がその下にある場合、下値参考はサポート参考帯の下限基準）· <a href=\"../../methodology/#en-levels\">算式</a>",
        "h_breakdown": "5大統合スコア構成（95:5 加重）", "th_axis": "統合指標", "th_score": "スコア / 100・重み", "total": "統合スコア",
        "h_points": "4つの主要ポイント",
        "cta_open": "ティアボードで {name} のスコアカードを開く →", "cta_board": "{market} 全体ティアボードを見る", "cta_method": "算出方法を見る",
        "noscript": "ボタンを使うにはブラウザで JavaScript を有効にするか、stocktierglobal.com/?market={dir}&amp;stock={ticker} を直接開いてください。",
        "h_related": "{market} 同市場の銘柄",
        "quiet": "このページの数値は {date} 通常取引の終値基準です。スコア・評価は定量的な参考値であり、売買推奨・投資助言ではありません。用語は<a href=\"../../glossary/\">指標用語集</a>、全ルールは<a href=\"../../methodology/\">算出方法</a>をご覧ください。",
        "rank": "市場内 {rank}/{count}位 · ベンチマーク {bench}",
        "notices_b": "投資上の注意", "gates_b": "適用されたゲート・補正",
        "lev": "レバレッジ・インバース · 最大 B", "new": "新規上場 欠損補正",
        "move": "{ar} {prev}→{grade} 格付変動",
        "title": "{label} 本日の格付: {grade}評価（{score}/100）· サポート・レジスタンス | StockTier Global",
        "desc": "{date}終値 {close} 時点の {label} 定量評価は {grade}評価（{score}/100）。サポート {sup}・レジスタンス {res}・下値参考 {exit}。定量シグナルであり投資助言ではありません。",
        "pts_kr": "トレンド・出来高・バリュエーションの主要ポイントと v8 TrendFlow 95:5 統合スコア要約。", "pts_other": "トレンド・出来高・バリュエーションの主要ポイントと v8 TrendFlow 95:5 統合スコア要約。",
        "og_alt": "StockTier Global スコアカード",
    },
    "zh": {
        "nav_board": "分级看板", "nav_etf": "ETF分级", "nav_guides": "研究指南", "nav_methodology": "计算方法", "nav_glossary": "指标词典", "nav_about": "关于",
        "anchor_home": "StockTier Global 首页", "anchor_menu": "网站菜单",
        "foot_disc": "本页面为基于公开行情的量化计算参考值，不构成买卖推荐或投资建议。最终判断与责任由投资者本人承担。",
        "h_levels": "支撑 · 阻力 · 下行参考线", "lv_support": "支撑参考区", "lv_resistance": "上方阻力参考线", "lv_exit": "下行参考线",
        "lv_avg": "均值 {v}", "sub_res": "{basis} · 较现价 {pct}", "sub_exit": "较现价 {pct}{capped}",
        "capped": " · 已适用下行参考幅度上限", "rr_word": "±10% 参考区间",
        "note": "较支撑参考区均值 <b>{avg}</b>：阻力 {res}·下行参考 {exit} · 较现价：阻力 {rc}·下行参考 {ec} · 较收盘价 ±10% 参考区间（研究基准上限 +10%·下限 −10%；若支撑参考区下沿位于下行参考线下方，下行参考以支撑参考区下沿为基准）· <a href=\"../../methodology/#en-levels\">查看公式</a>",
        "h_breakdown": "5 大综合评分构成（95:5 权重）", "th_axis": "综合指标", "th_score": "得分 / 100 · 权重", "total": "综合评分",
        "h_points": "四大核心看点",
        "cta_open": "在分级看板打开 {name} 评分卡 →", "cta_board": "查看 {market} 全部看板", "cta_method": "查看计算方法",
        "noscript": "如需使用按钮，请在浏览器中允许 JavaScript，或直接打开 stocktierglobal.com/?market={dir}&amp;stock={ticker}。",
        "h_related": "{market} 同市场标的",
        "quiet": "本页数值以 {date} 常规交易收盘价为基准。评分与等级为量化参考值，不构成买卖推荐或投资建议。术语请见<a href=\"../../glossary/\">指标词典</a>，完整规则请见<a href=\"../../methodology/\">计算方法</a>。",
        "rank": "市场排名 {rank}/{count} · 基准 {bench}",
        "notices_b": "提示与注意", "gates_b": "已适用的门槛与修正",
        "lev": "杠杆·反向 · 最高 B", "new": "新上市 缺失修正",
        "move": "{ar} {prev}→{grade} 等级变动",
        "title": "{label} 今日评级：{grade}级（{score}/100）· 支撑与阻力 | StockTier Global",
        "desc": "{date}收盘 {close}，{label} 量化评级 {grade}级（{score}/100）。支撑 {sup}·阻力 {res}·下行参考 {exit}。量化信号，并非投资建议。",
        "pts_kr": "趋势·成交量·估值核心看点与 v8 TrendFlow 95:5 综合评分摘要。", "pts_other": "趋势·成交量·估值核心看点与 v8 TrendFlow 95:5 综合评分摘要。",
        "og_alt": "StockTier Global 评分卡",
    },
}

GUIDE_TITLES_JA = {"methodology": "算出方法", "glossary": "指標用語集", "about": "紹介", "contact": "お問い合わせ", "privacy": "プライバシーポリシー", "terms": "利用規約", "disclaimer": "投資上の注意・免責"}


# ---------------------------------------------------------------------------
# 주요 종목 고유 기업·산업 해설 (data/company_profiles.json)
# ---------------------------------------------------------------------------
PROFILES_JSON = os.path.join(ROOT, "data", "company_profiles.json")


def _load_company_profiles():
    try:
        with open(PROFILES_JSON, encoding="utf-8") as f:
            return (json.load(f) or {}).get("profiles") or {}
    except Exception:
        return {}


COMPANY_PROFILES = _load_company_profiles()
PROFILE_UI = {
    "h": ("기업·산업 맥락", "Company & Fundamental Context", "企業・産業の文脈", "公司与行业背景"),
    "k1": ("사업 구조 · 수익원", "Business structure & revenue", "事業構造・収益源", "业务结构与收入来源"),
    "k2": ("최근 실적 · 산업 맥락", "Recent results & industry context", "直近の業績・産業の文脈", "近期业绩与行业背景"),
    "k3": ("스톡티어에서 주목할 점", "What to watch in the StockTier score", "StockTier スコアで注目する点", "在 StockTier 评分中关注什么"),
    "note": ("12월 기준 편집 해설 — 기업의 정성적 배경 설명이며 투자 자문이 아닙니다.",
             "Editorial context as of December 2026 — qualitative company background, not investment advice.",
             "2026年12月時点の編集解説 — 企業の定性的な背景説明であり投資助言ではありません。",
             "2026年12月编辑背景 — 公司定性背景介绍，不构成投资建议。"),
}


def profile_html(s, mk):
    """종목 상세의 고유 기업·산업 해설 섹션. 프로필이 없으면 빈 문자열.
    번역이 실제로 있는 언어만 span으로 출력한다(없는 언어는 EN 기본 텍스트로 자연 폴백 — 같은 영어 문단 반복 금지)."""
    p = COMPANY_PROFILES.get(s.get("ticker"))
    if not p:
        return ""
    def spans(key):
        out = []
        for lg in LANGS4:
            val = p.get(f"{key}_{lg}")
            if not val:
                continue
            if lg == "zh":
                val = z(val, mk)
            out.append(f'<span data-lang="{lg}">{e(val)}</span>')
        return "".join(out)
    def heading(key):
        return "".join(f'<span data-lang="{lg}">{e(z(PROFILE_UI[key][i], mk))}</span>' for i, lg in enumerate(LANGS4))
    rows = "".join(
        f'<div class="profile-row"><span class="pr-k">{heading(rk)}</span><p class="pr-t">{spans(ck)}</p></div>'
        for rk, ck in (("k1", "biz"), ("k2", "ctx"), ("k3", "watch")))
    return (f'<details class="fold-sec" id="company-context"><summary>{heading("h")}</summary><div class="fold-body">\n  <div class="profile-box">{rows}</div>\n'
            f'  <p class="quiet" style="font-size:12px;margin-top:8px">{heading("note")}</p></div></details>')
GUIDE_TITLES_ZH = {"methodology": "计算方法", "glossary": "指标词典", "about": "关于", "contact": "联系我们", "privacy": "隐私政策", "terms": "服务条款", "disclaimer": "投资提示·免责声明"}


US_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def us_date(iso):
    """ISO YYYY-MM-DD → 미국식 'Dec 29, 2026' (영문 날짜 표기)."""
    try:
        y, m, d = str(iso)[:10].split("-")
        return f"{US_MONTHS[int(m) - 1]} {int(d)}, {y}"
    except Exception:
        return str(iso or "")


def z(text, mk):
    """홍콩/중국(HK) 시장이면 번체(繁體)로 바꿔 출력한다."""
    if text is None:
        return text
    return to_traditional(text)


def price_l(v, cur, lang):
    """언어별 가격 문자열 — 한국어 원화는 '원', 그 외 언어는 'KRW' 등 통화 코드."""
    if cur == "KRW":
        return fmt_price(v, cur) if lang == "ko" else fmt_price_en(v, cur)
    return fmt_price(v, cur)


def price_4(v, cur):
    """4개 언어 가격 스팬 — 원화만 언어별 표기가 다르고 나머지는 공통."""
    if cur == "KRW":
        return "".join(f'<span data-lang="{lg}">{e(price_l(v, cur, lg))}</span>' for lg in LANGS4)
    return e(fmt_price(v, cur))


def signed_money_l(v, cur, lang):
    """부호 포함 변동 금액 (ko: -1,600원 / 그 외: +1,600 KRW 등)."""
    try:
        f = float(v or 0)
    except (TypeError, ValueError):
        f = 0.0
    s = f"{f:+,.0f}" if cur == "KRW" else None
    if cur == "KRW":
        return f"{s}원" if lang == "ko" else f"{s} KRW"
    return signed_change(v, cur)


def ui(mk, lang):
    d = dict(UI[lang])
    if lang == "zh" and mk == "HK":
        for k, v in list(d.items()):
            d[k] = z(v, mk)
    return d


def _track_record_spans():
    return "".join(f'<span data-lang="{lg}">{e(TRACK_RECORD_LABELS[lg])}</span>' for lg in ("ko", "en", "ja", "zh", "id"))


def contact_link(prefix):
    spans = "".join(f'<span data-lang="{lg}">{e(CONTACT_LABELS[lg])}</span>' for lg in ("ko", "en", "ja", "zh", "id"))
    return f'<a href="{prefix}contact/" class="has-id">{spans}</a>'


ETF_NAV_LABELS = {"ko": "ETF 티어", "en": "ETF Tiers", "ja": "ETFティア", "zh": "ETF分级", "id": "Tier ETF"}
NAV_MORE_LABELS = {"ko": "더보기", "en": "More", "ja": "その他", "zh": "更多", "id": "Lainnya"}
NAV_MORE_SLUGS = ("guides", "methodology", "glossary", "about", "contact")
# 동종업종·ETF 비교(/compare/) — 핵심 4번째 메뉴(⚔️ Stock vs Stock)로 승격, 푸터에도 노출
COMPARE_PATH = "/compare/"
COMPARE_URL = DOMAIN + COMPARE_PATH
COMPARE_NAV_LABELS = {"ko": "비교", "en": "Compare", "ja": "比較", "zh": "对比", "id": "Bandingkan"}
# 핵심 4번째 메뉴 라벨 (아이콘 ⚔️ 와 함께 상단 메뉴에 노출)
VS_NAV_LABELS = {"ko": "주식 vs 주식", "en": "Stock vs Stock", "ja": "株式 vs 株式", "zh": "股票 vs 股票", "id": "Saham vs Saham"}
# 브랜드 옆 알약 버튼 — 📡 Market Pulse(/pulse/) (EN 기본 · 5개국어)
PULSE_NAV_LABELS = {"ko": "📡 시황", "en": "📡 Market", "ja": "📡 市況", "zh": "📡 大盤", "id": "📡 Pasar"}


def header_html(prefix, active=None):
    """상단 메뉴 v2 — 핵심 4개(📊 Tier Board · 🔁 ETF Tiers ↗ · 🏆 Track Record · ⚔️ Stock vs Stock)만 노출,
    🎮 ChartTier · Guides · Methodology · Glossary · About · Contact 는 작은 `More ▾` 드롭다운 + 푸터 일반 <a href> 링크.
    (드롭다운은 <details> — HTML 안에 일반 <a href> 로 그대로 존재해 크롤러·JS 없는 방문자도 링크를 본다)"""
    def nav(slug, href, cur=None):
        cur = ' aria-current="page"' if active == slug else ""
        spans = "".join(f'<span data-lang="{lg}">{e(ui("KR", lg)["nav_" + slug])}</span>' for lg in LANGS4)
        return f'<a href="{href}"{cur}>{spans}</a>'
    board_spans = "".join(f'<span data-lang="{lg}">{e(ui("KR", lg)["nav_board"])}</span>' for lg in LANGS4)
    board_cur = ' aria-current="page"' if active == "board" else ""
    tr_cur = ' aria-current="page"' if active == "track-record" else ""
    tr_badge = "".join(f'<span data-lang="{lg}">{e(TRACK_RECORD_BADGE[lg])}</span>' for lg in ("ko", "en", "ja", "zh", "id"))
    tr_link = (f'<a href="{prefix}track-record/" class="has-id tr-live"{tr_cur}'
               f'><span class="ni" aria-hidden="true">🏆</span>{_track_record_spans()}'
               f'<span class="tr-live-badge" aria-hidden="true"><i></i>{tr_badge}</span></a>')
    etf_spans = "".join(f'<span data-lang="{lg}">{e(ETF_NAV_LABELS[lg])}</span>' for lg in ("ko", "en", "ja", "zh", "id"))
    more_spans = "".join(f'<span data-lang="{lg}">{e(NAV_MORE_LABELS[lg])}</span>' for lg in ("ko", "en", "ja", "zh", "id"))
    more_links = "\n          ".join(
        (contact_link(prefix) if slug == "contact" else nav(slug, prefix + slug + "/"))
        for slug in NAV_MORE_SLUGS
    )
    more_links += f'\n          <a href="{prefix}charttier/">🎮 ChartTier</a>'
    vs_spans = "".join(f'<span data-lang="{lg}">{e(VS_NAV_LABELS[lg])}</span>' for lg in ("ko", "en", "ja", "zh", "id"))
    pulse_spans = "".join(f'<span data-lang="{lg}">{e(PULSE_NAV_LABELS[lg])}</span>' for lg in ("ko", "en", "ja", "zh", "id"))
    cmp_cur = ' aria-current="page"' if active == "compare" else ""
    return f'''<header class="site-head">
  <div class="wrap head-row">
    <a class="brand" href="{prefix}index.html" aria-label="StockTier Global 홈" data-aria-ko="StockTier Global 홈" data-aria-en="StockTier Global home">
      {BRAND_MARK}
      <span class="brand-text"><span class="wordmark"><span class="wm-main">STOCKTIER</span><span class="wm-global">GLOBAL</span></span><span class="site-url">stocktierglobal.com</span></span>
    </a>
    <a class="brand-switch has-id pulse-link" href="{prefix}pulse/" aria-label="StockTier Market Pulse">{pulse_spans}<span class="ar" aria-hidden="true">↗</span></a>
    <nav class="site-nav" aria-label="Site menu" data-aria-ko="사이트 메뉴" data-aria-en="Site menu">
      <a href="{prefix}index.html"{board_cur}><span class="ni" aria-hidden="true">📊</span>{board_spans}</a>
      <a href="{prefix}etf/"><span class="ni" aria-hidden="true">🔁</span>{etf_spans}<span class="nm-ar" aria-hidden="true">↗</span></a>
      {tr_link}
      <a href="{prefix}compare/"{cmp_cur}><span class="ni" aria-hidden="true">⚔️</span>{vs_spans}</a>
      <details class="nav-more">
        <summary class="nav-more-btn" aria-haspopup="true">{more_spans} <span class="nm-caret" aria-hidden="true">▾</span></summary>
        <div class="nav-more-menu">
          {more_links}
        </div>
      </details>
    </nav>
    <div class="lang-switch" role="group" aria-label="Language">
      <button type="button" data-set-lang="en" aria-pressed="true" aria-label="English">EN</button>
      <button type="button" data-set-lang="ko" aria-pressed="false" aria-label="한국어">KO</button>
      <details class="lang-more">
        <summary class="lang-more-btn" aria-haspopup="true" aria-label="More languages" title="More languages"><span class="lm-code" aria-hidden="true">JA</span><span class="lm-caret" aria-hidden="true">▾</span></summary>
        <div class="lang-more-menu" role="group" aria-label="More languages">
          <button type="button" data-set-lang="ja" aria-pressed="false" aria-label="日本語"><span class="lm-abbr">JA</span><span class="lm-name">日本語</span></button>
          <button type="button" data-set-lang="zh" aria-pressed="false" aria-label="简体中文"><span class="lm-abbr">ZH</span><span class="lm-name">简体中文</span></button>
          <button type="button" class="hant-btn" data-set-hant="1" aria-pressed="false" aria-label="繁體中文" title="繁體中文"><span class="lm-abbr">繁</span><span class="lm-name">繁體中文</span></button>
          <button type="button" data-set-lang="id" aria-pressed="false" aria-label="Bahasa Indonesia"><span class="lm-abbr">ID</span><span class="lm-name">Bahasa Indonesia</span></button>
        </div>
      </details>
    </div>
    <button class="theme-toggle" type="button" data-theme-toggle aria-label="Switch theme" title="Switch theme"><span class="tt-ico" aria-hidden="true">☀️</span></button>
  </div>
</header>'''


def footer_html(prefix):
    links = [("index.html", "board"), ("track-record/", "track-record"), ("guides/", "guides")]
    for slug in GUIDE_SLUGS:
        links.append((slug + "/", slug))

    def label(slug, lg):
        if slug == "board":
            return ui("KR", lg)["nav_board"]
        if slug == "track-record":
            return TRACK_RECORD_LABELS[lg]
        if slug == "guides":
            return ui("KR", lg)["nav_guides"]
        if slug == "contact":
            return CONTACT_LABELS[lg]
        if lg == "ko":
            return GUIDE_TITLES[slug]
        if lg == "en":
            return GUIDE_TITLES_EN[slug]
        if lg == "ja":
            return GUIDE_TITLES_JA[slug]
        return GUIDE_TITLES_ZH[slug]

    parts = []
    for href, slug in links:
        lgs = ("ko", "en", "ja", "zh", "id") if slug in ("track-record", "contact") else LANGS4
        spans = "".join(f'<span data-lang="{lg}">{e(label(slug, lg))}</span>' for lg in lgs)
        cls = ' class="has-id"' if slug in ("track-record", "contact") else ""
        parts.append(f'<a href="{prefix}{href}"{cls}>{spans}</a>')
    nav = '<span class="dot">·</span>'.join(parts)
    nav += f'<span class="dot">·</span><a href="{prefix}charttier/">🎮 ChartTier</a>'
    cmp_foot = "".join(f'<span data-lang="{lg}">{e(COMPARE_NAV_LABELS[lg])}</span>' for lg in ("ko", "en", "ja", "zh", "id"))
    nav += f'<span class="dot">·</span><a href="{prefix}compare/">{cmp_foot} ⇄</a>'
    nav += '<span class="dot">·</span><a href="https://x.com/Stocktierglobal" target="_blank" rel="noopener noreferrer">𝕏 @Stocktierglobal</a>'
    discs = "".join(f'<span data-lang="{lg}">{e(UI[lg]["foot_disc"])}</span>' for lg in LANGS4)
    return f'''<footer class="site-foot">
  <div class="wrap">
    <nav class="foot-nav" aria-label="Footer">
      {nav}
    </nav>
    <p class="foot-disc">{discs}</p>
    <div class="foot-copy"><span>© 2026 StockTier Global · stocktierglobal.com</span></div>
  </div>
</footer>'''



# ---------------------------------------------------------------------------
# 6번: 변동성 배지 · StockTier Daily 뉴스레터 폼 (5개국어)
# ---------------------------------------------------------------------------
VOL_LABEL = {
    "high": {"ko": "고변동성 주의", "en": "High Volatility", "ja": "高ボラティリティ注意", "zh": "高波动注意", "id": "Volatilitas Tinggi"},
    "medium": {"ko": "중변동성", "en": "Medium Volatility", "ja": "中ボラティリティ", "zh": "中等波动", "id": "Volatilitas Sedang"},
    "low": {"ko": "저변동성", "en": "Low Volatility", "ja": "低ボラティリティ", "zh": "低波动", "id": "Volatilitas Rendah"},
}
NL_COPY = {
    "eyebrow": "StockTier Daily",
    "ko": {"title": "매일 등급이 바뀐 종목을 메일로 받아보세요.", "desc": "시장이 열린 날마다 한 통. 어떤 종목이 왜 바뀌었는지까지 정리해 드립니다. 무료, 언제든 해지 가능.", "btn": "데일리 무버 받기"},
    "en": {"title": "Daily tier movers, in your inbox.", "desc": "One email every market day: which stocks changed tier, and why it matters. Free. No spam, unsubscribe anytime.", "btn": "Get the daily movers"},
    "ja": {"title": "毎日、ティアが変わった銘柄をメールで。", "desc": "市場が開いた日は毎日1通。どの銘柄がなぜ変わったかをまとめてお届けします。無料・いつでも配信停止可能。", "btn": "デイリームーバーを受け取る"},
    "zh": {"title": "每天把等级变动的标的发到你的邮箱。", "desc": "每个交易日一封：哪些标的变了等级、为什么。免费，随时可退订。", "btn": "获取每日异动"},
    "id": {"title": "Penggerak tier harian, di inbox Anda.", "desc": "Satu email setiap hari pasar: saham mana yang berubah tier dan mengapa. Gratis, tanpa spam, bisa berhenti kapan saja.", "btn": "Dapatkan penggerak harian"},
}
NL_STOCK = {
    "ko": {"title": "매일 등급이 바뀐 종목을 메일로 받아보세요.", "desc": "시장이 열린 날마다 한 통. 어떤 종목이 왜 바뀌었는지까지 정리해 드립니다. 무료, 언제든 해지 가능.", "btn": "데일리 무버 받기"},
    "en": {"title": "Get alerted when {TICKER} changes tier.", "desc": "Join StockTier Daily and never miss a tier change on the stocks you follow.", "btn": "Alert me"},
    "ja": {"title": "{TICKER} のティアが変わったらメールでお知らせ。", "desc": "StockTier Daily に登録して、注目銘柄のティア変動を見逃さないでください。", "btn": "通知を受け取る"},
    "zh": {"title": "{TICKER} 等级变动时邮件提醒你。", "desc": "订阅 StockTier Daily，不错过你关注标的的每次等级变动。", "btn": "提醒我"},
    "id": {"title": "Dapatkan notifikasi saat {TICKER} berubah tier.", "desc": "Gabung StockTier Daily dan jangan lewatkan perubahan tier pada saham yang Anda pantau.", "btn": "Ingatkan saya"},
}
NL_NOTE = {
    "ko": "구독하면 StockTier Daily 데일리 메일을 받습니다. Buttondown이 발송을 처리하며, 메일 하단에서 언제든 구독을 해지할 수 있습니다.",
    "en": "By subscribing you get the StockTier Daily email. Buttondown handles delivery; you can unsubscribe anytime from the link at the bottom of each email.",
    "ja": "登録すると StockTier Daily のメールが届きます。配信は Buttondown が行い、メール下部のリンクからいつでも配信停止できます。",
    "zh": "订阅后将收到 StockTier Daily 邮件，由 Buttondown 负责发送；可随时通过邮件底部的链接退订。",
    "id": "Dengan mendaftar Anda menerima email StockTier Daily. Pengiriman ditangani Buttondown; Anda bisa berhenti kapan saja lewat tautan di bagian bawah email.",
}
NL_EMAIL_PH = {"ko": "이메일 주소", "en": "you@example.com", "ja": "メールアドレス", "zh": "邮箱地址", "id": "alamat email"}


def _zh5(text, mk):
    return z(text, mk)


def vol_badge_html(s, mk):
    """ATR(14)% 기준 Low(<3%) / Medium(3~6%) / High(>=6%) 변동성 배지."""
    atr = (s.get("indicators") or {}).get("atr_pct")
    try:
        a = float(atr)
    except (TypeError, ValueError):
        return ""
    lvl = "high" if a >= 6 else ("medium" if a >= 3 else "low")
    spans = "".join(f'<span data-lang="{lg}">{e(_zh5(VOL_LABEL[lvl][lg], mk))}</span>' for lg in LANGS5)
    return f'<span class="vol-badge {lvl} has-id" title="ATR(14) {a:.1f}%">{spans}<b>ATR {a:.1f}%</b></span>'


def newsletter_html_stock(ticker, mk):
    """정적 종목 페이지 하단 StockTier Daily 구독 폼 (5개국어)."""
    def sp5(d, fmt=None):
        out = []
        for lg in LANGS5:
            val = d[lg]
            if fmt:
                val = val.replace("{TICKER}", ticker)
            out.append(f'<span data-lang="{lg}">{e(_zh5(val, mk))}</span>')
        return "".join(out)
    ph = NL_EMAIL_PH["en"]
    return ('<section class="nl-box has-id" aria-label="StockTier Daily newsletter">'
            f'<span class="nl-eyebrow">✉ {e(NL_COPY["eyebrow"])}</span>'
            f'<h2 class="nl-title">{sp5({lg: NL_STOCK[lg]["title"] for lg in LANGS5}, fmt=True)}</h2>'
            f'<p class="nl-desc">{sp5({lg: NL_STOCK[lg]["desc"] for lg in LANGS5})}</p>'
            '<form class="nl-form" action="https://buttondown.com/api/emails/embed-subscribe/stocktierdaily" method="post" target="popupwindow">'
            f'<input type="email" name="email" id="nlEmail" required placeholder="{e(ph)}" aria-label="Email" autocomplete="email">'
            '<input type="hidden" value="1" name="embed">'
            f'<button type="submit">{sp5({lg: NL_STOCK[lg]["btn"] for lg in LANGS5})}</button>'
            '</form>'
            f'<p class="nl-note">{sp5(NL_NOTE)}</p>'
            '</section>')


RB_TITLE = {"ko": "참고 구간", "en": "Reference range", "ja": "参考レンジ", "zh": "参考区间", "id": "Rentang referensi"}
RB_KICKER = {"ko": "REFERENCE RANGE", "en": "PRICE LEVELS", "ja": "PRICE LEVELS", "zh": "PRICE LEVELS", "id": "PRICE LEVELS"}
RB_RANGE = {"ko": "하방 이탈 — 상단 저항", "en": "Downside ref — Resistance", "ja": "下値参考 — 上値抵抗", "zh": "下行参考 — 上方阻力", "id": "Referensi bawah — Resistance"}
RB_EXIT = {"ko": "하방 이탈", "en": "Downside ref", "ja": "下値参考", "zh": "下行参考", "id": "Referensi bawah"}
RB_SUP = {"ko": "지지 참고대", "en": "Support", "ja": "サポート参考帯", "zh": "支撑参考区", "id": "Support"}
RB_NOW = {"ko": "현재가", "en": "Now", "ja": "現在値", "zh": "现价", "id": "Harga"}
RB_RES = {"ko": "상단 저항", "en": "Resistance", "ja": "上値抵抗", "zh": "上方阻力", "id": "Resistance"}
RB_BASE = {"ko": "기준", "en": "Base", "ja": "基準", "zh": "基准", "id": "Dasar"}
RB_AVG = {"ko": "평균 {v}", "en": "Avg {v}", "ja": "平均 {v}", "zh": "均值 {v}", "id": "Rata-rata {v}"}


def levels_html(s, mk):
    """지지 참고대·현재가·상단 저항·하방 이탈을 하나의 레인지 바로 보여 준다 (5개국어 · 실제 가격 비율 그대로 배치)."""
    lv = s["levels"]
    cur = s["currency"]
    sup_avg_plain = {lg: price_l(lv["support_avg"], cur, lg) for lg in LANGS5}
    sup_single = round(float(lv["support_min"])) == round(float(lv["support_max"]))
    pct_res_sup = fmt_pct(lv.get("pct_to_resistance_from_support"))
    pct_ex_sup = fmt_pct(lv.get("pct_to_exit_from_support"))
    pct_res_close = fmt_pct(lv.get("pct_to_resistance_from_close"))
    pct_ex_close = fmt_pct(lv.get("pct_to_exit_from_close"))
    rr = lv.get("risk_reward")
    rr_txt = f"{float(rr):.2f}" if rr is not None else "-"
    rrc = lv.get("risk_reward_from_close")
    rrc_txt = f"{float(rrc):.2f}" if rrc is not None else "-"
    note_ja = ui(mk, "ja")["note"].format(avg=e(sup_avg_plain["ja"]), res=pct_res_sup, exit=pct_ex_sup, rc=pct_res_close, ec=pct_ex_close, rr=e(rr_txt), rrc=e(rrc_txt))
    note_zh = ui(mk, "zh")["note"].format(avg=e(sup_avg_plain["zh"]), res=pct_res_sup, exit=pct_ex_sup, rc=pct_res_close, ec=pct_ex_close, rr=e(rr_txt), rrc=e(rrc_txt))
    note_ko = UI["ko"]["note"].format(avg=e(sup_avg_plain["ko"]), res=pct_res_sup, exit=pct_ex_sup, rc=pct_res_close, ec=pct_ex_close, rr=e(rr_txt), rrc=e(rrc_txt))
    note_en = UI["en"]["note"].format(avg=e(fmt_price_en(lv["support_avg"], cur)), res=pct_res_sup, exit=pct_ex_sup, rc=pct_res_close, ec=pct_ex_close, rr=e(rr_txt), rrc=e(rrc_txt))

    def sp5(d):
        return "".join(f'<span data-lang="{lg}">{e(z(d[lg], mk) if lg == "zh" else d[lg])}</span>' for lg in LANGS5)

    def sp_price(v):
        if cur == "KRW":
            return "".join(f'<span data-lang="{lg}">{e(price_l(v, cur, lg))}</span>' for lg in LANGS5)
        return e(price_l(v, cur, "en"))

    if sup_single:
        sup_price_html = sp_price(lv["support_min"])
        sup_sub_html = e(fmt_pct((float(lv["support_min"]) / float(s["close"]) - 1) * 100))
    else:
        if cur == "KRW":
            sup_price_html = "".join(f'<span data-lang="{lg}">{e(price_l(lv["support_min"], cur, lg) + "~" + price_l(lv["support_max"], cur, lg))}</span>' for lg in LANGS5)
        else:
            sup_price_html = e(price_l(lv["support_min"], cur, "en") + "~" + price_l(lv["support_max"], cur, "en"))
        sup_sub_html = sp5({lg: RB_AVG[lg].format(v=price_l(lv["support_avg"], cur, lg)) for lg in LANGS5})

    exit_v = float(lv["exit"]); res_v = float(lv["resistance"]); close_v = float(s["close"])
    sup_min_v = float(lv["support_min"]); sup_max_v = float(lv["support_max"]); sup_avg_v = float(lv["support_avg"])
    # 트랙 범위 = min(이탈, 지지 하단, 현재) ~ max(저항, 지지 상단, 현재) + 4% 여유
    #   저변동성 종목에서 지지 참고대가 하방 이탈보다 아래일 때도 파란 점·밴드가 왼쪽, 빨간 이탈 점이 그 오른쪽으로 분리된다.
    dom_lo = min(exit_v, sup_min_v, close_v); dom_hi = max(res_v, sup_max_v, close_v)
    dom_pad = (dom_hi - dom_lo) * 0.04 if dom_hi > dom_lo else 1.0
    dom_lo -= dom_pad; dom_hi += dom_pad
    dom = dom_hi - dom_lo
    if not dom or abs(dom) < 1e-9:
        dom = 1.0

    def pos(v):
        p = (float(v) - dom_lo) / dom
        return max(0.0, min(1.0, p))

    p_lo, p_avg, p_hi, p_now = pos(sup_min_v), pos(sup_avg_v), pos(sup_max_v), pos(close_v)
    p_exit, p_res = pos(exit_v), pos(res_v)
    exit_align = "left" if p_exit <= 0.07 else "center"
    res_align = "right" if p_res >= 0.93 else "center"

    def pc(v):
        return f"{max(0.0, min(1.0, v)) * 100:.2f}%"

    marks = sorted([(p_lo, "#60A5FA"), (p_hi, "#60A5FA"), (p_exit, "#FF5C6C"), (p_res, "#22C55E"), (p_now, "var(--rb-now)")])
    gstops = [(0.0, marks[0][1])] + marks + [(1.0, marks[-1][1])]
    grad = "linear-gradient(90deg," + ",".join(f"{c} {pc(p)}" for p, c in gstops) + ")"
    grade = e(s.get("grade") or "")
    sup_cls = "" if sup_single else " rb-sm"
    return f'''<div class="rangebar has-id g-{grade}" data-rb="1" aria-label="Reference price levels" style="--rb-now-x:{p_now * 100:.2f}%">
        <div class="rb-head">
          <span class="rb-title"><i class="rb-ey"></i>{sp5(RB_TITLE)}<em>{sp5(RB_KICKER)}</em></span>
          <span class="rb-range">{sp5(RB_RANGE)}</span>
        </div>
        <div class="rb-stage">
          <div class="rb-nowcap" data-anchor="{p_now:.4f}" style="left:{p_now * 100:.2f}%"><span class="rb-nowcap-lab">{sp5(RB_NOW)}</span><span class="rb-nowcap-px">{sp_price(s["close"])}</span></div>
          <div class="rb-glow" style="background:{grad}"></div>
          <div class="rb-track" style="background:{grad}"></div>
          <div class="rb-band" style="left:{p_lo * 100:.2f}%;width:{(p_hi - p_lo) * 100:.2f}%"></div>
          <span class="rb-pt rb-exit" style="left:{p_exit * 100:.2f}%"></span>
          <span class="rb-pt rb-sup" style="left:{p_avg * 100:.2f}%"></span>
          <span class="rb-pt rb-res" style="left:{p_res * 100:.2f}%"></span>
          <span class="rb-pt rb-now" style="left:{p_now * 100:.2f}%"><span class="rb-halo"></span><span class="rb-core"></span></span>
        </div>
        <div class="rb-labels">
          <div class="rb-lab rb-exit" data-role="exit" data-anchor="{p_exit:.4f}" data-align="{exit_align}">
            <span class="rb-chip"><i></i>{sp5(RB_EXIT)}</span>
            <span class="rb-price">{sp_price(lv["exit"])}</span>
            <span class="rb-sub rb-neg">{e(pct_ex_close)}</span>
          </div>
          <div class="rb-lab rb-sup" data-role="sup" data-anchor="{p_avg:.4f}" data-align="center">
            <span class="rb-chip"><i></i>{sp5(RB_SUP)}</span>
            <span class="rb-price{sup_cls}">{sup_price_html}</span>
            <span class="rb-sub">{sup_sub_html}</span>
          </div>
          <div class="rb-lab rb-res" data-role="res" data-anchor="{p_res:.4f}" data-align="{res_align}">
            <span class="rb-chip"><i></i>{sp5(RB_RES)}</span>
            <span class="rb-price">{sp_price(lv["resistance"])}</span>
            <span class="rb-sub rb-pos">{e(pct_res_close)}</span>
          </div>
        </div>
      </div>
      <p class="lv-note"><span data-lang="ko">{note_ko}</span><span data-lang="en">{note_en}</span><span data-lang="ja">{note_ja}</span><span data-lang="zh">{note_zh}</span></p>'''

AXIS_JA = {"trend": "トレンド・位置", "rs": "指数比相対強度", "flow": "需給・出来高", "momentum": "モメンタム", "value": "バリュエーション"}
AXIS_ZH = {"trend": "趋势·位置", "rs": "相对指数强度", "flow": "资金·成交量", "momentum": "动量", "value": "估值"}
AXIS_JA_US = dict(AXIS_JA, flow="売買代金・資金流入")
AXIS_ZH_US = dict(AXIS_ZH, flow="成交额·资金流向")


V8_LABELS = {
    "abv200": ("200일선 위", "Above 200-day MA", "200日線の上", "200日均线上方"),
    "pos250": ("250일 범위 위치", "250-day range position", "250日レンジ内位置", "250日区间内位置"),
    "a50": ("50일선 > 200일선", "50-day MA > 200-day MA", "50日線 > 200日線", "50日均线 > 200日均线"),
    "vr5": ("5/20일 거래량 비율", "5d/20d volume ratio", "5/20日出来高比", "5/20日成交量比"),
    "tvt": ("5/20일 거래대금 추세", "5d/20d turnover trend", "5/20日売買代金トレンド", "5/20日成交额趋势"),
    "dayvol": ("당일 거래량 비율", "Today's volume ratio", "当日出来高比", "当日成交量比"),
}
V8_ORDER = ("abv200", "pos250", "a50", "vr5", "tvt", "dayvol")
UNIFIED_LABELS = {
    "trend": ("장기 추세 위치", "Long-term trend position", "長期トレンド位置", "长期趋势位置"),
    "flow": ("거래량·대금 흐름", "Volume & value flow", "出来高・売買代金の流れ", "成交量·成交额流向"),
    "rs": ("상대강도 (지수 대비)", "Relative strength (vs index)", "相対強度（指数比）", "相对强度（vs 指数）"),
    "mom": ("모멘텀 (RSI·추세)", "Momentum (RSI·trend)", "モメンタム（RSI・トレンド）", "动量（RSI·趋势）"),
    "val": ("밸류에이션 (가치)", "Valuation (value)", "バリュエーション（割安度）", "估值（价值）"),
}


def breakdown_html(s, mk):
    if (s.get("model") == "v8") or ("abv200" in (s.get("breakdown") or {})):
        uni = s.get("unified") or []
        if uni:
            rows = []
            for u in uni:
                lb = UNIFIED_LABELS.get(u.get("key"), (u.get("key"),) * 4)
                wt = u.get("weight")
                wt_txt = (f' · {wt:g}%' if isinstance(wt, (int, float)) else '')
                rows.append(
                    f'<tr><td><span data-lang="ko">{e(lb[0])}</span><span data-lang="en">{e(lb[1])}</span>'
                    f'<span data-lang="ja">{e(lb[2])}</span><span data-lang="zh">{e(z(lb[3], mk))}</span></td>'
                    f'<td class="num">{fmt_score(u.get("score", 0))} / 100<small style="color:inherit;opacity:.7">{e(wt_txt)}</small></td></tr>')
            rows.append(
                f'<tr><td><b><span data-lang="ko">통합 점수 (95:5)</span><span data-lang="en">Total (95:5)</span>'
                f'<span data-lang="ja">総合スコア（95:5）</span><span data-lang="zh">{z("综合评分（95:5）", mk)}</span></b></td>'
                f'<td class="num"><b>{fmt_score(s["score"])} / 100</b></td></tr>')
            return ('<div class="table-wrap"><table><thead><tr>'
                    '<th><span data-lang="ko">통합 지표</span><span data-lang="en">Unified score</span>'
                    '<span data-lang="ja">統合指標</span><span data-lang="zh">' + z("综合指标", mk) + '</span></th>'
                    '<th class="num"><span data-lang="ko">점수 / 100 · 가중치</span><span data-lang="en">Score / 100 · weight</span>'
                    '<span data-lang="ja">スコア / 100・重み</span><span data-lang="zh">' + z("得分 / 100 · 权重", mk) + '</span></th>'
                    '</tr></thead><tbody>' + "".join(rows) + '</tbody></table></div>')
        rows = []
        for k in V8_ORDER:
            b = (s.get("breakdown") or {}).get(k, 0)
            mx = (s.get("breakdown_max") or {}).get(k, 100)
            lb = V8_LABELS[k]
            rows.append(
                f'<tr><td><span data-lang="ko">{e(lb[0])}</span><span data-lang="en">{e(lb[1])}</span>'
                f'<span data-lang="ja">{e(lb[2])}</span><span data-lang="zh">{e(z(lb[3], mk))}</span></td>'
                f'<td class="num">{fmt_score(b)} / {fmt_score(mx)}</td></tr>')
        rows.append(
            f'<tr><td><b><span data-lang="ko">TrendFlow 종합 점수</span><span data-lang="en">TrendFlow total</span>'
            f'<span data-lang="ja">TrendFlow 総合スコア</span><span data-lang="zh">{z("TrendFlow 综合评分", mk)}</span></b></td>'
            f'<td class="num"><b>{fmt_score(s["score"])} / 100</b></td></tr>')
        return ('<div class="table-wrap"><table><thead><tr>'
                '<th><span data-lang="ko">TrendFlow 6대 피처</span><span data-lang="en">6 TrendFlow features</span>'
                '<span data-lang="ja">TrendFlow 6ファクター</span><span data-lang="zh">' + z("TrendFlow 6大因子", mk) + '</span></th>'
                '<th class="num"><span data-lang="ko">기여 점수 / 100</span><span data-lang="en">Feature score / 100</span>'
                '<span data-lang="ja">スコア / 100</span><span data-lang="zh">' + z("得分 / 100", mk) + '</span></th>'
                '</tr></thead><tbody>' + "".join(rows) + '</tbody></table></div>')
    etf = s.get("model") == "etf4"
    keys = ["trend", "rs", "flow", "momentum"] if etf else ["trend", "rs", "flow", "momentum", "value"]
    labels_ko = AXIS_KO_US if (mk == "US" and not etf) else AXIS_KO
    labels_en = AXIS_EN_US if (mk == "US" and not etf) else AXIS_EN
    labels_ja = AXIS_JA_US if (mk == "US" and not etf) else AXIS_JA
    labels_zh = AXIS_ZH_US if (mk == "US" and not etf) else AXIS_ZH
    rows = []
    for k in keys:
        b = s["breakdown"].get(k, 0)
        mx = s["breakdown_max"].get(k, 0)
        rows.append(
            f'<tr><td><span data-lang="ko">{e(labels_ko[k])}</span><span data-lang="en">{e(labels_en[k])}</span>'
            f'<span data-lang="ja">{e(labels_ja[k])}</span><span data-lang="zh">{e(z(labels_zh[k], mk))}</span></td>'
            f'<td class="num">{fmt_score(b)} / {fmt_score(mx)}</td></tr>')
    rows.append(
        f'<tr><td><b><span data-lang="ko">총점</span><span data-lang="en">Total</span>'
        f'<span data-lang="ja">合計</span><span data-lang="zh">{z("总分", mk)}</span></b></td>'
        f'<td class="num"><b>{fmt_score(s["score"])} / {fmt_score(sum(s["breakdown_max"].values()))}</b></td></tr>')
    return ('<div class="table-wrap"><table><thead><tr>'
            '<th><span data-lang="ko">평가 축</span><span data-lang="en">Axis</span>'
            '<span data-lang="ja">評価軸</span><span data-lang="zh">' + z("评估轴", mk) + '</span></th>'
            '<th class="num"><span data-lang="ko">점수 / 배점</span><span data-lang="en">Score / Max</span>'
            '<span data-lang="ja">スコア / 配点</span><span data-lang="zh">' + z("得分 / 满分", mk) + '</span></th>'
            '</tr></thead><tbody>' + "".join(rows) + '</tbody></table></div>')


def _soft_text(txt):
    """데이터 문구(phrases)에 남은 투자 신호 톤('종가 +10% 목표' 등)을 표시 단계에서 정량 연구 톤으로 바꾼다."""
    if not txt:
        return txt
    return (str(txt).replace("종가 +10% 목표", "종가 +10% 기준 상단")
                  .replace("+10% target from close", "+10% upper reference from close")
                  .replace("終値比 +10% 目標", "終値比 +10% 上値参考")
                  .replace("较收盘价 +10% 目标", "较收盘价 +10% 上方参考")
                  .replace("Target +10% dari harga penutupan", "Batas atas referensi +10% dari penutupan")
                  .replace("종가 +10% 연구 기준 상단", "종가 +10% 기준 상단")
                  .replace("study upper bound +10% from close", "+10% upper reference from close")
                  .replace("終値比 +10% 研究基準上限", "終値比 +10% 上値参考")
                  .replace("较收盘价 +10% 研究基准上限", "较收盘价 +10% 上方参考")
                  .replace("Batas atas studi +10% dari penutupan", "Batas atas referensi +10% dari penutupan")
                  # 고정 ±10% 브래킷을 '손익비 1.00'으로 소개하던 옛 문구 → 기준가 대비 ±10% 참조 구간으로 정직 표기
                  .replace("(손익비 1.00)", "(기준가 대비 ±10% 참조 구간)")
                  .replace(" (R/R 1.00)", " (±10% reference band from close)")
                  .replace("（リスクリワード 1.00）", "（終値比 ±10% 参考レンジ）")
                  .replace("（盈亏比 1.00）", "（较收盘价 ±10% 参考区间）"))


def points_html(s, mk):
    out = []
    for key in ("trend", "flow", "value", "indicators"):
        ko = s["phrases"]["ko"].get(key, {})
        en = s["phrases"]["en"].get(key, {})
        ja = s["phrases"]["ja"].get(key, {})
        zh = s["phrases"]["zh"].get(key, {})
        out.append(
            '<div class="point">'
            f'<span class="pt-tag" data-lang="ko">{e(ko.get("tag", ""))}</span><span class="pt-tag" data-lang="en">{e(en.get("tag", ""))}</span>'
            f'<span class="pt-tag" data-lang="ja">{e(ja.get("tag", ""))}</span><span class="pt-tag" data-lang="zh">{e(z(zh.get("tag", ""), mk))}</span>'
            f'<span class="pt-text" data-lang="ko">{e(_soft_text(ko.get("text", "")))}</span><span class="pt-text" data-lang="en">{e(_soft_text(en.get("text", "")))}</span>'
            f'<span class="pt-text" data-lang="ja">{e(_soft_text(ja.get("text", "")))}</span><span class="pt-text" data-lang="zh">{e(z(_soft_text(zh.get("text", "")), mk))}</span>'
            '</div>')
    return '<div class="points">' + "".join(out) + '</div>'


def notices_html(s, mk):
    parts = []
    uz = ui(mk, "zh")
    def lst(key):
        return {"ko": s.get(key) or [], "en": s.get(key + "_en") or [], "ja": s.get(key + "_ja") or [],
                "zh": [z(x, mk) for x in (s.get(key + "_zh") or [])]}
    notices, notes = lst("notices"), lst("notes")
    if any(notices.values()):
        for lg, label in (("ko", "투자 유의 안내"), ("en", "Notices"), ("ja", "投資上の注意"), ("zh", uz["notices_b"])):
            li = "".join(f"<li>{e(x)}</li>" for x in notices[lg]) or "".join(f"<li>{e(x)}</li>" for x in notices["en"])
            parts.append(f'<div class="callout warn" data-lang="{lg}"><b>{label}</b><ul>{li}</ul></div>')
    if any(notes.values()):
        for lg, label in (("ko", "적용된 게이트·보정"), ("en", "Gates &amp; adjustments applied"), ("ja", "適用されたゲート・補正"), ("zh", uz["gates_b"])):
            li = "".join(f"<li>{e(x)}</li>" for x in notes[lg]) or "".join(f"<li>{e(x)}</li>" for x in notes["en"])
            parts.append(f'<div class="callout info" data-lang="{lg}"><b>{label}</b><ul>{li}</ul></div>')
    return "".join(parts)


def gate_badges(s):
    """방어 게이트 강등·상한 배지 목록 (key, ko, en, ja, zh) — notes/notes_en/flags 에서 파생."""
    out, seen = [], set()
    notes_ko = s.get("notes") or []
    notes_en = s.get("notes_en") or []

    def add(key, ko, en, ja, zh):
        if key not in seen:
            seen.add(key)
            out.append((key, ko, en, ja, zh))

    def cap(key, ko_name, en_name, ja_name, zh_name, grade):
        add(key, f"⚠ {ko_name} (최대 {grade})", f"⚠ {en_name} (max {grade})", f"⚠ {ja_name} (最大 {grade})", f"⚠ {zh_name} (最高 {grade})")

    for i in range(max(len(notes_ko), len(notes_en))):
        ko = str(notes_ko[i]) if i < len(notes_ko) else ""
        en = str(notes_en[i]) if i < len(notes_en) else ""
        m = (re.search(r"손익비.+?강등\s*\(\s*([SABC])\s*→\s*([SABC])\s*\)", ko)
             or re.search(r"risk/reward.+?downgraded.+?\(\s*([SABC])\s*(?:→|->)\s*([SABC])\s*\)", en, re.I))
        if m:
            a, b = m.group(1), m.group(2)
            add("rr", f"⚠ 손익비 강등 ({a}→{b})", f"⚠ R/R Gate ({a}→{b})", f"⚠ リスクリワード格下げ ({a}→{b})", f"⚠ 盈亏比降档 ({a}→{b})")
            continue
        if re.match(r"^S\s*게이트 미충족", ko) or re.match(r"^S gate not met", en, re.I):
            cap("s", "S게이트 상한", "S Gate Cap", "Sゲート上限", "S级门槛上限", "A")
            continue
        m = re.search(r"^상대강도.+?최대\s*([SABC])", ko) or re.search(r"^Relative strength.+?capped at\s*([SABC])", en, re.I)
        if m:
            cap("rs", "상대강도 상한", "RS Cap", "相対強度上限", "相对强度上限", m.group(1))
            continue
        m = re.search(r"역배열.*최대\s*([SABC])", ko) or re.search(r"Bearish alignment.*capped at\s*([SABC])", en, re.I)
        if m:
            cap("bear", "역배열 상한", "Bear Align Cap", "逆配列上限", "空头排列上限", m.group(1))
            continue
        m = re.search(r"볼린저 하단 터치.*최대\s*([SABC])", ko) or re.search(r"lower Bollinger band.*capped at\s*([SABC])", en, re.I)
        if m:
            cap("bb", "볼린저 하한 상한", "Lower Band Cap", "下バンド上限", "布林下轨上限", m.group(1))
            continue
        m = re.search(r"레버리지·인버스.*최대\s*([SABC])", ko) or re.search(r"Leveraged/inverse.*capped at grade\s*([SABC])", en, re.I)
        if m:
            cap("lev", "레버리지 상한", "Leverage Cap", "レバレッジ上限", "杠杆上限", m.group(1))
            continue
        if re.search(r"급등|과열", ko) or re.search(r"surge|overheat", en, re.I):
            add("surge", "⚠ 당일 급등", "⚠ Daily surge", "⚠ 当日急騰", "⚠ 当日大涨")
            continue
    if (s.get("flags") or {}).get("surge"):
        add("surge", "⚠ 당일 급등", "⚠ Daily surge", "⚠ 当日急騰", "⚠ 当日大涨")
    return out


def related_html(s, mk, stocks):
    others = [x for x in stocks if x["ticker"] != s["ticker"]]
    others.sort(key=lambda x: x.get("rank") or 9999)
    picks = others[:12]
    out = []
    for x in picks:
        nm = names_of(x, mk)
        ko, en, ja, zh = nm["ko"], nm["en"], nm["ja"], z(nm["zh"], mk)
        spans = [f'<span data-lang="ko">{e(ko)}</span>', f'<span data-lang="en">{e(en)}</span>']
        if ja and ja != en:
            spans.append(f'<span data-lang="ja">{e(ja)}</span>')
        else:
            spans.append(f'<span data-lang="ja">{e(en)}</span>')
        if zh and zh != en:
            spans.append(f'<span data-lang="zh">{e(zh)}</span>')
        else:
            spans.append(f'<span data-lang="zh">{e(en)}</span>')
        name_html = "".join(spans)
        out.append(
            f'<a href="../{e(x["ticker"])}/"><span class="g {e(x["grade"])}">{e(x["grade"])}</span>'
            f'{name_html}<span class="quiet">{e(x["ticker"])} · {fmt_score(x["score"])}</span></a>')
    return "".join(out)



# ---------------------------------------------------------------------------
# 외부 차트 링크 (TradingView · Yahoo Finance) — 종목 티커로 바로 이동
# ---------------------------------------------------------------------------
TV_EXCHANGE = {
    "NASDAQ": "NASDAQ", "NYSE": "NYSE", "NYSE Arca": "AMEX", "NYSE American": "AMEX", "Cboe": "CBOE",
    "KOSPI": "KRX", "KOSDAQ": "KRX", "TSE": "TSE", "HKEX": "HKEX", "TWSE": "TWSE", "NSE": "NSE",
    "TSX": "TSX", "ASX": "ASX", "Euronext Paris": "EURONEXT", "Euronext Amsterdam": "EURONEXT",
    "XETRA": "XETR", "SIX Swiss": "SIX", "LSE": "LSE", "Borsa Italiana": "MIL", "BME Madrid": "BME",
    "Nasdaq Copenhagen": "OMXCOP", "IDX": "IDX",
}


def tv_symbol(s, mk):
    """TradingView 교환 코드:TICKER — 모든 종목 페이지에 외부 차트 버튼을 달기 위한 매핑."""
    tk = (s.get("ticker") or "").strip()
    mkt = (s.get("market") or "").strip()
    ex = TV_EXCHANGE.get(mkt) or (mk if mk in ("US",) else mkt.upper())
    if mk in ("KR", "US"):
        sym = tk
    else:
        base = tk.split(".")[0] if "." in tk else tk
        if mk == "HK":
            sym = base.lstrip("0") or "0"
        elif mkt == "Nasdaq Copenhagen":
            sym = base.replace("-", "_")
        elif mkt == "LSE" and base == "RR":
            sym = "RR."
        else:
            sym = base
    return f"{ex}:{sym}"


def tv_symbol_url(s, mk):
    from urllib.parse import quote
    return "https://www.tradingview.com/symbols/" + quote(tv_symbol(s, mk).replace(":", "-", 1), safe="")


def yahoo_symbol(s, mk):
    tk = (s.get("ticker") or "").strip()
    if mk == "KR":
        return tk + (".KQ" if (s.get("market") or "") == "KOSDAQ" else ".KS")
    return tk


def yahoo_symbol_url(s, mk):
    from urllib.parse import quote
    return "https://finance.yahoo.com/quote/" + quote(yahoo_symbol(s, mk), safe="") + "/"


# ---------------------------------------------------------------------------
# 정량 분석 요약 문단 — company_profiles.json 이 없는 627종목도 실제 데이터를 조합해 종목마다 고유하게 생성
# ---------------------------------------------------------------------------
LANGS5 = ("ko", "en", "ja", "zh", "id")
QUANT_TITLE = {"ko": "{ticker}, 오늘의 정량 등급은? ({date})", "en": "What is {ticker}'s quant rating today ({date})?",
               "ja": "{ticker} の本日の定量評価は？（{date}）", "zh": "{ticker} 今日量化评级如何？（{date}）",
               "id": "Bagaimana rating kuantitatif {ticker} hari ini ({date})?"}
QUANT_NOTE = {
    "ko": "이 요약은 위 기준일 종가와 공개 시세·거래량·밸류에이션 지표를 계산식으로 조합한 정량 분석이며, 투자 자문이 아닙니다.",
    "en": "This summary is a quantitative analysis generated from the close and public market data above; it is not investment advice.",
    "ja": "この要約は上記基準日の終値と公開相場指標を計算式で組み合わせた定量分析であり、投資助言ではありません。",
    "zh": "本摘要由上述基准日收盘价与公开行情指标按公式组合而成，为定量分析，不构成投资建议。",
    "id": "Ringkasan ini adalah analisis kuantitatif yang disusun dari harga penutupan dan data pasar publik di atas; bukan nasihat investasi.",
}
CLOSE_NOTE = {
    "ko": "장 마감 종가 기준 · Updated at market close",
    "en": "Updated at market close",
    "ja": "大引け終値基準 · Updated at market close",
    "zh": "收盘价基准 · Updated at market close",
    "id": "Berdasarkan harga penutupan · Updated at market close",
}
# 한국어 페이지에 남았던 'Updated at market close' 영문 잔존 제거 (ja/zh/id 는 원문 유지)
CLOSE_NOTE["ko"] = "장 마감 종가 기준"
TV_BTN = {"ko": "TradingView 차트", "en": "TradingView chart", "ja": "TradingView チャート",
          "zh": "TradingView 图表", "id": "Grafik TradingView"}
YH_BTN = {"ko": "Yahoo Finance 시세", "en": "Yahoo Finance quote", "ja": "Yahoo Finance 相場",
          "zh": "Yahoo Finance 行情", "id": "Kutipan Yahoo Finance"}
TV_DESC = {"ko": "실시간 호가·차트", "en": "live quote & chart", "ja": "リアルタイム株価・チャート",
           "zh": "实时行情与图表", "id": "kuotasi & grafik langsung"}
YH_DESC = {"ko": "실시간 호가·차트", "en": "live quote & chart", "ja": "リアルタイム株価・チャート",
           "zh": "实时行情与图表", "id": "kuotasi & grafik langsung"}
EXT_NOTE = {
    "ko": "외부 TradingView·Yahoo Finance 페이지에서 실시간 호가와 차트를 바로 확인할 수 있습니다.",
    "en": "Open the live quote and chart directly on TradingView or Yahoo Finance (external sites).",
    "ja": "外部の TradingView・Yahoo Finance ページでリアルタイム株価とチャートをすぐに確認できます。",
    "zh": "可在 TradingView·Yahoo Finance 外部页面直接查看实时行情与图表。",
    "id": "Buka kuotasi dan grafik langsung di TradingView atau Yahoo Finance (situs eksternal).",
}
KIND_WORD = {
    "ko": {"stock": "보통주", "etf": "ETF", "lev": "레버리지·인버스 ETF", "inv": "레버리지·인버스 ETF"},
    "en": {"stock": "common stock", "etf": "ETF", "lev": "leveraged/inverse ETF", "inv": "leveraged/inverse ETF"},
    "ja": {"stock": "普通株", "etf": "ETF", "lev": "レバレッジ・インバースETF", "inv": "レバレッジ・インバースETF"},
    "zh": {"stock": "普通股", "etf": "ETF", "lev": "杠杆/反向 ETF", "inv": "杠杆/反向 ETF"},
    "id": {"stock": "saham biasa", "etf": "ETF", "lev": "ETF leverage/inverse", "inv": "ETF leverage/inverse"},
}


def _num(v):
    try:
        if v is None:
            return None
        f = float(v)
        if f != f:
            return None
        return f
    except (TypeError, ValueError):
        return None


def _sgn(v, dec=1, unit="%"):
    if v is None:
        return "-"
    sign = "+" if v > 0 else ("−" if v < 0 else "")
    return f"{sign}{abs(v):.{dec}f}{unit}"


def _ratio(v, lang):
    if v is None:
        return "-"
    suf = {"ko": "배", "en": "x", "ja": "倍", "zh": "倍", "id": "x"}[lang]
    return f"{v:.1f}{suf}"


def _ratio2(v, lang):
    if v is None:
        return "-"
    suf = {"ko": "배", "en": "x", "ja": "倍", "zh": "倍", "id": "x"}[lang]
    return f"{v:.2f}{suf}"


def _pp(v, lang):
    unit = {"ko": "%p", "en": "pp", "ja": "%p", "zh": " 个百分点", "id": " poin"}[lang]
    return _sgn(v, 1, unit)


def _stock_price(v, cur, lang):
    if v is None:
        return "-"
    return price_l(v, cur, lang) if lang != "id" else fmt_price_en(v, cur)


def _loc(d, key, lang):
    """언어별 상태 문구 — 한국어는 원문 필드(key), 그 외 언어는 key_<lang> → key_en 순으로 찾는다."""
    if not d:
        return ""
    if lang == "ko":
        return d.get(key) or d.get(key + "_en") or ""
    v = d.get(f"{key}_{lang}")
    if v:
        return v
    return d.get(f"{key}_en") or d.get(key) or ""


def quant_summary(s, mk, nm, industry_l, market_l, cur, base_date, count):
    """종목 데이터(시세·추세·거래량·수급·밸류에이션·지지 참고대)를 조합한 5개국어 정량 분석 요약 문단."""
    close = _num(s.get("close"))
    chg = _num(s.get("change_pct"))
    ind = s.get("indicators") or {}
    ma200, ma50 = _num(ind.get("ma200")), _num(ind.get("ma50"))
    hi250, lo250 = _num(ind.get("high250")), _num(ind.get("low250"))
    rsi, atr_pct = _num(ind.get("rsi")), _num(ind.get("atr_pct"))
    uni = {u.get("key"): _num(u.get("score")) for u in (s.get("unified") or [])}
    trend, flow_s, mom_s, rs_s = uni.get("trend"), uni.get("flow"), uni.get("mom"), uni.get("rs")
    val = s.get("valuation") or {}
    per, pbr, iper, ipbr, rel = (_num(val.get("per")), _num(val.get("pbr")), _num(val.get("industry_per")),
                                 _num(val.get("industry_pbr")), _num(val.get("rel")))
    rs = s.get("rs") or {}
    ret20, ex20 = _num(rs.get("ret20_pct")), _num(rs.get("excess20_pp"))
    fl = s.get("flow") or {}
    dayvol, tvr = _num(fl.get("volume_ratio_pct")), _num(fl.get("tv_trend_ratio_pct"))
    lv = s.get("levels") or {}
    sup_min, sup_max, sup_avg = _num(lv.get("support_min")), _num(lv.get("support_max")), _num(lv.get("support_avg"))
    up, dn = _num(lv.get("pct_to_resistance_from_close")), _num(lv.get("pct_to_exit_from_close"))
    score, grade, rank = fmt_score(s.get("score")), s.get("grade") or "", s.get("rank")
    kind = s.get("kind") or "stock"
    d200 = ((close / ma200 - 1.0) * 100.0) if (close is not None and ma200) else None
    pos250 = ((close - lo250) / (hi250 - lo250) * 100.0) if (close is not None and hi250 is not None and lo250 is not None and hi250 > lo250) else None
    a50_up = (ma50 is not None and ma200 is not None and ma50 > ma200) if (ma50 is not None and ma200 is not None) else None
    d_sup = ((close / sup_avg - 1.0) * 100.0) if (close is not None and sup_avg) else None
    is_kr_flow = (mk == "KR")
    out = {}
    for lg in LANGS5:
        parts = []
        nm_l = nm.get(lg) or nm.get("en") or s.get("ticker")
        mk_l = market_l.get(lg) or market_l.get("en")
        ind_l = industry_l.get(lg) or industry_l.get("en") or ""
        kw = KIND_WORD[lg].get(kind, KIND_WORD[lg]["stock"])
        is_etf_kind = kind in ("etf", "lev", "inv")
        if is_etf_kind:
            ind_l = ""
        tk_ = s.get("ticker") or ""
        nt = nm_l if tk_ and tk_ in nm_l else ({"ko": f"{nm_l}({tk_})", "en": f"{nm_l} ({tk_})", "ja": f"{nm_l}（{tk_}）", "zh": f"{nm_l}（{tk_}）", "id": f"{nm_l} ({tk_})"}[lg])
        # 1) 종목 · 시장 · 업종
        if lg == "ko":
            parts.append(f"{nt} 종목은 {mk_l} 시장" + (f" {ind_l} 업종의 {kw}입니다." if ind_l else f"의 {kw}입니다."))
        elif lg == "en":
            parts.append(f"{nt} is a {kw} in the {mk_l} market" + (f", in the {ind_l} industry." if ind_l else "."))
        elif lg == "ja":
            parts.append(f"{nt} は{mk_l}市場" + (f"の{ind_l}業種の{kw}です。" if ind_l else f"の{kw}です。"))
        elif lg == "zh":
            parts.append(f"{nt} 是{mk_l}市场" + (f"{ind_l}行业的{kw}。" if ind_l else f"的{kw}。"))
        else:
            parts.append(f"{nt} adalah {kw} di pasar {mk_l}" + (f", sektor {ind_l}." if ind_l else "."))
        # 2) 종가 · 추세 위치
        if close is not None:
            cpx = _stock_price(close, cur, lg)
            if lg == "ko":
                seg = f"{base_date} 정규장 종가는 {cpx}이며" + (f", 전일 대비 {_sgn(chg, 2, '%')} 변동했습니다." if chg is not None else ".")
                if d200 is not None and pos250 is not None:
                    seg += f" 200일선({_stock_price(ma200, cur, lg)}) 대비 {_sgn(d200, 1, '%')}, 250일 고저 범위의 {pos250:.1f}% 지점에 있고 50일선은 200일선 " + ("위" if a50_up else "아래") + "에 있습니다."
                elif a50_up is False or a50_up is None:
                    seg += " 상장 초기로 200일선 등 일부 장기 지표는 아직 산출되지 않아 중립 처리됩니다."
                parts.append(seg)
            elif lg == "en":
                seg = f"On {us_date(base_date)} its regular-session close was {cpx}" + (f", {_sgn(chg, 2, '%')} versus the previous session." if chg is not None else ".")
                if d200 is not None and pos250 is not None:
                    seg += f" It stands {_sgn(d200, 1, '%')} from its 200-day moving average ({_stock_price(ma200, cur, lg)}) and at the {pos250:.1f}% point of its 250-day high–low range, with the 50-day MA " + ("above" if a50_up else "below") + " the 200-day MA."
                else:
                    seg += " As a new listing, some long-term indicators such as the 200-day MA are not yet available and are treated as neutral."
                parts.append(seg)
            elif lg == "ja":
                seg = f"{base_date} 通常取引の終値は {cpx}" + (f"（前日比 {_sgn(chg, 2, '%')}）。" if chg is not None else "。")
                if d200 is not None and pos250 is not None:
                    seg += f"200日線（{_stock_price(ma200, cur, lg)}）比 {_sgn(d200, 1, '%')}、250日高安レンジ内の {pos250:.1f}% 位置にあり、50日線は200日線の" + ("上" if a50_up else "下") + "にあります。"
                else:
                    seg += "上場初期のため200日線などの長期指標は未算出で、中立として扱っています。"
                parts.append(seg)
            elif lg == "zh":
                seg = f"{base_date} 常规交易收盘价为 {cpx}" + (f"（较前日 {_sgn(chg, 2, '%')}）。" if chg is not None else "。")
                if d200 is not None and pos250 is not None:
                    seg += f"较 200 日均线（{_stock_price(ma200, cur, lg)}）{_sgn(d200, 1, '%')}，位于 250 日高低区间的 {pos250:.1f}% 位置，50 日均线位于 200 日均线" + ("上方" if a50_up else "下方") + "。"
                else:
                    seg += "因上市初期，200 日均线等长期指标尚未计算，按中性处理。"
                parts.append(seg)
            else:
                seg = f"Pada {base_date} harga penutupan sesi reguler {cpx}" + (f" ({_sgn(chg, 2, '%')} dari sesi sebelumnya)." if chg is not None else ".")
                if d200 is not None and pos250 is not None:
                    seg += f" Posisi {_sgn(d200, 1, '%')} terhadap MA 200 hari ({_stock_price(ma200, cur, lg)}) dan di {pos250:.1f}% rentang 250 hari; MA 50 hari berada " + ("di atas" if a50_up else "di bawah") + " MA 200 hari."
                else:
                    seg += " Karena baru tercatat, indikator jangka panjang seperti MA 200 hari belum tersedia dan dianggap netral."
                parts.append(seg)
        # 3) 점수 · 등급
        rank_txt = ""
        if rank:
            rank_txt = {"ko": f"시장 내 {rank}/{count}위", "en": f"rank {rank} of {count} in the market",
                        "ja": f"市場内 {rank}/{count}位", "zh": f"市场内 {rank}/{count} 位",
                        "id": f"peringkat {rank} dari {count} di pasar"}[lg]
        if lg == "ko":
            parts.append(f"v8 TrendFlow 통합 점수는 {score}점({grade}등급" + (f", {rank_txt}" if rank_txt else "") + ")" + (f"이며 장기 추세 위치 {fmt_score(trend)}점 · 거래량·대금 흐름 {fmt_score(flow_s)}점입니다." if trend is not None and flow_s is not None else "입니다."))
        elif lg == "en":
            parts.append(f"The v8 TrendFlow unified score is {score} ({grade} tier" + (f", {rank_txt}" if rank_txt else "") + ")" + (f", built from a long-term trend position of {fmt_score(trend)} and a volume & value flow score of {fmt_score(flow_s)}." if trend is not None and flow_s is not None else "."))
        elif lg == "ja":
            parts.append(f"v8 TrendFlow 統合スコアは {score}点（{grade}評価" + (f"・{rank_txt}" if rank_txt else "") + "）" + (f"で、長期トレンド位置 {fmt_score(trend)}点・出来高・売買代金の流れ {fmt_score(flow_s)}点です。" if trend is not None and flow_s is not None else "です。"))
        elif lg == "zh":
            parts.append(f"v8 TrendFlow 综合评分为 {score} 分（{grade} 级" + (f"，{rank_txt}" if rank_txt else "") + "）" + (f"，其中长期趋势位置 {fmt_score(trend)} 分、成交量·成交额流向 {fmt_score(flow_s)} 分。" if trend is not None and flow_s is not None else "。"))
        else:
            parts.append(f"Skor terpadu v8 TrendFlow {score} (tier {grade}" + (f", {rank_txt}" if rank_txt else "") + ")" + (f", dengan posisi tren jangka panjang {fmt_score(trend)} dan arus volume/nilai transaksi {fmt_score(flow_s)}." if trend is not None and flow_s is not None else "."))
        # 4) 거래량 · 거래대금 · (KR) 수급 보조
        vs = _loc(fl, "volume_state", lg)
        ss = _loc(fl, "supply_state", lg)
        if dayvol is not None or tvr is not None or (is_kr_flow and ss):
            if lg == "ko":
                seg = ""
                if dayvol is not None:
                    seg += f"당일 거래량은 20일 평균의 {dayvol:.1f}%" + (f"로 ‘{vs}’ 상태입니다." if vs else "입니다.")
                if tvr is not None:
                    seg += f" 5일 거래대금은 20일 평균의 {tvr:.1f}%입니다."
                if is_kr_flow and ss:
                    seg += f" 최근 5거래일 외국인·기관 수급은 ‘{ss}’로 표시되는 보조 데이터이며 점수에는 반영되지 않습니다."
                parts.append(seg.strip())
            elif lg == "en":
                seg = ""
                if dayvol is not None:
                    seg += f"Today's volume is {dayvol:.1f}% of the 20-day average" + (f" — {vs}." if vs else ".")
                if tvr is not None:
                    seg += f" Five-day turnover is {tvr:.1f}% of the 20-day average."
                if is_kr_flow and ss:
                    seg += f" Korea's supplementary 5-session foreign/institutional flow readout — {ss} — is shown for reference only and is not used in the score."
                parts.append(seg.strip())
            elif lg == "ja":
                seg = ""
                if dayvol is not None:
                    seg += f"当日出来高は20日平均の {dayvol:.1f}%" + (f"で、状態は「{vs}」です。" if vs else "です。")
                if tvr is not None:
                    seg += f"5日売買代金は20日平均の {tvr:.1f}% です。"
                if is_kr_flow and ss:
                    seg += f" 韓国は直近5営業日の外国人・機関需給（{ss}）が参考表示され、スコアには含まれません。"
                parts.append(seg.strip())
            elif lg == "zh":
                seg = ""
                if dayvol is not None:
                    seg += f"当日成交量为 20 日均量的 {dayvol:.1f}%" + (f"，状态为“{vs}”。" if vs else "。")
                if tvr is not None:
                    seg += f"5 日成交额为 20 日均量的 {tvr:.1f}%。"
                if is_kr_flow and ss:
                    seg += f" 韩国最近 5 个交易日外资·机构资金供需（{ss}）作为参考显示，不计入评分。"
                parts.append(seg.strip())
            else:
                seg = ""
                if dayvol is not None:
                    seg += f"Volume hari ini {dayvol:.1f}% dari rata-rata 20 hari" + (f" — {vs}." if vs else ".")
                if tvr is not None:
                    seg += f" Nilai transaksi 5 hari {tvr:.1f}% dari rata-rata 20 hari."
                if is_kr_flow and ss:
                    seg += f" Arus asing/institusi 5 sesi terakhir Korea ({ss}) hanya tampilan referensi dan tidak dipakai dalam skor."
                parts.append(seg.strip())
        # 5) 밸류에이션
        vstate = _loc(val, "value_state", lg)
        if per is not None and pbr is not None and rel is not None:
            if lg == "ko":
                parts.append(f"P/E {_ratio(per, lg)} · P/B {_ratio(pbr, lg)}는 비교 평균({_ratio(iper, lg)} · {_ratio(ipbr, lg)}) 대비 {_ratio2(rel, lg)}로 {vstate} 구간입니다.")
            elif lg == "en":
                parts.append(f"P/E {_ratio(per, lg)} and P/B {_ratio(pbr, lg)} are {_ratio2(rel, lg)} the peer average ({_ratio(iper, lg)} · {_ratio(ipbr, lg)}), placing the valuation in the {vstate} zone.")
            elif lg == "ja":
                parts.append(f"PER {_ratio(per, lg)}・PBR {_ratio(pbr, lg)}は比較平均（{_ratio(iper, lg)}・{_ratio(ipbr, lg)}）の {_ratio2(rel, lg)} で、{vstate}ゾーンです。")
            elif lg == "zh":
                parts.append(f"市盈率 {_ratio(per, lg)}、市净率 {_ratio(pbr, lg)}，为比较平均（{_ratio(iper, lg)} · {_ratio(ipbr, lg)}）的 {_ratio2(rel, lg)}，处于{vstate}区间。")
            else:
                parts.append(f"PER {_ratio(per, lg)} dan PBR {_ratio(pbr, lg)} setara {_ratio2(rel, lg)} rata-rata pembanding ({_ratio(iper, lg)} · {_ratio(ipbr, lg)}), menempatkan valuasi di zona {vstate}.")
        elif is_etf_kind:
            parts.append({"ko": "ETF는 P/E·P/B 밸류에이션 대신 배당수익률·보수율을 쓰므로, 밸류에이션 축은 중립(50)으로 처리됩니다.",
                          "en": "As an ETF, valuation is read from dividend yield and expense ratio rather than P/E and P/B, so the valuation axis is treated as neutral (50).",
                          "ja": "ETF は P/E・P/B の代わりに配当利回り・信託報酬率を用いるため、バリュエーション軸は中立（50）として扱います。",
                          "zh": "ETF 采用股息率与费率而非市盈率、市净率，因此估值轴按中性（50）处理。",
                          "id": "Sebagai ETF, valuasi dibaca dari imbal hasil dividen dan rasio biaya alih-alih P/E dan P/B, sehingga sumbu valuasi dianggap netral (50)."}[lg])
        else:
            parts.append({"ko": "적자(순이익 마이너스)로 P/E가 산출되지 않거나 일부 지표가 비어 있어 밸류에이션 비교가 제한되며, 이 축은 중립(50)으로 처리됩니다.",
                          "en": "Because earnings are negative (P/E n/a) or some inputs are unavailable, the P/E and P/B comparison is limited and the valuation axis is treated as neutral (50).",
                          "ja": "赤字で PER が算出されない、または一部指標が欠損しているため P/E・P/B 比較が限定的となり、バリュエーション軸は中立（50）として扱います。",
                          "zh": "因亏损（市盈率不适用）或部分指标缺失，市盈率、市净率对比受限，估值轴按中性（50）处理。",
                          "id": "Karena merugi (P/E tidak berlaku) atau sebagian input tidak tersedia, perbandingan P/E dan P/B terbatas dan sumbu valuasi dianggap netral (50)."}[lg])
        # 6) 모멘텀 · 상대강도
        if rsi is not None and ret20 is not None and ex20 is not None:
            if lg == "ko":
                parts.append(f"RSI(14)는 {rsi:.1f}, 20일 수익률은 {_sgn(ret20, 1, '%')}로 지수 대비 {_pp(ex20, lg)} 차이이며 모멘텀 {fmt_score(mom_s)}점 · 상대강도 {fmt_score(rs_s)}점입니다.")
            elif lg == "en":
                parts.append(f"RSI(14) is {rsi:.1f} and the 20-day return of {_sgn(ret20, 1, '%')} compares with the index at {_pp(ex20, lg)} (momentum {fmt_score(mom_s)}, relative strength {fmt_score(rs_s)}).")
            elif lg == "ja":
                parts.append(f"RSI(14) は {rsi:.1f}、20日リターンは {_sgn(ret20, 1, '%')} で指数比 {_pp(ex20, lg)}、モメンタム {fmt_score(mom_s)}点・相対強度 {fmt_score(rs_s)}点です。")
            elif lg == "zh":
                parts.append(f"RSI(14) 为 {rsi:.1f}，20 日收益率为 {_sgn(ret20, 1, '%')}，较指数 {_pp(ex20, lg)}；动量 {fmt_score(mom_s)} 分、相对强度 {fmt_score(rs_s)} 分。")
            else:
                parts.append(f"RSI(14) {rsi:.1f} dan return 20 hari {_sgn(ret20, 1, '%')} ({_pp(ex20, lg)} terhadap indeks); momentum {fmt_score(mom_s)}, kekuatan relatif {fmt_score(rs_s)}.")
        elif rsi is not None:
            parts.append({"ko": f"RSI(14)는 {rsi:.1f}입니다.", "en": f"RSI(14) is {rsi:.1f}.",
                          "ja": f"RSI(14) は {rsi:.1f} です。", "zh": f"RSI(14) 为 {rsi:.1f}。",
                          "id": f"RSI(14) {rsi:.1f}."}[lg])
        # 7) 지지 참고대 · 연구 기준 상단/하단 · ATR
        if d_sup is not None and sup_min is not None and sup_max is not None:
            rng = f"{_stock_price(sup_min, cur, lg)}~{_stock_price(sup_max, cur, lg)}"
            avgp = _stock_price(sup_avg, cur, lg)
            a = abs(d_sup)
            if lg == "ko":
                seg = f"현재가는 지지 참고대 {rng}(평균 {avgp})에서 {a:.1f}% " + ("위" if d_sup >= 0 else "아래") + "에 있고"
                if up is not None and dn is not None:
                    seg += f", 연구 기준 상단은 종가 +{up:.1f}%, 하단은 종가 −{abs(dn):.1f}% 지점입니다."
                else:
                    seg += "."
                if atr_pct is not None:
                    seg += f" ATR(14)은 {atr_pct:.2f}%입니다."
            elif lg == "en":
                seg = f"The close sits {a:.1f}% " + ("above" if d_sup >= 0 else "below") + f" the support-zone average ({rng}, avg {avgp})"
                if up is not None and dn is not None:
                    seg += f"; the study upper bound is {up:.1f}% above the close and the study lower bound {abs(dn):.1f}% below it."
                else:
                    seg += "."
                if atr_pct is not None:
                    seg += f" ATR(14) is {atr_pct:.2f}%."
            elif lg == "ja":
                seg = f"現在値はサポート参考帯 {rng}（平均 {avgp}）から {a:.1f}% " + ("上" if d_sup >= 0 else "下") + "にあり"
                if up is not None and dn is not None:
                    seg += f"、研究基準上限は終値 +{up:.1f}%、下限は終値 −{abs(dn):.1f}% の位置です。"
                else:
                    seg += "。"
                if atr_pct is not None:
                    seg += f" ATR(14) は {atr_pct:.2f}% です。"
            elif lg == "zh":
                seg = f"现价位于支撑参考区 {rng}（均值 {avgp}）的 {a:.1f}% " + ("上方" if d_sup >= 0 else "下方")
                if up is not None and dn is not None:
                    seg += f"；研究基准上限为收盘价 +{up:.1f}%，下限为收盘价 −{abs(dn):.1f}%。"
                else:
                    seg += "。"
                if atr_pct is not None:
                    seg += f" ATR(14) 为 {atr_pct:.2f}%。"
            else:
                seg = f"Harga berada {a:.1f}% " + ("di atas" if d_sup >= 0 else "di bawah") + f" rata-rata zona support ({rng}; rata-rata {avgp})"
                if up is not None and dn is not None:
                    seg += f"; batas atas studi {up:.1f}% di atas penutupan dan batas bawah {abs(dn):.1f}% di bawahnya."
                else:
                    seg += "."
                if atr_pct is not None:
                    seg += f" ATR(14) {atr_pct:.2f}%."
            parts.append(seg)
        out[lg] = " ".join(x for x in parts if x)
    return out


def quant_summary_html(s, mk, nm, industry_l, market_l, cur, base_date, count):
    nm5 = dict(nm)
    nm5.setdefault("id", nm.get("en") or s.get("ticker"))
    ind5 = dict(industry_l)
    ind5.setdefault("id", industry_l.get("en") or "")
    mk5 = dict(market_l)
    mk5.setdefault("id", market_l.get("en") or mk)
    q = quant_summary(s, mk, nm5, ind5, mk5, cur, base_date, count)
    q_tk = s.get("ticker") or ""
    q_dt = {"en": us_date(base_date), "ko": base_date, "ja": base_date, "zh": base_date, "id": base_date}
    title = "".join(f'<span data-lang="{lg}">{e(z(QUANT_TITLE[lg].format(ticker=q_tk, date=q_dt[lg]), mk) if lg == "zh" else QUANT_TITLE[lg].format(ticker=q_tk, date=q_dt[lg]))}</span>' for lg in LANGS5)
    paras = "".join(f'<p data-lang="{lg}">{e(z(q[lg], mk) if lg == "zh" else q[lg])}</p>' for lg in LANGS5)
    note = "".join(f'<span data-lang="{lg}">{e(z(QUANT_NOTE[lg], mk) if lg == "zh" else QUANT_NOTE[lg])}</span>' for lg in LANGS5)
    return (f'<details class="fold-sec" id="quant-summary"><summary>{title}</summary><div class="fold-body">\n'
            f'  <div class="quant-summary">{paras}</div>\n'
            f'  <p class="quant-note">{note}</p></div></details>\n')


def stock_page(s, mk, meta, stocks):
    cur = s["currency"]
    nm = names_of(s, mk)
    nm = {"ko": nm["ko"], "en": nm["en"], "ja": nm["ja"] or nm["en"], "zh": z(nm["zh"] or nm["en"], mk)}
    ticker = s["ticker"]
    dir_ = mk.lower()
    base_date = s.get("base_date") or meta.get("base_date") or ""
    base_label = {
        "ko": meta.get("base_label") or f"{base_date} 정규장 종가 기준",
        "en": meta.get("base_label_en") or f"As of {base_date} regular session close",
        "ja": meta.get("base_label_ja") or meta.get("base_label_en") or f"{base_date} 大引け基準",
        "zh": z(meta.get("base_label_zh") or meta.get("base_label_en") or f"{base_date} 常规交易收盘", mk),
    }
    count = meta.get("count") or len(stocks)
    rank = s.get("rank")
    score = fmt_score(s["score"])
    grade = s["grade"]
    theme = {"ko": s.get("theme") or "", "en": s.get("theme_en") or "", "ja": s.get("theme_ja") or s.get("theme_en") or "",
             "zh": z(s.get("theme_zh") or s.get("theme_en") or "", mk)}
    close_px = "".join(f'<span data-lang="{lg}">{e(price_l(s["close"], cur, lg))}</span>' if cur == "KRW" else "" for lg in LANGS4) or e(fmt_price(s["close"], cur))
    if cur != "KRW":
        close_px = e(fmt_price(s["close"], cur))
    chg_cls = cls_of(s.get("change_pct"))
    chg_l = {lg: f'{signed_money_l(s.get("change"), cur, lg)} ({fmt_pct(s.get("change_pct"))})' for lg in LANGS4}
    chg_txt = f'<span data-lang="ko">{e(chg_l["ko"])}</span><span data-lang="en">{e(chg_l["en"])}</span><span data-lang="ja">{e(chg_l["ja"])}</span><span data-lang="zh">{e(chg_l["zh"])}</span>'

    mlab = MARKET_LABEL.get(mk, MARKET_LABEL["US"])
    market_l = {"ko": mlab[0], "en": mlab[1], "ja": mlab[2], "zh": mlab[3]}
    if mk == "KR":
        group_l = {lg: (s.get("market") or "KR") for lg in LANGS4}
        board_url = "../../index.html?market=kr"
        detail_url = f"../../index.html?market=kr&amp;stock={e(ticker)}"
    else:
        gl = s.get("group_label") or [s.get("group") or mk, s.get("group") or mk]
        group_l = {
            "en": gl[0] if len(gl) > 0 else mk,
            "ko": gl[1] if len(gl) > 1 else (gl[0] if gl else mk),
            "ja": gl[2] if len(gl) > 2 else (gl[0] if gl else mk),
            "zh": z(gl[3] if len(gl) > 3 else (gl[0] if gl else mk), mk),
        }
        board_url = f"../../index.html?market={dir_}"
        detail_url = f"../../index.html?market={dir_}&amp;stock={e(ticker)}"
    bench_l = {
        "ko": s.get("benchmark_name") or "지수",
        "en": s.get("benchmark_name_en") or s.get("benchmark_name") or "index",
        "ja": s.get("benchmark_name_ja") or s.get("benchmark_name_en") or "指数",
        "zh": z(s.get("benchmark_name_zh") or s.get("benchmark_name_en") or "指数", mk),
    }
    industry_l = {
        "ko": ko_terms.ko_industry(s.get("industry") or s.get("industry_en") or s.get("sector_ko") or s.get("sector"), ""),
        "en": s.get("industry_en") or s.get("sector_en") or s.get("sector") or "",
        "ja": s.get("industry_ja") or s.get("industry_en") or "",
        "zh": z(s.get("industry_zh") or s.get("industry_en") or "", mk),
    }
    # 실제 섹터(GICS) 라벨 — US "Big Tech · Platforms · High-Vol Growth"(채점 그룹명)가 AMC(Communication Services)·
    # NIO(Auto Manufacturers) 같은 종목에까지 붙던 오분류를 막는다. 섹터가 없으면 채점 그룹 라벨로 폴백.
    sector_l = {
        "ko": ko_terms.ko_sector(s.get("sector") or s.get("sector_en") or s.get("industry"), group_l["ko"]),
        "en": s.get("sector_en") or s.get("sector") or group_l["en"],
        "ja": s.get("sector_ja") or s.get("sector_en") or group_l["ja"],
        "zh": z(s.get("sector_zh") or s.get("sector_en") or group_l["zh"], mk),
    }
    if mk != "KR" and s.get("sector_en"):
        group_l = sector_l
    uz = ui(mk, "zh")
    tv_url = tv_symbol_url(s, mk)
    yh_url = yahoo_symbol_url(s, mk)
    close_note = "".join(f'<span data-lang="{lg}">{e(z(CLOSE_NOTE[lg], mk) if lg == "zh" else CLOSE_NOTE[lg])}</span>' for lg in LANGS5)
    tv_btn = "".join(f'<span data-lang="{lg}">{e(z(TV_BTN[lg], mk) if lg == "zh" else TV_BTN[lg])}</span>' for lg in LANGS5)
    yh_btn = "".join(f'<span data-lang="{lg}">{e(z(YH_BTN[lg], mk) if lg == "zh" else YH_BTN[lg])}</span>' for lg in LANGS5)
    ext_note = "".join(f'<span data-lang="{lg}">{e(z(EXT_NOTE[lg], mk) if lg == "zh" else EXT_NOTE[lg])}</span>' for lg in LANGS5)
    badges = [f'<span class="badge"><span data-lang="ko">{e(market_l["ko"])} · {e(group_l["ko"])}</span><span data-lang="en">{e(market_l["en"])} · {e(group_l["en"])}</span><span data-lang="ja">{e(market_l["ja"])} · {e(group_l["ja"])}</span><span data-lang="zh">{e(market_l["zh"])} · {e(group_l["zh"])}</span></span>']
    exch = s.get("exchange") or ""
    if exch and exch != group_l["ko"] and not exch.startswith(group_l["ko"] + " "):
        badges.append(f'<span class="badge">{e(exch)}</span>')
    if industry_l["en"]:
        badges.append(f'<span class="badge"><span data-lang="ko">{e(industry_l["ko"])}</span><span data-lang="en">{e(industry_l["en"])}</span><span data-lang="ja">{e(industry_l["ja"])}</span><span data-lang="zh">{e(industry_l["zh"])}</span></span>')
    for gkey, gko, gen, gja, gzh in gate_badges(s):
        badges.append(f'<span class="badge gate {e(gkey)}"><span data-lang="ko">{e(gko)}</span><span data-lang="en">{e(gen)}</span><span data-lang="ja">{e(gja)}</span><span data-lang="zh">{e(z(gzh, mk))}</span></span>')
    if s.get("flags", {}).get("leveraged"):
        badges.append(f'<span class="badge warn"><span data-lang="ko">{UI["ko"]["lev"]}</span><span data-lang="en">{UI["en"]["lev"]}</span><span data-lang="ja">{UI["ja"]["lev"]}</span><span data-lang="zh">{uz["lev"]}</span></span>')
    if s.get("flags", {}).get("new_listing"):
        badges.append(f'<span class="badge warn"><span data-lang="ko">{UI["ko"]["new"]}</span><span data-lang="en">{UI["en"]["new"]}</span><span data-lang="ja">{UI["ja"]["new"]}</span><span data-lang="zh">{uz["new"]}</span></span>')
    if s.get("grade_changed") and s.get("prev"):
        d = "up" if (s["prev"].get("score", 0) < s["score"]) else "down"
        ar = "▲" if d == "up" else "▼"
        pg = e(s["prev"].get("grade"))
        mv = {lg: ui(mk, lg)["move"].format(ar=ar, prev=pg, grade=grade) for lg in LANGS4}
        badges.append(f'<span class="badge brand">{ar} {pg}→{e(grade)} <span data-lang="ko">등급 변동</span><span data-lang="en">tier move</span><span data-lang="ja">格付変動</span><span data-lang="zh">{z("等级变动", mk)}</span></span>')

    def title_label_l(name):
        return name if ticker in name else f"{name}({ticker})"

    label = {lg: title_label_l(nm[lg]) for lg in LANGS4}
    date_txt = {"ko": base_date, "en": us_date(base_date), "ja": base_date, "zh": base_date}
    close_txt = {"ko": price_l(s["close"], cur, "ko"), "en": fmt_price_en(s["close"], cur),
                 "ja": price_l(s["close"], cur, "ja"), "zh": price_l(s["close"], cur, "zh")}
    title = {lg: ui(mk, lg)["title"].format(label=label[lg], grade=grade, score=score, name=nm["en"], ticker=ticker) for lg in LANGS4}
    sup_txt = {lg: price_l(s["levels"]["support_avg"], cur, lg) for lg in LANGS4}
    res_txt = {lg: price_l(s["levels"]["resistance"], cur, lg) for lg in LANGS4}
    exit_txt = {lg: price_l(s["levels"]["exit"], cur, lg) for lg in LANGS4}
    rr = s["levels"].get("risk_reward")
    # EN 설명 155~175자 안팎 — 긴 종목명은 하방 참고가를 빼서 길이를 지킨다(기준일·종가·등급·점수·지지·저항·면책은 유지).
    en_desc_kw = dict(name=nm["en"], ticker=ticker, grade=grade, score=score, date=date_txt["en"], close=close_txt["en"],
                      sup=fmt_price_en(s["levels"]["support_avg"], cur), res=fmt_price_en(s["levels"]["resistance"], cur),
                      exit=fmt_price_en(s["levels"]["exit"], cur))
    en_desc = UI["en"]["desc"].format(**en_desc_kw)
    if len(en_desc) > 175:
        en_desc = UI["en"]["desc_short"].format(**en_desc_kw)
    desc = {
        "ko": UI["ko"]["desc"].format(base=base_label["ko"], label=label["ko"], grade=grade, score=score, sup=sup_txt["ko"], res=res_txt["ko"], exit=exit_txt["ko"], rr=rr, pts=(UI["ko"]["pts_kr"] if mk == "KR" else UI["ko"]["pts_other"]), name=nm["en"], ticker=ticker, date=date_txt["ko"], close=close_txt["ko"]),
        "en": en_desc,
        "ja": UI["ja"]["desc"].format(base=base_label["ja"], label=label["ja"], grade=grade, score=score, sup=sup_txt["ja"], res=res_txt["ja"], exit=exit_txt["ja"], rr=rr, name=nm["en"], ticker=ticker, date=date_txt["ja"], close=close_txt["ja"]),
        "zh": uz["desc"].format(base=base_label["zh"], label=label["zh"], grade=grade, score=score, sup=sup_txt["zh"], res=res_txt["zh"], exit=exit_txt["zh"], rr=rr, name=nm["en"], ticker=ticker, date=date_txt["zh"], close=close_txt["zh"]),
    }
    for lg in LANGS4:
        if len(desc[lg]) > 300:
            desc[lg] = desc[lg][:297] + "…"
    canonical = f"{DOMAIN}/{dir_}/{ticker}/"
    # OG/Twitter — global English default (en_US) for every market; KO/JA/ZH content stays in the page spans
    og_lang = "en"
    og_title = title["en"]
    og_desc = desc["en"]
    og_locale = "en_US"
    og_alts = ["ko_KR", "ja_JP", "zh_CN"]
    og_image = DOMAIN + "/og-cover.png?v=20261230"
    og_image_alt = f'{nm["en"]} ({ticker}) {grade} · {score} — {ui(mk, "en")["og_alt"]}'
    ld = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "name": title["en"],
        "description": desc["en"],
        "url": canonical,
        "inLanguage": ["en", "ko", "ja", "zh"],
        "dateModified": base_date,
        "isPartOf": {"@type": "WebSite", "name": "StockTier Global", "url": DOMAIN + "/"},
        "about": {"@type": "Thing", "name": f'{nm["en"]} ({ticker})'},
    }
    bc = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "StockTier Global", "item": DOMAIN + "/"},
            {"@type": "ListItem", "position": 2, "name": f'{market_l["en"]} ({mk})', "item": f"{DOMAIN}/?market={dir_}"},
            {"@type": "ListItem", "position": 3, "name": f'{nm["en"]} ({ticker})', "item": canonical},
        ],
    }

    def sp(lg_d, attr="data-lang"):
        return "".join(f'<span {attr}="{lg}">{e(lg_d[lg])}</span>' for lg in LANGS4)

    def sp_raw(lg_d):
        return "".join(f'<span data-lang="{lg}">{lg_d[lg]}</span>' for lg in LANGS4)

    rank_line = "".join(f'<span data-lang="{lg}">{e(ui(mk, lg)["rank"].format(rank=rank, count=count, bench=bench_l[lg]))} · {e(base_label[lg])}</span>' for lg in LANGS4)
    h2 = lambda title_d: "".join(f'<span data-lang="{lg}">{e(title_d[lg])}</span>' for lg in LANGS4)
    hd = {lg: ui(mk, lg) for lg in LANGS4}
    cta_open = sp({lg: ui(mk, lg)["cta_open"].format(name=nm[lg]) for lg in LANGS4})
    cta_board = sp({lg: ui(mk, lg)["cta_board"].format(market=market_l[lg]) for lg in LANGS4})
    cta_method = sp({lg: ui(mk, lg)["cta_method"] for lg in LANGS4})
    noscript = sp_raw({lg: ui(mk, lg)["noscript"].format(dir=dir_, ticker=ticker) for lg in LANGS4})
    related_h = sp({lg: ui(mk, lg)["h_related"].format(market=market_l[lg]) for lg in LANGS4})
    quiet = sp_raw({lg: ui(mk, lg)["quiet"].format(date=(us_date(base_date) if lg == "en" else base_date)) for lg in LANGS4})
    # 심플 한줄평 — 정적 상세 페이지 상단(점수·레인지바·히어로 위) 1줄
    ol_key, ol_txt = oneliner.stock_one_liner(s)
    ol_lab = {lg: oneliner.LABEL[lg] for lg in LANGS4}
    ol_body = {lg: (z(ol_txt[lg], mk) if lg == "zh" else ol_txt[lg]) for lg in LANGS4}

    html_doc = f'''<!DOCTYPE html>
<html lang="en" data-theme="light" data-theme-default="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#F5F2EB">
{THEME_EARLY}
{GA4_BLOCK}
{ADSENSE_BLOCK}
<title data-ko="{e(title["ko"])}" data-en="{e(title["en"])}" data-ja="{e(title["ja"])}" data-zh="{e(title["zh"])}">{e(title["en"])}</title>
<meta name="description" content="{e(desc["en"])}" data-ko="{e(desc["ko"])}" data-en="{e(desc["en"])}" data-ja="{e(desc["ja"])}" data-zh="{e(desc["zh"])}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{e(canonical)}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="StockTier Global">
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
{FAVICON}
<link rel="stylesheet" href="../../assets/site.css">
<link rel="stylesheet" href="../../assets/nav-drawer.css">
<script src="../../assets/site.js" defer></script>
<script src="../../assets/nav-drawer.js" data-root="../../" data-surface="main" defer></script>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(bc, ensure_ascii=False)}</script>
</head>
<body>
{header_html("../../")}
<main class="wrap narrow">
  <nav class="crumb" aria-label="Breadcrumb">
    <a href="../../index.html">StockTier Global</a><span aria-hidden="true">/</span>
    <a href="{board_url}">{sp({lg: f"{market_l[lg]} " + ("티어보드" if lg == "ko" else ("tier board" if lg == "en" else ("ティアボード" if lg == "ja" else "看板"))) for lg in LANGS4})}</a><span aria-hidden="true">/</span>
    {sp(nm)}
  </nav>

  <div class="onetake" data-state="{e(ol_key)}"><span class="ot-lab">{sp(ol_lab)}</span><p class="ot-text">{sp(ol_body)}</p></div>

  <section class="stock-hero" aria-label="Stock summary">
    <div>
      <div class="stock-title">
        <h1>{sp(nm)}</h1>
        <span class="stock-ticker">{e(ticker)}</span>
      </div>
      <div class="stock-badges">{''.join(badges)}</div>
      <div class="stock-price-row">
        <span class="stock-price">{close_px}</span>
        <span class="stock-chg {chg_cls}">{e(arrow_of(s.get("change_pct")))} {chg_txt}</span>
      </div>
      <div class="stock-sub">{rank_line}</div>
      <div class="close-basis"><span class="dot-live" aria-hidden="true"></span>{close_note}</div>
      <div class="ext-chart-row">
        <a class="btn ghost" href="{e(tv_url)}" target="_blank" rel="noopener noreferrer nofollow">{tv_btn}<span class="ext-arrow" aria-hidden="true">↗</span></a>
        <a class="btn ghost" href="{e(yh_url)}" target="_blank" rel="noopener noreferrer nofollow">{yh_btn}<span class="ext-arrow" aria-hidden="true">↗</span></a>
      </div>
      <p class="quiet" style="font-size:11.5px;margin-top:6px">{ext_note}</p>
    </div>
    <div class="grade-box" aria-label="Quant tier and score">
      <span class="grade lg {e(grade)}">{e(grade)}</span>
      <span class="score">{e(score)}<small>/100</small></span>
      <span class="theme">{sp(theme)}</span>
      {vol_badge_html(s, mk)}
    </div>
  </section>

  <h2>{h2({"ko": "지지 · 저항 · 이탈 참고선", "en": "Support · Resistance · Downside reference", "ja": "サポート・レジスタンス・下値参考線", "zh": z("支撑 · 阻力 · 下行参考线", mk)})}</h2>
  {levels_html(s, mk)}

  <details class="fold-sec" id="score-breakdown"><summary>{h2({lg: hd[lg]["h_breakdown"] for lg in LANGS4})}</summary><div class="fold-body">
  {breakdown_html(s, mk)}
  {notices_html(s, mk)}
  </div></details>

  <h2>{h2({lg: hd[lg]["h_points"] for lg in LANGS4})}</h2>
  {points_html(s, mk)}
  {quant_summary_html(s, mk, nm, industry_l, market_l, cur, base_date, count)}
  {profile_html(s, mk)}

  <div class="cta-box">
    <a class="btn primary" href="{detail_url}">
      {cta_open}
    </a>
    <div class="btn-row">
      <a class="btn ghost" href="{board_url}">{cta_board}</a>
      <a class="btn ghost" href="../../methodology/">{cta_method}</a>
    </div>
    <noscript><p class="quiet">{noscript}</p></noscript>
  </div>

  <h2>{related_h}</h2>
  <div class="rel-list">{related_html(s, mk, stocks)}</div>

  {newsletter_html_stock(ticker, mk)}

  <p class="quiet" style="font-size:12.5px;margin-top:22px">{quiet}</p>
</main>
{footer_html("../../")}
</body>
</html>
'''
    return {
        "html": html_doc,
        "canonical": canonical,
        "title": title["en"],
        "description": desc["en"],
        "path": os.path.join(SITE, dir_, ticker, "index.html"),
        "url": canonical,
    }


ETF_PAGES_JSON = os.path.join(SITE, "etf", "data", "etf_pages.json")


def ensure_track_record_i18n():
    """site/track-record/index.html 이 아직 옛 data-lang 5개국어 span 을 그대로 담고 있으면
    EN 기본 HTML + /data/i18n/track-record.json 언어팩으로 분리한다(멱등).
    이 페이지는 자체 인라인 스크립트(setLang/loadHfPack)로 언어를 전환한다."""
    p = os.path.join(SITE, "track-record", "index.html")
    if not os.path.exists(p):
        return False
    txt = open(p, encoding="utf-8").read()
    if 'data-i18n="' in txt or not re.search(r'<[a-zA-Z][^<>]*\sdata-lang="(?:ko|en|ja|zh|id)"', txt):
        return False
    new_html, tr, _st = langsplit.split_html(txt)
    langsplit.write_json(os.path.join(I18N_DIR, "track-record.json"), tr)
    if 'name="st-i18n"' not in new_html:
        new_html = new_html.replace("</head>", '<meta name="st-i18n" content="/data/i18n/track-record.json">\n</head>', 1)
    with open(p, "w", encoding="utf-8") as f:
        f.write(new_html)
    return True


def _etf_urls():
    """StockTier ETF(/etf/) 페이지 URL 목록 — etf_build.py 가 남긴 site/etf/data/etf_pages.json (+ /etf/compare/)."""
    try:
        with open(ETF_PAGES_JSON, encoding="utf-8") as f:
            urls = list((json.load(f) or {}).get("urls") or [])
    except Exception:  # noqa: BLE001
        urls = []
    ec = DOMAIN + "/etf/compare/"
    if os.path.exists(os.path.join(SITE, "etf", "compare", "index.html")) and ec not in urls:
        urls.append(ec)
    return urls


def build_sitemap(pages, guide_urls=None, etf_urls=None, compare_urls=None):
    """홈 1 + 가이드/정책 7 + Guides 허브·아티클 + ETF(/etf/) + Compare(/compare/) + 종목 N(동적) URL."""
    lastmod_by_url = {}
    for p in pages:
        lastmod_by_url[p["url"]] = p.get("lastmod") or ""
    entries = []
    home_lastmod = max([v for v in lastmod_by_url.values() if v] or [""]) if lastmod_by_url else ""
    entries.append((DOMAIN + "/", home_lastmod, "daily", "1.0"))
    for slug in GUIDE_SLUGS:
        priority = "0.5" if slug in ("methodology", "glossary", "about", "contact") else "0.3"
        entries.append((f"{DOMAIN}/{slug}/", home_lastmod, "monthly", priority))
    entries.append((CHARTTIER_URL, home_lastmod, "weekly", "0.9"))
    entries.append((TRACK_RECORD_URL, home_lastmod, "daily", "0.9"))
    pulse_lastmod = home_lastmod
    try:
        _pj = os.path.join(SITE, "data", "pulse_latest.json")
        if os.path.exists(_pj):
            with open(_pj, encoding="utf-8") as _f:
                pulse_lastmod = (json.load(_f).get("generated_date") or home_lastmod)
    except Exception:  # noqa: BLE001
        pulse_lastmod = home_lastmod
    entries.append((PULSE_URL, pulse_lastmod, "daily", "0.9"))
    entries.append((COMPARE_URL, home_lastmod, "daily", "0.85"))
    for cu in (compare_urls or []):
        entries.append((cu, home_lastmod, "weekly", "0.75"))
    for gu in (guide_urls or []):
        entries.append((gu, home_lastmod, "monthly", "0.8" if gu.endswith("/guides/") else "0.75"))
    etf_doc_freq = {
        DOMAIN + "/etf/compare/": ("daily", "0.75"),
        DOMAIN + "/etf/methodology/": ("monthly", "0.7"),
        DOMAIN + "/etf/guides/": ("monthly", "0.7"),
        DOMAIN + "/etf/glossary/": ("monthly", "0.6"),
        DOMAIN + "/etf/about/": ("monthly", "0.5"),
        DOMAIN + "/etf/contact/": ("yearly", "0.4"),
        DOMAIN + "/etf/privacy/": ("yearly", "0.3"),
    }
    for eu in (etf_urls or []):
        if eu in (DOMAIN + "/etf/", DOMAIN + "/etf/track-record/"):
            freq, pri = "daily", "0.8"
        elif eu == DOMAIN + "/etf/calculator/":
            freq, pri = "monthly", "0.75"
        elif eu in etf_doc_freq:
            freq, pri = etf_doc_freq[eu]
        else:
            freq, pri = "weekly", "0.6"
        entries.append((eu, home_lastmod, freq, pri))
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


def refresh_sitemap(global_json_path=None, compare_urls=None):
    """종목 페이지를 다시 만들지 않고 sitemap.xml 만 다시 계산한다(Compare 단독 실행용)."""
    global_json_path = global_json_path or DATA_JSON
    with open(global_json_path, encoding="utf-8") as f:
        data = json.load(f)
    markets = data.get("markets") or {}
    meta_all = (data.get("meta") or {}).get("markets") or {}
    order = (data.get("meta") or {}).get("market_order") or [k for k in ALL_MARKETS if k in markets]
    pages = []
    for mk in order:
        if mk not in ALL_MARKETS:
            continue
        stocks = (markets.get(mk) or {}).get("stocks") or []
        meta = dict(meta_all.get(mk) or {})
        for s in stocks:
            pages.append({"url": f"{DOMAIN}/{mk.lower()}/{s['ticker']}/",
                          "lastmod": s.get("base_date") or meta.get("base_date") or ""})
    import build_guides
    guide_res = build_guides.build()
    guide_urls = [guide_res["hub"]["url"]] + [a["url"] for a in guide_res["articles"]]
    etf_urls = _etf_urls()
    if compare_urls is None:
        try:
            with open(os.path.join(SITE, "data", "compare_pages.json"), encoding="utf-8") as f:
                compare_urls = list((json.load(f) or {}).get("urls") or [])
        except Exception:  # noqa: BLE001
            compare_urls = []
    sitemap_xml, sitemap_urls = build_sitemap(pages, guide_urls, etf_urls, compare_urls)
    with open(os.path.join(SITE, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap_xml)
    return sitemap_urls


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
            key = i18n_key(mk, s.get("ticker"))
            pg["html"] = add_i18n_meta(split_page_html(pg["html"], key), key)
            mk_pages.append(pg)
        counts[mk] = len(mk_pages)
        pages.extend(mk_pages)

    # 심층 가이드 허브(/guides/) + 아티클 페이지 생성
    import build_guides
    guide_res = build_guides.build()
    guide_urls = [guide_res["hub"]["url"]] + [a["url"] for a in guide_res["articles"]]

    for pg in pages:
        os.makedirs(os.path.dirname(pg["path"]), exist_ok=True)
        with open(pg["path"], "w", encoding="utf-8") as f:
            f.write(pg["html"])

    # 동종업종·ETF 비교 — /compare/ 인터랙티브 허브 + 인기 VS 정적 SEO 페이지 24종 (sitemap 에 자동 포함)
    import build_compare
    cmp_res = build_compare.build(data, skip_validate=True)
    compare_urls = cmp_res.get("urls") or []

    etf_urls = _etf_urls()
    sitemap_xml, sitemap_urls = build_sitemap(pages, guide_urls, etf_urls, compare_urls)
    with open(os.path.join(SITE, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap_xml)
    robots = "User-agent: *\nAllow: /\n\nSitemap: https://stocktierglobal.com/sitemap.xml\n"
    with open(os.path.join(SITE, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(robots)
    with open(os.path.join(SITE, "ads.txt"), "w", encoding="utf-8") as f:
        f.write(ADS_TXT_BLOCK)

    if ensure_track_record_i18n():
        print("  /track-record/: data-lang 5개국어 span → EN 기본 HTML + 언어팩으로 분리")
    print(f"  SEO: 종목 페이지 {len(pages)}개 (" + " · ".join(f"{mk} {counts.get(mk, 0)}" for mk in order if mk in counts) + f") · guides {len(guide_urls)} URL · compare {1 + len(compare_urls)} URL · sitemap {len(sitemap_urls)} URL · robots.txt · ads.txt")
    ok, checks = validate_site(data, pages, sitemap_urls, guide_res, etf_urls, compare_urls)
    print("\n=== SEO 정적 페이지 검증 ===")
    for name, passed, detail in checks:
        print(f"  [{'PASS' if passed else 'FAIL'}] {name}: {detail}")
    print(f"  결과: {'ALL PASS' if ok else 'FAIL'}")
    if not ok:
        raise SystemExit(1)
    # Compare 자체 검증(sitemap 반영 확인 포함) — sitemap.xml 을 쓴 뒤에 실행
    build_compare.validate(cmp_res["pair_rows"], cmp_res["items_by_key"])
    try:
        import prerender
        if prerender.refresh_track_record():
            print("  프리렌더: /track-record/ 초기 HTML 요약 갱신")
    except Exception as exc:  # noqa: BLE001
        print(f"  [warn] track-record 프리렌더 갱신 실패: {exc}")
    import guard
    guard.run_main_guard()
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
        self.has_ja = False
        self.has_zh = False

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if "id" in d:
            self.ids.append(d["id"])
        if d.get("data-lang") == "ko":
            self.has_ko = True
        if d.get("data-lang") == "en":
            self.has_en = True
        if d.get("data-lang") == "ja":
            self.has_ja = True
        if d.get("data-lang") == "zh":
            self.has_zh = True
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


def _url_pack_key(url):
    parts = [x for x in str(url).split("://", 1)[-1].split("/") if x][1:]
    return i18n_key(*parts) if parts else ""


def _pack_langs(pk):
    out = set()
    for k, v in (pk or {}).items():
        if isinstance(v, dict):
            out.update(v.keys())
    return out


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


def validate_site(data, pages, sitemap_urls, guide_res=None, etf_urls=None, compare_urls=None):
    checks = []
    ok_all = True
    guide_pages = (guide_res or {}).get("articles") or []
    guide_hub = (guide_res or {}).get("hub") or {}
    guide_urls = ([guide_hub["url"]] if guide_hub else []) + [a["url"] for a in guide_pages]

    def add(name, ok, detail):
        nonlocal ok_all
        checks.append((name, ok, detail))
        ok_all &= ok

    expected_total = sum(len((data.get("markets") or {}).get(k, {}).get("stocks") or []) for k in ALL_MARKETS)
    add("종목 페이지 수 (10개 시장)", expected_total > 0 and len(pages) == expected_total,
        f"{len(pages)}/{expected_total} (" + " · ".join(f"{mk} {sum(1 for p in pages if '/' + mk.lower() + '/' in p['url'])}" for mk in ALL_MARKETS) + ")")

    # 1) 종목 페이지 필수 요소
    bad_canon, bad_meta, bad_og, bad_body, bad_cta, bad_ga, bad_ads, titles, descs = [], [], [], [], [], [], [], {}, {}
    bad_ja, bad_hant, bad_manifest = [], [], []
    dup_titles, dup_desc = [], []
    for p in pages:
        path = p["path"]
        if not os.path.exists(path):
            bad_canon.append(p["url"])
            continue
        txt, c = _parse_html(path)
        pk = load_i18n_pack(_url_pack_key(p["url"]))
        pkl = _pack_langs(pk)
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
        if not ('data-i18n="' in txt and all(lg in pkl for lg in ("ko", "ja", "zh"))):
            bad_body.append(p["url"])
        if "/jp/" in p["url"] and ("TrendFlow" not in txt or "サポート参考帯" not in (txt + pack_text(pk))):
            bad_ja.append(p["url"])
        if "/hk/" in p["url"] and ("支撐參考區" not in (txt + pack_text(pk)) or "TrendFlow" not in txt):
            bad_hant.append(p["url"])
        if not any(t == "link" and a == "href" and v.startswith("/manifest.webmanifest") for t, a, v in c.links):
            bad_manifest.append(p["url"])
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
    add("EN 정적 본문(JS 없이 읽힘) + KO·JA·ZH 언어팩(data-i18n · /data/i18n/*.json)", not bad_body, f"{len(pages) - len(bad_body)}/{len(pages)} 완비 (EN HTML + ko·ja·zh JSON)")
    add("일본(/jp/) 페이지 일본어 본문 · 홍콩(/hk/) 페이지 번체(繁體) 본문", not bad_ja and not bad_hant,
        f"JP 일본어 본문 {len([p for p in pages if '/jp/' in p['url']]) - len(bad_ja)}/{len([p for p in pages if '/jp/' in p['url']])} · "
        f"HK 번체 본문 {len([p for p in pages if '/hk/' in p['url']]) - len(bad_hant)}/{len([p for p in pages if '/hk/' in p['url']])}"
        + (f" · 이상 {bad_ja[:2] + bad_hant[:2]}" if (bad_ja or bad_hant) else ""))
    add("메인 앱 CTA 링크", not bad_cta, f"{len(pages) - len(bad_cta)}/{len(pages)} 포함")
    bad_en_default = []
    for p in pages:
        if not os.path.exists(p["path"]):
            continue
        tx = open(p["path"], encoding="utf-8").read()
        if ('<html lang="en" data-theme="light" data-theme-default="light">' not in tx
                or 'property="og:locale" content="en_US"' not in tx
                or 'data-theme-toggle' not in tx):
            bad_en_default.append(p["url"])
    add("종목 페이지 영어(en) 기본 + 테마 토글 (html lang=en · OG en_US · data-theme-toggle)", not bad_en_default,
        f"{len(pages) - len(bad_en_default)}/{len(pages)}" + (f" · 이상 {bad_en_default[:3]}" if bad_en_default else ""))

    add("GA4 태그 삽입(종목 페이지 · G-6FMZCMGSNY)", not bad_ga,
        f"{len(pages) - len(bad_ga)}/{len(pages)} 페이지에 블록 정확히 1개" + (f", 이상 {bad_ga[:3]}" if bad_ga else ""))
    add("AdSense 스크립트 삽입(종목 페이지 · ca-pub-5013525445530690)", not bad_ads,
        f"{len(pages) - len(bad_ads)}/{len(pages)} 페이지에 블록 정확히 1개" + (f", 이상 {bad_ads[:3]}" if bad_ads else ""))
    add("PWA manifest 링크(종목 페이지)", not bad_manifest,
        f"{len(pages) - len(bad_manifest)}/{len(pages)} 링크됨" + (f", 이상 {bad_manifest[:3]}" if bad_manifest else ""))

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
        gpk = load_i18n_pack(slug)
        if not has_single_ga4(txt):
            bad_ga_guides.append(slug)
        if not has_single_adsense(txt):
            bad_ads_guides.append(slug)
        metas = {m.get("name"): (m.get("content") or "") for m in c.metas if m.get("name")}
        lang4 = all(f'data-set-lang="{lg}"' in txt for lg in ("ko", "en", "ja", "zh", "id"))
        if not (c.titles and metas.get("description") and all(lg in _pack_langs(gpk) for lg in ("ko", "ja", "zh")) and "data-i18n=\"" in txt and lang4 and f"https://stocktierglobal.com/{slug}/" in txt):
            missing_guides.append(slug)
    add(f"가이드·정책 페이지 {len(GUIDE_SLUGS)}개 (한·영·일·중 본문/요약 + 5개 언어 스위치)", not missing_guides,
        "methodology · glossary · about · contact · privacy · terms · disclaimer" if not missing_guides else f"누락/불완비: {missing_guides}")
    add(f"GA4 태그 삽입(가이드·정책 {len(GUIDE_SLUGS)}페이지)", not bad_ga_guides,
        f"{len(GUIDE_SLUGS) - len(bad_ga_guides)}/{len(GUIDE_SLUGS)} 페이지에 블록 정확히 1개" + (f", 이상 {bad_ga_guides}" if bad_ga_guides else ""))
    add(f"AdSense 스크립트 삽입(가이드·정책 {len(GUIDE_SLUGS)}페이지)", not bad_ads_guides,
        f"{len(GUIDE_SLUGS) - len(bad_ads_guides)}/{len(GUIDE_SLUGS)} 페이지에 블록 정확히 1개" + (f", 이상 {bad_ads_guides}" if bad_ads_guides else ""))

    # 3) sitemap
    sm_path = os.path.join(SITE, "sitemap.xml")
    sm_ok, sm_detail = False, "sitemap.xml 없음"
    if os.path.exists(sm_path):
        try:
            tree = ET.parse(sm_path)
            ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
            locs = [x.text for x in tree.getroot().findall("s:url/s:loc", ns)]
            expected = [DOMAIN + "/"] + [f"{DOMAIN}/{slug}/" for slug in GUIDE_SLUGS] + [CHARTTIER_URL] + [TRACK_RECORD_URL] + [PULSE_URL] + [COMPARE_URL] + list(compare_urls or []) + guide_urls + list(etf_urls or []) + [p["canonical"] for p in pages]
            missing = [u for u in expected if u not in locs]
            missing_files = [u for u in locs if not os.path.exists(_url_to_file(u))]
            sm_ok = len(locs) == len(expected) and not missing and not missing_files and len(set(locs)) == len(locs)
            sm_detail = f"{len(locs)} URL (홈 1 + 가이드 {len(GUIDE_SLUGS)} + ChartTier 1 + Track Record 1 + Pulse 1 + Compare {1 + len(compare_urls or [])} + Guides {len(guide_urls)} + ETF {len(etf_urls or [])} + 종목 {len(pages)})" + \
                        (f" · 누락 {len(missing)}" if missing else "") + \
                        (f" · 파일 없음 {missing_files[:3]}" if missing_files else "")
        except Exception as ex:  # noqa
            sm_detail = f"파싱 오류: {ex}"
    add(f"sitemap.xml ({1 + len(GUIDE_SLUGS) + 1 + 1 + 1 + 1 + len(compare_urls or []) + len(guide_urls) + len(etf_urls or []) + len(pages)} URL · 파일 존재)", sm_ok, sm_detail)

    rb_path = os.path.join(SITE, "robots.txt")
    rb_txt = open(rb_path, encoding="utf-8").read() if os.path.exists(rb_path) else ""
    add("robots.txt · Sitemap 지정", os.path.exists(rb_path) and "Sitemap: https://stocktierglobal.com/sitemap.xml" in rb_txt,
        "User-agent: * · Allow: / · Sitemap 연결" if rb_txt else "없음")

    adstxt_path = os.path.join(SITE, "ads.txt")
    adstxt_txt = open(adstxt_path, encoding="utf-8").read() if os.path.exists(adstxt_path) else ""
    adstxt_lines = [ln.strip() for ln in adstxt_txt.splitlines() if ln.strip()]
    add("ads.txt · AdSense 게시자 직거래 라인", adstxt_lines == [ADS_TXT_LINE],
        adstxt_lines[0] if adstxt_lines == [ADS_TXT_LINE] else f"없음/불일치: {adstxt_txt.strip()[:80] or '파일 없음'}")

    # 3-2) PWA(manifest · service worker · 가이드 페이지 manifest 링크)와 전 시장 통합검색 인덱스
    mf_path = os.path.join(SITE, "manifest.webmanifest")
    mf_ok, mf_detail = False, "manifest.webmanifest 없음"
    if os.path.exists(mf_path):
        try:
            mf = json.load(open(mf_path, encoding="utf-8"))
            icons = mf.get("icons") or []
            missing_icons = [ic.get("src") for ic in icons if ic.get("src") and not os.path.exists(os.path.join(SITE, ic["src"].split("?")[0].lstrip("/")))]
            mf_ok = bool(mf.get("name") and mf.get("short_name") and mf.get("start_url") and mf.get("display") == "standalone"
                         and any(ic.get("sizes") == "192x192" for ic in icons)
                         and any(ic.get("sizes") == "512x512" for ic in icons) and not missing_icons)
            mf_detail = (f"name={mf.get('name')} · icons {len(icons)}({'192·512 OK' if mf_ok else '점검 필요'}) · display={mf.get('display')}"
                         + (f" · 누락 아이콘 {missing_icons}" if missing_icons else ""))
        except Exception as ex:  # noqa
            mf_detail = f"파싱 오류: {ex}"
    add("PWA manifest.webmanifest (192·512 아이콘 · standalone)", mf_ok, mf_detail)
    sw_path = os.path.join(SITE, "sw.js")
    sw_txt = open(sw_path, encoding="utf-8").read() if os.path.exists(sw_path) else ""
    sw_ok = bool(sw_txt and "addEventListener('fetch'" in sw_txt and "caches" in sw_txt
                 and "no-store" in sw_txt and "startsWith('/api/')" in sw_txt)
    add("PWA 서비스 워커 sw.js (HTML·JSON 네트워크 우선 · /api 미가로채기)", sw_ok,
        f"{len(sw_txt)} bytes · network-first(no-store) · cache fallback" if sw_ok else "없음/형식 불일치")
    no_mf = [slug for slug in GUIDE_SLUGS
             if os.path.exists(os.path.join(SITE, slug, "index.html"))
             and '<link rel="manifest" href="/manifest.webmanifest?v=2">' not in open(os.path.join(SITE, slug, "index.html"), encoding="utf-8").read()]
    add(f"PWA manifest 링크(가이드·정책 {len(GUIDE_SLUGS)}페이지)", not no_mf,
        f"{len(GUIDE_SLUGS) - len(no_mf)}/{len(GUIDE_SLUGS)} 링크됨" + (f", 누락 {no_mf}" if no_mf else ""))
    si_path = os.path.join(SITE, "data", "search_index.json")
    si_ok, si_detail = False, "data/search_index.json 없음"
    if os.path.exists(si_path):
        try:
            si = json.load(open(si_path, encoding="utf-8"))
            si_items = si.get("items") or []
            si_mks = set(it[0] for it in si_items)
            si_ok = len(si_items) == expected_total and len(si_mks) == len(ALL_MARKETS) and all(len(it) >= 15 for it in si_items)
            si_detail = f"{len(si_items)}종목 · {len(si_mks)}개 시장 · {os.path.getsize(si_path) / 1024:.0f} KB"
        except Exception as ex:  # noqa
            si_detail = f"파싱 오류: {ex}"
    add("전 시장 통합검색 인덱스 data/search_index.json", si_ok, si_detail)

    # 3-3) ChartTier — 공개 웹 게임 페이지 (/charttier/)
    ct_path = os.path.join(SITE, "charttier", "index.html")
    ct_ok, ct_detail = False, "charttier/index.html 없음"
    if os.path.exists(ct_path):
        ct_txt, ct_c = _parse_html(ct_path)
        ct_metas = {m.get("name") or m.get("property"): (m.get("content") or "") for m in ct_c.metas if m.get("name") or m.get("property")}
        ct_canon = next((v for t, a, v in ct_c.links if t == "link" and a == "href" and v.startswith("https://")), "")
        ct_mf = any(t == "link" and a == "href" and v.startswith("/manifest.webmanifest") for t, a, v in ct_c.links)
        ct_ga = has_single_ga4(ct_txt)
        ct_ads = has_single_adsense(ct_txt)
        ct_ok = bool(ct_canon == CHARTTIER_URL and ct_metas.get("og:url") == CHARTTIER_URL
                     and ct_metas.get("og:title") and ct_metas.get("description") and ct_mf
                     and ct_ga and ct_ads and 'id="quizData"' in ct_txt and "__chartTierTest" in ct_txt
                     and 'chartSnap' not in ct_txt)
        ct_detail = (f"{os.path.getsize(ct_path) / 1048576:.2f} MB · canonical/OG {ct_canon == CHARTTIER_URL} · manifest {ct_mf} · "
                     f"GA4 {ct_ga} · AdSense {ct_ads} · quizData {('id=\"quizData\"' in ct_txt)}")
    add("ChartTier 페이지 /charttier/ (canonical·OG·manifest·GA4·AdSense)", ct_ok, ct_detail)

    # 3-4) Track Record — 공개 검증 페이지 (/track-record/)
    tr_path = os.path.join(SITE, "track-record", "index.html")
    tr_ok, tr_detail = False, "track-record/index.html 없음"
    if os.path.exists(tr_path):
        tr_txt, tr_c = _parse_html(tr_path)
        tr_metas = {m.get("name") or m.get("property"): (m.get("content") or "") for m in tr_c.metas if m.get("name") or m.get("property")}
        tr_canon = next((v for t, a, v in tr_c.links if t == "link" and a == "href" and v.startswith("https://")), "")
        tr_mf = any(t == "link" and a == "href" and v.startswith("/manifest.webmanifest") for t, a, v in tr_c.links)
        tr_pack = load_i18n_pack("track-record")
        tr_pack_txt = pack_text(tr_pack)
        tr_span_overlap = bool(re.search(r'<[a-zA-Z][^<>]*\sdata-lang="(?:ko|en|ja|zh|id)"', tr_txt))
        tr_nav = ('href="../track-record/"' in tr_txt and 'data-i18n="' in tr_txt
                  and 'name="st-i18n" content="/data/i18n/track-record.json"' in tr_txt
                  and "Rekam Jejak" in tr_pack_txt and not tr_span_overlap)
        tr_ok = bool(tr_canon == TRACK_RECORD_URL and tr_metas.get("og:url") == TRACK_RECORD_URL
                     and tr_mf and has_single_ga4(tr_txt) and has_single_adsense(tr_txt) and tr_nav
                     and all((f'data-set-lang="{lg}"' in tr_txt) for lg in ("ko", "en", "ja", "zh", "id")))
        tr_detail = (f"{os.path.getsize(tr_path) / 1024:.0f} KB · canonical/OG {tr_canon == TRACK_RECORD_URL} · manifest {tr_mf} · "
                     f"GA4 {has_single_ga4(tr_txt)} · AdSense {has_single_adsense(tr_txt)} · 상단 메뉴 링크 {tr_nav} · "
                     f"EN 기본+언어팩 {('data-i18n' in tr_txt)} · data-lang 겹침 span {0 if not tr_span_overlap else '있음'}")
        add("Track Record 초기 HTML 다국어 겹침 0 (EN 기본 + 언어팩 · data-lang span 없음)",
            (not tr_span_overlap) and 'data-i18n="' in tr_txt and all(lg in _pack_langs(tr_pack) for lg in ("ko", "ja", "zh", "id")),
            f"data-lang span {0 if not tr_span_overlap else '>0'} · data-i18n {tr_txt.count('data-i18n=')} · pack keys {len(tr_pack)} (ko·ja·zh·id)")
    add("Track Record 페이지 /track-record/ (canonical·OG·manifest·GA4·AdSense·메뉴 링크)", tr_ok, tr_detail)

    # 3-4b) 신뢰도·애드센스 보완 (정량 요약 · 외부 차트 버튼 · 종가 기준 표시 · 표본 축적 중 · 운영 주체/출처)
    bad_quant, bad_chart, bad_close = [], [], []
    quant_texts = set()
    for p in pages:
        if not os.path.exists(p["path"]):
            continue
        txt = open(p["path"], encoding="utf-8").read()
        pkq = load_i18n_pack(_url_pack_key(p["url"]))
        qm = re.search(r'<div class="quant-summary">(.*?)</div>', txt, re.S)
        qid = re.search(r'<p data-i18n="(\d+)"[^>]*>(.*?)</p>', qm.group(1), re.S) if qm else None
        qko_txt = (pkq.get(qid.group(1)) or {}).get("ko", "") if qid else ""
        qen_txt = re.sub(r"<[^>]+>", "", qid.group(2)) if qid else ""
        if not qm or not qid or len(re.sub(r"<[^>]+>", "", qko_txt)) < 120 or len(qen_txt) < 400:
            bad_quant.append(p["url"])
        else:
            quant_texts.add(qko_txt)
        if not ("tradingview.com/symbols/" in txt and "finance.yahoo.com/quote/" in txt and 'class="ext-chart-row"' in txt):
            bad_chart.append(p["url"])
        if "Updated at market close" not in txt or 'class="close-basis"' not in txt:
            bad_close.append(p["url"])
    add("정량 분석 요약 문단 (전 종목 · EN 400자+ · KO 120자+ · 섹터·시장·지표 기반)", not bad_quant,
        f"{len(pages) - len(bad_quant)}/{len(pages)} · 고유 문단 {len(quant_texts)}종" + (f" · 이상 {bad_quant[:3]}" if bad_quant else ""))
    add("외부 차트 버튼 (TradingView · Yahoo Finance 티커 링크)", not bad_chart,
        f"{len(pages) - len(bad_chart)}/{len(pages)} 페이지" + (f" · 이상 {bad_chart[:3]}" if bad_chart else ""))
    add("장 마감 종가 기준 표시 (Updated at market close)", not bad_close,
        f"{len(pages) - len(bad_close)}/{len(pages)} 페이지" + (f" · 이상 {bad_close[:3]}" if bad_close else ""))

    tr_src = open(tr_path, encoding="utf-8").read() if os.path.exists(tr_path) else ""
    tr_small = bool("SMALL_SAMPLE = 20" in tr_src and "kpiWinRateAccum" in tr_src and "100.0%" not in tr_src.replace("%.1f", ""))
    add("검증 기록 소표본(청산 20건 미만) 승률 강조 금지 · 표본 축적 중 문구", tr_small,
        "SMALL_SAMPLE=20 · kpiWinRateAccum · 하드코딩 100.0% 없음" if tr_small else "점검 필요")

    def _guide_txt(slug):
        gp = os.path.join(SITE, slug, "index.html")
        return open(gp, encoding="utf-8").read() if os.path.exists(gp) else ""

    def _guide_all(slug):
        return _guide_txt(slug) + pack_text(load_i18n_pack(slug))

    ab_txt, ct_txt, me_txt = _guide_all("about"), _guide_all("contact"), _guide_all("methodology")
    who_ok = all(x in ab_txt for x in ("StockTier Global 운영팀", "Stocktierglobal", "threads.com/@stocktierglobal", "instagram.com/stocktierglobal", "Yahoo Finance", "NAVER 금융", "비자문"))
    who_ct = all(x in ct_txt for x in ("StockTier Global 운영팀", "threads.com/@stocktierglobal", "instagram.com/stocktierglobal", "Yahoo Finance", "NAVER 금융", "비자문"))
    id_ok = all(all(lg in _pack_langs(load_i18n_pack(sl)) for lg in ("ko", "ja", "zh", "id")) for sl in ("about", "contact"))
    add("운영 주체·데이터 출처 기재 (/about/ · /contact/ 5개국어)", who_ok and who_ct and id_ok,
        f"about {who_ok} · contact {who_ct} · 5개 언어 블록 {id_ok}")
    kr_ex = all(x in me_txt for x in ("한국(KR) 수급 보조 예외", "외국인·기관 순매수", "점수 산출에는 포함되지 않습니다"))
    add("동일 기준 + 한국(KR) 수급 예외 명시 (/methodology/)", kr_ex, "KR+A callout · methodology" if kr_ex else "점검 필요")

    # 3-5) 심층 에디토리얼 가이드 /guides/ 허브 + 아티클 10편+
    g_ok = bool(guide_hub) and len(guide_pages) >= 10
    g_bad = []
    g_titles = set()
    g_word_min = 10 ** 9
    for g in ([guide_hub] if guide_hub else []) + guide_pages:
        gp = g["path"]
        if not os.path.exists(gp):
            g_bad.append((g["url"], "missing"))
            continue
        gt, gc = _parse_html(gp)
        gm = {m.get("name") or m.get("property"): (m.get("content") or "") for m in gc.metas if m.get("name") or m.get("property")}
        gcanon = next((v for t, a, v in gc.links if t == "link" and a == "href" and v.startswith("https://") and v.endswith("/")), "")
        gmf = any(t == "link" and a == "href" and v.startswith("/manifest.webmanifest") for t, a, v in gc.links)
        if (gcanon != g["url"] or gm.get("og:url") != g["url"] or not gm.get("description") or len(gm.get("description", "")) < 60
                or not gm.get("og:title") or not gmf or not has_single_ga4(gt) or not has_single_adsense(gt)
                or not all(f'data-set-lang="{lg}"' in gt for lg in ("en", "ko", "ja", "zh", "id"))
                or 'guides/" aria-current="page"' not in gt):
            g_bad.append((g["url"], "meta/tags"))
        if g["url"] in g_titles:
            g_bad.append((g["url"], "dup"))
        g_titles.add(g["url"])
        # 본문 단어 수: 영어 기사(guide_en) — 허브는 제외하고 아티클만
        if g is not guide_hub:
            gpk2 = load_i18n_pack(_url_pack_key(g["url"]))
            em = re.search(r'<article class="guide-body guide-en"[^>]*>(.*?)</article>', gt, re.S)
            ko_id = None
            if em:
                am = re.search(r'<article class="guide-body guide-en" data-i18n="(\d+)"', gt)
                ko_id = am.group(1) if am else None
            ko_html = (gpk2.get(ko_id) or {}).get("ko", "") if ko_id else ""
            for label, body in (("en", em.group(1) if em else ""), ("ko", ko_html)):
                words = len(re.sub(r"<[^>]+>", " ", body).split())
                if label == "en":
                    g_word_min = min(g_word_min, words)
                if words < (800 if label == "en" else 500):
                    g_bad.append((g["url"], f"{label} words {words}"))
    add("심층 가이드 /guides/ 허브 + 아티클 " + str(len(guide_pages)) + "편 (en 800단어+ · ko 본문 · canonical·OG·manifest·GA4·AdSense)", g_ok and not g_bad,
        f"허브 1 + 아티클 {len(guide_pages)}편 · 최소 영문 단어수 {g_word_min if guide_pages else 0}" + (f" · 이상 {g_bad[:4]}" if g_bad else ""))

    # 4) 깨진 내부 링크 (전체 종목 + 가이드·정책 페이지)
    broken = []
    page_files = [p["path"] for p in pages] + [os.path.join(SITE, s, "index.html") for s in GUIDE_SLUGS] + \
        ([guide_hub["path"]] if guide_hub else []) + [a["path"] for a in guide_pages]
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
    def _std(_txt):
        try:
            m = re.search(r'<script id="st-data" type="application/json">(.*?)</script>', _txt, re.S)
            return json.loads(m.group(1).replace("<\\/", "</")) if m else None
        except Exception:
            return None
    sd, md = _std(site_txt), _std(mini_txt)
    all_mk = set((data.get("meta") or {}).get("market_order") or ALL_MARKETS)
    site_lazy_ok = bool(sd and sd.get("lazy") is True and len(sd.get("markets") or {}) == 1
                        and set((sd.get("meta") or {}).get("markets", {}).keys()) >= all_mk)
    mini_full_ok = bool(md and not md.get("lazy") and set((md.get("markets") or {}).keys()) >= all_mk)
    foot_ok = ('id="footNav"' in site_txt and "renderFootNav" in site_txt and "parseQuery" in site_txt
               and 'name="st-runtime" content="site"' in site_txt and site_lazy_ok
               and all(x in site_txt for x in ("FLAG_SVG", "flag-ic", "cf-country", "CN/HK", "DEFAULT_LOCALE", "LANGS")))
    mini_ok = ('name="st-runtime" content="mini"' in mini_txt and "openSiteInfo" in mini_txt
               and 'id="footNav"' in mini_txt and mini_full_ok)
    add("메인 사이트 푸터 내비 · query 진입 · 초기 시장 인라인(경량 lazy 빌드)", foot_ok,
        f"footNav · renderFootNav · parseQuery · st-runtime=site · lazy={bool(sd and sd.get('lazy'))} · 인라인 시장 {list((sd or {}).get('markets', {}).keys())} · index.html {len(site_txt) / 1048576:.2f} MB")
    modal_ext_ok = all(x in site_txt for x in ("extLinksHTML", "tvSymbolUrl", "yahooSymbolUrl", "ext-pill",
                                               "tradingview.com/symbols/", "finance.yahoo.com/quote/"))
    add("모달 외부 차트 알약 버튼(TradingView · Yahoo Finance · target=_blank · 모달 DOM 전용)", modal_ext_ok,
        "extLinksHTML · tvSymbolUrl · yahooSymbolUrl · ext-pill" if modal_ext_ok else "누락")
    # 시장 국기: Windows PC 에서 깨지는 국기 이모지 대신 10개 시장 전부 인라인 SVG(flag-ic) 로 그린다
    flag_emojis = re.findall(r"[\U0001F1E6-\U0001F1FF]{2}", site_txt)
    flag_mkts = [k for k in (all_mk | {"US", "KR", "JP", "HK", "TW", "IN", "CA", "AU", "EU", "ID"}) if ("    " + k + ": '<svg class=\"flag-ic\"") in site_txt]
    flag_ok = bool("flag-ic" in site_txt and "cf-country" in site_txt and not flag_emojis and len(flag_mkts) >= 10)
    add("시장 국기 SVG 아이콘 10종 · 자동 시장 선택 메타(cf-country) · 국기 이모지 0", flag_ok,
        f"flag-ic {site_txt.count('flag-ic')}개 · 시장별 SVG {len(flag_mkts)}종 · 국기 이모지 {len(flag_emojis)}개 · cf-country {'OK' if 'cf-country' in site_txt else '없음'}")
    site_pwa = ('<link rel="manifest" href="/manifest.webmanifest?v=2">' in site_txt
                and 'id="valueProp"' in site_txt and 'id="sortSwitch"' in site_txt and 'id="detailStar"' in site_txt
                and 'id="nextUpdate"' in site_txt and 'tile-star' in site_txt and 'sw.js' in site_txt)
    add("홈 PWA manifest · 가치제안 · 정렬 · 관심종목 · 다음 갱신 UI 포함", site_pwa,
        "manifest 링크 · valueProp · sortSwitch · detailStar · nextUpdate · tile-star · sw.js" if site_pwa else "일부 누락")
    add("미니앱 빌드 · 전 시장 인라인 · 푸터 모달 전환", mini_ok,
        f"mini-apps/stocktier/index.html · st-runtime=mini · openSiteInfo · 인라인 시장 {len((md or {}).get('markets', {}))}개 · GA4·AdSense 제외")
    site_ga = has_single_ga4(site_txt)
    mini_ga = "G-6FMZCMGSNY" in mini_txt or "googletagmanager.com/gtag/js" in mini_txt
    add("GA4 태그 삽입(홈 index.html · 미니앱 제외)", site_ga and not mini_ga,
        f"홈 블록 정확히 1개 {'OK' if site_ga else 'FAIL'} · 미니앱 사본 {'포함됨(FAIL)' if mini_ga else '0개(OK)'}")
    site_ads = has_single_adsense(site_txt)
    mini_ads = ADSENSE_CLIENT in mini_txt or "pagead2.googlesyndication.com" in mini_txt
    add("AdSense 스크립트 삽입(홈 index.html · 미니앱 제외)", site_ads and not mini_ads,
        f"홈 블록 정확히 1개 {'OK' if site_ads else 'FAIL'} · 미니앱 사본 {'포함됨(FAIL)' if mini_ads else '0개(OK)'}")

    # 6) 6번(셋업 서사·비교 그래프·변동성 배지) · 7번(뉴스레터 3곳·개인정보) · 원형 로고
    bad_sw = []
    for p in pages:
        if not os.path.exists(p["path"]):
            bad_sw.append(p["url"]); continue
        pt = open(p["path"], encoding="utf-8").read()
        if ("vol-badge" not in pt
                or "embed-subscribe/stocktierdaily" not in pt or "nl-box" not in pt):
            bad_sw.append(p["url"])
    add("종목 페이지 변동성 배지 · StockTier Daily 구독 폼", not bad_sw,
        f"{len(pages) - len(bad_sw)}/{len(pages)} 페이지" + (f" · 이상 {bad_sw[:3]}" if bad_sw else ""))
    me_txt2 = _guide_all("methodology")
    me_ok = (me_txt2.count('class="why-setup"') >= 5 and me_txt2.count("cmp-card") >= 10
             and "v8-trendflow-1.2" in me_txt2 and "v8-trendflow-1.1" not in me_txt2
             and "77.62" not in me_txt2 and "73.22" not in me_txt2)
    add("방법론 셋업 서사 · 비교 그래프 2개(5개국어) · v8-trendflow-1.2 경계 일치", me_ok,
        f"why-setup {me_txt2.count('class=&quot;why-setup&quot;') if False else me_txt2.count('class="why-setup"')}블록 · cmp-card {me_txt2.count('cmp-card')}개 · 구 경계 잔존 {sum(me_txt2.count(x) for x in ('77.62', '73.22', 'v8-trendflow-1.1'))}")
    home_ok2 = ('id="cNote"' not in site_txt and 'id="vpDisc"' not in site_txt and 'id="asOfNote"' not in site_txt
                and 'id="newsletter"' in site_txt and 'id="newsletterDetail"' in site_txt
                and "embed-subscribe/stocktierdaily" in site_txt and 'href="/favicon-32x32.png?v=2"' in site_txt
                and 'src="/logo.png"' in site_txt)
    mini_ok2 = ("embed-subscribe/stocktierdaily" in mini_txt and 'id="newsletter"' in mini_txt and 'data:image/png;base64,' in mini_txt)
    add("홈 2줄 압축(C등급 안내·면책 제거) · 뉴스레터 폼 2곳(홈·상세) · 원형 로고/파비콘", home_ok2 and mini_ok2,
        f"홈 {'OK' if home_ok2 else 'FAIL'} · 미니앱 {'OK' if mini_ok2 else 'FAIL'}")
    priv_txt = _guide_all("privacy")
    priv_ok = all(x in priv_txt for x in ("12. 이메일 뉴스레터(StockTier Daily)", "12. Email newsletter (StockTier Daily)",
                                           "Buttondown", "Unsubscribe")) and "id" in _pack_langs(load_i18n_pack("privacy"))
    add("개인정보처리방침 뉴스레터 조항(목적·보관·Buttondown 위탁·Unsubscribe) · 5개국어", priv_ok,
        "뉴스레터 조항 KO·EN·JA·ZH·ID" if priv_ok else "일부 누락")
    return ok_all, checks


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else None)
