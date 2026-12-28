#!/usr/bin/env python3
"""Stocktier Global OG 커버 이미지(1200×630) 생성 — og-cover.png.

종목 수·구성 시장 수·지원 언어가 바뀌면 이 스크립트로 다시 그린다.
사용법: python3 stocktier/scripts/make_og_cover.py [--out stocktier/site/og-cover.png]
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
BG = "#090A0D"
GRID = "#12151B"
BORDER = "#20252E"
YELLOW = "#FACC15"
GREEN = "#34D399"
BLUE = "#60A5FA"
PINK = "#FB7185"
WHITE = "#F8FAFC"
MUTED = "#94A3B8"

BOLD_CANDIDATES = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
]
REG_CANDIDATES = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
]


def _font(cands, size):
    for c in cands:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    raise SystemExit(f"font not found: {cands}")


def bold(size):
    return _font(BOLD_CANDIDATES, size)


def reg(size):
    return _font(REG_CANDIDATES, size)


def fit_font(text, maker, size, max_w, min_size=12):
    while size > min_size:
        f = maker(size)
        if f.getlength(text) <= max_w:
            return f
        size -= 1
    return maker(min_size)


def rrect(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def draw_centered(d, cx, cy, text, font, fill, anchor="mm"):
    d.text((cx, cy), text, font=font, fill=fill, anchor=anchor)


def build(out_path: Path) -> None:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # subtle background grid
    for x in range(0, W, 60):
        d.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=GRID, width=1)

    # outer rounded frame
    rrect(d, (22, 22, W - 22, H - 22), 30, fill=BG, outline=BORDER, width=2)
    # redraw grid inside frame lightly is skipped; frame fill covers grid — redraw grid clipped look
    # (draw frame first, then faint grid inside)
    for x in range(60, W - 30, 60):
        d.line([(x, 24), (x, H - 24)], fill="#0D1015", width=1)
    for y in range(60, H - 30, 60):
        d.line([(24, y), (W - 24, y)], fill="#0D1015", width=1)
    rrect(d, (22, 22, W - 22, H - 22), 30, outline=BORDER, width=2)

    # logo mark
    lx, ly, ls = 78, 66, 56
    rrect(d, (lx, ly, lx + ls, ly + ls), 14, fill=YELLOW)
    bar_col = "#0B0D10"
    d.rounded_rectangle((lx + 12, ly + 30, lx + 20, ly + 44), radius=3, fill=bar_col)
    d.rounded_rectangle((lx + 24, ly + 20, lx + 32, ly + 44), radius=3, fill=bar_col)
    d.rounded_rectangle((lx + 36, ly + 12, lx + 44, ly + 44), radius=3, fill=bar_col)

    # wordmark
    f_word = bold(30)
    d.text((lx + ls + 18, ly + 27), "STOCKTIER", font=f_word, fill=WHITE, anchor="lm")
    w1 = f_word.getlength("STOCKTIER")
    d.text((lx + ls + 18 + w1 + 10, ly + 27), "GLOBAL", font=f_word, fill=YELLOW, anchor="lm")

    # url pill
    f_url = bold(20)
    url = "stocktierglobal.com"
    tw = f_url.getlength(url)
    px1 = W - 82
    px0 = px1 - tw - 44
    rrect(d, (px0, ly + 8, px1, ly + 48), 22, fill="#12151B", outline="#2B313C", width=2)
    draw_centered(d, (px0 + px1) / 2, ly + 28, url, f_url, "#CBD5E1")

    # title
    title = "Daily Quant Stock Tiers"
    f_title = fit_font(title, bold, 84, W - 160)
    d.text((78, 180), title, font=f_title, fill=WHITE, anchor="la")
    tbox = d.textbbox((78, 180), title, font=f_title, anchor="la")
    # yellow underline
    d.rounded_rectangle((78, tbox[3] + 22, 78 + 124, tbox[3] + 32), radius=5, fill=YELLOW)

    # subtitle
    sub = "S · A · B · C tier board for 10 markets — US · KR · JP · HK · TW · IN · CA · AU · EU · ID stocks & ETFs"
    f_sub = fit_font(sub, reg, 27, W - 156)
    d.text((78, tbox[3] + 48), sub, font=f_sub, fill="#CBD5E1", anchor="la")

    # tier tiles
    tiles = [
        ("S", "TOP", YELLOW, "#0B0D10"),
        ("A", "STRONG", GREEN, "#06251C"),
        ("B", "NEUTRAL", BLUE, "#0B1E3A"),
        ("C", "WEAK", PINK, "#3A0D16"),
    ]
    ty0, ty1 = 372, 492
    tx, tw_, gap = 78, 148, 20
    for letter, label, color, ink in tiles:
        rrect(d, (tx, ty0, tx + tw_, ty1), 22, fill=color)
        d.text((tx + 26, ty0 + 14), letter, font=bold(66), fill=ink, anchor="la")
        d.text((tx + tw_ - 16, ty1 - 18), label, font=bold(15), fill=ink, anchor="rs")
        tx += tw_ + gap

    # count + breakdown on the right
    rx = tx + 20
    num = "672"
    f_num = bold(70)
    d.text((rx, ty0 + 4), num, font=f_num, fill=YELLOW, anchor="la")
    nw = f_num.getlength(num)
    f_cap = bold(25)
    d.text((rx + nw + 14, ty0 + 38), "stocks scored daily", font=f_cap, fill=WHITE, anchor="ls")

    f_brk = fit_font("US 192 · KR 89 · JP 57 · HK 53 · +6 markets", reg, 20, W - 78 - rx - 4)
    d.text((rx, ty0 + 88), "US 192 · KR 89 · JP 57 · HK 53 · +6 markets", font=f_brk, fill=MUTED, anchor="la")
    d.text((rx, ty0 + 116), "Share on X  @Stocktierglobal", font=bold(22), fill=WHITE, anchor="la")

    # footer
    fy = 558
    f_foot_b = bold(20)
    f_foot = reg(20)
    d.text((78, fy), "STOCKTIER GLOBAL", font=f_foot_b, fill=WHITE, anchor="ls")
    fw = f_foot_b.getlength("STOCKTIER GLOBAL")
    d.text((78 + fw, fy), "  ·  stocktierglobal.com", font=f_foot, fill=MUTED, anchor="ls")
    d.text((W - 78, fy), "5 languages · EN KO JA ZH ID", font=f_foot, fill=MUTED, anchor="rs")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "PNG", optimize=True)
    print(f"saved {out_path} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "site" / "og-cover.png"))
    args = ap.parse_args()
    build(Path(args.out))
