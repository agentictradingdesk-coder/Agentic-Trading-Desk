"""T2 tests for job_slow_check, written before the code (tester8, 8 Dec 2026).

Claims are the stamped ones in answers.toml (C1..C9, numbered here in their order). Real cases read the lab's
stores as they are; planted cases build a small state root, runner root and built root in a temp folder that copies
the real formats (LOG.txt lines, key=value .status files, runner.log START/END lines in local time).
"""
import calendar
import importlib
import inspect
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pyarrow.parquet as pq
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

# The lab's roots, as answers.toml command names them (On the lab today ...).
REAL_STATE = Path("${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/build_day_v1")
REAL_RUNNER = Path("${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/orch1_20260817/runner")
REAL_BUILT = Path("${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built")
# A fixed clock after the 7 Dec build ended, so the real rows do not move between runs.
REAL_NOW = "2026-12-08T11:30:00Z"

COLUMNS = ["step", "job", "seconds", "running", "ref_seconds", "ratio", "beside", "tries"]


def run_tool(argv):
    """Run the tool's main in this process; return its exit code (0 when it returns None)."""
    mod = importlib.import_module("job_slow_check")
    params = inspect.signature(mod.main).parameters
    old = sys.argv
    sys.argv = ["job_slow_check.py", *argv]
    try:
        rc = mod.main(argv) if params else mod.main()
    except SystemExit as exc:
        rc = exc.code
    finally:
        sys.argv = old
    return 0 if rc is None else int(rc)


def read_out(out, day):
    """Read OUT/SLOW_<day>.parquet as a list of row dicts keyed by step."""
    table = pq.ParquetFile(str(out / f"SLOW_{day}.parquet")).read()
    return table, {r["step"]: r for r in table.to_pylist()}


def real_args(day, ref, out, now=REAL_NOW):
    """The command arguments for a run on the lab's real roots."""
    args = ["--day", day, "--now", now, "--state-root", str(REAL_STATE), "--runner-root", str(REAL_RUNNER),
            "--built-root", str(REAL_BUILT), "--out", str(out)]
    return args + (["--ref-day", ref] if ref else [])


# ---------- the planted world ----------

def local_stamp(unix):
    """A runner.log time stamp: this Mac's local time, as the runner writes it."""
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(unix))


def iso(unix):
    """UTC ISO with Z, as LOG.txt and --now write it."""
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(unix))


class World:
    """A planted state root, runner root and built root copying the real file formats."""

    def __init__(self, root):
        self.state = root / "state"
        self.runner = root / "runner"
        self.built = root / "built"
        self.out = root / "out"
        for p in (self.state, self.runner, self.built):
            p.mkdir(parents=True, exist_ok=True)
        self.logs = {}

    def log(self, day, lines):
        """Write STATE/<day>/LOG.txt from (unix, text) pairs."""
        d = self.state / day
        d.mkdir(parents=True, exist_ok=True)
        body = "".join(f"{iso(u)} BUILD DAY V1 {day}: {t}\n" for u, t in lines)
        (d / "LOG.txt").write_text(body)

    def status(self, lane, name, started, seconds, exit_code=0):
        """Write a finished job: its .status file and its runner.log START and END lines."""
        logs = self.runner / lane / "logs"
        logs.mkdir(parents=True, exist_ok=True)
        ended = started + seconds
        (logs / f"{name}.status").write_text(
            f"job={name}\nexit={exit_code}\nstarted={started}\nended={ended}\nseconds={seconds}\n"
            "killed=\nkill_verified=n/a\n")
        self.start_line(lane, name, started)
        self.logs[lane].append(f"[{local_stamp(ended)}] END   {name} exit={exit_code} in {seconds}s  "
                               f"log=orch1_20260817/runner/{lane}/logs/{name}.log\n")

    def start_line(self, lane, name, started):
        """Write a START line in the lane's runner.log (local time)."""
        (self.runner / lane / "logs").mkdir(parents=True, exist_ok=True)
        self.logs.setdefault(lane, [f"[{local_stamp(started - 60)}] heartbeat 3s old\n"])
        self.logs[lane].append(f"[{local_stamp(started)}] START {name}  (free 57016MB, declared write 10MB, "
                               "floor 11264MB, mem level 1 free 57016MB, MEM_MB 500, heavy 0, nice 10, feed off)\n")

    def flush(self):
        """Write every lane's runner.log, lines in time order as the runner writes them."""
        for lane, lines in self.logs.items():
            (self.runner / lane / "runner.log").write_text("".join(sorted(lines, key=lambda x: x[:21])))

    def args(self, day, now, ref=None):
        """Command arguments for this world."""
        a = ["--day", day, "--now", iso(now), "--state-root", str(self.state), "--runner-root", str(self.runner),
             "--built-root", str(self.built), "--out", str(self.out)]
        return a + (["--ref-day", ref] if ref else [])


