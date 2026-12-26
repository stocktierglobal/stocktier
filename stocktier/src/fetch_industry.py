#!/usr/bin/env python3
"""업종 평균 PER/PBR 산출용 데이터 수집.

80종목 통합 데이터의 industryCode(네이버 업종 분류)별로 업종 구성종목 목록을 받아
시가총액 상위 15개 종목의 통합 시세(PER·PBR)를 모아 시총 가중 PER/PBR을 계산한다.
- 업종 목록: https://m.stock.naver.com/api/stocks/industry/{code}?page=N&pageSize=100
- 개별 PER/PBR: https://m.stock.naver.com/api/stock/{ticker}/integration
"""
import json, os, time, urllib.request, csv, math

UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 "
      "(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "data", "raw")
UNI = os.path.join(BASE, "config", "universe")
PEERS = os.path.join(RAW, "peers")
IND = os.path.join(RAW, "industry")
os.makedirs(PEERS, exist_ok=True)
os.makedirs(IND, exist_ok=True)
TOP_N = 15


def get_json(url, timeout=25, retry=3):
    last = None
    for i in range(retry):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "ko-KR,ko;q=0.9"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # noqa
            last = e
            time.sleep(0.8 + i * 0.6)
    raise last


def num(v):
    if v is None:
        return None
    s = str(v).replace(",", "").replace("원", "").replace("배", "").replace("%", "").strip()
    if s in ("", "-", "N/A"):
        return None
    try:
        return float(s)
    except Exception:
        return None


def load_industry_codes():
    codes = {}
    for fn in ("kospi.csv", "kosdaq.csv"):
        for r in csv.DictReader(open(os.path.join(UNI, fn), encoding="utf-8-sig")):
            ig = json.load(open(os.path.join(RAW, "integration", f"{r['ticker']}.json"), encoding="utf-8"))
            c = ig.get("industryCode")
            codes.setdefault(c, []).append((r["ticker"], r["name"]))
    return codes


def get_integration(ticker):
    p = os.path.join(PEERS, f"{ticker}.json")
    if os.path.exists(p):
        try:
            return json.load(open(p, encoding="utf-8"))
        except Exception:
            pass
    own = os.path.join(RAW, "integration", f"{ticker}.json")
    if os.path.exists(own):
        d = json.load(open(own, encoding="utf-8"))
    else:
        d = get_json(f"https://m.stock.naver.com/api/stock/{ticker}/integration")
        time.sleep(0.15)
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    return d


def industry_members(code):
    out, page, total = [], 1, None
    while True:
        d = get_json(f"https://m.stock.naver.com/api/stocks/industry/{code}?page={page}&pageSize=100")
        total = d.get("totalCount") or 0
        batch = d.get("stocks") or []
        if not batch:
            break
        out.extend(batch)
        if len(out) >= total or page >= 5:
            break
        page += 1
        time.sleep(0.2)
    return out, (d.get("groupInfo") or {}).get("name")


def main():
    codes = load_industry_codes()
    print(f"industries: {len(codes)}")
    for code, members in sorted(codes.items(), key=lambda kv: -len(kv[1])):
        out_path = os.path.join(IND, f"{code}.json")
        if os.path.exists(out_path):
            print(f"[cache] industry {code}"); continue
        lst, ind_name = industry_members(code)
        lst = [s for s in lst if s.get("stockEndType") == "stock"]
        lst.sort(key=lambda s: num(s.get("marketValue")) or 0, reverse=True)
        top = lst[:TOP_N]
        rows = []
        for s in top:
            t = s["itemCode"]
            try:
                ig = get_integration(t)
            except Exception as e:  # noqa
                print("  ERR", t, e); continue
            ti = {x["code"]: x["value"] for x in ig.get("totalInfos", [])}
            rows.append({
                "ticker": t, "name": s["stockName"].strip(), "market": "KOSPI" if s.get("sosok") == "0" else "KOSDAQ",
                "market_cap_eok": num(s.get("marketValue")),
                "per": num(ti.get("per")), "pbr": num(ti.get("pbr")),
                "eps": num(ti.get("eps")), "bps": num(ti.get("bps")),
            })
        # 시총 가중 PER = Σcap / Σ(cap/PER)  (양수 PER 종목만)
        num_per = sum(r["market_cap_eok"] for r in rows if r["per"] and r["per"] > 0 and r["market_cap_eok"])
        den_per = sum(r["market_cap_eok"] / r["per"] for r in rows if r["per"] and r["per"] > 0 and r["market_cap_eok"])
        num_pbr = sum(r["market_cap_eok"] for r in rows if r["pbr"] and r["pbr"] > 0 and r["market_cap_eok"])
        den_pbr = sum(r["market_cap_eok"] / r["pbr"] for r in rows if r["pbr"] and r["pbr"] > 0 and r["market_cap_eok"])
        out = {
            "code": code, "name": ind_name, "total_members": len(lst), "top_n": TOP_N,
            "members": rows,
            "per_avg": round(num_per / den_per, 2) if den_per > 0 else None,
            "pbr_avg": round(num_pbr / den_pbr, 2) if den_pbr > 0 else None,
            "per_n": sum(1 for r in rows if r["per"] and r["per"] > 0),
            "pbr_n": sum(1 for r in rows if r["pbr"] and r["pbr"] > 0),
        }
        json.dump(out, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"industry {code} {ind_name}: members={len(lst)} top={len(rows)} per_avg={out['per_avg']} (n={out['per_n']}) pbr_avg={out['pbr_avg']}", flush=True)


if __name__ == "__main__":
    main()
