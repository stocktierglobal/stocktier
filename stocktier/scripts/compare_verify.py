#!/usr/bin/env python3
"""StockTier Compare(/compare/ + /compare/{slug}/) Playwright 검증 — PC 1280×800 · 모바일 390×844.

  python3 stocktier/scripts/compare_verify.py            # 로컬 정적 서버(site/) 검증 (+ /workspace/tmp 스크린샷)
  python3 stocktier/scripts/compare_verify.py --live     # 라이브 stocktierglobal.com 검증
        → /workspace/downloads/stocktier-2026-12-30/live_compare_pc.png · live_compare_mobile.png

확인 항목 (양쪽 뷰포트)
  · /compare/, /compare/spy-vs-qqq/, /compare/nvda-vs-mu/ 콘솔 에러 0 · pageerror 0
  · 허브: 기본 SPY vs QQQ 렌더 · 테마 토글 · 언어 전환(EN→KO→EN) · 검색 교체(TSLA) · 3번째 슬롯(GLD) · 프리셋 · Copy Compare Link · deep link
  · 정적 VS: 비교표·5축 바·한 줄평·FAQ · 테마 토글 · 언어 전환
  · 문서 가로 넘침 0 · 스크린샷 저장
"""
import functools
import http.server
import json
import os
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SITE = os.path.join(ROOT, "site")
OUT_LOCAL = "/workspace/tmp"
OUT_LIVE = "/workspace/downloads/stocktier-2026-12-30"
PORT = 8796
IGNORE_ERR = ("favicon", "googletagmanager", "googlesyndication", "adsbygoogle", "doubleclick",
              "ERR_ABORTED", "ERR_BLOCKED", "ERR_FAILED", "ERR_NAME", "ERR_INTERNET", "ERR_CONNECTION")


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


def _filter_errs(errs):
    out = []
    for e in errs:
        t = str(e)
        if any(x in t for x in IGNORE_ERR):
            continue
        out.append(t)
    return out


def check_view(page, base, tag, out_dir, shots):
    res = {}
    ctx_opts = dict(viewport=({"width": 390, "height": 844} if tag == "mobile" else {"width": 1280, "height": 800}))
    return res, ctx_opts


