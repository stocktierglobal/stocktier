#!/usr/bin/env python3
"""StockTier — 재발 방지 빌드 가드.

빌드(build_seo.py · etf_build.py) 끝에서 매번 실행하며, 하나라도 걸리면 exit 1.
  ① 초기 HTML·언어팩에 구버전 고정 날짜 플레이스홀더(`12-24 종가` · `12-24 close` · `2026-12-24 close`) 잔존
  ② 금지 매매신호 문구(`entry signal` · `Entry Zone`) 잔존
  ③ 깨진 문자(U+FFFD) 검출
  ④(주 사이트) 홈·검증 기록 프리렌더 블록 존재/최신, (ETF) 홈·검증 기록 프리렌더 + 전 페이지 AdSense 태그
"""
from __future__ import annotations

import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")

PLACEHOLDER_DATE = re.compile(r"(?:12-24\s*(?:종가|close))|(?:2026-12-24\s*(?:종가|close))|(?:stocktierglobal\.com\s*·\s*12-24)")
BANNED_SIGNAL = re.compile(r"entry\s+signal|entry\s+zone", re.I)
BROKEN_CHAR = re.compile("[\ufffd]")
ADSENSE_CLIENT = "ca-pub-5013525445530690"

US_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _us_date(iso):
    try:
        y, m, d = str(iso)[:10].split("-")
        return f"{US_MONTHS[int(m) - 1]} {int(d)}, {y}"
    except Exception:  # noqa: BLE001
        return str(iso or "")


def _iter_files(root, exts=(".html", ".json")):
    for dp, _dn, fns in os.walk(root):
        for fn in fns:
            if fn.endswith(exts):
                yield os.path.join(dp, fn)


def _scan_texts(items):
    bad_date, bad_signal, bad_char = [], [], []
    for p in items:
        try:
            t = open(p, encoding="utf-8", errors="replace").read()
        except Exception:  # noqa: BLE001
            continue
        rel = os.path.relpath(p, SITE)
        m = PLACEHOLDER_DATE.search(t)
        if m:
            bad_date.append(f"{rel}: …{t[max(0, m.start() - 30):m.end() + 30]!r}")
        m = BANNED_SIGNAL.search(t)
        if m:
            bad_signal.append(f"{rel}: …{t[max(0, m.start() - 30):m.end() + 30]!r}")
        if BROKEN_CHAR.search(t):
            m = BROKEN_CHAR.search(t)
            bad_char.append(f"{rel}: …{t[max(0, m.start() - 30):m.end() + 30]!r}")
    return bad_date, bad_signal, bad_char


def _report(scope, checks):
    print(f"\n=== 빌드 가드 [{scope}] ===")
    ok = True
    for name, passed, detail in checks:
        print(f"  [{'PASS' if passed else 'FAIL'}] {name}: {detail}")
        ok &= bool(passed)
    print(f"  결과: {'GUARD ALL PASS' if ok else 'GUARD FAIL'}")
    if not ok:
        raise SystemExit(1)


def run_main_guard():
    main_files = []
    for p in _iter_files(SITE):
        rel = os.path.relpath(p, SITE).replace(os.sep, "/")
        if rel.startswith("etf/"):
            continue
        main_files.append(p)
    bad_date, bad_signal, bad_char = _scan_texts(main_files)
    checks = [
        ("① 구버전 고정 날짜 플레이스홀더 (12-24 종가·close)", not bad_date, f"{len(main_files)}파일 · {len(bad_date)}건" + (f" {bad_date[:3]}" if bad_date else "")),
        ("② 금지 매매신호 문구 (entry signal · Entry Zone)", not bad_signal, f"{len(bad_signal)}건" + (f" {bad_signal[:3]}" if bad_signal else "")),
        ("③ 깨진 문자(U+FFFD)", not bad_char, f"{len(bad_char)}건" + (f" {bad_char[:3]}" if bad_char else "")),
    ]
    # ④ 홈 프리렌더 최신성
    idx = os.path.join(SITE, "index.html")
    idx_txt = open(idx, encoding="utf-8").read() if os.path.exists(idx) else ""
    gl = os.path.join(SITE, "data", "global_latest.json")
    try:
        gd = json.load(open(gl, encoding="utf-8"))
    except Exception:  # noqa: BLE001
        gd = {}
    us_bd = ((gd.get("meta") or {}).get("markets") or {}).get("US", {}).get("base_date") or ""
    total = sum(len((m or {}).get("stocks") or []) for m in (gd.get("markets") or {}).values())
    home_ok = ('id="prerender"' in idx_txt and "__ST_PRERENDER__" not in idx_txt
               and f"{total} stocks across" in idx_txt and (_us_date(us_bd) in idx_txt if us_bd else False)
               and 'href="/us/' in idx_txt and "__ST_ASOF__" not in idx_txt)
    checks.append(("④-1 홈 프리렌더 (기준일·종목 수·정적 링크 · 자리표시자 0)", home_ok, f"prerender {'OK' if 'id=\"prerender\"' in idx_txt else '없음'} · US {us_bd} · {total}종목"))
    tr_html = os.path.join(SITE, "track-record", "index.html")
    tr_data = os.path.join(SITE, "data", "track_record.json")
    tr_ok = False
    det = "파일 없음"
    if os.path.exists(tr_html) and os.path.exists(tr_data):
        t = open(tr_html, encoding="utf-8").read()
        try:
            tr = json.load(open(tr_data, encoding="utf-8"))
        except Exception:  # noqa: BLE001
            tr = {}
        label = tr.get("generated_label") or tr.get("generated_at") or ""
        tr_ok = ('id="trPrerender"' in t and label and label in t and "preview" not in t[:200])
        det = f"generated_label {label!r} {'포함' if label in t else '미반영'}"
    checks.append(("④-2 검증 기록 프리렌더 최신(track_record.json generated_label)", tr_ok, det))
    _report("main", checks)


