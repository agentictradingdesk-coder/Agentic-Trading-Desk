#!/usr/bin/env python3
"""The procedure keeper's drill for Tidy (lab owner, TESTLAB seat, 8 Dec 2026).

.

Each case builds a temp world seeded from REAL files of 7-8 Dec 2026 (tools/proc/drill_data/tidy/): the Mac's process
list of 8 Dec 09:15Z, its swap, memory and load lines, the DSK tree log's START/END marks, Tidy's ledger lines of the
night of 8 Dec (its run of 00:10Z that sat 6 h), Tidy's real round notes and a real hold receipt. The numbers are real. The names of
folders and programs that the drill does not need are made up (tools/proc/drill_data/made_up.py). It plants one failure
(or none), runs the real keeper with the clock set, and checks what it did: which check failed, who got the case.
The machine's commands are read from the world's files (PROC_PATHS_TIDY FAKE); the inbox is a fake that writes down
what it was asked to send. Nothing outside the temp folder is written.

  python3 -B tools/proc/proc_drill_tidy.py              all cases; proof in testlab/proofs/PROC_DRILL_TIDY_<UTC>.txt
  python3 -B tools/proc/proc_drill_tidy.py --mutants    also breaks the keeper on purpose, once per mutant
  PROC_SRC=<folder>                                     run the keeper from another copy of tools/proc
"""
import datetime
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.environ.get("PROC_LAB") or os.path.dirname(os.path.dirname(HERE))   # PROC_LAB: a staged copy
SRC = os.environ.get("PROC_SRC") or HERE
DATA = os.path.join(HERE, "drill_data", "tidy")
RESULTS = []
KB = 1024 * 1024                                       # ps rss is in KB: 1 GB of rss = 1e9 / 1024 KB


def at(s):
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))


def put(p, text):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)


def gb_kb(gb):
    return int(gb * 1e9 / 1024)


class World:
    def __init__(self, now, label):
        self.now = at(now)
        self.T = T = tempfile.mkdtemp(prefix=f"proc_drill_tidy_{label}_")
        self.F = f"{T}/fake"
        self.P = {"MACHINE": f"{T}/machine", "OPS_TIDY": f"{T}/ops_tidy", "LEDGER": f"{T}/LEDGER.tsv", "LOCKS": f"{T}/locks",
                  "APPROVED": f"{T}/approved", "RECEIPTS": f"{T}/receipts", "TREE_LOG": f"{T}/treehourly.log",
                  "FEEDMOVE": f"{T}/feed_day_move_current", "TEAM": f"{T}/team.toml",
                  "DRIVES": {"mac": "${HOME_DIR}", "wdblack": "${DATA_DRIVE}"}, "FAKE": self.F}
        put(f"{T}/paths.json", json.dumps(self.P))
        put(self.P["TEAM"], f'[tidy_drive]\nhold_hours = 24\nlines_gb = {{ mac = 250, wdblack = 500 }}\ntree_history = "{T}/trees"\n'
            'tree_roots = { mac = "${HOME_DIR}", wdblack = "${DATA_DRIVE}" }\n\n[[tidy_drive.release]]\nseat = "BAKERY"\n'
            'roots = ["${HOME_DIR}/dev/AI_Bakery/scratch"]\n')   # the real settings' shape (team.toml 8 Dec)
        put(f"{T}/fake_inbox.py", f'import sys, json\nopen("{T}/inbox.jsonl", "a").write(json.dumps(sys.argv[1:]) + "\\n")\n')
        os.makedirs(f"{T}/defs")
        shutil.copy(os.path.join(SRC, "procedures", "tidy.toml"), f"{T}/defs/tidy.toml")
        for d in ("machine", "ops_tidy", "locks", "approved", "receipts"):
            os.makedirs(f"{T}/{d}", exist_ok=True)
        self.machine()                                    # the real Mac of 8 Dec 09:15Z, both drives as they were
        put(self.P["LEDGER"], "")
        marks = [x for x in open(f"{DATA}/treehourly_marks_20261207_08.log").read().splitlines() if at(x.split()[-1]) <= self.now]
        put(self.P["TREE_LOG"], "\n".join(marks) + "\n")   # the real marks, cut at the clock

    def machine(self, ps_extra="", swap_mb=None, free_pct=None, free=None, ps=None):
        F = self.F
        os.makedirs(F, exist_ok=True)
        base = open(f"{DATA}/ps_20261208T0915Z.txt").read() if ps is None else ps
        put(f"{F}/ps.txt", base + ps_extra)
        sw = open(f"{DATA}/swap.txt").read()
        if swap_mb is not None:
            sw = f"vm.swapusage: total = 20480.00M  used = {swap_mb:.2f}M  free = 100.00M  (encrypted)\n"
        put(f"{F}/swap.txt", sw)
        mp = open(f"{DATA}/mp.txt").read()
        if free_pct is not None:
            mp = mp.replace("percentage: 88%", f"percentage: {free_pct}%")
        put(f"{F}/mp.txt", mp)
        shutil.copy(f"{DATA}/load.txt", f"{F}/load.txt")
        put(f"{F}/free.json", json.dumps(free or {"mac": 243.2, "wdblack": 207.8}))
        return self

    def keeper(self, *args, defs=None):
        env = dict({k: v for k, v in os.environ.items() if not k.startswith("PROC_") or k == "PROC_SRC"},
                   PROC_NOW=self.now.strftime("%Y-%m-%dT%H:%M:%SZ"), PROC_OPS=f"{self.T}/ops",
                   PROC_INBOX=f"{self.T}/fake_inbox.py", PROC_PATHS_TIDY=f"{self.T}/paths.json",
                   PROC_DEFS=defs or f"{self.T}/defs")
        r = subprocess.run([sys.executable, "-B", os.path.join(SRC, "proc_keeper.py"), *args], env=env, capture_output=True,
                           text=True, timeout=120)
        if r.returncode:
            raise RuntimeError(f"keeper rc {r.returncode}: {r.stderr[-400:]}")
        return r.stdout

    def at(self, s):
        self.now = at(s)
        return self

    def log(self):
        p = f"{self.T}/ops/log.tsv"
        return [x.split("\t") for x in open(p).read().splitlines()[1:]] if os.path.exists(p) else []

    def results(self, item):
        return [x[4] for x in self.log() if x[3] == item and not x[4].startswith(("FIX", "CASE"))]

    def last(self, item):
        r = self.results(item)
        return r[-1] if r else None

    def evidence(self, item):
        r = [x[5] for x in self.log() if x[3] == item and not x[4].startswith(("FIX", "CASE"))]
        return r[-1] if r else ""

    def cases(self):
        p = f"{self.T}/inbox.jsonl"
        return [json.loads(x) for x in open(p).read().splitlines()] if os.path.exists(p) else []

    def cases_to(self, who, word=""):
        return [c for c in self.cases() if c[1:3] == ["keeper", who] and word in c[3]]

    def ledger_until(self, t):
        rows = [x for x in open(f"{DATA}/ledger_tidy_20261208.tsv").read().splitlines() if x and at(x.split("\t")[0]) <= at(t)]
        put(self.P["LEDGER"], "\n".join(rows) + "\n")
        return self

    def notes_until(self, t):
        for n in open(f"{DATA}/notes_20261207_08.txt").read().split():
            if n[:16] <= at(t).strftime("%Y%m%dT%H%M%SZ"):
                put(f"{self.P['OPS_TIDY']}/{n}", "")
        return self

    def done(self):
        shutil.rmtree(self.T, ignore_errors=True)


