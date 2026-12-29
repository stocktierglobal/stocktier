#!/usr/bin/env python3
"""로컬 정적 서버 + Playwright — '첫 화면 다이어트 & 심플 한줄평' 검증 (모바일 390×844 · PC 1280×800).

  python3 stocktier/scripts/ux_diet_verify.py
스크린샷: /workspace/downloads/stocktier-2026-12-30/{ux_diet_mobile,ux_diet_pc,ux_modal_onetake}.png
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
OUT = "/workspace/downloads/stocktier-2026-12-30"
PORT = 8793
sys.path.insert(0, os.path.join(ROOT, "src"))
import oneliner  # noqa: E402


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


def bbox(pg, sel):
    return pg.evaluate("(s) => { var e=document.querySelector(s); if(!e) return null; var r=e.getBoundingClientRect(); return {x:r.x,y:r.y,w:r.width,h:r.height,top:r.top,bottom:r.bottom}; }", sel)


def main():
    os.makedirs(OUT, exist_ok=True)
    handler = functools.partial(H, directory=SITE)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{PORT}"
    res = {"base": base, "viewports": {}}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for viewport, tag in (({"width": 390, "height": 844}, "mobile"), ({"width": 1280, "height": 800}, "pc")):
            ctx = b.new_context(viewport=viewport, locale="en-US",
                                user_agent=("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Mobile Safari/604.1" if tag == "mobile" else "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36"))
            pg = ctx.new_page()
            errs = []
            pg.on("pageerror", lambda e: errs.append("pageerror:" + str(e)[:200]))
            pg.on("console", lambda m: errs.append("console:" + m.text[:200]) if m.type == "error" and "/api/" not in m.text and "favicon" not in m.text and "ERR_FILE" not in m.text else None)
            info = {}
            # ---------- 본 사이트 홈 ----------
            errs.clear()
            pg.goto(base + "/?lang=en", wait_until="load")
            pg.wait_for_timeout(1200)
            pg.evaluate("() => window.scrollTo(0, 0)")
            pg.wait_for_timeout(150)
            info["nav_overflow"] = pg.evaluate("() => { var n=document.getElementById('mainNav'); return n ? [n.scrollWidth, n.clientWidth] : null; }")
            if tag == "mobile":
                pg.screenshot(path=os.path.join(OUT, "ux_diet_mobile.png"), full_page=False)
            else:
                pg.screenshot(path=os.path.join(OUT, "ux_diet_pc.png"), full_page=False)
            nav = pg.locator("#mainNav > a")
            info["nav_core"] = [nav.nth(i).inner_text().strip() for i in range(nav.count())]
            info["nav_more_present"] = pg.locator("#mainNav details.nav-more summary.nav-more-btn").count()
            info["more_links"] = pg.evaluate("() => Array.from(document.querySelectorAll('#mainNav .nav-more-menu a')).map(a => a.textContent.trim() + '->' + a.getAttribute('href'))")
            info["more_menu_hidden_before"] = pg.locator("#mainNav .nav-more-menu a").first.is_visible()
            pg.locator("#mainNav details.nav-more summary").click()
            pg.wait_for_timeout(200)
            info["more_menu_open"] = pg.locator("#mainNav .nav-more-menu a").first.is_visible()
            info["more_menu_bbox"] = bbox(pg, "#mainNav .nav-more-menu")
            pg.keyboard.press("Escape")
            pg.locator("body").click(position={"x": 5, "y": 400})
            pg.wait_for_timeout(150)
            info["more_menu_closed_outside"] = not pg.locator("#mainNav .nav-more-menu a").first.is_visible()
            # 등급 변동 접힘
            total_chips = pg.locator("#moversBox .mchip").count()
            visible_chips = pg.evaluate("() => Array.from(document.querySelectorAll('#moversBox .mchip')).filter(e => !!(e.offsetWidth || e.offsetHeight || e.getClientRects().length)).length")
            info["movers_total"] = total_chips
            info["movers_visible_collapsed"] = visible_chips
            info["movers_toggle_text"] = pg.locator("#moversToggle").inner_text() if pg.locator("#moversToggle").count() else None
            if pg.locator("#moversToggle").count():
                pg.locator("#moversToggle").click()
                pg.wait_for_timeout(200)
                info["movers_visible_expanded"] = pg.evaluate("() => Array.from(document.querySelectorAll('#moversBox .mchip')).filter(e => !!(e.offsetWidth || e.offsetHeight || e.getClientRects().length)).length")
                info["movers_toggle_text_open"] = pg.locator("#moversToggle").inner_text()
                pg.locator("#moversToggle").click()
                pg.wait_for_timeout(150)
            # B·C 기본 접힘
            info["tier_open"] = pg.evaluate("() => Array.from(document.querySelectorAll('#board section.tier')).map(s => s.getAttribute('data-grade') + ':' + (s.querySelector('.tier-body').hidden ? 'closed' : 'open'))")
            bhead = pg.locator('#board section.tier[data-grade="B"] .tier-head')
            if bhead.count():
                bhead.click()
                pg.wait_for_timeout(150)
                info["b_after_click"] = pg.evaluate("() => { var s=document.querySelector('#board section.tier[data-grade=\\\"B\\\"]'); return s.querySelector('.tier-body').hidden ? 'closed' : 'open'; }")
                bhead.click()
                pg.wait_for_timeout(100)
            # SEO 색인(정적 프리렌더 유지)
            info["prerender_in_dom"] = pg.locator("#seoIndex #prerender").count()
            info["static_tile_links"] = pg.locator("#board a.tile").count()
            info["console_errors_home"] = list(errs)
            # 모달 한줄평
            pg.locator("#board a.tile").first.click()
            pg.wait_for_timeout(700)
            info["modal_open"] = pg.evaluate("() => { var d=document.getElementById('detail'); return !!d && !d.hidden; }")
            info["onetake_text"] = pg.locator("#detailOnetake .ot-text").inner_text() if pg.locator("#detailOnetake .ot-text").count() else None
            info["onetake_state"] = pg.locator("#detailOnetake").get_attribute("data-state")
            info["onetake_lab"] = pg.locator("#detailOnetake .ot-lab").inner_text() if pg.locator("#detailOnetake .ot-lab").count() else None
            info["onetake_bbox"] = bbox(pg, "#detailOnetake")
            info["card_head_bbox"] = bbox(pg, "#card .card-head")
            info["rangebar_bbox"] = bbox(pg, "#card .rangebar")
            if info["onetake_bbox"] and info["card_head_bbox"]:
                info["onetake_above_card"] = info["onetake_bbox"]["bottom"] <= info["card_head_bbox"]["top"] + 1
            if tag == "pc":
                pg.screenshot(path=os.path.join(OUT, "ux_modal_onetake.png"), full_page=False)
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(200)
            # 한글 전환 후 라벨 확인
            pg.goto(base + "/?lang=ko", wait_until="load")
            pg.wait_for_timeout(1000)
            nav = pg.locator("#mainNav > a")
            info["nav_core_ko"] = [nav.nth(i).inner_text().strip() for i in range(nav.count())]
            info["movers_toggle_ko"] = pg.locator("#moversToggle").inner_text() if pg.locator("#moversToggle").count() else None
            pg.locator("#board a.tile").first.click()
            pg.wait_for_timeout(600)
            info["onetake_text_ko"] = pg.locator("#detailOnetake .ot-text").inner_text() if pg.locator("#detailOnetake .ot-text").count() else None
            info["onetake_lab_ko"] = pg.locator("#detailOnetake .ot-lab").inner_text() if pg.locator("#detailOnetake .ot-lab").count() else None
            errs.clear()

            # ---------- ETF 홈 ----------
            pg.goto(base + "/etf/?lang=en", wait_until="load")
            pg.wait_for_timeout(1400)
            nav = pg.locator(".main-nav > a")
            info["etf_nav_core"] = [nav.nth(i).inner_text().strip() for i in range(nav.count())]
            info["etf_more_present"] = pg.locator(".main-nav details.nav-more summary").count()
            info["etf_more_links"] = pg.evaluate("() => Array.from(document.querySelectorAll('.main-nav .nav-more-menu a')).map(a => a.textContent.trim() + '->' + a.getAttribute('href'))")
            pg.locator(".main-nav details.nav-more summary").click()
            pg.wait_for_timeout(200)
            info["etf_more_open"] = pg.locator(".main-nav .nav-more-menu a").first.is_visible()
            info["etf_more_bbox"] = bbox(pg, ".main-nav .nav-more-menu")
            pg.locator(".main-nav details.nav-more summary").click()
            pg.wait_for_timeout(150)
            info["etf_movers_total"] = pg.locator("#moversBox a.mchip").count()
            info["etf_movers_visible_collapsed"] = pg.evaluate("() => Array.from(document.querySelectorAll('#moversBox a.mchip')).filter(e => !!(e.offsetWidth || e.offsetHeight || e.getClientRects().length)).length")
            info["etf_movers_toggle"] = pg.locator("#moversToggle").inner_text() if pg.locator("#moversToggle").count() else None
            if pg.locator("#moversToggle").count():
                pg.locator("#moversToggle").click()
                pg.wait_for_timeout(200)
                info["etf_movers_visible_expanded"] = pg.evaluate("() => Array.from(document.querySelectorAll('#moversBox a.mchip')).filter(e => !!(e.offsetWidth || e.offsetHeight || e.getClientRects().length)).length")
            info["etf_tier_open"] = pg.evaluate("() => Array.from(document.querySelectorAll('#grid section.tier')).map(s => s.getAttribute('data-grade') + ':' + (s.querySelector('.tier-body').hidden ? 'closed' : 'open'))")
            eb = pg.locator('#grid section.tier[data-grade="B"] .tier-head')
            if eb.count():
                eb.click()
                pg.wait_for_timeout(150)
                info["etf_b_after_click"] = pg.evaluate("() => { var s=document.querySelector('#grid section.tier[data-grade=\\\"B\\\"]'); return s.querySelector('.tier-body').hidden ? 'closed' : 'open'; }")
                eb.click()
            info["etf_prerender_in_dom"] = pg.locator("#seoIndex #etfPrerender").count()
            info["etf_static_tiles"] = pg.locator("#grid a.tile-card").count()
            info["console_errors_etf_home"] = list(errs)
            errs.clear()

            # ---------- 정적 페이지들 ----------
            for path in ["/us/AAPL/", "/kr/005930/", "/track-record/", "/about/", "/methodology/", "/guides/", "/etf/us/VIG/", "/etf/kr/069500/", "/etf/methodology/", "/etf/track-record/"]:
                errs.clear()
                pg.goto(base + path, wait_until="load")
                pg.wait_for_timeout(500)
                d = {"errors": list(errs)}
                if path.startswith("/etf/"):
                    d["nav_core"] = pg.evaluate("() => Array.from(document.querySelectorAll('.main-nav > a')).map(a => a.textContent.trim())")
                    d["more"] = pg.locator(".main-nav details.nav-more summary").count()
                else:
                    d["nav_core"] = pg.evaluate("() => Array.from(document.querySelectorAll('nav.site-nav > a')).map(a => a.textContent.trim())")
                    d["more"] = pg.locator("nav.site-nav details.nav-more summary").count()
                ot = pg.locator(".onetake .ot-text")
                if ot.count():
                    d["onetake"] = ot.first.inner_text()[:120]
                    d["onetake_state"] = pg.locator(".onetake").first.get_attribute("data-state")
                    d["onetake_bbox"] = bbox(pg, ".onetake")
                info["page " + path] = d
            res["viewports"][tag] = info
            ctx.close()

        # ---------- JS ↔ Python 한줄평 분류 일치 검증 ----------
        d = json.load(open(os.path.join(SITE, "data", "global_latest.json"), encoding="utf-8"))
        stocks = [s for m in d["markets"].values() for s in (m.get("stocks") or [])]
        slim = [{
            "ticker": s["ticker"], "grade": s.get("grade"), "grade_changed": s.get("grade_changed"),
            "prev": {"grade": (s.get("prev") or {}).get("grade")},
            "unified": s.get("unified") or [],
            "levels": {"support_avg": (s.get("levels") or {}).get("support_avg"), "support_max": (s.get("levels") or {}).get("support_max")},
            "indicators": {"rsi": (s.get("indicators") or {}).get("rsi"), "high250": (s.get("indicators") or {}).get("high250"), "atr_pct": (s.get("indicators") or {}).get("atr_pct")},
            "v8": {"features": {"pos250": ((s.get("v8") or {}).get("features") or {}).get("pos250"), "abv200": ((s.get("v8") or {}).get("features") or {}).get("abv200")}},
            "flags": {"new_listing": (s.get("flags") or {}).get("new_listing"), "bear_align": (s.get("flags") or {}).get("bear_align")},
            "close": s.get("close"),
        } for s in stocks]
        ctx = b.new_context(viewport={"width": 800, "height": 600})
        pg = ctx.new_page()
        pg.goto(base + "/?lang=en", wait_until="load")
        pg.wait_for_timeout(800)
        js_keys = pg.evaluate("(rows) => rows.map(r => window.__stOneLiner(r).key)", slim)
        mism = []
        for s, jk in zip(stocks, js_keys):
            pk = oneliner.classify_stock(s)
            if pk != jk:
                mism.append((s["ticker"], pk, jk))
        res["parity"] = {"n": len(stocks), "mismatch": len(mism), "sample": mism[:10]}
        ctx.close()
        b.close()
    srv.shutdown()
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
