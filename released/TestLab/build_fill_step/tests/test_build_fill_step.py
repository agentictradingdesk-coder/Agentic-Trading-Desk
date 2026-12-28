"""T2 tests of build_fill_step (tester, 10 Dec 2026), written from SCOPE.md, answers.toml, ARCHITECTURE.md and the DESIGN part
of ASK.md with rulings 1-5, never from src/.

Sources of each rule (ASK.md "# Design: build_fill_step" = DESIGN; ruling 4 = testlab/rulings/build_fill_step_4.md):
- order and FAILED cache / FAILED fill: DESIGN Steps 1a, 1b; ruling 4 point 1a.
- exit codes 0 OK and SHORT, 3 WAIT, 4 LATE, 1 FAILED or MISSING: DESIGN Meanings decided row "exit codes"; ruling 4 point 1b.
- LATE at or after 10:00:00Z of D+1 by --now, WAIT before, nothing else run: DESIGN step 1d, row "LATE"; ruling 4 point 1c.
- check line carried word for word: DESIGN step 1c; ruling 4 point 1d.
- covers: DESIGN step 2, row "what makes a union made from the fill"; ruling 4 point 1e.
- writes no file, one line of at most 300 characters: DESIGN Steps (last line) and Speed budget "Writes: none".
- own part under 1 s per call: DESIGN Speed budget "One unit".
- bad argument: usage on stderr, exit 2: ARCHITECTURE 5.4 and 6.5.
- real day 20261209 read only, every write to a temp root, live folder or the archive tars: ruling 4 points 1f and 3.

The tool is called in process through main(argv) (ARCHITECTURE 6.1 L5 entry: main, argv), so the planted-fault run maps
these tests to the code; one test runs the answers.toml command line as a child.
"""
import contextlib
import datetime as dt
import hashlib
import io
import json
import os
import re
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

HOME = Path(__file__).resolve().parent.parent
SRC = HOME / "src" / "build_fill_step.py"
EXIT = {"OK": 0, "SHORT": 0, "WAIT": 3, "LATE": 4, "MISSING": 1, "FAILED": 1}   # DESIGN Meanings decided, exit codes

STAND_IN = '''#!{py}
import json, os, sys, time
CFG = {cfg!r}
CALLS = {calls!r}
t0 = time.time()
args = sys.argv[1:]
sub = args[0] if args else ""
c = CFG.get(sub, {{"rc": 9, "out": ["stand-in: no such subcommand"]}})
if c.get("wait") is not None:
    r = args[args.index("--out-root") + 1]
    d = args[1]
    os.makedirs(os.path.join(r, "fill_" + d), exist_ok=True)
    with open(os.path.join(r, "fill_" + d, "WAIT_" + d + ".txt"), "w") as f:
        f.write(c["wait"] + "\\n" + "SECOND LINE NEVER PRINTED" + "\\n")
for line in c.get("out", []):
    print(line)
with open(CALLS, "a") as f:
    f.write(json.dumps({{"tool": {name!r}, "argv": args, "t0": t0, "t1": time.time()}}) + "\\n")
sys.exit(c["rc"])
'''


def d0(day):
    return int(dt.datetime.strptime(day, "%Y%m%d").replace(tzinfo=dt.timezone.utc).timestamp())