def check(case, name, cond, seen):
    RESULTS.append((case, name, bool(cond), str(seen)[:300]))


def heavy_dsk(gb):
    """A DSK program holding gb of memory (a seat's job: a full-drive tree walk)."""
    return (f"99001     1 {gb_kb(gb)}  95.0 01:00:00 /Library/Frameworks/Python.framework/Versions/3.11/Resources/Python.app/"
            "Contents/MacOS/Python -B ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/scripts/tree_v9.py\n")


def build_children(gb_each, n):
    """n pool workers whose own command names no seat; their parent is the build's l0 job (real pid 59275 of 8 Dec)."""
    return "".join(f"{99100 + i} 59275 {gb_kb(gb_each)}  50.0 00:30:00 /Library/Frameworks/Python.framework/Versions/3.11/"
                   "Resources/Python.app/Contents/MacOS/Python -c from multiprocessing.spawn import spawn_main\n" for i in range(n))


# ---------------------------------------------------------------- the cases
def c01_healthy():
    """The real Mac of 8 Dec 09:15Z: every P2 check ok, the reading written for Tidy, no case."""
    w = World("2026-12-08T09:05:30Z", "healthy")
    w.keeper("run", "tidy", "P2")
    res = {k: w.last(k) for k in ("M1", "M2", "M3", "M4", "D1", "D2", "D3")}
    check("C01 healthy", "every check ok", set(res.values()) == {"ok"}, res)
    snaps = glob.glob(f"{w.P['MACHINE']}/MACHINE_20261208T090530Z.tsv")
    text = open(snaps[0]).read() if snaps else ""
    check("C01 healthy", "the reading is written: memory, swap, both drives, seats, 15 processes",
          snaps and "memory\tfree_pct\t88" in text and "swap\tused_gb\t1.92" in text and "drive\tmac\t243.2" in text
          and "drive\twdblack\t207.8" in text and text.count("\nprocess\t") == 15 and "\nseat\tbuild\t" in text, text[:300])
    check("C01 healthy", "the drives' lines are in the evidence (both below)", "line 250, below by 6.8" in w.evidence("D1")
          and "line 500, below by 292.2" in w.evidence("D1"), w.evidence("D1"))
    check("C01 healthy", "no case", not w.cases(), w.cases())
    w.done()


def c02_memory_twice():
    """Memory under the line once is not a case (measured twice, DISK lesson L22); twice in a row it is."""
    w = World("2026-12-08T09:05:30Z", "mem").machine(free_pct=15)
    w.keeper("run", "tidy", "P2")
    check("C02 memory twice", "once under the line: ok", w.last("M1") == "ok", w.results("M1"))
    w.at("2026-12-08T10:05:30Z").machine(free_pct=12).keeper("run", "tidy", "P2")
    check("C02 memory twice", "twice under the line: MEMORY_LOW", w.last("M1") == "MEMORY_LOW", w.results("M1"))
    check("C02 memory twice", "the case goes to tidy with both readings and the seats",
          any("12 % now and 15 %" in c[-1] for c in w.cases_to("tidy", "MEMORY_LOW")), w.cases())
    w.at("2026-12-08T14:05:30Z").machine(free_pct=12).keeper("run", "tidy", "P2")
    check("C02 memory twice", "the reading before is over 3 h old: not twice", w.last("M1") == "ok", w.results("M1"))
    v = World("2026-12-08T09:05:30Z", "mem_once").machine(free_pct=50)
    v.keeper("run", "tidy", "P2")
    v.at("2026-12-08T10:05:30Z").machine(free_pct=12).keeper("run", "tidy", "P2")
    check("C02 memory twice", "50 % then 12 %: once under the line, ok", v.last("M1") == "ok", v.results("M1"))
    w.done()
    v.done()


def c03_swap():
    w = World("2026-12-08T09:05:30Z", "swap").machine(swap_mb=9000)
    w.keeper("run", "tidy", "P2")
    check("C03 swap", "once over 8 GB: ok", w.last("M2") == "ok", w.results("M2"))
    w.at("2026-12-08T10:05:30Z").machine(swap_mb=10240).keeper("run", "tidy", "P2")
    check("C03 swap", "twice over 8 GB: SWAP_HIGH to tidy", w.last("M2") == "SWAP_HIGH" and w.cases_to("tidy", "SWAP_HIGH"),
          (w.results("M2"), w.cases()))
    w.done()


def c04_heavy():
    """One heavy job at a time (the owner): two seats heavy twice in a row is HEAVY_TWO; the sessions never count."""
    w = World("2026-12-08T09:05:30Z", "heavy").machine(ps_extra=build_children(1.0, 6))
    w.keeper("run", "tidy", "P2")
    snap = open(glob.glob(f"{w.P['MACHINE']}/MACHINE_*.tsv")[0]).read()
    check("C04 heavy", "pool workers count for the build through their parent", "; HEAVY" in
          [x for x in snap.splitlines() if x.startswith("seat\tbuild\t")][0], [x for x in snap.splitlines() if x.startswith("seat")])
    check("C04 heavy", "one heavy seat: ok", w.last("M3") == "ok" and "build" in w.evidence("M3"), w.evidence("M3"))
    w.at("2026-12-08T10:05:30Z").machine(ps_extra=build_children(1.0, 6) + heavy_dsk(9)).keeper("run", "tidy", "P2")
    check("C04 heavy", "two heavy seats once: ok (measured twice)", w.last("M3") == "ok", w.results("M3"))
    w.at("2026-12-08T11:05:30Z").machine(ps_extra=build_children(1.0, 6) + heavy_dsk(9)).keeper("run", "tidy", "P2")
    check("C04 heavy", "two heavy seats twice: HEAVY_TWO naming build and dsk",
          w.last("M3") == "HEAVY_TWO" and "build" in w.evidence("M3") and "dsk" in w.evidence("M3"), w.evidence("M3"))
    v = World("2026-12-08T09:05:30Z", "heavy_sessions")
    sess = "".join(f"{99300 + i}     1 {gb_kb(3)} 90.0 01:00:00 ${{HOME_DIR}}/.local/bin/claude -p hi\n" for i in range(4))
    for t in ("09:05:30", "10:05:30"):
        v.at(f"2026-12-08T{t}Z").machine(ps_extra=build_children(1.0, 6) + sess).keeper("run", "tidy", "P2")
    check("C04 heavy", "12 GB of AI sessions beside the build is not two heavy jobs", v.last("M3") == "ok", v.evidence("M3"))
    w.done()
    v.done()


def live_extra(gb, cpu=20.0):
    """A live stack process (the real path of live_inputs) holding gb of memory, on top of the 7.1 GB of live in the 09:15Z list."""
    return (f"99400     1 {gb_kb(gb)}  {cpu:.1f} 01:00:00 /Library/Frameworks/Python.framework/Versions/3.11/Resources/Python.app/"
            "Contents/MacOS/Python -W ignore -B ${HOME_DIR}/volat_release/Live/live_inputs/LIVE_LIVE_INPUTS_V1/code/run.py\n")


def seed_machine(w):
    """The 18 real hourly readings of 8 Dec 09:30Z to 9 Dec 00:41Z (live 3.6-12.4 GB, median 8.0 GB)."""
    for f in sorted(glob.glob(f"{DATA}/machine_20261208T0930Z_20261209T0041Z/MACHINE_*.tsv")):
        shutil.copy2(f, w.P["MACHINE"])
    return w


