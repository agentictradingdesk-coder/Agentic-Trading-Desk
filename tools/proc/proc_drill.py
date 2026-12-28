#!/usr/bin/env python3
"""The procedure keeper's drill for Baker (lab owner, TESTLAB seat, 8 Dec 2026).

Every procedure is tested by a drill before it runs on its own.

Each case builds a copy of the daily build's folders in a temp folder, seeded from the REAL files of the build (the 6 Dec
day: its go marker, state, built marker, hole list, swap job log; the real tick logs of 7 and 8 Dec cut at the case's
clock), plants one failure the build really had (or a healthy day), runs the real keeper on it with the clock set, and
checks what the keeper did: which check failed, which fix ran, what was set aside, which case went to Baker.
The build's tick, the hole filer and the inbox are fakes that only write down that they were called. Nothing outside the
temp folder is read for writing; the real build is only read to copy its files. Where the real build is not (a download), a
made-up day with the same files stands in for it: tools/proc/drill_data/baker/made_up_day/.

  python3 -B tools/proc/proc_drill.py              all cases; proof in testlab/proofs/PROC_DRILL_<UTC>.txt
  python3 -B tools/proc/proc_drill.py --mutants    also breaks the keeper on purpose, once per mutant, and checks the
                                                   drill catches every one
  PROC_SRC=<folder>                                run the keeper from another copy of tools/proc (the mutants use it)
"""
import datetime
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.environ.get("PROC_LAB") or os.path.dirname(os.path.dirname(HERE))   # PROC_LAB: a staged copy
SRC = os.environ.get("PROC_SRC") or HERE
FX = "${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics"
RL = f"{FX}/team/LAYERS/notes"                       # the real build notes (read only)
RWL = "${DATA_DRIVE}/judge_scratch/work_LAYERS"
REAL = os.path.isdir(RL)
if not REAL:                                         # a download: a made-up day with the same files stands in for the build
    RL, RWL = (os.path.join(HERE, "drill_data", "baker", "made_up_day", x) for x in ("notes", "work"))
RLANES = os.path.join(LAB, "ops", "runner_keeper", "LANES.txt")
D6 = "20261206"
SWAP6 = "20274314"                                   # the 6 Dec swap job (its LOG.txt line "swap J20274314 OK")
RESULTS = []


def at(s):
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))


def put(p, text):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)


def age(p, now, seconds):
    t = now.timestamp() - seconds
    os.utime(p, (t, t))


class World:
    """A copy of the build's folders at the clock `now`, for day D = the day before now."""

    def __init__(self, now, label):
        self.now = at(now)
        self.T = tempfile.mkdtemp(prefix=f"proc_drill_{label}_")
        self.D = (self.now - datetime.timedelta(days=1)).strftime("%Y%m%d")
        T = self.T
        self.P = {"LAY": f"{T}/LAY", "RUN": f"{T}/RUN", "WL": f"{T}/WL", "FEED": f"{T}/FEED", "LANES": f"{T}/LANES.txt",
                  "PY": sys.executable, "TICK": f"{T}/fake_tick_{os.path.basename(T)}.sh", "HOLES": f"{T}/fake_holes.py",
                  "RK_LABEL": "com.tradinglab.inbox", "REPAIRS": f"{T}/repairs.toml",
                  "LABDAYS": f"{T}/LABDAYS", "HLCOPY": f"{T}/fake_hlcopy.py"}
        self.n = f"{T}/LAY/notes"
        put(f"{T}/paths.json", json.dumps(self.P))
        put(self.P["TICK"], f'#!/bin/bash\necho "$(date -u +%FT%TZ) called" >> {T}/called_tick\nsleep 2\n')
        put(self.P["HOLES"], f'import sys\nopen("{T}/called_holes", "a").write(" ".join(sys.argv[1:]) + "\\n")\n')
        put(self.P["HLCOPY"], f'import sys\nopen("{T}/called_hlcopy", "a").write(" ".join(sys.argv[1:]) + "\\n")\n')
        put(self.P["REPAIRS"], "# no repair item\n")
        put(f"{T}/fake_inbox.py", f'import sys, json\nopen("{T}/inbox.jsonl", "a").write(json.dumps(sys.argv[1:]) + "\\n")\n')
        # the real tick logs, cut at the clock
        for k in (2, 1, 0):
            day = (self.now - datetime.timedelta(days=k)).strftime("%Y%m%d")
            src = f"{RL}/daily_chain/tick_{day}.log"
            keep = []
            if os.path.exists(src):
                for line in open(src, encoding="utf-8", errors="replace").read().splitlines():
                    try:
                        if at(line.split()[0]) <= self.now:
                            keep.append(line)
                    except (ValueError, IndexError):
                        pass
            put(f"{self.n}/daily_chain/tick_{day}.log", "\n".join(keep) + ("\n" if keep else ""))
        # the runner lanes, all alive (heartbeat 5 s old)
        shutil.copy(RLANES, self.P["LANES"])
        for lane in [x.strip() for x in open(RLANES) if x.strip() and not x.startswith("#")]:
            put(f"{T}/RUN/{lane}/runner.heartbeat", "")
            age(f"{T}/RUN/{lane}/runner.heartbeat", self.now, 5)
            for w in ("IN", "RUN", "WAIT", "DONE"):
                os.makedirs(f"{T}/RUN/{lane}/{w}", exist_ok=True)

    def built_day(self):
        """Day D as the 6 Dec day really was once built: real files, renamed to D when D is not 6 Dec."""
        D, n = self.D, self.n

        def cp(src, dst):
            text = open(src, encoding="utf-8", errors="replace").read().replace(D6, D)
            put(dst, text)
        cp(f"{RL}/daily_go_v3/GO_{D6}.txt", f"{n}/daily_go_v3/GO_{D}.txt")
        cp(f"{RL}/build_day_v1/{D6}/LOG.txt", f"{n}/build_day_v1/{D}/LOG.txt")
        cp(f"{RL}/build_day_v1/{D6}/STATE.json", f"{n}/build_day_v1/{D}/STATE.json")
        cp(f"{RL}/built/BUILT_{D6}.ok", f"{n}/built/BUILT_{D}.ok")
        cp(f"{RL}/holes/FILED_{D6}.txt", f"{n}/holes/FILED_{D}.txt")
        cp(f"{RWL}/news/swap_{SWAP6}/JOB{SWAP6}.log", f"{self.T}/WL/news/swap_{SWAP6}/JOB{SWAP6}.log")
        put(f"{self.T}/FEED/day={D}/SEALED_{D}23.ok", "")
        put(f"{n}/hl/RESULT_{D}.tsv", "J20274598 rc 0 2026-12-17T01:30:32Z BUILT\n")      # the real 16 Dec line's form
        for part in ("X1.HLFLOWX", "X1.HLLIQX", "X1.HLPOSM", "X1.HLPOSX", "X1.HLPX"):    # B6: the HL copy is in lab_days
            put(f"{self.T}/LABDAYS/day={D}/{part}/index.json", "{}")
        age(f"{n}/build_day_v1/{D}/LOG.txt", self.now, 6 * 3600)
        return self

    def building_day(self, log_age_s=600, job=None):
        """Day D started (go marker, state LOG.txt, STATE final ""), not built yet; job = (lane, where) of its supervisor."""
        self.built_day()
        for p in (f"{self.n}/built/BUILT_{self.D}.ok", f"{self.n}/holes/FILED_{self.D}.txt"):
            os.remove(p)
        s = json.load(open(f"{self.n}/build_day_v1/{self.D}/STATE.json"))
        s["final"] = ""
        put(f"{self.n}/build_day_v1/{self.D}/STATE.json", json.dumps(s))
        age(f"{self.n}/build_day_v1/{self.D}/LOG.txt", self.now, log_age_s)
        if job:
            put(f"{self.T}/RUN/{job[0]}/{job[1]}/20279999_judge_LAYERS_build_day_{self.D}.job.sh", "#!/bin/bash\n")
        return self

    def keeper(self, *args, defs=None):
        env = dict({k: v for k, v in os.environ.items() if k not in ("PROC_DEFS",)},
                   PROC_NOW=self.now.strftime("%Y-%m-%dT%H:%M:%SZ"), PROC_OPS=f"{self.T}/ops",
                   PROC_INBOX=f"{self.T}/fake_inbox.py", PROC_PATHS_BAKER=f"{self.T}/paths.json")
        if not defs:                                  # Baker's procedures only: another seat's never runs in this drill
            defs = f"{self.T}/defs_baker"
            if not os.path.exists(f"{defs}/baker.toml"):
                os.makedirs(defs, exist_ok=True)
                shutil.copy(os.path.join(SRC, "procedures", "baker.toml"), f"{defs}/baker.toml")
        env["PROC_DEFS"] = defs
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

    def cases(self):
        p = f"{self.T}/inbox.jsonl"
        return [json.loads(x) for x in open(p).read().splitlines()] if os.path.exists(p) else []

    def called(self, what, wait=6, calls=1):
        """What a fake wrote down when it was called: one line per call. It waits until so many lines are whole. 24 Dec 2026: on a busy
        computer the file was there and still empty, or the second call came a moment later, and a good night counted as a bad one."""
        p, got = f"{self.T}/called_{what}", []
        for _ in range(wait * 10):
            if os.path.exists(p):
                with open(p) as fh:
                    got = [x[:-1] for x in fh.read().splitlines(keepends=True) if x.endswith("\n")]
                if len(got) >= calls:
                    break
            time.sleep(0.1)
        return got

    def asides(self):
        return sorted(os.path.basename(p) for p in glob.glob(f"{self.n}/*/*.aside_*"))

    def done(self):
        shutil.rmtree(self.T, ignore_errors=True)


