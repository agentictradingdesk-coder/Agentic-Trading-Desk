"""T2 tests for sequence_reader_v0_20, from ASK.md (request, design, rulings 1-3), SCOPE.md, answers.toml, decisions.toml.

The tool is run as the card's one command (the requester's python with -I, read COIN DAY HH:MM LO HI --out OUT_DIR), beside
v0_19 (the approved output, ask Accepted when) on the same calls. Where the tables are: v0_18's stored pages
(work/handoff/SEQREADER_V0_18) hold the levels in the LEVELS table (m_t, type TODAY_HIGH, TODAY_LOW,
YDAY_HIGH, YDAY_LOW, dist_pct in % from the close, side), the range place in LEVELS_MIN (place_1h ... place_7d) and its words in
WORDS ("1h: ... now at 22% of the range ..."). All runs are made once per session in module fixtures; with no code every run
fails and every test FAILS.
"""
import datetime as dt
import glob
import json
import os
import random
import re
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HOME, "src", "sequence_reader_v0_20.py")
PY = "${HOME_DIR}/volat_lab/envs/patterns/bin/python"
V19 = "${HOME_DIR}/volat_release/TestLab/sequence_reader_v0_19/current/src/sequence_reader_v0_19.py"   # Design Reuses
GDIR = "${HOME_DIR}/volat_release/TestLab/day_guard/current/src"                                         # Design Reuses
NUM = "${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers"
REGFIX = NUM + "/REGFIX_C11_V0_1/{coin}.parquet"                 # ask Data it reads
CTX2 = NUM + "/CONTEXT_V0_2/{coin}/price_picture.parquet"        # ask Data it reads
SEED = 20261209
HALVES = (("2025-10-01", "2025-12-31"), ("2026-01-01", "2026-03-31"))   # answers.toml halves
FOUR = {"TODAY_HIGH": "C11.S01", "TODAY_LOW": "C11.S02", "YDAY_HIGH": "C11.S06", "YDAY_LOW": "C11.S07"}  # ask Job 1
WINS = ("1h", "4h", "24h", "3d", "7d")
RX_DATE = re.compile(r"(?<!\d)(19|20)\d{2}-?(0[1-9]|1[0-2])-?(0[1-9]|[12]\d|3[01])(?!\d)")
RX_SETTING = re.compile(r"room up [^;]*?\(location only\)")   # the level-made words of a leg line (v0_18 pages), wherever they sit in setting: (builder dispute 2026-12-09T19:10Z, book thin may come first)


# ---------------------------------------------------------------- running the tools
def run(script, coin, day, hhmm, lo, hi, out):
    os.makedirs(out, exist_ok=True)
    t = time.perf_counter()
    try:
        p = subprocess.run([PY, "-I", script, "read", coin, day, hhmm, str(lo), str(hi), "--out", out],
                           capture_output=True, text=True, timeout=900)
        rc, so, se = p.returncode, p.stdout, p.stderr
    except (OSError, subprocess.TimeoutExpired) as e:
        rc, so, se = -1, "", repr(e)
    return {"call": (coin, day, hhmm, lo, hi), "out": out, "rc": rc, "stdout": so, "stderr": se,
            "secs": time.perf_counter() - t}


def names(res):
    return sorted(os.path.basename(f).split("_", 3)[-1][:-len(".parquet")]
                  for f in glob.glob(os.path.join(res["out"], "*.parquet")))


def table(res, name):
    f = sorted(glob.glob(os.path.join(res["out"], f"*_{name}.parquet")))
    f = [x for x in f if os.path.basename(x).split("_", 3)[-1] == f"{name}.parquet"]
    if res["rc"] != 0 or len(f) != 1:
        return None
    return pq.ParquetFile(f[0]).read().to_pandas()


def need(res, name):
    t = table(res, name)
    assert t is not None, f"no {name} table: rc {res['rc']} call {res['call']} stderr {res['stderr'][-400:]}"
    return t


