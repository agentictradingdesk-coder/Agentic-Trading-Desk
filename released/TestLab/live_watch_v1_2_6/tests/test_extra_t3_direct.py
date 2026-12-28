"""live_watch_v1_2_6 T3 extra (tester2): run src/lw_fast_v4.py in-process so its lines count, and pin each function.

1. The T2 planted tests run again here with lw_world.run replaced by an in-process call of main(argv).
2. Exact-output tests of each function (settings, readers, V1_2_5 judgement, fill compute, live state and alerts,
   replay refusals, the __main__ entry). Known answers come from ARCHITECTURE 6.3/6.5, rulings 1 and 3 and V1_2_5's
   behaviour that the tool keeps (its docstring), worked by hand below.
"""
import calendar
import importlib.util
import io
import json
import os
import runpy
import subprocess
from contextlib import redirect_stderr, redirect_stdout

import numpy as np
import pytest

import lw_world as W
from test_fill_planted import (  # noqa: F401  (collected again here, in-process)
    test_cutoff_future_lines_change_nothing,
    test_known_history_spans_both_days,
    test_known_live_run_appends_and_reds_on_second,
    test_known_no_share_line_breaks_red,
    test_known_normal_low_spares_a_wide_file,
    test_known_outage_amber_then_red,
    test_known_replay_writes_only_its_out_file,
    test_known_short_history_ratio_alone,
    test_known_strictly_under_and_why_text,
    test_known_usual_zero_is_fixed_and_red,
    test_known_window_edge,
    test_planted_bad_fill_setting_refused,
    test_planted_garbage_line_is_skipped,
    test_planted_replay_bad_day_refused,
    test_planted_replay_out_file_exists_refused,
    test_property_replay_matches_recount,
    test_recount_random_world,
)

D0 = calendar.timegm((2026, 12, 10, 0, 0, 0))
NOW = D0 + 3600 + 30


