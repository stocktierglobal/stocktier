#!/usr/bin/env python3
"""좌측 드로어 내비 마이그레이션 — 손 관리 정적 페이지(정책 7 + 검증 기록)의 <head> 에
nav-drawer.css · nav-drawer.js 를 멱등 추가한다.

  · build_seo/guides/compare/etf_build/pulse_build 가 만드는 페이지는 각 빌더가 직접 넣는다.
  · 이 스크립트는 리포에 직접 커밋된 정적 페이지 8개만 손본다.
  · 멱등: 이미 nav-drawer.js 가 있으면 건너뛴다.

  python3 stocktier/scripts/migrate_drawer.py
"""
from __future__ import annotations

import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
SLUGS = ["about", "methodology", "glossary", "contact", "privacy", "terms", "disclaimer", "track-record"]
CSS_LINE = '<link rel="stylesheet" href="../assets/site.css">'
INJECT = '\n<link rel="stylesheet" href="../assets/nav-drawer.css">\n<script src="../assets/nav-drawer.js" data-root="../" data-surface="main" defer></script>'


def migrate(slug: str) -> bool:
    p = os.path.join(SITE, slug, "index.html")
    if not os.path.exists(p):
        return False
    txt = open(p, encoding="utf-8").read()
    if "nav-drawer.js" in txt:
        return False
    if CSS_LINE not in txt:
        return False
    txt = txt.replace(CSS_LINE, CSS_LINE + INJECT, 1)
    with open(p, "w", encoding="utf-8") as f:
        f.write(txt)
    return True


def main():
    changed = [s for s in SLUGS if migrate(s)]
    print(f"drawer migration: {len(changed)} pages updated — {', '.join(changed) or 'none'}")


if __name__ == "__main__":
    main()