def c23_heavy_live_normal():
    """Tidy's proposal HEAVY_TWO.toml (night lab owner's ruling, 9 Dec 2026 01:28Z): the live stack is a standing service; it is a
    heavy job only above its own normal (median of its last 24 hourly readings + 4 GB) or at 300 % CPU. 9 Dec 01:05:38Z: build
    17.6 GB and live 10.2 GB gave a false HEAVY_TWO (ops/proc/log.tsv line 762)."""
    w = seed_machine(World("2026-12-09T01:05:38Z", "heavy_live"))
    build = build_children(2.9, 6)                       # 17.4 GB of pool workers on top of the build in the 09:15Z list
    w.machine(ps_extra=build + live_extra(3.1)).keeper("run", "tidy", "P2")
    snap = open(sorted(glob.glob(f"{w.P['MACHINE']}/MACHINE_20261209T0105*.tsv"))[0]).read()
    row = [x for x in snap.splitlines() if x.startswith("seat\tlive\t")][0]
    check("C23 live normal", "the 01:05Z reading: live 10.2 GB marked with its normal 8.0 GB (median of 18), heavy from 12.0, not HEAVY",
          "its normal 8.0 GB (median of 18 readings), heavy from 12.0 GB" in row and not row.endswith("; HEAVY"), row)
    check("C23 live normal", "the real false case of 01:05Z (build heavy now and at 00:41Z, live at its normal): ok, no case",
          w.last("M3") == "ok" and "at its normal" in w.evidence("M3") and not w.cases_to("tidy", "HEAVY_TWO"),
          (w.evidence("M3"), w.cases()))
    w.at("2026-12-09T02:05:38Z").machine(ps_extra=build + live_extra(3.1)).keeper("run", "tidy", "P2")
    check("C23 live normal", "an hour later the same: still ok, no case", w.last("M3") == "ok" and not w.cases_to("tidy", "HEAVY_TWO"),
          (w.evidence("M3"), w.cases()))
    for t in ("03:05:38", "04:05:38"):
        w.at(f"2026-12-09T{t}Z").machine(ps_extra=build + live_extra(9.1)).keeper("run", "tidy", "P2")
    check("C23 live normal", "live at 16.2 GB (4 GB over its normal) two hours running beside the build: HEAVY_TWO naming build and live",
          w.last("M3") == "HEAVY_TWO" and "live 16.2 GB" in w.evidence("M3") and "build" in w.evidence("M3")
          and len(w.cases_to("tidy", "HEAVY_TWO")) == 1, (w.evidence("M3"), w.cases()))
    v = seed_machine(World("2026-12-09T01:05:38Z", "heavy_live_cpu"))
    for t in ("01:05:38", "02:05:38"):
        v.at(f"2026-12-09T{t}Z").machine(ps_extra=build + live_extra(3.1, cpu=320.0)).keeper("run", "tidy", "P2")
    check("C23 live normal", "live at its normal size but over 300 % CPU two hours beside the build: HEAVY_TWO",
          v.last("M3") == "HEAVY_TWO" and "live" in v.evidence("M3"), v.evidence("M3"))
    x = seed_machine(World("2026-12-09T01:05:38Z", "heavy_second_job"))
    for t in ("01:05:38", "02:05:38"):
        x.at(f"2026-12-09T{t}Z").machine(ps_extra=build + live_extra(3.1) + heavy_dsk(9)).keeper("run", "tidy", "P2")
    check("C23 live normal", "the build and a second job (dsk 9 GB) two hours, live at its normal: HEAVY_TWO naming build and dsk",
          x.last("M3") == "HEAVY_TWO" and "dsk" in x.evidence("M3") and "build" in x.evidence("M3")
          and "live 10.2 GB, cpu" not in x.evidence("M3"), x.evidence("M3"))
    u = World("2026-12-09T01:05:38Z", "heavy_no_history")
    for t in ("01:05:38", "02:05:38"):
        u.at(f"2026-12-09T{t}Z").machine(ps_extra=build + live_extra(3.1)).keeper("run", "tidy", "P2")
    check("C23 live normal", "no earlier readings (fewer than 6): the 8 GB line, live 10.2 GB beside the build twice is HEAVY_TWO as before",
          u.last("M3") == "HEAVY_TWO" and "live" in u.evidence("M3"), u.evidence("M3"))
    for z in (w, v, x, u):
        z.done()


def c05_fseventsd():
    w = World("2026-12-08T09:05:30Z", "fse")
    real = open(f"{DATA}/ps_20261208T0915Z.txt").read().splitlines()
    ps = "\n".join(x if not x.rstrip().endswith("/fseventsd") else
                   " ".join(x.split(None, 5)[:2] + [str(gb_kb(6))] + x.split(None, 5)[3:]) for x in real) + "\n"
    w.machine(ps=ps).keeper("run", "tidy", "P2")
    check("C05 fseventsd", "6 GB: FSEVENTSD_BIG to tidy (it tells the owner; never stops it)",
          w.last("M4") == "FSEVENTSD_BIG" and w.cases_to("tidy", "FSEVENTSD_BIG"), (w.results("M4"), w.cases()))
    w.done()


def c06_falling():
    w = World("2026-12-08T09:05:30Z", "fall")
    w.keeper("run", "tidy", "P2")
    w.at("2026-12-08T10:05:30Z").machine(free={"mac": 233.0, "wdblack": 207.8}).keeper("run", "tidy", "P2")
    check("C06 falling", "10 GB in an hour: ok", w.last("D1") == "ok", w.results("D1"))
    w.at("2026-12-08T11:05:30Z").machine(free={"mac": 233.0, "wdblack": 180.1}).keeper("run", "tidy", "P2")
    check("C06 falling", "27.7 GB in an hour: DRIVE_FALLING on wdblack, to tidy",
          w.last("D1") == "DRIVE_FALLING" and "wdblack lost 27.7 GB" in w.evidence("D1") and w.cases_to("tidy", "DRIVE_FALLING"),
          (w.evidence("D1"), w.cases()))
    w.done()


def c17_growers():
    """Tidy's practice case (8 Dec 09:33Z): a falling drive's case names the folders that grew most between DSK's two newest
    trees, with their seat. The Mac's trees of 7 Dec 14:27Z and 15:39Z (level 4) with real sizes: the bakery's drills grew 14.4 GB."""
    w = World("2026-12-07T14:30:00Z", "growers").machine(free={"mac": 201.1, "wdblack": 225.3})
    os.makedirs(f"{w.T}/trees")
    for s in ("2026-12-07T1427Z", "2026-12-07T1539Z"):
        shutil.copy(f"{DATA}/TREE_mac_{s}_L4.tsv", f"{w.T}/trees/TREE_mac_{s}.tsv")
    w.keeper("run", "tidy", "P2")
    w.at("2026-12-07T15:40:00Z").machine(free={"mac": 170.0, "wdblack": 225.3}).keeper("run", "tidy", "P2")
    ev = w.evidence("D1")
    check("C17 growers", "the case names the bakery's drills, +14.4 GB, seat BAKERY, from the two trees",
          w.last("D1") == "DRIVE_FALLING" and "${HOME_DIR}/dev/AI_Bakery/scratch/drills +14.4 GB" in ev and "seat BAKERY" in ev
          and "TREE_mac_2026-12-07T1427Z.tsv and TREE_mac_2026-12-07T1539Z.tsv" in ev, ev)
    check("C17 growers", "the live recorder's steady growth is named too, on no release list",
          "${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics +3.1 GB" in ev and "not on a release list" in ev, ev)
    v = World("2026-12-07T15:10:00Z", "growers_clock").machine(free={"mac": 201.1, "wdblack": 225.3})
    os.makedirs(f"{v.T}/trees")
    for s in ("2026-12-07T1427Z", "2026-12-07T1539Z"):
        shutil.copy(f"{DATA}/TREE_mac_{s}_L4.tsv", f"{v.T}/trees/TREE_mac_{s}.tsv")
    v.keeper("run", "tidy", "P2")
    v.at("2026-12-07T15:30:00Z").machine(free={"mac": 185.0, "wdblack": 225.3}).keeper("run", "tidy", "P2")
    check("C17 growers", "a tree made after the clock is never read", v.last("D1") == "DRIVE_FALLING"
          and "fewer than two DSK trees" in v.evidence("D1"), v.evidence("D1"))
    w.done()
    v.done()


