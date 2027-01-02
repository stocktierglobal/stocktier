#!/usr/bin/env python3
"""StockTier — 초기 HTML 프리렌더 (P0-1).

JS 실행 전 크롤러/첫 화면에도 내용이 보이도록 홈·검증 기록의 요약 본문을 정적 HTML로 심는다.
  - 홈: build_site.py 가 __ST_PRERENDER__ 자리표시자에 home_prerender(data) 를 채운다.
  - /track-record/: refresh_track_record() 가 site/track-record/index.html 의
    <!-- TR-PRERENDER:START --> … <!-- TR-PRERENDER:END --> 블록을 site/data/track_record.json 으로 다시 쓴다.
"""
from __future__ import annotations

import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
TR_MARK_A = "<!-- TR-PRERENDER:START -->"
TR_MARK_B = "<!-- TR-PRERENDER:END -->"
US_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MARKET_EN = {"US": "United States", "KR": "Korea", "JP": "Japan", "HK": "Hong Kong / China", "TW": "Taiwan",
             "IN": "India", "CA": "Canada", "AU": "Australia", "EU": "Europe (incl. UK/CH)", "ID": "Indonesia"}


def e(v):
    return html.escape(str(v if v is not None else ""), quote=True)


def us_date(iso):
    try:
        y, m, d = str(iso)[:10].split("-")
        return f"{US_MONTHS[int(m) - 1]} {int(d)}, {y}"
    except Exception:  # noqa: BLE001
        return str(iso or "")