DAY, REF = "20261107", "20261106"
T0 = calendar.timegm((2026, 11, 8, 1, 0, 0, 0, 0, 0))  # the planted day's build runs the next morning, as on 7 Dec
R0 = calendar.timegm((2026, 11, 7, 1, 0, 0, 0, 0, 0))
NOW = T0 + 1600


def name(job, step, day):
    """A job file name in the real shape: <number>_judge_LAYERS_<step>_<day>."""
    return f"{job}_judge_LAYERS_{step}_{day}"


def plant(root, alpha_s=300, alpha_ref=100, write_built=True):
    """The planted world: day 20261107 against 20261106.

    alpha 30000001 Q_AA finished alpha_s s (ref 100 s, exit 0); beta tried 30000002 then 30000005 Q_BB 120 s,
    overlapping alpha (ref 60 s); gamma 30000003 Q_AA running from T0+1000 (ref 400 s); delta 30000004 Q_CC filed,
    never started (ref exit 1). Neighbours in Q_NN: other overlaps alpha only, late runs from T0+1500 and overlaps
    gamma only, early overlaps nothing.
    """
    w = World(root)
    w.log(DAY, [
        (T0 - 10, "START: 4 steps (alpha beta gamma delta)"),
        (T0 - 5, "alpha J30000001 FILED in Q_AA"),
        (T0 - 5, "beta J30000002 FILED in Q_BB"),
        (T0 - 2, "beta J30000002 ended 8: PIN -> REPAIRED (PIN MOVED x): filed again as J30000005"),
        (T0 - 2, "beta J30000005 FILED in Q_BB"),
        (T0 + 300, "alpha J30000001 OK (Q_AA)"),
        (T0 + 370, "beta J30000005 OK (Q_BB)"),
        (T0 + 999, "gamma J30000003 FILED in Q_AA"),
        (T0 + 999, "delta J30000004 FILED in Q_CC"),
    ])
    w.log(REF, [
        (R0 - 10, "START: 4 steps (alpha beta gamma delta)"),
        (R0 - 5, "alpha J20000001 FILED in Q_AA"),
        (R0 - 5, "beta J20000002 FILED in Q_BB"),
        (R0 - 5, "gamma J20000003 FILED in Q_AA"),
        (R0 - 5, "delta J20000004 FILED in Q_CC"),
        (R0 + 500, "alpha J20000001 OK (Q_AA)"),
    ])
    w.status("Q_AA", name(20000001, "alpha", REF), R0, alpha_ref)
    w.status("Q_BB", name(20000002, "beta", REF), R0, 60)
    w.status("Q_AA", name(20000003, "gamma", REF), R0 + 200, 400)
    w.status("Q_CC", name(20000004, "delta", REF), R0, 50, exit_code=1)
    w.status("Q_NN", name(30000103, "early", DAY), T0 - 5000, 1000)
    w.status("Q_AA", name(30000001, "alpha", DAY), T0, alpha_s)
    w.status("Q_NN", name(30000101, "other", DAY), T0 + 100, 100)
    w.status("Q_BB", name(30000002, "beta", DAY), T0 - 4, 1, exit_code=8)
    w.status("Q_BB", name(30000005, "beta", DAY), T0 + 250, 120)
    w.start_line("Q_AA", name(30000003, "gamma", DAY), T0 + 1000)
    w.start_line("Q_NN", name(30000102, "late", DAY), T0 + 1500)
    w.flush()
    if write_built:
        (w.built / f"BUILT_{REF}.ok").write_text("")
    return w


def run_planted(tmp_path, ref=REF, **kw):
    """Plant, run, and return (exit code, world, rows by step)."""
    w = plant(tmp_path, **kw)
    rc = run_tool(w.args(DAY, NOW, ref))
    assert rc == 0
    return w, read_out(w.out, DAY)[1]


# ---------- known answers ----------

