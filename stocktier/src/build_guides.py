#!/usr/bin/env python3
"""StockTier Global — /guides/ 에디토리얼 가이드 허브 & 심층 아티클 빌더.

stocktier/site/guides/index.html (허브) 와
stocktier/site/guides/{slug}/index.html (심층 가이드 아티클 10편+) 을 생성한다.

- 본문: 영어(en) 기본 전체 본문 + 한국어(ko) 전체 본문을 data-lang 으로 내장.
  일본어·중국어·인도네시아어 선택 시에는 영어 본문을 그대로 보여 주고(안내 문구 1줄),
  제목·설명 메타는 ja/zh 로도 제공한다.
- 헤더·푸터·GA4·AdSense·manifest·브랜드 마크는 build_seo 의 공통 함수를 그대로 사용한다.
- build_seo.build() 가 이 모듈의 build() 를 호출해 페이지를 만들고 sitemap·검증에 반영한다.
"""
from __future__ import annotations

import html
import json
import os

from adsense import ADSENSE_BLOCK
from ga4 import GA4_BLOCK

from guides_content_a import GUIDES_A
from guides_content_b import GUIDES_B

GUIDES = GUIDES_A + GUIDES_B
LANGS4 = ("ko", "en", "ja", "zh")
GUIDE_UPDATED = "2026-12-29"
THEME_EARLY = ("<script>(function(){try{var t=localStorage.getItem('stg_theme');"
               "var d=document.documentElement.getAttribute('data-theme-default')||'light';"
               "document.documentElement.setAttribute('data-theme',(t==='light'||t==='dark')?t:d);}catch(e){}})();</script>")

FALLBACK_NOTE = {
    "ja": "このガイドの全文は英語で表示されています（韓国語版は KO ボタンで切替）。",
    "zh": "本指南全文以英文显示（韩语版可通过 KO 按钮切换）。",
    "id": "Teks lengkap panduan ini ditampilkan dalam bahasa Inggris (versi Korea tersedia lewat tombol KO).",
}
GUIDE_UI = {
    "ko": {"hub": "가이드", "crumb_hub": "가이드", "read": "읽는 시간", "min": "분", "updated": "최신 업데이트",
           "related": "함께 보면 좋은 가이드", "all": "전체 가이드 보기", "hub_title": "StockTier Global 심층 가이드",
           "method": "산출 방법론", "track": "공개 검증 기록", "disclaimer": "이 가이드는 공개 시세 기반 정량 계산과 검증 방법을 설명하는 교육·정보 목적의 자료이며 매매 추천·투자 자문이 아닙니다.",
           "other_guides": "다른 가이드", "start": "스코어 읽기의 시작"},
    "en": {"hub": "Guides", "crumb_hub": "Guides", "read": "Read time", "min": "min", "updated": "Last updated",
           "related": "Related guides", "all": "All guides", "hub_title": "StockTier Global In-Depth Guides",
           "method": "Methodology", "track": "Public Track Record", "disclaimer": "This guide explains the quantitative calculation and validation behind StockTier Global for educational and informational purposes. It is not investment advice or a recommendation to buy or sell any security.",
           "other_guides": "More guides", "start": "Start here"},
    "ja": {"hub": "ガイド", "crumb_hub": "ガイド", "read": "読了時間", "min": "分", "updated": "最終更新",
           "related": "関連ガイド", "all": "すべてのガイド", "hub_title": "StockTier Global 詳細ガイド",
           "method": "算出方法", "track": "公開実績", "disclaimer": "本ガイドは StockTier Global の定量的な算出・検証方法を説明する教育・情報目的の資料であり、売買推奨・投資助言ではありません。",
           "other_guides": "他のガイド", "start": "はじめに"},
    "zh": {"hub": "研究指南", "crumb_hub": "研究指南", "read": "阅读时间", "min": "分钟", "updated": "最近更新",
           "related": "相关指南", "all": "全部指南", "hub_title": "StockTier Global 深度指南",
           "method": "计算方法", "track": "公开成绩单", "disclaimer": "本指南用于说明 StockTier Global 的量化计算方法与验证过程，仅供教育与信息参考，不构成买卖推荐或投资建议。",
           "other_guides": "其他指南", "start": "从这里开始"},
}


def esc(v):
    return html.escape(str(v if v is not None else ""), quote=True)


