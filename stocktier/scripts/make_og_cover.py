#!/usr/bin/env python3
"""StockTier Global OG 커버 이미지(1200×630) 생성 — og-cover.png.

원형 로고(site/logo.png) + 최신 유니버스 수치(`643 Stocks · 535 ETFs · 10 Markets`)를
다크/골드 카드로 그린다. 종목 수·구성 시장 수·지원 언어가 바뀌면 이 스크립트로 다시 그린다.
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
SUB = "#CBD5E1"

SITE_DIR = Path(__file__).resolve().parent.parent / "site"
LOGO_PATH = SITE_DIR / "logo.png"

# 최신 라이브 기준 (2026-12-30): 주식 643종목(10개 시장) + ETF 535종목(9개 시장)
STOCKS = "643"
ETFS = "535"
MARKETS = "10"
BREAKDOWN = "US 163 · KR 89 · JP 57 · HK 53 · +6 markets"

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


def fit_font_width(fn, maker, size, max_w, min_size=12):
    """fn(width) -> text 로 너비를 재면서 폰트 크기를 맞춘다(색 구간이 나뉜 혼합 텍스트용)."""
    while size > min_size:
        f = maker(size)
        if fn(f) <= max_w:
            return f
        size -= 1
    return maker(min_size)


def rrect(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def draw_centered(d, cx, cy, text, font, fill, anchor="mm"):
    d.text((cx, cy), text, font=font, fill=fill, anchor=anchor)


def circular_logo(size: int) -> Image.Image | None:
    if not LOGO_PATH.exists():
        return None
    lg = Image.open(LOGO_PATH).convert("RGBA").resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    mask = mask.resize((size, size), Image.LANCZOS)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(lg, (0, 0), mask)
    return out


def build(out_path: Path) -> None:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # subtle background grid
    for x in range(0, W, 60):
        d.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=GRID, width=1)

    # outer rounded frame with faint inner grid
    rrect(d, (22, 22, W - 22, H - 22), 30, fill=BG, outline=BORDER, width=2)
    for x in range(60, W - 30, 60):
        d.line([(x, 24), (x, H - 24)], fill="#0D1015", width=1)
    for y in range(60, H - 30, 60):
        d.line([(24, y), (W - 24, y)], fill="#0D1015", width=1)
    rrect(d, (22, 22, W - 22, H - 22), 30, outline=BORDER, width=2)

    # circular logo + wordmark
    lx, ly, ls = 70, 54, 82
    logo = circular_logo(ls)
    if logo is not None:
        img.paste(logo, (lx, ly), logo)
    else:
        rrect(d, (lx, ly, lx + ls, ly + ls), ls // 2, fill=YELLOW)
    f_word = bold(31)
    d.text((lx + ls + 18, ly + 32), "STOCKTIER", font=f_word, fill=WHITE, anchor="lm")
    w1 = f_word.getlength("STOCKTIER")
    d.text((lx + ls + 18 + w1 + 10, ly + 32), "GLOBAL", font=f_word, fill=YELLOW, anchor="lm")
    d.text((lx + ls + 18, ly + 62), "Global stock & ETF quantitative tier board", font=reg(17), fill=MUTED, anchor="lm")

    # url pill (top-right)
    f_url = bold(20)
    url = "stocktierglobal.com"
    tw = f_url.getlength(url)
    px1 = W - 70
    px0 = px1 - tw - 44
    rrect(d, (px0, ly + 20, px1, ly + 60), 22, fill="#12151B", outline="#2B313C", width=2)
    draw_centered(d, (px0 + px1) / 2, ly + 40, url, f_url, SUB)

    # hero line — 643 Stocks · 535 ETFs · 10 Markets (mixed colors)
    def hero_parts(f):
        return [
            (f"{STOCKS} Stocks", f, WHITE),
            (" · ", f, "#64748B"),
            (f"{ETFS} ETFs", f, YELLOW),
            (" · ", f, "#64748B"),
            (f"{MARKETS} Markets", f, WHITE),
        ]

    hero_font = fit_font_width(lambda f: sum(f.getlength(t) for t, _f, _c in hero_parts(f)), bold, 72, W - 140)
    hx, hy = 70, 168
    for txt, fnt, col in hero_parts(hero_font):
        d.text((hx, hy), txt, font=fnt, fill=col, anchor="la")
        hx += fnt.getlength(txt)
    hero_w = hx - 70
    # gold underline
    d.rounded_rectangle((70, hy + 92, 70 + min(hero_w, 420) * 0.34, hy + 102), radius=5, fill=YELLOW)

    # subtitle
    sub = "Daily S·A·B·C quantitative tiers — 10 stock markets & 9 ETF markets, scored every day with the same rules"
    f_sub = fit_font(sub, reg, 25, W - 144)
    d.text((70, hy + 122), sub, font=f_sub, fill=SUB, anchor="la")

    # tier tiles (bottom-left)
    tiles = [
        ("S", "TOP", YELLOW, "#0B0D10"),
        ("A", "STRONG", GREEN, "#06251C"),
        ("B", "NEUTRAL", BLUE, "#0B1E3A"),
        ("C", "WEAK", PINK, "#3A0D16"),
    ]
    ty0, ty1 = 388, 506
    tx, tw_, gap = 70, 140, 18
    for letter, label, color, ink in tiles:
        rrect(d, (tx, ty0, tx + tw_, ty1), 22, fill=color)
        d.text((tx + 24, ty0 + 12), letter, font=bold(62), fill=ink, anchor="la")
        d.text((tx + tw_ - 14, ty1 - 16), label, font=bold(14), fill=ink, anchor="rs")
        tx += tw_ + gap

    # right side breakdown
    rx = tx + 20
    f_brk = fit_font(BREAKDOWN, bold, 23, W - 70 - rx)
    d.text((rx, ty0 + 6), BREAKDOWN, font=f_brk, fill=WHITE, anchor="la")
    brk2 = "643 stocks · 535 ETFs · 5 languages EN KO JA ZH ID"
    f_brk2 = fit_font(brk2, reg, 19, W - 70 - rx)
    d.text((rx, ty0 + 48), brk2, font=f_brk2, fill=MUTED, anchor="la")
    d.text((rx, ty0 + 84), "Share on X  @Stocktierglobal", font=bold(21), fill=WHITE, anchor="la")

    # footer
    fy = 570
    f_foot_b = bold(20)
    f_foot = reg(20)
    d.text((70, fy), "STOCKTIER GLOBAL", font=f_foot_b, fill=WHITE, anchor="ls")
    fw = f_foot_b.getlength("STOCKTIER GLOBAL")
    d.text((70 + fw, fy), "  ·  stocktierglobal.com", font=f_foot, fill=MUTED, anchor="ls")
    d.text((W - 70, fy), "stocks 643 · ETFs 535 · 10 markets", font=f_foot, fill=MUTED, anchor="rs")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "PNG", optimize=True)
    print(f"saved {out_path} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(SITE_DIR / "og-cover.png"))
    args = ap.parse_args()
    build(Path(args.out))