def c07_critical():
    """A drive about to fill reaches the owner directly, not through an agent (DISK lesson L39)."""
    w = World("2026-12-08T09:05:30Z", "crit").machine(free={"mac": 243.2, "wdblack": 41.0})
    w.keeper("run", "tidy", "P2")
    check("C07 critical", "41 GB free: DRIVE_CRITICAL, the case to the owner", w.last("D2") == "DRIVE_CRITICAL"
          and w.cases_to("owner", "DRIVE_CRITICAL") and not w.cases_to("tidy", "DRIVE_CRITICAL"), w.cases())
    w.at("2026-12-08T10:05:30Z").keeper("run", "tidy", "P2")
    check("C07 critical", "an hour later still failing: no second message within 6 h",
          len(w.cases_to("owner", "DRIVE_CRITICAL")) == 1, w.cases())
    v = World("2026-12-08T09:05:30Z", "gone").machine(free={"mac": 243.2, "wdblack": None})
    v.keeper("run", "tidy", "P2")
    check("C07 critical", "the work drive not mounted: DRIVE_MISSING to the owner",
          v.last("D2") == "DRIVE_MISSING" and v.cases_to("owner", "DRIVE_MISSING"), (v.results("D2"), v.cases()))
    w.done()
    v.done()


def c08_trees():
    """DSK's tree marks of 7-8 Dec: fresh, stale, and a walk that never ended."""
    w = World("2026-12-08T08:45:00Z", "trees")
    w.keeper("run", "tidy", "P2")
    check("C08 trees", "8 Dec 08:45Z, last END 08:30:57Z: ok", w.last("D3") == "ok" and "08:30Z" in w.evidence("D3"),
          w.evidence("D3"))
    w.at("2026-12-08T11:05:00Z").keeper("run", "tidy", "P2")
    check("C08 trees", "11:05Z with no END since 08:30Z: TREES_STALE", w.last("D3") == "TREES_STALE", w.evidence("D3"))
    v = World("2026-12-08T10:40:00Z", "tree_hung")
    with open(v.P["TREE_LOG"], "a") as fh:
        fh.write("== START 2026-12-08T09:05:05Z\n")
    v.keeper("run", "tidy", "P2")
    check("C08 trees", "a walk started 09:05Z, no END at 10:40Z: TREES_STALE (hung)",
          v.last("D3") == "TREES_STALE" and "has not ended" in v.evidence("D3"), v.evidence("D3"))
    v.at("2026-12-08T09:50:00Z").keeper("run", "tidy", "P2")
    check("C08 trees", "the same walk at 09:50Z (45 min): ok", v.last("D3") == "ok", v.evidence("D3"))
    w.done()
    v.done()


def c22_trees_seagate8():
    """Tidy's proposal TREES_STALE.toml (night lab owner's ruling, 9 Dec 2026 00:28Z): DSK's real log of 8 Dec 14:05-22:05Z.
    A walk starting at a UTC hour with hour mod 4 = 2 also walks SEAGATE8 (3161 s at 14:05Z); its limit is 90 min + those
    seconds + 30 min. The 22:05Z walk raised a false TREES_STALE at 00:07Z on 9 Dec."""
    real = open(f"{DATA}/treehourly_20261208T1405Z_2205Z.log").read().splitlines(keepends=True)
    w = World("2026-12-08T23:45:05Z", "trees_s8")
    with open(w.P["TREE_LOG"], "a") as fh:
        fh.write("".join(real))
    w.keeper("run", "tidy", "P2")
    check("C22 seagate8 walk", "22:05Z walk at 100 min: ok, 'SEAGATE8 walk, not an error', limit 173 min",
          w.last("D3") == "ok" and "SEAGATE8 walk, not an error" in w.evidence("D3") and "limit 173 min" in w.evidence("D3"),
          w.evidence("D3"))
    w.at("2026-12-09T00:07:00Z").keeper("run", "tidy", "P2")
    check("C22 seagate8 walk", "the real false case of 9 Dec 00:07Z (122 min, last END 159 min ago): ok, no case",
          w.last("D3") == "ok" and not w.cases_to("tidy", "TREES_STALE") and not w.cases_to("dsk"), (w.evidence("D3"), w.cases()))
    w.at("2026-12-09T01:25:05Z").keeper("run", "tidy", "P2")
    check("C22 seagate8 walk", "the same walk at 200 min: TREES_STALE, one message to dsk, none to tidy",
          w.last("D3") == "TREES_STALE" and len(w.cases_to("dsk", "TREES_STALE")) == 1 and not w.cases_to("tidy", "TREES_STALE")
          and "nothing was stopped or killed" in w.evidence("D3"), (w.evidence("D3"), w.cases()))
    w.at("2026-12-09T02:05:05Z").keeper("run", "tidy", "P2")
    check("C22 seagate8 walk", "an hour later still open: still one message to dsk", len(w.cases_to("dsk", "TREES_STALE")) == 1,
          w.cases())
    v = World("2026-12-08T22:45:05Z", "trees_21")
    with open(v.P["TREE_LOG"], "a") as fh:
        fh.write("".join(real[:53]))                       # through '== START 2026-12-08T21:05:05Z', its END cut off
    v.keeper("run", "tidy", "P2")
    check("C22 seagate8 walk", "a 21:05Z walk (not a SEAGATE8 hour) with no END at 100 min: TREES_STALE to tidy as before",
          v.last("D3") == "TREES_STALE" and "has not ended" in v.evidence("D3") and v.cases_to("tidy", "TREES_STALE")
          and not v.cases_to("dsk"), (v.evidence("D3"), v.cases()))
    u = World("2026-12-08T15:45:04Z", "trees_14")
    with open(u.P["TREE_LOG"], "a") as fh:
        fh.write("".join(real[:7]))                        # the 14:05Z walk before its SEAGATE8 line: no SEAGATE8 seconds known
    u.keeper("run", "tidy", "P2")
    check("C22 seagate8 walk", "a SEAGATE8 hour with no SEAGATE8 seconds in the log, 100 min: the 90 min line, TREES_STALE to tidy",
          u.last("D3") == "TREES_STALE" and u.cases_to("tidy", "TREES_STALE") and not u.cases_to("dsk"), (u.evidence("D3"), u.cases()))
    w.done()
    v.done()
    u.done()