def run(base, out_dir, shot_prefix, do_api=False):
    os.makedirs(out_dir, exist_ok=True)
    res = {"base": base, "viewports": {}}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for tag, vp in (("pc", {"width": 1280, "height": 800}), ("mobile", {"width": 390, "height": 844})):
            ctx = b.new_context(viewport=vp, locale="en-US",
                                user_agent=("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Mobile Safari/604.1" if tag == "mobile" else "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36"))
            try:
                ctx.grant_permissions(["clipboard-read", "clipboard-write"])
            except Exception:  # noqa: BLE001
                pass
            page = ctx.new_page()
            errs = []
            page.on("pageerror", lambda e: errs.append("pageerror:" + str(e)[:200]))
            page.on("console", lambda m: errs.append("console:" + m.text[:200]) if m.type == "error" else None)
            info = {}

            # ---------------- 허브 /compare/ ----------------
            errs.clear()
            page.goto(base + "/compare/", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_selector('html[data-cmp-ready="1"]', timeout=30000)
            page.wait_for_timeout(600)
            info["hub_errors"] = _filter_errs(errs)[:5]
            info["hub_url"] = page.url
            info["hub_cards_default"] = page.locator("#cmpResult .cmp-card").count()
            info["hub_axes"] = page.locator("#cmpResult .cmp-axis").count()
            info["hub_table"] = page.locator("#cmpResult .cmp-table").count()
            info["hub_summary"] = page.locator("#cmpResult .cmp-res-sum").inner_text()[:90] if page.locator("#cmpResult .cmp-res-sum").count() else ""
            info["hub_overflow"] = page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
            info["hub_theme_before"] = page.evaluate("() => document.documentElement.getAttribute('data-theme')")
            page.locator("[data-theme-toggle]").first.click()
            page.wait_for_timeout(250)
            info["hub_theme_after"] = page.evaluate("() => document.documentElement.getAttribute('data-theme')")
            page.locator("[data-theme-toggle]").first.click()
            page.wait_for_timeout(250)

            # 언어 전환 EN → KO
            page.locator('[data-set-lang="ko"]').first.click()
            page.wait_for_timeout(700)
            body_ko = page.inner_text("body")
            info["hub_ko_ok"] = ("종합 등급" in body_ko and "5대 축 점수" in body_ko and "추세" in body_ko)
            info["hub_ko_h1"] = page.locator(".cmp-hero h1").inner_text()[:40]
            page.locator('[data-set-lang="en"]').first.click()
            page.wait_for_timeout(600)
            info["hub_en_back"] = "Five-axis scores" in page.inner_text("body")

            # 검색 교체 — 슬롯 A 에 TSLA
            page.locator("#cmpSearchA").click()
            page.locator("#cmpSearchA").fill("TSLA")
            page.wait_for_selector("#cmpDdA .cmp-opt", timeout=8000)
            info["hub_dd_count"] = page.locator("#cmpDdA .cmp-opt").count()
            info["hub_dd_first"] = page.locator("#cmpDdA .cmp-opt").first.inner_text()[:40]
            page.locator("#cmpDdA .cmp-opt").first.click()
            page.wait_for_timeout(500)
            info["hub_after_search_cards"] = page.locator("#cmpResult .cmp-card").count()
            info["hub_after_search_tickers"] = page.locator("#cmpResult .cmp-card .cmp-ticker").all_inner_texts()
            info["hub_after_search_url"] = page.url

            # 3번째 슬롯 — GLD
            page.locator("#cmpAddC").click()
            page.wait_for_timeout(200)
            info["slotC_visible"] = page.locator("#cmpSlotC").is_visible()
            page.locator("#cmpSearchC").click()
            page.locator("#cmpSearchC").fill("GLD")
            page.wait_for_selector("#cmpDdC .cmp-opt", timeout=8000)
            page.locator("#cmpDdC .cmp-opt").first.click()
            page.wait_for_timeout(500)
            info["hub_three_cards"] = page.locator("#cmpResult .cmp-card").count()
            info["hub_three_tickers"] = page.locator("#cmpResult .cmp-card .cmp-ticker").all_inner_texts()
            info["hub_three_url"] = page.url
            page.locator("#cmpChipC [data-rm]").click()
            page.wait_for_timeout(400)
            info["hub_after_remove_c"] = page.locator("#cmpResult .cmp-card").count()

            # 프리셋 — VOO vs VTI
            page.locator('.cmp-preset[data-a="US:VOO"]').click()
            page.wait_for_timeout(500)
            info["preset_tickers"] = page.locator("#cmpResult .cmp-card .cmp-ticker").all_inner_texts()
            info["preset_url"] = page.url

            # Copy Compare Link
            page.locator("#cmpCopy").click()
            page.wait_for_timeout(500)
            info["copy_toast"] = page.locator("#cmpToast").inner_text() if page.locator("#cmpToast").count() else ""
            try:
                info["clipboard"] = page.evaluate("() => navigator.clipboard.readText()")
            except Exception:  # noqa: BLE001
                info["clipboard"] = "(unavailable)"

            # deep link NVDA vs MU
            page.goto(base + "/compare/?a=US:NVDA&b=US:MU", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_selector('html[data-cmp-ready="1"]', timeout=30000)
            page.wait_for_timeout(500)
            info["deep_tickers"] = page.locator("#cmpResult .cmp-card .cmp-ticker").all_inner_texts()
            info["deep_errors"] = _filter_errs(errs)[:5]

            # 스크린샷용: 기본 SPY vs QQQ · EN · 다크
            page.goto(base + "/compare/?a=US:SPY&b=US:QQQ", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_selector('html[data-cmp-ready="1"]', timeout=30000)
            page.wait_for_timeout(900)
            if tag == "mobile":
                y = page.evaluate("() => { var h = document.querySelector('.site-head'); var r = document.querySelector('.cmp-res-bar'); if (!r) return 0; return r.getBoundingClientRect().top + window.scrollY - (h ? h.getBoundingClientRect().height : 0) - 14; }")
                page.evaluate("(y) => window.scrollTo({top: y, left: 0, behavior: 'instant'})", y)
                page.wait_for_timeout(600)
            shot = os.path.join(out_dir, f"{shot_prefix}_{tag}.png")
            page.screenshot(path=shot)
            info["screenshot"] = shot

            # ---------------- 정적 VS 페이지 ----------------
            for path in ("/compare/spy-vs-qqq/", "/compare/nvda-vs-mu/"):
                errs.clear()
                page.goto(base + path, wait_until="domcontentloaded", timeout=60000)
                page.wait_for_timeout(800)
                key = "spy" if "spy" in path else "nvda"
                info[key + "_errors"] = _filter_errs(errs)[:5]
                info[key + "_h1"] = page.locator("h1").inner_text()
                info[key + "_cards"] = page.locator(".cmp-card").count()
                info[key + "_axes"] = page.locator(".cmp-axis").count()
                info[key + "_faq"] = page.locator(".cmp-faq-item").count()
                info[key + "_rows"] = page.locator(".cmp-table tbody tr").count()
                info[key + "_overflow"] = page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
                info[key + "_theme_before"] = page.evaluate("() => document.documentElement.getAttribute('data-theme')")
                page.locator("[data-theme-toggle]").first.click()
                page.wait_for_timeout(250)
                info[key + "_theme_after"] = page.evaluate("() => document.documentElement.getAttribute('data-theme')")
                page.locator("[data-theme-toggle]").first.click()
                page.wait_for_timeout(200)
                page.locator('[data-set-lang="ko"]').first.click()
                page.wait_for_timeout(800)
                body = page.inner_text("body")
                info[key + "_ko_ok"] = ("종합 등급" in body and "5대 축 점수 비교" in body and "자주 묻는 질문" in body)
                info[key + "_ko_title"] = page.title()[:70]
                page.locator('[data-set-lang="en"]').first.click()
                page.wait_for_timeout(400)
                info[key + "_en_back"] = "Head-to-head comparison" in page.inner_text("body")
            res["viewports"][tag] = info
            ctx.close()
        b.close()
    return res


def main():
    live = "--live" in sys.argv
    if live:
        res = run("https://stocktierglobal.com", OUT_LIVE, "live_compare", do_api=False)
        out_json = os.path.join(OUT_LIVE, "compare_verify.json")
    else:
        handler = functools.partial(H, directory=SITE)
        socketserver.TCPServer.allow_reuse_address = True
        srv = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        res = run(f"http://127.0.0.1:{PORT}", OUT_LOCAL, "local_compare", do_api=True)
        out_json = os.path.join(OUT_LOCAL, "compare_verify_local.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)

    # 요약 출력
    ok_all = True
    for tag, info in res["viewports"].items():
        print(f"\n=== [{tag}] ===")
        for k, v in info.items():
            print(f"  {k}: {v}")
        fails = []
        for k in ("hub_errors", "deep_errors", "spy_errors", "nvda_errors"):
            if info.get(k):
                fails.append(k)
        if info.get("hub_cards_default") != 2: fails.append("hub_cards_default")
        if info.get("hub_axes") != 5: fails.append("hub_axes")
        if info.get("hub_table") != 1: fails.append("hub_table")
        if not info.get("hub_ko_ok"): fails.append("hub_ko_ok")
        if not info.get("hub_en_back"): fails.append("hub_en_back")
        if "TSLA" not in (info.get("hub_after_search_tickers") or []): fails.append("search_replace")
        if info.get("hub_three_cards") != 3: fails.append("three_cards")
        if info.get("hub_after_remove_c") != 2: fails.append("remove_c")
        if info.get("preset_tickers") != ["VOO", "VTI"]: fails.append("preset")
        if "US:VOO" not in info.get("preset_url", "") or "US:VTI" not in info.get("preset_url", ""): fails.append("preset_url")
        if info.get("deep_tickers") != ["NVDA", "MU"]: fails.append("deep_link")
        if info.get("hub_theme_before") == info.get("hub_theme_after"): fails.append("theme_toggle_hub")
        if info.get("spy_theme_before") == info.get("spy_theme_after"): fails.append("theme_toggle_spy")
        if info.get("nvda_theme_before") == info.get("nvda_theme_after"): fails.append("theme_toggle_nvda")
        if not info.get("spy_ko_ok"): fails.append("spy_ko")
        if not info.get("nvda_ko_ok"): fails.append("nvda_ko")
        if not info.get("spy_en_back") or not info.get("nvda_en_back"): fails.append("en_back")
        if info.get("spy_cards") != 2 or info.get("nvda_cards") != 2: fails.append("static_cards")
        if info.get("spy_axes") != 5 or info.get("nvda_axes") != 5: fails.append("static_axes")
        if info.get("spy_faq", 0) < 4 or info.get("nvda_faq", 0) < 4: fails.append("static_faq")
        for k in ("hub_overflow", "spy_overflow", "nvda_overflow"):
            if info.get(k, 0) and info.get(k, 0) > 1:
                fails.append(k)
        print(f"  → {'ALL PASS' if not fails else 'FAIL: ' + ', '.join(fails)}")
        ok_all &= not fails
    print("\nRESULT:", "ALL PASS" if ok_all else "FAIL")
    print("json:", out_json)
    if not ok_all:
        sys.exit(1)


if __name__ == "__main__":
    main()
