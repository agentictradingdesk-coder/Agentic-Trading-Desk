"""T2 tests for together_check on lab owner ruling 3 (testlab/rulings/together_check_3.md), tester2, 8 Dec 2026.

Ruling 3 (and ruling 2, testlab/rulings/together_check_2.md):
1. RATE: the coincidence rate is pyunicorn's TRIGGER rate of B to A, the share of B events followed by an A event
   within [lag, lag + window]; n_b_events is its denominator, the B events left after the package's end cut
   (pyunicorn 1.0.0 event_series.py l.804-837: trig12 / (l2 - n22), n22 = the B events at or after
   last B - lag - window; none cut when lag and window are both 0). Precursor is not written.
2. PAIRING: every A stream with every B stream, crossed with every window and lag and the coin pairs.
3. SHIFT NULL END: wrap round inside the one series being shifted; the A event count never changes under a draw;
   with --gaps stretch nothing wraps across a missing minute.
The locked files tests/test_together_check.py and tests/test_ruling2.py were written before ruling 3 settled
n_b_events as the denominator; the tests here assert the denominator. Helpers are imported from the locked file.
Not tested here: how the rates of several stretches of one coin are joined (open, ARCHITECTURE.md section 19;
the stretch test gives 0.5 under a pooled count and under a mean of the stretch rates alike).
"""

import math
import random

import pyarrow as pa
import pyarrow.parquet as pq

from test_together_check import D0, bursty, make_table, ok, ones, recount_trigger, run, together


def n_kept(b_times, window, lag):
    """Ruling 3 item 1: n_b_events = the B events pyunicorn's trigger rate divides by."""
    b_times = sorted(b_times)
    if not b_times:
        return 0
    if lag == 0 and window == 0:
        return len(b_times)
    return sum(1 for tb in b_times if tb < b_times[-1] - lag - window)


def precursor(a_times, b_times, window, lag):
    """Separate code, pyunicorn's precursor rate of A preceded by B (prec12 / (l1 - n11)), only to show that the
    hand case below tells it apart from the trigger rate."""
    a_times = sorted(a_times)
    cut = a_times if (lag == 0 and window == 0) else [t for t in a_times if t > a_times[0] + lag + window]
    hit = sum(1 for ta in cut if any(0 <= ta - tb - lag <= window for tb in b_times))
    return hit / len(cut)


# 60 minutes, window 2, lag 1: an A follows a B when tA - tB is 1, 2 or 3.
# B at 10, 20, 30, 50. 50 is at or after 50-1-2 = 47, so it is cut: n_b_events = 3.
# B 10: A 12 follows. B 20: A 22 follows. B 30: no A at 31-33. Trigger rate = 2 of 3.
# Precursor (A preceded by B): A 12 is at or before 12+1+2 = 15, cut; A 22 has B 20; A 40, 45, 55 have none:
# 1 of 4 = 0.25. The two directions with A as trigger give 0. Four different numbers, so they cannot be mixed up.
HB = [10, 20, 30, 50]
HA = [12, 22, 40, 45, 55]


def test_known_trigger_rate_and_its_denominator_by_hand_differ_from_the_precursor(tmp_path):
    """Ruling 3 item 1: the trigger rate of B to A is written, n_b_events is its denominator, never precursor."""
    assert math.isclose(recount_trigger(HA, HB, 2, 1), 2 / 3) and n_kept(HB, 2, 1) == 3
    assert math.isclose(precursor(HA, HB, 2, 1), 0.25)
    a = [1 if i in HA else 0 for i in range(60)]
    b = [1 if i in HB else 0 for i in range(60)]
    path = make_table(tmp_path / "in.parquet", {"XXX": {"a01": a, "b01": b}})
    ok(run(tmp_path, path, "a01", "b01", window="2", lag="1", null="hour", draws="20"))
    rows = together(tmp_path / "out")
    assert len(rows) == 1, rows
    r = rows[0]
    assert r["n_b_events"] == 3, r
    assert math.isclose(r["coincidence_rate"], 2 / 3, abs_tol=1e-6), r
    for other in (0.25, 0.0):
        assert not math.isclose(r["coincidence_rate"], other, abs_tol=1e-6), r


