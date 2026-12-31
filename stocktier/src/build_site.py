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


def _asof_label(meta, markets, initial):
    """초기 HTML 상단 기준일 라벨 — 첫 화면 시장(US)의 최신 정규장 종가일."""
    from prerender import us_date  # noqa: E402
    bd = ((meta.get("markets") or {}).get(initial) or {}).get("base_date")
    if not bd:
        bd = ((markets.get(initial) or {}).get("stocks") or [{}])[0].get("base_date")
    d = us_date(bd or "")
    if d and not str(d).isdigit():
        # 'Dec 28, 2026' → 'Dec 28 close'
        return (d.split(",")[0] + " close") if "," in d else (d + " close")
    return "latest close"


def _search_index(data):
    """전 시장 통합검색·관심종목용 경량 인덱스 — 10개 시장 전 종목의 핵심 필드만 담는다.
    항목: [시장, 티커, name_en, name_ko, name_ja, name_zh, name_id, 등급, 점수, 등락률, 종가, 통화, 소수자리, 시가총액, 거래소]"""
    meta = data.get("meta") or {}
    markets = data.get("markets") or {}
    order = meta.get("market_order") or list(markets.keys())
    items = []
    for mk in order:
        for s in (markets.get(mk) or {}).get("stocks") or []:
            items.append([
                mk, s.get("ticker"), s.get("name_en") or s.get("name") or "",
                s.get("name_ko") or "", s.get("name_ja") or "", s.get("name_zh") or "", s.get("name_id") or "",
                s.get("grade"), s.get("score"), s.get("change_pct"),
                s.get("close"), s.get("currency") or "", s.get("decimals"),
                s.get("market_cap"), s.get("market") or ""
            ])
    return {"generated_at": meta.get("generated_at") or "", "total": len(items), "order": order, "items": items}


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
    import prerender  # noqa: E402
    html = html.replace("__ST_ASOF__", _asof_label(meta, markets, initial))
    if "__ST_PRERENDER__" in html:
        html = html.replace("__ST_PRERENDER__", prerender.home_prerender(data, initial))
    os.makedirs(os.path.dirname(SITE_HTML), exist_ok=True)
    with open(SITE_HTML, "w", encoding="utf-8") as f:
        f.write(html)

    # --- 전 시장 통합검색·관심종목 인덱스 (웹 지연 로드용 경량 JSON) ---
    sidx = _search_index(data)
    sidx_path = os.path.join(site_data, "search_index.json")
    with open(sidx_path, "w", encoding="utf-8") as f:
        f.write(json.dumps(sidx, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))

    # --- 오늘 검증 기록 '신규' 진입 인덱스 (홈 숏컷 배너·🎯 배지용 경량 JSON) ---
    trp = os.path.join(site_data, "track_record.json")
    if os.path.exists(trp):
        try:
            tr = json.load(open(trp, encoding="utf-8"))
            md = tr.get("market_dates") or {}
            new_keys = []
            for s in (tr.get("signals") or []):
                mk = str(s.get("market", "")).lower()
                is_new = bool(md.get(mk) and s.get("entry_date") == md.get(mk)) or (s.get("status") == "OPEN" and int(s.get("days_held") or 0) == 0)
                if is_new:
                    new_keys.append(f"{mk}:{s.get('ticker')}")
            with open(os.path.join(site_data, "tr_new.json"), "w", encoding="utf-8") as f:
                json.dump({"date": max([v for v in md.values() if v] or [""]), "n": len(new_keys), "keys": new_keys}, f, ensure_ascii=False, separators=(",", ":"))
        except Exception:  # noqa: BLE001
            pass

    # --- 미니앱: 오프라인 사본 — 전 시장 인라인 유지, 런타임 표시를 mini 로, GA4·AdSense 제거 ---
    mini_html = tpl.replace(PLACEHOLDER, full_payload)
    mini_html = mini_html.replace("__ST_ASOF__", _asof_label(meta, markets, initial))
    if "__ST_PRERENDER__" in mini_html:
        mini_html = mini_html.replace("__ST_PRERENDER__", prerender.home_prerender(data, initial))
    mini_html = mini_html.replace('<meta name="st-runtime" content="site">', '<meta name="st-runtime" content="mini">')
    # 미니앱은 외부 자산(nav-drawer.css/js)을 불러오지 못하므로 드로어 블록을 통째로 뺀다(자체 모달 내비 유지)
    import re as _re
    mini_html = _re.sub(r"<!-- NAVDRAWER:START -->.*?<!-- NAVDRAWER:END -->\n?", "", mini_html, flags=_re.S)
    mini_html = strip_adsense(strip_ga4(mini_html))
    # 미니앱은 /logo.png 같은 사이트 루트 정적 경로에 접근하지 못할 수 있으므로
    # 원형 로고(96px)를 data URI 로 심어 오프라인·어느 호스트에서도 표시되게 한다.
    logo96 = os.path.join(ROOT, "site", "favicon-96x96.png")
    if os.path.exists(logo96):
        import base64
        _b64 = base64.b64encode(open(logo96, "rb").read()).decode("ascii")
        mini_html = mini_html.replace('src="/logo.png"', 'src="data:image/png;base64,' + _b64 + '"')
    os.makedirs(MINI_DIR, exist_ok=True)
    with open(MINI_HTML, "w", encoding="utf-8") as f:
        f.write(mini_html)

    copied = []
    for name in ("global_latest.json", "kr_latest.json", "us_latest.json", "jp_latest.json", "hk_latest.json",
                 "tw_latest.json", "in_latest.json", "ca_latest.json", "au_latest.json", "eu_latest.json", "id_latest.json", "tr_new.json"):
        src = os.path.join(site_data, name)
        if os.path.exists(src):
            dst = os.path.join(MINI_DIR, name)
            with open(dst, "w", encoding="utf-8") as f:
                f.write(open(src, encoding="utf-8").read())
            copied.append(name)
    print(f"  빌드: {os.path.relpath(SITE_HTML, os.path.dirname(ROOT))} ({len(html) / 1048576:.2f} MB — 초기 시장 {initial} 인라인 + 나머지 {max(0, len(order) - 1)}개 시장 지연 로드)")
    print(f"  빌드: {os.path.relpath(sidx_path, os.path.dirname(ROOT))} ({len(sidx['items'])}종목 · {os.path.getsize(sidx_path) / 1024:.0f} KB — 전 시장 통합검색·관심종목 인덱스)")
    print(f"  빌드: {os.path.relpath(MINI_HTML, os.path.dirname(ROOT))} ({len(mini_html) / 1048576:.2f} MB — 전 시장 {len(order)}개 인라인)")
    print(f"  복사: {', '.join(copied)}")
    return SITE_HTML, MINI_HTML


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else None)
