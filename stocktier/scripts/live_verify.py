#!/usr/bin/env python3
"""라이브(stocktierglobal.com) Playwright 검증 — 모바일 390×844 · PC 1280×800 + 스크린샷 저장."""
import json
import os
import sys

from playwright.sync_api import sync_playwright

OUT = "/workspace/downloads/stocktier-2026-12-30"
os.makedirs(OUT, exist_ok=True)
BASE = "https://stocktierglobal.com"


def run():
    res = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for vp, tag in (({"width": 390, "height": 844}, "mobile"), ({"width": 1280, "height": 800}, "pc")):
            ctx = b.new_context(viewport=vp)
            page = ctx.new_page()
            errs = []
            page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:160]))
            page.on("console", lambda m: errs.append("console: " + m.text[:160]) if m.type == "error" else None)
            for path in ["/", "/track-record/", "/etf/", "/etf/track-record/", "/etf/us/SPY/", "/etf/calculator/", "/kr/005930/", "/about/", "/charttier/"]:
                errs.clear()
                page.goto(BASE + path, wait_until="domcontentloaded", timeout=45000)
                page.wait_for_timeout(2500 if tag == "pc" or path == "/" else 1500)
                info = {"console_errors": list(errs)}
                if path == "/":
                    n = page.locator("a.tile").count()
                    info["tiles"] = n
                    info["tile_href"] = page.locator("a.tile").first.get_attribute("href") if n else None
                    info["prerender_left"] = page.locator("#prerender").count()
                    if n:
                        page.locator("a.tile").first.click()
                        page.wait_for_timeout(700)
                        info["modal_open"] = page.evaluate("() => { var d=document.getElementById('detail'); return !!d && !d.hidden; }")
                        info["url_after_click"] = page.url
                        if tag == "pc":
                            page.screenshot(path=os.path.join(OUT, "live_pc_home_modal.png"))
                        page.keyboard.press("Escape")
                        page.wait_for_timeout(200)
                    if tag == "pc":
                        page.screenshot(path=os.path.join(OUT, "live_pc_home.png"))
                    else:
                        page.screenshot(path=os.path.join(OUT, "live_mobile_home.png"))
                if path == "/etf/calculator/":
                    gh = page.locator(".g-hint")
                    info["g_hint_visible"] = gh.first.is_visible() if gh.count() else None
                    if tag == "pc":
                        page.screenshot(path=os.path.join(OUT, "live_pc_etf_calculator.png"))
                    else:
                        page.screenshot(path=os.path.join(OUT, "live_mobile_etf_calculator.png"))
                if path == "/etf/":
                    info["etf_tiles"] = page.locator("a.tile-card").count()
                    info["tile_href"] = page.locator("a.tile-card").first.get_attribute("href") if info["etf_tiles"] else None
                    if tag == "pc":
                        page.screenshot(path=os.path.join(OUT, "live_pc_etf_home.png"))
                if path == "/etf/track-record/":
                    info["kpis"] = page.locator(".tr-kpi").count()
                    info["rows"] = page.locator(".tr-row").count()
                    info["title"] = page.locator("#trHeroTitle").inner_text()[:60]
                    if tag == "pc":
                        page.screenshot(path=os.path.join(OUT, "live_pc_etf_track_record.png"))
                if path == "/track-record/":
                    info["kpis"] = page.locator("#kpis > *").count()
                    info["prerender_left"] = page.locator("#trPrerender").count()
                if path == "/etf/us/SPY/":
                    info["card"] = page.locator("#card").count()
                    info["body_len"] = len(page.inner_text("body"))
                if path == "/about/":
                    info["en_body_len"] = len(page.inner_text("body"))
                    page.locator('[data-set-lang="ko"]').first.click()
                    page.wait_for_timeout(700)
                    info["ko_switch_ok"] = "운영 주체" in page.inner_text("body")
                    page.locator('[data-set-lang="en"]').first.click()
                    page.wait_for_timeout(400)
                if path == "/charttier/":
                    info["privacy_link"] = page.locator("#footPrivacyLink").count()
                    info["terms_link"] = page.locator("#footTermsLink").count()
                    info["footer_visible"] = page.locator(".foot").is_visible() if page.locator(".foot").count() else None
                    page.locator(".foot").scroll_into_view_if_needed()
                    page.wait_for_timeout(300)
                    if tag == "pc":
                        page.screenshot(path=os.path.join(OUT, "live_pc_charttier_footer.png"))
                    else:
                        page.screenshot(path=os.path.join(OUT, "live_mobile_charttier_footer.png"))
                if path == "/kr/005930/":
                    body = page.inner_text("body")
                    info["samsung_3x"] = body.count("Samsung Electronics runs semiconductors")
                    info["body_len"] = len(body)
                res[f"{tag} {path}"] = info
            ctx.close()
        b.close()
    print(json.dumps(res, ensure_ascii=False, indent=1))
    with open(os.path.join(OUT, "live_verify.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    run()
