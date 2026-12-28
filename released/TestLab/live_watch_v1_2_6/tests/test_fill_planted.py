"""live_watch_v1_2_6 T2, planted worlds (tester2). Claims: answers.toml claims; rules: ARCHITECTURE 6.3, rulings 1 and 3.

Every planted line copies the real FAST line form (lw_world.py). The tool is run as the contract's command
(python3 -B src/lw_fast_v4.py --replay <settings> <day> <out tsv>, or live with <settings>).
"""
import os
import random
import time

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

import lw_recount as R
import lw_world as W

MAIN = "live_inputs_main"
EXP = "live_layer_export"


def history(name, n, m, count, end, step=60):
    """count lines of name, share n of m, one per step seconds, the last at end - step."""
    return [(end - step * k, name, n, m) for k in range(count, 0, -1)]


def last_lines(lines, name, k):
    """The last k output lines of name, split."""
    return [W.split(ln) for ln in lines if W.split(ln)[2] == name][-k:]


def test_known_outage_amber_then_red(tmp_path):
    """F3, F4, ASK example 3: a full file (170 of 170) then 0 of 170 three times: AMBER, RED, RED; why gains the fill text."""
    t = W.D0 + 6 * 3600
    rows = history(MAIN, 170, 170, 60, t) + [(t, MAIN, 0, 170), (t + 60, MAIN, 0, 170), (t + 120, MAIN, 0, 170)]
    W.write_world(str(tmp_path / "out"), rows)
    proc, lines = W.replay(str(tmp_path), str(tmp_path / "out"), W.DAY)
    assert proc.returncode == 0, proc.stderr
    got = last_lines(lines, MAIN, 3)
    assert [g[1] for g in got] == ["AMBER", "RED", "RED"]
    assert "; fill 0 of 170 = 0.00 of usual 1.000" in got[0][3]


def test_known_strictly_under_and_why_text(tmp_path):
    """D4 strictly under, F5 line form: after 40 full lines, 153 (0.90) GREEN, 152 AMBER, 85 (0.50) AMBER, 85 again GREEN
    (not under its normal low, the window's lowest non-zero share 0.50), 84 AMBER (line before 0.50 is not under), 84 RED."""
    t = W.D0 + 3 * 3600
    tail = [153, 152, 85, 85, 84, 84]
    rows = history(MAIN, 170, 170, 40, t) + [(t + 60 * k, MAIN, n, 170) for k, n in enumerate(tail)]
    W.write_world(str(tmp_path / "out"), rows)
    proc, lines = W.replay(str(tmp_path), str(tmp_path / "out"), W.DAY)
    assert proc.returncode == 0, proc.stderr
    got = last_lines(lines, MAIN, 6)
    assert [g[1] for g in got] == ["GREEN", "AMBER", "AMBER", "GREEN", "AMBER", "RED"]
    stored = W.line(t, MAIN, 153, 170)
    want = stored.split("\t")[1].rstrip("\n").split(" ", 1)[1]
    why, path = want.rsplit(" ", 1)
    first = [ln for ln in lines if ln.startswith(W.stamp(t) + "\t")][0].rstrip("\n")
    assert first == "%s\t%-5s %s; fill 153 of 170 = 0.90 of usual 1.000 %s" % (W.stamp(t), "GREEN", why, path)


def test_known_normal_low_spares_a_wide_file(tmp_path):
    """Ruling 3 (1): a wide file (N 48..71 of 84) at 50 of 84 has ratio under 0.90 but is not under its normal low: GREEN;
    45 of 84 is under both: AMBER."""
    t = W.D0 + 5 * 3600
    rows = [(t - 60 * (k + 1), EXP, 48 + k % 24, 84) for k in range(60)] + [(t, EXP, 50, 84), (t + 60, EXP, 45, 84)]
    W.write_world(str(tmp_path / "out"), rows)
    proc, lines = W.replay(str(tmp_path), str(tmp_path / "out"), W.DAY)
    assert proc.returncode == 0, proc.stderr
    assert [g[1] for g in last_lines(lines, EXP, 2)] == ["GREEN", "AMBER"]


def test_known_short_history_ratio_alone(tmp_path):
    """F2, ruling 3: under 30 lines of history the usual is 1.000 (fixed), the normal low 1.0: 0.85 AMBER, 0.95 GREEN."""
    t = W.D0 + 600
    rows = [(t + 60 * k, MAIN, 145 if k % 2 == 0 else 162, 170) for k in range(10)]
    W.write_world(str(tmp_path / "out"), rows)
    proc, lines = W.replay(str(tmp_path), str(tmp_path / "out"), W.DAY)
    assert proc.returncode == 0, proc.stderr
    got = [W.split(ln) for ln in lines]
    assert [g[1] for g in got] == ["AMBER", "GREEN"] * 5
    for g in got:
        hit = W.FILL.search(g[3])
        assert hit and hit.group(4) == "1.000" and "lines of history, under FILL_MIN_LINES" in (hit.group(5) or "")


