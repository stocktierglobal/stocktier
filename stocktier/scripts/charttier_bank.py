#!/usr/bin/env python3
"""ChartTier — 문제 데이터 라이브러리 (v2 빌더에서 이식). 실측 과거 OHLCV(Yahoo Finance chart API) + 지표·패턴 분류·시그널.

사용: scripts/charttier_refresh.py 가 import 해서 문제 은행을 다시 만든다.

v2 vs v1
- 7 asset groups: kr / us / cn / jp / crypto / krfut / usfut
- 6 timeframes: 1m, 3m (resampled from 1m), 5m, 15m, 1d, 1wk
- 60 visible bars + 10 future replay bars (FUT=10)
- MA 5/10/20/60/120, BB(20,2), RSI(14), MACD(12,26,9), OBV, VWAP(20) intraday / ATR(14) daily-weekly
- balanced sampling across market regimes (range / mild / pullback / rebound / breakout / fake / surge)
Pure stdlib.
"""
import urllib.request, urllib.parse, json, time, os, sys, math, random
from datetime import datetime
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.environ.get("CHARTTIER_CACHE") or os.path.join(os.path.dirname(HERE), "data", "charttier", "cache")
os.makedirs(CACHE, exist_ok=True)

# sym, grp, ticker, market, names{ko,en,ja,zh}, intraday_allowed, daily_allowed
SYMBOLS = [
    ("005930.KS", "kr", "005930", "KR", {"ko": "삼성전자", "en": "Samsung Electronics", "ja": "サムスン電子", "zh": "三星电子"}, True, True),
    ("000660.KS", "kr", "000660", "KR", {"ko": "SK하이닉스", "en": "SK hynix", "ja": "SKハイニックス", "zh": "SK海力士"}, True, True),
    ("005380.KS", "kr", "005380", "KR", {"ko": "현대차", "en": "Hyundai Motor", "ja": "現代自動車", "zh": "现代汽车"}, True, True),
    ("035420.KS", "kr", "035420", "KR", {"ko": "네이버", "en": "NAVER", "ja": "NAVER", "zh": "NAVER"}, True, True),
    ("NVDA", "us", "NVDA", "US", {"ko": "엔비디아", "en": "NVIDIA", "ja": "エヌビディア", "zh": "英伟达"}, True, True),
    ("TSLA", "us", "TSLA", "US", {"ko": "테슬라", "en": "Tesla", "ja": "テスラ", "zh": "特斯拉"}, True, True),
    ("META", "us", "META", "US", {"ko": "메타", "en": "Meta", "ja": "メタ", "zh": "Meta"}, True, True),
    ("PLTR", "us", "PLTR", "US", {"ko": "팔란티어", "en": "Palantir", "ja": "パランティア", "zh": "Palantir"}, True, True),
    ("AMZN", "us", "AMZN", "US", {"ko": "아마존", "en": "Amazon", "ja": "アマゾン", "zh": "亚马逊"}, True, True),
    ("AAPL", "us", "AAPL", "US", {"ko": "애플", "en": "Apple", "ja": "アップル", "zh": "苹果"}, True, True),
    ("0700.HK", "cn", "0700", "HK", {"ko": "텐센트", "en": "Tencent", "ja": "テンセント", "zh": "腾讯"}, True, True),
    ("9988.HK", "cn", "9988", "HK", {"ko": "알리바바", "en": "Alibaba", "ja": "アリババ", "zh": "阿里巴巴"}, True, True),
    ("3690.HK", "cn", "3690", "HK", {"ko": "메이투안", "en": "Meituan", "ja": "美団", "zh": "美团"}, True, True),
    ("9868.HK", "cn", "9868", "HK", {"ko": "샤오펑", "en": "XPeng", "ja": "XPeng", "zh": "小鹏汽车"}, True, True),
    ("7203.T", "jp", "7203", "JP", {"ko": "도요타", "en": "Toyota", "ja": "トヨタ", "zh": "丰田"}, True, True),
    ("9984.T", "jp", "9984", "JP", {"ko": "소프트뱅크", "en": "SoftBank Group", "ja": "ソフトバンクG", "zh": "软银集团"}, True, True),
    ("6758.T", "jp", "6758", "JP", {"ko": "소니", "en": "Sony Group", "ja": "ソニーG", "zh": "索尼"}, True, True),
    ("8035.T", "jp", "8035", "JP", {"ko": "도쿄일렉트론", "en": "Tokyo Electron", "ja": "東京エレクトロン", "zh": "东京电子"}, True, True),
    ("BTC-USD", "crypto", "BTC", "CRYPTO", {"ko": "비트코인", "en": "Bitcoin", "ja": "ビットコイン", "zh": "比特币"}, True, True),
    ("ETH-USD", "crypto", "ETH", "CRYPTO", {"ko": "이더리움", "en": "Ethereum", "ja": "イーサリアム", "zh": "以太坊"}, True, True),
    ("SOL-USD", "crypto", "SOL", "CRYPTO", {"ko": "솔라나", "en": "Solana", "ja": "ソラナ", "zh": "Solana"}, True, True),
    ("^KS200", "krfut", "KOSPI200", "KRFUT", {"ko": "코스피200 지수", "en": "KOSPI 200 Index", "ja": "コスピ200指数", "zh": "KOSPI200指数"}, True, False),
    ("069500.KS", "krfut", "069500", "KRFUT", {"ko": "KODEX 200", "en": "KODEX 200 ETF", "ja": "KODEX 200", "zh": "KODEX 200"}, True, True),
    ("114800.KS", "krfut", "114800", "KRFUT", {"ko": "KODEX 인버스", "en": "KODEX Inverse ETF", "ja": "KODEX インバース", "zh": "KODEX 反向ETF"}, True, True),
    ("122630.KS", "krfut", "122630", "KRFUT", {"ko": "KODEX 레버리지", "en": "KODEX Leverage ETF", "ja": "KODEX レバレッジ", "zh": "KODEX 杠杆ETF"}, True, True),
    ("NQ=F", "usfut", "NQ=F", "USFUT", {"ko": "나스닥100 선물", "en": "Nasdaq 100 Futures", "ja": "ナスダック100先物", "zh": "纳斯达克100期货"}, True, True),
    ("ES=F", "usfut", "ES=F", "USFUT", {"ko": "S&P500 선물", "en": "S&P 500 Futures", "ja": "S&P500先物", "zh": "标普500期货"}, True, True),
]

