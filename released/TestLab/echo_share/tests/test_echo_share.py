"""T2 tests for echo_share (tester5, 8 Dec 2026), written before the code from SCOPE.md, ARCHITECTURE.md,
answers.toml (claims C1-C9) and lab owner rulings 1 and 2 (testlab/rulings/echo_share_1.md, echo_share_2.md).

The tool is run in-process through echo_share.main (ARCHITECTURE 6.1 L5); a SystemExit is read as the exit code.
Made-up cuts copy the real cut's schema (coin, minute_t, move_1m_pct and the other columns of
testlab/real_cases/cuts/CUT_SOL_20251014.parquet, as stored). Planted streams are drawn with tick's own simulator.
The recount fits tick.hawkes.HawkesExpKern directly on event arrays built here by plain numpy, never the tool's code.
"""

import hashlib
import inspect
import math
import sys
import time
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

HOME = Path(__file__).resolve().parent.parent
LAB = next(p for p in HOME.parents if (p / "testlab" / "keeper" / "keeper.py").exists())
CUTS = LAB / "testlab" / "real_cases" / "cuts"
SOL = CUTS / "CUT_SOL_20251014.parquet"
BTC = CUTS / "CUT_BTC_20251125.parquet"
ETH = CUTS / "CUT_ETH_20260309.parquet"
HYPE = CUTS / "CUT_HYPE_20260101.parquet"
CUTOFF = 1780272000  # 2026-06-01 00:00 UTC (ruling 1 point 2)
DAY = 86400
D0 = 1760400000 + 2 * DAY  # 16 Oct 2025 00:00 UTC
DECAY_MIN = 1.0  # kernel decay per minute for planted streams
DECAY_S = DECAY_MIN / 60.0  # the same decay in 1 per second, as the tool takes it


# ---------- helpers ----------

def run(args):
    import echo_share
    argv = [str(a) for a in args]
    old = sys.argv
    sys.argv = ["echo_share.py"] + argv
    try:
        if inspect.signature(echo_share.main).parameters:
            rc = echo_share.main(argv)
        else:
            rc = echo_share.main()
    except SystemExit as done:
        rc = done.code
    finally:
        sys.argv = old
    return 0 if rc is None else rc


