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
# 미국: 09:00 ET 장전 기준선(선물) → 09:30 개장 → 10:30 · 12:00 · 14:00 → 16:00 마감
US_SLOTS = [("09:00", "pre"), ("09:30", "open"), ("10:30", "intra"), ("12:00", "intra"),
            ("14:00", "intra"), ("16:00", "close")]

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
TIER_EN = {"strong_long": "Strong Long", "long": "Long", "mild_long": "Mild Long", "neutral": "Neutral",
           "mild_short": "Mild Short", "short": "Short", "strong_short": "Strong Short"}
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


def build_kr(snaps, intraday_kr, intraday_us, leaders, today):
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
    # 장전 스냅샷의 trade_date(전일)가 곧 직전 거래일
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

    # ---- 지수 카드 (전일 종가 → 장전 예상 범위 → 현재) ----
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

    def state_of(score):
        return tone_from_score(score)

    # 장전(기준) 행
    def fc_state(key_verdict):
        return NB[key_verdict]["tone"]

    pre_cells = []
    for _key, _kk, _prev in (("KOSPI", "kospi", prev_k), ("KOSDAQ", "kosdaq", prev_q), ("FUT", "fut", prev_f)):
        _nb = NB[_kk]
        pre_cells.append(cell(_key, _nb["tone"], _nb["txt"], _nb["pt_txt"], "base", value=_prev, tier=_nb["tier"],
                              line3=L(f"prev close {px_txt(_prev)}", f"전일 종가 {px_txt(_prev)}")))
    pre_note_ko = []
    pre_note_en = []
    if night_pct is not None:
        pre_note_ko.append(f"야간선물 {night_pct:+.2f}% 반영")
        pre_note_en.append(f"night futures {night_pct:+.2f}%")
    if gap_est is not None:
        pre_note_ko.append(f"갭 {gap_est:+.2f}% 예상")
        pre_note_en.append(f"gap est. {gap_est:+.2f}%")
    if fx_rate is not None:
        pre_note_ko.append(f"원/달러 {fx_rate:,.1f}원")
        pre_note_en.append(f"USD/KRW {fx_rate:,.1f}")
    slots = [{
        "time": "06:30", "kind": "pre", "status": "base",
        "status_label": STATUS_LABEL["base"],
        "state": NB["kospi"]["tone"], "tier": NB["kospi"]["tier"], "state_label": NB["kospi"]["state_label"],
        "cells": pre_cells,
        "flows": None,
        "note": L(" · ".join(pre_note_en) or "pre-open baseline", " · ".join(pre_note_ko) or "장전 기준선"),
        "detail": L(
            f"Night futures {night_pct:+.2f}% (if available) · S&P 500 {pct_txt(spx_g)} · SOX {pct_txt(sox_g)} · USD/KRW {fx_rate or 0:,.1f} ({pct_txt(fx_pct)}) → gap est. {pct_txt(gap_est)}. 12-year backtest: gap hit 74.5% — the gap is priced in at the open."
            if night_pct is not None else f"Pre-open baseline snapshot. Gap est. {pct_txt(gap_est)}.",
            f"야간선물 {pct_txt(night_pct)} · S&P500 {pct_txt(spx_g)} · SOX {pct_txt(sox_g)} · 원/달러 {fx_rate or 0:,.1f}원({pct_txt(fx_pct)}) → 갭 {pct_txt(gap_est)} 예상. 12년 백테스트 갭 적중 74.5% — 갭은 시가에 선반영."),
        "updated": hhmm(baseline.get("fetched_at")),
    }]

    prev_vals = {"kospi": prev_k, "kosdaq": prev_q, "fut": prev_f}
    prev_flow = None
    prev_prog = None
    prev_tier = {"kospi": NB["kospi"]["tier"], "kosdaq": NB["kosdaq"]["tier"], "fut": NB["fut"]["tier"]}
    prev_fx = None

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
                "time": t, "kind": kind, "status": "forecast", "status_label": STATUS_LABEL["forecast"],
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
            cell("FUT", sf, pct_txt(cf), px_txt(vf), "confirmed", value=vf, chg_pct=cf, tier=tf,
                 line3=(L(f"basis {basis:+.2f}p", f"베이시스 {basis:+.2f}p") if basis is not None else None)),
        ]

        # ---- 짧은 비고 한 줄 (수급·환율·선물 변화 기반 자동 서술) ----
        ko_parts, en_parts = [], []
        detail_ko, detail_en = [], []
        # 수급
        if fl:
            d_ko, d_en = [], []
            f_now = num(fl.get("foreign")) or 0.0
            i_now = num(fl.get("inst")) or 0.0
            if prev_flow:
                dfv = f_now - (num(prev_flow.get("foreign")) or 0.0)
                div = i_now - (num(prev_flow.get("inst")) or 0.0)
                if dfv <= -250 and div <= -400:
                    d_ko.append(f"외국인·기관 매도 확대(외국인 {f_now:+,.0f}억·기관 {i_now:+,.0f}억)")
                    d_en.append(f"foreign and institutional selling expands ({f_now:+,.0f} / {i_now:+,.0f} eok)")
                elif dfv <= -250:
                    d_ko.append(f"외국인 매도 확대({f_now:+,.0f}억)"); d_en.append(f"foreign selling expands ({f_now:+,.0f} eok)")
                elif dfv >= 250:
                    d_ko.append(f"외국인 매수 확대({f_now:+,.0f}억)"); d_en.append(f"foreign buying expands ({f_now:+,.0f} eok)")
                elif dfv > 0 and f_now < 0:
                    d_ko.append("외국인 매도 둔화"); d_en.append("foreign selling slows")
                if div <= -400 and dfv > -250:
                    d_ko.append(f"기관 매도 확대({i_now:+,.0f}억)"); d_en.append(f"institutional selling expands ({i_now:+,.0f} eok)")
                elif div >= 400:
                    d_ko.append(f"기관 매수 확대({i_now:+,.0f}억)"); d_en.append(f"institutional buying expands ({i_now:+,.0f} eok)")
            if not d_ko:
                fb = flow_brief(fl, pg)
                if fb:
                    d_ko.append(fb["ko"]); d_en.append(fb["en"])
            for x in d_ko:
                ko_parts.append(x)
            for x in d_en:
                en_parts.append(x)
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
                ko_parts.append(f"원/달러 {fx_now:,.1f}원({dfx:+.1f})")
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
            "time": t, "kind": kind, "status": "confirmed", "status_label": STATUS_LABEL["confirmed"],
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

        # 마지막 확정 슬롯이 실제 마감(15:30)보다 이르면 이후 행은 예정/확정 처리 그대로 두되
        # 15:30 마감 행은 마지막 분봉이 15:30에 도달했을 때만 확정이다.

    # ---- 시장 분석 코멘트 ----
    cur_k = num(ki1.get("close"))
    cur_kp = num(ki1.get("chg_pct"))
    cur_q = num(kq1.get("close"))
    cur_qp = num(kq1.get("chg_pct"))
    last_conf = [s for s in slots if s["status"] == "confirmed"]
    last_flow = None
    for s in reversed(last_conf):
        if s.get("flows"):
            last_flow = s["flows"]
            break
    lk = ((latest.get("korea") or {}).get("indices") or {}).get("KOSPI") or {}
    if last_flow and last_flow.get("foreign") is not None:
        fl_txt_ko = f"외국인 {eok_txt(last_flow.get('foreign'))}·기관 {eok_txt(last_flow.get('inst'))} 누적"
        fl_txt_en = f"cumulative foreign {eok_en(last_flow.get('foreign'))} and institutional {eok_en(last_flow.get('inst'))} net flow"
    elif lk.get("investor_yuk"):
        iv = lk["investor_yuk"]
        fl_txt_ko = f"외국인 {eok_txt(iv.get('foreign'))}·기관 {eok_txt(iv.get('institutional'))}"
        fl_txt_en = f"foreign {eok_en(iv.get('foreign'))} · institutions {eok_en(iv.get('institutional'))}"
    else:
        fl_txt_ko, fl_txt_en = "", ""
    sc_lbl_ko = sc["label"]["ko"]
    sc_lbl_en = sc["label"]["en"]
    com_ko = (
        f"코스피는 {px_txt(cur_k)}({pct_txt(cur_kp)}), 코스닥은 {px_txt(cur_q)}({pct_txt(cur_qp)})입니다. "
        f"06:30 장전 시나리오는 '{sc_lbl_ko}'(예상 {sc['band']['txt']})였고, "
        + (f"장중 누적 수급은 {fl_txt_ko}이고 " if fl_txt_ko else "")
        + f"현재 등락률 기준 단계는 '{TIER_KO[tk]}'(코스피 {pct_txt(ck)}, 예상 중심값 {sc['band']['mid']:+.1f}%)입니다. "
        + (f"선물은 {px_txt(vf)}({pct_txt(cf)}), 베이시스 {basis:+.2f}p, " if (vf is not None and basis is not None) else "")
        + (f"원/달러는 {fx_rate:,.1f}원, " if fx_rate else "")
        + (f"야간선물은 {night_pct:+.2f}%였습니다. " if night_pct is not None else "")
        + "모든 수치는 공개 시세 기반 참고 시나리오이며 투자 권유가 아닙니다."
    )
    com_en = (
        f"KOSPI trades at {px_txt(cur_k)} ({pct_txt(cur_kp)}) and KOSDAQ at {px_txt(cur_q)} ({pct_txt(cur_qp)}). "
        f"The 06:30 pre-open scenario was '{sc_lbl_en}' (expected {sc['band']['txt']}); "
        + (f"intraday flows show {fl_txt_en}, and " if fl_txt_en else "")
        + f"the current step (by actual change) is '{TIER_EN[tk]}' (KOSPI {pct_txt(ck)}, expected midpoint {sc['band']['mid']:+.1f}%). "
        + (f"Futures trade at {px_txt(vf)} ({pct_txt(cf)}) with basis {basis:+.2f}p, " if (vf is not None and basis is not None) else "")
        + (f"USD/KRW is {fx_rate:,.1f}, " if fx_rate else "")
        + (f"and night futures closed {night_pct:+.2f}%. " if night_pct is not None else "")
        + "All figures are reference scenarios based on public market data, not investment advice."
    )

    # ---- 주도주 (연속 순매수) ----
    leaders_block = build_kr_leaders(leaders, load_grades())

    return {
        "key": "kr",
        "flag": "🇰🇷",
        "tab_label": L("Korea Market Board", "한국 마켓보드"),
        "title": L("KOSPI · KOSDAQ · KOSPI 200 futures", "코스피 · 코스닥 · 코스피200 선물"),
        "session_date": today,
        "session_label": L(f"{date_label_en(today)} · KRX", f"{date_label_kr(today)} · KRX"),
        "prev_label_date": prev_label_date,
        "status": status,
        "status_label": {"open": L("Session open", "장중"), "closed": L("Session closed", "마감"), "pre": L("Pre-open", "장전")}[status],
        "cycle": "KST",
        "scenario": sc,
        "indices": indices,
        "slots": slots,
        "comment": {"title": L("Market analysis", "시장 분석 코멘트"), "body": L(com_en, com_ko)},
        "leaders": leaders_block,
        "evidence": build_evidence("kr"),
        "updated": hhmm(latest.get("fetched_at")),
    }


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


