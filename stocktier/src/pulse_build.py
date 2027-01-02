#!/usr/bin/env python3
"""
StockTier Market Pulse — 보드 빌더 (pulse_build.py)

  python3 src/pulse_build.py

입력: data/pulse/snapshots.json · intraday_kr.json · intraday_us.json · leaders_kr.json
출력: site/data/pulse_latest.json  (보드 데이터 · 모든 문구 {en, ko})
      site/pulse/index.html        (영어 정적 프리렌더 — Googlebot/AdSense 심사용 SEO)

- 시나리오 상태는 3단계: 상방 우위(up) / 중립·혼조(flat) / 하방 경계(down)
- 시간대별 결론표(트래킹 표): 시각·상태 | 코스피·코스닥·선물 (한국) · S&P 500·나스닥·선물/VIX (미국) | 비고/결과
- 모든 결과는 과거 통계 기반 참고 시나리오이며 투자 권유가 아니다.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
PULSE_DIR = os.path.join(ROOT, "data", "pulse")
OUT_JSON = os.path.join(SITE, "data", "pulse_latest.json")
OUT_HTML = os.path.join(SITE, "pulse", "index.html")
STATE_KR_PATH = os.path.join(SITE, "data", "global_latest.json")

DOMAIN = "https://stocktierglobal.com"
PULSE_URL = DOMAIN + "/pulse/"
KST = dt.timezone(dt.timedelta(hours=9))
ADSENSE_CLIENT = "ca-pub-5013525445530690"
GA4_ID = "G-6FMZCMGSNY"

# 시간 슬롯 — 한국: 06:30 장전 기준선(KRX 야간선물 마감 직후) → 매시 정각 → 15:30 마감 확정
KR_SLOTS = [("06:30", "pre"), ("09:00", "intra"), ("10:00", "intra"), ("11:00", "intra"), ("12:00", "intra"),
            ("13:00", "intra"), ("14:00", "intra"), ("15:00", "intra"), ("15:30", "close")]
# 미국: 08:30 ET 장전 기준선(선물) → 09:30 개장 → 매시(10:30~15:30) → 16:00 마감 = 9행
US_SLOTS = [("08:30", "pre"), ("09:30", "open"), ("10:30", "intra"), ("11:30", "intra"), ("12:30", "intra"),
            ("13:30", "intra"), ("14:30", "intra"), ("15:30", "intra"), ("16:00", "close")]

STATE_LABEL = {
    "up": {"en": "Upside tilt", "ko": "상방 우위"},
    "flat": {"en": "Neutral · mixed", "ko": "중립·혼조"},
    "down": {"en": "Downside caution", "ko": "하방 경계"},
}
STATUS_LABEL = {
    "base": {"en": "Base", "ko": "기준"},
    "confirmed": {"en": "Confirmed", "ko": "확정"},
    "forecast": {"en": "Scheduled", "ko": "예정"},
}

SECTOR_EN = {
    "XLK": "Technology", "XLF": "Financials", "XLE": "Energy", "XLV": "Health Care", "XLI": "Industrials",
    "XLY": "Consumer Discretionary", "XLP": "Consumer Staples", "XLU": "Utilities", "XLB": "Materials",
    "XLRE": "Real Estate", "XLC": "Communication Services", "SOXX": "Semiconductors",
}
SECTOR_KO = {
    "XLK": "기술", "XLF": "금융", "XLE": "에너지", "XLV": "헬스케어", "XLI": "산업재", "XLY": "경기소비재",
    "XLP": "필수소비재", "XLU": "유틸리티", "XLB": "소재", "XLRE": "부동산", "XLC": "커뮤니케이션", "SOXX": "반도체",
}
LEADER_EN = {
    "AAPL": "Apple", "MSFT": "Microsoft", "JPM": "JPMorgan", "GS": "Goldman Sachs", "XOM": "Exxon Mobil",
    "CVX": "Chevron", "LLY": "Eli Lilly", "UNH": "UnitedHealth", "GE": "GE Aerospace", "BA": "Boeing",
    "AMZN": "Amazon", "TSLA": "Tesla", "WMT": "Walmart", "COST": "Costco", "CEG": "Constellation Energy",
    "VST": "Vistra", "LIN": "Linde", "GOOGL": "Alphabet", "META": "Meta Platforms", "NVDA": "NVIDIA",
    "MU": "Micron", "AVGO": "Broadcom", "AMD": "AMD",
}

# ---------------------------------------------------------------------------
# 유틸
# ---------------------------------------------------------------------------

def L(en: str, ko: str) -> dict:
    return {"en": en, "ko": ko}


def load_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:  # noqa: BLE001
        return default


def num(v, default=None):
    if v is None:
        return default
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v).replace(",", "").replace("%", "").strip())
    except Exception:  # noqa: BLE001
        return default


def clip(x, lo=-2.0, hi=2.0):
    return max(lo, min(hi, x))


def wavg(pairs):
    num_, den = 0.0, 0.0
    for s, w in pairs:
        if s is None:
            continue
        num_ += s * w
        den += w
    return max(-2.0, min(2.0, num_ / den)) if den else 0.0


def tone_from_score(s: float) -> str:
    if s >= 0.45:
        return "up"
    if s <= -0.45:
        return "down"
    return "flat"


def pct_txt(v, d=2):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "—"
    return f"{v:+.{d}f}%"


def px_txt(v, d=2):
    if v is None:
        return "—"
    return f"{v:,.{d}f}"


def eok_txt(v, plus=True):
    if v is None:
        return "—"
    return (f"{v:+,.0f}억" if plus else f"{v:,.0f}억")


def eok_en(v):
    """억원 → 영문 표기 (1억원 = 0.1bn KRW)."""
    if v is None:
        return "—"
    sgn = "+" if v > 0 else ("-" if v < 0 else "")
    return f"{sgn}KRW {abs(v) / 10:,.1f}bn"


def kst_dt(iso):
    try:
        t = dt.datetime.fromisoformat(str(iso).replace("Z", "+00:00"))
        if t.tzinfo is None:
            t = t.replace(tzinfo=KST)
        return t.astimezone(KST)
    except Exception:  # noqa: BLE001
        return None


def kdate(iso):
    t = kst_dt(iso)
    return t.date().isoformat() if t else ""


def hhmm(iso):
    t = kst_dt(iso)
    return t.strftime("%H:%M") if t else ""


def ymd_short(iso_date: str) -> str:
    """'2026-12-30' → '12/30'"""
    try:
        return f"{int(iso_date[5:7])}/{int(iso_date[8:10])}"
    except Exception:  # noqa: BLE001
        return iso_date or ""


def date_label_kr(iso_date: str, weekday: bool = True) -> str:
    t = dt.date.fromisoformat(iso_date)
    wd = "월화수목금토일"[t.weekday()]
    return f"{t.year}년 {t.month}월 {t.day}일({wd})"


def date_label_en(iso_date: str) -> str:
    t = dt.date.fromisoformat(iso_date)
    return t.strftime("%a, %b ") + str(t.day) + t.strftime(", %Y")


def date_short_en(iso_date: str) -> str:
    """'2026-12-29' → 'Tue, Dec 29'."""
    try:
        t = dt.date.fromisoformat(iso_date)
        return f"{t.strftime('%a')}, {t.strftime('%b')} {t.day}"
    except Exception:  # noqa: BLE001
        return iso_date or ""


def en_time12(hhmm_: str) -> str:
    """24h 'HH:MM' → US 12h '8:30 AM' / '4:00 PM' (non-time strings unchanged)."""
    m = re.match(r"^(\d{1,2}):(\d{2})$", str(hhmm_ or "").strip())
    if not m:
        return hhmm_
    h, mi = int(m.group(1)), int(m.group(2))
    if h > 23 or mi > 59:
        return hhmm_
    return f"{h % 12 or 12}:{mi:02d} {'AM' if h < 12 else 'PM'}"


def en_range(s) -> str:
    """EN 범위 표기 — '-0.4%~+0.8%' → '-0.4% / +0.8%' · '7,364~7,453' → '7,364–7,453'."""
    s = str(s if s is not None else "—")
    if "~" not in s:
        return s
    a, b = s.split("~", 1)
    return f"{a.strip()} / {b.strip()}" if "%" in s else f"{a.strip()}–{b.strip()}"


def en_localize(s: str) -> str:
    """US English tone for board text — %p→pp · 24h HH:MM→12h AM/PM · A~B→A to B."""
    if not isinstance(s, str) or not s:
        return s
    x = s.replace("%p", "pp")
    x = re.sub(r"(?<![\d:])(\d{2}):(\d{2})(?![\d:])", lambda m: en_time12(m.group(0)), x)

    def _rng(m):
        a, b = m.group(1), m.group(3)
        return f"{a}% to {b}%" if (m.group(2) or m.group(4)) else f"{a} to {b}"

    x = re.sub(r"([+\-−]?[\d.,]+)\s*(%?)\s*~\s*([+\-−]?[\d.,]+)\s*(%?)", _rng, x)
    return x


def localize_board_en(obj):
    """보드 데이터의 모든 {'en': ...} 문자열에 en_localize 적용 (KO·숫자 필드는 그대로)."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "en" and isinstance(v, str):
                obj[k] = en_localize(v)
            else:
                localize_board_en(v)
    elif isinstance(obj, list):
        for v in obj:
            localize_board_en(v)
    return obj


def hhmm_et(iso):
    """ISO 시각 → 미국 동부시각 HH:MM."""
    t = kst_dt(iso)
    if not t:
        return ""
    try:
        from zoneinfo import ZoneInfo
        return t.astimezone(ZoneInfo("America/New_York")).strftime("%H:%M")
    except Exception:  # noqa: BLE001
        return (t - dt.timedelta(hours=14)).strftime("%H:%M")


def series_at(series, hhmm_):
    """[[HH:MM, value], ...] 오름차순에서 hhmm_ 이하 마지막 값."""
    out = None
    for p in series or []:
        if not p or len(p) < 2:
            continue
        if p[0] <= hhmm_:
            out = p[1]
        else:
            break
    return out


def series_prev(series, hhmm_):
    """hhmm_ 직전(미만) 마지막 값."""
    out = None
    for p in series or []:
        if not p or len(p) < 2:
            continue
        if p[0] < hhmm_:
            out = p[1]
        else:
            break
    return out


# ---------------------------------------------------------------------------
# 한→영 번역 보조 (팩터 이름·값·메모·기준선 텍스트 — 데이터 문장을 결정적으로 변환)
# ---------------------------------------------------------------------------

FACTOR_NAME_EN = {
    "코스피200 야간선물(전일 주간종가 대비)": "KOSPI 200 night futures (vs prior day close)",
    "미국 야간 마감(밤사이 미국장)": "US overnight close (Wall Street session)",
    "미국 선물(ES/NQ)": "US index futures (ES/NQ)",
    "미국 반도체 시간외(NVDA·MU·AVGO·SOXX)": "US semis after-hours (NVDA·MU·AVGO·SOXX)",
    "코스피200 선물 베이시스·ΔOI": "KOSPI 200 futures basis · ΔOI",
    "전일 외국인·기관 순매수": "Prior-day foreign · institutional net flow",
    "전일 프로그램 매매": "Prior-day program trading",
    "원/달러 환율": "USD/KRW",
    "갭 예상(밤사이 미국 → 코스피 시가)": "Estimated gap (US overnight → KOSPI open)",
    "방어주 상대강도(XLP−SPY, 역방향)": "Defensive rotation (XLP−SPY, inverse)",
    "VIX(미국 공포지수)": "VIX",
    "미 국채 10년물": "US 10Y Treasury yield",
    "미국 지수 선물(장전)": "US index futures (pre-open)",
    "전일 미국장 마감": "Prior US session close",
    "한국장 당일 마감": "Korea session close",
    "한국 외국인 수급": "Korea foreign net flow",
    "미국 섹터 확산도": "US sector breadth",
    "VIX": "VIX",
}

FACTOR_NOTE_EN = {
    "밤사이 미국장·환율을 반영한 장전 최우선 신호 — 갭·방향에 1순위 반영":
        "Primary pre-open signal reflecting the overnight US session and FX — first priority for the gap and direction",
    "야간선물에 이미 반영된 부분이라 가중치 축소": "Already priced into night futures — weight reduced",
    "백테스트: 갭 적중 74% — 시가에 반영됨": "Backtest: gap hit 74% — priced in at the open",
    "한국 야간·장전 시간외 수급 선행 신호": "Leading signal for Korea overnight and pre-open flows",
    "정상 베이시스": "Normal basis",
    "가격↑+미결제↑ = 신규 롱 유입": "Price↑ + open interest↑ = new long inflow",
    "가격↑+미결제↓ = 숏커버링 성격": "Price↑ + open interest↓ = short covering",
    "가격↓+미결제↑ = 신규 숏 유입": "Price↓ + open interest↑ = new short inflow",
    "가격↓+미결제↓ = 롱 청산 성격": "Price↓ + open interest↓ = long liquidation",
    "원화 강세는 외인 우호적": "A stronger KRW is supportive for foreign flows",
    "원화 약세는 외인 수급 부담": "A weaker KRW is a headwind for foreign flows",
    "야간선물 확정치를 1순위로 반영 — 갭은 시가에 선반영": "Night futures are the top-priority input — the gap is priced in at the open",
    "갭은 시가에 선반영 — 장중은 평균회귀 별도 판단": "The gap is priced in at the open — intraday mean reversion is judged separately",
    "필수소비재가 S&P를 이기면 다음날 한국 약세 (r=−0.44)": "When defensives beat the S&P 500, Korea tends to weaken the next day (r=−0.44)",
    "금리 ↓ 우호 · 금리 +3bp↑ 다음날 갭상승일 장중 양봉 42.7%":
        "Lower yields supportive · after 10Y +3bp, gap-up days close green only 42.7% of the time",
    "금리 ↓ 우호 (갭상승일 양봉 51.7% vs 금리↑ 42.7%)": "Lower yields supportive (gap-up green 51.7% vs 42.7% when yields rise)",
    "미장 방향성보다 수출주 심리 참고": "Reference for exporter sentiment rather than US direction",
}

VALUE_TOKENS = [
    ("야간선물", "night futures"), ("전일 주간종가", "prior day close"), ("(야간)", "(night)"),
    ("프리/애프터마켓 실시간", "pre/after-market live"),
    ("코스피", "KOSPI"), ("코스닥", "KOSDAQ"), ("나스닥", "Nasdaq"), ("미국식 갭", "US-model gap"),
    ("외국인합계", "Foreign total"), ("외국인", "Foreign"), ("기관합계", "Institutions total"),
    ("기관", "Institutions"), ("개인", "Retail"), ("연기금", "Pension"),
    ("상승", "advancers"), ("하락", "decliners"), ("평균", "avg"),
    ("베이시스", "basis"), ("미결제", "open interest"), ("계약", "contracts"),
    ("전체", "total"), ("차익", "arb"), ("비차익", "non-arb"), ("우선", "primary"),
    ("상대", "relative"), ("예상", "est."), ("갭", "gap"), ("확정", "final"),
    ("S&P500", "S&P 500"), ("개 ETF", "ETFs"), ("단위", "unit"),
]


def ko2en_value(v: str) -> str:
    s = str(v or "")
    s = s.replace("원/달러 환율", "USD/KRW").replace("원/달러", "USD/KRW")

    def _eok(m):
        val = float(m.group(1).replace(",", ""))
        sgn = "-" if val < 0 else ("+" if val > 0 and m.group(0).startswith("+") else "")
        return f"{sgn}KRW {abs(val) / 10:,.1f}bn"

    s = re.sub(r"([+-]?[\d,]+(?:\.\d+)?)\s*억", _eok, s)
    s = re.sub(r"(\d)\s*원", r"\1", s)
    for a, b in VALUE_TOKENS:
        s = s.replace(a, b)
    s = s.replace("  ", " ").strip()
    return s


CHECK_PATTERNS_EN = [
    (r"^(.+) 종가 (.+) \(([+-][\d.]+)%\) — 주간종가 (.+) 대비 · (.+) 회복 시 반등, 아래 유지 시 약세$",
     r"\1 close \2 (\3%) vs prior day close \4 · reclaim of \5 = rebound; holding below = weak"),
    (r"^(.+) 회복 시 하방 시나리오 무효 · 이탈 시 추가 약세$",
     r"Reclaim of \1 invalidates the downside scenario · a break below extends weakness"),
    (r"^(.+) 회복 유지 시 상방 시나리오 유효 · 이탈 지속 시 무효$",
     r"Holding above \1 keeps the upside scenario valid · losing it invalidates it"),
    (r"^(.+) 상회 시 상방 우위 · 하회 시 하방 경계 전환 기준선$",
     r"Above \1 = upside tilt · below = downside caution pivot"),
    (r"^전일 종가 (.+) — 시초 갭 이후 이 레벨 지지/이탈 확인$",
     r"Prior close \1 — watch whether this level holds after the opening gap"),
    (r"^(.+)원 상회 시 외인 이탈 압력 확대 · (.+)원 하회 시 외인 우호적$",
     r"Above \1 KRW: foreign selling pressure builds · below \2 KRW: supportive for foreign flows"),
    (r"^전일 종가 (.+) 하회 지속 시 반등 제한 · 상회 시 위험선호 회복$",
     r"Below prior close \1: rebounds capped · above it: risk appetite recovers"),
    (r"^전일 종가 (.+) 상회 유지 시 상방 · 하회 시 약세 압력$",
     r"Holding above prior close \1 = upside · below it = downside pressure"),
    (r"^전일 종가 (.+) — 기술주 주도력 확인$", r"Prior close \1 — checks tech leadership"),
    (r"^현재 (.+) — 20 상회 시 위험회피 전환, 15 하회 시 안정$",
     r"Now \1 — above 20 = risk-off switch; below 15 = calm"),
    (r"^현재 (.+) — 20 상회 시 위험회피$", r"Now \1 — above 20 = risk-off"),
    (r"^(.+)% 상회 시 성장주 밸류 부담, (.+)% 하회 시 우호적$",
     r"Above \1%: growth valuation pressure · below \2%: supportive"),
    (r"^0p 하회\(백워데이션\) 시 선물 매도 우위 신호$",
     r"Below 0p (backwardation) signals futures selling pressure"),
]


def check_en(text: str) -> str:
    s = ko2en_value(text)
    for pat, rep in CHECK_PATTERNS_EN:
        if re.search(pat, s):
            return re.sub(pat, rep, s)
    return s


# ---------------------------------------------------------------------------
# 보드 조립 — 시나리오 · 지수 카드 · 시간대 슬롯
# ---------------------------------------------------------------------------

def translate_factors(factors):
    out = []
    for f in factors or []:
        name = f.get("name") or ""
        note = f.get("note") or ""
        val = f.get("value") or ""
        out.append({
            "name": L(FACTOR_NAME_EN.get(name, name), name),
            "value": L(ko2en_value(val), val),
            "note": L(FACTOR_NOTE_EN.get(note, ko2en_value(note)), note),
            "score": num(f.get("score"), 0.0),
            "weight": num(f.get("weight"), 1.0),
            "ws": round((num(f.get("score"), 0.0) or 0.0) * (num(f.get("weight"), 1.0) or 1.0), 2),
        })
    return out


def scenario_summary(factors, tone) -> dict:
    """시나리오 요약 문장 — 가중 기여(score×weight) 상위·하위 팩터로 생성 (한/영)."""
    scored = sorted(factors, key=lambda x: -(x["ws"]))
    pos = [f for f in scored if f["ws"] > 0.15][:2]
    neg = [f for f in sorted(factors, key=lambda x: x["ws"]) if f["ws"] < -0.15][:2]
    pko = ", ".join(x["name"]["ko"] for x in pos)
    nko = ", ".join(x["name"]["ko"] for x in neg)
    pen = ", ".join(x["name"]["en"] for x in pos)
    nen = ", ".join(x["name"]["en"] for x in neg)
    if tone == "up":
        ko = f"상방 근거: {pko}" + (f" / 주의: {nko}" if nko else "")
        en = f"Upside drivers: {pen}" + (f" / Watch: {nen}" if nen else "")
    elif tone == "down":
        ko = f"하방 압력: {nko}" + (f" / 반등 근거: {pko}" if pko else "")
        en = f"Downside pressure: {nen}" + (f" / Rebound case: {pen}" if pen else "")
    else:
        ko = "상방·하방 근거가 엇갈림 — " + (pko or "뚜렷한 주도 근거 없음") + (f" vs {nko}" if nko else "")
        en = "Mixed arguments — " + (pen or "no dominant driver") + (f" vs {nen}" if nen else "")
    return L(en, ko)


def build_scenario_obj(side: str, snap: dict) -> dict:
    sc = ((snap.get("scenario") or {}).get(side) or {})
    tone = sc.get("tone") or "flat"
    if tone not in ("up", "down", "flat"):
        tone = "flat"
    factors = translate_factors(sc.get("factors") or [])
    summary = scenario_summary(factors, tone)
    backtest = sc.get("backtest_note") or ""
    bt_en = {
        "12년 백테스트: 갭 적중 74.5% · 장중 시가 추격 매수 기대값 음(−)":
            "12-year backtest: gap hit 74.5% · chasing the open has a negative intraday expectancy",
        "12년 백테스트: 미국장은 갭 > +0.5%면 장중 이어짐 승률 67.3% (한국과 반대)":
            "12-year backtest: in the US, gaps above +0.5% tend to continue intraday (67.3% win rate — the opposite of Korea)",
    }.get(backtest, ko2en_value(backtest))
    checks = []
    for c in sc.get("checks") or []:
        nm = c.get("name") or ""
        tx = c.get("text") or ""
        checks.append({"name": L(ko2en_value(nm), nm), "level": c.get("level") or "", "text": L(check_en(tx), tx)})
    return {
        "tone": tone,
        "label": STATE_LABEL[tone],
        "score": round(num(sc.get("score"), 0.0) or 0.0, 2),
        "summary": summary,
        "gap_est": sc.get("gap_est"),
        "intra_tag": L(ko2en_value(sc.get("intra_tag") or ""), sc.get("intra_tag") or ""),
        "backtest_note": L(bt_en, backtest),
        "factors": factors,
        "checks": checks,
    }


# ---- 7단계 라벨: 예상 밴드 중심값(=(lo+hi)/2, %)과 1:1 대응 ----
#   |c| ≤ 0.4 → 중립 · ±(0.4~1.0] → 약롱/약숏 · ±(1.0~2.0] → 롱/숏 · ±(2.0 초과) → 강롱/강숏
TIER_KO = {"strong_long": "강롱", "long": "롱", "mild_long": "약롱", "neutral": "중립",
           "mild_short": "약숏", "short": "숏", "strong_short": "강숏"}