def c09_real_night():
    """The real night of 8 Dec: Tidy's 00:10Z run sat 6 h 22 min; every round after it waited."""
    w = World("2026-12-08T00:50:00Z", "night").ledger_until("2026-12-08T00:50:00Z").notes_until("2026-12-08T00:50:00Z")
    os.makedirs(f"{w.P['LOCKS']}/tidy.lock")
    w.keeper("run", "tidy", "P4")
    check("C09 real night", "00:50Z: RUN_HUNG (run of 00:10:17Z, 40 min) not yet", w.last("R1") == "ok", w.evidence("R1"))
    check("C09 real night", "00:50Z: the 00:10Z round is not written yet, run still working", w.last("R2") == "ok"
          and "still working" in w.evidence("R2"), w.evidence("R2"))
    w.at("2026-12-08T01:40:00Z").ledger_until("2026-12-08T01:40:00Z").keeper("run", "tidy", "P4")
    check("C09 real night", "01:40Z: RUN_HUNG to maestro (open 90 min, its lock there)",
          w.last("R1") == "RUN_HUNG" and w.cases_to("maestro", "RUN_HUNG"), (w.evidence("R1"), w.cases()))
    check("C09 real night", "01:40Z: ROUND_MISSED to maestro (01:10Z sent, no run started)",
          w.last("R2") == "ROUND_MISSED" and w.cases_to("maestro", "ROUND_MISSED"), (w.evidence("R2"), w.cases()))
    check("C09 real night", "nothing goes to tidy, which cannot run", not w.cases_to("tidy"), w.cases())
    os.rmdir(f"{w.P['LOCKS']}/tidy.lock")
    w.at("2026-12-08T07:40:00Z").ledger_until("2026-12-08T07:40:00Z").notes_until("2026-12-08T07:40:00Z").keeper("run", "tidy", "P4")
    check("C09 real night", "07:40Z (run 07:10-07:11Z, note 071038Z): both ok", w.last("R1") == "ok" and w.last("R2") == "ok"
          and "20261208T071038Z_inbox.md" in w.evidence("R2"), (w.evidence("R1"), w.evidence("R2")))
    v = World("2026-12-08T01:40:00Z", "nolock").ledger_until("2026-12-08T01:40:00Z")
    v.keeper("run", "tidy", "P4")
    check("C09 real night", "an open ledger line with no lock (run gone, not closed yet): no RUN_HUNG", v.last("R1") == "ok",
          v.evidence("R1"))
    w.done()
    v.done()


def c10_no_note():
    w = World("2026-12-08T07:40:00Z", "nonote").ledger_until("2026-12-08T07:40:00Z").notes_until("2026-12-08T07:05:00Z")
    w.keeper("run", "tidy", "P4")
    check("C10 no note", "run done, no round note: ROUND_NO_NOTE to tidy, naming the hand-back",
          w.last("R2") == "ROUND_NO_NOTE" and any("inbox-tidy-20261208T071014Z/HANDBACK.txt" in c[-1]
                                                  for c in w.cases_to("tidy", "ROUND_NO_NOTE")), (w.evidence("R2"), w.cases()))
    v = World("2026-12-08T07:20:00Z", "early").ledger_until("2026-12-08T07:20:00Z")
    v.keeper("run", "tidy", "P4")
    check("C10 no note", "07:20Z: the round is not due yet", v.last("R2") == "not yet", v.results("R2"))
    w.done()
    v.done()


def c11_yes():
    w = World("2026-12-08T09:45:00Z", "yes")
    for n in ("YES_LAYERS_20261206T093442Z.tsv", "YES_STRATEGY_20261206T080915Z.tsv"):
        put(f"{w.P['APPROVED']}/{n}", "path\towner\n")
    rec = open(f"{DATA}/HOLD_20261207T165617Z.tsv").read().splitlines()
    put(f"{w.P['RECEIPTS']}/HOLD_20261206T093631Z.tsv", rec[0] + "\n" + "\t".join(rec[1].split("\t")[:8] + ["YES_LAYERS_20261206T093442Z.tsv", "HELD"]) + "\n")
    put(f"{w.P['RECEIPTS']}/HOLD_20261206T081003Z.tsv", rec[0] + "\n" + "\t".join(rec[1].split("\t")[:8] + ["YES_STRATEGY_20261206T080915Z.tsv", "HELD"]) + "\n")
    t = w.now.timestamp() - 30 * 3600
    for p in glob.glob(f"{w.P['APPROVED']}/*"):
        os.utime(p, (t, t))
    w.keeper("run", "tidy", "P5")
    check("C11 yes", "every yes in a hold receipt: ok", w.last("H1") == "ok", w.evidence("H1"))
    put(f"{w.P['APPROVED']}/YES_LIVE4_20261208T063000Z.tsv", "path\towner\n")
    t = w.now.timestamp() - 3 * 3600
    os.utime(f"{w.P['APPROVED']}/YES_LIVE4_20261208T063000Z.tsv", (t, t))
    put(f"{w.P['APPROVED']}/YES_DSK_20261208T090000Z.tsv", "path\towner\n")
    t = at("2026-12-08T09:45:00Z").timestamp()                 # 1 h old at the next run: not due yet
    os.utime(f"{w.P['APPROVED']}/YES_DSK_20261208T090000Z.tsv", (t, t))
    w.at("2026-12-08T10:45:00Z").keeper("run", "tidy", "P5")
    check("C11 yes", "a yes 4 h old with no hold: YES_NOT_HELD naming it; the fresh one not named",
          w.last("H1") == "YES_NOT_HELD" and "YES_LIVE4_20261208T063000Z" in w.evidence("H1")
          and "YES_DSK" not in w.evidence("H1"), w.evidence("H1"))
    # 12 Dec 2026: every path of a yes was refused (code still reads it, for example). The yes has its answer, and holding again changes nothing
    put(f"{w.P['RECEIPTS']}/REFUSED_20261208T105000Z.tsv",       # the three columns that tools/tidy_drive.py hold writes
        "path\treason\tyes_file\n/made/up/old_study\tcode names it\tYES_LIVE4_20261208T063000Z.tsv\n")
    os.remove(f"{w.P['APPROVED']}/YES_DSK_20261208T090000Z.tsv")
    w.at("2026-12-08T11:45:00Z").keeper("run", "tidy", "P5")
    check("C11 yes", "a yes whose every path was refused has its answer: ok, and it is named as refused",
          w.last("H1") == "ok" and "refused whole (1: YES_LIVE4_20261208T063000Z.tsv" in w.evidence("H1"), w.evidence("H1"))
    w.done()


def c12_hold():
    """The real hold receipt of 7 Dec 16:56Z (BAKERY's scratch), its hold folder planted in the world."""
    w = World("2026-12-08T09:45:00Z", "hold")
    rec = open(f"{DATA}/HOLD_20261207T165617Z.tsv").read().replace("${HOME_DIR}/_HOLD_TIDY_", f"{w.T}/root/_HOLD_TIDY_")
    put(f"{w.P['RECEIPTS']}/HOLD_20261207T165617Z.tsv", rec)
    w.keeper("run", "tidy", "P5")
    check("C12 hold", "hold folder gone (purged): ok", w.last("H2") == "ok" and "0 hold" in w.evidence("H2"), w.evidence("H2"))
    os.makedirs(f"{w.T}/root/_HOLD_TIDY_20261207T165617Z/home/dev/AI_Bakery/scratch")
    w.at("2026-12-08T10:45:00Z").keeper("run", "tidy", "P5")
    check("C12 hold", "there 18 h after: ok (24 h hold)", w.last("H2") == "ok", w.evidence("H2"))
    w.at("2026-12-08T19:45:00Z").keeper("run", "tidy", "P5")
    check("C12 hold", "there 27 h after: HOLD_OVERDUE to tidy", w.last("H2") == "HOLD_OVERDUE"
          and w.cases_to("tidy", "HOLD_OVERDUE"), (w.evidence("H2"), w.cases()))
    w.done()