def _pct(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return ""
    return ("+" if f > 0 else "") + f"{f:.2f}%"


def _score(v):
    try:
        f = round(float(v), 1)
    except (TypeError, ValueError):
        return "-"
    return str(int(f)) if f == int(f) else f"{f:.1f}"


def _px(v, cur, dec=2):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return "-"
    if cur == "KRW":
        return f"₩{f:,.0f}"
    if cur == "JPY":
        return f"¥{f:,.0f}"
    if cur == "IDR":
        return f"Rp {f:,.0f}"
    if cur == "INR":
        return f"₹{f:,.2f}"
    if cur == "HKD":
        return f"HK${f:,.2f}"
    if cur == "TWD":
        return f"NT${f:,.2f}"
    if cur == "EUR":
        return f"€{f:,.2f}"
    if cur == "GBP":
        return f"£{f:,.2f}"
    return f"${f:,.2f}"


def _name(s):
    return s.get("name_en") or s.get("name") or s.get("ticker")


def home_prerender(data, initial="US"):
    """홈(/) 초기 HTML용 정적 요약 — 최신 기준일·시장별 등급 분포·상위 티어 종목 링크."""
    meta = data.get("meta") or {}
    markets = data.get("markets") or {}
    order = meta.get("market_order") or list(markets.keys())
    mm = meta.get("markets") or {}
    total = sum(len((markets.get(k) or {}).get("stocks") or []) for k in order if k in markets)
    dates = " · ".join(f"{k} {us_date((mm.get(k) or {}).get('base_date'))}" for k in order if (mm.get(k) or {}).get("base_date"))
    out = ['<section class="prerender" id="prerender" aria-label="StockTier Global daily tier summary">']
    out.append('<p class="pr-kicker">STOCKTIER GLOBAL · DAILY STOCK TIERS</p>')
    out.append(f'<h2>Compare {total} stocks across {len([k for k in order if k in markets])} markets — trend strength, support and resistance levels, and risk — in seconds</h2>')
    out.append('<p class="pr-lede">StockTier Global is a free daily tier board: every trading day each stock is scored 0–100 from its trend and volume record and graded '
               'S · A · B · C, with the key support zone, resistance line and downside reference shown next to it. Read the tier with those price levels and the momentum checks — '
               'a top-tier stock can still dip when short-term momentum fades or the price loses its support zone, so the grade is a starting point for study, not a buy signal.</p>')
    out.append(f'<p class="pr-asof">Latest regular-session close (local exchange date): {e(dates)}</p>')
    out.append('<p>Each stock is scored 0–100 every trading day with the v8 TrendFlow 95:5 engine (six TrendFlow features 95% + relative strength, momentum and valuation 5%) '
               'and graded S · A · B · C. Grades use fixed absolute score cut-offs per market — Korea S ≥ 77.33 / A ≥ 50.57 / B ≥ 31.73, the other nine markets '
               'S ≥ 72.42 / A ≥ 64.42 / B ≥ 33.87 — so a grade is not directly comparable across markets.</p>')

    # 1) 첫 화면 시장(initial)의 상위 티어 종목
    if initial in markets:
        stocks = [s for s in (markets[initial].get("stocks") or []) if s.get("grade") in ("S", "A")]
        stocks.sort(key=lambda s: (-(float(s.get("score") or 0)), s.get("ticker") or ""))
        s_list = [s for s in stocks if s.get("grade") == "S"]
        a_list = [s for s in stocks if s.get("grade") == "A"][:8]
        out.append(f'<h3>{e(MARKET_EN.get(initial, initial))} market — S tier ({len(s_list)})</h3>')
        out.append('<ul class="pr-list">')
        for s in s_list:
            out.append(_li(s, initial))
        out.append('</ul>')
        if a_list:
            out.append(f'<h3>{e(MARKET_EN.get(initial, initial))} market — top A tier</h3>')
            out.append('<ul class="pr-list">')
            for s in a_list:
                out.append(_li(s, initial))
            out.append('</ul>')

    # 2) 전 시장 한눈에
    out.append('<h3>All markets — latest close, tier counts and top S-tier names</h3>')
    out.append('<table class="pr-table"><thead><tr><th>Market</th><th>Close date</th><th>Stocks</th><th>S</th><th>A</th><th>B</th><th>C</th><th>Top S-tier names</th></tr></thead><tbody>')
    for mk in order:
        m = markets.get(mk)
        if not m:
            continue
        ss = m.get("stocks") or []
        cnt = {g: sum(1 for s in ss if s.get("grade") == g) for g in ("S", "A", "B", "C")}
        top = sorted([s for s in ss if s.get("grade") == "S"], key=lambda s: -(float(s.get("score") or 0)))[:4]
        links = ", ".join(f'<a href="/{mk.lower()}/{e(s["ticker"])}/">{e(s.get("ticker"))}</a>' for s in top) or "—"
        out.append(f'<tr><td>{e(MARKET_EN.get(mk, mk))}</td><td>{e(us_date((mm.get(mk) or {}).get("base_date")))}</td>'
                   f'<td>{len(ss)}</td><td>{cnt["S"]}</td><td>{cnt["A"]}</td><td>{cnt["B"]}</td><td>{cnt["C"]}</td><td>{links}</td></tr>')
    out.append('</tbody></table>')
    # 2b) 전 종목 티어별 내부 링크 — C티어(294개)를 포함해 sitemap 단독 고아 페이지를 없앤다
    out.append('<h3>Full tier list by market (S · A · B · C)</h3>')
    for mk in order:
        m = markets.get(mk)
        if not m:
            continue
        ss = m.get("stocks") or []
        if not ss:
            continue
        parts = []
        for g in ("S", "A", "B", "C"):
            gs = [s for s in sorted(ss, key=lambda x: str(x.get("ticker") or "")) if s.get("grade") == g]
            if not gs:
                continue
            links = " · ".join(f'<a href="/{mk.lower()}/{e(s["ticker"])}/">{e(s["ticker"])}</a>' for s in gs)
            parts.append(f'<span class="pr-g">{g} ({len(gs)}):</span> {links}')
        out.append(f'<p class="pr-ctier"><b>{e(MARKET_EN.get(mk, mk))}</b> — ' + ' | '.join(parts) + '</p>')
    etf_n = 0
    for _mk in ("us", "kr", "au", "ca", "hk", "eu", "in", "jp", "tw"):
        try:
            with open(os.path.join(SITE, "etf", "data", f"{_mk}_latest.json"), encoding="utf-8") as _f:
                etf_n += len(json.load(_f).get("stocks") or [])
        except Exception:  # noqa: BLE001
            pass
    etf_link = f"StockTier ETF — {etf_n} ETFs across 9 markets" if etf_n else "StockTier ETF — 9 markets"
    out.append('<p class="pr-more"><a href="/track-record/">Track Record — forward Support-Zone Study</a> · '
               '<a href="/methodology/">Methodology</a> · <a href="/guides/">Guides</a> · '
               f'<a href="/etf/">{etf_link}</a></p>')
    out.append('</section>')
    return "\n".join(out)


def _li(s, mk):
    tk = s.get("ticker")
    return (f'<li><a href="/{mk.lower()}/{e(tk)}/"><b>{e(_name(s))} ({e(tk)})</b></a> — {e(s.get("grade"))} {e(_score(s.get("score")))} · '
            f'{e(_px(s.get("close"), s.get("currency"), s.get("decimals") or 2))} · {e(_pct(s.get("change_pct")))}</li>')


def track_record_prerender(tr):
    """'/track-record/' 초기 HTML용 정적 요약 — 핵심 수치 · 시장별 기준일 · 최근 기록."""
    o = (tr.get("summary") or {}).get("overall") or {}
    bg = (tr.get("summary") or {}).get("by_grade") or {}
    md = tr.get("market_dates") or {}
    sigs = tr.get("signals") or []
    univ = tr.get("universe") or {}
    total = o.get("total") or len(sigs)
    closed = o.get("closed") or 0
    wl = (o.get("win") or 0) + (o.get("loss") or 0)
    win_txt = "Accumulating (fewer than 20 closed cases)" if wl < 20 else f"{(o.get('win_rate') or 0):.1f}%"
    avg_closed = o.get("avg_return_closed")
    avg_txt = "Accumulating" if (avg_closed is None or wl < 20) else f"{avg_closed:+.2f}%"
    avg_open = o.get("avg_return_open")
    dates = [v for v in md.values() if v]
    rng = f"{min(dates)} ~ {max(dates)}" if dates else "-"
    out = ['<section class="prerender" id="trPrerender" aria-label="Track record summary">']
    out.append('<p class="pr-kicker">TRACK RECORD · FORWARD TEST</p>')
    out.append('<h2>Support-Zone Study — Track Record</h2>')
    out.append(f'<p>Updated {e(tr.get("generated_label") or tr.get("generated_at") or "-")} · Market data {e(rng)}'
               + (f' · {int(univ.get("total") or 0)} stocks scanned' if univ.get("total") else "") + '.</p>')
    out.append('<p>Every trading day, stocks whose close falls inside their support zone are recorded and settled at the close under fixed rules '
               f'(+10% study upper bound, −10% lower bound, {int(tr.get("expire_days") or 60)}-day maximum observation). '
               'This is a public quantitative reference record, not a trading signal or investment advice.</p>')
    out.append('<ul class="pr-kpis">'
               f'<li><b>{total}</b><span>Total cases</span></li>'
               f'<li><b>{int(o.get("open") or 0)}</b><span>Open</span></li>'
               f'<li><b>{closed}</b><span>Closed</span></li>'
               f'<li><b>{e(win_txt)}</b><span>Win rate (closed)</span></li>'
               f'<li><b>{e(avg_txt)}</b><span>Avg return (closed)</span></li>'
               f'<li><b>{("—" if avg_open is None else f"{avg_open:+.2f}%")}</b><span>Avg return (open, mark-to-market)</span></li>'
               '</ul>')
    out.append('<p>By tier: ' + ' · '.join(f'{g} {(bg.get(g) or {}).get("total", 0)}' for g in ("S", "A", "B", "C")) + '</p>')
    # 최근 관측(최신 진입일 순)
    recent = sorted(sigs, key=lambda s: (str(s.get("entry_date") or ""), str(s.get("market") or "")), reverse=True)[:12]
    if recent:
        out.append('<h3>Recent entries</h3><table class="pr-table"><thead><tr><th>Date</th><th>Market</th><th>Ticker</th><th>Name</th><th>Grade</th><th>Status</th><th>Recorded close</th><th>Return</th></tr></thead><tbody>')
        for s in recent:
            mk = str(s.get("market") or "").lower()
            tk = str(s.get("ticker") or "")
            nm = (s.get("names") or {}).get("en") or tk
            ret = s.get("return_pct")
            ret_txt = "—" if ret is None else f"{float(ret):+.2f}%"
            href = f'/{mk}/{e(tk)}/' if mk in MARKET_EN else f'/?market={mk}&stock={e(tk)}'
            out.append(f'<tr><td>{e(s.get("entry_date"))}</td><td>{e(mk.upper())}</td><td><a href="{href}">{e(tk)}</a></td>'
                       f'<td>{e(nm)}</td><td>{e(s.get("grade"))}</td><td>{e(s.get("status"))}</td>'
                       f'<td>{e(_px(s.get("entry_price"), s.get("currency"), s.get("decimals") or 2))}</td><td>{e(ret_txt)}</td></tr>')
        out.append('</tbody></table>')
    out.append('<p class="pr-more"><a href="/methodology/">Methodology</a> · <a href="/guides/">Guides</a> · <a href="/">Tier board</a></p>')
    out.append('</section>')
    return "\n".join(out)


def refresh_track_record(site_dir=None):
    """site/track-record/index.html 의 프리렌더 블록을 최신 track_record.json 으로 갱신."""
    site_dir = site_dir or SITE
    page = os.path.join(site_dir, "track-record", "index.html")
    data_p = os.path.join(site_dir, "data", "track_record.json")
    if not (os.path.exists(page) and os.path.exists(data_p)):
        return False
    txt = open(page, encoding="utf-8").read()
    if TR_MARK_A not in txt or TR_MARK_B not in txt:
        return False
    try:
        with open(data_p, encoding="utf-8") as f:
            tr = json.load(f)
    except Exception:  # noqa: BLE001
        return False
    block = TR_MARK_A + "\n" + track_record_prerender(tr) + "\n" + TR_MARK_B
    new = re.sub(re.escape(TR_MARK_A) + r".*?" + re.escape(TR_MARK_B), lambda _m: block, txt, count=1, flags=re.S)
    if new != txt:
        with open(page, "w", encoding="utf-8") as f:
            f.write(new)
        return True
    return False


if __name__ == "__main__":
    print("track-record prerender refreshed:", refresh_track_record())