TIER_EN = {"strong_long": "Strongly Bullish", "long": "Bullish", "mild_long": "Slightly Bullish", "neutral": "Neutral",
           "mild_short": "Slightly Bearish", "short": "Bearish", "strong_short": "Strongly Bearish"}
TIER_TONE = {"strong_long": "up", "long": "up", "mild_long": "up", "neutral": "flat",
             "mild_short": "down", "short": "down", "strong_short": "down"}
BAND_HALF = 0.5          # (기본) 밴드 반폭 — ATR 비례이면 band_half(atr) 사용
CAP_DEFAULT = 3.5        # 캡 = max(3.5, 1.8 × ATR20%) — 고변동성 장세에선 ±4~5%대 시나리오 허용


def band_half(atr=None) -> float:
    """한 칸 예측 밴드 반폭 — 총 폭 = max(1.2, min(2.4, 0.55 × ATR20%)) → 반폭 = clamp(0.275×ATR, 0.6, 1.2)."""
    a = num(atr, None)
    if a is None or a <= 0:
        return BAND_HALF
    return round(max(0.6, min(1.2, 0.275 * a)), 1)


def band_cap(atr=None) -> float:
    """중심값 동적 상하한: max(3.5, 1.8 × ATR20%)."""
    a = num(atr, None)
    return max(CAP_DEFAULT, 1.8 * a) if a and a > 0 else CAP_DEFAULT


def _fmt_pct(v: float, half: float) -> str:
    dp = 1 if abs(half * 10 - round(half * 10)) < 1e-6 else 2
    return f"{v:+.{dp}f}%"


def tier_of(v: float) -> str:
    a = abs(v or 0.0)
    if a <= 0.4:
        return "neutral"
    if a <= 1.0:
        return "mild_long" if v > 0 else "mild_short"
    if a <= 2.0:
        return "long" if v > 0 else "short"
    return "strong_long" if v > 0 else "strong_short"


def tier_label(tier: str) -> dict:
    return L(TIER_EN.get(tier, "Neutral"), TIER_KO.get(tier, "중립"))


