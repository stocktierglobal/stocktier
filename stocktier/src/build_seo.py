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
from zh_hant import to_traditional  # 중국어 간체→번체(繁體) 간이 변환 (홍콩/중국 시장 정적 페이지용)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
DATA_JSON = os.path.join(SITE, "data", "global_latest.json")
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
TRACK_RECORD_LABELS = {
    "ko": "성적표",
    "en": "Track Record",
    "ja": "実績",
    "zh": "战绩",
    "id": "Rekam Jejak",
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
FAVICON = ('<link rel="icon" href="/favicon.ico" sizes="any">\n'
           '<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">\n'
           '<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png">\n'
           '<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">\n'
           '<link rel="manifest" href="/manifest.webmanifest">')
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


LANGS4 = ("ko", "en", "ja", "zh")

# 정적 페이지 4개 언어 공통 UI 문구 (ko / en / ja / zh)
UI = {
    "ko": {
        "nav_board": "티어보드", "nav_guides": "가이드", "nav_methodology": "방법론", "nav_glossary": "용어사전", "nav_about": "소개",
        "anchor_home": "Stocktier Global 홈", "anchor_menu": "사이트 메뉴",
        "foot_disc": "본 페이지는 공개 시세 기반 정량 계산 참고치이며 매매 추천·투자 자문이 아닙니다. 최종 판단과 책임은 투자자 본인에게 있습니다.",
        "h_levels": "지지 · 저항 · 이탈 참고선", "lv_support": "지지 참고대", "lv_resistance": "상단 저항 참고선", "lv_exit": "하방 이탈 참고선",
        "lv_avg": "평균 {v}", "sub_res": "{basis} · 현재가 대비 {pct}", "sub_exit": "현재가 대비 {pct}{capped}",
        "capped": " · 이탈폭 상한 적용", "rr_word": "1차 손익비",
        "note": "지지 참고대 평균 <b>{avg}</b> 대비: 저항 {res}·이탈 {exit} · 현재가 대비: 저항 {rc}·이탈 {ec} · 1차 손익비 <b>{rr}</b> (지지평균 기준 · 현재가 기준 {rrc}) · <a href=\"../../methodology/#levels\">산식 보기</a>",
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
        "title": "{label} {grade}등급 {score}점 · 지지·저항·이탈 참고선 | Stocktier Global",
        "desc": "{base} {label} 정량 스코어 {grade}등급 {score}점. 지지 참고대 {sup}, 상단 저항 {res}, 하방 이탈 {exit}, 1차 손익비 {rr}. {pts}",
        "pts_kr": "추세·거래량·가치 핵심 포인트와 v8 TrendFlow 95:5 통합 점수 요약.", "pts_other": "추세·거래량·가치 핵심 포인트와 v8 TrendFlow 95:5 통합 점수 요약.",
        "og_alt": "Stocktier Global 스코어카드",
    },
    "en": {
        "nav_board": "Tier board", "nav_guides": "Guides", "nav_methodology": "Methodology", "nav_glossary": "Glossary", "nav_about": "About",
        "anchor_home": "Stocktier Global home", "anchor_menu": "Site menu",
        "foot_disc": "Reference figures are quantitative calculations from public market data, not investment advice or a recommendation. Final decisions and responsibility rest with the investor.",
        "h_levels": "Support · Resistance · Exit", "lv_support": "Support zone", "lv_resistance": "Resistance line", "lv_exit": "Downside exit line",
        "lv_avg": "Avg {v}", "sub_res": "{basis} · vs current price {pct}", "sub_exit": "vs current price {pct}{capped}",
        "capped": " · exit-distance cap applied", "rr_word": "Initial R/R",
        "note": "Vs support-zone average <b>{avg}</b>: resistance {res}, exit {exit} · vs current price: resistance {rc}, exit {ec} · Initial R/R <b>{rr}</b> (from support average · from close {rrc}) · <a href=\"../../methodology/#en-levels\">formula</a>",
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
        "title": "{label} {grade} tier, {score} pts · Support · Resistance · Exit | Stocktier Global",
        "desc": "{name} ({ticker}) scored {grade} tier, {score} pts on the {date} close. Support zone {sup}, resistance {res}, downside exit {exit}, risk/reward {rr}. Key trend, volume & flow and valuation points.",
        "pts_kr": "Key trend, volume & flow and valuation points, with v8 TrendFlow 95:5 unified scores.", "pts_other": "Key trend, volume & flow and valuation points, with v8 TrendFlow 95:5 unified scores.",
        "og_alt": "Stocktier Global scorecard",
    },
    "ja": {
        "nav_board": "ティアボード", "nav_guides": "ガイド", "nav_methodology": "方法論", "nav_glossary": "用語集", "nav_about": "紹介",
        "anchor_home": "Stocktier Global ホーム", "anchor_menu": "サイトメニュー",
        "foot_disc": "本ページは公開相場に基づく定量的な計算の参考値であり、売買推奨・投資助言ではありません。最終判断と責任は投資家ご本人にあります。",
        "h_levels": "サポート・レジスタンス・離脱参考線", "lv_support": "サポート参考帯", "lv_resistance": "上値抵抗参考線", "lv_exit": "下値離脱参考線",
        "lv_avg": "平均 {v}", "sub_res": "{basis} · 現在値比 {pct}", "sub_exit": "現在値比 {pct}{capped}",
        "capped": " · 離脱幅上限適用", "rr_word": "一次リスクリワード",
        "note": "サポート参考帯平均 <b>{avg}</b> 比：レジスタンス {res}・離脱 {exit} · 現在値比：レジスタンス {rc}・離脱 {ec} · 一次リスクリワード <b>{rr}</b>（サポート平均基準 · 現在値基準 {rrc}）· <a href=\"../../methodology/#en-levels\">算式</a>",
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
        "title": "{label} {grade}評価 {score}点 · サポート・レジスタンス・離脱参考線 | Stocktier Global",
        "desc": "{base} {label} の定量スコア {grade}評価 {score}点。サポート参考帯 {sup}、上値抵抗 {res}、下値離脱 {exit}、一次リスクリワード {rr}。トレンド・需給・バリュエーションの主要ポイントと5軸スコア要約。",
        "pts_kr": "トレンド・出来高・バリュエーションの主要ポイントと v8 TrendFlow 95:5 統合スコア要約。", "pts_other": "トレンド・出来高・バリュエーションの主要ポイントと v8 TrendFlow 95:5 統合スコア要約。",
        "og_alt": "Stocktier Global スコアカード",
    },
    "zh": {
        "nav_board": "分级看板", "nav_guides": "研究指南", "nav_methodology": "计算方法", "nav_glossary": "指标词典", "nav_about": "关于",
        "anchor_home": "Stocktier Global 首页", "anchor_menu": "网站菜单",
        "foot_disc": "本页面为基于公开行情的量化计算参考值，不构成买卖推荐或投资建议。最终判断与责任由投资者本人承担。",
        "h_levels": "支撑 · 阻力 · 离场参考线", "lv_support": "支撑参考区", "lv_resistance": "上方阻力参考线", "lv_exit": "下行离场参考线",
        "lv_avg": "均值 {v}", "sub_res": "{basis} · 较现价 {pct}", "sub_exit": "较现价 {pct}{capped}",
        "capped": " · 已适用离场幅度上限", "rr_word": "初级盈亏比",
        "note": "较支撑参考区均值 <b>{avg}</b>：阻力 {res}·离场 {exit} · 较现价：阻力 {rc}·离场 {ec} · 初级盈亏比 <b>{rr}</b>（按支撑均值 · 按现价 {rrc}）· <a href=\"../../methodology/#en-levels\">查看公式</a>",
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
        "title": "{label} {grade}级 {score}分 · 支撑·阻力·离场参考线 | Stocktier Global",
        "desc": "{base} {label} 量化评分 {grade}级 {score}分。支撑参考区 {sup}，上方阻力 {res}，下行离场 {exit}，初级盈亏比 {rr}。趋势·资金·估值核心看点与五轴评分摘要。",
        "pts_kr": "趋势·成交量·估值核心看点与 v8 TrendFlow 95:5 综合评分摘要。", "pts_other": "趋势·成交量·估值核心看点与 v8 TrendFlow 95:5 综合评分摘要。",
        "og_alt": "Stocktier Global 评分卡",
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
    "k3": ("스톡티어에서 주목할 점", "What to watch in the Stocktier score", "Stocktier スコアで注目する点", "在 Stocktier 评分中关注什么"),
    "note": ("12월 기준 편집 해설 — 기업의 정성적 배경 설명이며 투자 자문이 아닙니다.",
             "Editorial context as of December 2026 — qualitative company background, not investment advice.",
             "2026年12月時点の編集解説 — 企業の定性的な背景説明であり投資助言ではありません。",
             "2026年12月编辑背景 — 公司定性背景介绍，不构成投资建议。"),
}


def profile_html(s, mk):
    """종목 상세의 고유 기업·산업 해설 섹션. 프로필이 없으면 빈 문자열."""
    p = COMPANY_PROFILES.get(s.get("ticker"))
    if not p:
        return ""
    def spans(key, attr="data-lang"):
        out = []
        for i, lg in enumerate(LANGS4):
            val = p.get(f"{key}_{lg}") or p.get(f"{key}_en") or ""
            if lg == "zh":
                val = z(val, mk)
            out.append(f'<span {attr}="{lg}">{e(val)}</span>')
        return "".join(out)
    def heading(key):
        return "".join(f'<span data-lang="{lg}">{e(z(PROFILE_UI[key][i], mk))}</span>' for i, lg in enumerate(LANGS4))
    rows = "".join(
        f'<div class="profile-row"><span class="pr-k">{heading(rk)}</span><p class="pr-t">{spans(ck)}</p></div>'
        for rk, ck in (("k1", "biz"), ("k2", "ctx"), ("k3", "watch")))
    return (f'<h2 id="company-context">{heading("h")}</h2>\n  <div class="profile-box">{rows}</div>\n'
            f'  <p class="quiet" style="font-size:12px;margin-top:8px">{heading("note")}</p>')
GUIDE_TITLES_ZH = {"methodology": "计算方法", "glossary": "指标词典", "about": "关于", "contact": "联系我们", "privacy": "隐私政策", "terms": "服务条款", "disclaimer": "投资提示·免责声明"}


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


def header_html(prefix, active=None):
    def nav(slug, href):
        cur = ' aria-current="page"' if active == slug else ""
        spans = "".join(f'<span data-lang="{lg}">{e(ui("KR", lg)["nav_" + slug])}</span>' for lg in LANGS4)
        return f'<a href="{href}"{cur}>{spans}</a>'
    tr_cur = ' aria-current="page"' if active == "track-record" else ""
    tr_link = (f'<a href="{prefix}track-record/" class="has-id tr-live"{tr_cur}>{_track_record_spans()}'
               f'<span class="tr-live-badge" aria-hidden="true"><i></i>LIVE</span></a>')
    return f'''<header class="site-head">
  <div class="wrap head-row">
    <a class="brand" href="{prefix}index.html" aria-label="Stocktier Global 홈" data-aria-ko="Stocktier Global 홈" data-aria-en="Stocktier Global home">
      {BRAND_MARK}
      <span class="brand-text"><span class="wordmark"><span class="wm-main">STOCKTIER</span><span class="wm-global">GLOBAL</span></span><span class="site-url">stocktierglobal.com</span></span>
    </a>
    <nav class="site-nav" aria-label="Site menu" data-aria-ko="사이트 메뉴" data-aria-en="Site menu">
      {nav("board", prefix + "index.html")}
      {tr_link}
      {nav("guides", prefix + "guides/")}
      {nav("methodology", prefix + "methodology/")}
      {nav("glossary", prefix + "glossary/")}
      {nav("about", prefix + "about/")}
      {contact_link(prefix)}
    </nav>
    <div class="lang-switch" role="group" aria-label="Language">
      <button type="button" data-set-lang="en" aria-pressed="true">EN</button>
      <button type="button" data-set-lang="ko" aria-pressed="false">KO</button>
      <button type="button" data-set-lang="ja" aria-pressed="false">JA</button>
      <button type="button" data-set-lang="zh" aria-pressed="false">ZH</button>
      <button type="button" class="hant-btn" data-set-hant="1" aria-pressed="false" title="繁體中文">繁</button>
      <button type="button" data-set-lang="id" aria-pressed="false">ID</button>
    </div>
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
    nav += '<span class="dot">·</span><a href="https://x.com/Stocktierglobal" target="_blank" rel="noopener noreferrer">𝕏 @Stocktierglobal</a>'
    discs = "".join(f'<span data-lang="{lg}">{e(UI[lg]["foot_disc"])}</span>' for lg in LANGS4)
    return f'''<footer class="site-foot">
  <div class="wrap">
    <nav class="foot-nav" aria-label="Footer">
      {nav}
    </nav>
    <p class="foot-disc">{discs}</p>
    <div class="foot-copy"><span>© 2026 Stocktier Global · stocktierglobal.com</span></div>
  </div>
</footer>'''


def levels_html(s, mk):
    lv = s["levels"]
    cur = s["currency"]
    sup_avg_plain = {lg: price_l(lv["support_avg"], cur, lg) for lg in LANGS4}
    sup_avg = price_4(lv["support_avg"], cur)
    sup_single = round(float(lv["support_min"])) == round(float(lv["support_max"]))
    if sup_single:
        rng = {lg: price_l(lv["support_min"], cur, lg) for lg in LANGS4}
    else:
        rng = {lg: f'{price_l(lv["support_min"], cur, lg)} ~ {price_l(lv["support_max"], cur, lg)}' for lg in LANGS4}
    res = price_4(lv["resistance"], cur)
    ex = price_4(lv["exit"], cur)
    pct_res_sup = fmt_pct(lv.get("pct_to_resistance_from_support"))
    pct_ex_sup = fmt_pct(lv.get("pct_to_exit_from_support"))
    pct_res_close = fmt_pct(lv.get("pct_to_resistance_from_close"))
    pct_ex_close = fmt_pct(lv.get("pct_to_exit_from_close"))
    rr = lv.get("risk_reward")
    rr_txt = f"{float(rr):.2f}" if rr is not None else "-"
    rrc = lv.get("risk_reward_from_close")
    rrc_txt = f"{float(rrc):.2f}" if rrc is not None else "-"
    basis = {"ko": lv.get("support_basis") or "", "en": lv.get("support_basis_en") or lv.get("support_basis") or "",
             "ja": lv.get("support_basis_ja") or lv.get("support_basis_en") or "", "zh": z(lv.get("support_basis_zh") or lv.get("support_basis_en") or "", mk)}
    resb = {"ko": lv.get("resistance_basis") or "", "en": lv.get("resistance_basis_en") or lv.get("resistance_basis") or "",
            "ja": lv.get("resistance_basis_ja") or lv.get("resistance_basis_en") or "", "zh": z(lv.get("resistance_basis_zh") or lv.get("resistance_basis_en") or "", mk)}
    capped = " · 이탈폭 상한 적용" if lv.get("exit_capped") else ""
    note_ja = ui(mk, "ja")["note"].format(avg=e(sup_avg_plain["ja"]), res=pct_res_sup, exit=pct_ex_sup, rc=pct_res_close, ec=pct_ex_close, rr=e(rr_txt), rrc=e(rrc_txt))
    note_zh = ui(mk, "zh")["note"].format(avg=e(sup_avg_plain["zh"]), res=pct_res_sup, exit=pct_ex_sup, rc=pct_res_close, ec=pct_ex_close, rr=e(rr_txt), rrc=e(rrc_txt))
    note_ko = UI["ko"]["note"].format(avg=e(sup_avg_plain["ko"]), res=pct_res_sup, exit=pct_ex_sup, rc=pct_res_close, ec=pct_ex_close, rr=e(rr_txt), rrc=e(rrc_txt))
    note_en = UI["en"]["note"].format(avg=e(fmt_price_en(lv["support_avg"], cur)), res=pct_res_sup, exit=pct_ex_sup, rc=pct_res_close, ec=pct_ex_close, rr=e(rr_txt), rrc=e(rrc_txt))
    uz = ui(mk, "zh")
    return f'''<div class="levels" aria-label="Reference price levels">
        <div class="lv-card sup">
          <div class="lv-k"><span data-lang="ko">{UI["ko"]["lv_support"]}</span><span data-lang="en">{UI["en"]["lv_support"]}</span><span data-lang="ja">{UI["ja"]["lv_support"]}</span><span data-lang="zh">{uz["lv_support"]}</span></div>
          <div class="lv-v">{sup_avg}</div>
          <div class="lv-s"><span data-lang="ko">{e(rng["ko"])} · {e(basis["ko"])}</span><span data-lang="en">{e(rng["en"])} · {e(basis["en"])}</span><span data-lang="ja">{e(rng["ja"])} · {e(basis["ja"])}</span><span data-lang="zh">{e(rng["zh"])} · {e(basis["zh"])}</span></div>
        </div>
        <div class="lv-card res">
          <div class="lv-k"><span data-lang="ko">{UI["ko"]["lv_resistance"]}</span><span data-lang="en">{UI["en"]["lv_resistance"]}</span><span data-lang="ja">{UI["ja"]["lv_resistance"]}</span><span data-lang="zh">{uz["lv_resistance"]}</span></div>
          <div class="lv-v">{res}</div>
          <div class="lv-s"><span data-lang="ko">{e(resb["ko"])} · 현재가 대비 {pct_res_close}</span><span data-lang="en">{e(resb["en"])} · vs current price {pct_res_close}</span><span data-lang="ja">{e(resb["ja"])} · 現在値比 {pct_res_close}</span><span data-lang="zh">{e(resb["zh"])} · {z("较现价", mk)} {pct_res_close}</span></div>
        </div>
        <div class="lv-card exit">
          <div class="lv-k"><span data-lang="ko">{UI["ko"]["lv_exit"]}</span><span data-lang="en">{UI["en"]["lv_exit"]}</span><span data-lang="ja">{UI["ja"]["lv_exit"]}</span><span data-lang="zh">{uz["lv_exit"]}</span></div>
          <div class="lv-v">{ex}</div>
          <div class="lv-s"><span data-lang="ko">현재가 대비 {pct_ex_close}{capped}</span><span data-lang="en">vs current price {pct_ex_close}</span><span data-lang="ja">現在値比 {pct_ex_close}</span><span data-lang="zh">{z("较现价", mk)} {pct_ex_close}</span></div>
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
            f'<span class="pt-text" data-lang="ko">{e(ko.get("text", ""))}</span><span class="pt-text" data-lang="en">{e(en.get("text", ""))}</span>'
            f'<span class="pt-text" data-lang="ja">{e(ja.get("text", ""))}</span><span class="pt-text" data-lang="zh">{e(z(zh.get("text", ""), mk))}</span>'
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
        "ko": s.get("industry") or s.get("sector") or "",
        "en": s.get("industry_en") or s.get("sector_en") or s.get("sector") or "",
        "ja": s.get("industry_ja") or s.get("industry_en") or "",
        "zh": z(s.get("industry_zh") or s.get("industry_en") or "", mk),
    }
    uz = ui(mk, "zh")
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
    title = {lg: ui(mk, lg)["title"].format(label=label[lg], grade=grade, score=score) for lg in LANGS4}
    sup_txt = {lg: price_l(s["levels"]["support_avg"], cur, lg) for lg in LANGS4}
    res_txt = {lg: price_l(s["levels"]["resistance"], cur, lg) for lg in LANGS4}
    exit_txt = {lg: price_l(s["levels"]["exit"], cur, lg) for lg in LANGS4}
    rr = s["levels"].get("risk_reward")
    desc = {
        "ko": UI["ko"]["desc"].format(base=base_label["ko"], label=label["ko"], grade=grade, score=score, sup=sup_txt["ko"], res=res_txt["ko"], exit=exit_txt["ko"], rr=rr, pts=(UI["ko"]["pts_kr"] if mk == "KR" else UI["ko"]["pts_other"])),
        "en": UI["en"]["desc"].format(name=nm["en"], ticker=ticker, grade=grade, score=score, date=base_date, sup=fmt_price_en(s["levels"]["support_avg"], cur), res=fmt_price_en(s["levels"]["resistance"], cur), exit=fmt_price_en(s["levels"]["exit"], cur), rr=rr),
        "ja": UI["ja"]["desc"].format(base=base_label["ja"], label=label["ja"], grade=grade, score=score, sup=sup_txt["ja"], res=res_txt["ja"], exit=exit_txt["ja"], rr=rr),
        "zh": uz["desc"].format(base=base_label["zh"], label=label["zh"], grade=grade, score=score, sup=sup_txt["zh"], res=res_txt["zh"], exit=exit_txt["zh"], rr=rr),
    }
    for lg in LANGS4:
        if len(desc[lg]) > 300:
            desc[lg] = desc[lg][:297] + "…"
    canonical = f"{DOMAIN}/{dir_}/{ticker}/"
    # OG/Twitter — 시장 언어 우선: KR=한국어, JP=日本語, HK=繁體中文, TW=中文, 그 외=영어
    og_lang = {"KR": "ko", "JP": "ja", "HK": "zh", "TW": "zh"}.get(mk, "en")
    og_title = title[og_lang]
    og_desc = desc[og_lang]
    og_locale = {"ko": "ko_KR", "ja": "ja_JP", "zh": ("zh_HK" if mk == "HK" else "zh_CN")}.get(og_lang, "en_US")
    og_alts = [x for x in ("en_US", "ko_KR", "ja_JP", "zh_CN") if not x.startswith(og_locale.split("_")[0])][:3]
    og_image = DOMAIN + "/og-cover.png"
    og_image_alt = f'{nm[og_lang]} ({ticker}) {grade} · {score} — {ui(mk, og_lang)["og_alt"]}'
    ld = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "name": title["ko"],
        "description": desc["ko"],
        "url": canonical,
        "inLanguage": ["ko", "en", "ja", "zh"],
        "dateModified": base_date,
        "isPartOf": {"@type": "WebSite", "name": "Stocktier Global", "url": DOMAIN + "/"},
        "about": {"@type": "Thing", "name": f'{nm["ko"]} ({ticker})'},
    }
    bc = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Stocktier Global", "item": DOMAIN + "/"},
            {"@type": "ListItem", "position": 2, "name": f'{market_l["ko"]} ({mk})', "item": f"{DOMAIN}/?market={dir_}"},
            {"@type": "ListItem", "position": 3, "name": f'{nm["ko"]} ({ticker})', "item": canonical},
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
    quiet = sp_raw({lg: ui(mk, lg)["quiet"].format(date=base_date) for lg in LANGS4})

    html_doc = f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#090A0D">
{GA4_BLOCK}
{ADSENSE_BLOCK}
<title data-ko="{e(title["ko"])}" data-en="{e(title["en"])}" data-ja="{e(title["ja"])}" data-zh="{e(title["zh"])}">{e(title["ko"])}</title>
<meta name="description" content="{e(desc["ko"])}" data-ko="{e(desc["ko"])}" data-en="{e(desc["en"])}" data-ja="{e(desc["ja"])}" data-zh="{e(desc["zh"])}">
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
{FAVICON}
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
    <a href="{board_url}">{sp({lg: f"{market_l[lg]} " + ("티어보드" if lg == "ko" else ("tier board" if lg == "en" else ("ティアボード" if lg == "ja" else "看板"))) for lg in LANGS4})}</a><span aria-hidden="true">/</span>
    {sp(nm)}
  </nav>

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
    </div>
    <div class="grade-box" aria-label="Quant tier and score">
      <span class="grade lg {e(grade)}">{e(grade)}</span>
      <span class="score">{e(score)}<small>/100</small></span>
      <span class="theme">{sp(theme)}</span>
    </div>
  </section>

  <h2>{h2({"ko": "지지 · 저항 · 이탈 참고선", "en": "Support · Resistance · Exit", "ja": "サポート・レジスタンス・離脱参考線", "zh": z("支撑 · 阻力 · 离场参考线", mk)})}</h2>
  {levels_html(s, mk)}

  <h2>{h2({lg: hd[lg]["h_breakdown"] for lg in LANGS4})}</h2>
  {breakdown_html(s, mk)}
  {notices_html(s, mk)}

  <h2>{h2({lg: hd[lg]["h_points"] for lg in LANGS4})}</h2>
  {points_html(s, mk)}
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

  <p class="quiet" style="font-size:12.5px;margin-top:22px">{quiet}</p>
