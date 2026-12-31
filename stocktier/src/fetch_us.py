#!/usr/bin/env python3
"""해외시장(미국 US · 일본 JP · 홍콩 HK) 종목/ETF + 지수 일괄 수집 (Yahoo Finance chart / quoteSummary).

시장별 산출물 (stocktier/data/raw_{market}/):
  chart/{symbol}.json       Yahoo chart API 원본 응답 (range=1y, interval=1d)
  daily/{ticker}.json       정규화 일봉 OHLCV (KR 파이프라인과 동일 포맷)
  index/{CODE}.json         지수 일봉 (US: ^GSPC·^IXIC·^DJI·^NDX·^SOX / JP: ^N225 / HK: ^HSI·^HSCE)
  fundamentals/{ticker}.json  PER·PBR·EPS·배당수익률·시총·섹터/업종·거래소
  peers.json                섹터별 PER/PBR 시총 가중 조화평균 (가치 축 비교 기준)
  session.json              최신 거래일 정규장 길이(조기 폐장·반일 거래 보정용)
  fetch_report.json         종목별 수집 상태(거래일 수·기간·상태·비고)

사용법:
  python3 stocktier/src/fetch_us.py                    # 미국 (기본)
  python3 stocktier/src/fetch_us.py --market jp        # 일본 (.T, 도쿄)
  python3 stocktier/src/fetch_us.py --market hk        # 홍콩/중국 (.HK, 홍콩)
  python3 stocktier/src/fetch_us.py --market jp --refresh   # 캐시 무시하고 새로 수집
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
UA = "Mozilla/5.0"
COOKIE = "/tmp/st_yahoo_cookie.txt"
MARKETS = ("us", "jp", "hk", "tw", "in", "ca", "au", "eu", "id")
REGION = {
    "us": {"ko": "미국", "en": "US", "suffix": " · US", "overrides": "us_overrides.csv", "std_hours": 6.5, "lunch": 0.0},
    "jp": {"ko": "일본", "en": "JP", "suffix": " · JP", "overrides": "jp_overrides.csv", "std_hours": 5.5, "lunch": 1.0},
    "hk": {"ko": "홍콩/중국", "en": "HK", "suffix": " · HK", "overrides": "hk_overrides.csv", "std_hours": 5.5, "lunch": 1.0},
    "tw": {"ko": "대만", "en": "TW", "suffix": " · TW", "overrides": "tw_overrides.csv", "std_hours": 4.5, "lunch": 0.0},
    "in": {"ko": "인도", "en": "IN", "suffix": " · IN", "overrides": "in_overrides.csv", "std_hours": 6.25, "lunch": 0.0},
    "ca": {"ko": "캐나다", "en": "CA", "suffix": " · CA", "overrides": "ca_overrides.csv", "std_hours": 6.5, "lunch": 0.0},
    "au": {"ko": "호주", "en": "AU", "suffix": " · AU", "overrides": "au_overrides.csv", "std_hours": 6.0, "lunch": 0.0},
    "eu": {"ko": "유럽", "en": "EU", "suffix": " · EU", "overrides": "eu_overrides.csv", "std_hours": 8.5, "lunch": 0.0},
    "id": {"ko": "인도네시아", "en": "ID", "suffix": " · ID", "overrides": "id_overrides.csv", "std_hours": 5.5, "lunch": 1.5},
}
# 펀더멘털·차트 통화가 'GBp'(영국 펜스)처럼 보조단위로 오는 시장 — 본통화로 환산해 저장한다.
PENCE_FACTOR = {"GBp": ("GBP", 0.01), "GBX": ("GBP", 0.01), "ZAc": ("ZAR", 0.01)}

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
    "tech": ("Semiconductors · Electronics · IT · Telecom", "반도체·전자·IT·통신"),
    "auto": ("Autos · Heavy Industry · Materials · Energy", "자동차·중공업·소재·에너지"),
    "finance": ("Finance · Trading Houses · Real Estate", "금융·상사·부동산"),
    "consumer": ("Consumer · Healthcare · Entertainment", "소비재·헬스케어·엔터"),
    "internet": ("Internet · Platform · Gaming", "인터넷·플랫폼·게임"),
    "energy": ("Telecom · Energy · Materials · Property", "통신·에너지·소재·부동산"),
}
KIND_LABEL = {
    "etf": ("Index / Dividend / Sector ETF", "지수·배당·섹터 ETF"),
    "lev": ("Leveraged ETF (daily 3x)", "레버리지 ETF (일간 3배)"),
    "inv": ("Inverse ETF (daily -3x)", "인버스 ETF (일간 -3배)"),
    "stock": ("Stock", "주식"),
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


def fetch_quotes(symbols, crumb_holder):
    """v7/finance/quote — 최신 거래일 시가·고가·저가·종가·거래량 (반일 거래 장 마감 보정용)."""
    out = {}
    for i in range(0, len(symbols), 40):
        batch = symbols[i:i + 40]
        for attempt in range(4):
            if not crumb_holder.get("crumb"):
                crumb_holder["crumb"] = refresh_crumb()
            crumb = crumb_holder.get("crumb")
            if not crumb:
                time.sleep(1.0)
                continue
            url = ("https://query1.finance.yahoo.com/v7/finance/quote?symbols="
                   + urllib.parse.quote(",".join(batch)) + "&crumb=" + urllib.parse.quote(crumb))
            txt, code = run_curl(["-b", COOKIE, url])
            if code == 200:
                try:
                    d = json.loads(txt)
                    for r in (d.get("quoteResponse", {}).get("result") or []):
                        if r.get("symbol"):
                            out[r["symbol"]] = r
                    break
                except Exception:
                    pass
            crumb_holder["crumb"] = None
            time.sleep(4.0 if code == 429 else 1.0 * (attempt + 1))
        time.sleep(0.3)
    return out


def raw(v):
    if isinstance(v, dict):
        return v.get("raw")
    return v


# 펀더멘털 폴백 대상 필드 — 새 응답에서 비어 있을 때만 직전 캐시 값으로 보완한다.
FUND_FALLBACK_FIELDS = (
    "marketCap", "priceToBook", "trailingEps", "trailingPE", "forwardPE",
    "dividendYield", "averageVolume", "sector", "industry", "longName",
    "quoteType", "exchangeName", "currency", "currency_original",
)


def carry_forward_missing(out, prev):
    """Yahoo quoteSummary가 간헐적으로 일부 종목의 필드를 비워 보낼 때(예: 인도 IOC.NS·TCS.NS
    시총·PBR·EPS 누락) 새 응답에서 None인 펀더멘털 필드만 직전 성공 캐시 값으로 보완한다.
    새 값이 들어온 필드는 항상 새 값이 우선한다. 보완한 필드 이름 목록을 돌려준다."""
    if not isinstance(prev, dict):
        return []
    filled = []
    for k in FUND_FALLBACK_FIELDS:
        if out.get(k) is None and prev.get(k) is not None:
            out[k] = prev[k]
            filled.append(k)
    return filled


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
    # 같은 localDate 중복 봉(Yahoo가 마지막 날 봉을 두 번 싣는 경우) 제거 — 마지막 값 유지
    dedup = []
    for b in bars:
        if dedup and dedup[-1]["localDate"] == b["localDate"]:
            dedup[-1] = b
        else:
            dedup.append(b)
    return dedup, m


def repair_last_bar_from_quote(bars, meta, quote):
    """반일 거래(크리스마스 이브 등) 장 마감일에는 Yahoo 일봉 마지막 봉의 시·고·저가가
    종가와 같고 거래량이 0으로 비어 오는 경우가 있다. v7/quote 응답에 최신 거래일의
    실제 시가·고가·저가·종가·거래량이 있으면 마지막 봉을 그 값으로 복원한다."""
    if not bars or not quote:
        return False
    last = bars[-1]
    if last.get("accumulatedTradingVolume", 0) > 0:
        return False
    off = meta.get("gmtoffset", 0) or 0
    qt = quote.get("regularMarketTime")
    if not qt:
        return False
    qdate = ymd(qt, off)
    if qdate != last["localDate"]:
        return False
    price = quote.get("regularMarketPrice")
    vol = quote.get("regularMarketVolume")
    if not price or not vol:
        return False
    last["openPrice"] = float(quote.get("regularMarketOpen") or price)
    last["highPrice"] = float(quote.get("regularMarketDayHigh") or price)
    last["lowPrice"] = float(quote.get("regularMarketDayLow") or price)
    last["closePrice"] = float(price)
    last["accumulatedTradingVolume"] = int(vol)
    return True


def session_meta(meta, reg_lunch, std_hours):
    """최신 거래일 정규장 길이(실질 거래시간 기준)와 조기 폐장 여부·환산 계수."""
    reg = (meta.get("currentTradingPeriod") or {}).get("regular") or {}
    if not reg.get("start") or not reg.get("end"):
        return None, None, False, 1.0
    wall = (reg["end"] - reg["start"]) / 3600.0
    lunch = reg_lunch if wall > reg_lunch + 2.0 else 0.0
    eff = round(wall - lunch, 2)
    early = bool(eff > 0 and eff < std_hours * 0.9)
    factor = round(std_hours / eff, 3) if (early and eff > 0) else 1.0
    return eff, std_hours, early, factor


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--market", default="us", choices=list(MARKETS))
    ap.add_argument("--reuse", action="store_true")
    ap.add_argument("--refresh", action="store_true", help="기존 chart·fundamentals 캐시를 무시하고 새로 수집")
    ap.add_argument("--stage", default="all", choices=["all", "chart", "fundamentals", "post"])
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    mkt = args.market
    reg = REGION[mkt]
    RAW = os.path.join(ROOT, "data", f"raw_{mkt}")
    market = yaml.safe_load(open(os.path.join(ROOT, "config", "markets", f"{mkt}.yaml"), encoding="utf-8"))
    rows = list(csv.DictReader(open(os.path.join(ROOT, "config", "universe", f"{mkt}.csv"), encoding="utf-8-sig")))
    for d in ("chart", "daily", "index", "fundamentals"):
        os.makedirs(os.path.join(RAW, d), exist_ok=True)

    index_codes = [ix["code"] for ix in market["indices"]]
    bench_codes = sorted({r["benchmark"] for r in rows} | set(market.get("benchmarks", {}).keys()))
    symbols = [r["ticker"] for r in rows] + sorted(set(index_codes + bench_codes))
    crumb_holder = {"crumb": None}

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
            # 지수(^)는 v8 추세 등급의 200일선·250일 고저 범위(pos250)를 온전히 계산하도록 15개월 일봉을 수집한다.
            d = fetch_chart(sym, "15mo" if sym.startswith("^") else "1y")
            if d is not None:
                json.dump(d, open(cpath, "w", encoding="utf-8"), ensure_ascii=False)
                done += 1
            time.sleep(0.35)
        if d is None:
            print(f"  [FAIL] chart {sym}", file=sys.stderr)
            continue
        bars, meta = parse_chart(d)
        cur_raw = meta.get("currency") or ""
        if cur_raw in PENCE_FACTOR:
            new_cur, fac = PENCE_FACTOR[cur_raw]
            for b_ in bars:
                for k_ in ("openPrice", "highPrice", "lowPrice", "closePrice"):
                    b_[k_] = round(float(b_[k_]) * fac, 4)
            meta["currency"] = new_cur
        if sym.startswith("^"):
            if cur_raw in PENCE_FACTOR:
                for b_ in bars:
                    for k_ in ("openPrice", "highPrice", "lowPrice", "closePrice"):
                        b_[k_] = round(float(b_[k_]) * PENCE_FACTOR[cur_raw][1], 2)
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
        print(f"  chart {sym:<9} {len(bars):>4} bars  {chart_meta[sym]['first']}~{chart_meta[sym]['last']}  "
              f"last close {bars[-1]['closePrice'] if bars else '-'}", flush=True)

    if args.stage == "chart":
        print("chart stage done")
        return

    # 1.5) 반일 거래(조기 폐장)일 마지막 봉 보정 — Yahoo 일봉 마지막 봉 거래량이 0이면 v7/quote 값으로 복원
    repaired = []
    zero_last = []
    for r in rows:
        t = r["ticker"]
        p = os.path.join(RAW, "daily", f"{t}.json")
        if not os.path.exists(p):
            continue
        bars = json.load(open(p, encoding="utf-8"))
        if bars and bars[-1].get("accumulatedTradingVolume", 0) == 0:
            zero_last.append(t)
    if zero_last:
        quotes = fetch_quotes(zero_last, crumb_holder)
        for t in zero_last:
            cpath = os.path.join(RAW, "chart", f"{t}.json")
            if not os.path.exists(cpath):
                continue
            d = json.load(open(cpath, encoding="utf-8"))
            meta = d["chart"]["result"][0]["meta"]
            bars = json.load(open(os.path.join(RAW, "daily", f"{t}.json"), encoding="utf-8"))
            if repair_last_bar_from_quote(bars, meta, quotes.get(t)):
                json.dump(bars, open(os.path.join(RAW, "daily", f"{t}.json"), "w", encoding="utf-8"), ensure_ascii=False)
                repaired.append(t)
    print(f"  last-bar repair: 대상 {len(zero_last)}종목 · 복원 {len(repaired)}종목" + (f" (예: {repaired[:3]})" if repaired else ""))

    if args.stage == "chart":
        return

    # 2) 펀더멘털 수집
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
        cur_code = pr.get("currency")
        eps_val = raw(ks.get("trailingEps"))
        pbr_val = raw(ks.get("priceToBook"))
        if cur_code in PENCE_FACTOR:
            # Yahoo는 LSE 종목의 priceToBook을 펜스 주가 / 파운드 장부가로 100배 부풀려 주고,
            # trailingEps는 이미 파운드로 준다. PBR만 1/100 보정한다.
            new_cur, fac = PENCE_FACTOR[cur_code]
            if pbr_val is not None:
                pbr_val = round(float(pbr_val) * fac, 4)
            cur_code = new_cur
        out = {
            "symbol": t,
            "quoteType": qt.get("quoteType") or qt.get("raw"),
            "longName": pr.get("longName") or pr.get("shortName"),
            "currency": cur_code,
            "currency_original": pr.get("currency"),
            "exchangeName": pr.get("exchangeName"),
            "sector": ap_.get("sector"),
            "industry": ap_.get("industry"),
            "trailingPE": raw(sd.get("trailingPE")),
            "forwardPE": raw(sd.get("forwardPE")),
            "priceToBook": pbr_val,
            "trailingEps": eps_val,
            "dividendYield": raw(sd.get("dividendYield")),
            "marketCap": raw(pr.get("marketCap")),
            "averageVolume": raw(sd.get("averageVolume")),
        }
        prev = None
        if os.path.exists(fpath):
            try:
                prev = json.load(open(fpath, encoding="utf-8"))
            except Exception:
                prev = None
        filled = carry_forward_missing(out, prev)
        if filled:
            print(f"  [FALLBACK] fundamentals {t} — 직전 캐시 값 유지: {', '.join(filled)}", flush=True)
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
            "basis": f"섹터 구성 종목 시총 가중 조화평균" if len(mem) >= 2 else f"구성 종목 2개 미만 → {reg['ko']} 전체 종목 평균으로 대체",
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
            eff, std, early, factor = session_meta(m, reg["lunch"], reg["std_hours"])
            bars = json.load(open(os.path.join(RAW, "daily", f"{t}.json"), encoding="utf-8"))
            session[t] = {"date": bars[-1]["localDate"] if bars else None, "session_hours": eff,
                          "standard_hours": std, "early_close": early, "volume_factor": factor}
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
            "benchmark": r["benchmark"], "invert": r["invert"] == "1" if "invert" in r else False,
            "fundamentals": os.path.exists(os.path.join(RAW, "fundamentals", f"{t}.json")),
        }
    json.dump({"symbols": symbols, "chart_meta": chart_meta, "tickers": report},
              open(os.path.join(RAW, "fetch_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # overrides.csv — 조회 불가/신규 상장/특수 상품을 실제 수집 결과로 투명하게 기록
    bench_names = market.get("benchmarks", {})
    with open(os.path.join(ROOT, "config", "universe", reg["overrides"]), "w", encoding="utf-8", newline="") as f:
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
                reasons.append("일반 ETF v8 TrendFlow 95:5(6대 핵심 지표), 개별주 P/E·P/B는 점수 미반영")
            if not reasons:
                continue
            bn = bench_names.get(r["benchmark"], {}).get("name", r["benchmark"])
            w.writerow([t, rp["status"], rp["history_days"], rp["first_date"], rp["last_date"],
                        r["benchmark"], bn, " / ".join(reasons)])

    ok = sum(1 for t, rp in report.items() if rp["status"] != "missing")
    print(f"\n[{mkt.upper()}] 수집 완료: {ok}/{len(rows)}종목 · 지수 {len(index_codes)}종목")
    print(f"  peers: " + ", ".join(f"{k} PER {v['per_avg']}" for k, v in compiled_peers.items()))


if __name__ == "__main__":
    main()
