"""V1 judge for swings_order_fix on real days (tester3, 9 Dec 2026).

Usage: python3 judge/recount_real.py first|second VERDICT.parquet
Halves (answers.toml halves): first = Oct-Dec 2025, second = Jan-Mar 2026, by the guard's day (d0 owns (d0, d0+86400]).
Days, fixed before any run: for every coin of guard_v9g.COINS whose SWINGS_V0_1 numbers file exists, random.Random(SEED + half
number) draws DAYS_PER_COIN of the coin's guard_v9g ALLOWED_CD days inside the half (the T2 run days of BTC left out). The tool runs
as the card's command (testlab/.venv python, no --link) into a scratch out root, one run per coin, the coins side by side.
The recount runs in a child process with testlab/.venv_analysis python and never imports src/: it reads the stored V0_1 rows
of each drawn day and the stored C13.S02 high / C13.S03 low bars of that day and the BACK_DAYS days before it (the allowed
ones) through guard_v9g open_numbers.
Measure (answers.toml measure): minute-sizes whose SWINGS_V0_2 point list is out of order (times not strictly falling, a point
after the row's minute, kinds not alternating, NaN not matching t -1) or holds a known point that is not its own minute bar's
high (HIGH) or low (LOW), or not the extreme bar of its span (between the neighbouring points; the newer side of start is ext)
on the stored bars of allowed days. Ruling 21 point b and ruling 23: a span reaching into a refused day is judged over its
allowed bars, never skipped; a known point whose own minute is not on an allowed bar, or whose span has no allowed bar, is a
fault. Only a point or span reaching before the BACK_DAYS read window is counted as skipped (no bars were read there).
Each coin-day also checks: exit 0, its rows are exactly the stored V0_1 minutes of the day, and t, close, high, low, dir, age,
size, back are copied as stored with the same types.
Verdict: one row per coin-day: half, coin, day, exit, rows, minute_sizes, bad_order, bad_extreme, points_checked,
points_skipped, copy_bad, ok.
"""

import json
import os
import random
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
SRC = HOME / "src" / "swings_order_fix.py"
GUARD = "${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py"
NUM = "${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers"
HALVES = {"first": ("2025-10-01", "2026-01-01", 1), "second": ("2026-01-01", "2026-04-01", 2)}
LEFT_OUT = {("BTC", "2025-12-31"), ("BTC", "2026-01-01"), ("BTC", "2026-01-02")}
SEED = 20261209
DAYS_PER_COIN = 6
BACK_DAYS = 3
SIZES = ("s", "m", "l")
POINTS = ("start", "p1", "p2", "p3")
COPIED = ["t", "close", "high", "low"] + [f"{x}_{k}" for x in ("dir", "age", "size", "back") for k in SIZES]


def lab_root():
    for folder in HOME.parents:
        if (folder / "testlab" / ".venv_analysis" / "bin" / "python").exists():
            return folder
    raise SystemExit("no lab root with testlab/.venv_analysis above " + str(HOME))


def swings_v01(coin):
    return f"{NUM}/SWINGS_V0_1/{coin}/SWINGS_NUM.parquet"


# ------------------------------------------------------------------ the child (analysis python, guard_v9g loaded)
def load_guard():
    import importlib.util

    spec = importlib.util.spec_from_file_location("guard_v9g", GUARD)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["guard_v9g"] = mod
    spec.loader.exec_module(mod)
    return mod


def plan(g, half):
    """{coin: [YYYY-MM-DD, ...]} drawn from the coin's allowed days in the half"""
    first, last, k = HALVES[half]
    rnd = random.Random(SEED + k)
    picks = {}
    for coin in sorted(g.COINS):
        if not os.path.exists(swings_v01(coin)):
            print(f"{half}: {coin} left out, no SWINGS_V0_1 numbers file")
            continue
        days = sorted(d for c, d in g.ALLOWED_CD if c == coin and first <= d < last and (c, d) not in LEFT_OUT)
        if days:
            picks[coin] = sorted(rnd.sample(days, min(DAYS_PER_COIN, len(days))))
    if not picks:
        raise SystemExit(f"{half}: no allowed coin-day in the half")
    return picks


def run_coin(py_tool, coin, days, out):
    out.mkdir(parents=True, exist_ok=False)
    cmd = [py_tool, "-B", str(SRC), "--coin", coin, "--days", ",".join(d.replace("-", "") for d in days), "--out", str(out)]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=1500, check=False)
    return {"coin": coin, "exit": p.returncode, "out": str(out), "tail": (p.stdout + p.stderr)[-600:]}


def day_bounds(day):
    import datetime

    d0 = int(datetime.datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=datetime.timezone.utc).timestamp())
    return d0, d0 + 86400