def check(case, name, cond, seen):
    RESULTS.append((case, name, bool(cond), str(seen)[:300]))


def fixes(w):
    return [x[4] for x in w.log() if x[4].startswith("FIX")]


def nothing_is_locked(case):
    """The administrator of a machine may open every file, so a case about a file that nobody may open means nothing there."""
    if os.geteuid():
        return False
    print(f"left out: {case}: this runs as the administrator, and for them no file is locked")
    return True


# ---------------------------------------------------------------- the cases
def c01_healthy():
    """6 Dec as it really was at 7 Dec 09:30Z: built, swap clean, holes, hl and intel done, runners up. Nothing to do."""
    w = World("2026-12-07T09:31:00Z", "healthy").built_day()
    w.keeper("run", "baker", "P1")
    w.keeper("run", "baker", "P2")
    bad = [x for x in w.log() if x[4] not in ("ok", "not yet")]
    check("C01 healthy day", "every check ok, no fix, no case", not bad and not w.cases(), bad or w.cases())
    check("C01 healthy day", "12 checks ran", len(w.log()) == 12, len(w.log()))
    check("C01 healthy day", "nothing set aside", not w.asides(), w.asides())
    w.done()


def c02_real_7dec_night():
    """The real 7 Dec failure, at 8 Dec 03:25Z: runners dead since 17:25Z, the tick silent since 00:12Z (its 8 Dec log cut
    there), no go marker for 7 Dec, nothing in any lane."""
    w = World("2026-12-08T03:25:00Z", "7dec")
    for hb in glob.glob(f"{w.T}/RUN/*/runner.heartbeat"):
        age(hb, w.now, 10 * 3600)
    put(f"{w.T}/FEED/day={w.D}/SEALED_{w.D}23.ok", "")        # the real seal of 7 Dec hour 23 came at 00:10Z
    w.P["RK_LABEL"] = "com.volat.drill_absent_label"
    put(f"{w.T}/paths.json", json.dumps(w.P))
    w.keeper("run", "baker", "P1")
    check("C02 real 7 Dec night", "W1 says TICK_SILENT", w.results("W1")[:1] == ["TICK_SILENT"], w.results("W1"))
    check("C02 real 7 Dec night", "W2 says RUNNERS_DOWN", w.results("W2")[:1] == ["RUNNERS_DOWN"], w.results("W2"))
    check("C02 real 7 Dec night", "W4 waits: W1's fix has the tick running (11 Dec: a running tick is not a stalled day)", w.results("W4")[:1] == ["ok"], w.results("W4"))
    check("C02 real 7 Dec night", "the build's tick was started", w.called("tick"), w.called("tick"))
    check("C02 real 7 Dec night", "runner keeper not loaded -> a case to baker",
          any(c[1:4] == ["keeper", "baker", f"investigate: RUNNERS_DOWN (day {w.D})"] for c in w.cases()), w.cases())
    check("C02 real 7 Dec night", "no case for the tick or the day (their fix is running)",
          not any("TICK_SILENT" in c[3] or "DAY_STALLED" in c[3] for c in w.cases()), w.cases())
    w.done()


def c03_day_failed():
    """A day whose supervisor ended FAIL (as 27-29 Nov, 'FAIL go8'): restart = set aside the state AND the go (NB20)."""
    w = World("2026-12-07T06:30:00Z", "failed").building_day(log_age_s=3600)
    s = json.load(open(f"{w.n}/build_day_v1/{w.D}/STATE.json"))
    s["final"] = "FAIL go8"
    put(f"{w.n}/build_day_v1/{w.D}/STATE.json", json.dumps(s))
    w.keeper("run", "baker", "P2")
    a = w.asides()
    check("C03 day failed", "B3 says DAY_FAILED", w.results("B3")[:1] == ["DAY_FAILED"], w.results("B3"))
    check("C03 day failed", "restart_day done", any("restart_day done" in f for f in fixes(w)), fixes(w))
    check("C03 day failed", "state folder set aside", any(x.startswith(f"{w.D}.aside_BAKER_DAY_FAILED_") for x in a), a)
    check("C03 day failed", "go marker set aside too (NB20)",
          any(x.startswith(f"GO_{w.D}.txt.aside_BAKER_DAY_FAILED_") for x in a), a)
    check("C03 day failed", "no case (the fix ran)", not w.cases(), w.cases())
    w.done()


