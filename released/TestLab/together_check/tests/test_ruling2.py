"""T2 tests for together_check on lab owner ruling 2 (testlab/rulings/together_check_2.md), tester2, 8 Dec 2026.

The ruling settles three answers left open in tests/test_together_check.py (locked before the ruling):
1. the coincidence rate is pyunicorn's TRIGGER rate of A given B, never the precursor rate;
2. every A stream goes with every B stream, one row per combination;
3. the shift null wraps round inside the same series: minutes pushed past the end come back at its start, so
   every draw keeps all A events.
The helpers (table maker, runner, plain recount) are the locked file's own, imported, not rewritten.
"""

import math
import random

from test_together_check import bursty, make_table, ok, ones, recount_trigger, run, together

# 100 minutes, window 2, lag 1, so an A follows a B when tA - tB is 1, 2 or 3.
# B at 10, 40, 70, 95; 95 is the last B, at or after 95-1-2 = 92, so it is left out: kept 10, 40, 70.
# B 10: A 12 follows. B 40: no A at 41-43. B 70: A 72 follows. Trigger rate = 2 of 3.
# A at 12, 13, 50, 55, 60, 72, 85: only 12, 13 and 72 have a B 1-3 minutes before, so the precursor rate is
# 3 of 7 (or 1 of 5 when A events near the start are left out); never 2 of 3.
TP_B = [10, 40, 70, 95]
TP_A = [12, 13, 50, 55, 60, 72, 85]


def test_known_trigger_rate_is_written_not_the_precursor_rate(tmp_path):
    a = [1 if i in TP_A else 0 for i in range(100)]
    b = [1 if i in TP_B else 0 for i in range(100)]
    path = make_table(tmp_path / "in.parquet", {"XXX": {"a01": a, "b01": b}})
    ok(run(tmp_path, path, "a01", "b01", window="2", lag="1", null="hour", draws="20"))
    rows = together(tmp_path / "out")
    assert len(rows) == 1, rows
    r = rows[0]
    assert math.isclose(recount_trigger(TP_A, TP_B, 2, 1), 2 / 3)
    assert r["n_b_events"] == 3, r
    assert math.isclose(r["coincidence_rate"], 2 / 3, abs_tol=1e-6), r
    for precursor in (3 / 7, 1 / 5):
        assert not math.isclose(r["coincidence_rate"], precursor, abs_tol=1e-6), r


def test_known_two_a_and_two_b_streams_give_four_rows(tmp_path):
    rnd = random.Random(12)
    cols = {"a01": bursty(rnd, 300, 12, 3), "a02": bursty(rnd, 300, 12, 3),
            "b01": bursty(rnd, 300, 12, 3), "b02": bursty(rnd, 300, 12, 3)}
    path = make_table(tmp_path / "in.parquet", {"XXX": cols})
    ok(run(tmp_path, path, "a01,a02", "b01,b02", window="3", lag="1", draws="10"))
    rows = together(tmp_path / "out")
    assert sorted((r["stream_a"], r["stream_b"]) for r in rows) == [
        ("a01", "b01"), ("a01", "b02"), ("a02", "b01"), ("a02", "b02")], rows
    for r in rows:
        assert (r["coin_a"], r["coin_b"], r["window"], r["lag"]) == ("XXX", "XXX", 3, 1), r
        assert r["n_b_events"] == sum(t < max(ones(cols[r["stream_b"]])) - 4 for t in ones(cols[r["stream_b"]])), r
        want = recount_trigger(ones(cols[r["stream_a"]]), ones(cols[r["stream_b"]]), 3, 1)
        assert math.isclose(r["coincidence_rate"], want, abs_tol=1e-6), (r, want)


def test_known_shift_null_wraps_round_so_every_draw_keeps_all_a_events(tmp_path):
    """Coin XXX: an A event every minute. If the minutes the shift pushes past the end come back at the start of
    the same series, every draw keeps an A at every minute, so every B is followed in every draw: null rate 1,
    spread 0. Dropping them would leave the first (or last) minutes with no A, and the B at 2 (or at 90)
    unfollowed in most draws. Coin ZZZ has no A at all: a wrap that crossed into another coin would bring ZZZ's
    empty minutes into XXX (and XXX's A events into ZZZ)."""
    b = [1 if i in (2, 30, 60, 90, 97) else 0 for i in range(100)]
    path = make_table(tmp_path / "in.parquet", {"XXX": {"a01": [1] * 100, "b01": b},
                                                "ZZZ": {"a01": [0] * 100, "b01": b}})
    ok(run(tmp_path, path, "a01", "b01", window="2", lag="1", null="shift", draws="60", seed="3"))
    rows = {r["coin_a"]: r for r in together(tmp_path / "out")}
    x, z = rows["XXX"], rows["ZZZ"]
    assert math.isclose(x["coincidence_rate"], 1.0, abs_tol=1e-6), x
    assert math.isclose(x["null_rate"], 1.0, abs_tol=1e-6), x
    assert math.isclose(x["null_spread"], 0.0, abs_tol=1e-9), x
    assert math.isclose(x["share_at_or_beyond"], 1.0), x
    assert z["coincidence_rate"] == 0 and z["null_rate"] == 0 and z["null_spread"] == 0, z