CATEGORY_KO = {
    "Evidence": "검증 근거", "Markets": "시장", "Method": "방법론", "Price levels": "가격 레벨",
    "Score engine": "점수 엔진", "Tier basics": "등급 기초", "Valuation": "밸류에이션",
}


def _cat_span(cat):
    """가이드 카테고리 라벨 — 한국어 페이지에 영문(TIER BASICS 등)이 남지 않게 4개 언어 스팬."""
    return "".join(f'<span data-lang="{lg}">{esc(CATEGORY_KO.get(cat, cat) if lg == "ko" else cat)}</span>' for lg in LANGS4)


def _min_span(n):
    """읽는 시간 — ko '8분' / 그 외 '8 min'."""
    return "".join(f'<span data-lang="{lg}">{esc(str(n) + ("분" if lg == "ko" else " min"))}</span>' for lg in LANGS4)


def _title_span(g, field, sep=""):
    """ko/en/ja/zh 스팬 (ja·zh 는 콘텐츠가 없으면 en 값 사용)."""
    out = []
    for lg in LANGS4:
        val = g.get(f"{field}_{lg}") or g.get(f"{field}_en")
        out.append(f'<span data-lang="{lg}">{esc(val)}</span>')
    return sep.join(out)


def _jsonld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"


GUIDE_CSS = """<style>
/* Guide pages: the article body exists in full in English + Korean. Japanese, Chinese and Indonesian
   show the English body (with a one-line localized notice) instead of an empty page. */
html[lang="ja"] .guide-en[data-lang="en"],
html[lang="zh"] .guide-en[data-lang="en"],
html[lang="id"] .guide-en[data-lang="en"] { display: block !important; }
html[lang="ja"] .g-note[data-lang="ja"],
html[lang="zh"] .g-note[data-lang="zh"],
html[lang="id"] .g-note[data-lang="id"] { display: block; }
.g-note { display: none; margin: 0 0 14px; padding: 9px 12px; border-radius: 11px; border: 1px solid rgba(120,180,255,.28); background: rgba(96,165,250,.09); color: #C7DEFF; font-size: 13.5px; line-height: 1.5; }
.guide-body h2 { font-size: clamp(19px, 3vw, 24px); }
.guide-body h3 { color: var(--brand-text); }
.guide-body p, .guide-body li { font-size: 15.5px; line-height: 1.78; }
.guide-body ul, .guide-body ol { margin-bottom: 14px; }
.guide-body .callout { font-size: 15px; }
.guide-body blockquote { margin: 14px 0; padding: 10px 14px; border-left: 3px solid var(--brand); background: var(--panel); border-radius: 0 12px 12px 0; color: var(--text-2); font-size: 15.5px; }
.guide-body hr { margin: 26px 0; }
.guide-hub { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; margin-top: 16px; }
@media (max-width: 640px) { .guide-hub { grid-template-columns: 1fr; } }
.gcard { display: flex; flex-direction: column; gap: 6px; background: var(--panel); border: 1px solid var(--line); border-radius: 14px; padding: 15px 16px 14px; text-decoration: none; color: inherit; transition: border-color .12s, transform .08s; }
.gcard:hover { border-color: rgba(250, 204, 21, .55); text-decoration: none; transform: translateY(-1px); }
.gcard .g-eyebrow { font-size: 11px; font-weight: 800; letter-spacing: .12em; color: var(--brand-text); text-transform: uppercase; }
.gcard .g-title { font-size: 16.5px; font-weight: 900; line-height: 1.35; color: var(--text); }
.gcard .g-ex { font-size: 14px; color: var(--quiet); line-height: 1.6; }
.gcard .g-meta { margin-top: auto; font-size: 12.5px; color: var(--faint); }
.rel-guides { display: grid; gap: 8px; margin-top: 10px; }
.rel-guides a { display: block; background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 11px 13px; text-decoration: none; color: var(--text); font-weight: 800; font-size: 15px; line-height: 1.45; }
.rel-guides a:hover { border-color: rgba(250, 204, 21, .55); }
.rel-guides a small { display: block; margin-top: 2px; font-size: 12.5px; font-weight: 600; color: var(--faint); }
.profile-box { display: grid; gap: 8px; margin-top: 4px; }
.profile-row { background: var(--panel); border: 1px solid var(--line); border-radius: 13px; padding: 12px 14px; }
.profile-row .pr-k { display: block; font-size: 12px; font-weight: 800; letter-spacing: .08em; color: var(--brand-text); text-transform: uppercase; margin-bottom: 4px; }
.profile-row .pr-t { font-size: 15px; line-height: 1.68; color: var(--text-2); margin: 0; }
</style>"""


