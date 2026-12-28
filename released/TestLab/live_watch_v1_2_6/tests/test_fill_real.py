"""live_watch_v1_2_6 T2, the real stored FAST days (tester2). REAL GATE: the tool replays the lab's own stores as they are:
${HOME_DIR}/volat_store/live_watch/FAST_20261215.tsv, with history from ${HOME_DIR}/volat_store/live_watch/FAST_20261214.tsv
(and FAST_20261213.tsv for the 14 Dec replay). OUT of the settings is the real store; replay writes only its out tsv.

Expected levels: ruling 3 (testlab/rulings/live_watch_v1_2_6_3.md) for the outage of 15 Dec 02:15-02:20Z, ruling 1 (a) for
the usual at 00:00:27Z, and tester2's recount (lw_recount.py, the ruled 24 h window) for every line. Ruling 3 names two
14 Dec export AMBERs (12:59Z, 19:26Z); tester2's probe found they come only from a history cut at 12:00Z: with the ruled
window [now - 24 h, now) their normal lows are 0.440 and 0.452 under their shares 0.464 and 0.476, so they stay GREEN.
"""
import os
import random
import time

import pytest

import lw_recount as R
import lw_world as W

S14, S15, S13 = (os.path.join(W.STORE, "FAST_%s.tsv" % d) for d in ("20261214", "20261215", "20261213"))
SEEN_UNTIL = "2026-12-15T03:43:33Z"
NAMED = {
    ("2026-12-15T02:15:41Z", "live_layer_export"): "AMBER",
    ("2026-12-15T02:16:42Z", "live_layer_export"): "RED",
    ("2026-12-15T02:17:43Z", "live_layer_export"): "RED",
    ("2026-12-15T02:18:43Z", "live_layer_export"): "RED",
    ("2026-12-15T02:19:44Z", "live_layer_export"): "RED",
    ("2026-12-15T02:16:42Z", "live_inputs_main"): "AMBER",
    ("2026-12-15T02:17:43Z", "live_inputs_main"): "AMBER",
    ("2026-12-15T02:18:43Z", "live_inputs_main"): "RED",
}


def stored_lines(path):
    """{(stamp, name): (level, rest)} of a stored FAST file."""
    with open(path) as fh:
        return {(s[0], s[2]): (s[1], s[3]) for s in (W.split(ln) for ln in fh if ln.strip())}


def do_replay(tmp, day, tag):
    """Replay a real day from the real store into tmp; (process, lines, seconds)."""
    t0 = time.perf_counter()
    proc, lines = W.replay(str(tmp), W.STORE, day, tag=tag)
    return proc, lines, time.perf_counter() - t0


@pytest.fixture(scope="module")
def real15(tmp_path_factory):
    """The tool's replay of the real 15 Dec, run once."""
    return do_replay(tmp_path_factory.mktemp("real15"), "20261215", "d15")


@pytest.fixture(scope="module")
def real14(tmp_path_factory):
    """The tool's replay of the real 14 Dec, run once."""
    return do_replay(tmp_path_factory.mktemp("real14"), "20261214", "d14")


def test_real_15dec_outage_amber_then_red(real15):
    """ASK Accepted when, ruling 3: the outage gives export AMBER 02:15:41Z, RED 02:16:42Z-02:19:44Z, main AMBER 02:16:42Z
    and 02:17:43Z, RED 02:18:43Z; ctxm leaves its stored level only inside 02:16-02:19Z; coin never changes (ruling 1 (c));
    every other line (to 03:43:33Z, the lines seen at T2) keeps its stored level and its why text up to '; fill'."""
    proc, lines, _s = real15
    assert proc.returncode == 0, proc.stderr
    stored = stored_lines(S15)
    got = {(s[0], s[2]): s for s in map(W.split, lines)}
    assert set(stored) <= set(got) | {k for k in stored if k[0] > SEEN_UNTIL}
    for key, want in NAMED.items():
        assert got[key][1] == want, key
    for (st, name), (lev, rest) in stored.items():
        if st > SEEN_UNTIL or (st, name) in NAMED:
            continue
        g = got[(st, name)]
        assert g[3].split("; fill")[0] == rest.rsplit(" ", 1)[0], (st, name)
        assert g[3].endswith(" " + rest.rsplit(" ", 1)[1]), (st, name)
        outage = "2026-12-15T02:15:00Z" <= st < "2026-12-15T02:21:00Z"
        if name == "live_inputs_ctxm" and g[1] != lev:
            assert "2026-12-15T02:16:00Z" <= st < "2026-12-15T02:20:00Z", (st, name, g[1])
        elif not (outage and name in ("live_inputs_main", "live_inputs_ctxm")):
            assert g[1] == lev, (st, name, lev, g[1])


