#!/usr/bin/env python3
"""정적 사이트 + 미니앱 HTML 빌드 — template.html 에 시장 데이터를 인라인 내장.

빌드 산출물:
  stocktier/site/index.html          (웹 — 경량: 초기 시장(US)만 인라인 + 전체 meta, 나머지 9개 시장은
                                      시장 전환 시 data/{market}_latest.json 지연 로드(lazy fetch))
  mini-apps/stocktier/index.html     (미니앱 — 오프라인 동작: 전 시장 인라인 유지 + app.py 백엔드)
  mini-apps/stocktier/*_latest.json  (미니앱 폴더 데이터 사본)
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
LAZY_INITIAL = "US"   # 첫 화면 기본 시장 — 이 시장만 index.html 에 인라인한다


def _payload(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def _counts(meta, markets, order):
    out = {}
    for k in order:
        m = (meta.get("markets") or {}).get(k) or {}
        n = m.get("count")
        if n is None:
            n = len((markets.get(k) or {}).get("stocks") or [])
        out[k] = int(n)
    return out


def _fill_meta_tokens(html, counts, total):
    rep = {"__ST_TOTAL__": str(total)}
    for k, n in counts.items():
        rep["__ST_%s__" % k] = str(n)
    for a, b in rep.items():
        html = html.replace(a, b)
    return html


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
    meta = data.get("meta") or {}
    markets = data.get("markets") or {}
    order = meta.get("market_order") or list(markets.keys())
    counts = _counts(meta, markets, order)
    total = sum(counts.values())
    full_payload = _payload(data)

    tpl = open(TEMPLATE, encoding="utf-8").read()
    if PLACEHOLDER not in tpl:
        raise SystemExit("template placeholder missing")
    tpl = _fill_meta_tokens(tpl, counts, total)

    # --- 웹 빌드: 초기 시장(US)만 인라인 + 메타 전체, 나머지 시장은 지연 로드 ---
    initial = LAZY_INITIAL if LAZY_INITIAL in markets else (order[0] if order else None)
    lazy_data = {
        "meta": meta,
        "markets": {initial: markets[initial]} if initial else {},
        "lazy": True,
        "data_base": "data/",
    }
    lazy_payload = _payload(lazy_data)
    html = tpl.replace(PLACEHOLDER, lazy_payload)
    os.makedirs(os.path.dirname(SITE_HTML), exist_ok=True)
    with open(SITE_HTML, "w", encoding="utf-8") as f:
        f.write(html)

    # --- 미니앱: 오프라인 사본 — 전 시장 인라인 유지, 런타임 표시를 mini 로, GA4·AdSense 제거 ---
    mini_html = tpl.replace(PLACEHOLDER, full_payload)
    mini_html = mini_html.replace('<meta name="st-runtime" content="site">', '<meta name="st-runtime" content="mini">')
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
    print(f"  빌드: {os.path.relpath(SITE_HTML, os.path.dirname(ROOT))} ({len(html) / 1048576:.2f} MB — 초기 시장 {initial} 인라인 + 나머지 {max(0, len(order) - 1)}개 시장 지연 로드)")
    print(f"  빌드: {os.path.relpath(MINI_HTML, os.path.dirname(ROOT))} ({len(mini_html) / 1048576:.2f} MB — 전 시장 {len(order)}개 인라인)")
    print(f"  복사: {', '.join(copied)}")
    return SITE_HTML, MINI_HTML


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else None)