def _head(prefix, title_attrs, desc_attrs, canonical, og_type, og_title, og_desc, ld_objs, extra_meta=""):
    alts = ""
    if og_type == "article":
        alts = ('<meta property="og:locale" content="en_US">\n'
                '<meta property="og:locale:alternate" content="ko_KR">\n'
                '<meta property="og:locale:alternate" content="ja_JP">\n'
                '<meta property="og:locale:alternate" content="zh_CN">\n')
    meta_desc = (f'<meta name="description" content="{esc(desc_attrs["en"])}" data-ko="{esc(desc_attrs["ko"])}" '
                 f'data-en="{esc(desc_attrs["en"])}" data-ja="{esc(desc_attrs["ja"])}" data-zh="{esc(desc_attrs["zh"])}">')
    return f'''<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#F5F2EB">
{THEME_EARLY}
{GA4_BLOCK}
{ADSENSE_BLOCK}
<title data-ko="{esc(title_attrs["ko"])}" data-en="{esc(title_attrs["en"])}" data-ja="{esc(title_attrs["ja"])}" data-zh="{esc(title_attrs["zh"])}">{esc(title_attrs["en"])}</title>
{meta_desc}
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="StockTier Global">
<meta property="og:title" content="{esc(og_title)}">
<meta property="og:description" content="{esc(og_desc)}">
<meta property="og:url" content="{esc(canonical)}">
{extra_meta}{alts}<meta property="og:image" content="https://stocktierglobal.com/og-cover.png?v=20261230">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@Stocktierglobal">
<meta name="twitter:title" content="{esc(og_title)}">
<meta name="twitter:description" content="{esc(og_desc)}">
<meta name="twitter:image" content="https://stocktierglobal.com/og-cover.png?v=20261230">
<link rel="icon" href="/favicon.ico?v=2" sizes="any">
<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png?v=2">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png?v=2">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png?v=2">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png?v=2">
<link rel="manifest" href="/manifest.webmanifest?v=2">
<link rel="stylesheet" href="{prefix}assets/site.css">
<link rel="stylesheet" href="{prefix}assets/nav-drawer.css">
<script src="{prefix}assets/site.js" defer></script>
<script src="{prefix}assets/nav-drawer.js" data-root="{prefix}" data-surface="main" defer></script>
{GUIDE_CSS}
{''.join(_jsonld(o) for o in ld_objs)}
</head>'''


def _alt_meta(g):
    return (f'<meta property="article:published_time" content="{g.get("date", GUIDE_UPDATED)}">\n'
            f'<meta property="article:modified_time" content="{GUIDE_UPDATED}">\n')