TFS = ["1m", "3m", "5m", "15m", "1d", "1wk"]
INTRA = {"1m", "3m", "5m", "15m"}
IV_SEC = {"1m": 60, "3m": 180, "5m": 300, "15m": 900}
CONT_BACK = {"1m": 20, "3m": 20, "5m": 20, "15m": 1}

SHOWN = 60
FUT = 10
TOTAL = SHOWN + FUT
LOOKBACK = 130  # warm-up bars before the window start (MA120, MACD ...)

REG_WEIGHTS = {
    "range": 0.16, "mild_up": 0.12, "mild_dn": 0.12,
    "pullback": 0.10, "rebound": 0.10,
    "breakout": 0.08, "breakdown": 0.08,
    "fake_up": 0.06, "fake_dn": 0.06,
    "surge": 0.06, "plunge": 0.06,
}
TARGET_PER_TF = {"1m": 36, "3m": 36, "5m": 36, "15m": 36, "1d": 34, "1wk": 34}
MAX_PER_SYM_TF = 3
SPACING = 30  # min bars between two decisions of the same symbol+timeframe
SEED = 20261227


def fetch(sym, interval, rng):
    fn = os.path.join(CACHE, f"{sym.replace('=','_').replace('.','_').replace('-','_').replace('^','_')}_{interval}.json")
    if os.path.exists(fn):
        with open(fn) as f:
            return json.load(f)
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym)}"
           f"?interval={interval}&range={rng}&includePrePost=false")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    last_err = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.load(r)
            res = d["chart"]["result"][0]
            q = res["indicators"]["quote"][0]
            out = {
                "meta": {"tz": res["meta"].get("exchangeTimezoneName", "UTC"),
                         "symbol": res["meta"].get("symbol", sym)},
                "timestamp": res.get("timestamp", []),
                "open": q.get("open", []), "high": q.get("high", []),
                "low": q.get("low", []), "close": q.get("close", []),
                "volume": q.get("volume", []),
            }
            with open(fn, "w") as f:
                json.dump(out, f)
            time.sleep(0.35)
            return out
        except Exception as e:
            last_err = e
            time.sleep(2 + attempt * 2)
    raise RuntimeError(f"fetch failed {sym} {interval}: {last_err}")


def clean_series(raw):
    ts, o, h, l, c, v = [], [], [], [], [], []
    for i in range(len(raw["timestamp"])):
        try:
            ci = raw["close"][i]; oi = raw["open"][i]; hi = raw["high"][i]; li = raw["low"][i]
            if None in (ci, oi, hi, li):
                continue
            vi = raw["volume"][i] if i < len(raw["volume"]) and raw["volume"][i] is not None else 0
            ts.append(int(raw["timestamp"][i]))
            o.append(float(oi)); h.append(float(hi)); l.append(float(li)); c.append(float(ci)); v.append(float(vi))
        except (IndexError, TypeError):
            continue
    return ts, o, h, l, c, v


