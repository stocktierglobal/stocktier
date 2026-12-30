#!/usr/bin/env python3
"""StockTier Compare(/compare/ + /compare/{slug}/) Playwright 검증 — PC 1280×800 · 모바일 390×844.

  python3 stocktier/scripts/compare_verify.py            # 로컬 정적 서버(site/) 검증 (+ /workspace/tmp 스크린샷)
  python3 stocktier/scripts/compare_verify.py --live     # 라이브 stocktierglobal.com 검증
        → /workspace/downloads/stocktier-2026-12-30/v2_compare_pc.png · v2_compare_mobile.png · v2_nav_mobile.png

확인 항목 (양쪽 뷰포트)
  · 상단 메뉴 v2: 📊 Tier Board · 🔁 ETF Tiers ↗ · 🏆 Track Record · ⚔️ Stock vs Stock + More ▾(안에 🎮 ChartTier)
  · /compare/, /compare/005930-vs-000660/, /compare/spy-vs-qqq/ 콘솔 에러 0 · pageerror 0 · 문서 가로 넘침 0
  · 허브: 기본 SPY vs QQQ 렌더 · 테마 토글 · 언어 전환(EN→KO→EN) · 검색 교체(TSLA) · 3번째 슬롯(GLD) · 프리셋(한국 종목명) · Copy Compare Link · deep link
  · 비교 카드 모바일 2열 나란히(같은 y, 다른 x) · 카드 안 참고 가격대가 한 줄평보다 위
  · 비교 표 첫 행이 참고 가격대(현재가) · 5대 축 바는 표 아래로
  · 한국 6쌍은 종목코드가 아닌 종목명(H1·인기 링크)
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

NAV_EXPECT = ["📊", "🔁", "🏆", "⚔️"]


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


def _boxes(page, sel):
    return page.evaluate("""(s) => Array.from(document.querySelectorAll(s)).map(e => {
        const r = e.getBoundingClientRect();
        return {x: Math.round(r.x), y: Math.round(r.y + window.scrollY), w: Math.round(r.width), h: Math.round(r.height)};
      })""", sel)


def _nav_items(page, sel):
    return page.evaluate("""(s) => {
        const n = document.querySelector(s);
        if (!n) return null;
        return Array.from(n.children).map(c => c.tagName === 'DETAILS'
          ? {top: 'MORE', text: c.querySelector('summary').innerText.trim(), menu: Array.from(c.querySelectorAll('.nav-more-menu a')).map(a => a.textContent.trim() + '->' + a.getAttribute('href'))}
          : {top: 'A', text: c.innerText.replace(/\\s+/g, ' ').trim(), href: c.getAttribute('href'), cur: c.getAttribute('aria-current')});
      }""", sel)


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

            # ---------------- 상단 메뉴 v2 (홈) ----------------
            errs.clear()
            page.goto(base + "/", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(900)
            nav = _nav_items(page, "#mainNav")
            info["home_nav"] = nav
            info["home_nav_overflow"] = page.evaluate("() => { const n=document.getElementById('mainNav'); return n ? n.scrollWidth - n.clientWidth : null; }")
            info["home_nav_emoji_ok"] = bool(nav and all(nav[i]["text"].startswith(e) for i, e in enumerate(NAV_EXPECT)))
            info["home_nav_more_has_charttier"] = bool(nav and any("charttier" in m for m in nav[-1].get("menu", [])))
            info["home_nav_4_plus_more"] = bool(nav and len(nav) == 5)
            info["home_errors"] = _filter_errs(errs)[:5]
            if tag == "mobile":
                page.screenshot(path=os.path.join(out_dir, f"{shot_prefix}_home_mobile.png"))
                page.screenshot(path=os.path.join(out_dir, "v2_nav_mobile.png")) if "live" in shot_prefix else None

            # ---------------- 허브 /compare/ ----------------
            errs.clear()
            page.goto(base + "/compare/", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_selector('html[data-cmp-ready="1"]', timeout=30000)
            page.wait_for_timeout(700)
            info["hub_errors"] = _filter_errs(errs)[:5]
            info["hub_url"] = page.url
            info["hub_cards_default"] = page.locator("#cmpResult .cmp-card").count()
            info["hub_axes"] = page.locator("#cmpResult .cmp-axis").count()
            info["hub_table"] = page.locator("#cmpResult .cmp-table").count()
            info["hub_summary"] = page.locator("#cmpResult .cmp-res-sum").inner_text()[:90] if page.locator("#cmpResult .cmp-res-sum").count() else ""
            info["hub_overflow"] = page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
            # v2: 카드 2열 나란히 (모바일 포함)
            cards = _boxes(page, "#cmpResult .cmp-card")
            info["hub_card_boxes"] = cards
            info["hub_cards_side_by_side"] = bool(len(cards) == 2 and abs(cards[0]["y"] - cards[1]["y"]) <= 4 and cards[1]["x"] > cards[0]["x"])
            # v2: 카드 안 참고 가격대가 한 줄평보다 위
            px = _boxes(page, "#cmpResult .cmp-card .cmp-pxblock")
            ot = _boxes(page, "#cmpResult .cmp-card .onetake")
            info["hub_card_price_before_oneliner"] = bool(px and ot and px[0]["y"] < ot[0]["y"])
            # v2: 표 첫 행 = 현재가 · 5대 축은 표 아래
            info["hub_table_rows"] = page.evaluate("() => [...document.querySelectorAll('#cmpResult .cmp-table tbody tr th')].map(x=>x.innerText)")
            tb = _boxes(page, "#cmpResult .cmp-table")
            ax = _boxes(page, "#cmpResult .cmp-axes")
            info["hub_price_first"] = bool(info["hub_table_rows"] and info["hub_table_rows"][0] in ("Price", "현재가", "現在値", "现价", "Harga"))
            info["hub_axes_below_table"] = bool(tb and ax and ax[0]["y"] > tb[0]["y"])
            # 선택기 높이(가로 콤팩트)
            pick = _boxes(page, ".cmp-picker")
            info["hub_picker_h"] = pick[0]["h"] if pick else None

            info["hub_theme_before"] = page.evaluate("() => document.documentElement.getAttribute('data-theme')")
            page.locator("[data-theme-toggle]").first.click()
            page.wait_for_timeout(250)
            info["hub_theme_after"] = page.evaluate("() => document.documentElement.getAttribute('data-theme')")
            page.locator("[data-theme-toggle]").first.click()
            page.wait_for_timeout(250)

            # 프리셋 — 한국 종목명 (EN: 로마자 / KO: 한글)
            info["presets_en"] = page.evaluate("() => [...document.querySelectorAll('.cmp-preset')].map(x=>x.innerText)")
            # 언어 전환 EN → KO
            page.locator('[data-set-lang="ko"]').first.click()
            page.wait_for_timeout(800)
            body_ko = page.inner_text("body")
            info["hub_ko_ok"] = ("종합 등급" in body_ko and "5대 축 점수" in body_ko and "추세" in body_ko)
            info["hub_ko_h1"] = page.locator(".cmp-hero h1").inner_text()[:40]
            info["presets_ko"] = page.evaluate("() => [...document.querySelectorAll('.cmp-preset')].map(x=>x.innerText)")
            info["hub_ko_preset_names"] = all(x in " ".join(info["presets_ko"]) for x in ("삼성전자", "SK하이닉스", "현대차", "기아", "NAVER", "카카오"))
            info["pop_ko_first"] = page.evaluate("() => [...document.querySelectorAll('.cmp-pop-item')].slice(0,3).map(x=>x.innerText.replace(/\\n/g,' | '))")
            info["hub_ko_pop_names"] = any("삼성전자 vs SK하이닉스" in x for x in info["pop_ko_first"])
            if tag == "mobile":
                page.evaluate("() => window.scrollTo(0, 0)")
                page.wait_for_timeout(300)
            page.screenshot(path=os.path.join(out_dir, "v2_compare_mobile.png") if (tag == "mobile" and "live" in shot_prefix) else os.path.join(out_dir, f"{shot_prefix}_ko_{tag}.png"))
            page.locator('[data-set-lang="en"]').first.click()
            page.wait_for_timeout(600)
            info["hub_en_back"] = "Five-axis scores" in page.inner_text("body")

            # 검색 교체 — 슬롯 A 에 TSLA
            page.locator("#cmpSearchA").click()
            page.locator("#cmpSearchA").fill("TSLA")
            page.wait_for_selector("#cmpDdA .cmp-opt", timeout=8000)
            info["hub_dd_count"] = page.locator("#cmpDdA .cmp-opt").count()
            page.locator("#cmpDdA .cmp-opt").first.click()
            page.wait_for_timeout(500)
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
            three = _boxes(page, "#cmpResult .cmp-card")
            info["hub_three_boxes"] = three
            info["hub_three_layout_ok"] = bool(len(three) == 3 and (abs(three[0]["y"] - three[1]["y"]) <= 4 or three[0]["w"] > 200) and three[2]["y"] >= three[0]["y"])
            page.locator("#cmpChipC [data-rm]").click()
            page.wait_for_timeout(400)
            info["hub_after_remove_c"] = page.locator("#cmpResult .cmp-card").count()

            # 프리셋 — 한국 6쌍(삼성전자 vs SK하이닉스)
            page.locator('.cmp-preset[data-a="KR:005930"]').click()
            page.wait_for_timeout(600)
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
            shot_name = "v2_compare_mobile.png" if (tag == "mobile" and "live" in shot_prefix) else ("v2_compare_pc.png" if ("live" in shot_prefix) else f"{shot_prefix}_{tag}.png")
            shot = os.path.join(out_dir, shot_name)
            page.screenshot(path=shot)
            info["screenshot"] = shot

            # ---------------- 정적 VS 페이지 ----------------
            for path in ("/compare/spy-vs-qqq/", "/compare/nvda-vs-mu/", "/compare/005930-vs-000660/"):
                errs.clear()
                page.goto(base + path, wait_until="domcontentloaded", timeout=60000)
                page.wait_for_timeout(800)
                key = "spy" if "spy" in path else ("nvda" if "nvda" in path else "kr")
                info[key + "_errors"] = _filter_errs(errs)[:5]
                info[key + "_h1"] = page.locator("h1").inner_text()
                cards = _boxes(page, ".cmp-card")
                info[key + "_cards"] = len(cards)
                info[key + "_cards_side_by_side"] = bool(len(cards) == 2 and abs(cards[0]["y"] - cards[1]["y"]) <= 4 and cards[1]["x"] > cards[0]["x"])
                info[key + "_axes"] = page.locator(".cmp-axis").count()
                info[key + "_faq"] = page.locator(".cmp-faq-item").count()
                info[key + "_rows"] = page.locator(".cmp-table tbody tr").count()
                info[key + "_table_rows"] = page.evaluate("() => [...document.querySelectorAll('.cmp-table tbody tr th')].map(x=>x.innerText)")
                info[key + "_price_first"] = bool(info[key + "_table_rows"] and info[key + "_table_rows"][0] in ("Price", "현재가", "現在値", "现价", "Harga"))
                px = _boxes(page, ".cmp-card .cmp-pxblock")
                ot = _boxes(page, ".cmp-card .onetake")
                info[key + "_price_before_oneliner"] = bool(px and ot and px[0]["y"] < ot[0]["y"])
                tb = _boxes(page, ".cmp-table")
                ax = _boxes(page, ".cmp-axes")
                info[key + "_axes_below_table"] = bool(tb and ax and ax[0]["y"] > tb[0]["y"])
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
                if path.endswith("005930-vs-000660/"):
                    info["kr_ko_h1"] = page.locator("h1").inner_text()
                    info["kr_ko_h1_names"] = ("삼성전자" in info["kr_ko_h1"] and "SK하이닉스" in info["kr_ko_h1"])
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

    ok_all = True
    for tag, info in res["viewports"].items():
        print(f"\n=== [{tag}] ===")
        for k, v in info.items():
            print(f"  {k}: {v}")
        fails = []
        for k in ("hub_errors", "deep_errors", "spy_errors", "nvda_errors", "kr_errors", "home_errors"):
            if info.get(k):
                fails.append(k)
        if not info.get("home_nav_emoji_ok"):
            fails.append("nav_emoji")
        if not info.get("home_nav_4_plus_more"):
            fails.append("nav_count")
        if not info.get("home_nav_more_has_charttier"):
            fails.append("nav_more_charttier")
        if (info.get("home_nav_overflow") or 0) > 1:
            fails.append("nav_overflow")
        if info.get("hub_cards_default") != 2: fails.append("hub_cards_default")
        if info.get("hub_axes") != 5: fails.append("hub_axes")
        if info.get("hub_table") != 1: fails.append("hub_table")
        if not info.get("hub_cards_side_by_side"): fails.append("cards_side_by_side")
        if not info.get("hub_card_price_before_oneliner"): fails.append("card_price_first")
        if not info.get("hub_price_first"): fails.append("table_price_first")
        if not info.get("hub_axes_below_table"): fails.append("axes_below_table")
        if not info.get("hub_ko_ok"): fails.append("hub_ko_ok")
        if not info.get("hub_ko_preset_names"): fails.append("ko_preset_names")
        if not info.get("hub_ko_pop_names"): fails.append("ko_pop_names")
        if not info.get("hub_en_back"): fails.append("hub_en_back")
        if "TSLA" not in (info.get("hub_after_search_tickers") or []): fails.append("search_replace")
        if info.get("hub_three_cards") != 3: fails.append("three_cards")
        if info.get("hub_after_remove_c") != 2: fails.append("remove_c")
        if info.get("preset_tickers") != ["005930", "000660"]: fails.append("preset")
        if "KR:005930" not in info.get("preset_url", "") or "KR:000660" not in info.get("preset_url", ""): fails.append("preset_url")
        if info.get("deep_tickers") != ["NVDA", "MU"]: fails.append("deep_link")
        if info.get("hub_theme_before") == info.get("hub_theme_after"): fails.append("theme_toggle_hub")
        if info.get("spy_theme_before") == info.get("spy_theme_after"): fails.append("theme_toggle_spy")
        if info.get("nvda_theme_before") == info.get("nvda_theme_after"): fails.append("theme_toggle_nvda")
        for k in ("spy", "nvda", "kr"):
            if not info.get(k + "_ko_ok"): fails.append(k + "_ko")
            if not info.get(k + "_en_back"): fails.append(k + "_en_back")
            if info.get(k + "_cards") != 2: fails.append(k + "_cards")
            if not info.get(k + "_cards_side_by_side"): fails.append(k + "_side_by_side")
            if info.get(k + "_axes") != 5: fails.append(k + "_axes")
            if info.get(k + "_faq", 0) < 4: fails.append(k + "_faq")
            if not info.get(k + "_price_first"): fails.append(k + "_price_first")
            if not info.get(k + "_price_before_oneliner"): fails.append(k + "_card_price")
            if not info.get(k + "_axes_below_table"): fails.append(k + "_axes_below")
        if not info.get("kr_ko_h1_names"): fails.append("kr_ko_h1_names")
        for k in ("hub_overflow", "spy_overflow", "nvda_overflow", "kr_overflow"):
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
