#!/usr/bin/env python3
"""네이버 증권 모바일 API에서 KOSPI/KOSDAQ 전체 종목 목록을 수집해 universe/ CSV를 선정한다.
기준일: 2026-12-24 정규장 종가.

- KOSPI 50: 시가총액 상위 200 풀(우선주·스팩·관리종목·거래정지 제외) 중 거래대금 상위 50
- KOSDAQ 30: 거래대금 상위 30 (스팩·ETF/ETN·관리종목·거래정지 제외)
"""
import json, os, time, urllib.request, csv, re, sys

UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 "
      "(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "data", "raw")
UNI = os.path.join(BASE, "config", "universe")
os.makedirs(RAW, exist_ok=True)
os.makedirs(UNI, exist_ok=True)


def get_json(url, timeout=25, retry=3):
    last = None
    for i in range(retry):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "ko-KR,ko;q=0.9"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # noqa
            last = e
            time.sleep(1.0 + i)
    raise last


def fetch_market(market):
    out_path = os.path.join(RAW, f"naver_list_{market.lower()}.json")
    if os.path.exists(out_path):
        d = json.load(open(out_path, encoding="utf-8"))
        if len(d.get("stocks", [])) >= 2000:
            print(f"[cache] {market}: {len(d['stocks'])} rows")
            return d
    stocks = []
    total = None
    page = 1
    while True:
        url = f"https://m.stock.naver.com/api/stocks/marketValue/{market}?page={page}&pageSize=100"
        d = get_json(url)
        total = d.get("totalCount")
        batch = d.get("stocks", [])
        if not batch:
            break
        stocks.extend(batch)
        print(f"  {market} page {page}: +{len(batch)} / total {total}", flush=True)
        if len(stocks) >= total or page > 60:
            break
        page += 1
        time.sleep(0.25)
    out = {"market": market, "fetched_at": time.strftime("%Y-%m-%d %H:%M:%S"),
           "totalCount": total, "stocks": stocks}
    json.dump(out, open(out_path, "w", encoding="utf-8"), ensure_ascii=False)
    return out


def num(v):
    if v is None:
        return None
    s = str(v).replace(",", "").replace("원", "").strip()
    if s in ("", "-", "N/A"):
        return None
    try:
        return float(s)
    except Exception:
        return None


PREF_RE = re.compile(r"(우|우B|우C|2우B|3우B|1우)$")


def classify(s):
    """(포함 여부, 제외 사유)"""
    name = s["stockName"].strip()
    code = s["itemCode"]
    if s.get("stockEndType") != "stock":
        return False, "not_stock"
    if not code.endswith("0"):
        return False, "preferred_code"
    if PREF_RE.search(name):
        return False, "preferred_name"
    if "스팩" in name:
        return False, "spac"
    if any(k in name for k in ("ETN", "인버스", "레버리지")):
        return False, "etf_like"
    ts = s.get("tradeStopType", {}) or {}
    if ts.get("name") not in (None, "TRADING"):
        return False, "trade_stop"
    if s.get("tradableStatus") not in (None, "tradable"):
        return False, "not_tradable"
    return True, ""


HIST_CACHE = os.path.join(RAW, "history_check.json")
MIN_BARS = 120


def load_hist_cache():
    if os.path.exists(HIST_CACHE):
        try:
            return json.load(open(HIST_CACHE, encoding="utf-8"))
        except Exception:
            pass
    return {}


def bar_count(ticker, cache):
    """2026-01-01~2026-12-25 일봉 개수(유니버스 자격: 120거래일 이상 이력)."""
    if ticker in cache:
        return cache[ticker]
    url = (f"https://api.stock.naver.com/chart/domestic/item/{ticker}/day"
           f"?startDateTime=202601010000&endDateTime=202612250000")
    d = get_json(url)
    cache[ticker] = len(d)
    time.sleep(0.15)
    return cache[ticker]


