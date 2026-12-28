"""Tidy's checks for the procedure keeper (lab owner, TESTLAB seat, 8 Dec 2026).

Tidy is the requester and the user; the lab owner builds (Tidy's word through
the coordinator, 09:01Z). The meaning of each check is docs/procedures/TIDY_PROCEDURES.md.

The keeper runs outside Tidy's sandbox, so it measures what the sandbox refuses Tidy (top, sysctl vm.swapusage: Tidy's
gap 1) and writes it for Tidy's hourly round: ops/tidy/machine/MACHINE_<UTC>.tsv, one small table an hour. Nothing here
deletes, moves or stops anything: every check reads; a failure is a case for Tidy, for maestro (a stuck Tidy run, which
Tidy cannot see) or for the owner (a drive about to fill, DISK lesson L39). Formats read from the real files of 6-8 Dec.

A check returns {"ok": True, "evidence": ...}, {"ok": False, "failure": NAME, "evidence": ..., "to": who} or
{"skip": True, ...} (not its time yet). Tidy has no automatic fix yet: FIXES is empty, so every failure is a case.
"""
import csv
import datetime
import glob
import json
import os
import re
import statistics
import subprocess
import tomllib

LAB = "${HOME_DIR}/dev/AI_Trading_Team"
DSK = "${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK"
DEFAULT = {
    "MACHINE": f"{LAB}/ops/tidy/machine",
    "OPS_TIDY": f"{LAB}/ops/tidy",
    "LEDGER": f"{LAB}/ops/inbox/LEDGER.tsv",
    "LOCKS": f"{LAB}/ops/run_locks",
    "APPROVED": f"{LAB}/approved/tidy",
    "RECEIPTS": f"{LAB}/ops/tidy/receipts",
    "TREE_LOG": f"{DSK}/trees_hourly/treehourly.log",
    "FEEDMOVE": "${HOME_DIR}/volat_release/TestLab/feed_day_move/current",
    "TEAM": f"{LAB}/team.toml",
    "DRIVES": {"mac": "${HOME_DIR}", "wdblack": "${DATA_DRIVE}"},
    "FAKE": "",            # drills only: a folder with ps.txt, swap.txt, mp.txt, load.txt, free.json in place of the commands
}
DOC = "docs/procedures/TIDY_PROCEDURES.md"
INVESTIGATE = "P7"
GB = 1e9
MEM_FREE_PCT = 20          # memory_pressure's free percentage under this, twice in a row: MEMORY_LOW
SWAP_GB = 8                # swap used above this, twice in a row: SWAP_HIGH
HEAVY_RSS_GB = 8           # a seat holding this much memory (1/8 of the Mac's 64 GB) ...
HEAVY_CPU = 300            # ... or this many percent of CPU (3 of 15 cores) is running a heavy job
LIVE_SEATS = ("live",)     # a standing service (live_inputs, live_layer, feed) is heavy only above its own normal: the median of
NORM_N = 24                # its last NORM_N hourly readings (MACHINE files, never ALARM) + NORM_SPARE_GB, or HEAVY_CPU; with fewer
NORM_MIN = 6               # than NORM_MIN readings the 8 GB line as for every seat (night lab owner's ruling 9 Dec 2026 01:28Z on
NORM_SPARE_GB = 4          # tidy's HEAVY_TWO.toml: live at 8.6-11.9 GB made every build hour a false HEAVY_TWO)
FSEVENTSD_GB = 5           # Tidy's duty line (owner's yes 7 Dec 2026, via the coordinator 16:24Z)
FALL_GB_PER_H = 20         # a drive losing more than this per hour: DRIVE_FALLING
CRITICAL_GB = 50           # a drive under this: DRIVE_CRITICAL, straight to the owner (L39)
TREE_END_MIN = 150         # DSK's hourly tree: last END older than this: TREES_STALE
TREE_RUN_MIN = 90          # ... or a START with no END for longer than this
SEAGATE8_HOUR_MOD = 2      # a START whose UTC hour mod 4 is this also walks SEAGATE8 after Mac and WDBLACK (DSK's treehourly runs;
                           # 8 Dec 2026: the 14, 18 and 22Z walks carry seagate8_rc, the others '-'). Its limit is TREE_RUN_MIN +
SEAGATE8_SPARE_MIN = 30    # the last 'TREEHOURLY seagate8 ... seconds N' + this (night lab owner, 9 Dec 2026 00:28Z, on tidy's
                           # proposal TREES_STALE.toml: the 22:05Z walk of 8 Dec raised a false case at 00:07Z)