def bars_of(g, coin, day):
    """stored high / low minute bars of the day and the allowed days before it, sorted by t"""
    import numpy as np

    d0, _ = day_bounds(day)
    import datetime

    days = [datetime.datetime.fromtimestamp(d0 - 86400 * i, datetime.timezone.utc).strftime("%Y-%m-%d")
            for i in range(BACK_DAYS + 1)]
    parts = [g.open_numbers(swings_v01(coin), coin, d, ["high", "low"]) for d in days if (coin, d) in g.ALLOWED_CD]
    t = np.concatenate([x["t"].to_numpy(np.int64) for x in parts])
    o = np.argsort(t)
    return {"t": t[o], "high": np.concatenate([x["high"].to_numpy(float) for x in parts])[o],
            "low": np.concatenate([x["low"].to_numpy(float) for x in parts])[o], "first": d0 - 86400 * BACK_DAYS}


def order_faults(row, k):
    import math

    f = []
    known = [(n, float(row[f"{n}_px_{k}"]), int(row[f"{n}_t_{k}"])) for n in POINTS if int(row[f"{n}_t_{k}"]) != -1]
    ts = [p[2] for p in known]
    if any(a <= b for a, b in zip(ts, ts[1:], strict=False)):
        f.append("times not strictly falling")
    if ts and ts[0] > int(row["t"]):
        f.append("point after the row minute")
    seq = [(float(row[f"{n}_px_{k}"]), int(row[f"{n}_t_{k}"])) for n in POINTS]
    signs = [(b[0] > a[0]) - (b[0] < a[0]) for a, b in zip(seq, seq[1:], strict=False) if a[1] != -1 and b[1] != -1]
    if any(s == 0 for s in signs) or any(a == b for a, b in zip(signs, signs[1:], strict=False)):
        f.append("kinds not alternating")
    for n in POINTS + ("ext",):
        tn, px = int(row[f"{n}_t_{k}"]), float(row[f"{n}_px_{k}"])
        if (tn == -1) != math.isnan(px) or (tn != -1 and tn % 60 != 0):
            f.append(f"{n} NaN and t -1 do not match")
    return f


def kinds(row, k):
    if int(row[f"start_t_{k}"]) == -1 or int(row[f"p1_t_{k}"]) == -1:
        return {}
    first = "LOW" if float(row[f"start_px_{k}"]) < float(row[f"p1_px_{k}"]) else "HIGH"
    other = "HIGH" if first == "LOW" else "LOW"
    return {n: (first if i % 2 == 0 else other) for i, n in enumerate(POINTS) if int(row[f"{n}_t_{k}"]) != -1}


def extreme_faults(row, k, B):
    """-> (faults, checked, skipped) of the known points of one minute-size on the stored bars of allowed days.
    Ruling 21 point b, ruling 23 (rulings 16, 18): a span reaching into a refused day is judged over its allowed bars, never
    skipped; a known point whose own minute is not on an allowed bar, or whose span has no allowed bar, is a fault (it must be
    not known). Only a point or span reaching before the window B was read for (B["first"]) is skipped: B holds no bars there."""
    import numpy as np

    f, checked, skipped = [], 0, 0
    kd = kinds(row, k)
    names = ["ext", *POINTS]
    first = int(B["first"])
    for i, n in enumerate(POINTS):
        if n not in kd:
            continue
        px, tp = float(row[f"{n}_px_{k}"]), int(row[f"{n}_t_{k}"])
        col = "high" if kd[n] == "HIGH" else "low"
        j = int(np.searchsorted(B["t"], tp))
        on_bar = j < len(B["t"]) and B["t"][j] == tp
        if not on_bar and tp <= first:
            skipped += 1
            continue
        if not on_bar:
            f.append(f"{n} {kd[n]} {px} is known but its minute {tp} is not on an allowed bar")
        elif B[col][j] != px:
            f.append(f"{n} {kd[n]} {px} is not its minute bar {B[col][j]}")
        newer = int(row[f"{names[i]}_t_{k}"])
        older = int(row[f"{names[i + 2]}_t_{k}"]) if i + 2 < len(names) else -1
        if older == -1 or newer == -1 or older < first:
            skipped += 1
            continue
        newer = max(newer, tp + 60)
        lo, hi = int(np.searchsorted(B["t"], older, "right")), int(np.searchsorted(B["t"], newer, "left"))
        if hi <= lo:
            f.append(f"{n} {kd[n]} {px} is known but its span ({older}, {newer}) has no allowed bar")
            continue
        ext = B[col][lo:hi].max() if col == "high" else B[col][lo:hi].min()
        checked += 1
        if ext != px:
            f.append(f"{n} {kd[n]} {px} is not the extreme {ext} of its span")
    return f, checked, skipped