def r1(x: float) -> float:
    """소수 첫째 자리 반올림(0에서 먼 쪽, 대칭)."""
    from decimal import Decimal, ROUND_HALF_UP
    return float(Decimal(str(round(x, 6))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def make_band(center_pct, prev_close=None, atr=None, unlock=False):
    """중심값(%) → 밴드. 캡 = max(3.5, 1.8×ATR20%) (unlock 이면 해제), 반폭 = band_half(atr) (총 폭 0.8~1.5%p).
    표시 lo·hi 는 중심값 표시 반올림값 기준 대칭 → 표시된 중점 = 표시된 중심값 = tier 판정값(1:1)."""
    if center_pct is None:
        return None
    c = float(center_pct)
    cap = band_cap(atr)
    if not unlock:
        c = max(-cap, min(cap, c))
    c1 = r1(c)
    half = band_half(atr)
    lo = round(c1 - half, 2)
    hi = round(c1 + half, 2)
    pts = (prev_close * (1 + lo / 100.0), prev_close * (1 + hi / 100.0)) if prev_close else None
    tier = tier_of(c1)
    return {"lo": lo, "hi": hi, "mid": c1, "half": half, "atr": num(atr, None), "cap": round(cap, 2),
            "tier": tier, "tone": TIER_TONE[tier],
            "state_label": tier_label(tier), "txt": _fmt_pct(lo, half) + "~" + _fmt_pct(hi, half),
            "pt_txt": f"{pts[0]:,.0f}~{pts[1]:,.0f}" if pts else ""}


def norm_band(band, prev_close=None, atr=None, unlock=False) -> dict:
    """기존 밴드(lo·hi) → 중심값 기준 7단계 라벨·정규화 밴드로 통일."""
    band = band or {}
    lo, hi = num(band.get("lo")), num(band.get("hi"))
    if lo is None or hi is None:
        return {"lo": None, "hi": None, "mid": None, "tier": "neutral", "tone": "flat",
                "state_label": tier_label("neutral"), "txt": band.get("txt") or "—", "pt_txt": band.get("pt_txt") or ""}
    return make_band((lo + hi) / 2.0, prev_close, atr, unlock) or {}


def path_band(center_obj, key, prev_close, t, atr=None, unlock=False):
    """장전 예측 경로: 시가(base) → 종가 중심(center) 보간, 밴드 폭은 ATR 비례(0.8~1.5%p)."""
    cen = center_obj or {}
    c0 = num(cen.get(key))
    b0 = num((cen.get("base") or {}).get(key))
    if c0 is None or b0 is None:
        return None
    mins = (int(t[:2]) * 60 + int(t[3:])) - 9 * 60
    p = max(0.0, min(1.0, mins / 390.0))
    c = b0 + (c0 - b0) * p
    return make_band(c, prev_close, atr, unlock)


def cell(key, state, box_range, line2, status, value=None, chg_pct=None, line3=None, tier=None):
    """state = tone(up/flat/down, 색상용) · tier = 7단계 라벨 키(예상 밴드 중심값 또는 실제 등락률과 1:1)."""
    if tier is None:
        tier = {"up": "long", "down": "short"}.get(state, "neutral")
    return {
        "key": key,
        "state": state,
        "tier": tier,
        "state_label": tier_label(tier),
        "box_range": box_range,
        "line2": line2,
        "line3": line3,
        "status": status,
        "value": value,
        "chg_pct": chg_pct,
    }


def flow_brief(flow, prog=None):
    """수급 한 줄 요약 (짧은 비고용) — 한/영."""
    if not flow:
        return None
    f = num(flow.get("foreign"))
    i = num(flow.get("inst"))
    p = num(flow.get("pension"))
    out_ko, out_en = [], []
    if f is not None and i is not None:
        if f < -100 and i < -100:
            out_ko.append("외국인·기관 동반 매도")
            out_en.append("foreign and institutional selling")
        elif f < -100 and i > 100:
            out_ko.append("외국인 매도·기관 매수")
            out_en.append("foreign selling, institutional buying")
        elif f > 100 and i < -100:
            out_ko.append("외국인 매수·기관 매도")
            out_en.append("foreign buying, institutional selling")
        elif f > 100 and i > 100:
            out_ko.append("외국인·기관 동반 매수")
            out_en.append("foreign and institutional buying")
        elif f > 100:
            out_ko.append("외국인 순매수")
            out_en.append("foreign net buying")
        elif f < -100:
            out_ko.append("외국인 순매도")
            out_en.append("foreign net selling")
    elif f is not None:
        if f > 50:
            out_ko.append("외국인 순매수")
            out_en.append("foreign net buying")
        elif f < -50:
            out_ko.append("외국인 순매도")
            out_en.append("foreign net selling")
    if len(out_ko) < 1 and p is not None and p < -300:
        out_ko.append("연기금 매도")
        out_en.append("pension selling")
    elif len(out_ko) < 1 and p is not None and p > 300:
        out_ko.append("연기금 매수")
        out_en.append("pension buying")
    if len(out_ko) < 1 and prog is not None and prog <= -600:
        out_ko.append("프로그램 매도")
        out_en.append("program selling")
    elif len(out_ko) < 1 and prog is not None and prog >= 600:
        out_ko.append("프로그램 매수")
        out_en.append("program buying")
    if not out_ko:
        return None
    return L(" · ".join(out_en[:2]), " · ".join(out_ko[:2]))


# ---------------------------------------------------------------------------
# 한국 보드
# ---------------------------------------------------------------------------

def kr_slot_score(chg_pct, flow, prog, basis):
    terms = [(clip((chg_pct or 0.0) * 0.8), 1.5)]
    if flow:
        terms.append((clip((num(flow.get("foreign"), 0.0) or 0.0) / 1000.0), 1.4))
        terms.append((clip((num(flow.get("inst"), 0.0) or 0.0) / 800.0), 1.0))
    if prog is not None:
        terms.append((clip(prog / 1500.0), 0.7))
    if basis is not None:
        terms.append((clip(basis * 0.45), 0.8))
    return wavg(terms)


def fut_slot_score(chg_pct, basis):
    return wavg([(clip((chg_pct or 0.0) * 0.8), 1.5), (clip(basis * 0.5) if basis is not None else None, 1.2)])


def build_kr(snaps, intraday_kr, intraday_us, leaders, burst, today):
    todays = [s for s in snaps if kdate(s.get("fetched_at")) == today]
    if not todays:
        todays = snaps[-1:]
    baseline = next((s for s in todays if (s.get("verdicts") or {}).get("mode") == "pre"), None)
    if baseline is None:
        baseline = todays[0]
    latest = todays[-1]

    k0 = baseline.get("korea") or {}
    k1 = latest.get("korea") or {}
    ki0 = (k0.get("indices") or {}).get("KOSPI") or {}
    kq0 = (k0.get("indices") or {}).get("KOSDAQ") or {}
    ki1 = (k1.get("indices") or {}).get("KOSPI") or {}
    kq1 = (k1.get("indices") or {}).get("KOSDAQ") or {}
    pre_mode = (baseline.get("verdicts") or {}).get("mode") == "pre"

    # 오늘(당일 세션)의 전일 종가: 장전 스냅샷이면 close가 곧 전일 종가
    prev_k = num(ki0.get("close")) if pre_mode else num(ki1.get("prev_close"))
    prev_q = num(kq0.get("close")) if pre_mode else num(kq1.get("prev_close"))
    krx0 = k0.get("krx_futures") or {}
    fut_obj0 = k0.get("futures") or {}
    prev_f = num(krx0.get("close")) if krx0.get("ok") and krx0.get("close") else num(fut_obj0.get("price"))
    prev_date = kdate(baseline.get("fetched_at"))
    prev_trade_date = str(k0.get("trade_date") or "")[:4] + "-" + str(k0.get("trade_date") or "")[4:6] + "-" + str(k0.get("trade_date") or "")[6:8] if k0.get("trade_date") else None
    prev_label_date = ymd_short(prev_trade_date) if prev_trade_date else ymd_short(prev_date)

    bv = (baseline.get("verdicts") or {}).get("kr") or {}
    lv = (latest.get("verdicts") or {}).get("kr") or {}
    center = bv.get("center") or {}

    now_dt = kst_dt(latest.get("fetched_at")) or dt.datetime.now(KST)
    status = "open" if (ki1.get("status") == "OPEN") else "closed"
    if now_dt.strftime("%H:%M") < "09:00":
        status = "pre"

    # 변동성(ATR20%) — 밴드 폭·중심값 동적 캡에 사용
    atr_obj = bv.get("atr") or {}
    atr_k = num(atr_obj.get("kospi"), 2.5) or 2.5
    atr_q = num(atr_obj.get("kosdaq"), 2.5) or 2.5
    ATR = {"kospi": atr_k, "kosdaq": atr_q, "fut": atr_k}
    PREV = {"kospi": prev_k, "kosdaq": prev_q, "fut": prev_f}

    nf = k0.get("night_futures") or {}
    night_pct = num(nf.get("chg_pct")) if nf.get("ok") else None
    fx0 = k0.get("fx") or {}
    fx_rate = num(fx0.get("rate"))
    fx_pct = num(fx0.get("chg_pct"))
    gidx0 = (baseline.get("global") or {}).get("indices") or []
    spx_g = next((num(x.get("chg_pct")) for x in gidx0 if x.get("ticker") == "^GSPC"), None)
    sox_g = next((num(x.get("chg_pct")) for x in gidx0 if x.get("ticker") == "^SOX"), None)
    gap_est = num((baseline.get("scenario") or {}).get("kr", {}).get("gap_est"))
    gm = {x.get("ticker"): x for x in ((latest.get("global") or {}).get("macro") or [])}
    tnx_close = num((gm.get("^TNX") or {}).get("close"))
    vix_close = num((gm.get("^VIX") or {}).get("close"))

    # 06:30 장전 기준 밴드 — 중심값 기준 7단계 라벨로 정규화 (동적 캡 max(3.5, 1.8×ATR))
    NB = {kk: norm_band((bv.get(kk) or {}).get("band"), PREV[kk], ATR[kk]) for kk in ("kospi", "kosdaq", "fut")}
    for kk in ("kospi", "kosdaq", "fut"):
        if not NB[kk].get("txt") or NB[kk].get("txt") == "—":
            NB[kk] = make_band(num((bv.get(kk) or {}).get("score"), 0.0) * 1.5, PREV[kk], ATR[kk])

    sc = build_scenario_obj("kr", baseline if pre_mode else latest)
    sc["tier"] = NB["kospi"]["tier"]
    sc["tone"] = NB["kospi"]["tone"]
    sc["label"] = tier_label(NB["kospi"]["tier"])
    sc["band"] = NB["kospi"]

    # ---- 지수 카드 (JSON 호환용 — 화면 히어로는 제거됨) ----
    def idx_card(key, name, prev_close, verdict_key, cur_close, cur_pct, extra=None):
        nb = NB[verdict_key]
        card = {
            "key": key, "name": name,
            "prev_close": prev_close, "prev_label": L(f"{prev_label_date} close", f"{prev_label_date} 종가"),
            "band": nb,
            "state": nb["tone"], "tier": nb["tier"], "state_label": nb["state_label"],
            "now": None, "extra": extra,
        }
        if cur_close is not None:
            card["now"] = {"value": cur_close, "chg_pct": cur_pct}
        return card

    fut_price = num((k1.get("futures") or {}).get("price"))
    fut_pct = num((k1.get("futures") or {}).get("chg_pct"))
    indices = [
        idx_card("KOSPI", "KOSPI", prev_k, "kospi", num(ki1.get("close")), num(ki1.get("chg_pct"))),
        idx_card("KOSDAQ", "KOSDAQ", prev_q, "kosdaq", num(kq1.get("close")), num(kq1.get("chg_pct"))),
        idx_card("FUT", L("KOSPI 200 futures", "코스피200 선물"), prev_f, "fut", fut_price, fut_pct),
    ]

    # ---- 시간대별 슬롯 ----
    kospi_s = intraday_kr.get("kospi") or []
    kosdaq_s = intraday_kr.get("kosdaq") or []
    fut_s = intraday_kr.get("fut") or []
    kpi_s = intraday_kr.get("kpi200") or []
    fk = intraday_kr.get("flow_kospi") or []
    fq = intraday_kr.get("flow_kosdaq") or []
    pk = intraday_kr.get("prog_kospi") or []
    pq = intraday_kr.get("prog_kosdaq") or []
    fx_s = (intraday_us or {}).get("fx") or []
    last_min = kospi_s[-1][0] if kospi_s else None

    def chg(value, prev):
        if value is None or not prev:
            return None
        return round((value / prev - 1.0) * 100.0, 2)

    # 장전(기준) 행
    pre_cells = []
    for _key, _kk, _prev in (("KOSPI", "kospi", prev_k), ("KOSDAQ", "kosdaq", prev_q), ("FUT", "fut", prev_f)):
        _nb = NB[_kk]
        pre_cells.append(cell(_key, _nb["tone"], _nb["txt"], _nb["pt_txt"], "base", value=_prev, tier=_nb["tier"],
                              line3=L(f"Prev {px_txt(_prev)}", f"전일 {px_txt(_prev)}")))
    pre_note_ko, pre_note_en = [], []
    if night_pct is not None:
        pre_note_ko.append(f"야간선물 {night_pct:+.2f}%")
        pre_note_en.append(f"night futures {night_pct:+.2f}%")
    if gap_est is not None:
        pre_note_ko.append(f"갭 {gap_est:+.2f}% 예상")
        pre_note_en.append(f"gap est. {gap_est:+.2f}%")
    if fx_rate is not None:
        pre_note_ko.append(f"원/달러 {fx_rate:,.1f}원")
        pre_note_en.append(f"USD/KRW {fx_rate:,.1f}")
    slots = [{
        "time": "06:30", "time_kst": "06:30", "kind": "pre", "status": "base",
        "status_label": STATUS_LABEL["base"],
        "state": NB["kospi"]["tone"], "tier": NB["kospi"]["tier"], "state_label": NB["kospi"]["state_label"],
        "cells": pre_cells,
        "flows": None,
        "note": L(" · ".join(pre_note_en) or "pre-open baseline", " · ".join(pre_note_ko) or "장전 기준선"),
        "detail": L(
            f"Night futures {pct_txt(night_pct)} · S&P 500 {pct_txt(spx_g)} · SOX {pct_txt(sox_g)} · USD/KRW {fx_rate or 0:,.1f} ({pct_txt(fx_pct)}) → gap est. {pct_txt(gap_est)}. 12-year backtest: gap hit 74.5% — the gap is priced in at the open."
            if night_pct is not None else f"Pre-open baseline snapshot. Gap est. {pct_txt(gap_est)}.",
            f"야간선물 {pct_txt(night_pct)} · S&P500 {pct_txt(spx_g)} · SOX {pct_txt(sox_g)} · 원/달러 {fx_rate or 0:,.1f}원({pct_txt(fx_pct)}) → 갭 {pct_txt(gap_est)} 예상. 12년 백테스트 갭 적중 74.5% — 갭은 시가에 선반영."),
        "updated": hhmm(baseline.get("fetched_at")),
    }]

    prev_flow = None
    prev_tier = {"kospi": NB["kospi"]["tier"], "kosdaq": NB["kosdaq"]["tier"], "fut": NB["fut"]["tier"]}
    prev_fx = None
    # 코멘트용 최신 확정값 기본값
    vk = vq = vf = basis = None
    ck = cq = cf = None
    tk, tq, tf = NB["kospi"]["tier"], NB["kosdaq"]["tier"], NB["fut"]["tier"]

    for t, kind in KR_SLOTS[1:]:
        need_min = "15:25" if t == "15:30" else t
        reached = bool(last_min and last_min >= need_min)
        if not reached:
            # 예정 행 — 장전 시나리오 경로(보간) 기준
            cells = []
            for key, kk, prev in (("KOSPI", "kospi", prev_k), ("KOSDAQ", "kosdaq", prev_q), ("FUT", "fut", prev_f)):
                bd = path_band(center, kk, prev, t, ATR[kk]) or NB[kk]
                cells.append(cell(key, bd["tone"], bd["txt"], bd.get("pt_txt", ""), "forecast", tier=bd["tier"]))
            _sl = cells[0]
            slots.append({
                "time": t, "time_kst": t, "kind": kind, "status": "forecast", "status_label": STATUS_LABEL["forecast"],
                "state": _sl["state"], "tier": _sl["tier"], "state_label": _sl["state_label"],
                "cells": cells, "flows": None,
                "note": L("Scheduled — pre-open scenario path", "예정 — 장전 시나리오 경로 기준"),
                "detail": L("Confirmed values replace this row when the slot data arrives.",
                            "해당 시각 수급·지수가 확인되면 확정치로 갱신됩니다."),
                "updated": None,
            })
            continue

        vk = series_at(kospi_s, t)
        vq = series_at(kosdaq_s, t)
        vf = series_at(fut_s, t)
        vkpi = series_at(kpi_s, t)
        fl = series_at(fk, t)
        flq = series_at(fq, t)
        pg = series_at(pk, t)
        pgq = series_at(pq, t)
        basis = round(vf - vkpi, 2) if (vf is not None and vkpi is not None) else None
        fx_now = series_at(fx_s, t)

        ck = chg(vk, prev_k)
        cq = chg(vq, prev_q)
        cf = chg(vf, prev_f)
        # 확정 셀 라벨 = 실제 등락률과 같은 7단계 기준 (1:1)
        tk, tq, tf = tier_of(ck or 0.0), tier_of(cq or 0.0), tier_of(cf or 0.0)
        sk, sq, sf = TIER_TONE[tk], TIER_TONE[tq], TIER_TONE[tf]

        cells = [
            cell("KOSPI", sk, pct_txt(ck), px_txt(vk), "confirmed", value=vk, chg_pct=ck, tier=tk),
            cell("KOSDAQ", sq, pct_txt(cq), px_txt(vq), "confirmed", value=vq, chg_pct=cq, tier=tq),
            cell("FUT", sf, pct_txt(cf), px_txt(vf), "confirmed", value=vf, chg_pct=cf, tier=tf),
        ]

        # ---- 짧은 비고 한 줄 (수급·환율·선물 변화 기반 자동 서술 · 1줄 압축) ----
        ko_parts, en_parts = [], []
        detail_ko, detail_en = [], []
        if fl:
            d_ko, d_en = [], []
            f_now = num(fl.get("foreign")) or 0.0
            i_now = num(fl.get("inst")) or 0.0
            if prev_flow:
                dfv = f_now - (num(prev_flow.get("foreign")) or 0.0)
                div = i_now - (num(prev_flow.get("inst")) or 0.0)
                if dfv <= -250 and div <= -400:
                    d_ko.append(f"외인·기관 매도 확대(외 {f_now:+,.0f}억·기 {i_now:+,.0f}억)")
                    d_en.append(f"Foreign·inst selling expands (F {f_now / 10:+,.1f}bn·I {i_now / 10:+,.1f}bn)")
                elif dfv <= -250:
                    d_ko.append(f"외인 매도 확대(외 {f_now:+,.0f}억)"); d_en.append(f"Foreign selling expands (F {f_now / 10:+,.1f}bn)")
                elif dfv >= 250:
                    d_ko.append(f"외인 매수 확대(외 {f_now:+,.0f}억)"); d_en.append(f"Foreign buying expands (F {f_now / 10:+,.1f}bn)")
                elif dfv > 0 and f_now < 0:
                    d_ko.append("외인 매도 둔화"); d_en.append("Foreign selling slows")
                if div <= -400 and dfv > -250:
                    d_ko.append(f"기관 매도 확대(기 {i_now:+,.0f}억)"); d_en.append(f"Inst selling expands (I {i_now / 10:+,.1f}bn)")
                elif div >= 400:
                    d_ko.append(f"기관 매수 확대(기 {i_now:+,.0f}억)"); d_en.append(f"Inst buying expands (I {i_now / 10:+,.1f}bn)")
            if not d_ko:
                fb = flow_brief(fl, pg)
                if fb:
                    d_ko.append(fb["ko"]); d_en.append(fb["en"])
            ko_parts.extend(d_ko)
            en_parts.extend(d_en)
            detail_ko.append(f"외국인 {eok_txt(f_now)} · 기관 {eok_txt(i_now)} · 연기금 {eok_txt(num(fl.get('pension')) or 0.0)} · 개인 {eok_txt(num(fl.get('personal')) or 0.0)}")
            detail_en.append(f"Foreign {eok_en(f_now)} · Institutions {eok_en(i_now)} · Pension {eok_en(num(fl.get('pension')) or 0.0)} · Retail {eok_en(num(fl.get('personal')) or 0.0)}")
        if pg is not None:
            detail_ko.append(f"프로그램 {eok_txt(pg)}")
            detail_en.append(f"Program {eok_en(pg)}")
        if basis is not None:
            detail_ko.append(f"선물 {px_txt(vf)} ({pct_txt(cf)}) · 베이시스 {basis:+.2f}p")
            detail_en.append(f"Futures {px_txt(vf)} ({pct_txt(cf)}) · basis {basis:+.2f}p")
        if fx_now is not None and prev_fx is not None:
            dfx = round(fx_now - prev_fx, 1)
            if abs(dfx) >= 1.0:
                ko_parts.append(f"달러 {fx_now:,.1f}원({dfx:+.1f})")
                en_parts.append(f"USD/KRW {fx_now:,.1f} ({dfx:+.1f})")
        if fx_now is not None:
            detail_ko.append(f"원/달러 {fx_now:,.1f}원")
            detail_en.append(f"USD/KRW {fx_now:,.1f}")
        # 단계 전환 (7단계 라벨)
        if tk != prev_tier["kospi"]:
            ko_parts.append(f"코스피 {TIER_KO[prev_tier['kospi']]}→{TIER_KO[tk]}")
            en_parts.append(f"KOSPI {TIER_EN[prev_tier['kospi']]}→{TIER_EN[tk]}")
        # 첫 행(09:00): 시가 갭
        if t == "09:00" and vk is not None and prev_k:
            op = num(ki1.get("open")) or vk
            gap = round((op / prev_k - 1) * 100, 2)
            if gap <= -0.3:
                ko_parts.append(f"갭 {gap:+.2f}% 하락 출발"); en_parts.append(f"opens {gap:+.2f}% lower")
            elif gap >= 0.3:
                ko_parts.append(f"갭 {gap:+.2f}% 상승 출발"); en_parts.append(f"opens {gap:+.2f}% higher")
            else:
                ko_parts.append(f"보합권 출발({gap:+.2f}%)"); en_parts.append(f"flat open ({gap:+.2f}%)")
        # 코스닥·코스피 괴리
        if ck is not None and cq is not None and ck <= -0.5 and cq >= 0.5:
            ko_parts.append("코스닥 상대 강세")
            en_parts.append("KOSDAQ outperforms")
        elif ck is not None and cq is not None and ck >= 0.5 and cq <= -0.5:
            ko_parts.append("코스닥 상대 약세")
            en_parts.append("KOSDAQ underperforms")
        if not ko_parts:
            ko_parts.append(f"코스피 {pct_txt(ck)} · 코스닥 {pct_txt(cq)}")
            en_parts.append(f"KOSPI {pct_txt(ck)} · KOSDAQ {pct_txt(cq)}")
        if kind == "close":
            ko_parts = [f"마감 {px_txt(vk)} ({pct_txt(ck)})"] + ko_parts[1:]
            en_parts = [f"close {px_txt(vk)} ({pct_txt(ck)})"] + en_parts[1:]

        slots.append({
            "time": t, "time_kst": t, "kind": kind, "status": "confirmed", "status_label": STATUS_LABEL["confirmed"],
            "state": sk, "tier": tk, "state_label": tier_label(tk),
            "cells": cells, "flows": ({"foreign": fl.get("foreign"), "inst": fl.get("inst"),
                                       "pension": fl.get("pension"), "program": pg} if fl else None),
            "note": L(" · ".join(en_parts[:2]), " · ".join(ko_parts[:2])),
            "detail": L(" · ".join(detail_en) or "—", " · ".join(detail_ko) or "—"),
            "updated": t,
        })
        prev_tier = {"kospi": tk, "kosdaq": tq, "fut": tf}
        if fl:
            prev_flow = fl
        if fx_now is not None:
            prev_fx = fx_now

    # ---- 시장 분석 코멘트 (의견형 2~3문장: 수급·매크로 해석 + 관전 포인트) ----
    cur_k = num(ki1.get("close"))
    cur_kp = num(ki1.get("chg_pct"))
    cur_q = num(kq1.get("close"))
    cur_qp = num(kq1.get("chg_pct"))
    last_flow = None
    for s in reversed(slots):
        if s.get("status") == "confirmed" and s.get("flows"):
            last_flow = s["flows"]
            break
    if not last_flow:
        iv = (ki1.get("investor_yuk") or {})
        if iv:
            last_flow = {"foreign": iv.get("foreign"), "inst": iv.get("institutional")}
        else:
            invd = (k1.get("investor_detail") or {}).get("KOSPI") or {}
            if invd:
                last_flow = {"foreign": invd.get("외국인합계"), "inst": invd.get("기관합계")}

    band = sc["band"]
    lo, hi = band.get("lo"), band.get("hi")
    if cur_kp is None:
        pos_ko, pos_en = "방향을 탐색하며", "searching for direction"
    elif lo is not None and cur_kp < lo:
        pos_ko, pos_en = f"예상 밴드({band['txt']}) 하단을 밑돌며", f"below its pre-open band ({band['txt']})"
    elif hi is not None and cur_kp > hi:
        pos_ko, pos_en = f"예상 밴드({band['txt']}) 상단을 넘어서며", f"above its pre-open band ({band['txt']})"
    else:
        pos_ko, pos_en = f"예상 밴드({band['txt']}) 안에서", f"inside its pre-open band ({band['txt']})"
    lbl_ko = sc["label"]["ko"]
    lbl_en = sc["label"]["en"]

    # 해석 문장
    interp_ko = f"코스피는 {pct_txt(cur_kp)}({px_txt(cur_k)})로 06:30 장전 '{lbl_ko}' {pos_ko} 움직이고, 코스닥은 {pct_txt(cur_qp)}({px_txt(cur_q)})입니다."
    interp_en = f"KOSPI trades at {pct_txt(cur_kp)} ({px_txt(cur_k)}) {pos_en} with the 06:30 pre-open scenario '{lbl_en}'; KOSDAQ is {pct_txt(cur_qp)}."
    if last_flow and (last_flow.get("foreign") is not None or last_flow.get("inst") is not None):
        f = num(last_flow.get("foreign")); i = num(last_flow.get("inst"))
        if f is not None and i is not None:
            if f < -100 and i < -100:
                interp_ko += f" 외국인 {eok_txt(f)}·기관 {eok_txt(i)} 누적 순매도가 대형주 수급 부담으로 이어지고 있습니다."
                interp_en += f" Cumulative foreign ({eok_en(f)}) and institutional ({eok_en(i)}) selling is weighing on large caps."
            elif f > 100 and i > 100:
                interp_ko += f" 외국인 {eok_txt(f)}·기관 {eok_txt(i)} 누적 순매수가 지수 하단을 받치고 있습니다."
                interp_en += f" Cumulative foreign ({eok_en(f)}) and institutional ({eok_en(i)}) buying is supporting the index."
            else:
                interp_ko += f" 외국인 {eok_txt(f)}·기관 {eok_txt(i)}로 수급 주체가 엇갈리고 있습니다."
                interp_en += f" Foreign ({eok_en(f)}) and institutional ({eok_en(i)}) flows are mixed."
        elif f is not None:
            interp_ko += f" 외국인 {eok_txt(f)} 순매도가 부담입니다."
            interp_en += f" Foreign net selling ({eok_en(f)}) is the main drag."
    if cur_kp is not None and cur_qp is not None:
        if cur_kp <= -0.5 and cur_qp >= 0.5:
            interp_ko += " 코스닥이 상대 강세를 보여 매도가 전면적 위험회피로 번지지는 않고 있습니다."
            interp_en += " KOSDAQ is outperforming, so the selling has not spread into broad risk-off."
        elif cur_kp >= 0.5 and cur_qp <= -0.5:
            interp_ko += " 코스닥이 상대 약세를 보여 중소형주 수급이 더 약합니다."
            interp_en += " KOSDAQ is underperforming — smaller caps look weaker."

    # 배경
    bg_ko, bg_en = [], []
    if spx_g is not None or sox_g is not None:
        bg_ko.append(f"S&P 500 {pct_txt(spx_g)}·SOX {pct_txt(sox_g)}")
        bg_en.append(f"S&P 500 {pct_txt(spx_g)}·SOX {pct_txt(sox_g)}")
    if night_pct is not None:
        bg_ko.append(f"야간선물 {night_pct:+.2f}%"); bg_en.append(f"night futures {night_pct:+.2f}%")
    if fx_rate is not None:
        bg_ko.append(f"원/달러 {fx_rate:,.1f}원"); bg_en.append(f"USD/KRW {fx_rate:,.1f}")
    if tnx_close is not None:
        bg_ko.append(f"미 10년물 {tnx_close:.3f}%"); bg_en.append(f"US 10Y {tnx_close:.3f}%")

    # 관전 포인트
    w_ko, w_en = _kr_watch_items(sc, band, prev_k, prev_q, prev_f, basis, fx_rate, tnx_close, vix_close)
    tail_ko = (" 배경은 " + " · ".join(bg_ko) + "입니다." if bg_ko else "")
    tail_en = (" Overnight: " + " · ".join(bg_en) + "." if bg_en else "")
    if w_ko:
        tail_ko += f" 장 후반 분기점은 {', '.join(w_ko)}입니다."
        tail_en += f" Into the close, watch {', '.join(w_en)}."
    com_ko = interp_ko + tail_ko
    com_en = interp_en + tail_en
    disc = L("All figures are reference scenarios based on public market data, not investment advice.",
             "모든 수치는 공개 시세 기반 참고 시나리오이며 투자 권유가 아닙니다.")

    # ---- 주도주: ① 수급 주도주(연속 순매수) ② 주도주 후보(거래대금 폭발) ----
    leaders_block = build_kr_leaders(leaders, burst, load_grades())

    return {
        "key": "kr",
        "tab_label": L("Korea Market Board", "한국 마켓보드"),
        "title": L("Korea Market Board — KOSPI · KOSDAQ · KOSPI 200 futures", "한국 마켓보드 — 코스피 · 코스닥 · 코스피200 선물"),
        "session_date": today,
        "session_label": L(f"{date_label_en(today)} · KRX", f"{date_label_kr(today)} · KRX"),
        "date_line": L(f"{date_short_en(today)} · {en_time12('06:30')} – {en_time12('15:30')} KST",
                        f"{date_label_kr(today)} · 06:30 – 15:30 KST"),
        "prev_label_date": prev_label_date,
        "status": status,
        "status_label": {"open": L("Session open", "장중"), "closed": L("Session closed", "마감"), "pre": L("Pre-open", "장전")}[status],
        "cycle": "KST",
        "scenario": sc,
        "indices": indices,
        "slots": slots,
        "comment": {"title": L("Market analysis", "시장 분석 코멘트"), "body": L(com_en, com_ko), "disclaimer": disc},
        "leaders": leaders_block,
        "evidence": build_evidence("kr"),
        "updated": hhmm(latest.get("fetched_at")),
    }


def _kr_watch_items(sc, band, prev_k, prev_q, prev_f, basis, fx_rate, tnx_close, vix_close):
    """장 후반 관전 포인트 — 06:30 시나리오 checks(기준선)에서 핵심 레벨만 추출."""
    checks = {}
    for c in (sc.get("checks") or []):
        nm = c.get("name")
        key = nm.get("ko") if isinstance(nm, dict) else str(nm or "")
        tx = c.get("text")
        checks[key] = {"level": c.get("level") or "", "text": (tx.get("ko") if isinstance(tx, dict) else str(tx or ""))}
    ko, en = [], []
    pts = (band or {}).get("pt_txt") or ""
    low_pt = pts.split("~")[0].strip() if "~" in pts else ""
    kc = checks.get("코스피") or {}
    k_lvl = kc.get("level") or (px_txt(prev_k) if prev_k else "")
    if low_pt and k_lvl:
        ko.append(f"코스피 {low_pt} 지지·{k_lvl} 회복 여부")
        en.append(f"KOSPI {low_pt} support / {k_lvl} reclaim")
    elif k_lvl:
        ko.append(f"코스피 {k_lvl} 회복 여부"); en.append(f"KOSPI {k_lvl} reclaim")
    fc = checks.get("코스피200 선물(최근월물)") or {}
    if fc.get("level"):
        ko.append(f"선물 {fc['level']} 회복" + (f"(현재 베이시스 {basis:+.2f}p)" if basis is not None else ""))
        en.append(f"KOSPI 200 futures {fc['level']}" + (f" (basis {basis:+.2f}p)" if basis is not None else ""))
    elif basis is not None:
        ko.append(f"베이시스 {basis:+.2f}p 유지"); en.append(f"basis {basis:+.2f}p")
    fx = checks.get("원/달러 환율") or {}
    m = re.search(r"([\d,]+)\s*원\s*상회.*?([\d,]+)\s*원\s*하회", fx.get("text") or "")
    if m:
        ko.append(f"원/달러 {m.group(1)}원 상회·{m.group(2)}원 하회")
        en.append(f"USD/KRW {m.group(1)} / {m.group(2)}")
    vc = checks.get("VIX") or {}
    vm = re.search(r"(\d+(?:\.\d+)?)\s*상회", vc.get("text") or "")
    if vm:
        ko.append(f"VIX {vm.group(1)}선"); en.append(f"VIX {vm.group(1)}")
    elif vix_close is not None:
        ko.append("VIX 20선"); en.append("VIX 20")
    return ko[:4], en[:4]


def load_grades():
    """스톡티어 현재 등급(S·A·B·C) — 주식(/kr/·/us/)은 global_latest.json, ETF(/etf/us/)는 etf/data/us_latest.json."""
    out = {}
    gl = load_json(os.path.join(SITE, "data", "global_latest.json"), {}) or {}
    for mk in ("KR", "US"):
        for s in ((gl.get("markets") or {}).get(mk) or {}).get("stocks") or []:
            g = s.get("grade")
            if g:
                out[f"{mk}:{s.get('ticker')}"] = g
    etf = load_json(os.path.join(SITE, "etf", "data", "us_latest.json"), {}) or {}
    for s in etf.get("stocks") or []:
        g = s.get("grade")
        if g:
            out[f"ETFUS:{s.get('ticker')}"] = g
    return out


def _mcap_txt(v):
    """억원 → '1.2조' / '4,320억'."""
    v = num(v)
    if v is None:
        return "—"
    if v >= 10000:
        return f"{v / 10000:.1f}조"
    return f"{v:,.0f}억"


def _mcap_txt_en(v):
    v = num(v)
    if v is None:
        return "—"
    if v >= 10000:
        return f"KRW {v / 10000:.1f}tn"
    return f"KRW {v / 100:.1f}bn"


MIN_LEADER_MCAP = 5000.0   # 억원 — 한국 주도주 시총 5,000억 원 미만 제외


def build_kr_leaders(leaders, burst=None, grades=None):
    """한국 주도주 2단 — ① 수급 주도주(외국인·기관 연속 순매수) ② 주도주 후보(거래대금 폭발).
    둘 다 시총 5,000억 원 미만 제외 · 등급은 종목 우측 [A 티어 보기 ↗] 링크 칩으로."""
    grades = grades if grades is not None else load_grades()
    items = (leaders or {}).get("items") or []
    asof = (leaders or {}).get("asof") or ""
    asof_lbl = ymd_short(f"{asof[:4]}-{asof[4:6]}-{asof[6:8]}") if len(asof) == 8 else ""

    # ① 수급 주도주 — 외국인·기관 연속 순매수
    flow_items = []
    for it in items:
        mc = num(it.get("mcap_eok"))
        if mc is not None and mc < MIN_LEADER_MCAP:
            continue
        classes = it.get("classes") or {}
        cls_list = []
        for cls in ("foreign", "inst", "pension"):
            if cls in classes:
                c = classes[cls]
                cls_list.append({"key": cls, "streak": c.get("streak"), "net_cum_yuk": c.get("net_cum_yuk"),
                                 "net_last_yuk": c.get("net_last_yuk")})
        flow_items.append({
            "code": it.get("code"), "name": it.get("name"), "link": it.get("link") or f"/kr/{it.get('code')}/",
            "grade": (grades or {}).get(f"KR:{it.get('code')}"),
            "classes": cls_list, "streak_max": it.get("streak_max"),
            "net_cum_yuk": it.get("net_cum_yuk"), "net_last_yuk": it.get("net_last_yuk"),
            "price": it.get("price"), "chg_pct": it.get("chg_pct"), "ret_period": it.get("ret_period"),
            "mcap_eok": mc,
        })

    # ② 주도주 후보 — 거래대금 폭발 (거래대금 2배 이상 + RS20 양수)
    burst_items = []
    for it in (burst or {}).get("items") or []:
        mc = num(it.get("mcap_eok"))
        if mc is not None and mc < MIN_LEADER_MCAP:
            continue
        code = it.get("code")
        turn = num(it.get("turn")) or 0.0
        rs20 = num(it.get("rs20"))
        dw = num(it.get("down_win"))
        desc_ko = f"거래대금 {turn:.1f}배" + (f" · RS20 {rs20:+.1f}%p" if rs20 is not None else "") + (f" · 방어승률 {dw:.0f}%" if dw is not None else "")
        desc_en = f"Trading value {turn:.1f}×" + (f" · RS20 {rs20:+.1f}%p" if rs20 is not None else "") + (f" · Down-day win {dw:.0f}%" if dw is not None else "")
        burst_items.append({
            "code": code, "name": it.get("name"), "link": f"/kr/{code}/",
            "grade": (grades or {}).get(f"KR:{code}"),
            "price": it.get("price"), "chg_pct": it.get("chg_pct"),
            "turn": turn, "rs20": rs20, "rs5": it.get("rs5"), "down_win": dw,
            "value_eok": it.get("value_eok"), "mcap_eok": mc,
            "desc": L(desc_en, desc_ko),
        })

    return {
        "kind": "kr",
        "asof": asof,
        "flow": {
            "key": "flow",
            "title": L("Flow leaders — foreign · institutions consecutive net buying",
                       "수급 주도주 — 외국인·기관 연속 순매수"),
            "cap": L(f"Investor net-buy rankings · as of {asof_lbl} (latest completed session) · up to 10 sessions · market cap ≥ KRW 500bn",
                     f"투자자별 순매수 상위 · {asof_lbl} 기준(최근 완료 거래일) · 최대 10거래일 · 시총 5,000억 원 이상"),
            "items": flow_items,
            "note": L("Source: KRX Information Data System investor net-buy rankings (MDCSTAT02401); when KRX is unavailable, "
                      "Naver Finance per-stock investor trend (10 sessions, net-buy quantity × close approximation) plus the KRX pension scan. "
                      "Institutions = securities + investment trust + private equity (KRX basis). "
                      "Period return = close before the streak began → current price. Reference statistics, not a recommendation.",
                      "출처: KRX 정보데이터시스템 투자자별 순매매(순매수 상위종목 MDCSTAT02401), KRX 응답이 없으면 네이버 증권 개별종목 투자자별 매매동향(10거래일 · 순매수 수량×종가 근사)과 KRX 연기금 스캔을 함께 사용합니다. "
                      "기관 = 금융투자+투신+사모(KRX 기준). "
                      "기간 수익률 = 연속 순매수 시작 전일 종가 → 현재가. 참고 통계이며 투자 권유가 아닙니다."),
        },
        "burst": {
            "key": "burst",
            "title": L("Leader candidates — trading-value surge", "주도주 후보 — 거래대금 폭발"),
            "cap": L("Trading value ≥ 2.0× its 20-day average with RS20 > 0 vs the index · market cap ≥ KRW 500bn",
                     "거래대금 20일 평균 대비 2.0배 이상 + 지수 대비 20일 상대강도(RS20) 양수 · 시총 5,000억 원 이상"),
            "items": burst_items,
            "note": L("Source: Naver Finance daily charts (trading value = close × volume; multiple = highest of the last 3 sessions ÷ 20-day average) "
                      "and KOSPI/KOSDAQ indices · RS20 = 20-day return − index return · Down-day win = share of index-down days the stock rose · "
                      "Reference list, not a recommendation.",
                      "출처: 네이버 증권 일봉(거래대금 = 종가×거래량, 배수 = 최근 3거래일 중 최대 ÷ 20일 평균)와 코스피·코스닥 지수 · "
                      "RS20 = 20거래일 수익률 − 지수 수익률 · 방어승률 = 지수 하락일 중 상승 비율 · 참고 목록이며 투자 권유가 아닙니다."),
        },
    }
# ---------------------------------------------------------------------------
# 미국 보드
# ---------------------------------------------------------------------------

def us_slot_score(spx_pct, ixic_pct, sox_pct):
    return wavg([(clip((spx_pct or 0.0) * 0.8), 1.5), (clip((ixic_pct or 0.0) * 0.6), 1.0),
                 (clip((sox_pct or 0.0) * 0.5), 0.7)])


def among(lst, ticker):
    for x in lst or []:
        if x.get("ticker") == ticker:
            return x
    return {}


def et_to_kst(session_date: str, hhmm_: str) -> str:
    """미국 동부시각(HH:MM) → 한국시각 HH:MM (서머타임 자동 반영)."""
    try:
        from zoneinfo import ZoneInfo
        et, kst = ZoneInfo("America/New_York"), ZoneInfo("Asia/Seoul")
        d = dt.date.fromisoformat(session_date)
        t = dt.datetime(d.year, d.month, d.day, int(hhmm_[:2]), int(hhmm_[3:5]), tzinfo=et)
        return t.astimezone(kst).strftime("%H:%M")
    except Exception:  # noqa: BLE001
        return hhmm_


# 미국 증시 정규 휴장일 (NYSE/Nasdaq) — 세션 롤오버 판정용
US_HOLIDAYS = {
    "2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19",
    "2026-07-03", "2026-09-07", "2026-11-26", "2026-12-25",
    "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18",
    "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24",
}


def us_session_date(last_session: str, fetched_at: str) -> tuple:
    """미국 세션 롤오버 판정 → (session_date, rolled).
    마지막 완료 세션(last_session, ET) 다음의 미국 거래일(평일·휴장일 제외)에서 08:30 ET 이후 실행이면
    오늘(ET) 세션으로 전환한다. 08:30 ET 전(밤사이)에는 직전 완료 세션 보드를 그대로 보여준다."""
    try:
        from zoneinfo import ZoneInfo
        t = kst_dt(fetched_at)
        if t is None:
            return last_session, False
        et = t.astimezone(ZoneInfo("America/New_York"))
    except Exception:  # noqa: BLE001
        return last_session, False
    today_et = et.date().isoformat()
    if (not last_session) or today_et <= last_session:
        return last_session or today_et, False
    if et.date().weekday() >= 5 or today_et in US_HOLIDAYS:
        return last_session, False
    if et.hour * 60 + et.minute < 8 * 60 + 30:
        return last_session, False
    return today_et, True


def build_us(snaps, intraday_us, today):
    latest = snaps[-1]
    g_latest = latest.get("global") or {}
    gi_latest = {x.get("ticker"): x for x in (g_latest.get("indices") or [])}
    gf_latest = {x.get("ticker"): x for x in (g_latest.get("futures") or [])}
    gm_latest = {x.get("ticker"): x for x in (g_latest.get("macro") or [])}
    spx_l = gi_latest.get("^GSPC") or {}
    # 마지막 완료 미국 세션(ET) — 장중 스냅샷은 지수 .date 가 오늘(ET)이고 close 가 장중 현재가가 된다
    last_done = spx_l.get("date") or intraday_us.get("date") or today
    # 세션 롤오버 — 미국 거래일 08:30 ET(>= 22:30 KST) 이후 장전 실행이면 오늘(ET) 세션으로 전환
    session_date, rolled = us_session_date(last_done, latest.get("fetched_at"))

    # 08:30 ET 장전 기준 스냅샷(그 세션의 08:30~09:29 ET) — 장중·장후에도 8:30 AM Base 행의 방향·밴드·
    # 포인트·비고와 전일 종가·시나리오는 이 스냅샷으로 고정한다(장중 시세로 재계산 금지 — 아카이브와 같은 원천).
    pre_snap = _us_preopen_snap(snaps, session_date)
    live_day = bool(pre_snap is not None and spx_l.get("date") == session_date)
    ref = pre_snap if live_day else latest

    g = ref.get("global") or {}
    gi = {x.get("ticker"): x for x in (g.get("indices") or [])}
    gf = {x.get("ticker"): x for x in (g.get("futures") or [])}
    gm = {x.get("ticker"): x for x in (g.get("macro") or [])}
    v = (ref.get("verdicts") or {}).get("us") or {}
    sc = build_scenario_obj("us", ref)

    spx, ixic, sox = gi.get("^GSPC") or {}, gi.get("^IXIC") or {}, gi.get("^SOX") or {}
    close_date = spx.get("date") or intraday_us.get("date") or today   # 기준 스냅샷의 마지막 완료 미국 세션(ET) = 전일

    # ATR20% (S&P·나스닥·SOX) — 밴드 폭·동적 캡
    ATR_US = {"spx": num(spx.get("atr20"), 1.3) or 1.3, "ndx": num(ixic.get("atr20"), 1.6) or 1.6,
              "sox": num(sox.get("atr20"), 2.5) or 2.5}
    PREV_US = {"spx": num(spx.get("close")), "ndx": num(ixic.get("close")), "sox": num(sox.get("close"))}
    NB_US = {kk: norm_band((v.get(kk) or {}).get("band"), PREV_US[kk], ATR_US[kk]) for kk in ("spx", "ndx", "sox")}
    for kk in ("spx", "ndx", "sox"):
        if not NB_US[kk].get("txt") or NB_US[kk].get("txt") == "—":
            NB_US[kk] = make_band(num((v.get(kk) or {}).get("score"), 0.0) * 1.2, PREV_US[kk], ATR_US[kk])
    sc["tier"] = NB_US["spx"]["tier"]
    sc["tone"] = NB_US["spx"]["tone"]
    sc["label"] = tier_label(NB_US["spx"]["tier"])
    sc["band"] = NB_US["spx"]

    def idx_card(key, name, cur, verdict_key, extra=None):
        nb = NB_US[verdict_key]
        return {
            "key": key, "name": name,
            "prev_close": num(cur.get("close")),
            "prev_label": L(f"{date_label_en(close_date)} close", f"{ymd_short(close_date)} 종가"),
            "band": nb,
            "state": nb["tone"], "tier": nb["tier"], "state_label": nb["state_label"],
            "now": None,
            "chg_pct": num(cur.get("chg_pct")),
            "extra": extra,
        }

    es_f = gf.get("ES=F") or {}
    nq_f = gf.get("NQ=F") or {}
    es_p = num(es_f.get("chg_pct"))
    nq_p = num(nq_f.get("chg_pct"))
    fut_txt = {"en": f"ES {pct_txt(es_p)} · NQ {pct_txt(nq_p)}", "ko": f"ES {pct_txt(es_p)} · NQ {pct_txt(nq_p)}"}
    indices = [
        idx_card("SPX", "S&P 500", spx, "spx", extra={"label": L("Next session futures", "다음 세션 선물"), "value": fut_txt}),
        idx_card("NDX", "Nasdaq Composite", ixic, "ndx"),
        idx_card("SOX", "PHLX Semiconductor (SOX)", sox, "sox"),
    ]

    # ---- 슬롯: 최근 미국 세션의 실제 장중 데이터 (08:30 장전 → 09:30 개장 → 매시 → 16:00 마감 = 9행) ----
    spx_s = intraday_us.get("spx") or []
    ixic_s = intraday_us.get("ixic") or []
    sox_s = intraday_us.get("sox") or []
    vix_s = intraday_us.get("vix") or []
    intr_date = intraday_us.get("date")
    have_intr = bool(spx_s) and intr_date == session_date
    # 세션 상태 — 장전 롤오버(오늘 세션, 확정 0건) · 장중(확정 행 누적) · 마감
    intr_last = spx_s[-1][0] if (have_intr and spx_s) else None
    if have_intr and intr_last and intr_last >= "15:55":
        status, status_label = "closed", L("Session closed · hourly confirmed", "마감 · 시간대별 확정")
    elif have_intr:
        status, status_label = "open", L("Live · US session in progress", "장중 · 미국장 진행 중")
    elif rolled:
        status, status_label = "pre", L("Pre-open · today's session scenario", "장전 · 오늘 세션 시나리오")
    else:
        status, status_label = "closed", L("Session closed · next session scenario below", "마감 · 아래는 다음 세션 시나리오")

    if live_day:
        # 장중·장후 스냅샷의 close는 (장후엔 당일 종가일 수도 있지만) 세션 등락률의 기준은 전일 종가 = 기준 스냅샷의 close
        prev_close_spx = num(spx.get("close"))
        prev_close_ixic = num(ixic.get("close"))
        prev_close_sox = num(sox.get("close"))
    else:
        prev_close_spx = num(spx.get("prev_close"))
        prev_close_ixic = num(ixic.get("prev_close"))
        prev_close_sox = num(sox.get("prev_close"))
    vix_close = num((gm.get("^VIX") or {}).get("close"))
    vix_prev = None
    vc = num((gm.get("^VIX") or {}).get("chg"))
    if vix_close is not None and vc is not None:
        vix_prev = vix_close - vc
    tnx_close = num((gm.get("^TNX") or {}).get("close"))

    def chg(value, prev):
        if value is None or not prev:
            return None
        return round((value / prev - 1.0) * 100.0, 2)

    def _t(et_hhmm):
        return et_to_kst(session_date, et_hhmm)

    # 08:30 ET 장전 기준선 (기준 행) — ES/NQ 선물 + SOXX 시간외
    # ES/NQ는 이 실행의 스냅샷 선물(global.futures ES=F·NQ=F) 하나만 사용 — 기준 행 비고·상세,
    # 시나리오 팩터, 시장 분석 코멘트, 판정이 모두 같은 선물 스냅샷으로 일치한다.
    # (스냅샷 선물이 없을 때만 같은 세션의 intraday_us.pre 8:30 ET 봉으로 대체)
    pre = intraday_us.get("pre") or {}
    pre_es, pre_nq = pre.get("es") or {}, pre.get("nq") or {}
    es_val, nq_val = num(es_f.get("close")), num(nq_f.get("close"))
    es_pct, nq_pct = num(es_f.get("chg_pct")), num(nq_f.get("chg_pct"))
    if pre.get("date") == session_date:
        if es_val is None or es_pct is None:
            es_val, es_pct = num(pre_es.get("value")), num(pre_es.get("chg_pct"))
        if nq_val is None or nq_pct is None:
            nq_val, nq_pct = num(pre_nq.get("value")), num(pre_nq.get("chg_pct"))
    soxx_ext = num(((((ref.get("us_watch") or {}).get("quotes") or {}).get("SOXX") or {}).get("ext") or {}).get("chg_pct"))
    sox_prev_chg = num(sox.get("chg_pct"))
    base_cells = []
    for key, kk, prev in (("SPX", "spx", PREV_US["spx"]), ("NDX", "ndx", PREV_US["ndx"]), ("SOX", "sox", PREV_US["sox"])):
        nb = NB_US[kk]
        base_cells.append(cell(key, nb["tone"], nb["txt"], nb.get("pt_txt", ""), "base", value=prev, tier=nb["tier"],
                               line3=L(f"Prev {px_txt(prev)}", f"전일 {px_txt(prev)}")))
    base_note_ko, base_note_en = [], []
    if es_pct is not None or nq_pct is not None:
        base_note_ko.append(f"ES {pct_txt(es_pct)}·NQ {pct_txt(nq_pct)} 선물")
        base_note_en.append(f"ES {pct_txt(es_pct)}·NQ {pct_txt(nq_pct)}")
    if soxx_ext is not None:
        base_note_ko.append(f"SOXX 시간외 {pct_txt(soxx_ext)}")
        base_note_en.append(f"SOXX AH {pct_txt(soxx_ext)}")
    base_note_ko.append(f"전일 S&P 500 {pct_txt(num(spx.get('chg_pct')))}·SOX {pct_txt(sox_prev_chg)}")
    base_note_en.append(f"prior S&P 500 {pct_txt(num(spx.get('chg_pct')))}·SOX {pct_txt(sox_prev_chg)}")
    slots = [{
        "time": "08:30", "time_kst": _t("08:30"), "kind": "pre", "status": "base",
        "status_label": STATUS_LABEL["base"],
        "state": NB_US["spx"]["tone"], "tier": NB_US["spx"]["tier"], "state_label": NB_US["spx"]["state_label"],
        "cells": base_cells,
        "flows": None,
        "note": L(" · ".join(base_note_en), " · ".join(base_note_ko)),
        "detail": L(f"Pre-open futures baseline at 08:30 ET · ES {px_txt(es_val)} ({pct_txt(es_pct)}) · "
                    f"NQ {px_txt(nq_val)} ({pct_txt(nq_pct)}) · VIX {px_txt(vix_close)} · SOX prior {pct_txt(sox_prev_chg)}",
                    f"08:30 ET({_t('08:30')} KST) 장전 선물 기준선 · ES {px_txt(es_val)} ({pct_txt(es_pct)}) · "
                    f"NQ {px_txt(nq_val)} ({pct_txt(nq_pct)}) · VIX {px_txt(vix_close)} · SOX 전일 {pct_txt(sox_prev_chg)}"),
        "updated": "08:30 ET",
    }]

    prev = {"spx": prev_close_spx, "ixic": prev_close_ixic, "sox": prev_close_sox}
    v_spx = v_ixic = v_sox = None
    c_spx = c_ixic = c_sox = None
    tk, tq, ts = NB_US["spx"]["tier"], NB_US["ndx"]["tier"], NB_US["sox"]["tier"]

    # ---- 시간대별 비고 문구 순환 상태 (같은 표현이 연속 반복되지 않게) ----
    us_note_use = {}

    def us_pick(key, variants):
        i = us_note_use.get(key, 0)
        us_note_use[key] = i + 1
        return variants[i % len(variants)]

    prev_chg = None      # 직전 확정 슬롯의 누적 등락률 (%) — 슬롯 간 변화(%p) 계산용
    prev_chg_t = None    # 직전 확정 슬롯 시각
    open_sox_lag = None  # 개장(09:30) 시점 SOX − S&P 괴리 (%p)

    for t, kind in US_SLOTS[1:]:
        need_min = "15:55" if t == "16:00" else t
        reached = bool(have_intr and spx_s and spx_s[-1][0] >= need_min and ixic_s and sox_s)
        if not reached:
            # 데이터 없음 → 예정 표시(장전 시나리오 밴드)
            cells = []
            for key, kk in (("SPX", "spx"), ("NDX", "ndx"), ("SOX", "sox")):
                bd = NB_US[kk]
                cells.append(cell(key, bd["tone"], bd["txt"], bd.get("pt_txt", ""), "forecast", tier=bd["tier"]))
            slots.append({
                "time": t, "time_kst": _t(t), "kind": kind, "status": "forecast", "status_label": STATUS_LABEL["forecast"],
                "state": NB_US["spx"]["tone"], "tier": NB_US["spx"]["tier"], "state_label": NB_US["spx"]["state_label"],
                "cells": cells, "flows": None,
                "note": L("Scheduled — pre-open scenario path", "예정 — 장전 시나리오 경로 기준"),
                "detail": L("Filled with confirmed values when the US session data arrives.",
                            "미국 세션 데이터가 들어오면 확정치로 갱신됩니다."),
                "updated": None,
            })
            continue

        v_spx = series_at(spx_s, t)
        v_ixic = series_at(ixic_s, t)
        v_sox = series_at(sox_s, t)
        v_vix = series_at(vix_s, t)
        c_spx, c_ixic, c_sox = chg(v_spx, prev_close_spx), chg(v_ixic, prev_close_ixic), chg(v_sox, prev_close_sox)
        tk, tq, ts = tier_of(c_spx or 0.0), tier_of(c_ixic or 0.0), tier_of(c_sox or 0.0)
        st = TIER_TONE[tk]

        prev_spx = prev["spx"]
        d_spx = round((v_spx / prev_spx - 1) * 100, 2) if prev_spx else None
        detail_ko = [f"S&P 500 {px_txt(v_spx)} ({pct_txt(c_spx)}) · 나스닥 {px_txt(v_ixic)} ({pct_txt(c_ixic)}) · SOX {px_txt(v_sox)} ({pct_txt(c_sox)})"]
        detail_en = [f"S&P 500 {px_txt(v_spx)} ({pct_txt(c_spx)}) · Nasdaq {px_txt(v_ixic)} ({pct_txt(c_ixic)}) · SOX {px_txt(v_sox)} ({pct_txt(c_sox)})"]
        if v_vix is not None:
            detail_ko.append(f"VIX {px_txt(v_vix)}")
            detail_en.append(f"VIX {px_txt(v_vix)}")

        note_en = ""
        note_ko = ""
        if t == "09:30":
            # 개장 첫 줄 — 출발 방향 + 그 시점 주도 축(반도체/나스닥 괴리)
            if c_spx is not None and c_spx <= -0.2:
                open_ko, open_en = f"하락 출발({pct_txt(c_spx)})", f"opens {pct_txt(c_spx)}"
            elif c_spx is not None and c_spx >= 0.2:
                open_ko, open_en = f"상승 출발({pct_txt(c_spx)})", f"opens {pct_txt(c_spx)}"
            else:
                open_ko, open_en = f"보합 출발({pct_txt(c_spx)})", f"flat open ({pct_txt(c_spx)})"
            tail_ko = tail_en = ""
            if c_spx is not None and c_ixic is not None and c_sox is not None:
                open_sox_lag = round(c_spx - c_sox, 2)
                open_ndx_lag = round(c_spx - c_ixic, 2)
                if open_sox_lag >= 0.4:
                    tail_en, tail_ko = f"semis drag (SOX {pct_txt(c_sox)})", f"반도체 약세(SOX {pct_txt(c_sox)})"
                elif open_sox_lag <= -0.4:
                    tail_en, tail_ko = f"semis lead (SOX {pct_txt(c_sox)})", f"반도체 강세(SOX {pct_txt(c_sox)})"
                elif open_ndx_lag >= 0.3:
                    tail_en, tail_ko = f"Nasdaq weighs (NQ {pct_txt(c_ixic)})", f"나스닥 약세(NQ {pct_txt(c_ixic)})"
                elif open_ndx_lag <= -0.3:
                    tail_en, tail_ko = f"tech leads (NQ {pct_txt(c_ixic)})", f"기술주 강세(NQ {pct_txt(c_ixic)})"
            note_en = " · ".join(x for x in (open_en, tail_en) if x)
            note_ko = " · ".join(x for x in (open_ko, tail_ko) if x)
        else:
            pp_spx = pp_ndx = pp_sox = None
            if c_spx is not None and prev_chg and prev_chg.get("spx") is not None:
                pp_spx = round(c_spx - prev_chg["spx"], 2)
            if c_ixic is not None and prev_chg and prev_chg.get("ndx") is not None:
                pp_ndx = round(c_ixic - prev_chg["ndx"], 2)
            if c_sox is not None and prev_chg and prev_chg.get("sox") is not None:
                pp_sox = round(c_sox - prev_chg["sox"], 2)
            ups = downs = None
            if kind == "close":
                gsec = g.get("sectors") or []
                ups = sum(1 for x in gsec if (num(x.get("chg_pct")) or 0) > 0)
                downs = sum(1 for x in gsec if (num(x.get("chg_pct")) or 0) < 0)
                detail_ko.append(f"12개 섹터 ETF 중 상승 {ups}·하락 {downs}")
                detail_en.append(f"of 12 sector ETFs, {ups} advanced and {downs} declined")
                day = [p for p in spx_s if p[0] <= t]
                if day:
                    lo_p = min(day, key=lambda p: p[1])
                    hi_p = max(day, key=lambda p: p[1])
                    detail_en.append(f"session low {px_txt(lo_p[1])} ({pct_txt(chg(lo_p[1], prev_close_spx))}) at {lo_p[0]} ET · high {px_txt(hi_p[1])} ({pct_txt(chg(hi_p[1], prev_close_spx))}) at {hi_p[0]} ET")
                    detail_ko.append(f"장중 저점 {px_txt(lo_p[1])}({pct_txt(chg(lo_p[1], prev_close_spx))}, {lo_p[0]} ET) · 고점 {px_txt(hi_p[1])}({pct_txt(chg(hi_p[1], prev_close_spx))}, {hi_p[0]} ET)")

            if None not in (pp_spx, pp_ndx, pp_sox) and None not in (c_spx, c_ixic, c_sox):
                detail_en.append(f"vs {prev_chg_t} ET: S&P {pp_spx:+.2f}%p · NQ {pp_ndx:+.2f}%p · SOX {pp_sox:+.2f}%p")
                detail_ko.append(f"직전 {prev_chg_t} 대비: S&P {pp_spx:+.2f}%p · NQ {pp_ndx:+.2f}%p · SOX {pp_sox:+.2f}%p")
                sox_lag = round(c_spx - c_sox, 2)
                ndx_lag = round(c_spx - c_ixic, 2)
                lead_en = lead_ko = tail_en = tail_ko = ""

                if kind == "close":
                    # 마감 — 종가 + 하루를 관통한 한 가지(반도체 주도 여부·괴리·섹터 breadth)
                    lead_en, lead_ko = f"closes {px_txt(v_spx)} ({pct_txt(c_spx)})", f"마감 {px_txt(v_spx)} ({pct_txt(c_spx)})"
                    if sox_lag >= 1.0 and (open_sox_lag or 0) >= 0.3 and c_sox < 0:
                        tail_en, tail_ko = f"semis lagged all day (SOX {pct_txt(c_sox)})", f"하루 종일 반도체 약세(SOX {pct_txt(c_sox)})"
                    elif sox_lag <= -1.0 and (open_sox_lag or 0) <= -0.3 and c_sox > 0:
                        tail_en, tail_ko = f"semis led all day (SOX {pct_txt(c_sox)})", f"하루 종일 반도체 강세(SOX {pct_txt(c_sox)})"
                    elif ndx_lag >= 0.6:
                        tail_en, tail_ko = f"Nasdaq lagged (NQ {pct_txt(c_ixic)})", f"나스닥 부진(NQ {pct_txt(c_ixic)})"
                    elif ndx_lag <= -0.6:
                        tail_en, tail_ko = f"Nasdaq led (NQ {pct_txt(c_ixic)})", f"나스닥 강세 주도(NQ {pct_txt(c_ixic)})"
                    else:
                        tail_en, tail_ko = f"sectors {ups} up / {downs} down", f"섹터 상승 {ups}·하락 {downs}"
                elif pp_spx >= 0.08:
                    # S&P 반등 — 낙폭 만회 / 상승 전환 / 상승 확대
                    if c_spx < -0.05:
                        if t >= "15:00":
                            lead_en, lead_ko = us_pick("trim_late", [
                                (f"late dip-buying trims losses ({pp_spx:+.2f}%p)", f"저가 매수 유입으로 낙폭 일부 만회({pp_spx:+.2f}%p)"),
                                (f"late rebound trims losses ({pp_spx:+.2f}%p)", f"장 막판 반등으로 낙폭 만회({pp_spx:+.2f}%p)"),
                            ])
                        else:
                            lead_en, lead_ko = us_pick("trim", [
                                (f"dip-buying trims losses ({pp_spx:+.2f}%p)", f"저가 매수로 낙폭 축소({pp_spx:+.2f}%p)"),
                                (f"bounce off lows trims losses ({pp_spx:+.2f}%p)", f"저점 반등으로 낙폭 만회({pp_spx:+.2f}%p)"),
                                (f"rebound trims losses ({pp_spx:+.2f}%p)", f"반등으로 낙폭 축소({pp_spx:+.2f}%p)"),
                            ])
                        if sox_lag >= 0.8:
                            tail_en, tail_ko = f"SOX still lags ({pct_txt(c_sox)})", f"반도체 약세 지속(SOX {pct_txt(c_sox)})"
                        elif ndx_lag >= 0.5:
                            tail_en, tail_ko = f"NQ still lags ({pct_txt(c_ixic)})", f"나스닥 상대 약세(NQ {pct_txt(c_ixic)})"
                        else:
                            tail_en = tail_ko = f"S&P {pct_txt(c_spx)}"
                    elif prev_chg.get("spx") is not None and prev_chg["spx"] < 0:
                        lead_en, lead_ko = f"turns positive · S&P {pct_txt(c_spx)} ({pp_spx:+.2f}%p)", f"상승 전환 · S&P {pct_txt(c_spx)}({pp_spx:+.2f}%p)"
                        if pp_ndx >= pp_spx + 0.10:
                            tail_en, tail_ko = f"NQ {pct_txt(c_ixic)} leads", f"나스닥({pct_txt(c_ixic)}) 주도"
                        elif pp_sox >= pp_spx + 0.10:
                            tail_en, tail_ko = f"SOX {pct_txt(c_sox)} leads", f"반도체(SOX {pct_txt(c_sox)}) 주도"
                    else:
                        lead_en, lead_ko = us_pick("rally", [
                            (f"rally extends ({pp_spx:+.2f}%p) · S&P {pct_txt(c_spx)}", f"상승 확대({pp_spx:+.2f}%p) · S&P {pct_txt(c_spx)}"),
                            (f"buyers step in ({pp_spx:+.2f}%p) · S&P {pct_txt(c_spx)}", f"매수세 유입({pp_spx:+.2f}%p) · S&P {pct_txt(c_spx)}"),
                            (f"upside extends ({pp_spx:+.2f}%p) · S&P {pct_txt(c_spx)}", f"상승폭 확대({pp_spx:+.2f}%p) · S&P {pct_txt(c_spx)}"),
                        ])
                        if pp_ndx >= pp_spx + 0.10:
                            tail_en, tail_ko = f"NQ {pct_txt(c_ixic)} leads", f"나스닥({pct_txt(c_ixic)}) 주도"
                        elif pp_sox >= pp_spx + 0.10:
                            tail_en, tail_ko = f"SOX {pct_txt(c_sox)} leads", f"반도체(SOX {pct_txt(c_sox)}) 주도"
                elif pp_sox <= -0.15 and pp_sox <= pp_spx - 0.12:
                    # 반도체가 이번 시간 하락을 주도
                    if pp_spx <= -0.08:
                        lead_en, lead_ko = us_pick("sox_drag", [
                            (f"semis drag widens (SOX {pct_txt(c_sox)}, {pp_sox:+.2f}%p)", f"반도체(SOX {pct_txt(c_sox)}) 주도로 하락 확대({pp_sox:+.2f}%p)"),
                            (f"semis selloff deepens (SOX {pct_txt(c_sox)}, {pp_sox:+.2f}%p)", f"반도체 낙폭 심화(SOX {pct_txt(c_sox)}, {pp_sox:+.2f}%p)"),
                            (f"chips weigh on index (SOX {pct_txt(c_sox)}, {pp_sox:+.2f}%p)", f"반도체 약세가 지수 압박(SOX {pct_txt(c_sox)}, {pp_sox:+.2f}%p)"),
                            (f"semis weakness deepens ({pct_txt(c_sox)}, {pp_sox:+.2f}%p)", f"반도체 낙폭 심화({pct_txt(c_sox)}) · 지수 압박"),
                            (f"semis lead slide (SOX {pct_txt(c_sox)}, {pp_sox:+.2f}%p)", f"반도체가 하락 주도(SOX {pct_txt(c_sox)}, {pp_sox:+.2f}%p)"),
                        ])
                        if pp_ndx <= pp_spx - 0.10:
                            tail_en, tail_ko = f"NQ {pct_txt(c_ixic)}", f"나스닥 {pct_txt(c_ixic)}"
                        else:
                            tail_en, tail_ko = f"S&P {pct_txt(c_spx)}", f"S&P {pct_txt(c_spx)}"
                    else:
                        lead_en, lead_ko = f"semis weakness deepens ({pct_txt(c_sox)})", f"반도체 낙폭 심화({pct_txt(c_sox)}) · 지수 압박"
                        if c_spx <= -0.15:
                            tail_en, tail_ko = f"S&P holds {pct_txt(c_spx)}", f"S&P {pct_txt(c_spx)} 유지"
                        else:
                            tail_en = tail_ko = f"S&P {pct_txt(c_spx)}"
                elif pp_ndx <= -0.12 and pp_ndx <= pp_spx - 0.05 and pp_ndx < pp_sox:
                    # 나스닥(기술주)이 이번 시간 하락을 주도
                    if pp_sox <= -0.10 and c_sox < 0:
                        lead_en, lead_ko = us_pick("tech_drag", [
                            (f"tech & semis weigh on index · NQ {pct_txt(c_ixic)}", f"나스닥({pct_txt(c_ixic)})·반도체 동반 약세"),
                            (f"tech leads slide (NQ {pct_txt(c_ixic)}, {pp_ndx:+.2f}%p)", f"나스닥({pct_txt(c_ixic)}) 주도 하락({pp_ndx:+.2f}%p)"),
                            (f"Nasdaq drags index (NQ {pct_txt(c_ixic)}, {pp_ndx:+.2f}%p)", f"나스닥 약세가 지수 압박(NQ {pct_txt(c_ixic)}, {pp_ndx:+.2f}%p)"),
                            (f"tech weakness deepens (NQ {pct_txt(c_ixic)})", f"나스닥 약세 심화(NQ {pct_txt(c_ixic)})"),
                        ])
                        if sox_lag >= 0.8:
                            tail_en, tail_ko = f"SOX {pct_txt(c_sox)}", f"반도체 {pct_txt(c_sox)}"
                        else:
                            tail_en, tail_ko = f"S&P {pct_txt(c_spx)}", f"S&P {pct_txt(c_spx)}"
                    else:
                        lead_en, lead_ko = f"Nasdaq slips to {pct_txt(c_ixic)}", f"나스닥 {pct_txt(c_ixic)}로 하락"
                        if abs(pp_sox) <= 0.05:
                            tail_en, tail_ko = f"SOX steadies ({pct_txt(c_sox)})", f"반도체 낙폭 멈춤(SOX {pct_txt(c_sox)})"
                        else:
                            tail_en, tail_ko = f"S&P {pct_txt(c_spx)}", f"S&P {pct_txt(c_spx)}"
                elif pp_spx <= -0.08:
                    # 지수 전반 하락
                    lead_en, lead_ko = us_pick("spx_drop", [
                        (f"selloff deepens · S&P {pct_txt(c_spx)} ({pp_spx:+.2f}%p)", f"하락 확대 · S&P {pct_txt(c_spx)}({pp_spx:+.2f}%p)"),
                        (f"S&P slides to {pct_txt(c_spx)} ({pp_spx:+.2f}%p)", f"S&P {pct_txt(c_spx)}로 하락({pp_spx:+.2f}%p)"),
                        (f"decline accelerates ({pp_spx:+.2f}%p) · S&P {pct_txt(c_spx)}", f"낙폭 확대({pp_spx:+.2f}%p) · S&P {pct_txt(c_spx)}"),
                        (f"sellers press · S&P {pct_txt(c_spx)} ({pp_spx:+.2f}%p)", f"매도 압력 확대 · S&P {pct_txt(c_spx)}({pp_spx:+.2f}%p)"),
                    ])
                    if sox_lag >= 0.6:
                        tail_en, tail_ko = f"SOX {pct_txt(c_sox)}", f"반도체 {pct_txt(c_sox)}"
                    elif ndx_lag >= 0.4:
                        tail_en, tail_ko = f"NQ {pct_txt(c_ixic)}", f"나스닥 {pct_txt(c_ixic)}"
                else:
                    # 완만·보합 구간 — 교차 관찰(주도 섹터 괴리·숨 고르기)
                    if pp_ndx <= -0.08 and pp_sox >= -0.03:
                        lead_en, lead_ko = f"Nasdaq slips to {pct_txt(c_ixic)}", f"나스닥 {pct_txt(c_ixic)}로 하락"
                        tail_en, tail_ko = f"SOX steadies ({pct_txt(c_sox)})", f"반도체 낙폭 멈춤(SOX {pct_txt(c_sox)})"
                    elif sox_lag >= 0.8 and c_sox < 0:
                        lead_en, lead_ko = us_pick("sox_lag", [
                            (f"semis lag persists (SOX {pct_txt(c_sox)})", f"반도체 소외 지속(SOX {pct_txt(c_sox)})"),
                            (f"semis stay heavy (SOX {pct_txt(c_sox)})", f"반도체 약세 이어짐(SOX {pct_txt(c_sox)})"),
                        ])
                        tail_en, tail_ko = f"S&P {pct_txt(c_spx)}", f"S&P {pct_txt(c_spx)}"
                    elif ndx_lag >= 0.5:
                        lead_en, lead_ko = f"Nasdaq lags (NQ {pct_txt(c_ixic)})", f"나스닥 상대 약세(NQ {pct_txt(c_ixic)})"
                        tail_en, tail_ko = f"S&P {pct_txt(c_spx)}", f"S&P {pct_txt(c_spx)}"
                    elif ndx_lag <= -0.5:
                        lead_en, lead_ko = f"Nasdaq leads (NQ {pct_txt(c_ixic)})", f"나스닥 강세 주도(NQ {pct_txt(c_ixic)})"
                        tail_en, tail_ko = f"S&P {pct_txt(c_spx)}", f"S&P {pct_txt(c_spx)}"
                    elif c_spx >= 0.15:
                        lead_en, lead_ko = f"holds gains at {pct_txt(c_spx)}", f"상승분 {pct_txt(c_spx)} 유지 · 숨 고르기"
                        tail_en, tail_ko = f"NQ {pct_txt(c_ixic)}", f"나스닥 {pct_txt(c_ixic)}"
                    else:
                        lead_en, lead_ko = f"S&P steady at {pct_txt(c_spx)}", f"S&P {pct_txt(c_spx)} 보합권"
                        tail_en, tail_ko = f"NQ {pct_txt(c_ixic)} · SOX {pct_txt(c_sox)}", f"나스닥 {pct_txt(c_ixic)} · SOX {pct_txt(c_sox)}"

                note_en = " · ".join(x for x in (lead_en, tail_en) if x)
                note_ko = " · ".join(x for x in (lead_ko, tail_ko) if x)

            if not note_en:
                note_en = f"S&P 500 {pct_txt(c_spx)} · Nasdaq {pct_txt(c_ixic)}"
                note_ko = f"S&P 500 {pct_txt(c_spx)} · 나스닥 {pct_txt(c_ixic)}"

        cells = [
            cell("SPX", st, pct_txt(c_spx), px_txt(v_spx), "confirmed", value=v_spx, chg_pct=c_spx, tier=tk),
            cell("NDX", TIER_TONE[tq], pct_txt(c_ixic), px_txt(v_ixic), "confirmed", value=v_ixic, chg_pct=c_ixic, tier=tq),
            cell("SOX", TIER_TONE[ts], pct_txt(c_sox), px_txt(v_sox), "confirmed", value=v_sox, chg_pct=c_sox, tier=ts),
        ]
        slots.append({
            "time": t, "time_kst": _t(t), "kind": kind, "status": "confirmed", "status_label": STATUS_LABEL["confirmed"],
            "state": st, "tier": tk, "state_label": tier_label(tk),
            "cells": cells, "flows": None,
            "note": L(note_en, note_ko),
            "detail": L(" · ".join(detail_en), " · ".join(detail_ko)),
            "updated": t + " ET",
        })
        prev = {"spx": v_spx, "ixic": v_ixic, "sox": v_sox}
        prev_chg = {"spx": c_spx, "ndx": c_ixic, "sox": c_sox}
        prev_chg_t = t

    # ---- 섹터 ETF · 대표 주도주 ---- (주도주 목록은 최신 스냅샷의 실시간 섹터·종목 사용)
    sectors = build_us_leaders(g_latest)

    # ---- 코멘트 (마지막 미국장 해석 + 다음 세션 관전 포인트) ----
    # 장후(마감 확정)에는 방금 마감한 세션(최신 스냅샷) 종가를 해석하고, 장전·장중에는 기준 스냅샷(ref)의
    # 전일 종가를 해석한다 — 장중 시세를 "종가"로 쓰지 않고, 장중에는 "closed" 표현을 쓰지 않는다.
    closed_review = bool(status == "closed" and have_intr)
    if closed_review:
        c_g, c_idx, c_macro = g_latest, gi_latest, gm_latest
        c_sc = build_scenario_obj("us", latest)
        l_idx = gi_latest.get("^GSPC") or {}
        l_v = (latest.get("verdicts") or {}).get("us") or {}
        l_prev = num(l_idx.get("close"))
        l_atr = num(l_idx.get("atr20"), 1.3) or 1.3
        lx = norm_band((l_v.get("spx") or {}).get("band"), l_prev, l_atr)
        if not lx.get("txt") or lx.get("txt") == "—":
            lx = make_band(num((l_v.get("spx") or {}).get("score"), 0.0) * 1.2, l_prev, l_atr)
        c_sc["tier"], c_sc["tone"], c_sc["label"], c_sc["band"] = lx["tier"], lx["tone"], tier_label(lx["tier"]), lx
        c_es_p = num((gf_latest.get("ES=F") or {}).get("chg_pct"))
        c_nq_p = num((gf_latest.get("NQ=F") or {}).get("chg_pct"))
        c_close_date = session_date
        ns_today = False
    else:
        c_g, c_idx, c_macro = g, gi, gm
        c_sc = sc
        c_es_p, c_nq_p = es_p, nq_p
        c_close_date = close_date
        ns_today = True
    c_spx = c_idx.get("^GSPC") or {}
    c_ixic = c_idx.get("^IXIC") or {}
    c_sox = c_idx.get("^SOX") or {}
    c_vix_close = num((c_macro.get("^VIX") or {}).get("close"))
    c_tnx_close = num((c_macro.get("^TNX") or {}).get("close"))

    gsec = c_g.get("sectors") or []
    by_chg = sorted([x for x in gsec if x.get("chg_pct") is not None], key=lambda x: -x["chg_pct"])
    top = by_chg[:2]
    bot = by_chg[-2:][::-1] if by_chg else []

    def sec_label(x, lang):
        nm = (SECTOR_KO if lang == "ko" else SECTOR_EN).get(x.get("ticker"), x.get("name") or x.get("ticker"))
        sp = "" if lang == "ko" else " "
        return f"{nm}{sp}({x.get('ticker')} {pct_txt(x.get('chg_pct'))})"

    spx_c, spx_cp = num(c_spx.get("close")), num(c_spx.get("chg_pct"))
    ixic_c, ixic_cp = num(c_ixic.get("close")), num(c_ixic.get("chg_pct"))
    sox_cp = num(c_sox.get("chg_pct"))
    lbl_ko, lbl_en = c_sc["label"]["ko"], c_sc["label"]["en"]
    band = c_sc["band"]
    if spx_cp is not None and spx_cp < 0:
        move_ko, move_en = "하락 마감하며", "closed lower"
    elif spx_cp is not None and spx_cp > 0:
        move_ko, move_en = "상승 마감하며", "closed higher"
    else:
        move_ko, move_en = "보합 마감하며", "closed flat"
    semis_ko = ""
    semis_en = ""
    if sox_cp is not None and ixic_cp is not None:
        if sox_cp <= ixic_cp - 0.8:
            semis_ko = " 반도체(SOX)가 지수보다 더 약했습니다."
            semis_en = " Semiconductors (SOX) lagged the index."
        elif sox_cp >= ixic_cp + 0.8:
            semis_ko = " 반도체(SOX)가 지수보다 강했습니다."
            semis_en = " Semiconductors (SOX) led the index."
    sec_ko = (f" {sec_label(top[0], 'ko')}·{sec_label(top[1], 'ko')}가 버텼고 {sec_label(bot[0], 'ko')}·{sec_label(bot[1], 'ko')}가 약했습니다." if top and bot else " 섹터 흐름은 엇갈렸습니다.")
    sec_en = (f" {sec_label(top[0], 'en')} and {sec_label(top[1], 'en')} held up, while {sec_label(bot[0], 'en')} and {sec_label(bot[1], 'en')} lagged." if top and bot else "")
    ns_ko, ns_en = ("오늘", "Today's") if ns_today else ("다음 세션", "The next-session")
    com_ko = (
        f"{date_label_kr(c_close_date)} 미국장은 S&P 500 {pct_txt(spx_cp)}({px_txt(spx_c)}), 나스닥 {pct_txt(ixic_cp)}({px_txt(ixic_c)}), "
        f"SOX {pct_txt(sox_cp)}로 {move_ko}," + sec_ko + ("" if (top and bot) else semis_ko)
        + f" {ns_ko} 08:30 ET 장전 시나리오는 '{lbl_ko}'(예상 밴드 {band['txt']})이며, 선물은 ES {pct_txt(c_es_p)}·NQ {pct_txt(c_nq_p)}, VIX {px_txt(c_vix_close)}입니다."
    )
    if closed_review:
        com_en = (
            f"On {date_label_en(c_close_date)} the S&P 500 closed at {px_txt(spx_c)} ({pct_txt(spx_cp)}), the Nasdaq at {px_txt(ixic_c)} ({pct_txt(ixic_cp)}) "
            f"and SOX {pct_txt(sox_cp)}." + (sec_en if (top and bot) else semis_en + " Sector moves were mixed.")
            + f" {ns_en} 08:30 ET pre-open scenario is '{lbl_en}' (band {band['txt']}); futures ES {pct_txt(c_es_p)}·NQ {pct_txt(c_nq_p)}, VIX {px_txt(c_vix_close)}."
        )
    else:
        # 장전·장중 — 전일(마지막 완료 세션) 리뷰 + 오늘 08:30 ET 장전 시나리오(장중엔 "closed" 표현 금지)
        com_en = (
            f"On {date_label_en(c_close_date)} the S&P 500 finished at {px_txt(spx_c)} ({pct_txt(spx_cp)}), the Nasdaq at {px_txt(ixic_c)} ({pct_txt(ixic_cp)}) "
            f"and SOX {pct_txt(sox_cp)}." + (sec_en if (top and bot) else semis_en + " Sector moves were mixed.")
            + f" {ns_en} 08:30 ET pre-open scenario is '{lbl_en}' (band {band['txt']}); futures ES {pct_txt(c_es_p)}·NQ {pct_txt(c_nq_p)}, VIX {px_txt(c_vix_close)}."
        )
    # 다음 세션 관전 포인트 (US scenario checks)
    uchecks = {}
    for c in (c_sc.get("checks") or []):
        nm = c.get("name")
        key = nm.get("ko") if isinstance(nm, dict) else str(nm or "")
        tx = c.get("text")
        uchecks[key] = {"level": c.get("level") or "", "text": (tx.get("ko") if isinstance(tx, dict) else str(tx or ""))}
    w_ko, w_en = [], []
    es_chk = uchecks.get("S&P500 선물(ES)") or {}
    if es_chk.get("level"):
        w_ko.append(f"ES {es_chk['level']} 회복"); w_en.append(f"ES {es_chk['level']}")
    y10 = uchecks.get("미 10년물 금리") or {}
    m10 = re.search(r"([\d.]+)%\s*상회.*?([\d.]+)%\s*하회", y10.get("text") or "")
    if m10:
        w_ko.append(f"미 10년물 {m10.group(1)}% 상회·{m10.group(2)}% 하회"); w_en.append(f"US 10Y {m10.group(1)}% / {m10.group(2)}%")
    elif c_tnx_close is not None:
        w_ko.append(f"미 10년물 {c_tnx_close:.3f}%"); w_en.append(f"US 10Y {c_tnx_close:.3f}%")
    vchk = uchecks.get("VIX") or {}
    mv = re.search(r"(\d+(?:\.\d+)?)\s*상회", vchk.get("text") or "")
    if mv:
        w_ko.append(f"VIX {mv.group(1)}선"); w_en.append(f"VIX {mv.group(1)}")
    if w_ko:
        com_ko += f" {'오늘 세션' if ns_today else '다음 세션'} 관전 포인트는 {', '.join(w_ko)}입니다."
        com_en += f" For {'today' if ns_today else 'the next session'}, watch {', '.join(w_en)}."
    disc = L("All figures are reference scenarios based on public market data, not investment advice.",
             "모든 수치는 공개 시세 기반 참고 시나리오이며 투자 권유가 아닙니다.")

    return {
        "key": "us",
        "tab_label": L("US Market Board", "미국 마켓보드"),
        "title": L("US Market Board — S&P 500 · Nasdaq · SOX", "미국 마켓보드 — S&P 500 · 나스닥 · SOX"),
        "session_date": session_date,
        "session_label": L(f"{date_label_en(session_date)} · US session", f"{date_label_kr(session_date)} 미국장"),
        "date_line": L(f"{date_short_en(session_date)} · {en_time12('08:30')} – {en_time12('16:00')} ET",
                        f"{date_label_kr(session_date)} · {slots[0].get('time_kst') or '22:30'} – {slots[-1].get('time_kst') or '06:00'} KST"),
        "prev_label_date": ymd_short(close_date),
        "status": status,
        "status_label": status_label,
        "cycle": "ET",
        "scenario": sc,
        "indices": indices,
        "slots": slots,
        "comment": {"title": L("Market analysis", "시장 분석 코멘트"), "body": L(com_en, com_ko), "disclaimer": disc},
        "leaders": sectors,
        "evidence": build_evidence("us"),
        "updated": hhmm_et(latest.get("fetched_at")),
    }


def build_us_leaders(g):
    grades = load_grades()
    secs = g.get("sectors") or []
    leaders = g.get("leaders") or []
    by_sec = {}
    for x in leaders:
        by_sec.setdefault(x.get("sector"), []).append(x)
    # 질문 15: 기술 → 커뮤니케이션 → 반도체 → 경기소비재 → 금융 → 산업 → 헬스 → 에너지 → 필수소비 → 유틸 → 소재 → 부동산(맨 아래)
    order = ["XLK", "XLC", "SOXX", "XLY", "XLF", "XLI", "XLV", "XLE", "XLP", "XLU", "XLB", "XLRE"]
    sec_by = {x.get("ticker"): x for x in secs}
    valid = [x for x in secs if x.get("chg_pct") is not None]
    best = max(valid, key=lambda x: x["chg_pct"])["ticker"] if valid else None
    worst = min(valid, key=lambda x: x["chg_pct"])["ticker"] if valid else None
    out = []
    for etf in order:
        x = sec_by.get(etf)
        if not x:
            continue
        le = []
        for s in by_sec.get(etf, [])[:3]:
            le.append({
                "ticker": s.get("ticker"),
                "name": L(LEADER_EN.get(s.get("ticker"), s.get("ticker")), s.get("name") or s.get("ticker")),
                "link": f"/us/{s.get('ticker')}/",
                "grade": grades.get(f"US:{s.get('ticker')}"),
                "chg_pct": s.get("chg_pct"), "rs5": s.get("rs5"), "rs20": s.get("rs20"),
                "vol_ratio": s.get("vol_ratio"), "close": s.get("close"),
            })
        chg = num(x.get("chg_pct")); rs5 = num(x.get("rs5")); rs20 = num(x.get("rs20")); vr = num(x.get("vol_ratio"))
        chips = []
        if etf == best:
            chips.append({"k": "rank", "text": L("🔥 Today's top gainer", "🔥 오늘 강세 1위")})
        if vr is not None and vr >= 1.2:
            chips.append({"k": "flow", "text": L("🔥 Inflow" if (chg or 0) > 0 else "🔥 Volume surge",
                                                  "🔥 자금 유입" if (chg or 0) > 0 else "🔥 거래 급증")})
        if rs5 is not None:
            if rs5 >= 0.3:
                chips.append({"k": "rel", "text": L(f"{rs5:+.1f}% vs S&P (5d)", f"S&P 대비 {rs5:+.1f}% 강세(5일)")})
            elif rs5 <= -0.3:
                chips.append({"k": "rel", "text": L(f"{rs5:+.1f}% vs S&P (5d)", f"S&P 대비 {rs5:+.1f}% 약세(5일)")})
        if vr is not None:
            chips.append({"k": "vol", "text": L(f"Volume {vr:.1f}×", f"거래량 {vr:.1f}배")})
        if etf == worst:
            chips.append({"k": "rank", "text": L("Today's weakest", "오늘 약세 1위")})
        out.append({
            "etf": etf,
            "name": L(SECTOR_EN.get(etf, x.get("name") or etf), SECTOR_KO.get(etf, x.get("name") or etf)),
            "link": f"/etf/us/{etf}/",
            "grade": grades.get(f"ETFUS:{etf}"),
            "chg_pct": chg, "rs5": rs5, "rs20": rs20,
            "vol_ratio": vr, "ret5": x.get("ret5"), "ret20": x.get("ret20"),
            "chips": chips,
            "leaders": le,
        })
    return {
        "kind": "us",
        "title": L("US leaders — sector ETFs & representative stocks", "미국 주도주 — 섹터 ETF · 대표 종목"),
        "cap": L("12 sector ETFs in fixed order (Tech → Communication → Semis → … → Real Estate last) · 5-day relative move vs S&P 500 · volume vs 20-day average",
                 "12개 섹터 ETF 고정 순서(기술 → 커뮤니케이션 → 반도체 → … → 부동산 맨 아래) · S&P 500 대비 5일 상대 강도 · 20일 평균 대비 거래량"),
        "sectors": out,
        "note": L("Sector ETFs link to the StockTier ETF pages (/etf/us/), representative stocks to StockTier stock pages (/us/). "
                  "Relative move = 5-day return − S&P 500 return. Volume multiple = last session volume ÷ 20-day average. "
                  "Reference data only, not a recommendation.",
                  "섹터 ETF는 스톡티어 ETF 상세(/etf/us/), 대표 종목은 종목 상세(/us/)로 연결됩니다. "
                  "상대 강도 = 5거래일 수익률 − S&P 500 수익률, 거래량 배수 = 전일 거래량 ÷ 20일 평균. 참고 데이터이며 투자 권유가 아닙니다."),
    }


# ---------------------------------------------------------------------------
# 예측 근거 (12년 백테스트 + 모델 설명)
# ---------------------------------------------------------------------------

def build_evidence(side: str) -> dict:
    rows = [
        {"k": L("S&P 500 → next-day KOSPI opening gap hit rate", "S&P 500 → 다음날 코스피 시가 갭 적중률"), "v": "74.5%",
         "n": L("r 0.57 · 12 calendar years all above 68%", "r 0.57 · 12개년 전부 68% 이상")},
        {"k": L("Nasdaq / SOX → KOSPI gap hit rate", "나스닥 · SOX → 코스피 갭 적중률"), "v": "74.2% / 71.1%",
         "n": L("Single-variable correlation r 0.58 / 0.60", "단변량 상관 r 0.58 / 0.60")},
        {"k": L("VIX change (inverse) → KOSPI gap hit rate", "VIX 변화(역방향) → 코스피 갭 적중률"), "v": "71.4%",
         "n": L("r −0.47", "r −0.47")},
        {"k": L("US overnight → KOSPI intraday (open→close) hit rate", "전날 미국 → 코스피 장중(시가→종가) 적중률"), "v": "46.9%",
         "n": L("No edge — the gap is priced at the open", "예측력 없음 — 갭은 시가에 선반영")},
        {"k": L("S&P ≤ −1% → next-day KODEX 200 intraday rebound win rate", "S&P −1% 이하 → 다음날 KODEX200 장중 반등 승률"), "v": "55.1%",
         "n": L("avg +0.17% (N=325); S&P ≤ −2%: 61.6%, +0.32% (N=99)", "평균 +0.17%(N=325) · −2% 이하 61.6%, +0.32%(N=99)")},
        {"k": L("S&P +1~2% → next-day gap-up but red candle probability", "S&P +1~2% → 다음날 갭업 후 장중 음봉 비율"), "v": "58.9%",
         "n": L("gap-up 92.9%, intraday green only 41.1% (N=324)", "갭업 92.9% · 장중 양봉 41.1%(N=324)")},
        {"k": L("Downside alert: S&P ≤ −1% & SOX ≤ −2% → KODEX 200 close win rate", "하방 경계: S&P −1% 이하 & SOX −2% 이하 → KODEX200 종가 승률"), "v": "18.1%",
         "n": L("avg −1.26% · all 12 years negative (N=204)", "평균 −1.26% · 12개년 전부 마이너스(N=204)")},
        {"k": L("US 9:30 AM ET opening gap → S&P close direction hit rate", "미국 22:30 갭 → S&P 종가 방향 적중률"), "v": "70.5%",
         "n": L("r 0.637 · gap > +0.5% continues intraday 67.3% (N=284)", "r 0.637 · 갭 +0.5% 초과 시 장중 이어짐 67.3%(N=284)")},
        {"k": L("MU → SK Hynix excess-return hit rate", "MU → SK하이닉스 초과수익 적중률"), "v": "60.0%",
         "n": L("r_ex 0.32 · 12/12 years 54–67% · gap only, not intraday", "r_ex 0.32 · 12/12년 54~67% · 갭에서만 발생")},
        {"k": L("XLE → S-Oil / SOXX → KODEX Semiconductor / XLF → KODEX Bank", "XLE → S-Oil · SOXX → KODEX 반도체 · XLF → KODEX 은행"), "v": "59.0% / 57.5% / 58.6%",
         "n": L("Excess return vs KOSPI, close-to-close · 12/12 years", "코스피 대비 초과수익(종가→종가) · 12/12년")},
    ]
    formula = L(
        "Gap estimate (Korea): gap ≈ 0.075 + 0.429 × S&P 500 − 0.187 × USD/KRW overnight (R² 33.4%; multivar R² 39.2%). "
        "When the KRX KOSPI 200 night-futures close is available it anchors the gap (85% night futures + 15% US-model gap). "
        "Scenario score = weighted average (−2 ~ +2) of night futures, US close, ES/NQ futures, semi after-hours, "
        "basis/ΔOI, prior-day flows, program trading, USD/KRW, gap estimate, defensive rotation (XLP−SPY, inverse), VIX, US 10Y. "
        "Score ≥ +0.45 → Upside tilt · ≤ −0.45 → Downside caution · otherwise Neutral · mixed. "
        "Band = gap estimate + 0.20 × score × ATR(20) ± (0.22 × ATR), path-interpolated through the session.",
        "갭 추정식(한국): gap ≈ 0.075 + 0.429 × S&P 500 − 0.187 × 원/달러 야간 변동 (R² 33.4% · 다변량 R² 39.2%). "
        "KRX 코스피200 야간선물 종가가 있으면 갭을 '야간선물 85% + 미국식 갭 15%'로 앵커합니다. "
        "시나리오 점수 = 야간선물·미국 마감·ES/NQ 선물·반도체 시간외·베이시스/ΔOI·전일 수급·프로그램 매매·원/달러·갭 예상·"
        "방어주 상대강도(XLP−SPY 역방향)·VIX·미 10년물의 가중 평균(−2 ~ +2). "
        "점수 ≥ +0.45 → 상방 우위 · ≤ −0.45 → 하방 경계 · 그 외 중립·혼조. "
        "예상 밴드 = 갭 추정 + 0.20 × 점수 × ATR(20) ± 0.22 × ATR(20), 시간대별로 시가→종가 경로를 보간합니다.")
    limits = [
        L("Backtest period: 2015-01 ~ 2026-12 (KR ≈ 2,936 sessions · US ≈ 3,015 sessions).", "백테스트 기간: 2015-01 ~ 2026-12 (한국 약 2,936거래일 · 미국 약 3,015거래일)."),
        L("Over 400 hypotheses were tested; only rules that passed N≥50, year-by-year consistency and both half-sample directions were kept.",
          "400개 이상 가설을 검정하고 표본 N≥50·연도 일관성·전·후반기 동일 방향을 통과한 규칙만 남겼습니다."),
        L("Long-run daily foreign/institution flow history is not freely available, so flow is used as a real-time context, not in the backtest.",
          "외국인·기관 일별 수급의 장기 시계열은 무료로 확보되지 않아 수급은 백테스트에 넣지 않고 실시간 맥락으로만 사용합니다."),
        L("Transaction costs, taxes and slippage are not reflected. The intraday edge is small (0.1~0.3% per day).",
          "거래비용·세금·슬리피지는 반영하지 않았습니다. 장중 알파는 하루 0.1~0.3%로 작습니다."),
        L("Past statistics do not guarantee future results. This page is a reference scenario, not investment advice.",
          "과거 통계가 미래 수익을 보장하지 않습니다. 이 페이지는 과거 통계 기반 참고 시나리오이며 투자 권유가 아닙니다."),
    ]
    if side == "us":
        rows = [rows[5], rows[7]]
        formula = L(
            "US scenario score = weighted average (−2 ~ +2) of pre-open index futures (ES/NQ), semiconductor after-hours "
            "(NVDA·MU·AVGO·SOXX), prior US session close, the Korean session close (Asia leads the US open), US sector breadth, "
            "VIX, US 10Y and USD/KRW. Score ≥ +0.45 → Bullish · ≤ −0.45 → Bearish · otherwise Neutral. "
            "Expected band = 0.20 × score × ATR(20) ± (0.22 × ATR(20)), interpolated through the session. "
            "Backtest: a US opening gap above +0.5% continues intraday 67.3% of the time (N=284); gap direction hit rate 70.5% (r 0.637).",
            "미국 시나리오 점수 = 장전 지수 선물(ES/NQ), 반도체 시간외(NVDA·MU·AVGO·SOXX), 전일 미국장 마감, 한국장 당일 마감, "
            "미국 섹터 확산도, VIX, 미 국채 10년물, 원/달러 환율의 가중 평균(−2 ~ +2). "
            "점수 ≥ +0.45 → 롱 · ≤ −0.45 → 숏 · 그 외 중립. 예상 밴드 = 0.20 × 점수 × ATR(20) ± (0.22 × ATR(20)), 장중 경로 보간. "
            "백테스트: 미국 개장 갭 +0.5% 초과 시 장중 이어짐 67.3%(N=284) · 갭 방향 적중 70.5%(r 0.637).")
    return {
        "title": L("How this scenario is built — 12-year backtest & model",
                   "예측 근거 — 12년 백테스트 & 모델 산출 근거"),
        "rows": rows,
        "formula": formula,
        "limits": limits,
    }


# ---------------------------------------------------------------------------
# 매크로 스트립 · 전체 보드
# ---------------------------------------------------------------------------

def build_macro(snaps, latest):
    """상단 매크로 스트립 — 보드별로 완전히 분리.
    US: WTI 유가 · VIX · 미 10년물 국채 / KR: 코스피200 야간선물 · 원/달러 환율.
    (KR은 지수 카드의 코스피·코스닥과 중복되지 않도록 코스닥을 빼고 2칸만 둔다.)"""
    k = latest.get("korea") or {}
    g = latest.get("global") or {}
    gm = {x.get("ticker"): x for x in (g.get("macro") or [])}
    fx = k.get("fx") or {}
    nf = k.get("night_futures") or {}
    if not nf.get("ok"):
        for s in reversed(snaps):
            x = (s.get("korea") or {}).get("night_futures") or {}
            if x.get("ok"):
                nf = x
                break

    def add(key, label, value, chg_pct=None, unit=""):
        return {"key": key, "label": label, "value": value, "unit": unit,
                "chg_pct": round(chg_pct, 2) if chg_pct is not None else None}

    us = []
    wti = gm.get("CL=F") or {}
    if wti.get("close") is not None:
        us.append(add("wti", L("WTI crude", "WTI 유가"), f"${num(wti.get('close')):,.2f}", num(wti.get("chg_pct"))))
    vix = gm.get("^VIX") or {}
    if vix.get("close") is not None:
        us.append(add("vix", L("VIX", "VIX"), f"{num(vix.get('close')):.2f}", num(vix.get("chg_pct"))))
    tnx = gm.get("^TNX") or {}
    if tnx.get("close") is not None:
        us.append(add("tnx", L("US 10Y", "미 10년물 국채"), f"{num(tnx.get('close')):.3f}%", num(tnx.get("chg_pct"))))

    kr = []
    if nf.get("ok") and nf.get("close") is not None:
        kr.append(add("night", L("KOSPI 200 night futures", "코스피200 야간선물"), f"{num(nf.get('close')):,.2f}", num(nf.get("chg_pct"))))
    else:
        kr.append(add("night", L("KOSPI 200 night futures", "코스피200 야간선물"), "—"))
    # 코스닥은 위 지수 카드에 이미 표시되므로 매크로 스트립에서는 제외한다.
    if fx.get("rate") is not None:
        kr.append(add("fx", L("USD/KRW", "원/달러 환율"), f"{num(fx.get('rate')):,.1f}", num(fx.get("chg_pct"))))
    else:
        kr.append(add("fx", L("USD/KRW", "원/달러 환율"), "—"))
    return {"us": us[:3], "kr": kr[:2]}


def build_board():
    snaps_all = load_json(os.path.join(PULSE_DIR, "snapshots.json"), {}) or {}
    snaps = snaps_all.get("snapshots") or []
    if not snaps:
        raise SystemExit("data/pulse/snapshots.json 이 비어 있습니다 — 먼저 src/pulse_fetch.py 를 실행하세요")
    snaps.sort(key=lambda x: x.get("fetched_at") or "")
    latest = snaps[-1]
    today = kdate(latest.get("fetched_at")) or dt.datetime.now(KST).date().isoformat()
    intraday_kr = load_json(os.path.join(PULSE_DIR, "intraday_kr.json"), {}) or {}
    intraday_us = load_json(os.path.join(PULSE_DIR, "intraday_us.json"), {}) or {}
    leaders = load_json(os.path.join(PULSE_DIR, "leaders_kr.json"), {}) or {}
    burst = load_json(os.path.join(PULSE_DIR, "burst_kr.json"), {}) or {}
    if (intraday_kr.get("date") or "")[:4] + "-" + (intraday_kr.get("date") or "")[4:6] + "-" + (intraday_kr.get("date") or "")[6:8] != today:
        intraday_kr = {"date": (intraday_kr.get("date") or ""), "kospi": [], "kosdaq": [], "fut": [], "kpi200": [],
                       "flow_kospi": [], "flow_kosdaq": [], "prog_kospi": [], "prog_kosdaq": []}

    now_dt = kst_dt(latest.get("fetched_at")) or dt.datetime.now(KST)
    regime = latest.get("regime") or {}
    reasons = regime.get("reasons") or []
    REASON_EN = {
        "선물·옵션 만기일": "Futures & options expiry",
        "선물·옵션 동시만기일": "Quad witching",
        "연말·연초 수급 공백": "Year-end flow gap",
        "연말·연초 수급 공백(12/26~1/5)": "Year-end flow gap",
        "배당락 전후": "Ex-dividend date",
        "FOMC 발표 전후": "Around FOMC",
        "FOMC 금리 결정 발표": "FOMC decision",
        "미 CPI 발표 전후": "Around US CPI",
        "미국 CPI 발표": "US CPI",
    }
    DETAIL_NOTE_EN = {
        "expiry": "Second Thursday of each month · roll-over flows can distort the tape",
        "yearend": "12/26–1/5 · year-end window dressing and the end of pension on-close buying distort flow signals",
        "dividend": "Around the Dec 31 dividend record date · index and dividend-related flow distortions",
        "fomc": "Volatility and rate-sensitive window around the decision",
        "cpi": "Volatility window around the release",
        "holiday": "Korean market closed",
        "holiday_next": "Last session before the holiday · position-squaring flows",
    }

    HOLIDAY_EN = {"연말 휴장": "Year-end closure", "신정": "New Year's Day", "삼일절": "Independence Movement Day",
                  "어린이날": "Children's Day", "현충일": "Memorial Day", "광복절": "Liberation Day",
                  "개천절": "National Foundation Day", "한글날": "Hangul Day", "추석": "Chuseok", "설날": "Seollal"}

    def reason_en(r):
        if r in REASON_EN:
            return REASON_EN[r]
        if r.startswith("휴장일"):
            return "Market holiday"
        if r.startswith("내일 휴장"):
            return "Holiday tomorrow"
        return ko2en_value(r)

    notes = []
    for d in regime.get("details") or []:
        nm = d.get("name") or ""
        typ = d.get("type") or ""
        ne = DETAIL_NOTE_EN.get(typ, ko2en_value(d.get("note") or ""))
        if typ in ("fomc", "cpi") and str(d.get("date") or "").startswith("2027"):
            ne += " (scheduled)"
        notes.append({"date": d.get("date") or "", "name": L(reason_en(nm), nm), "note": L(ne, d.get("note") or "")})
    if not notes:
        notes = [{"date": today, "name": L("No scheduled event note today", "오늘 일정 메모 없음"), "note": L("", "")}]
    regime_block = {
        "title": L("📌 Event note", "📌 시장 변수·일정"),
        "low_confidence": bool(regime.get("low_confidence")),
        "reasons": L(", ".join(reason_en(r) for r in reasons), ", ".join(reasons)),
        "notes": notes,
    }
    kr_b = build_kr(snaps, intraday_kr, intraday_us, leaders, burst, today)
    us_b = build_us(snaps, intraday_us, today)
    kr_b["regime"] = regime_block
    us_b["regime"] = regime_block
    try:
        from zoneinfo import ZoneInfo
        et_now = now_dt.astimezone(ZoneInfo("America/New_York"))
    except Exception:  # noqa: BLE001
        et_now = now_dt - dt.timedelta(hours=14)
    # US 톤: 'Dec 30, 2026 12:57 AM ET' (24h·ISO 표기 대신 12시간제)
    gen_et = f"{et_now.strftime('%b')} {et_now.day}, {et_now.year} {en_time12(et_now.strftime('%H:%M'))} ET"
    board = {
        "generated_at": latest.get("fetched_at"),
        "generated_kst": now_dt.strftime("%Y-%m-%d %H:%M KST"),
        "generated_et": gen_et,
        "generated_date": today,
        "macro": build_macro(snaps, latest),
        "regime": regime_block,
        "kr": kr_b,
        "us": us_b,
    }
    # EN 문자열 현지화 — %p→pp · 24h HH:MM→12h AM/PM · A~B→A to B (KO는 그대로)
    localize_board_en(board)
    return board


# ---------------------------------------------------------------------------
# 적중 아카이브 — 장전 Base 예상 밴드 vs 실제 마감 등락률 (data/pulse/history_archive.json)
# ---------------------------------------------------------------------------
ARCHIVE_PATH = os.path.join(PULSE_DIR, "history_archive.json")
ARCHIVE_MAX_SESSIONS = 120
OG_IMG_QUERY = "?v=20261230"

IDX_NAMES = {
    "KOSPI": L("KOSPI", "코스피"),
    "KOSDAQ": L("KOSDAQ", "코스닥"),
    "FUT": L("KOSPI 200 fut.", "코스피200선물"),
    "SPX": L("S&P 500", "S&P 500"),
    "NDX": L("Nasdaq", "나스닥"),
    "SOX": L("SOX", "SOX"),
}
MARKET_LABELS = {"kr": L("KOREA", "한국"), "us": L("US", "미국")}


def _parse_pct_band(txt):
    if not txt:
        return None
    m = re.findall(r"[-+]?\d+(?:\.\d+)?", str(txt))
    if len(m) >= 2:
        return float(m[0]), float(m[1])
    if len(m) == 1:
        v = float(m[0])
        return v, v
    return None


def _us_preopen_snap(snaps, session_date):
    """미국 세션(session_date, ET)의 08:30 ET 장전 기준선 스냅샷을 찾는다(ET 08:30~09:29 중 마지막).
    장중·장후에도 8:30 AM Base 행·밴드·전일 종가를 이 스냅샷으로 고정한다(장중 시세 재계산 금지 · 아카이브와 동일 원천)."""
    if not snaps or not session_date:
        return None
    try:
        from zoneinfo import ZoneInfo
        zi = ZoneInfo("America/New_York")
    except Exception:  # noqa: BLE001
        zi = None
    cands = []
    for s in snaps:
        t = kst_dt(s.get("fetched_at"))
        if t is None:
            continue
        et = t.astimezone(zi) if zi else (t - dt.timedelta(hours=14))
        if et.date().isoformat() != session_date:
            continue
        hm = et.strftime("%H:%M")
        if "08:30" <= hm < "09:30":
            cands.append((s.get("fetched_at") or "", s))
    if not cands:
        return None
    cands.sort(key=lambda x: x[0])
    return cands[-1][1]


def _us_preopen_rows(snaps, session_date, ccells):
    """08:30 ET 장전 스냅샷의 US verdict 밴드(정규화) → 아카이브 기준 밴드 3종."""
    pre = _us_preopen_snap(snaps, session_date)
    if not pre:
        return None
    vus = ((pre.get("verdicts") or {}).get("us")) or {}
    gidx = {x.get("ticker"): x for x in ((pre.get("global") or {}).get("indices") or [])}
    umeta = {"SPX": ("spx", "^GSPC", 1.3), "NDX": ("ndx", "^IXIC", 1.6), "SOX": ("sox", "^SOX", 2.5)}
    act_by_key = {c.get("key"): c.get("chg_pct") for c in (ccells or [])}
    rows = []
    for key in ("SPX", "NDX", "SOX"):
        actual = act_by_key.get(key)
        vk, tkr, datr = umeta[key]
        band_obj = (vus.get(vk) or {}).get("band")
        if actual is None or not band_obj:
            continue
        cur = gidx.get(tkr) or {}
        nb = norm_band(band_obj, num(cur.get("close")), num(cur.get("atr20"), datr) or datr)
        lo, hi = num(nb.get("lo")), num(nb.get("hi"))
        if lo is None or hi is None:
            continue
        actual = round(float(actual), 2)
        direction = nb.get("tone") or "flat"
        if direction == "up":
            dir_match = actual > 0
        elif direction == "down":
            dir_match = actual < 0
        else:
            dir_match = None
        rows.append({
            "key": key,
            "name": IDX_NAMES.get(key) or L(key, key),
            "direction": direction,
            "dir_label": nb.get("state_label") or L(direction, direction),
            "band_lo": lo, "band_hi": hi,
            "band_txt": f"{pct_txt(lo)} ~ {pct_txt(hi)}",
            "actual_pct": actual,
            "actual_txt": pct_txt(actual),
            "hit": bool((lo - 1e-9) <= actual <= (hi + 1e-9)),
            "dir_match": dir_match,
        })
    return rows or None


def derive_archive_entry(board, mk, snaps=None):
    """마감 확정된 보드에서 '장전 Base 예상 밴드 vs 실제 마감 등락률' 1세션 기록을 만든다."""
    b = board.get(mk) or {}
    slots = b.get("slots") or []
    if not slots:
        return None
    base = next((s for s in slots if s.get("status") == "base"), None)
    close = slots[-1]
    if not base or not close or close.get("status") != "confirmed":
        return None
    bcells = base.get("cells") or []
    ccells = close.get("cells") or []
    if len(bcells) < 3 or len(ccells) < 3:
        return None
    if any(c.get("status") != "confirmed" or c.get("chg_pct") is None for c in ccells):
        return None
    rows = None
    if mk == "us":
        # 미국은 장후에 다시 계산된 밴드가 아니라 그날 08:30 ET 장전 스냅샷의 기준 밴드를 쓴다
        rows = _us_preopen_rows(snaps, b.get("session_date"), ccells)
    if rows is None:
        rows = []
        for bc, cc in zip(bcells, ccells):
            band = _parse_pct_band(bc.get("box_range"))
            actual = cc.get("chg_pct")
            if band is None or actual is None:
                continue
            lo, hi = band
            actual = round(float(actual), 2)
            hit = (lo - 1e-9) <= actual <= (hi + 1e-9)
            direction = bc.get("state") or "flat"
            if direction == "up":
                dir_match = actual > 0
            elif direction == "down":
                dir_match = actual < 0
            else:
                dir_match = None
            key = bc.get("key") or cc.get("key") or ""
            rows.append({
                "key": key,
                "name": IDX_NAMES.get(key) or L(key, key),
                "direction": direction,
                "dir_label": bc.get("state_label") or L(direction, direction),
                "band_lo": lo, "band_hi": hi,
                "band_txt": f"{pct_txt(lo)} ~ {pct_txt(hi)}",
                "actual_pct": actual,
                "actual_txt": pct_txt(actual),
                "hit": bool(hit),
                "dir_match": dir_match,
            })
    if not rows:
        return None
    sd = b.get("session_date") or ""
    sc = b.get("scenario") or {}
    try:
        date_lbl = L(date_short_en(sd), date_label_kr(sd))
    except Exception:  # noqa: BLE001
        date_lbl = L(sd, sd)
    return {
        "id": f"{mk.upper()}-{sd}",
        "market": mk,
        "market_label": MARKET_LABELS.get(mk) or L(mk.upper(), mk.upper()),
        "session_date": sd,
        "date_label": date_lbl,
        "base_time": base.get("time") or "",
        "close_time": close.get("time") or "",
        "recorded_at": board.get("generated_at") or "",
        "scenario_label": sc.get("label") or L("", ""),
        "scenario_tone": sc.get("tone") or "flat",
        "indices": rows,
        "hit_count": sum(1 for r in rows if r["hit"]),
        "hit_total": len(rows),
        "dir_count": sum(1 for r in rows if r["dir_match"] is True),
        "dir_total": sum(1 for r in rows if r["dir_match"] is not None),
    }


def update_history_archive(board, snaps=None):
    """마감 확정 세션을 data/pulse/history_archive.json 에 누적(멱등)한다."""
    hist = load_json(ARCHIVE_PATH, None) or {"version": 1, "sessions": []}
    sessions = [s for s in (hist.get("sessions") or []) if isinstance(s, dict)]
    changed = False
    for mk in ("kr", "us"):
        e = derive_archive_entry(board, mk, snaps)
        if not e:
            continue
        idx = next((i for i, s in enumerate(sessions) if s.get("id") == e["id"]), None)
        if idx is None:
            sessions.append(e)
            changed = True
        else:
            old = sessions[idx]
            if (old.get("indices") != e["indices"] or old.get("hit_count") != e["hit_count"]
                    or old.get("dir_count") != e["dir_count"] or old.get("scenario_label") != e["scenario_label"]):
                e["recorded_at"] = old.get("recorded_at") or e["recorded_at"]
                sessions[idx] = e
                changed = True
    sessions.sort(key=lambda s: (s.get("session_date") or "", s.get("market") or ""))
    if len(sessions) > ARCHIVE_MAX_SESSIONS:
        sessions = sessions[-ARCHIVE_MAX_SESSIONS:]
        changed = True
    new_hist = {"version": 1, "updated_at": hist.get("updated_at") or "", "sessions": sessions}
    if changed or not hist.get("updated_at"):
        new_hist["updated_at"] = board.get("generated_at") or hist.get("updated_at") or ""
        if sessions or os.path.exists(ARCHIVE_PATH):
            with open(ARCHIVE_PATH, "w", encoding="utf-8") as f:
                json.dump(new_hist, f, ensure_ascii=False, separators=(",", ":"))
    return new_hist


ARCHIVE_SUMMARY_MIN = 20      # 이만큼 쌓이기 전에는 적중률 %를 공개하지 않고 수집 상태만 표시
ARCHIVE_RECENT_VISIBLE = 6    # 20세션 이상일 때 기본으로 보이는 최근 세션 수 (나머지는 접기/펼치기)
ARCHIVE_OLDER_MAX = 60        # 접힌 이전 세션 최대 보관 수


def _archive_stats(sessions):
    """세션 목록 → 밴드 적중률(hit_count/hit_total) · 방향 일치율(dir_count/dir_total) 통계."""
    hit_c = sum(int(s.get("hit_count") or 0) for s in sessions)
    hit_t = sum(int(s.get("hit_total") or 0) for s in sessions)
    dir_c = sum(int(s.get("dir_count") or 0) for s in sessions)
    dir_t = sum(int(s.get("dir_total") or 0) for s in sessions)
    return {
        "total": len(sessions),
        "hit_count": hit_c, "hit_total": hit_t,
        "hit_pct": round(100.0 * hit_c / hit_t, 1) if hit_t else None,
        "dir_count": dir_c, "dir_total": dir_t,
        "dir_pct": round(100.0 * dir_c / dir_t, 1) if dir_t else None,
    }


def _archive_market_pack(ss):
    """한 시장(market) 세션만으로 누적 통계·최근/이전 기록 묶음을 만든다 — 다른 시장 세션과 섞지 않는다."""
    n = len(ss)
    ready = n >= ARCHIVE_SUMMARY_MIN
    summary = {"threshold": ARCHIVE_SUMMARY_MIN, "ready": ready}
    summary.update(_archive_stats(ss))
    recent = ss[:ARCHIVE_RECENT_VISIBLE] if ready else ss[:ARCHIVE_SUMMARY_MIN]
    older = ss[ARCHIVE_RECENT_VISIBLE:ARCHIVE_RECENT_VISIBLE + ARCHIVE_OLDER_MAX] if ready else []
    return {
        "count": n,
        "summary": summary,
        "recent": recent,
        "older": older,
        "older_count": len(older),
        "sessions": recent,
    }


def archive_block(hist):
    ss = sorted(hist.get("sessions") or [],
                key=lambda s: (s.get("session_date") or "", s.get("recorded_at") or ""), reverse=True)
    n = len(ss)
    ready = n >= ARCHIVE_SUMMARY_MIN
    if ready:
        cap = L(f"{n} sessions recorded · adds automatically after each close", f"{n}회 기록 · 매일 마감 후 자동 누적")
    else:
        cap = L("Adds automatically after each close", "매일 마감 후 자동 누적")
    summary = {"threshold": ARCHIVE_SUMMARY_MIN, "ready": ready}
    summary.update(_archive_stats(ss))
    summary["by_market"] = {mk: _archive_stats([s for s in ss if str(s.get("market") or "").lower() == mk])
                            for mk in ("kr", "us")}
    # 시장별 묶음(미국·한국 + 혹시 등장하는 다른 시장) — 화면은 선택한 시장 묶음만 그린다.
    mk_keys = {"kr", "us"} | {str(s.get("market") or "").lower() for s in ss if s.get("market")}
    markets = {mk: _archive_market_pack([s for s in ss if str(s.get("market") or "").lower() == mk])
               for mk in sorted(mk_keys)}
    recent = ss[:ARCHIVE_RECENT_VISIBLE] if ready else ss[:ARCHIVE_SUMMARY_MIN]
    older = ss[ARCHIVE_RECENT_VISIBLE:ARCHIVE_RECENT_VISIBLE + ARCHIVE_OLDER_MAX] if ready else []
    return {
        "title": L("Recent close review", "최근 마감 복기"),
        "tag": "ARCHIVE",
        "cap": cap,
        "count": n,
        "note": L("Base = pre-open expected band. HIT if the close change lands inside the band; direction match compares the band direction with the sign of the close change. Past records do not guarantee future results.",
                  "기준 = 장전 예상 밴드. 마감 등락률이 밴드 안에 들면 HIT, 방향 일치는 밴드 방향과 마감 등락 부호를 비교합니다. 과거 기록이 미래 결과를 보장하지 않습니다."),
        "summary": summary,
        "recent": recent,
        "older": older,
        "older_count": len(older),
        "sessions": recent,
        "markets": markets,
    }


# ---------------------------------------------------------------------------
# 정적 HTML 프리렌더 (영어 기본 — SEO/애드센스 심사용. JS가 5개국어·탭 전환을 담당)
# ---------------------------------------------------------------------------

def esc(s):
    return html.escape(str(s if s is not None else ""))


def T(obj, lang="en"):
    if isinstance(obj, dict):
        return obj.get(lang) or obj.get("en") or ""
    return str(obj or "")


def cls_sign(v):
    if v is None:
        return "flat"
    return "up" if v > 0 else ("down" if v < 0 else "flat")


def static_cell_html(c, lang="en"):
    st = c.get("status") or "confirmed"
    state = c.get("state") or "flat"
    line3 = c.get("line3")
    box = c.get("box_range") or "—"
    l2 = c.get("line2") or "—"
    if lang != "ko":
        box, l2 = en_range(box), en_range(l2)
    return (
        f'<div class="vcell st-{st} tone-{state}">'
        f'<div class="vbadge vb-{state}"><span class="vb-l">{esc(T(c.get("state_label"), lang))}</span>'
        f'<span class="vb-r">{esc(box)}</span></div>'
        f'<div class="vnum"><div class="vnow">{esc(l2)}</div>'
        + (f'<div class="vsub">{esc(T(line3, lang))}</div>' if line3 else "")
        + "</div></div>"
    )


def static_slots_html(b, lang="en"):
    key = b["key"]
    idx_names = {"kr": ["KOSPI", "KOSDAQ", "Futures"], "us": ["S&P 500", "Nasdaq", "SOX"]}[key]
    tcol = "Time (ET)" if key == "us" else "Time (KST)"
    rows = ['<div class="vrow vhead">'
            f'<div class="vc-time">{tcol}</div>'
            f'<div class="vcells"><div class="vc-idx">{idx_names[0]}</div><div class="vc-idx">{idx_names[1]}</div><div class="vc-idx">{idx_names[2]}</div></div>'
            '<div class="vc-note">Note / result</div></div>']
    for s in b["slots"]:
        st = s.get("status") or "confirmed"
        cells = "".join(static_cell_html(c, lang) for c in (s.get("cells") or []))
        tm = s.get("time") or ""
        if lang != "ko":
            tm = en_time12(tm)
        rows.append(
            f'<div class="vrow tslot st-{st}" data-status="{st}">'
            f'<div class="vtime"><span class="vt">{esc(tm)}</span><span class="vtag tag-{st}">{esc(T(s.get("status_label"), lang))}</span></div>'
            f'<div class="vcells">{cells}</div>'
            f'<div class="vnote" title="{esc(T(s.get("detail"), lang))}">{esc(T(s.get("note"), lang))}</div>'
            f'</div>'
        )
    return "".join(rows)


def static_regime_html(regime, lang="en"):
    if not regime:
        return ""
    chips = "".join(
        f'<span class="rchip" title="{esc(T(n.get("note"), lang))}">{esc(T(n.get("name"), lang))}</span>'
        for n in regime.get("notes") or []
    )
    return f'<div class="regime-line"><span class="regime-title">{esc(T(regime.get("title"), lang))}</span>{chips}</div>'


def _static_tier_chip(lang, grade, link, cls=""):
    if lang == "ko":
        txt = f"{grade} 티어 보기 ↗" if grade else "티어 보기 ↗"
    else:
        txt = f"{grade} Tier ↗" if grade else "View tier ↗"
    g = f" g-{esc(grade)}" if grade else ""
    return f'<a class="tier-chip{g}{(" " + cls) if cls else ""}" href="{esc(link)}">{esc(txt)}</a>'


def _static_kr_section(sec, lang="en"):
    rows = []
    empty_html = '<div class="empty">No matching candidates.</div>'
    for it in sec.get("items") or []:
        badges = []
        for c in it.get("classes") or []:
            nm = {"foreign": "Foreign", "inst": "Institutions", "pension": "Pension"}[c["key"]]
            badges.append(f'<span class="bdg warn">{nm} {c["streak"]}d</span>')
        ret = it.get("ret_period")
        if sec.get("key") == "flow":
            meta = (f'Period return {pct_txt(ret)} · net buying {eok_en(it.get("net_cum_yuk"))} · '
                    f'mcap {_mcap_txt_en(it.get("mcap_eok"))}')
            badges.append(f'<span class="bdg">mcap {_mcap_txt_en(it.get("mcap_eok"))}</span>')
        else:
            meta = T(it.get("desc"), lang)
            badges.append(f'<span class="bdg">Trading value {eok_en(it.get("value_eok"))}</span>')
            badges.append(f'<span class="bdg">mcap {_mcap_txt_en(it.get("mcap_eok"))}</span>')
        rows.append(
            f'<div class="rec-row">'
            f'<div class="rec-top"><div class="rec-name"><a href="{esc(it.get("link"))}">{esc(it.get("name"))}</a>'
            f'<span>{esc(it.get("code"))}</span></div>'
            f'<div class="rec-px"><span class="{cls_sign(it.get("chg_pct"))}">{esc(pct_txt(it.get("chg_pct")))}</span></div></div>'
            f'<div class="rec-meta">{esc(meta)}</div>'
            f'<div class="rec-foot"><div class="rec-badges">{"".join(badges)}</div>'
            f'{_static_tier_chip(lang, it.get("grade"), it.get("link") or ("/kr/" + str(it.get("code")) + "/"))}</div></div>'
        )
    return (f'<div class="lsec"><div class="lsec-head"><h3>{esc(T(sec.get("title"), lang))}</h3>'
            f'<span class="cap">{esc(T(sec.get("cap"), lang))}</span></div>'
            f'<div class="rec">{"".join(rows) or empty_html}</div></div>')


def static_leaders_html(b, lang="en"):
    ld = b.get("leaders") or {}
    if ld.get("kind") == "kr":
        parts = [_static_kr_section(ld.get("flow") or {}, lang), _static_kr_section(ld.get("burst") or {}, lang)]
        notes = "".join(f'<div class="hint">{esc(T(sec.get("note"), lang))}</div>'
                        for sec in (ld.get("flow") or {}, ld.get("burst") or {}) if T(sec.get("note"), lang))
        detail = (f'<details class="fold-hint"><summary>{esc(STATIC_LBL["leaders_note_sum"])}</summary>'
                  f'<div class="fold-hint-body">{notes}</div></details>') if notes else ""
        return "".join(parts) + detail
    rows = []
    for s in ld.get("sectors") or []:
        chips = "".join(f'<span class="chipk k-{esc(c.get("k"))}">{esc(T(c.get("text"), lang))}</span>'
                        for c in s.get("chips") or [])
        le = []
        for x in s.get("leaders") or []:
            le.append(
                f'<span class="slead-item"><a href="{esc(x.get("link"))}">{esc(x.get("ticker"))}</a> '
                f'<span class="{cls_sign(x.get("chg_pct"))}">{esc(pct_txt(x.get("chg_pct")))}</span> '
                f'{_static_tier_chip(lang, x.get("grade"), x.get("link") or ("/us/" + str(x.get("ticker")) + "/"), "sm")}</span>'
            )
        rows.append(
            f'<div class="srow">'
            f'<div class="srow-top"><a class="setf" href="{esc(s.get("link"))}">{esc(s.get("etf"))}</a>'
            f'<span class="snm">{esc(T(s.get("name"), lang))}</span>'
            f'<span class="schg {cls_sign(s.get("chg_pct"))}">{esc(pct_txt(s.get("chg_pct")))}</span>'
            f'{_static_tier_chip(lang, s.get("grade"), s.get("link") or ("/etf/us/" + str(s.get("etf")) + "/"), "sm")}</div>'
            f'<div class="schips">{chips}</div>'
            f'<div class="slead">{" ".join(le) or "—"}</div></div>'
        )
    return (f'<div class="card-head"><h2>📊 {esc(T(ld.get("title"), lang))}</h2>'
            f'<span class="cap">{esc(T(ld.get("cap"), lang))}</span></div>'
            f'<div class="slist">{"".join(rows)}</div>'
            + (f'<details class="fold-hint"><summary>{esc(STATIC_LBL["leaders_note_sum"])}</summary>'
               f'<div class="fold-hint-body"><div class="hint">{esc(T(ld.get("note"), lang))}</div></div></details>'
               if T(ld.get("note"), lang) else ""))


def static_evidence_html(b, lang="en"):
    ev = b.get("evidence") or {}
    rows = "".join(
        f'<div class="evrow"><div class="ev-k">{esc(T(r["k"], lang))}</div><div class="ev-v">{esc(r["v"])}</div>'
        f'<div class="ev-n">{esc(T(r["n"], lang))}</div></div>' for r in ev.get("rows") or []
    )
    lim = "".join(f"<li>{esc(T(x, lang))}</li>" for x in ev.get("limits") or [])
    return (
        f'<details class="card evidence-card" id="evidence-{b["key"]}">'
        f'<summary><span>📐 {esc(T(ev.get("title"), lang))}</span><span class="cap">2015–2026 · 12-year backtest</span></summary>'
        f'<div class="evrows">{rows}</div>'
        f'<div class="dcard" style="margin-top:10px"><h3>Model</h3><p class="hint">{esc(T(ev.get("formula"), lang))}</p></div>'
        f'<div class="dcard" style="margin-top:10px"><h3>Limitations</h3><ul class="lims">{lim}</ul></div>'
        f'</details>'
    )


def static_comment_html(b, lang="en"):
    cm = b.get("comment") or {}
    upd = b.get("updated") or ""
    if lang != "ko":
        upd = en_time12(upd)
    return (
        f'<section class="card comment-card"><div class="card-head">'
        f'<h2>🧭 {esc(T(cm.get("title"), lang))}</h2>'
        f'<span class="cap">Updated {esc(upd)} {esc(b.get("cycle") or "")}</span></div>'
        f'<p class="comment-body">{esc(T(cm.get("body"), lang))}</p>'
        f'<p class="disc-line">{esc(T(cm.get("disclaimer"), lang))}</p></section>'
    )


STATIC_CAP = {
    "kr": "6:30 AM pre-open base → hourly → 3:30 PM close (KST)",
    "us": "8:30 AM ET pre-open → 9:30 AM open → hourly → 4:00 PM ET close",
}
STATIC_FOOT = ("Base = pre-open scenario band · Confirmed = actual change · Scheduled = pending. "
               "Band widths scale with 20-day realized volatility.")


STATIC_LBL = {"leaders_note_sum": "How to read these numbers"}


def static_panel_html(b, lang="en", macro_html=""):
    key = b["key"]
    return (
        f'<section class="tab-panel" id="tab-{key}" data-board="{key}" role="tabpanel"{" hidden" if key != "us" else ""}>'
        f'<section class="card verdict-card board-card">'
        f'<div class="card-head"><h2>{esc(T(b.get("title"), lang))}</h2><span class="cap">{esc(STATIC_CAP[key])}</span></div>'
        f'{static_regime_html(b.get("regime"), lang)}'
        + (f'<div class="board-date"><span class="bd-ico" aria-hidden="true">📅</span><span>{esc(T(b.get("date_line"), lang))}</span></div>'
           if T(b.get("date_line"), lang) else "")
        + f'<div class="vtbl">{static_slots_html(b, lang)}</div>'
        f'<p class="hint board-foot">{esc(STATIC_FOOT)}</p>'
        f'</section>'
        + (f'<div class="macro-strip" data-board="{key}" aria-label="Macro indicators">{macro_html}</div>' if macro_html else "")
        + f'{static_comment_html(b, lang)}'
        f'<section class="card leaders-card">{static_leaders_html(b, lang)}</section>'
        f'<a class="cta-banner" href="/" rel="noopener">🔍 Curious where your watchlist stocks rank today? → Open StockTier Global Tier Board ↗</a>'
        f'{static_evidence_html(b, lang)}'
        f'</section>'
    )


def static_idx_cards_html(board, lang="en", key="us"):
    """오늘 세션 현재 지수 3칸 카드 — 최신 확정 슬롯(또는 마감 종가) 기준. 홈 지수 카드와 같은 라이트 카드 톤."""
    b = board.get(key) or {}
    out = []
    for r in index_card_rows(b):
        lab = (IDX_CARD_LABELS.get(r["key"]) or {}).get(lang) or (IDX_CARD_LABELS.get(r["key"]) or {}).get("en") or r["key"]
        st = (IDX_CARD_STATE.get(r["kind"]) or {}).get(lang, "")
        v = "—" if r["val"] is None else f"{float(r['val']):,.2f}"
        ch = r["chg"]
        cls = cls_sign(ch)
        arrow = "▲" if (ch is not None and ch > 0) else ("▼" if (ch is not None and ch < 0) else "")
        chg_txt = pct_txt(ch)
        out.append(
            f'<div class="idx-card">'
            f'<div class="idx-top"><span class="idx-name">{esc(lab)}</span><span class="idx-state">{esc(st)}</span></div>'
            f'<div class="idx-val">{esc(v)}</div>'
            f'<div class="idx-chg {cls}">{arrow} {esc(chg_txt)}</div></div>')
    return "".join(out)


def static_macro_html(board, lang="en", key="us"):
    out = []
    for m in ((board.get("macro") or {}).get(key) or []):
        cp = m.get("chg_pct")
        out.append(
            f'<div class="m-item"><span class="m-k">{esc(T(m.get("label"), lang))}</span>'
            f'<span class="m-v">{esc(m.get("value") or "—")}'
            + (f'<span class="m-c {cls_sign(cp)}">{esc(pct_txt(cp))}</span>' if cp is not None else "")
            + '</span></div>'
        )
    return "".join(out)


def _arc_pct_txt(v):
    return ("%.1f%%" % float(v)) if v is not None else "—"


def _arc_sess_html(s, lang="en"):
    rows = []
    for r in s.get("indices") or []:
        hit_cls = "hit" if r.get("hit") else "miss"
        hit_txt = "HIT" if r.get("hit") else "MISS"
        dm = r.get("dir_match")
        if dm is True:
            dcls, dtxt = "ok", "✓"
        elif dm is False:
            dcls, dtxt = "no", "✗"
        else:
            dcls, dtxt = "na", "—"
        rows.append(
            f'<div class="arc-row"><span class="arc-name">{esc(T(r.get("name"), lang))}</span>'
            f'<span class="arc-band">{esc(r.get("band_txt") or "—")}</span>'
            f'<span class="arc-act {cls_sign(r.get("actual_pct"))}">{esc(r.get("actual_txt") or "—")}</span>'
            f'<span class="arc-badge {hit_cls}">{hit_txt}</span>'
            f'<span class="arc-dir {dcls}"> {dtxt}</span></div>')
    dir_txt = f" · Dir {s.get('dir_count')}/{s.get('dir_total')}" if s.get("dir_total") else ""
    return (f'<div class="arc-sess"><div class="arc-top">'
            f'<span class="arc-mk">{esc(T(s.get("market_label"), lang))}</span>'
            f'<span class="arc-date">{esc(T(s.get("date_label"), lang))} · Base {esc(s.get("base_time") or "")}</span>'
            f'<span class="arc-sum"><b>HIT {s.get("hit_count", 0)}/{s.get("hit_total", 0)}</b>{esc(dir_txt)}</span>'
            f'</div>{"".join(rows)}</div>')


ARC_MK_EN = {"us": "US", "kr": "KR"}


def _static_arc_summary_html(sm, mk_label="US"):
    """20세션 이상 — 선택한 시장(미국 또는 한국) 세션만으로 계산한 누적 요약 바(영어 프리렌더)."""
    def cell(st, kp, kc, kt):
        return (f'<span class="arc-sum-cell"><b>{_arc_pct_txt(st.get(kp))}</b>'
                f'<i>{int(st.get(kc) or 0)}/{int(st.get(kt) or 0)}</i></span>')
    body = (f'<div class="arc-sum-row"><span class="arc-sum-rl">{esc(mk_label)}</span>'
            + cell(sm, "hit_pct", "hit_count", "hit_total") + cell(sm, "dir_pct", "dir_count", "dir_total") + '</div>')
    return ('<div class="arc-summary">'
            f'<div class="arc-sum-top"><span class="arc-sum-title">{esc(mk_label)} cumulative record</span>'
            f'<span class="arc-sum-total"><b>{int(sm.get("total") or 0)}</b> sessions</span></div>'
            '<div class="arc-sum-grid">'
            '<div class="arc-sum-row arc-sum-head"><span class="arc-sum-rl"></span><span>Band hit rate</span><span>Direction match</span></div>'
            f'{body}</div></div>')


def static_archive_html(board, lang="en", market="us"):
    """영어 정적 프리렌더(EN = 미국 보드) — 선택한 시장(market)의 세션만 표시하고 그 시장만으로 집계한다."""
    arc = board.get("archive") or {}
    mk = str(market or "us").lower()
    pack = (arc.get("markets") or {}).get(mk)
    if not pack:
        # 구버전 데이터 호환 — 세션 목록에서 해당 시장만 걸러 만든다
        allss = list(arc.get("recent") or arc.get("sessions") or []) + list(arc.get("older") or [])
        mine = [s for s in allss if str(s.get("market") or "").lower() == mk]
        thr0 = int((arc.get("summary") or {}).get("threshold") or ARCHIVE_SUMMARY_MIN)
        if mine:
            pack = _archive_market_pack(mine)
        else:
            pack = {"count": 0, "summary": {"threshold": thr0, "ready": False, "total": 0}, "recent": [], "older": []}
    sm = pack.get("summary") or {}
    recent = pack.get("recent") or []
    older = pack.get("older") or []
    total = int(pack.get("count") or 0)
    ready = bool(sm.get("ready"))
    thr = int(sm.get("threshold") or ARCHIVE_SUMMARY_MIN)
    mk_label = ARC_MK_EN.get(mk) or mk.upper()
    cap_txt = (f"{total} sessions recorded · adds automatically after each close" if ready
               else "Adds automatically after each close")
    head = (f'<div class="card-head"><h2>🗂️ {esc(T(arc.get("title"), lang))}'
            f'<span class="arc-tag">ARCHIVE</span><span class="arc-mkt">{esc(mk_label)}</span></h2>'
            f'<span class="cap">{esc(cap_txt)}</span></div>')
    if ready:
        top_html = _static_arc_summary_html(sm, mk_label)
    else:
        top_html = (f'<div class="arc-collect" role="status"><span class="arc-collect-ico" aria-hidden="true">⏳</span>'
                    f'<span>Collecting {esc(mk_label)} track record ({total}/{thr} sessions)</span></div>')
    if recent:
        recent_html = "".join(_arc_sess_html(s, lang) for s in recent)
    else:
        recent_html = (f'<div class="arc-empty">No completed {esc(mk_label)} sessions yet — '
                       'the first one is added automatically after the close.</div>')
    older_html = ""
    if ready and older:
        older_html = ('<details class="arc-older"><summary class="arc-older-btn">'
                      f'<span class="ao-open">Show older sessions ({len(older)})</span>'
                      '<span class="ao-close">Hide older sessions</span>'
                      '<span class="ao-caret" aria-hidden="true">▾</span></summary>'
                      f'<div class="arc-list arc-older-list">{"".join(_arc_sess_html(s, lang) for s in older)}</div></details>')
    note = f'<p class="hint arc-note">{esc(T(arc.get("note"), lang))}</p>' if T(arc.get("note"), lang) else ""
    return (f'<section class="card archive-card" id="archiveSection" aria-label="{esc(T(arc.get("title"), lang))}">'
            f'{head}{top_html}<div class="arc-list">{recent_html}</div>{older_html}{note}</section>')


IDX_CARD_LABELS = {
    "SPX": {"ko": "S&P 500", "en": "S&P 500", "ja": "S&P 500", "zh": "S&P 500", "id": "S&P 500"},
    "NDX": {"ko": "나스닥", "en": "Nasdaq", "ja": "ナスダック", "zh": "纳斯达克", "id": "Nasdaq"},
    "SOX": {"ko": "SOX", "en": "SOX", "ja": "SOX", "zh": "SOX", "id": "SOX"},
    "KOSPI": {"ko": "코스피", "en": "KOSPI", "ja": "KOSPI", "zh": "KOSPI", "id": "KOSPI"},
    "KOSDAQ": {"ko": "코스닥", "en": "KOSDAQ", "ja": "KOSDAQ", "zh": "KOSDAQ", "id": "KOSDAQ"},
    "FUT": {"ko": "K200 선물", "en": "KOSPI 200 fut.", "ja": "K200先物", "zh": "K200期货", "id": "K200 futures"},
}
IDX_CARD_STATE = {
    "close": {"ko": "마감", "en": "Close", "ja": "大引け", "zh": "收盘", "id": "Tutup"},
    "intra": {"ko": "장중", "en": "Intraday", "ja": "取引中", "zh": "盘中", "id": "Intraday"},
    "prev": {"ko": "전일 종가", "en": "Prev close", "ja": "前日終値", "zh": "前收盘", "id": "Penutupan sblm"},
}


def index_card_rows(b):
    """보드 지수 3개의 현재값 — 각 지수의 최신 'confirmed' 슬롯 셀(마감 포함)을 먼저 쓰고,
    없으면 indices[].now, 그것도 없으면 prev_close(전일 종가)로 폴백한다."""
    rows = []
    for ix in b.get("indices") or []:
        key = ix.get("key")
        val = chg = None
        kind = ""
        for sl in reversed(b.get("slots") or []):
            if sl.get("status") != "confirmed":
                continue
            c = next((x for x in (sl.get("cells") or []) if x.get("key") == key), None)
            if c and c.get("status") == "confirmed" and c.get("value") is not None:
                val, chg = c.get("value"), c.get("chg_pct")
                kind = "close" if sl.get("kind") == "close" else "intra"
                break
        if val is None:
            now = ix.get("now") or {}
            if isinstance(now, dict) and now.get("value") is not None:
                val, chg, kind = now.get("value"), now.get("chg_pct"), "intra"
            else:
                val, chg, kind = ix.get("prev_close"), ix.get("chg_pct"), "prev"
        rows.append({"key": key, "val": val, "chg": chg, "kind": kind})
    return rows


def render_html(board):
    us = board["us"]
    title = "Market Pulse — Korea · US Pre-Market Scenario Board (Hourly Tracking) | StockTier Global"
    desc = ("StockTier Market Pulse: Korea and US pre-market scenario boards for KOSPI · KOSDAQ · KOSPI 200 futures and "
            "S&P 500 · Nasdaq · SOX. Macro strip, an hourly tracking board from pre-open to the close, a market analysis note, "
            "flow and sector leaders, a close-vs-expected archive, and the 12-year backtest behind the model — alongside the "
            "StockTier Global tier board covering 643 stocks across 10 markets and 535 ETFs across nine markets. "
            "Reference scenario based on past statistics — not investment advice.")
    html_doc = f"""<!DOCTYPE html>
<html lang="en" data-lang="en" data-theme="light" data-theme-default="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#F5F2EB">
<script>(function(){{try{{var t=localStorage.getItem('stg_theme');var d=document.documentElement.getAttribute('data-theme-default')||'light';document.documentElement.setAttribute('data-theme',(t==='light'||t==='dark')?t:d);}}catch(e){{}}}})();</script>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', '{GA4_ID}');
</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE_CLIENT}" crossorigin="anonymous"></script>
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{PULSE_URL}">
<link rel="alternate" hreflang="en" href="{PULSE_URL}">
<link rel="alternate" hreflang="ko" href="{PULSE_URL}?lang=ko">
<link rel="alternate" hreflang="x-default" href="{PULSE_URL}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="StockTier Global">
<meta property="og:title" content="Market Pulse — Korea · US Pre-Market Scenario Board">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{PULSE_URL}">
<meta property="og:image" content="https://stocktierglobal.com/og-cover.png{OG_IMG_QUERY}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="StockTier Market Pulse — Korea · US pre-market scenario board">
<meta property="og:locale" content="en_US">
<meta property="og:locale:alternate" content="ko_KR">
<meta property="og:locale:alternate" content="ja_JP">
<meta property="og:locale:alternate" content="zh_CN">
<meta property="og:locale:alternate" content="id_ID">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@Stocktierglobal">
<meta name="twitter:title" content="Market Pulse — Korea · US Pre-Market Scenario Board">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="https://stocktierglobal.com/og-cover.png{OG_IMG_QUERY}">
<meta name="twitter:image:alt" content="StockTier Market Pulse — Korea · US pre-market scenario board">
<link rel="icon" href="/favicon.ico?v=2" sizes="any">
<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png?v=2">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png?v=2">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png?v=2">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png?v=2">
<link rel="manifest" href="/manifest.webmanifest?v=2">
<link rel="stylesheet" href="/pulse/pulse.css?v=8">
<link rel="stylesheet" href="/assets/nav-drawer.css">
<script defer src="/pulse/pulse.js?v=9"></script>
<script src="/assets/nav-drawer.js" data-root="/" data-surface="pulse" defer></script>
<script type="application/ld+json">{{\"@context\":\"https://schema.org\",\"@type\":\"WebPage\",\"name\":\"StockTier Market Pulse\",\"url\":\"{PULSE_URL}\",\"description\":{json.dumps(desc)},\"isPartOf\":{{\"@type\":\"WebSite\",\"name\":\"StockTier Global\",\"url\":\"https://stocktierglobal.com/\"}}}}</script>
</head>
<body>
<div class="app">
<header class="top">
  <div class="top-row">
    <a class="brand" href="/pulse/" aria-label="StockTier Market Pulse">
      <span class="brand-mark has-logo" aria-hidden="true"><img src="/logo.png" alt="" width="34" height="34" decoding="async"></span>
      <span class="brand-text"><span class="wordmark"><span class="wm-main">STOCKTIER</span><span class="wm-global">PULSE</span></span><span class="site">stocktierglobal.com/pulse</span></span>
    </a>
    <div class="lang-switch" role="group" aria-label="Language"><button type="button" data-set-lang="en" aria-pressed="true" aria-label="English">EN</button><button type="button" data-set-lang="ko" aria-pressed="false" aria-label="한국어">KO</button><details class="lang-more"><summary class="lang-more-btn" aria-haspopup="true" aria-label="More languages" title="More languages"><span class="lm-code" aria-hidden="true">JA</span><span class="lm-caret" aria-hidden="true">▾</span></summary><div class="lang-more-menu" role="group" aria-label="More languages"><button type="button" data-set-lang="ja" aria-pressed="false" aria-label="日本語"><span class="lm-abbr">JA</span><span class="lm-name">日本語</span></button><button type="button" data-set-lang="zh" aria-pressed="false" aria-label="简体中文"><span class="lm-abbr">ZH</span><span class="lm-name">简体中文</span></button><button type="button" data-set-lang="id" aria-pressed="false" aria-label="Bahasa Indonesia"><span class="lm-abbr">ID</span><span class="lm-name">Bahasa Indonesia</span></button></div></details></div>
    <button class="theme-toggle" id="themeToggle" type="button" data-theme-toggle aria-label="Switch theme" title="Switch theme"><span class="tt-ico" aria-hidden="true">☀️</span></button>
  </div>
  <nav class="main-nav" aria-label="Site menu">
    <a href="/pulse/" aria-current="page"><span class="ni" aria-hidden="true">📡</span><span data-i18n="nav_pulse">Market Pulse</span></a>
    <a href="/"><span class="ni" aria-hidden="true">📊</span><span data-i18n="nav_board">Tier Board</span></a>
    <a href="/etf/"><span class="ni" aria-hidden="true">🔁</span><span data-i18n="nav_etf">ETF Tiers</span></a>
    <details class="nav-more">
      <summary class="nav-more-btn" aria-haspopup="true"><span data-i18n="nav_more">More</span> <span class="nm-caret" aria-hidden="true">▾</span></summary>
      <div class="nav-more-menu">
        <a href="/track-record/"><span data-i18n="nav_tr">Track Record</span></a>
        <a href="/compare/"><span data-i18n="nav_compare">Stock vs Stock</span></a>
        <a href="/methodology/"><span data-i18n="nav_method">Methodology</span></a>
        <a href="/guides/"><span data-i18n="nav_guides">Guides</span></a>
        <a href="/about/"><span data-i18n="nav_about">About</span></a>
        <a href="/contact/"><span data-i18n="nav_contact">Contact</span></a>
        <a href="/charttier/"><span data-i18n="nav_charttier">🎮 ChartTier</span></a>
      </div>
    </details>
  </nav>
</header>

<div class="pulse-top">
  <div class="pulse-tabs" role="tablist" aria-label="Market board" hidden>
    <button class="seg-btn" type="button" role="tab" id="tabbtn-us" data-tab="us" aria-selected="true"><span data-i18n="tab_us">US Market Board</span></button>
  </div>
  <div class="pulse-top-row">
    <div class="pulse-meta"><span class="dot-live" aria-hidden="true"></span><span data-i18n="updated">Updated</span> <strong id="updAt">{esc(board.get("generated_et"))}</strong> · <strong id="metaSession">{esc(us["session_label"]["en"])}</strong></div>
    <button class="png-save-btn" id="pulsePngBtn" type="button" aria-label="Save PNG"><span class="png-ico" aria-hidden="true">📷</span><span data-i18n="png_save">Save PNG</span></button>
  </div>
</div>

<div class="idx-cards" id="idxCards" data-board="us" aria-label="Market indices">{static_idx_cards_html(board, "en", "us")}</div>

<main id="boardRoot">
{static_panel_html(us, "en", static_macro_html(board, "en", "us"))}
</main>

{static_archive_html(board, "en")}

<section class="card nl-card" aria-label="StockTier Daily newsletter">
  <div class="nl-eyebrow"><span data-i18n="nl_eyebrow">STOCKTIER DAILY</span></div>
  <h2 class="nl-title"><span data-i18n="nl_title">Pre-market scenarios in your inbox every morning</span></h2>
  <p class="nl-desc"><span data-i18n="nl_desc">Free daily digest of tier upgrades, downgrades and the pre-market board.</span></p>
  <form class="nl-form" action="https://buttondown.com/api/emails/embed-subscribe/stocktierdaily" method="post" target="popupwindow">
    <input type="email" name="email" required placeholder="Email address" aria-label="Email" autocomplete="email">
    <input type="hidden" value="1" name="embed">
    <button type="submit"><span data-i18n="nl_btn">Subscribe free</span></button>
  </form>
  <p class="nl-note"><span data-i18n="nl_note">Delivered via Buttondown. Unsubscribe at any time.</span></p>
</section>

<div class="rules">
  <p class="disc-core" data-i18n="disc_core">This board transparently computes market scenarios strictly from our defined macro, overnight futures, and capital-flow criteria for reference only. No directional accuracy or return is guaranteed, and all investment decisions remain solely with the user.</p>
  <p><span data-i18n="rule_main">All scenarios, ranges and figures on this page are quantitative references built from public market data and past statistics. They are not trading recommendations or investment advice, and past results do not guarantee future returns.</span></p>
  <p><strong data-i18n="rule_warn">Investment caution</strong>: <span data-i18n="rule_warn2">Markets can move against any scenario. Decisions and their consequences are the investor's own.</span></p>
  <p class="rules-src"><span data-i18n="rule_src">Data: Naver Finance (indices · investor flows · program trading · FX · intraday series) · KRX Information Data System (KOSPI 200 night futures MDCSTAT12701 · investor net-buy rankings MDCSTAT02401) · Yahoo Finance (US indices · futures · macro · sector ETFs · stocks) · CNBC (US after-hours quotes). The 12-year (2015–2026) macro and flow backtest feeds the scenario score and expected band.</span></p>
</div>

<footer class="foot">
  <nav class="foot-nav" aria-label="Site links">
    <a href="/pulse/"><span data-i18n="foot_pulse">Market Pulse</span></a><span class="fn-dot" aria-hidden="true">·</span><a href="/"><span data-i18n="foot_board">Tier Board</span></a><span class="fn-dot" aria-hidden="true">·</span><a href="/etf/"><span data-i18n="foot_etf">ETF Tiers</span></a><span class="fn-dot" aria-hidden="true">·</span><a href="/track-record/"><span data-i18n="foot_tr">Track Record</span></a><span class="fn-dot" aria-hidden="true">·</span><a href="/compare/"><span data-i18n="foot_compare">Compare</span></a><span class="fn-dot" aria-hidden="true">·</span><a href="/methodology/"><span data-i18n="foot_method">Methodology</span></a><span class="fn-dot" aria-hidden="true">·</span><a href="/about/"><span data-i18n="foot_about">About</span></a><span class="fn-dot" aria-hidden="true">·</span><a href="/contact/"><span data-i18n="foot_contact">Contact</span></a><span class="fn-dot" aria-hidden="true">·</span><a href="/privacy/"><span data-i18n="foot_privacy">Privacy</span></a><span class="fn-dot" aria-hidden="true">·</span><a href="/terms/"><span data-i18n="foot_terms">Terms</span></a><span class="fn-dot" aria-hidden="true">·</span><a href="/disclaimer/"><span data-i18n="foot_disclaimer">Disclaimer</span></a><span class="fn-dot" aria-hidden="true">·</span><a href="https://x.com/Stocktierglobal" target="_blank" rel="noopener noreferrer">𝕏 @Stocktierglobal</a>
  </nav>
  <p class="pv" id="pulseVisitors" hidden></p>
  <p class="disclaimer">© 2026 StockTier Global · Market Pulse · stocktierglobal.com/pulse/</p>
</footer>
</div>
</body>
</html>
"""
    return html_doc


KR_HOLIDAYS = {
    "2026-01-01", "2026-03-01", "2026-03-02", "2026-05-05", "2026-05-24", "2026-06-03", "2026-06-06",
    "2026-08-15", "2026-08-17", "2026-09-24", "2026-09-25", "2026-09-26", "2026-10-03", "2026-10-05",
    "2026-10-09", "2026-12-25", "2026-12-31", "2027-01-01",
}


def kr_trading_day(datestr: str, latest: dict) -> bool:
    """오늘이 한국 증시 거래일인지 — 주말·공휴일이면 False (KR 보드는 직전 거래일 보드 유지)."""
    try:
        d = dt.date.fromisoformat(datestr)
    except Exception:  # noqa: BLE001
        return True
    if d.weekday() >= 5 or datestr in KR_HOLIDAYS:
        return False
    td = str((latest.get("korea") or {}).get("trade_date") or "")
    td_iso = f"{td[:4]}-{td[4:6]}-{td[6:8]}" if len(td) == 8 else ""
    hm = (kst_dt(latest.get("fetched_at")) or dt.datetime.now(KST)).strftime("%H:%M")
    if hm >= "09:00" and td_iso and td_iso != datestr:
        return False
    return True


def main() -> int:
    board = build_board()
    latest = (load_json(os.path.join(PULSE_DIR, "snapshots.json"), {}) or {}).get("snapshots") or []
    latest = latest[-1] if latest else {}
    prev_board = load_json(OUT_JSON)
    if not kr_trading_day(board["generated_date"], latest):
        if isinstance(prev_board, dict) and (prev_board.get("kr") or {}).get("session_date") != board["generated_date"]:
            board["kr"] = prev_board["kr"]
            print(f"[pulse_build] 한국 휴장일({board['generated_date']}) — KR 보드는 직전 거래일({board['kr'].get('session_date')}) 보드를 유지합니다")
    # 마감 확정 세션은 적중 아카이브에 누적(멱등) — 보드 데이터에 archive 블록으로 첨부
    snaps_list = (load_json(os.path.join(PULSE_DIR, "snapshots.json"), {}) or {}).get("snapshots") or []
    hist = update_history_archive(board, snaps_list)
    board["archive"] = archive_block(hist)
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    os.makedirs(os.path.dirname(OUT_HTML), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(board, f, ensure_ascii=False, separators=(",", ":"))
    doc = render_html(board)
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(doc)
    kr, us = board["kr"], board["us"]
    print(f"[pulse_build] {board['generated_kst']} ({board['generated_et']}) · /pulse/ {len(doc) / 1024:.1f} KB · pulse_latest.json {os.path.getsize(OUT_JSON) / 1024:.1f} KB")
    lk = kr.get("leaders") or {}
    print(f"  KR: {kr['scenario']['label']['ko']} ({kr['scenario']['score']:+.2f}) · slots {len(kr['slots'])} "
          f"(confirmed {sum(1 for s in kr['slots'] if s['status'] == 'confirmed')}) · "
          f"flow {len((lk.get('flow') or {}).get('items') or [])} · burst {len((lk.get('burst') or {}).get('items') or [])}")
    print(f"  US: {us['scenario']['label']['ko']} ({us['scenario']['score']:+.2f}) · slots {len(us['slots'])} "
          f"(confirmed {sum(1 for s in us['slots'] if s['status'] == 'confirmed')}) · sectors {len(us['leaders']['sectors'])}")
    arc = board.get("archive") or {}
    print(f"  Archive: {arc.get('count', 0)} session(s) · {', '.join(s.get('id', '') for s in (arc.get('sessions') or [])[:4])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
