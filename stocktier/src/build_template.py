#!/usr/bin/env python3
"""site/template.html 조립 — site/_src/head.html + site/_src/script.js → template.html.

template.html 은 빌드 산출물(스크립트·스타일 인라인)이며, 손으로 고칠 때는 _src 를 고친 뒤 이 스크립트를 실행합니다.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
HEAD = os.path.join(SITE, "_src", "head.html")
SCRIPT = os.path.join(SITE, "_src", "script.js")
TEMPLATE = os.path.join(SITE, "template.html")


def assemble():
    if not (os.path.exists(HEAD) and os.path.exists(SCRIPT)):
        return None
    head = open(HEAD, encoding="utf-8").read()
    script = open(SCRIPT, encoding="utf-8").read()
    if "__STOCKTIER_SCRIPT__" not in head:
        raise SystemExit("_src/head.html 에 __STOCKTIER_SCRIPT__ 자리표시자가 없습니다")
    html = head.replace("__STOCKTIER_SCRIPT__", script)
    with open(TEMPLATE, "w", encoding="utf-8") as f:
        f.write(html)
    return TEMPLATE


if __name__ == "__main__":
    p = assemble()
    print("template:", p)
