#!/usr/bin/env python3
"""Stocktier ETF 성적표 트래커 — 일반 ETF 120거래일 · 레버리지·인버스 60거래일 단순 보유.

  python3 etf_tracker.py --update            # (최초 1회) 시드 스냅샷 생성 + 오늘 스냅샷 기록 + 만기 정산 → site/etf/data/track_record.json
  python3 etf_tracker.py --update --offline-dir /path   # 개발용: 기존 CSV 캐시 사용

규칙:
  · 매 거래일 종가 기준 전 종목 등급 스냅샷(진입가 = 해당 종가, 수익률 계산은 배당 재투자 조정 종가)
  · 만기: 진입 후 H번째 거래일(일반 120 · 레버리지·인버스 60) 조정 종가로 단순 보유 만료 정산
  · 수익률 = (만기 조정 종가 ÷ 진입 조정 종가 − 1) × 100 · 승률 = 수익률 > 0 비중
  · 레버리지·인버스는 최대 B등급 상한 유지 — 60거래일 기준만 집계
상태: data/processed/etf_tracker_state.json (스냅샷 원본) · 공개: site/etf/data/track_record.json
"""
from __future__ import annotations

import argparse
import bisect
import datetime as dt
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import etf_universe as U  # noqa: E402
import etf_run as E  # noqa: E402

PROC = os.path.join(ROOT, "data", "processed")
STATE = os.path.join(PROC, "etf_tracker_state.json")
OUT = os.path.join(ROOT, "site", "etf", "data", "track_record.json")
NOW_KST = dt.timezone(dt.timedelta(hours=9))
SEED_DAYS = 125


def _load(p, default=None):
    if not os.path.exists(p):
        return default
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return default


def _load_frames(markets, offline_dir=None):
    frames = {}
    for mk in markets:
        ids = U.ids_of(mk)
        syms = ids if mk == "US" else [c + ".KS" for c in ids]
        idx = [i["symbol"] for i in (U.US_INDICES if mk == "US" else U.KR_INDICES)]
        bench = list((U.BENCH_US if mk == "US" else U.BENCH_KR).values())
        need = list(dict.fromkeys(syms + idx + bench))
        print(f"[tracker] {mk} 일봉 {len(need)}심볼…", flush=True)
        raw = E.fetch_daily(need, offline_dir=offline_dir)
        fr = {}
        for sym, df in raw.items():
            if len(df) < 30:
                continue
            if mk == "KR" and sym.endswith(".KS") and not sym.startswith("^"):
                fr[sym[:-3]] = E.build_frame(df)
            else:
                fr[sym] = E.build_frame(df)
        frames[mk] = E.trim_intraday_kr(fr) if mk == "KR" else fr
    return frames


def _slice_frames(fr, d):
    """프레임 dict → 날짜 d까지의 슬라이스 dict (마지막 행 = d 이하 최신)."""
    out = {}
    for k, f in fr.items():
        dates = f["date"].values
        i = int(np.searchsorted(dates, d, side="right")) - 1
        if i >= 0:
            out[k] = f.iloc[:i + 1]
    return out


def _adj_at(fr, key, d):
    f = fr.get(key)
    if f is None:
        return None
    dates = f["date"].values
    i = int(np.searchsorted(dates, d, side="right")) - 1
    if i < 0:
        return None
    return i, float(f["adj_close"].values[i]), str(dates[i])


def build_seed_snapshot(mk, fr, metas, cfg, dates):
    snaps = []
    for d in dates:
        sub = _slice_frames(fr, d)
        out = E.compute_market(mk, sub, metas, cfg)
        if out["meta"]["base_date"] != d:
            continue
        rows = []
        for s in out["stocks"]:
            a = _adj_at(fr, s["ticker"], d)
            if a is None:
                continue
            rows.append([s["ticker"], s["grade"], s["score"], s["close"], round(a[1], 6)])
        snaps.append({"d": d, "m": mk, "r": rows})
        print(f"  [seed {mk}] {d} · {len(rows)}종목", flush=True)
    return snaps


