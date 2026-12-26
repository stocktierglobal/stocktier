#!/usr/bin/env python3
"""글로벌 사이트 렌더링·동작 점검(개발용): 보드/등급변동/상세/기준모달/로그인/투표/댓글/EN/와이드 + PNG 저장."""
import os
import sys
import asyncio
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = "file://" + os.path.join(ROOT, "site", "index.html")
OUT = os.path.join(ROOT, "logs", "shots")
os.makedirs(OUT, exist_ok=True)


def shot(name):
    return os.path.join(OUT, name)


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        ctx = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                        locale="ko-KR", color_scheme="dark", accept_downloads=True)
        page = await ctx.new_page()
        errors = []
        page.on("console", lambda m: errors.append("console:" + m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append("pageerror:" + str(e)))
        await page.goto(HTML)
        await page.wait_for_timeout(700)
        await page.screenshot(path=shot("g01_board_mobile_dark.png"))
        await page.screenshot(path=shot("g02_board_mobile_dark_full.png"), full_page=True)

        movers = await page.eval_on_selector_all(".mchip", "els => els.length")
        tiles = await page.eval_on_selector_all(".tile", "els => els.length")
        print("movers:", movers, "tiles(S+A open):", tiles)
        print("visitors:", await page.inner_text("#visitors"))

        # 티어 변동 첫 종목 칩 → 상세
        await page.click(".mchip")
        await page.wait_for_timeout(700)
        await page.screenshot(path=shot("g03_detail_mobile_dark.png"))
        await page.eval_on_selector("#detail", "e => e.scrollTo(0, 760)")
        await page.wait_for_timeout(200)
        await page.screenshot(path=shot("g04a_detail_verdict.png"))
        await page.eval_on_selector("#detail", "e => e.scrollTo(0, 0)")
        await page.wait_for_timeout(150)
        print("card h:", await page.eval_on_selector("#card", "e => Math.round(e.getBoundingClientRect().height)"))

        # PNG 저장
        async with page.expect_download() as dl_info:
            await page.click("#saveBtn")
        dl = await dl_info.value
        png = shot("scorecard_global_kr_079550.png")
        await dl.save_as(png)
        print("downloaded:", dl.suggested_filename, os.path.getsize(png), "bytes ->", png)

        # 5대 축 판정 · 산출 근거 모달
        await page.click("#basisBtn")
        await page.wait_for_timeout(300)
        await page.screenshot(path=shot("g05_basis_modal.png"))
        await page.click("#basisModal .sheet-close")
        await page.wait_for_timeout(200)

        # 비로그인 투표 → 간편로그인 모달
        await page.eval_on_selector("#community", "e => e.scrollIntoView({block:'start'})")
        await page.wait_for_timeout(200)
        await page.click('.vote-btn.agree')
        await page.wait_for_timeout(300)
        login_open = await page.eval_on_selector("#loginModal", "e => !e.hidden")
        print("login modal opened:", login_open)
        await page.screenshot(path=shot("g06_login_modal.png"))
        await page.click('#providers .prov.kakao')
        await page.fill("#loginNick", "희민")
        await page.check("#chkAge"); await page.check("#chkPrivacy"); await page.check("#chkTerms")
        subs_disabled = await page.eval_on_selector("#loginSubmit", "e => e.disabled")
        print("login submit disabled after consents:", subs_disabled)
        await page.click("#loginSubmit")
        await page.wait_for_timeout(500)
        ratio = await page.inner_text("#community .ratio-legend")
        print("after vote ratio:", ratio.replace("\n", " "))
        await page.fill("#cmtInput", "S등급 갈 만한 흐름이네요. 다만 거래대금이 아직 부족합니다.")
        await page.click("#cmtSubmit")
        await page.wait_for_timeout(400)
        cmts = await page.eval_on_selector_all("#community .cmt", "els => els.length")
        print("comments:", cmts)
        await page.screenshot(path=shot("g07_community_loggedin.png"))

        # 뒤로 → 보드
        await page.click("#backBtn")
        await page.wait_for_timeout(400)
        print("detail hidden:", await page.eval_on_selector("#detail", "e => e.hidden"))

        # 미국 전환
        await page.click('#countrySwitch button[data-market="US"]')
        await page.wait_for_timeout(500)
        await page.screenshot(path=shot("g08_us_board_mobile_dark.png"))
        await page.screenshot(path=shot("g09_us_board_mobile_dark_full.png"), full_page=True)
        print("US movers:", await page.eval_on_selector_all(".mchip", "els => els.length"), "US tiles:", await page.eval_on_selector_all(".tile", "els => els.length"))

        # 레버리지 ETF(TQQQ) 상세
        await page.click('.mchip[data-ticker="TQQQ"]')
        await page.wait_for_timeout(700)
        await page.screenshot(path=shot("g10_us_tqqq_detail.png"))
        await page.screenshot(path=shot("g11_us_tqqq_full.png"), full_page=True)
        warn = await page.eval_on_selector_all("#card .notice.warn", "els => els.map(e => e.textContent)")
        print("TQQQ warnings:", len(warn), warn[:1])
        async with page.expect_download() as dl_info:
            await page.click("#saveBtn")
        dl = await dl_info.value
        png2 = shot("scorecard_global_us_TQQQ.png")
        await dl.save_as(png2)
        print("downloaded:", dl.suggested_filename, os.path.getsize(png2), "bytes")

        # 상세 안 언어 전환 버튼
        await page.click('#detailLang')
        await page.wait_for_timeout(400)
        await page.screenshot(path=shot("g12_us_tqqq_detail_en.png"))
        await page.eval_on_selector("#detail", "e => e.scrollTo(0, 700)")
        await page.wait_for_timeout(200)
        await page.screenshot(path=shot("g12b_us_tqqq_detail_en_scrolled.png"))
        await page.click("#backBtn")
        await page.wait_for_timeout(400)
        await page.screenshot(path=shot("g13_us_board_en.png"))
        await page.eval_on_selector("#visitors", "e => e.scrollIntoView({block:'center'})")
        await page.wait_for_timeout(200)
        await page.screenshot(path=shot("g13b_board_en_footer.png"))
        print("EN title tab:", await page.inner_text(".tier-title b"))
        overflow = await page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
        print("horizontal overflow px (mobile):", overflow)

        # OKX 고정 다크 확인: OS가 라이트여도 배경은 #090A0D 유지
        ctx3 = await browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR", color_scheme="light")
        page3 = await ctx3.new_page()
        await page3.goto(HTML)
        await page3.wait_for_timeout(600)
        await page3.screenshot(path=shot("g14_board_mobile_fixed_dark.png"))
        await page3.click('.tile')
        await page3.wait_for_timeout(500)
        await page3.screenshot(path=shot("g15_detail_mobile_fixed_dark.png"))
        bg = await page3.evaluate("() => getComputedStyle(document.body).backgroundColor")
        print("fixed dark bg (OS light):", bg, "| overflow px:", await page3.evaluate("() => document.documentElement.scrollWidth - window.innerWidth"))
        await ctx3.close()

        # 와이드 데스크톱 다크
        ctx2 = await browser.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=1, locale="ko-KR", color_scheme="dark")
        page2 = await ctx2.new_page()
        await page2.goto(HTML)
        await page2.wait_for_timeout(600)
        await page2.screenshot(path=shot("g16_board_wide_dark.png"))
        await page2.click('.mchip')
        await page2.wait_for_timeout(600)
        await page2.screenshot(path=shot("g17_detail_wide_dark.png"))
        print("wide overflow px:", await page2.evaluate("() => document.documentElement.scrollWidth - window.innerWidth"))
        await ctx2.close()

        print("console errors:", errors[:12])
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