def article_page(g, index):
    """개별 가이드 아티클 페이지 HTML."""
    import build_seo as bs

    slug = g["slug"]
    canonical = f"{bs.DOMAIN}/guides/{slug}/"
    title_attrs = {lg: f'{g.get("title_" + lg) or g["title_en"]} | StockTier Global' for lg in LANGS4}
    # 일본어·중국어 <title> 는 현지어 제목 + 사이트명
    desc_attrs = {lg: (g.get(f"desc_{lg}") or g["desc_en"]) for lg in LANGS4}
    ld_article = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": g["title_en"],
        "description": g["desc_en"],
        "inLanguage": ["en", "ko"],
        "datePublished": g.get("date", GUIDE_UPDATED),
        "dateModified": GUIDE_UPDATED,
        "author": {"@type": "Organization", "name": "StockTier Global", "url": bs.DOMAIN + "/about/"},
        "publisher": {"@type": "Organization", "name": "StockTier Global", "url": bs.DOMAIN + "/",
                      "logo": {"@type": "ImageObject", "url": bs.DOMAIN + "/favicon-512x512.png"}},
        "mainEntityOfPage": {"@type": "WebPage", "@id": canonical},
        "about": {"@type": "Thing", "name": g["topic_en"]},
        "isPartOf": {"@type": "CollectionPage", "name": "StockTier Global Guides", "url": bs.DOMAIN + "/guides/"},
    }
    ld_crumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "StockTier Global", "item": bs.DOMAIN + "/"},
            {"@type": "ListItem", "position": 2, "name": "Guides", "item": bs.DOMAIN + "/guides/"},
            {"@type": "ListItem", "position": 3, "name": g["title_en"], "item": canonical},
        ],
    }
    head = _head("../" if False else "../../", title_attrs, desc_attrs, canonical, "article",
                 g["title_en"], g["desc_en"], [ld_article, ld_crumb], _alt_meta(g))

    # 관련 가이드 (같은 카테고리 우선, 최대 3편)
    rel = [x for x in GUIDES if x["slug"] in (g.get("related") or [])][:3]
    if not rel:
        rel = [x for x in GUIDES if x["slug"] != slug][:3]
    rel_html = "".join(
        f'<a href="../{esc(x["slug"])}/"><span data-lang="en">{esc(x["title_en"])}</span>'
        f'<span data-lang="ko">{esc(x["title_ko"])}</span><span data-lang="ja">{esc(x["title_en"])}</span>'
        f'<span data-lang="zh">{esc(x["title_en"])}</span>'
        f'<small>{_cat_span(x["category_en"])} · {_min_span(x["read_min"])}</small></a>'
        for x in rel
    )
    ui = GUIDE_UI
    prev_g = GUIDES[(index - 1) % len(GUIDES)]
    next_g = GUIDES[(index + 1) % len(GUIDES)]

    body = f'''<!DOCTYPE html>
<html lang="en" data-theme="light" data-theme-default="light">
{head}
<body>
{bs.header_html("../../", "guides")}
<main class="wrap narrow">
  <nav class="crumb" aria-label="Breadcrumb">
    <a href="../../index.html">StockTier Global</a><span aria-hidden="true">/</span>
    <a href="../">{_title_span(g, "crumb_hub", "") if False else "".join(f'<span data-lang="{lg}">{esc(ui[lg]["hub"])}</span>' for lg in LANGS4)}</a><span aria-hidden="true">/</span>
    <span>{_title_span(g, "short", "")}</span>
  </nav>

  <div class="page-hero">
    <span class="eyebrow">{_cat_span(g["category_en"])}</span>
    <h1>{_title_span(g, "title")}</h1>
    <p class="lead">{_title_span(g, "desc")}</p>
    <div class="meta-line">
      <span><b>{"".join(f'<span data-lang="{lg}">{esc(ui[lg]["updated"])}</span>' for lg in LANGS4)}</b> {GUIDE_UPDATED}</span>
      <span><b>{"".join(f'<span data-lang="{lg}">{esc(ui[lg]["read"])}</span>' for lg in LANGS4)}</b> {g["read_min"]} {"".join(f'<span data-lang="{lg}">{esc(ui[lg]["min"])}</span>' for lg in LANGS4)}</span>
      <span class="mono">{_cat_span(g["category_en"])}</span>
    </div>
  </div>

  <p class="g-note" data-lang="ja">{esc(FALLBACK_NOTE["ja"])}</p>
  <p class="g-note" data-lang="zh">{esc(FALLBACK_NOTE["zh"])}</p>
  <p class="g-note" data-lang="id">{esc(FALLBACK_NOTE["id"])}</p>

  <article class="guide-body guide-en" data-lang="en">
{g["body_en"]}
  </article>
  <article class="guide-body guide-ko" data-lang="ko">
{g["body_ko"]}
  </article>

  <div class="callout" style="margin-top:22px">{''.join(f'<span data-lang="{lg}">{esc(ui[lg]["disclaimer"])}</span>' for lg in LANGS4)}</div>

  <h2>{''.join(f'<span data-lang="{lg}">{esc(ui[lg]["related"])}</span>' for lg in LANGS4)}</h2>
  <div class="rel-guides">{rel_html}</div>

  <div class="cta-box">
    <div class="btn-row">
      <a class="btn ghost" href="../">{''.join(f'<span data-lang="{lg}">{esc(ui[lg]["all"])}</span>' for lg in LANGS4)}</a>
      <a class="btn ghost" href="../../methodology/">{''.join(f'<span data-lang="{lg}">{esc(ui[lg]["method"])}</span>' for lg in LANGS4)}</a>
      <a class="btn ghost" href="../../track-record/">{''.join(f'<span data-lang="{lg}">{esc(ui[lg]["track"])}</span>' for lg in LANGS4)}</a>
    </div>
  </div>
  <p class="quiet" style="font-size:13.5px;margin-top:18px">
    <a href="../{esc(prev_g["slug"])}/">← {esc(prev_g["title_en"])}</a> · <a href="../{esc(next_g["slug"])}/">{esc(next_g["title_en"])} →</a>
  </p>
</main>
{bs.footer_html("../../")}
</body>
</html>
'''
    return {"slug": slug, "html": body, "path": os.path.join(bs.SITE, "guides", slug, "index.html"),
            "url": canonical, "title": title_attrs["en"], "description": desc_attrs["en"], "guide": g}


