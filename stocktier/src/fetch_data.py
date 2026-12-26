#!/usr/bin/env python3
"""80종목 일봉 OHLCV(2026년 전체), 통합 시세(밸류에이션·최근 5거래일 수급), 지수 일봉을
네이버 증권 공개 API에서 수집해 data/raw/ 에 저장한다.

- 일봉: https://api.stock.naver.com/chart/domestic/item/{ticker}/day
- 지수: https://api.stock.naver.com/chart/domestic/index/{KOSPI|KOSDAQ}/day
- 통합: https://m.stock.naver.com/api/stock/{ticker}/integration
- 기본: https://m.stock.naver.com/api/stock/{ticker}/basic
"""
import datetime as dt
import json, os, time, urllib.request, csv, sys

UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 "
      "(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "data", "raw")
UNI = os.path.join(BASE, "config", "universe")
# 매일 자동 갱신 워크플로우용: 조회 범위를 실행 시점 기준으로 동적으로 잡는다(최근 420일 ~ 오늘).
_KST = dt.timezone(dt.timedelta(hours=9))
_TODAY_KST = dt.datetime.now(_KST).date()
START = (_TODAY_KST - dt.timedelta(days=420)).strftime("%Y%m%d") + "0000"
END = _TODAY_KST.strftime("%Y%m%d") + "2359"


def get_text(url, timeout=25, retry=3):
    last = None
    for i in range(retry):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "ko-KR,ko;q=0.9"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read().decode("utf-8")
        except Exception as e:  # noqa
            last = e
            time.sleep(0.8 + i * 0.7)
    raise last


def get_json(url, **kw):
    return json.loads(get_text(url, **kw))


def load_universe():
    rows = []
    for market, fn in (("KOSPI", "kospi.csv"), ("KOSDAQ", "kosdaq.csv")):
        with open(os.path.join(UNI, fn), encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                r["market"] = market
                rows.append(r)
    return rows


def fetch_stock(ticker, force=False):
    d_day = os.path.join(RAW, "daily")
    d_int = os.path.join(RAW, "integration")
    d_bas = os.path.join(RAW, "basic")
    for d in (d_day, d_int, d_bas):
        os.makedirs(d, exist_ok=True)
    out = {}
    for key, path, url in (
        ("daily", os.path.join(d_day, f"{ticker}.json"),
         f"https://api.stock.naver.com/chart/domestic/item/{ticker}/day?startDateTime={START}&endDateTime={END}"),
        ("integration", os.path.join(d_int, f"{ticker}.json"),
         f"https://m.stock.naver.com/api/stock/{ticker}/integration"),
        ("basic", os.path.join(d_bas, f"{ticker}.json"),
         f"https://m.stock.naver.com/api/stock/{ticker}/basic"),
    ):
        if os.path.exists(path) and not force:
            try:
                out[key] = json.load(open(path, encoding="utf-8"))
                continue
            except Exception:
                pass
        data = get_json(url)
        json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False)
        out[key] = data
        time.sleep(0.18)
    return out


def fetch_indices(force=False):
    d = os.path.join(RAW, "index")
    os.makedirs(d, exist_ok=True)
    out = {}
    for idx in ("KOSPI", "KOSDAQ"):
        path = os.path.join(d, f"{idx}_day.json")
        if os.path.exists(path) and not force:
            out[idx] = json.load(open(path, encoding="utf-8"))
            continue
        data = get_json(f"https://api.stock.naver.com/chart/domestic/index/{idx}/day?startDateTime={START}&endDateTime={END}")
        json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False)
        out[idx] = data
        time.sleep(0.2)
    return out


def main():
    force = "--force" in sys.argv
    rows = load_universe()
    print(f"universe: {len(rows)} stocks")
    idc = fetch_indices(force)
    for k, v in idc.items():
        print(f"  index {k}: {len(v)} bars, last {v[-1]['localDate']} close {v[-1]['closePrice']}")
    short = []
    for i, r in enumerate(rows, 1):
        t = r["ticker"]
        try:
            out = fetch_stock(t, force)
            bars = out["daily"]
            last = bars[-1]["localDate"] if bars else "?"
            close = out["basic"].get("closePrice")
            if len(bars) < 120:
                short.append((t, r["name"], len(bars), bars[0]["localDate"] if bars else None))
            print(f"[{i:2d}/80] {t} {r['name']:<12} bars={len(bars):3d} first={bars[0]['localDate'] if bars else '-'} "
                  f"last={last} close={close} dealTrend={len(out['integration'].get('dealTrendInfos', []))}", flush=True)
        except Exception as e:  # noqa
            print(f"[{i:2d}/80] {t} {r['name']} ERROR {e}", flush=True)
    print("\n=== 120거래일 미만 종목 ===")
    for s in short:
        print(" ", s)


if __name__ == "__main__":
    main()