def c04_half_restart():
    """NB20: someone set the state aside by hand and left the go marker: the go is set aside too."""
    w = World("2026-12-07T07:25:00Z", "half").building_day()
    os.rename(f"{w.n}/build_day_v1/{w.D}", f"{w.n}/build_day_v1/{w.D}.aside_LAYERS_FAIL_go8_20261207T070000Z")
    w.keeper("run", "baker", "P1")
    check("C04 half restart", "go marker set aside", not os.path.exists(f"{w.n}/daily_go_v3/GO_{w.D}.txt")
          and any(x.startswith(f"GO_{w.D}.txt.aside_BAKER_") for x in w.asides()), w.asides())
    check("C04 half restart", "no case", not w.cases(), w.cases())
    w.done()


def c05_holes_missing():
    w = World("2026-12-07T09:30:00Z", "holes").built_day()
    os.remove(f"{w.n}/holes/FILED_{w.D}.txt")
    w.keeper("run", "baker", "P2")
    check("C05 holes missing", "B4 says HOLES_MISSING", w.results("B4")[:1] == ["HOLES_MISSING"], w.results("B4"))
    check("C05 holes missing", "the hole filer was called for the day", w.called("holes") == [f"--day {w.D}"],
          w.called("holes"))
    check("C05 holes missing", "no case", not w.cases(), w.cases())
    w.done()


def c06_roster_missing():
    w = World("2026-12-07T07:25:00Z", "roster").built_day()
    p = f"{w.n}/daily_chain/tick_20261207.log"
    text = open(p).read().replace("roster: DONE 20261207: both week rosters are there", "roster: WAIT 20261207: J20274307")
    put(p, text)
    w.keeper("run", "baker", "P1")
    check("C06 roster missing", "W3 says ROSTER_MISSING", w.results("W3")[:1] == ["ROSTER_MISSING"], w.results("W3"))
    check("C06 roster missing", "the build's tick was started", w.called("tick"), w.called("tick"))
    w.at("2026-12-07T01:25:00Z").keeper("run", "baker", "P1")
    check("C06 roster missing", "before 02:00Z the roster is not judged", w.results("W3")[-1:] == ["not yet"],
          w.results("W3"))
    w.done()


def c07_swap_not_clean():
    """The swap job log lacks FIRE LISTS SAME AS PLANNED: no known fix, one case; not again within 6 h."""
    w = World("2026-12-07T09:30:00Z", "swap").built_day()
    p = f"{w.T}/WL/news/swap_{SWAP6}/JOB{SWAP6}.log"
    put(p, open(p).read().replace("FIRE LISTS SAME AS PLANNED", "FIRE LISTS DIFFER"))
    w.keeper("run", "baker", "P2")
    check("C07 swap not clean", "B2 says SWAP_NOT_CLEAN", w.results("B2")[:1] == ["SWAP_NOT_CLEAN"], w.results("B2"))
    check("C07 swap not clean", "one case to baker with the evidence",
          len(w.cases()) == 1 and "FIRE LISTS SAME AS PLANNED" in w.cases()[0][-1], w.cases())
    w.at("2026-12-07T10:30:00Z").keeper("run", "baker", "P2")
    check("C07 swap not clean", "no second case within 6 h", len(w.cases()) == 1, len(w.cases()))
    w.at("2026-12-07T16:31:00Z").keeper("run", "baker", "P2")
    check("C07 swap not clean", "a new case after 6 h", len(w.cases()) == 2, len(w.cases()))
    w.done()


def c08_recorder_hour_23():
    w = World("2026-12-07T01:25:00Z", "rec").building_day(job=("Q_V2", "RUN"))
    os.remove(f"{w.T}/FEED/day={w.D}/SEALED_{w.D}23.ok")
    w.keeper("run", "baker", "P1")
    check("C08 recorder hour 23", "W6 says RECORDER_HOUR_23", w.results("W6")[:1] == ["RECORDER_HOUR_23"], w.results("W6"))
    check("C08 recorder hour 23", "a case to baker", any("RECORDER_HOUR_23" in c[3] for c in w.cases()), w.cases())
    w.done()


def c09_supervisor_running():
    """STATE says FAIL but the day's supervisor is in a lane: never restart under a running job; a case instead."""
    w = World("2026-12-07T06:30:00Z", "sup").building_day(job=("Q_V2", "RUN"))
    s = json.load(open(f"{w.n}/build_day_v1/{w.D}/STATE.json"))
    s["final"] = "FAIL go8"
    put(f"{w.n}/build_day_v1/{w.D}/STATE.json", json.dumps(s))
    w.keeper("run", "baker", "P2")
    check("C09 supervisor running", "restart refused", any("restart_day not done" in f for f in fixes(w)), fixes(w))
    check("C09 supervisor running", "nothing set aside", not w.asides(), w.asides())
    check("C09 supervisor running", "a case to baker", any("DAY_FAILED" in c[3] for c in w.cases()), w.cases())
    w.done()


def c10_fix_runs_out():
    """The hole filer runs but the hole list never comes: twice a day, then a case."""
    w = World("2026-12-07T09:30:00Z", "out").built_day()
    os.remove(f"{w.n}/holes/FILED_{w.D}.txt")
    for k, h in enumerate(("09:30", "10:30", "11:30")):
        w.at(f"2026-12-07T{h}:00Z").keeper("run", "baker", "P2")
        w.called("holes", calls=min(k + 1, 2))
    time.sleep(1)                                      # a third call, if there were one, would be here by now
    n = len(w.called("holes", calls=2))
    check("C10 fix runs out", "the fix ran twice, not three times", n == 2, n)
    check("C10 fix runs out", "then one case saying the fix ran out",
          len(w.cases()) == 1 and "ran 2 times today" in w.cases()[0][-1], w.cases())
    w.done()


def c11_stalled_supervisor_gone():
    """The go marker and a state are there, the state's LOG.txt is 4 h quiet and no job is in any lane: restart."""
    w = World("2026-12-07T05:25:00Z", "gone").building_day(log_age_s=4 * 3600)
    w.keeper("run", "baker", "P1")
    check("C11 supervisor gone", "W4 says DAY_STALLED", w.results("W4")[:1] == ["DAY_STALLED"], w.results("W4"))
    check("C11 supervisor gone", "restart: state and go set aside",
          sum(x.startswith((f"{w.D}.aside_BAKER_DAY_STALLED", f"GO_{w.D}.txt.aside_BAKER_DAY_STALLED")) for x in w.asides())
          == 2, w.asides())
    w.done()