def build_kr_leaders(leaders, grades=None):
    grades = grades if grades is not None else load_grades()
    """KRX 연속 순매수 주도주 블록 (스톡티어 /kr/{code}/ 링크)."""
    items = (leaders or {}).get("items") or []
    asof = (leaders or {}).get("asof") or ""
    asof_lbl = ymd_short(f"{asof[:4]}-{asof[4:6]}-{asof[6:8]}") if len(asof) == 8 else ""
    out_items = []
    for it in items:
        classes = it.get("classes") or {}
        cls_list = []
        for cls in ("foreign", "inst", "pension"):
            if cls in classes:
                c = classes[cls]
                cls_list.append({"key": cls, "streak": c.get("streak"), "net_cum_yuk": c.get("net_cum_yuk"),
                                 "net_last_yuk": c.get("net_last_yuk")})
        out_items.append({
            "code": it.get("code"), "name": it.get("name"), "link": it.get("link") or f"/kr/{it.get('code')}/",
            "grade": (grades or {}).get(f"KR:{it.get('code')}"),
            "classes": cls_list, "streak_max": it.get("streak_max"),
            "net_cum_yuk": it.get("net_cum_yuk"), "net_last_yuk": it.get("net_last_yuk"),
            "price": it.get("price"), "chg_pct": it.get("chg_pct"), "ret_period": it.get("ret_period"),
        })
    return {
        "kind": "kr",
        "title": L("Leaders — consecutive net buying (foreign · institutions · pension)",
                   "주도주 — 외국인·기관·연기금 연속 순매수"),
        "cap": L(f"Investor net-buy rankings · as of {asof_lbl} (latest completed session) · up to 10 trading days",
                 f"투자자별 순매수 상위 · {asof_lbl} 기준(최근 완료 거래일) · 최대 10거래일"),
        "items": out_items,
        "note": L("Source: KRX Information Data System investor net-buy rankings (MDCSTAT02401); when KRX is unavailable, "
                  "Naver Finance per-stock investor trend (10 sessions, net-buy quantity × close approximation) plus the KRX pension scan. "
                  "Institutions = securities + investment trust + private equity (KRX basis). "
                  "Period return = close before the streak began → current price. Reference statistics, not a recommendation.",
                  "출처: KRX 정보데이터시스템 투자자별 순매매(순매수 상위종목 MDCSTAT02401), KRX 응답이 없으면 네이버 증권 개별종목 투자자별 매매동향(10거래일 · 순매수 수량×종가 근사)과 KRX 연기금 스캔을 함께 사용합니다. "
                  "기관 = 금융투자+투신+사모(KRX 기준). "
                  "기간 수익률 = 연속 순매수 시작 전일 종가 → 현재가. 참고 통계이며 투자 권유가 아닙니다."),
        "asof": asof,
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


def build_us(snaps, intraday_us, today):
    latest = snaps[-1]
    g = latest.get("global") or {}
    gi = {x.get("ticker"): x for x in (g.get("indices") or [])}
    gf = {x.get("ticker"): x for x in (g.get("futures") or [])}
    gm = {x.get("ticker"): x for x in (g.get("macro") or [])}
    v = (latest.get("verdicts") or {}).get("us") or {}
    sc = build_scenario_obj("us", latest)

    spx, ixic, sox = gi.get("^GSPC") or {}, gi.get("^IXIC") or {}, gi.get("^SOX") or {}
    session_date = spx.get("date") or intraday_us.get("date") or today
    prev_session_date = None
    try:
        prev_session_date = (dt.date.fromisoformat(session_date) - dt.timedelta(days=3)).isoformat()
    except Exception:  # noqa: BLE001
        pass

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
            "prev_label": L(f"{date_label_en(session_date)} close", f"{ymd_short(session_date)} 종가"),
            "band": nb,
            "state": nb["tone"], "tier": nb["tier"], "state_label": nb["state_label"],
            "now": None,
            "chg_pct": num(cur.get("chg_pct")),
            "extra": extra,
        }

    es_p = num((gf.get("ES=F") or {}).get("chg_pct"))
    nq_p = num((gf.get("NQ=F") or {}).get("chg_pct"))
    fut_txt = {"en": f"ES {pct_txt(es_p)} · NQ {pct_txt(nq_p)}", "ko": f"ES {pct_txt(es_p)} · NQ {pct_txt(nq_p)}"}
    indices = [
        idx_card("SPX", "S&P 500", spx, "spx", extra={"label": L("Next session futures", "다음 세션 선물"), "value": fut_txt}),
        idx_card("NDX", "Nasdaq Composite", ixic, "ndx"),
        idx_card("SOX", "PHLX Semiconductor (SOX)", sox, "sox"),
    ]

    # ---- 슬롯: 최근 미국 세션의 실제 장중 데이터 ----
    spx_s = intraday_us.get("spx") or []
    ixic_s = intraday_us.get("ixic") or []
    sox_s = intraday_us.get("sox") or []
    vix_s = intraday_us.get("vix") or []
    esf_s = intraday_us.get("esf") or []
    intr_date = intraday_us.get("date")
    have_intr = bool(spx_s) and intr_date == session_date

    prev_close_spx = num(spx.get("prev_close"))
    prev_close_ixic = num(ixic.get("prev_close"))
    prev_close_sox = num(sox.get("prev_close"))
    vix_close = num((gm.get("^VIX") or {}).get("close"))
    vix_prev = None
    vc = num((gm.get("^VIX") or {}).get("chg"))
    if vix_close is not None and vc is not None:
        vix_prev = vix_close - vc

    def chg(value, prev):
        if value is None or not prev:
            return None
        return round((value / prev - 1.0) * 100.0, 2)

    slots = []
    pre_es = (intraday_us.get("pre") or {}).get("es") or {}
    pre_nq = (intraday_us.get("pre") or {}).get("nq") or {}

    # 09:00 ET 장전 기준선 — ES/NQ 선물
    es_val, nq_val = num(pre_es.get("value")), num(pre_nq.get("value"))
    es_pct, nq_pct = num(pre_es.get("chg_pct")), num(pre_nq.get("chg_pct"))
    pre_tk = tier_of(es_pct or 0.0)
    pre_tq = tier_of(nq_pct or 0.0)
    pre_st = TIER_TONE[pre_tk]
    pre_vix = series_at(vix_s, "09:00")
    pre_cvix = chg(pre_vix, vix_prev)
    pre_tv = tier_of(-(pre_cvix or 0.0))
    slots.append({
        "time": "09:00", "kind": "pre", "status": "base", "status_label": STATUS_LABEL["base"],
        "state": pre_st, "tier": pre_tk, "state_label": tier_label(pre_tk),
        "cells": [
            cell("SPX", pre_st, pct_txt(es_pct), px_txt(es_val), "base", value=es_val, chg_pct=es_pct, tier=pre_tk,
                 line3=L("ES futures", "ES 선물")),
            cell("NDX", TIER_TONE[pre_tq], pct_txt(nq_pct), px_txt(nq_val), "base", value=nq_val, chg_pct=nq_pct, tier=pre_tq,
                 line3=L("NQ futures", "NQ 선물")),
            cell("VIX", TIER_TONE[pre_tv], pct_txt(pre_cvix) if pre_vix is not None else "—",
                 px_txt(pre_vix) if pre_vix is not None else "—", "base",
                 value=pre_vix, chg_pct=pre_cvix, tier=pre_tv,
                 line3=L("VIX · ES " + px_txt(es_val), "VIX · ES " + px_txt(es_val))),
        ],
        "flows": None,
        "note": L(f"ES {pct_txt(es_pct)} · NQ {pct_txt(nq_pct)} · prior session S&P 500 {pct_txt(num(spx.get('chg_pct')))} · SOX {pct_txt(num(sox.get('chg_pct')))}",
                  f"ES {pct_txt(es_pct)}·NQ {pct_txt(nq_pct)} 선물 · 전일 S&P500 {pct_txt(num(spx.get('chg_pct')))}·SOX {pct_txt(num(sox.get('chg_pct')))} 반영"),
        "detail": L("Pre-open futures baseline at 09:00 ET (22:00 KST).",
                    "09:00 ET(22:00 KST) 장전 선물 기준선."),
        "updated": "09:00 ET",
    })

    prev = {"spx": prev_close_spx, "ixic": prev_close_ixic, "sox": prev_close_sox, "vix": vix_prev}
    prev_state = pre_st
    for t, kind in US_SLOTS[1:]:
        need_min = "15:55" if t == "16:00" else t
        if not have_intr or not (spx_s and spx_s[-1][0] >= need_min):
            # 데이터 없음 → 예정 표시(다음 세션에 데이터가 쌓이면 확정으로 바뀜)
            cells = []
            for key, kk in (("SPX", "spx"), ("NDX", "ndx"), ("VIX", "sox")):
                bd = NB_US[kk]
                cells.append(cell(key, bd["tone"], bd["txt"], bd.get("pt_txt", ""), "forecast", tier=bd["tier"]))
            slots.append({
                "time": t, "kind": kind, "status": "forecast", "status_label": STATUS_LABEL["forecast"],
                "state": NB_US["spx"]["tone"], "tier": NB_US["spx"]["tier"], "state_label": NB_US["spx"]["state_label"],
                "cells": cells, "flows": None,
                "note": L("Scheduled — next US session", "예정 — 다음 미국 세션"),
                "detail": L("Filled with confirmed values when the US session data arrives.",
                            "미국 세션 데이터가 들어오면 확정치로 갱신됩니다."),
                "updated": None,
            })
            continue

        v_spx = series_at(spx_s, t)
        v_ixic = series_at(ixic_s, t)
        v_sox = series_at(sox_s, t)
        v_vix = series_at(vix_s, t)
        v_es = series_at(esf_s, t)
        c_spx, c_ixic, c_sox = chg(v_spx, prev_close_spx), chg(v_ixic, prev_close_ixic), chg(v_sox, prev_close_sox)
        c_vix = chg(v_vix, vix_prev)
        # 확정 셀 라벨 = 실제 등락률 기준 7단계 (VIX 는 역방향)
        tk = tier_of(c_spx or 0.0)
        tq = tier_of(c_ixic or 0.0)
        tv = tier_of(-(c_vix or 0.0))
        st = TIER_TONE[tk]
        vix_state = TIER_TONE[tv]

        prev_spx = prev["spx"]
        d_spx = round((v_spx / prev_spx - 1) * 100, 2) if prev_spx else None
        ko_parts, en_parts = [], []
        detail_ko = [f"S&P 500 {px_txt(v_spx)} ({pct_txt(c_spx)}) · 나스닥 {px_txt(v_ixic)} ({pct_txt(c_ixic)}) · SOX {px_txt(v_sox)} ({pct_txt(c_sox)})"]
        detail_en = [f"S&P 500 {px_txt(v_spx)} ({pct_txt(c_spx)}) · Nasdaq {px_txt(v_ixic)} ({pct_txt(c_ixic)}) · SOX {px_txt(v_sox)} ({pct_txt(c_sox)})"]
        if v_vix is not None:
            detail_ko.append(f"VIX {px_txt(v_vix)}")
            detail_en.append(f"VIX {px_txt(v_vix)}")
        if t == "09:30":
            if c_spx is not None and c_spx <= -0.2:
                ko_parts.append(f"하락 출발({pct_txt(c_spx)})"); en_parts.append(f"opens {pct_txt(c_spx)}")
            elif c_spx is not None and c_spx >= 0.2:
                ko_parts.append(f"상승 출발({pct_txt(c_spx)})"); en_parts.append(f"opens {pct_txt(c_spx)}")
            else:
                ko_parts.append(f"보합 출발({pct_txt(c_spx)})"); en_parts.append(f"flat open ({pct_txt(c_spx)})")
            if c_sox is not None and c_sox <= -1.0:
                ko_parts.append(f"반도체 약세(SOX {pct_txt(c_sox)})"); en_parts.append(f"semis weak (SOX {pct_txt(c_sox)})")
        else:
            if d_spx is not None:
                if d_spx <= -0.15:
                    ko_parts.append(f"전 슬롯 대비 {d_spx:+.2f}% 하락")
                    en_parts.append(f"{d_spx:+.2f}% since last slot")
                elif d_spx >= 0.15:
                    ko_parts.append(f"전 슬롯 대비 {d_spx:+.2f}% 상승")
                    en_parts.append(f"{d_spx:+.2f}% since last slot")
            if c_sox is not None and c_ixic is not None and c_sox <= c_ixic - 1.0:
                ko_parts.append(f"반도체 낙폭 확대(SOX {pct_txt(c_sox)})")
                en_parts.append(f"semis underperform (SOX {pct_txt(c_sox)})")
            elif c_sox is not None and c_ixic is not None and c_sox >= c_ixic + 1.0:
                ko_parts.append(f"반도체 상대 강세(SOX {pct_txt(c_sox)})")
                en_parts.append(f"semis outperform (SOX {pct_txt(c_sox)})")
            if kind == "close":
                gsec = g.get("sectors") or []
                ups = sum(1 for x in gsec if (num(x.get("chg_pct")) or 0) > 0)
                downs = sum(1 for x in gsec if (num(x.get("chg_pct")) or 0) < 0)
                ko_parts = [f"마감 {px_txt(v_spx)} ({pct_txt(c_spx)})"] + ko_parts
                en_parts = [f"close {px_txt(v_spx)} ({pct_txt(c_spx)})"] + en_parts
                ko_parts.append(f"섹터 상승 {ups}·하락 {downs}")
                en_parts.append(f"sectors {ups} up / {downs} down")
                detail_ko.append(f"11개 섹터 ETF 중 상승 {ups}·하락 {downs}")
                detail_en.append(f"of 12 sector ETFs, {ups} advanced and {downs} declined")
        if not ko_parts:
            ko_parts.append(f"S&P 500 {pct_txt(c_spx)} · 나스닥 {pct_txt(c_ixic)}")
            en_parts.append(f"S&P 500 {pct_txt(c_spx)} · Nasdaq {pct_txt(c_ixic)}")

        cells = [
            cell("SPX", st, pct_txt(c_spx), px_txt(v_spx), "confirmed", value=v_spx, chg_pct=c_spx, tier=tk),
            cell("NDX", TIER_TONE[tq], pct_txt(c_ixic), px_txt(v_ixic), "confirmed", value=v_ixic, chg_pct=c_ixic, tier=tq),
        ]
        if v_vix is not None:
            cells.append(cell("VIX", vix_state, pct_txt(c_vix), px_txt(v_vix), "confirmed", value=v_vix, chg_pct=c_vix, tier=tv,
                              line3=L(f"VIX · ES {px_txt(v_es)}" if v_es is not None else "VIX",
                                      f"VIX · ES {px_txt(v_es)}" if v_es is not None else "VIX")))
        else:
            ts = tier_of(c_sox or 0.0)
            cells.append(cell("VIX", TIER_TONE[ts], pct_txt(c_sox), px_txt(v_sox), "confirmed", value=v_sox, chg_pct=c_sox,
                              tier=ts, line3=L("SOX")))
        slots.append({
            "time": t, "kind": kind, "status": "confirmed", "status_label": STATUS_LABEL["confirmed"],
            "state": st, "tier": tk, "state_label": tier_label(tk),
            "cells": cells, "flows": None,
            "note": L(" · ".join(en_parts[:2]), " · ".join(ko_parts[:2])),
            "detail": L(" · ".join(detail_en), " · ".join(detail_ko)),
            "updated": t + " ET",
        })
        prev = {"spx": v_spx, "ixic": v_ixic, "sox": v_sox, "vix": v_vix}
        prev_state = st

    # ---- 섹터 ETF · 대표 주도주 ----
    sectors = build_us_leaders(g)

    # ---- 코멘트 ----
    gsec = g.get("sectors") or []
    by_chg = sorted([x for x in gsec if x.get("chg_pct") is not None], key=lambda x: -x["chg_pct"])
    top = by_chg[:3]
    bot = by_chg[-3:][::-1]
    top_txt = ", ".join(f"{x['ticker']} {pct_txt(x['chg_pct'])}" for x in top)
    bot_txt = ", ".join(f"{x['ticker']} {pct_txt(x['chg_pct'])}" for x in bot)
    com_en = (
        f"On {date_label_en(session_date)}, the S&P 500 closed at {px_txt(num(spx.get('close')))} ({pct_txt(num(spx.get('chg_pct')))}) "
        f"and the Nasdaq Composite at {px_txt(num(ixic.get('close')))} ({pct_txt(num(ixic.get('chg_pct')))}) with SOX at {pct_txt(num(sox.get('chg_pct')))}. "
        f"Sector ETFs: leaders {top_txt}; laggards {bot_txt}. "
        f"For the next session the pre-open scenario is '{sc['label']['en']}' (expected band {sc['band']['txt']}, midpoint {sc['band']['mid']:+.1f}%); "
        f"futures ES {pct_txt(es_p)} · NQ {pct_txt(nq_p)}, VIX {px_txt(vix_close)}. "
        "Reference scenario based on public data — not investment advice."
    )
    com_ko = (
        f"{date_label_kr(session_date)} 미국장은 S&P 500 {px_txt(num(spx.get('close')))}({pct_txt(num(spx.get('chg_pct')))}), "
        f"나스닥 {px_txt(num(ixic.get('close')))}({pct_txt(num(ixic.get('chg_pct')))}), SOX {pct_txt(num(sox.get('chg_pct')))}로 마감했습니다. "
        f"섹터 ETF는 {top_txt}가 강했고 {bot_txt}가 약했습니다. "
        f"다음 세션 장전 시나리오는 '{sc['label']['ko']}'(예상 {sc['band']['txt']}, 중심값 {sc['band']['mid']:+.1f}%)이며, "
        f"선물 ES {pct_txt(es_p)}·NQ {pct_txt(nq_p)}, VIX {px_txt(vix_close)}입니다. "
        "공개 시세 기반 참고 시나리오이며 투자 권유가 아닙니다."
    )

    return {
        "key": "us",
        "flag": "🇺🇸",
        "tab_label": L("US Market Board", "미국 마켓보드"),
        "title": L("S&P 500 · Nasdaq · SOX", "S&P 500 · 나스닥 · SOX"),
        "session_date": session_date,
        "session_label": L(f"{date_label_en(session_date)} · US session (close)", f"{date_label_kr(session_date)} 미국장 마감"),
        "prev_label_date": ymd_short(session_date),
        "status": "closed",
        "status_label": L("Session closed · next session scenario below", "마감 · 아래는 다음 세션 시나리오"),
        "cycle": "ET",
        "scenario": sc,
        "indices": indices,
        "slots": slots,
        "comment": {"title": L("Market analysis", "시장 분석 코멘트"), "body": L(com_en, com_ko)},
        "leaders": sectors,
        "evidence": build_evidence("us"),
        "updated": hhmm(latest.get("fetched_at")),
    }


