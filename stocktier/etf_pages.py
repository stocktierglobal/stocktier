#!/usr/bin/env python3
"""StockTier ETF — 에디토리얼·정책 서브페이지 빌더.

  /etf/methodology/ · /etf/guides/ · /etf/glossary/ · /etf/about/ · /etf/contact/ · /etf/privacy/

  etf_build.py build() 가 마지막에 etf_pages.build_all(boot) 를 호출한다.
  본문: 각 언어별 전체 섹션(<section class="lsec" data-lang="xx">) — etf-doc.css 가 한 언어만 표시.
  스타일: site/etf/assets/etf-doc.css · 헤더/푸터/뉴스레터/면책은 etf_build 공용 함수.
"""
from __future__ import annotations

import datetime as dt
import html as H
import json
import os
import re

import etf_build as B

LANGS = B.LANGS
ETF = B.ETF
DOMAIN = B.DOMAIN
UPDATED = "2026-12-29"

DOC_CSS = "/etf/assets/etf-doc.css"

# slug -> (active nav slug, content module attribute, priority in sitemap)
PAGES = [
    ("methodology", "method", "METHODOLOGY"),
    ("guides", "guides", "GUIDES"),
    ("glossary", "glossary", "GLOSSARY"),
    ("about", "about", "ABOUT"),
    ("contact", "contact", "CONTACT"),
    ("privacy", None, "PRIVACY"),
]


def _content():
    import etf_doc_methodology as M
    import etf_doc_guides as G
    import etf_doc_glossary as GL
    import etf_doc_about_contact_privacy as A
    return {
        "METHODOLOGY": M.METHODOLOGY,
        "GUIDES": G.GUIDES,
        "GLOSSARY": GL.GLOSSARY,
        "ABOUT": A.ABOUT,
        "CONTACT": A.CONTACT,
        "PRIVACY": A.PRIVACY,
    }


def _page_url(slug):
    return f"{DOMAIN}/etf/{slug}/"


def _ld_script(ld):
    if not ld:
        return ""
    return '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>\n"


def build_page(slug, active, content, boot):
    url = _page_url(slug)
    t = content["title"]
    d = content["desc"]
    # English is the static default (html lang="en"); KO/JA/ZH/ID live in the page's JSON pack (/etf/data/i18n/doc-{slug}.json).
    en_title = t["en"] + " | StockTier ETF"
    key = "doc-" + slug
    head = B.head_html(en_title, d["en"], url, boot, i18n=key)
    # language-aware <title> / description
    title_attr = " ".join(f'data-{lg}="{H.escape(t[lg], quote=True)}"' for lg in LANGS)
    head = head.replace(
        f"<title>{H.escape(en_title)}</title>",
        f'<title {title_attr}>{H.escape(en_title)}</title>')
    desc_attr = " ".join(f'data-{lg}="{H.escape(d[lg], quote=True)}"' for lg in LANGS)
    head = head.replace(
        f'<meta name="description" content="{H.escape(d["en"], quote=True)}">',
        f'<meta name="description" content="{H.escape(d["en"], quote=True)}" {desc_attr}>')
    ld = dict(content.get("ld") or {})
    if ld:
        typ = ld.get("@type")
        if typ == "Article":
            ld["headline"] = t["en"]
            ld["description"] = d["en"]
        elif typ == "CollectionPage":
            ld["name"] = "StockTier ETF Guides"
            ld["description"] = d["en"]
        elif typ == "DefinedTermSet":
            ld["name"] = "StockTier ETF Glossary"
            ld["inLanguage"] = ["en", "ko", "ja", "zh", "id"]
        else:
            ld["name"] = t["en"]
            ld["description"] = d["en"]
            if typ in ("AboutPage", "WebPage"):
                ld["inLanguage"] = "en"
    extra = (f'<meta name="robots" content="index,follow,max-image-preview:large">\n'
             f'<link rel="stylesheet" href="{DOC_CSS}">\n'
             + _ld_script(ld))
    head = head.replace("</head>", extra + "</head>")

    secs = []
    for lg in LANGS:
        body = content["body"].get(lg) or content["body"]["en"]
        secs.append(f'<section class="lsec" data-lang="{lg}" lang="{lg}">\n{body}\n</section>')
    main = "\n".join(secs)
    body_html = f"""<div class="app etf-doc" id="doc-{slug}">
{B.header_html(active=active)}
<main class="doc-main">
{main}
{B.newsletter_html()}
{B.disclaimer_html()}
</main>
{B.footer_html()}
</div>
</body>
</html>"""
    full, _st = B.split_and_write(head + body_html, key)
    dpath = os.path.join(ETF, slug)
    os.makedirs(dpath, exist_ok=True)
    p = os.path.join(dpath, "index.html")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(full)
    return p


def build_all(boot=None):
    if boot is None:
        boot = B.boot_obj()
    mods = _content()
    urls = []
    out = []
    for slug, active, attr in PAGES:
        p = build_page(slug, active, mods[attr], boot)
        out.append(p)
        urls.append(_page_url(slug))
    print(f"  빌드: ETF 서브페이지 {len(out)}개 — " + " · ".join(f"/etf/{s}/" for s, _, _ in PAGES))
    return {"pages": out, "urls": urls}