def select():
    kospi = fetch_market("KOSPI")
    kosdaq = fetch_market("KOSDAQ")
    for m, d in (("KOSPI", kospi), ("KOSDAQ", kosdaq)):
        types = {}
        for s in d["stocks"]:
            types[s.get("stockEndType")] = types.get(s.get("stockEndType"), 0) + 1
        print(m, "total", len(d["stocks"]), "endTypes", types)

    cache = load_hist_cache()
    excluded = []

    # KOSPI: 시총 상위 200 풀 → 거래대금순으로 120거래일 이력 있는 종목 50개
    kp = [s for s in kospi["stocks"] if classify(s)[0]]
    kp.sort(key=lambda s: num(s.get("marketValue")) or 0, reverse=True)
    kp_top200 = kp[:200]
    kp_by_val = sorted(kp_top200, key=lambda s: num(s.get("accumulatedTradingValue")) or 0, reverse=True)
    kp_sel = []
    for s in kp_by_val:
        if len(kp_sel) >= 50:
            break
        if bar_count(s["itemCode"], cache) < MIN_BARS:
            excluded.append({"market": "KOSPI", "ticker": s["itemCode"], "name": s["stockName"],
                             "reason": f"상장 이력 {cache[s['itemCode']]}거래일(<{MIN_BARS})"})
            continue
        kp_sel.append(s)

    # KOSDAQ: 거래대금순으로 120거래일 이력 있는 종목 30개
    kq = [s for s in kosdaq["stocks"] if classify(s)[0]]
    kq_by_val = sorted(kq, key=lambda s: num(s.get("accumulatedTradingValue")) or 0, reverse=True)
    kq_sel = []
    for s in kq_by_val:
        if len(kq_sel) >= 30:
            break
        if bar_count(s["itemCode"], cache) < MIN_BARS:
            excluded.append({"market": "KOSDAQ", "ticker": s["itemCode"], "name": s["stockName"],
                             "reason": f"상장 이력 {cache[s['itemCode']]}거래일(<{MIN_BARS})",
                             "trading_value_eok": round((num(s.get("accumulatedTradingValue")) or 0) / 100)})
            continue
        kq_sel.append(s)

    json.dump(cache, open(HIST_CACHE, "w", encoding="utf-8"))
    json.dump(excluded, open(os.path.join(RAW, "universe_exclusions.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("제외(상장 이력 120거래일 미만):", [(e["ticker"], e["name"], e["reason"]) for e in excluded])
    return kp_top200, kp_sel, kq_sel


def write_csv(path, rows, market):
    """네이버 필드 단위: marketValue 는 억원, accumulatedTradingValue 는 백만원(→ 억원 = /100)."""
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rank", "ticker", "name", "market", "close",
                    "market_cap_eok", "trading_value_eok", "trading_volume"])
        for i, s in enumerate(rows, 1):
            w.writerow([i, s["itemCode"], s["stockName"].strip(), market,
                        int(num(s.get("closePrice")) or 0),
                        int(round(num(s.get("marketValue")) or 0)),
                        int(round((num(s.get("accumulatedTradingValue")) or 0) / 100)),
                        int(num(s.get("accumulatedTradingVolume")) or 0)])


if __name__ == "__main__":
    kp200, kp, kq = select()
    write_csv(os.path.join(UNI, "kospi.csv"), kp, "KOSPI")
    write_csv(os.path.join(UNI, "kosdaq.csv"), kq, "KOSDAQ")
    json.dump({"kospi_top200_marketcap": [s["itemCode"] for s in kp200]},
              open(os.path.join(RAW, "kospi_top200_pool.json"), "w"))
    print("\n=== KOSPI 50 (시총상위200 풀 내 거래대금순) ===")
    for i, s in enumerate(kp, 1):
        print(f"{i:2d} {s['itemCode']} {s['stockName']:<14} 종가 {s['closePrice']:>9} "
              f"거래대금 {num(s['accumulatedTradingValue'])/100:>9,.0f}억 시총 {num(s['marketValue']):>9,.0f}억 "
              f"등락 {s['fluctuationsRatio']}%")
    print("\n=== KOSDAQ 30 (거래대금순) ===")
    for i, s in enumerate(kq, 1):
        print(f"{i:2d} {s['itemCode']} {s['stockName']:<14} 종가 {s['closePrice']:>9} "
              f"거래대금 {num(s['accumulatedTradingValue'])/100:>9,.0f}억 시총 {num(s['marketValue']):>9,.0f}억 "
              f"등락 {s['fluctuationsRatio']}%")