def build_us_leaders(g):
    grades = load_grades()
    secs = g.get("sectors") or []
    leaders = g.get("leaders") or []
    smap = {m["etf"]: m for m in (g.get("sector_leaders_map") or [])}
    by_sec = {}
    for x in leaders:
        by_sec.setdefault(x.get("sector"), []).append(x)
    out = []
    order = ["XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC", "SOXX"]
    sec_by = {x.get("ticker"): x for x in secs}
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
        out.append({
            "etf": etf,
            "name": L(SECTOR_EN.get(etf, x.get("name") or etf), SECTOR_KO.get(etf, x.get("name") or etf)),
            "link": f"/etf/us/{etf}/",
            "grade": grades.get(f"ETFUS:{etf}"),
            "chg_pct": x.get("chg_pct"), "rs5": x.get("rs5"), "rs20": x.get("rs20"),
            "vol_ratio": x.get("vol_ratio"), "ret5": x.get("ret5"), "ret20": x.get("ret20"),
            "leaders": le,
        })
    return {
        "kind": "us",
        "title": L("Sector ETFs & leaders — relative strength / flow",
                   "섹터 ETF · 대표 주도주 — 상대강도·거래량 흐름"),
        "cap": L("11 GICS sector ETFs + SOXX · relative strength vs SPY (5d · 20d) · volume vs 20-day avg",
                 "11개 업종 ETF + SOXX · SPY 대비 상대강도(5일·20일) · 20일 평균 대비 거래량"),
        "sectors": out,
        "note": L("Sector ETFs link to the StockTier ETF pages (/etf/us/), representative leaders to StockTier stock pages (/us/). "
                  "Relative strength = ETF return − SPY return over the period. Volume ratio = last session volume ÷ 20-day average. "
                  "Reference data only, not a recommendation.",
                  "섹터 ETF는 스톡티어 ETF 상세(/etf/us/), 대표 주도주는 종목 상세(/us/)로 연결됩니다. "
                  "상대강도 = 기간 수익률 − SPY 수익률, 거래량 배수 = 전일 거래량 ÷ 20일 평균. 참고 데이터이며 투자 권유가 아닙니다."),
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
        {"k": L("US 22:30 gap → S&P close direction hit rate", "미국 22:30 갭 → S&P 종가 방향 적중률"), "v": "70.5%",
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
    items = []

    def add(key, label, value, chg_pct=None, chg_txt=None, sub=None, unit=""):
        items.append({"key": key, "label": label, "value": value, "unit": unit,
                      "chg_pct": round(chg_pct, 2) if chg_pct is not None else None,
                      "chg_txt": chg_txt, "sub": sub})

    if fx.get("rate") is not None:
        add("fx", L("USD/KRW", "원/달러 환율"), f"{num(fx.get('rate')):,.1f}", num(fx.get("chg_pct")),
            f"{num(fx.get('chg'), 0):+.1f} KRW", L("Hana Bank base rate", "하나은행 기준환율"))
    tnx = gm.get("^TNX") or {}
    if tnx.get("close") is not None:
        bp = (num(tnx.get("chg"), 0.0) or 0.0) * 100
        add("tnx", L("US 10Y", "미 10년물"), f"{num(tnx.get('close')):.3f}%", num(tnx.get("chg_pct")), f"{bp:+.1f} bp")
    vix = gm.get("^VIX") or {}
    if vix.get("close") is not None:
        add("vix", L("VIX", "VIX"), f"{num(vix.get('close')):.2f}", num(vix.get("chg_pct")))
    wti = gm.get("CL=F") or {}
    if wti.get("close") is not None:
        add("wti", L("WTI", "WTI 유가"), f"${num(wti.get('close')):,.2f}", num(wti.get("chg_pct")))
    gold = gm.get("GC=F") or {}
    if gold.get("close") is not None:
        add("gold", L("Gold", "금"), f"${num(gold.get('close')):,.2f}", num(gold.get("chg_pct")))
    btc = gm.get("BTC-USD") or {}
    if btc.get("close") is not None:
        add("btc", L("Bitcoin", "비트코인"), f"${num(btc.get('close')):,.0f}", num(btc.get("chg_pct")))
    if nf.get("ok") and nf.get("close") is not None:
        add("night", L("KOSPI 200 night futures", "코스피200 야간선물"), f"{num(nf.get('close')):,.2f}", num(nf.get("chg_pct")),
            f"{num(nf.get('chg'), 0):+.2f}", L(f"{nf.get('date_label', '')} close", f"{nf.get('date_label', '')} 종가"))
    return items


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
    if (intraday_kr.get("date") or "")[:4] + "-" + (intraday_kr.get("date") or "")[4:6] + "-" + (intraday_kr.get("date") or "")[6:8] != today:
        intraday_kr = {"date": (intraday_kr.get("date") or ""), "kospi": [], "kosdaq": [], "fut": [], "kpi200": [],
                       "flow_kospi": [], "flow_kosdaq": [], "prog_kospi": [], "prog_kosdaq": []}

    now_dt = kst_dt(latest.get("fetched_at")) or dt.datetime.now(KST)
    regime = latest.get("regime") or {}
    reasons = regime.get("reasons") or []
    REASON_EN = {
        "선물·옵션 만기일": "Futures & options expiry",
        "선물·옵션 동시만기일": "Quad witching (futures & options expiry)",
        "연말·연초 수급 공백": "Year-end / New-year flow gap (12/26–1/5)",
        "연말·연초 수급 공백(12/26~1/5)": "Year-end / New-year flow gap (12/26–1/5)",
        "배당락 전후": "Around the ex-dividend date",
        "FOMC 발표 전후": "Around the FOMC decision",
        "FOMC 금리 결정 발표": "FOMC rate decision",
        "미 CPI 발표 전후": "Around the US CPI release",
        "미국 CPI 발표": "US CPI release",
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
            nm = r.split(":", 1)[-1].strip(" ()") if ":" in r else ""
            return "Market holiday" + (": " + HOLIDAY_EN.get(nm, nm) if nm else "")
        if r.startswith("내일 휴장"):
            nm = r.split(":", 1)[-1].strip(" ()") if ":" in r else ""
            return "Holiday tomorrow" + (": " + HOLIDAY_EN.get(nm, nm) if nm else "")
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
        "title": L("📌 Today's Market Regime · Event Note", "📌 시장 변수 · 일정 메모"),
        "low_confidence": bool(regime.get("low_confidence")),
        "reasons": L(", ".join(reason_en(r) for r in reasons), ", ".join(reasons)),
        "notes": notes,
    }
    kr_b = build_kr(snaps, intraday_kr, intraday_us, leaders, today)
    us_b = build_us(snaps, intraday_us, today)
    kr_b["regime"] = regime_block
    us_b["regime"] = regime_block
    board = {
        "generated_at": latest.get("fetched_at"),
        "generated_kst": now_dt.strftime("%Y-%m-%d %H:%M KST"),
        "generated_date": today,
        "macro": build_macro(snaps, latest),
        "regime": regime_block,
        "kr": kr_b,
        "us": us_b,
    }
    return board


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
    return (
        f'<div class="vcell st-{st} tone-{state}">'
        f'<div class="vbadge vb-{state}">{esc(T(c.get("state_label"), lang))}'
        f'<span class="vb-r">{esc(c.get("box_range") or "—")}</span></div>'
        f'<div class="vnow">{esc(c.get("line2") or "—")}</div>'
        + (f'<div class="vsub">{esc(T(line3, lang))}</div>' if line3 else "")
        + "</div>"
    )


def static_slots_html(b, lang="en"):
    rows = []
    idx_names = {"kr": ["KOSPI", "KOSDAQ", "Futures"], "us": ["S&P 500", "Nasdaq", "VIX · ES"]}[b["key"]]
    rows.append(
        '<div class="vrow vhead">'
        '<div class="vc-time">Time / status</div>'
        f'<div class="vc-idx">{idx_names[0]}</div><div class="vc-idx">{idx_names[1]}</div><div class="vc-idx">{idx_names[2]}</div>'
        '<div class="vc-note">Note / result</div></div>'
    )
    for s in b["slots"]:
        st = s.get("status") or "confirmed"
        cells = "".join(static_cell_html(c, lang) for c in (s.get("cells") or []))
        rows.append(
            f'<div class="vrow tslot st-{st}" data-status="{st}">'
            f'<div class="vtime"><span class="vt">{esc(s.get("time"))}</span>'
            f'<span class="vtag tag-{st}">{esc(T(s.get("status_label"), lang))}</span></div>'
            f'<div class="vcells">{cells}</div>'
            f'<div class="vnote" title="{esc(T(s.get("detail"), lang))}">{esc(T(s.get("note"), lang))}</div>'
            f'</div>'
        )
    return "".join(rows)


def static_hero_html(b, lang="en"):
    sc = b["scenario"]
    tone = sc.get("tone") or "flat"
    chips = []
    for ix in b["indices"]:
        band = ix.get("band") or {}
        now = ix.get("now")
        now_html = ""
        if now and now.get("value") is not None:
            now_html = (f'<div class="ic-row"><span class="ic-k">Now</span>'
                        f'<span class="ic-v {cls_sign(now.get("chg_pct"))}">{esc(px_txt(now.get("value")))} '
                        f'<small>{esc(pct_txt(now.get("chg_pct")))}</small></span></div>')
        elif ix.get("chg_pct") is not None:
            now_html = (f'<div class="ic-row"><span class="ic-k">Close</span>'
                        f'<span class="ic-v {cls_sign(ix.get("chg_pct"))}">{esc(pct_txt(ix.get("chg_pct")))}</span></div>')
        extra = ix.get("extra")
        extra_html = ""
        if extra:
            extra_html = (f'<div class="ic-row"><span class="ic-k">{esc(T(extra.get("label"), lang))}</span>'
                          f'<span class="ic-v">{esc(T(extra.get("value"), lang))}</span></div>')
        chips.append(
            f'<div class="idx-card">'
            f'<div class="ic-top"><span class="ic-name">{esc(T(ix.get("name"), lang))}</span>'
            f'<span class="chip tone-{ix.get("state")}">{esc(T(ix.get("state_label"), lang))}</span></div>'
            f'<div class="ic-row"><span class="ic-k">Prev close</span><span class="ic-v">{esc(px_txt(ix.get("prev_close")))}</span></div>'
            f'<div class="ic-row"><span class="ic-k">Expected range</span><span class="ic-v band">{esc(band.get("txt") or "—")}</span></div>'
            + (f'<div class="ic-row"><span class="ic-k"></span><span class="ic-v pt">{esc(band.get("pt_txt") or "")}</span></div>' if band.get("pt_txt") else "")
            + now_html + extra_html +
            "</div>"
        )
    factors_html = "".join(
        f'<div class="frow"><div class="fname">{esc(T(f["name"], lang))}</div>'
        f'<div class="fscore {"pos" if f["ws"] > 0.05 else ("neg" if f["ws"] < -0.05 else "zero")}">{f["ws"]:+.1f}</div>'
        f'<div class="fval">{esc(T(f["value"], lang))}</div>'
        + (f'<div class="fnote">{esc(T(f["note"], lang))}</div>' if T(f.get("note"), lang) else "")
        + "</div>"
        for f in (sc.get("factors") or [])
    )
    return (
        f'<div class="hero-top">'
        f'<div><div class="cap">{esc(T(b.get("session_label"), lang))}</div>'
        f'<div class="hero-label {tone}">{esc(T(sc.get("label"), lang))}</div></div>'
        f'<div class="score"><span class="score-num {tone}">{sc.get("score", 0):+.2f}</span>'
        f'<span class="score-cap">weighted score (−2 ~ +2)</span></div></div>'
        f'<p class="summary">{esc(T(sc.get("summary"), lang))}</p>'
        + (f'<div class="hint">Gap estimate {pct_txt(sc.get("gap_est"))} · {esc(T(sc.get("intra_tag"), lang))}</div>' if sc.get("gap_est") is not None else "")
        + f'<div class="idx-cards">{"".join(chips)}</div>'
        + f'<div class="hint bt-note">📊 {esc(T(sc.get("backtest_note"), lang))}</div>'
        + f'<details class="sub-factors"><summary>Data drivers — score × weight</summary><div class="facs">{factors_html}</div></details>'
    )


def static_leaders_html(b, lang="en"):
    ld = b.get("leaders") or {}
    if ld.get("kind") == "kr":
        rows = []
        for it in ld.get("items") or []:
            badges = []
            for c in it.get("classes") or []:
                nm = {"foreign": "Foreign", "inst": "Institutions", "pension": "Pension"}[c["key"]]
                badges.append(f'<span class="bdg warn">{nm} {c["streak"]}d</span>')
            ret = it.get("ret_period")
            rows.append(
                f'<div class="rec-row">'
                f'<div class="rec-top"><div class="rec-name"><a href="{esc(it.get("link"))}">{esc(it.get("name"))}</a>'
                f'<span>{esc(it.get("code"))}</span></div>'
                f'<div class="rec-px"><span class="{cls_sign(it.get("ret_period"))}">{esc(pct_txt(ret))}</span></div></div>'
                f'<div class="rec-meta">Period return {esc(pct_txt(ret))} · net buying {esc(eok_en(it.get("net_cum_yuk")))} (last day {esc(eok_en(it.get("net_last_yuk")))}) · '
                f'price {esc(px_txt(it.get("price"), 0))} ({esc(pct_txt(it.get("chg_pct")))})</div>'
                f'<div class="rec-badges">{"".join(badges)}</div></div>'
            )
        body = f'<div class="rec">{"".join(rows)}</div>' if rows else '<div class="empty">No consecutive net-buy candidates.</div>'
        return (f'<div class="card-head"><h2>🏦 {esc(T(ld.get("title"), lang))}</h2>'
                f'<span class="cap">{esc(T(ld.get("cap"), lang))}</span></div>{body}'
                f'<div class="hint" style="margin-top:8px">{esc(T(ld.get("note"), lang))}</div>')
    rows = []
    for s in ld.get("sectors") or []:
        le = " · ".join(f'<a href="{esc(x.get("link"))}">{esc(x.get("ticker"))}</a> '
                        f'<span class="{cls_sign(x.get("chg_pct"))}">{esc(pct_txt(x.get("chg_pct")))}</span>' for x in s.get("leaders") or [])
        rows.append(
            f'<div class="srow">'
            f'<div class="srow-top"><a class="setf" href="{esc(s.get("link"))}">{esc(s.get("etf"))}</a>'
            f'<span class="snm">{esc(T(s.get("name"), lang))}</span>'
            f'<span class="schg {cls_sign(s.get("chg_pct"))}">{esc(pct_txt(s.get("chg_pct")))}</span></div>'
            f'<div class="smeta">RS 5d <b class="{cls_sign(s.get("rs5"))}">{esc(pct_txt(s.get("rs5")))}</b> · '
            f'RS 20d <b class="{cls_sign(s.get("rs20"))}">{esc(pct_txt(s.get("rs20")))}</b> · '
            f'Vol ×{esc(f"{s.get("vol_ratio"):.2f}" if s.get("vol_ratio") is not None else "—")}</div>'
            f'<div class="slead">{le or "—"}</div></div>'
        )
    return (f'<div class="card-head"><h2>📊 {esc(T(ld.get("title"), lang))}</h2>'
            f'<span class="cap">{esc(T(ld.get("cap"), lang))}</span></div>'
            f'<div class="slist">{"".join(rows)}</div>'
            f'<div class="hint" style="margin-top:8px">{esc(T(ld.get("note"), lang))}</div>')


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


def static_regime_notes(regime, lang="en"):
    chips = []
    for n in regime.get("notes") or []:
        nm = esc(T(n.get("name"), lang))
        nt = T(n.get("note"), lang)
        chips.append(f'<span class="rchip" title="{esc(nt)}">{nm}</span>')
    return (f'<div class="r-reasons">{"".join(chips)}</div>' if chips else "")


def static_panel_html(b, lang="en"):
    key = b["key"]
    sc = b["scenario"]
    regime = b.get("regime") or {}
    regime_html = f'<div class="regime"><div class="regime-title">{esc(T(regime.get("title"), lang))}</div>{static_regime_notes(regime, lang)}</div>'
    title_en = {"kr": "Korea Market Board — KOSPI · KOSDAQ · KOSPI 200 futures",
                "us": "US Market Board — S&P 500 · Nasdaq · SOX"}[key]
    cap = {"kr": "06:30 pre-open base (after KRX night futures close) → hourly → 15:30 close · KST",
           "us": "09:00 ET pre-open futures → 09:30 open → 16:00 ET close"}[key]
    return (
        f'<section class="tab-panel" id="tab-{key}" data-board="{key}" role="tabpanel"{"" if key == "us" else " hidden"}>'
        f'<section class="card verdict-card hero-card">'
        f'<div class="card-head"><h2>{title_en}</h2><span class="cap">{cap}</span></div>'
        f'{static_hero_html(b, lang)}{regime_html}'
        f'</section>'
        f'<section class="card verdict-card track-card">'
        f'<div class="card-head"><h2>⏱ Hourly tracking — verdict &amp; notes</h2>'
        f'<span class="cap">Status: Base (pre-open scenario) · Confirmed (actual) · Scheduled (pending)</span></div>'
        f'<p class="band-note">Band widths scale with 20-day realized volatility</p>'
        f'<div class="vtbl">{static_slots_html(b, lang)}</div>'
        f'<p class="hint" style="margin-top:8px">Scenario states: Upside tilt · Neutral · mixed · Downside caution. '
        f'Each box shows the state together with the expected range (reference) or actual change. '
        f'Reference scenario based on past statistics — not investment advice.</p>'
        f'</section>'
        f'<section class="card comment-card"><div class="card-head"><h2>🧭 {esc(T(b["comment"]["title"], lang))}</h2>'
        f'<span class="cap">Updated {esc(b.get("updated") or "")} {esc(b.get("cycle") or "")}</span></div>'
        f'<p class="comment-body">{esc(T(b["comment"]["body"], lang))}</p></section>'
        f'<section class="card leaders-card">{static_leaders_html(b, lang)}</section>'
        f'<a class="cta-banner" href="https://stocktierglobal.com/" target="_blank" rel="noopener">'
        f'🔍 Curious where your watchlist stocks rank today? → Open StockTier Global Tier Board ↗</a>'
        f'{static_evidence_html(b, lang)}'
        f'</section>'
    )


def static_macro_html(board, lang="en"):
    out = []
    for m in board.get("macro") or []:
        cp = m.get("chg_pct")
        out.append(
            f'<div class="m-item"><span class="m-k">{esc(T(m.get("label"), lang))}</span>'
            f'<span class="m-v">{esc(m.get("value"))}</span>'
            f'<span class="m-c {cls_sign(cp)}">{esc(pct_txt(cp))}</span></div>'
        )
    return "".join(out)


def render_html(board):
    kr, us = board["kr"], board["us"]
    title = "Market Pulse — US & Korea Pre-Market Scenario Board (Hourly Tracking) | StockTier Global"
    desc = ("StockTier Market Pulse: a pre-market scenario board for the US and Korean markets. "
            "Macro strip (USD/KRW · US 10Y · VIX · WTI · Gold · Bitcoin · KOSPI 200 night futures), "
            "scenario state (upside tilt / neutral / downside caution) with an expected range, an hourly tracking table "
            "with notes, consecutive net-buy leaders (foreign · institutions · pension), US sector ETF relative strength, "
            "and the 12-year backtest behind the model. Reference scenario based on past statistics — not investment advice.")
    html_doc = f"""<!DOCTYPE html>
<html lang="en" data-lang="en" data-theme="dark" data-theme-default="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="dark light">
<meta name="theme-color" content="#0B0E14">
<script>(function(){{try{{var t=localStorage.getItem('stg_theme');var d=document.documentElement.getAttribute('data-theme-default')||'dark';document.documentElement.setAttribute('data-theme',(t==='light'||t==='dark')?t:d);}}catch(e){{}}}})();</script>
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
<meta property="og:title" content="Market Pulse — US &amp; Korea Pre-Market Scenario Board">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{PULSE_URL}">
<meta property="og:image" content="https://stocktierglobal.com/og-cover.png">
<meta property="og:locale" content="en_US">
<meta property="og:locale:alternate" content="ko_KR">
<meta property="og:locale:alternate" content="ja_JP">
<meta property="og:locale:alternate" content="zh_CN">
<meta property="og:locale:alternate" content="id_ID">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@Stocktierglobal">
<meta name="twitter:title" content="Market Pulse — US &amp; Korea Pre-Market Scenario Board">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="https://stocktierglobal.com/og-cover.png">
<link rel="icon" href="/favicon.ico?v=2" sizes="any">
<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png?v=2">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png?v=2">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png?v=2">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png?v=2">
<link rel="manifest" href="/manifest.webmanifest?v=2">
<link rel="stylesheet" href="/pulse/pulse.css">
<script defer src="/pulse/pulse.js"></script>
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebPage","name":"StockTier Market Pulse","url":"{PULSE_URL}","description":{json.dumps(desc)},"isPartOf":{{"@type":"WebSite","name":"StockTier Global","url":"https://stocktierglobal.com/"}}}}</script>
</head>
<body>
<div class="app">
<header class="top">
  <div class="top-row">
    <a class="brand" href="/pulse/" aria-label="StockTier Market Pulse">
      <span class="brand-mark has-logo" aria-hidden="true"><img src="/logo.png" alt="" width="34" height="34" decoding="async"></span>
      <span class="brand-text"><span class="wordmark"><span class="wm-main">STOCKTIER</span><span class="wm-global">PULSE</span></span><span class="site">stocktierglobal.com/pulse</span></span>
    </a>
    <a class="brand-switch" href="/" aria-label="StockTier Global — stock tier board"><span><span data-i18n="back_board">Tier Board</span></span><span class="ar" aria-hidden="true">↗</span></a>
    <div class="lang-switch" role="group" aria-label="Language"><button type="button" data-set-lang="en" aria-pressed="true">EN</button><button type="button" data-set-lang="ko" aria-pressed="false">KO</button><button type="button" data-set-lang="ja" aria-pressed="false">JA</button><button type="button" data-set-lang="zh" aria-pressed="false">ZH</button><button type="button" data-set-lang="id" aria-pressed="false">ID</button></div>
    <button class="theme-toggle" id="themeToggle" type="button" data-theme-toggle aria-label="Switch theme" title="Switch theme"><span class="tt-ico" aria-hidden="true">☀️</span></button>
  </div>
  <nav class="main-nav" aria-label="Site menu">
    <a href="/pulse/" aria-current="page"><span class="ni" aria-hidden="true">📡</span><span data-i18n="nav_pulse">Market Pulse</span></a>
    <a href="/"><span class="ni" aria-hidden="true">📊</span><span data-i18n="nav_board">Tier Board</span></a>
    <a href="/etf/"><span class="ni" aria-hidden="true">🔁</span><span data-i18n="nav_etf">ETF Tiers</span></a>
    <a href="/track-record/" class="tr-live"><span class="ni" aria-hidden="true">🏆</span><span data-i18n="nav_tr">Track Record</span></a>
    <a href="/compare/"><span class="ni" aria-hidden="true">⚔️</span><span data-i18n="nav_compare">Stock vs Stock</span></a>
    <details class="nav-more">
      <summary class="nav-more-btn" aria-haspopup="true"><span data-i18n="nav_more">More</span> <span class="nm-caret" aria-hidden="true">▾</span></summary>
      <div class="nav-more-menu">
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
  <div class="pulse-tabs" role="tablist" aria-label="Market board">
    <button class="seg-btn" type="button" role="tab" id="tabbtn-us" data-tab="us" aria-selected="true">🇺🇸 <span data-i18n="tab_us">US Market Board</span></button>
    <button class="seg-btn" type="button" role="tab" id="tabbtn-kr" data-tab="kr" aria-selected="false">🇰🇷 <span data-i18n="tab_kr">한국 마켓보드</span></button>
  </div>
  <div class="pulse-meta"><span class="dot-live" aria-hidden="true"></span><span data-i18n="updated">Updated</span> <strong id="updAt">{esc(board.get("generated_kst"))}</strong> · <span data-i18n="asof">Session</span> <strong id="metaSession">{esc(board["kr"]["session_label"]["en"])}</strong></div>
</div>

<div class="macro-strip" id="macroStrip" aria-label="Macro indicators">{static_macro_html(board, "en")}</div>

<main id="boardRoot">
{static_panel_html(us, "en")}
{static_panel_html(kr, "en")}
</main>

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
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    os.makedirs(os.path.dirname(OUT_HTML), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(board, f, ensure_ascii=False, separators=(",", ":"))
    doc = render_html(board)
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(doc)
    kr, us = board["kr"], board["us"]
    print(f"[pulse_build] {board['generated_kst']} · /pulse/ {len(doc) / 1024:.1f} KB · pulse_latest.json {os.path.getsize(OUT_JSON) / 1024:.1f} KB")
    print(f"  KR: {kr['scenario']['label']['ko']} ({kr['scenario']['score']:+.2f}) · slots {len(kr['slots'])} "
          f"(confirmed {sum(1 for s in kr['slots'] if s['status'] == 'confirmed')}) · leaders {len(kr['leaders']['items'])}")
    print(f"  US: {us['scenario']['label']['ko']} ({us['scenario']['score']:+.2f}) · slots {len(us['slots'])} "
          f"(confirmed {sum(1 for s in us['slots'] if s['status'] == 'confirmed')}) · sectors {len(us['leaders']['sectors'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