def validate():
    """서브페이지 검증 — 파일 존재 · canonical · GA4 · 5개국어 본문(EN HTML + i18n JSON) · 본문 분량."""
    checks = []
    files = []
    for slug, _, _ in PAGES:
        files.append((slug, os.path.join(ETF, slug, "index.html")))
    missing = [s for s, p in files if not os.path.exists(p)]
    bad_canon, bad_ga, bad_css, bad_lang, bad_h1, thin, bad_ads = [], [], [], [], [], [], []
    for slug, p in files:
        if not os.path.exists(p):
            continue
        txt = open(p, encoding="utf-8").read()
        if f'<link rel="canonical" href="{_page_url(slug)}">' not in txt:
            bad_canon.append(slug)
        if txt.count("googletagmanager.com/gtag/js?id=G-6FMZCMGSNY") != 1:
            bad_ga.append(slug)
        if "ca-pub-5013525445530690" not in txt:
            bad_ads.append(slug)
        if DOC_CSS not in txt:
            bad_css.append(slug)
        pack = _load_pack(slug)
        if not pack or any(lg not in _pack_langs(pack) for lg in LMS_OTHER):
            bad_lang.append(slug)
        if f'<div class="doc-hero">' not in txt:
            bad_h1.append(slug)
        # 본문 최소 분량(문자 수): 한·영 6,000자 이상, 나머지 언어 2,500자 이상
        for lg in LANGS:
            seg = _lsec_text(txt, lg) if lg == "en" else _pack_body_text(pack, lg)
            need = 6000 if lg in ("ko", "en") else 2500
            if len(seg) < need:
                thin.append(f"{slug}:{lg}:{len(seg)}")
    checks.append(("ETF 서브페이지 6개 (methodology·guides·glossary·about·contact·privacy)",
                   not missing, f"파일 {len(files) - len(missing)}/{len(files)}" + (f" 누락 {missing}" if missing else "")))
    checks.append(("서브페이지 canonical · GA4 1회 · AdSense 태그 · etf-doc.css 링크",
                   not bad_canon and not bad_ga and not bad_css and not bad_ads,
                   f"canonical 이상 {len(bad_canon)} · GA4 이상 {len(bad_ga)} · AdSense 누락 {len(bad_ads)} · css 누락 {len(bad_css)}"))
    checks.append(("서브페이지 EN 기본 HTML + KO·JA·ZH·ID 언어팩(/etf/data/i18n/doc-*.json)",
                   not bad_lang and not bad_h1, f"이상 {len(bad_lang)} · H1 이상 {len(bad_h1)}"))
    checks.append(("서브페이지 본문 분량(ko·en 6,000자+ · ja·zh·id 2,500자+)",
                   not thin, f"부족 {len(thin)}" + (f" ({thin[:4]})" if thin else "")))
    import json as _json
    bad_en = []
    for slug, p in files:
        if not os.path.exists(p):
            continue
        tx = open(p, encoding="utf-8").read()
        tm = re.search(r"<title[^>]*>(.*?)</title>", tx, re.S)
        hd = re.search(r'<script type="application/ld\+json">(.*?)</script>', tx, re.S)
        han = bool(tm and re.search(r"[\uac00-\ud7a3]", tm.group(1)))
        ld_en = True
        if hd:
            try:
                lj = _json.loads(hd.group(1))
                ld_en = not bool(re.search(r"[\uac00-\ud7a3]", _json.dumps(lj, ensure_ascii=False)))
            except Exception:  # noqa: BLE001
                ld_en = False
        if '<html lang="en" data-lang="en"' not in tx or han or not ld_en:
            bad_en.append(slug)
    checks.append(("ETF subpages English default (html lang=en, English title, English JSON-LD)",
                   not bad_en, f"bad {len(bad_en)}" + (f" ({bad_en[:4]})" if bad_en else "")))
    return checks


def _lsec_text(txt, lg):
    if lg != "en":
        return ""
    i = txt.find('<section class="lsec"')
    if i < 0:
        return ""
    j = txt.find("</section>", i)
    seg = txt[i:j if j > 0 else len(txt)]
    seg = re.sub(r"<[^>]+>", " ", seg)
    seg = re.sub(r"\s+", " ", seg)
    return seg.strip()


LMS_OTHER = ("ko", "ja", "zh", "id")


def _pack_path(slug):
    return os.path.join(ETF, "data", "i18n", "doc-" + slug + ".json")


def _load_pack(slug):
    p = _pack_path(slug)
    if not os.path.exists(p):
        return {}
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f) or {}
    except Exception:  # noqa: BLE001
        return {}


def _pack_langs(pack):
    """본문(lsec) 단위에 들어 있는 번역 언어 집합."""
    out = set()
    for k, v in pack.items():
        if k.startswith("__") or not isinstance(v, dict):
            continue
        if any("doc-hero" in str(x) for x in v.values()):
            out.update(v.keys())
    return out


def _pack_body_text(pack, lg):
    for k, v in pack.items():
        if k.startswith("__") or not isinstance(v, dict):
            continue
        if any("doc-hero" in str(x) for x in v.values()):
            seg = v.get(lg) or ""
            seg = re.sub(r"<[^>]+>", " ", seg)
            seg = re.sub(r"\s+", " ", seg)
            return seg.strip()
    return ""


if __name__ == "__main__":
    r = build_all()
    ok, checks = True, validate()
    for name, passed, detail in checks:
        print(f"  [{'PASS' if passed else 'FAIL'}] {name}: {detail}")
