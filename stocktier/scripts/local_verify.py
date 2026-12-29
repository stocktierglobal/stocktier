#!/usr/bin/env python3
"""로컬 정적 서버 + Playwright 검증 (배포 전 구조 확인용)."""
import functools
import http.server
import json
import os
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "site"))
PORT = 8791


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


def main():
    handler = functools.partial(H, directory=SITE)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{PORT}"
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for viewport, tag in (({"width": 390, "height": 844}, "mobile"), ({"width": 1280, "height": 800}, "pc")):
            ctx = b.new_context(viewport=viewport, user_agent=("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Mobile Safari/604.1" if tag == "mobile" else "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131 Safari/537.36"))
            pg = ctx.new_page()
            errs = []
            pg.on("pageerror", lambda e: errs.append("pageerror:" + str(e)))
            pg.on("console", lambda m: errs.append("console:" + m.text) if m.type == "error" and "/api/" not in m.text and "favicon" not in m.text else None)
            for path in ["/", "/track-record/", "/etf/", "/etf/track-record/", "/etf/us/SPY/", "/etf/calculator/", "/kr/005930/", "/about/", "/methodology/"]:
                errs.clear()
                pg.goto(base + path, wait_until="load")
                pg.wait_for_timeout(900)
                info = {"errors": list(errs)}
                if path == "/":
                    info["tiles"] = pg.locator("a.tile").count()
                    info["tile_href"] = pg.locator("a.tile").first.get_attribute("href") if pg.locator("a.tile").count() else None
                    info["prerender_gone"] = pg.locator("#prerender").count() == 0
                    if info["tiles"]:
                        pg.locator("a.tile").first.click()
                        pg.wait_for_timeout(500)
                        info["modal_open"] = pg.evaluate("() => !!document.querySelector('#detailModal') && !document.querySelector('#detailModal').hidden")
                        pg.keyboard.press("Escape")
                if path == "/kr/005930/":
                    body = pg.inner_text("body")
                    info["en_text_len"] = len(body)
                    info["has_samsung_3x"] = body.count("Samsung Electronics runs semiconductors")
                if path == "/about/":
                    info["en_default_has_ko"] = "운영 주체" in pg.inner_text("body")
                    pg.locator('[data-set-lang="ko"]').first.click()
                    pg.wait_for_timeout(600)
                    t = pg.inner_text("body")
                    info["ko_switched"] = "운영 주체" in t
                    info["ko_title"] = pg.title()[:60]
                if path == "/etf/calculator/":
                    info["g_hint_visible"] = pg.locator(".g-hint").first.is_visible() if pg.locator(".g-hint").count() else None
                if path == "/etf/us/SPY/":
                    info["cards"] = pg.locator("#card").count()
                    txt = pg.inner_text("body")
                    info["has_asym"] = "비대칭" in txt or "asymmetric" in txt.lower()
                if path == "/etf/":
                    info["etf_tiles"] = pg.locator("a.tile-card").count()
                    info["first_href"] = pg.locator("a.tile-card").first.get_attribute("href") if pg.locator("a.tile-card").count() else None
                out[f"{tag} {path}"] = info
            ctx.close()
        b.close()
    srv.shutdown()
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
