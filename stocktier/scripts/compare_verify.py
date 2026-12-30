#!/usr/bin/env python3
"""StockTier Compare v3 — /compare/ · /etf/compare/ · 정적 VS 페이지 Playwright 검증.

  python3 stocktier/scripts/compare_verify.py            # 로컬 정적 서버(site/) 검증 + /workspace/downloads/stocktier-2026-12-30/ 스크린샷
  python3 stocktier/scripts/compare_verify.py --live     # 라이브 stocktierglobal.com 검증

확인 항목 (PC 1280×800 · 모바일 390×844)
  · 상단 내비: 📊 Tier Board · 🔁 ETF Tiers · 🏆 Track Record · ⚔️ (Stock vs Stock | ETF vs ETF) · More ▾(오른쪽 끝)
    브랜드 옆 알약 = 📡 Market Pulse ↗ (/pulse/) · 버튼 구분 테두리 · 가로 넘침 0
  · /compare/: 3종목(삼성전자 + SK하이닉스 + 마이크론) — 카드 5행(헤더·현재가/참고대·한줄평·메타·버튼) y·h 칼정렬,
    3번째 카드 동일 폭 + 가로 스크롤(scroll-snap x mandatory), 중복 표 0, 5대 축 차트 1개(축 5행),
    한국 종목명(코드 미노출), 인기 비교 미국(US) 먼저 → 한국(KR) 다음, 프리셋·검색·복사·딥링크·테마
  · /etf/compare/: 100% ETF 데이터, 인기 비교 전부 ETF 쌍(미국 ETF 먼저 → 한국 ETF 다음 · 한글 ETF명),
    인기 링크 클릭 → 실제 ETF 비교 로드, 3번째 ETF 추가 시 가로 스와이프, KO 전환, ETF 헤더 ⚔️ ETF vs ETF
  · 정적 VS 페이지: 종목명 H1 · 중복 표 0 · 5대 축 차트 1개 · 카드 정렬 · ETF 페이지 '함께 보면 좋은 비교' ETF만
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
OUT_SHOTS = "/workspace/downloads/stocktier-2026-12-30"
PORT = 8796
IGNORE_ERR = ("favicon", "googletagmanager", "googlesyndication", "adsbygoogle", "doubleclick",
              "ERR_ABORTED", "ERR_BLOCKED", "ERR_FAILED", "ERR_NAME", "ERR_INTERNET", "ERR_CONNECTION")

ROW_SELECTORS = (".cmp-card-top", ".cmp-pxblock", ".onetake", ".cmp-card-meta", ".cmp-detail")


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
    return [str(e)[:180] for e in errs if not any(x in str(e) for x in IGNORE_ERR)]


def _boxes(page, sel):
    return page.evaluate("""(s) => Array.from(document.querySelectorAll(s)).map(e => {
        const r = e.getBoundingClientRect();
        return {x: Math.round(r.x), y: Math.round(r.y + window.scrollY), w: Math.round(r.width),
                h: Math.round(r.height), right: Math.round(r.right)};
      })""", sel)


def _aligned(page, scope):
    """카드 5행이 모든 카드에서 같은 y·h (±1px) 인지."""
    out = {}
    for sel in ROW_SELECTORS:
        bs = _boxes(page, scope + " .cmp-card " + sel)
        ys = [b["y"] for b in bs]
        hs = [b["h"] for b in bs]
        out[sel] = bool(bs and len(bs) >= 2 and max(ys) - min(ys) <= 1 and max(hs) - min(hs) <= 1)
    return out


def _nav_check(page, is_etf):
    return page.evaluate("""() => {
      const nav = document.querySelector('.main-nav, .site-nav');
      if (!nav) return null;
      const links = Array.from(nav.querySelectorAll(':scope > a'));
      const more = nav.querySelector('.nav-more');
      const pill = document.querySelector('.brand-switch');
      const nr = nav.getBoundingClientRect();
      const mr = more ? more.getBoundingClientRect() : null;
      const ls = nav.querySelectorAll(':scope > a, :scope > details > summary');
      const bordered = Array.from(ls).filter(e => parseFloat(getComputedStyle(e).borderTopWidth) >= 1).length;
      return {
        items: links.map(a => a.innerText.replace(/\\s+/g, ' ').trim()),
        hrefs: links.map(a => a.getAttribute('href')),
        moreRightGap: mr ? Math.round(nr.right - mr.right) : null,
        moreLeftGap: mr ? Math.round(mr.left - (links.length ? links[links.length - 1].getBoundingClientRect().right : mr.left)) : null,
        bordered: bordered, total: ls.length,
        overflow: nav.scrollWidth - nav.clientWidth,
        pill: pill ? pill.innerText.replace(/\\s+/g, ' ').trim() : '',
        pillHref: pill ? pill.getAttribute('href') : ''
      };
    }""")


def _style_snap(page):
    return page.evaluate("""() => {
      const g = document.querySelector('#cmpResult .cmp-cards-grid');
      if (!g) return null;
      const cs = getComputedStyle(g);
      const cards = Array.from(g.querySelectorAll('.cmp-card'));
      const gr = g.getBoundingClientRect();
      return {
        n: cards.length, sw: g.scrollWidth, cw: g.clientWidth,
        snap: cs.scrollSnapType, ox: cs.overflowX,
        widths: cards.map(c => Math.round(c.getBoundingClientRect().width)),
        thirdOffscreen: cards[2] ? Math.round(cards[2].getBoundingClientRect().left - gr.left) >= g.clientWidth - 2 : null,
        scrollLeft: g.scrollLeft
      };
    }""")


def run(base, out_dir, shot_prefix, save_shots=False):
    os.makedirs(out_dir, exist_ok=True)
    if save_shots:
        os.makedirs(OUT_SHOTS, exist_ok=True)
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
            page.on("pageerror", lambda e: errs.append("pageerror:" + str(e)[:180]))
            page.on("console", lambda m: errs.append("console:" + m.text[:180]) if m.type == "error" else None)
            info = {}

            def shot(name):
                path = os.path.join(OUT_SHOTS if save_shots else out_dir, f"{shot_prefix}_{name}.png")
                page.screenshot(path=path)
                return path

            # ================= /compare/ 3종목 (삼성전자 + SK하이닉스 + 마이크론) =================
            errs.clear()
            page.goto(base + "/compare/?a=KR:005930&b=KR:000660&c=US:MU", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_selector('html[data-cmp-ready="1"]', timeout=30000)
            page.wait_for_timeout(700)
            info["hub_errors"] = _filter_errs(errs)[:5]
            info["hub3_cards"] = page.locator("#cmpResult .cmp-card").count()
            info["hub3_names_en"] = page.locator("#cmpResult .cmp-card .cmp-name").all_inner_texts()
            info["hub3_sub_en"] = page.locator("#cmpResult .cmp-card .cmp-ticker").all_inner_texts()
            info["hub3_summary_en"] = page.locator("#cmpResult .cmp-res-sum").inner_text()[:120]
            info["hub3_table"] = page.locator("#cmpResult .cmp-table").count()
            info["hub3_chart"] = page.locator("#cmpResult .cmp-axchart").count()
            info["hub3_axrows"] = page.locator("#cmpResult .cmp-axrow").count()
            info["hub3_aligned"] = _aligned(page, "#cmpResult")
            g3 = _style_snap(page)
            info["hub3_grid"] = g3
            page.evaluate("() => { const g = document.querySelector('#cmpResult .cmp-cards-grid'); g.scrollLeft = 9999; }")
            page.wait_for_timeout(350)
            info["hub3_scroll_moved"] = page.evaluate("() => document.querySelector('#cmpResult .cmp-cards-grid').scrollLeft")
            page.evaluate("() => { const g = document.querySelector('#cmpResult .cmp-cards-grid'); g.scrollLeft = 0; }")
            page.wait_for_timeout(200)
            info["hub_overflow"] = page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
            info["hub_pop_count"] = page.locator(".cmp-pop-item").count()
            info["hub_pop_first3"] = page.locator(".cmp-pop-item").evaluate_all("els => els.slice(0,3).map(e => e.innerText.replace(/\\n/g, ' | '))")
            info["hub_pop_last2"] = page.locator(".cmp-pop-item").evaluate_all("els => els.slice(-2).map(e => e.innerText.replace(/\\n/g, ' | '))")
            nav = _nav_check(page, False)
            info["hub_nav"] = nav
            info["hub_pill"] = nav and nav.get("pill")
            info["hub_pill_href"] = nav and nav.get("pillHref")

            # KO 전환 — 한국 종목명(코드 미노출)
            page.locator('[data-set-lang="ko"]').first.click()
            page.wait_for_timeout(900)
            info["hub3_names_ko"] = page.locator("#cmpResult .cmp-card .cmp-name").all_inner_texts()
            info["hub3_summary_ko"] = page.locator("#cmpResult .cmp-res-sum").inner_text()[:120]
            info["hub3_chips_ko"] = page.locator("#cmpResult .cmp-res-chips").inner_text().replace("\n", " ")[:140]
            info["hub3_legend_ko"] = page.locator("#cmpResult .cmp-axleg").all_inner_texts()
            info["hub3_visible_codes_ko"] = page.evaluate("() => { const t = document.getElementById('cmpResult').innerText; return ['005930','000660'].filter(c => t.includes(c)); }")
            info["hub_pop_ko_samsung"] = page.locator(".cmp-pop-item").evaluate_all("els => els.some(e => e.innerText.includes('삼성전자 vs SK하이닉스'))")
            info["hub_ko_ok"] = all(x in page.inner_text("body") for x in ("5대 축 점수 비교", "추세", "인기 비교"))
            # 스크롤·스크린샷용: 결과 영역으로
            page.evaluate("() => window.scrollTo(0, 0)")
            page.wait_for_timeout(250)
            if save_shots:
                info["shot_hub_top"] = shot(f"v3_compare_{tag}_top")
            y = page.evaluate("() => { const h = document.querySelector('.site-head, .top, header'); const hh = h ? h.getBoundingClientRect().height : 0; const r = document.querySelector('#cmpResult .cmp-cards-grid'); return Math.max(0, r.getBoundingClientRect().top + window.scrollY - hh - 10); }")
            page.evaluate("(y) => window.scrollTo(0, y)", y)
            page.wait_for_timeout(300)
            info["shot_hub3"] = shot(f"v3_compare_{tag}")
            page.evaluate("() => { const g = document.querySelector('#cmpResult .cmp-cards-grid'); g.scrollLeft = 9999; }")
            page.wait_for_timeout(350)
            info["shot_hub3_right"] = shot(f"v3_compare_{tag}_scroll3")
            page.evaluate("() => { const g = document.querySelector('#cmpResult .cmp-cards-grid'); g.scrollLeft = 0; }")
            page.wait_for_timeout(200)
            if tag == "mobile":
                page.screenshot(path=os.path.join(OUT_SHOTS if save_shots else out_dir, f"{shot_prefix}_v3_compare_{tag}_full.png"), full_page=True)
            page.locator('[data-set-lang="en"]').first.click()
            page.wait_for_timeout(700)
            info["hub_en_back"] = "Five-axis score comparison" in page.inner_text("body")

            # 검색·3번째 추가·삭제·프리셋·복사·딥링크 (기존 기능 회귀)
            page.goto(base + "/compare/", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_selector('html[data-cmp-ready="1"]', timeout=30000)
            page.wait_for_timeout(500)
            info["hub_default_cards"] = page.locator("#cmpResult .cmp-card").count()
            info["hub_default_aligned"] = _aligned(page, "#cmpResult")
            page.locator("#cmpSearchA").click()
            page.locator("#cmpSearchA").fill("TSLA")
            page.wait_for_selector("#cmpDdA .cmp-opt", timeout=8000)
            page.locator("#cmpDdA .cmp-opt").first.click()
            page.wait_for_timeout(450)
            info["hub_after_search_sub"] = page.locator("#cmpResult .cmp-card .cmp-ticker").all_inner_texts()
            page.locator("#cmpAddC").click()
            page.wait_for_timeout(200)
            page.locator("#cmpSearchC").click()
            page.locator("#cmpSearchC").fill("GLD")
            page.wait_for_selector("#cmpDdC .cmp-opt", timeout=8000)
            page.locator("#cmpDdC .cmp-opt").first.click()
            page.wait_for_timeout(500)
            info["hub_add_c_cards"] = page.locator("#cmpResult .cmp-card").count()
            page.locator("#cmpChipC [data-rm]").click()
            page.wait_for_timeout(350)
            info["hub_remove_c_cards"] = page.locator("#cmpResult .cmp-card").count()
            page.locator('.cmp-preset[data-a="KR:005930"]').click()
            page.wait_for_timeout(500)
            info["hub_preset_url"] = page.url
            info["hub_preset_names"] = page.locator("#cmpResult .cmp-card .cmp-name").all_inner_texts()
            page.locator("#cmpCopy").click()
            page.wait_for_timeout(400)
            info["hub_copy_toast"] = page.locator("#cmpToast").inner_text() if page.locator("#cmpToast").count() else ""
            th0 = page.evaluate("() => document.documentElement.getAttribute('data-theme')")
            page.locator("[data-theme-toggle]").first.click()
            page.wait_for_timeout(250)
            th1 = page.evaluate("() => document.documentElement.getAttribute('data-theme')")
            page.locator("[data-theme-toggle]").first.click()
            page.wait_for_timeout(200)
            info["hub_theme_toggled"] = th0 != th1
            page.goto(base + "/compare/?a=US:NVDA&b=US:MU", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_selector('html[data-cmp-ready="1"]', timeout=30000)
            page.wait_for_timeout(450)
            info["hub_deep_sub"] = page.locator("#cmpResult .cmp-card .cmp-ticker").all_inner_texts()

            # ================= 정적 VS 페이지 =================
            errs.clear()
            page.goto(base + "/compare/005930-vs-000660/", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(700)
            info["kr_errors"] = _filter_errs(errs)[:5]
            info["kr_table"] = page.locator(".cmp-table").count()
            info["kr_chart"] = page.locator(".cmp-axchart").count()
            info["kr_axrows"] = page.locator(".cmp-axrow").count()
            info["kr_aligned"] = _aligned(page, ".cmp-cards")
            page.locator('[data-set-lang="ko"]').first.click()
            page.wait_for_timeout(800)
            info["kr_ko_h1"] = page.locator("h1").inner_text()
            info["kr_ko_legend"] = page.locator(".cmp-axleg").all_inner_texts()
            info["kr_ko_visible_codes"] = page.evaluate("() => { const t = document.body.innerText; return ['005930','000660'].filter(c => t.includes(c)); }")
            info["kr_ko_ok"] = all(x in page.inner_text("body") for x in ("5대 축 점수 비교", "자주 묻는 질문"))
            page.locator('[data-set-lang="en"]').first.click()
            page.wait_for_timeout(500)
            info["kr_en_back"] = "Five-axis score comparison" in page.inner_text("body")

            errs.clear()
            page.goto(base + "/compare/spy-vs-qqq/", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(700)
            info["spy_errors"] = _filter_errs(errs)[:5]
            info["spy_table"] = page.locator(".cmp-table").count()
            info["spy_chart"] = page.locator(".cmp-axchart").count()
            info["spy_aligned"] = _aligned(page, ".cmp-cards")
            info["spy_rel_hrefs"] = page.locator(".cmp-rel a").evaluate_all("els => els.map(e => e.getAttribute('href'))")
            info["spy_rel_texts"] = page.locator(".cmp-rel a").all_inner_texts()
            info["spy_overflow"] = page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")

            # ================= /etf/compare/ =================
            # 공유 테마 토글(localStorage stg_theme) 비우기 → 메인=다크 기본, ETF=아이보리 기본
            page.evaluate("() => { try { localStorage.removeItem('stg_theme'); } catch (e) {} }")
            errs.clear()
            page.goto(base + "/etf/compare/", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_selector('html[data-cmp-ready="1"]', timeout=30000)
            page.wait_for_timeout(800)
            info["etf_errors"] = _filter_errs(errs)[:5]
            info["etf_default_cards"] = page.locator("#cmpResult .cmp-card").count()
            info["etf_default_names"] = page.locator("#cmpResult .cmp-card .cmp-name").all_inner_texts()
            info["etf_default_aligned"] = _aligned(page, "#cmpResult")
            info["etf_has_table"] = page.locator("#cmpResult .cmp-table").count()
            info["etf_has_chart"] = page.locator("#cmpResult .cmp-axchart").count()
            info["etf_pop_count"] = page.locator(".cmp-pop-item").count()
            info["etf_pop_all"] = page.locator(".cmp-pop-item").evaluate_all("els => els.map(e => e.innerText.replace(/\\n/g, ' | '))")
            info["etf_pop_hrefs"] = page.locator(".cmp-pop-item").evaluate_all("els => els.map(e => e.getAttribute('href'))")
            info["etf_presets"] = page.locator(".cmp-preset").all_inner_texts()
            enav = _nav_check(page, True)
            info["etf_nav"] = enav
            info["etf_pill"] = enav and enav.get("pill")
            info["etf_pill_href"] = enav and enav.get("pillHref")
            info["etf_overflow"] = page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
            # KO 전환 — 한글 ETF명
            page.locator('[data-set-lang="ko"]').first.click()
            page.wait_for_timeout(1000)
            info["etf_ko_h1"] = page.locator(".cmp-hero h1").inner_text()
            info["etf_ko_pop_first3"] = page.locator(".cmp-pop-item").evaluate_all("els => els.slice(0,3).map(e => e.innerText.replace(/\\n/g, ' | '))")
            info["etf_ko_pop_kr"] = page.locator(".cmp-pop-item").evaluate_all("els => els.slice(-5).map(e => e.innerText.replace(/\\n/g, ' | '))")
            info["etf_ko_visible_codes"] = page.evaluate("() => { const t = document.body.innerText; return ['069500','102110','360750','133690','458730','446720','379800','360200','379810','367380'].filter(c => t.includes(c)); }")
            # 한국 ETF 인기 링크 클릭 → 실제 ETF 데이터 로드
            page.locator('.cmp-pop-item[data-a="KR:069500"]').click()
            page.wait_for_selector('html[data-cmp-ready="1"]', timeout=30000)
            page.wait_for_timeout(800)
            info["etf_kr_click_url"] = page.url
            info["etf_kr_click_names"] = page.locator("#cmpResult .cmp-card .cmp-name").all_inner_texts()
            info["etf_kr_click_sub"] = page.locator("#cmpResult .cmp-card .cmp-ticker").all_inner_texts()
            info["etf_kr_click_summary"] = page.locator("#cmpResult .cmp-res-sum").inner_text()[:100]
            info["etf_kr_click_chart"] = page.locator("#cmpResult .cmp-axchart").count()
            # 3번째 ETF 추가 (TIGER 미국나스닥100 = 133690) → 같은 폭 · 가로 스와이프
            page.locator("#cmpAddC").click()
            page.wait_for_timeout(200)
            page.locator("#cmpSearchC").click()
            page.locator("#cmpSearchC").fill("133690")
            page.wait_for_timeout(600)
            info["etf_dd_c"] = page.locator("#cmpDdC .cmp-opt").all_inner_texts()
            page.locator("#cmpDdC .cmp-opt").first.click()
            page.wait_for_timeout(600)
            info["etf_three_cards"] = page.locator("#cmpResult .cmp-card").count()
            info["etf_three_names"] = page.locator("#cmpResult .cmp-card .cmp-name").all_inner_texts()
            info["etf_three_aligned"] = _aligned(page, "#cmpResult")
            eg3 = _style_snap(page)
            info["etf_three_grid"] = eg3
            page.evaluate("() => { const g = document.querySelector('#cmpResult .cmp-cards-grid'); g.scrollLeft = 9999; }")
            page.wait_for_timeout(350)
            info["etf_three_scroll_moved"] = page.evaluate("() => document.querySelector('#cmpResult .cmp-cards-grid').scrollLeft")
            page.evaluate("() => { const g = document.querySelector('#cmpResult .cmp-cards-grid'); g.scrollLeft = 0; }")
            page.wait_for_timeout(250)
            info["etf_three_visible_codes"] = page.evaluate("() => { const t = document.getElementById('cmpResult').innerText; return ['069500','102110','133690'].filter(c => t.includes(c)); }")
            # 스크린샷 (KO 3종목)
            page.evaluate("() => window.scrollTo(0, 0)")
            page.wait_for_timeout(250)
            if save_shots:
                info["shot_etf_top"] = shot(f"v3_etf_compare_{tag}_top")
            y = page.evaluate("() => { const h = document.querySelector('.site-head, .top, header'); const hh = h ? h.getBoundingClientRect().height : 0; const r = document.querySelector('#cmpResult .cmp-cards-grid'); return Math.max(0, r.getBoundingClientRect().top + window.scrollY - hh - 10); }")
            page.evaluate("(y) => window.scrollTo(0, y)", y)
            page.wait_for_timeout(300)
            info["shot_etf3"] = shot(f"v3_etf_compare_{tag}")
            page.evaluate("() => { const g = document.querySelector('#cmpResult .cmp-cards-grid'); g.scrollLeft = 9999; }")
            page.wait_for_timeout(350)
            info["shot_etf3_right"] = shot(f"v3_etf_compare_{tag}_scroll3")
            page.evaluate("() => { const g = document.querySelector('#cmpResult .cmp-cards-grid'); g.scrollLeft = 0; }")
            page.wait_for_timeout(200)
            if tag == "mobile":
                page.screenshot(path=os.path.join(OUT_SHOTS if save_shots else out_dir, f"{shot_prefix}_v3_etf_compare_{tag}_full.png"), full_page=True)
            # EN 전환 후 미국 ETF 인기 링크 클릭
            page.locator('[data-set-lang="en"]').first.click()
            page.wait_for_timeout(900)
            page.goto(base + "/etf/compare/", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_selector('html[data-cmp-ready="1"]', timeout=30000)
            page.wait_for_timeout(700)
            page.locator('.cmp-pop-item[data-a="US:VOO"]').click()
            page.wait_for_selector('html[data-cmp-ready="1"]', timeout=30000)
            page.wait_for_timeout(600)
            info["etf_us_click_url"] = page.url
            info["etf_us_click_names"] = page.locator("#cmpResult .cmp-card .cmp-name").all_inner_texts()
            info["etf_us_click_summary"] = page.locator("#cmpResult .cmp-res-sum").inner_text()[:100]

            # ================= 헤더 (홈 / ETF 홈) =================
            page.goto(base + "/", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(900)
            info["home_nav"] = _nav_check(page, False)
            info["home_overflow"] = page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
            page.goto(base + "/etf/", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(900)
            info["etf_home_nav"] = _nav_check(page, True)
            info["etf_home_overflow"] = page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")

            res["viewports"][tag] = info
            ctx.close()
        b.close()
    return res


def _fails(info):
    f = []
    for k in ("hub_errors", "kr_errors", "spy_errors", "etf_errors"):
        if info.get(k):
            f.append(k)
    # 상단 내비 · 알약
    for prefix in ("hub_nav", "etf_nav", "home_nav", "etf_home_nav"):
        nv = info.get(prefix) or {}
        if not nv.get("pill", "").startswith("📡"):
            f.append(prefix + "_pill")
        if "pulse" not in (nv.get("pillHref") or ""):
            f.append(prefix + "_pill_href")
        if (nv.get("overflow") or 0) > 1:
            f.append(prefix + "_overflow")
        if nv.get("moreRightGap") is None or nv.get("moreRightGap") > 3:
            f.append(prefix + "_more_right")
        if nv.get("bordered") != nv.get("total"):
            f.append(prefix + "_borders")
    if info.get("home_overflow", 0) > 1:
        f.append("home_overflow")
    if info.get("etf_home_overflow", 0) > 1:
        f.append("etf_home_overflow")
    hnav = info.get("hub_nav") or {}
    if "Stock vs Stock" not in " ".join(hnav.get("items") or []):
        f.append("hub_nav_label")
    enav = info.get("etf_nav") or {}
    if "ETF vs ETF" not in " ".join(enav.get("items") or []):
        f.append("etf_nav_label")
    if not any("compare/" in (h or "") for h in (hnav.get("hrefs") or [])):
        f.append("hub_nav_href")
    if not any(h == "/etf/compare/" for h in (enav.get("hrefs") or [])):
        f.append("etf_nav_href")
    # /compare/ 3종목
    if info.get("hub3_cards") != 3: f.append("hub3_cards")
    if info.get("hub3_table") != 0: f.append("hub3_table")
    if info.get("hub3_chart") != 1 or info.get("hub3_axrows") != 5: f.append("hub3_chart")
    if not all((info.get("hub3_aligned") or {}).values()): f.append("hub3_aligned")
    g = info.get("hub3_grid") or {}
    if not (g.get("n") == 3 and g.get("snap") == "x mandatory" and g.get("sw", 0) > g.get("cw", 0)
            and len(set(g.get("widths") or [])) == 1): f.append("hub3_scroll")
    if info.get("hub3_scroll_moved", 0) <= 0: f.append("hub3_scroll_moved")
    if info.get("hub3_names_ko") != ["삼성전자", "SK하이닉스", "마이크론"]: f.append("hub3_ko_names")
    if "005930" in (info.get("hub3_summary_ko") or "") or "삼성전자" not in (info.get("hub3_summary_ko") or ""): f.append("hub3_ko_summary")
    if info.get("hub3_visible_codes_ko"): f.append("hub3_visible_codes")
    if "Samsung Electronics" not in " ".join(info.get("hub3_names_en") or []): f.append("hub3_en_names")
    if "005930" in (info.get("hub3_summary_en") or ""): f.append("hub3_en_summary_code")
    if not info.get("hub3_legend_ko") or "삼성전자" not in " ".join(info.get("hub3_legend_ko") or []): f.append("hub3_legend")
    if info.get("hub_ko_ok") is not True: f.append("hub_ko_ok")
    if info.get("hub_pop_ko_samsung") is not True: f.append("hub_pop_ko_name")
    if info.get("hub_en_back") is not True: f.append("hub_en_back")
    # 인기 비교 US 먼저 → KR 다음
    p3 = info.get("hub_pop_first3") or []
    if not p3 or any("Korea" in x for x in p3) or not all("United States" in x for x in p3):
        f.append("hub_pop_us_first")
    pl2 = info.get("hub_pop_last2") or []
    if not pl2 or not all("Korea" in x for x in pl2):
        f.append("hub_pop_kr_last")
    if info.get("hub_pop_count") != 17: f.append("hub_pop_count")
    # 회귀 기능
    if info.get("hub_default_cards") != 2 or not all((info.get("hub_default_aligned") or {}).values()): f.append("hub_default")
    if "TSLA" not in (info.get("hub_after_search_sub") or []): f.append("hub_search")
    if info.get("hub_add_c_cards") != 3: f.append("hub_add_c")
    if info.get("hub_remove_c_cards") != 2: f.append("hub_remove_c")
    if ("KR:005930" not in (info.get("hub_preset_url") or "")
            or info.get("hub_preset_names") != ["Samsung Electronics", "SK hynix"]):
        f.append("hub_preset")
    if not info.get("hub_copy_toast"): f.append("hub_copy")
    if not info.get("hub_theme_toggled"): f.append("hub_theme")
    if info.get("hub_deep_sub") != ["NVDA", "MU"]: f.append("hub_deep")
    # 정적 VS
    if info.get("kr_table") != 0 or info.get("kr_chart") != 1 or info.get("kr_axrows") != 5: f.append("kr_static")
    if not all((info.get("kr_aligned") or {}).values()): f.append("kr_aligned")
    if info.get("kr_ko_visible_codes"): f.append("kr_codes")
    if not ("삼성전자" in (info.get("kr_ko_h1") or "") and "SK하이닉스" in (info.get("kr_ko_h1") or "")): f.append("kr_h1")
    if "삼성전자" not in " ".join(info.get("kr_ko_legend") or []): f.append("kr_legend")
    if not info.get("kr_ko_ok") or not info.get("kr_en_back"): f.append("kr_lang")
    if info.get("spy_table") != 0 or info.get("spy_chart") != 1: f.append("spy_static")
    if not all((info.get("spy_aligned") or {}).values()): f.append("spy_aligned")
    rels = " ".join(info.get("spy_rel_hrefs") or [])
    for bad in ("nvda-vs-mu", "aapl-vs-msft", "005930-vs-000660", "amzn-vs-googl"):
        if bad in rels:
            f.append("spy_rel_stock")
            break
    if info.get("spy_overflow", 0) > 1: f.append("spy_overflow")
    # /etf/compare/
    if info.get("etf_default_cards") != 2: f.append("etf_default_cards")
    if not all((info.get("etf_default_aligned") or {}).values()): f.append("etf_default_aligned")
    if info.get("etf_has_table") != 0 or info.get("etf_has_chart") != 1: f.append("etf_chart")
    if info.get("etf_pop_count") != 13: f.append("etf_pop_count")
    pops = info.get("etf_pop_all") or []
    if not all("ETF" in x for x in pops): f.append("etf_pop_not_etf")
    if not (all("United States" in x for x in pops[:8]) and all("Korea" in x for x in pops[8:])):
        f.append("etf_pop_order")
    ph = info.get("etf_pop_hrefs") or []
    if not all("?a=US:" in h or "?a=KR:" in h for h in ph): f.append("etf_pop_href")
    if info.get("etf_ko_h1") != "ETF 나란히 비교": f.append("etf_ko_h1")
    kp = " ".join((info.get("etf_ko_pop_kr") or []))
    for nm in ("KODEX 200 vs TIGER 200", "TIGER 미국S&P500 vs TIGER 미국나스닥100", "TIGER 미국배당다우존스 vs SOL 미국배당다우존스"):
        if nm not in kp:
            f.append("etf_ko_pop_names")
            break
    if info.get("etf_ko_visible_codes"): f.append("etf_visible_codes")
    if "KR:069500" not in (info.get("etf_kr_click_url") or ""): f.append("etf_kr_click_url")
    if info.get("etf_kr_click_names") != ["KODEX 200", "TIGER 200"]: f.append("etf_kr_click_data")
    if "KODEX 200" not in (info.get("etf_kr_click_summary") or ""): f.append("etf_kr_click_summary")
    if info.get("etf_kr_click_chart") != 1: f.append("etf_kr_click_chart")
    if info.get("etf_three_cards") != 3: f.append("etf_three_cards")
    if not all((info.get("etf_three_aligned") or {}).values()): f.append("etf_three_aligned")
    eg = info.get("etf_three_grid") or {}
    if not (eg.get("n") == 3 and eg.get("snap") == "x mandatory" and eg.get("sw", 0) > eg.get("cw", 0)
            and len(set(eg.get("widths") or [])) == 1): f.append("etf_three_scroll")
    if info.get("etf_three_scroll_moved", 0) <= 0: f.append("etf_three_scroll_moved")
    if info.get("etf_three_visible_codes"): f.append("etf_three_codes")
    if "US:VOO" not in (info.get("etf_us_click_url") or ""): f.append("etf_us_click_url")
    if len(info.get("etf_us_click_names") or []) != 2: f.append("etf_us_click_data")
    return f


def main():
    live = "--live" in sys.argv
    if live:
        res = run("https://stocktierglobal.com", OUT_LOCAL, "live_compare", save_shots=True)
        out_json = os.path.join(OUT_LOCAL, "compare_verify_live.json")
    else:
        handler = functools.partial(H, directory=SITE)
        socketserver.TCPServer.allow_reuse_address = True
        srv = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        res = run(f"http://127.0.0.1:{PORT}", OUT_LOCAL, "local_compare", save_shots=True)
        out_json = os.path.join(OUT_LOCAL, "compare_verify_local.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)

    ok_all = True
    for tag, info in res["viewports"].items():
        fails = _fails(info)
        print(f"\n=== [{tag}] {'ALL PASS' if not fails else 'FAIL: ' + ', '.join(fails)} ===")
        for k, v in info.items():
            if k.endswith("_nav"):
                v = {kk: v.get(kk) for kk in ("items", "hrefs", "moreRightGap", "overflow", "bordered", "total", "pill", "pillHref")} if v else v
            print(f"  {k}: {v}")
        ok_all &= not fails
    print("\nRESULT:", "ALL PASS" if ok_all else "FAIL")
    print("json:", out_json)
    if not ok_all:
        sys.exit(1)


if __name__ == "__main__":
    main()
