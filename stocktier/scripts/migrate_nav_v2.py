#!/usr/bin/env python3
"""상단 메뉴 v2 마이그레이션 — 손 관리 정적 페이지(정책 7 + 검증 기록)의 <nav class="site-nav"> 교체.

  · 핵심 4개: 📊 Tier Board · 🔁 ETF Tiers ↗ · 🏆 Track Record · ⚔️ Stock vs Stock(→ /compare/)
  · 🎮 ChartTier 는 More ▾ 메뉴 안으로 이동 (Guides · Methodology · Glossary · About · Contact 와 함께)
  · 언어팩(/data/i18n/{slug}.json)에 nav_vs (ko·ja·zh·id) 추가

멱등: 이미 v2 마크업이면 건너뛴다.
  python3 stocktier/scripts/migrate_nav_v2.py
"""
from __future__ import annotations

import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
I18N = os.path.join(SITE, "data", "i18n")
SLUGS = ["about", "methodology", "glossary", "contact", "privacy", "terms", "disclaimer", "track-record"]
NAV_VS_PACK = {"ko": "주식 vs 주식", "ja": "株式 vs 株式", "zh": "股票 vs 股票", "id": "Saham vs Saham"}

NAV_TEMPLATE = '''<nav class="site-nav" aria-label="Site menu">
      <a href="../index.html"><span class="ni" aria-hidden="true">📊</span><span data-i18n="1">Tier Board</span></a>
      <a href="../etf/"><span class="ni" aria-hidden="true">🔁</span><span data-i18n="0">ETF Tiers</span><span class="nm-ar" aria-hidden="true">↗</span></a>
      <a href="../track-record/" class="has-id tr-live"{tr_cur}><span class="ni" aria-hidden="true">🏆</span><span data-i18n="2">Track Record</span><span class="tr-live-badge" aria-hidden="true"><i></i><span data-i18n="3">TRACKING</span></span></a>
      <a href="../compare/"{cmp_cur}><span class="ni" aria-hidden="true">⚔️</span><span data-i18n="nav_vs">Stock vs Stock</span></a>
      <details class="nav-more">
        <summary class="nav-more-btn" aria-haspopup="true"><span data-i18n="nav_more">More</span> <span class="nm-caret" aria-hidden="true">▾</span></summary>
        <div class="nav-more-menu">
          <a href="../guides/"><span data-i18n="4">Guides</span></a>
          <a href="../methodology/"{meth_cur}><span data-i18n="5">Methodology</span></a>
          <a href="../glossary/"{glos_cur}><span data-i18n="6">Glossary</span></a>
          <a href="../about/"{about_cur}><span data-i18n="7">About</span></a>
          <a href="../contact/" class="has-id"{contact_cur}><span data-i18n="8">Contact</span></a>
          <a href="../charttier/">🎮 ChartTier</a>
        </div>
      </details>
    </nav>'''


def _cur_for(block: str, href: str) -> str:
    """기존 nav 블록에서 해당 href 링크에 aria-current="page" 가 붙어 있으면 같은 표시를 돌려준다."""
    m = re.search(r'<a [^>]*href="' + re.escape(href) + r'"[^>]*>', block)
    if m and 'aria-current="page"' in m.group(0):
        return ' aria-current="page"'
    return ""


def migrate_page(slug: str) -> bool:
    path = os.path.join(SITE, slug, "index.html")
    if not os.path.exists(path):
        return False
    txt = open(path, encoding="utf-8").read()
    m = re.search(r'<nav class="site-nav".*?</nav>', txt, re.S)
    if not m:
        return False
    old = m.group(0)
    if 'aria-hidden="true">⚔️</span>' in old and 'href="../charttier/">🎮 ChartTier</a>' in old.split("</summary>")[-1]:
        return False  # 이미 v2
    new = NAV_TEMPLATE.format(
        tr_cur=_cur_for(old, "../track-record/"),
        cmp_cur=_cur_for(old, "../compare/"),
        meth_cur=_cur_for(old, "../methodology/"),
        glos_cur=_cur_for(old, "../glossary/"),
        about_cur=_cur_for(old, "../about/"),
        contact_cur=_cur_for(old, "../contact/"),
    )
    txt = txt[:m.start()] + new + txt[m.end():]
    with open(path, "w", encoding="utf-8") as f:
        f.write(txt)

    pack_path = os.path.join(I18N, slug + ".json")
    if os.path.exists(pack_path):
        try:
            pack = json.load(open(pack_path, encoding="utf-8"))
        except Exception:  # noqa: BLE001
            pack = None
        if isinstance(pack, dict) and "nav_vs" not in pack:
            pack["nav_vs"] = dict(NAV_VS_PACK)
            with open(pack_path, "w", encoding="utf-8") as f:
                f.write(json.dumps(pack, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
    return True


def main():
    changed = [s for s in SLUGS if migrate_page(s)]
    print(f"nav v2 migration: {len(changed)} pages updated — {', '.join(changed) or 'none'}")


if __name__ == "__main__":
    main()
