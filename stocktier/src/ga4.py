#!/usr/bin/env python3
"""GA4(Google Analytics 4) 전 페이지 공통 태그 — 측정 ID G-6FMZCMGSNY.

삽입 대상
  - site/_src/head.html → site/template.html → site/index.html (홈)
  - site/{methodology,glossary,about,privacy,terms,disclaimer}/index.html (가이드·정책 6페이지, 정적 파일)
  - src/build_seo.py 종목 페이지 <head> 템플릿 (향후 자동 갱신 시에도 유지)

제외 대상
  - mini-apps/stocktier/index.html (오프라인 미니앱 사본) — build_site.py 가 GA4_BLOCK 제거
"""

GA4_ID = "G-6FMZCMGSNY"
GA4_START = "<!-- GA4:START -->"
GA4_END = "<!-- GA4:END -->"

GA4_SNIPPET = (
    "<!-- Google tag (gtag.js) -->\n"
    f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>\n'
    "<script>\n"
    "  window.dataLayer = window.dataLayer || [];\n"
    "  function gtag(){dataLayer.push(arguments);}\n"
    "  gtag('js', new Date());\n"
    f"  gtag('config', '{GA4_ID}');\n"
    "</script>"
)

GA4_BLOCK = f"{GA4_START}\n{GA4_SNIPPET}\n{GA4_END}"


def strip_ga4(html_text):
    """GA4_BLOCK(마커 포함)을 제거한다. 블록 뒤 개행 1개도 함께 지운다."""
    start = html_text.find(GA4_START)
    if start == -1:
        return html_text
    end = html_text.find(GA4_END, start)
    if end == -1:
        return html_text
    end += len(GA4_END)
    if html_text[end:end + 1] == "\n":
        end += 1
    return html_text[:start] + html_text[end:]


def has_single_ga4(html_text):
    """GA 블록이 정확히 1개이고, 로더 스크립트·config 호출이 각각 1회인지."""
    return (html_text.count(GA4_START) == 1
            and html_text.count(GA4_END) == 1
            and html_text.count(f"googletagmanager.com/gtag/js?id={GA4_ID}") == 1
            and html_text.count(f"gtag('config', '{GA4_ID}')") == 1)