def snapshot_from_latest(mk, data, fr):
    """최신 시장 데이터(latest.json) → 오늘 스냅샷 행."""
    d = data["meta"]["base_date"]
    rows = []
    for s in data["stocks"]:
        a = _adj_at(fr, s["ticker"], d)
        if a is None:
            continue
        # 최신 행이 base_date와 다르면(장 휴장 등) 최신 행 기준 조정 종가 사용
        rows.append([s["ticker"], s["grade"], s["score"], s["close"], round(a[1], 6)])
    return {"d": d, "m": mk, "r": rows}


def _stats(vals):
    v = np.asarray([x for x in vals if x is not None and np.isfinite(x)], dtype=float)
    n = len(v)
    if n == 0:
        return {"n": 0, "avg": None, "win": None, "tail10": None}
    s = np.sort(v)
    k = max(1, int(np.floor(n * 0.10)))
    return {"n": int(n), "avg": round(float(v.mean()), 2), "win": round(float((v > 0).mean() * 100), 1),
            "tail10": round(float(s[:k].mean()), 2)}


def compute_track(state, frames, metas):
    latest = {}
    for mk in ("US", "KR"):
        p = os.path.join(ROOT, "site", "etf", "data", f"{mk.lower()}_latest.json")
        d = _load(p)
        if d:
            latest[mk] = d
    univ = {}
    for mk in ("US", "KR"):
        for e in U.market_universe(mk):
            key = e["ticker"] if mk == "US" else e["code"]
            univ[(mk, key)] = e
    # 종목별 마지막 조정 종가·날짜
    last_adj = {}
    for mk in ("US", "KR"):
        for key in U.ids_of(mk):
            f = frames[mk].get(key)
            if f is not None and len(f):
                last_adj[(mk, key)] = (float(f["adj_close"].values[-1]), str(f["date"].values[-1]))

    closed = []   # dicts
    open_stats = {"all": [], "by_grade": {}, "by_group": {}, "by_market": {}}
    closed_stats = {"all": [], "by_grade": {}, "by_group": {}, "by_market": {}}
    cur_snap = {mk: None for mk in ("US", "KR")}
    for mk in ("US", "KR"):
        snaps = [s for s in state["snapshots"] if s["m"] == mk]
        if snaps:
            cur_snap[mk] = max(snaps, key=lambda s: s["d"])
    for snap in state["snapshots"]:
        mk = snap["m"]; d = snap["d"]
        fr = frames[mk]
        for row in snap["r"]:
            key, grade, score, close, entry_adj = row[0], row[1], row[2], row[3], row[4]
            e = univ.get((mk, key))
            if e is None:
                continue
            group = e["group"]
            lever = group in U.LEVERAGE_GROUPS
            H = U.HORIZON_LEVERAGE if lever else U.HORIZON_DEFAULT
            f = fr.get(key)
            if f is None:
                continue
            dates = f["date"].values
            i0 = int(np.searchsorted(dates, d, side="left"))
            if i0 >= len(dates) or str(dates[i0]) != d:
                i0 = int(np.searchsorted(dates, d, side="right")) - 1
            if i0 < 0:
                continue
            i1 = i0 + H
            adj = f["adj_close"].values
            if i1 < len(dates):
                ret = (float(adj[i1]) / float(entry_adj) - 1.0) * 100.0
                closed.append({"ticker": key, "market": mk, "name": e["name"], "group": group, "grade": grade, "date": d,
                               "entry": close, "exit": float(f["close"].values[i1]), "exit_date": str(dates[i1]),
                               "ret": round(ret, 2), "horizon": H})
                closed_stats["all"].append(ret)
                closed_stats["by_grade"].setdefault(grade, []).append(ret)
                closed_stats["by_group"].setdefault(group, []).append(ret)
                closed_stats["by_market"].setdefault(mk, []).append(ret)
            else:
                la = last_adj.get((mk, key))
                if la is None:
                    continue
                ret = (la[0] / float(entry_adj) - 1.0) * 100.0
                open_stats["all"].append(ret)
                open_stats["by_grade"].setdefault(grade, []).append(ret)
                open_stats["by_group"].setdefault(group, []).append(ret)
                open_stats["by_market"].setdefault(mk, []).append(ret)

    # ---- 공개 JSON
    cur_list = []
    for mk in ("US", "KR"):
        sn = cur_snap[mk]
        if not sn:
            continue
        d = sn["d"]
        fr = frames[mk]
        for row in sn["r"]:
            key, grade, score, close, entry_adj = row[0], row[1], row[2], row[3], row[4]
            e = univ.get((mk, key)); f = fr.get(key)
            if e is None or f is None:
                continue
            lever = e["group"] in U.LEVERAGE_GROUPS
            H = U.HORIZON_LEVERAGE if lever else U.HORIZON_DEFAULT
            dates = f["date"].values
            i0 = int(np.searchsorted(dates, d, side="left"))
            if i0 >= len(dates) or str(dates[i0]) != d:
                i0 = int(np.searchsorted(dates, d, side="right")) - 1
            i_last = len(dates) - 1
            day_i1 = min(i_last, i0 + H)
            due = str(dates[day_i1]) if day_i1 < len(dates) else ""
            ret = (float(f["adj_close"].values[i_last]) / float(entry_adj) - 1.0) * 100.0
            cur_list.append({"ticker": key, "market": mk, "name": e["name"], "group": e["group"], "grade": grade, "score": score,
                             "date": d, "entry": close, "currency": "USD" if mk == "US" else "KRW", "decimals": 2 if mk == "US" else 0,
                             "due_date": due, "days_left": int(max(0, H - (i_last - i0))), "ret": round(ret, 2), "horizon": H})
    cur_list.sort(key=lambda r: (r["grade"], -r["score"]))
    closed_sorted = sorted(closed, key=lambda r: (r["exit_date"], r["date"]), reverse=True)
    closed_list = []
    for r in closed_sorted[:400]:
        closed_list.append({"ticker": r["ticker"], "market": r["market"], "name": r["name"], "group": r["group"], "grade": r["grade"],
                            "date": r["date"], "entry": r["entry"], "exit": r["exit"], "exit_date": r["exit_date"], "ret": r["ret"],
                            "currency": "USD" if r["market"] == "US" else "KRW", "decimals": 2 if r["market"] == "US" else 0})

    def table(stats):
        out = []
        for g in ("S", "A", "B", "C"):
            c = _stats(stats["by_grade"].get(g, []))
            o = _stats(open_stats["by_grade"].get(g, []))
            out.append({"grade": g, "n": c["n"], "avg": c["avg"], "win": c["win"], "tail10": c["tail10"], "open_n": o["n"], "open_avg": o["avg"], "open_win": o["win"]})
        return out

    def group_table():
        out = []
        for mk in ("US", "KR"):
            for g in (U.US_GROUPS if mk == "US" else U.KR_GROUPS):
                c = _stats(closed_stats["by_group"].get(g, []))
                o = _stats(open_stats["by_group"].get(g, []))
                out.append({"market": mk, "group": g, "n": c["n"], "avg": c["avg"], "win": c["win"], "tail10": c["tail10"], "open_n": o["n"], "open_avg": o["avg"]})
        return out

    ca = _stats(closed_stats["all"]); oa = _stats(open_stats["all"])
    all_dates = sorted([s["d"] for s in state["snapshots"]])
    tr = {
        "version": 1,
        "generated_at": dt.datetime.now(NOW_KST).strftime("%Y-%m-%dT%H:%M:%S+09:00"),
        "generated_label": dt.datetime.now(NOW_KST).strftime("%Y-%m-%d %H:%M KST"),
        "seed_start": all_dates[0] if all_dates else "", "last_date": all_dates[-1] if all_dates else "",
        "snapshots": len(state["snapshots"]),
        "horizons": {"default": U.HORIZON_DEFAULT, "leverage": U.HORIZON_LEVERAGE},
        "summary": {
            "total": ca["n"] + oa["n"], "closed": ca["n"], "open": oa["n"],
            "avg_closed": ca["avg"], "win_closed": ca["win"], "tail10_closed": ca["tail10"],
            "avg_open": oa["avg"], "win_open": oa["win"],
        },
        "by_grade": table(closed_stats),
        "by_group": group_table(),
        "by_market": [{"market": mk, "closed": _stats(closed_stats["by_market"].get(mk, []))["n"], "avg": _stats(closed_stats["by_market"].get(mk, []))["avg"],
                       "win": _stats(closed_stats["by_market"].get(mk, []))["win"], "open": _stats(open_stats["by_market"].get(mk, []))["n"],
                       "open_avg": _stats(open_stats["by_market"].get(mk, []))["avg"]} for mk in ("US", "KR")],
        "open": cur_list, "closed": closed_list,
    }
    return tr


