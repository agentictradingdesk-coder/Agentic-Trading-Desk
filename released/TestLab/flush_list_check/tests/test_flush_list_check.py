"""flush_list_check T2 tests (tester4, 8 Dec 2026), written to the contract after lab owner rulings 1 and 2.

The tool checks the sha16 of the five handoff files before anything, so every run here uses the real files
(work/strategy_handoff/flush10_20261207/) as stored. What the tests plant is the guard: a planted guard_v9g with the real
guard's names (NotAllowedDay, Superseded, RawAllDays, ListChanged, ALLOWED_CD, ALLOWED, NUM, open_table, open_numbers,
prices) and the real guard_v8 behaviour (day check first; numbers rows t in (d0, d0+86400]; prices = bin ends and prices
of the 3 s bins ending in (t_from, t_to], refused when a bin end lies outside the allowed coin-days). Its world:
- MAIN words: a very large sell_bn word (dim forced, part INTO, window LAST) at every listed t0, plus planted extras;
  MAIN columns and types as the real MAIN.parquet (minute_t, row_t, offset int64, the others text).
- closes: guard.prices returns the LOG price per 3 s bin (as the real PX_<COIN>.npy, ruling 3 point 2); the minute closes
  alternate LN0 and LN0 + A by minute index, so every 1-min move_pct is 100 * A and room_before = 100 * A / cost (percent
  over percent); every 1-min move is far above 3 costs. A tool that took exp() or a ratio - 1 would get 100 * (e^A - 1).
- forced dollars: per coin, known .v1 / .p10 / .p90 at each t0, and the .mark at t0 equal to the FLUSHALL_ROOM2 word.
The tool is run in process through flush_list_check.main(argv) (ARCHITECTURE.md 6.1 L5 main; an int return or
SystemExit both give the exit code). test_real_* run the answers.toml command as a child process on the real guard.
"""

import datetime
import hashlib
import importlib
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

HOME = Path(__file__).resolve().parent.parent
SRC = HOME / "src" / "flush_list_check.py"
DAY = 86400
MIN = 60
A = 0.05
LN0 = 4.6
# The stored cost is in percent of price (rulings 3 point 1 and 4; FLUSHALL_ROOM2 HYPE_321: room 2.0877 = usual_1m_pct
# 0.27140 / cost 0.13), and a 1-min move in costs is move_pct / cost with move_pct = 100 * |ln close(k) - ln close(k-1)|
# (ruling 3 point 2, contract input "Units of every move"); guard.prices already gives ln price.
COST_UNIT = 100.0
CUT = datetime.date(2026, 6, 1)
NAMED = ["HYPE_321", "ETH_794", "ZEC_618", "BTC_748", "ETH_451"]
SHA = {"flushes": "3b8f5c3b73f42eaf", "eventclock": "b17998a205a80f66", "room": "114867ebfe0a8d9d",
       "rule": "e30d771e482857fb", "keep": "c6c7f38d5e9fb243"}
REAL_GUARD = ("${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/story_states_v0_1/picture_v1/cont_model_v1/plan_ab/MODEL1/"
              "tool_v4/guard_v9g.py")
TABLES = ["c1_rebuild", "c2_look", "c2_verdict", "c3_missing", "c4_size", "c5_room", "c6_keep", "summary"]
VL_TEXT = "last minute recorded very large, recorded in 15 of 52 measured coins (a minority)"