def test_known_usual_zero_is_fixed_and_red(tmp_path):
    """Ruling 3 (2), D6: 60 empty lines give a median of 0: usual fixed 1.000 '(fixed: usual 0)', and two empty lines RED."""
    t = W.D0 + 4 * 3600
    rows = history(MAIN, 0, 170, 60, t) + [(t, MAIN, 0, 170)]
    W.write_world(str(tmp_path / "out"), rows)
    proc, lines = W.replay(str(tmp_path), str(tmp_path / "out"), W.DAY)
    assert proc.returncode == 0, proc.stderr
    got = last_lines(lines, MAIN, 1)[0]
    assert got[1] == "RED"
    assert "of usual 1.000 (fixed: usual 0)" in got[3]


def test_known_no_share_line_breaks_red(tmp_path):
    """Ruling 3 (3), F6: 0 of 170, then a line with no cells count (stored RED, kept RED, no fill text), then 0 of 170:
    AMBER, RED, AMBER (the line before has no share, so no RED from fill)."""
    t = W.D0 + 7 * 3600
    rows = history(MAIN, 170, 170, 60, t) + [(t, MAIN, 0, 170), (t + 60, MAIN, None, None), (t + 120, MAIN, 0, 170)]
    W.write_world(str(tmp_path / "out"), rows)
    proc, lines = W.replay(str(tmp_path), str(tmp_path / "out"), W.DAY)
    assert proc.returncode == 0, proc.stderr
    got = last_lines(lines, MAIN, 3)
    assert [g[1] for g in got] == ["AMBER", "RED", "AMBER"]
    assert "; fill" not in got[1][3]


def test_known_history_spans_both_days(tmp_path):
    """Ruling 1 (b): a line at 00:00:30Z takes its usual from the day before's file (60 lines at 0.50): 0.50 is GREEN."""
    t = W.D0 + 30
    rows = history(MAIN, 85, 170, 60, t) + [(t, MAIN, 85, 170)]
    W.write_world(str(tmp_path / "out"), rows)
    proc, lines = W.replay(str(tmp_path), str(tmp_path / "out"), W.DAY)
    assert proc.returncode == 0, proc.stderr
    got = [W.split(ln) for ln in lines]
    assert len(got) == 1 and got[0][1] == "GREEN"
    assert "; fill 85 of 170 = 1.00 of usual 0.500" in got[0][3]


@pytest.mark.parametrize("edge, fixed", [(0, False), (1, True)])
def test_known_window_edge(tmp_path, edge, fixed):
    """Window [now - 24 h, now): with 29 lines in it, a 30th line at exactly now - 24 h counts (median usual), one second
    earlier it does not (fixed usual)."""
    t = W.D0 + 12 * 3600
    rows = history(MAIN, 170, 170, 29, t) + [(t - 86400 - edge, MAIN, 170, 170), (t, MAIN, 170, 170)]
    W.write_world(str(tmp_path / "out"), rows)
    proc, lines = W.replay(str(tmp_path), str(tmp_path / "out"), W.DAY)
    assert proc.returncode == 0, proc.stderr
    got = [ln for ln in lines if ln.startswith(W.stamp(t) + "\t")]
    assert len(got) == 1 and ("(fixed:" in got[0]) == fixed


def test_cutoff_future_lines_change_nothing(tmp_path):
    """No lookahead (5.3): lines appended after a time never change the replayed lines before it, nor the judged line."""
    t = W.D0 + 8 * 3600
    rows = history(MAIN, 170, 170, 50, t) + [(t, MAIN, 120, 170)]
    W.write_world(str(tmp_path / "a"), rows)
    W.write_world(str(tmp_path / "b"), rows + [(t + 60 * k, MAIN, 0, 170) for k in range(1, 40)])
    pa, la = W.replay(str(tmp_path), str(tmp_path / "a"), W.DAY, tag="a")
    pb, lb = W.replay(str(tmp_path), str(tmp_path / "b"), W.DAY, tag="b")
    assert pa.returncode == 0 and pb.returncode == 0, pa.stderr + pb.stderr
    assert la and lb[: len(la)] == la


def test_known_replay_writes_only_its_out_file(tmp_path):
    """F7, N5: replay leaves OUT byte for byte as it was and a re-run is byte-identical."""
    t = W.D0 + 9 * 3600
    out = str(tmp_path / "out")
    W.write_world(out, history(MAIN, 170, 170, 40, t) + [(t, MAIN, 0, 170)])
    before = W.snapshot(out)
    pa, la = W.replay(str(tmp_path), out, W.DAY, tag="a")
    pb, lb = W.replay(str(tmp_path), out, W.DAY, tag="b")
    assert pa.returncode == 0 and pb.returncode == 0
    assert la and la == lb
    assert W.snapshot(out) == before


