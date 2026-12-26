#!/usr/bin/env python3
"""미국 181종목/ETF + 지수 일괄 수집 (Yahoo Finance chart / quoteSummary).

수집 산출물 (stocktier/data/raw_us/):
  chart/{symbol}.json       Yahoo chart API 원본 응답 (range=1y, interval=1d)
  daily/{ticker}.json       정규화 일봉 OHLCV (KR 파이프라인과 동일 포맷)
  index/{CODE}.json         지수 일봉 (^GSPC·^IXIC·^DJI·^NDX·^SOX)
  fundamentals/{ticker}.json  PER·PBR·EPS·배당수익률·시총·섹터/업종·거래소
  peers.json                섹터별 PER/PBR 시총 가중 조화평균 (가치 축 비교 기준)
  fetch_report.json         종목별 수집 상태(거래일 수·기간·상태·비고)

사용법:
  python3 stocktier/src/fetch_us.py            # 전체 수집
  python3 stocktier/src/fetch_us.py --reuse    # 기존 chart 응답이 있으면 재사용
  python3 stocktier/src/fetch_us.py --refresh  # 기존 chart·fundamentals 캐시를 무시하고 새로 수집 (매일 자동 갱신용)
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import subprocess
import sys
import time
import urllib.parse

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw_us")
UA = "Mozilla/5.0"
COOKIE = "/tmp/st_yahoo_cookie.txt"

SECTOR_KO = {
    "Technology": "기술",
    "Communication Services": "커뮤니케이션 서비스",
    "Consumer Cyclical": "경기소비재",
    "Consumer Defensive": "필수소비재",
    "Financial Services": "금융",
    "Healthcare": "헬스케어",
    "Industrials": "산업재",
    "Energy": "에너지",
    "Basic Materials": "소재",
    "Real Estate": "부동산",
    "Utilities": "유틸리티",
}
GROUP_LABEL = {
    "etf": ("Index · Dividend · Sector ETF", "지수·배당·섹터 ETF"),
    "lev": ("Leveraged · Inverse ETF", "레버리지·인버스 ETF"),
    "ai": ("AI · Semiconductors · Memory · Foundry", "AI·반도체·메모리·파운드리"),
    "big": ("Big Tech · Platforms · High-Vol Growth", "빅테크·플랫폼·고변동 성장주"),
    "bal": ("Balanced Sector Leaders", "균형형 섹터 주도주"),
}
KIND_LABEL = {
    "etf": ("Index / Dividend / Sector ETF", "지수·배당·섹터 ETF"),
    "lev": ("Leveraged ETF (daily 3x)", "레버리지 ETF (일간 3배)"),
    "inv": ("Inverse ETF (daily -3x)", "인버스 ETF (일간 -3배)"),
    "stock": ("US Stock", "미국 주식"),
}


def run_curl(args, timeout=40):
    try:
        p = subprocess.run(["curl", "-s", "-m", str(timeout), "-w", "\n__HTTP__%{http_code}", "-A", UA] + args,
                           capture_output=True, text=True, timeout=timeout + 10)
        out = p.stdout
        code = 0
        if "\n__HTTP__" in out:
            out, c = out.rsplit("\n__HTTP__", 1)
            try:
                code = int(c.strip())
            except Exception:
                code = 0
        return out, code
    except Exception:
        return "", 0


def refresh_crumb():
    if os.path.exists(COOKIE):
        try:
            os.remove(COOKIE)
        except OSError:
            pass
    run_curl(["-c", COOKIE, "https://fc.yahoo.com", "-o", "/dev/null"], timeout=20)
    out, _ = run_curl(["-b", COOKIE, "-c", COOKIE, "https://query1.finance.yahoo.com/v1/test/getcrumb"], timeout=20)
    out = (out or "").strip()
    if out.startswith("{") or not out or len(out) > 40:
        return None
    return out


def fetch_chart(symbol, rng="1y"):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(symbol)}?range={rng}&interval=1d&events=div,split"
    for attempt in range(6):
        txt, code = run_curl([url])
        if code == 200:
            try:
                d = json.loads(txt)
                if d.get("chart", {}).get("result"):
                    return d
            except Exception:
                pass
        time.sleep(4.0 if code == 429 else 1.0 * (attempt + 1))
    return None


def fetch_summary(symbol, crumb_holder):
    mods = "summaryDetail,defaultKeyStatistics,assetProfile,price,quoteType"
    for attempt in range(4):
        if not crumb_holder.get("crumb"):
            crumb_holder["crumb"] = refresh_crumb()
        crumb = crumb_holder.get("crumb")
        if not crumb:
            time.sleep(1.0)
            continue
        url = (f"https://query1.finance.yahoo.com/v10/finance/quoteSummary/{urllib.parse.quote(symbol)}"
               f"?modules={mods}&crumb={urllib.parse.quote(crumb)}")
        txt, code = run_curl(["-b", COOKIE, f"{url}"])
        if code == 200:
            try:
                d = json.loads(txt)
                res = d.get("quoteSummary", {}).get("result")
                if res:
                    return res[0]
            except Exception:
                pass
        # crumb/cookie 만료·레이트리밋 → 쿠키 갱신 후 재시도
        crumb_holder["crumb"] = None
        time.sleep(4.0 if code == 429 else 1.0 * (attempt + 1))
    return None


def raw(v):
    if isinstance(v, dict):
        return v.get("raw")
    return v


def ymd(ts, offset):
    return dt.datetime.fromtimestamp(ts, dt.timezone(dt.timedelta(seconds=offset or 0))).strftime("%Y%m%d")


def parse_chart(d):
    r = d["chart"]["result"][0]
    m = r["meta"]
    ts = r.get("timestamp") or []
    q = (r.get("indicators", {}).get("quote") or [{}])[0]
    off = m.get("gmtoffset", 0)
    bars = []
    for i, t in enumerate(ts):
        c = (q.get("close") or [None])[i] if i < len(q.get("close") or []) else None
        if c is None:
            continue
        bars.append({
            "localDate": ymd(t, off),
            "openPrice": float(q["open"][i]) if q["open"][i] is not None else float(c),
            "highPrice": float(q["high"][i]) if q["high"][i] is not None else float(c),
            "lowPrice": float(q["low"][i]) if q["low"][i] is not None else float(c),
            "closePrice": float(c),
            "accumulatedTradingVolume": int(q["volume"][i] or 0) if q.get("volume") else 0,
        })
    bars.sort(key=lambda b: b["localDate"])
    return bars, m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reuse", action="store_true")
    ap.add_argument("--refresh", action="store_true", help="기존 chart·fundamentals 캐시를 무시하고 새로 수집")
    ap.add_argument("--stage", default="all", choices=["all", "chart", "fundamentals", "post"])
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    market = yaml.safe_load(open(os.path.join(ROOT, "config", "markets", "us.yaml"), encoding="utf-8"))
    rows = list(csv.DictReader(open(os.path.join(ROOT, "config", "universe", "us.csv"), encoding="utf-8-sig")))
    for d in ("chart", "daily", "index", "fundamentals"):
        os.makedirs(os.path.join(RAW, d), exist_ok=True)

    index_codes = [ix["code"] for ix in market["indices"]]
    bench_codes = sorted({r["benchmark"] for r in rows} | set(market.get("benchmarks", {}).keys()))
    symbols = [r["ticker"] for r in rows] + sorted(set(index_codes + bench_codes))

    # 1) 차트 수집
    chart_meta = {}
    done = 0
    for k, sym in enumerate(symbols):
        safe = sym.strip("^")
        cpath = os.path.join(RAW, "chart", f"{safe}.json")
        d = None
        if os.path.exists(cpath) and not args.refresh:
            try:
                d = json.load(open(cpath, encoding="utf-8"))
            except Exception:
                d = None
        if d is None:
            if args.limit and done >= args.limit:
                print("  (limit reached)")
                return
            d = fetch_chart(sym)
            if d is not None:
                json.dump(d, open(cpath, "w", encoding="utf-8"), ensure_ascii=False)
                done += 1
            time.sleep(0.35)
        if d is None:
            print(f"  [FAIL] chart {sym}", file=sys.stderr)
            continue
        bars, meta = parse_chart(d)
        if sym.startswith("^"):
            json.dump(bars, open(os.path.join(RAW, "index", f"{safe}.json"), "w", encoding="utf-8"), ensure_ascii=False)
        else:
            json.dump(bars, open(os.path.join(RAW, "daily", f"{sym}.json"), "w", encoding="utf-8"), ensure_ascii=False)
        chart_meta[sym] = {
            "exchange": meta.get("fullExchangeName") or meta.get("exchangeName"),
            "currency": meta.get("currency"),
            "instrumentType": meta.get("instrumentType"),
            "longName": meta.get("longName") or meta.get("shortName"),
            "bars": len(bars),
            "first": bars[0]["localDate"] if bars else None,
            "last": bars[-1]["localDate"] if bars else None,
            "price": meta.get("regularMarketPrice"),
        }
        print(f"  chart {sym:<6} {len(bars):>4} bars  {chart_meta[sym]['first']}~{chart_meta[sym]['last']}  "
              f"last close {bars[-1]['closePrice'] if bars else '-'}", flush=True)

    if args.stage == "chart":
        print("chart stage done")
        return

    # 2) 펀더멘털 수집
    crumb_holder = {"crumb": None}
    fdone = 0
    for k, r in enumerate(rows):
        t = r["ticker"]
        fpath = os.path.join(RAW, "fundamentals", f"{t}.json")
        if os.path.exists(fpath) and not args.refresh:
            continue
        if args.limit and fdone >= args.limit:
            print("  (fundamentals limit reached)")
            return
        res = fetch_summary(t, crumb_holder)
        time.sleep(0.35)
        if res is None:
            print(f"  [FAIL] fundamentals {t}", file=sys.stderr)
            continue
        fdone += 1
        print(f"  fundamentals {t}", flush=True)
        sd = res.get("summaryDetail", {}) or {}
        ks = res.get("defaultKeyStatistics", {}) or {}
        ap_ = res.get("assetProfile", {}) or {}
        pr = res.get("price", {}) or {}
        qt = res.get("quoteType", {}) or {}
        out = {
            "symbol": t,
            "quoteType": qt.get("quoteType") or qt.get("raw"),
            "longName": pr.get("longName") or pr.get("shortName"),
            "currency": pr.get("currency"),
            "exchangeName": pr.get("exchangeName"),
            "sector": ap_.get("sector"),
            "industry": ap_.get("industry"),
            "trailingPE": raw(sd.get("trailingPE")),
            "forwardPE": raw(sd.get("forwardPE")),
            "priceToBook": raw(ks.get("priceToBook")),
            "trailingEps": raw(ks.get("trailingEps")),
            "dividendYield": raw(sd.get("dividendYield")),
            "marketCap": raw(pr.get("marketCap")),
            "averageVolume": raw(sd.get("averageVolume")),
        }
        json.dump(out, open(fpath, "w", encoding="utf-8"), ensure_ascii=False)

    if args.stage == "fundamentals":
        print("fundamentals stage done")
        return

    # 3) 섹터 피어 평균 PER/PBR (시총 가중 조화평균; 구성 종목 2개 이상 & 양수 값만)
    funds = {}
    for r in rows:
        p = os.path.join(RAW, "fundamentals", f"{r['ticker']}.json")
        if os.path.exists(p):
            funds[r["ticker"]] = json.load(open(p, encoding="utf-8"))

    def wavg(members, key):
        vals = [(m["marketCap"], m[key]) for m in members if m.get(key) and m[key] > 0 and m.get("marketCap")]
        if not vals:
            return None
        return round(sum(c for c, _ in vals) / sum(c / v for c, v in vals), 4)

    stocks_only = []
    for r in rows:
        f = funds.get(r["ticker"], {})
        stocks_only.append({
            "ticker": r["ticker"], "group": r["group"], "kind": r["kind"],
            "sector": f.get("sector") or ("ETF" if r["kind"] in ("etf", "lev", "inv") else None),
            "industry": f.get("industry"),
            "marketCap": f.get("marketCap"),
            "trailingPE": f.get("trailingPE"),
            "priceToBook": f.get("priceToBook"),
        })
    indiv = [m for m in stocks_only if m["kind"] == "stock"]
    sectors = sorted({m["sector"] for m in indiv if m["sector"]})
    peers = {}
    for sec in sectors:
        mem = [m for m in indiv if m["sector"] == sec]
        per = wavg(mem, "trailingPE") if len(mem) >= 2 else None
        pbr = wavg(mem, "priceToBook") if len(mem) >= 2 else None
        peers[sec] = {
            "name": sec, "name_ko": SECTOR_KO.get(sec, sec),
            "members": [m["ticker"] for m in mem],
            "per_avg": per, "pbr_avg": pbr,
            "basis": "섹터 구성 종목 시총 가중 조화평균" if len(mem) >= 2 else "구성 종목 2개 미만 → 미국 전체 종목 평균으로 대체",
        }
    uni_per = wavg(indiv, "trailingPE")
    uni_pbr = wavg(indiv, "priceToBook")
    compiled_peers = {}
    for sec, p in peers.items():
        compiled_peers[sec] = {
            "name": p["name"], "name_ko": p["name_ko"], "members": p["members"],
            "per_avg": p["per_avg"] if p["per_avg"] else uni_per,
            "pbr_avg": p["pbr_avg"] if p["pbr_avg"] else uni_pbr,
            "basis": p["basis"],
        }
    json.dump({"source": "Yahoo Finance quoteSummary (trailingPE, priceToBook, marketCap)",
               "method": "시총 가중 조화평균 Σcap / Σ(cap/지표), 양수 값만",
               "universe_per_avg": uni_per, "universe_pbr_avg": uni_pbr,
               "sectors": compiled_peers},
              open(os.path.join(RAW, "peers.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # 3.5) 최신 거래일 정규장 길이(조기 폐장·반일 거래 보정용) 기록
    session = {}
    for r in rows:
        t = r["ticker"]
        cpath = os.path.join(RAW, "chart", f"{t}.json")
        if not os.path.exists(cpath):
            continue
        try:
            d = json.load(open(cpath, encoding="utf-8"))
            m = d["chart"]["result"][0]["meta"]
            reg = (m.get("currentTradingPeriod") or {}).get("regular") or {}
            hours = round((reg.get("end", 0) - reg.get("start", 0)) / 3600.0, 2) if reg.get("start") else None
            bars = json.load(open(os.path.join(RAW, "daily", f"{t}.json"), encoding="utf-8"))
            session[t] = {"date": bars[-1]["localDate"] if bars else None, "session_hours": hours,
                          "standard_hours": 6.5, "early_close": bool(hours and hours < 6.0)}
        except Exception:
            pass
    json.dump(session, open(os.path.join(RAW, "session.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    early = [t for t, v in session.items() if v.get("early_close")]
    print(f"  session: 최신 거래일 조기 폐장 {len(early)}/{len(session)}종목 (예: {early[:3]})")

    # 4) 수집 상태 + overrides CSV (실제 조회 결과로 기록)
    report = {}
    for r in rows:
        t = r["ticker"]
        bars = json.load(open(os.path.join(RAW, "daily", f"{t}.json"), encoding="utf-8")) if os.path.exists(os.path.join(RAW, "daily", f"{t}.json")) else []
        n = len(bars)
        status = "ok"
        if n == 0:
            status = "missing"
        elif n < 60:
            status = "new_listing"
        elif n < 120:
            status = "short_history"
        report[t] = {
            "ticker": t, "group": r["group"], "kind": r["kind"], "status": status,
            "history_days": n,
            "first_date": f"{bars[0]['localDate'][:4]}-{bars[0]['localDate'][4:6]}-{bars[0]['localDate'][6:]}" if n else None,
            "last_date": f"{bars[-1]['localDate'][:4]}-{bars[-1]['localDate'][4:6]}-{bars[-1]['localDate'][6:]}" if n else None,
            "benchmark": r["benchmark"], "invert": r["invert"] == "1",
            "fundamentals": os.path.exists(os.path.join(RAW, "fundamentals", f"{t}.json")),
        }
    json.dump({"symbols": symbols, "chart_meta": chart_meta, "tickers": report},
              open(os.path.join(RAW, "fetch_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # us_overrides.csv — 조회 불가/신규 상장/특수 상품을 실제 수집 결과로 투명하게 기록
    bench_names = market.get("benchmarks", {})
    with open(os.path.join(ROOT, "config", "universe", "us_overrides.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ticker", "status", "history_days", "first_date", "last_date", "benchmark", "benchmark_name", "reason"])
        for r in rows:
            t = r["ticker"]
            rp = report[t]
            reasons = []
            if rp["status"] == "missing":
                reasons.append("Yahoo 조회 불가 — 종목 제외·메타 기록")
            elif rp["status"] == "new_listing":
                reasons.append(f"상장 초기({rp['history_days']}거래일) — 60·120일선·장기 PER/PBR 밴드 미산출, 가용 단기 지표 환산 + 결측 중립 처리")
            elif rp["status"] == "short_history":
                reasons.append(f"상장 이력 120거래일 미만({rp['history_days']}거래일) — 120일선 미산출, 가용 지표로 산출")
            if r["kind"] in ("lev", "inv"):
                reasons.append("레버리지" if r["kind"] == "lev" else "인버스")
                reasons.append("최대 B등급 상한·이탈폭 상한·일간 수익률 감쇠 경고 적용")
            elif r["kind"] == "etf":
                reasons.append("일반 ETF 4축 배점(추세 30·상대강도 30·거래대금 25·모멘텀 15), 개별주 PER/PBR 미적용")
            if not reasons:
                continue
            bn = bench_names.get(r["benchmark"], {}).get("name", r["benchmark"])
            w.writerow([t, rp["status"], rp["history_days"], rp["first_date"], rp["last_date"],
                        r["benchmark"], bn, " / ".join(reasons)])

    ok = sum(1 for t, rp in report.items() if rp["status"] != "missing")
    print(f"\n수집 완료: {ok}/{len(rows)}종목 · 지수 {len(index_codes)}종목")
    print(f"  peers: " + ", ".join(f"{k} PER {v['per_avg']}" for k, v in compiled_peers.items()))


if __name__ == "__main__":
    main()
