#!/usr/bin/env python3
"""(개발용) 렌더링 점검 진입점 — 글로벌 개편 후 test_global.py 로 이동했습니다.

  python3 stocktier/src/test_global.py     # 정적 사이트(파일) 렌더링·상세·로그인·투표·댓글·PNG 저장·EN·라이트·와이드
  python3 stocktier/src/test_backend.py    # 미니앱 백엔드 API + 페이지 연동(Flask 서버를 띄워 검증)

Playwright(Chromium)가 필요합니다. 이 작업 환경에서는 LD_LIBRARY_PATH 와 TMPDIR 지정이 필요했습니다.
"""
import os
import runpy
import sys

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    sys.argv = [os.path.join(here, "test_global.py")]
    runpy.run_path(os.path.join(here, "test_global.py"), run_name="__main__")
