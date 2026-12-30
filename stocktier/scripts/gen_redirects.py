#!/usr/bin/env python3
"""은퇴(retired) URL 301 맵 생성 — stocktier/site/_redirects.

Cloudflare Workers static assets 는 정적 자산 디렉터리의 `_redirects` 파일을 읽어
`<source> <destination> [code]` 규칙을 적용한다(정적 2,000 + 동적 100개 한도).

여기서는 **한 번도 커밋된 적 있으나 지금은 없는 사이트 페이지**(git 이력 ∪ − 현재 파일)만
정확한 정적 규칙으로 301 한다. 와일드카드는 쓰지 않는다 — `_redirects` 는 자산이 있어도
먼저 적용되므로, 와일드카드를 쓰면 현존 페이지까지 가로챈다.

규칙:
  /etf/{market}/{ticker}/  → /etf/?market={market}   (유니버스 개편으로 빠진 ETF 상세)
  /us/{ticker}/            → /etf/us/{ticker}/       (본 보드 → ETF 보드로 옮겨진 ETF 29종)
                             (옮겨진 곳에도 없으면 /etf/?market=us)
  /compare/{pair}/         → /compare/               (순환된 정적 VS 쌍)
각 경로는 끝 슬래시형·무슬래시형 두 가지를 모두 넣는다.

사용: python3 stocktier/scripts/gen_redirects.py [--check]
  --check: 결과가 기존 _redirects 와 다르면 exit 1 (빌드 가드용).
"""
from __future__ import annotations

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # stocktier/
REPO = os.path.dirname(ROOT)
SITE = os.path.join(ROOT, "site")
OUT = os.path.join(SITE, "_redirects")

HEADER = """# StockTier Global — retired URL 301 map (Cloudflare Workers static assets `_redirects`)
# Created 2026-12-31 for Search Console 404 remediation (GSC: /etf/us/GOVT/ · /etf/us/SCZ/).
# Pages retired by the 2026-12-29 reorganization (and later universe changes):
#   · retired ETF detail pages (universe pruned)          → /etf/?market=<mkt>
#   · US board ETFs moved to the ETF board /us/<T>/       → /etf/us/<T>/ or /etf/?market=us
#   · retired static /compare/ VS pairs                   → /compare/
# Exact static rules only (no wildcards: _redirects applies before asset matching).
# Regenerate after a universe change:  python3 stocktier/scripts/gen_redirects.py
# Format: <source> <destination> [301]
"""


def _git(*args):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True, check=True).stdout


def ever_paths():
    """한 번이라도 커밋된 stocktier/site/*/index.html 페이지 경로(/x/y/ 형태)."""
    out = _git("log", "--name-only", "--pretty=format:", "--", "stocktier/site")
    paths = set()
    for line in out.splitlines():
        line = line.strip()
        if not line.startswith("stocktier/site/") or not line.endswith("/index.html"):
            continue
        rel = "/" + line[len("stocktier/site/"):-len("index.html")]
        paths.add(rel)
    return paths


def live_paths():
    paths = set()
    for dp, _dn, fns in os.walk(SITE):
        if "index.html" in fns:
            rel = "/" + os.path.relpath(dp, SITE).replace(os.sep, "/") + "/"
            if rel == "/./":
                rel = "/"
            paths.add(rel)
    return paths


def destination(path: str) -> str | None:
    rel = path.strip("/")
    if path.startswith("/etf/"):
        parts = rel.split("/")
        if len(parts) == 3:
            return f"/etf/?market={parts[1]}"
        return "/etf/"
    if path.startswith("/us/"):
        parts = rel.split("/")
        if len(parts) == 2:
            ticker = parts[1]
            if os.path.isfile(os.path.join(SITE, "etf", "us", ticker, "index.html")):
                return f"/etf/us/{ticker}/"
            return "/etf/?market=us"
        return "/"
    if path.startswith("/compare/"):
        return "/compare/"
    return None


def build_text():
    live = live_paths()
    gone = sorted(p for p in ever_paths() if p not in live)
    groups = {"etf": [], "us": [], "compare": [], "other": []}
    for p in gone:
        dest = destination(p)
        if dest is None:
            continue
        key = p.strip("/").split("/")[0]
        if key not in groups:
            key = "other"
        assert p not in live
        groups[key].append((p, dest))
    lines = [HEADER.rstrip("\n")]
    lines.append(f"# retired paths: {len(gone)} (etf {len(groups['etf'])} · us {len(groups['us'])} · compare {len(groups['compare'])} · other {len(groups['other'])})")
    titles = {
        "etf": "# --- retired ETF detail pages → /etf/?market=<mkt> ---",
        "us": "# --- retired stock-board /us/<ETF>/ ---",
        "compare": "# --- retired static /compare/ pairs → hub ---",
        "other": "# --- other retired pages ---",
    }
    total = 0
    for key in ("etf", "us", "compare", "other"):
        if not groups[key]:
            continue
        lines.append(titles[key])
        for p, dest in groups[key]:
            for src in (p, p.rstrip("/")):
                lines.append(f"{src} {dest} 301")
                total += 1
    lines.append(f"# total rules: {total}")
    return "\n".join(lines) + "\n", total, len(gone)


def main():
    text, total, gone = build_text()
    check = "--check" in sys.argv
    if check:
        cur = open(OUT, encoding="utf-8").read() if os.path.isfile(OUT) else ""
        if cur != text:
            print(f"[FAIL] site/_redirects 가 최신 은퇴 목록과 다릅니다 — python3 stocktier/scripts/gen_redirects.py 로 재생성")
            raise SystemExit(1)
        print(f"[PASS] site/_redirects 최신 ({total} rules · {gone} retired paths)")
        return
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"wrote {OUT} — {total} rules · {gone} retired paths")


if __name__ == "__main__":
    main()