def c12_building_fine():
    """The day is building (job in a lane, state 10 min old) at 07:30Z: nothing to do, P2 keeps waiting."""
    w = World("2026-12-07T07:31:00Z", "fine").building_day(job=("Q_V2", "RUN"))
    w.keeper("run", "baker", "P1")
    w.keeper("run", "baker", "P2")
    bad = [x for x in w.log() if x[4] not in ("ok", "not yet")]
    check("C12 building fine", "no failure, no fix, no case", not bad and not w.cases(), bad or w.cases())
    w.at("2026-12-07T10:31:00Z").keeper("run", "baker", "P2")
    check("C12 building fine", "after 10:00Z not built = DAY_LATE, a case", w.results("B1")[-1:] == ["DAY_LATE"]
          and any("DAY_LATE" in c[3] for c in w.cases()), (w.results("B1"), w.cases()))
    w.done()


def c13_clock():
    """tick: P1 once an hour from minute 25, P2 from 06:30Z at minute 30, until the day passes."""
    w = World("2026-12-07T07:31:00Z", "clock").built_day()
    runs = {}
    for t in ("05:31", "05:40", "06:31", "06:50", "07:31"):
        before = len(w.log())
        w.at(f"2026-12-07T{t}:00Z").keeper("tick")
        runs[t] = sorted({x[2] for x in w.log()[before:]} - {"P9"})   # P9 runs every minute (its lines once an hour)
    want = {"05:31": ["P1"], "05:40": [], "06:31": ["P1", "P2"], "06:50": [], "07:31": ["P1"]}
    check("C13 clock", "P1 hourly, P2 from 06:30Z until passed", runs == want, runs)
    w.done()


def c14_broken_check():
    """A check that breaks is a case (CHECK_BROKE), never a stop of the keeper."""
    w = World("2026-12-07T09:30:00Z", "broke").built_day()
    defs = f"{w.T}/defs"
    put(f"{defs}/baker.toml", 'seat = "baker"\n[[procedure]]\nid = "PX"\nname = "drill"\nevery = "hour"\nchecks = ["W9", "W1"]\n')
    w.keeper("run", "baker", "PX", defs=defs)
    check("C14 broken check", "CHECK_BROKE logged and the next check still ran",
          w.results("W9")[:1] == ["CHECK_BROKE"] and w.results("W1")[:1] == ["ok"], (w.results("W9"), w.results("W1")))
    check("C14 broken check", "a case to baker", any("CHECK_BROKE" in c[3] for c in w.cases()), w.cases())
    w.done()


def c15_adopt():
    """P5: a proposal becomes a playbook row only through the gate (on a copy of the playbook; the real one is not touched)."""
    if os.environ.get("PROC_DRILL_INNER"):
        return                                        # the drill run by adopt itself: no adoption inside it
    T = tempfile.mkdtemp(prefix="proc_drill_adopt_")
    shutil.copytree(os.path.join(SRC, "procedures"), f"{T}/defs")
    env = dict(os.environ, PROC_DEFS=f"{T}/defs", PROC_OPS=f"{T}/ops", PROC_INBOX=f"{T}/none.py", PROC_DRILL_INNER="1")

    def adopt(name, failure, action):
        p = f"{T}/{name}.toml"
        put(p, f'failure = "{failure}"\naction = "{action}"\nmax_per_day = 2\nevidence = "drill"\ndrill = "drill"\n')
        r = subprocess.run([sys.executable, "-B", os.path.join(SRC, "proc_keeper.py"), "adopt", "baker", p], env=env,
                           capture_output=True, text=True, timeout=900)
        return r.returncode, r.stdout
    rows0 = open(f"{T}/defs/baker.toml").read().count("[[fix]]")
    rc, out = adopt("a", "HL_OR_INTEL_MISSING", "rm_rf_everything")
    check("C15 adopt", "an action that is not a known fix is refused", rc == 3 and "not one of baker's fixes" in out, out)
    rc, out = adopt("b", "DAY_FAILED", "run_tick_once")
    check("C15 adopt", "a failure that already has a row is refused", rc == 3 and "already has a playbook row" in out, out)
    rc, out = adopt("c", "BRAND_NEW_" + "FAILURE", "run_tick_once")   # built here so this file never names it
    check("C15 adopt", "a failure no drill case names is refused", rc == 3 and "no case in" in out, out)
    rc, out = adopt("d", "SWAP_NOT_CLEAN", "run_tick_once")
    check("C15 adopt", "a row that breaks a drill case is refused (C07 wants a case for SWAP_NOT_CLEAN)",
          rc == 3 and "the drill fails with the row added" in out and "C07" in out, out)
    check("C15 adopt", "refused proposals leave the playbook as it was",
          open(f"{T}/defs/baker.toml").read().count("[[fix]]") == rows0, rows0)
    rc, out = adopt("e", "HL_OR_INTEL_MISSING", "run_tick_once")
    text = open(f"{T}/defs/baker.toml").read()
    check("C15 adopt", "a good proposal is adopted: one row added, a twin kept, the proposal marked",
          rc == 0 and text.count("[[fix]]") == rows0 + 1 and 'failure = "HL_OR_INTEL_MISSING"' in text
          and glob.glob(f"{T}/defs/baker.toml.pre_PROC_*") and os.path.exists(f"{T}/e.toml.ADOPTED.txt"), out)
    shutil.rmtree(T, ignore_errors=True)


def c16_leftovers():
    """G1: a set-aside state 20 days old and an old fix log go to Tidy as one ask; a fresh aside does not."""
    w = World("2026-12-13T06:46:00Z", "g1").built_day()          # a Sunday
    os.makedirs(f"{w.n}/build_day_v1/20261120.aside_BAKER_DAY_FAILED_20261121T031200Z")
    os.makedirs(f"{w.n}/build_day_v1/20261210.aside_BAKER_DAY_FAILED_20261211T031200Z")
    put(f"{w.T}/ops/fix_logs/tick_20261101T022500Z.log", "old\n")
    age(f"{w.T}/ops/fix_logs/tick_20261101T022500Z.log", w.now, 40 * 86400)
    w.keeper("tick")
    c = [x for x in w.cases() if x[1:3] == ["keeper", "tidy"]]
    check("C16 leftovers", "G1 runs on Sunday at 06:45Z and asks Tidy once", len(c) == 1, w.cases())
    check("C16 leftovers", "the ask names the old aside and the old fix log, not the fresh aside",
          c and "20261120.aside_BAKER" in c[0][-1] and "tick_20261101" in c[0][-1] and "20261210.aside" not in c[0][-1], c)
    check("C16 leftovers", "nothing deleted", os.path.isdir(f"{w.n}/build_day_v1/20261120.aside_BAKER_DAY_FAILED_20261121T031200Z"),
          w.asides())
    w.at("2026-12-14T06:46:00Z").keeper("tick")
    check("C16 leftovers", "not on a Monday", not [x for x in w.log() if x[2] == "G1" and x[0].startswith("2026-12-14")],
          [x[:5] for x in w.log() if x[2] == "G1"])
    w.done()