def load():
    """A fresh import of src/lw_fast_v4.py."""
    spec = importlib.util.spec_from_file_location("lw_fast_v4", W.TOOL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


M = load()


@pytest.fixture(autouse=True)
def in_process(monkeypatch):
    """lw_world.run calls main(argv) of the imported module, catching its stdout and stderr."""
    def run(args, timeout=300):
        """In-process stand-in for the subprocess run."""
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = M.main(list(args))
        return subprocess.CompletedProcess(args, rc, out.getvalue(), err.getvalue())
    monkeypatch.setattr(W, "run", run)


def call(argv):
    """(exit, stdout, stderr) of main(argv) in-process."""
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        rc = M.main(argv)
    return rc, out.getvalue(), err.getvalue()


# ------------------------------------------------------------------ settings

def test_t3_settings_reads_key_values(tmp_path):
    """Comments, blank lines and lines without '=' are skipped; the value keeps everything after the first '='."""
    p = tmp_path / "s.env"
    p.write_text("# c\n\nA=1\nnoequals\n B = x=y \nC=\n")
    assert M.settings(str(p)) == {"A": "1", "B ": " x=y", "C": ""}


def test_t3_fill_settings_defaults_and_edges():
    """Absent or empty keys take the ask's values; the edges amber 1, red == amber, 1 h, 1 line, 0 % are allowed."""
    assert M.fill_settings({}) == {"amber": 0.9, "red": 0.5, "window_s": 86400.0, "min_lines": 30, "low_pct": 1.0}
    assert M.fill_settings({"FILL_AMBER": " "})["amber"] == 0.9
    got = M.fill_settings({"FILL_AMBER": "1", "FILL_RED": "1", "FILL_WINDOW_H": "1", "FILL_MIN_LINES": "1",
                           "FILL_LOW_PCT": "0"})
    assert got == {"amber": 1.0, "red": 1.0, "window_s": 3600.0, "min_lines": 1, "low_pct": 0.0}
    assert type(got["min_lines"]) is int


@pytest.mark.parametrize("key, value, words", [
    ("FILL_AMBER", "abc", "FILL_AMBER=abc is not a number"),
    ("FILL_AMBER", "nan", "FILL_AMBER=nan is not a finite number"),
    ("FILL_RED", "inf", "FILL_RED=inf is not a finite number"),
    ("FILL_RED", "-inf", "FILL_RED=-inf is not a finite number"),
    ("FILL_AMBER", "1.01", "FILL_AMBER=1.01 must be a share in (0, 1]"),
    ("FILL_AMBER", "0", "FILL_AMBER=0.0 must be a share in (0, 1]"),
    ("FILL_RED", "0", "FILL_RED=0.0 must be a share in (0, 1]"),
    ("FILL_RED", "1.5", "FILL_RED=1.5 must be a share in (0, 1]"),
    ("FILL_RED", "0.95", "FILL_RED=0.95 is over FILL_AMBER=0.9"),
    ("FILL_WINDOW_H", "0.99", "FILL_WINDOW_H=0.99 is under 1 hour"),
    ("FILL_MIN_LINES", "0", "FILL_MIN_LINES=0.0 must be a whole number of at least 1"),
    ("FILL_MIN_LINES", "2.5", "FILL_MIN_LINES=2.5 must be a whole number of at least 1"),
    ("FILL_LOW_PCT", "100", "FILL_LOW_PCT=100.0 must be at least 0 and under 100"),
    ("FILL_LOW_PCT", "-0.5", "FILL_LOW_PCT=-0.5 must be at least 0 and under 100"),
])
def test_t3_fill_settings_refusals_word_for_word(key, value, words):
    """Each bad FILL_* value is refused with its own words (6.5)."""
    with pytest.raises(M.Refused) as e:
        M.fill_settings({key: value})
    assert str(e.value) == words


# ------------------------------------------------------------------ readers

def test_t3_tail_rows_skips_and_cuts(tmp_path):
    """Header, comment, short and non-integer rows are skipped; past max_bytes the first, cut row is dropped."""
    p = tmp_path / "e.tsv"
    p.write_text("code\tcoin\tas_of_us\tknown_at_us\tvalue\n#x\t1\t2\t3\t4\na\tb\nc\tBTC\tx\t1\t1\n"
                 "c1\tBTC\t1\t2\tv\nc2\tBTC\t3\t4\tw\nc3\tBTC\t5\t6\tz\n")
    assert M.tail_rows(str(p)) == [("c1", "BTC", 1, 2, "v"), ("c2", "BTC", 3, 4, "w"), ("c3", "BTC", 5, 6, "z")]
    q = tmp_path / "f.tsv"
    body = "c1\tBTC\t1\t2\tv\nc2\tBTC\t3\t4\tw\nc3\tBTC\t5\t6\tz\n"
    q.write_text(body)
    assert len(body) == 39
    assert M.tail_rows(str(q), max_bytes=39) == [("c1", "BTC", 1, 2, "v"), ("c2", "BTC", 3, 4, "w"),
                                                 ("c3", "BTC", 5, 6, "z")]
    assert M.tail_rows(str(q), max_bytes=20) == [("c3", "BTC", 5, 6, "z")]
    assert M.tail_rows(str(q), max_bytes=38) == [("c2", "BTC", 3, 4, "w"), ("c3", "BTC", 5, 6, "z")]


def test_t3_newest_file_and_sidecars_this_hour_then_last(tmp_path):
    """This hour's file first, else the last hour's; none gives None and []."""
    root = tmp_path / "root"
    assert M.newest_file(str(root), NOW) is None
    assert M.sidecars(str(root), NOW) == []
    d = root / "day=20261210"
    d.mkdir(parents=True)
    (d / "export_00.tsv").write_text("x\n")
    (d / "export_00.r1.last.json").write_text("{}")
    assert M.newest_file(str(root), NOW) == str(d / "export_00.tsv")
    assert M.sidecars(str(root), NOW) == [str(d / "export_00.r1.last.json")]
    (d / "export_01.tsv").write_text("x\n")
    (d / "export_01.r2.last.json").write_text("{}")
    assert M.newest_file(str(root), NOW) == str(d / "export_01.tsv")
    assert M.sidecars(str(root), NOW) == [str(d / "export_01.r2.last.json")]
    prev = tmp_path / "r2" / "day=20261209"
    prev.mkdir(parents=True)
    (prev / "export_23.tsv").write_text("x\n")
    assert M.newest_file(str(tmp_path / "r2"), D0 + 30) == str(prev / "export_23.tsv")


@pytest.mark.parametrize("lmax, age, want", [
    (30, 0, "GREEN"), (30.5, 0, "AMBER"), (120, 0, "AMBER"), (120.5, 0, "RED"),
    (0, 90, "GREEN"), (0, 90.5, "AMBER"), (0, 180, "AMBER"), (0, 180.5, "RED"),
])
def test_t3_level_of_edges(lmax, age, want):
    """V1_2_5: lag over amber/red, age over amber/red + 60 s; strictly over."""
    assert M.level_of(lmax, age, 30, 120) == want


def sidecar(path, codes):
    """A sidecar json at path."""
    path.write_text(json.dumps({"codes": codes}))
    return str(path)


def code(t, p50, lmax, nonempty, rows):
    """One sidecar code entry with as_of at epoch seconds t."""
    return {"as_of_us": t * 10**6, "lag_p50_s": p50, "lag_max_s": lmax, "nonempty": nonempty, "rows": rows}


def test_t3_judge_bin_exact(tmp_path):
    """Newest minute per code over every sidecar; median p50, max lag, summed cells and rows; bad files skipped."""
    top = D0 + 3600
    a = sidecar(tmp_path / "a.last.json", {"a": code(top, 1.0, 2.0, 3, 5), "b": code(top - 60, 9, 99, 9, 9)})
    b = sidecar(tmp_path / "b.last.json", {"c": code(top, 3.0, 5.0, 4, 6), "a": code(top - 60, 9, 99, 9, 9)})
    bad = tmp_path / "bad.last.json"
    bad.write_text("{not json")
    nocodes = tmp_path / "n.last.json"
    nocodes.write_text("{}")
    files = [a, str(tmp_path / "other.json"), str(bad), str(tmp_path / "gone.last.json"), str(nocodes), b]
    r = M.judge_bin("x", files, set(), 30, 120, top + 30)
    assert r == {"name": "x", "level": "GREEN", "top": top * 10**6, "path": a,
                 "why": "newest as_of 01:00:00Z: age 30 s, lag p50 2.0 s max 5.0 s, cells 7 of 11 (lag AMBER over 30 s,"
                        " RED over 120 s; age + 60 s; binary)"}
    r = M.judge_bin("x", files, {"b"}, 30, 120, top + 30)
    assert r["top"] == (top - 60) * 10**6 and r["level"] == "AMBER"
    assert "cells 9 of 9" in r["why"] and "age 90 s" in r["why"]


def test_t3_judge_bin_nothing():
    """No row: RED with the codes named, or 'any code'; the path is the first file or ''."""
    assert M.judge_bin("x", [], set(), 30, 120, NOW) == {
        "name": "x", "level": "RED", "why": "no row of any code in the newest binary part", "path": ""}
    assert M.judge_bin("x", ["/no/such.last.json"], {"zz"}, 30, 120, NOW) == {
        "name": "x", "level": "RED", "why": "no row of {'zz'} in the newest binary part", "path": "/no/such.last.json"}


def export(root, hour_t, rows):
    """An export_HH.tsv text file of rows (code, as_of s, known s, value) for the hour of hour_t."""
    g = M.time.gmtime(hour_t)
    d = root / ("day=%s" % M.time.strftime("%Y%m%d", g))
    d.mkdir(parents=True, exist_ok=True)
    p = d / ("export_%s.tsv" % M.time.strftime("%H", g))
    body = ["code\tcoin\tas_of_us\tknown_at_us\tvalue"]
    body += ["%s\tBTC\t%d\t%d\t%s" % (c, a * 10**6, k * 10**6, v) for c, a, k, v in rows]
    p.write_text("\n".join(body) + "\n")
    return str(p)


def test_t3_judge_text_exact(tmp_path):
    """Newest minute rows: lags known - as_of, median and max, cells count non-NaN values."""
    top = D0 + 3600
    root = tmp_path / "root"
    assert M.judge_text("x", str(root), set(), 30, 120, NOW) == {
        "name": "x", "level": "RED", "why": "no export file this hour or the last", "path": str(root)}
    p = export(root, NOW, [("c1", top, top + 1, "1.5"), ("c2", top, top + 2, "NaN"), ("c3", top - 60, top, "1"),
                           ("c4", top, top + 4, "nan"), ("c5", top, top + 1, "")])
    r = M.judge_text("x", str(root), set(), 30, 120, NOW)
    assert r == {"name": "x", "level": "GREEN", "top": top * 10**6, "path": p,
                 "why": "newest as_of 01:00:00Z: age 30 s, lag p50 1.5 s max 4.0 s, cells 1 of 4 (lag AMBER over 30 s,"
                        " RED over 120 s; age + 60 s)"}
    r = M.judge_text("x", str(root), {"c3"}, 30, 120, NOW)
    assert r["top"] == (top - 60) * 10**6 and "cells 1 of 1" in r["why"] and "lag p50 60.0 s max 60.0 s" in r["why"]
    assert r["level"] == "AMBER"
    assert M.judge_text("x", str(root), {"zz"}, 30, 120, NOW) == {
        "name": "x", "level": "RED", "why": "no row of {'zz'} in the newest file", "path": p}


def test_t3_judge_picks_the_newer(tmp_path):
    """Text and binary: binary wins on an equal or newer minute, text on a newer one, binary when text has none."""
    top = D0 + 3600
    root = tmp_path / "root"
    d = root / "day=20261210"
    d.mkdir(parents=True)
    sidecar(d / "export_01.r1.last.json", {"a": code(top, 1.0, 1.0, 1, 1)})
    assert M.judge("x", str(root), set(), 30, 120, NOW)["why"].endswith("binary)")
    export(root, NOW, [("a", top, top + 1, "1")])
    assert M.judge("x", str(root), set(), 30, 120, NOW)["why"].endswith("binary)")
    export(root, NOW, [("a", top + 10, top + 11, "1")])
    assert M.judge("x", str(root), set(), 30, 120, NOW)["why"].endswith("age + 60 s)")
    assert M.judge("x", str(tmp_path / "none"), set(), 30, 120, NOW)["why"] == "no export file this hour or the last"


# ------------------------------------------------------------------ clock and lines

def test_t3_days_from_civil_and_to_epoch():
    """Proleptic days and stamps; out-of-range fields give None; second 60 is allowed."""
    assert M.days_from_civil(1970, 1, 1) == 0
    assert M.days_from_civil(1969, 12, 31) == -1
    assert M.days_from_civil(2000, 3, 1) == 11017
    assert M.days_from_civil(2000, 2, 29) == 11016
    assert M.days_from_civil(0, 1, 1) == -719528
    assert M.days_from_civil(0, 3, 1) == -719528 + 60
    assert M.to_epoch("2026-12-10T00:00:00Z") == D0
    assert M.to_epoch("2026-12-10T23:59:60Z") == D0 + 86400
    for bad in ("2026-13-01T00:00:00Z", "2026-00-01T00:00:00Z", "2026-12-00T00:00:00Z", "2026-12-32T00:00:00Z",
                "2026-12-10T24:00:00Z", "2026-12-10T00:60:00Z", "2026-12-10T00:00:61Z", "2026-12-10T00:00:00",
                "x2026-12-10T00:00:00Z"):
        assert M.to_epoch(bad) is None, bad
    assert M.to_epoch("2026-12-31T23:59:59Z") == calendar.timegm((2026, 12, 31, 23, 59, 59, 0, 0, 0))


def test_t3_parse_fast_line_forms():
    """Exact tuples; every malformed form gives None."""
    ln = W.line(D0 + 60, "f", 4, 10)
    p = M.parse_fast_line(ln)
    assert p[:3] == (D0 + 60, "2026-12-10T00:01:00Z", "GREEN") and p[4:] == ("f", 4, 10)
    assert p[3] == ln.rstrip("\n").split("\t", 1)[1].split(None, 1)[1]
    q = M.parse_fast_line(W.line(D0, "g", None, None))
    assert q[2] == "RED" and q[4:] == ("g", None, None)
    assert M.parse_fast_line("2026-12-10T00:00:00Z\tGREEN fast x: cells 0 of 0 p")[5:] == (0, 0)
    for bad in ("no tab here", "2026-12-10T00:00:00Z\tGREEN", "bad\tGREEN fast x: y", "2026-12-10T00:00:00Z\tBLUE fast x: y",
                "2026-12-10T00:00:00Z\tGREEN fast", "2026-12-10T00:00:00Z\tGREEN fast x y"):
        assert M.parse_fast_line(bad) is None, bad


def test_t3_read_fast_lines_and_days(tmp_path):
    """Missing file gives []; blank and bad lines are skipped; days_between lists each UTC day."""
    assert M.read_fast_lines(str(tmp_path), "20261210") == []
    (tmp_path / "FAST_20261210.tsv").write_bytes(b"\n" + W.line(D0, "a", 1, 2).encode() + b"bad \xff line\n  \n")
    got = M.read_fast_lines(str(tmp_path), "20261210")
    assert len(got) == 1 and got[0][4:] == ("a", 1, 2)
    assert M.days_between(D0 - 1, D0) == ["20261209", "20261210"]
    assert M.days_between(D0, D0 + 86399) == ["20261210"]
    assert M.days_between(D0 - 86400 - 1, D0 + 86400) == ["20261208", "20261209", "20261210", "20261211"]


def test_t3_day_start():
    """Real YYYYMMDD days only."""
    assert M.day_start("20261210") == D0
    assert M.day_start("20240229") == calendar.timegm((2024, 2, 29, 0, 0, 0))
    for bad in ("20260230", "20261310", "20261200", "20260010", "2026121a", "202612100", "20261232"):
        assert M.day_start(bad) is None, bad


# ------------------------------------------------------------------ fill compute

def test_t3_share_and_history_index():
    """share None without a count or M 0; the index sorts by time, keeps int64 times and NaN for no share."""
    assert M.share_of(None, 10) is None and M.share_of(3, 0) is None and M.share_of(3, None) is None
    assert M.share_of(0, 4) == 0.0 and M.share_of(3, 4) == 0.75
    lines = [(300, "", "", "", "a", 1, 4), (100, "", "", "", "a", 2, 4), (200, "", "", "", "a", None, None),
             (150, "", "", "", "b", 1, 1)]
    idx = M.history_index(lines)
    assert sorted(idx) == ["a", "b"]
    t, s = idx["a"]
    assert t.dtype == np.int64 and s.dtype == np.float64
    assert t.tolist() == [100, 200, 300]
    assert s[0] == 0.5 and np.isnan(s[1]) and s[2] == 0.25


def test_t3_window_of():
    """[t - w, t) by searchsorted left; the line before is the newest in it, NaN when none or an unknown name."""
    idx = {"a": (np.array([100, 200, 300], dtype=np.int64), np.array([0.1, 0.2, np.nan]))}
    w, prev = M.window_of(idx, "a", 300, 200)
    assert w.tolist() == [0.1, 0.2] and prev == 0.2
    w, prev = M.window_of(idx, "a", 300, 100)
    assert w.tolist() == [0.2] and prev == 0.2
    w, prev = M.window_of(idx, "a", 301, 100)
    assert len(w) == 1 and np.isnan(w[0]) and np.isnan(prev)
    w, prev = M.window_of(idx, "a", 250, 100)
    assert w.tolist() == [0.2] and prev == 0.2
    w, prev = M.window_of(idx, "a", 100, 500)
    assert w.tolist() == [] and np.isnan(prev)
    w, prev = M.window_of(idx, "zz", 100, 500)
    assert len(w) == 0 and np.isnan(prev)


def test_t3_usual_fill_and_normal_low():
    """Median even and odd, fixed under min lines or median 0; normal low element floor(n * pct / 100)."""
    u, f, srt = M.usual_fill(np.array([0.8, 0.2, np.nan, 0.6, 0.4]), 2)
    assert (u, f, srt.tolist()) == (0.5, "", [0.2, 0.4, 0.6, 0.8])
    assert M.usual_fill(np.array([0.9, 0.1, 0.3]), 3)[:2] == (0.3, "")
    assert M.usual_fill(np.array([0.9, 0.1, 0.3]), 4)[:2] == (1.0, " (fixed: 3 lines of history, under FILL_MIN_LINES)")
    assert M.usual_fill(np.array([0.0, 0.0, 0.5]), 1)[:2] == (1.0, " (fixed: usual 0)")
    assert M.usual_fill(np.array([0.0, 0.5]), 1)[:2] == (0.25, "")
    srt = np.array([0.0, 0.2, 0.4, 0.6, 0.8])
    assert M.normal_low(srt, False, 50, 2) == 0.6
    assert M.normal_low(srt, False, 0, 4) == 0.2
    assert M.normal_low(srt, False, 99, 4) == 0.8
    assert M.normal_low(srt, False, 50, 5) == 1.0
    assert M.normal_low(srt, True, 50, 1) == 1.0


@pytest.mark.parametrize("share, prev, usual, low, want", [
    (0.1, float("nan"), 1.0, 1.0, "AMBER"), (0.1, 0.4, 1.0, 1.0, "RED"), (0.5, 0.1, 1.0, 1.0, "AMBER"),
    (0.1, 0.5, 1.0, 1.0, "AMBER"), (0.2, 0.2, 0.5, 1.0, "RED"), (0.25, 0.1, 0.5, 1.0, "AMBER"),
    (0.95, 0.1, 1.0, 1.0, "GREEN"), (0.9, 0.9, 1.0, 1.0, "GREEN"), (0.8, 0.9, 1.0, 0.8, "GREEN"),
    (0.8, 0.9, 1.0, 0.81, "AMBER"), (0.4, 0.9, 0.5, 0.3, "GREEN"),
])
def test_t3_fill_level(share, prev, usual, low, want):
    """RED needs both ratios strictly under red; AMBER the ratio under amber and the share under the low."""
    assert M.fill_level(share, prev, usual, low, 0.9, 0.5) == want


def test_t3_worst_and_judge_fill():
    """worst by rank; judge_fill's exact text; no share gives GREEN and no text."""
    assert M.worst("GREEN", "AMBER") == "AMBER" and M.worst("RED", "GREEN") == "RED" and M.worst("AMBER", "AMBER") == "AMBER"
    cfg = M.fill_settings({})
    assert M.judge_fill({}, "a", NOW, None, None, cfg) == ("GREEN", "")
    assert M.judge_fill({}, "a", NOW, 3, 0, cfg) == ("GREEN", "")
    assert M.judge_fill({}, "a", NOW, 4, 10, cfg) == (
        "AMBER", "; fill 4 of 10 = 0.40 of usual 1.000 (fixed: 0 lines of history, under FILL_MIN_LINES)")
    lines = [(NOW - 60 * k, "", "", "", "a", 5, 10) for k in range(1, 4)]
    cfg2 = M.fill_settings({"FILL_MIN_LINES": "3"})
    assert M.judge_fill(M.history_index(lines), "a", NOW, 2, 10, cfg2) == ("AMBER", "; fill 2 of 10 = 0.40 of usual 0.500")
    zero = [(NOW - 60 * k, "", "", "", "a", 0, 10) for k in range(1, 4)]
    assert M.judge_fill(M.history_index(zero), "a", NOW, 0, 10, cfg2) == ("RED", "; fill 0 of 10 = 0.00 of usual 1.000"
                                                                                  " (fixed: usual 0)")


def test_t3_replay_line_forms():
    """A line without a share keeps its stored level and text; with one, worst level and the fill text before the path."""
    cfg = M.fill_settings({})
    p = M.parse_fast_line(W.line(D0, "a", None, None))
    assert M.replay_line(p, {}, cfg) == "%s\tRED   %s\n" % (p[1], p[3])
    q = M.parse_fast_line(W.line(D0, "a", 4, 10, "RED"))
    why, path = q[3].rsplit(" ", 1)
    assert M.replay_line(q, {}, cfg) == ("%s\tRED   %s; fill 4 of 10 = 0.40 of usual 1.000 (fixed: 0 lines of history,"
                                         " under FILL_MIN_LINES) %s\n" % (q[1], why, path))


# ------------------------------------------------------------------ replay and main refusals

def test_t3_replay_refusals_word_for_word(tmp_path):
    """Usage, missing settings, no OUT: exit 2 and 'refused: <words>' on stderr, nothing on stdout."""
    assert call(["--replay", "a"]) == (2, "", "refused: usage: lw_fast_v4.py --replay <settings env> <day YYYYMMDD>"
                                                " <out tsv>\n")
    miss = str(tmp_path / "none.env")
    assert call(["--replay", miss, "20261210", str(tmp_path / "o.tsv")]) == (
        2, "", "refused: settings file %s is missing\n" % miss)
    env = tmp_path / "s.env"
    env.write_text("FAST=\n")
    assert call(["--replay", str(env), "20261210", str(tmp_path / "o.tsv")]) == (
        2, "", "refused: settings %s has no OUT\n" % env)
    env.write_text("OUT=%s\n" % tmp_path)
    assert call(["--replay", str(env), "2026121x", str(tmp_path / "o.tsv")]) == (
        2, "", "refused: day 2026121x is not a YYYYMMDD date\n")
    src = os.path.join(str(tmp_path), "FAST_20261210.tsv")
    assert call(["--replay", str(env), "20261210", str(tmp_path / "o.tsv")]) == (
        2, "", "refused: day 20261210 has no FAST file: %s\n" % src)
    assert not (tmp_path / "o.tsv").exists()


def test_t3_live_usage_refused():
    """Live with no or two arguments: exit 2 with the usage words."""
    words = "refused: usage: lw_fast_v4.py <settings env> | --replay <settings env> <day YYYYMMDD> <out tsv>\n"
    assert call([]) == (2, "", words)
    assert call(["a", "b"]) == (2, "", words)


def test_t3_replay_history_from_days_before(tmp_path):
    """Replay with a 30 h window reads two day files before; their lines are history, never output."""
    out = tmp_path / "out"
    rows = [(D0 - 86400 - 3600 + 60 * k, "a", 5, 10) for k in range(10)] + [(D0 + 60, "a", 5, 10)]
    W.write_world(str(out), rows)
    env = W.write_settings(str(tmp_path / "s.env"), str(out), FILL_WINDOW_H="30", FILL_MIN_LINES="5")
    rc, so, se = call(["--replay", env, "20261210", str(tmp_path / "o.tsv")])
    assert (rc, so, se) == (0, "", "")
    got = (tmp_path / "o.tsv").read_text().splitlines()
    assert len(got) == 1 and "; fill 5 of 10 = 1.00 of usual 0.500" in got[0]


# ------------------------------------------------------------------ live: state, alerts, restart, notify

def live_env(tmp_path, root, extra=""):
    """A live settings file with one FAST item 'x' on root."""
    out = tmp_path / "out"
    board = tmp_path / "BOARD.tsv"
    p = tmp_path / "live.env"
    p.write_text("OUT=%s\nFAST=x|%s|c1,,c2|30|120; ;\nNOTIFY=macos\nRESTART_AFTER=2\nBOARD=%s\n%s"
                 % (out, root, board, extra))
    return str(p), out, board


def test_t3_live_alerts_restart_and_recover(tmp_path, monkeypatch):
    """RED twice alerts once (15 min quiet), RESTART_AFTER=2 writes one request, GREEN after an alert says RECOVERED;
    each alert goes to ALERTS.tsv, BOARD and a notification; STATE_FAST.json keeps the counts."""
    clock = [float(NOW)]
    monkeypatch.setattr(M.time, "time", lambda: clock[0])
    sent = []
    monkeypatch.setattr(M.subprocess, "run", lambda args, **kw: sent.append((args, kw)))
    root = tmp_path / "root"
    env, out, board = live_env(tmp_path, root)
    red = "RED   fast x: no export file this hour or the last %s" % root

    assert call([env]) == (0, red + "\n", "")
    assert json.loads((out / "STATE_FAST.json").read_text()) == {"x": {"reds": 1, "alerted": 0}}
    assert not (out / "ALERTS.tsv").exists() and not sent

    clock[0] = NOW + 60
    rc, so, _ = call([env])
    alert = "ALERT x: no export file this hour or the last"
    restart = "RESTART REQUESTED x after 2 RED minutes"
    assert rc == 0 and so == "\n".join([red, alert, restart]) + "\n"
    st = "2026-12-10T01:01:30Z"
    want = "%s LIVE_WATCH FAST %s\n%s LIVE_WATCH FAST %s\n" % (st, alert, st, restart)
    assert (out / "ALERTS.tsv").read_text() == want and board.read_text() == want
    rq = json.loads((out / "RESTART_REQUEST_x.json").read_text())
    assert rq == {"name": "x", "utc": st, "reds": 2, "why": "no export file this hour or the last"}
    assert json.loads((out / "STATE_FAST.json").read_text()) == {"x": {"reds": 2, "alerted": NOW + 60}}
    assert [a[0] for a in sent] == [["/usr/bin/osascript", "-e", 'display notification "%s" with title "LIVE ALERT"' % alert],
                                    ["/usr/bin/osascript", "-e", 'display notification "%s" with title "LIVE ALERT"' % restart]]
    assert sent[0][1] == {"capture_output": True, "timeout": 10, "check": False}

    clock[0] = NOW + 120
    assert call([env]) == (0, red + "\n", "")
    assert json.loads((out / "STATE_FAST.json").read_text()) == {"x": {"reds": 3, "alerted": NOW + 60}}

    clock[0] = NOW + 60 + 900
    rc, so, _ = call([env])
    assert so == red + "\n" + alert + "\n"

    clock[0] = NOW + 1020
    top = int(clock[0] // 60) * 60
    export(root, clock[0], [("c1", top, top + 1, "1"), ("c2", top, top + 1, "2"), ("c9", top, top + 1, "NaN")])
    rc, so, _ = call([env])
    lines = so.splitlines()
    assert lines[0].startswith("GREEN fast x: newest as_of 01:17:00Z: age 30 s, lag p50 1.0 s max 1.0 s, cells 2 of 2")
    assert lines[0].endswith("; fill 2 of 2 = 1.00 of usual 1.000 (fixed: 0 lines of history, under FILL_MIN_LINES) %s"
                             % os.path.join(str(root), "day=20261210", "export_01.tsv"))
    assert lines[1].startswith("RECOVERED x: newest as_of 01:17:00Z")
    assert json.loads((out / "STATE_FAST.json").read_text()) == {"x": {"reds": 0, "alerted": 0}}
    fast = (out / "FAST_20261210.tsv").read_text().splitlines()
    assert len(fast) == 5 and fast[0] == "2026-12-10T01:00:30Z\t" + red
    assert sorted(os.listdir(out)) == ["ALERTS.tsv", "FAST_20261210.tsv", "RESTART_REQUEST_x.json", "STATE_FAST.json"]


def test_t3_live_no_restart_when_off_and_bad_state(tmp_path, monkeypatch):
    """RESTART_AFTER empty means none; an unreadable STATE_FAST.json starts afresh; no BOARD writes only ALERTS.tsv."""
    monkeypatch.setattr(M.time, "time", lambda: float(NOW))
    out = tmp_path / "out"
    out.mkdir()
    (out / "STATE_FAST.json").write_text("{broken")
    p = tmp_path / "s.env"
    p.write_text("OUT=%s\nFAST=x|%s||30|120\nRESTART_AFTER=\n" % (out, tmp_path / "none"))
    assert call([str(p)])[0] == 0
    assert json.loads((out / "STATE_FAST.json").read_text()) == {"x": {"reds": 1, "alerted": 0}}
    assert call([str(p)])[0] == 0
    assert sorted(os.listdir(out)) == ["ALERTS.tsv", "FAST_20261210.tsv", "STATE_FAST.json"]
    assert M.load_state(str(tmp_path / "nowhere")) == {}


def test_t3_notify_only_macos_quotes_and_cut(monkeypatch):
    """NOTIFY=macos only; double quotes become single ones and the text is cut to 180 characters."""
    sent = []
    monkeypatch.setattr(M.subprocess, "run", lambda args, **kw: sent.append(args))
    M.notify({"NOTIFY": ""}, "x")
    M.notify({}, "x")
    assert sent == []
    text = 'a"b' + "x" * 300
    M.notify({"NOTIFY": "macos"}, text)
    assert sent == [["/usr/bin/osascript", "-e", 'display notification "%s" with title "LIVE ALERT"' % ("a'b" + "x" * 177)]]


def test_t3_write_json_leaves_no_tmp(tmp_path):
    """write_json writes the object and leaves no .tmp file."""
    p = str(tmp_path / "s.json")
    M.write_json(p, {"a": 1})
    with open(p) as fh:
        assert json.load(fh) == {"a": 1}
    assert os.listdir(tmp_path) == ["s.json"]


def test_t3_main_entry(monkeypatch, capsys):
    """Run as a program with no argument: exit 2 and the usage words."""
    monkeypatch.setattr("sys.argv", [W.TOOL])
    with pytest.raises(SystemExit) as e:
        runpy.run_path(W.TOOL, run_name="__main__")
    assert e.value.code == 2
    assert "refused: usage: lw_fast_v4.py <settings env>" in capsys.readouterr().err