def hub_page():
    import build_seo as bs

    canonical = f"{bs.DOMAIN}/guides/"
    title_attrs = {
        "en": "In-Depth Guides to Quantitative Stock Scoring | StockTier Global",
        "ko": "스톡티어 정량 스코어 심층 가이드 | StockTier Global",
        "ja": "クオンツ株式スコアリング詳細ガイド | StockTier Global",
        "zh": "量化股票评分深度指南 | StockTier Global",
    }
    desc_attrs = {
        "en": "Editorial guides to StockTier Global's v8 TrendFlow 95:5 score: how to read S/A/B/C quant tiers, 200-day trend and volume features, ATR support bands, sector-relative valuation, out-of-sample testing and the public track record.",
        "ko": "스톡티어 글로벌 v8 TrendFlow 95:5 점수를 이해하기 위한 심층 가이드 모음 — S·A·B·C 등급 읽는 법, 200일선·거래량 피처, ATR 지지 밴드, 업종 상대 밸류에이션, 아웃오브샘플 검증, 공개 검증 기록 읽는 법.",
        "ja": "StockTier Global の v8 TrendFlow 95:5 スコアを理解するための詳細ガイド：S/A/B/C ティアの読み方、200日線と出来高、ATR サポート帯、業種相対バリュエーション、アウトオブサンプル検証、公開実績。",
        "zh": "解读 StockTier Global v8 TrendFlow 95:5 评分的深度指南：S/A/B/C 分级、200日均线与成交量、ATR 支撑区、行业相对估值、样本外检验与公开成绩单。",
    }
    ld_hub = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "StockTier Global In-Depth Guides",
        "description": desc_attrs["en"],
        "url": canonical,
        "inLanguage": ["en", "ko"],
        "isPartOf": {"@type": "WebSite", "name": "StockTier Global", "url": bs.DOMAIN + "/"},
        "hasPart": [{"@type": "Article", "headline": g["title_en"], "url": f"{bs.DOMAIN}/guides/{g['slug']}/"}
                    for g in GUIDES],
    }
    ld_crumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "StockTier Global", "item": bs.DOMAIN + "/"},
            {"@type": "ListItem", "position": 2, "name": "Guides", "item": canonical},
        ],
    }
    head = _head("../", title_attrs, desc_attrs, canonical, "website",
                 title_attrs["en"], desc_attrs["en"], [ld_hub, ld_crumb])
    ui = GUIDE_UI

    cards = []
    for i, g in enumerate(GUIDES, 1):
        cards.append(
            f'<a class="gcard" href="./{esc(g["slug"])}/">'
            f'<span class="g-eyebrow">{i:02d} · {_cat_span(g["category_en"])}</span>'
            f'<span class="g-title"><span data-lang="en">{esc(g["title_en"])}</span>'
            f'<span data-lang="ko">{esc(g["title_ko"])}</span><span data-lang="ja">{esc(g["title_en"])}</span>'
            f'<span data-lang="zh">{esc(g["title_en"])}</span></span>'
            f'<span class="g-ex"><span data-lang="en">{esc(g["card_en"])}</span>'
            f'<span data-lang="ko">{esc(g["card_ko"])}</span><span data-lang="ja">{esc(g["card_en"])}</span>'
            f'<span data-lang="zh">{esc(g["card_en"])}</span></span>'
            f'<span class="g-meta">{_min_span(g["read_min"])}</span></a>'
        )
    cards_html = "".join(cards)

    hub_en = HUB_EN
    hub_ko = HUB_KO

    body = f'''<!DOCTYPE html>
<html lang="en" data-theme="light" data-theme-default="light">
{head}
<body>
{bs.header_html("../", "guides")}
<main class="wrap">
  <nav class="crumb" aria-label="Breadcrumb">
    <a href="../index.html">StockTier Global</a><span aria-hidden="true">/</span>
    <span>{''.join(f'<span data-lang="{lg}">{esc(ui[lg]["hub"])}</span>' for lg in LANGS4)}</span>
  </nav>

  <div class="page-hero">
    <span class="eyebrow">Guides · StockTier Global</span>
    <h1>{''.join(f'<span data-lang="{lg}">{esc(ui[lg]["hub_title"])}</span>' for lg in LANGS4)}</h1>
    <p class="lead">{_title_span({"lead_en": HUB_LEAD_EN, "lead_ko": HUB_LEAD_KO}, "lead")}</p>
    <div class="meta-line"><span><b>{"".join(f'<span data-lang="{lg}">{esc(ui[lg]["updated"])}</span>' for lg in LANGS4)}</b> {GUIDE_UPDATED}</span>
      <span>{len(GUIDES)} guides · EN · KO</span></div>
  </div>

  <p class="g-note" data-lang="ja">{esc(FALLBACK_NOTE["ja"])}</p>
  <p class="g-note" data-lang="zh">{esc(FALLBACK_NOTE["zh"])}</p>
  <p class="g-note" data-lang="id">{esc(FALLBACK_NOTE["id"])}</p>

  <article class="guide-body guide-en" data-lang="en">
{hub_en}
  </article>
  <article class="guide-body guide-ko" data-lang="ko">
{hub_ko}
  </article>

  <div class="guide-hub">{cards_html}</div>

  <div class="cta-box">
    <div class="btn-row">
      <a class="btn ghost" href="../methodology/">{''.join(f'<span data-lang="{lg}">{esc(ui[lg]["method"])}</span>' for lg in LANGS4)}</a>
      <a class="btn ghost" href="../track-record/">{''.join(f'<span data-lang="{lg}">{esc(ui[lg]["track"])}</span>' for lg in LANGS4)}</a>
      <a class="btn ghost" href="../glossary/">{''.join(f'<span data-lang="{lg}">{ {"en": "Glossary", "ko": "지표 용어사전", "ja": "用語集", "zh": "指标词典"}[lg] }</span>' for lg in LANGS4)}</a>
    </div>
  </div>
</main>
{bs.footer_html("../")}
</body>
</html>
'''
    return {"slug": "", "html": body, "path": os.path.join(bs.SITE, "guides", "index.html"),
            "url": canonical, "title": title_attrs["en"], "description": desc_attrs["en"]}