def c29_restarted_swap_gate():
    """9 Dec 2026 (request ops/baker/requests/b2_swap_gate): a restarted day runs no swap step and names the first try's swap
    log as "the swap gate <path>" on LOG.txt line 1 (real 20261208). A clean gate is ok, never SWAP_NOT_CLEAN; an unclean gate
    or a state with neither a swap line nor a gate is SWAP_NOT_CLEAN."""
    for label, gate, clean, want in (("clean gate", True, True, "ok"), ("unclean gate", True, False, "SWAP_NOT_CLEAN"),
                                     ("no gate", False, True, "SWAP_NOT_CLEAN")):
        w = World("2026-12-07T09:30:00Z", "gate" + label.split()[0]).built_day()
        lp = f"{w.n}/build_day_v1/{w.D}/LOG.txt"
        ls = [x for x in open(lp, encoding="utf-8").read().splitlines() if not re.search(r"swap J\d+ (OK|FILED)", x)]
        if gate:
            ls[0] += (f"; the swap gate ${{DATA_DRIVE}}/judge_scratch/work_LAYERS/news/swap_{SWAP6}/JOB{SWAP6}.log; PIN lab3/x.py"
                      " a -> b (read at filing; the template pinned the old)")
        put(lp, "\n".join(ls) + "\n")
        age(lp, w.now, 6 * 3600)
        if not clean:
            p = f"{w.T}/WL/news/swap_{SWAP6}/JOB{SWAP6}.log"
            put(p, open(p).read().replace("READERS SAME AS PLANNED", "READERS DIFFER"))
        w.keeper("run", "baker", "P2")
        got = w.results("B2")[:1]
        check("C29 restarted swap gate", f"{label}: B2 {want}", got == [want], (got, [x[5] for x in w.log() if x[3] == "B2"][-1:]))
        if want == "ok":
            ev = [x[5] for x in w.log() if x[3] == "B2"][-1:]
            check("C29 restarted swap gate", f"{label}: the line names J{SWAP6} found by the gate, and no case",
                  bool(ev) and f"swap J{SWAP6} (found by the swap gate on LOG.txt line 1)" in ev[0] and not w.cases(), (ev, w.cases()))
        w.done()


def c17_cannot_read():
    """A swap log the keeper may not read is CANNOT_READ (a case), never SWAP_NOT_CLEAN (a false alarm)."""
    if nothing_is_locked("C17 cannot read"):
        return
    w = World("2026-12-07T09:30:00Z", "perm").built_day()
    p = f"{w.T}/WL/news/swap_{SWAP6}/JOB{SWAP6}.log"
    os.chmod(p, 0)
    w.keeper("run", "baker", "P2")
    os.chmod(p, 0o644)
    check("C17 cannot read", "B2 says CANNOT_READ, not SWAP_NOT_CLEAN", w.results("B2")[:1] == ["CANNOT_READ"], w.results("B2"))
    check("C17 cannot read", "a case to baker", any("CANNOT_READ" in c[3] for c in w.cases()), w.cases())
    w.done()


def c18_tick_held():
    """A tick still running past the limit is TICK_HELD: the tick is not started again; a case at once with pid and age."""
    w = World("2026-12-08T03:25:00Z", "held")
    put(f"{w.T}/FEED/day={w.D}/SEALED_{w.D}23.ok", "")
    w.P["TICK_HELD_S"] = 0
    put(f"{w.T}/paths.json", json.dumps(w.P))
    name = os.path.basename(w.P["TICK"])
    p = subprocess.Popen(["/bin/bash", "-c", f"exec -a {name} /bin/sleep 60"])
    try:
        time.sleep(1.2)
        w.keeper("run", "baker", "P1")
    finally:
        p.kill()
        p.wait()
    check("C18 tick held", "W1 says TICK_HELD", w.results("W1")[:1] == ["TICK_HELD"], w.results("W1"))
    check("C18 tick held", "the case names the tick's pid", any("TICK_HELD" in c[3] and f"pid {p.pid}" in c[-1] for c in w.cases()),
          w.cases())
    check("C18 tick held", "the tick is not started again", not w.called("tick", wait=1), w.called("tick", wait=1))
    w.done()


def c19_feed_unreadable():
    """W6 on a folder this process may not look into is CANNOT_READ, never RECORDER_HOUR_23."""
    if nothing_is_locked("C19 feed unreadable"):
        return
    w = World("2026-12-07T01:25:00Z", "feedperm").building_day(job=("Q_V2", "RUN"))
    d = f"{w.T}/FEED/day={w.D}"
    os.chmod(d, 0)
    try:
        w.keeper("run", "baker", "P1")
    finally:
        os.chmod(d, 0o755)
    check("C19 feed unreadable", "W6 says CANNOT_READ", w.results("W6")[:1] == ["CANNOT_READ"], w.results("W6"))
    w.done()


REPAIRS = os.path.join(HERE, "drill_data", "baker", "repairs_seed_20261208.toml")   # Baker's real list as seeded 8 Dec 08:44Z,
# frozen 9 Dec 2026 (TESTLAB): the drill read the live ops/baker/repairs.toml, Baker moved item 2 to held and added item 6 at 13:11Z
# and 14:20Z 8 Dec, and C15, C22, C23 and C24 failed from then on (so no proposal of Baker's could be adopted)


def repairs_world(now, label, edit=None):
    """A world whose repair list is a copy of Baker's real one, with every evidence path made to exist in the copy unless
    the edit says otherwise; edit(text) -> text changes the copy."""
    w = World(now, label)
    text = open(REPAIRS).read()
    for p in re.findall(r'^evidence = "(.+)"$', text, re.M):
        q = f"{w.T}/ev/{p.lstrip('/')}"
        put(q, "")
        text = text.replace(f'evidence = "{p}"', f'evidence = "{q}"')
    put(w.P["REPAIRS"], edit(text) if edit else text)
    return w


def c20_repairs_real():
    """P6 on Baker's real list the day it was written: all five checks pass; P6 runs once at 10:15Z, not before, not twice."""
    w = repairs_world("2026-12-08T10:14:00Z", "rep")
    w.keeper("tick")
    check("C20 repairs real list", "P6 not before 10:15Z", not w.results("R1"), w.results("R1"))
    w.at("2026-12-08T10:15:30Z").keeper("tick")
    w.at("2026-12-08T10:16:30Z").keeper("tick")
    check("C20 repairs real list", "P6 runs once at 10:15Z", w.results("R1") == ["ok"], w.results("R1"))
    check("C20 repairs real list", "R2-R5 pass", [w.results(i) for i in ("R2", "R3", "R4", "R5")] == [["ok"]] * 4,
          [w.results(i) for i in ("R2", "R3", "R4", "R5")])
    w.done()