def resample_3m(ts, o, h, l, c, v):
    """Exact 3-minute OHLCV resample from 1m bars. Only complete buckets (3 consecutive minutes) are kept."""
    out = dict(ts=[], o=[], h=[], l=[], c=[], v=[])
    n = len(ts)
    i = 0
    while i < n:
        b = ts[i] // 180 * 180
        j = i
        while j < n and ts[j] // 180 * 180 == b:
            j += 1
        cnt = j - i
        if cnt == 3 and ts[i] == b and ts[i + 1] == b + 60 and ts[i + 2] == b + 120:
            out["ts"].append(b)
            out["o"].append(o[i])
            out["h"].append(max(h[i], h[i + 1], h[i + 2]))
            out["l"].append(min(l[i], l[i + 1], l[i + 2]))
            out["c"].append(c[i + 2])
            out["v"].append(v[i] + v[i + 1] + v[i + 2])
        i = j
    return out["ts"], out["o"], out["h"], out["l"], out["c"], out["v"]


def sma(xs, p):
    out = [None] * len(xs)
    s = 0.0
    for i, x in enumerate(xs):
        s += x
        if i >= p:
            s -= xs[i - p]
        if i >= p - 1:
            out[i] = s / p
    return out


def ema(xs, p):
    out = [None] * len(xs)
    k = 2.0 / (p + 1)
    prev = None
    for i, x in enumerate(xs):
        if x is None:
            continue
        prev = x if prev is None else x * k + prev * (1 - k)
        out[i] = prev
    return out


def rolling_std(xs, p):
    out = [None] * len(xs)
    for i in range(p - 1, len(xs)):
        seg = xs[i - p + 1:i + 1]
        if any(x is None for x in seg):
            continue
        m = sum(seg) / p
        out[i] = math.sqrt(sum((x - m) ** 2 for x in seg) / p)
    return out


def wilder_rsi(closes, p=14):
    n = len(closes)
    out = [None] * n
    if n <= p:
        return out
    gains = 0.0; losses = 0.0
    for i in range(1, p + 1):
        d = closes[i] - closes[i - 1]
        if d >= 0: gains += d
        else: losses -= d
    ag = gains / p; al = losses / p
    out[p] = 100.0 if al == 0 else 100 - 100 / (1 + ag / al)
    for i in range(p + 1, n):
        d = closes[i] - closes[i - 1]
        g = max(d, 0.0); ls = max(-d, 0.0)
        ag = (ag * (p - 1) + g) / p
        al = (al * (p - 1) + ls) / p
        out[i] = 100.0 if al == 0 else 100 - 100 / (1 + ag / al)
    return out


def wilder_atr(highs, lows, closes, p=14):
    n = len(closes)
    tr = [None] * n
    tr[0] = highs[0] - lows[0]
    for i in range(1, n):
        tr[i] = max(highs[i] - lows[i], abs(highs[i] - closes[i - 1]), abs(lows[i] - closes[i - 1]))
    out = [None] * n
    if n < p + 1:
        return out
    a = sum(tr[1:p + 1]) / p
    out[p] = a
    for i in range(p + 1, n):
        a = (a * (p - 1) + tr[i]) / p
        out[i] = a
    return out


def rolling_vwap(h, l, c, v, p=20):
    n = len(c)
    out = [None] * n
    for i in range(p - 1, n):
        pv = 0.0; vv = 0.0
        for k in range(i - p + 1, i + 1):
            tp = (h[k] + l[k] + c[k]) / 3.0
            pv += tp * v[k]; vv += v[k]
        out[i] = (pv / vv) if vv > 0 else None
    return out


def obv_series(c, v):
    n = len(c)
    out = [0.0] * n
    for i in range(1, n):
        if c[i] > c[i - 1]: out[i] = out[i - 1] + v[i]
        elif c[i] < c[i - 1]: out[i] = out[i - 1] - v[i]
        else: out[i] = out[i - 1]
    return out


def compute_ind(o, h, l, c, v):
    n = len(c)
    ind = {}
    ind["ma5"] = sma(c, 5); ind["ma10"] = sma(c, 10); ind["ma20"] = sma(c, 20)
    ind["ma60"] = sma(c, 60); ind["ma120"] = sma(c, 120)
    sd20 = rolling_std(c, 20)
    ind["bbu"] = [None if (ind["ma20"][i] is None or sd20[i] is None) else ind["ma20"][i] + 2 * sd20[i] for i in range(n)]
    ind["bbl"] = [None if (ind["ma20"][i] is None or sd20[i] is None) else ind["ma20"][i] - 2 * sd20[i] for i in range(n)]
    ind["rsi"] = wilder_rsi(c, 14)
    e12 = ema(c, 12); e26 = ema(c, 26)
    macd = [e12[i] - e26[i] for i in range(n)]
    sig = ema(macd, 9)
    ind["mac"] = macd; ind["msig"] = sig
    ind["atr"] = wilder_atr(h, l, c, 14)
    ind["vma"] = sma(v, 20)
    ind["vwa"] = rolling_vwap(h, l, c, v, 20)
    ind["obv"] = obv_series(c, v)
    return ind