def test_known_two_a_and_three_b_streams_give_six_rows_per_coin_pair_window_and_lag(tmp_path):
    """Ruling 3 item 2: every A stream with every B stream, crossed with every window, lag and coin pair."""
    rnd = random.Random(31)
    names = ("a01", "a02", "b01", "b02", "b03")
    cols = {c: {k: bursty(rnd, 300, 12, 3) for k in names} for c in ("AAA", "BBB")}
    path = make_table(tmp_path / "in.parquet", cols)
    ok(run(tmp_path, path, "a01,a02", "b01,b02,b03", window="1,4", lag="0,2", draws="5"))
    rows = together(tmp_path / "out")
    keys = sorted((r["coin_a"], r["coin_b"], r["stream_a"], r["stream_b"], r["window"], r["lag"]) for r in rows)
    want_keys = sorted((c, c, sa, sb, w, g) for c in ("AAA", "BBB") for sa in ("a01", "a02")
                       for sb in ("b01", "b02", "b03") for w in (1, 4) for g in (0, 2))
    assert keys == want_keys, keys
    for r in rows:
        a = ones(cols[r["coin_a"]][r["stream_a"]])
        b = ones(cols[r["coin_b"]][r["stream_b"]])
        assert r["n_b_events"] == n_kept(b, r["window"], r["lag"]), r
        want = recount_trigger(a, b, r["window"], r["lag"])
        assert math.isclose(r["coincidence_rate"], want, abs_tol=1e-6), (r, want)


def test_known_shift_null_wraps_round_so_every_draw_keeps_the_a_count(tmp_path):
    """Ruling 3 item 3: A at every minute but one (minute 44), B every 3rd minute (never 44), window 0, lag 0.
    A circular shift moves the one empty minute somewhere else and keeps the other 89 A events, so a draw leaves
    at most one B unfollowed: every draw is 28/29 or 1, and so is their mean. A shift that dropped the minutes
    pushed past the end would empty a whole run of minutes and leave many B events unfollowed."""
    a = [0 if i == 44 else 1 for i in range(90)]
    b = [1 if i % 3 == 0 and i > 0 else 0 for i in range(90)]
    nb = sum(b)
    assert nb == 29 and b[44] == 0
    path = make_table(tmp_path / "in.parquet", {"XXX": {"a01": a, "b01": b}})
    ok(run(tmp_path, path, "a01", "b01", window="0", lag="0", null="shift", gaps="fill", draws="80", seed="9"))
    r = together(tmp_path / "out")[0]
    assert r["n_b_events"] == nb, r
    assert math.isclose(r["coincidence_rate"], 1.0, abs_tol=1e-6), r
    assert (nb - 1) / nb - 1e-6 <= r["null_rate"] <= 1.0 + 1e-6, r


def gap_table(path, start=D0):
    """Coin XXX, minutes 0-59 and 61-120 (minute 60 missing from the table), minute_t int64 unix s of the minute
    end as the real cut keeps it, a01 and b01 int64 0/1. First stretch: A at every minute, B at 9, 14, ..., 54.
    Second stretch: no A, B at 69, 74, ..., 114."""
    idx = [i for i in range(121) if i != 60]
    a = [1 if i < 60 else 0 for i in idx]
    b = [1 if (i % 5 == 4 and 9 <= i <= 54) or (i % 5 == 4 and 69 <= i <= 114) else 0 for i in idx]
    pq.write_table(pa.table({"coin": pa.array(["XXX"] * len(idx), pa.string()),
                             "minute_t": pa.array([start + 60 * (i + 1) for i in idx], pa.int64()),
                             "a01": pa.array(a, pa.int64()), "b01": pa.array(b, pa.int64())}), path)
    return path, sum(b)


def test_known_shift_null_with_gaps_stretch_never_wraps_across_a_missing_minute(tmp_path):
    """Ruling 3 item 3: under --gaps stretch each run of back-to-back minutes is shifted round inside itself.
    The first stretch keeps an A at every minute in every draw (its 10 B always followed), the second keeps no A
    (its 10 B never followed): every draw is 0.5, spread 0, the same as the data, under a pooled count or a mean
    of the two stretch rates. A wrap across the missing minute (the coin taken as one series) would bring empty
    minutes into the first stretch and A events into the second, so the draws would differ. The same table under
    --gaps fill, one series per coin, does spread: it shows the test can see a wrap across the gap."""
    path, nb = gap_table(tmp_path / "in.parquet")
    assert nb == 20
    ok(run(tmp_path, path, "a01", "b01", window="0", lag="0", null="shift", gaps="stretch", draws="60", seed="4",
           out=tmp_path / "os"))
    s = together(tmp_path / "os")[0]
    assert math.isclose(s["coincidence_rate"], 0.5, abs_tol=1e-6), s
    assert math.isclose(s["null_rate"], 0.5, abs_tol=1e-6), s
    assert math.isclose(s["null_spread"], 0.0, abs_tol=1e-9), s
    assert math.isclose(s["share_at_or_beyond"], 1.0), s
    ok(run(tmp_path, path, "a01", "b01", window="0", lag="0", null="shift", gaps="fill", draws="60", seed="4",
           out=tmp_path / "of"))
    f = together(tmp_path / "of")[0]
    assert math.isclose(f["coincidence_rate"], 0.5, abs_tol=1e-6), f
    assert f["null_spread"] > 0, f
