#!/usr/bin/env python3
"""정적 사이트 + 미니앱 HTML 빌드 — template.html 에 global_latest.json(한국+미국+등급변동) 데이터를 인라인 내장.

산출물:
  stocktier/site/index.html                  (정적 사이트 — 백엔드 없이 localStorage 폴백)
  mini-apps/stocktier/index.html             (미니앱 — 동일 HTML, app.py 백엔드가 있으면 api/ 사용)
  mini-apps/stocktier/global_latest.json     (미니앱 폴더 데이터 사본)
  mini-apps/stocktier/kr_latest.json, us_latest.json
"""
import json
import os
import sys

from ga4 import strip_ga4
from adsense import strip_adsense

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, "site", "template.html")
SITE_HTML = os.path.join(ROOT, "site", "index.html")
MINI_DIR = os.path.normpath(os.path.join(ROOT, "..", "mini-apps", "stocktier"))
MINI_HTML = os.path.join(MINI_DIR, "index.html")
PLACEHOLDER = "__STOCKTIER_DATA__"


def build(global_json_path=None):
    # site/_src(헤드·스크립트 원본)가 있으면 template.html 을 먼저 조립
    try:
        import build_template
        build_template.assemble()
    except Exception:
        pass
    site_data = os.path.join(ROOT, "site", "data")
    global_json_path = global_json_path or os.path.join(site_data, "global_latest.json")
    data = json.load(open(global_json_path, encoding="utf-8"))
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    tpl = open(TEMPLATE, encoding="utf-8").read()
    if PLACEHOLDER not in tpl:
        raise SystemExit("template placeholder missing")
    html = tpl.replace(PLACEHOLDER, payload)
    os.makedirs(os.path.dirname(SITE_HTML), exist_ok=True)
    with open(SITE_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    # 미니앱 사본은 상대경로 가이드 페이지(/methodology/ 등)가 없으므로 런타임 표시를 mini 로 바꾼다.
    # (script.js 가 이 값을 보고 푸터 안내 링크를 모달 + 웹사이트 링크로 전환한다)
    mini_html = html.replace('<meta name="st-runtime" content="site">', '<meta name="st-runtime" content="mini">')
    # 미니앱 오프라인 사본에서는 GA4·AdSense 외부 스크립트를 제거한다.
    mini_html = strip_adsense(strip_ga4(mini_html))
    os.makedirs(MINI_DIR, exist_ok=True)
    with open(MINI_HTML, "w", encoding="utf-8") as f:
        f.write(mini_html)
    copied = []
    for name in ("global_latest.json", "kr_latest.json", "us_latest.json", "jp_latest.json", "hk_latest.json",
                 "tw_latest.json", "in_latest.json", "ca_latest.json", "au_latest.json", "eu_latest.json", "id_latest.json"):
        src = os.path.join(site_data, name)
        if os.path.exists(src):
            dst = os.path.join(MINI_DIR, name)
            with open(dst, "w", encoding="utf-8") as f:
                f.write(open(src, encoding="utf-8").read())
            copied.append(name)
    # 이전 KR 단독 사본 정리 흔적: kr_latest.json 은 최신 KR 데이터로 갱신됨
    print(f"  빌드: {os.path.relpath(SITE_HTML, os.path.dirname(ROOT))} ({len(html) / 1024:.0f} KB)")
    print(f"  빌드: {os.path.relpath(MINI_HTML, os.path.dirname(ROOT))}")
    print(f"  복사: {', '.join(copied)}")
    return SITE_HTML, MINI_HTML


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else None)