def test_known_live_run_appends_and_reds_on_second(tmp_path):
    """Live (F5, F8): one export at 4 of 10 cells after 40 full lines of its own: the run appends AMBER with
    '; fill 4 of 10 = 0.40 of usual 1.000'; the next run reads that line as the line before: RED."""
    now = time.time()
    top = int(now // 60) * 60 - 60
    root = tmp_path / "root"
    hour = time.gmtime(now)
    folder = root / ("day=%s" % time.strftime("%Y%m%d", hour))
    folder.mkdir(parents=True)
    rows = ["code\tcoin\tas_of_us\tknown_at_us\tvalue"]
    rows += ["c%d\tBTC\t%d\t%d\t%s" % (k, top * 10**6, (top + 1) * 10**6, "1.5" if k < 4 else "NaN") for k in range(10)]
    (folder / ("export_%s.tsv" % time.strftime("%H", hour))).write_text("\n".join(rows) + "\n")
    out = str(tmp_path / "out")
    W.write_world(out, history(MAIN, 10, 10, 40, int(now) - 120))
    env = W.write_settings(str(tmp_path / "s.env"), out, fast="%s|%s||300|600" % (MAIN, root))
    first = W.run([env])
    time.sleep(1.1)
    second = W.run([env])
    assert first.returncode == 0 and second.returncode == 0, first.stderr + second.stderr
    files = W.snapshot(out)
    mine = [ln for d in sorted(files) if d.startswith("FAST_") for ln in files[d].decode().splitlines()]
    got = [W.split(ln) for ln in mine][-2:]
    assert [g[1] for g in got] == ["AMBER", "RED"]
    assert "cells 4 of 10" in got[0][3] and "; fill 4 of 10 = 0.40 of usual 1.000" in got[0][3]


BAD = [("FILL_AMBER", "abc"), ("FILL_AMBER", "1.5"), ("FILL_AMBER", "0"), ("FILL_RED", "0.95"), ("FILL_RED", "-0.1"),
       ("FILL_WINDOW_H", "0"), ("FILL_MIN_LINES", "0"), ("FILL_LOW_PCT", "100"), ("FILL_LOW_PCT", "-1"),
       ("FILL_WINDOW_H", "x")]


@pytest.mark.parametrize("key, value", BAD)
def test_planted_bad_fill_setting_refused(tmp_path, key, value):
    """F9: a bad FILL_* setting: exit 2, the key named on stderr, no line written."""
    t = W.D0 + 3600
    W.write_world(str(tmp_path / "out"), history(MAIN, 170, 170, 40, t))
    proc, lines = W.replay(str(tmp_path), str(tmp_path / "out"), W.DAY, **{key: value})
    assert proc.returncode == 2
    assert key in proc.stderr
    assert not lines and not os.path.exists(tmp_path / "replay_r.tsv")


def test_planted_replay_out_file_exists_refused(tmp_path):
    """6.5: replay refuses an out tsv that is already there, and leaves it as it was."""
    t = W.D0 + 3600
    W.write_world(str(tmp_path / "out"), history(MAIN, 170, 170, 40, t))
    (tmp_path / "replay_r.tsv").write_text("keep\n")
    proc, lines = W.replay(str(tmp_path), str(tmp_path / "out"), W.DAY)
    assert proc.returncode == 2
    assert "replay_r.tsv" in proc.stderr
    assert lines == ["keep\n"]


@pytest.mark.parametrize("day", ["20261211", "2026121", "notaday"])
def test_planted_replay_bad_day_refused(tmp_path, day):
    """6.5: a day with no FAST file, or not YYYYMMDD: exit 2, the day named on stderr, no out file."""
    W.write_world(str(tmp_path / "out"), history(MAIN, 170, 170, 40, W.D0 + 3600))
    proc, _lines = W.replay(str(tmp_path), str(tmp_path / "out"), day)
    assert proc.returncode == 2
    assert day in proc.stderr
    assert not os.path.exists(tmp_path / "replay_r.tsv")


def test_planted_garbage_line_is_skipped(tmp_path):
    """6.5: a history line that does not parse is skipped; the check goes on (exit 0) and the next line is judged."""
    t = W.D0 + 2 * 3600
    out = tmp_path / "out"
    W.write_world(str(out), history(MAIN, 170, 170, 40, t))
    with open(out / ("FAST_%s.tsv" % W.DAY), "a") as fh:
        fh.write("not a fast line at all\n")
    W.write_world(str(out), [(t, MAIN, 0, 170)])
    proc, lines = W.replay(str(tmp_path), str(out), W.DAY)
    assert proc.returncode == 0, proc.stderr
    assert [W.split(ln)[1] for ln in lines if ln.startswith(W.stamp(t))] == ["AMBER"]


LINE = st.one_of(st.none(), st.integers(1, 200).flatmap(lambda m: st.tuples(st.integers(0, m), st.just(m))))


@settings(max_examples=15, deadline=None)
@given(
    seq=st.lists(st.tuples(st.integers(1, 20), LINE, st.sampled_from(["GREEN", "AMBER", "RED"])), min_size=1, max_size=70),
    amber=st.floats(0.3, 1.0), red_part=st.floats(0.1, 1.0), hours=st.integers(1, 3), min_lines=st.integers(1, 12),
    pct=st.integers(0, 60),
)
def test_property_replay_matches_recount(tmp_path_factory, seq, amber, red_part, hours, min_lines, pct):
    """Any lines and settings: every replayed level is the worst of the stored level and the recounted fill level, never
    better than the stored one, and the usual y in the why text is the recounted one."""
    tmp = tmp_path_factory.mktemp("prop")
    t, rows = W.D0 + 60, []
    for gap, cells, lev in seq:
        t += 60 * gap
        n, m = cells if cells else (None, None)
        rows.append((t, MAIN, n, m, lev))
    red = round(amber * red_part, 3)
    W.write_world(str(tmp / "out"), rows)
    cfg = {"amber": round(amber, 3), "red": red, "hours": hours, "min_lines": min_lines, "low_pct": pct}
    proc, lines = W.replay(str(tmp), str(tmp / "out"), W.DAY, FILL_AMBER=cfg["amber"], FILL_RED=red,
                           FILL_WINDOW_H=hours, FILL_MIN_LINES=min_lines, FILL_LOW_PCT=pct)
    assert proc.returncode == 0, proc.stderr
    parsed = [R.parse(W.line(*r)) for r in rows]
    want = R.replay(parsed, parsed, cfg)
    assert len(lines) == len(want)
    for ln, (_t, _name, stored, level, usual) in zip(lines, want):
        got = W.split(ln)
        assert got[1] == level and R.RANK[got[1]] >= R.RANK[stored]
        hit = W.FILL.search(got[3])
        assert ("; fill" in got[3]) == (hit is not None)
        if hit:
            assert hit.group(4) == "%.3f" % usual


def test_recount_random_world(tmp_path):
    """A seeded random world of four files over two days: the tool's levels equal tester2's recount line by line."""
    rng = random.Random(20261215)
    rows = []
    for name in W.NAMES:
        m = rng.choice([50, 84, 170])
        for k in range(0, 2 * 1440, 3):
            n = 0 if rng.random() < 0.03 else int(m * rng.uniform(0.5, 1.0))
            rows.append((W.D0 - 86400 + 60 * k + 27, name, n, m))
    W.write_world(str(tmp_path / "out"), rows)
    proc, lines = W.replay(str(tmp_path), str(tmp_path / "out"), W.DAY)
    assert proc.returncode == 0, proc.stderr
    parsed = [R.parse(W.line(*r)) for r in sorted(rows)]
    day = [p for p in parsed if p[0] > W.D0 - 1]
    want = {(W.stamp(x[0]), x[1]): x[3] for x in R.replay(day, parsed)}
    got = W.levels(lines)
    assert len(got) == len(want)
    diff = [k for k in want if got.get(k) != want[k]]
    assert not diff, diff[:5]
    assert any(v != "GREEN" for v in want.values())


def test_speed_live_run_within_one_second_of_v1_2_5(tmp_path):
    """N1, ASK Speed budget: with a full 24 h of history (4 files x 1,440 lines over two day files), one live run of V1_2_6
    takes at most 1 s more than V1_2_5's lw_fast_v3.py on the same settings (median of 3 runs each)."""
    import statistics
    import subprocess
    import sys
    now = time.time()
    out = str(tmp_path / "out")
    W.write_world(out, [(int(now) - 60 * k, n, 160, 170) for n in W.NAMES for k in range(1, 1441)])
    env = W.write_settings(str(tmp_path / "s.env"), out, fast=";".join("%s|%s||300|600" % (n, tmp_path / "none") for n in W.NAMES))
    v3 = "${HOME_DIR}/volat_release/Live/live_watch/LIVE_LIVE_WATCH_V1_2_5/code/lw_fast_v3.py"

    def timed(script):
        """Seconds of one run of script on env."""
        t0 = time.perf_counter()
        proc = subprocess.run([sys.executable, "-B", script, env], capture_output=True, text=True, timeout=120)
        assert proc.returncode == 0, proc.stderr
        return time.perf_counter() - t0

    old = statistics.median(timed(v3) for _ in range(3))
    new = statistics.median(timed(W.TOOL) for _ in range(3))
    print("speed: V1_2_5 %.3f s, V1_2_6 %.3f s" % (old, new))
    assert new <= old + 1.0