def sigma1_series(c, win=200):
    """Rolling std of 1-bar returns (window up to 200) for z-scoring 10-bar moves."""
    n = len(c)
    r = [0.0] * n
    for i in range(1, n):
        r[i] = c[i] / c[i - 1] - 1.0
    out = [None] * n
    for i in range(31, n):
        lo = max(1, i - win + 1)
        seg = r[lo:i + 1]
        m = sum(seg) / len(seg)
        out[i] = math.sqrt(sum((x - m) ** 2 for x in seg) / len(seg))
    return out


def classify(i, o, h, l, c, ind, sig1):
    cl = c[i]
    s10 = (sig1[i] or 0.0) * math.sqrt(FUT)
    ret10 = c[i + FUT] / cl - 1.0
    z = (ret10 / s10) if s10 > 0 else 0.0
    steps = [c[k] / c[k - 1] - 1.0 for k in range(i + 1, i + FUT + 1)]
    path = sum(abs(x) for x in steps)
    eff = abs(ret10) / path if path > 0 else 0.0
    hh20 = max(h[i - 19:i + 1]); ll20 = min(l[i - 19:i + 1])
    prior_hh = max(h[i - 20:i]); prior_ll = min(l[i - 20:i])
    fhi = max(h[i + 1:i + 4]); flo = min(l[i + 1:i + 4])
    fut_min_l = min(l[i + 1:i + FUT + 1]); fut_max_h = max(h[i + 1:i + FUT + 1])
    ma20 = ind["ma20"][i]; ma60 = ind["ma60"][i]
    trend_up = ma20 > ma60 and cl > ma60
    trend_dn = ma20 < ma60 and cl < ma60
    band = 0.3 * max(s10, 0.002)
    dip = fut_min_l < cl * (1 - band)
    rally = fut_max_h > cl * (1 + band)
    if z >= 1.2: reg = "surge"
    elif z <= -1.2: reg = "plunge"
    elif fhi > hh20 * 1.0005 and c[i + FUT] < cl: reg = "fake_up"
    elif flo < ll20 * 0.9995 and c[i + FUT] > cl: reg = "fake_dn"
    elif cl >= prior_hh * 0.998 and z >= 0.25: reg = "breakout"
    elif cl <= prior_ll * 1.002 and z <= -0.25: reg = "breakdown"
    elif trend_up and dip and ret10 > -0.25 * s10: reg = "pullback"
    elif trend_dn and rally and ret10 < 0.25 * s10: reg = "rebound"
    elif abs(z) < 0.35: reg = "range"
    elif z > 0: reg = "mild_up"
    else: reg = "mild_dn"
    return dict(reg=reg, z=z, ret10=ret10, eff=eff, s10=s10)