def c21_repairs_two_at_work():
    """Two items at work at once is REPAIR_TOO_MANY, a case."""
    w = repairs_world("2026-12-08T10:15:00Z", "rep2", lambda t: t.replace('step = "queued"', 'step = "plan"\nevidence = "/dev/null"', 1))
    w.keeper("run", "baker", "P6")
    check("C21 two at work", "R2 says REPAIR_TOO_MANY", w.results("R2")[:1] == ["REPAIR_TOO_MANY"], w.results("R2"))
    check("C21 two at work", "a case to baker", any("REPAIR_TOO_MANY" in c[3] for c in w.cases()), w.cases())
    w.done()


def c22_repairs_no_evidence():
    """A step whose file is gone is REPAIR_NO_EVIDENCE, naming the item."""
    w = repairs_world("2026-12-08T10:15:00Z", "rep3")
    for p in glob.glob(f"{w.T}/ev/**/COMPARE_ALL.txt", recursive=True):
        os.remove(p)
    w.keeper("run", "baker", "P6")
    check("C22 no evidence", "R3 says REPAIR_NO_EVIDENCE for item 2", w.results("R3")[:1] == ["REPAIR_NO_EVIDENCE"]
          and any("REPAIR_NO_EVIDENCE" in c[3] for c in w.cases()), w.results("R3"))
    w.done()


def c23_repairs_stalled_and_held():
    """Baker's real list left untouched: on 10 Dec the item at work (2, last step 6 Dec) is stalled; on 13 Dec items 1 and 4
    have waited over 7 days."""
    w = repairs_world("2026-12-09T10:15:00Z", "rep4")
    w.keeper("run", "baker", "P6")
    check("C23 stalled and held", "9 Dec: not stalled yet (2.8 days)", w.results("R4") == ["ok"], w.results("R4"))
    w.at("2026-12-10T10:15:00Z").keeper("run", "baker", "P6")
    check("C23 stalled and held", "10 Dec: R4 says REPAIR_STALLED for item 2", w.results("R4")[-1:] == ["REPAIR_STALLED"]
          and any("REPAIR_STALLED" in c[3] and "ZEC positions" in c[-1] for c in w.cases()), w.cases())
    check("C23 stalled and held", "10 Dec: no held item too long yet", w.results("R5")[-1:] == ["ok"], w.results("R5"))
    w.at("2026-12-13T10:15:00Z").keeper("run", "baker", "P6")
    check("C23 stalled and held", "13 Dec: R5 names items 1 and 4", w.results("R5")[-1:] == ["REPAIR_HELD_LONG"]
          and any("REPAIR_HELD_LONG" in c[3] and "HL book" in c[-1] and "SOL book" in c[-1] for c in w.cases()), w.cases())
    w.done()


def c24_repairs_broken():
    """A list with a step that is not one of the steps is REPAIRS_BROKEN; R2-R5 do not judge a broken list."""
    w = repairs_world("2026-12-08T10:15:00Z", "rep5", lambda t: t.replace('step = "compared"', 'step = "almost done"'))
    w.keeper("run", "baker", "P6")
    check("C24 broken list", "R1 says REPAIRS_BROKEN naming the step", w.results("R1")[:1] == ["REPAIRS_BROKEN"]
          and any("almost done" in c[-1] for c in w.cases()), w.cases())
    check("C24 broken list", "R2-R5 skip", all(not w.results(i) or w.results(i)[0] == "not yet" for i in ("R2", "R3", "R4", "R5")),
          [w.results(i) for i in ("R2", "R3", "R4", "R5")])
    w.done()


def resume_world(label, log_age_s, job=None):
    """The 8 Dec 11:19Z picture: the day's state ends with the supervisor's "RESUME LATER" line, the day not built."""
    w = World("2026-12-08T11:40:00Z", label).building_day(log_age_s=0, job=job)
    p = f"{w.n}/build_day_v1/{w.D}/LOG.txt"
    put(p, open(p).read() + f"2026-12-08T11:19:31Z BUILD DAY V1 {w.D}: RESUME LATER (the job's own budget 13800 s): "
        f"l0=OK price=OK daily_filer=OK; waiting NOT BUILT {w.D}: 86 of 131 parts, missing BAND.BASE.A1\n")
    age(p, w.now, log_age_s)
    return w


def c25_resume_waiting():
    """Real 8 Dec 11:19-11:54Z: the supervisor stopped at its budget, none in a lane: the keeper runs the tick at once."""
    w = resume_world("resume", 11 * 60)
    w.keeper("run", "baker", "P9")
    check("C25 resume waiting", "W7 says RESUME_WAITING", w.results("W7")[:1] == ["RESUME_WAITING"], w.results("W7"))
    check("C25 resume waiting", "the build's tick was started", w.called("tick"), w.called("tick"))
    check("C25 resume waiting", "no case (its fix is running)", not w.cases(), w.cases())
    w.done()


def c26_resume_not_needed():
    """The same line but a supervisor is in a lane, or the line is 2 min old: nothing is run."""
    for label, age_s, job in (("resq", 11 * 60, ("Q_V2", "IN")), ("resfresh", 120, None)):
        w = resume_world(label, age_s, job)
        w.keeper("run", "baker", "P9")
        check("C26 resume not needed", f"{label}: W7 ok", w.results("W7")[:1] == ["ok"], w.results("W7"))
        check("C26 resume not needed", f"{label}: the tick not started", not w.called("tick", wait=2), w.called("tick", wait=1))
        w.done()


def c27_late_every_hour():
    """A late day goes to Baker every hour, with what the build waits on, until it is built ."""
    w = World("2026-12-07T10:31:00Z", "late").building_day(job=("Q_V2", "RUN"))
    w.keeper("run", "baker", "P2")
    w.at("2026-12-07T11:31:00Z").keeper("run", "baker", "P2")
    late = [c for c in w.cases() if "DAY_LATE" in c[3]]
    check("C27 late every hour", "two DAY_LATE cases an hour apart", len(late) == 2, w.cases())
    check("C27 late every hour", "the case says what the build waits on and asks Baker to make it move",
          bool(late) and "last state line" in late[-1][-1] and "is not an answer" in late[-1][-1], late[-1:])
    w.done()