def test_real_day_edge_first_line_uses_yesterday(real15):
    """Ruling 1 (a) and (b), the day edge: the first lines of 15 Dec (00:00:27Z) take their usual from the 24 h before,
    across FAST_20261214.tsv: export 0.786, main 1.000, coin 0.873, ctxm 0.945, none fixed, all GREEN."""
    proc, lines, _s = real15
    assert proc.returncode == 0, proc.stderr
    want = {"live_layer_export": "0.786", "live_inputs_main": "1.000", "live_inputs_coin": "0.873", "live_inputs_ctxm": "0.945"}
    first = {s[2]: s for s in map(W.split, lines) if s[0] == "2026-12-15T00:00:27Z"}
    assert set(first) == set(want)
    for name, y in want.items():
        hit = W.FILL.search(first[name][3])
        assert hit and hit.group(4) == y and not hit.group(5), (name, first[name][3])
        assert first[name][1] == "GREEN"


def test_real_14dec_afternoon_keeps_levels(real14):
    """Ruling 3's 14 Dec half (12:00Z-24:00Z): with the ruled 24 h window no line changes its stored level (see the module
    note on 12:59Z and 19:26Z)."""
    proc, lines, _s = real14
    assert proc.returncode == 0, proc.stderr
    stored = stored_lines(S14)
    got = W.levels(lines)
    half = [k for k in stored if k[0] >= "2026-12-14T12:00:00Z"]
    assert len(half) > 2000
    diff = [k for k in half if got.get(k) != stored[k][0]]
    assert not diff, diff[:5]


def test_real_recount_both_days(real14, real15):
    """Every replayed line of 14 and 15 Dec has the level and the usual y of tester2's recount."""
    hist = R.load([S13, S14, S15])
    for (proc, lines, _s), path in ((real14, S14), (real15, S15)):
        assert proc.returncode == 0, proc.stderr
        want = {(W.stamp(x[0]), x[1]): x for x in R.replay(R.load([path]), hist)}
        diff = []
        for s in map(W.split, lines):
            x = want[(s[0], s[2])]
            hit = W.FILL.search(s[3])
            if s[1] != x[3] or not hit or hit.group(4) != "%.3f" % x[4]:
                diff.append((s[0], s[2], s[1], x[3]))
        assert len(lines) > 800 and not diff, diff[:5]


def test_real_replay_is_byte_identical(tmp_path, real15):
    """N5: a second replay of the real 15 Dec gives the same bytes for the lines both saw."""
    proc, lines, _s = do_replay(tmp_path, "20261215", "again")
    assert proc.returncode == 0 and real15[0].returncode == 0, proc.stderr
    n = min(len(lines), len(real15[1]))
    assert n > 800 and lines[:n] == real15[1][:n]


def test_chance_shuffled_cells_lose_the_outage(tmp_path):
    """Chance line: with the cells counts shuffled across each file's lines (copies of the real 14 and 15 Dec in tmp), the
    share of 15 Dec lines at their expected level (recount on the real files) falls below 1."""
    rng = random.Random(7)
    out = tmp_path / "out"
    out.mkdir()
    for path in (S14, S15):
        with open(path) as fh:
            rows = [ln for ln in fh if ln.strip()]
        cells = {}
        for i, ln in enumerate(rows):
            cells.setdefault(W.split(ln)[2], []).append(i)
        new = list(rows)
        for idx in cells.values():
            texts = [R.CELLS.search(rows[i]).group(0) for i in idx]
            rng.shuffle(texts)
            for i, c in zip(idx, texts):
                new[i] = R.CELLS.sub(c, rows[i], count=1)
        (out / os.path.basename(path)).write_text("".join(new))
    proc, lines = W.replay(str(tmp_path), str(out), "20261215")
    assert proc.returncode == 0, proc.stderr
    hist = R.load([S14, S15])
    want = {(W.stamp(x[0]), x[1]): x[3] for x in R.replay(R.load([S15]), hist)}
    got = W.levels(lines)
    same = sum(1 for k, v in got.items() if want.get(k) == v)
    print("chance: %d of %d lines at their expected level" % (same, len(got)))
    assert got and same / len(got) < 1.0


def test_speed_real_replay(real15):
    """ASK Speed budget: the replay of the real 15 Dec (history from 14 Dec) ends within 10 s."""
    proc, _lines, secs = real15
    print("speed: replay of 15 Dec %.2f s" % secs)
    assert proc.returncode == 0 and secs < 10.0