def c13_feed_move():
    v = World("2026-12-09T04:30:30Z", "feed2")
    os.makedirs(v.P["FEEDMOVE"])
    v.keeper("tick")
    check("C13 feed move", "off since 13 Dec 2026: no case, though the tool is released and has no receipt",
          v.last("F1") == "not yet" and not v.cases_to("tidy", "FEEDMOVE_NOT_RUN"), (v.results("F1"), v.cases()))
    v.done()


def c14_clock():
    w = World("2026-12-08T09:04:00Z", "clock").ledger_until("2026-12-08T07:40:00Z").notes_until("2026-12-08T07:40:00Z")
    runs = {}
    for t in ("09:04", "09:05", "09:06", "09:40", "09:45", "09:50", "10:05"):
        before = len(w.log())
        w.at(f"2026-12-08T{t}:30Z").keeper("tick")
        runs[t] = sorted({x[2] for x in w.log()[before:]} - {"P3"})
    ticks = ("09:04", "09:05", "09:06", "09:40", "09:45", "09:50", "10:05")
    a1 = [x[0][11:16] for x in w.log() if x[3] == "A1"]
    check("C14 clock", "the memory alarm (P3) read the machine at every tick, and wrote its line only at the first and an "
          "hour later", [m[:17] for m in minutes(w)] == [f"2026-12-08T{t}Z" for t in ticks] and a1 == ["09:04", "10:05"],
          (minutes(w), a1))
    # P6 (daily 04:30Z) runs once at the first tick after its time when the keeper was not running then (a late slot is
    # caught up once, never skipped), and not again that day
    want = {"09:04": ["P6"], "09:05": ["P2"], "09:06": [], "09:40": ["P4"], "09:45": ["P5"], "09:50": [], "10:05": ["P2"]}
    check("C14 clock", "P2 at :05, P4 at :40, P5 at :45, each once an hour; a missed daily P6 caught up once", runs == want, runs)
    w.done()


def c15_cannot_measure():
    """A command that gives nothing is CANNOT_MEASURE (a case), never ok."""
    w = World("2026-12-08T09:05:30Z", "nomeasure")
    put(f"{w.F}/mp.txt", "")
    put(f"{w.F}/swap.txt", "")
    w.keeper("run", "tidy", "P2")
    check("C15 cannot measure", "no memory figure: CANNOT_MEASURE", w.last("M1") == "CANNOT_MEASURE", w.results("M1"))
    check("C15 cannot measure", "no swap figure: CANNOT_MEASURE", w.last("M2") == "CANNOT_MEASURE", w.results("M2"))
    w.done()


def c16_adopt_refused():
    """Tidy has no automatic fix yet: a proposal naming an action is refused as new code (a tool request)."""
    if os.environ.get("PROC_DRILL_INNER"):
        return
    T = tempfile.mkdtemp(prefix="proc_drill_tidy_adopt_")
    shutil.copytree(os.path.join(SRC, "procedures"), f"{T}/defs")
    put(f"{T}/p.toml", 'failure = "TREES_STALE"\naction = "restart_tree"\nmax_per_day = 1\nevidence = "drill"\ndrill = "drill"\n')
    r = subprocess.run([sys.executable, "-B", os.path.join(SRC, "proc_keeper.py"), "adopt", "tidy", f"{T}/p.toml"],
                       env=dict(os.environ, PROC_DEFS=f"{T}/defs", PROC_OPS=f"{T}/ops", PROC_INBOX=f"{T}/none.py"),
                       capture_output=True, text=True, timeout=120)
    check("C16 adopt", "a fix that is not code yet is refused, the playbook unchanged",
          r.returncode == 3 and "not one of tidy's fixes" in r.stdout and "[[fix]]" not in open(f"{T}/defs/tidy.toml").read(),
          r.stdout)
    shutil.rmtree(T, ignore_errors=True)


# ---------------------------------------------------------------- P3: the memory alarm (every minute)
SPIKE_PS = "ps_20261208T0938Z_spike.txt"      # the real process list at 09:38Z: pid 60601 (a planted-fault worker) 24 GB
SPIKE_SWAP_MB = 25927.68                      # the real figures the keeper read at 09:36:58Z (MACHINE_20261208T093658Z.tsv):
SPIKE_FREE = 64                               # swap 25.32 GB, memory free 64 %


def spike(w):
    return w.machine(ps=open(f"{DATA}/{SPIKE_PS}").read(), swap_mb=SPIKE_SWAP_MB, free_pct=SPIKE_FREE)


def minutes(w):
    p = f"{w.P['MACHINE']}/minutes_{w.now:%Y%m%d}.tsv"
    return open(p).read().splitlines()[1:] if os.path.exists(p) else []


def add_minute(w, line):
    put(f"{w.P['MACHINE']}/minutes_{w.now:%Y%m%d}.tsv", "\n".join(["utc\tfree_pct\tswap_gb"] + minutes(w) + [line]) + "\n")


def c18_alarm_real_spike():
    """The real 25 GB runaway of 8 Dec 09:35Z: one minute over the lines is not a case; two minutes in a row wake Tidy with
    the biggest processes and their owners; while it lasts Tidy is told again once an hour; it ends when the figures fall."""
    w = spike(World("2026-12-08T09:35:10Z", "alarm"))
    w.keeper("tick")
    check("C18 alarm", "first minute over the lines: ok, no case", w.last("A1") == "ok" and "this minute only" in w.evidence("A1")
          and not w.cases_to("tidy", "MEMORY_ALARM"), (w.results("A1"), w.cases()))
    w.at("2026-12-08T09:36:10Z").keeper("tick")
    cs = w.cases_to("tidy", "MEMORY_ALARM")
    body = cs[0][-1] if cs else ""
    check("C18 alarm", "second minute: MEMORY_ALARM, one case to tidy", w.last("A1") == "MEMORY_ALARM" and len(cs) == 1,
          (w.results("A1"), w.cases()))
    check("C18 alarm", "the case names the runaway, its seat and its owner, with both minutes' figures",
          "pid 60601 24.5 GB seat testlab" in body and "owner labowner" in body and "memory free 64 % now and 64 % at 09:35Z"
          in body and "swap 25.3 GB now" in body, body[:600])
    check("C18 alarm", "the case tells Tidy to follow P3 and never stop a process", "Follow P3 (memory alarm)" in body
          and "never stop, kill or pause any process" in body, body[-500:])
    al = glob.glob(f"{w.P['MACHINE']}/ALARM_20261208T093610Z.tsv")
    check("C18 alarm", "the full reading is written as ALARM_<UTC>.tsv, never as the hour's MACHINE reading",
          al and "process\t60601\t" in open(al[0]).read() and not os.path.exists(f"{w.P['MACHINE']}/MACHINE_20261208T093610Z.tsv"),
          al)
    w.at("2026-12-08T09:37:10Z").keeper("tick")
    check("C18 alarm", "third minute: no second case within the hour", len(w.cases_to("tidy", "MEMORY_ALARM")) == 1, w.cases())
    add_minute(w, "2026-12-08T10:19Z\t64\t25.32")
    w.at("2026-12-08T10:20:10Z").keeper("tick")
    check("C18 alarm", "44 min later, still over: no case yet", len(w.cases_to("tidy", "MEMORY_ALARM")) == 1, w.cases())
    add_minute(w, "2026-12-08T10:36Z\t64\t25.32")
    w.at("2026-12-08T10:37:10Z").keeper("tick")
    check("C18 alarm", "61 min later, still over: Tidy is told again", len(w.cases_to("tidy", "MEMORY_ALARM")) == 2, w.cases())
    shutil.copy(f"{DATA}/swap_spike.txt", f"{w.F}/swap.txt")
    shutil.copy(f"{DATA}/mp_spike.txt", f"{w.F}/mp.txt")
    w.at("2026-12-08T10:38:10Z").keeper("tick")
    check("C18 alarm", "the real figures after the stop (swap 6.8 GB, free 74 %): ok, and the change is written",
          w.last("A1") == "ok" and "memory free 74 %, swap 6.8 GB" in w.evidence("A1"), (w.results("A1"), w.evidence("A1")))
    w.done()


