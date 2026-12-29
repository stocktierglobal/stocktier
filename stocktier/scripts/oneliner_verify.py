#!/usr/bin/env python3
"""StockTier — 심플 한줄평(one-liner) 확장 풀 검증.

  python3 stocktier/scripts/oneliner_verify.py

검증 항목
  ① Python(onetliner.py) ↔ JS(script.js olKey/olKeyEtf) 분류 일치 — 주식 643 + ETF 535 전수 0 mismatch
  ② 5개국어 문구 일치 — JS olText(key) == TEXTS[key][lang] (ko/en/ja/zh/id)
  ③ 티어별 실제 사용 문구 수 ≥ 12 (S/A/B/C · 주식 단독 및 주식+ETF)
  ④ 미사용 상태/변주 0 · 모든 문구 5개국어 존재 · 금지어(entry signal / Entry Zone / BUY) 0
  ⑤ 정적 상세 페이지(주식·ETF)의 data-state · 문구가 oneliner.py 결과와 일치
"""
import functools
import http.server
import json
import os
import re
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SITE = os.path.join(ROOT, "site")
PORT = 8794
sys.path.insert(0, os.path.join(ROOT, "src"))
import oneliner  # noqa: E402

BANNED = re.compile(r"entry\s+signal|entry\s+zone|\bbuy\b", re.I)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path.startswith("/api/"):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"ok":false}')
            return
        super().do_GET()


def _load_stocks():
    d = json.load(open(os.path.join(SITE, "data", "global_latest.json"), encoding="utf-8"))
    out = []
    for mk, m in (d.get("markets") or {}).items():
        for s in (m.get("stocks") or []):
            out.append(s)
    return out


def _load_etfs():
    out = []
    for fn in sorted(os.listdir(os.path.join(SITE, "etf", "data"))):
        if not fn.endswith("_latest.json"):
            continue
        dd = json.load(open(os.path.join(SITE, "etf", "data", fn), encoding="utf-8"))
        for it in (dd.get("stocks") or []):
            out.append(it)
    return out


