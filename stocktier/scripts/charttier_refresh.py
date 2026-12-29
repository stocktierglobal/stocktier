#!/usr/bin/env python3
"""ChartTier /charttier/ 일일 갱신 — 문제 은행(420) 새 빌드 + Daily Challenge(날짜·10문제) + 초기 HTML 반영.

왜 멈춰 있었나:
  문제 은행(quiz_data_v3.json)은 2026-12-27 05:25 UTC에 한 번 빌드된 뒤 GitHub Actions·run.py 어디에도
  연결돼 있지 않아 `generated`와 정적 요약 카드 날짜(rcDate 2026-12-27)가 그대로 멈춰 있었다.
  이 스크립트는 매일(US 마감 후 파이프라인) 최신 거래일 데이터로 은행을 다시 만들고(기본 7일 지연 시),
  항상 오늘의 Daily Challenge(10문제 · 결정론적 날짜 해시)와 기준 날짜를 페이지에 심는다.

  python3 scripts/charttier_refresh.py                 # 은행이 7일 넘게 오래됐으면 새로 빌드 + 페이지 반영
  python3 scripts/charttier_refresh.py --no-fetch      # 네트워크 없이 기존 은행만 페이지에 반영
  python3 scripts/charttier_refresh.py --force-fetch   # 나이와 무관하게 지금 새로 빌드
  python3 scripts/charttier_refresh.py --daily-date 2026-12-30   # 날짜 지정(기본: 최신 거래일)
Pure stdlib.
"""
import os, sys, json, math, random, time, re, argparse
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                       # stocktier/
SITE = os.path.join(ROOT, "site")
DATA_DIR = os.path.join(ROOT, "data", "charttier")
BANK_JSON = os.path.join(ROOT, "data", "processed", "charttier_quiz_data.json")  # 워크플로 git add 경로(data/processed) 안에 둔다
PAGE_HTML = os.path.join(SITE, "charttier", "index.html")
GLOBAL_JSON = os.path.join(SITE, "data", "global_latest.json")
CACHE = os.environ.get("CHARTTIER_CACHE") or os.path.join(DATA_DIR, "cache")
os.makedirs(CACHE, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import charttier_bank as v2  # noqa: E402
v2.CACHE = CACHE

SHOWN, FUT, TOTAL, LOOKBACK = v2.SHOWN, v2.FUT, v2.TOTAL, v2.LOOKBACK
TFS, INTRA, IV_SEC, CONT_BACK = v2.TFS, v2.INTRA, v2.IV_SEC, v2.CONT_BACK
SYMBOLS, REG_WEIGHTS = v2.SYMBOLS, v2.REG_WEIGHTS
GROUPS = ["kr", "us", "cn", "jp", "crypto", "krfut", "usfut"]
N_PER_COMBO = 10
TOTAL_TARGET = N_PER_COMBO * len(TFS) * len(GROUPS)  # 420
MAX_PER_SYM_COMBO = 5
SPACING = 30
SEED = 20261227
BASE_N = 212          # ids 1..212 는 고정(저장된 데일리 기록 id 보존)
DAILY_N = 10


def clean_num(x):
    """Integral floats -> int to keep the embedded JSON compact (same numeric value in JS)."""
    if isinstance(x, float) and math.isfinite(x) and x == int(x):
        return int(x)
    return x


def pick_targets(total):
    """Largest-remainder rounding of REG_WEIGHTS × total so the targets sum to total."""
    raw = {r: w * total for r, w in REG_WEIGHTS.items()}
    base = {r: int(math.floor(v)) for r, v in raw.items()}
    rem = total - sum(base.values())
    for r in sorted(raw, key=lambda k: (-(raw[k] - base[k]), list(REG_WEIGHTS).index(k)))[:rem]:
        base[r] += 1
    return base


def rebuild_bank(old_bank, quiet=False):
    """기존 은행의 앞 212문제(ids 1..212)는 그대로 두고, 나머지는 최신 Yahoo 데이터로 새로 만든다."""
    def log(*a):
        if not quiet:
            log(*a)
    rnd = random.Random(SEED)
    base = dict(old_bank)
    all_qs = old_bank.get("questions") or []
    assert len(all_qs) >= BASE_N, len(all_qs)
    old_qs = all_qs[:BASE_N]
    assert [q["id"] for q in old_qs] == list(range(1, BASE_N + 1))
    log(f"base: {len(old_qs)} questions (fixed ids 1..{BASE_N})")

    # ---- fetch + indicator series for every symbol × timeframe ----
    series_cache = {}
    def get_series(sym, tf):
        key = (sym, tf)
        if key in series_cache:
            return series_cache[key]
        if tf == "3m":
            raw = v2.fetch(sym, "1m", "7d"); tz = raw["meta"]["tz"]
            ts, o, h, l, c, v = v2.clean_series(raw)
            ts, o, h, l, c, v = v2.resample_3m(ts, o, h, l, c, v)
        elif tf == "1m":
            raw = v2.fetch(sym, "1m", "7d"); tz = raw["meta"]["tz"]
            ts, o, h, l, c, v = v2.clean_series(raw)
        elif tf == "5m":
            raw = v2.fetch(sym, "5m", "60d"); tz = raw["meta"]["tz"]
            ts, o, h, l, c, v = v2.clean_series(raw)
        elif tf == "15m":
            raw = v2.fetch(sym, "15m", "60d"); tz = raw["meta"]["tz"]
            ts, o, h, l, c, v = v2.clean_series(raw)
        elif tf == "1d":
            raw = v2.fetch(sym, "1d", "5y"); tz = raw["meta"]["tz"]
            ts, o, h, l, c, v = v2.clean_series(raw)
        else:
            raw = v2.fetch(sym, "1wk", "10y"); tz = raw["meta"]["tz"]
            ts, o, h, l, c, v = v2.clean_series(raw)
        ind = v2.compute_ind(o, h, l, c, v)
        sig1 = v2.sigma1_series(c)
        series_cache[key] = (tz, ts, o, h, l, c, v, ind, sig1)
        return series_cache[key]

    # ---- existing usage: (sym, tf) -> [decision indices] ----
    used = defaultdict(list)
    combo_count = Counter((q["tf"], q["grp"]) for q in old_qs)
    reg_count = Counter(q["reg"] for q in old_qs)
    for q in old_qs:
        tz, ts, o, h, l, c, v, ind, sig1 = get_series(q["sym"], q["tf"])
        ts2i = {t: k for k, t in enumerate(ts)}
        if q["ts"][SHOWN - 1] not in ts2i:
            log("WARN existing decision ts missing in fresh series", q["id"], q["sym"], q["tf"], q["ts"][SHOWN - 1])
            continue
        used[(q["sym"], q["tf"])].append(ts2i[q["ts"][SHOWN - 1]])

    # ---- candidate pools per (tf, sym) ----
    pools = {}   # (tf, sym) -> {reg: [cand]}
    meta_of = {}  # (tf, sym) -> (grp, tk, mkt, names, tz)
    reports = []
    for tf in TFS:
        for sym, grp, tk, mkt, names, allow_intra, allow_daily in SYMBOLS:
            intra = tf in INTRA
            if intra and not allow_intra:
                continue
            if (not intra) and not allow_daily:
                continue
            try:
                tz, ts, o, h, l, c, v, ind, sig1 = get_series(sym, tf)
            except Exception as e:
                reports.append((tf, sym, "fetch error: %s" % e))
                continue
            n = len(c)
            if n < LOOKBACK + SHOWN + FUT + 5:
                reports.append((tf, sym, "short n=%d" % n))
                pools[(tf, sym)] = {}
                meta_of[(tf, sym)] = (grp, tk, mkt, names, tz)
                continue
            byreg = defaultdict(list)
            max_gap = ((IV_SEC[tf] * 3.0) if grp == "crypto" else (IV_SEC[tf] * 1.6)) if intra else 1e18
            ex_idx = used.get((sym, tf), [])
            for i in range(LOOKBACK + SHOWN - 1, n - FUT):
                start = i - SHOWN + 1; end = i + FUT + 1
                if any(abs(i - u) < SPACING for u in ex_idx):
                    continue
                bad = False
                for k in range(i - 2, end):
                    if h[k] <= l[k] or c[k] <= 0 or o[k] <= 0:
                        bad = True; break
                if bad:
                    continue
                flat = 0
                for k in range(start, end):
                    if h[k] <= l[k]:
                        flat += 1
                    if c[k] > h[k] + 1e-9 or c[k] < l[k] - 1e-9 or o[k] > h[k] + 1e-9 or o[k] < l[k] - 1e-9:
                        bad = True; break
                if bad or flat > 3:
                    continue
                if intra:
                    for k in range(i + 1, end):
                        if ts[k] - ts[k - 1] > max_gap:
                            bad = True; break
                    if bad:
                        continue
                    for k in range(i - CONT_BACK[tf] + 1, i + 1):
                        if ts[k] - ts[k - 1] > max_gap:
                            bad = True; break
                    if bad:
                        continue
                ok_ind = True
                for k in range(start, end):
                    if (ind["ma120"][k] is None or ind["bbl"][k] is None or ind["rsi"][k] is None
                            or ind["mac"][k] is None or ind["msig"][k] is None or ind["atr"][k] is None
                            or sig1[k] is None):
                        ok_ind = False; break
                if not ok_ind:
                    continue
                posvol = sum(1 for k in range(start, end) if v[k] > 0)
                vol_ok = posvol >= 0.9 * TOTAL
                if not vol_ok and grp != "crypto":
                    continue
                info = v2.classify(i, o, h, l, c, ind, sig1)
                byreg[info["reg"]].append(dict(i=i, **info, volok=vol_ok))
            for reg in byreg:
                rnd.shuffle(byreg[reg])
                byreg[reg] = byreg[reg][:40]
            pools[(tf, sym)] = byreg
            meta_of[(tf, sym)] = (grp, tk, mkt, names, tz)

    # ---- fill each combo to 10, steering regimes to the global realistic distribution ----
    sim = dict(base)
    sim["generated"] = datetime.now(ZoneInfo("UTC")).strftime("%Y-%m-%d %H:%M UTC")
    targets = pick_targets(TOTAL_TARGET)
    log("regime targets for", TOTAL_TARGET, ":", targets)
    log("base regime counts:", dict(reg_count))
    new_picks = []  # (tf, sym, cand)

    def candidates_for(tf, grp, taken):
        """Available candidates in this combo, filtered by spacing against live used[] + taken."""
        syms = [s[0] for s in SYMBOLS if s[1] == grp and (tf, s[0]) in pools]
        out = []
        for sym in syms:
            for reg, lst in pools[(tf, sym)].items():
                for cd in lst:
                    i = cd["i"]
                    if any(abs(i - u) < SPACING for u in used[(sym, tf)]):
                        continue
                    out.append((sym, cd))
        return out

    for tf in TFS:
        for grp in GROUPS:
            need = N_PER_COMBO - combo_count[(tf, grp)]
            if need <= 0:
                continue
            syms_in_combo = [s[0] for s in SYMBOLS if s[1] == grp and (tf, s[0]) in pools]
            picked_syms = Counter()
            taken = []
            for _ in range(need):
                cands = candidates_for(tf, grp, taken)
                if not cands:
                    reports.append((tf, grp, "NO CANDIDATE left (need %d)" % need))
                    break
                # regime with the largest remaining global deficit that has an available candidate
                avail_regs = {cd["reg"] for _, cd in cands}
                deficits = {r: targets[r] - reg_count[r] for r in REG_WEIGHTS}
                ordered = sorted(avail_regs, key=lambda r: (-deficits.get(r, -999), list(REG_WEIGHTS).index(r)))
                chosen = None
                for reg in ordered:
                    pool_r = [(sym, cd) for sym, cd in cands if cd["reg"] == reg and picked_syms[sym] < MAX_PER_SYM_COMBO]
                    if not pool_r:
                        continue
                    # balanced across symbols in this combo; prefer nearest regime-deficit>0
                    pool_r.sort(key=lambda sc: (picked_syms[sc[0]], rnd.random()))
                    chosen = pool_r[0]
                    break
                if chosen is None:
                    pool_r = [(sym, cd) for sym, cd in cands if picked_syms[sym] < MAX_PER_SYM_COMBO] or cands
                    pool_r.sort(key=lambda sc: (picked_syms[sc[0]], rnd.random()))
                    chosen = pool_r[0]
                sym, cd = chosen
                new_picks.append((tf, sym, cd))
                used[(sym, tf)].append(cd["i"])
                taken.append(cd["i"])
                picked_syms[sym] += 1
                combo_count[(tf, grp)] += 1
                reg_count[cd["reg"]] += 1

    # ---- serialize new questions with identical schema ----
    qid = max(q["id"] for q in old_qs)
    new_qs = []
    for tf, sym, cd in new_picks:
        grp, tk, mkt, names, tz = meta_of[(tf, sym)]
        tz_, ts, o, h, l, c, v, ind, sig1 = series_cache[(sym, tf)]
        i = cd["i"]; start = i - SHOWN + 1; end = i + FUT + 1
        px = c[i]
        dec = v2.dec_for(mkt, px)
        r = lambda x, d=dec: None if x is None else clean_num(round(float(x), d))
        vol_ok = bool(cd["volok"])
        intra = tf in INTRA
        sig, met = v2.gen_signals(i, o, h, l, c, v, ind, vol_ok, intra, cd["reg"], cd)
        dtt = v2.fmt_dt(ts[i], tz, tf)
        o_ = [r(x) for x in o[start:end]]
        h_ = [r(x) for x in h[start:end]]
        l_ = [r(x) for x in l[start:end]]
        c_ = [r(x) for x in c[start:end]]
        v_ = [int(round(x)) for x in v[start:end]] if vol_ok else [0] * TOTAL
        ret_pct = round((c_[SHOWN + FUT - 1] / c_[SHOWN - 1] - 1) * 100, 2)
        fut_hi = round((max(h_[SHOWN:]) / c_[SHOWN - 1] - 1) * 100, 2)
        fut_lo = round((min(l_[SHOWN:]) / c_[SHOWN - 1] - 1) * 100, 2)
        if vol_ok:
            seg = ind["obv"][start:end]
            rel = [x - seg[0] for x in seg]
            mx = max(abs(x) for x in rel) or 1.0
            scale = 10 ** max(0, int(math.floor(math.log10(mx))) - 2)
            obv_ = [clean_num(round(x / scale, 1)) for x in rel]
            vma_ = [int(round(ind["vma"][k])) if ind["vma"][k] is not None else 0 for k in range(start, end)]
        else:
            obv_ = [0] * TOTAL
            vma_ = [0] * TOTAL
        vwa_ = [r(ind["vwa"][k]) for k in range(start, end)] if (intra and vol_ok) else None
        if not intra or not vol_ok:
            atr_ = [clean_num(round(ind["atr"][k], max(dec, 1))) for k in range(start, end)] if not intra else None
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
            "rsi": [clean_num(round(ind["rsi"][k], 1)) for k in range(start, end)],
            "mac": [clean_num(round(ind["mac"][k], 2)) for k in range(start, end)],
            "msig": [clean_num(round(ind["msig"][k], 2)) for k in range(start, end)],
            "vma": vma_,
            "obv": obv_,
        }
        if vwa_ is not None:
            ind_out["vwa"] = vwa_
        if atr_ is not None:
            ind_out["atr"] = atr_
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
        new_qs.append(item)

    out_qs = old_qs + new_qs
    sim["questions"] = out_qs
    sim["generated"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    # ---- report + sanity ----
    log(f"wrote {OUT_JSON}: {len(out_qs)} questions, {os.path.getsize(OUT_JSON)/1024:.0f} KB "
          f"({os.path.getsize(OUT_JSON)/1024/1024:.2f} MiB)")
    log("by tf:", dict(Counter(x["tf"] for x in out_qs)))
    log("by grp:", dict(Counter(x["grp"] for x in out_qs)))
    log("by reg:", dict(Counter(x["reg"] for x in out_qs)))
    log("targets:", targets)
    log("new reg:", dict(Counter(x["reg"] for x in new_qs)))
    log("by tf x grp:")
    for tf in TFS:
        log("  ", tf, {g: sum(1 for x in out_qs if x["tf"] == tf and x["grp"] == g) for g in GROUPS})
    log("by sym:", dict(Counter(x["sym"] for x in out_qs)))
    log("vol=0 (crypto only):", sum(1 for x in out_qs if not x["vol"]),
          sorted({x["grp"] for x in out_qs if not x["vol"]}))
    bad_corner = [(tf, g) for tf in TFS for g in GROUPS
                  if sum(1 for x in out_qs if x["tf"] == tf and x["grp"] == g) != N_PER_COMBO]
    log("combos not at 10:", bad_corner)
    assert len(out_qs) == TOTAL_TARGET, len(out_qs)
    assert len({x["id"] for x in out_qs}) == len(out_qs)
    assert len({(x["sym"], x["tf"], x["ts"][0]) for x in out_qs}) == len(out_qs), "duplicate window"
    for x in out_qs:
        assert len(x["c"]) == TOTAL and len(x["i"]["ma120"]) == TOTAL and len(x["ts"]) == TOTAL, x["id"]
        calc = (x["c"][-1] / x["c"][SHOWN - 1] - 1) * 100
        assert abs(calc - x["ret"]) < 0.011, (x["id"], calc, x["ret"])
        assert len(x["sig"]) >= 1 and x["sig"][-1].startswith("reg_") and x["sig"][-1] == "reg_" + x["reg"], x["id"]
        if x["tf"] in INTRA:
            assert (x.get("i", {}).get("atr") is None) and ("vwa" in x["i"] or not x["vol"]), x["id"]
        else:
            assert "atr" in x["i"] and "vwa" not in x["i"], x["id"]
        assert all(v is not None for v in x["i"]["ma120"]), x["id"]
    # spacing check for new questions vs everything in the same sym+tf
    bad_sp = 0
    for tf, sym, cd in new_picks:
        peers = sorted(p[2]["i"] for p in new_picks if p[0] == tf and p[1] == sym)
        peers += used.get((sym, tf), [])
    # spacing check: recompute from output timestamps using the base index map
    for tf in TFS:
        for sym in {s[0] for s in SYMBOLS}:
            arr = [q for q in out_qs if q["tf"] == tf and q["sym"] == sym]
            if len(arr) < 2:
                continue
            tz_, ts, *_ = series_cache.get((sym, tf), (None,))
            if ts is None:
                continue
            ts2i = {t: k for k, t in enumerate(ts)}
            idxs = sorted(ts2i.get(q["ts"][SHOWN - 1], -9999) for q in arr)
            ok_idx = [v for v in idxs if v >= 0]
            for a, b in zip(ok_idx, ok_idx[1:]):
                if b - a < 20:
                    bad_sp += 1
    log("spacing violations (<20 bars):", bad_sp)
    log("mean |z| of new picks: %.2f" % (sum(abs(p[2]["z"]) for p in new_picks) / max(1, len(new_picks))))
    log("problem reports:", [r for r in reports if len(r) > 2 and (isinstance(r[2], str))][:30])
    return sim



# ---------------------------------------------------------------------------
# Daily Challenge — 클라이언트 JS(dailyPicks)와 같은 결정론적 선택을 파이썬으로 재현
# ---------------------------------------------------------------------------
def _to_i32(v):
    v &= 0xFFFFFFFF
    return v - 0x100000000 if v & 0x80000000 else v


def _imul(a, b):
    return _to_i32((a & 0xFFFFFFFF) * (b & 0xFFFFFFFF))


def _hash_str(s):
    h = 2166136261
    for ch in s:
        h ^= ord(ch) & 0xFFFF
        h = (h * 16777619) & 0xFFFFFFFF
    return h


def _mulberry32(a):
    a = _to_i32(a)

    def nxt():
        nonlocal a
        a = _to_i32(a + 0x6D2B79F5)
        u = a & 0xFFFFFFFF
        x = _imul(u ^ (u >> 15), 1 | u)      # Math.imul(a ^ a >>> 15, 1 | a)
        ux = x & 0xFFFFFFFF
        m = _imul(ux ^ (ux >> 7), 61 | ux)   # Math.imul(x ^ x >>> 7, 61 | x)
        x = _to_i32(_to_i32(x + m) ^ x)
        ux = x & 0xFFFFFFFF
        return ((ux ^ (ux >> 14)) & 0xFFFFFFFF) / 4294967296

    return nxt


def daily_picks(questions, date_str):
    """JS dailyPicks(dateStr) 와 동일: 6타임프레임×서로 다른 자산군 → 7번째 자산군 → 나머지 빈 조합 채우기."""
    rnd = _mulberry32(_hash_str("cq3-daily-v1-" + date_str))
    idx = list(range(len(questions)))
    for i in range(len(idx) - 1, 0, -1):
        j = int(rnd() * (i + 1))
        idx[i], idx[j] = idx[j], idx[i]
    picked, tf_n, grp_n, combo = [], {}, {}, {}

    def has(qid):
        return qid in picked

    def add(q):
        picked.append(q["id"])
        tf_n[q["tf"]] = tf_n.get(q["tf"], 0) + 1
        grp_n[q["grp"]] = grp_n.get(q["grp"], 0) + 1
        combo[q["tf"] + "|" + q["grp"]] = 1

    for _ in range(6):
        for i in idx:
            q = questions[i]
            if has(q["id"]) or tf_n.get(q["tf"]) or grp_n.get(q["grp"]):
                continue
            add(q)
            break
    for i in idx:
        q = questions[i]
        if has(q["id"]) or grp_n.get(q["grp"]):
            continue
        add(q)
        break
    while len(picked) < DAILY_N:
        best, best_score = None, None
        for i in idx:
            q = questions[i]
            if has(q["id"]):
                continue
            if combo.get(q["tf"] + "|" + q["grp"]):
                continue
            score = tf_n.get(q["tf"], 0) * 10 + grp_n.get(q["grp"], 0) * 10
            if best_score is None or score < best_score:
                best_score, best = score, q
        if best is None:
            for i in idx:
                q = questions[i]
                if not has(q["id"]):
                    best = q
                    break
        add(best)
    return picked


def latest_trading_date():
    """사이트 전체 데이터(global_latest.json)의 가장 최근 기준일 — '최신 거래일'."""
    try:
        d = json.load(open(GLOBAL_JSON, encoding="utf-8"))
        dates = [((m or {}).get("base_date") or "") for m in ((d.get("meta") or {}).get("markets") or {}).values()]
        dates = [x[:10] for x in dates if x]
        if dates:
            return max(dates)
    except Exception:  # noqa: BLE001
        pass
    return datetime.now(ZoneInfo("Asia/Seoul")).strftime("%Y-%m-%d")


def stamp_bank(bank, daily_date=None):
    """은행에 daily(date·picks)와 updated를 기록하고 최신 거래일 날짜를 돌려준다."""
    dd = daily_date or latest_trading_date()
    qs = bank.get("questions") or []
    picks = daily_picks(qs, dd)
    bank["daily"] = {"date": dd, "picks": picks}
    bank["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return dd, picks


def apply_to_page(bank, quiet=False):
    """site/charttier/index.html 의 인라인 quizData JSON 과 정적 rcDate 기본값을 갱신한다."""
    html = open(PAGE_HTML, encoding="utf-8").read()
    m = re.search(r'(<script[^>]*id="quizData"[^>]*>)(.*?)(</script>)', html, re.S)
    assert m, "quizData script block not found in charttier/index.html"
    payload = json.dumps(bank, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = html[:m.start(2)] + payload + html[m.end(2):]
    dd = (bank.get("daily") or {}).get("date") or ""
    if dd:
        html2, n = re.subn(r'(<span class="rc-date mono" id="rcDate">)[^<]*(</span>)', lambda mm: mm.group(1) + dd + mm.group(2), html, count=1)
        assert n == 1, "rcDate span not found"
        html = html2
    with open(PAGE_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    if not quiet:
        print(f"  charttier page: quizData {len(payload) / 1024:.0f} KB · daily {dd} · picks {len((bank.get('daily') or {}).get('picks') or [])} · generated {bank.get('generated')}")
    return len(payload)


def _bank_age_days(bank):
    g = str(bank.get("generated") or "")
    try:
        dt = datetime.strptime(g[:16], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
        return (datetime.now(timezone.utc) - dt).total_seconds() / 86400.0
    except Exception:  # noqa: BLE001
        return 1e9


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-fetch", action="store_true", help="네트워크 없이 기존 은행만 페이지에 반영")
    ap.add_argument("--force-fetch", action="store_true", help="은행 나이와 무관하게 지금 새로 빌드")
    ap.add_argument("--if-stale-days", type=float, default=0.0, help="은행이 이 일수보다 오래됐을 때만 새로 빌드 (0=항상)")
    ap.add_argument("--daily-date", default="", help="Daily Challenge 날짜 지정 (기본: 최신 거래일)")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    bank = json.load(open(BANK_JSON, encoding="utf-8"))
    age = _bank_age_days(bank)
    want_refresh = (not args.no_fetch) and (args.force_fetch or args.if_stale_days <= 0 or age >= args.if_stale_days)
    if want_refresh:
        if not args.quiet:
            print(f"=== ChartTier 문제 은행 재빌드 (generated {bank.get('generated')} · {age:.1f}일 경과) ===")
        try:
            bank = rebuild_bank(bank, quiet=args.quiet)
            with open(BANK_JSON, "w", encoding="utf-8") as f:
                json.dump(bank, f, ensure_ascii=False, separators=(",", ":"))
            if not args.quiet:
                print(f"  wrote {os.path.relpath(BANK_JSON, ROOT)}: {len(bank['questions'])} questions · generated {bank.get('generated')}")
        except Exception as exc:  # noqa: BLE001
            print(f"  [warn] 문제 은행 재빌드 실패({exc}) — 기존 은행으로 페이지만 갱신합니다.")
    elif not args.quiet:
        print(f"=== ChartTier Daily Challenge 갱신 (은행 {bank.get('generated')} · {age:.1f}일 경과 · 재빌드 생략) ===")

    dd, picks = stamp_bank(bank, args.daily_date or None)
    with open(BANK_JSON, "w", encoding="utf-8") as f:
        json.dump(bank, f, ensure_ascii=False, separators=(",", ":"))
    apply_to_page(bank, quiet=args.quiet)
    if not args.quiet:
        print(f"  Daily Challenge {dd}: {picks}")


if __name__ == "__main__":
    main()
