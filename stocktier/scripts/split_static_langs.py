#!/usr/bin/env python3
"""정적 가이드·정책 7페이지(about·methodology·glossary·contact·privacy·terms·disclaimer)를
EN 기본 HTML + /data/i18n/{slug}.json 언어팩으로 분리한다. (1회성 · 멱등)

  python3 stocktier/scripts/split_static_langs.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)
import build_seo as bs  # noqa: E402

SLUGS = ["about", "methodology", "glossary", "contact", "privacy", "terms", "disclaimer"]

for slug in SLUGS:
    p = os.path.join(bs.SITE, slug, "index.html")
    text = open(p, encoding="utf-8").read()
    if 'data-i18n="' in text:
        print("skip (already split):", slug)
        continue
    new_html, tr, st = bs.langsplit.split_html(text)
    bs.langsplit.write_json(os.path.join(bs.I18N_DIR, slug + ".json"), tr)
    new_html = bs.add_i18n_meta(new_html, slug)
    with open(p, "w", encoding="utf-8") as f:
        f.write(new_html)
    print(f"split {slug}: {len(text)} -> {len(new_html)} bytes · units {st['units']} · json {len(tr)} keys")