def guard_py(script, *args):
    try:
        p = subprocess.run([PY, "-I", "-c", "import sys\nsys.path.insert(0, %r)\n" % GDIR + script, *map(str, args)],
                           capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if p.returncode != 0:
        return None
    return json.loads(p.stdout.strip().splitlines()[-1])


ALLOWED_SCRIPT = "import json, guard_v9g as g\nprint(json.dumps(sorted([list(x) for x in g.ALLOWED_CD])))\n"


def d0_of(day):
    return int(dt.datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp())


def t0_of(day, hhmm):
    h, m = hhmm.split(":")
    return d0_of(day) + int(h) * 3600 + int(m) * 60


def prev_day(day):
    return (dt.date.fromisoformat(day) - dt.timedelta(days=1)).isoformat()


# ---------------------------------------------------------------- the tester's own reads of the stores (recount, no tool code)
# ruling sequence_reader_v0_20_5 point 1: every read of REGFIX / CONTEXT_V0_2 goes through guard_v9g.open_numbers, in a child
# process (guard_py), for the allowed coin-days of the window only; no raw pq read of the stores in the pytest process.
ROWS_SCRIPT = (
    "import json, sys, datetime as dt, pandas as pd, guard_v9g as g\n"
    "p, coin, a, b, cols = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), json.loads(sys.argv[5])\n"
    "allowed = set(tuple(x) for x in g.ALLOWED_CD)\n"
    "parts = []\n"
    "for k in range((a - 1) // 86400, (b - 1) // 86400 + 1):\n"
    "    d = dt.datetime.fromtimestamp(k * 86400, dt.timezone.utc).strftime('%Y-%m-%d')\n"
    "    if (coin, d) in allowed:\n"
    "        parts.append(g.open_numbers(p, coin, d, columns=cols))\n"
    "t = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=['t'] + cols)\n"
    "t = t[(t['t'] >= a) & (t['t'] <= b)][['t'] + cols]\n"
    "print(json.dumps({'t': [int(x) for x in t['t']], 'cols': {c: t[c].tolist() for c in cols}}))\n"
)

COLS_SCRIPT = (
    "import json, sys, guard_v9g as g\n"
    "p, coin = sys.argv[1], sys.argv[2]\n"
    "d = sorted(d for c, d in g.ALLOWED_CD if c == coin)[0]\n"
    "print(json.dumps([str(n) for n in g.open_numbers(p, coin, d).columns]))\n"
)


def guard_rows(path, coin, a, b, cols):
    """rows with a <= t <= b read through the guard in a child process, as a DataFrame indexed by int64 t"""
    got = guard_py(ROWS_SCRIPT, path, coin, int(a), int(b), json.dumps(list(cols)))
    assert got is not None, f"guard read failed: {path} {coin} {a} {b}"
    idx = pd.Index(np.asarray(got["t"], dtype=np.int64), name="t")
    return pd.DataFrame({c: got["cols"][c] for c in cols}, index=idx, columns=list(cols))


def regfix_rows(coin, a, b):
    """REGFIX rows with a <= t <= b, as stored (read through guard_v9g.open_numbers)"""
    return guard_rows(REGFIX.format(coin=coin), coin, a, b, [*FOUR.values(), "why"])


def place_rows(coin, a, b):
    """CONTEXT_V0_2 place rows with a <= t <= b (read through guard_v9g.open_numbers)"""
    return guard_rows(CTX2.format(coin=coin), coin, a, b, [f"coin_{w}_place" for w in WINS])


def level_rows(res):
    lv = need(res, "LEVELS")
    return lv[lv["type"].isin(list(FOUR))]


def level_diffs(res, shuffle=None):
    """(matched, wrong) level rows against REGFIX at minute t; with shuffle (a Random), REGFIX rows are moved across the
    minutes of the window first (the chance line)"""
    coin = res["call"][0]
    s = need(res, "STORY2")
    mts = sorted(int(x) for x in s["m_t"])
    reg = regfix_rows(coin, mts[0], mts[-1]).reindex(mts)
    if shuffle is not None:
        reg = reg.iloc[shuffle.sample(range(len(reg)), len(reg))].set_axis(mts)
    lv = level_rows(res)
    got = {(int(r.m_t), r.type): float(r.dist_pct) for r in lv.itertuples()}
    ok = bad = 0
    for m in mts:
        for typ, col in FOUR.items():
            want = reg.loc[m, col]
            have = got.get((m, typ))
            if pd.isna(want):
                bad += have is not None
            elif have is not None and abs(have - float(want)) <= 1e-6 * max(1.0, abs(float(want))):
                ok += 1
            else:
                bad += 1
    return ok, bad


# ---------------------------------------------------------------- the windows
def draw_days(allowed, n=30):
    """30 seeded allowed coin-days, 15 a half, every coin, a minute inside the day with -5..24 inside it"""
    rng = random.Random(SEED)
    coins = sorted({c for c, _ in allowed})
    out = []
    for h, (a, b) in enumerate(HALVES):
        for i in range(n // 2):
            coin = coins[(i + h) % len(coins)]
            days = sorted(d for c, d in allowed if c == coin and a <= d <= b) or sorted(d for c, d in allowed if c == coin)
            day = rng.choice(days)
            k = rng.randint(6, 1440 - 24)
            out.append((coin, day, f"{k // 60:02d}:{k % 60:02d}", -5, 24))
    return out


def no_yday_day(allowed):
    """the first allowed coin-day (sorted) whose previous day is not allowed (ask Example 3)"""
    a = set(allowed)
    for c, d in sorted(allowed):
        if (c, prev_day(d)) not in a:
            return c, d
    return None


EX = {"ex1": ("HYPE", "2026-02-17", "01:05", -5, 24),     # Example 1, ruling 1: t0 = 1771290300
      "ex2": ("BTC", "2025-10-21", "23:36", -5, 24),      # Example 2: minute +24 ends 22 Oct 00:00 = 1761091200
      "ex4": ("BTC", "2026-01-02", "12:05", -5, 24)}      # Example 4: 12:04, 12:05, 12:06 are minutes -1, 0, +1


@pytest.fixture(scope="module")
def allowed():
    a = guard_py(ALLOWED_SCRIPT)
    return [tuple(x) for x in a] if a else []


@pytest.fixture(scope="module")
def runs(tmp_path_factory, allowed):
    base = tmp_path_factory.mktemp("runs")
    jobs = dict(EX)
    ex3 = no_yday_day(allowed) if allowed else None
    if ex3:
        jobs["ex3"] = (ex3[0], ex3[1], "12:00", -5, 24)
    days = draw_days(allowed, 6) if allowed else []   # ruling sequence_reader_v0_20__T2__20261209T183458Z: 6 days, 3 a half
    for i, w in enumerate(days):
        jobs[f"day{i}"] = w
    t = time.perf_counter()
    with ThreadPoolExecutor(5) as ex:
        f20 = {k: ex.submit(run, SRC, *v, str(base / "v20" / k)) for k, v in jobs.items()}
        f19 = {k: ex.submit(run, V19, *v, str(base / "v19" / k)) for k, v in jobs.items() if k.startswith(("day", "ex"))}
        r20 = {k: f.result() for k, f in f20.items()}
        r19 = {k: f.result() for k, f in f19.items()}
    return {"v20": r20, "v19": r19, "days": days, "ex3": ex3, "batch_secs": time.perf_counter() - t}


@pytest.fixture(scope="module")
def real_runs(tmp_path_factory):
    """the test_real_ tests' own small fixture (builder dispute 2026-12-09T17:49:57Z): v0_20 on ex1, ex2, ex4 only, so the
    keeper's real run (900 s) does not wait for the 68 calls of runs"""
    base = tmp_path_factory.mktemp("real_runs")
    with ThreadPoolExecutor(3) as ex:
        f20 = {k: ex.submit(run, SRC, *EX[k], str(base / "v20" / k)) for k in ("ex1", "ex2", "ex4")}
        r20 = {k: f.result() for k, f in f20.items()}
    return {"v20": r20}


# ---------------------------------------------------------------- known answers (ask Examples 1-4, ruling 1)
def at(res, m_t, typ):
    lv = level_rows(res)
    r = lv[(lv["m_t"].astype("int64") == m_t) & (lv["type"] == typ)]
    assert len(r) == 1, f"{typ} at {m_t}: {len(r)} rows"
    return r.iloc[0]


def test_known_example1_levels_regfix_sign(runs):
    """Example 1, ruling 1: HYPE t 1771290300, YDAY_HIGH +0.024% ABOVE the price (old reader said below), YDAY_LOW -5.41%,
    TODAY_HIGH +0.48%, TODAY_LOW -0.54%; all four signs +1 (decisions.toml sign of the REGFIX levels)"""
    res = runs["v20"]["ex1"]
    t = t0_of("2026-02-17", "01:05")
    assert t == 1771290300
    want = {"YDAY_HIGH": 0.024003, "YDAY_LOW": -5.407179, "TODAY_HIGH": 0.478469, "TODAY_LOW": -0.539278}
    for typ, v in want.items():
        r = at(res, t, typ)
        assert abs(float(r["dist_pct"]) - v) <= 1e-5, (typ, r["dist_pct"])
    assert at(res, t, "YDAY_HIGH")["side"] != "below"
    assert at(res, t, "YDAY_LOW")["side"] == "below"


def test_known_example1_in_process(tmp_path):
    """the same call through the imported module's main (argv as the card's command), for Example 1's YDAY_HIGH"""
    import sequence_reader_v0_20 as tool
    rc = tool.main(["read", "HYPE", "2026-02-17", "01:05", "-5", "24", "--out", str(tmp_path)])
    assert rc in (0, None)
    res = {"rc": 0, "out": str(tmp_path), "call": EX["ex1"], "stderr": ""}
    assert abs(float(at(res, 1771290300, "YDAY_HIGH")["dist_pct"]) - 0.024003) <= 1e-5


def test_known_example2_day_edge_today_high(runs):
    """Example 2, ruling 1: the row t 1761091200 (21 Oct 23:59-24:00) is a 21 Oct minute: TODAY_HIGH +5.24%, not +0.10%"""
    res = runs["v20"]["ex2"]
    want = {"TODAY_HIGH": 5.239495, "TODAY_LOW": -0.774708, "YDAY_HIGH": 3.12622, "YDAY_LOW": -0.809533}
    for typ, v in want.items():
        assert abs(float(at(res, 1761091200, typ)["dist_pct"]) - v) <= 1e-5, typ
    assert at(res, 1761091200, "TODAY_HIGH")["side"] == "above"


def test_known_example3_no_yday_lines(runs):
    """Example 3: a search day whose previous day is not allowed: no YDAY_HIGH / YDAY_LOW rows at all, TODAY rows kept"""
    assert runs["ex3"], "no allowed coin-day with a previous day not allowed"
    res = runs["v20"]["ex3"]
    lv = level_rows(res)
    assert not lv["type"].isin(["YDAY_HIGH", "YDAY_LOW"]).any()
    assert lv["type"].isin(["TODAY_HIGH", "TODAY_LOW"]).any()
    lm = need(res, "LEVELS_MIN")
    assert not lm["room_up_type"].astype(str).str.contains("YDAY").any()
    assert not lm["room_down_type"].astype(str).str.contains("YDAY").any()


def test_known_example4_context_place(runs):
    """Example 4, ruling 1: BTC 2026-01-02 coin_1h_place 17.655321 / 30.890745 / 26.592630 at 12:04 / 12:05 / 12:06,
    printed "now at 18% / 31% / 27% of the range" (ask Job 3)"""
    res = runs["v20"]["ex4"]
    lm = need(res, "LEVELS_MIN").set_index("m_t")
    words = need(res, "WORDS")
    t0 = t0_of("2026-01-02", "12:05")
    for m_t, v, pct in ((t0 - 60, 17.655321, 18), (t0, 30.890745, 31), (t0 + 60, 26.592630, 27)):
        assert abs(float(lm.loc[m_t, "place_1h"]) - v) <= 1e-4, m_t
        txt = words.loc[words["m_t"].astype("int64") == m_t, "text"].astype(str)
        one_h = txt[txt.str.startswith("1h:")]
        assert one_h.str.contains(f"now at {pct}% of the range", regex=False).any(), (m_t, one_h.tolist()[:3])


def test_known_output_files_and_tool(runs):
    """the same tables as v0_19 (v0_18's tables, LEGS3, TEXT3), each with coin, t0, tool sequence_reader_v0_20, def_hash"""
    r20, r19 = runs["v20"]["ex1"], runs["v19"]["ex1"]
    assert r20["rc"] == 0 and r19["rc"] == 0
    assert names(r20) == names(r19)
    assert {"LEGS3", "TEXT3", "LEGS", "TEXT2", "STORY2", "LEVELS", "LEVELS_MIN"} <= set(names(r20))
    for f in glob.glob(os.path.join(r20["out"], "*.parquet")):
        assert os.path.basename(f).startswith("HYPE_2026-02-17_0105_")
        t = pq.ParquetFile(f).read(columns=["coin", "t0", "tool", "def_hash"]).to_pandas()
        assert set(t["coin"]) <= {"HYPE"} and set(t["t0"].astype("int64")) <= {1771290300}
        assert t["t0"].dtype == np.int64
        assert set(t["tool"]) <= {"sequence_reader_v0_20"} and t["def_hash"].notna().all()


# ---------------------------------------------------------------- the same as v0_19 outside LEVELS and CONTEXT (ask Accepted when)
def untouched(name, t, ctx_cols):
    """the part of a table the two sources cannot touch, by the decisions.toml 'nothing else changes'"""
    t = t.drop(columns=[c for c in ("tool", "def_hash") if c in t.columns])
    if name.endswith("LEVELS"):
        t = t[~t["type"].isin(list(FOUR))]
    elif name.endswith("LEVELS_MIN"):
        t = t[["m_t", "close", "cost_pct"] + [c for c in ("coin", "t0") if c in t.columns]]
    elif name.endswith(("WORDS", "READINGS")):
        col = t["column"].astype(str)
        drop = col.isin(list(FOUR.values())) | col.isin(ctx_cols)
        if "layer" in t.columns:
            drop |= t["layer"].astype(str).str.contains("CONTEXT")
        t = t[~drop]
    elif name.endswith("GROUPS"):
        return None            # sums over readings that include the levels and the place
    for c in ("text", "brief"):
        if c in t.columns:
            t = t.assign(**{c: t[c].astype(str).str.replace(RX_SETTING, "setting: <room>", regex=True)})
    t = t.drop(columns=[c for c in ("setting", "so_far_setting") if c in t.columns])
    return t.reset_index(drop=True)


def touched_cols(r19, ctx_cols):
    """the context columns as the reader names them: CONTEXT_V0_2's own names and the columns of v0_19's CONTEXT word rows"""
    w = need(r19, "WORDS")
    return set(ctx_cols) | set(w.loc[w["layer"].astype(str).str.contains("CONTEXT"), "column"].astype(str))


@pytest.fixture(scope="module")
def ctx_cols():
    """CONTEXT_V0_2's column names, read through guard_v9g.open_numbers in a child process (ruling _5 point 1)"""
    names_ = guard_py(COLS_SCRIPT, CTX2.format(coin="BTC"), "BTC")
    assert names_ is not None, "guard read of CONTEXT_V0_2 column names failed"
    return [n for n in names_ if n != "t"]


def test_known_same_as_v0_19_on_30_days(runs, ctx_cols):
    """6 seeded allowed coin-days (ruling __T2__20261209T183458Z; the 30 move to the V1 judge): every table of v0_19 is
    there, same columns and types, and every cell not made from LEVELS or CONTEXT is equal, exact"""
    assert len(runs["days"]) == 6
    for i in range(len(runs["days"])):
        r20, r19 = runs["v20"][f"day{i}"], runs["v19"][f"day{i}"]
        assert r19["rc"] == 0, (i, r19["stderr"][-300:])
        assert r20["rc"] == 0, (i, r20["stderr"][-300:])
        assert names(r20) == names(r19), i
        drop = list(touched_cols(r19, ctx_cols))
        for name in names(r19):
            a, b = need(r20, name), need(r19, name)
            assert list(a.columns) == list(b.columns) and list(a.dtypes) == list(b.dtypes), (i, name)
            ua, ub = untouched(name, a, drop), untouched(name, b, drop)
            if ua is None:
                continue
            pd.testing.assert_frame_equal(ua, ub, check_exact=True, obj=f"day{i} {runs['days'][i]} {name}")


def test_known_legs_and_pages_byte_equal(runs):
    """LEGS, LEGS3, STORY2 equal; TEXT2 and TEXT3 lines byte equal once the level-made 'setting: room ...' words are put aside"""
    for k in [f"day{i}" for i in range(len(runs["days"]))] + ["ex1", "ex2", "ex4"]:
        r20, r19 = runs["v20"][k], runs["v19"][k]
        for name in ("LEGS", "LEGS3", "STORY2"):
            # ruling sequence_reader_v0_20_5 point 2: setting and so_far_setting are made from LEVELS, put aside as untouched() does
            a, b = need(r20, name), need(r19, name)
            a = a.drop(columns=[c for c in ("tool", "def_hash", "setting", "so_far_setting") if c in a.columns])
            b = b.drop(columns=[c for c in ("tool", "def_hash", "setting", "so_far_setting") if c in b.columns])
            pd.testing.assert_frame_equal(a, b, check_exact=True, obj=f"{k} {name}")
        for name in ("TEXT2", "TEXT3"):
            a = [RX_SETTING.sub("setting: <room>", x) for x in need(r20, name)["text"].astype(str)]
            b = [RX_SETTING.sub("setting: <room>", x) for x in need(r19, name)["text"].astype(str)]
            assert [x.encode() for x in a] == [x.encode() for x in b], (k, name)


# ---------------------------------------------------------------- recount by separate code (REGFIX and CONTEXT_V0_2 read here)
def test_recount_levels_against_regfix(runs):
    """every level row equals REGFIX at minute t (sign +1, read as stored); a NaN level has no row (ask Job 1)"""
    total_ok = total_bad = 0
    for k in [f"day{i}" for i in range(len(runs["days"]))] + ["ex1", "ex2", "ex4"]:
        ok, bad = level_diffs(runs["v20"][k])
        total_ok += ok
        total_bad += bad
    assert total_bad == 0 and total_ok > 0


def test_recount_place_against_context_v0_2(runs):
    """LEVELS_MIN place_1h ... place_7d equal CONTEXT_V0_2 coin_<w>_place at minute t (ask Job 3)"""
    n = 0
    for k in [f"day{i}" for i in range(len(runs["days"]))] + ["ex4"]:
        res = runs["v20"][k]
        lm = need(res, "LEVELS_MIN").set_index("m_t")
        ctx = place_rows(res["call"][0], int(lm.index.min()), int(lm.index.max())).reindex(lm.index)
        for w in WINS:
            a, b = lm[f"place_{w}"].to_numpy(float), ctx[f"coin_{w}_place"].to_numpy(float)
            assert (np.isnan(a) == np.isnan(b)).all(), (k, w)
            assert (np.abs(a - b)[~np.isnan(b)] <= 1e-4).all(), (k, w)
            n += int((~np.isnan(b)).sum())
    assert n > 0


def test_recount_example3_regfix_says_not_known(runs):
    """the Example 3 day's REGFIX rows are NaN for YDAY with a why, and the tool shows no YDAY row there"""
    assert runs["ex3"]
    res = runs["v20"]["ex3"]
    s = need(res, "STORY2")
    reg = regfix_rows(res["call"][0], int(s["m_t"].min()), int(s["m_t"].max()))
    assert len(reg) == len(s)
    assert reg["C11.S06"].isna().all() and reg["C11.S07"].isna().all()
    assert (reg["why"].astype(str).str.len() > 0).all()
    assert level_diffs(res)[1] == 0


# ---------------------------------------------------------------- chance (answers.toml chance_line)
def test_chance_shuffled_regfix_falls_below(runs):
    """REGFIX rows shuffled across the window's minutes match the tool's level rows far less often than the true rows"""
    rng = random.Random(SEED + 7)
    true_ok = shuf_ok = 0
    for k in [f"day{i}" for i in range(len(runs["days"]))]:
        true_ok += level_diffs(runs["v20"][k])[0]
        shuf_ok += level_diffs(runs["v20"][k], shuffle=rng)[0]
    assert true_ok > 0 and shuf_ok < 0.5 * true_ok


# ---------------------------------------------------------------- refusals and cut-off (answers.toml output_row, lab rule R12)
def refusal(tmp_path, coin, day):
    out = tmp_path / "out"
    res = run(SRC, coin, day, "12:00", -5, 24, str(out))
    return res, [p for p in out.rglob("*") if p.is_file()]


def test_planted_day_not_allowed(tmp_path):
    res, written = refusal(tmp_path, "ETH", "2026-04-15")
    assert res["rc"] == 2
    msg = res["stdout"] + res["stderr"]
    assert "REFUSED" in msg and not RX_DATE.search(msg)
    assert written == []


def test_planted_coin_not_allowed(tmp_path):
    res, written = refusal(tmp_path, "DOGE", "2026-02-17")
    assert res["rc"] == 2
    assert "REFUSED" in res["stdout"] + res["stderr"]
    assert written == []


def test_cutoff_june_refused(tmp_path):
    res, written = refusal(tmp_path, "BTC", "2026-06-01")
    assert res["rc"] == 2 and "REFUSED" in res["stdout"] + res["stderr"]
    assert written == []


# ---------------------------------------------------------------- rules that always hold
@settings(max_examples=40, deadline=None)
@given(st.integers(0, 10 ** 6))
def test_property_level_rows(runs, pick):
    """one row per level and minute, in the window; the side word agrees with the sign; no NaN level shown"""
    keys = sorted(k for k in runs["v20"] if k.startswith(("day", "ex")))
    res = runs["v20"][keys[pick % len(keys)]]
    lv = level_rows(res)
    mts = set(need(res, "STORY2")["m_t"].astype("int64"))
    assert not lv.duplicated(["m_t", "type"]).any()
    assert set(lv["m_t"].astype("int64")) <= mts
    assert lv["dist_pct"].notna().all()
    assert (lv.loc[lv["side"] == "above", "dist_pct"] > 0).all()
    assert (lv.loc[lv["side"] == "below", "dist_pct"] < 0).all()
    lm = need(res, "LEVELS_MIN")
    for w in WINS:
        p = lm[f"place_{w}"].dropna()
        assert ((p >= 0) & (p <= 100)).all()


# ---------------------------------------------------------------- real stores (REAL GATE)
def test_real_regfix_sample_example1(real_runs):
    """the real_sample REGFIX_C11_V0_1/HYPE.parquet row t 1771290300 holds ruling 1's values, and the tool shows them"""
    reg = regfix_rows("HYPE", 1771290300, 1771290300)
    assert abs(float(reg.loc[1771290300, "C11.S06"]) - 0.024003) <= 1e-6
    assert abs(float(at(real_runs["v20"]["ex1"], 1771290300, "YDAY_HIGH")["dist_pct"]) - float(reg.loc[1771290300, "C11.S06"])) <= 1e-9


def test_real_day_edge_minute_ending_midnight(real_runs):
    """guard day edge (d0, d0+86400]: BTC 2025-10-21 23:36, minute +24 ends 22 Oct 00:00 and still reads 21 Oct's TODAY_HIGH"""
    res = real_runs["v20"]["ex2"]
    s = need(res, "STORY2")
    d0 = d0_of("2025-10-21")
    assert int(s["m_t"].max()) == d0 + 86400 and int(s["m_t"].min()) > d0
    reg = regfix_rows("BTC", d0 + 86400, d0 + 86400)
    assert abs(float(at(res, d0 + 86400, "TODAY_HIGH")["dist_pct"]) - float(reg.loc[d0 + 86400, "C11.S01"])) <= 1e-9


def test_real_context_sample_example4(real_runs):
    """the real_sample CONTEXT_V0_2/BTC/price_picture.parquet place at 12:05 and the tool's LEVELS_MIN agree"""
    t0 = t0_of("2026-01-02", "12:05")
    ctx = place_rows("BTC", t0, t0)
    lm = need(real_runs["v20"]["ex4"], "LEVELS_MIN").set_index("m_t")
    assert abs(float(lm.loc[t0, "place_1h"]) - float(ctx.loc[t0, "coin_1h_place"])) <= 1e-4


# ---------------------------------------------------------------- speed (Design Speed budget: no slower than v0_19 by 10 percent)
def test_speed_against_v0_19(runs, tmp_path):
    """2 windows (days 0 and 3, ruling __T2__20261209T183458Z), each tool twice in turn, the faster of the two kept: v0_20's
    sum at most 1.10 times v0_19's"""
    assert all(r["rc"] == 0 for r in runs["v20"].values())
    calls = [runs["days"][i] for i in (0, 3)]
    s20 = s19 = 0.0
    for j, c in enumerate(calls):
        a = [run(SRC, *c, str(tmp_path / f"a{j}{r}"))["secs"] for r in range(2)]
        b = [run(V19, *c, str(tmp_path / f"b{j}{r}"))["secs"] for r in range(2)]
        s20 += min(a)
        s19 += min(b)
    assert s20 <= 1.10 * s19, (s20, s19)