def c28_hl_wait():
    """Real 8 Dec 12:30:58Z (Baker's request ops/baker/requests/b5_hl_wait): day 7 Dec built 11:54:27Z, its HL job running in
    Q_DL, intel waits until 13:24Z (tick lines 47-48): B5 says WAIT, no case. At 13:30Z, intel's own time past with no
    DONE: HL_OR_INTEL_MISSING. With no HL job in a lane: HL_OR_INTEL_MISSING at 12:30:58Z."""
    for label, job, clock, want in (("hlwait", True, None, "ok"), ("hlpast", True, "2026-12-08T13:30:00Z", "HL_OR_INTEL_MISSING"),
                                    ("hlgone", False, None, "HL_OR_INTEL_MISSING")):
        w = World("2026-12-08T12:30:58Z", label).built_day()
        age(f"{w.n}/built/BUILT_{w.D}.ok", w.now, 2191)          # built 11:54:27Z
        if job:
            put(f"{w.T}/RUN/Q_DL/RUN/20274347_judge_LAYERS_hl_{w.D}.job.sh", "#!/bin/bash\n")
        if clock:
            w.at(clock)
        w.keeper("run", "baker", "P2")
        got = w.results("B5")
        check("C28 hl wait", f"{label}: B5 {want}", got[-1:] == [want], got)
        if want == "ok":
            ev = [x[5] for x in w.log() if x[3] == "B5"][-1:]
            check("C28 hl wait", f"{label}: the line says WAIT and until 13:24Z, and no case",
                  bool(ev) and "hl WAIT, intel WAIT, until 2026-12-08T13:24Z" in ev[0] and not w.cases(), (ev, w.cases()))
        w.done()


def c30_tick_stopped():
    """Real 14 Dec (Baker's request tick_stop_line): the 13:12Z and 14:12Z ticks each wrote only "STOP .../file_build_day_v9.py
    moved" and exited 7. At 12:13Z W1 is ok; at 13:25Z TICK_STOPPED after one such tick, at 14:30Z with 2; a case to Baker at
    once naming the path, and the tick is not run again (it meets the same stop)."""
    for clock, want, n in (("2026-12-14T12:13:00Z", "ok", 0), ("2026-12-14T13:25:00Z", "TICK_STOPPED", 1), ("2026-12-14T14:30:00Z", "TICK_STOPPED", 2)):
        w = World(clock, "stopped")
        w.keeper("run", "baker", "P1")
        got = w.results("W1")
        check("C30 tick stopped", f"{clock[11:16]}Z: W1 {want}", got[:1] == [want], got)
        if want == "ok":
            ev = [x[5] for x in w.log() if x[3] == "W1"][-1:]
            check("C30 tick stopped", "12:13Z: the newest tick run is 12:12Z, stopped_ticks 0", bool(ev) and "2026-12-14T12:12Z, stopped_ticks 0" in ev[0], ev)
        else:
            cs = [c for c in w.cases() if "TICK_STOPPED" in c[3]]
            check("C30 tick stopped", f"{clock[11:16]}Z: a case naming file_build_day_v9.py and {n} tick(s)",
                  bool(cs) and "file_build_day_v9.py moved" in cs[0][-1] and f"{n} tick(s) in a row" in cs[0][-1] and "tick_20261214.log:10" in cs[0][-1], w.cases())
            check("C30 tick stopped", f"{clock[11:16]}Z: the tick is not run again", not w.called("tick", wait=1), w.called("tick", wait=1))
        w.done()
    w = World("2026-12-14T13:25:00Z", "stepstop")
    p = f"{w.n}/daily_chain/tick_20261214.log"
    put(p, open(p).read().replace("STOP /Users", "STOP roster: x moved /Users"))
    w.keeper("run", "baker", "P1")
    check("C30 tick stopped", "a run whose only line is a step stop (STOP roster: ...) is not TICK_STOPPED", w.results("W1")[:1] == ["ok"], w.results("W1"))
    w.done()
    w = World("2026-12-14T12:13:00Z", "stopinrun")
    p = f"{w.n}/daily_chain/tick_20261214.log"
    put(p, open(p).read() + "2026-12-14T12:12:47Z STOP /x/y.py moved\n")
    w.keeper("run", "baker", "P1")
    check("C30 tick stopped", "a STOP / line at the end of a run that did its steps is one run, not a stopped tick", w.results("W1")[:1] == ["ok"], w.results("W1"))
    w.done()


def c31_hl_copy():
    """17 Dec 2026 (Baker): the HL copy into lab_days was by hand (16 Dec: J20274602). Day built, HL day BUILT, X1.HLPX missing
    from lab_days, no copy job: B6 HL_COPY_MISSING and the filer runs for D. HL day not BUILT, or a copy job in a lane: no fix."""
    w = World("2026-12-07T09:30:00Z", "hlcopy").built_day()
    os.remove(f"{w.T}/LABDAYS/day={w.D}/X1.HLPX/index.json")
    w.keeper("run", "baker", "P2")
    check("C31 hl copy", "B6 says HL_COPY_MISSING", w.results("B6")[:1] == ["HL_COPY_MISSING"], w.results("B6"))
    check("C31 hl copy", "the HL copy filer was called for the day", w.called("hlcopy") == [f"--day {w.D}"], w.called("hlcopy"))
    check("C31 hl copy", "no case", not w.cases(), w.cases())
    w.done()
    for label, plant in (("hlnotbuilt", "wait"), ("hlinlane", "lane")):
        w = World("2026-12-07T09:30:00Z", label).built_day()
        os.remove(f"{w.T}/LABDAYS/day={w.D}/X1.HLPX/index.json")
        if plant == "wait":
            put(f"{w.n}/hl/RESULT_{w.D}.tsv", "J1 rc 3 2026-12-07T01:00:00Z WAIT\n")
        else:
            put(f"{w.T}/RUN/Q_FAST/RUN/20274602_judge_BAKER_hlcopy_{w.D}.job.sh", "#!/bin/bash\n")
        w.keeper("run", "baker", "P2")
        check("C31 hl copy", f"{label}: B6 is not a failure and the filer is not called",
              "HL_COPY_MISSING" not in w.results("B6") and not w.called("hlcopy", wait=1), (w.results("B6"), w.called("hlcopy", wait=1)))
        w.done()


CASES = [c01_healthy, c02_real_7dec_night, c03_day_failed, c04_half_restart, c05_holes_missing, c06_roster_missing,
         c07_swap_not_clean, c08_recorder_hour_23, c09_supervisor_running, c10_fix_runs_out, c11_stalled_supervisor_gone,
         c12_building_fine, c13_clock, c14_broken_check, c15_adopt, c16_leftovers, c17_cannot_read, c18_tick_held, c19_feed_unreadable, c20_repairs_real,
         c21_repairs_two_at_work, c31_hl_copy, c22_repairs_no_evidence, c23_repairs_stalled_and_held, c24_repairs_broken,
         c25_resume_waiting, c26_resume_not_needed, c27_late_every_hour, c28_hl_wait, c29_restarted_swap_gate, c30_tick_stopped]