PLANTED_GUARD = '''"""planted guard_v9g (flush_list_check tests): the real guard's names, guard_v8 behaviour, a planted world"""
import json, os, re
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
HERE = os.path.dirname(os.path.abspath(__file__))
NUM = os.path.join(HERE, "numbers")
TAB = os.path.join(HERE, "TABLE")
A = %r
LN0 = %r
class NotAllowedDay(Exception):
    pass
class Superseded(Exception):
    pass
class RawAllDays(Exception):
    pass
class ListChanged(Exception):
    pass
with open(os.path.join(HERE, "allowed.json")) as _fh:
    ALLOWED_CD = frozenset((c, d) for c, d in json.load(_fh))
ALLOWED = frozenset(d for _, d in ALLOWED_CD)
def _day(d):
    d = str(d)[:10]
    return f"{d[:4]}-{d[4:6]}-{d[6:8]}" if re.fullmatch(r"\\d{8}", d) else d
def _log(*row):
    with open(os.path.join(HERE, "calls.jsonl"), "a") as fh:
        fh.write(json.dumps(list(row)) + "\\n")
def _check(coin, dd):
    if os.path.exists(os.path.join(HERE, "refuse")) or (coin, dd) not in ALLOWED_CD:
        raise NotAllowedDay("REFUSED: a day that is not one of the allowed days (planted guard)")
def _d0(dd):
    y, m, d = (int(x) for x in dd.split("-"))
    import datetime
    return int(datetime.datetime(y, m, d, tzinfo=datetime.timezone.utc).timestamp())
def open_table(c, d, layer="SIZESPEED", columns=None, filters=None, root=None):
    dd = _day(d)
    _log("open_table", c, dd, layer)
    _check(c, dd)
    p = os.path.join(TAB, f"coin={c}", f"day={dd.replace('-', '')}", f"{layer}.parquet")
    return pq.read_table(p, columns=columns, filters=filters).to_pandas()
def open_numbers(p, coin, d, columns=None):
    dd = _day(d)
    _log("open_numbers", coin, dd, os.path.basename(str(p)))
    _check(coin, dd)
    d0 = _d0(dd)
    cols = None if columns is None else (["t"] + [c for c in columns if c != "t"])
    return pq.read_table(p, columns=cols, filters=[("t", ">", d0), ("t", "<=", d0 + 86400)]).to_pandas()
def prices(coin, t_from, t_to, pxd=None):
    t_from, t_to = int(t_from), int(t_to)
    _log("prices", coin, t_from, t_to)
    if os.path.exists(os.path.join(HERE, "refuse")):
        raise NotAllowedDay("REFUSED: planted refusal")
    first = (t_from // 3 + 1) * 3
    ends = np.arange(first, t_to + 1, 3, dtype=np.int64)
    days = {_iso(k) for k in np.unique((ends - 1) // 86400)}
    if any((coin, d) not in ALLOWED_CD for d in days):
        raise NotAllowedDay("REFUSED: the price range reaches a day that is not allowed (planted guard)")
    mins = (ends + 59) // 60 * 60
    return ends, np.where((mins // 60) %% 2 == 1, LN0 + A, LN0)
def _iso(k):
    import datetime
    return (datetime.date(1970, 1, 1) + datetime.timedelta(days=int(k))).isoformat()
''' % (A, LN0)


# ---------------------------------------------------------------- reading the real files
def lab_root():
    for p in Path(__file__).resolve().parents:
        if (p / "testlab" / "keeper").is_dir():
            return p
    raise AssertionError("lab root not found above the test file")


def handoff():
    return lab_root() / "work" / "strategy_handoff" / "flush10_20261207"


def real_paths():
    h = handoff()
    return {"flushes": h / "EVENTCLOCK_MAG.parquet", "eventclock": h / "EVENTCLOCK.parquet",
            "room": h / "FLUSHALL_ROOM2.parquet", "rule": h / "FLOOR_RULE_20261207T203258Z.txt",
            "keep": h / "FLUSH_KEEP_V2_20261207T203258Z.parquet"}


def sha16(p):
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def table(p, columns=None):
    return pq.ParquetFile(p).read(columns=columns).to_pylist()


def secs(v):
    """a time read as stored (int seconds, float seconds or a timestamp) as int unix seconds; None when empty"""
    if v is None:
        return None
    if isinstance(v, datetime.datetime):
        if v.tzinfo is None:
            v = v.replace(tzinfo=datetime.timezone.utc)
        return int(round(v.timestamp()))
    if isinstance(v, float) and math.isnan(v):
        return None
    return int(round(float(v)))


def empty(v):
    return v is None or (isinstance(v, float) and math.isnan(v)) or (isinstance(v, str) and v.strip() == "")


