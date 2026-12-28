#!/usr/bin/env python3
"""기술적 지표 계산 (일봉 OHLCV 리스트 기반, 외부 라이브러리 없이 순수 파이썬).

입력 bars: [{'localDate': 'YYYYMMDD', 'openPrice','highPrice','lowPrice','closePrice',
             'accumulatedTradingVolume', ...}, ...] 오래된 날짜 → 최신 날짜 순.
"""
from __future__ import annotations


def sma(vals, n, end=None):
    """vals 의 end 인덱스까지 n개 단순평균. end=None 이면 마지막."""
    if end is None:
        end = len(vals)
    if end < n:
        return None
    return sum(vals[end - n:end]) / n


def stdev(vals, n, end=None):
    if end is None:
        end = len(vals)
    if end < n:
        return None
    w = vals[end - n:end]
    m = sum(w) / n
    return (sum((x - m) ** 2 for x in w) / n) ** 0.5


def ema_series(vals, n):
    """EMA 시리즈(초기값은 첫 n개의 SMA)."""
    out = [None] * len(vals)
    if len(vals) < n:
        return out
    k = 2.0 / (n + 1)
    out[n - 1] = sum(vals[:n]) / n
    for i in range(n, len(vals)):
        out[i] = vals[i] * k + out[i - 1] * (1 - k)
    return out


def rsi_series(closes, period=14):
    """Wilder RSI 시리즈."""
    n = len(closes)
    out = [None] * n
    if n <= period:
        return out
    gains = [0.0] * n
    losses = [0.0] * n
    for i in range(1, n):
        ch = closes[i] - closes[i - 1]
        gains[i] = max(ch, 0.0)
        losses[i] = max(-ch, 0.0)
    ag = sum(gains[1:period + 1]) / period
    al = sum(losses[1:period + 1]) / period
    out[period] = 100.0 if al == 0 else 100 - 100 / (1 + ag / al)
    for i in range(period + 1, n):
        ag = (ag * (period - 1) + gains[i]) / period
        al = (al * (period - 1) + losses[i]) / period
        out[i] = 100.0 if al == 0 else 100 - 100 / (1 + ag / al)
    return out


def atr_series(highs, lows, closes, period=14):
    """Wilder ATR 시리즈."""
    n = len(closes)
    out = [None] * n
    if n <= period:
        return out
    trs = [0.0] * n
    for i in range(1, n):
        trs[i] = max(highs[i] - lows[i], abs(highs[i] - closes[i - 1]), abs(lows[i] - closes[i - 1]))
    atr = sum(trs[1:period + 1]) / period
    out[period] = atr
    for i in range(period + 1, n):
        atr = (atr * (period - 1) + trs[i]) / period
        out[i] = atr
    return out


def bollinger(closes, period=20, mult=2.0):
    """(mid, upper, lower) 시리즈."""
    n = len(closes)
    mid = [None] * n
    up = [None] * n
    lo = [None] * n
    for i in range(period - 1, n):
        m = sum(closes[i - period + 1:i + 1]) / period
        sd = (sum((x - m) ** 2 for x in closes[i - period + 1:i + 1]) / period) ** 0.5
        mid[i] = m
        up[i] = m + mult * sd
        lo[i] = m - mult * sd
    return mid, up, lo


def compute_indicators(bars):
    """최신 시점 지표 묶음을 반환."""
    closes = [float(b["closePrice"]) for b in bars]
    opens = [float(b["openPrice"]) for b in bars]
    highs = [float(b["highPrice"]) for b in bars]
    lows = [float(b["lowPrice"]) for b in bars]
    vols = [float(b.get("accumulatedTradingVolume") or 0) for b in bars]
    n = len(bars)
    rsi = rsi_series(closes, 14)
    atr = atr_series(highs, lows, closes, 14)
    bmid, bup, blo = bollinger(closes, 20, 2.0)

    out = {
        "n": n,
        "close": closes[-1],
        "open": opens[-1],
        "high": highs[-1],
        "low": lows[-1],
        "volume": vols[-1],
        "prev_close": closes[-2] if n >= 2 else None,
        "change_pct": ((closes[-1] / closes[-2] - 1) * 100) if n >= 2 else None,
        "ma5": sma(closes, 5),
        "ma20": sma(closes, 20),
        "ma50": sma(closes, 50),
        "ma60": sma(closes, 60),
        "ma120": sma(closes, 120),
        "ma200": sma(closes, 200),
        "low250": min(lows[-250:]) if n >= 250 else min(lows),
        "high250": max(highs[-250:]) if n >= 250 else max(highs),
        "ma20_series": [sma(closes, 20, end=i + 1) for i in range(n)],
        "ma60_series": [sma(closes, 60, end=i + 1) for i in range(n)],
        "ma120_series": [sma(closes, 120, end=i + 1) for i in range(n)],
        "bb_mid": bmid[-1], "bb_upper": bup[-1], "bb_lower": blo[-1],
        "bb_upper_series": bup, "bb_mid_series": bmid, "bb_lower_series": blo,
        "rsi": rsi[-1], "rsi_series": rsi,
        "atr": atr[-1],
        "high60": max(highs[-60:]) if n >= 60 else (max(highs) if highs else None),
        "low20": min(lows[-20:]) if n >= 20 else (min(lows) if lows else None),
        "high20": max(highs[-20:]) if n >= 20 else (max(highs) if highs else None),
        "vol20_avg": (sum(vols[-21:-1]) / 20.0) if n >= 21 else None,
        "highs": highs, "lows": lows, "closes": closes, "vols": vols,
    }
    out["vol_ratio"] = (out["volume"] / out["vol20_avg"]) if out["vol20_avg"] else None
    out["atr_pct"] = (out["atr"] / closes[-1] * 100) if out["atr"] else None
    out["drawdown_60"] = ((closes[-1] / out["high60"] - 1) * 100) if out["high60"] else None
    # 5거래일 전 대비 기울기 (우상향/하락 판정용)
    out["ma60_up5"] = bool(n >= 66 and out["ma60_series"][-1] > out["ma60_series"][-6])
    out["ma120_up5"] = bool(n >= 126 and out["ma120_series"][-1] > out["ma120_series"][-6])
    out["ma20_up5"] = bool(n >= 26 and out["ma20_series"][-1] > out["ma20_series"][-6])
    out["bb_upper_expanding"] = bool(n >= 21 and bup[-1] > bup[-2])
    return out


def period_return(closes, idx, days):
    """idx 지점 종가 기준 days 거래일 수익률(비율). 데이터 부족 시 None."""
    if idx - days < 0:
        return None
    return closes[idx] / closes[idx - days] - 1.0