PREV_MAX_H = 3             # the reading before counts for "twice in a row" only if it is at most this old
RUN_MAX_MIN = 45           # a Tidy run open longer than this: RUN_HUNG (to maestro)
ROUND_DUE_MIN = 30         # the hourly round's note is due this long after its slot
YES_DUE_H = 2              # a yes not held within this: YES_NOT_HELD
HOLD_SPARE_H = 2           # a hold still there hold_hours + this after it was made: HOLD_OVERDUE
# P3, the memory alarm (every minute). At 09:35Z a test run took 25 GB: swap 2 -> 25 GB, memory free 59-64 %
# normal on 8 Dec: swap about 2 GB, memory free 84-88 %. Interim lines, checked against a week of minute readings.
ALARM_FREE_PCT = 70        # memory free under this ...
ALARM_SWAP_GB = 8          # ... and swap used above this, at this minute's reading and the one before: MEMORY_ALARM
ALARM_GAP_MIN = 3          # the reading before counts only if at most this old (a tick can be late)
ALARM_REPEAT_S = 3600      # while it lasts, Tidy is told again once an hour
OWNER_OF = {"testlab": "labowner", "build": "baker", "live": "live4", "dsk": "dsk", "released": "maestro",
            "bakery": "owner (the bakery's own inbox is not in this team)", "crew": "the member named, else maestro",
            "sessions": "owner", "apps": "owner", "system": "owner", "UNKNOWN": "owner"}
SEATS = (("volat_release/Live/", "live"), ("/testlab/", "testlab"), ("AI_Bakery", "bakery"),
         ("Metric_Production/", "build"), ("team/LAYERS/", "build"), ("orch1_20260817/runner", "build"),
         ("/DSK/", "dsk"), ("AI_Trading_Team/", "crew"), ("volat_release/", "released"))
NOT_JOBS = ("system", "sessions", "apps")   # never a heavy job: the system, the AI sessions, the desktop apps


def paths():
    p = dict(DEFAULT)
    f = os.environ.get("PROC_PATHS_TIDY")
    if f:
        p.update(json.load(open(f)))
    return p


def settings(p):
    try:
        with open(p["TEAM"], "rb") as fh:
            td = tomllib.load(fh).get("tidy_drive", {})
    except (OSError, tomllib.TOMLDecodeError):
        td = {}
    return {k: float(v) for k, v in td.get("lines_gb", {}).items()}, float(td.get("hold_hours", 24)), td


def context(t):
    p = paths()
    lines, hold_h, td = settings(p)
    return {"t": t, "D": t.strftime("%Y%m%d"), "P": p, "lines": lines, "hold_h": hold_h, "td": td}


def ok(ev):
    return {"ok": True, "evidence": ev}


def bad(name, ev, to=None):
    r = {"ok": False, "failure": name, "evidence": ev}
    if to:
        r["to"] = to
    return r


def stamp(t):
    return t.strftime("%Y%m%dT%H%M%SZ")


def at(s):
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))


# ---------------------------------------------------------------- measuring (outside Tidy's sandbox)
def raw(c, name, cmd):
    if c["P"]["FAKE"]:
        f = os.path.join(c["P"]["FAKE"], name)
        return open(f, encoding="utf-8").read() if os.path.exists(f) else ""
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""


def free_gb(c):
    if c["P"]["FAKE"]:
        f = os.path.join(c["P"]["FAKE"], "free.json")
        return json.load(open(f)) if os.path.exists(f) else {}
    out = {}
    for name, root in c["P"]["DRIVES"].items():
        try:
            s = os.statvfs(root)
            # a drive that is not mounted shows the Mac's own disk at its path: count it missing
            if name != "mac" and os.stat(root).st_dev == os.stat("/").st_dev:
                out[name] = None
            else:
                out[name] = s.f_bavail * s.f_frsize / GB
        except OSError:
            out[name] = None
    return out


def seat_of(procs, pid):
    seen = 0
    while pid in procs and seen < 12:
        cmd = procs[pid]["cmd"]
        exe = cmd.split()[0] if cmd else ""
        if re.search(r"(^|/)(claude|node)$", exe) or re.search(r"/MacOS/claude( |$)", cmd) or "/.local/bin/claude" in exe:
            return "sessions"         # the AI sessions: the crew's (~/.local/bin/claude) and the desktop app's (claude-code/)
        for pat, name in SEATS:
            if pat in cmd:
                return name
        if cmd.startswith("/Applications/"):
            return "apps"
        if exe.startswith(("/System/", "/usr/libexec", "/usr/sbin", "/sbin", "/usr/bin/")) and "python" not in exe.lower():
            return "system"
        pid = procs[pid]["ppid"]
        seen += 1
    return "UNKNOWN"