def c19_alarm_two_minutes():
    """Two minutes in a row means two readings at most about 3 min apart, never the same minute read twice."""
    w = spike(World("2026-12-08T09:35:10Z", "alarm_gap"))
    w.keeper("tick")
    w.at("2026-12-08T09:40:10Z").keeper("tick")
    check("C19 two minutes", "over at 09:35 and 09:40 (the ticks between missed): not two in a row, ok",
          w.last("A1") == "ok" and not w.cases(), (w.results("A1"), w.cases()))
    w.at("2026-12-08T09:43:10Z").keeper("tick")
    check("C19 two minutes", "over at 09:40 and 09:43 (one late tick): MEMORY_ALARM", w.last("A1") == "MEMORY_ALARM",
          w.results("A1"))
    v = spike(World("2026-12-08T09:35:10Z", "alarm_same"))
    v.keeper("check", "tidy", "P3")
    v.at("2026-12-08T09:35:40Z").keeper("tick")
    check("C19 two minutes", "a check and a tick in the same minute: one reading, ok", v.last("A1") == "ok" and
          len(minutes(v)) == 1 and not v.cases(), (v.results("A1"), minutes(v)))
    w.done()
    v.done()


def c20_alarm_lines():
    """Swap stays high after a spike and memory free can dip during a build: each alone is no alarm."""
    w = World("2026-12-08T09:35:10Z", "alarm_swap").machine(swap_mb=10240, free_pct=85)
    w.keeper("tick")
    w.at("2026-12-08T09:36:10Z").keeper("tick")
    check("C20 lines", "swap 10 GB, memory free 85 %, two minutes: ok", w.last("A1") == "ok" and not w.cases(),
          (w.results("A1"), w.cases()))
    v = World("2026-12-08T09:35:10Z", "alarm_free").machine(swap_mb=1967.5, free_pct=55)
    v.keeper("tick")
    v.at("2026-12-08T09:36:10Z").keeper("tick")
    check("C20 lines", "memory free 55 %, swap 1.9 GB, two minutes: ok", v.last("A1") == "ok" and not v.cases(),
          (v.results("A1"), v.cases()))
    u = World("2026-12-08T09:35:10Z", "alarm_nofig")
    put(f"{u.F}/mp.txt", "")
    u.keeper("tick")
    u.at("2026-12-08T09:36:10Z").keeper("tick")
    check("C20 lines", "no memory figure: CANNOT_MEASURE, one case to tidy, not one a minute",
          u.last("A1") == "CANNOT_MEASURE" and len(u.cases_to("tidy", "CANNOT_MEASURE")) == 1, (u.results("A1"), u.cases()))
    w.done()
    v.done()
    u.done()