def judge_day(g, coin, day, num, run):
    import numpy as np

    row = {"coin": coin, "day": day, "exit": run["exit"], "rows": 0, "minute_sizes": 0, "bad_order": 0, "bad_extreme": 0,
           "points_checked": 0, "points_skipped": 0, "copy_bad": 0, "note": ""}
    if run["exit"] != 0 or num is None:
        row["note"] = run["tail"][-300:]
        return row
    d0, d1 = day_bounds(day)
    got = num[(num["t"] > d0) & (num["t"] <= d1)].sort_values("t").reset_index(drop=True)
    want = g.open_numbers(swings_v01(coin), coin, day).sort_values("t").reset_index(drop=True)
    row["rows"] = len(got)
    notes = []
    if got["t"].tolist() != want["t"].tolist():
        row["copy_bad"] += 1
        notes.append(f"minutes {len(got)} against stored {len(want)}")
    else:
        for c in COPIED:
            if str(got[c].dtype) != str(want[c].dtype) or not np.array_equal(got[c].to_numpy(), want[c].to_numpy(),
                                                                            equal_nan=True):
                row["copy_bad"] += 1
                notes.append(f"column {c} not copied as stored")
    B = bars_of(g, coin, day)
    for _, r in got.iterrows():
        for k in SIZES:
            row["minute_sizes"] += 1
            of = order_faults(r, k)
            ef, ch, sk = extreme_faults(r, k, B)
            row["points_checked"] += ch
            row["points_skipped"] += sk
            row["bad_order"] += bool(of)
            row["bad_extreme"] += bool(ef)
            if (of or ef) and len(notes) < 6:
                notes.append(f"t {int(r['t'])} {k}: {of + ef}")
    row["note"] = " | ".join(notes)[:1500]
    return row


def child_main(argv):
    import pyarrow as pa

    half, scratch, verdict = argv
    g = load_guard()
    import pyarrow.parquet as pq

    picks = plan(g, half)
    print(f"{half}: days {json.dumps(picks)}")
    py_tool = str(lab_root() / "testlab" / ".venv" / "bin" / "python")
    t = time.monotonic()
    with ThreadPoolExecutor(len(picks)) as ex:
        runs = dict(zip(picks, ex.map(lambda c: run_coin(py_tool, c, picks[c], Path(scratch) / c), picks), strict=True))
    print(f"{half}: {len(runs)} tool runs in {time.monotonic() - t:.0f} s, exits {[(c, r['exit']) for c, r in runs.items()]}")
    rows = []
    for coin, days in picks.items():
        run = runs[coin]
        p = Path(run["out"]) / "numbers" / "SWINGS_V0_2" / coin / "SWINGS_NUM.parquet"
        num = pq.ParquetFile(str(p)).read().to_pandas() if run["exit"] == 0 and p.is_file() else None
        for day in days:
            row = judge_day(g, coin, day, num, run)
            row["half"] = half
            row["ok"] = bool(row["exit"] == 0 and row["rows"] > 0 and row["copy_bad"] == 0 and row["bad_order"] == 0
                             and row["bad_extreme"] == 0 and row["points_checked"] > 0
                             and row["minute_sizes"] == 3 * row["rows"])
            print(f"{half} {coin} {day}: exit {row['exit']} rows {row['rows']} bad order {row['bad_order']} bad extreme "
                  f"{row['bad_extreme']} of {row['minute_sizes']} checked {row['points_checked']} skipped "
                  f"{row['points_skipped']} copy bad {row['copy_bad']} ok {row['ok']} {row['note'][:300]}")
            rows.append(row)
    Path(verdict).parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pylist(rows), verdict)
    bad = sum(r["bad_order"] + r["bad_extreme"] for r in rows)
    print(f"{half}: ok {sum(r['ok'] for r in rows)} of {len(rows)} coin-days, bad minute-sizes {bad} of "
          f"{sum(r['minute_sizes'] for r in rows)}, points checked {sum(r['points_checked'] for r in rows)}")
    return 0


# ------------------------------------------------------------------ the driver (keeper's python, standard library only)
def main(argv):
    if len(argv) == 4 and argv[0] == "--child":
        return child_main(argv[1:])
    if len(argv) != 2 or argv[0] not in HALVES:
        print("usage: recount_real.py first|second VERDICT.parquet", file=sys.stderr)
        return 2
    half, verdict = argv[0], str(Path(argv[1]).resolve())
    py_an = lab_root() / "testlab" / ".venv_analysis" / "bin" / "python"
    scratch = HOME / "scratch" / f"v1_{half}_{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}"
    scratch.mkdir(parents=True, exist_ok=False)
    try:
        p = subprocess.run([str(py_an), "-B", str(Path(__file__).resolve()), "--child", half, str(scratch), verdict],
                           capture_output=True, text=True, timeout=3000, check=False)
        print(p.stdout)
        if p.returncode != 0:
            print(p.stderr[-3000:], file=sys.stderr)
            print(f"{half}: judge child rc {p.returncode}: {p.stderr.strip()[-300:]}", file=sys.stderr)
            return 1
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
