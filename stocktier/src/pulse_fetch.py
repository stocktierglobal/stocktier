"""
StockTier Market Pulse (/pulse/) — 데이터 수집 · 시나리오 엔진 (pulse_fetch.py)

  python3 src/pulse_fetch.py                 # 지금 바로 수집 → data/pulse/snapshots.json 누적
  python3 src/pulse_fetch.py --quiet         # 요약만 출력하지 않음
  python3 src/pulse_fetch.py --no-intraday   # 장중 시계열·주도주 수집 생략 (빠른 점검)

수집 소스
  · 네이버 증권(m.stock.naver.com · stock.naver.com · api.stock.naver.com): 지수·투자자 수급·프로그램 매매·
    환율(하나은행 기준)·업종·일봉 차트·장중 분봉/수급 시계열
  · 한국거래소 정보데이터시스템(data.krx.co.kr): 코스피200 야간선물 MDCSTAT12701 · 투자자별 순매수 상위종목 MDCSTAT02401
  · Yahoo Finance (yfinance): 미국 지수·선물·매크로·섹터 ETF·개별주 일봉, 미국/환율 장중 분봉
  · CNBC / 네이버 해외주식: 미국 시간외(프리·애프터마켓) 실시간

12년(2015~2026) 매크로·수급 백테스트(downloads/macro_backtest_report.md)의 검증된 수식·적중률을
시나리오 점수와 예상 밴드에 그대로 반영한다. 모든 결과는 과거 통계 기반 참고 시나리오이며 투자 권유가 아니다.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PULSE_DIR = os.path.join(ROOT, "data", "pulse")

KST = dt.timezone(dt.timedelta(hours=9))

UA_PC = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
         "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
H_NAVER = {"User-Agent": UA_PC, "Accept": "application/json, text/plain, */*",
           "Referer": "https://stock.naver.com/"}
H_KRX = {"User-Agent": UA_PC, "Accept": "application/json, text/javascript, */*; q=0.01",
         "X-Requested-With": "XMLHttpRequest", "Origin": "https://data.krx.co.kr",
         "Referer": "https://data.krx.co.kr/contents/MDC/MDI/mdiLoader/index.cmd?menuId=MDC0201050101"}

M = "https://m.stock.naver.com"
S = "https://stock.naver.com"
KRX_URL = "https://data.krx.co.kr/comm/bldAttendant/getJsonData.cmd"


def now_kst() -> dt.datetime:
    return dt.datetime.now(KST)


def _num(v, default=None):
    if v is None:
        return default
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip().replace(",", "").replace("%", "")
    if s in ("", "-", "N/A", "null", "None"):
        return default
    try:
        return float(s)
    except Exception:
        return default


def _get_json(url, headers=None, timeout=8):
    r = requests.get(url, headers=headers or H_NAVER, timeout=timeout)
    r.raise_for_status()
    return r.json()


# ----------------------------------------------------------------------------
# 한국: 지수/수급/프로그램/환율/업종/순매수 상위
# ----------------------------------------------------------------------------

def _index_integration(code: str) -> dict:
    j = _get_json(f"{M}/api/index/{code}/integration")
    infos = {x.get("code"): x.get("value") for x in (j.get("totalInfos") or [])}
    basic = _get_json(f"{M}/api/index/{code}/basic")
    deal = j.get("dealTrendInfo") or {}
    prog = j.get("programTrendInfo") or {}
    ud = j.get("upDownStockInfo") or {}
    return {
        "code": code,
        "name": basic.get("stockName"),
        "close": _num(basic.get("closePrice")),
        "chg": _num(basic.get("compareToPreviousClosePrice")),
        "chg_pct": _num(basic.get("fluctuationsRatio")),
        "status": basic.get("marketStatus"),
        "traded_at": basic.get("localTradedAt"),
        "prev_close": _num(infos.get("lastClosePrice")),
        "open": _num(infos.get("openPrice")),
        "high": _num(infos.get("highPrice")),
        "low": _num(infos.get("lowPrice")),
        "volume": infos.get("accumulatedTradingVolume"),
        "value": infos.get("accumulatedTradingValue"),
        "breadth": {"rise": int(_num(ud.get("riseCount"), 0)), "fall": int(_num(ud.get("fallCount"), 0)),
                    "flat": int(_num(ud.get("steadyCount"), 0)), "upper": int(_num(ud.get("upperCount"), 0)),
                    "lower": int(_num(ud.get("lowerCount"), 0))} if ud else None,
        "deal_date": deal.get("bizdate"),
        "investor_yuk": {
            "personal": _num(deal.get("personalValue")),
            "foreign": _num(deal.get("foreignValue")),
            "institutional": _num(deal.get("institutionalValue")),
        } if deal else None,
        "program_yuk": {
            "arb": _num(prog.get("indexDifferenceReal")),
            "nonarb": _num(prog.get("indexBiDifferenceReal")),
            "total": _num(prog.get("indexTotalReal")),
            "date": prog.get("bizdate"),
        } if prog else None,
    }


def _investor_detail(market: str, bizdate: str) -> dict:
    """당일(장중이면 실시간 누적) 투자자별 순매수 상세 — 원 → 억원"""
    url = (f"{S}/api/domestic/market/trend/daily?tradeType=KRX&marketType={market}"
           f"&bizdate={bizdate}&startIdx=0&pageSize=20")
    j = _get_json(url)
    content = j.get("content") or []
    if not content:
        return {}
    amt = {x.get("investorGubun"): _num(x.get("diffValue"), 0) for x in content[0].get("netAmounts", [])}
    names = {"1000": "금융투자", "2000": "보험", "3000": "투신", "3100": "사모", "4000": "은행",
             "5000": "기타금융", "6000": "연기금", "7000": "국가·지자체", "7100": "기타법인",
             "8000": "개인", "9000": "외국인", "9001": "기타외국인"}
    out = {}
    for k, n in names.items():
        if k in amt:
            out[n] = round(amt[k] / 1e8, 1)
    inst = sum(amt.get(c, 0) for c in ("1000", "2000", "3000", "3100", "4000", "5000", "6000"))
    foreign = amt.get("9000", 0) + amt.get("9001", 0)
    out["기관합계"] = round(inst / 1e8, 1)
    out["외국인합계"] = round(foreign / 1e8, 1)
    out["개인"] = round(amt.get("8000", 0) / 1e8, 1)
    out["bizdate"] = content[0].get("bizdate")
    return out


def _program_latest(market: str, bizdate: str) -> dict:
    url = (f"{S}/api/domestic/market/trendProgram?tradeType=KRX&krxMarketType={market}"
           f"&bizdate={bizdate}&startIdx=0&pageSize=5&periodType=TIME")
    j = _get_json(url)
    c = j.get("content") or []
    if not c:
        return {}
    r0 = c[0]
    t = str(r0.get("time") or "")
    hhmm = f"{t[0:2]}:{t[2:4]}" if len(t) >= 4 else ""
    return {"time": hhmm,
            "arb": round(_num(r0.get("diffPureBuyAmt"), 0) / 1e8, 1),
            "nonarb": round(_num(r0.get("biDiffPureBuyAmt"), 0) / 1e8, 1),
            "total": round(_num(r0.get("totalDiffPureBuyAmt"), 0) / 1e8, 1)}


def _futures_naver() -> dict:
    basic = _get_json(f"{M}/api/index/FUT/basic")
    integ = _get_json(f"{M}/api/index/FUT/integration")
    deal = integ.get("dealTrendInfo") or {}
    kpi = _get_json(f"{M}/api/index/KPI200/basic")
    price = _num(basic.get("closePrice"))
    spot = _num(kpi.get("closePrice"))
    return {
        "name": basic.get("stockName"),
        "contract_month": integ.get("month"),
        "price": price,
        "chg": _num(basic.get("compareToPreviousClosePrice")),
        "chg_pct": _num(basic.get("fluctuationsRatio")),
        "status": basic.get("marketStatus"),
        "traded_at": basic.get("localTradedAt"),
        "spot": spot,
        "spot_chg_pct": _num(kpi.get("fluctuationsRatio")),
        "spot_traded_at": kpi.get("localTradedAt"),
        "basis_live": round(price - spot, 2) if (price is not None and spot is not None) else None,
        "investor_yuk": {
            "personal": _num(deal.get("personalValue")),
            "foreign": _num(deal.get("foreignValue")),
            "institutional": _num(deal.get("institutionalValue")),
            "date": deal.get("bizdate"),
        } if deal else None,
    }


class _KrxSession:
    def __init__(self):
        self.s = requests.Session()
        self.ready = False

    def ensure(self):
        if self.ready:
            return
        self.s.get("https://data.krx.co.kr/contents/MDC/MDI/mdiLoader/index.cmd?menuId=MDC0201050101",
                   headers=H_KRX, timeout=8)
        self.ready = True

    def investor_rank(self, invst_tp: str, yyyymmdd: str, mkt: str = "ALL") -> list:
        """투자자별 순매수 상위종목 (KRX MDC0201020303 / MDCSTAT02401). invst_tp: 6000 연기금 등, 9000 외국인, 8000 개인."""
        self.ensure()
        d = {"bld": "dbms/MDC/STAT/standard/MDCSTAT02401", "locale": "ko_KR", "invstTpCd": invst_tp,
             "mktId": mkt, "strtDd": yyyymmdd, "endDd": yyyymmdd, "money": "1", "share": "1", "csvxls_isNo": "false"}
        r = self.s.post(KRX_URL, data=d, headers=H_KRX, timeout=12)
        r.raise_for_status()
        out = []
        for row in r.json().get("output") or []:
            net = row.get("NETBID_TRDVAL")
            if isinstance(net, str):
                net = net.replace(",", "")
            out.append({"code": row.get("ISU_SRT_CD"), "name": (row.get("ISU_NM") or "").strip(),
                        "net": _num(net, 0.0) or 0.0})
        return out

    def futures_day(self, yyyymmdd: str):
        self.ensure()
        d = {"bld": "dbms/MDC/STAT/standard/MDCSTAT12501", "locale": "ko_KR", "trdDd": yyyymmdd,
             "prodId": "KRDRVFUK2I", "mktTpCd": "T", "rghtTpCd": "T", "csvxls_isNo": "false"}
        r = self.s.post(KRX_URL, data=d, headers=H_KRX, timeout=8)
        r.raise_for_status()
        rows = r.json().get("output") or []
        out = []
        for row in rows:
            nm = row.get("ISU_NM") or ""
            if "코스피200 F" not in nm or "(주간)" not in nm:
                continue
            out.append({
                "name": nm.replace(" (주간)", "").strip(),
                "code": row.get("ISU_SRT_CD"),
                "close": _num(row.get("TDD_CLSPRC")),
                "chg": _num(row.get("CMPPREVDD_PRC")),
                "updown": row.get("FLUC_TP_CD"),
                "open": _num(row.get("TDD_OPNPRC")),
                "high": _num(row.get("TDD_HGPRC")),
                "low": _num(row.get("TDD_LWPRC")),
                "spot": _num(row.get("SPOT_PRC")),
                "settle": _num(row.get("SETL_PRC")),
                "volume": _num(row.get("ACC_TRDVOL")),
                "value": _num(row.get("ACC_TRDVAL")),
                "oi": _num(row.get("ACC_OPNINT_QTY")),
            })
        return out


def _krx_futures(trade_date_yyyymmdd: str) -> dict:
    """최근월물 코스피200 선물 주간: 시세·스팟·베이시스·미결제약약정(전일 대비)."""
    krx = _KrxSession()
    empty = {"ok": False, "date": None, "reason": "KRX 응답 없음"}
    try:
        d0 = dt.datetime.strptime(trade_date_yyyymmdd, "%Y%m%d").date()
        rows, day = [], None
        for back in range(0, 8):
            dd = (d0 - dt.timedelta(days=back)).strftime("%Y%m%d")
            try:
                rows = krx.futures_day(dd)
            except Exception:
                rows = []
            if rows:
                day = dd
                break
        if not rows:
            return empty
        main = max(rows, key=lambda x: (x["volume"] or 0))
        if not main.get("close") and main.get("settle"):
            main["close"] = main["settle"]
        basis = None
        if main["close"] is not None and main["spot"]:
            basis = round(main["close"] - main["spot"], 2)
        prev = {"date": None, "close": None, "oi": None, "basis": None}
        if main["chg"] is not None and main["close"] is not None:
            prev["close"] = round(main["close"] - main["chg"], 2)
        dprev = dt.datetime.strptime(day, "%Y%m%d").date()
        for back in range(1, 8):
            dd = (dprev - dt.timedelta(days=back)).strftime("%Y%m%d")
            try:
                prow = krx.futures_day(dd)
            except Exception:
                prow = []
            if prow:
                pmain = max(prow, key=lambda x: (x["volume"] or 0))
                prev["date"] = dd
                prev["oi"] = pmain.get("oi")
                if pmain.get("close") is not None and pmain.get("spot"):
                    prev["basis"] = round(pmain["close"] - pmain["spot"], 2)
                break
        oi_chg = None
        if main.get("oi") is not None and prev.get("oi") is not None:
            oi_chg = main["oi"] - prev["oi"]
        return {
            "ok": True, "date": day, "name": main["name"], "code": main["code"],
            "close": main["close"], "chg": main["chg"],
            "chg_pct": round(main["chg"] / prev["close"] * 100, 2) if (main["chg"] is not None and prev.get("close")) else None,
            "open": main["open"], "high": main["high"], "low": main["low"],
            "spot": main["spot"], "settle": main["settle"],
            "basis": basis, "basis_pct": round(basis / main["spot"] * 100, 2) if (basis is not None and main["spot"]) else None,
            "oi": main["oi"], "oi_chg": oi_chg,
            "volume": main["volume"], "value": main["value"],
            "prev": prev,
        }
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "date": None, "reason": f"{type(e).__name__}: {e}"}


def _krx_night_futures(today_yyyymmdd: str | None = None) -> dict:
    """KRX 정보데이터시스템 '최근월물 시세 추이(선물)' MDCSTAT12701 — 코스피200 야간선물(최근월물).
    야간거래 거래일은 종료일(T+1) 기준(예: 12/29 18:00~12/30 06:00 → 20261230).
    월요일 아침에는 직전 금요일 밤(토요일 라벨) 세션이 최신 야간 기록."""
    krx = _KrxSession()
    empty = {"ok": False, "reason": "KRX 야간선물 응답 없음"}
    try:
        krx.ensure()
        d0 = dt.datetime.strptime(today_yyyymmdd, "%Y%m%d").date() if today_yyyymmdd else now_kst().date()
        strt = (d0 - dt.timedelta(days=14)).strftime("%Y%m%d")
        end = d0.strftime("%Y%m%d")
        d = {"bld": "dbms/MDC/STAT/standard/MDCSTAT12701", "locale": "ko_KR", "prodId": "KR___FUK2I",
             "aggBasTpCd": "2", "strtDd": strt, "endDd": end, "csvxls_isNo": "false"}
        r = krx.s.post(KRX_URL, data=d, headers=H_KRX, timeout=12)
        r.raise_for_status()
        rows = r.json().get("output") or []
        night = [x for x in rows if "(야간)" in (x.get("TRD_DD") or "")]
        if not night:
            return {**empty, "reason": "야간선물 행 없음"}
        # 응답이 최신순이지만 날짜로 정렬해 최신 확정 행을 고른다
        night.sort(key=lambda x: (x.get("TRD_DD") or ""), reverse=True)
        row = night[0]
        close = _num(row.get("TDD_CLSPRC"))
        chg = _num(row.get("CMPPREVDD_PRC"))
        if close is None:
            return {**empty, "reason": "야간선물 종가 없음"}
        if chg is not None and str(row.get("FLUC_TP_CD")) == "2" and chg > 0:
            chg = -chg
        prev = round(close - chg, 2) if chg is not None else None
        dd = (row.get("TRD_DD") or "").split(" ")[0].replace("/", "-")  # 2026-12-30
        label = dd[5:].replace("-", "/") if len(dd) == 10 else dd  # 12/30
        return {
            "ok": True, "source": "KRX 정보데이터시스템 MDCSTAT12701 (코스피200 야간선물 최근월물)",
            "date": dd, "date_label": label + " (야간)", "is_today": dd == d0.isoformat(),
            "name": (row.get("ISU_NM") or "코스피200 F"), "code": row.get("ISU_SRT_CD"),
            "close": close, "chg": chg, "prev_close": prev,
            "chg_pct": round(chg / prev * 100, 2) if (chg is not None and prev) else None,
            "open": _num(row.get("TDD_OPNPRC")), "high": _num(row.get("TDD_HGPRC")), "low": _num(row.get("TDD_LWPRC")),
            "volume": _num(row.get("ACC_TRDVOL")), "value": _num(row.get("ACC_TRDVAL")), "oi": _num(row.get("ACC_OPNINT_QTY")),
        }
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "reason": f"{type(e).__name__}: {str(e)[:120]}"}


def _fx_usdkrw() -> dict:
    try:
        j = _get_json(f"{S}/api/stockDomestic/exchangeRates/list?currencies=USD")
        x = j[0] if isinstance(j, list) and j else {}
        rate = _num(x.get("saleBaseRate"))
        if rate:
            return {"rate": rate, "chg": _num(x.get("changeVal")), "chg_pct": _num(x.get("changeRate")),
                    "announced_at": x.get("announcedAt"), "source": "하나은행 기준환율(네이버)"}
    except Exception:
        pass
    return {}


def _industries() -> list:
    try:
        j = _get_json(f"{S}/api/stockSecurity/rankings/v2/domestic/industries?sortType=changeRate&size=100&excludeCodes=25&period=daily")
        out = []
        for it in j.get("items") or []:
            out.append({
                "name": it.get("name"),
                "chg_pct": _num(it.get("changeRate")),
                "rise": int(_num(it.get("risingCount"), 0)),
                "fall": int(_num(it.get("fallingCount"), 0)),
                "top": [{"name": t.get("name"), "chg_pct": _num(t.get("value"))} for t in (it.get("topByChangeRate") or [])[:3]],
            })
        out.sort(key=lambda x: -(x["chg_pct"] if x["chg_pct"] is not None else -999))
        return out
    except Exception:
        return []


def _net_buy_rank(investor: str, size=8) -> list:
    try:
        url = (f"{S}/api/domestic/market/trend/trendForeignOrg?investorType={investor}&tradeType=KRX"
               f"&marketType=ALL&startIdx=0&pageSize={size}&periodType=DAY")
        j = _get_json(url)
        rows = (j.get("sections") or {}).get("buyRankList") or []
        out = []
        for r in rows:
            out.append({"code": r.get("itemcode"), "name": r.get("itemname"),
                        "amount_yuk": round(_num(r.get("accTradeAmount"), 0) / 1e8, 0),
                        "price": _num(r.get("nowPrice")), "chg_pct": _num(r.get("prevChangeRate")),
                        "date": r.get("bizdateTo")})
        return out
    except Exception:
        return []


# ----------------------------------------------------------------------------
# 미국/글로벌 (Yahoo Finance via yfinance)
# ----------------------------------------------------------------------------

US_INDICES = [("^DJI", "다우"), ("^GSPC", "S&P 500"), ("^IXIC", "나스닥"), ("^RUT", "러셀 2000"), ("^SOX", "필라델피아 반도체")]
US_FUTURES = [("ES=F", "S&P 500 선물"), ("NQ=F", "나스닥 100 선물"), ("YM=F", "다우 선물"), ("RTY=F", "러셀 2000 선물")]
MACRO = [("^TNX", "미 국채 10년물", "%"), ("^FVX", "미 국채 5년물", "%"), ("DX-Y.NYB", "달러 인덱스", ""),
         ("^VIX", "VIX", ""), ("KRW=X", "원/달러", "원"), ("CL=F", "WTI", "$"), ("GC=F", "금", "$"), ("BTC-USD", "비트코인", "$")]
SECTORS = [("XLK", "기술"), ("XLF", "금융"), ("XLE", "에너지"), ("XLV", "헬스케어"), ("XLI", "산업재"), ("XLY", "경기소비재"),
           ("XLP", "필수소비재"), ("XLU", "유틸리티"), ("XLB", "소재"), ("XLRE", "부동산"), ("XLC", "커뮤니케이션"), ("SOXX", "반도체")]
# 11개 GICS 섹터 ETF + 반도체(SOXX) — 섹터별 대표 주도주(스톡티어 /us/ 페이지가 있는 종목만)
US_SECTOR_LEADERS = [
    ("XLK", "기술", ["AAPL", "MSFT"]),
    ("XLF", "금융", ["JPM", "GS"]),
    ("XLE", "에너지", ["XOM", "CVX"]),
    ("XLV", "헬스케어", ["LLY", "UNH"]),
    ("XLI", "산업재", ["GE", "BA"]),
    ("XLY", "경기소비재", ["AMZN", "TSLA"]),
    ("XLP", "필수소비재", ["WMT", "COST"]),
    ("XLU", "유틸리티", ["CEG", "VST"]),
    ("XLB", "소재", ["LIN"]),
    ("XLRE", "부동산", []),
    ("XLC", "커뮤니케이션", ["GOOGL", "META"]),
    ("SOXX", "반도체", ["NVDA", "MU", "AVGO", "AMD"]),
]
US_LEADER_NAMES = {"AAPL": "애플", "MSFT": "마이크로소프트", "JPM": "JP모건", "GS": "골드만삭스", "XOM": "엑슨모빌",
                   "CVX": "셰브론", "LLY": "일라이릴리", "UNH": "유나이티드헬스", "GE": "GE 에어로스페이스", "BA": "보잉",
                   "AMZN": "아마존", "TSLA": "테슬라", "WMT": "월마트", "COST": "코스트코", "CEG": "콘스텔레이션",
                   "VST": "비스트라", "LIN": "린데", "GOOGL": "알파벳", "META": "메타", "NVDA": "엔비디아",
                   "MU": "마이크론", "AVGO": "브로드컴", "AMD": "AMD"}
US_LEADER_TICKERS = list(dict.fromkeys(t for _, _, ts in US_SECTOR_LEADERS for t in ts))


def _yf_quotes(tickers: list) -> dict:
    import yfinance as yf  # 무거운 import 는 호출 시점에
    data = yf.download(list(tickers), period="3mo", interval="1d", progress=False,
                       auto_adjust=False, threads=True, group_by="ticker")
    out = {}
    for tk in tickers:
        try:
            sub = data[tk] if hasattr(data.columns, "levels") and tk in data.columns.get_level_values(0) else data
            sub = sub.dropna(subset=["Close"])
            if len(sub) == 0:
                continue
            last = sub.iloc[-1]
            prev = sub.iloc[-2] if len(sub) > 1 else None
            close = float(last["Close"])
            pclose = float(prev["Close"]) if prev is not None and not math.isnan(float(prev["Close"])) else None
            chg = close - pclose if pclose is not None else None
            chg_pct = (chg / pclose * 100) if (chg is not None and pclose) else None
            # 20일 일중 변동폭(True Range %) + 최근 종가 시계열(최대 25개) + 상대강도(5일·20일)·거래량 배수
            cl_all = [float(x) for x in sub["Close"].tail(25).tolist()]
            cl = cl_all[-8:]

            def _ret(k):
                if len(cl_all) > k and cl_all[-k - 1]:
                    return round((cl_all[-1] / cl_all[-k - 1] - 1) * 100, 2)
                return None

            vol_ratio = None
            if "Volume" in sub.columns:
                vols = [float(x) for x in sub["Volume"].tail(21).tolist() if not math.isnan(float(x))]
                if len(vols) >= 21:
                    avg20 = sum(vols[-21:-1]) / 20.0
                    vol_ratio = round(vols[-1] / avg20, 2) if avg20 > 0 else None
            atr_vals = []
            if "High" in sub.columns and "Low" in sub.columns:
                hs = sub["High"].tail(21).tolist()
                ls = sub["Low"].tail(21).tolist()
                cs = sub["Close"].tail(21).tolist()
                for i in range(1, len(cs)):
                    if cs[i - 1] and not math.isnan(hs[i]) and not math.isnan(ls[i]):
                        atr_vals.append((hs[i] - ls[i]) / cs[i - 1] * 100.0)
            out[tk] = {"close": round(close, 4), "prev_close": round(pclose, 4) if pclose is not None else None,
                       "chg": round(chg, 4) if chg is not None else None,
                       "chg_pct": round(chg_pct, 2) if chg_pct is not None else None,
                       "date": str(sub.index[-1].date()), "closes": [round(x, 4) for x in cl],
                       "ret5": _ret(5), "ret20": _ret(20), "vol_ratio": vol_ratio,
                       "atr20": round(sum(atr_vals) / len(atr_vals), 2) if atr_vals else None}
        except Exception:
            continue
    return out


def _us_global() -> dict:
    all_tk = ([x[0] for x in US_INDICES] + [x[0] for x in US_FUTURES] + [x[0] for x in MACRO]
              + [x[0] for x in SECTORS] + ["SPY"] + list(CORE_WATCH) + US_LEADER_TICKERS)
    all_tk = list(dict.fromkeys(all_tk))
    try:
        q = _yf_quotes(all_tk)
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "reason": f"{type(e).__name__}: {e}"}
    def pack(lst):
        res = []
        for item in lst:
            tk, nm = item[0], item[1]
            unit = item[2] if len(item) > 2 else ""
            v = q.get(tk)
            if not v:
                continue
            res.append({"ticker": tk, "name": nm, "close": v["close"], "prev_close": v["prev_close"],
                        "chg": v["chg"], "chg_pct": v["chg_pct"], "date": v["date"], "unit": unit,
                        "atr20": v.get("atr20"), "ret5": v.get("ret5"), "ret20": v.get("ret20"),
                        "vol_ratio": v.get("vol_ratio")})
        return res
    spy_v = q.get("SPY")
    extra = [{"ticker": "SPY", "name": "S&P500 ETF", "close": spy_v["close"], "chg_pct": spy_v["chg_pct"],
              "ret5": spy_v.get("ret5"), "ret20": spy_v.get("ret20")}] if spy_v else []
    spy5 = (spy_v or {}).get("ret5")
    spy20 = (spy_v or {}).get("ret20")
    secs = pack(SECTORS)
    for x in secs:
        x["rs5"] = round(x["ret5"] - spy5, 2) if (x.get("ret5") is not None and spy5 is not None) else None
        x["rs20"] = round(x["ret20"] - spy20, 2) if (x.get("ret20") is not None and spy20 is not None) else None
    leaders = []
    for etf, secnm, tks in US_SECTOR_LEADERS:
        for t in tks:
            v = q.get(t)
            if not v:
                continue
            leaders.append({
                "ticker": t, "name": US_LEADER_NAMES.get(t, t), "sector": etf, "sector_name": secnm,
                "close": v["close"], "chg_pct": v["chg_pct"], "date": v["date"],
                "ret5": v.get("ret5"), "ret20": v.get("ret20"), "vol_ratio": v.get("vol_ratio"),
                "rs5": round(v["ret5"] - spy5, 2) if (v.get("ret5") is not None and spy5 is not None) else None,
                "rs20": round(v["ret20"] - spy20, 2) if (v.get("ret20") is not None and spy20 is not None) else None,
            })
    # 미국 선행주 5일 평균 변동·변동성(시간외 괴리 계산용)
    wd = {}
    for sym, _, _ in WATCH:
        if sym not in CORE_WATCH:
            continue
        v = q.get(sym)
        if not v or not v.get("closes") or len(v["closes"]) < 3:
            continue
        cl = v["closes"]
        ch = [(cl[i] / cl[i - 1] - 1) * 100 for i in range(1, len(cl)) if cl[i - 1]][-5:]
        if not ch:
            continue
        avg = sum(ch) / len(ch)
        absavg = sum(abs(x) for x in ch) / len(ch)
        var = sum((x - avg) ** 2 for x in ch) / len(ch)
        wd[sym] = {"avg5": round(avg, 2), "abs5": round(absavg, 2), "std5": round(math.sqrt(var), 2),
                   "chgs": [round(x, 2) for x in ch], "n": len(ch)}
    return {"ok": True, "asof": now_kst().isoformat(timespec="seconds"),
            "indices": pack(US_INDICES), "futures": pack(US_FUTURES),
            "macro": pack(MACRO), "sectors": secs, "leaders": leaders,
            "sector_leaders_map": [{"etf": e, "name": n, "tickers": t} for e, n, t in US_SECTOR_LEADERS],
            "extra": extra, "watch_daily": wd}


# ----------------------------------------------------------------------------
# 미국 선물·반도체 시간외 + 미국 선행주 ↔ 한국 연동주 페어
# ----------------------------------------------------------------------------

# (CNBC/Yahoo 심볼, 네이버 해외주식 reutersCode, 표시 이름)  — 나스닥은 .O, NYSE 상장은 접미사 없음(실측)
WATCH = [
    ("NVDA", "NVDA.O", "엔비디아"), ("MU", "MU.O", "마이크론"), ("AVGO", "AVGO.O", "브로드컴"),
    ("SOXX", "SOXX.O", "SOXX(반도체 ETF)"), ("TSLA", "TSLA.O", "테슬라"), ("AAPL", "AAPL.O", "애플"),
    ("TSM", "TSM", "TSMC ADR"), ("GEV", "GEV", "GE버노바"), ("ETN", "ETN", "이튼"),
    ("CEG", "CEG.O", "콘스텔레이션"), ("LMT", "LMT", "록히드마틴"), ("RTX", "RTX", "RTX"),
    ("LLY", "LLY", "일라이릴리"), ("NVO", "NVO", "노보노디스크"), ("ALB", "ALB", "앨버말"),
]
CORE_WATCH = ["NVDA", "MU", "AVGO", "SOXX", "TSLA", "AAPL"]   # 반도체·빅테크 핵심 6종
# (key, 제목, 미국 선행주, 한국 연동 주도주 코드)
US_PAIRS = [
    ("semi", "반도체", ["NVDA", "MU", "AVGO", "TSM", "SOXX"], ["005930", "000660"]),
    ("power", "전력·원전", ["GEV", "ETN", "CEG"], ["267260", "034020"]),
    ("defense", "방산", ["LMT", "RTX"], ["012450", "079550"]),
    ("bio", "바이오", ["LLY", "NVO"], ["207940", "196170"]),
    ("auto", "자동차·배터리", ["TSLA", "ALB"], ["005380", "373220"]),
    ("bigtech", "빅테크·IT부품", ["AAPL"], ["011070", "009150"]),
]
# 12년(2015~2026) 백테스트 실증 페어 — (미국 심볼, 미국 라벨, 보기용 기준, KR 코드, KR 이름, r_ex, 적중률%, 비고)
# r_ex = 미국 등락률과 '한국 종목 종가수익률 − 코스피'의 상관. 0.20↑ 검증됨 / 0.14~0.20 중간 / <0.14 상관 약함.
PAIRS_EDGE = [
    ("MU", "마이크론", "MU", "000660", "SK하이닉스", 0.32, 60.0, "12/12년 54~67%"),
    ("SOXX", "SOXX", "SOXX−SPY", "091160", "KODEX 반도체", 0.28, 57.5, "12/12년 51~64%"),
    ("XLE", "XLE", "XLE", "010950", "S-Oil", 0.28, 59.0, "12/12년 52~66%"),
    ("XLF", "XLF", "XLF", "091170", "KODEX 은행", 0.27, 58.6, "12/12년 54~69%"),
    ("XLF", "XLF", "XLF", "105560", "KB금융", 0.23, 57.3, "12/12년"),
    ("GEV", "GE버노바", "GEV", "267260", "HD현대일렉트릭", 0.20, 54.8, "N=666"),
    ("XLB", "XLB", "XLB", "005490", "POSCO홀딩스", 0.20, 57.0, "12/12년 51~65%"),
    ("XLV", "XLV", "XLV", "207940", "삼성바이오로직스", 0.18, 55.5, "중간 강도"),
    ("AVGO", "브로드컴", "AVGO", "000660", "SK하이닉스", 0.17, 54.5, "중간 강도"),
    ("MU", "마이크론", "MU", "005930", "삼성전자", 0.17, 54.9, "중간 강도"),
    ("TSM", "TSMC ADR", "TSM", "000660", "SK하이닉스", 0.15, 54.2, "중간 강도"),
    ("XLI", "XLI", "XLI", "329180", "HD현대중공업", 0.15, 54.8, "N=1,284 · 중간"),
    ("NVDA", "엔비디아", "NVDA", "000660", "SK하이닉스", 0.14, 54.7, "중간 강도"),
    ("CEG", "콘스텔레이션", "CEG", "267260", "HD현대일렉트릭", 0.14, 55.1, "중간 강도"),
    ("NVDA", "엔비디아", "NVDA", "005930", "삼성전자", 0.06, 51.7, "이미지와 달리 무관"),
    ("TSLA", "테슬라", "TSLA", "005380", "현대차", 0.03, 49.7, "이미지와 달리 무관"),
    ("LLY", "일라이릴리", "LLY", "207940", "삼성바이오로직스", 0.04, 51.4, "상관 약함"),
    ("LLY", "일라이릴리", "LLY", "196170", "알테오젠", 0.06, 51.9, "상관 약함"),
    ("ETN", "이튼", "ETN", "034020", "두산에너빌리티", 0.05, 51.9, "상관 약함"),
    ("ALB", "앨버말", "ALB", "006400", "삼성SDI", 0.05, 50.1, "상관 약함"),
    ("ALB", "앨버말", "ALB", "373220", "LG에너지솔루션", 0.08, 51.7, "상관 약함"),
    ("TSLA", "테슬라", "TSLA", "373220", "LG에너지솔루션", 0.08, 52.3, "상관 약함"),
    ("CEG", "콘스텔레이션", "CEG", "034020", "두산에너빌리티", 0.08, 51.5, "상관 약함"),
    ("GEV", "GE버노바", "GEV", "034020", "두산에너빌리티", 0.10, 54.3, "상관 약함"),
    ("LMT", "록히드마틴", "LMT", "012450", "한화에어로스페이스", 0.10, 50.8, "상관 약함"),
    ("RTX", "RTX", "RTX", "012450", "한화에어로스페이스", 0.11, 50.4, "상관 약함"),
    ("XLI", "XLI", "XLI", "012450", "한화에어로스페이스", 0.08, 51.5, "상관 약함"),
    ("XLY", "XLY", "XLY", "005380", "현대차", 0.06, 51.5, "상관 약함"),
    ("XLK", "XLK", "XLK", "035420", "NAVER", -0.03, 51.0, "상관 없음"),
    ("XLI", "XLI", "XLI", "267260", "HD현대일렉트릭", 0.06, 50.9, "상관 약함"),
    ("XLU", "XLU", "XLU", "015760", "한국전력", 0.13, 55.8, "약~중간"),
]
KR_LINKED_CODES = list(dict.fromkeys([c for _, _, _, krs in US_PAIRS for c in krs]
                                      + [p[3] for p in PAIRS_EDGE]))


def _pct_str(v):
    return _num(str(v).replace("%", "")) if v is not None else None


def _et_hhmm(t):
    """'2026-12-29T09:30:00.723-0500' → '09:30 ET'"""
    if not t or "T" not in t:
        return ""
    return t.split("T", 1)[1][:5] + " ET"


def _cnbc_watch(symbols) -> dict:
    url = ("https://quote.cnbc.com/quote-html-webservice/restQuote/symbolType/symbol?symbols="
           + "|".join(symbols) + "&requestMethod=itv&noform=1&partnerId=2&fund=1&exthrs=1&output=json")
    r = requests.get(url, headers=H_NAVER, timeout=8)
    r.raise_for_status()
    rows = (r.json().get("FormattedQuoteResult") or {}).get("FormattedQuote") or []
    out = {}
    for x in rows:
        sym = x.get("symbol")
        e = x.get("ExtendedMktQuote") or {}
        out[sym] = {
            "symbol": sym, "name": x.get("name") or x.get("shortName") or sym,
            "last": _num(x.get("last")), "chg_pct": _pct_str(x.get("change_pct")),
            "prev_close": _num(x.get("previous_day_closing")), "status": x.get("curmktstatus"),
            "time": _et_hhmm(x.get("last_time")), "last_time": x.get("last_time"),
            "ext": {
                "type": e.get("type"), "last": _num(e.get("last")), "chg_pct": _pct_str(e.get("change_pct")),
                "time": _et_hhmm(e.get("last_time")), "last_time": e.get("last_time"),
                "source": "CNBC",
            } if e.get("last") else None,
        }
    return out


def _naver_world_poll() -> dict:
    """네이버 해외주식 실시간 폴링(7초 주기). overMarketPriceInfo 는 프리/애프터마켓에 채워짐."""
    codes = ",".join(c for _, c, _ in WATCH)
    j = _get_json("https://polling.finance.naver.com/api/realtime/worldstock/stock/" + codes, timeout=8)
    out = {}
    for d in j.get("datas") or []:
        sym = (d.get("symbolCode") or d.get("reutersCode", "").split(".")[0]).upper()
        over = d.get("overMarketPriceInfo") or None
        ext = None
        if over and over.get("overPrice") is not None:
            st = str(over.get("tradingSessionType") or "")
            ext = {"type": "AFTER_MKT" if "AFTER" in st else ("PRE_MKT" if "PRE" in st else st),
                   "last": _num(over.get("overPrice")), "chg_pct": _num(over.get("fluctuationsRatio")),
                   "time": _et_hhmm(over.get("localTradedAt")), "last_time": over.get("localTradedAt"),
                   "source": "NAVER"}
        out[sym] = {"kr_name": d.get("stockName"), "last": _num(d.get("closePrice")),
                    "chg_pct": _num(d.get("fluctuationsRatio")), "status": d.get("marketStatus"),
                    "ext": ext}
    return out


def _kr_linked_quotes() -> dict:
    """한국 연동 주도주 현재가(장중이면 실시간)."""
    url = "https://stock.naver.com/api/polling/domestic/stock?itemCodes=" + ",".join(KR_LINKED_CODES)
    j = _get_json(url, timeout=8)
    out = {}
    for d in j.get("datas") or []:
        out[d.get("itemCode")] = {"code": d.get("itemCode"), "name": d.get("stockName"),
                                  "price": _num(d.get("closePrice")), "chg_pct": _num(d.get("fluctuationsRatio")),
                                  "chg": _num(d.get("compareToPreviousClosePrice")),
                                  "status": d.get("marketStatus")}
    return out


def _us_watch() -> dict:
    symbols = [w[0] for w in WATCH]
    tk_name = {w[0]: (w[1], w[2]) for w in WATCH}
    res = {"ok": False, "errors": []}
    cnbc = {}
    try:
        cnbc = _cnbc_watch(symbols)
    except Exception as e:  # noqa: BLE001
        res["errors"].append(f"cnbc: {type(e).__name__}: {str(e)[:80]}")
    naver = {}
    try:
        naver = _naver_world_poll()
    except Exception as e:  # noqa: BLE001
        res["errors"].append(f"naver: {type(e).__name__}: {str(e)[:80]}")
    krs = {}
    try:
        krs = _kr_linked_quotes()
    except Exception as e:  # noqa: BLE001
        res["errors"].append(f"kr_linked: {type(e).__name__}: {str(e)[:80]}")

    status = next((q.get("status") for q in cnbc.values() if q.get("status")), None)
    in_regular = status == "REG_MKT"
    quotes = {}
    for sym, code, label in WATCH:
        c = cnbc.get(sym) or {}
        n = naver.get(sym) or {}
        ext = None
        # 네이버 시간외가 실제로 채워지면 우선 사용, 아니면 CNBC ExtendedMktQuote
        if n.get("ext"):
            ext = n["ext"]
        elif c.get("ext"):
            ext = dict(c["ext"])
            if in_regular:
                # 정규장 진행 중에는 CNBC ExtendedMktQuote가 '오늘 개장 전 프리마켓' 기록이라 현재 시간외가 아님
                ext["stale"] = True
        quotes[sym] = {
            "sym": sym, "label": label,
            "last": c.get("last") if c.get("last") is not None else n.get("last"),
            "chg_pct": c.get("chg_pct") if c.get("chg_pct") is not None else n.get("chg_pct"),
            "prev_close": c.get("prev_close"),
            "status": c.get("status") or n.get("status"),
            "time": c.get("time") or "",
            "ext": ext,
        }
    # 페어 그룹 요약
    def avg(vals):
        vals = [v for v in vals if isinstance(v, (int, float))]
        return round(sum(vals) / len(vals), 2) if vals else None

    groups = []
    for key, title, us_syms, kr_codes in US_PAIRS:
        us_reg = [quotes[s]["chg_pct"] for s in us_syms if quotes.get(s) and quotes[s].get("chg_pct") is not None]
        us_ext = [quotes[s]["ext"]["chg_pct"] for s in us_syms
                  if quotes.get(s) and quotes[s].get("ext") and quotes[s]["ext"].get("chg_pct") is not None]
        ext_stale = all((quotes[s].get("ext") or {}).get("stale") for s in us_syms if (quotes.get(s) or {}).get("ext")) if us_ext else None
        kr_list = [krs.get(c) for c in kr_codes if krs.get(c)]
        groups.append({
            "key": key, "title": title, "us": us_syms,
            "us_avg_reg": avg(us_reg), "us_avg_ext": avg(us_ext), "ext_stale": bool(ext_stale) if us_ext else None,
            "kr": kr_list,
        })
    core_ext = {s: (quotes[s]["ext"]["chg_pct"] if quotes.get(s) and quotes[s].get("ext") else None) for s in CORE_WATCH}
    core_ext_stale = {s: bool((quotes[s]["ext"] or {}).get("stale")) if quotes.get(s) and quotes[s].get("ext") else None for s in CORE_WATCH}
    # 12년 백테스트 실증 페어(검증됨 / 중간 / 상관 약함)
    edge_pairs = []
    for us_sym, us_label, basis_lbl, kcode, kname, rex, hit, note in PAIRS_EDGE:
        qq, kk = quotes.get(us_sym) or {}, krs.get(kcode) or {}
        tier = "verified" if rex >= 0.20 else ("mid" if rex >= 0.14 else "weak")
        edge_pairs.append({"us": us_sym, "us_label": us_label, "us_basis": basis_lbl,
                           "us_chg": qq.get("chg_pct"), "kr_code": kcode, "kr_name": kname,
                           "kr_chg": kk.get("chg_pct"), "kr_price": kk.get("price"),
                           "r_ex": rex, "hit": hit, "note": note, "tier": tier})
    semi_ext = avg([core_ext[s] for s in ("NVDA", "MU", "AVGO", "SOXX")])
    semi_ext_live = not all(core_ext_stale[s] for s in ("NVDA", "MU", "AVGO", "SOXX") if core_ext_stale[s] is not None) if semi_ext is not None else False
    ext_any = any(quotes[s]["ext"] for s in quotes)
    res.update({"ok": bool(cnbc or naver), "asof": now_kst().isoformat(timespec="seconds"),
                "session": status, "in_regular": in_regular, "ext_available": ext_any,
                "ext_live": bool(ext_any and not all((quotes[s].get("ext") or {}).get("stale") for s in quotes if quotes[s].get("ext"))),
                "quotes": quotes, "groups": groups, "core": CORE_WATCH,
                "semi_ext_avg": semi_ext, "semi_ext_live": bool(semi_ext_live),
                "core_ext": core_ext, "core_ext_stale": core_ext_stale,
                "edge_pairs": edge_pairs,
                "kr_linked": krs})
    return res


# ----------------------------------------------------------------------------
# KRX 투자자별 순매수(연기금) · RS · 거래대금 스크리너
# ----------------------------------------------------------------------------
FCHART = "https://fchart.stock.naver.com/sise.nhn"
ETF_NAME_RE = re.compile(
    r"(KODEX|TIGER|ARIRANG|KBSTAR|HANARO|SOL |ACE |TIMEFOLIO|PLUS |RISE|ETN|레버리지|인버스|커버드콜|합성|선물)")


def _is_etf(name: str) -> bool:
    return bool(ETF_NAME_RE.search(name or ""))


import threading
_tls = threading.local()


def _tl_session() -> requests.Session:
    s = getattr(_tls, "s", None)
    if s is None:
        s = requests.Session()
        _tls.s = s
    return s


def _fchart(symbol: str, count: int = 32, timeout: int = 8) -> list:
    """네이버 일봉 차트(전체 종목·지수 공용) → [{d, o, h, l, c, v}] 오름차순."""
    try:
        r = _tl_session().get(FCHART, params={"symbol": symbol, "timeframe": "day", "count": count, "requestType": 0},
                              headers={"User-Agent": UA_PC, "Referer": "https://finance.naver.com/"}, timeout=timeout)
        r.raise_for_status()
        txt = r.content.decode("euc-kr", "ignore")
    except Exception:
        return []
    out = []
    for row in re.findall(r'<item data="([^"]+)"', txt):
        p = row.split("|")
        if len(p) >= 6:
            try:
                out.append({"d": p[0], "o": float(p[1]), "h": float(p[2]), "l": float(p[3]),
                            "c": float(p[4]), "v": float(p[5])})
            except Exception:
                continue
    out.sort(key=lambda x: x["d"])
    return out


def _atr20(hist: list) -> float | None:
    """20일 일중 변동폭(True Range % 평균): (고가−저가)/전일종가×100."""
    if len(hist) < 6:
        return None
    hh = hist[-(min(20, len(hist) - 1)):]
    start = len(hist) - len(hh)
    vals = []
    for i in range(start, len(hist)):
        pc = hist[i - 1]["c"]
        if pc:
            vals.append((hist[i]["h"] - hist[i]["l"]) / pc * 100.0)
    return round(sum(vals) / len(vals), 2) if vals else None


def _rs_calc(hist: list, idx: list) -> dict:
    """개별 종목 일봉 vs 지수 일봉 → 상대강도(RS)·지수 상승/하락일 포착도."""
    if len(hist) < 8 or len(idx) < 8:
        return {}
    imap = {x["d"]: x["c"] for x in idx}
    hs = [x for x in hist if x["d"] in imap]
    if len(hs) < 8:
        return {}
    ds = [x["d"] for x in hs]
    ic = [imap[d] for d in ds]
    sc = [x["c"] for x in hs]
    n = len(hs)

    def ret(series, k):
        k = min(k, len(series) - 1)
        if k <= 0 or series[-k - 1] <= 0:
            return None
        return (series[-1] / series[-k - 1] - 1) * 100.0

    s5, i5 = ret(sc, 5), ret(ic, 5)
    s20, i20 = ret(sc, 20), ret(ic, 20)
    res = {"ret5": round(s5, 2) if s5 is not None else None,
           "ret20": round(s20, 2) if s20 is not None else None,
           "rs5": round(s5 - i5, 2) if (s5 is not None and i5 is not None) else None,
           "rs20": round(s20 - i20, 2) if (s20 is not None and i20 is not None) else None}
    sr = [sc[i] / sc[i - 1] - 1 for i in range(1, n) if sc[i - 1]]
    ir = [ic[i] / ic[i - 1] - 1 for i in range(1, n) if ic[i - 1]]
    m = min(len(sr), len(ir))
    sr, ir = sr[-m:], ir[-m:]
    up = [(sr[i], ir[i]) for i in range(m) if ir[i] > 0.001]
    dn = [(sr[i], ir[i]) for i in range(m) if ir[i] < -0.001]
    if up:
        su = sum(a for a, _ in up) / len(up) * 100
        iu = sum(b for _, b in up) / len(up) * 100
        res["up_avg"] = round(su, 2)
        res["up_ratio"] = round(su / iu, 2) if iu else None
        res["up_n"] = len(up)
    if dn:
        sd = sum(a for a, _ in dn) / len(dn) * 100
        ia = sum(abs(b) for _, b in dn) / len(dn) * 100
        res["down_avg"] = round(sd, 2)
        res["down_ratio"] = round(sd / ia, 2) if ia else None
        res["down_win"] = round(sum(1 for a, _ in dn if a > 0) / len(dn) * 100)
        res["down_n"] = len(dn)
    res["last"] = sc[-1]
    res["prev"] = sc[-2] if n >= 2 else None
    res["chg_pct"] = round((sc[-1] / sc[-2] - 1) * 100, 2) if n >= 2 and sc[-2] else None
    res["date"] = ds[-1]
    return res


def _pension_scan(trade_date: str) -> dict:
    """🏦 연기금 매집 + 외국인 동반 + 코스피 대비 RS>0 종목 발굴 (KRX 투자자별 순매수)."""
    res = {"ok": False, "items": [], "dates": [], "errors": []}
    if not trade_date:
        res["errors"].append("기준 거래일 없음")
        return res
    try:
        d0 = dt.datetime.strptime(str(trade_date), "%Y%m%d").date()
    except Exception:
        res["errors"].append("거래일 형식 오류")
        return res
    cand_dates = [(d0 - dt.timedelta(days=i)).strftime("%Y%m%d") for i in range(0, 14)]
    krx = _KrxSession()

    def fetch(dd):
        try:
            return dd, krx.investor_rank("6000", dd)
        except Exception:
            return dd, None

    per_date = {}
    # 먼저 최근 7일만 병렬 조회 → 5거래일이 안 채워지면 나머지(연휴기간) 추가 조회
    with ThreadPoolExecutor(max_workers=7) as ex:
        for dd, rows in ex.map(fetch, cand_dates[:7]):
            per_date[dd] = rows
    if len([dd for dd in cand_dates[:7] if per_date.get(dd)]) < 5:
        with ThreadPoolExecutor(max_workers=7) as ex:
            for dd, rows in ex.map(fetch, cand_dates[7:]):
                per_date[dd] = rows
    days = [dd for dd in cand_dates if per_date.get(dd)][:5]
    res["dates"] = days
    if not days:
        res["errors"].append("KRX 연기금 순매수 데이터 없음")
        return res
    foreign = {}
    try:
        for row in krx.investor_rank("9000", days[0]):
            foreign[row["code"]] = row["net"]
    except Exception as e:  # noqa: BLE001
        res["errors"].append(f"외국인 순매수: {type(e).__name__}")
    agg = {}
    for di, dd in enumerate(days):
        for row in per_date.get(dd) or []:
            code, nm = row["code"], row["name"]
            if not code or _is_etf(nm):
                continue
            a = agg.setdefault(code, {"code": code, "name": nm, "days": [0.0] * len(days)})
            a["days"][di] += row["net"] or 0.0
    cands = []
    for code, a in agg.items():
        nets = a["days"]
        if nets[0] <= 0:
            continue
        streak = 0
        for v in nets:
            if v > 0:
                streak += 1
            else:
                break
        s5 = sum(nets)
        if s5 <= 0:
            continue
        a.update({"sum5": s5, "latest": nets[0], "streak": streak, "foreign": foreign.get(code, 0.0)})
        if streak >= 2 or s5 >= 3e10 or a["foreign"] > 0:
            cands.append(a)
    cands.sort(key=lambda x: -x["sum5"])
    cands = cands[:18]
    idx = _fchart("KOSPI", 32)

    def rs_of(a):
        return _rs_calc(_fchart(a["code"], 32), idx)

    with ThreadPoolExecutor(max_workers=18) as ex:
        stats = list(ex.map(rs_of, cands))
    items = []
    for a, st in zip(cands, stats):
        if not st:
            continue
        rs_ok = (st.get("rs20") or -99) > 0
        if not (a["foreign"] > 0 or rs_ok):
            continue
        items.append({
            "code": a["code"], "name": a["name"],
            "sum5_yuk": round(a["sum5"] / 1e8, 1), "latest_yuk": round(a["latest"] / 1e8, 1),
            "streak": a["streak"], "days_yuk": [round(v / 1e8, 1) for v in a["days"]],
            "foreign_yuk": round(a["foreign"] / 1e8, 1),
            "rs20": st.get("rs20"), "rs5": st.get("rs5"),
            "down_avg": st.get("down_avg"), "down_win": st.get("down_win"),
            "price": st.get("last"), "chg_pct": st.get("chg_pct"),
            "both": bool(a["foreign"] > 0 and rs_ok), "rs_ok": rs_ok,
        })
    items.sort(key=lambda x: (-(1 if x["both"] else 0), -(x["sum5_yuk"] or 0)))
    res.update({"ok": True, "items": items[:8], "scanned": len(cands), "asof": days[0],
                "note": f"KRX 정보데이터시스템 투자자별 순매매(연기금 등) 최근 {len(days)}거래일 · RS는 코스피 대비 20거래일 초과수익(%p)"})
    return res


MIN_LEADER_MCAP = 5000.0     # 주도주 최소 시가총액 (억원) — 5,000억 원 미만 제외


def _pool_from_naver() -> list:
    out = []
    for mkt, n in (("KOSPI", 80), ("KOSDAQ", 60)):
        try:
            j = _get_json(f"{M}/api/stocks/marketValue/{mkt}?page=1&pageSize=100", timeout=8)
        except Exception:
            continue
        for s in (j.get("stocks") or [])[:n]:
            nm = (s.get("stockName") or "").strip()
            if s.get("stockEndType") != "stock" or _is_etf(nm) or re.search(r"(우|우B|우C|\d우)$", nm):
                continue
            out.append({"code": s.get("itemCode"), "name": nm, "mkt": mkt,
                        "price": _num(s.get("closePrice")), "chg_pct": _num(s.get("fluctuationsRatio")),
                        "value_eok": round((_num(s.get("accumulatedTradingValue"), 0) or 0) / 100.0, 1),
                        "mcap_eok": _num(s.get("marketValue"))})
    return out


def _kr_mcap_map(codes) -> dict:
    """종목코드 → 시가총액(억원). 네이버 시가총액 순위(코스피·코스닥, 100개씩)에서 필요한 코드가 나올 때까지 조회."""
    want = set(str(c) for c in codes if c)
    out = {}
    if not want:
        return out
    for mkt in ("KOSPI", "KOSDAQ"):
        for page in range(1, 9):
            try:
                j = _get_json(f"{M}/api/stocks/marketValue/{mkt}?page={page}&pageSize=100", timeout=8)
            except Exception:
                break
            stocks = (j.get("stocks") or [])
            if not stocks:
                break
            for s in stocks:
                c = str(s.get("itemCode") or "")
                if c in want and c not in out:
                    out[c] = _num(s.get("marketValue"))
            if want <= set(out.keys()) or len(stocks) < 100:
                break
    return out


def _strength_scan() -> dict:
    """🔥 거래대금 폭발(≥2.0x, 20일 평균 대비) + 시장 대비 상대강도(RS) 양수 종목."""
    res = {"ok": False, "items": [], "errors": [], "pool": 0}
    try:
        pool = _pool_from_naver()
    except Exception as e:  # noqa: BLE001
        res["errors"].append(f"pool: {type(e).__name__}")
        return res
    res["pool"] = len(pool)
    if not pool:
        res["errors"].append("후보 풀 없음")
        return res
    try:
        idx_k = _fchart("KOSPI", 32)
        idx_q = _fchart("KOSDAQ", 32)
    except Exception:
        idx_k = idx_q = []

    def work(p):
        return p, _fchart(p["code"], 32)

    with ThreadPoolExecutor(max_workers=32) as ex:
        rows = list(ex.map(work, pool))
    out = []
    kr_dir = os.path.join(ROOT, "site", "kr")
    for p, h in rows:
        if (p.get("mcap_eok") or 0) < MIN_LEADER_MCAP:   # 시총 5,000억 원 미만 제외
            continue
        if not os.path.isdir(os.path.join(kr_dir, str(p.get("code") or ""))):   # 스톡티어 상세 페이지가 있는 종목만
            continue
        if len(h) < 22:
            continue
        st = _rs_calc(h, idx_k if p["mkt"] == "KOSPI" else idx_q)
        if not st:
            continue
        vals = [x["c"] * x["v"] for x in h]
        base = vals[-21:-1]
        if not base:
            continue
        avg20 = sum(base) / len(base)
        if avg20 < 5e9:          # 일 거래대금 평균 50억 미만 제외
            continue
        last = vals[-1]
        t_last = last / avg20
        t3 = max(vals[-3:]) / avg20
        if t3 < 2.0 or (st.get("rs20") or -99) <= 0:
            continue
        up_bonus = 1.0 if (st.get("down_avg") or -99) > 0 else 0.0
        score = (t3 ** 0.5) * (1 + max(st.get("rs20") or 0, 0) / 12.0) + max(st.get("rs5") or 0, 0) / 8.0 + up_bonus * 0.3
        out.append({**p, **{k: st.get(k) for k in ("rs20", "rs5", "down_avg", "down_win", "down_n", "up_ratio", "chg_pct", "date")},
                    "turn": round(t3, 2), "turn_last": round(t_last, 2),
                    "value_eok": round(last / 1e8, 1), "avg20_eok": round(avg20 / 1e8, 1),
                    "spike_date": h[-1]["d"] if vals[-1] >= max(vals[-3:]) else (h[-2]["d"] if vals[-2] >= vals[-3] else h[-3]["d"]),
                    "link": f"/kr/{p['code']}/",
                    "score": round(score, 2)})
    out.sort(key=lambda x: -x["score"])
    res.update({"ok": True, "items": out[:8], "n_hit": len(out), "errors": []})
    return res


def fetch_kr_burst() -> dict:
    """주도주 후보 — 거래대금 폭발(20일 평균 대비 2.0배 이상) + 지수 대비 RS20 양수 · 시총 5,000억 원 이상."""
    res = _strength_scan()
    res["min_mcap_eok"] = MIN_LEADER_MCAP
    if res.get("ok"):
        res["note"] = ("네이버 일봉 거래대금(종가×거래량) · 배수 = 최근 3거래일 중 최대 ÷ 20일 평균 · "
                       "RS20 = 20거래일 수익률 − 지수 수익률 · 방어승률 = 지수 하락일 중 상승 비율 · 시총 5,000억 원 이상")
    return res


# ----------------------------------------------------------------------------
# 캘린더·이벤트 마이크로 노이즈 레짐 필터
# ----------------------------------------------------------------------------
# FOMC 결과 발표일(둘째 날) · 미 CPI 발표일 — 2026~2027 내장(2027 일부는 연준/BLS 예정치 기준 추정)
FOMC_DATES = ["2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29", "2026-09-16",
              "2026-10-28", "2026-12-09", "2027-01-27", "2027-03-17", "2027-04-28", "2027-06-16",
              "2027-07-28", "2027-09-15", "2027-10-27", "2027-12-08"]
CPI_DATES = ["2026-01-13", "2026-02-11", "2026-03-11", "2026-04-10", "2026-05-12", "2026-06-10",
             "2026-07-14", "2026-08-12", "2026-09-11", "2026-10-13", "2026-11-10", "2026-12-10",
             "2027-01-12", "2027-02-10", "2027-03-10", "2027-04-13", "2027-05-12", "2027-06-10",
             "2027-07-13", "2027-08-11", "2027-09-14", "2027-10-13", "2027-11-10", "2027-12-14"]
KR_FIXED_HOLIDAYS = {"2026-01-01": "신정", "2026-03-01": "삼일절", "2026-05-05": "어린이날",
                       "2026-06-06": "현충일", "2026-08-15": "광복절", "2026-10-03": "개천절",
                       "2026-10-09": "한글날", "2026-12-31": "연말 휴장", "2027-01-01": "신정"}

# 미국 증시 정규 휴장일 (NYSE/Nasdaq) — 미국 세션 롤오버 판정용 (pulse_build.US_HOLIDAYS 와 동일)
US_MARKET_HOLIDAYS = {
    "2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19",
    "2026-07-03", "2026-09-07", "2026-11-26", "2026-12-25",
    "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18",
    "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24",
}


def event_regime(d: dt.date, now: dt.datetime | None = None) -> dict:
    """이벤트/수급 공백 구간 판별. 오늘이 해당 구간이면 low_confidence=True · 배너 문구 반환."""
    ds = d.isoformat()
    reasons, details = [], []
    # 1) 선물·옵션 만기일: 매월 둘째 주 목요일 (3·6·9·12월은 동시만기=쿼드러플위칭)
    first = d.replace(day=1)
    second_thu = first + dt.timedelta(days=(3 - first.weekday()) % 7 + 7)
    if d == second_thu:
        quad = d.month in (3, 6, 9, 12)
        nm = "선물·옵션 동시만기일" if quad else "선물·옵션 만기일"
        reasons.append(nm)
        details.append({"type": "expiry", "name": nm, "date": ds, "note": "매월 둘째 주 목요일 · 만기 롤오버 수급 왜곡"})
    # 2) 연말·연초 수급 공백 12/26~1/5
    if (d.month == 12 and d.day >= 26) or (d.month == 1 and d.day <= 5):
        reasons.append("연말·연초 수급 공백(12/26~1/5)")
        details.append({"type": "yearend", "name": "연말·연초 수급 공백", "date": ds,
                        "note": "12/26~1/5 · 기관·외인 창고정리와 연기금 시장가 매수 종료로 수급 신호 왜곡"})
    # 3) 배당락 전후 (12월 마지막 거래일 부근: 12/28~12/30)
    if d.month == 12 and d.day in (28, 29, 30) and d.weekday() < 5:
        reasons.append("배당락 전후")
        details.append({"type": "dividend", "name": "배당락 전후", "date": ds,
                        "note": "12월 결산 배당기준일(12/31) 전후 · 지수 착시·배당 매수 수급 왜곡"})
    # 4) FOMC / CPI 전후(당일 ±1일)
    for off in (0, -1, 1):
        dd = (d + dt.timedelta(days=off)).isoformat()
        if dd in FOMC_DATES:
            reasons.append("FOMC 발표 전후")
            details.append({"type": "fomc", "name": "FOMC 금리 결정 발표", "date": dd,
                            "note": "발표 전후 변동성·금리 민감 구간" + (" (예정)" if dd.startswith("2027") else "")})
            break
    for off in (0, -1, 1):
        dd = (d + dt.timedelta(days=off)).isoformat()
        if dd in CPI_DATES:
            reasons.append("미 CPI 발표 전후")
            details.append({"type": "cpi", "name": "미국 CPI 발표", "date": dd,
                            "note": "발표 전후 변동성 구간" + (" (예정)" if dd.startswith("2027") else "")})
            break
    # 5) 오늘/내일 휴장
    if ds in KR_FIXED_HOLIDAYS:
        reasons.append(f"휴장일({KR_FIXED_HOLIDAYS[ds]})")
        details.append({"type": "holiday", "name": f"휴장일: {KR_FIXED_HOLIDAYS[ds]}", "date": ds, "note": "한국 증시 휴장"})
    tomorrow = (d + dt.timedelta(days=1)).isoformat()
    if tomorrow in KR_FIXED_HOLIDAYS:
        details.append({"type": "holiday_next", "name": f"내일 휴장: {KR_FIXED_HOLIDAYS[tomorrow]}", "date": tomorrow,
                        "note": "오늘이 연말 마지막 거래일 · 휴장 전 포지션 정리 수급"})
    low = bool(reasons)
    return {"low_confidence": low, "date": ds, "reasons": reasons, "details": details,
            "title": "이벤트/수급 공백 구간" if low else "정상 구간",
            "banner": "⚠️ 예측 신뢰도 낮음 (이벤트/수급 공백 구간 · 관망/비중 축소 권장)" if low else "",
            "calendar_note": "내장 캘린더: 선물·옵션 만기(매월 둘째 목요일) · 연말연초 12/26~1/5 · 배당락 전후 · FOMC/CPI 발표 전후(2026~2027)"}


# ----------------------------------------------------------------------------
# 7단계 결론 판정(강롱~강숏) + 예상 등락 밴드
# ----------------------------------------------------------------------------

def _v7(score: float):
    if score >= 1.5:
        return "강롱", 3
    if score >= 0.8:
        return "롱", 2
    if score >= 0.3:
        return "약롱", 1
    if score > -0.3:
        return "중립", 0
    if score > -0.8:
        return "약숏", -1
    if score > -1.5:
        return "숏", -2
    return "강숏", -3


def _wavg(fs):
    num = sum(s * w for s, w in fs if s is not None)
    den = sum(w for s, w in fs if s is not None)
    return max(-2.0, min(2.0, num / den)) if den else 0.0


def _oi_sig(krx: dict) -> float | None:
    fchg, oi_chg = krx.get("chg_pct"), krx.get("oi_chg")
    if not krx.get("ok") or fchg is None or oi_chg is None:
        return None
    if fchg > 0 and oi_chg > 0:
        return 0.6
    if fchg > 0 and oi_chg < 0:
        return 0.15
    if fchg < 0 and oi_chg > 0:
        return -0.6
    if fchg < 0 and oi_chg < 0:
        return -0.15
    return 0.0


def _band_txt(lo: float, hi: float, pts: tuple | None = None) -> dict:
    txt = f"{lo:+.1f}~{hi:+.1f}%"
    pt = None
    if pts:
        pt = f"{pts[0]:,.0f}~{pts[1]:,.0f}"
    return {"lo": round(lo, 2), "hi": round(hi, 2), "txt": txt, "pt_txt": pt}


def _vobj(score: float, drivers: str, band: dict | None = None) -> dict:
    label, lvl = _v7(score)
    d = {"label": label, "lvl": lvl, "score": round(score, 2), "drivers": drivers}
    if band:
        d["band"] = band
    return d


def _kr_verdicts(snap: dict, mode: str, t: dt.datetime | None = None) -> dict:
    k = snap.get("korea") or {}
    g = snap.get("global") or {}
    idx = k.get("indices") or {}
    ki, kq = idx.get("KOSPI") or {}, idx.get("KOSDAQ") or {}
    krx = k.get("krx_futures") or {}
    fut = k.get("futures") or {}
    w = snap.get("us_watch") or {}
    gi = {x["ticker"]: x for x in (g.get("indices") or [])}
    gf = {x["ticker"]: x for x in (g.get("futures") or [])}
    gm = {x["ticker"]: x for x in (g.get("macro") or [])}
    gs = {x["ticker"]: x for x in (g.get("sectors") or [])}
    ge = {x["ticker"]: x for x in (g.get("extra") or [])}
    spx, ndx, sox = gi.get("^GSPC") or {}, gi.get("^IXIC") or {}, gi.get("^SOX") or {}
    spy = ge.get("SPY") or {}
    spx_pct, ndx_pct, sox_pct = _num(spx.get("chg_pct")), _num(ndx.get("chg_pct")), _num(sox.get("chg_pct"))
    vix = gm.get("^VIX") or {}
    vix_chg = _num(vix.get("chg_pct"))
    tnx = gm.get("^TNX") or {}
    tnx_bp = round((tnx.get("chg") or 0) * 100, 1) if tnx.get("chg") is not None else None
    dxy = gm.get("DX-Y.NYB") or {}
    dxy_pct = _num(dxy.get("chg_pct"))
    fx = k.get("fx") or {}
    fx_pct = _num(fx.get("chg_pct"))

    def rel(tk):
        a, b = _num((gs.get(tk) or {}).get("chg_pct")), _num(spy.get("chg_pct"))
        return round(a - b, 2) if (a is not None and b is not None) else None

    xlp_rel, xlu_rel = rel("XLP"), rel("XLU")
    semi_ext = _num(w.get("semi_ext_avg")) if w.get("semi_ext_live") else None
    sc_kr = _num(((snap.get("scenario") or {}).get("kr") or {}).get("score")) or 0.0
    # 최근 20일 변동폭(ATR%) — 코스피/코스닥 일봉
    hk, hq = _fchart("KOSPI", 32), _fchart("KOSDAQ", 32)
    atr_k, atr_q = _atr20(hk) or 1.5, _atr20(hq) or 2.0
    k_prev_close = _num(ki.get("prev_close")) or _num(ki.get("close"))
    q_prev_close = _num(kq.get("prev_close")) or _num(kq.get("close"))
    fut_price = _num(fut.get("price")) if fut.get("price") is not None else _num(krx.get("close"))
    fut_prev = _num(fut.get("prev_close")) or fut_price
    basis = _num(krx.get("basis")) if krx.get("ok") and krx.get("basis") is not None else _num(fut.get("basis_live"))

    out = {"mode": mode}
    if mode == "pre":
        # ---- 07:30 장전: 🌙 야간선물 최우선 + 갭 추정식(백테스트) + 장중 시나리오(평균회귀 경향) ----
        krw_night = fx_pct if fx_pct is not None else 0.0
        nft = k.get("night_futures") or {}
        night_pct = _num(nft.get("chg_pct")) if nft.get("ok") else None
        # 미국식 갭(12년 백테스트) — 야간선물이 없을 때 단독, 있을 때는 15% 보조로만 합산
        us_gap = None
        if spx_pct is not None:
            us_gap = 0.075 + 0.429 * spx_pct - 0.187 * krw_night
            if semi_ext is not None:
                us_gap += 0.10 * semi_ext
        if night_pct is not None:
            gap_est = (0.85 * night_pct + 0.15 * us_gap) if us_gap is not None else night_pct
        else:
            gap_est = us_gap
        gap_q = None
        if ndx_pct is not None or sox_pct is not None or night_pct is not None:
            gap_q = 0.075 + 0.30 * (ndx_pct if ndx_pct is not None else (spx_pct or 0)) \
                    + 0.16 * (sox_pct or 0) - 0.15 * krw_night
            if night_pct is not None:
                gap_q = 0.65 * gap_q + 0.35 * night_pct
        strong, tag = 0.0, "장중 방향 예측력 낮음 (밤사이 지표는 갭에 이미 반영)"
        if spx_pct is not None:
            if spx_pct <= -2:
                strong = 1.2
                tag = "눌림 반등 여지 (S&P −2%↓ 다음날 장중 반등 승률 61.6%)"
            elif spx_pct <= -1:
                strong = 0.85
                tag = "눌림 반등 여지 (S&P −1%↓ 다음날 장중 반등 승률 55.1%)"
            elif spx_pct >= 1:
                strong = -0.7
                tag = "시가 갭업 추격 자제 (S&P +1%↑ 다음날 장중 양봉 41.1%)"
            elif spx_pct >= 0.5:
                strong = -0.2
                tag = "갭업 추격 신중 (장중 꺾임 경계)"
        # 금리·달러·방어주 로테이션은 방향성은 일관되나 크기가 작은 약신호 → 합산 ±0.6으로 제한
        tilt = 0.0
        if tnx_bp is not None:
            tilt += max(-0.25, min(0.25, -tnx_bp / 10.0))
        if dxy_pct is not None:
            tilt += max(-0.2, min(0.2, -dxy_pct / 1.0))
        if xlp_rel is not None:
            tilt += max(-0.25, min(0.25, -xlp_rel / 1.0))
        if xlu_rel is not None:
            tilt += max(-0.15, min(0.15, -xlu_rel / 1.0))
        if vix_chg is not None:
            tilt += max(-0.15, min(0.15, -vix_chg / 12.0))
        tilt = max(-0.6, min(0.6, tilt))
        intra = max(-1.8, min(1.8, strong + tilt))
        # 🌙 야간선물은 장전 스코어의 최우선 가중치(가중 1.6)
        k_terms = [(_clip(gap_est * 0.85) if gap_est is not None else None, 1.1),
                   (_clip(intra), 0.9), (_clip(sc_kr), 0.5)]
        if night_pct is not None:
            k_terms.insert(0, (_clip(night_pct * 0.85), 1.6))
        k_score = _wavg(k_terms)
        q_terms = [(_clip(gap_q * 0.85) if gap_q is not None else None, 1.0),
                   (_clip(intra * 1.1), 0.8), (_clip(sc_kr), 0.6)]
        if night_pct is not None:
            q_terms.insert(0, (_clip(night_pct * 0.6), 0.8))
        q_score = _wavg(q_terms)
        oi = _oi_sig(krx)
        # 야간선물 종가 − 코스피200 현물 종가 = 야간 세션 베이시스(전일 주간 베이시스보다 최신)
        n_spot = _num(krx.get("spot")) if krx.get("ok") else _num(fut.get("spot"))
        n_close = _num(nft.get("close")) if night_pct is not None else None
        night_basis = round(n_close - n_spot, 2) if (n_close is not None and n_spot) else None
        f_terms = [(_clip(gap_est * 0.85) if gap_est is not None else None, 1.0),
                   (_clip(basis * 0.45) if basis is not None else None, 0.8),
                   (oi, 0.6), (_clip(sc_kr), 0.6)]
        if night_pct is not None:
            # 야간선물이 있으면 전일 주간 베이시스는 밤사이 정보가 빠진 값이라 점수에서 빼고,
            # 야간선물 등락을 대신 넣는다.
            f_terms = [(_clip(night_pct * 0.85), 1.6), (_clip(gap_est * 0.85), 1.0),
                       (oi, 0.6), (_clip(sc_kr), 0.6)]
        f_score = _wavg(f_terms)
        # 예상 밴드 — 반폭 = 0.22×ATR(총 폭 최대 1.1%p), 중심 = 갭 + 0.20×스코어×ATR
        def pre_band(center_pct, atr, prev_close, score):
            base = center_pct if center_pct is not None else 0.0
            c = base + 0.20 * score * atr
            half = min(0.22 * atr, 0.55)
            pts = (prev_close * (1 + (c - half) / 100), prev_close * (1 + (c + half) / 100)) if prev_close else None
            return _band_txt(c - half, c + half, pts), c, half
        k_band, c_k, half_k = pre_band(gap_est, atr_k, k_prev_close, k_score)
        q_band, c_q, half_q = pre_band(gap_q, atr_q, q_prev_close, q_score)
        # 선물: 코스피 밴드 %를 선물 가격에 환산(변동성 약간 확대 ×1.1)
        c_f = c_k * 1.1
        half_f = half_k * 1.1
        f_lo, f_hi = c_f - half_f, c_f + half_f
        f_band = _band_txt(f_lo, f_hi, (fut_prev * (1 + f_lo / 100), fut_prev * (1 + f_hi / 100)) if fut_prev else None)
        _ngap = (gap_est if gap_est is not None else 0.0)
        _fdrv = tag
        if night_pct is not None and gap_est is not None:
            _fdrv = f"야간선물 {night_pct:+.2f}% · 갭 {gap_est:+.2f}%"
            if night_basis is not None and basis is not None:
                _fdrv += f" · 야간 베이시스 {night_basis:+.2f}p (전일 주간 {basis:+.2f}p)"
            elif basis is not None:
                _fdrv += f" · 베이시스 {basis:+.2f}p"
        elif gap_est is not None and basis is not None:
            _fdrv = f"갭 {gap_est:+.2f}% · 베이시스 {basis:+.2f}p"
        out.update({
            "kospi": _vobj(k_score, (f"야간선물 {night_pct:+.2f}% · 갭 예상 {gap_est:+.2f}% · 장중 {intra:+.2f}" if night_pct is not None else f"갭 예상 {gap_est:+.2f}% · 장중 {intra:+.2f}") if gap_est is not None else tag, k_band),
            "kosdaq": _vobj(q_score, (f"야간선물 {night_pct:+.2f}% · 갭 예상 {gap_q:+.2f}%" if (gap_q is not None and night_pct is not None) else f"갭 예상 {gap_q:+.2f}%") if gap_q is not None else tag, q_band),
            "fut": _vobj(f_score, _fdrv, f_band),
            "night_basis": night_basis,
            "gap_est": round(gap_est, 2) if gap_est is not None else None,
            "gap_q_est": round(gap_q, 2) if gap_q is not None else None,
            "night_pct": round(night_pct, 2) if night_pct is not None else None,
            "night_date": nft.get("date") if night_pct is not None else None,
            "center": {"kospi": round(c_k, 2), "kosdaq": round(c_q, 2), "fut": round(c_f, 2),
                       "half": {"kospi": round(half_k, 2), "kosdaq": round(half_q, 2), "fut": round(half_f, 2)},
                       "base": {"kospi": round(_ngap, 2), "kosdaq": round(gap_q if gap_q is not None else 0.0, 2), "fut": round(_ngap * 1.1, 2)}},
            "intra_tag": tag, "intra_score": round(intra, 2), "atr": {"kospi": atr_k, "kosdaq": atr_q},
            "note": (f"갭 예상 {gap_est:+.1f}% (🌙 야간선물 {night_pct:+.2f}% 우선 · S&P {spx_pct:+.1f}%·원/달러 야간 {krw_night:+.2f}%) · {tag}" if (gap_est is not None and night_pct is not None and spx_pct is not None) else (f"갭 예상 {gap_est:+.1f}% (🌙 야간선물 {night_pct:+.2f}% 우선) · {tag}" if (gap_est is not None and night_pct is not None) else (f"갭 예상 {gap_est:+.1f}% (S&P {spx_pct:+.1f}%·원/달러 야간 {krw_night:+.2f}%) · {tag}" if gap_est is not None else tag))),
            "chase_warn": "백테스트: 갭은 시가에 이미 반영 — 장중 시가 추격 매수는 기대값 음(−)",
        })
        return out

    # ---- 09:00~15:00 장중: 실시간 수급·베이시스 중심 ----
    inv_k, inv_q = ki.get("investor_yuk") or {}, kq.get("investor_yuk") or {}
    prog_k, prog_q = ki.get("program_yuk") or {}, kq.get("program_yuk") or {}
    fq = fut.get("investor_yuk") or {}
    k_chg = _num(ki.get("chg_pct")) or 0.0
    q_chg = _num(kq.get("chg_pct")) or 0.0
    f_chg = _num(fut.get("chg_pct")) if fut.get("chg_pct") is not None else (_num(krx.get("chg_pct")) or 0.0)
    oi = _oi_sig(krx)
    k_score = _wavg([(_clip(k_chg * 0.8), 1.5), (_clip((inv_k.get("foreign") or 0) / 1000.0), 1.4),
                     (_clip((inv_k.get("institutional") or 0) / 800.0), 1.0),
                     (_clip((prog_k.get("total") or 0) / 1500.0), 0.7),
                     (_clip(basis * 0.45) if basis is not None else None, 0.8), (_clip(f_chg * 0.5), 0.5)])
    q_score = _wavg([(_clip(q_chg * 0.8), 1.4), (_clip((inv_q.get("foreign") or 0) / 400.0), 1.3),
                     (_clip((inv_q.get("institutional") or 0) / 400.0), 0.8),
                     (_clip((inv_q.get("personal") or 0) / 1000.0), 0.3),
                     (_clip((prog_q.get("total") or 0) / 800.0), 0.6),
                     (_clip(basis * 0.35) if basis is not None else None, 0.5)])
    f_score = _wavg([(_clip(f_chg * 0.8), 1.5), (_clip(basis * 0.5) if basis is not None else None, 1.2),
                     (oi, 0.8), (_clip((fq.get("foreign") or 0) / 3000.0), 0.7)])
    # 남은 장 시간 비율 (09:00~15:30 = 390분)
    t = t or now_kst()
    mins_now = t.hour * 60 + t.minute
    remain = max(0.0, min(1.0, (15 * 60 + 30 - mins_now) / 390.0))
    rtf = math.sqrt(remain) if remain > 0 else 0.0

    def intra_band(cur_chg, score, atr, prev_close):
        center = cur_chg + 0.35 * score * atr * rtf
        half = 0.30 * atr * rtf + 0.12
        pts = (prev_close * (1 + (center - half) / 100), prev_close * (1 + (center + half) / 100)) if prev_close else None
        return _band_txt(center - half, center + half, pts)
    k_band = intra_band(k_chg, k_score, atr_k, k_prev_close)
    q_band = intra_band(q_chg, q_score, atr_q, q_prev_close)
    f_band = intra_band(f_chg, f_score, atr_k * 1.1, fut_prev)
    out.update({
        "kospi": _vobj(k_score, f"코스피 {k_chg:+.2f}% · 외인 {_won(inv_k.get('foreign'))} · 기관 {_won(inv_k.get('institutional'))} · 베이시스 {basis:+.2f}p" if basis is not None else f"코스피 {k_chg:+.2f}%", k_band),
        "kosdaq": _vobj(q_score, f"코스닥 {q_chg:+.2f}% · 외인 {_won(inv_q.get('foreign'))} · 개인 {_won(inv_q.get('personal'))}", q_band),
        "fut": _vobj(f_score, f"선물 {f_chg:+.2f}% · 베이시스 {basis:+.2f}p · ΔOI {('+' if (krx.get('oi_chg') or 0) > 0 else '')}{krx.get('oi_chg') or 0:,.0f}" if basis is not None else f"선물 {f_chg:+.2f}%", f_band),
        "atr": {"kospi": atr_k, "kosdaq": atr_q}, "remain_min": round(remain * 390),
        "note": "실시간 외인·기관·연기금 수급과 선물 베이시스 중심 판단",
        "chase_warn": "백테스트: 장중 시가 추격 매수 기대값 음(−) — 눌림·수급 확인 후 대응",
    })
    return out


def _us_verdicts(snap: dict) -> dict:
    k = snap.get("korea") or {}
    g = snap.get("global") or {}
    w = snap.get("us_watch") or {}
    idx = k.get("indices") or {}
    ki, kq = idx.get("KOSPI") or {}, idx.get("KOSDAQ") or {}
    gf = {x["ticker"]: x for x in (g.get("futures") or [])}
    gi = {x["ticker"]: x for x in (g.get("indices") or [])}
    gsec = [x for x in (g.get("sectors") or [])]
    es, nq = gf.get("ES=F") or {}, gf.get("NQ=F") or {}
    spx, ixic, sox = gi.get("^GSPC") or {}, gi.get("^IXIC") or {}, gi.get("^SOX") or {}
    es_p, nq_p = _num(es.get("chg_pct")), _num(nq.get("chg_pct"))
    spx_p, ixic_p, sox_p = _num(spx.get("chg_pct")), _num(ixic.get("chg_pct")), _num(sox.get("chg_pct"))
    ksp, kq_p = _num(ki.get("chg_pct")) or 0.0, _num(kq.get("chg_pct")) or 0.0
    semi_ext = _num(w.get("semi_ext_avg")) if w.get("semi_ext_live") else None
    ups = sum(1 for x in gsec if (_num(x.get("chg_pct")) or 0) > 0)
    downs = sum(1 for x in gsec if (_num(x.get("chg_pct")) or 0) < 0)
    breadth = (ups - downs) / 6.0
    spx_s = _wavg([(_clip(es_p * 1.3) if es_p is not None else None, 1.3), (_clip(spx_p * 0.35) if spx_p is not None else None, 0.4),
                   (_clip(ksp * 0.35), 0.2), (breadth, 0.3)])
    ndx_s = _wavg([(_clip(nq_p * 1.3) if nq_p is not None else None, 1.3), (_clip(ixic_p * 0.35) if ixic_p is not None else None, 0.3),
                   (_clip(semi_ext * 0.5) if semi_ext is not None else None, 0.3), (_clip(ksp * 0.3), 0.2)])
    sox_s = _wavg([(_clip(nq_p * 1.0) if nq_p is not None else None, 0.8),
                   (_clip(semi_ext * 0.9) if semi_ext is not None else None, 0.6),
                   (_clip(sox_p * 0.4) if sox_p is not None else None, 0.5), (_clip(ksp * 0.3), 0.15)])
    atr_spx = _num(spx.get("atr20")) or 1.0
    atr_ndx = _num(ixic.get("atr20")) or 1.3
    atr_sox = _num(sox.get("atr20")) or 2.2

    def us_band(fut_pct, score, atr, prev_close):
        center = (fut_pct if fut_pct is not None else 0.0) + 0.25 * score * atr
        half = 0.45 * atr
        pts = (prev_close * (1 + (center - half) / 100), prev_close * (1 + (center + half) / 100)) if prev_close else None
        return _band_txt(center - half, center + half, pts)
    return {
        "ndx": _vobj(ndx_s, f"NQ 선물 {nq_p:+.2f}% · 나스닥 전일 {ixic_p:+.2f}%" if nq_p is not None else "",
                     us_band(nq_p, ndx_s, atr_ndx, _num(ixic.get("close")))),
        "spx": _vobj(spx_s, f"ES 선물 {es_p:+.2f}% · S&P 전일 {spx_p:+.2f}%" if es_p is not None else "",
                     us_band(es_p, spx_s, atr_spx, _num(spx.get("close")))),
        "sox": _vobj(sox_s, f"SOX 전일 {sox_p:+.2f}% · 반도체 시간외 {semi_ext:+.2f}%" if semi_ext is not None else (f"SOX 전일 {sox_p:+.2f}%" if sox_p is not None else ""),
                     us_band(nq_p, sox_s, atr_sox, _num(sox.get("close")))),
        "note": "미국장은 개장 갭이 +0.5%를 넘으면 장중에도 이어지는 승률 67.3% (한국과 반대) · 아시아장(코스피/코스닥) 마감 방향도 가중",
        "asia": {"kospi": round(ksp, 2), "kosdaq": round(kq_p, 2)},
    }


def build_verdicts(snap: dict) -> dict:
    t = None
    try:
        iso = snap.get("fetched_at")
        if iso:
            t = dt.datetime.fromisoformat(iso)
            if t.tzinfo is None:
                t = t.replace(tzinfo=KST)
            t = t.astimezone(KST)
    except Exception:
        t = None
    mode = "pre" if (t is not None and (t.hour * 60 + t.minute) < 9 * 60) else "intra"
    kr = _kr_verdicts(snap, mode, t)
    us = _us_verdicts(snap)
    return {"mode": mode, "kr": kr, "us": us}


FORECAST_SLOTS = ["09:00", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00"]


def forecast_path(snap: dict | None) -> dict:
    """07:30 장전 스냅샷(mode=pre)으로 09:00~15:00 시간대별 1차 사전 예측(장중 경로 추정)을 만든다.
    각 시각의 예측 등락률은 시가 갭(base)에서 종가 중심(center)으로 진행률만큼 이동하고,
    반폭은 시간이 지날수록 좁아진다. 실제 그 시각 스냅샷이 들어오면 프론트에서 덮어쓴다."""
    if not isinstance(snap, dict):
        return {"available": False, "rows": []}
    v = snap.get("verdicts") or {}
    kr = v.get("kr") or {}
    cen = kr.get("center") or {}
    if v.get("mode") != "pre" or not cen.get("half"):
        return {"available": False, "rows": []}
    k = snap.get("korea") or {}
    idx = k.get("indices") or {}
    fut = k.get("futures") or {}
    krx = k.get("krx_futures") or {}
    ki, kq = idx.get("KOSPI") or {}, idx.get("KOSDAQ") or {}
    prev = {
        "kospi": _num(ki.get("prev_close")) or _num(ki.get("close")),
        "kosdaq": _num(kq.get("prev_close")) or _num(kq.get("close")),
        "fut": _num(fut.get("prev_close")) or (_num(fut.get("price")) if fut.get("price") is not None else _num(krx.get("close"))),
    }
    half_all = cen.get("half") or {}
    base_all = cen.get("base") or {}
    rows = []
    for h in range(9, 16):
        slot = f"{h:02d}:00"
        p = max(0.0, min(1.0, ((h - 9) * 60) / 390.0))  # 09:00=0 → 15:30=1
        row = {"slot": slot, "p": round(p, 3)}
        for key, src in (("kospi", "kospi"), ("kosdaq", "kosdaq"), ("fut", "fut")):
            c0, hw0, b0 = cen.get(src), half_all.get(src), base_all.get(src)
            vv = kr.get(src) or {}
            if c0 is None or hw0 is None or b0 is None:
                row[key] = None
                continue
            c = b0 + (c0 - b0) * p
            hw = hw0 * (1 - 0.45 * p)
            pc = prev.get(src)
            pts = (pc * (1 + (c - hw) / 100), pc * (1 + (c + hw) / 100)) if pc else None
            row[key] = {"label": vv.get("label"), "lvl": vv.get("lvl"), "score": vv.get("score"),
                        "pct": round(c, 2), "band": _band_txt(c - hw, c + hw, pts)}
        rows.append(row)
    return {"available": True, "base_time": snap.get("fetched_at"), "slots": FORECAST_SLOTS,
            "night_pct": kr.get("night_pct"), "gap_est": kr.get("gap_est"), "rows": rows,
            "note": "사전예측 = 07:30 장전 예측(갭→종가 경로) · 실시간 수급이 들어오면 그 시각 행이 실시간 확정치로 덮어쓰기"}


# ----------------------------------------------------------------------------
# 조립
# ----------------------------------------------------------------------------

def build_snapshot() -> dict:
    t0 = time.time()
    snap = {"fetched_at": now_kst().isoformat(timespec="seconds"), "errors": []}
    ex = ThreadPoolExecutor(max_workers=8)
    futs = {}
    f_kospi = ex.submit(_index_integration, "KOSPI")
    f_kosdaq = ex.submit(_index_integration, "KOSDAQ")
    f_fut = ex.submit(_futures_naver)
    f_fx = ex.submit(_fx_usdkrw)
    f_ind = ex.submit(_industries)
    f_for = ex.submit(_net_buy_rank, "FOREIGNER", 8)
    f_org = ex.submit(_net_buy_rank, "ORGANIZATION", 8)
    f_us = ex.submit(_us_global)
    f_watch = ex.submit(_us_watch)

    def grab(name, fut, default=None):
        try:
            return fut.result(timeout=14)
        except Exception as e:  # noqa: BLE001
            snap["errors"].append(f"{name}: {type(e).__name__}: {str(e)[:120]}")
            return default

    kospi = grab("KOSPI", f_kospi)
    kosdaq = grab("KOSDAQ", f_kosdaq)
    fut = grab("FUT", f_fut, {})
    fx = grab("FX", f_fx, {})
    industries = grab("industries", f_ind, [])
    foreign_top = grab("foreign_top", f_for, [])
    org_top = grab("org_top", f_org, [])
    us = grab("us_global", f_us, {})
    watch = grab("us_watch", f_watch, {"ok": False})

    bizdate = None
    if kospi and kospi.get("deal_date"):
        bizdate = str(kospi["deal_date"])
    elif fut.get("investor_yuk", {}).get("date"):
        bizdate = str(fut["investor_yuk"]["date"])

    # 연기금·거래대금 스크리너는 펄스 보드에서 쓰지 않는다 — KRX·네이버 요청 폭주를 막기 위해 생략
    # (연속 순매수 주도주는 아래 fetch_kr_leaders 가 KRX MDCSTAT02401 를 저부하로 따로 수집)
    f_pen = None
    f_str = None

    inv_detail = {}
    prog_live = {}
    if bizdate:
        f_d1 = ex.submit(_investor_detail, "KOSPI", bizdate)
        f_d2 = ex.submit(_investor_detail, "KOSDAQ", bizdate)
        f_p1 = ex.submit(_program_latest, "KOSPI", bizdate)
        f_p2 = ex.submit(_program_latest, "KOSDAQ", bizdate)
        inv_detail = {"KOSPI": grab("inv_kospi", f_d1, {}), "KOSDAQ": grab("inv_kosdaq", f_d2, {})}
        prog_live = {"KOSPI": grab("prog_kospi", f_p1, {}), "KOSDAQ": grab("prog_kosdaq", f_p2, {})}

    f_krx = ex.submit(_krx_futures, bizdate) if bizdate else None
    krx_fut = grab("krx_futures", f_krx, {"ok": False, "reason": "기준일 없음"}) if f_krx else {"ok": False}
    f_night = ex.submit(_krx_night_futures, now_kst().strftime("%Y%m%d"))
    night_fut = grab("krx_night_futures", f_night, {"ok": False, "reason": "timeout"})
    pension = {"ok": False, "items": [], "errors": ["skipped"]}
    strength = {"ok": False, "items": [], "errors": ["skipped"]}
    ex.shutdown(wait=False)

    # 미국 반도체 시간외 괴리: 5일 평균 변동(방향·변동폭) 대비
    wd = (us or {}).get("watch_daily") or {}
    div = {}
    for sym in CORE_WATCH:
        ext = ((watch.get("quotes") or {}).get(sym) or {}).get("ext") or {}
        e, d5 = _num(ext.get("chg_pct")), wd.get(sym) or {}
        if e is not None and d5:
            sd = d5.get("std5") or 0
            div[sym] = {"ext": e, "avg5": d5.get("avg5"), "abs5": d5.get("abs5"),
                        "gap": round(e - (d5.get("avg5") or 0), 2),
                        "ratio": round(abs(e) / d5["abs5"], 2) if d5.get("abs5") else None,
                        "z": round((e - (d5.get("avg5") or 0)) / sd, 2) if sd else None,
                        "stale": bool(ext.get("stale"))}
    watch["div"] = div
    semi4 = [div[s] for s in ("NVDA", "MU", "AVGO", "SOXX") if s in div]
    if semi4:
        watch["div_avg_gap"] = round(sum(x["gap"] for x in semi4) / len(semi4), 2)
        watch["div_avg_ratio"] = round(sum(x["ratio"] for x in semi4 if x["ratio"] is not None) / len([x for x in semi4 if x["ratio"] is not None]), 2) if any(x["ratio"] is not None for x in semi4) else None
    snap["us_watch"] = watch

    snap["korea"] = {
        "trade_date": bizdate,
        "indices": {"KOSPI": kospi, "KOSDAQ": kosdaq},
        "futures": fut,
        "krx_futures": krx_fut,
        "night_futures": night_fut,
        "fx": fx,
        "investor_detail": inv_detail,
        "program_live": prog_live,
        "industries_all": [{"name": x["name"], "chg_pct": x["chg_pct"], "rise": x["rise"], "fall": x["fall"]} for x in industries],
        "industries_top": industries[:8],
        "industries_bottom": industries[-4:],
        "foreign_top": foreign_top[:6],
        "org_top": org_top[:6],
    }
    snap["global"] = us
    snap["pension"] = pension
    snap["strength"] = strength
    snap["regime"] = event_regime(now_kst().date())
    snap["scenario"] = build_scenario(snap)
    try:
        snap["verdicts"] = build_verdicts(snap)
    except Exception as e:  # noqa: BLE001
        snap["errors"].append(f"verdicts: {type(e).__name__}: {str(e)[:120]}")
    snap["took_s"] = round(time.time() - t0, 2)
    return snap


# ----------------------------------------------------------------------------
# 시나리오 (데이터 기반 점수 → 방향성 압력 + 체크 기준선)
# ----------------------------------------------------------------------------

def _clip(x, lo=-2.0, hi=2.0):
    return max(lo, min(hi, x))


def _pct(v):
    return f"{v:+.2f}%" if isinstance(v, (int, float)) else "—"


def _won(v):
    if not isinstance(v, (int, float)):
        return "—"
    return f"{v:+,.0f}억"


def _find(lst, ticker):
    for x in lst or []:
        if x.get("ticker") == ticker:
            return x
    return None


def build_scenario(snap: dict) -> dict:
    k = snap.get("korea") or {}
    g = snap.get("global") or {}
    krx = k.get("krx_futures") or {}
    fut = k.get("futures") or {}
    fx = k.get("fx") or {}
    idx = k.get("indices") or {}
    gidx = {x["ticker"]: x for x in (g.get("indices") or [])}
    gfut = {x["ticker"]: x for x in (g.get("futures") or [])}
    gmac = {x["ticker"]: x for x in (g.get("macro") or [])}
    gsec = {x["ticker"]: x for x in (g.get("sectors") or [])}
    gext = {x["ticker"]: x for x in (g.get("extra") or [])}

    def add(factors, name, value_txt, score, weight, note=""):
        factors.append({"name": name, "value": value_txt, "score": round(score, 2), "weight": weight, "note": note})

    # ---------------- 한국 장전 (07:30) ----------------
    kf = []
    spx, ixic, sox = gidx.get("^GSPC"), gidx.get("^IXIC"), gidx.get("^SOX")
    # 🌙 코스피200 야간선물(KRX 확정치) — 장전 최우선 신호
    nft = k.get("night_futures") or {}
    night_pct = _num(nft.get("chg_pct")) if nft.get("ok") else None
    if night_pct is not None:
        _nv = (f"{nft['close']:,.2f} ({night_pct:+.2f}%) · {nft.get('date_label', '야간')}"
               if nft.get("close") is not None else f"{night_pct:+.2f}%")
        add(kf, "코스피200 야간선물(전일 주간종가 대비)", _nv,
            _clip(night_pct * 0.9), 3.0, "밤사이 미국장·환율을 반영한 장전 최우선 신호 — 갭·방향에 1순위 반영")
    us_avg = None
    if spx and ixic:
        us_avg = (spx["chg_pct"] or 0) * 0.5 + (ixic["chg_pct"] or 0) * 0.3 + ((sox or {}).get("chg_pct") or 0) * 0.2
        add(kf, "미국 야간 마감(밤사이 미국장)",
            f"S&P500 {_pct(spx['chg_pct'])} · 나스닥 {_pct(ixic['chg_pct'])} · SOX {_pct((sox or {}).get('chg_pct'))}",
            _clip(us_avg * 1.2), 0.6 if night_pct is not None else 0.9,
            "야간선물에 이미 반영된 부분이라 가중치 축소" if night_pct is not None else "백테스트: 갭 적중 74% — 시가에 반영됨")
    es, nq = gfut.get("ES=F"), gfut.get("NQ=F")
    if es and nq:
        favg = (es["chg_pct"] or 0) * 0.6 + (nq["chg_pct"] or 0) * 0.4
        add(kf, "미국 선물(ES/NQ)", f"ES {_pct(es['chg_pct'])} · NQ {_pct(nq['chg_pct'])}", _clip(favg * 1.5), 1.2)
    _w = snap.get("us_watch") or {}
    if _w.get("semi_ext_live") and isinstance(_w.get("semi_ext_avg"), (int, float)):
        add(kf, "미국 반도체 시간외(NVDA·MU·AVGO·SOXX)", f"평균 {_w['semi_ext_avg']:+.2f}% (프리/애프터마켓 실시간)",
            _clip(_w["semi_ext_avg"] * 1.5), 1.0, "한국 야간·장전 시간외 수급 선행 신호")
    # 코스피200 선물 베이시스·미결제
    basis = krx.get("basis")
    oi_chg = krx.get("oi_chg")
    fchg = krx.get("chg_pct")
    if krx.get("ok") and basis is not None:
        s = _clip(basis * 0.6)
        note = "정상 베이시스"
        if fchg is not None and oi_chg is not None:
            if fchg > 0 and oi_chg > 0:
                s += 0.8; note = "가격↑+미결제↑ = 신규 롱 유입"
            elif fchg > 0 and oi_chg < 0:
                s += 0.2; note = "가격↑+미결제↓ = 숏커버링 성격"
            elif fchg < 0 and oi_chg > 0:
                s -= 0.8; note = "가격↓+미결제↑ = 신규 숏 유입"
            elif fchg < 0 and oi_chg < 0:
                s -= 0.2; note = "가격↓+미결제↓ = 롱 청산 성격"
        add(kf, "코스피200 선물 베이시스·ΔOI",
            f"베이시스 {basis:+.2f}p ({krx.get('basis_pct'):+.2f}%) · 미결제 {krx.get('oi'):,.0f} ({oi_chg:+,.0f}계약)"
            if (krx.get("oi") is not None and oi_chg is not None) else f"베이시스 {basis:+.2f}p",
            _clip(s), 1.3, note)
    # 전일 수급 (KOSPI+KOSDAQ)
    def inv_net(d):
        if not d:
            return None
        return (d.get("foreign") or 0) + (d.get("institutional") or 0)
    k1 = (idx.get("KOSPI") or {}).get("investor_yuk")
    k2 = (idx.get("KOSDAQ") or {}).get("investor_yuk")
    if k1 or k2:
        fn = (k1 or {}).get("foreign", 0) + (k2 or {}).get("foreign", 0)
        inn = (k1 or {}).get("institutional", 0) + (k2 or {}).get("institutional", 0)
        pn = (k1 or {}).get("personal", 0) + (k2 or {}).get("personal", 0)
        add(kf, "전일 외국인·기관 순매수",
            f"외국인 {_won(fn)} · 기관 {_won(inn)} · 개인 {_won(pn)}", _clip((fn + inn) / 3500.0), 1.2)
    # 프로그램 매매 (차익+비차익)
    p1 = (idx.get("KOSPI") or {}).get("program_yuk") or {}
    p2 = (idx.get("KOSDAQ") or {}).get("program_yuk") or {}
    if p1.get("total") is not None or p2.get("total") is not None:
        pt = (p1.get("total") or 0) + (p2.get("total") or 0)
        pa = (p1.get("arb") or 0) + (p2.get("arb") or 0)
        add(kf, "전일 프로그램 매매", f"전체 {_won(pt)} (차익 {_won(pa)})", _clip(pt / 3000.0), 0.8)
    # 환율
    if fx.get("rate"):
        add(kf, "원/달러 환율", f"{fx['rate']:,.1f}원 ({_pct(fx.get('chg_pct'))})", _clip(-(fx.get("chg_pct") or 0) * 2.0), 0.8,
            "원화 약세는 외인 수급 부담" if (fx.get("chg_pct") or 0) > 0 else "원화 강세는 외인 우호적")
    # 갭 추정식 (12년 백테스트: gap ≈ 0.075 + 0.429×S&P − 0.187×원/달러 야간)
    # 🌙 야간선물 확정치가 있으면 갭은 '야간선물 85% + 미국식 갭 15%'로 앵커한다(최우선 가중).
    gap_est = None
    us_gap = None
    if spx and spx.get("chg_pct") is not None:
        us_gap = 0.075 + 0.429 * spx["chg_pct"] - 0.187 * (fx.get("chg_pct") or 0)
    if night_pct is not None:
        gap_est = (0.85 * night_pct + 0.15 * us_gap) if us_gap is not None else night_pct
        _gv = (f"갭 {gap_est:+.2f}% 예상 · 야간선물 {night_pct:+.2f}% 우선"
               + (f" (미국식 갭 {us_gap:+.2f}%)" if us_gap is not None else ""))
        _gnote = "야간선물 확정치를 1순위로 반영 — 갭은 시가에 선반영"
    elif us_gap is not None:
        gap_est = us_gap
        _gv = f"갭 {gap_est:+.2f}% 예상 · 갭 적중 74.5%"
        _gnote = "갭은 시가에 선반영 — 장중은 평균회귀 별도 판단"
    else:
        _gv, _gnote = "", ""
    if gap_est is not None:
        add(kf, "갭 예상(밤사이 미국 → 코스피 시가)", _gv, _clip(gap_est * 1.2), 1.2, _gnote)
    # 방어주 상대강도 (XLP−SPY) — 역방향 r=−0.44
    spy_x, xlp_x = gext.get("SPY") or {}, gsec.get("XLP") or {}
    if spy_x.get("chg_pct") is not None and xlp_x.get("chg_pct") is not None:
        xrel = xlp_x["chg_pct"] - spy_x["chg_pct"]
        add(kf, "방어주 상대강도(XLP−SPY, 역방향)",
            f"XLP {xlp_x['chg_pct']:+.2f}% vs SPY {spy_x['chg_pct']:+.2f}% (상대 {xrel:+.2f}%p)",
            _clip(-xrel * 1.8), 0.7, "필수소비재가 S&P를 이기면 다음날 한국 약세 (r=−0.44)")
    # VIX
    vix = gmac.get("^VIX")
    if vix:
        v = vix["close"]
        s = 0.5 if v < 15 else 0 if v < 20 else -1.0 if v < 25 else -2.0
        add(kf, "VIX(미국 공포지수)", f"{v:.2f} ({_pct(vix['chg_pct'])})", s, 0.8)
    # 10Y
    tnx = gmac.get("^TNX")
    if tnx and tnx.get("chg") is not None:
        bp = tnx["chg"] * 100  # %p → bp
        s = -1.0 if bp > 6 else -0.5 if bp > 3 else 1.0 if bp < -6 else 0.5 if bp < -3 else 0
        add(kf, "미 국채 10년물", f"{tnx['close']:.3f}% ({bp:+.1f}bp)", s, 0.8,
            "금리 ↓ 우호 · 금리 +3bp↑ 다음날 갭상승일 장중 양봉 42.7%" if bp > 0 else "금리 ↓ 우호 (갭상승일 양봉 51.7% vs 금리↑ 42.7%)")

    # ---------------- 미국 장전 (22:30) ----------------
    uf_ = []
    if es and nq and gfut.get("YM=F") and gfut.get("RTY=F"):
        w = es["chg_pct"] * 0.4 + nq["chg_pct"] * 0.35 + gfut["YM=F"]["chg_pct"] * 0.15 + gfut["RTY=F"]["chg_pct"] * 0.10
        add(uf_, "미국 지수 선물(장전)", f"ES {_pct(es['chg_pct'])} · NQ {_pct(nq['chg_pct'])} · YM {_pct(gfut['YM=F']['chg_pct'])}",
            _clip(w * 1.6), 1.8)
    if _w.get("semi_ext_live") and isinstance(_w.get("semi_ext_avg"), (int, float)):
        add(uf_, "미국 반도체 시간외(NVDA·MU·AVGO·SOXX)", f"평균 {_w['semi_ext_avg']:+.2f}% (프리/애프터마켓 실시간)",
            _clip(_w["semi_ext_avg"] * 1.5), 1.0)
    if spx and ixic:
        prev_avg = spx["chg_pct"] * 0.5 + ixic["chg_pct"] * 0.3 + ((sox or {}).get("chg_pct") or 0) * 0.2
        add(uf_, "전일 미국장 마감", f"S&P500 {_pct(spx['chg_pct'])} · 나스닥 {_pct(ixic['chg_pct'])} · SOX {_pct((sox or {}).get('chg_pct'))}",
            _clip(prev_avg * 0.8), 1.0)
    ki, kq = idx.get("KOSPI"), idx.get("KOSDAQ")
    if ki and ki.get("chg_pct") is not None:
        kv = (ki["chg_pct"] or 0) * 0.6 + ((kq or {}).get("chg_pct") or 0) * 0.4
        add(uf_, "한국장 당일 마감", f"코스피 {_pct(ki['chg_pct'])} · 코스닥 {_pct((kq or {}).get('chg_pct'))}", _clip(kv * 0.6), 0.9)
    if k1 or k2:
        fn = (k1 or {}).get("foreign", 0) + (k2 or {}).get("foreign", 0)
        add(uf_, "한국 외국인 수급", f"외국인 {_won(fn)}", _clip(fn / 4000.0), 0.7)
    if gsec:
        ups = sum(1 for x in gsec.values() if (x.get("chg_pct") or 0) > 0)
        downs = sum(1 for x in gsec.values() if (x.get("chg_pct") or 0) < 0)
        add(uf_, "미국 섹터 확산도", f"상승 {ups} / 하락 {downs} (12개 ETF)", _clip((ups - downs) / 4.0), 0.7)
    if vix:
        v = vix["close"]
        s = 0.5 if v < 15 else 0 if v < 20 else -1.0 if v < 25 else -2.0
        add(uf_, "VIX", f"{v:.2f} ({_pct(vix['chg_pct'])})", s, 0.7)
    if tnx and tnx.get("chg") is not None:
        bp = tnx["chg"] * 100
        s = -1.0 if bp > 6 else -0.5 if bp > 3 else 1.0 if bp < -6 else 0.5 if bp < -3 else 0
        add(uf_, "미 국채 10년물", f"{tnx['close']:.3f}% ({bp:+.1f}bp)", s, 0.5)
    if fx.get("rate"):
        add(uf_, "원/달러 환율", f"{fx['rate']:,.1f}원 ({_pct(fx.get('chg_pct'))})", 0.0, 0.4, "미장 방향성보다 수출주 심리 참고")

    def summarize(factors, mode):
        num = sum(f["score"] * f["weight"] for f in factors)
        den = sum(f["weight"] for f in factors) or 1
        sc = num / den
        if sc >= 0.45:
            label, tone = "상방 우위", "up"
        elif sc <= -0.45:
            label, tone = "하방 경계", "down"
        else:
            label, tone = "중립/혼조", "flat"
        pos = [f["name"] for f in sorted(factors, key=lambda x: -(x["score"] * x["weight"]))[:2] if f["score"] * f["weight"] > 0.15]
        neg = [f["name"] for f in sorted(factors, key=lambda x: (x["score"] * x["weight"]))[:2] if f["score"] * f["weight"] < -0.15]
        if tone == "up":
            summary = ("상방 근거: " + ", ".join(pos)) + ((" / 주의: " + ", ".join(neg)) if neg else "")
        elif tone == "down":
            summary = ("하방 압력: " + ", ".join(neg)) + ((" / 반등 근거: " + ", ".join(pos)) if pos else "")
        else:
            summary = "상방·하방 근거가 엇갈림 — " + (", ".join(pos) if pos else "뚜렷한 주도 근거 없음") + ((" vs " + ", ".join(neg)) if neg else "")
        return {"label": label, "tone": tone, "score": round(sc, 2), "summary": summary}

    def checks_kr():
        out = []
        nft2 = k.get("night_futures") or {}
        if nft2.get("ok") and nft2.get("close"):
            nc = nft2["close"]
            npct = nft2.get("chg_pct")
            nprev = nft2.get("prev_close")
            out.append({"name": "코스피200 야간선물(확정 종가)", "level": f"{nc:,.2f}",
                        "text": (f"{nft2.get('date_label', '야간')} 종가 {nc:,.2f} ({npct:+.2f}%) — 주간종가 {nprev:,.2f} 대비 · "
                                 f"{nc:,.2f} 회복 시 반등, 아래 유지 시 약세") if (npct is not None and nprev) else f"{nc:,.2f}"})
        if krx.get("ok") and krx.get("close"):
            c = krx["close"]
            if ksum["tone"] == "up":
                txt = f"전일 종가 {c:,.2f} 회복 유지 시 상방 시나리오 유효 · 이탈 지속 시 무효"
            elif ksum["tone"] == "down":
                txt = f"{c:,.2f} 회복 시 하방 시나리오 무효 · 이탈 시 추가 약세"
            else:
                txt = f"{c:,.2f} 상회 시 상방 우위 · 하회 시 하방 경계 전환 기준선"
            out.append({"name": "코스피200 선물(최근월물)", "level": f"{c:,.2f}", "text": txt})
        if ki and ki.get("close"):
            c = ki["close"]
            out.append({"name": "코스피", "level": f"{c:,.2f}", "text": f"전일 종가 {c:,.2f} — 시초 갭 이후 이 레벨 지지/이탈 확인"})
        if fx.get("rate"):
            r = fx["rate"]
            out.append({"name": "원/달러 환율", "level": f"{r:,.1f}", "text": f"{r + 7:,.0f}원 상회 시 외인 이탈 압력 확대 · {r - 7:,.0f}원 하회 시 외인 우호적"})
        if es:
            out.append({"name": "S&P500 선물(ES)", "level": f"{es['prev_close']:,.2f}", "text":
                        f"전일 종가 {es['prev_close']:,.2f} 하회 지속 시 반등 제한 · 상회 시 위험선호 회복"})
        if vix:
            out.append({"name": "VIX", "level": "20.00", "text": f"현재 {vix['close']:.2f} — 20 상회 시 위험회피 전환, 15 하회 시 안정"})
        if krx.get("ok") and krx.get("basis") is not None:
            b = krx["basis"]
            out.append({"name": "베이시스", "level": f"{b:+.2f}p", "text": f"0p 하회(백워데이션) 시 선물 매도 우위 신호"})
        return out

    def checks_us():
        out = []
        if es:
            out.append({"name": "S&P500 선물(ES)", "level": f"{es['prev_close']:,.2f}", "text": f"전일 종가 {es['prev_close']:,.2f} 상회 유지 시 상방 · 하회 시 약세 압력"})
        if nq:
            out.append({"name": "나스닥 100 선물(NQ)", "level": f"{nq['prev_close']:,.2f}", "text": f"전일 종가 {nq['prev_close']:,.2f} — 기술주 주도력 확인"})
        if vix:
            out.append({"name": "VIX", "level": "20.00", "text": f"현재 {vix['close']:.2f} — 20 상회 시 위험회피"})
        if tnx:
            out.append({"name": "미 10년물 금리", "level": f"{tnx['close']:.2f}%", "text": f"{tnx['close'] + 0.05:.2f}% 상회 시 성장주 밸류 부담, {tnx['close'] - 0.05:.2f}% 하회 시 우호적"})
        return out

    ksum = summarize(kf, "kr")
    usum = summarize(uf_, "us")
    # 백테스트 기반 장전 주석 (갭 예상 vs 장중 시나리오)
    spx_pct = (spx or {}).get("chg_pct")
    if spx_pct is not None:
        if spx_pct <= -2:
            intra_tag = "눌림 반등 여지 (S&P −2%↓ 다음날 장중 반등 승률 61.6%)"
        elif spx_pct <= -1:
            intra_tag = "눌림 반등 여지 (S&P −1%↓ 다음날 장중 반등 승률 55.1%)"
        elif spx_pct >= 1:
            intra_tag = "시가 갭업 추격 자제 (S&P +1%↑ 다음날 장중 양봉 41.1%)"
        elif spx_pct >= 0.5:
            intra_tag = "갭업 추격 신중 (장중 꺾임 경계)"
        else:
            intra_tag = "장중 방향 예측력 낮음 — 시가 갭 추종 신중"
    else:
        intra_tag = "밤사이 미국 데이터 없음"
    kr_out = {**ksum, "factors": kf, "checks": checks_kr(), "gap_est": round(gap_est, 2) if gap_est is not None else None,
              "intra_tag": intra_tag, "backtest_note": "12년 백테스트: 갭 적중 74.5% · 장중 시가 추격 매수 기대값 음(−)"}
    return {"kr": kr_out,
            "us": {**usum, "factors": uf_, "checks": checks_us(),
                   "backtest_note": "12년 백테스트: 미국장은 갭 > +0.5%면 장중 이어짐 승률 67.3% (한국과 반대)"}}


# ----------------------------------------------------------------------------
# 장중 타임라인 한 줄 요약
# ----------------------------------------------------------------------------

def _totals(snap: dict) -> dict:
    """KOSPI+KOSDAQ 합산 핵심 수치(장전 기준 vs 장중 비교용)."""
    k = snap.get("korea") or {}
    idx = k.get("indices") or {}
    ki, kq = idx.get("KOSPI") or {}, idx.get("KOSDAQ") or {}
    krx = k.get("krx_futures") or {}
    fut = k.get("futures") or {}
    fx = k.get("fx") or {}
    inv_k = ki.get("investor_yuk") or {}
    inv_q = kq.get("investor_yuk") or {}
    p1 = ki.get("program_yuk") or {}
    p2 = kq.get("program_yuk") or {}
    g = snap.get("global") or {}
    gf = {x["ticker"]: x for x in (g.get("futures") or [])}
    gm = {x["ticker"]: x for x in (g.get("macro") or [])}
    sc = (snap.get("scenario") or {}).get("kr") or {}
    def sumv(a, b, key):
        if not a and not b:
            return None
        return round((a or {}).get(key, 0) + (b or {}).get(key, 0), 1)
    w = snap.get("us_watch") or {}
    cx = w.get("core_ext") or {}
    return {
        "scenario_tone": sc.get("tone"), "scenario_label": sc.get("label"), "scenario_score": sc.get("score"),
        "semi_ext": w.get("semi_ext_avg"), "semi_ext_live": w.get("semi_ext_live"),
        "nvda_ext": cx.get("NVDA"), "mu_ext": cx.get("MU"), "avgo_ext": cx.get("AVGO"), "soxx_ext": cx.get("SOXX"),
        "tsla_ext": cx.get("TSLA"), "aapl_ext": cx.get("AAPL"),
        "kospi": ki.get("close"), "kospi_pct": ki.get("chg_pct"),
        "kosdaq": kq.get("close"), "kosdaq_pct": kq.get("chg_pct"),
        "fut": fut.get("price") if fut.get("price") is not None else krx.get("close"),
        "fut_pct": fut.get("chg_pct") if fut.get("chg_pct") is not None else krx.get("chg_pct"),
        "basis": fut.get("basis_live") if fut.get("basis_live") is not None else krx.get("basis"),
        "oi": krx.get("oi"), "oi_chg": krx.get("oi_chg"),
        "foreign": sumv(inv_k, inv_q, "foreign"), "inst": sumv(inv_k, inv_q, "institutional"),
        "personal": sumv(inv_k, inv_q, "personal"),
        "program": round((p1.get("total") or 0) + (p2.get("total") or 0), 1) if (p1 or p2) else None,
        "program_arb": round((p1.get("arb") or 0) + (p2.get("arb") or 0), 1) if (p1 or p2) else None,
        "fx": fx.get("rate"), "fx_pct": fx.get("chg_pct"),
        "vix": (gm.get("^VIX") or {}).get("close"),
        "es": (gf.get("ES=F") or {}).get("close"), "es_pct": (gf.get("ES=F") or {}).get("chg_pct"),
        "nq_pct": (gf.get("NQ=F") or {}).get("chg_pct"),
        "trade_date": k.get("trade_date"),
    }


def timeline_row(snap: dict) -> dict:
    t = _totals(snap)
    t["t"] = snap.get("fetched_at")
    v = snap.get("verdicts") or {}
    if not v:
        try:
            v = build_verdicts(snap)
        except Exception:
            v = {}
    kr = v.get("kr") or {}
    for key, kk in (("kv_k", "kospi"), ("kv_q", "kosdaq"), ("kv_f", "fut")):
        x = kr.get(kk) or {}
        t[key] = x.get("label")
        t[key + "_lvl"] = x.get("lvl")
        bd = x.get("band") or {}
        t[key + "_band"] = bd.get("txt")
        t[key + "_band_pt"] = bd.get("pt_txt")
    t["v_mode"] = v.get("mode")
    us = v.get("us") or {}
    for key, kk in (("uv_n", "ndx"), ("uv_s", "spx"), ("uv_x", "sox")):
        x = us.get(kk) or {}
        t[key] = x.get("label")
        t[key + "_lvl"] = x.get("lvl")
        bd = x.get("band") or {}
        t[key + "_band"] = bd.get("txt")
    sc = ((snap.get("scenario") or {}).get("kr") or {}).get("score")
    t["p_up"] = round(max(5.0, min(95.0, 50 + (sc or 0) * 25)), 1) if sc is not None else None
    return t


def compare_kr(base_snap: dict | None, cur_snap: dict | None) -> dict:
    """장전(07:30) 기준 스냅샷 vs 현재 스냅샷 비교표 + 변화 배지."""
    if not base_snap or not cur_snap:
        return {"available": False, "rows": [], "changed": 0}
    b, c = _totals(base_snap), _totals(cur_snap)
    rows = []

    def add(key, name, unit, before, after, fmt, badge, dirn=0):
        rows.append({"key": key, "name": name, "unit": unit, "before": before, "after": after,
                     "before_txt": fmt(before) if before is not None else "—",
                     "after_txt": fmt(after) if after is not None else "—",
                     "badge": badge, "dir": dirn,
                     "delta_txt": _delta_txt(before, after, unit)})

    # 1) 시나리오
    tone_b, tone_c = b.get("scenario_tone"), c.get("scenario_tone")
    badge = "방향 전환" if (tone_b and tone_c and tone_b != tone_c) else "유지"
    rows.append({"key": "scenario", "name": "시나리오", "unit": "",
                 "before_txt": b.get("scenario_label") or "—", "after_txt": c.get("scenario_label") or "—",
                 "delta_txt": f"점수 {b.get('scenario_score'):+.2f} → {c.get('scenario_score'):+.2f}" if b.get('scenario_score') is not None and c.get('scenario_score') is not None else "",
                 "badge": badge, "dir": 1 if tone_c == "up" else (-1 if tone_c == "down" else 0),
                 "changed": bool(tone_b != tone_c)})

    # 2) 코스피
    d = _diff(b.get("kospi_pct"), c.get("kospi_pct"))
    badge = "방향 전환" if (_sign(b.get("kospi_pct")) * _sign(c.get("kospi_pct")) < 0) else (
        "강세 확대" if (d or 0) >= 0.4 else "약세 확대" if (d or 0) <= -0.4 else "유지")
    add("kospi", "코스피", "pt", b.get("kospi_pct"), c.get("kospi_pct"), lambda v: f"{v:+.2f}%", badge, _pct_dir(b.get("kospi_pct"), c.get("kospi_pct")))
    add("kosdaq", "코스닥", "pt", b.get("kosdaq_pct"), c.get("kosdaq_pct"), lambda v: f"{v:+.2f}%", _move_badge(b.get("kosdaq_pct"), c.get("kosdaq_pct")), _pct_dir(b.get("kosdaq_pct"), c.get("kosdaq_pct")))
    add("fut", "코스피200 선물", "p", b.get("fut_pct"), c.get("fut_pct"), lambda v: f"{v:+.2f}%", _move_badge(b.get("fut_pct"), c.get("fut_pct")), _pct_dir(b.get("fut_pct"), c.get("fut_pct")))
    add("basis", "베이시스", "p", b.get("basis"), c.get("basis"), lambda v: f"{v:+.2f}p",
        "베이시스 개선" if (_diff(b.get("basis"), c.get("basis")) or 0) >= 0.8 else "베이시스 악화" if (_diff(b.get("basis"), c.get("basis")) or 0) <= -0.8 else "유지",
        1 if (_diff(b.get("basis"), c.get("basis")) or 0) > 0 else -1)
    add("oi", "선물 미결제약정(확정)", "계약", b.get("oi"), c.get("oi"), lambda v: f"{v:,.0f}",
        "신규 포지션" if (c.get("oi") is not None and b.get("oi") is not None and c["oi"] != b["oi"]) else "유지", 0)

    # 3) 수급 (KOSPI+KOSDAQ 합산, 억원)
    for key, nm in (("foreign", "외국인 순매수"), ("inst", "기관 순매수"), ("personal", "개인 순매수")):
        bb, cc = b.get(key), c.get(key)
        badge, dirn = _flow_badge(bb, cc)
        add(key, nm, "억", bb, cc, lambda v: f"{v:+,.0f}억", badge, dirn)
    pb, pc = b.get("program"), c.get("program")
    badge, dirn = _flow_badge(pb, pc, strong=600)
    add("program", "프로그램 매매(전체)", "억", pb, pc, lambda v: f"{v:+,.0f}억", badge, dirn)

    # 4) 환율/매크로
    fx_b, fx_c = b.get("fx"), c.get("fx")
    dfx = _diff(fx_b, fx_c)
    badge = "원화 약세" if (dfx or 0) >= 5 else "원화 강세" if (dfx or 0) <= -5 else "유지"
    add("fx", "원/달러 환율", "원", fx_b, fx_c, lambda v: f"{v:,.1f}원", badge, -1 if (dfx or 0) > 0 else 1 if (dfx or 0) < 0 else 0)
    vb, vc = b.get("vix"), c.get("vix")
    badge = "경계 진입" if (vb is not None and vc is not None and vb < 20 <= vc) else ("경계 해제" if (vb is not None and vc is not None and vb >= 20 > vc) else "유지")
    add("vix", "VIX", "", vb, vc, lambda v: f"{v:.2f}", badge, -1 if (vc or 0) >= 20 else 0)
    add("es", "S&P500 선물(ES)", "%", b.get("es_pct"), c.get("es_pct"), lambda v: f"{v:+.2f}%", _move_badge(b.get("es_pct"), c.get("es_pct")), _pct_dir(b.get("es_pct"), c.get("es_pct")))
    add("nq", "나스닥100 선물(NQ)", "%", b.get("nq_pct"), c.get("nq_pct"), lambda v: f"{v:+.2f}%", _move_badge(b.get("nq_pct"), c.get("nq_pct")), _pct_dir(b.get("nq_pct"), c.get("nq_pct")))
    add("semi_ext", "미국 반도체 시간외(4종 평균)", "%", b.get("semi_ext"), c.get("semi_ext"), lambda v: f"{v:+.2f}%",
        _move_badge(b.get("semi_ext"), c.get("semi_ext")), _pct_dir(b.get("semi_ext"), c.get("semi_ext")))
    for key, nm in (("nvda_ext", "엔비디아(NVDA) 시간외"), ("tsla_ext", "테슬라(TSLA) 시간외"), ("aapl_ext", "애플(AAPL) 시간외")):
        add(key, nm, "%", b.get(key), c.get(key), lambda v: f"{v:+.2f}%", _move_badge(b.get(key), c.get(key)), _pct_dir(b.get(key), c.get(key)))

    changed = sum(1 for r in rows if r["badge"] not in ("유지", "당일 집계 전", ""))
    return {"available": True, "rows": rows, "changed": changed,
            "baseline_time": base_snap.get("fetched_at"), "current_time": cur_snap.get("fetched_at"),
            "same_date": b.get("trade_date") == c.get("trade_date"),
            "base_trade_date": b.get("trade_date"), "cur_trade_date": c.get("trade_date")}


def _diff(a, b):
    if a is None or b is None:
        return None
    return round(b - a, 4)


def _pct_dir(b, c):
    """등락률 변화 방향: 0선을 넘으면 전환 방향, 아니면 변화폭의 부호."""
    if b is None or c is None:
        return 0
    if _sign(b) * _sign(c) < 0:
        return 1 if c > 0 else -1
    d = c - b
    if d > 0.05:
        return 1
    if d < -0.05:
        return -1
    return _sign(c)


def _sign(v):
    if v is None:
        return 0
    return 1 if v > 0 else (-1 if v < 0 else 0)


def _move_badge(a, b):
    d = _diff(a, b)
    if d is None:
        return "유지"
    if _sign(a) * _sign(b) < 0:
        return "방향 전환"
    if d >= 0.4:
        return "강세 확대"
    if d <= -0.4:
        return "약세 확대"
    return "유지"


def _flow_badge(a, b, strong=400):
    if a is None or b is None:
        return "유지", 0
    if _sign(a) <= 0 < b:
        return "순매수 전환", 1
    if _sign(a) >= 0 > b:
        return "순매도 전환", -1
    d = b - a
    if d >= strong:
        return "수급 강화", 1
    if d <= -strong:
        return "수급 약화", -1
    return "유지", 0


def _delta_txt(before, after, unit):
    if before is None or after is None:
        return ""
    try:
        d = after - before
    except Exception:
        return ""
    if abs(d) < 1e-9:
        return "변동 없음"
    if unit == "원":
        return f"{d:+,.1f}원"
    if unit == "억":
        return f"{d:+,.0f}억"
    if unit == "%":
        return f"{d:+.2f}%p"
    if unit == "p":
        return f"{d:+.2f}p"
    return f"{d:+,.2f}"


def is_kr_market_hours(t: dt.datetime | None = None) -> bool:
    t = t or now_kst()
    if t.weekday() >= 5:
        return False
    hm = t.hour * 60 + t.minute
    return 9 * 60 <= hm <= 15 * 60 + 40


# ============================================================================
# 펄스 보드 확장 수집 — 국내 장중 시계열 · 미국 장중 시계열 · 주도주 연속 순매수
# ============================================================================

import threading  # noqa: E402

_tls_krx = threading.local()


def _krx_sess() -> _KrxSession:
    s = getattr(_tls_krx, "s", None)
    if s is None:
        s = _KrxSession()
        s.ensure()
        _tls_krx.s = s
    return s


def _naver_index_minute(symbol: str, yyyymmdd: str) -> list:
    """네이버 차트 API 분봉 → [[HH:MM, 가격], ...] 오름차순 (장중 실시간 포함)."""
    url = f"https://api.stock.naver.com/chart/domestic/index/{symbol}/minute"
    r = requests.get(url, params={"startTime": f"{yyyymmdd}090000", "endTime": f"{yyyymmdd}160000"},
                     headers=H_NAVER, timeout=12)
    r.raise_for_status()
    out = []
    for x in r.json() or []:
        t = str(x.get("localDateTime") or "")
        if len(t) >= 12 and t[:8] == yyyymmdd:
            p = _num(x.get("currentPrice"))
            if p is not None:
                out.append([f"{t[8:10]}:{t[10:12]}", round(p, 2)])
    out.sort(key=lambda a: a[0])
    return out


def _naver_paged(url: str, params: dict, max_pages: int = 4) -> list:
    """네이버 시세 API 페이지 순회 (pageSize 최대 200) → content 누적."""
    rows = []
    for pg in range(max_pages):
        p = dict(params, startIdx=pg * 200, pageSize=200)
        r = requests.get(url, params=p, headers=H_NAVER, timeout=12)
        r.raise_for_status()
        j = r.json() or {}
        c = j.get("content") or []
        rows += c
        try:
            if pg + 1 >= int(j.get("totalPages") or 1) or not c:
                break
        except Exception:  # noqa: BLE001
            break
    return rows


def _naver_investor_time(market: str, bizdate: str) -> list:
    """네이버 장중 시간대별 투자자 순매수 누적(원→억) → [[HH:MM, {foreign, inst, pension, personal}], ...]."""
    url = f"{S}/api/domestic/market/trend/time"
    dedup = {}
    for x in _naver_paged(url, {"tradeType": "KRX", "marketType": market, "bizdate": bizdate}):
        t = str(x.get("time") or "")
        if len(t) < 4:
            continue
        amt = {a.get("investorGubun"): _num(a.get("diffValue"), 0) for a in (x.get("netAmounts") or [])}
        dedup[f"{t[:2]}:{t[2:4]}"] = {
            "foreign": round((amt.get("9000", 0) + amt.get("9001", 0)) / 1e8, 1),
            "inst": round(sum(amt.get(c, 0) for c in ("1000", "2000", "3000", "3100", "4000", "5000", "6000")) / 1e8, 1),
            "pension": round(amt.get("6000", 0) / 1e8, 1),
            "personal": round(amt.get("8000", 0) / 1e8, 1),
        }
    return [[k, v] for k, v in sorted(dedup.items())]


def _naver_program_time(market: str, bizdate: str) -> list:
    """네이버 장중 시간대별 프로그램 순매수 누적(전체, 억) → [[HH:MM, 억], ...]."""
    url = f"{S}/api/domestic/market/trendProgram"
    dedup = {}
    for x in _naver_paged(url, {"tradeType": "KRX", "krxMarketType": market, "bizdate": bizdate,
                               "periodType": "TIME"}):
        t = str(x.get("time") or "")
        if len(t) < 4:
            continue
        dedup[f"{t[:2]}:{t[2:4]}"] = round(_num(x.get("totalDiffPureBuyAmt"), 0) / 1e8, 1)
    return [[k, v] for k, v in sorted(dedup.items())]


def fetch_kr_intraday(bizdate: str) -> dict:
    """국내 장중 시계열: 코스피·코스닥·코스피200·선물 분봉 + 시간대별 수급(외인·기관·연기금·개인) + 프로그램."""
    out = {"date": bizdate, "fetched_at": now_kst().isoformat(timespec="seconds"), "errors": []}
    if not bizdate:
        out["errors"].append("bizdate 없음")
        return out
    tasks = {
        "kospi": (_naver_index_minute, ("KOSPI", bizdate)),
        "kosdaq": (_naver_index_minute, ("KOSDAQ", bizdate)),
        "kpi200": (_naver_index_minute, ("KPI200", bizdate)),
        "fut": (_naver_index_minute, ("FUT", bizdate)),
        "flow_kospi": (_naver_investor_time, ("KOSPI", bizdate)),
        "flow_kosdaq": (_naver_investor_time, ("KOSDAQ", bizdate)),
        "prog_kospi": (_naver_program_time, ("KOSPI", bizdate)),
        "prog_kosdaq": (_naver_program_time, ("KOSDAQ", bizdate)),
    }
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {k: ex.submit(fn, *args) for k, (fn, args) in tasks.items()}
        for k, f in futs.items():
            try:
                out[k] = f.result(timeout=30)
            except Exception as e:  # noqa: BLE001
                out[k] = []
                out["errors"].append(f"{k}: {type(e).__name__}: {str(e)[:80]}")
    return out


def fetch_us_intraday() -> dict:
    """미국 장중 분봉(5분) — 최근 세션(또는 진행 중 세션)의 S&P500·나스닥·SOX + 세션 장전 ES/NQ 선물 + 원/달러 장중."""
    out = {"fetched_at": now_kst().isoformat(timespec="seconds"), "errors": []}
    try:
        import yfinance as yf
    except Exception as e:  # noqa: BLE001
        out["errors"].append(f"yfinance: {e}")
        return out

    def _clean(df, tk):
        if hasattr(df.columns, "levels"):
            if tk in df.columns.get_level_values(0):
                sub = df[tk]
            elif tk in df.columns.get_level_values(1):
                sub = df.xs(tk, axis=1, level=1)
            else:
                sub = df
        else:
            sub = df
        sub = sub.dropna(subset=["Close"])
        if getattr(sub.index, "tz", None) is not None:
            sub = sub.tz_convert("America/New_York")
        return sub

    try:
        d = yf.download(["^GSPC", "^IXIC", "^SOX", "^VIX", "ES=F"], period="5d", interval="5m", progress=False,
                        auto_adjust=False, group_by="ticker", threads=True)
        # 세션 날짜는 반드시 ^GSPC(현물 지수)의 마지막 봉 날짜로 고정 — ES=F 선물이 자정 넘어 다음 날짜 봉을 가져도 섞이지 않게
        sdate = None
        try:
            base = _clean(d, "^GSPC")
            if len(base):
                sdate = base.index[-1].date()
                out["date"] = sdate.isoformat()
        except Exception as e:  # noqa: BLE001
            out["errors"].append(f"date: {type(e).__name__}: {str(e)[:60]}")
        for tk, key in (("^GSPC", "spx"), ("^IXIC", "ixic"), ("^SOX", "sox"), ("^VIX", "vix"), ("ES=F", "esf")):
            try:
                sub = _clean(d, tk)
                if len(sub) == 0 or sdate is None:
                    continue
                day = sub[sub.index.date == sdate]
                out[key] = [[t.strftime("%H:%M"), round(float(c), 2)]
                            for t, c in zip(day.index, day["Close"]) if not math.isnan(float(c))]
            except Exception as e:  # noqa: BLE001
                out["errors"].append(f"{key}: {type(e).__name__}: {str(e)[:60]}")
    except Exception as e:  # noqa: BLE001
        out["errors"].append(f"us_intraday: {type(e).__name__}: {str(e)[:80]}")

    # 세션 장전 기준선: 세션일 08:30 ET ES/NQ 선물 (15분봉 5일)
    try:
        f = yf.download(["ES=F", "NQ=F"], period="5d", interval="15m", progress=False,
                        auto_adjust=False, group_by="ticker", threads=True)
        sdate = out.get("date")
        pre_date = sdate
        # 세션 롤오버 — 미국 거래일 08:30 ET(>= 22:30 KST) 이후 장전 실행이면 오늘(ET) 세션의 8:30 ET 봉이 기준선이다.
        # (직전 세션의 8:30 봉을 오늘 기준선으로 쓰지 않도록 pre_date를 오늘 ET로 올린다)
        try:
            from zoneinfo import ZoneInfo
            et_now = dt.datetime.now(ZoneInfo("America/New_York"))
            etd = et_now.date()
            if (sdate and etd.isoformat() > sdate and etd.weekday() < 5
                    and etd.isoformat() not in US_MARKET_HOLIDAYS
                    and et_now.hour * 60 + et_now.minute >= 8 * 60 + 30):
                pre_date = etd.isoformat()
        except Exception:  # noqa: BLE001
            pass
        pre = {"date": pre_date, "time": "08:30 ET"}
        for tk, key in (("ES=F", "es"), ("NQ=F", "nq")):
            try:
                sub = _clean(f, tk)
                if not pre_date or len(sub) == 0:
                    continue
                sd = dt.date.fromisoformat(pre_date)
                cur = sub[sub.index.date == sd]
                # 08:30 ET 장전 기준선 (08:30 봉까지). 없으면 09:30 개장 전 마지막 봉으로 대체.
                cur = cur[(cur.index.hour * 60 + cur.index.minute) <= 8 * 60 + 30]
                if len(cur) == 0:
                    cur = sub[sub.index.date == sd]
                    cur = cur[(cur.index.hour * 60 + cur.index.minute) < 9 * 60 + 30]
                if len(cur) == 0:
                    continue
                v = float(cur["Close"].iloc[-1])
                prior = sorted({x for x in sub.index.date if x < sd})
                pct = None
                if prior:
                    pday = sub[sub.index.date == prior[-1]]
                    pday = pday[(pday.index.hour * 60 + pday.index.minute) <= 16 * 60]
                    if len(pday):
                        pb = float(pday["Close"].iloc[-1])
                        if pb:
                            pct = round((v / pb - 1) * 100, 2)
                pre[key] = {"value": round(v, 2), "chg_pct": pct}
            except Exception as e:  # noqa: BLE001
                out["errors"].append(f"pre_{key}: {type(e).__name__}")
        out["pre"] = pre
    except Exception as e:  # noqa: BLE001
        out["errors"].append(f"us_pre_futures: {type(e).__name__}: {str(e)[:60]}")

    # 원/달러 장중(5분) — 오늘 KST 흐름. 참고용 지표(지수·수급 해석 보조)
    try:
        fx = yf.download(["KRW=X"], period="1d", interval="5m", progress=False, auto_adjust=False, threads=True)
        sub = _clean(fx, "KRW=X")
        if len(sub):
            sub.index = sub.index.tz_convert("Asia/Seoul")
            out["fx"] = [[t.strftime("%H:%M"), round(float(c), 2)]
                         for t, c in zip(sub.index, sub["Close"]) if not math.isnan(float(c))]
            out["fx_date"] = sub.index[-1].date().isoformat()
    except Exception as e:  # noqa: BLE001
        out["errors"].append(f"fx: {type(e).__name__}: {str(e)[:60]}")
    return out


# (key, 표시 라벨, KRX 투자자 코드[]) — 기관 = 금융투자(1000)+투신(3000)+사모(3100) 합산
KR_LEADER_CLASSES = [
    ("foreign", "외국인", ["9000"]),
    ("inst", "기관", ["1000", "3000", "3100"]),
    ("pension", "연기금", ["6000"]),
]


def _krx_rank_days(anchor: str, max_back: int = 12, want: int = 5) -> list:
    """anchor(포함) 이전 KRX 일별 투자자 통계가 있는 최근 거래일 want개 (최신순).
    KRX 차단(HTML 에러페이지)을 피하기 위해 순차적으로 조회하고 want개를 채우면 멈춘다."""
    d0 = dt.datetime.strptime(anchor, "%Y%m%d").date()
    days = []
    for i in range(0, max_back):
        d = d0 - dt.timedelta(days=i)
        if d.weekday() >= 5:
            continue
        if i > 0:
            time.sleep(0.12)
        dd = d.strftime("%Y%m%d")
        try:
            rows = _krx_sess().investor_rank("6000", dd)
        except Exception:  # noqa: BLE001
            rows = []
        if rows:
            days.append(dd)
            if len(days) >= want:
                break
    return days


def _krx_leader_cands(anchor: str):
    """KRX MDCSTAT02401(투자자별 순매수 상위종목) 최근 5거래일 → (cands, days)."""
    days = _krx_rank_days(anchor)
    if not days:
        return [], []
    jobs = [(cls, code, dd) for cls, _, codes in KR_LEADER_CLASSES for code in codes for dd in days]

    def work(job):
        cls, code, dd = job
        try:
            time.sleep(0.12)
            return job, _krx_sess().investor_rank(code, dd)
        except Exception:  # noqa: BLE001
            return job, []

    by, names = {}, {}
    with ThreadPoolExecutor(max_workers=2) as ex:
        for (cls, code, dd), rows in ex.map(work, jobs):
            d = by.setdefault(cls, {}).setdefault(dd, {})
            for row in rows:
                c = row["code"]
                if not c or _is_etf(row["name"] or ""):
                    continue
                d[c] = d.get(c, 0.0) + (row["net"] or 0.0)
                if c not in names:
                    names[c] = (row["name"] or c).strip()

    kr_dir = os.path.join(ROOT, "site", "kr")
    cands = []
    for cls, label, _ in KR_LEADER_CLASSES:
        per = by.get(cls, {})
        codes_all = set()
        for dd in days:
            codes_all.update(per.get(dd, {}).keys())
        for code in codes_all:
            if not os.path.isdir(os.path.join(kr_dir, code)):
                continue
            nets = [per.get(dd, {}).get(code, 0.0) for dd in days]
            streak = 0
            for v in nets:
                if v > 0:
                    streak += 1
                else:
                    break
            if streak < 2:
                continue
            cands.append({"code": code, "name": names.get(code, code), "cls": cls, "label": label,
                          "streak": streak, "net_last_yuk": round(nets[0] / 1e8, 1),
                          "net_cum_yuk": round(sum(nets[:streak]) / 1e8, 1),
                          "daily_yuk": [round(v / 1e8, 1) for v in nets[:streak]]})
    return cands, days


def _naver_stock_trend(code: str) -> list:
    """네이버 개별종목 투자자별 매매동향(최근 10거래일 · 순매수 수량) → [{date, foreign, organ, close}] 오름차순."""
    r = requests.get(f"{M}/api/stock/{code}/trend", headers=H_NAVER, timeout=8)
    r.raise_for_status()
    out = []
    for x in (r.json() or []):
        def q(k):
            v = str(x.get(k) or "0").replace(",", "").replace("+", "")
            return _num(v, 0.0) or 0.0
        out.append({"date": str(x.get("bizdate") or ""), "foreign": q("foreignerPureBuyQuant"),
                    "organ": q("organPureBuyQuant"), "close": _num(x.get("closePrice"), 0.0) or 0.0})
    out.sort(key=lambda a: a["date"])
    return out


def _naver_leader_cands():
    """네이버 투자자별 매매동향(개별종목 · 최근 10거래일) 기반 외국인·기관 연속 순매수 후보.
    KRX 차단/실패 시 대체 경로. 금액 = 순매수 수량 × 종가 근사(억원). 연기금은 KRX 스캔 시드(pension_seed.json)."""
    kr_dir = os.path.join(ROOT, "site", "kr")
    if not os.path.isdir(kr_dir):
        return [], []
    codes = sorted(d for d in os.listdir(kr_dir) if os.path.isdir(os.path.join(kr_dir, d)))
    names = {}
    gl = _load_json(os.path.join(ROOT, "site", "data", "global_latest.json"), {}) or {}
    for s in ((gl.get("markets") or {}).get("KR") or {}).get("stocks") or []:
        names[str(s.get("ticker"))] = s.get("name_ko") or s.get("name") or str(s.get("ticker"))

    def work(code):
        try:
            return code, _naver_stock_trend(code)
        except Exception:  # noqa: BLE001
            return code, []

    with ThreadPoolExecutor(max_workers=6) as ex:
        per = dict(ex.map(work, codes))
    dates = [rows[-1]["date"] for rows in per.values() if rows]
    if not dates:
        return [], []
    asof = max(dates)
    cands = []
    for code, rows in per.items():
        rows = [r for r in rows if r and r["date"] and r["date"] <= asof]
        if not rows or rows[-1]["date"] != asof:
            continue
        for cls, key in (("foreign", "foreign"), ("inst", "organ")):
            q = [r.get(key) or 0.0 for r in rows]
            streak = 0
            for v in reversed(q):
                if v > 0:
                    streak += 1
                else:
                    break
            if streak < 2:
                continue
            seg = list(zip(q[-streak:], [r.get("close") or 0.0 for r in rows[-streak:]]))
            daily = [round(qv * px / 1e8, 1) for qv, px in seg]
            if sum(daily) <= 0:
                continue
            cands.append({"code": code, "name": names.get(code, code), "cls": cls,
                          "label": "외국인" if cls == "foreign" else "기관",
                          "streak": streak, "net_last_yuk": daily[-1], "net_cum_yuk": round(sum(daily), 1),
                          "daily_yuk": list(reversed(daily))})
    seed = _load_json(os.path.join(PULSE_DIR, "pension_seed.json"), {}) or {}
    if seed.get("asof") == asof:
        for code, it in (seed.get("items") or {}).items():
            if not os.path.isdir(os.path.join(kr_dir, code)):
                continue
            cands.append({"code": code, "name": names.get(code, it.get("name") or code), "cls": "pension",
                          "label": "연기금", "streak": it.get("streak") or 0,
                          "net_last_yuk": it.get("latest_yuk") or 0.0, "net_cum_yuk": it.get("sum_yuk") or 0.0,
                          "daily_yuk": it.get("days_yuk") or []})
    return cands, [asof]


def fetch_kr_leaders(anchor_yyyymmdd: str | None = None) -> dict:
    """외국인·기관·연기금 '연속 순매수' 종목 — KRX MDCSTAT02401(우선) → 실패 시 네이버 투자자별 매매동향 대체."""
    res = {"ok": False, "error": None, "items": [], "dates": [], "asof": None, "source": None}
    anchor = anchor_yyyymmdd or now_kst().strftime("%Y%m%d")
    cands, days, src, err = [], [], None, None
    try:
        cands, days = _krx_leader_cands(anchor)
        src = "KRX"
    except Exception as e:  # noqa: BLE001
        err = f"{type(e).__name__}: {str(e)[:80]}"
    if not cands:
        try:
            cands, days = _naver_leader_cands()
            src = "NAVER"
        except Exception as e:  # noqa: BLE001
            err = (err or "") + f" / naver: {type(e).__name__}: {str(e)[:80]}"
    if not cands:
        res["error"] = err or "연속 순매수 후보 없음"
        return res
    res["dates"] = days
    if src == "NAVER":
        # 10거래일 스트릭은 최대 10일 — KRX 5거래일 제한과 달리 길게 잡힌다
        pass

    merged = {}
    for cls, label, _ in KR_LEADER_CLASSES:
        lst = [c for c in cands if c["cls"] == cls]
        lst.sort(key=lambda x: (-x["streak"], -x["net_cum_yuk"]))
        for c in lst[:6]:
            m = merged.setdefault(c["code"], {"code": c["code"], "name": c["name"], "classes": {},
                                               "streak_max": 0, "net_cum_yuk": 0.0, "net_last_yuk": 0.0})
            m["classes"][cls] = {"streak": c["streak"], "net_cum_yuk": c["net_cum_yuk"],
                                 "net_last_yuk": c["net_last_yuk"], "daily_yuk": c["daily_yuk"]}
            m["streak_max"] = max(m["streak_max"], c["streak"])
            m["net_cum_yuk"] = round(m["net_cum_yuk"] + c["net_cum_yuk"], 1)
            m["net_last_yuk"] = round(m["net_last_yuk"] + c["net_last_yuk"], 1)

    items = list(merged.values())

    def ret_of(it):
        h = _fchart(it["code"], 32)
        k = it["streak_max"]
        if len(h) < k + 1:
            return None
        cur, base = h[-1]["c"], h[-(k + 1)]["c"]
        prev = h[-2]["c"] if len(h) >= 2 else None
        return {"price": round(cur, 0), "ret_period": round((cur / base - 1) * 100, 2) if base else None,
                "chg_pct": round((cur / prev - 1) * 100, 2) if prev else None, "bar_date": h[-1]["d"]}

    with ThreadPoolExecutor(max_workers=8) as ex:
        stats = list(ex.map(ret_of, items))
    out_items = []
    for it, st in zip(items, stats):
        if st:
            it.update(st)
        it["link"] = f"/kr/{it['code']}/"
        out_items.append(it)
    out_items.sort(key=lambda x: (-x["streak_max"], -x["net_cum_yuk"]))
    # 시가총액 5,000억 원 미만 종목 제외 (질문 9: 대놓고 종목이 나오므로 시총 하한)
    caps = _kr_mcap_map([it["code"] for it in out_items])
    kept = []
    for it in out_items:
        mc = caps.get(it["code"])
        it["mcap_eok"] = mc
        if mc is not None and mc < MIN_LEADER_MCAP:
            continue
        kept.append(it)
    out_items = kept
    note = ("KRX 투자자별 순매매(순매수 상위종목 MDCSTAT02401) 최근 5거래일 · 기간 수익률 = 연속 순매수 시작 전일 종가 → 현재가"
            if src == "KRX" else
            "네이버 증권 투자자별 매매동향(개별종목 · 최근 10거래일 순매수 수량 × 종가 근사) · 연기금은 KRX 연기금 스캔 시드 · 기간 수익률 = 연속 순매수 시작 전일 종가 → 현재가")
    res.update({"ok": True, "items": out_items[:12], "scanned": len(cands), "asof": days[0],
                "note": note, "source": src})
    return res


# ----------------------------------------------------------------------------
# 상태 저장 (data/pulse/) — 워크플로가 커밋하는 수집 원장
# ----------------------------------------------------------------------------

def _load_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:  # noqa: BLE001
        return default


def _write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, path)


def _slim_snapshot(snap: dict) -> dict:
    """저장용 스냅샷 다이어트 — 보드 렌더에 쓰지 않는 대용량 필드 제거."""
    s = json.loads(json.dumps(snap, ensure_ascii=False))
    k = s.get("korea") or {}
    k.pop("industries_all", None)
    s.pop("strength", None)
    s.pop("pension", None)
    w = s.get("us_watch") or {}
    w.pop("edge_pairs", None)
    w.pop("kr_linked", None)
    return s


def _kst_date(iso: str) -> str:
    try:
        t = dt.datetime.fromisoformat(str(iso).replace("Z", "+00:00"))
        if t.tzinfo is None:
            t = t.replace(tzinfo=KST)
        return t.astimezone(KST).date().isoformat()
    except Exception:  # noqa: BLE001
        return ""


def save_snapshot(snap: dict, max_days: int = 2, max_n: int = 24) -> dict:
    path = os.path.join(PULSE_DIR, "snapshots.json")
    hist = _load_json(path, {"snapshots": []}) or {"snapshots": []}
    snaps = hist.get("snapshots") or []
    slim = _slim_snapshot(snap)
    snaps = [x for x in snaps if x.get("fetched_at") != slim.get("fetched_at")]
    snaps.append(slim)
    snaps.sort(key=lambda x: x.get("fetched_at") or "")
    dates = sorted({_kst_date(x.get("fetched_at", "")) for x in snaps})[-max_days:]
    snaps = [x for x in snaps if _kst_date(x.get("fetched_at", "")) in dates][-max_n:]
    _write_json(path, {"updated_at": now_kst().isoformat(timespec="seconds"), "snapshots": snaps})
    return {"count": len(snaps), "dates": dates}


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description="StockTier Market Pulse 데이터 수집")
    ap.add_argument("--no-intraday", action="store_true", help="장중 시계열·주도주 수집 생략")
    ap.add_argument("--skip-leaders", action="store_true", help="KRX 주도주 연속 순매수 수집 생략")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    snap = build_snapshot()
    res = save_snapshot(snap)
    out = {"snapshots": res["count"], "dates": res["dates"]}
    if not a.no_intraday:
        biz = now_kst().strftime("%Y%m%d")
        kr = fetch_kr_intraday(biz)
        _write_json(os.path.join(PULSE_DIR, "intraday_kr.json"), kr)
        us = fetch_us_intraday()
        _write_json(os.path.join(PULSE_DIR, "intraday_us.json"), us)
        out["kr_intraday"] = {k: len(v) for k, v in kr.items() if isinstance(v, list)}
        out["us_intraday"] = {k: (len(v) if isinstance(v, list) else v) for k, v in us.items()
                              if k not in ("errors", "fetched_at")}
        out["us_intraday_errors"] = us.get("errors")
        if not a.skip_leaders:
            lead = fetch_kr_leaders()
            lead_path = os.path.join(PULSE_DIR, "leaders_kr.json")
            if lead.get("ok") and lead.get("items"):
                _write_json(lead_path, lead)
                out["leaders_kr"] = {"ok": True, "n": len(lead.get("items") or []), "dates": lead.get("dates")}
            else:
                prev = _load_json(lead_path, {}) or {}
                out["leaders_kr"] = {"ok": False, "n": len(prev.get("items") or []), "error": lead.get("error"),
                                     "kept_previous": bool(prev.get("items"))}
            burst = fetch_kr_burst()
            burst_path = os.path.join(PULSE_DIR, "burst_kr.json")
            if burst.get("ok") and burst.get("items"):
                _write_json(burst_path, burst)
                out["burst_kr"] = {"ok": True, "n": len(burst.get("items") or []), "n_hit": burst.get("n_hit")}
            else:
                prevb = _load_json(burst_path, {}) or {}
                out["burst_kr"] = {"ok": False, "n": len(prevb.get("items") or []), "errors": burst.get("errors")}
    out["errors"] = snap.get("errors")
    out["took_s"] = round(time.time() - t0, 1)
    if not a.quiet:
        k = snap.get("korea") or {}
        ki = (k.get("indices") or {}).get("KOSPI") or {}
        sc = (snap.get("scenario") or {}).get("kr") or {}
        print(f"[pulse_fetch] {snap.get('fetched_at')} KOSPI {ki.get('close')} ({ki.get('chg_pct')}%) · "
              f"시나리오 {sc.get('label')} · {json.dumps(out, ensure_ascii=False)[:800]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