HUB_LEAD_EN = "Plain-English deep dives into how StockTier Global turns public price and volume data into an S, A, B or C tier — and how to read those scores without over-claiming what they can tell you."
HUB_LEAD_KO = "스톡티어 글로벌이 공개 시세·거래량 데이터를 S·A·B·C 등급으로 바꾸는 방식을 풀어 쓴 심층 가이드 모음입니다. 점수가 말해 주는 것과 말해 주지 않는 것을 구분해 읽는 법을 다룹니다."

HUB_EN = """
<p>StockTier Global scores 643 stocks across 10 markets with one rule set (535 ETFs are graded separately on the StockTier ETF board). Every stock page shows a 0–100 score, a tier letter (S, A, B or C), five unified bars, three reference price lines and a short list of key points. Those numbers are the output of a fixed, published calculation — <a href="../methodology/">v8 TrendFlow</a> — not an analyst's opinion. This guide library exists to explain how each part of that calculation works, what the historical evidence behind it looks like, and where the limits are.</p>

<h3>What these guides are for</h3>
<p>Quantitative scores are easy to misread in two opposite ways. One reader treats a C as a verdict that a company is weak and an S as a buy signal; another dismisses the whole thing as a black box. Neither is right. A tier tells you where a stock's long-term trend position and volume / turnover behaviour sit relative to its own market's historical distribution. That is genuinely useful information, and it is also genuinely narrow: the score does not know the news, the earnings date, the valuation story or your portfolio. The ten guides below spell out exactly where the line runs.</p>

<h3>How to read them in order</h3>
<p>If you read one guide, start with <a href="./how-to-read-quant-tiers/">How to Read S, A, B, and C Quant Tiers</a> — including why a C grade is the baseline, not an insult. It explains that the cut-offs are fixed absolute score floors taken from the training-period 15 / 35 / 65th percentiles (S at or above 77.33 in Korea and 72.42 in the other nine markets, A ≥ 50.57 / 64.42, B ≥ 31.73 / 33.87) — not a daily re-ranking of today's top 15% — and that because the floors differ by market, grades are not directly comparable across markets. From there, the rest of the library goes into the components one by one: the six TrendFlow features that carry 95% of the score, the ATR-linked support band that adapts to volatility, the 5% auxiliary layer (relative strength, momentum, valuation), and the way P/E and P/B are compared only against sector peers.</p>

<p>The second half is about evidence and discipline. <a href="./ten-year-backtest-lessons/">Ten years of US and five years of Korean backtesting</a> walks through what the out-of-sample tests actually showed, which add-ons were rejected and why, and why a simple model beat a more complicated one. <a href="./avoiding-overfitting-in-stock-scoring/">Out-of-sample testing explained</a> covers curve-fitting, and <a href="./reading-forward-track-record/">How to read a forward-tested track record</a> explains the public Support-Zone Study that is published daily so that you do not have to take the backtest on faith. Finally, <a href="./us-vs-global-market-structure/">Comparing 10 global equity markets</a> and <a href="./why-60-day-expiry-matters/">Why a 60-trading-day horizon matters</a> put the scoring in the context of market structure and time.</p>

<div class="callout info"><b>Data transparency.</b> Every figure quoted in these guides — feature means and standard deviations, percentile cut-offs, hit rates, average returns, profit factors — comes from the same frozen training windows used in production: Korea 2022–2024 and the nine other markets 2017–2023, tested out of sample on Korea 2025–2026 and the other markets 2024–2026. You can check the live, untouched forward-tracking results on the <a href="../track-record/">Track Record</a> page.</div>

<h3>Who writes this</h3>
<p>The guides are published by StockTier Global as part of the product itself. They are editorial explanations of a mechanical system, not stock picks, and nothing here is investment advice. When a guide uses a real ticker as an example — NVIDIA's volatility band, Samsung Electronics' KOSPI distribution, a megacap whose valuation sits above its peer average — the stock's live numbers may already differ from the snapshot used in the text. Open the stock page or the tier board for today's values.</p>
"""