def measure(c):
    """One reading of the machine, kept in the context so every check of one run reads the same numbers."""
    if "_m" in c:
        return c["_m"]
    procs = {}
    for ln in raw(c, "ps.txt", ["ps", "-axo", "pid=,ppid=,rss=,pcpu=,etime=,command="]).splitlines():
        x = ln.split(None, 5)
        if len(x) == 6 and x[0].isdigit():
            procs[x[0]] = {"ppid": x[1], "rss": int(x[2]) * 1024 / GB, "cpu": float(x[3]), "cmd": x[5].strip()}
    seats = {}
    for pid, pr in procs.items():
        pr["seat"] = seat_of(procs, pid)
        s = seats.setdefault(pr["seat"], {"rss": 0.0, "cpu": 0.0, "n": 0})
        s["rss"] += pr["rss"]
        s["cpu"] += pr["cpu"]
        s["n"] += 1
    sw = re.search(r"used\s*=\s*([\d.]+)M", raw(c, "swap.txt", ["sysctl", "-n", "vm.swapusage"]))
    mp = re.search(r"free percentage:\s*(\d+)%", raw(c, "mp.txt", ["memory_pressure", "-Q"]))
    ld = re.findall(r"[\d.]+", raw(c, "load.txt", ["sysctl", "-n", "vm.loadavg"]))
    fse = sum(pr["rss"] for pr in procs.values() if pr["cmd"].endswith("/fseventsd") or pr["cmd"] == "fseventsd")
    m = {"procs": procs, "seats": seats, "swap_gb": float(sw.group(1)) / 1024 if sw else None,
         "free_pct": int(mp.group(1)) if mp else None, "load": [float(x) for x in ld[:3]] if len(ld) >= 3 else None,
         "fseventsd_gb": fse, "free": free_gb(c), "ncpu": os.cpu_count()}
    c["_m"] = m
    return m


def norms(c):
    """{seat: (median GB, readings)} of the standing services over their last NORM_N hourly readings before this run's."""
    if "_norms" not in c:
        mine = f"MACHINE_{stamp(c['t'])}.tsv"
        vals = {s: [] for s in LIVE_SEATS}
        for p in [p for p in snapshots(c) if os.path.basename(p) < mine][-NORM_N:]:
            with open(p, encoding="utf-8") as fh:
                for r in csv.DictReader(fh, delimiter="\t"):
                    if r["kind"] == "seat" and r["name"] in vals and num(r["value"]) is not None:
                        vals[r["name"]].append(num(r["value"]))
        c["_norms"] = {s: (statistics.median(v), len(v)) for s, v in vals.items() if len(v) >= NORM_MIN}
    return c["_norms"]


def heavy_line(s, norm):
    return norm[s][0] + NORM_SPARE_GB if s in norm else HEAVY_RSS_GB


def heavy(seats, norm=None):
    norm = norm or {}
    return sorted(s for s, v in seats.items() if s not in NOT_JOBS and (v["rss"] >= heavy_line(s, norm) or v["cpu"] >= HEAVY_CPU))


def write_snapshot(c, m, kind="MACHINE"):
    """The hour's reading (MACHINE_<UTC>.tsv), or the memory alarm's (ALARM_<UTC>.tsv, never read as the hour before)."""
    os.makedirs(c["P"]["MACHINE"], exist_ok=True)
    p = os.path.join(c["P"]["MACHINE"], f"{kind}_{stamp(c['t'])}.tsv")
    rows = [("memory", "free_pct", m["free_pct"], "%", "-", "memory_pressure -Q"),
            ("swap", "used_gb", None if m["swap_gb"] is None else round(m["swap_gb"], 2), "GB", "-", "sysctl vm.swapusage"),
            ("fseventsd", "rss_gb", round(m["fseventsd_gb"], 2), "GB", "system", f"line {FSEVENTSD_GB} GB")]
    if m["load"]:
        rows += [("load", f"load{k}", v, "-", "-", f"{m['ncpu']} cores") for k, v in zip((1, 5, 15), m["load"])]
    for name, gb in sorted(m["free"].items()):
        rows.append(("drive", name, None if gb is None else round(gb, 1), "GB free", "-", f"line {c['lines'].get(name, '-')} GB"))
    nm = norms(c)
    for s, v in sorted(m["seats"].items(), key=lambda x: -x[1]["rss"]):
        rows.append(("seat", s, round(v["rss"], 2), "GB", s, f"cpu {v['cpu']:.0f}% in {v['n']} processes"
                     + (f"; its normal {nm[s][0]:.1f} GB (median of {nm[s][1]} readings), heavy from {heavy_line(s, nm):.1f} GB"
                        if s in nm else "") + ("; HEAVY" if s in heavy(m["seats"], nm) else "")))
    for pid, pr in sorted(m["procs"].items(), key=lambda x: -x[1]["rss"])[:15]:
        rows.append(("process", pid, round(pr["rss"], 2), "GB", pr["seat"], f"cpu {pr['cpu']:.0f}% {pr['cmd'][:160]}"))
    with open(p + ".tmp", "w", encoding="utf-8") as fh:
        fh.write("kind\tname\tvalue\tunit\tseat\tdetail\n")
        for r in rows:
            fh.write("\t".join("-" if v is None else str(v).replace("\t", " ") for v in r) + "\n")
    os.replace(p + ".tmp", p)
    return p


def snapshots(c):
    return sorted(glob.glob(os.path.join(c["P"]["MACHINE"], "MACHINE_*Z.tsv")))


