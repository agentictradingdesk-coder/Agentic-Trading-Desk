"""job_slow_check: for one build day, each step's job time against the reference day, and the jobs beside it.

Reads the build state LOG.txt, the runner status files and each lane's runner.log (read only); writes one
parquet OUT/SLOW_<day>.parquet and prints one line per step. All times inside are int64 unix seconds UTC.
"""
import argparse
import calendar
import re
import sys
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

DAY_S = 86400
REF_WALK_DAYS = 14
SLOW_RATIO = 2.0
FILED_RE = re.compile(r"^\S+ BUILD DAY V1 \d+: (\S+) J(\d+) FILED in (Q_\S+)\s*$")
RUN_RE = re.compile(r"^\[(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)\] (START|END) +(\S+)(?: exit=(-?\d+) in (\d+)s)?")
SCHEMA = pa.schema([
    ("step", pa.string()), ("job", pa.string()), ("seconds", pa.int64()), ("running", pa.string()),
    ("ref_seconds", pa.int64()), ("ratio", pa.float64()), ("beside", pa.string()), ("tries", pa.string()),
])


# ---------- L1 settings ----------

def parse_args(argv):
    """Read the command line: the day, the optional reference day and clock, the three roots and the out folder."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--day", required=True, help="the build day, YYYYMMDD")
    p.add_argument("--ref-day", default=None, help="the day compared with, YYYYMMDD")
    p.add_argument("--now", default=None, help="the age clock, UTC ISO ending in Z (default: the run's time)")
    p.add_argument("--state-root", required=True, type=Path)
    p.add_argument("--runner-root", required=True, type=Path)
    p.add_argument("--built-root", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    return p.parse_args(argv)


def utc_seconds(iso_z):
    """UTC ISO 'YYYY-MM-DDTHH:MM:SSZ' to int64 unix seconds."""
    return calendar.timegm(time.strptime(iso_z, "%Y-%m-%dT%H:%M:%SZ"))


# ---------- L2 readers ----------

def read_state_log(path):
    """Steps of a LOG.txt in first-FILED order: {step: (list of job numbers in LOG order, lane of the last)}."""
    steps = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = FILED_RE.match(line)
            if m:
                step, job, lane = m.groups()
                jobs, _ = steps.get(step, ([], lane))
                jobs.append(job)
                steps[step] = (jobs, lane)
    return steps


def read_status(path):
    """A .status file's key=value lines as a dict of text."""
    kv = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if "=" in line:
                k, v = line.rstrip("\n").split("=", 1)
                kv[k] = v
    return kv


def local_to_utc(stamp, cache):
    """A runner.log local time 'YYYY-MM-DD HH:MM:SS' to UTC unix seconds, with this Mac's zone rules for that date."""
    got = cache.get(stamp)
    if got is None:
        got = int(time.mktime(time.strptime(stamp, "%Y-%m-%d %H:%M:%S")))
        cache[stamp] = got
    return got


def read_runner_log(path, cache):
    """A lane's runner.log START and END lines: {job name: [start, end or None, seconds or None]}, last START kept."""
    jobs = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if " START " not in line and " END " not in line:
                continue
            m = RUN_RE.match(line)
            if not m:
                continue
            stamp, kind, name, _, secs = m.groups()
            t = local_to_utc(stamp, cache)
            if kind == "START":
                jobs[name] = [t, None, None]
            elif name in jobs:
                jobs[name][1] = t
                jobs[name][2] = int(secs) if secs is not None else t - jobs[name][0]
    return jobs


class Runner:
    """The runner root, each lane's files read at most once."""

    def __init__(self, root):
        self.root = root
        self.cache = {}
        self.status_names = {}
        self.logs = {}

    def lanes(self):
        """Every Q_ lane folder under the root, sorted."""
        return sorted(p.name for p in self.root.iterdir() if p.is_dir() and p.name.startswith("Q_"))

    def status_of(self, lane, job):
        """The status dict of job number `job` in `lane` (the last file name by sort), or None."""
        if lane not in self.status_names:
            d = self.root / lane / "logs"
            names = sorted(p.name for p in d.iterdir() if p.name.endswith(".status")) if d.is_dir() else []
            self.status_names[lane] = names
        hits = [n for n in self.status_names[lane] if n.startswith(f"{job}_")]
        return read_status(self.root / lane / "logs" / hits[-1]) if hits else None

    def log_of(self, lane):
        """The lane's runner.log jobs (empty when the lane has no runner.log)."""
        if lane not in self.logs:
            p = self.root / lane / "runner.log"
            self.logs[lane] = read_runner_log(p, self.cache) if p.is_file() else {}
        return self.logs[lane]


def find_ref_day(day, built_root):
    """The newest earlier day with BUILT_<D>.ok, at most REF_WALK_DAYS back; None when none."""
    t = calendar.timegm(time.strptime(day, "%Y%m%d"))
    for back in range(1, REF_WALK_DAYS + 1):
        d = time.strftime("%Y%m%d", time.gmtime(t - back * DAY_S))
        if (built_root / f"BUILT_{d}.ok").exists():
            return d
    return None


# ---------- L3 compute ----------

