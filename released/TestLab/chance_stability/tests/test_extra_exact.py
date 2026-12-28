"""T3 extra tests for chance_stability (tester6, 8 Dec 2026): exact answers on the tool's own functions,
called in-process, for the planted faults the T2 suite left alive (lab owner ruling 3, step 1).

Claims: answers.toml (p_chance is (b + 1) / (m + 1), Bonferroni for N tries, splits by month, coin and two halves,
same side against each slice's own chance mean, ruling 2). Time columns copy the real cuts' minute_t type.
"""

from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import chance_stability as cs

HOME = Path(__file__).resolve().parent.parent
LAB = next(p for p in HOME.parents if (p / "testlab" / "keeper" / "keeper.py").exists())
CUTS = LAB / "testlab" / "real_cases" / "cuts"
REAL_SCHEMA = pq.ParquetFile(CUTS / "CUT_SOL_20251014.parquet").schema_arrow
MINUTE_T = REAL_SCHEMA.field("minute_t").type
COIN_T = REAL_SCHEMA.field("coin").type


def d0(y, m, d):
    return int(datetime(y, m, d, tzinfo=timezone.utc).timestamp())


def argv(path, draws=200, measure="mean"):
    return ["--table", str(path), "--time-col", "minute_t", "--coin-col", "coin", "--result-col", "res",
            "--event", "ev", "--measure", measure, "--observed", "1.5","--side", "above", "--draw", "shuffle",
            "--draws", str(draws), "--seed", "7", "--ledger", "unused", "--check", "c", "--question", "q",
            "--out", "unused"]


def write(path, rows):
    """rows: (coin, minute_t int64 seconds, result, event)."""
    pq.write_table(pa.table({
        "coin": pa.array([r[0] for r in rows], pa.string()).cast(COIN_T),
        "minute_t": pa.array([r[1] for r in rows], pa.int64()).cast(MINUTE_T),
        "res": pa.array([r[2] for r in rows], pa.float64()),
        "ev": pa.array([r[3] for r in rows], pa.bool_()),
    }), path)
    return path


def test_known_chance_share_exact():
    sample = np.array([0.0, 1.0, 2.0, 3.0])
    assert cs.chance_share(sample, 2.0, "above") == pytest.approx(3 / 5)
    assert cs.chance_share(sample, 2.0, "below") == pytest.approx(4 / 5)
    assert cs.chance_share(sample, 9.0, "above") == pytest.approx(1 / 5)


def test_known_side_of_exact():
    assert cs.side_of(1.0, 2.0) == -1
    assert cs.side_of(3.0, 2.0) == 1
    assert cs.side_of(2.0, 2.0) == 0


def test_known_draw_shuffle_full_group_then_partial_group():
    """Coin 0: its one row is its event (kept as is). Coin 1: one event among three rows all worth 2."""
    d = {"coin": np.array([0, 1, 1, 1]), "day_idx": np.zeros(4, dtype=np.int64),
         "res": np.array([1.0, 2.0, 2.0, 2.0]), "ev": np.array([True, True, False, False])}
    got = cs.draw_shuffle(d, np.arange(4), 5, np.random.default_rng(1))
    assert np.allclose(got, 1.5)


def test_known_event_rule_on_number_column():
    col = pa.chunked_array([[1.0, 3.0, None]], pa.float64())
    assert cs.event_values(col, ">", 2.0).tolist() == [False, True, False]
    assert cs.event_values(col, "<", 2.0).tolist() == [True, False, False]
    icol = pa.chunked_array([[1, 3]], pa.int64())
    assert cs.event_values(icol, ">", 2.0).tolist() == [False, True]


def test_planted_flag_not_0_1_message():
    with pytest.raises(cs.BadInput, match="other than 0 and 1"):
        cs.flag_values(pa.chunked_array([[0, 2]], pa.int64()), "the event column")


def test_planted_event_rule_twice_refused():
    with pytest.raises(cs.BadInput):
        cs.parse_event("x>1>2")
    assert cs.parse_event("x>1.5") == ("x", ">", 1.5)


def test_planted_table_required_and_share_allowed(tmp_path):
    args = cs.parse_args(argv(tmp_path / "t.parquet", measure="share"))
    assert args.measure == "share"
    no_table = argv(tmp_path / "t.parquet")[2:]
    with pytest.raises(SystemExit):
        cs.parse_args(no_table)


def test_planted_too_many_days_message(tmp_path):
    path = write(tmp_path / "t.parquet", [("A", -8_700_000_000, 1.0, True), ("A", 1_000_000_000, 1.0, True)])
    with pytest.raises(cs.BadInput, match="too many days"):
        cs.load(cs.parse_args(argv(path)))


def test_known_compute_splits_halves_side_and_summary(tmp_path):
    """Each coin and day: one event worth 1 and one other row worth 0, so every slice sits above its own chance mean,
    and no draw (at most 1.0) reaches the observed 1.5: p_chance = 1 / 201 exactly, N = 3 gives 3 / 201."""
    rows = []
    for coin in ("A", "B"):
        for day in (d0(2025, 10, 14), d0(2025, 11, 25)):
            rows += [(coin, day + 36000, 1.0, True), (coin, day + 36060, 0.0, False)]
    path = write(tmp_path / "t.parquet", rows)
    args = cs.parse_args(argv(path))
    out, made = cs.compute(cs.load(args), args, 3)
    assert made == 200
    halves = {r["value"]: r["n_events"] for r in out if r["split"] == "half"}
    assert halves == {"first": 2, "second": 2}
    for r in out[:-1]:
        assert r["same_side"] is True, r
    s = out[-1]
    assert s["split"] == "summary"
    assert s["draws"] == 200
    assert s["p_chance"] == pytest.approx(1 / 201)
    assert s["p_corrected"] == pytest.approx(3 / 201)
    assert s["share_months_same_side"] == 1.0
    assert s["share_coins_same_side"] == 1.0