def test_known_planted_rows_c1_c2_c4(tmp_path):
    """C1, C2, C4: one row per filed step, the last job, status seconds, ref only for exit 0, ratio 1 decimal."""
    _, rows = run_planted(tmp_path)
    assert sorted(rows) == ["alpha", "beta", "delta", "gamma"]
    a = rows["alpha"]
    assert (a["job"], a["seconds"], a["running"], a["ref_seconds"], a["ratio"]) == ("30000001", 300, "no", 100, 3.0)
    b = rows["beta"]
    assert (b["job"], b["seconds"], b["ref_seconds"], b["ratio"]) == ("30000005", 120, 60, 2.0)
    assert b["tries"] == "30000002"
    assert a["tries"] in ("", None)
    d = rows["delta"]
    assert d["job"] == "30000004" and d["seconds"] is None and d["running"] == "no"
    assert d["ref_seconds"] is None and d["ratio"] is None


def test_known_running_job_from_start_line_c3(tmp_path):
    """C3: a job with no status file takes now minus its runner.log START (local time turned to UTC)."""
    _, rows = run_planted(tmp_path)
    g = rows["gamma"]
    assert (g["job"], g["seconds"], g["running"], g["ref_seconds"], g["ratio"]) == ("30000003", 600, "yes", 400, 1.5)


def test_known_example2_l0_running_c3(tmp_path):
    """C3, ask Example 2: l0 J20274336 START 09:22:57 local on 8 Dec, now 08:56:00Z gives 1983 s, ref 1572, 1.3.

    The real l0 has since ended (its status file now exists), so the 08:56Z state is planted with the real lines.
    """
    w = World(tmp_path)
    start = calendar.timegm((2026, 12, 8, 8, 22, 57, 0, 0, 0))
    w.log("20261207", [(start - 1, "l0 J20274336 FILED in Q_V3")])
    w.log("20261206", [(start - 86400, "l0 J20274315 FILED in Q_V3")])
    w.status("Q_V3", "20274315_judge_LAYERS_l0_20261206", start - 86400, 1572)
    w.start_line("Q_V3", "20274336_judge_LAYERS_l0_20261207", start)
    w.flush()
    now = calendar.timegm((2026, 12, 8, 8, 56, 0, 0, 0, 0))
    assert run_tool(w.args("20261207", now, "20261206")) == 0
    r = read_out(w.out, "20261207")[1]["l0"]
    assert (r["job"], r["seconds"], r["running"], r["ref_seconds"], r["ratio"]) == ("20274336", 1983, "yes", 1572, 1.3)


def test_known_beside_lists_overlaps_only_c5(tmp_path):
    """C5: beside holds every overlapping lane job, as "job (lane, seconds)" or "job (lane, running)"."""
    _, rows = run_planted(tmp_path)
    other = f"{name(30000101, 'other', DAY)} (Q_NN, 100)"
    late = f"{name(30000102, 'late', DAY)} (Q_NN, running)"
    early = name(30000103, "early", DAY)
    assert other in (rows["alpha"]["beside"] or "")
    assert late not in (rows["alpha"]["beside"] or "")
    assert late in (rows["gamma"]["beside"] or "")
    assert other not in (rows["gamma"]["beside"] or "")
    for r in rows.values():
        assert early not in (r["beside"] or "")


def test_known_beside_excludes_own_steps_c5(tmp_path):
    """C5: the day's own step jobs are never in beside (beta overlaps alpha in time)."""
    _, rows = run_planted(tmp_path)
    assert "30000005" not in (rows["alpha"]["beside"] or "")
    assert "30000001" not in (rows["beta"]["beside"] or "")


def test_known_default_ref_day_c8(tmp_path):
    """C8: without --ref-day the newest earlier day with a BUILT marker is the reference."""
    _, rows = run_planted(tmp_path, ref=None)
    assert rows["alpha"]["ref_seconds"] == 100 and rows["alpha"]["ratio"] == 3.0


def test_known_no_built_marker_leaves_ref_empty_c8(tmp_path):
    """C8: no BUILT marker in the 14 days back: every ref_seconds and ratio is empty."""
    _, rows = run_planted(tmp_path, ref=None, write_built=False)
    for r in rows.values():
        assert r["ref_seconds"] is None and r["ratio"] is None