def gen_signals(i, o, h, l, c, v, ind, vol_ok, intra, reg, info):
    cl = c[i]
    ma5, ma10, ma20, ma60, ma120 = (ind[k][i] for k in ("ma5", "ma10", "ma20", "ma60", "ma120"))
    rsi = ind["rsi"][i]
    vavg = ind["vma"][i]
    atr = ind["atr"][i]
    vwap = ind["vwa"][i] if vol_ok else None
    volx = (v[i] / vavg) if (vavg and vavg > 0) else 1.0
    if not vol_ok:
        volx = 1.0
    met = {
        "rsi": round(rsi, 1) if rsi is not None else None,
        "ma20d": round((cl / ma20 - 1) * 100, 2),
        "ma60d": round((cl / ma60 - 1) * 100, 2),
        "ma120d": round((cl / ma120 - 1) * 100, 2),
        "volx": round(volx, 1),
        "atr": round(atr / cl * 100, 2) if atr else None,
        "chg5": round((cl / c[i - 5] - 1) * 100, 1),
        "ret10": round(info["ret10"] * 100, 1),
        "z": round(info["z"], 1),
        "vwapd": round((cl / vwap - 1) * 100, 2) if vwap else None,
    }
    if ma5 > ma10 > ma20 > ma60 and cl > ma120: align = "bull"
    elif ma5 < ma10 < ma20 < ma60 and cl < ma120: align = "bear"
    else: align = "mixed"
    met["align"] = align
    bw = ind["bbu"][i] - ind["bbl"][i]
    bbpos = (cl - ind["bbl"][i]) / bw if bw > 0 else 0.5
    met["bbpos"] = round(max(0.0, min(1.0, bbpos)), 2)
    hh = max(h[i - 19:i + 1]); ll = min(l[i - 19:i + 1])
    pos20 = (cl - ll) / (hh - ll) if hh > ll else 0.5
    met["pos20"] = int(round(pos20 * 100))

    ev = []
    if cl < ind["bbl"][i]: ev.append("bb_lower_break")
    elif min(l[i - 1], l[i]) <= min(ind["bbl"][i - 1], ind["bbl"][i]) * 1.003 and cl > o[i]: ev.append("bb_lower_rebound")
    if cl > ind["bbu"][i]: ev.append("bb_upper_break")
    elif max(h[i - 1], h[i]) >= max(ind["bbu"][i - 1], ind["bbu"][i]) * 0.997 and cl < o[i]: ev.append("bb_upper_touch")
    if rsi >= 70: ev.append("rsi_overbought")
    elif rsi <= 30: ev.append("rsi_oversold")
    elif rsi >= 55: ev.append("rsi_strong")
    elif rsi <= 45: ev.append("rsi_weak")
    else: ev.append("rsi_neutral")
    mac = ind["mac"][i]; ms = ind["msig"][i]
    if ind["mac"][i - 1] <= ind["msig"][i - 1] and mac > ms: ev.append("macd_bull_cross")
    if ind["mac"][i - 1] >= ind["msig"][i - 1] and mac < ms: ev.append("macd_bear_cross")
    ev.append("macd_up" if mac > ms else "macd_dn")
    if align == "bull" and met["chg5"] < 0: ev.append("pullback_uptrend")
    elif align == "bear" and met["chg5"] > 0: ev.append("rally_downtrend")
    ev.append("align_" + align)
    ev.append("above_ma20" if cl >= ma20 else "below_ma20")
    ev.append("above_ma60" if cl >= ma60 else "below_ma60")
    ev.append("above_ma120" if cl >= ma120 else "below_ma120")
    if vol_ok and volx >= 1.8: ev.append("vol_spike")
    elif vol_ok and volx <= 0.55: ev.append("vol_quiet")
    if pos20 >= 0.9: ev.append("near_high")
    elif pos20 <= 0.1: ev.append("near_low")
    body = abs(cl - o[i]); rng = h[i] - l[i]
    if rng > 0:
        lower_sh = min(o[i], cl) - l[i]; upper_sh = h[i] - max(o[i], cl)
        if lower_sh > 1.5 * body and lower_sh > 0.5 * rng: ev.append("pin_bull")
        if upper_sh > 1.5 * body and upper_sh > 0.5 * rng: ev.append("pin_bear")
    if vol_ok and intra and vwap:
        ev.append("vwap_above" if cl >= vwap else "vwap_below")
    if vol_ok:
        ev.append("obv_up" if ind["obv"][i] > ind["obv"][i - 9] else "obv_dn")
    if not intra and atr:
        ratios = [ind["atr"][k] / c[k] for k in range(i - 19, i + 1) if ind["atr"][k]]
        av = sum(ratios) / len(ratios) if ratios else 0
        if av > 0:
            if atr / cl > 1.3 * av: ev.append("atr_high")
            elif atr / cl < 0.75 * av: ev.append("atr_low")
    priority = ["bb_lower_rebound", "bb_upper_touch", "bb_lower_break", "bb_upper_break",
                "macd_bull_cross", "macd_bear_cross",
                "rsi_overbought", "rsi_oversold", "pullback_uptrend", "rally_downtrend",
                "vwap_above", "vwap_below",
                "align_bull", "align_bear", "above_ma20", "below_ma20", "above_ma60", "below_ma60",
                "above_ma120", "below_ma120", "pin_bull", "pin_bear", "vol_spike",
                "near_high", "near_low", "macd_up", "macd_dn", "obv_up", "obv_dn",
                "atr_high", "atr_low", "rsi_strong", "rsi_weak", "vol_quiet", "align_mixed", "rsi_neutral"]
    sig = []
    for k in priority:
        if k in ev and k not in sig:
            sig.append(k)
        if len(sig) >= 4:
            break
    sig.append("reg_" + reg)
    return sig, met


def fmt_dt(ts_sec, tzname, tf):
    dt = datetime.fromtimestamp(ts_sec, ZoneInfo(tzname))
    if tf in ("1d", "1wk"):
        return dt.strftime("%Y-%m-%d")
    return dt.strftime("%Y-%m-%d %H:%M")


def dec_for(mkt, px):
    if mkt == "KR": return 0
    if mkt == "KRFUT": return 0 if px >= 1000 else 2
    if mkt == "JP": return 0 if px >= 1000 else 1
    if mkt == "HK": return 2
    if mkt == "US": return 2
    if mkt == "USFUT": return 2 if px < 20000 else 1
    return 1 if px >= 1000 else 2  # CRYPTO


def sigfig_round(x, digits=3):
    if x is None or x == 0: return x
    return round(x, -int(math.floor(math.log10(abs(x)))) + (digits - 1))