def fp(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return pq.ParquetFile(path).read()


def receipt(out):
    found = sorted(Path(out).rglob("receipt*.parquet"))
    assert len(found) == 1, found
    return read(found[0]).to_pylist()[0]


def streams(out):
    return read(Path(out) / "streams.parquet")


def pairs(out):
    return read(Path(out) / "pairs.parquet")


SCHEMA = read(SOL).schema


def make_cut(path, coin, minute_t, move, extra=None, minute_type=None):
    """A made-up cut with the real cut's types for coin, minute_t and move_1m_pct (plus optional float64 columns)."""
    minute_t = np.asarray(minute_t, dtype=np.int64)
    fields = [SCHEMA.field("coin"), SCHEMA.field("minute_t"), SCHEMA.field("move_1m_pct")]
    cols = [pa.array([coin] * len(minute_t)).cast(SCHEMA.field("coin").type),
            pa.array(minute_t, type=pa.int64()),
            pa.array(np.asarray(move, dtype=float), type=pa.float64(), from_pandas=True)]
    for name, values in (extra or {}).items():
        fields.append(pa.field(name, pa.float64()))
        cols.append(pa.array(np.asarray(values, dtype=float), type=pa.float64(), from_pandas=True))
    if minute_type is not None:
        fields[1] = pa.field("minute_t", minute_type)
        cols[1] = cols[1].cast(minute_type)
    pq.write_table(pa.Table.from_arrays(cols, schema=pa.schema(fields)), path)
    return path


def flags_to_move(flags):
    """1.0 where the planted minute holds an event, 0.0 elsewhere."""
    return np.where(np.asarray(flags, dtype=bool), 1.0, 0.0)


def day_cuts(folder, coin, flags, day0=D0, extra=None):
    """Split per-minute flags into one cut per guard day (d0, d0+86400], minute ends day0+60, day0+120, ..."""
    Path(folder).mkdir(parents=True, exist_ok=True)
    flags = np.asarray(flags)
    n = len(flags)
    times = day0 + 60 * np.arange(1, n + 1, dtype=np.int64)
    days = (times - 1) // DAY
    paths = []
    for d in np.unique(days):
        sel = days == d
        ex = {k: np.asarray(v)[sel] for k, v in (extra or {}).items()}
        paths.append(make_cut(Path(folder) / f"CUT_{coin}_{int(d)}.parquet", coin, times[sel],
                              flags_to_move(flags[sel]), ex))
    return paths, times


def simulate(adjacency, baseline, n_minutes, seed):
    """Hawkes event minutes drawn by tick's simulator (time in minutes), marked one per minute end."""
    from tick.hawkes import SimuHawkesExpKernels
    adjacency = np.asarray(adjacency, dtype=float)
    k = adjacency.shape[0]
    sim = SimuHawkesExpKernels(adjacency=adjacency, decays=np.full((k, k), DECAY_MIN),
                               baseline=np.asarray(baseline, dtype=float), end_time=float(n_minutes - 1),
                               seed=seed, verbose=False)
    sim.simulate()
    out = []
    for ts in sim.timestamps:
        idx = np.unique(np.ceil(np.asarray(ts)).astype(int))
        idx = idx[(idx >= 0) & (idx < n_minutes)]
        flags = np.zeros(n_minutes, dtype=bool)
        flags[idx] = True
        out.append(flags)
    return out


def tick_fit(arrays, end_time, decay):
    """The recount: HawkesExpKern's default fit (least squares, l2 with C=1e3, positive, agd with line search,
    tol 1e-5, 100 steps, start at ones), built from tick's public classes as installed so that the window is
    [0, end_time] (ruling 3: tick 0.8.0.2's learner fit takes no end_times; the model's fit does)."""
    from tick.hawkes import ModelHawkesExpKernLeastSq
    from tick.prox import ProxL2Sq
    from tick.solver import AGD
    k = len(arrays)
    model = ModelHawkesExpKernLeastSq(decay)
    model.fit([np.asarray(a, dtype=float) for a in arrays], end_times=float(end_time))
    prox = ProxL2Sq(1.0 / 1e3, positive=True)
    prox.range = (0, model.n_coeffs)
    solver = AGD(step=None, tol=1e-5, max_iter=100, verbose=False, print_every=10, record_every=10)
    solver.linesearch = True
    solver.set_model(model).set_prox(prox)
    coeffs = np.asarray(solver.solve(np.ones(model.n_coeffs)), dtype=float)
    return coeffs[:k], coeffs[k:].reshape((k, k))


def assert_refused(out, rc):
    assert rc != 0
    assert not (Path(out) / "streams.parquet").exists()
    assert not (Path(out) / "pairs.parquet").exists()
    assert receipt(out)["result"] == "FAIL"


def base_args(cuts, rules, out, decay=DECAY_S):
    a = []
    for c in cuts:
        a += ["--cut", c]
    for r in rules:
        a += ["--stream", r]
    if decay is not None:
        a += ["--decay", repr(float(decay))]
    return a + ["--out", out]


def out_dir(tmp_path, name="out"):
    p = tmp_path / name
    p.mkdir(parents=True, exist_ok=True)
    return p


@pytest.fixture(scope="module")
def planted(tmp_path_factory):
    """Two coins over 3 guard days: SOL self-exciting, BTC Poisson; and within ETH a source that triggers a target."""
    root = tmp_path_factory.mktemp("planted")
    n = 3 * 1440
    sol = simulate([[0.7]], [0.01], n, seed=11)[0]
    rng = np.random.default_rng(12)
    btc = rng.random(n) < sol.mean()
    src, tgt = simulate([[0.0, 0.0], [0.7, 0.0]], [0.01, 0.01], n, seed=13)
    sol_paths, times = day_cuts(root / "s", "SOL", sol)
    btc_paths, _ = day_cuts(root / "b", "BTC", btc)
    eth_paths, _ = day_cuts(root / "e", "ETH", src,
                            extra={"dim4_volume.v1": np.where(tgt, 5.0, 0.0)})
    return {"root": root, "sol": sol, "btc": btc, "src": src, "tgt": tgt, "times": times,
            "sol_paths": sol_paths, "btc_paths": btc_paths, "eth_paths": eth_paths}


# ---------- known answers ----------

def test_known_one_stream_row_schema_and_count(tmp_path):
    flags = np.zeros(200, dtype=bool)
    flags[[3, 4, 10, 50, 51, 52, 120, 199]] = True
    paths, _ = day_cuts(tmp_path / "c", "SOL", flags)
    out = out_dir(tmp_path)
    assert run(base_args(paths, ["up=move_1m_pct>0.5"], out)) == 0
    t = streams(out)
    assert t.schema.field("stream").type == pa.string()
    assert t.schema.field("n_events").type == pa.int64()
    assert t.schema.field("baseline").type == pa.float64()
    assert t.schema.field("branching_ratio").type == pa.float64()
    rows = t.to_pylist()
    assert len(rows) == 1
    assert rows[0]["stream"] == "SOL:up"
    assert rows[0]["coin"] == "SOL"
    assert rows[0]["rule"] == "up=move_1m_pct>0.5"
    assert rows[0]["n_events"] == 8
    p = pairs(out)
    assert p.num_rows == 0
    assert set(p.schema.names) >= {"source_stream", "target_stream", "cross_excitation"}


def test_known_rule_is_strict_and_empty_never_holds(tmp_path):
    move = np.array([np.nan, 0.3, 0.30001, 0.2, np.nan, 0.5, -0.4, -0.3, -0.31], dtype=float)
    times = D0 + 60 * np.arange(1, len(move) + 1)
    cut = make_cut(tmp_path / "CUT_SOL.parquet", "SOL", times, move)
    out = out_dir(tmp_path)
    rc = run(base_args([cut], ["up=move_1m_pct>0.3", "down=move_1m_pct<-0.3"], out))
    assert rc == 0
    got = {r["stream"]: r["n_events"] for r in streams(out).to_pylist()}
    assert got == {"SOL:up": 2, "SOL:down": 2}


def test_known_two_coins_give_coin_named_streams_and_ordered_pairs(planted, tmp_path):
    out = out_dir(tmp_path)
    cuts = planted["sol_paths"] + planted["btc_paths"]
    assert run(base_args(cuts, ["ev=move_1m_pct>0.5"], out)) == 0
    rows = streams(out).to_pylist()
    assert [r["stream"] for r in rows] == ["BTC:ev", "SOL:ev"]  # sorted by stream (ARCHITECTURE 6.7)
    assert {r["coin"] for r in rows} == {"BTC", "SOL"}
    prs = pairs(out).to_pylist()
    assert [(r["source_stream"], r["target_stream"]) for r in prs] == [("BTC:ev", "SOL:ev"), ("SOL:ev", "BTC:ev")]
    assert {r["stream"]: r["n_events"] for r in rows} == {"SOL:ev": int(planted["sol"].sum()),
                                                          "BTC:ev": int(planted["btc"].sum())}


def test_known_self_exciting_above_poisson(planted, tmp_path):
    out = out_dir(tmp_path)
    cuts = planted["sol_paths"] + planted["btc_paths"]
    assert run(base_args(cuts, ["ev=move_1m_pct>0.5"], out)) == 0
    br = {r["stream"]: r["branching_ratio"] for r in streams(out).to_pylist()}
    assert br["SOL:ev"] > br["BTC:ev"]


def test_known_source_triggers_target_above_reverse(planted, tmp_path):
    out = out_dir(tmp_path)
    rules = ["src=move_1m_pct>0.5", "tgt=dim4_volume.v1>1"]
    assert run(base_args(planted["eth_paths"], rules, out)) == 0
    cx = {(r["source_stream"], r["target_stream"]): r["cross_excitation"] for r in pairs(out).to_pylist()}
    assert cx[("ETH:src", "ETH:tgt")] > cx[("ETH:tgt", "ETH:src")]


def test_known_receipt_counts_and_pass(planted, tmp_path):
    out = out_dir(tmp_path)
    cuts = planted["sol_paths"] + planted["btc_paths"]
    assert run(base_args(cuts, ["ev=move_1m_pct>0.5"], out)) == 0
    r = receipt(out)
    assert r["result"] == "PASS"
    assert r["n_cases"] == 2
    assert r["n_pass"] == 2
    assert r["n_fail"] == 0
    assert r["check"] == "echo_share"


# ---------- recount by separate code ----------

def test_recount_equals_direct_tick_fit(planted, tmp_path):
    out = out_dir(tmp_path)
    rules = ["a_src=move_1m_pct>0.5", "b_tgt=dim4_volume.v1>1"]  # rule order = sorted stream order
    assert run(base_args(planted["eth_paths"], rules, out, decay=DECAY_S)) == 0
    times = planted["times"]
    t0 = times.min()
    arrays = [(times[planted["src"]] - t0).astype(float), (times[planted["tgt"]] - t0).astype(float)]
    base, adj = tick_fit(arrays, times.max() - t0, DECAY_S)
    srows = {r["stream"]: r for r in streams(out).to_pylist()}
    names = ["ETH:a_src", "ETH:b_tgt"]
    for i, n in enumerate(names):
        assert srows[n]["n_events"] == len(arrays[i])
        assert math.isclose(srows[n]["baseline"], base[i], rel_tol=1e-9, abs_tol=1e-15)
        assert math.isclose(srows[n]["branching_ratio"], adj[i, i], rel_tol=1e-9, abs_tol=1e-15)
    cx = {(r["source_stream"], r["target_stream"]): r["cross_excitation"] for r in pairs(out).to_pylist()}
    # tick adjacency: row = target, column = source
    assert math.isclose(cx[(names[0], names[1])], adj[1, 0], rel_tol=1e-9, abs_tol=1e-15)
    assert math.isclose(cx[(names[1], names[0])], adj[0, 1], rel_tol=1e-9, abs_tol=1e-15)


def test_recount_times_are_seconds_since_earliest_minute(tmp_path):
    """Event minutes on two days with a gap: the recount on minute_t minus the earliest minute_t agrees."""
    t_a = D0 + 60 * np.arange(1, 1441)
    t_b = D0 + 2 * DAY + 60 * np.arange(1, 1441)
    rng = np.random.default_rng(3)
    fa = rng.random(1440) < 0.05
    fb = rng.random(1440) < 0.05
    ca = make_cut(tmp_path / "CUT_SOL_a.parquet", "SOL", t_a, flags_to_move(fa))
    cb = make_cut(tmp_path / "CUT_SOL_b.parquet", "SOL", t_b, flags_to_move(fb))
    out = out_dir(tmp_path)
    assert run(base_args([ca, cb], ["ev=move_1m_pct>0.5"], out)) == 0
    t0 = t_a.min()
    ev = np.concatenate([t_a[fa], t_b[fb]]) - t0
    base, adj = tick_fit([ev.astype(float)], t_b.max() - t0, DECAY_S)
    row = streams(out).to_pylist()[0]
    assert row["n_events"] == int(fa.sum() + fb.sum())
    assert math.isclose(row["baseline"], base[0], rel_tol=1e-9, abs_tol=1e-15)
    assert math.isclose(row["branching_ratio"], adj[0, 0], rel_tol=1e-9, abs_tol=1e-15)


# ---------- planted wrong inputs ----------

def test_planted_missing_column_refused(planted, tmp_path):
    out = out_dir(tmp_path)
    assert_refused(out, run(base_args(planted["sol_paths"], ["x=no_such_column>0"], out)))


@pytest.mark.parametrize("rule", ["up=move_1m_pct>=0.5", "move_1m_pct>0.5", "up=move_1m_pct", "up=move_1m_pct>abc",
                                  "=move_1m_pct>0.5", "up=move_1m_pct=0.5"])
def test_planted_bad_rule_refused(planted, tmp_path, rule):
    out = out_dir(tmp_path)
    assert_refused(out, run(base_args(planted["sol_paths"], [rule], out)))


def test_planted_duplicate_stream_name_refused(planted, tmp_path):
    out = out_dir(tmp_path)
    rc = run(base_args(planted["sol_paths"], ["ev=move_1m_pct>0.5", "ev=move_1m_pct<-0.5"], out))
    assert_refused(out, rc)


def test_planted_stream_with_no_event_refused(planted, tmp_path):
    out = out_dir(tmp_path)
    assert_refused(out, run(base_args(planted["sol_paths"], ["ev=move_1m_pct>0.5", "none=move_1m_pct>99"], out)))


def test_planted_no_decay_refused(planted, tmp_path):
    out = out_dir(tmp_path)
    rc = run(base_args(planted["sol_paths"], ["ev=move_1m_pct>0.5"], out, decay=None))
    assert rc != 0
    assert not (out / "streams.parquet").exists()
    assert not (out / "pairs.parquet").exists()


@pytest.mark.parametrize("kind", [pa.int32(), pa.float64(), pa.timestamp("s", tz="UTC")])
def test_planted_minute_t_not_int64_refused(tmp_path, kind):
    flags = np.zeros(100, dtype=bool)
    flags[[5, 9, 40]] = True
    times = D0 + 60 * np.arange(1, 101)
    cut = make_cut(tmp_path / "CUT_SOL.parquet", "SOL", times, flags_to_move(flags), minute_type=kind)
    out = out_dir(tmp_path)
    assert_refused(out, run(base_args([cut], ["ev=move_1m_pct>0.5"], out)))


def test_planted_existing_output_not_overwritten(planted, tmp_path):
    out = out_dir(tmp_path)
    (out / "streams.parquet").write_bytes(b"keep me")
    rc = run(base_args(planted["sol_paths"], ["ev=move_1m_pct>0.5"], out))
    assert rc != 0
    assert (out / "streams.parquet").read_bytes() == b"keep me"


def test_planted_cuts_never_changed(planted, tmp_path):
    cuts = planted["sol_paths"] + planted["btc_paths"]
    before = [fp(c) for c in cuts]
    out = out_dir(tmp_path)
    assert run(base_args(cuts, ["ev=move_1m_pct>0.5"], out)) == 0
    assert [fp(c) for c in cuts] == before
    left = {p.name for p in out.iterdir()}
    assert "streams.parquet" in left and "pairs.parquet" in left
    assert not any(p.name.startswith("CUT_") for p in out.rglob("*"))


def test_planted_never_imports_guard(planted, tmp_path):
    out = out_dir(tmp_path)
    assert run(base_args(planted["sol_paths"], ["ev=move_1m_pct>0.5"], out)) == 0
    assert not any("guard_v9g" in m for m in sys.modules)


# ---------- cut-off date ----------

def test_cutoff_minute_at_1_jun_2026_refused_naming_it(tmp_path, capsys):
    times = np.array([CUTOFF - 180, CUTOFF - 120, CUTOFF - 60, CUTOFF], dtype=np.int64)
    cut = make_cut(tmp_path / "CUT_SOL.parquet", "SOL", times, [np.nan, 1.0, 0.0, 1.0])
    out = out_dir(tmp_path)
    rc = run(base_args([cut], ["ev=move_1m_pct>0.5"], out))
    err = capsys.readouterr().err
    assert_refused(out, rc)
    assert str(CUTOFF) in err or "2026-06-01" in err


def test_cutoff_minute_after_1_jun_2026_refused_naming_it(tmp_path, capsys):
    late = CUTOFF + 37 * DAY + 60 * 17
    times = np.array([D0 + 60, D0 + 120, D0 + 180, late], dtype=np.int64)
    cut = make_cut(tmp_path / "CUT_SOL.parquet", "SOL", times, [np.nan, 1.0, 1.0, 0.0])
    out = out_dir(tmp_path)
    rc = run(base_args([cut], ["ev=move_1m_pct>0.5"], out))
    err = capsys.readouterr().err
    assert_refused(out, rc)
    assert str(late) in err or "2026-07-08" in err


def test_cutoff_last_minute_before_1_jun_2026_accepted(tmp_path):
    times = CUTOFF - 60 * np.arange(300, 0, -1)
    rng = np.random.default_rng(4)
    flags = rng.random(300) < 0.1
    flags[-1] = True
    cut = make_cut(tmp_path / "CUT_SOL.parquet", "SOL", times, flags_to_move(flags))
    out = out_dir(tmp_path)
    assert run(base_args([cut], ["ev=move_1m_pct>0.5"], out)) == 0
    assert streams(out).to_pylist()[0]["n_events"] == int(flags.sum())


# ---------- chance ----------

def test_chance_shuffled_times_fall_toward_zero(planted, tmp_path):
    """Event minutes redrawn uniformly over the same span: no echo left, so the branching ratio falls."""
    rng = np.random.default_rng(21)
    sol = planted["sol"]
    shuffled = rng.permutation(sol)
    paths, _ = day_cuts(tmp_path / "sh", "SOL", shuffled)
    out_s = out_dir(tmp_path, "shuffled")
    assert run(base_args(paths, ["ev=move_1m_pct>0.5"], out_s)) == 0
    out_o = out_dir(tmp_path, "orig")
    assert run(base_args(planted["sol_paths"], ["ev=move_1m_pct>0.5"], out_o)) == 0
    br_s = streams(out_s).to_pylist()[0]["branching_ratio"]
    br_o = streams(out_o).to_pylist()[0]["branching_ratio"]
    assert br_s < br_o


def test_chance_shuffled_pair_loses_its_direction(planted, tmp_path):
    rng = np.random.default_rng(22)
    src = rng.permutation(planted["src"])
    tgt = rng.permutation(planted["tgt"])
    paths, _ = day_cuts(tmp_path / "sh", "ETH", src, extra={"dim4_volume.v1": np.where(tgt, 5.0, 0.0)})
    rules = ["src=move_1m_pct>0.5", "tgt=dim4_volume.v1>1"]
    out_s = out_dir(tmp_path, "shuffled")
    assert run(base_args(paths, rules, out_s)) == 0
    out_o = out_dir(tmp_path, "orig")
    assert run(base_args(planted["eth_paths"], rules, out_o)) == 0

    def gap(out):
        cx = {(r["source_stream"], r["target_stream"]): r["cross_excitation"] for r in pairs(out).to_pylist()}
        return cx[("ETH:src", "ETH:tgt")] - cx[("ETH:tgt", "ETH:src")]

    assert gap(out_s) < gap(out_o)


# ---------- properties ----------

@settings(max_examples=12, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(st.lists(st.lists(st.integers(min_value=0, max_value=599), min_size=3, max_size=60, unique=True),
                min_size=1, max_size=3),
       st.integers(min_value=0, max_value=2 ** 31))
def test_property_counts_rows_pairs_and_rerun(tmp_path_factory, minute_sets, salt):
    root = tmp_path_factory.mktemp("prop")
    n = 600
    times = D0 + 60 * np.arange(1, n + 1)
    extra = {}
    rules = []
    for i, ms in enumerate(minute_sets):
        col = np.zeros(n)
        col[ms] = 2.0 + (salt % 7)
        extra[f"dim4_volume.v{i + 1}"] = col
        rules.append(f"s{i}=dim4_volume.v{i + 1}>1")
    cut = make_cut(root / "CUT_SOL.parquet", "SOL", times, np.zeros(n), extra)
    out1 = out_dir(root, "o1")
    out2 = out_dir(root, "o2")
    assert run(base_args([cut], rules, out1)) == 0
    assert run(base_args([cut], rules, out2)) == 0
    s1, s2 = streams(out1), streams(out2)
    k = len(minute_sets)
    assert s1.num_rows == k
    assert s1.to_pylist() == s2.to_pylist()
    assert pairs(out1).to_pylist() == pairs(out2).to_pylist()
    assert pairs(out1).num_rows == k * (k - 1)
    got = {r["stream"]: r["n_events"] for r in s1.to_pylist()}
    assert got == {f"SOL:s{i}": len(ms) for i, ms in enumerate(minute_sets)}
    for r in s1.to_pylist():
        assert math.isfinite(r["baseline"]) and math.isfinite(r["branching_ratio"])
    names = [r["stream"] for r in s1.to_pylist()]
    assert names == sorted(names)


# ---------- speed ----------

def test_speed_four_real_cuts_two_rules_seconds(tmp_path):
    """ARCHITECTURE section 3: seconds per run (R11). Four real coin-days, two rules, eight streams."""
    out = out_dir(tmp_path)
    q = real_threshold()
    rules = [f"up=move_1m_pct>{q}", f"down=move_1m_pct<-{q}"]
    start = time.perf_counter()
    assert run(base_args([SOL, BTC, ETH, HYPE], rules, out)) == 0
    assert time.perf_counter() - start < 60.0
    assert streams(out).num_rows == 8


# ---------- real cuts ----------

def real_moves(path):
    t = pq.ParquetFile(path).read(columns=["coin", "minute_t", "move_1m_pct"])
    return (t.column("coin").to_pylist()[0], np.asarray(t.column("minute_t").to_pylist(), dtype=np.int64),
            np.array([np.nan if v is None else v for v in t.column("move_1m_pct").to_pylist()], dtype=float))


def real_threshold():
    """A move size that every real cut passes on some minutes, both ways: the smallest 95th percentile of |move|."""
    qs = []
    for p in (SOL, BTC, ETH, HYPE):
        _, _, mv = real_moves(p)
        qs.append(float(np.nanpercentile(np.abs(mv), 95)))
    return round(min(qs), 4)


def test_real_sol_cut_counts_and_day_edge(tmp_path):
    """The real sample as it is; the guard day (d0, d0+86400]: the minute ending at 00:00 of 15 Oct counts for 14 Oct."""
    coin, mt, mv = real_moves(SOL)
    d0 = 1760400000  # 14 Oct 2025 00:00 UTC
    assert mt.dtype == np.int64
    assert mt.min() > d0 and mt.max() <= d0 + DAY
    out = out_dir(tmp_path)
    rules = ["all=move_1m_pct>-1000"]
    assert run(base_args([SOL], rules, out)) == 0
    row = streams(out).to_pylist()[0]
    assert row["stream"] == f"{coin}:all"
    assert row["n_events"] == int(np.sum(~np.isnan(mv)))
    if mt.max() == d0 + DAY and not math.isnan(mv[np.argmax(mt)]):
        # the edge minute is part of the day and counted
        assert row["n_events"] == int(np.sum(~np.isnan(mv[(mt > d0) & (mt <= d0 + DAY)])))
    t0 = int(mt.min())
    ev = (mt[~np.isnan(mv)] - t0).astype(float)
    base, adj = tick_fit([np.sort(ev)], int(mt.max()) - t0, DECAY_S)
    assert math.isclose(row["baseline"], base[0], rel_tol=1e-9, abs_tol=1e-15)
    assert math.isclose(row["branching_ratio"], adj[0, 0], rel_tol=1e-9, abs_tol=1e-15)


def test_real_four_cuts_one_row_per_stream(tmp_path):
    q = real_threshold()
    rules = [f"up=move_1m_pct>{q}", f"down=move_1m_pct<-{q}"]
    out = out_dir(tmp_path)
    before = [fp(p) for p in (SOL, BTC, ETH, HYPE)]
    assert run(base_args([SOL, BTC, ETH, HYPE], rules, out)) == 0
    assert [fp(p) for p in (SOL, BTC, ETH, HYPE)] == before
    rows = streams(out).to_pylist()
    want = {}
    for p in (SOL, BTC, ETH, HYPE):
        coin, _, mv = real_moves(p)
        want[f"{coin}:up"] = int(np.sum(mv > q))
        want[f"{coin}:down"] = int(np.sum(mv < -q))
    assert {r["stream"]: r["n_events"] for r in rows} == want
    assert pairs(out).num_rows == 8 * 7
    for r in rows:
        assert math.isfinite(r["baseline"]) and math.isfinite(r["branching_ratio"])
    assert receipt(out)["result"] == "PASS"