def job_times(runner, lane, job, now):
    """One job's (start, end, seconds, running, exit): status file first, else its runner.log START to now."""
    st = runner.status_of(lane, job)
    if st is not None:
        secs = int(st["seconds"]) if st.get("seconds", "").strip() else None
        start = int(st["started"]) if st.get("started", "").strip() else None
        end = int(st["ended"]) if st.get("ended", "").strip() else None
        code = int(st["exit"]) if st.get("exit", "").strip().lstrip("-").isdigit() else None
        return start, end, secs, "no", code
    starts = [v[0] for n, v in runner.log_of(lane).items() if n.startswith(f"{job}_")]
    if starts:
        start = max(starts)
        return start, None, now - start, "yes", None
    return None, None, None, "no", None


def ratio_of(seconds, ref_seconds):
    """seconds over ref_seconds rounded to 1 decimal; None when either is empty or ref is zero."""
    if seconds is None or not ref_seconds:
        return None
    return round(seconds / ref_seconds, 1)


def neighbours(runner, now):
    """Every job of every lane as (start, end or now, name, lane, label), label its seconds or 'running'."""
    out = []
    for lane in runner.lanes():
        for name, (start, end, secs) in runner.log_of(lane).items():
            label = str(secs)
            if end is None:
                job = name.split("_", 1)[0]
                st = runner.status_of(lane, job)
                if st is not None and st.get("ended", "").strip():
                    end, label = int(st["ended"]), st.get("seconds", "").strip() or str(int(st["ended"]) - start)
                else:
                    end, label = now, "running"
            out.append((start, end, name, lane, label))
    out.sort()
    return out


def beside_of(window, others, own_jobs):
    """Neighbours whose [start, end) overlaps the window, the day's own step jobs excluded, joined by '; '."""
    if window is None:
        return ""
    s0, e0 = window
    hits = [f"{name} ({lane}, {label})" for s, e, name, lane, label in others
            if s < e0 and s0 < e and name.split("_", 1)[0] not in own_jobs]
    return "; ".join(hits)


def build_rows(day_steps, ref_steps, runner, now):
    """One row per step of the day: last job, its time, the reference time, the ratio, beside and tries."""
    own = {j for jobs, _ in day_steps.values() for j in jobs}
    others = neighbours(runner, now)
    rows = []
    for step, (jobs, lane) in day_steps.items():
        job = jobs[-1]
        start, end, secs, running, _ = job_times(runner, lane, job, now)
        ref_s = None
        if step in ref_steps:
            rjobs, rlane = ref_steps[step]
            _, _, rsecs, rrun, rcode = job_times(runner, rlane, rjobs[-1], now)
            ref_s = rsecs if rrun == "no" and rcode == 0 else None
        window = None if start is None else (start, end if end is not None else now)
        rows.append({"step": step, "job": job, "seconds": secs, "running": running, "ref_seconds": ref_s,
                     "ratio": ratio_of(secs, ref_s), "beside": beside_of(window, others, own),
                     "tries": "; ".join(jobs[:-1])})
    return rows


# ---------- L4 writers ----------

def write_table(rows, out_dir, day):
    """Write OUT/SLOW_<day>.parquet with the contract's columns, once."""
    out_dir.mkdir(parents=True, exist_ok=True)
    table = pa.Table.from_pylist(rows, schema=SCHEMA)
    pq.write_table(table, str(out_dir / f"SLOW_{day}.parquet"))


def print_summary(rows, day, ref):
    """One line per step, then the neighbours beside two or more steps with ratio at or above SLOW_RATIO."""
    print(f"{day} against {ref or 'no reference day'}: {len(rows)} steps")
    for r in rows:
        secs = "-" if r["seconds"] is None else f"{r['seconds']} s"
        ratio = "-" if r["ratio"] is None else f"x{r['ratio']}"
        print(f"{r['step']}  J{r['job']}  {secs}  {ratio}  running {r['running']}")
    count = {}
    for r in rows:
        if r["ratio"] is not None and r["ratio"] >= SLOW_RATIO and r["beside"]:
            for n in r["beside"].split("; "):
                count[n] = count.get(n, 0) + 1
    for n, c in sorted(count.items()):
        if c >= 2:
            print(f"beside {c} slow steps: {n}")


# ---------- L5 entry ----------

def main(argv=None):
    """Measure one build day; exit 0 with the parquet written, 2 when the day has no state LOG.txt."""
    args = parse_args(argv)
    now = utc_seconds(args.now) if args.now else int(time.time())
    log = args.state_root / args.day / "LOG.txt"
    if not log.is_file():
        print(f"{args.day}: no state LOG.txt; nothing measured", file=sys.stderr)
        return 2
    ref = args.ref_day or find_ref_day(args.day, args.built_root)
    day_steps = read_state_log(log)
    ref_log = args.state_root / ref / "LOG.txt" if ref else None
    ref_steps = read_state_log(ref_log) if ref_log is not None and ref_log.is_file() else {}
    runner = Runner(args.runner_root)
    rows = build_rows(day_steps, ref_steps, runner, now) if day_steps else []
    write_table(rows, args.out, args.day)
    print_summary(rows, args.day, ref)
    return 0


if __name__ == "__main__":
    sys.exit(main())