def test_known_ref_walk_stops_at_14_days_c8(tmp_path):
    """C8: a marker 14 days back is found; one 15 days back is not."""
    w = plant(tmp_path, write_built=False)
    w.log("20261023", [(R0 - 15 * 86400, "alpha J10000001 FILED in Q_AA")])
    w.status("Q_AA", name(10000001, "alpha", "20261023"), R0 - 15 * 86400, 170)
    w.log("20261024", [(R0 - 14 * 86400, "alpha J10000002 FILED in Q_AA")])
    w.status("Q_AA", name(10000002, "alpha", "20261024"), R0 - 14 * 86400, 150)
    w.flush()
    (w.built / "BUILT_20261023.ok").write_text("")  # 15 days before 20261107: past the walk
    assert run_tool(w.args(DAY, NOW)) == 0
    rows = read_out(w.out, DAY)[1]
    assert all(r["ref_seconds"] is None for r in rows.values())
    (w.built / "BUILT_20261024.ok").write_text("")  # 14 days before 20261107: the last day the walk reads
    assert run_tool(w.args(DAY, NOW)) == 0
    assert read_out(w.out, DAY)[1]["alpha"]["ref_seconds"] == 150


def test_known_output_schema_c1(tmp_path):
    """C1, output_row: the one parquet holds the contract's columns with their types."""
    w, _ = run_planted(tmp_path)
    table = read_out(w.out, DAY)[0]
    assert set(table.column_names) == set(COLUMNS)
    types = {f.name: str(f.type) for f in table.schema}
    assert types["seconds"] == "int64" and types["ref_seconds"] == "int64" and types["ratio"] == "double"
    for c in ("step", "job", "running", "beside", "tries"):
        assert types[c] in ("string", "large_string")


def test_known_prints_one_line_per_step(tmp_path, capsys):
    """Output: one printed line per step."""
    run_planted(tmp_path)
    out = capsys.readouterr().out
    for step in ("alpha", "beta", "gamma", "delta"):
        assert re.search(rf"\b{step}\b", out)


def test_known_log_without_filed_line_gives_empty_table(tmp_path):
    """output_row: a LOG.txt with no FILED line writes the table with its columns and no row."""
    w = World(tmp_path)
    w.log(DAY, [(T0, "START: 0 steps")])
    assert run_tool(w.args(DAY, NOW, REF)) == 0
    table = read_out(w.out, DAY)[0]
    assert table.num_rows == 0 and set(table.column_names) == set(COLUMNS)


# ---------- planted wrong inputs ----------

def test_planted_missing_day_is_refused_c7(tmp_path, capsys):
    """C7, ask Example 3: a day with no state LOG.txt: exit 2, no parquet, stderr names it."""
    out = tmp_path / "out"
    rc = run_tool(real_args("20261299", "20261206", out))
    assert rc == 2
    assert "no state LOG.txt" in capsys.readouterr().err
    assert not list(out.glob("*.parquet")) if out.exists() else True


def test_planted_tripled_status_changes_only_that_step_c6(tmp_path):
    """C6: one status seconds tripled in a copied lane: that step's seconds triple, its ratio follows, others equal."""
    base, _ = run_planted(tmp_path / "a")
    before = read_out(base.out, DAY)[1]
    w = plant(tmp_path / "b", alpha_s=900)
    assert run_tool(w.args(DAY, NOW, REF)) == 0
    after = read_out(w.out, DAY)[1]
    assert after["alpha"]["seconds"] == 3 * before["alpha"]["seconds"]
    assert after["alpha"]["ratio"] == 9.0
    for step in ("beta", "gamma", "delta"):
        a, b = dict(after[step]), dict(before[step])
        a.pop("beside"), b.pop("beside")
        assert a == b


def test_planted_failed_ref_step_has_no_ratio_c4(tmp_path):
    """C4: a reference job that ended with exit 1 gives empty ref_seconds and ratio, never zero."""
    _, rows = run_planted(tmp_path)
    assert rows["delta"]["ref_seconds"] is None and rows["delta"]["ratio"] is None