def build():
    rnd = random.Random(SEED)
    # ---- collect per (tf, sym) candidate pools ----
    series_cache = {}
    pools = {}   # tf -> sym -> {reg: [cand]}
    meta_of = {}
    reports = []

    def get_series(sym, tf):
        key = (sym, tf)
        if key in series_cache: return series_cache[key]
        if tf == "3m":
            raw = fetch(sym, "1m", "7d")
            tz = raw["meta"]["tz"]
            ts, o, h, l, c, v = clean_series(raw)
            ts, o, h, l, c, v = resample_3m(ts, o, h, l, c, v)
        elif tf == "1m":
            raw = fetch(sym, "1m", "7d"); tz = raw["meta"]["tz"]
            ts, o, h, l, c, v = clean_series(raw)
        elif tf == "5m":
            raw = fetch(sym, "5m", "60d"); tz = raw["meta"]["tz"]
            ts, o, h, l, c, v = clean_series(raw)
        elif tf == "15m":
            raw = fetch(sym, "15m", "60d"); tz = raw["meta"]["tz"]
            ts, o, h, l, c, v = clean_series(raw)
        elif tf == "1d":
            raw = fetch(sym, "1d", "5y"); tz = raw["meta"]["tz"]
            ts, o, h, l, c, v = clean_series(raw)
        else:
            raw = fetch(sym, "1wk", "10y"); tz = raw["meta"]["tz"]
            ts, o, h, l, c, v = clean_series(raw)
        ind = compute_ind(o, h, l, c, v)
        sig1 = sigma1_series(c)
        series_cache[key] = (tz, ts, o, h, l, c, v, ind, sig1)
        return series_cache[key]

    for tf in TFS:
        pools[tf] = {}
        intra = tf in INTRA
        for sym, grp, tk, mkt, names, allow_intra, allow_daily in SYMBOLS:
            if intra and not allow_intra: continue
            if (not intra) and not allow_daily: continue
            try:
                tz, ts, o, h, l, c, v, ind, sig1 = get_series(sym, tf)
            except Exception as e:
                reports.append((tf, sym, "fetch error: %s" % e))
                continue
            n = len(c)
            if n < LOOKBACK + SHOWN + FUT + 5:
                reports.append((tf, sym, "short n=%d" % n))
                continue
            byreg = {}
            max_gap = ((IV_SEC[tf] * 3.0) if grp == "crypto" else (IV_SEC[tf] * 1.6)) if intra else 1e18
            for i in range(LOOKBACK + SHOWN - 1, n - FUT):
                start = i - SHOWN + 1; end = i + FUT + 1
                # basic OHLC sanity
                bad = False
                for k in range(i - 2, end):
                    if h[k] <= l[k] or c[k] <= 0 or o[k] <= 0:
                        bad = True; break
                if bad: continue
                flat = 0
                for k in range(start, end):
                    if h[k] <= l[k]: flat += 1
                    # OHLC consistency (some Yahoo rows have close outside high/low)
                    if c[k] > h[k] + 1e-9 or c[k] < l[k] - 1e-9 or o[k] > h[k] + 1e-9 or o[k] < l[k] - 1e-9:
                        bad = True; break
                if bad: continue
                if flat > 3: continue
                if intra:
                    for k in range(i + 1, end):
                        if ts[k] - ts[k - 1] > max_gap: bad = True; break
                    if bad: continue
                    for k in range(i - CONT_BACK[tf] + 1, i + 1):
                        if ts[k] - ts[k - 1] > max_gap: bad = True; break
                    if bad: continue
                # indicators must be valid for whole window
                ok_ind = True
                for k in range(start, end):
                    if (ind["ma120"][k] is None or ind["bbl"][k] is None or ind["rsi"][k] is None
                            or ind["mac"][k] is None or ind["msig"][k] is None or ind["atr"][k] is None
                            or sig1[k] is None):
                        ok_ind = False; break
                if not ok_ind: continue
                # volume usability
                posvol = sum(1 for k in range(start, end) if v[k] > 0)
                vol_ok = posvol >= 0.9 * TOTAL
                if not vol_ok and grp != "crypto": continue
                info = classify(i, o, h, l, c, ind, sig1)
                byreg.setdefault(info["reg"], []).append(dict(i=i, **info, volok=vol_ok))
            for reg in byreg:
                rnd.shuffle(byreg[reg])
                byreg[reg] = byreg[reg][:25]
            pools[tf][sym] = byreg
            meta_of[(tf, sym)] = (grp, tk, mkt, names, tz)
            reports.append((tf, sym, "n=%d cands=%d regs=%s" % (n, sum(len(x) for x in byreg.values()),
                                                               {k: len(vv) for k, vv in sorted(byreg.items())})))

    # ---- selection per timeframe ----
    picks = []  # (tf, sym, cand)
    for tf in TFS:
        syms = list(pools[tf].keys())
        rnd.shuffle(syms)
        counts = {r: 0 for r in REG_WEIGHTS}
        used = {s: [] for s in syms}
        chosen = {s: 0 for s in syms}
        n_tf = 0

        def avail(sym, reg):
            lst = pools[tf].get(sym, {}).get(reg, [])
            for cd in lst:
                if chosen[sym] >= MAX_PER_SYM_TF: return None
                if all(abs(cd["i"] - u) >= SPACING for u in used[sym]):
                    return cd
            return None

        def take(sym, reg, cd):
            nonlocal n_tf
            picks.append((tf, sym, cd))
            used[sym].append(cd["i"]); chosen[sym] += 1; counts[reg] += 1; n_tf += 1
            # remove chosen (to keep pool consistent)
            pools[tf][sym][reg] = [x for x in pools[tf][sym][reg] if x is not cd]

        # Pass 1: one question per symbol (coverage), picking the most under-represented regime available
        for sym in syms:
            best = None
            for reg, w in REG_WEIGHTS.items():
                cd = avail(sym, reg)
                if cd is None: continue
                deficit = w * (n_tf + 1) - counts[reg]
                if best is None or deficit > best[0]:
                    best = (deficit, reg, cd)
            # randomize among near-top regimes a little: re-evaluate with jitter
            if best is None:
                # fallback: any regime with any candidate, relax spacing
                for reg in REG_WEIGHTS:
                    lst = pools[tf][sym].get(reg, [])
                    if lst and chosen[sym] < MAX_PER_SYM_TF:
                        best = (0, reg, lst[0]); break
            if best:
                take(sym, best[1], best[2])

        # Pass 2: fill up to target, choosing regime with the largest deficit
        while n_tf < TARGET_PER_TF[tf]:
            cands_reg = []
            for reg, w in REG_WEIGHTS.items():
                deficit = w * (n_tf + 1) - counts[reg]
                cands_reg.append((deficit, reg))
            cands_reg.sort(key=lambda x: -x[0])
            added = False
            for deficit, reg in cands_reg:
                if deficit <= 0: break
                options = []
                for sym in syms:
                    cd = avail(sym, reg)
                    if cd is not None: options.append((chosen[sym], rnd.random(), sym, cd))
                if not options: continue
                options.sort(key=lambda x: (x[0], x[1]))
                _, _, sym, cd = options[0]
                take(sym, reg, cd)
                added = True
                break
            if not added:
                break

    # ---- serialize ----
    tf_order = {t: i for i, t in enumerate(TFS)}
    grp_order = {"kr": 0, "us": 1, "cn": 2, "jp": 3, "crypto": 4, "krfut": 5, "usfut": 6}
    sym_order = {s[0]: i for i, s in enumerate(SYMBOLS)}
    picks.sort(key=lambda p: (tf_order[p[0]], grp_order[meta_of[(p[0], p[1])][0]], sym_order.get(p[1], 99), p[2]["i"]))

    out = []
    qid = 0
    for tf, sym, cd in picks:
        grp, tk, mkt, names, tz = meta_of[(tf, sym)]
        tz_, ts, o, h, l, c, v, ind, sig1 = series_cache[(sym, tf)]
        i = cd["i"]; start = i - SHOWN + 1; end = i + FUT + 1
        px = c[i]
        dec = dec_for(mkt, px)
        r = lambda x, d=dec: None if x is None else round(float(x), d)
        vol_ok = bool(cd["volok"])
        intra = tf in INTRA
        sig, met = gen_signals(i, o, h, l, c, v, ind, vol_ok, intra, cd["reg"], cd)
        dtt = fmt_dt(ts[i], tz, tf)
        o_ = [r(x) for x in o[start:end]]
        h_ = [r(x) for x in h[start:end]]
        l_ = [r(x) for x in l[start:end]]
        c_ = [r(x) for x in c[start:end]]
        v_ = [int(round(x)) for x in v[start:end]] if vol_ok else [0] * TOTAL
        ret_pct = round((c_[SHOWN + FUT - 1] / c_[SHOWN - 1] - 1) * 100, 2)
        fut_hi = round((max(h_[SHOWN:]) / c_[SHOWN - 1] - 1) * 100, 2)
        fut_lo = round((min(l_[SHOWN:]) / c_[SHOWN - 1] - 1) * 100, 2)

        # OBV scaled to compact relative values (shape matters, not absolute)
        if vol_ok:
            seg = ind["obv"][start:end]
            rel = [x - seg[0] for x in seg]
            mx = max(abs(x) for x in rel) or 1.0
            scale = 10 ** max(0, int(math.floor(math.log10(mx))) - 2)
            obv_ = [round(x / scale, 1) for x in rel]
            vma_ = [int(round(ind["vma"][k])) if ind["vma"][k] is not None else 0 for k in range(start, end)]
        else:
            obv_ = [0] * TOTAL
            vma_ = [0] * TOTAL
        vwa_ = [r(ind["vwa"][k]) for k in range(start, end)] if (intra and vol_ok) else None
        if not intra or not vol_ok:
            atr_ = [round(ind["atr"][k], max(dec, 1)) for k in range(start, end)] if not intra else None
        else:
            atr_ = None

        ind_out = {
            "ma5": [r(ind["ma5"][k]) for k in range(start, end)],
            "ma10": [r(ind["ma10"][k]) for k in range(start, end)],
            "ma20": [r(ind["ma20"][k]) for k in range(start, end)],
            "ma60": [r(ind["ma60"][k]) for k in range(start, end)],
            "ma120": [r(ind["ma120"][k]) for k in range(start, end)],
            "bbu": [r(ind["bbu"][k]) for k in range(start, end)],
            "bbl": [r(ind["bbl"][k]) for k in range(start, end)],
            "rsi": [round(ind["rsi"][k], 1) for k in range(start, end)],
            "mac": [round(ind["mac"][k], 2) for k in range(start, end)],
            "msig": [round(ind["msig"][k], 2) for k in range(start, end)],
            "vma": vma_,
            "obv": obv_,
        }
        if vwa_ is not None: ind_out["vwa"] = vwa_
        if atr_ is not None: ind_out["atr"] = atr_

        qid += 1
        item = {
            "id": qid, "sym": sym, "tk": tk, "grp": grp, "mkt": mkt,
            "tf": tf, "dt": dtt, "tz": tz, "dec": dec,
            "ts": [int(x) for x in ts[start:end]],
            "names": names,
            "reg": cd["reg"], "ret": ret_pct, "hi": fut_hi, "lo": fut_lo, "vol": 1 if vol_ok else 0,
            "o": o_, "h": h_, "l": l_, "c": c_, "v": v_,
            "i": ind_out, "met": met, "sig": sig,
        }
        out.append(item)

    dataset = {
        "generated": datetime.now(ZoneInfo("UTC")).strftime("%Y-%m-%d %H:%M UTC"),
        "source": "Yahoo Finance chart API",
        "shown": SHOWN, "fut": FUT,
        "groups": ["kr", "us", "cn", "jp", "crypto", "krfut", "usfut"],
        "tfs": TFS,
        "questions": out,
    }
    outp = os.path.join(HERE, "quiz_data_v2.json")
    with open(outp, "w") as f:
        json.dump(dataset, f, ensure_ascii=False, separators=(",", ":"))
    print(f"wrote {outp}: {len(out)} questions, {os.path.getsize(outp)/1024:.0f} KB")

    from collections import Counter
    print("by tf:", dict(Counter(x["tf"] for x in out)))
    print("by grp:", dict(Counter(x["grp"] for x in out)))
    print("by reg:", dict(Counter(x["reg"] for x in out)))
    print("by tf x grp:")
    for tf in TFS:
        print("  ", tf, {g: sum(1 for x in out if x["tf"] == tf and x["grp"] == g) for g in dataset["groups"]})
    print("by tf x reg:")
    for tf in TFS:
        print("  ", tf, dict(Counter(x["reg"] for x in out if x["tf"] == tf)))
    print("corner missing (tf,grp):", [(tf, g) for tf in TFS for g in dataset["groups"]
                                       if sum(1 for x in out if x["tf"] == tf and x["grp"] == g) == 0])
    print("volOk false:", sum(1 for x in out if not x["vol"]), [(x["tf"], x["tk"]) for x in out if not x["vol"]][:40])
    # sanity
    for x in out:
        assert len(x["c"]) == TOTAL and len(x["i"]["ma120"]) == TOTAL and len(x["ts"]) == TOTAL
        calc = (x["c"][-1] / x["c"][SHOWN - 1] - 1) * 100
        assert abs(calc - x["ret"]) < 0.011, (x["id"], calc, x["ret"])
        assert len(x["sig"]) >= 1 and x["sig"][-1].startswith("reg_")
        if x["tf"] in INTRA:
            assert (x.get("i", {}).get("atr") is None) and ("vwa" in x["i"] or not x["vol"])
        else:
            assert "atr" in x["i"] and "vwa" not in x["i"]
    print("sanity OK")
    # average absolute z of picked regimes
    zs = [p[2]["z"] for p in picks]
    print("mean |z| of picks: %.2f" % (sum(abs(z) for z in zs) / len(zs)))
    bad = [r for r in reports if isinstance(r[2], str) and (r[2].startswith("short") or r[2].startswith("fetch"))]
    print("problem combos:", bad)


if __name__ == "__main__":
    build()