HUB_KO = """
<p>스톡티어 글로벌은 10개 시장 643개 종목에 하나의 규칙 세트를 적용해 점수를 매깁니다. 모든 종목 페이지에는 0~100점, 등급 문자(S·A·B·C), 5개 통합 바, 세 개의 가격 참고선, 핵심 포인트가 표시됩니다. 이 숫자들은 애널리스트의 의견이 아니라 공개된 고정 산식 — <a href="../methodology/">v8 TrendFlow</a> — 의 출력입니다. 이 가이드 라이브러리는 그 산식의 각 부분이 어떻게 작동하는지, 그 뒤에 있는 검증 근거는 무엇인지, 그리고 한계는 어디인지 설명합니다.</p>

<h3>이 가이드가 필요한 이유</h3>
<p>정량 점수는 서로 반대 방향으로 쉽게 오해됩니다. 한쪽은 C를 기업이 약하다는 판정으로, S를 매수 신호로 받아들이고, 다른 쪽은 전체를 블랙박스로 치부합니다. 둘 다 틀렸습니다. 등급은 종목의 장기 추세 위치와 거래량·거래대금 흐름이 자기 시장의 과거 분포에서 어디에 있는지를 보여 줍니다. 분명 유용한 정보이지만, 범위는 분명히 좁습니다. 점수는 뉴스, 실적 발표일, 밸류에이션 스토리, 여러분의 포트폴리오를 알지 못합니다. 아래 10편의 가이드는 그 경계가 어디인지 구체적으로 짚습니다.</p>

<h3>읽는 순서</h3>
<p>한 편만 읽는다면 <a href="./how-to-read-quant-tiers/">S·A·B·C 등급 읽는 법</a>부터 보세요. C가 모욕이 아니라 기준선인 이유를 설명합니다. 등급 컷은 학습 구간의 15·35·65백분위에서 뽑아 한 번 고정한 절대 점수 하한(한국 S ≥ 77.33·A ≥ 50.57·B ≥ 31.73, 그 외 9개 시장 S ≥ 72.42·A ≥ 64.42·B ≥ 33.87)이며, 오늘의 상위 15%를 매일 다시 뽑는 방식이 아닙니다. 또한 시장마다 컷오프가 달라 시장 간 등급은 직접 비교할 수 없습니다. 그다음으로 6개 TrendFlow 피처가 점수의 95%를 책임지는 방식, 변동성에 따라 폭이 달라지는 ATR 연동 지지 밴드, 5% 보조 레이어(상대강도·모멘텀·가치), 그리고 P/E·P/B를 업종 동종 기업과만 비교하는 이유를 하나씩 다룹니다.</p>

<p>후반부는 검증과 규율에 관한 글입니다. <a href="./ten-year-backtest-lessons/">미국 10년·한국 5년 백테스트에서 배운 것</a>은 아웃오브샘플 검증이 실제로 무엇을 보여 줬는지, 어떤 추가 아이디어가 왜 기각됐는지, 단순한 모델이 복잡한 모델을 이긴 이유를 정리합니다. <a href="./avoiding-overfitting-in-stock-scoring/">아웃오브샘플 검증과 과최적화</a>는 곡선 맞추기(curve-fitting)를 다루고, <a href="./reading-forward-track-record/">검증 기록을 사후 편향 없이 읽는 법</a>은 백테스트를 믿거나 말거나에 맡기지 않도록 매일 공개되는 지지 참고대 연구(Support-Zone Study)를 설명합니다. 마지막으로 <a href="./us-vs-global-market-structure/">10개 시장 구조 비교</a>와 <a href="./why-60-day-expiry-matters/">60거래일 만료가 중요한 이유</a>가 점수를 시장 구조와 시간의 맥락에 놓습니다.</p>

<div class="callout info"><b>데이터 투명성.</b> 이 가이드에 인용된 모든 수치 — 피처 평균과 표준편차, 백분위 컷, 승률, 평균 수익률, 손익비 — 는 실제 운영과 동일한 고정 학습 구간(한국 2022~2024년, 나머지 9개 시장 2017~2023년)에서 나왔고, 한국은 2025~2026년, 나머지 시장은 2024~2026년을 아웃오브샘플로 검증했습니다. 사후에 손대지 않은 라이브 추적 결과는 <a href="../track-record/">검증 기록</a> 페이지에서 직접 확인할 수 있습니다.</div>

<h3>작성 주체</h3>
<p>이 가이드는 스톡티어 글로벌이 제품의 일부로 발행합니다. 기계적 시스템에 대한 편집 해설이며 종목 추천이 아니고, 투자 자문도 아닙니다. 엔비디아의 변동성 밴드, 삼성전자의 KOSPI 분포처럼 실제 티커를 예로 들 때 그 종목의 현재 수치는 글에 인용된 시점과 이미 다를 수 있습니다. 오늘의 값은 종목 페이지나 티어보드에서 확인하세요.</p>
"""


def build():
    """모든 가이드 페이지를 site/guides/ 아래에 생성하고 목록을 반환한다."""
    import build_seo as bs

    os.makedirs(os.path.join(bs.SITE, "guides"), exist_ok=True)
    hub = hub_page()
    hkey = "guides"
    hub["html"] = bs.add_i18n_meta(bs.split_page_html(hub["html"], hkey), hkey)
    with open(hub["path"], "w", encoding="utf-8") as f:
        f.write(hub["html"])
    pages = []
    for i, g in enumerate(GUIDES):
        pg = article_page(g, i)
        key = "guides-" + str(g["slug"])
        pg["html"] = bs.add_i18n_meta(bs.split_page_html(pg["html"], key), key)
        os.makedirs(os.path.dirname(pg["path"]), exist_ok=True)
        with open(pg["path"], "w", encoding="utf-8") as f:
            f.write(pg["html"])
        pages.append(pg)
    print(f"  Guides: 허브 /guides/ + 아티클 {len(pages)}편 생성")
    return {"hub": hub, "articles": pages}


if __name__ == "__main__":
    build()