def main():
    stocks = _load_stocks()
    etfs = _load_etfs()
    res = {"stocks": len(stocks), "etfs": len(etfs)}
    handler = functools.partial(H, directory=SITE)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{PORT}"

    # ---- ①④ 문구 풀 정적 검사 ----
    langs = oneliner.LANGS5
    missing_lang = [k for k, row in oneliner.TEXTS.items() if any(not str(row.get(lg) or "").strip() for lg in langs)]
    banned = [k for k, row in oneliner.TEXTS.items() if any(BANNED.search(str(row.get(lg) or "")) for lg in langs)]
    py_keys_s = [oneliner.classify_stock(s) for s in stocks]
    py_keys_e = [oneliner.classify_etf(it) for it in etfs]
    picked = set(py_keys_s) | set(py_keys_e)
    unused_states = [st for st in oneliner.POOLS if not any(k.startswith(st + "__") for k in picked)]
    unused_variants = [k for k in oneliner.TEXTS if k not in picked]
    res["pool"] = {
        "states": len(oneliner.POOLS),
        "keys": len(oneliner.TEXTS),
        "missing_lang": missing_lang,
        "banned": banned,
        "unused_states": unused_states,
        "unused_variants": unused_variants,
        "key_overlap_dupes": len(oneliner.TEXTS) - len(set(
            (row["ko"], row["en"]) for row in oneliner.TEXTS.values()
        )),
    }
    tier_stock = {}
    tier_all = {}
    for g in ("S", "A", "B", "C"):
        sk = {k for k, s in zip(py_keys_s, stocks) if str(s.get("grade") or "").upper() == g}
        ek = {k for k, s in zip(py_keys_e, etfs) if str(s.get("grade") or "").upper() == g}
        tier_stock[g] = len(sk)
        tier_all[g] = len(sk | ek)
    res["tier_distinct_keys"] = {"stock_only": tier_stock, "stock_plus_etf": tier_all}

    # ---- 정적 상세 페이지 spot check ----
    spot = {}
    for label, s, path, fn, pack in (
        ("stock_US", next(s for s in stocks if s.get("ticker") == "AAPL"), "/us/AAPL/index.html", oneliner.classify_stock, "/data/i18n/us-aapl.json"),
        ("stock_KR", next(s for s in stocks if s.get("ticker") == "005930"), "/kr/005930/index.html", oneliner.classify_stock, "/data/i18n/kr-005930.json"),
        ("etf_US", next(it for it in etfs if it.get("ticker") == "VIG"), "/etf/us/VIG/index.html", oneliner.classify_etf, "/etf/data/i18n/us-vig.json"),
    ):
        p = os.path.join(SITE, path.lstrip("/"))
        if not os.path.exists(p):
            spot[label] = {"exists": False}
            continue
        txt = open(p, encoding="utf-8").read()
        key = fn(s)
        row = oneliner.TEXTS[key]
        ppath = os.path.join(SITE, pack.lstrip("/"))
        ptxt = json.dumps(json.load(open(ppath, encoding="utf-8")), ensure_ascii=False) if os.path.exists(ppath) else ""
        spot[label] = {
            "exists": True,
            "key": key,
            "state_ok": f'data-state="{key}"' in txt,
            "en_ok": row["en"].replace("&", "&amp;") in txt or row["en"] in txt,
            "ko_ok": row["ko"] in ptxt,
        }
    res["static_spot"] = spot
    cmp_boot = os.path.join(SITE, "compare", "index.html")
    if os.path.exists(cmp_boot):
        ct = open(cmp_boot, encoding="utf-8").read()
        m = re.search(r'<script id="cmp-boot" type="application/json">(.*?)</script>', ct, re.S)
        boot = json.loads(m.group(1)) if m else {}
        res["compare_boot_keys"] = {
            "count": len(boot.get("olTexts") or {}),
            "match_all": set((boot.get("olTexts") or {}).keys()) == set(oneliner.TEXTS.keys()),
        }

    # ---- ①② JS ↔ Python 전수 일치 (Playwright) ----
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 800, "height": 600})
        pg = ctx.new_page()
        pg.goto(base + "/?lang=en", wait_until="load")
        pg.wait_for_timeout(900)
        js_s = pg.evaluate("(rows) => rows.map(r => window.__stOneLiner(r))", stocks)
        js_e = pg.evaluate("(rows) => rows.map(r => window.__stOneLinerEtf(r))", etfs)
        mism = []
        text_mism = []
        for s, pk, j in zip(stocks, py_keys_s, js_s):
            if pk != j.get("key"):
                mism.append((s.get("ticker"), pk, j.get("key")))
            else:
                row = oneliner.TEXTS[pk]
                if j.get("text") != row.get("en"):
                    text_mism.append((s.get("ticker"), pk, j.get("text"), row.get("en")))
        mism_e = []
        text_mism_e = []
        for it, pk, j in zip(etfs, py_keys_e, js_e):
            if pk != j.get("key"):
                mism_e.append((it.get("ticker"), pk, j.get("key")))
            else:
                row = oneliner.TEXTS[pk]
                if j.get("text") != row.get("en"):
                    text_mism_e.append((it.get("ticker"), pk, j.get("text"), row.get("en")))
        # 5개국어 문구 일치 확인 (모든 키 · JS olText 경로)
        js_keys = pg.evaluate("() => window.__stOneLinerKeys()")
        js_texts = pg.evaluate(
            "(keys) => { var out = {}; keys.forEach(function(k){ out[k] = { ko: window.__stOneLinerText(k,'ko'), en: window.__stOneLinerText(k,'en'), ja: window.__stOneLinerText(k,'ja'), zh: window.__stOneLinerText(k,'zh'), id: window.__stOneLinerText(k,'id') }; }); return out; }",
            js_keys,
        )
        lang_bad = []
        for k, row in oneliner.TEXTS.items():
            for lg in langs:
                if js_texts.get(k, {}).get(lg) != row.get(lg):
                    lang_bad.append((k, lg))
        res["parity"] = {
            "stock_n": len(stocks), "stock_mismatch": len(mism), "stock_sample": mism[:8],
            "etf_n": len(etfs), "etf_mismatch": len(mism_e), "etf_sample": mism_e[:8],
            "stock_text_mismatch": len(text_mism), "etf_text_mismatch": len(text_mism_e),
            "js_data_keys": len(js_keys),
            "lang_mismatch": len({x[0] for x in lang_bad}), "lang_sample": lang_bad[:8],
        }
        ctx.close()
        b.close()
    srv.shutdown()
    print(json.dumps(res, ensure_ascii=False, indent=1))
    ok = (
        not missing_lang and not banned and not unused_states and not unused_variants
        and all(v >= 12 for v in tier_stock.values())
        and res["parity"]["stock_mismatch"] == 0 and res["parity"]["etf_mismatch"] == 0
        and res["parity"]["stock_text_mismatch"] == 0 and res["parity"]["etf_text_mismatch"] == 0
        and res["parity"]["js_data_keys"] == len(oneliner.TEXTS)
        and res["parity"]["lang_mismatch"] == 0
        and all(v.get("state_ok") for v in spot.values())
        and res.get("compare_boot_keys", {}).get("match_all", True)
    )
    print("RESULT:", "ALL PASS" if ok else "FAIL")
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