MUTANTS = [   # (file, old, new, what it breaks)
    ("seats/baker.py", 'hl = "DONE" if hw == "DONE" else "WAIT" if jobs or since_build else "MISSING"',
     'hl = "DONE" if hw == "DONE" else "WAIT"', "B5: HL is never missing (C28)"),
    ("seats/baker.py", 'intel = "WAIT" if c["t"].strftime("%Y-%m-%dT%H:%MZ") < until else "MISSING"', 'intel = "WAIT"',
     "B5: intel waits past its own time (C28)"),
    ("seats/baker.py", '    jobs = hl_jobs(c)\n', '    jobs = []\n', "B5: a running HL job is not seen (C28)"),
    ("seats/baker.py", "TICK_SILENT_MIN = 75", "TICK_SILENT_MIN = 100000", "the tick is never called silent"),
    ("seats/baker.py", "    for p in (c[\"state_dir\"], c[\"go\"]):", "    for p in (c[\"state_dir\"],):",
     "restart sets aside only the state (NB20)"),
    ("seats/baker.py", "    queued = supervisor_jobs(c)\n    if queued:", "    queued = []\n    if queued:",
     "restart under a running job"),
    ("seats/baker.py", '("READERS SAME AS PLANNED", "FIRE LISTS SAME AS PLANNED", "== END rc=0")', '("== END rc=0",)',
     "swap judged on its exit code only"),
    ("seats/baker.py", '        if gm and gm.group(1) == gm.group(2):\n', '        if False:\n',
     "a restarted day's swap gate never read (C29)"),
    ("proc_keeper.py", "CASE_EVERY = 6 * 3600", "CASE_EVERY = 0", "a case every run"),
    ("proc_keeper.py", "if fx and n < fx.get(\"max_per_day\", 2):", "if fx:", "a fix without a daily limit"),
    ("seats/baker.py", "        if age > HEARTBEAT_S:", "        if age > 1e12:", "dead runners never seen"),
    ("seats/baker.py", "    if c[\"t\"].hour < LATE_HOUR:\n", "    if True:\n", "a day never late"),
    ("proc_keeper.py", "    if r.returncode:\n        fails =", "    if False:\n        fails =", "adopt without its drill"),
    ("seats/baker.py", ").days >= ASIDE_DAYS:", ").days >= 0:", "a fresh aside called a leftover"),
    ("seats/baker.py", "    held = held_ticks(c)\n", "    held = []\n", "a held tick run again instead of a case"),
    ("seats/baker.py", "    if len(on) > 1:", "    if len(on) > 2:", "two repairs at work let through"),
    ("seats/baker.py", "ACTIVE and days_since(c, x) > REPAIR_STALL_DAYS]", "ACTIVE and days_since(c, x) > 99]",
     "a stalled repair never named"),
    ("seats/baker.py", "                if not present(x[\"evidence\"]):", "                if False:", "a missing step file not seen"),
    ("seats/baker.py", "        if x.get(\"step\") not in STEPS:", "        if False:", "an unknown step accepted"),
    ("seats/baker.py", "    except PermissionError as e:\n        return bad(\"CANNOT_READ\", f\"{p}: {e} (this process may not look there",
     "    except ValueError as e:\n        return bad(\"CANNOT_READ\", f\"{p}: {e} (this process may not look there",
     "an unreadable seal called missing"),
    ("seats/baker.py", "    if age_min < RESUME_WAIT_MIN:", "    if age_min < 100000:", "a build waiting for the tick never resumed"),
    ("seats/baker.py", "    if \"RESUME LATER\" not in last:", "    if \"RESUME LATER\" in last:", "resume asked on the wrong line"),
    ("seats/baker.py", "    if supervisor_jobs(c):\n        return ok(f\"{c['D']}: its supervisor is in a lane\")",
     "    if False:\n        return ok(f\"{c['D']}: its supervisor is in a lane\")", "a tick run under a supervisor in a lane"),
    ("seats/baker.py", "    r[\"repeat_s\"] = 3600", "    r[\"repeat_s\"] = 6 * 3600", "a late day asked only every 6 h"),
    ("seats/baker.py", 'all(x[1].startswith("STOP /") for x in run)', 'all(x[1].startswith("STOP") for x in run)', "a step stop counted as a stopped tick (C30)"),
    ("seats/baker.py", 'if not (" rc 0 " in f" {last} " and last.endswith("BUILT")):', "if False:", "B6: a copy filed before the HL day is BUILT (C31)"),
    ("seats/baker.py", '    if jobs:\n        return {"skip": True, "evidence": f"HL copy job in a lane', '    if False:\n        return {"skip": True, "evidence": f"HL copy job in a lane', "B6: a copy filed twice (C31)"),
    ("seats/baker.py", "TICK_RUN_GAP_MIN = 30 ", "TICK_RUN_GAP_MIN = 0 ", "every tick line its own run (C30)"),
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
    out = [f"PROC DRILL (Baker) {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%dT%H:%M:%SZ}, keeper source {SRC}",
           "Each case: a temp copy of the build's folders seeded from " + ("the real 6 Dec build files and the real 7-8 Dec tick logs;" if REAL
                                                                           else "a made-up day (tools/proc/drill_data/baker/made_up_day);"),
           "one planted failure; the real keeper run with the clock set; fakes for the tick, the hole filer and the inbox.", ""]
    for case, name, good, seen in res:
        out.append(f"{'PASS' if good else 'FAIL'}  {case}: {name}" + ("" if good else f"   seen: {seen}"))
    npass = sum(r[2] for r in res)
    out.append(f"\n{npass} of {len(res)} checks pass, {time.time() - t0:.1f} s")
    ok = npass == len(res)
    if "--mutants" in argv and ok:
        out.append("\nMUTANTS (each breaks the keeper once; the drill must fail on each):")
        caught = 0

        def one(mut):           # 8 Dec 2026: 21 mutants one after another took over 15 min; 4 at a time (each run is small)
            f, old, new, what = mut
            m = tempfile.mkdtemp(prefix="proc_mutant_")
            shutil.copytree(HERE, f"{m}/proc", ignore=shutil.ignore_patterns("__pycache__"))
            p = f"{m}/proc/{f}"
            text = open(p).read()
            if text.count(old) != 1:
                shutil.rmtree(m)
                return False, f"  NOT APPLIED  {what} ({f}: text not found once)"
            put(p, text.replace(old, new))
            r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "proc_drill.py")], env=dict(os.environ,
                               PROC_SRC=f"{m}/proc", PROC_DRILL_NO_PROOF="1"), capture_output=True, text=True, timeout=600)
            fails = [x for x in r.stdout.splitlines() if x.startswith("FAIL")]
            shutil.rmtree(m)
            return bool(fails), f"  {'CAUGHT' if fails else 'MISSED'}  {what}: " + (fails[0][6:120] if fails else "every check passed")

        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            for got, line in ex.map(one, MUTANTS):
                caught += got
                out.append(line)
        out.append(f"{caught} of {len(MUTANTS)} mutants caught")
        ok = ok and caught == len(MUTANTS)
    text = "\n".join(out) + "\n"
    print(text)
    if not os.environ.get("PROC_DRILL_NO_PROOF"):
        p = os.path.join(LAB, "testlab", "proofs", f"PROC_DRILL_{datetime.datetime.now(datetime.timezone.utc):%Y%m%dT%H%M%SZ}.txt")
        put(p, text)
        print(f"proof: {p}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