def previous(c):
    """The reading before this run's, as {kind: {name: (value, detail)}}, if at most PREV_MAX_H old; else None."""
    mine = f"MACHINE_{stamp(c['t'])}.tsv"
    older = [p for p in snapshots(c) if os.path.basename(p) < mine]
    if not older:
        return None
    t0 = datetime.datetime.strptime(os.path.basename(older[-1])[8:24], "%Y%m%dT%H%M%SZ").replace(tzinfo=datetime.timezone.utc)
    if (c["t"] - t0).total_seconds() > PREV_MAX_H * 3600:
        return None
    out = {"_t": t0, "_file": older[-1]}
    with open(older[-1], encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            out.setdefault(r["kind"], {})[r["name"]] = (r["value"], r["detail"])
    return out


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------- P2: machine and drives (hourly, :05)
def m1_memory(c):
    """Writes the hour's reading for Tidy's round, then: memory_pressure's free share under 20 % now and the hour before."""
    m = measure(c)
    p = write_snapshot(c, m)
    if m["free_pct"] is None:
        return bad("CANNOT_MEASURE", f"memory_pressure -Q gave no free percentage (reading {p})")
    top = ", ".join(f"{s} {v['rss']:.1f} GB" for s, v in sorted(m["seats"].items(), key=lambda x: -x[1]["rss"])[:5])
    prev = previous(c)
    pv = num(prev.get("memory", {}).get("free_pct", (None,))[0]) if prev else None
    if m["free_pct"] < MEM_FREE_PCT and pv is not None and pv < MEM_FREE_PCT:
        return bad("MEMORY_LOW", f"memory free {m['free_pct']} % now and {pv:.0f} % at {prev['_t']:%H:%MZ} (line {MEM_FREE_PCT} %); "
                   f"most memory: {top}; reading {p}")
    return ok(f"memory free {m['free_pct']} %; most memory: {top}; reading {p}")


def m2_swap(c):
    m = measure(c)
    if m["swap_gb"] is None:
        return bad("CANNOT_MEASURE", "sysctl vm.swapusage gave no used figure")
    prev = previous(c)
    pv = num(prev.get("swap", {}).get("used_gb", (None,))[0]) if prev else None
    if m["swap_gb"] > SWAP_GB and pv is not None and pv > SWAP_GB:
        return bad("SWAP_HIGH", f"swap used {m['swap_gb']:.1f} GB now and {pv:.1f} GB at {prev['_t']:%H:%MZ} (line {SWAP_GB} GB)")
    return ok(f"swap used {m['swap_gb']:.1f} GB (line {SWAP_GB})")


def m3_heavy(c):
    """the owner's rule: one heavy job at a time. Two seats running heavy jobs now and the hour before: HEAVY_TWO."""
    m = measure(c)
    nm = norms(c)
    now = heavy(m["seats"], nm)
    desc = "; ".join(f"{s} {m['seats'][s]['rss']:.1f} GB, cpu {m['seats'][s]['cpu']:.0f}%" for s in now) or "none"
    desc += "".join(f" ({s} {m['seats'][s]['rss']:.1f} GB at its normal: median {nm[s][0]:.1f} GB of {nm[s][1]} readings, heavy from "
                    f"{heavy_line(s, nm):.1f} GB)" for s in nm if s in m["seats"] and s not in now)
    prev = previous(c)
    before = sorted(s for s, (v, d) in (prev or {}).get("seat", {}).items() if d.endswith("; HEAVY"))
    both = [s for s in now if s in before]
    if len(now) >= 2 and len(both) >= 2:
        return bad("HEAVY_TWO", f"heavy jobs of {len(now)} seats now ({desc}); {', '.join(both)} were heavy at "
                   f"{prev['_t']:%H:%MZ} too (heavy: {HEAVY_RSS_GB} GB or {HEAVY_CPU}% CPU; the live stack above its normal + "
                   f"{NORM_SPARE_GB} GB; {prev['_file']})")
    return ok(f"heavy jobs: {desc}")


def m4_fseventsd(c):
    m = measure(c)
    if m["fseventsd_gb"] > FSEVENTSD_GB:
        return bad("FSEVENTSD_BIG", f"fseventsd holds {m['fseventsd_gb']:.1f} GB (line {FSEVENTSD_GB} GB): tell the owner "
                   "(your duty step 4); never stop it")
    return ok(f"fseventsd {m['fseventsd_gb']:.2f} GB")


def growers(c, name, n=3):
    """The n level-4 folders of drive `name` that grew most between DSK's two newest hourly trees at or before the clock,
    each with its newest file and its seat from team.toml [[tidy_drive.release]] (Tidy's practice case of 8 Dec 09:33Z,
    ops/tidy/proposals/DRIVE_FALLING.toml: "the cause took 7 file reads by hand"). Reads only on a failure."""
    td = c["td"]
    hist, root = td.get("tree_history", ""), td.get("tree_roots", {}).get(name, "")
    trees = []
    for f in sorted(glob.glob(os.path.join(hist, f"TREE_{name}_*Z*.tsv"))):
        m = re.search(r"_(\d{4}-\d\d-\d\dT\d{4}Z)", os.path.basename(f))
        if m and datetime.datetime.strptime(m.group(1), "%Y-%m-%dT%H%MZ").replace(tzinfo=datetime.timezone.utc) <= c["t"]:
            trees.append(f)
    if len(trees) < 2:
        return f"growers: fewer than two DSK trees of {name} in {hist}"

    def load(f):
        out = {}
        with open(f, encoding="utf-8", errors="replace") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                if r.get("level") == "4" and (r.get("bytes") or "").isdigit():
                    out[r["path"]] = (int(r["bytes"]), r.get("newest_utc", "-"))
        return out
    a, b = load(trees[-2]), load(trees[-1])
    grew = sorted(((v[0] - a.get(k, (0, ""))[0], k, v[1]) for k, v in b.items()), reverse=True)[:n]
    seats = [(r["seat"], rt) for r in td.get("release", []) for rt in r.get("roots", [])]
    parts = []
    for g, k, newest in grew:
        if g <= 0:
            break
        full = os.path.join(root, k)
        seat = next((s for s, rt in seats if full == rt or full.startswith(rt.rstrip("/") + "/")), "not on a release list")
        parts.append(f"{full} +{g / GB:.1f} GB (newest {newest}; seat {seat})")
    return (f"growers between {os.path.basename(trees[-2])} and {os.path.basename(trees[-1])}: "
            + ("; ".join(parts) if parts else "no folder grew"))


def d1_falling(c):
    m = measure(c)
    prev = previous(c)
    lines = []
    for name, gb in sorted(m["free"].items()):
        if gb is None:
            continue
        line = c["lines"].get(name)
        lines.append(f"{name} {gb:.1f} GB free" + (f" (line {line:.0f}, {'below by ' + format(line - gb, '.1f') if gb < line else 'above'})"
                                                     if line else ""))
        pv = num(prev.get("drive", {}).get(name, (None,))[0]) if prev else None
        if pv is not None:
            h = max((c["t"] - prev["_t"]).total_seconds() / 3600, 0.25)
            if (pv - gb) / h > FALL_GB_PER_H:
                try:
                    who = growers(c, name)
                except OSError as e:
                    who = f"growers not read: {e}"
                return bad("DRIVE_FALLING", f"{name} lost {pv - gb:.1f} GB in {h * 60:.0f} min ({pv:.1f} -> {gb:.1f} GB free; "
                           f"line {FALL_GB_PER_H} GB an hour): find the writer now; {who}; " + "; ".join(lines))
    return ok("; ".join(lines) or "no drive read")


def d2_critical(c):
    m = measure(c)
    gone = [n for n, gb in m["free"].items() if gb is None]
    if gone:
        return bad("DRIVE_MISSING", f"{', '.join(gone)} not mounted or not readable ({c['P']['DRIVES']})", to="owner")
    low = [f"{n} {gb:.1f} GB free" for n, gb in sorted(m["free"].items()) if gb < CRITICAL_GB]
    if low:
        return bad("DRIVE_CRITICAL", f"{'; '.join(low)} (line {CRITICAL_GB} GB): the drive may fill within hours; Tidy is told in "
                   "its next round", to="owner")
    return ok(f"every drive above {CRITICAL_GB} GB free")


def d3_trees(c):
    """Tidy's growers come from DSK's hourly trees (treehourly.log next to the TREE_NOW files)."""
    try:
        with open(c["P"]["TREE_LOG"], encoding="utf-8", errors="replace") as fh:
            lines = fh.read().splitlines()
    except PermissionError as e:
        return bad("CANNOT_READ", f"{c['P']['TREE_LOG']}: {e}")
    except OSError:
        return bad("TREES_STALE", f"no tree log {c['P']['TREE_LOG']}: the growers cannot be measured", to=None)
    marks = [ln.split() for ln in lines if ln.startswith("== ")]
    ends = [at(x[-1]) for x in marks if x[1] == "END"]
    starts = [at(x[2]) for x in marks if x[1] == "START" and len(x) > 2]
    if not ends:
        return bad("TREES_STALE", f"{c['P']['TREE_LOG']} has no END line")
    end_min = (c["t"] - ends[-1]).total_seconds() / 60
    run_min = (c["t"] - starts[-1]).total_seconds() / 60 if starts else 0
    if starts and starts[-1] > ends[-1] and starts[-1].hour % 4 == SEAGATE8_HOUR_MOD:
        secs = [ln.split()[-1] for ln in lines if ln.startswith("TREEHOURLY seagate8 ") and " seconds " in ln]
        if secs and secs[-1].isdigit():
            limit = TREE_RUN_MIN + int(secs[-1]) / 60 + SEAGATE8_SPARE_MIN
            why = f"line {TREE_RUN_MIN} + the last SEAGATE8 walk {int(secs[-1])} s + {SEAGATE8_SPARE_MIN}"
            if run_min <= limit:
                return ok(f"SEAGATE8 walk, not an error: the tree started {starts[-1]:%H:%MZ}, {run_min:.0f} min ago; limit {limit:.0f} min "
                          f"({why}), {starts[-1] + datetime.timedelta(minutes=limit):%H:%MZ}")
            r = bad("TREES_STALE", f"the tree started {starts[-1]:%H:%MZ} (a SEAGATE8 hour) and has not ended ({run_min:.0f} min; limit "
                    f"{limit:.0f} min = {why}); nothing was stopped or killed", to="dsk")
            r["ask"] = ("DSK: your hourly tree walk is past its limit. Please look at trees_hourly/treehourly.log and the walk itself; "
                        "the keeper stopped and killed nothing (Tidy's check D3 only reports a walk past its limit).")
            return r
    if starts and starts[-1] > ends[-1] and run_min > TREE_RUN_MIN:
        return bad("TREES_STALE", f"the tree started {starts[-1]:%H:%MZ} and has not ended ({run_min:.0f} "
                   f"min; line {TREE_RUN_MIN}): tell dsk")
    if end_min > TREE_END_MIN:
        return bad("TREES_STALE", f"last tree ended {ends[-1]:%Y-%m-%d %H:%MZ}, {end_min:.0f} min ago (line {TREE_END_MIN}): tell dsk")
    return ok(f"last tree ended {ends[-1]:%H:%MZ} ({end_min:.0f} min ago)")


# ---------------------------------------------------------------- P3: the memory alarm (every minute)
def started_by(procs, pid):
    """The crew member whose run started this process (its claude run's work folder inbox-<member>-<UTC>), else None."""
    seen = 0
    while pid in procs and seen < 12:
        mm = re.search(r"inbox-([a-z]+[0-9]*)-\d{8}T\d{6}Z", procs[pid]["cmd"])
        if mm:
            return mm.group(1)
        pid, seen = procs[pid]["ppid"], seen + 1
    return None


def a1_memory_alarm(c):
    """Every minute: memory free under ALARM_FREE_PCT and swap used above ALARM_SWAP_GB, now and at the reading before
    (at most ALARM_GAP_MIN old). Two cheap readings a minute; the full reading (every process) only on an alarm."""
    sw = re.search(r"used\s*=\s*([\d.]+)M", raw(c, "swap.txt", ["sysctl", "-n", "vm.swapusage"]))
    mp = re.search(r"free percentage:\s*(\d+)%", raw(c, "mp.txt", ["memory_pressure", "-Q"]))
    swap, free = (float(sw.group(1)) / 1024 if sw else None), (int(mp.group(1)) if mp else None)
    # every minute's two figures, one small file a day (about 45 KB): ops/tidy/machine/minutes_<YYYYMMDD>.tsv, so the
    # lines can be checked against a week of real minutes
    hist, now, have_now = [], c["t"].strftime("%Y-%m-%dT%H:%MZ"), False
    for day in ((c["t"] - datetime.timedelta(days=1)).strftime("%Y%m%d"), c["D"]):
        try:
            with open(os.path.join(c["P"]["MACHINE"], f"minutes_{day}.tsv"), encoding="utf-8") as fh:
                for ln in fh.read().splitlines()[1:]:
                    x = ln.split("\t")
                    if len(x) == 3 and x[0] < now:          # one reading a minute; a later clock's never counts
                        hist.append([x[0], num(x[1]), num(x[2])])
                    have_now = have_now or x[0] == now
        except OSError:
            pass
    prev = hist[-1] if hist and (c["t"] - at(hist[-1][0])).total_seconds() <= ALARM_GAP_MIN * 60 + 59 else None
    if not have_now:
        os.makedirs(c["P"]["MACHINE"], exist_ok=True)
        f = os.path.join(c["P"]["MACHINE"], f"minutes_{c['D']}.tsv")
        new = not os.path.exists(f)
        with open(f, "a", encoding="utf-8") as fh:
            fh.write(("utc\tfree_pct\tswap_gb\n" if new else "") +
                     f"{now}\t{'-' if free is None else free}\t{'-' if swap is None else round(swap, 2)}\n")
    hist.append([now, free, swap])
    if free is None or swap is None:
        r = bad("CANNOT_MEASURE", f"memory_pressure -Q or sysctl vm.swapusage gave no figure (free {free}, swap {swap})")
        r["repeat_s"] = ALARM_REPEAT_S
        return r

    def over(fr, sp):
        return fr is not None and sp is not None and fr < ALARM_FREE_PCT and sp > ALARM_SWAP_GB
    lines = f"lines: memory free under {ALARM_FREE_PCT} % and swap over {ALARM_SWAP_GB} GB, two minutes in a row"
    if not (over(free, swap) and prev and over(prev[1], prev[2])):
        return ok(f"memory free {free} %, swap {swap:.1f} GB" + ("; over the lines this minute only" if over(free, swap)
                                                                else "") + f" ({lines})")
    m = measure(c)
    p = write_snapshot(c, m, "ALARM")
    back = [h for h in hist[:-1] if (c["t"] - at(h[0])).total_seconds() >= 5 * 60]
    then = f"; {back[-1][2]:g} GB at {back[-1][0][11:]}" if back and back[-1][2] is not None else ""
    procs = m["procs"]
    top = []
    for pid, pr in sorted(procs.items(), key=lambda x: -x[1]["rss"])[:8]:
        who = started_by(procs, pid)
        owner = who if pr["seat"] == "crew" and who else OWNER_OF.get(pr["seat"], "owner")
        cmd = re.sub(r"^\S*/Python\.framework/\S*/(Python|python3[.\d]*)", "python", pr["cmd"])
        top.append(f"pid {pid} {pr['rss']:.1f} GB seat {pr['seat']}" + (f" (run of {who})" if who else "") +
                   f" owner {owner}: {cmd[:140]}")
    seats = ", ".join(f"{s} {v['rss']:.1f} GB" for s, v in sorted(m["seats"].items(), key=lambda x: -x[1]["rss"])[:5])
    r = bad("MEMORY_ALARM", f"memory free {free} % now and {prev[1]:g} % at {prev[0][11:]}; swap {swap:.1f} GB now, "
            f"{prev[2]:g} GB at {prev[0][11:]}{then} ({lines}). Most memory by seat: {seats}. Biggest processes: "
            + " | ".join(top) + f". Full reading: {p}")
    r["repeat_s"] = ALARM_REPEAT_S
    r["ask"] = (f"Follow P3 (memory alarm) in {DOC} now: read the full reading named above; send one message to the owner "
                "seat of the biggest processes (named above) and one to the owner, each with the memory, the swap and the "
                "processes; never stop, kill or pause any process (only the owner or the process's own seat does); write "
                "ops/tidy/cases/MEMORY_ALARM_<UTC>.md. While it lasts, the keeper tells you again once an hour.")
    return r


# ---------------------------------------------------------------- P4: Tidy's rounds on time (hourly, :40)
def ledger(c):
    try:
        with open(c["P"]["LEDGER"], encoding="utf-8", errors="replace") as fh:
            return [ln.rstrip("\n").split("\t") for ln in fh if ln.count("\t") >= 4]
    except OSError:
        return []


def r1_run_hung(c):
    rows = [r for r in ledger(c) if len(r) > 3 and r[2] == "tidy"]
    ended = {r[3] for r in rows if r[1] in ("done", "failed", "away")}
    open_runs = [r for r in rows if r[1] == "start" and r[3] not in ended]
    if not open_runs:
        return ok("no Tidy run open")
    r = open_runs[-1]
    mins = (c["t"] - at(r[0])).total_seconds() / 60
    lock = os.path.join(c["P"]["LOCKS"], "tidy.lock")
    if mins > RUN_MAX_MIN and os.path.isdir(lock):
        return bad("RUN_HUNG", f"Tidy's run {r[3]} started {r[0]}, open {mins:.0f} min (line {RUN_MAX_MIN}); its lock {lock} is "
                   "there, so every later round waits (6 h on 8 Dec 00:10-06:32Z). Its pid is in the lock; the crew's "
                   "watchdog stops a run that does no work: see ops/watchdog.tsv", to="maestro")
    return ok(f"Tidy's run {r[3]} open {mins:.0f} min")


RETRY_MIN = 10              # R2: a round given back by a failed run is taken by the next run within this many minutes


def r2_round(c):
    t = c["t"]
    slot = t.replace(minute=10, second=0, microsecond=0)
    if t < slot + datetime.timedelta(minutes=ROUND_DUE_MIN):
        return {"skip": True, "evidence": f"the round of {slot:%H:%MZ} is due at {slot + datetime.timedelta(minutes=ROUND_DUE_MIN):%H:%MZ}"}
    rows = ledger(c)
    sent = [r for r in rows if r[1] == "duty" and r[2] == "tidy" and f"hourly_disk slot {slot:%Y-%m-%dT%H:%M}" in r[-1]]
    if not sent:
        return ok(f"no hourly round sent for {slot:%H:%MZ} (duty off or the crew halted): nothing due")
    mid = sent[-1][4]                          # the round's own message: only a run that held it is judged by it
    mine = [r for r in rows if r[2] == "tidy" and r[1] in ("start", "done", "failed", "returned") and mid in r[4].split(",")]
    started = [r for r in mine if r[1] == "start"]
    if not started:
        return bad("ROUND_MISSED", f"the hourly round of {slot:%H:%MZ} was sent ({sent[-1][0]}) and no Tidy run has held it since "
                   "(a run still open, held, or the tick stopped): read ops/inbox/LEDGER.tsv", to="maestro")
    since = f"{at(started[0][0]):%Y%m%dT%H%M}"    # members round their stamps to the minute
    notes = [p for p in glob.glob(os.path.join(c["P"]["OPS_TIDY"], "*_inbox.md")) if os.path.basename(p)[:13] >= since]
    if notes:
        return ok(f"round of {slot:%H:%MZ}: note {os.path.basename(sorted(notes)[0])}")
    run = started[-1][3]                       # a failed run's messages go to a later run: the last holder is the one to judge
    ended = [r for r in mine if r[3] == run and r[1] in ("done", "failed")]
    if not ended:
        return ok(f"round of {slot:%H:%MZ}: run {run} still working")
    back = [r for r in mine if r[3] == run and r[1] == "returned"]
    if back and t - at(back[-1][0]) < datetime.timedelta(minutes=RETRY_MIN):
        return ok(f"round of {slot:%H:%MZ}: run {run} failed, given back {back[-1][0]}; the inbox sends it again")
    return bad("ROUND_NO_NOTE", f"Tidy's run {run} ended {ended[-1][0]} ({ended[-1][1]}) but wrote no ops/tidy/<UTC>_inbox.md "
               f"for the round of {slot:%H:%MZ}: read its hand-back work/{run}/HANDBACK.txt")


# ---------------------------------------------------------------- P5: yeses and holds on time (hourly, :45)
def receipts(c, kind):
    out = []
    for p in sorted(glob.glob(os.path.join(c["P"]["RECEIPTS"], f"{kind}_*Z.tsv"))):
        try:
            with open(p, encoding="utf-8", errors="replace") as fh:
                out.append((p, list(csv.DictReader(fh, delimiter="\t"))))
        except OSError:
            pass
    return out


def h1_yes_held(c):
    held = {os.path.basename(r.get("yes_file") or "") for _, rows in receipts(c, "HOLD") for r in rows}
    # 12 Dec 2026: a yes file whose every path the hold refused has a REFUSED_ receipt (tools/tidy_drive.py hold): it was
    # answered, and running the hold again changes nothing; the refusals go back to the owner's side.
    refused = {os.path.basename(r.get("yes_file") or "") for _, rows in receipts(c, "REFUSED") for r in rows} - held
    late = []
    yes = sorted(glob.glob(os.path.join(c["P"]["APPROVED"], "YES_*.tsv")))
    for p in yes:
        age_h = (c["t"].timestamp() - os.path.getmtime(p)) / 3600
        if os.path.basename(p) not in held and os.path.basename(p) not in refused and age_h > YES_DUE_H:
            late.append(f"{os.path.basename(p)} ({age_h:.1f} h old)")
    if late:
        return bad("YES_NOT_HELD", f"{len(late)} yes file(s) in approved/tidy with no hold receipt after {YES_DUE_H} h: "
                   + ", ".join(late) + ": hold --dry, then hold (your duty step 5)")
    whole = sorted(os.path.basename(p) for p in yes if os.path.basename(p) in refused)
    return ok(f"{len(yes)} yes files, each held" + (f" or refused whole ({len(whole)}: {', '.join(whole)}; receipts REFUSED_*)"
                                                      if whole else ""))


def h2_hold_overdue(c):
    over, there = [], 0
    for p, rows in receipts(c, "HOLD"):
        st = os.path.basename(p)[5:-4]
        roots = {r["hold_path"][: len(r["hold_path"]) - len(r["path"])] for r in rows
                 if r.get("hold_path") and r.get("path") and r["hold_path"].endswith(r["path"])}
        for root in roots:
            if os.path.isdir(root):
                there += 1
                age_h = (c["t"] - datetime.datetime.strptime(st, "%Y%m%dT%H%M%SZ").replace(tzinfo=datetime.timezone.utc)).total_seconds() / 3600
                if age_h > c["hold_h"] + HOLD_SPARE_H:
                    over.append(f"{root} ({age_h:.0f} h)")
    if over:
        return bad("HOLD_OVERDUE", f"hold(s) older than {c['hold_h']:.0f} + {HOLD_SPARE_H} h still there: {', '.join(over)}: purge --dry, "
                   "then purge (your duty step 5)")
    return ok(f"{there} hold folder(s) there, none overdue")


# ---------------------------------------------------------------- P6: the feed day move: off since 13 Dec 2026
def f1_feed_move(c):
    return {"skip": True, "evidence": "the feed day move is off: the recorder's hourly cycle copies each sealed day to SEAGATE8 "
            "and frees it (ops/labowner/20261213T033535Z_for_testlab.md)"}


CHECKS = {"A1": a1_memory_alarm, "M1": m1_memory, "M2": m2_swap, "M3": m3_heavy, "M4": m4_fseventsd, "D1": d1_falling, "D2": d2_critical,
          "D3": d3_trees, "R1": r1_run_hung, "R2": r2_round, "H1": h1_yes_held, "H2": h2_hold_overdue, "F1": f1_feed_move}
FIXES = {}   # none yet: a fix comes only from a Tidy proposal whose drill passes (P7, proc_keeper.py adopt)
