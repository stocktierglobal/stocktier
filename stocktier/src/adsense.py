#!/usr/bin/env python3
"""Google AdSense(게시자 ID pub-5013525445530690) 전 페이지 공통 스크립트 · ads.txt.

삽입 대상
  - site/_src/head.html → site/template.html → site/index.html (홈)
  - site/{methodology,glossary,about,privacy,terms,disclaimer}/index.html (가이드·정책 6페이지, 정적 파일)
  - src/build_seo.py 종목 페이지 <head> 템플릿 (향후 자동 갱신 시에도 유지)
  - site/ads.txt (AdSense 승인용 ads.txt — google.com, pub-5013525445530690, DIRECT, f08c47fec0942fa0)

제외 대상
  - mini-apps/stocktier/index.html (오프라인 미니앱 사본) — build_site.py 가 ADSENSE_BLOCK 제거
"""

ADSENSE_CLIENT = "ca-pub-5013525445530690"
ADSENSE_PUB = "pub-5013525445530690"
ADSENSE_START = "<!-- ADSENSE:START -->"
ADSENSE_END = "<!-- ADSENSE:END -->"

ADSENSE_SNIPPET = (
    '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js'
    f'?client={ADSENSE_CLIENT}" crossorigin="anonymous"></script>'
)

ADSENSE_BLOCK = f"{ADSENSE_START}\n{ADSENSE_SNIPPET}\n{ADSENSE_END}"

ADS_TXT_LINE = f"google.com, {ADSENSE_PUB}, DIRECT, f08c47fec0942fa0"
ADS_TXT_BLOCK = ADS_TXT_LINE + "\n"


def strip_adsense(html_text):
    """ADSENSE_BLOCK(마커 포함)을 제거한다. 블록 뒤 개행 1개도 함께 지운다."""
    start = html_text.find(ADSENSE_START)
    if start == -1:
        return html_text
    end = html_text.find(ADSENSE_END, start)
    if end == -1:
        return html_text
    end += len(ADSENSE_END)
    if html_text[end:end + 1] == "\n":
        end += 1
    return html_text[:start] + html_text[end:]


def has_single_adsense(html_text):
    """AdSense 블록이 정확히 1개이고, 로더 스크립트가 정확히 1회인지."""
    return (html_text.count(ADSENSE_START) == 1
            and html_text.count(ADSENSE_END) == 1
            and html_text.count(f"adsbygoogle.js?client={ADSENSE_CLIENT}") == 1)