def run_etf_guard():
    etf_dir = os.path.join(SITE, "etf")
    files = [p for p in _iter_files(etf_dir) if os.path.relpath(p, etf_dir).split(os.sep)[0] != "data"
             or os.path.relpath(p, etf_dir).replace(os.sep, "/").startswith("data/i18n/")]
    bad_date, bad_signal, bad_char = _scan_texts(files)
    checks = [
        ("① 구버전 고정 날짜 플레이스홀더 (12-24 종가·close)", not bad_date, f"{len(files)}파일 · {len(bad_date)}건" + (f" {bad_date[:3]}" if bad_date else "")),
        ("② 금지 매매신호 문구 (entry signal · Entry Zone)", not bad_signal, f"{len(bad_signal)}건" + (f" {bad_signal[:3]}" if bad_signal else "")),
        ("③ 깨진 문자(U+FFFD)", not bad_char, f"{len(bad_char)}건" + (f" {bad_char[:3]}" if bad_char else "")),
    ]
    # ④ /etf/ 전 HTML 애드센스 태그
    htmls = [p for p in _iter_files(etf_dir, (".html",))]
    no_ads = [os.path.relpath(p, etf_dir) for p in htmls if ADSENSE_CLIENT not in open(p, encoding="utf-8").read()]
    checks.append(("④-1 /etf/ 전 페이지 AdSense 태그(ca-pub-5013525445530690)", not no_ads, f"{len(htmls) - len(no_ads)}/{len(htmls)}" + (f" 누락 {no_ads[:3]}" if no_ads else "")))
    # ⑤ 홈·검증 기록 프리렌더
    hp = os.path.join(etf_dir, "index.html")
    ht = open(hp, encoding="utf-8").read() if os.path.exists(hp) else ""
    us_json = os.path.join(etf_dir, "data", "us_latest.json")
    try:
        usd = json.load(open(us_json, encoding="utf-8"))
        us_bd = (usd.get("meta") or {}).get("base_date") or ""
    except Exception:  # noqa: BLE001
        us_bd = ""
    home_ok = 'id="etfPrerender"' in ht and 'href="/etf/us/' in ht and (_us_date(us_bd) in ht if us_bd else False)
    checks.append(("④-2 ETF 홈 프리렌더 (기준일·정적 링크)", home_ok, f"etfPrerender {'OK' if 'id=\"etfPrerender\"' in ht else '없음'} · US {us_bd}"))
    tp = os.path.join(etf_dir, "track-record", "index.html")
    tt = open(tp, encoding="utf-8").read() if os.path.exists(tp) else ""
    tr_ok = 'id="trHeroTitle">' in tt and tt.count('class="tr-kpi"') >= 3 and 'class="tr-row"' in tt
    checks.append(("④-3 ETF 검증 기록 프리렌더 (제목·KPI·최근 기록)", tr_ok, f"kpi {tt.count('class=\"tr-kpi\"')}개 · rows {tt.count('class=\"tr-row\"')}개"))
    _report("etf", checks)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "etf":
        run_etf_guard()
    else:
        run_main_guard()
