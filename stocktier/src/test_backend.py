#!/usr/bin/env python3
"""미니앱 백엔드(app.py) API + 페이지 연동 점검(개발용).

- 임시 DATA_DIR 로 Flask 서버(127.0.0.1:8765)를 스레드에서 띄워 API를 직접 검증
- Playwright로 http://127.0.0.1:8765/ 페이지를 열어 간편로그인 → 투표 → 댓글 → 새로고침 후 유지 확인
"""
import importlib.util
import os
import shutil
import sys
import threading
import time

import requests
from werkzeug.serving import make_server

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
APP_PATH = os.path.join(ROOT, "mini-apps", "stocktier", "app.py")
TMP_DB_DIR = os.path.join(ROOT, ".tmp_st_db")
PORT = 8765
BASE = f"http://127.0.0.1:{PORT}"


def load_app():
    if os.path.isdir(TMP_DB_DIR):
        shutil.rmtree(TMP_DB_DIR)
    os.makedirs(TMP_DB_DIR, exist_ok=True)
    os.environ["DATA_DIR"] = TMP_DB_DIR
    spec = importlib.util.spec_from_file_location("stocktier_app", APP_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.app


def api_checks():
    ok = True
    def chk(name, cond, detail=""):
        nonlocal ok
        print(f"  [{'PASS' if cond else 'FAIL'}] {name} {detail}")
        ok &= bool(cond)

    # 1) /api/load — 변동성 값 없음
    r = requests.get(BASE + "/api/load")
    j = r.json()
    chk("GET /api/load 고정 메타(방문자 수 없음)", r.status_code == 200 and j.get("ok") and "today" not in j and "total" not in j, str(j))

    # 2) /api/stats — 하루 1회 고유 집계
    ua1 = {"User-Agent": "tester-A"}
    r1 = requests.get(BASE + "/api/stats", headers=ua1).json()
    r2 = requests.get(BASE + "/api/stats", headers=ua1).json()
    r3 = requests.get(BASE + "/api/stats", headers={"User-Agent": "tester-B"}).json()
    chk("GET /api/stats 오늘/누적 방문자", r1["today"] == 1 and r1["total"] == 1 and r2["today"] == 1 and r3["today"] == 2 and r3["total"] == 2,
        f"{r1} → {r3}")

    # 3) 커뮤니티 초기
    j = requests.get(BASE + "/api/community?market=kr&ticker=005930", headers=ua1).json()
    chk("GET /api/community 초기 상태", j["ok"] and j["votes"]["total"] == 0 and j["mine"] is None and j["comments"] == [])

    # 4) 동의 없는 로그인 거부
    r = requests.post(BASE + "/api/auth", json={"provider": "kakao", "nickname": "희민", "agree_age": True, "agree_privacy": False, "agree_terms": True}, headers=ua1)
    chk("POST /api/auth 동의 누락 거부(400)", r.status_code == 400 and r.json().get("error") == "consent_required")

    # 5) 로그인 전 투표 거부
    r = requests.post(BASE + "/api/vote", json={"market": "kr", "ticker": "005930", "vote": "agree"}, headers=ua1)
    chk("POST /api/vote 비로그인 거부(401)", r.status_code == 401 and r.json().get("error") == "auth_required")

    # 6) 로그인
    r = requests.post(BASE + "/api/auth", json={"provider": "kakao", "nickname": "희민", "agree_age": True, "agree_privacy": True, "agree_terms": True}, headers=ua1)
    chk("POST /api/auth 성공", r.status_code == 200 and r.json()["user"] == {"nickname": "희민", "provider": "kakao"}, str(r.json()))

    # 7) 투표 → 전환
    r = requests.post(BASE + "/api/vote", json={"market": "kr", "ticker": "005930", "vote": "agree"}, headers=ua1).json()
    v1 = r["community"]["votes"]
    r = requests.post(BASE + "/api/vote", json={"market": "kr", "ticker": "005930", "vote": "disagree"}, headers={"User-Agent": "tester-B"})
    chk("타 사용자 비로그인 투표 거부", r.status_code == 401)
    requests.post(BASE + "/api/auth", json={"provider": "naver", "nickname": "지영", "agree_age": True, "agree_privacy": True, "agree_terms": True}, headers={"User-Agent": "tester-B"})
    r2 = requests.post(BASE + "/api/vote", json={"market": "kr", "ticker": "005930", "vote": "disagree"}, headers={"User-Agent": "tester-B"}).json()["community"]
    r3 = requests.post(BASE + "/api/vote", json={"market": "kr", "ticker": "005930", "vote": "agree"}, headers={"User-Agent": "tester-B"}).json()["community"]
    chk("POST /api/vote 집계·전환", v1 == {"agree": 1, "disagree": 0, "total": 1} and r2["votes"] == {"agree": 1, "disagree": 1, "total": 2} and r3["votes"] == {"agree": 2, "disagree": 0, "total": 2} and r3["mine"] == "agree",
        f"{v1} → {r2['votes']} → {r3['votes']}")

    # 8) 댓글
    r = requests.post(BASE + "/api/comment", json={"market": "kr", "ticker": "005930", "body": "  "}, headers=ua1)
    chk("POST /api/comment 빈 댓글 거부", r.status_code == 400 and r.json().get("error") == "empty")
    r = requests.post(BASE + "/api/comment", json={"market": "kr", "ticker": "005930", "body": "x" * 501}, headers=ua1)
    chk("POST /api/comment 500자 초과 거부", r.status_code == 400 and r.json().get("error") == "too_long")
    r = requests.post(BASE + "/api/comment", json={"market": "kr", "ticker": "005930", "body": "거래대금 회복이 관건입니다."}, headers=ua1)
    j = r.json()
    chk("POST /api/comment 등록", r.status_code == 200 and len(j["community"]["comments"]) == 1 and j["community"]["comments"][0]["author"] == "희민" and j["community"]["comments"][0]["mine"] is True)
    j2 = requests.get(BASE + "/api/community?market=kr&ticker=005930", headers=ua1).json()
    chk("GET /api/community 댓글 유지·내 투표", len(j2["comments"]) == 1 and j2["mine"] == "agree" and j2["user"]["nickname"] == "희민")

    # 9) 잘못된 입력
    r = requests.get(BASE + "/api/community?market=jp&ticker=7203")
    chk("GET /api/community 잘못된 market 거부", r.status_code == 400)
    r = requests.post(BASE + "/api/vote", json={"market": "kr", "ticker": "005930", "vote": "maybe"}, headers=ua1)
    chk("POST /api/vote 잘못된 vote 거부", r.status_code == 400)
    return ok


def ui_checks():
    from playwright.async_api import async_playwright
    import asyncio
    out = os.path.join(ROOT, "stocktier", "logs", "shots")

    async def run():
        async with async_playwright() as p:
            b = await p.chromium.launch()
            ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR", color_scheme="dark")
            page = await ctx.new_page()
            errs = []
            page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errs.append(str(e)))
            await page.goto(BASE + "/")
            await page.wait_for_timeout(900)
            vis = (await page.inner_text("#visitors")).replace("\n", " ")
            print("  visitors:", vis)
            # 상세 → 로그인 → 투표 → 댓글
            await page.click('.tile[data-mk="KR"][data-ticker="018260"]')
            await page.wait_for_timeout(700)
            await page.eval_on_selector("#community", "e => e.scrollIntoView({block:'start'})")
            await page.wait_for_timeout(300)
            await page.screenshot(path=os.path.join(out, "b01_detail_backend_community.png"))
            await page.click('.vote-btn.disagree')
            await page.wait_for_timeout(300)
            await page.click('#providers .prov.google')
            await page.fill("#loginNick", "테스터")
            await page.check("#chkAge"); await page.check("#chkPrivacy"); await page.check("#chkTerms")
            await page.click("#loginSubmit")
            await page.wait_for_timeout(700)
            legend = (await page.inner_text("#community .ratio-legend")).replace("\n", " ")
            print("  after backend vote ratio:", legend)
            await page.fill("#cmtInput", "서버 저장 댓글 테스트입니다.")
            await page.click("#cmtSubmit")
            await page.wait_for_timeout(700)
            cmt = await page.eval_on_selector_all("#community .cmt", "els => els.map(e => e.textContent.trim().slice(0, 40))")
            ta_val = await page.eval_on_selector("#cmtInput", "e => e.value")
            print("  comments:", cmt, "| textarea cleared:", ta_val == "")
            await page.screenshot(path=os.path.join(out, "b02_detail_backend_after_vote.png"))
            # 새로고침 후 서버 상태 유지 확인
            await page.goto(BASE + "/#stock=KR:018260")
            await page.wait_for_timeout(900)
            await page.eval_on_selector("#community", "e => e.scrollIntoView({block:'start'})")
            await page.wait_for_timeout(300)
            legend2 = (await page.inner_text("#community .ratio-legend")).replace("\n", " ")
            cmt2 = await page.eval_on_selector_all("#community .cmt", "els => els.length")
            chip = await page.eval_on_selector_all("#community .user-chip", "els => els.map(e => e.textContent)")
            print("  after reload ratio:", legend2, "| comments:", cmt2, "| chip:", chip)
            await page.screenshot(path=os.path.join(out, "b03_detail_backend_after_reload.png"))
            print("  console errors:", errs)
            await b.close()
            return legend2, cmt2, chip
    return asyncio.run(run())


def main():
    app = load_app()
    srv = make_server("127.0.0.1", PORT, app, threaded=True)
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    time.sleep(0.5)
    try:
        print("=== API 검증 ===")
        ok = api_checks()
        print("\n=== 페이지 연동 검증(Playwright) ===")
        legend2, cmt2, chip = ui_checks()
        ok = ok and ("비동의 100%" in legend2) and cmt2 == 1 and any("테스터" in c for c in chip)
        print("\n백엔드 종합:", "PASS" if ok else "FAIL")
        sys.exit(0 if ok else 1)
    finally:
        srv.shutdown()


if __name__ == "__main__":
    main()