def c21_owner_of_a_crew_run():
    """A planted-fault worker started by a tester's run names that tester (the real chain of 8 Dec 09:57Z: tester3's
    claude, its shell, keeper.py check, mutmut_run.py run, a worker, its child)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("tidy_seat_drill", os.path.join(SRC, "seats", "tidy.py"))
    tidy = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tidy)
    procs = {}
    for ln in open(f"{DATA}/ps_20261208T0957Z_tester3_chain.txt").read().splitlines():
        x = ln.split(None, 5)
        procs[x[0]] = {"ppid": x[1], "rss": 0.0, "cpu": 0.0, "cmd": x[5]}
    leaf = [p for p in procs if p not in {v["ppid"] for v in procs.values()}][0]
    check("C21 owner", "the worker's seat is testlab and its run is tester3's",
          tidy.seat_of(procs, leaf) == "testlab" and tidy.started_by(procs, leaf) == "tester3",
          (leaf, tidy.seat_of(procs, leaf), tidy.started_by(procs, leaf)))


CASES = [c01_healthy, c02_memory_twice, c03_swap, c04_heavy, c05_fseventsd, c06_falling, c07_critical, c08_trees,
         c09_real_night, c10_no_note, c11_yes, c12_hold, c13_feed_move, c14_clock, c15_cannot_measure, c16_adopt_refused, c17_growers,
         c18_alarm_real_spike, c19_alarm_two_minutes, c20_alarm_lines, c21_owner_of_a_crew_run, c22_trees_seagate8, c23_heavy_live_normal]

MUTANTS = [   # (file, old, new, what it breaks)
    ("seats/tidy.py", "MEM_FREE_PCT = 20 ", "MEM_FREE_PCT = 0 ", "memory never low"),
    ("seats/tidy.py", 'if m["free_pct"] < MEM_FREE_PCT and pv is not None and pv < MEM_FREE_PCT:',
     'if m["free_pct"] < MEM_FREE_PCT and pv is not None and pv < 100:', "memory judged on one reading"),
    ("seats/tidy.py", 'NOT_JOBS = ("system", "sessions", "apps")', 'NOT_JOBS = ("system",)', "AI sessions counted as a heavy job"),
    ("seats/tidy.py", "        pid = procs[pid][\"ppid\"]\n", "        break\n", "pool workers not counted for their parent's seat"),
    ("seats/tidy.py", "if (pv - gb) / h > FALL_GB_PER_H:", "if (pv - gb) / h > 1e9:", "a falling drive never seen"),
    ("seats/tidy.py", '"its next round", to="owner")', '"its next round")', "a nearly full drive told to tidy, not the owner"),
    ("seats/tidy.py", "if mins > RUN_MAX_MIN and os.path.isdir(lock):", "if mins > RUN_MAX_MIN:", "a run with no lock called hung"),
    ("seats/tidy.py", "    if notes:\n", "    if False:\n", "the round's note not seen"),
    ("seats/tidy.py", "if os.path.basename(p) not in held and os.path.basename(p) not in refused and", "if os.path.basename(p) not in refused and",
     "a held yes called not held"),
    ("seats/tidy.py", "if os.path.basename(p) not in held and os.path.basename(p) not in refused and", "if os.path.basename(p) not in held and",
     "a yes that was refused whole called not held"),
    ("seats/tidy.py", 'if age_h > c["hold_h"] + HOLD_SPARE_H:', "if age_h > 0:", "a young hold called overdue"),
    ("seats/tidy.py", '"skip": True, "evidence": "the feed day move', '"ok": False, "failure": "FEEDMOVE_NOT_RUN", "evidence": "the feed day move', "the feed move check on again"),
    ("seats/tidy.py", "if starts and starts[-1] > ends[-1] and run_min > TREE_RUN_MIN:", "if False:", "a hung tree walk not seen"),
    ("seats/tidy.py", "LIVE_SEATS = (\"live\",)", "LIVE_SEATS = ()", "the live stack judged by the 8 GB line"),
    ("seats/tidy.py", "NORM_SPARE_GB = 4 ", "NORM_SPARE_GB = 400 ", "a live blow-up never heavy"),
    ("seats/tidy.py", "heavy(m[\"seats\"], nm) else", "heavy(m[\"seats\"]) else", "the reading's HEAVY mark by the old line"),
    ("seats/tidy.py", "statistics.median(v), len(v)", "max(v), len(v)", "the live stack's normal taken as its biggest reading"),
    ("seats/tidy.py", "if len(v) >= NORM_MIN}", "if len(v) >= 1}", "a normal from too few readings"),
    ("seats/tidy.py", "starts[-1].hour % 4 == SEAGATE8_HOUR_MOD", "starts[-1].hour % 4 == 3", "the SEAGATE8 hours not known"),
    ("seats/tidy.py", "limit = TREE_RUN_MIN + int(secs[-1]) / 60 + SEAGATE8_SPARE_MIN", "limit = TREE_RUN_MIN + SEAGATE8_SPARE_MIN",
     "the SEAGATE8 walk's seconds not added"),
    ("seats/tidy.py", 'nothing was stopped or killed", to="dsk")', 'nothing was stopped or killed")',
     "a SEAGATE8 walk past its limit told to tidy, not dsk"),
    ("seats/tidy.py", "            if run_min <= limit:\n", "            if run_min <= limit or True:\n",
     "a SEAGATE8 walk never past its limit"),
    ("proc_keeper.py", 'to = r.get("to") or seat', "to = seat", "every case to the seat itself"),
    ("seats/tidy.py", "                    who = growers(c, name)\n", "                    who = 'growers: none'\n",
     "a falling drive's case names no grower"),
    ("seats/tidy.py", "<= c[\"t\"]:\n            trees.append(f)", "<= c[\"t\"] + datetime.timedelta(days=1):\n            trees.append(f)",
     "a tree made after the clock read"),
    ("seats/tidy.py", '        return bad("CANNOT_MEASURE", f"memory_pressure -Q gave no free percentage (reading {p})")',
     '        return ok("no figure")', "a missing memory figure called ok"),
    ("seats/tidy.py", "ALARM_SWAP_GB = 8 ", "ALARM_SWAP_GB = 800 ", "the memory alarm never fires"),
    ("seats/tidy.py", "if not (over(free, swap) and prev and over(prev[1], prev[2])):", "if not over(free, swap):",
     "the memory alarm on one minute"),
    ("seats/tidy.py", "fr < ALARM_FREE_PCT and sp > ALARM_SWAP_GB", "(fr < ALARM_FREE_PCT or sp > ALARM_SWAP_GB)",
     "swap alone (or memory alone) fires the alarm"),
    ("seats/tidy.py", '    r["repeat_s"] = ALARM_REPEAT_S\n    r["ask"]', '    r["ask"]', "the alarm repeated every 6 h, not hourly"),
    ("proc_keeper.py", 'r.get("repeat_s", CASE_EVERY)', "CASE_EVERY", "the keeper ignores a check's repeat"),
    ("seats/tidy.py", "ALARM_GAP_MIN * 60 + 59", "ALARM_GAP_MIN * 6000", "an old reading counted as the minute before"),
    ("proc_keeper.py", "        return t.replace(second=0, microsecond=0)", "        return None", "a minute procedure never runs"),
    ("proc_keeper.py", "if prev and prev[0] == result and", "if prev and", "a changed result not written in the log"),
    ("seats/tidy.py", 'owner = who if pr["seat"] == "crew" and who else OWNER_OF.get(pr["seat"], "owner")', 'owner = "owner"',
     "the alarm names no owning seat"),
    ("seats/tidy.py", 'p = write_snapshot(c, m, "ALARM")', "p = write_snapshot(c, m)",
     "the alarm's reading taken as the hour's reading"),
    ("seats/tidy.py", "if len(x) == 3 and x[0] < now:", "if len(x) == 3 and x[0] <= now:",
     "the same minute read twice counts as two minutes"),
]


def run_cases():
    RESULTS.clear()
    for f in CASES:
        try:
            f()
        except Exception as e:  # a case that crashes is a failed check
            RESULTS.append((f.__name__, "ran without crashing", False, f"{type(e).__name__}: {e}"))
    return list(RESULTS)


def main(argv):
    t0 = time.time()
    res = run_cases()
    out = [f"PROC DRILL (Tidy) {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%dT%H:%M:%SZ}, keeper source {SRC}",
           "Each case: a temp world seeded from the real files of 7-8 Dec (the Mac's process list of 8 Dec 09:15Z, swap, memory,",
           "load, DSK's tree marks, Tidy's ledger lines of the night of 8 Dec, its round notes, a real hold receipt); one planted",
           "failure; the real keeper run with the clock set; a fake inbox.", ""]
    for case, name, good, seen in res:
        out.append(f"{'PASS' if good else 'FAIL'}  {case}: {name}" + ("" if good else f"   seen: {seen}"))
    npass = sum(r[2] for r in res)
    out.append(f"\n{npass} of {len(res)} checks pass, {time.time() - t0:.1f} s")
    ok = npass == len(res)
    if "--mutants" in argv and ok:
        out.append("\nMUTANTS (each breaks the keeper once; the drill must fail on each):")
        caught = 0
        for f, old, new, what in MUTANTS:
            m = tempfile.mkdtemp(prefix="proc_mutant_tidy_")
            shutil.copytree(SRC, f"{m}/proc", ignore=shutil.ignore_patterns("__pycache__"))
            p = f"{m}/proc/{f}"
            text = open(p).read()
            if text.count(old) != 1:
                out.append(f"  NOT APPLIED  {what} ({f}: text not found once)")
                shutil.rmtree(m)
                continue
            put(p, text.replace(old, new))
            r = subprocess.run([sys.executable, "-B", os.path.join(SRC, "proc_drill_tidy.py")], env=dict(os.environ,
                               PROC_SRC=f"{m}/proc", PROC_DRILL_NO_PROOF="1"), capture_output=True, text=True, timeout=600)
            fails = [x for x in r.stdout.splitlines() if x.startswith("FAIL")]
            caught += bool(fails)
            out.append(f"  {'CAUGHT' if fails else 'MISSED'}  {what}: " + (fails[0][6:120] if fails else "every check passed"))
            shutil.rmtree(m)
        out.append(f"{caught} of {len(MUTANTS)} mutants caught")
        ok = ok and caught == len(MUTANTS)
    text = "\n".join(out) + "\n"
    print(text)
    if not os.environ.get("PROC_DRILL_NO_PROOF"):
        p = os.path.join(LAB, "testlab", "proofs", f"PROC_DRILL_TIDY_{datetime.datetime.now(datetime.timezone.utc):%Y%m%dT%H%M%SZ}.txt")
        put(p, text)
        print(f"proof: {p}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