def iso_of_minute(t):
    return (datetime.date(1970, 1, 1) + datetime.timedelta(days=(int(t) - 1) // DAY)).isoformat()


def d0_of(day):
    return int(datetime.datetime(day.year, day.month, day.day, tzinfo=datetime.timezone.utc).timestamp())


def flushes():
    rows = table(real_paths()["flushes"], ["flush_id", "coin", "t0", "rescue_t", "cost"])
    for r in rows:
        r["flush_id"], r["coin"], r["t0"] = str(r["flush_id"]), str(r["coin"]), secs(r["t0"])
        r["rescue_t"] = secs(r["rescue_t"])
        r["cost"] = float(r["cost"])
    return sorted(rows, key=lambda r: r["flush_id"])


def room_words():
    out = {}
    for r in table(real_paths()["room"]):
        out[str(r["flush_id"])] = r
    return out


def word_of(v):
    return "" if empty(v) else str(v).strip()


# ---------------------------------------------------------------- the planted world
def close(minute_end):
    """the planted LOG close of the minute ending at minute_end"""
    return LN0 + A if (minute_end // MIN) % 2 else LN0


ROOM_MEAN = A

MAIN_COLS = [("minute_t", pa.int64()), ("part", pa.string()), ("row_t", pa.int64()), ("tool", pa.string()),
             ("dim", pa.string()), ("edition", pa.string()), ("source_file", pa.string()), ("column", pa.string()),
             ("label", pa.string()), ("window", pa.string()), ("class", pa.string()), ("text", pa.string()),
             ("offset", pa.int64()), ("availability", pa.string()), ("causal", pa.string())]


def write_main(path, minutes):
    rows = {name: [] for name, _ in MAIN_COLS}
    for t in sorted(minutes):
        vals = {"minute_t": t, "part": "INTO", "row_t": t, "tool": "dim6_forced", "dim": "forced", "edition": "v1",
                "source_file": "planted", "column": "sell_bn", "label": "forced selling Binance", "window": "LAST",
                "class": "word", "text": VL_TEXT, "offset": 0, "availability": "close", "causal": "yes"}
        for name, _ in MAIN_COLS:
            rows[name].append(vals[name])
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.table({n: pa.array(rows[n], ty) for n, ty in MAIN_COLS}), path)


def usd_at_t0(i, n):
    return {"bn": 1000.0 + 3.0 * i, "hl": 2000.0 + float((i * 7919) % n), "mk": 5000.0 + 2.0 * ((i * 104729) % n)}


def write_numbers(folder, fl, words):
    folder.mkdir(parents=True, exist_ok=True)
    n = len(fl)
    by_coin = {}
    for i, f in enumerate(fl):
        by_coin.setdefault(f["coin"], []).append((i, f))
    known = {}
    for coin, items in by_coin.items():
        rows = {}
        for _, f in items:
            for k in range(-12, 7):
                rows.setdefault(f["t0"] + MIN * k, None)
        for i, f in items:
            rows[f["t0"]] = (i, f)
        cols = {"t": []}
        for p in ("bn", "hl", "mk"):
            for s in ("l", "s"):
                for c in ("v1", "v15", "p10", "p90", "mark", "t1p90"):
                    cols[f"{p}_{s}.{c}"] = []
        for t in sorted(rows):
            hit = rows[t]
            cols["t"].append(t)
            for p, wcol in (("bn", "sell_bn"), ("hl", "sell_hl"), ("mk", "mkt_sell")):
                for s in ("l", "s"):
                    pre = f"{p}_{s}."
                    if hit is not None and s == "l":
                        i, f = hit
                        v = usd_at_t0(i, n)[p]
                        mark = word_of(words.get(f["flush_id"], {}).get(wcol))
                        p10, p90 = 50.0 + i + {"bn": 0.25, "hl": 0.5, "mk": 0.75}[p], 900.0 + i
                        known[(f["flush_id"], p)] = (v, p10, p90)
                    else:
                        v, mark, p10, p90 = 10.0, "", 40.0, 800.0
                    cols[pre + "v1"].append(v)
                    cols[pre + "v15"].append(v)
                    cols[pre + "p10"].append(p10)
                    cols[pre + "p90"].append(p90)
                    cols[pre + "mark"].append(mark)
                    cols[pre + "t1p90"].append(p90)
        arrays = {k: pa.array(v, pa.int64() if k == "t" else (pa.string() if k.endswith(".mark") else pa.float64()))
                  for k, v in cols.items()}
        pq.write_table(pa.table(arrays), folder / f"NUM_{coin}_dim6_forced.parquet")
    return known


def build_world(root, extra=None, drop=None, extra_days=None):
    """extra: {coin: [minute ends]} more very large words; drop: flush_ids whose t0 word is left out."""
    root.mkdir(parents=True, exist_ok=True)
    fl = flushes()
    words = room_words()
    guard = root / "guard"
    guard.mkdir()
    (guard / "guard_v9g.py").write_text(PLANTED_GUARD)
    minutes = {}
    for f in fl:
        if f["flush_id"] not in (drop or set()):
            minutes.setdefault(f["coin"], set()).add(f["t0"])
    for coin, ts in (extra or {}).items():
        minutes.setdefault(coin, set()).update(ts)
    allowed = set()
    for f in fl:
        for t in range(f["t0"] - 75 * MIN, f["t0"] + 11 * MIN, MIN):
            allowed.add((f["coin"], iso_of_minute(t)))
    for coin, ts in (extra or {}).items():
        for t0 in ts:
            for t in range(t0 - 75 * MIN, t0 + 11 * MIN, MIN):
                allowed.add((coin, iso_of_minute(t)))
    allowed.update(extra_days or set())
    (guard / "allowed.json").write_text(json.dumps(sorted([c, d] for c, d in allowed)))
    for coin, day in allowed:
        d0 = d0_of(datetime.date.fromisoformat(day))
        inside = {t for t in minutes.get(coin, set()) if d0 < t <= d0 + DAY}
        write_main(guard / "TABLE" / f"coin={coin}" / f"day={day.replace('-', '')}" / "MAIN.parquet", inside)
    known = write_numbers(guard / "numbers", fl, words)
    return {"root": root, "guard": guard, "out": root / "out", "flushes": fl, "minutes": minutes, "known": known,
            "words": words, "allowed": allowed}


def argv(w, out=None, **swap):
    p = dict(real_paths())
    p.update(swap)
    return ["--flushes", str(p["flushes"]), "--guard", str(w["guard"] / "guard_v9g.py"),
            "--eventclock", str(p["eventclock"]), "--room-list", str(p["room"]), "--floor-rule", str(p["rule"]),
            "--keep-list", str(p["keep"]), "--seed", "20261208", "--out", str(out or w["out"])]


def run_tool(args):
    sys.modules.pop("guard_v9g", None)
    keep_path = list(sys.path)
    try:
        tool = importlib.import_module("flush_list_check")
        code = tool.main(args)
    except SystemExit as stop:
        code = stop.code
    finally:
        sys.modules.pop("guard_v9g", None)
        sys.path[:] = keep_path
    if code is None:
        return 0
    return code if isinstance(code, int) else 1


def out_rows(w, name):
    return table(w["out"] / f"{name}.parquet")


def summary(w):
    return {str(r["check"]): r for r in out_rows(w, "summary")}


def no_tables(out):
    return all(not (Path(out) / f"{n}.parquet").exists() for n in TABLES)


def episodes(ts):
    """separate recount: sorted minute ends joined when the gap from the previous one is 5 min or less"""
    eps = []
    for t in sorted(ts):
        if eps and t - eps[-1][-1] <= 5 * MIN:
            eps[-1].append(t)
        else:
            eps.append([t])
    return eps


# ---------------------------------------------------------------- the two worlds (one tool run each)
@pytest.fixture(scope="module")
def base(tmp_path_factory):
    w = build_world(tmp_path_factory.mktemp("base"))
    start = time.monotonic()
    w["code"] = run_tool(argv(w))
    w["took"] = time.monotonic() - start
    return w


def isolated(f, fl, span):
    return all(g is f or g["coin"] != f["coin"] or abs(g["t0"] - f["t0"]) > span for g in fl)


def planted_choice(fl):
    named = set(NAMED)
    others = [f for f in fl if f["flush_id"] not in named and isolated(f, fl, 3 * 3600)]
    assert len(others) >= 20, "too few real flushes 3 hours away from any other flush of their coin"
    shifted, dropped, lone = others[0], others[1], others[2]
    inside = others[3:15]
    hype = next(f for f in fl if f["flush_id"] == "HYPE_321")
    assert isolated(hype, fl, 15 * MIN), "HYPE_321 has a flush of its coin within 15 min"
    return shifted, dropped, inside, hype, lone


@pytest.fixture(scope="module")
def planted(tmp_path_factory):
    fl = flushes()
    shifted, dropped, inside, hype, lone = planted_choice(fl)
    extra = {}
    extra.setdefault(shifted["coin"], []).append(shifted["t0"] - 2 * MIN)
    for f in inside:
        extra.setdefault(f["coin"], []).append(f["t0"] + 2 * MIN)
    extra.setdefault(hype["coin"], []).append(hype["t0"] - 6 * MIN)
    lone_t = lone["t0"] + 40 * MIN
    extra.setdefault(lone["coin"], []).append(lone_t)
    w = build_world(tmp_path_factory.mktemp("planted"), extra=extra, drop={dropped["flush_id"]})
    w.update(shifted=shifted, dropped=dropped, inside=inside, hype=hype, lone=lone, lone_t=lone_t)
    w["code"] = run_tool(argv(w))
    return w


def expected_c1(w):
    """recount: rebuilt t0 per coin from the planted words (all rooms are far above 0.35)"""
    rebuilt = {(coin, ep[0]) for coin, ts in w["minutes"].items() for ep in episodes(ts)}
    listed = {(f["coin"], f["t0"]) for f in w["flushes"]}
    return rebuilt, listed


# ---------------------------------------------------------------- known answers
def test_known_base_world_writes_every_table_and_exits_0(base):
    assert base["code"] == 0
    for n in TABLES:
        assert (base["out"] / f"{n}.parquet").exists(), n
    s = summary(base)
    assert sorted(s) == ["C1", "C2", "C3", "C4", "C5", "C6"]
    for r in s.values():
        assert int(r["n_pass"]) + int(r["n_fail"]) == int(r["n_cases"])
        assert str(r["result"]) in ("PASS", "FAIL")
        assert (str(r["result"]) == "PASS") == (int(r["n_fail"]) == 0 and str(r["check"]) != "C4")


def test_known_c1_base_world_same_flushes_same_t0(base):
    rebuilt, listed = expected_c1(base)
    rows = out_rows(base, "c1_rebuild")
    same = {(str(r["coin"]), secs(r["t0_list"])) for r in rows if str(r["status"]) == "same"}
    assert same == rebuilt & listed
    for r in rows:
        assert (str(r["status"]) == "same") == empty(r["reason"])
        if str(r["status"]) == "same":
            assert secs(r["t0_list"]) == secs(r["t0_rebuilt"])
    assert (summary(base)["C1"]["result"] == "PASS") == (rebuilt == listed)


def test_known_c2_named_and_drawn_pass_in_the_clean_world(base):
    v = out_rows(base, "c2_verdict")
    assert len(v) == 10
    ids = {str(r["flush_id"]) for r in v}
    assert set(NAMED) <= ids
    for r in v:
        assert bool(r["drawn"]) == (str(r["flush_id"]) not in NAMED)
        assert bool(r["first_of_episode"]) and not bool(r["running_before"])
        assert bool(r["side_ok"]) and empty(r["side_note"]) and bool(r["pass"])
    look = out_rows(base, "c2_look")
    assert len(look) == 10 * 16
    t0 = {f["flush_id"]: f for f in base["flushes"]}
    for r in look:
        f = t0[str(r["flush_id"])]
        m = int(r["m"])
        assert -10 <= m <= 5 and secs(r["t"]) == f["t0"] + MIN * m
        want = COST_UNIT * (close(f["t0"] + MIN * m) - close(f["t0"])) / f["cost"]
        assert math.isclose(float(r["price_costs"]), want, rel_tol=1e-9, abs_tol=1e-9)
        if m == 0:
            k = base["known"]
            assert float(r["usd_bn"]) == k[(f["flush_id"], "bn")][0]
            assert float(r["usd_hl"]) == k[(f["flush_id"], "hl")][0]
            assert float(r["usd_mkt"]) == k[(f["flush_id"], "mk")][0]
            assert "very large" in str(r["word_bn"])
        else:
            assert float(r["usd_bn"]) == 10.0
    assert summary(base)["C2"]["result"] == "PASS"


def test_known_c4_fails_with_no_word_definition_and_copies_p10_p90(base):
    rows = out_rows(base, "c4_size")
    s = summary(base)["C4"]
    assert str(s["result"]) == "FAIL"
    assert rows
    for r in rows:
        k = base["known"][(str(r["flush_id"]), str(r["part"]))]
        assert float(r["usd_t0"]) == k[0]
        assert float(r["usual_p10"]) == k[1] and float(r["usual_p90"]) == k[2]
        assert empty(r["agrees"]) and empty(r["band_from"]) and empty(r["band_to"])
        assert "no word definition given" in str(r["note"])
    hype = [r for r in rows if str(r["flush_id"]) == "HYPE_321"]
    for r in hype:
        assert not empty(r["note"])


def test_known_c5_room_recount_equals_the_planted_closes(base):
    assert max(f["cost"] for f in base["flushes"]) < COST_UNIT * A / 3.0, "moves must exceed 3 costs"
    rows = {str(r["flush_id"]): r for r in out_rows(base, "c5_room")}
    stored = {k: v["room_before"] for k, v in base["words"].items()}
    assert set(rows) == {f["flush_id"] for f in base["flushes"]}
    for f in base["flushes"]:
        r = rows[f["flush_id"]]
        want = COST_UNIT * ROOM_MEAN / f["cost"]
        assert math.isclose(float(r["room_recount"]), want, rel_tol=1e-9)
        st_v = stored.get(f["flush_id"])
        if empty(st_v):
            assert not bool(r["room_pass"])
        else:
            assert math.isclose(float(r["room_list"]), float(st_v), rel_tol=0, abs_tol=0)
            assert math.isclose(float(r["abs_diff"]), abs(float(st_v) - float(r["room_recount"])), abs_tol=1e-12)
            assert bool(r["room_pass"]) == (float(r["abs_diff"]) <= 1e-9)
        assert bool(r["rescued"]) == (f["rescue_t"] is not None)
        if f["rescue_t"] is not None:
            assert secs(r["rescue_t_recount"]) == f["t0"] + MIN
            assert bool(r["rescue_pass"]) == (f["rescue_t"] == f["t0"] + MIN)
        else:
            assert empty(r["rescue_pass"])


def test_known_reads_go_through_the_guard_only_on_allowed_days(base):
    calls = [json.loads(x) for x in (base["guard"] / "calls.jsonl").read_text().splitlines()]
    kinds = {c[0] for c in calls}
    assert {"open_table", "open_numbers", "prices"} <= kinds
    for c in calls:
        if c[0] == "open_table":
            assert c[3] == "MAIN" and (c[1], c[2]) in base["allowed"]
        if c[0] == "open_numbers":
            assert c[3] == f"NUM_{c[1]}_dim6_forced.parquet" and (c[1], c[2]) in base["allowed"]


# ---------------------------------------------------------------- planted inputs
def test_planted_c1_moved_dropped_and_extra_flushes_are_listed(planted):
    w = planted
    assert w["code"] == 0
    rows = out_rows(w, "c1_rebuild")
    by_id = {str(r["flush_id"]): r for r in rows if not empty(r["flush_id"])}
    sh, dr = w["shifted"], w["dropped"]
    assert str(by_id[sh["flush_id"]]["status"]) != "same"
    moved = [r for r in rows if secs(r["t0_rebuilt"]) == sh["t0"] - 2 * MIN]
    assert moved and all(str(r["status"]) != "same" and not empty(r["reason"]) for r in moved)
    assert str(by_id[dr["flush_id"]]["status"]) == "only_in_list" and not empty(by_id[dr["flush_id"]]["reason"])
    lone = [r for r in rows if secs(r["t0_rebuilt"]) == w["lone_t"]]
    assert len(lone) == 1 and str(lone[0]["status"]) == "only_in_rebuild" and empty(lone[0]["flush_id"])
    hype = [r for r in rows if secs(r["t0_rebuilt"]) == w["hype"]["t0"] - 6 * MIN]
    assert len(hype) == 1 and str(hype[0]["status"]) == "only_in_rebuild"
    for f in w["inside"]:
        assert str(by_id[f["flush_id"]]["status"]) == "same"
    assert str(summary(w)["C1"]["result"]) == "FAIL"


def test_planted_c2_selling_already_running_before_hype_321(planted):
    v = {str(r["flush_id"]): r for r in out_rows(planted, "c2_verdict")}
    h = v["HYPE_321"]
    assert bool(h["running_before"]) and not bool(h["pass"])
    assert str(summary(planted)["C2"]["result"]) == "FAIL"


def test_planted_c3_every_drawn_minute_has_a_reason(planted):
    rows = out_rows(planted, "c3_missing")
    assert len(rows) == 10
    listed = {(f["coin"], f["t0"]) for f in planted["flushes"]}
    inside = {(f["coin"], f["t0"] + 2 * MIN) for f in planted["inside"]}
    for r in rows:
        key = (str(r["coin"]), secs(r["t"]))
        assert key not in listed
        assert not empty(r["reason"]) and bool(r["pass"])
        if key in inside:
            assert "episode" in str(r["reason"])
    assert str(summary(planted)["C3"]["result"]) == "PASS"


def test_planted_sha16_mismatch_stops_before_any_table(tmp_path, base):
    bad = tmp_path / "EVENTCLOCK_MAG.parquet"
    t = pq.ParquetFile(real_paths()["flushes"]).read()
    pq.write_table(t.slice(0, t.num_rows - 1), bad)
    out = tmp_path / "out"
    code = run_tool(argv(base, out=out, flushes=bad))
    assert code != 0 and no_tables(out)


@pytest.mark.parametrize("which", ["eventclock", "room", "rule", "keep"])
def test_planted_sha16_mismatch_of_each_other_file(tmp_path, base, which):
    src = real_paths()[which]
    bad = tmp_path / src.name
    bad.write_bytes(src.read_bytes() + b"\n")
    out = tmp_path / "out"
    assert run_tool(argv(base, out=out, **{which: bad})) != 0
    assert no_tables(out)


def test_planted_guard_refusal_stops_with_no_tables(tmp_path):
    w = build_world(tmp_path / "w")
    (w["guard"] / "refuse").write_text("planted")
    assert run_tool(argv(w)) != 0
    assert no_tables(w["out"])


def test_planted_existing_output_is_never_overwritten(tmp_path, base):
    out = tmp_path / "out"
    out.mkdir()
    marker = out / "summary.parquet"
    marker.write_bytes(b"planted")
    assert run_tool(argv(base, out=out)) != 0
    assert marker.read_bytes() == b"planted"


def test_planted_inputs_are_never_changed(base):
    for k, p in real_paths().items():
        assert sha16(p) == SHA[k], k


# ---------------------------------------------------------------- cut-off date
def test_cutoff_a_flush_minute_on_1_jun_2026_stops_the_run(tmp_path):
    t_june = d0_of(CUT) + 12 * 3600
    day = (CUT, CUT + datetime.timedelta(days=1))
    extra_days = {("BTC", d.isoformat()) for d in day}
    w = build_world(tmp_path / "w", extra={"BTC": [t_june]}, extra_days=extra_days)
    assert run_tool(argv(w)) != 0
    assert no_tables(w["out"])


# ---------------------------------------------------------------- random inputs
@settings(max_examples=40, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(i=st.integers(min_value=0, max_value=2734))
def test_property_each_flush_row_obeys_its_pass_rules(base, i):
    f = base["flushes"][i % len(base["flushes"])]
    c5 = [r for r in out_rows(base, "c5_room") if str(r["flush_id"]) == f["flush_id"]]
    assert len(c5) == 1
    r = c5[0]
    if not empty(r["room_list"]):
        assert bool(r["room_pass"]) == (abs(float(r["room_list"]) - float(r["room_recount"])) <= 1e-9)
    c6 = [x for x in out_rows(base, "c6_keep") if str(x["flush_id"]) == f["flush_id"]]
    assert len(c6) == 1
    x = c6[0]
    if str(x["status"]) != "minute_missing":
        assert bool(x["keep_recount"]) == (not bool(x["small_recount"]) and not bool(x["late_recount"]))
        assert bool(x["small_recount"]) == (float(x["own3_recount"]) < float(x["floor_recount"]))


# ---------------------------------------------------------------- recount by separate code
def test_recount_c6_small_late_keep_from_eventclock(base):
    ec = table(real_paths()["eventclock"], ["flush_id", "m", "bn_l", "hl_l"])
    own = {}
    for r in ec:
        own[(str(r["flush_id"]), int(r["m"]))] = (None if empty(r["bn_l"]) else float(r["bn_l"]),
                                                  None if empty(r["hl_l"]) else float(r["hl_l"]))
    keep = {str(r["flush_id"]): r for r in table(real_paths()["keep"])}
    rows = {str(r["flush_id"]): r for r in out_rows(base, "c6_keep")}
    assert {f["flush_id"] for f in base["flushes"]} <= set(rows)
    by_coin = {}
    mine = {}
    for f in base["flushes"]:
        vals = {}
        for m in range(-10, 3):
            v = own.get((f["flush_id"], m))
            vals[m] = None if v is None or v[0] is None or v[1] is None else v[0] + v[1]
        if any(v is None for v in vals.values()):
            mine[f["flush_id"]] = None
            continue
        own3 = vals[0] + vals[1] + vals[2]
        late = any(vals[m] > vals[0] for m in range(-10, 0))
        mine[f["flush_id"]] = (own3, late)
        by_coin.setdefault(f["coin"], []).append(own3)
    diffs = 0
    for f in base["flushes"]:
        r = rows[f["flush_id"]]
        got = mine[f["flush_id"]]
        if got is None:
            assert str(r["status"]) == "minute_missing"
            diffs += 1
            continue
        own3, late = got
        assert math.isclose(float(r["own3_recount"]), own3, rel_tol=1e-9, abs_tol=1e-6)
        assert bool(r["late_recount"]) == late
        s = sorted(by_coin[f["coin"]])
        n = len(s)
        lo = s[max(0, math.floor(0.1 * (n - 1)) - 1)]
        hi = s[min(n - 1, math.ceil(0.1 * n))]
        assert lo <= float(r["floor_recount"]) <= hi
        small = own3 < float(r["floor_recount"])
        assert bool(r["small_recount"]) == small
        k = keep.get(f["flush_id"])
        want_same = k is not None and bool(k["small"]) == small and bool(k["late"]) == late and \
            bool(k["keep"]) == (not small and not late)
        assert (str(r["status"]) == "same") == want_same
        diffs += 0 if want_same else 1
    extra_ids = set(keep) - {f["flush_id"] for f in base["flushes"]}
    for fid in extra_ids:
        assert str(rows[fid]["status"]) == "only_in_keep_list"
    diffs += len(extra_ids)
    assert (str(summary(base)["C6"]["result"]) == "PASS") == (diffs == 0)


def test_recount_c4_ten_smallest_per_coin_and_part(base):
    want = set()
    for p in ("bn", "hl", "mk"):
        by_coin = {}
        for f in base["flushes"]:
            by_coin.setdefault(f["coin"], []).append((base["known"][(f["flush_id"], p)][0], f["flush_id"]))
        for items in by_coin.values():
            want |= {(fid, p) for _, fid in sorted(items)[:10]}
    got = {(str(r["flush_id"]), str(r["part"])) for r in out_rows(base, "c4_size")}
    assert got == want


def test_recount_summary_counts_equal_the_check_tables(base):
    s = summary(base)
    assert int(s["C5"]["n_cases"]) == len(base["flushes"])
    c5 = out_rows(base, "c5_room")
    fails = sum(1 for r in c5 if not bool(r["room_pass"]) or (bool(r["rescued"]) and not bool(r["rescue_pass"])))
    assert int(s["C5"]["n_fail"]) == fails
    assert int(s["C2"]["n_cases"]) == 10 and int(s["C3"]["n_cases"]) == len(out_rows(base, "c3_missing"))


def test_recount_same_rows_on_a_rerun(tmp_path, base):
    out = tmp_path / "again"
    assert run_tool(argv(base, out=out)) == 0
    for n in TABLES:
        assert table(out / f"{n}.parquet") == out_rows(base, n), n


# ---------------------------------------------------------------- speed
def test_speed_full_list_in_the_planted_world_under_600_s(base):
    assert base["code"] == 0
    assert base["took"] < 600.0, base["took"]


# ---------------------------------------------------------------- the real stores, through the real guard
@pytest.fixture(scope="module")
def real(tmp_path_factory):
    out = tmp_path_factory.mktemp("real") / "out"
    p = real_paths()
    cmd = [sys.executable, "-B", str(SRC), "--flushes", str(p["flushes"]), "--guard", REAL_GUARD,
           "--eventclock", str(p["eventclock"]), "--room-list", str(p["room"]), "--floor-rule", str(p["rule"]),
           "--keep-list", str(p["keep"]), "--seed", "20261208", "--out", str(out)]
    env = dict(os.environ, GUARD_V9_RUNID=f"flush_list_check_tests_{os.getpid()}")
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=3000, check=False, env=env)
    return {"out": out, "r": r, "env": env}


def test_real_run_writes_every_table_and_c4_fails_without_word_bands(real):
    assert real["r"].returncode == 0, real["r"].stderr[-3000:]
    for n in TABLES:
        assert (real["out"] / f"{n}.parquet").exists(), n
    s = {str(r["check"]): r for r in table(real["out"] / "summary.parquet")}
    assert sorted(s) == ["C1", "C2", "C3", "C4", "C5", "C6"]
    assert str(s["C4"]["result"]) == "FAIL"
    notes = [str(r["note"]) for r in table(real["out"] / "c4_size.parquet")]
    assert notes and all("no word definition given" in x for x in notes)
    assert int(s["C5"]["n_cases"]) == 2735
    for k, path in real_paths().items():
        assert sha16(path) == SHA[k], k


REAL_CLOSES = '''import json, os, sys
sys.path.insert(0, os.path.dirname(sys.argv[1]))
import guard_v9g as g
out = {}
for fid, coin, t0 in json.loads(sys.argv[2]):
    ends, px = g.prices(coin, t0 - 61 * 60 - 3, t0 - 60)
    closes = [float(p) for e, p in zip(ends, px) if int(e) %% 60 == 0]
    out[fid] = closes
print(json.dumps(out))
''' % ()


def test_real_day_edge_room_recount_across_midnight(real):
    assert real["r"].returncode == 0, real["r"].stderr[-3000:]
    edge = [f for f in flushes() if (f["t0"] - 1) % DAY < 61 * MIN][:5]
    assert edge, "no real flush has its look-back across the guard day edge"
    r = subprocess.run([sys.executable, "-B", "-c", REAL_CLOSES, REAL_GUARD,
                        json.dumps([[f["flush_id"], f["coin"], f["t0"]] for f in edge])],
                       capture_output=True, text=True, timeout=600, check=False, env=real["env"])
    assert r.returncode == 0, r.stderr[-3000:]
    closes = json.loads(r.stdout.strip().splitlines()[-1])
    rows = {str(x["flush_id"]): x for x in table(real["out"] / "c5_room.parquet")}
    for f in edge:
        c = closes[f["flush_id"]]
        assert len(c) == 61
        room = COST_UNIT * sum(abs(c[k] - c[k - 1]) for k in range(1, 61)) / 60.0 / f["cost"]
        assert abs(float(rows[f["flush_id"]]["room_recount"]) - room) <= 1e-9


def test_real_hype_321_room_before_recount_equals_the_stored_value(real):
    """ruling 3: the stored HYPE_321 room_before (percent log moves over cost 0.13 percent) recounted within 1e-9.
    The file holds 2.0626198980540362 (builder's dispute 19:15Z); the tool must match the file, not a number from the text."""
    assert real["r"].returncode == 0, real["r"].stderr[-3000:]
    stored = float(room_words()["HYPE_321"]["room_before"])
    assert math.isfinite(stored) and stored > 0
    rows = {str(x["flush_id"]): x for x in table(real["out"] / "c5_room.parquet")}
    r = rows["HYPE_321"]
    assert float(r["room_list"]) == stored
    assert abs(float(r["room_recount"]) - stored) <= 1e-9 and bool(r["room_pass"])