def iso(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def late_edge(day):
    """D+1 10:00:00Z in unix seconds, written apart from the tool: ARCHITECTURE 5.3 (D0 + 86400 + 36000)."""
    nxt = dt.datetime.strptime(day, "%Y%m%d") + dt.timedelta(days=1, hours=10)
    return int(nxt.replace(tzinfo=dt.timezone.utc).timestamp())


class Lab:
    """A planted root: R (fill out root), F (feed), T (refill tool), S (settings), U (union folder), stand-in children."""

    def __init__(self, base):
        self.base = Path(base)
        for n in ("R", "F", "U", "kids", "calls"):
            (self.base / n).mkdir(parents=True, exist_ok=True)
        self.R, self.F, self.U = self.base / "R", self.base / "F", self.base / "U"
        self.T = self.base / "kids" / "feed_refill.sh"
        self.T.write_text("#!/bin/sh\nexit 0\n")
        self.S = self.base / "kids" / "SETTINGS.env"
        self.S.write_text("CACHE_TRADES=/nowhere\nREFILL_OUT=/nowhere\n")
        self.calls = self.base / "calls" / "calls.jsonl"
        self.cache_tool = self.base / "kids" / "cache_stand_in.py"
        self.fill_tool = self.base / "kids" / "fill_stand_in.py"

    def kids(self, cache_rc=0, cache_out=None, fill_rc=0, fill_out=None, wait=None, check_line="B0 fill OK", check_rc=None):
        cache = {"check": {"rc": cache_rc, "out": cache_out if cache_out is not None else ["fetching", "CACHE OK DAY 85 coins"]}}
        if check_rc is None:
            check_rc = 0 if check_line.startswith(("B0 fill OK", "FILL_WAITING")) else 3   # feed_fill_before_build answers.toml
        fill = {"fill": {"rc": fill_rc, "out": fill_out or ["fill says something"], "wait": wait},
                "check": {"rc": check_rc, "out": [check_line]}}
        for path, cfg, name in ((self.cache_tool, cache, "cache"), (self.fill_tool, fill, "fill")):
            path.write_text(STAND_IN.format(py=sys.executable, cfg=cfg, calls=str(self.calls), name=name))
            path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    def run_argv(self, day, now=None):
        a = ["run", day, "--out-root", str(self.R), "--feed", str(self.F), "--refill-tool", str(self.T), "--settings", str(self.S),
             "--cache-tool", str(self.cache_tool), "--fill-tool", str(self.fill_tool)]
        return a + (["--now", now] if now else [])

    def covers_argv(self, day):
        return ["covers", day, "--fu", str(self.U), "--out-root", str(self.R)]

    def done(self):
        if not self.calls.exists():
            return []
        return [json.loads(x) for x in self.calls.read_text().splitlines() if x.strip()]


def call(argv):
    """Run the tool in process: (exit code, stdout lines, stderr text). main(argv) may return the code or raise SystemExit."""
    import build_fill_step   # lazy: with no code every test fails here, after its own planted setup

    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            rc = build_fill_step.main(argv)
        except SystemExit as e:
            rc = e.code
    rc = 0 if rc is None else rc
    return int(rc), out.getvalue().splitlines(), err.getvalue()


def expected(day, cache_rc, cache_last, fill_rc, wait_coin, check_line, now_ts):
    """The DESIGN decision table as an if-chain (the recount test uses a separate table form). Returns (end line or a
    prefix marked with a trailing '*', exit, children run)."""
    head = f"fill {day}: "
    if cache_rc in (1, 2):
        return head + f"FAILED cache exit {cache_rc}", 1, ["cache"]
    waiting = cache_rc == 3 or (cache_rc == 0 and fill_rc == 3)
    ran = ["cache"] if cache_rc == 3 else ["cache", "fill"]
    if waiting:
        if now_ts < late_edge(day):
            return head + f"WAIT FILL_WAITING {day}*", 3, ran
        return head + f"LATE DAY_LATE {day}*", 4, ran
    if cache_rc != 0:
        return None, None, None
    if fill_rc != 0:
        return head + f"FAILED fill exit {fill_rc}", 1, ["cache", "fill"]
    ran = ["cache", "fill", "check"]
    if check_line.startswith("B0 fill OK"):
        return head + "OK " + check_line, 0, ran
    if check_line.startswith("FILL_SHORT"):
        return head + "SHORT " + check_line, 0, ran
    if check_line.startswith("FILL_MISSING"):
        return head + "MISSING " + check_line, 1, ran
    return head + "FAILED check said " + check_line, 1, ran


def subcmds(lab):
    return [(c["tool"], c["argv"][0]) for c in lab.done()]


def ran_names(lab):
    m = {("cache", "check"): "cache", ("fill", "fill"): "fill", ("fill", "check"): "check"}
    return [m.get(x, str(x)) for x in subcmds(lab)]


def end_matches(line, want):
    if want.endswith("*"):
        return line.startswith(want[:-1] + " ") or line == want[:-1]
    return line == want


# ---------------------------------------------------------------- known answers

def test_known_ok_day(tmp_path):
    """DESIGN Generic, planted day not in the examples: cache OK, fill 0, check B0 fill OK -> CACHE line, OK line, exit 0."""
    lab = Lab(tmp_path)
    lab.kids(cache_out=["x", "CACHE OK 20260412 85 coins"], check_line="B0 fill OK")
    rc, out, _ = call(lab.run_argv("20260412", "2026-04-13T03:00:00Z"))
    assert out == ["fill 20260412: CACHE CACHE OK 20260412 85 coins", "fill 20260412: OK B0 fill OK"]
    assert rc == 0
    assert ran_names(lab) == ["cache", "fill", "check"]


def test_known_short_day(tmp_path):
    """DESIGN step 1c: FILL_SHORT line carried word for word, SHORT exit 0 (build now and a case)."""
    lab = Lab(tmp_path)
    line = "FILL_SHORT ETHUSDT 7 99.8 (3 rows short)"
    lab.kids(cache_out=["CACHE OK 20260303 84 coins"], check_line=line)
    rc, out, _ = call(lab.run_argv("20260303", "2026-03-04T05:00:00Z"))
    assert out == ["fill 20260303: CACHE CACHE OK 20260303 84 coins", "fill 20260303: SHORT " + line]
    assert rc == 0


def test_known_missing_day(tmp_path):
    """DESIGN step 1c: FILL_MISSING -> MISSING with the line, exit 1."""
    lab = Lab(tmp_path)
    lab.kids(cache_out=["CACHE OK 20260222 85 coins"], check_line="FILL_MISSING 20260222")
    rc, out, _ = call(lab.run_argv("20260222", "2026-02-23T05:00:00Z"))
    assert out[-1] == "fill 20260222: MISSING FILL_MISSING 20260222"
    assert rc == 1


def test_known_check_other_line_failed(tmp_path):
    """DESIGN step 1c: anything else -> FAILED check said <L>, exit 1 (even a FILL_WAITING line after fill exit 0)."""
    lab = Lab(tmp_path)
    lab.kids(cache_out=["CACHE OK 20260222 85 coins"], check_line="DAY_LATE 20260222 SOLUSDT")
    rc, out, _ = call(lab.run_argv("20260222", "2026-02-23T05:00:00Z"))
    assert out[-1] == "fill 20260222: FAILED check said DAY_LATE 20260222 SOLUSDT"
    assert rc == 1


def test_known_example3_wait_then_late(tmp_path):
    """ASK Example 3 and ruling 1: cache CACHE WAIT exit 3 at 2026-12-11T03:00Z -> WAIT FILL_WAITING, exit 3, fill not run;
    the same state at 2026-12-11T10:00Z -> LATE DAY_LATE, exit 4."""
    lab = Lab(tmp_path)
    lab.kids(cache_rc=3, cache_out=["CACHE WAIT 20261210 2"])
    rc, out, _ = call(lab.run_argv("20261210", "2026-12-11T03:00:00Z"))
    assert out[0] == "fill 20261210: CACHE CACHE WAIT 20261210 2"
    assert len(out) == 2 and out[1].startswith("fill 20261210: WAIT FILL_WAITING 20261210")
    assert rc == 3
    assert ran_names(lab) == ["cache"]
    lab.calls.unlink()
    rc, out, _ = call(lab.run_argv("20261210", "2026-12-11T10:00:00Z"))
    assert len(out) == 2 and out[1].startswith("fill 20261210: LATE DAY_LATE 20261210")
    assert rc == 4
    assert ran_names(lab) == ["cache"]


def test_known_fill_wait_line_carried(tmp_path):
    """DESIGN step 1b: fill exit 3 -> step d with WAIT_D.txt's line (first line only, Never recompute); check not run."""
    lab = Lab(tmp_path)
    wl = "WAIT 20260512: Binance trades zip of SOLUSDT not out at 2026-05-13T03:00:00Z"
    lab.kids(fill_rc=3, wait=wl)
    rc, out, _ = call(lab.run_argv("20260512", "2026-05-13T03:00:00Z"))
    assert len(out) == 2
    assert out[1].startswith("fill 20260512: WAIT FILL_WAITING 20260512 ")
    assert "SOLUSDT" in out[1]
    assert "SECOND LINE" not in out[1]
    assert rc == 3
    assert ran_names(lab) == ["cache", "fill"]


def test_known_failed_cache_exits(tmp_path):
    """DESIGN step 1a: cache exit 1 or 2 -> FAILED cache exit n, exit 1; nothing else run."""
    for n in (1, 2):
        lab = Lab(tmp_path / str(n))
        lab.kids(cache_rc=n, cache_out=["REFUSED settings lack CACHE_TRADES"])
        rc, out, _ = call(lab.run_argv("20260101", "2026-01-02T01:00:00Z"))
        assert out == ["fill 20260101: CACHE REFUSED settings lack CACHE_TRADES", f"fill 20260101: FAILED cache exit {n}"]
        assert rc == 1
        assert ran_names(lab) == ["cache"]


def test_known_failed_fill_exit(tmp_path):
    """DESIGN step 1b: fill exit other than 0 or 3 -> FAILED fill exit n, exit 1; check not run."""
    for n in (1, 2, 5):
        lab = Lab(tmp_path / str(n))
        lab.kids(fill_rc=n)
        rc, out, _ = call(lab.run_argv("20260101", "2026-01-02T01:00:00Z"))
        assert out[-1] == f"fill 20260101: FAILED fill exit {n}"
        assert rc == 1
        assert ran_names(lab) == ["cache", "fill"]


def test_known_children_arguments(tmp_path):
    """DESIGN Reuses and steps 1a-1c: cache check D --settings S; fill D --out-root R --feed F --refill-tool T --settings S --now;
    check D --out-root R --now."""
    lab = Lab(tmp_path)
    lab.kids()
    now = "2026-04-13T03:00:00Z"
    call(lab.run_argv("20260412", now))
    c = lab.done()
    assert [x["argv"][:2] for x in c] == [["check", "20260412"], ["fill", "20260412"], ["check", "20260412"]]

    def opt(argv, k):
        return argv[argv.index(k) + 1] if k in argv else None

    assert Path(opt(c[0]["argv"], "--settings")) == lab.S
    f = c[1]["argv"]
    assert (Path(opt(f, "--out-root")), Path(opt(f, "--feed")), Path(opt(f, "--refill-tool")), Path(opt(f, "--settings"))) == \
        (lab.R, lab.F, lab.T, lab.S)
    assert opt(f, "--now") == now
    assert Path(opt(c[2]["argv"], "--out-root")) == lab.R and opt(c[2]["argv"], "--now") == now


def test_known_cache_last_line_only(tmp_path):
    """DESIGN step 1a: print fill D: CACHE <its last line>; earlier stdout lines of the cache are not printed."""
    lab = Lab(tmp_path)
    lab.kids(cache_out=["first progress line", "second progress line", "CACHE OK 20260701 85 coins"])
    rc, out, _ = call(lab.run_argv("20260701", "2026-07-02T01:00:00Z"))
    assert out[0] == "fill 20260701: CACHE CACHE OK 20260701 85 coins"
    assert not any("progress" in x for x in out)


def test_known_default_clock(tmp_path):
    """DESIGN step 1 and ruling 4 point 1c: --now defaults to the call's UTC time: a day long past is LATE, a far day WAIT."""
    lab = Lab(tmp_path)
    lab.kids(cache_rc=3, cache_out=["CACHE WAIT X 1"])
    rc, out, _ = call(lab.run_argv("20200101"))
    assert rc == 4 and out[-1].startswith("fill 20200101: LATE DAY_LATE 20200101")
    rc, out, _ = call(lab.run_argv("20991230"))
    assert rc == 3 and out[-1].startswith("fill 20991230: WAIT FILL_WAITING 20991230")


def test_known_covers_answers(tmp_path):
    """DESIGN step 2: the four covers answers with exact words and exit codes."""
    lab = Lab(tmp_path)
    day = "20260415"
    assert call(lab.covers_argv(day))[:2] == (3, [f"NOT COVERED {day}: no union of {day}"])
    (lab.U / f"UNION_{day}_{day}.tsv").write_text("venue\tname\troot\tbytes\tmtime_ns\n")
    assert call(lab.covers_argv(day))[:2] == (3, [f"NOT COVERED {day}: union of {day} made from the recorder alone"])
    other = "/Users/x/feed_v2"
    (lab.U / f"UNION_{day}_{day}.from.txt").write_text(other + "\n")
    assert call(lab.covers_argv(day))[:2] == (3, [f"NOT COVERED {day}: union of {day} made from {other}"])
    (lab.U / f"UNION_{day}_{day}.from.txt").write_text(str(lab.R / f"fill_{day}" / "feed") + "\nsecond line\n")
    assert call(lab.covers_argv(day))[:2] == (0, [f"COVERED {day}"])


def test_known_example2_recorder_union(tmp_path):
    """ASK Example 2: a union of 20261209 made from the recorder alone, no fill yet -> NOT COVERED, exit 3."""
    lab = Lab(tmp_path)
    (lab.U / "UNION_20261209_20261209.tsv").write_text("venue\tname\troot\tbytes\tmtime_ns\n")
    rc, out, _ = call(lab.covers_argv("20261209"))
    assert out == ["NOT COVERED 20261209: union of 20261209 made from the recorder alone"]
    assert rc == 3


def test_known_cli_command(tmp_path):
    """answers.toml command: the script run as a program prints the same lines and exit code."""
    assert SRC.exists(), "src/build_fill_step.py is not there"
    lab = Lab(tmp_path)
    lab.kids(check_line="B0 fill OK")
    p = subprocess.run([sys.executable, "-B", str(SRC)] + lab.run_argv("20260412", "2026-04-13T03:00:00Z"),
                       capture_output=True, text=True, timeout=60)
    assert p.returncode == 0
    assert p.stdout.splitlines() == ["fill 20260412: CACHE CACHE OK DAY 85 coins", "fill 20260412: OK B0 fill OK"]


# ---------------------------------------------------------------- planted wrong inputs

def test_planted_covers_range_union_is_not_union_of_d(tmp_path):
    """DESIGN step 2 names only U/UNION_D_D.tsv: a range union covering D (today's rule) is no union of D."""
    lab = Lab(tmp_path)
    day = "20260415"
    (lab.U / "UNION_20260401_20260430.tsv").write_text("x\n")
    (lab.U / "UNION_20260401_20260430.from.txt").write_text(str(lab.R / f"fill_{day}" / "feed") + "\n")
    rc, out, _ = call(lab.covers_argv(day))
    assert (rc, out) == (3, [f"NOT COVERED {day}: no union of {day}"])


def test_planted_covers_from_without_tsv(tmp_path):
    """DESIGN step 2: COVERED needs both files; a from.txt alone is no union of D."""
    lab = Lab(tmp_path)
    day = "20260415"
    (lab.U / f"UNION_{day}_{day}.from.txt").write_text(str(lab.R / f"fill_{day}" / "feed") + "\n")
    rc, out, _ = call(lab.covers_argv(day))
    assert (rc, out) == (3, [f"NOT COVERED {day}: no union of {day}"])


def test_planted_covers_other_day_fill_root(tmp_path):
    """DESIGN step 2: from.txt naming the fill root of another day is another root, never COVERED."""
    lab = Lab(tmp_path)
    day = "20260415"
    other = str(lab.R / "fill_20260414" / "feed")
    (lab.U / f"UNION_{day}_{day}.tsv").write_text("x\n")
    (lab.U / f"UNION_{day}_{day}.from.txt").write_text(other + "\n")
    rc, out, _ = call(lab.covers_argv(day))
    assert (rc, out) == (3, [f"NOT COVERED {day}: union of {day} made from {other}"])


@pytest.mark.parametrize("argv", [
    ["run", "2026041", "--out-root", "R", "--feed", "F", "--refill-tool", "T", "--settings", "S"],
    ["run", "20260415", "--out-root", "R", "--feed", "F", "--refill-tool", "T", "--settings", "S", "--now", "2026-04-15 10:00"],
    ["run", "20260415", "--feed", "F", "--refill-tool", "T", "--settings", "S"],
    ["covers", "20260415", "--out-root", "R"],
    ["covers", "2026-04-15", "--fu", "U", "--out-root", "R"],
    ["build", "20260415"],
])
def test_planted_bad_arguments_refused(argv, tmp_path):
    """ARCHITECTURE 5.4 and 6.5: a bad argument gives usage on stderr and exit 2, never a silent exit, and runs no child."""
    assert SRC.exists(), "src/build_fill_step.py is not there"
    lab = Lab(tmp_path)
    lab.kids()
    a = [x if x not in ("R", "F", "T", "S", "U") else str(tmp_path / x) for x in argv]
    if a and a[0] == "run":
        a += ["--cache-tool", str(lab.cache_tool), "--fill-tool", str(lab.fill_tool)]
    rc, out, err = call(a)
    assert rc == 2
    assert "usage" in err.lower()
    assert out == []
    assert lab.done() == []


def test_planted_long_child_line_capped(tmp_path):
    """DESIGN Steps: every printed line is one line of at most 300 characters, even when a child prints a longer one."""
    lab = Lab(tmp_path)
    lab.kids(cache_out=["CACHE OK 20260412 " + "Z" * 400], check_line="FILL_SHORT " + "Y" * 500)
    rc, out, _ = call(lab.run_argv("20260412", "2026-04-13T03:00:00Z"))
    assert len(out) == 2
    assert all(len(x) <= 300 for x in out)
    assert out[0].startswith("fill 20260412: CACHE CACHE OK 20260412 ")
    assert out[1].startswith("fill 20260412: SHORT FILL_SHORT ")
    assert rc == 0


def test_planted_tool_writes_no_file(tmp_path, monkeypatch):
    """DESIGN Speed budget "Writes: none" and Not its job: no union, no from.txt, nothing in R, F, U or the working folder."""
    lab = Lab(tmp_path / "lab")
    work = tmp_path / "cwd"
    work.mkdir()
    monkeypatch.chdir(work)
    (lab.U / "UNION_20260415_20260415.tsv").write_text("x\n")
    (lab.F / "sealed").mkdir()
    lab.kids(check_line="B0 fill OK")

    def snap():
        return sorted((str(p), p.stat().st_size, p.stat().st_mtime_ns) for root in (lab.R, lab.F, lab.U, work)
                      for p in root.rglob("*"))

    before = snap()
    call(lab.run_argv("20260415", "2026-04-16T03:00:00Z"))
    call(lab.covers_argv("20260415"))
    assert snap() == before


# ---------------------------------------------------------------- random inputs (hypothesis)

DAYS = st.dates(min_value=dt.date(2025, 1, 1), max_value=dt.date(2027, 12, 31)).map(lambda d: d.strftime("%Y%m%d"))
CHECK = st.one_of(
    st.sampled_from(["B0 fill OK", "FILL_SHORT BTCUSDT 3 99.9 (1 rows)", "FILL_MISSING D", "FILL_WAITING D SOLUSDT expected X",
                     "DAY_LATE D SOLUSDT", "Traceback (most recent call last):", "fill OK"]),
    st.text(alphabet="ABCDEFGHIJ_0123456789 .", min_size=1, max_size=40).map(str.strip).filter(bool))


@settings(max_examples=30, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(day=DAYS, cache_rc=st.sampled_from([0, 1, 2, 3]), fill_rc=st.sampled_from([0, 0, 1, 2, 3, 4, 7]), check=CHECK,
       offset=st.integers(min_value=-3 * 86400, max_value=3 * 86400))
def test_property_one_word_per_call(day, cache_rc, fill_rc, check, offset):
    """Rules that always hold (ruling 4 points 1a-1d): first line the CACHE line, one end line, its word and exit code from the
    decision table, children run only in order, WAIT before and LATE at or after D+1 10:00:00Z, lines at most 300 characters."""
    now_ts = late_edge(day) + offset
    with tempfile.TemporaryDirectory() as t:
        lab = Lab(t)
        wait = f"WAIT {day}: Binance trades zip of XRPUSDT not out at {iso(now_ts)}" if fill_rc == 3 else None
        lab.kids(cache_rc=cache_rc, cache_out=[f"CACHE LINE {day} {cache_rc}"], fill_rc=fill_rc, wait=wait, check_line=check)
        rc, out, _ = call(lab.run_argv(day, iso(now_ts)))
        want, code, ran = expected(day, cache_rc, f"CACHE LINE {day} {cache_rc}", fill_rc, "XRPUSDT", check, now_ts)
        assert len(out) == 2
        assert out[0] == f"fill {day}: CACHE CACHE LINE {day} {cache_rc}"
        assert end_matches(out[1], want), (out[1], want)
        assert rc == code
        assert ran_names(lab) == ran
        word = out[1].split(" ")[2]
        assert EXIT[word] == rc
        assert all(len(x) <= 300 and "\n" not in x for x in out)


@settings(max_examples=30, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(day=DAYS, kind=st.sampled_from(["none", "tsv", "fill", "other", "fromonly", "neighbour"]),
       other=st.text(alphabet="abcdefxyz/_0123456789", min_size=1, max_size=30).map(lambda s: "/" + s.strip("/") + "/feed"))
def test_property_covers_only_from_fill_root(day, kind, other):
    """DESIGN step 2: COVERED exit 0 only with UNION_D_D.tsv and its from.txt first line equal to R/fill_D/feed; else NOT COVERED
    with one of the three reasons, exit 3; covers runs no child and writes nothing."""
    with tempfile.TemporaryDirectory() as t:
        lab = Lab(t)
        mine = str(lab.R / f"fill_{day}" / "feed")
        tsv, frm = lab.U / f"UNION_{day}_{day}.tsv", lab.U / f"UNION_{day}_{day}.from.txt"
        if kind in ("tsv", "fill", "other", "neighbour"):
            tsv.write_text("venue\tname\troot\tbytes\tmtime_ns\n")
        if kind in ("fill", "fromonly"):
            frm.write_text(mine + "\n")
        if kind == "other":
            frm.write_text(other + "\n")
        if kind == "neighbour":
            nb = (dt.datetime.strptime(day, "%Y%m%d") + dt.timedelta(days=1)).strftime("%Y%m%d")
            (lab.U / f"UNION_{nb}_{nb}.from.txt").write_text(mine + "\n")
        rc, out, _ = call(lab.covers_argv(day))
        want = {"none": f"NOT COVERED {day}: no union of {day}", "fromonly": f"NOT COVERED {day}: no union of {day}",
                "tsv": f"NOT COVERED {day}: union of {day} made from the recorder alone",
                "neighbour": f"NOT COVERED {day}: union of {day} made from the recorder alone",
                "fill": f"COVERED {day}", "other": f"NOT COVERED {day}: union of {day} made from {other}"}[kind]
        if kind == "other" and other == mine:
            want = f"COVERED {day}"
        assert out == [want]
        assert rc == (0 if want.startswith("COVERED") else 3)


# ---------------------------------------------------------------- recount by separate code

TABLE = {   # (cache exit, fill exit, check kind) -> (word, exit), as a lookup, not the if-chain of expected()
    (1, None, None): ("FAILED", 1), (2, None, None): ("FAILED", 1), (3, None, None): ("WAITING", None),
    (0, 3, None): ("WAITING", None), (0, 1, None): ("FAILED", 1), (0, 2, None): ("FAILED", 1), (0, 6, None): ("FAILED", 1),
    (0, 0, "B0 fill OK"): ("OK", 0), (0, 0, "FILL_SHORT"): ("SHORT", 0), (0, 0, "FILL_MISSING"): ("MISSING", 1),
    (0, 0, "other"): ("FAILED", 1),
}
LINES = {"B0 fill OK": "B0 fill OK", "FILL_SHORT": "FILL_SHORT DOGEUSDT 11 97.5 (2 rows short)",
         "FILL_MISSING": "FILL_MISSING 20261105", "other": "FILL_WAITING 20261105 BTCUSDT expected 20261106T08:00Z"}


def test_recount_decision_table(tmp_path):
    """A separate recount (a lookup table, ruling 4 points 1a-1d) gives the same word, exit code and detail on every branch,
    each waiting branch on both sides of the late edge."""
    day = "20261105"
    edge = late_edge(day)
    cases = []
    for (c, f, k), (word, code) in TABLE.items():
        for now_ts in ((edge - 1, edge) if word == "WAITING" else (edge - 3600,)):
            cases.append((c, f, k, word, code, now_ts))
    seen = 0
    for i, (c, f, k, word, code, now_ts) in enumerate(cases):
        lab = Lab(tmp_path / str(i))
        line = LINES.get(k or "B0 fill OK")
        wait = f"WAIT {day}: Binance trades zip of BTCUSDT not out at {iso(now_ts)}" if f == 3 else None
        lab.kids(cache_rc=c, cache_out=["CACHE X"], fill_rc=f if f is not None else 0, wait=wait, check_line=line)
        rc, out, _ = call(lab.run_argv(day, iso(now_ts)))
        if word == "WAITING":
            word, code = ("WAIT", 3) if now_ts < edge else ("LATE", 4)
        assert rc == code
        assert out[-1].split(" ")[2] == word
        detail = {"FAILED": {1: "cache exit 1", 2: "cache exit 2"}.get(c) if c else None}.get(word)
        if word == "FAILED" and c == 0 and f != 0:
            detail = f"fill exit {f}"
        if word == "FAILED" and c == 0 and f == 0:
            detail = "check said " + line
        if word in ("OK", "SHORT", "MISSING"):
            detail = line
        if detail is not None:
            assert out[-1] == f"fill {day}: {word} {detail}"
        if word in ("WAIT", "LATE"):
            assert out[-1].startswith(f"fill {day}: {word} {'FILL_WAITING' if word == 'WAIT' else 'DAY_LATE'} {day}")
        seen += 1
    assert seen == len(cases) == 13


# ---------------------------------------------------------------- cut-off: the late edge, to the second

@pytest.mark.parametrize("day,edge_iso", [("20261210", "2026-12-11T10:00:00Z"), ("20261231", "2027-01-01T10:00:00Z"),
                                          ("20280228", "2028-02-29T10:00:00Z"), ("20260330", "2026-03-31T10:00:00Z")])
def test_cutoff_late_edge_to_the_second(day, edge_iso, tmp_path):
    """DESIGN step 1d: now < D+1 10:00:00Z is WAIT exit 3; at the edge and after it LATE exit 4 (month, year, leap day)."""
    edge = int(dt.datetime.strptime(edge_iso, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc).timestamp())
    assert edge == d0(day) + 86400 + 36000
    lab = Lab(tmp_path)
    lab.kids(cache_rc=3, cache_out=["CACHE WAIT D 1"])
    for ts, word, code in ((edge - 1, "WAIT", 3), (edge, "LATE", 4), (edge + 1, "LATE", 4), (d0(day) + 86400, "WAIT", 3)):
        rc, out, _ = call(lab.run_argv(day, iso(ts)))
        assert (rc, out[-1].split(" ")[2]) == (code, word), iso(ts)


# ---------------------------------------------------------------- speed

def test_speed_own_part_under_1s(tmp_path):
    """DESIGN Speed budget: the tool's own part under 1 s per call with stand-in children (wall time minus the children's own
    spans; the median of 5 calls, run and covers)."""
    lab = Lab(tmp_path)
    lab.kids()
    (lab.U / "UNION_20260412_20260412.tsv").write_text("x\n")
    own = []
    for _ in range(5):
        if lab.calls.exists():
            lab.calls.unlink()
        t0 = time.perf_counter()
        rc, out, _ = call(lab.run_argv("20260412", "2026-04-13T03:00:00Z"))
        wall = time.perf_counter() - t0
        assert rc == 0 and len(out) == 2
        own.append(wall - sum(c["t1"] - c["t0"] for c in lab.done()))
    own.sort()
    assert own[2] < 1.0, own
    t0 = time.perf_counter()
    for _ in range(5):
        call(lab.covers_argv("20260412"))
    assert (time.perf_counter() - t0) / 5 < 1.0


# ---------------------------------------------------------------- real day 20261209 (ruling 4 points 1f and 3)

REAL_DAY = "20261209"
LIVE_FEED = Path("${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2")
ARCHIVE = Path("/Volumes/SEAGATE8/volat_archive/feed_v2")
REAL_FU = Path("${DATA_DRIVE}/feed_union_y26")
REFILL_TOOL = Path("${HOME_DIR}/volat_release/Live/feed_refill/current/feed_refill.sh")
REAL_SETTINGS = Path("${HOME_DIR}/volat_release/Live/feed_refill/current/settings/SETTINGS_MAC_MINI.env")


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def real_feed_root(tmp):
    """Ruling 4 point 3: the live sealed folder while the day is there, else the day rebuilt read only from the archive hour
    tars (each tar's sha256 checked against its .sha256.tsv) into a temp root, with D-1 hour 23 and D+1 hour 00 when there."""
    if (LIVE_FEED / "sealed" / f"day={REAL_DAY}" / f"SEALED_{REAL_DAY}23.ok").exists():
        return LIVE_FEED
    out = Path(tmp) / "feed_rebuilt"
    out.mkdir(parents=True, exist_ok=True)
    hours = ["2026120823"] + [f"{REAL_DAY}{h:02d}" for h in range(24)] + ["2026121000"]
    got = 0
    for hh in hours:
        tar = ARCHIVE / f"feed_v2_sealed_hour={hh}.tar"
        if not tar.exists():
            assert hh[:8] != REAL_DAY, f"archive tar missing: {tar}"
            continue
        want = re.findall(r"\b[0-9a-f]{64}\b", Path(str(tar) + ".sha256.tsv").read_text())
        assert sha256(tar) in want, f"sha256 of {tar} not in its .sha256.tsv"
        with tarfile.open(tar) as tf:
            tf.extractall(out, filter="data")
        got += 1
    found = [p for p in out.rglob(f"day={REAL_DAY}") if p.is_dir() and p.parent.name == "sealed"]
    assert got >= 24 and found, "the real day could not be rebuilt from the archive"
    return found[0].parent.parent


def tree_state(root):
    return sorted((str(p.relative_to(root)), p.lstat().st_size, p.lstat().st_mtime_ns) for p in root.rglob("*"))


@pytest.fixture(scope="module")
def real_run(tmp_path_factory):
    """One real run of the tool through the real children (their default paths, DESIGN Reuses) on 20261209 at exactly
    2026-12-10T10:00:00Z, every write to a temp root: a settings copy points FEED_ROOT, OUT and REFILL_OUT into it."""
    tmp = tmp_path_factory.mktemp("real")
    feed = real_feed_root(tmp)
    sealed = feed / "sealed" / f"day={REAL_DAY}"
    before = tree_state(sealed)
    keys = {"FEED_ROOT": str(feed), "OUT": str(tmp / "cache_out"), "REFILL_OUT": str(tmp / "refill_out")}
    (tmp / "cache_out").mkdir()
    (tmp / "refill_out").mkdir()
    lines = []
    for x in REAL_SETTINGS.read_text().splitlines():
        k = x.split("=", 1)[0].strip()
        lines.append(f"{k}={keys[k]}" if k in keys and "=" in x else x)
    s = tmp / "SETTINGS_TEST.env"
    s.write_text("\n".join(lines) + "\n")
    r = tmp / "R"
    r.mkdir()
    argv = ["run", REAL_DAY, "--out-root", str(r), "--feed", str(feed), "--refill-tool", str(REFILL_TOOL), "--settings", str(s),
            "--now", "2026-12-10T10:00:00Z"]
    assert SRC.exists(), "src/build_fill_step.py is not there"
    p = subprocess.run([sys.executable, "-B", str(SRC)] + argv, capture_output=True, text=True, timeout=840, cwd=str(tmp))
    return {"rc": p.returncode, "out": p.stdout.splitlines(), "err": p.stderr, "sealed": sealed, "before": before}


def test_real_run_reaches_end_word(real_run):
    """Ruling 4 point 1f, ASK Accepted when: on 20261209 the run prints the CACHE line then one end line through the real
    children, its word and exit code from the table, and the sealed day folder is unchanged."""
    out = real_run["out"]
    assert len(out) == 2, (out, real_run["err"][-500:])
    assert out[0].startswith(f"fill {REAL_DAY}: CACHE ")
    assert out[1].startswith(f"fill {REAL_DAY}: ")
    word = out[1].split(" ")[2]
    assert word in EXIT
    assert real_run["rc"] == EXIT[word]
    assert all(len(x) <= 300 for x in out)
    assert tree_state(real_run["sealed"]) == real_run["before"]


def test_real_day_edge_never_wait_at_late_edge(real_run):
    """Day edge, ruling 4 point 1c on the real day: at exactly D+1 10:00:00Z (2026-12-10T10:00:00Z) the run is never WAIT; a
    day still waiting there is LATE DAY_LATE 20261209, exit 4."""
    out = real_run["out"]
    assert len(out) == 2, (out, real_run["err"][-500:])
    assert not out[1].startswith(f"fill {REAL_DAY}: WAIT")
    if out[1].startswith(f"fill {REAL_DAY}: LATE"):
        assert out[1].startswith(f"fill {REAL_DAY}: LATE DAY_LATE {REAL_DAY}") and real_run["rc"] == 4


def test_real_covers_union_of_20261209(tmp_path):
    """Ruling 4 point 1f and ASK Example 2: covers on the real union folder (read only) with a temp fill root is never COVERED;
    a real UNION_20261209_20261209.tsv without from.txt says made from the recorder alone."""
    tsv = REAL_FU / f"UNION_{REAL_DAY}_{REAL_DAY}.tsv"
    frm = REAL_FU / f"UNION_{REAL_DAY}_{REAL_DAY}.from.txt"
    rc, out, _ = call(["covers", REAL_DAY, "--fu", str(REAL_FU), "--out-root", str(tmp_path)])
    assert rc == 3 and len(out) == 1 and out[0].startswith(f"NOT COVERED {REAL_DAY}: ")
    if not tsv.exists():
        assert out[0] == f"NOT COVERED {REAL_DAY}: no union of {REAL_DAY}"
    elif not frm.exists():
        assert out[0] == f"NOT COVERED {REAL_DAY}: union of {REAL_DAY} made from the recorder alone"
    else:
        first = frm.read_text().splitlines()[0] if frm.read_text().strip() else ""
        assert out[0] == f"NOT COVERED {REAL_DAY}: union of {REAL_DAY} made from {first}"