def test_planted_read_only_and_one_write_c9(tmp_path):
    """C9: no input file changes, and the only file written is OUT/SLOW_<day>.parquet."""
    w = plant(tmp_path)
    snap = {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    assert run_tool(w.args(DAY, NOW, REF)) == 0
    after = {p for p in tmp_path.rglob("*") if p.is_file()}
    assert after - set(snap) == {w.out / f"SLOW_{DAY}.parquet"}
    assert all(p.read_bytes() == b for p, b in snap.items())


# ---------- random inputs ----------

@settings(max_examples=20, deadline=None)
@given(s=st.integers(1, 200000), r=st.integers(1, 200000))
def test_property_ratio_is_seconds_over_ref(tmp_path_factory, s, r):
    """C4: ratio is seconds over ref_seconds to one decimal, for any stored durations."""
    root = tmp_path_factory.mktemp("prop")
    w = plant(root, alpha_s=s, alpha_ref=r)
    assert run_tool(w.args(DAY, NOW + s, REF)) == 0
    a = read_out(w.out, DAY)[1]["alpha"]
    assert a["seconds"] == s and a["ref_seconds"] == r
    assert abs(a["ratio"] - s / r) <= 0.05 + 1e-9


@settings(max_examples=15, deadline=None)
@given(n=st.integers(1, 5))
def test_property_last_try_kept_and_tries_in_order(tmp_path_factory, n):
    """C2: a step filed n+1 times keeps the last job, the earlier ones in tries in LOG order."""
    w = World(tmp_path_factory.mktemp("tries"))
    jobs = [40000000 + 7 * i for i in range(n + 1)]
    w.log(DAY, [(T0 + i, f"step_x J{j} FILED in Q_AA") for i, j in enumerate(jobs)])
    w.status("Q_AA", name(jobs[-1], "step_x", DAY), T0 + 10, 50)
    w.flush()
    assert run_tool(w.args(DAY, NOW, REF)) == 0
    rows = read_out(w.out, DAY)[1]
    assert list(rows) == ["step_x"]
    assert rows["step_x"]["job"] == str(jobs[-1])
    assert [t.strip() for t in rows["step_x"]["tries"].split(";")] == [str(j) for j in jobs[:-1]]


def test_property_same_inputs_same_rows(tmp_path):
    """N5: the same inputs and the same --now give the same table every run."""
    w, _ = run_planted(tmp_path)
    first = read_out(w.out, DAY)[0]
    assert run_tool(w.args(DAY, NOW, REF)) == 0
    assert read_out(w.out, DAY)[0].equals(first)


# ---------- recount by separate code ----------

def recount(state, runner, day, ref):
    """Separate code: the last FILED job of each step and its .status seconds; ref only with exit 0."""
    def last_jobs(d):
        found = {}
        for line in (state / d / "LOG.txt").read_text().splitlines():
            m = re.search(r": (\S+) J(\d+) FILED in (Q_\S+)$", line)
            if m:
                found[m.group(1)] = (m.group(2), m.group(3))
        return found

    def status(job, lane):
        hits = sorted((runner / lane / "logs").glob(f"{job}_*.status"))
        if not hits:
            return None
        kv = dict(x.split("=", 1) for x in hits[0].read_text().splitlines() if "=" in x)
        return int(kv["seconds"]), int(kv["exit"])

    refs = last_jobs(ref) if (state / ref / "LOG.txt").exists() else {}
    out = {}
    for step, (job, lane) in last_jobs(day).items():
        st_ = status(job, lane)
        rf = status(*refs[step]) if step in refs else None
        ref_s = rf[0] if rf and rf[1] == 0 else None
        out[step] = (job, st_[0] if st_ else None, ref_s)
    return out


def test_recount_planted_equals(tmp_path):
    """C1, C2, C4: the tool's job, seconds and ref_seconds equal a separate recount on the planted world."""
    w, rows = run_planted(tmp_path)
    want = recount(w.state, w.runner, DAY, REF)
    for step, (job, secs, ref_s) in want.items():
        r = rows[step]
        assert r["job"] == job and r["ref_seconds"] == ref_s
        if secs is not None:
            assert r["seconds"] == secs


def test_recount_local_time_matches_zone_rules(tmp_path):
    """C3, D2: a summer START line (local) is turned to UTC with this Mac's rules for that date, as datetime does."""
    w = World(tmp_path)
    start = calendar.timegm((2026, 7, 15, 9, 0, 0, 0, 0, 0))
    w.log("20260714", [(start - 1, "l0 J50000001 FILED in Q_V3")])
    w.start_line("Q_V3", name(50000001, "l0", "20260714"), start)
    w.flush()
    stamp = local_stamp(start)
    back = datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S").astimezone(timezone.utc)
    now = start + 3600
    assert run_tool(w.args("20260714", now, "20260713")) == 0
    r = read_out(w.out, "20260714")[1]["l0"]
    assert r["seconds"] == now - int(back.timestamp()) == 3600


@pytest.mark.parametrize("day,ref", [("20261207", "20261206"), ("20261206", "20261205")])
def test_real_recount_equals(tmp_path, day, ref):
    """C1, C2, C4 on the real stores: every finished step's job, seconds and ref_seconds equal a recount."""
    assert run_tool(real_args(day, ref, tmp_path)) == 0
    rows = read_out(tmp_path, day)[1]
    want = recount(REAL_STATE, REAL_RUNNER, day, ref)
    assert set(rows) == set(want)
    for step, (job, secs, ref_s) in want.items():
        r = rows[step]
        assert r["job"] == job and r["ref_seconds"] == ref_s
        if secs is not None:
            assert r["seconds"] == secs and r["running"] == "no"
        if r["seconds"] is not None and ref_s:
            assert abs(r["ratio"] - r["seconds"] / ref_s) <= 0.05 + 1e-9


# ---------- real cases ----------

def test_real_incident_ratios_c1(tmp_path):
    """C1, ask Accepted when: 7 Dec against 6 Dec gives the incident table's ratios."""
    assert run_tool(real_args("20261207", "20261206", tmp_path)) == 0
    rows = read_out(tmp_path, "20261207")[1]
    # Builder's dispute 2026-12-08T13:08Z, conceded: the incident's gdelt (67 s) and swap (78 s) 6 Dec times came from
    # LOG.txt and runner.log; the design's "Never recompute" takes status seconds= (64, 74), so 201/64 = 3.1, 104/74 = 1.4.
    want = {"feedday": 5.3, "price": 8.8, "pull_g_m": 4.8, "gdelt": 3.1, "swap": 1.4}
    assert {k: rows[k]["ratio"] for k in want} == want


def test_real_feedday_example1_c2(tmp_path):
    """C2, ask Example 1: feedday job 20274333, 3211 s, running no, ref 602; dlinv keeps its third try."""
    assert run_tool(real_args("20261207", "20261206", tmp_path)) == 0
    rows = read_out(tmp_path, "20261207")[1]
    f = rows["feedday"]
    assert (f["job"], f["seconds"], f["running"], f["ref_seconds"]) == ("20274333", 3211, "no", 602)
    assert rows["dlinv"]["job"] == "20274344"
    assert [t.strip() for t in rows["dlinv"]["tries"].split(";")] == ["20274330", "20274343"]


def test_real_failed_ref_pull_f_c4(tmp_path):
    """C4: 6 Dec's pull_f ended 3 (best effort), so 7 Dec's pull_f has no ref_seconds and no ratio."""
    assert run_tool(real_args("20261207", "20261206", tmp_path)) == 0
    p = read_out(tmp_path, "20261207")[1]["pull_f"]
    assert p["ref_seconds"] is None and p["ratio"] is None and p["job"] == "20274332"


def test_real_beside_names_the_neighbours_c5(tmp_path):
    """C5, ask Example 1 and Accepted when: feedv2cycle beside feedday; dailycommit beside feedday, price and l0."""
    assert run_tool(real_args("20261207", "20261206", tmp_path)) == 0
    rows = read_out(tmp_path, "20261207")[1]
    assert "20277045_judge_DSK_feedv2cycle (Q_V21, 2998)" in rows["feedday"]["beside"]
    for step in ("feedday", "price", "l0"):
        assert "20277054_judge_JUDGE_dailycommit (Q_JUDGE, " in rows[step]["beside"]
    own = {rows[s]["job"] for s in rows}
    for r in rows.values():
        assert not any(f"{j}_" in (r["beside"] or "") for j in own)


def test_real_default_ref_is_6_dec_c8(tmp_path):
    """C8: on the real built markers, 7 Dec without --ref-day compares with 6 Dec (BUILT_20261206.ok)."""
    assert run_tool(real_args("20261207", None, tmp_path)) == 0
    rows = read_out(tmp_path, "20261207")[1]
    assert rows["feedday"]["ref_seconds"] == 602 and rows["feedday"]["ratio"] == 5.3


# ---------- speed ----------

def test_speed_one_real_day_under_2s(tmp_path):
    """C9, ask Speed budget: one day (7 Dec against 6 Dec, the real 31 lanes) runs in under 2 s."""
    t = time.perf_counter()
    assert run_tool(real_args("20261207", "20261206", tmp_path)) == 0
    assert time.perf_counter() - t < 2.0  # ask: Speed budget, "One unit (one day): under 2 s"