</main>
{footer_html("../../")}
</body>
</html>
'''
    return {
        "html": html_doc,
        "canonical": canonical,
        "title": title["ko"],
        "description": desc["ko"],
        "path": os.path.join(SITE, dir_, ticker, "index.html"),
        "url": canonical,
    }


def build_sitemap(pages, guide_urls=None):
    """홈 1 + 가이드/정책 7 + Guides 허브·아티클 + 종목 N(동적) URL."""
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
    for gu in (guide_urls or []):
        entries.append((gu, home_lastmod, "monthly", "0.8" if gu.endswith("/guides/") else "0.75"))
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

    # 심층 가이드 허브(/guides/) + 아티클 페이지 생성
    import build_guides
    guide_res = build_guides.build()
    guide_urls = [guide_res["hub"]["url"]] + [a["url"] for a in guide_res["articles"]]

    for pg in pages:
        os.makedirs(os.path.dirname(pg["path"]), exist_ok=True)
        with open(pg["path"], "w", encoding="utf-8") as f:
            f.write(pg["html"])

    sitemap_xml, sitemap_urls = build_sitemap(pages, guide_urls)
    with open(os.path.join(SITE, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap_xml)
    robots = "User-agent: *\nAllow: /\n\nSitemap: https://stocktierglobal.com/sitemap.xml\n"
    with open(os.path.join(SITE, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(robots)
    with open(os.path.join(SITE, "ads.txt"), "w", encoding="utf-8") as f:
        f.write(ADS_TXT_BLOCK)

    print(f"  SEO: 종목 페이지 {len(pages)}개 (" + " · ".join(f"{mk} {counts.get(mk, 0)}" for mk in order if mk in counts) + f") · guides {len(guide_urls)} URL · sitemap {len(sitemap_urls)} URL · robots.txt · ads.txt")
    ok, checks = validate_site(data, pages, sitemap_urls, guide_res)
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


def validate_site(data, pages, sitemap_urls, guide_res=None):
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
        if not (c.has_ko and c.has_en and c.has_ja and c.has_zh) or "data-lang" not in txt:
            bad_body.append(p["url"])
        if "/jp/" in p["url"] and ("TrendFlow" not in txt or "サポート参考帯" not in txt):
            bad_ja.append(p["url"])
        if "/hk/" in p["url"] and ("支撐參考區" not in txt or "TrendFlow" not in txt):
            bad_hant.append(p["url"])
        if not any(t == "link" and a == "href" and v == "/manifest.webmanifest" for t, a, v in c.links):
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
    add("한·영·일·중 정적 본문(JS 없이 읽힘)", not bad_body, f"{len(pages) - len(bad_body)}/{len(pages)} 완비 (ko·en·ja·zh data-lang)")
    add("일본(/jp/) 페이지 일본어 본문 · 홍콩(/hk/) 페이지 번체(繁體) 본문", not bad_ja and not bad_hant,
        f"JP 일본어 본문 {len([p for p in pages if '/jp/' in p['url']]) - len(bad_ja)}/{len([p for p in pages if '/jp/' in p['url']])} · "
        f"HK 번체 본문 {len([p for p in pages if '/hk/' in p['url']]) - len(bad_hant)}/{len([p for p in pages if '/hk/' in p['url']])}"
        + (f" · 이상 {bad_ja[:2] + bad_hant[:2]}" if (bad_ja or bad_hant) else ""))
    add("메인 앱 CTA 링크", not bad_cta, f"{len(pages) - len(bad_cta)}/{len(pages)} 포함")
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
        if not has_single_ga4(txt):
            bad_ga_guides.append(slug)
        if not has_single_adsense(txt):
            bad_ads_guides.append(slug)
        metas = {m.get("name"): (m.get("content") or "") for m in c.metas if m.get("name")}
        lang4 = all(f'data-set-lang="{lg}"' in txt for lg in ("ko", "en", "ja", "zh", "id"))
        if not (c.titles and metas.get("description") and c.has_ko and c.has_en and c.has_ja and c.has_zh and lang4 and f"https://stocktierglobal.com/{slug}/" in txt):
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
            expected = [DOMAIN + "/"] + [f"{DOMAIN}/{slug}/" for slug in GUIDE_SLUGS] + [CHARTTIER_URL] + [TRACK_RECORD_URL] + guide_urls + [p["canonical"] for p in pages]
            missing = [u for u in expected if u not in locs]
            missing_files = [u for u in locs if not os.path.exists(_url_to_file(u))]
            sm_ok = len(locs) == len(expected) and not missing and not missing_files and len(set(locs)) == len(locs)
            sm_detail = f"{len(locs)} URL (홈 1 + 가이드 {len(GUIDE_SLUGS)} + ChartTier 1 + Track Record 1 + Guides {len(guide_urls)} + 종목 {len(pages)})" + \
                        (f" · 누락 {len(missing)}" if missing else "") + \
                        (f" · 파일 없음 {missing_files[:3]}" if missing_files else "")
        except Exception as ex:  # noqa
            sm_detail = f"파싱 오류: {ex}"
    add(f"sitemap.xml ({1 + len(GUIDE_SLUGS) + 1 + 1 + len(guide_urls) + len(pages)} URL · 파일 존재)", sm_ok, sm_detail)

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
            missing_icons = [ic.get("src") for ic in icons if ic.get("src") and not os.path.exists(os.path.join(SITE, ic["src"].lstrip("/")))]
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
             and '<link rel="manifest" href="/manifest.webmanifest">' not in open(os.path.join(SITE, slug, "index.html"), encoding="utf-8").read()]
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
        ct_mf = any(t == "link" and a == "href" and v == "/manifest.webmanifest" for t, a, v in ct_c.links)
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
        tr_mf = any(t == "link" and a == "href" and v == "/manifest.webmanifest" for t, a, v in tr_c.links)
        tr_nav = 'href="../track-record/"' in tr_txt and "data-lang=\"id\">Rekam Jejak" in tr_txt
        tr_ok = bool(tr_canon == TRACK_RECORD_URL and tr_metas.get("og:url") == TRACK_RECORD_URL
                     and tr_mf and has_single_ga4(tr_txt) and has_single_adsense(tr_txt) and tr_nav
                     and all((f'data-set-lang="{lg}"' in tr_txt) for lg in ("ko", "en", "ja", "zh", "id")))
        tr_detail = (f"{os.path.getsize(tr_path) / 1024:.0f} KB · canonical/OG {tr_canon == TRACK_RECORD_URL} · manifest {tr_mf} · "
                     f"GA4 {has_single_ga4(tr_txt)} · AdSense {has_single_adsense(tr_txt)} · 상단 메뉴 링크 {tr_nav}")
    add("Track Record 페이지 /track-record/ (canonical·OG·manifest·GA4·AdSense·메뉴 링크)", tr_ok, tr_detail)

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
        gmf = any(t == "link" and a == "href" and v == "/manifest.webmanifest" for t, a, v in gc.links)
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
            em = re.search(r'<article class="guide-body guide-en" data-lang="en">(.*?)</article>', gt, re.S)
            km = re.search(r'<article class="guide-body guide-ko" data-lang="ko">(.*?)</article>', gt, re.S)
            for label, body in (("en", em.group(1) if em else ""), ("ko", km.group(1) if km else "")):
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
    # 시장 국기: Windows PC 에서 깨지는 국기 이모지 대신 10개 시장 전부 인라인 SVG(flag-ic) 로 그린다
    flag_emojis = re.findall(r"[\U0001F1E6-\U0001F1FF]{2}", site_txt)
    flag_mkts = [k for k in (all_mk | {"US", "KR", "JP", "HK", "TW", "IN", "CA", "AU", "EU", "ID"}) if ("    " + k + ": '<svg class=\"flag-ic\"") in site_txt]
    flag_ok = bool("flag-ic" in site_txt and "cf-country" in site_txt and not flag_emojis and len(flag_mkts) >= 10)
    add("시장 국기 SVG 아이콘 10종 · 자동 시장 선택 메타(cf-country) · 국기 이모지 0", flag_ok,
        f"flag-ic {site_txt.count('flag-ic')}개 · 시장별 SVG {len(flag_mkts)}종 · 국기 이모지 {len(flag_emojis)}개 · cf-country {'OK' if 'cf-country' in site_txt else '없음'}")
    site_pwa = ('<link rel="manifest" href="/manifest.webmanifest">' in site_txt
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
    return ok_all, checks


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else None)