def _prune_state(state):
    """현재 유니버스에 없는 티커의 스냅샷 행을 State에서도 제거한다."""
    keep = {mk: set(U.ids_of(mk)) for mk in ("US", "KR")}
    removed = 0
    kept = []
    for s in state.get("snapshots", []):
        mk = s.get("m")
        if mk not in keep:
            continue
        rows = [r for r in s.get("r", []) if r and r[0] in keep[mk]]
        removed += len(s.get("r", [])) - len(rows)
        if rows:
            s["r"] = rows
            kept.append(s)
    state["snapshots"] = kept
    return removed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--update", action="store_true")
    ap.add_argument("--offline-dir", default=None)
    ap.add_argument("--no-refresh", action="store_true")
    ap.add_argument("--seed-days", type=int, default=SEED_DAYS)
    ap.add_argument("--reseed", action="store_true", help="스냅샷 상태를 버리고 시드부터 다시 생성")
    args = ap.parse_args()
    if not args.update:
        print("usage: etf_tracker.py --update [--offline-dir DIR]")
        sys.exit(1)
    os.makedirs(PROC, exist_ok=True)
    cfg = E._load_cfg()
    state = None if args.reseed else _load(STATE)
    if not state or not state.get("snapshots"):
        state = {"version": 1, "snapshots": [], "seeded": {}}
    pruned = _prune_state(state)
    if pruned:
        print(f"[tracker] 유니버스 밖 종목 스냅샷 행 {pruned}개 제거", flush=True)
    markets = ("US", "KR")
    frames = _load_frames(markets, offline_dir=args.offline_dir)
    need_seed = [mk for mk in markets if not state.get("seeded", {}).get(mk)]
    metas = {}
    for mk in need_seed:  # 시드에만 메타(보수율·배당률)가 필요 — 일상 갱신에서는 생략
        metas[mk] = E.load_metadata(mk, offline_dir=args.offline_dir, refresh=not args.no_refresh)

    # 1) 시드 (시장별 최초 1회)
    for mk in need_seed:
        cal_key = "SPY" if mk == "US" else "069500"
        cal = frames[mk][cal_key]["date"].tolist()
        dates = cal[-args.seed_days:]
        print(f"[tracker] {mk} 시드 스냅샷 {len(dates)}거래일 ({dates[0]}~{dates[-1]})", flush=True)
        snaps = build_seed_snapshot(mk, frames[mk], metas[mk], cfg, dates)
        state["snapshots"].extend(snaps)
        state.setdefault("seeded", {})[mk] = True

    # 2) 최신 스냅샷 기록 (아직 없는 날짜만)
    have = {(s["m"], s["d"]) for s in state["snapshots"]}
    for mk in markets:
        data = _load(os.path.join(ROOT, "site", "etf", "data", f"{mk.lower()}_latest.json"))
        if not data:
            continue
        d = data["meta"]["base_date"]
        if (mk, d) in have:
            continue
        snap = snapshot_from_latest(mk, data, frames[mk])
        state["snapshots"].append(snap)
        print(f"[tracker] {mk} 오늘 스냅샷 추가 {d} · {len(snap['r'])}종목", flush=True)

    state["snapshots"].sort(key=lambda s: (s["m"], s["d"]))
    json.dump(state, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    tr = compute_track(state, frames, {})
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(json.dumps(tr, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
    s = tr["summary"]
    print(f"[tracker] 스냅샷 {tr['snapshots']}개 · 관측 {s['total']} (만기 {s['closed']} · 진행 {s['open']})")
    print(f"          만기 평균 {s['avg_closed']}% · 승률 {s['win_closed']}% · 진행 평가 {s['avg_open']}%")
    for r in tr["by_grade"]:
        print(f"   {r['grade']}: 만기 n={r['n']} avg={r['avg']}% win={r['win']}% tail10={r['tail10']}% | 진행 n={r['open_n']} avg={r['open_avg']}%")
    print(f"  저장: {os.path.relpath(OUT, os.path.dirname(ROOT))} ({os.path.getsize(OUT) / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
