"""Baker's checks and known fixes for the procedure keeper (lab owner, 8 Dec 2026).

The meaning of each check and fix is docs/procedures/BAKER_PROCEDURES.md (P1 hourly watch, P2 day built, P4 known fixes).
Every check reads the build's own files: the tick logs, the go markers, the day states, the built markers, the hole lists,
the swap logs, the runner heartbeats and the recorder's hour seals. Formats read from the real files of 6-8 Dec 2026.

A check returns {"ok": True, "evidence": ...}, {"ok": False, "failure": NAME, "evidence": ...} or {"skip": True, ...} (not
its time yet). A fix returns (done, evidence). Fixes only set aside (rename, never delete) or run the build's own commands:
Baker's keeper may restart a day itself, through the build's own command (decision of 8 Dec 2026).
"""
import datetime
import glob
import json
import os
import re
import subprocess
import sys

FX = "${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics"
DEFAULT = {
    "LAY": f"{FX}/team/LAYERS",
    "RUN": "${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/orch1_20260817/runner",
    "WL": "${DATA_DRIVE}/judge_scratch/work_LAYERS",
    "FEED": "${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed",
    "LANES": "${HOME_DIR}/dev/AI_Trading_Team/ops/runner_keeper/LANES.txt",
    "PY": "/Library/Frameworks/Python.framework/Versions/3.11/bin/python3",
    "TICK": f"{FX}/team/LAYERS/tools/daily_chain_v1/daily_chain_tick_v2.sh",
    "HOLES": f"{FX}/team/LAYERS/tools/holes_v1/file_holes_v1.py",
    "RK_LABEL": "com.volat.runner_keeper",
    "TICK_HELD_S": 4500,
    "REPAIRS": "${HOME_DIR}/dev/AI_Trading_Team/ops/baker/repairs.toml",
    "LABDAYS": "${HOME_DIR}/volat_store/lab_days",
    "HLCOPY": "${HOME_DIR}/dev/AI_Trading_Team/ops/baker/tools/file_hl_copy_v1.py",
}
HL_PARTS = ("X1.HLFLOWX", "X1.HLLIQX", "X1.HLPOSM", "X1.HLPOSX", "X1.HLPX")
TICK_SILENT_MIN = 75
HEARTBEAT_S = 300
STALL_H = 3
LATE_HOUR = 10
RESTART_AFTER_HOUR = 3


def paths():
    p = dict(DEFAULT)
    f = os.environ.get("PROC_PATHS_BAKER")
    if f:
        p.update(json.load(open(f)))
    return p


def context(t):
    p = paths()
    d = (t - datetime.timedelta(days=1)).strftime("%Y%m%d")
    n = os.path.join(p["LAY"], "notes")
    return {"t": t, "D": d, "P": p, "today": t.strftime("%Y%m%d"),
            "tick_log": os.path.join(n, "daily_chain", f"tick_{t:%Y%m%d}.log"),
            "go": os.path.join(n, "daily_go_v3", f"GO_{d}.txt"),
            "state_dir": os.path.join(n, "build_day_v1", d),
            "built": os.path.join(n, "built", f"BUILT_{d}.ok"),
            "holes": os.path.join(n, "holes", f"FILED_{d}.txt")}


def ok(ev):
    return {"ok": True, "evidence": ev}


def bad(name, ev):
    return {"ok": False, "failure": name, "evidence": ev}


def lines(p):
    try:
        with open(p, encoding="utf-8", errors="replace") as fh:
            return fh.read().splitlines()
    except OSError:
        return []


def ts(line):
    try:
        return datetime.datetime.fromisoformat(line.split()[0].replace("Z", "+00:00"))
    except (ValueError, IndexError):
        return None


def tick_lines(c, days=2):
    """The tick's lines of today and the days before (newest last)."""
    out = []
    for k in range(days - 1, -1, -1):
        day = (c["t"] - datetime.timedelta(days=k)).strftime("%Y%m%d")
        out += lines(os.path.join(c["P"]["LAY"], "notes", "daily_chain", f"tick_{day}.log"))
    return out


def built(c):
    first = (lines(c["built"]) or [""])[0]
    m = re.search(r"(\d+) parts, every one with its index\.json", first)
    return m, first


def supervisor_jobs(c, where=("IN", "RUN", "WAIT")):
    out = []
    for w in where:
        out += glob.glob(os.path.join(c["P"]["RUN"], "Q_*", w, f"*build_day_{c['D']}*.job.sh"))
    return out


def state(c):
    try:
        return json.load(open(os.path.join(c["state_dir"], "STATE.json")))
    except (OSError, ValueError):
        return None


# ---------------------------------------------------------------- P1 hourly watch
def etime_s(x):
    """ps etime [[dd-]hh:]mm:ss -> seconds"""
    d, _, x = x.rpartition("-")
    p = [int(v) for v in x.split(":")]
    while len(p) < 3:
        p.insert(0, 0)
    return (int(d) if d else 0) * 86400 + p[0] * 3600 + p[1] * 60 + p[2]


def held_ticks(c):
    """Tick processes alive longer than TICK_HELD_S (Baker's request tick_hold_check, 8 Dec 08:32Z): [(pid, seconds, children)]."""
    r = subprocess.run(["ps", "-axo", "pid=,ppid=,etime=,command="], capture_output=True, text=True)
    rows = []
    for line in r.stdout.splitlines():
        x = line.split(None, 3)
        if len(x) == 4:
            rows.append((int(x[0]), int(x[1]), x[2], x[3]))
    name, out = os.path.basename(c["P"]["TICK"]), []
    for pid, ppid, et, cmd in rows:
        if name in cmd and "pgrep" not in cmd and etime_s(et) > float(c["P"]["TICK_HELD_S"]):
            kids = [f"{k[0]} {k[3][:120]}" for k in rows if k[1] == pid]
            out.append((pid, etime_s(et), kids))
    return out


TICK_RUN_GAP_MIN = 30      # lines of one tick run: no gap of this many minutes between two of them (ticks start hourly at :12)


def tick_stop_line(P, day):
    """Did the newest hourly tick stop at a fingerprint check (Baker's request tick_stop_line, 14 Dec 2026)? Reads
    LAY/notes/daily_chain/tick_<day>.log and the day before's. A tick run = lines in a row with no gap of TICK_RUN_GAP_MIN
    or more; a STOP-only run = every line's text starts "STOP /" (the step stops "STOP roster: ..." are not counted).
    Returns dict(state ok | TICK_STOPPED | NOT_CHECKED, tick_time, stop_path, stopped_ticks, where); raises ValueError for a
    day that is not a real date."""
    if not re.fullmatch(r"\d{8}", str(day)):
        raise ValueError(f"day {day!r} is not a date (YYYYMMDD)")
    try:
        d = datetime.datetime(int(day[:4]), int(day[4:6]), int(day[6:]))
    except ValueError:
        raise ValueError(f"day {day} is not a real date") from None
    dc = os.path.join(P["LAY"], "notes", "daily_chain")
    if not os.path.exists(os.path.join(dc, f"tick_{day}.log")):
        return dict(state="NOT_CHECKED", tick_time="", stop_path="", stopped_ticks=0, where=f"no tick_{day}.log: not checked")
    rows = []
    for g in ((d - datetime.timedelta(days=1)).strftime("%Y%m%d"), day):
        for i, ln in enumerate(lines(os.path.join(dc, f"tick_{g}.log")), 1):
            if ts(ln):
                rows.append((ts(ln), ln.split(None, 1)[1] if len(ln.split(None, 1)) > 1 else "", f"tick_{g}.log:{i}"))
    if not rows:
        return dict(state="NOT_CHECKED", tick_time="", stop_path="", stopped_ticks=0, where=f"no timed line in tick_{day}.log")
    runs, cur = [], [rows[0]]
    for a, b in zip(rows, rows[1:]):
        if (b[0] - a[0]).total_seconds() >= TICK_RUN_GAP_MIN * 60:
            runs.append(cur); cur = []
        cur.append(b)
    runs.append(cur)
    n = 0
    for run in reversed(runs):
        if not all(x[1].startswith("STOP /") for x in run):
            break
        n += 1
    new = runs[-1]
    out = dict(state="TICK_STOPPED" if n else "ok", tick_time=new[0][0].strftime("%Y-%m-%dT%H:%MZ"), stop_path="", stopped_ticks=n,
               where=new[-1][2])
    if n:
        out["stop_path"] = new[-1][1][len("STOP "):].rsplit(" moved", 1)[0].strip()
    return out


def w1_tick_alive(c):
    ls = [x for x in tick_lines(c) if ts(x)]
    last = ls[-1][:160] if ls else f"no tick line today or yesterday ({c['tick_log']})"
    age = (c["t"] - ts(ls[-1])).total_seconds() / 60 if ls else 1e9
    if age <= TICK_SILENT_MIN:
        s = tick_stop_line(c["P"], c["today"])
        if s["state"] == "TICK_STOPPED":   # no fix: run_tick_once and unstick_day meet the same stop; Baker sends the pin to TESTLAB
            return bad("TICK_STOPPED", f"the newest tick run ({s['tick_time']}) wrote only a fingerprint stop, {s['stopped_ticks']} tick(s) in a row: "
                       f"STOP {s['stop_path']} moved ({s['where']}); nothing builds until the pin and the file agree")
        return ok(f"last tick line {age:.0f} min old; newest tick run {s['tick_time'] or '-'}, stopped_ticks 0")
    held = held_ticks(c)
    if held:                           # a tick still running: running it again does nothing; Baker gets where it waits
        pid, s, kids = held[0]
        return bad("TICK_HELD", f"a tick (pid {pid}) has run for {s / 60:.0f} min; last line: {last}; it waits on: "
                   + ("; ".join(kids) if kids else "no child process"))
    return bad("TICK_SILENT", f"last tick line {age:.0f} min old: {last}" if ls else last)


def w2_runners(c):
    if os.path.exists(os.path.join(c["P"]["RUN"], "stop.ALL")):
        return ok("stop.ALL: every lane held on purpose")
    lanes = [x.strip() for x in lines(c["P"]["LANES"]) if x.strip() and not x.startswith("#")]
    down = []
    for lane in lanes:
        q = os.path.join(c["P"]["RUN"], lane)
        if os.path.exists(os.path.join(q, "runner.stop")) or os.path.exists(os.path.join(q, "keeper.hold")):
            continue
        try:
            age = c["t"].timestamp() - os.path.getmtime(os.path.join(q, "runner.heartbeat"))
        except OSError:
            age = 1e9
        if age > HEARTBEAT_S:
            down.append(lane)
    if down:
        return bad("RUNNERS_DOWN", f"{len(down)} of {len(lanes)} lanes without a heartbeat for {HEARTBEAT_S} s: {', '.join(down[:12])}")
    return ok(f"{len(lanes)} lanes up")


def w3_roster(c):
    if c["t"].hour < 2:
        return {"skip": True, "evidence": "before 02:00Z (the roster is filed at 00:12 and done by the next tick)"}
    r = [x for x in lines(c["tick_log"]) if " roster: " in x]
    if not r:
        return {"skip": True, "evidence": "no roster line today yet"}
    if "DONE" in r[-1]:
        return ok(r[-1][:160])
    return bad("ROSTER_MISSING", r[-1][:200])


FILL_WAIT_MIN = 75
FILL_WAIT_UNTIL_HOUR = 10


def fill_wait(c):
    """The evidence line when the fill gate holds day D for the exchange's trade files (its normal wait, not a stall):
    the newest 'fill D' line of today's tick log says WAIT FILL_WAITING D, is under FILL_WAIT_MIN minutes old, and the
    clock is before FILL_WAIT_UNTIL_HOUR of D+1. None otherwise (HELD, FAILED, MISSING, LATE, no word, an old line)."""
    if c["t"].hour >= FILL_WAIT_UNTIL_HOUR:
        return None
    key, last = f" fill {c['D']} ", None
    for i, ln in enumerate(lines(c["tick_log"]), 1):
        if key in ln:
            last = (i, ln)
    if not last or f"WAIT FILL_WAITING {c['D']}" not in last[1]:
        return None
    t = ts(last[1])
    if t is None:
        return None
    age = (c["t"].timestamp() - t.timestamp()) / 60
    if age < 0 or age >= FILL_WAIT_MIN:
        return None
    words = last[1].split(f"fill {c['D']}: ", 1)[-1][:120]
    return f"{c['D']}: waits for its trade files ({os.path.basename(c['tick_log'])}:{last[0]}, {age:.0f} min old): {words}"


OLDER_DAYS = 7


def older_unbuilt(c):
    """The days before D, oldest first, among the last OLDER_DAYS days before today, that have no BUILT marker."""
    out = []
    for k in range(OLDER_DAYS, 1, -1):
        g = (c["t"] - datetime.timedelta(days=k)).strftime("%Y%m%d")
        if not built(dict(c, D=g, built=os.path.join(c["P"]["LAY"], "notes", "built", f"BUILT_{g}.ok")))[0]:
            out.append(g)
    return out


def day_paths(c, g):
    n = os.path.join(c["P"]["LAY"], "notes")
    return os.path.join(n, "daily_go_v3", f"GO_{g}.txt"), os.path.join(n, "build_day_v1", g, "LOG.txt")


def newest(c, word):
    """(line number, line, age in minutes) of the newest line of today's tick log that has the word; None without one."""
    last = None
    for i, ln in enumerate(lines(c["tick_log"]), 1):
        if word in ln and ts(ln) is not None:
            last = (i, ln)
    return last and (last[0], last[1], (c["t"].timestamp() - ts(last[1]).timestamp()) / 60)


def older_held(c):
    """What holds day D when an older day G is in front of it: (True, words) a normal wait, (False, words) a stall, or None
    (no older day holds it: D is judged alone). Two states: G waits for its trade files (the tick's newest 'go held' line names
    it; judged only before LATE_HOUR), or G, the oldest day not built, has its go marker and is building (at any hour)."""
    old, log = older_unbuilt(c), os.path.basename(c["tick_log"])
    held = newest(c, " go held: ")
    m = re.search(r" go held: (\d{8}) waits for its fill", held[1]) if held else None
    if m and c["t"].hour < LATE_HOUR and m.group(1) in old and not os.path.exists(day_paths(c, m.group(1))[0]):
        g = m.group(1)
        fill = newest(c, f" fill {g}")
        if not fill:
            return False, f"{c['D']}: held behind {g} ({log}:{held[0]}), which has no fill line today"
        words = fill[1].split(" fill ", 1)[-1].split(": ", 1)[-1][:160]
        where = f"{words} ({log}:{fill[0]}, {fill[2]:.0f} min old; held line {held[0]}, {held[2]:.0f} min old)"
        waits = re.search(rf"\b(WAIT|LATE) \w+ {g}\b", fill[1]) and not re.search(r"\b(HELD|FAILED|MISSING)\b|no word from", fill[1])
        if waits and all(0 <= x[2] < FILL_WAIT_MIN for x in (held, fill)):
            return True, f"{c['D']}: held behind {g}, which waits for its trade files: {where}"
        return False, f"{c['D']}: held behind {g}, and that is not a normal wait: {where}"
    if not old:
        return None
    g = old[0]
    go, state_log = day_paths(c, g)
    if not os.path.exists(go):
        return None
    sup = supervisor_jobs(dict(c, D=g))
    if os.path.exists(state_log):
        age = (c["t"].timestamp() - os.path.getmtime(state_log)) / 3600
        if 0 <= age <= STALL_H:
            return True, f"{c['D']}: waits behind {g}, which is building, its last state line {age * 60:.0f} min old"
        return False, f"{c['D']}: waits behind {g}, whose state LOG.txt is unchanged for {age:.1f} h"
    if sup:
        return True, f"{c['D']}: waits behind {g}, which is building: job {os.path.basename(sup[0])} in a lane, no state yet"
    return False, f"{c['D']}: waits behind {g}, which has a go marker but no state and no job"


GO_HOLD_STALE_H = 24


def go_hold(c):
    """Is the day held on purpose by the tick's hold file (tick v25: 'go held: <G> by GO_HOLD.txt: <why>')? (True, words) a held
    day, (False, words) a stale hold (the line older than FILL_WAIT_MIN, or the file older than GO_HOLD_STALE_H), or None (the newest
    'go held' line is not a hold-file line, it names another day, or GO_HOLD.txt is gone). Reads the file only; never moves it."""
    held = newest(c, " go held: ")
    m = re.search(r" go held: (\d{8}) by GO_HOLD\.txt: ?(.*)", held[1]) if held else None
    if not m:
        return None
    g, log = m.group(1), os.path.basename(c["tick_log"])
    if g != c["D"] and g not in older_unbuilt(c):
        return None
    f = os.path.join(c["P"]["LAY"], "notes", "daily_chain", "GO_HOLD.txt")
    if not os.path.exists(f):
        return None
    try:
        why = (open(f, encoding="utf-8", errors="replace").readline().strip() or "(empty first line)")[:200]
    except OSError as e:
        why = f"(GO_HOLD.txt not readable: {e})"
    who = f"{c['D']}: go held" + ("" if g == c["D"] else f" behind {g}, which is held")
    words = f"{who} by GO_HOLD.txt ({log}:{held[0]}, {held[2]:.0f} min old): {why}"
    fage = (c["t"].timestamp() - os.path.getmtime(f)) / 3600
    if not 0 <= held[2] < FILL_WAIT_MIN:
        return False, f"{words}; no tick has repeated the hold line for {held[2]:.0f} min"
    if fage > GO_HOLD_STALE_H:
        return False, f"{words}; GO_HOLD.txt is {fage:.1f} h old (over {GO_HOLD_STALE_H} h)"
    return True, words


LATE_FILL_WORDS = r": (?:LATE DAY_LATE|WAIT FILL_WAITING) {g} CACHE WAIT {g} \d+"
NEXT_TICK = (" roster: ", " go: ", " STOP /")


def late_wait(c):
    """From LATE_HOUR: is the day the tick's newest 'go held' line names (D, or an older day not built) only waiting for the
    exchange's trade files? (True, "", words), (False, failure, the condition that failed), or None when no such line judges D.
    B1 reports the late day every hour; a wait called a stall here would spend both fixes of the day on the same answer."""
    held = newest(c, " go held: ")
    m = re.search(r" go held: (\d{8}) waits for its fill", held[1]) if held else None
    if c["t"].hour < LATE_HOUR or not m:
        return None
    g, log = m.group(1), os.path.basename(c["tick_log"])
    if g != c["D"] and (g not in older_unbuilt(c) or os.path.exists(day_paths(c, g)[0])):
        return None
    who = f"{c['D']}: " + ("" if g == c["D"] else f"held behind {g}, which ")
    no = f"{c['D']}: no go marker; the wait of {g} for its trade files is not excused: "
    fill = newest(c, f" fill {g}")
    if not fill:
        return False, "DAY_STALLED", no + f"no fill line today ({log})"
    words = fill[1].split(" fill ", 1)[-1].split(": ", 1)[-1][:160]
    words = words.split(f"fill {g}: ", 1)[-1]
    if not re.search(LATE_FILL_WORDS.format(g=g), fill[1]):
        return False, "DAY_STALLED", no + f"its newest fill line says {words} ({log}:{fill[0]})"
    for name, x in (("fill", fill), ("held", held)):
        if not 0 <= x[2] < FILL_WAIT_MIN:
            return False, "DAY_STALLED", no + f"its {name} line is {x[2]:.0f} min old ({log}:{x[0]}): {words}"
    for i, ln in enumerate(lines(c["tick_log"])[held[0]:], held[0] + 1):
        if any(w in ln for w in NEXT_TICK):
            return False, "DAY_STALLED", no + f"a later tick line follows its held line ({log}:{i}): {ln[:120]}"
    seal = os.path.join(c["P"]["FEED"], f"day={g}", f"SEALED_{g}23.ok")
    try:
        here = present(seal)
    except PermissionError as e:
        return False, "CANNOT_READ", f"{seal}: {e} (this process may not look there; the wait of {g} was not judged)"
    if not here:
        return False, "DAY_STALLED", no + f"hour 23 of {g} is not sealed: the recorder, not Binance ({seal})"
    return True, "", f"{who}waits for its trade files, late (B1 reports it): {words} ({log}:{fill[0]}, {fill[2]:.0f} min old)"


def older_words(c):
    """For a late day: every older day not built yet, with its newest fill words or the age of its last state line."""
    out = []
    for g in older_unbuilt(c):
        state_log, fill = day_paths(c, g)[1], newest(c, f" fill {g}")
        if os.path.exists(state_log):
            out.append(f"{g} not built, last state line {(c['t'].timestamp() - os.path.getmtime(state_log)) / 60:.0f} min old")
        elif fill:
            out.append(f"{g} not built, {fill[1].split(' fill ', 1)[-1].split(': ', 1)[-1][:160]} ({os.path.basename(c['tick_log'])}:{fill[0]})")
        else:
            out.append(f"{g} not built, no fill line today and no state")
    return "; older days in front: " + " | ".join(out) if out else ""


def w4_day_moving(c):
    if c["t"].hour < 1:
        return {"skip": True, "evidence": "before 01:00Z"}
    m, first = built(c)
    if m:
        return ok(f"{c['D']} built: {first[:100]}")
    sup = supervisor_jobs(c)
    log = os.path.join(c["state_dir"], "LOG.txt")
    if not os.path.exists(c["go"]) and not sup:
        s = tick_stop_line(c["P"], c["today"])
        if s["state"] == "TICK_STOPPED":   # no fix here either: the tick and unstick_day meet the same stop
            return ok(f"{c['D']}: no go marker; it waits behind a stopped tick (W1 reports it TICK_STOPPED: STOP {s['stop_path']} moved, "
                      f"{s['stopped_ticks']} tick(s) in a row, {s['where']})")
        hold = go_hold(c)
        if hold and hold[0]:
            return ok(hold[1])
        w = fill_wait(c)
        if w:
            return ok(w)
        late = late_wait(c)
        if late and late[0]:
            return ok(late[2])
        front = older_held(c)
        if front and front[0]:
            return ok(front[1])
        pids = tick_alive(c)
        if pids:
            return ok(f"{c['D']}: no go marker yet, the build's tick is running now (pid {pids[0]}); W1 catches a tick held too long")
        if hold:
            return bad("DAY_STALLED", hold[1])
        if late:
            return bad(late[1], late[2])
        if front:
            return bad("DAY_STALLED", front[1])
        return bad("DAY_STALLED", f"{c['D']}: no go marker ({c['go']}) and no build_day job in any lane, at {c['t']:%H:%M}Z")
    if os.path.exists(log):
        age = (c["t"].timestamp() - os.path.getmtime(log)) / 3600
        if age > STALL_H and not sup:
            return bad("DAY_STALLED", f"{c['D']}: state LOG.txt unchanged for {age:.1f} h, no build_day job in any lane")
        if age > STALL_H:
            return bad("DAY_STALLED", f"{c['D']}: state LOG.txt unchanged for {age:.1f} h; job waiting: {os.path.basename(sup[0])}")
        return ok(f"{c['D']}: last state line {age * 60:.0f} min old")
    if sup:
        return ok(f"{c['D']}: build_day job in a lane ({os.path.relpath(sup[0], c['P']['RUN'])}), no state yet")
    return bad("DAY_STALLED", f"{c['D']}: go marker there but no state and no job")


def w5_half_restart(c):
    asides = glob.glob(c["state_dir"] + ".aside_*")
    if asides and not os.path.isdir(c["state_dir"]) and os.path.exists(c["go"]):
        return bad("GO_LEFT_AFTER_ASIDE", f"{c['D']}: state set aside ({os.path.basename(asides[-1])}) but {c['go']} stayed (NB20)")
    return ok("no half restart")


def present(p):
    """True / False; a file this process may not look at raises PermissionError (never called missing: Baker 8 Dec 08:31Z)."""
    try:
        os.stat(p)
        return True
    except FileNotFoundError:
        return False


def w6_hour23(c):
    if c["t"].hour == 0 and c["t"].minute < 40:
        return {"skip": True, "evidence": "before 00:40Z"}
    p = os.path.join(c["P"]["FEED"], f"day={c['D']}", f"SEALED_{c['D']}23.ok")
    try:
        here = present(p)
    except PermissionError as e:
        return bad("CANNOT_READ", f"{p}: {e} (this process may not look there; the seal was not judged)")
    if here:
        return ok(f"hour 23 of {c['D']} sealed")
    if os.path.exists(c["built"]):
        return ok(f"{c['D']} built; sealed day not on the Mac any more")
    return bad("RECORDER_HOUR_23", f"{p} missing at {c['t']:%H:%M}Z")


# ---------------------------------------------------------------- P2 day built
def waits_on(c):
    """What the day's build waits on now: its last state line, its jobs in the lanes, and its pending jobs."""
    last = (lines(os.path.join(c["state_dir"], "LOG.txt")) or ["no state LOG.txt"])[-1]
    sup = [os.path.basename(x) for x in supervisor_jobs(c)]
    try:
        pend = json.load(open(os.path.join(c["state_dir"], "STATE.json"))).get("pending", [])
    except (OSError, ValueError):
        pend = []
    return f"last state line: {last[:260]} | supervisor in a lane: {sup or 'none'} | pending jobs: {pend or 'none'}"


def b1_marker(c):
    m, first = built(c)
    if m:
        return ok(first[:160])
    if c["t"].hour < LATE_HOUR:
        return {"skip": True, "evidence": f"not built yet at {c['t']:%H:%M}Z (W4 watches it moving; late from {LATE_HOUR}:00Z)"}
    # ): a late day
    # goes to Baker EVERY hour until it is built (not every 6 h), with what the build waits on, and Baker must make it move.
    r = bad("DAY_LATE", f"{c['built']} not there at {c['t']:%H:%M}Z" + (f" ({first[:80]})" if first else "") + "; " + waits_on(c)
            + older_words(c))
    r["repeat_s"] = 3600
    r["ask"] = (f"The day {c['D']} must be built today; it is late. This comes every hour until it is built. 'Late, not "
                "failed, nothing to do' is not an answer. Read what it waits on (the evidence), the lanes and the slowest "
                "step against its usual time; then make it move: if a known fix would (the keeper's playbook: run_tick_once, "
                "unstick_day, restart_day), write ops/baker/proposals/DAY_LATE_<UTC>.toml naming it so the keeper runs it, "
                "and send the lab owner one message (python3 tools/inbox.py send baker labowner ...) when a step is more "
                "than twice its usual time or the build waits on something outside the build. Write what you did in "
                "ops/baker/cases/DAY_LATE_<UTC>.md.")
    return r


RESUME_WAIT_MIN = 5


def w7_resume_waiting(c):
    """8 Dec 2026 11:5xZ: the 7 Dec supervisor stopped at its own budget at 11:19Z ("RESUME LATER") with its last jobs still
    running; they ended at 11:24Z with every part made, and nothing wrote the marker until the next hourly tick (12:12Z)."""
    m, first = built(c)
    if m:
        return ok(f"{c['D']} built")
    if supervisor_jobs(c):
        return ok(f"{c['D']}: its supervisor is in a lane")
    log = os.path.join(c["state_dir"], "LOG.txt")
    last = (lines(log) or [""])[-1]
    if "RESUME LATER" not in last:
        return ok(f"{c['D']}: not waiting for a resume ({last[:80] or 'no state yet'})")
    age_min = (c["t"].timestamp() - os.path.getmtime(log)) / 60
    if age_min < RESUME_WAIT_MIN:
        return ok(f"{c['D']}: resume asked {age_min:.0f} min ago")
    return bad("RESUME_WAITING", f"{c['D']}: the supervisor stopped at its budget {age_min:.0f} min ago and none is in a lane; "
               f"the tick would resume it only at :12 ({last[:160]})")


def b2_swap(c):
    if not built(c)[0]:
        return {"skip": True, "evidence": "day not built yet"}
    js = [re.search(r"swap J(\d+) OK", x) for x in lines(os.path.join(c["state_dir"], "LOG.txt"))]
    js = [x.group(1) for x in js if x]
    how = "its 'swap J<n> OK' line"
    if not js:
        # 9 Dec 2026 TESTLAB (request ops/baker/requests/b2_swap_gate, Baker's case 20261209T063036Z_keeper_fcaebc, a false
        # alarm): a day the go restarted runs no swap step; its LOG.txt line 1 names the first try's swap log as
        # "the swap gate <path>" (20261208, 20261129). That log is judged by the same three strings.
        first = (lines(os.path.join(c["state_dir"], "LOG.txt")) or [""])[0]
        gm = re.search(r"the swap gate [^;]*?/swap_(\d+)/JOB(\d+)\.log", first)
        if gm and gm.group(1) == gm.group(2):
            js, how = [gm.group(1)], "the swap gate on LOG.txt line 1"
    if not js:
        return bad("SWAP_NOT_CLEAN", f"no 'swap J<n> OK' line and no swap gate on line 1 in {c['state_dir']}/LOG.txt")
    p = os.path.join(c["P"]["WL"], "news", f"swap_{js[-1]}", f"JOB{js[-1]}.log")
    try:
        with open(p, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except PermissionError as e:       # the swap log is on WDBLACK: a process macOS does not let read it must not cry wolf
        return bad("CANNOT_READ", f"{p}: {e} (this keeper's process may not read the drive; the swap was not judged)")
    except OSError:
        text = ""
    miss = [s for s in ("READERS SAME AS PLANNED", "FIRE LISTS SAME AS PLANNED", "== END rc=0") if s not in text]
    if miss:
        return bad("SWAP_NOT_CLEAN", f"{p} (found by {how}): missing {miss}")
    return ok(f"swap J{js[-1]} (found by {how}): same as planned, rc=0")


def b3_failed_state(c):
    s = state(c)
    if s and s.get("final") not in ("", "BUILT", None):
        return bad("DAY_FAILED", f"{c['state_dir']}/STATE.json final = {str(s.get('final'))[:120]}")
    if not s and c["t"].hour >= RESTART_AFTER_HOUR and not built(c)[0] and not supervisor_jobs(c) and os.path.exists(c["go"]):
        return bad("DAY_FAILED", f"{c['D']}: go marker there since before {RESTART_AFTER_HOUR}:00Z, no state, no job in any lane")
    return ok(f"state final = {(s or {}).get('final', 'none')!r}")


def b4_holes(c):
    if not built(c)[0]:
        return {"skip": True, "evidence": "day not built yet"}
    if os.path.exists(c["holes"]):
        return ok(os.path.basename(c["holes"]))
    return bad("HOLES_MISSING", f"{c['holes']} not there, day built")


def b6_hl_copy(c):
    """B6, 17 Dec 2026 (Baker): the five HL parts of D are copied into lab_days. The tick builds the HL live day but has no copy
    step; until 17 Dec Baker filed the copy by hand. Skip while D is not built, the HL day's RESULT is not 'rc 0 ... BUILT'
    (B5 watches that) or a copy job of D is in a lane; else HL_COPY_MISSING, whose fix files the copy (file_hl_copy_v1)."""
    if not built(c)[0]:
        return {"skip": True, "evidence": "day not built yet"}
    lab = c["P"].get("LABDAYS", DEFAULT["LABDAYS"])
    miss = [p for p in HL_PARTS if not os.path.exists(os.path.join(lab, f"day={c['D']}", p, "index.json"))]
    if not miss:
        return ok(f"the five HL parts of {c['D']} are in lab_days")
    res = lines(os.path.join(c["P"]["LAY"], "notes", "hl", f"RESULT_{c['D']}.tsv"))
    last = res[-1].strip() if res else ""
    if not (" rc 0 " in f" {last} " and last.endswith("BUILT")):
        return {"skip": True, "evidence": f"HL live day not BUILT yet ({last[:100] or 'no RESULT'})"}
    jobs = [os.path.basename(x) for w in ("IN", "RUN") for x in glob.glob(os.path.join(c["P"]["RUN"], "Q_*", w, f"*_hlcopy_{c['D']}.job.sh"))]
    if jobs:
        return {"skip": True, "evidence": f"HL copy job in a lane: {jobs[0]}"}
    return bad("HL_COPY_MISSING", f"{c['D']} built and its HL day BUILT, {len(miss)} HL parts not in lab_days ({', '.join(miss)}), no copy job in a lane")


def tick_last(c, k, days=3):
    """The newest tick line of step k (hl or intel) for the day: (word, line, 'tick_<day>.log:<n>'), or (None, '', '-')."""
    for back in range(days):
        day = (c["t"] - datetime.timedelta(days=back)).strftime("%Y%m%d")
        ls = lines(os.path.join(c["P"]["LAY"], "notes", "daily_chain", f"tick_{day}.log"))
        for i in range(len(ls) - 1, -1, -1):
            m = re.search(rf" {k} {c['D']}( \(late\))?: (\S+)", ls[i])
            if m:
                return m.group(2), ls[i], f"tick_{day}.log:{i + 1}"
    return None, "", "-"


def hl_jobs(c):
    """The day's HL job files waiting or running in a lane (IN or RUN)."""
    return sorted(os.path.basename(x) for w in ("IN", "RUN")
                  for x in glob.glob(os.path.join(c["P"]["RUN"], "Q_*", w, f"*_hl_{c['D']}.job.sh")))


def b5_hl_intel(c):
    """B5, 8 Dec 2026 (Baker's request ops/baker/requests/b5_hl_wait): DONE, WAIT or MISSING from the tick's own newest hl
    and intel lines. HL WAITs while its job is in a lane (IN or RUN), or while the tick has not run since the build; intel
    WAITs until the time its line gives ("waits until"). Only MISSING is a case: no HL job and no DONE, or intel's own time
    past with no DONE. A stuck HL job ends as intel MISSING at that time."""
    ok_built = built(c)[0]
    if not ok_built:
        return {"skip": True, "evidence": "day not built yet"}
    hw, hx, hf = tick_last(c, "hl")
    iw, ix, if_ = tick_last(c, "intel")
    if hw == "DONE" and iw == "DONE":
        return ok(f"hl and intel DONE ({hf}, {if_})")
    if c["t"].hour < 8:
        return {"skip": True, "evidence": "hl or intel not DONE yet (before 08:00Z)"}
    jobs = hl_jobs(c)
    try:
        since_build = ts(hx) is None or ts(hx).timestamp() < os.path.getmtime(c["built"])
    except OSError:
        since_build = False
    hl = "DONE" if hw == "DONE" else "WAIT" if jobs or since_build else "MISSING"
    m = re.search(r"waits until (\d{4}-\d\d-\d\dT\d\d:\d\dZ)", ix)
    until = m.group(1) if m else None
    if iw == "DONE":
        intel = "DONE"
    elif until:
        intel = "WAIT" if c["t"].strftime("%Y-%m-%dT%H:%MZ") < until else "MISSING"
    else:
        intel = "WAIT" if hl == "WAIT" else "MISSING"
    ev = (f"hl {hl}, intel {intel}, until {until or '-'}; {hf}: {hx.strip()[:150]} | {if_}: {ix.strip()[:150]}"
          + (f" | HL job in a lane: {', '.join(jobs)}" if jobs else "")
          + (" | no tick since the build (P9 runs it)" if since_build and not jobs and hw != "DONE" else ""))
    if "MISSING" in (hl, intel):
        return bad("HL_OR_INTEL_MISSING", ev)
    return ok("WAIT, not a case: " + ev)


# ---------------------------------------------------------------- G1 clean up after itself (docs/procedures/EVERY_SEAT.md)
ASIDE_DAYS, FIXLOG_DAYS = 14, 30


def leftovers(c):
    out, n = [], os.path.join(c["P"]["LAY"], "notes")
    for p in sorted(glob.glob(os.path.join(n, "build_day_v1", "*.aside_BAKER_*")) +
                    glob.glob(os.path.join(n, "daily_go_v3", "*.aside_BAKER_*"))):
        m = re.search(r"_(\d{8}T\d{6}Z)$", p)
        if m and (c["t"] - datetime.datetime.strptime(m.group(1), "%Y%m%dT%H%M%SZ").replace(
                tzinfo=datetime.timezone.utc)).days >= ASIDE_DAYS:
            out.append(p)
    fl = os.path.join(os.environ.get("PROC_OPS") or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))))), "ops", "proc"), "fix_logs")
    out += [p for p in sorted(glob.glob(os.path.join(fl, "*.log")))
            if (c["t"].timestamp() - os.path.getmtime(p)) / 86400 >= FIXLOG_DAYS]
    return out


def g1_leftovers(c):
    out = leftovers(c)
    if out:
        return bad("LEFTOVERS", f"{len(out)} things Baker's keeper made that nothing needs now: " + "; ".join(out[:20]))
    return ok("no leftovers")


CHECKS = {"G1": g1_leftovers, "W1": w1_tick_alive, "W2": w2_runners, "W3": w3_roster, "W4": w4_day_moving, "W5": w5_half_restart,
          "W6": w6_hour23, "W7": w7_resume_waiting, "B1": b1_marker, "B2": b2_swap, "B3": b3_failed_state, "B4": b4_holes, "B5": b5_hl_intel, "B6": b6_hl_copy}


# ---------------------------------------------------------------- P6 repair old data (one item at a time)
STEPS = ("queued", "held", "plan", "test_run", "compared", "swapped", "done")
ACTIVE = ("plan", "test_run", "compared", "swapped")
REPAIR_STALL_DAYS = 3
HELD_ASK_DAYS = 7


def repairs(c):
    """Baker's repair list (ops/baker/repairs.toml): (items, faults). Faults name every item that breaks the list's form."""
    import tomllib
    with open(c["P"]["REPAIRS"], "rb") as fh:
        items = tomllib.load(fh).get("item", [])
    faults = []
    for i, x in enumerate(items):
        name = f"item {x.get('id', i + 1)}"
        for k in ("id", "name", "step", "updated", "next"):
            if not str(x.get(k, "")).strip():
                faults.append(f"{name}: no {k}")
        if x.get("step") not in STEPS:
            faults.append(f"{name}: step {x.get('step')!r} is not one of {', '.join(STEPS)}")
        if x.get("step") == "held" and not (str(x.get("waiting_on", "")).strip() and str(x.get("said", "")).strip()):
            faults.append(f"{name}: held needs waiting_on and said (who it waits for, in their words)")
        if x.get("step") in ACTIVE + ("done",) and not str(x.get("evidence", "")).strip():
            faults.append(f"{name}: step {x.get('step')} needs evidence (the file that shows it)")
        try:
            x["_t"] = datetime.datetime.fromisoformat(str(x.get("updated")).replace("Z", "+00:00"))
        except ValueError:
            faults.append(f"{name}: updated {x.get('updated')!r} is not a UTC time")
    return items, faults


def r1_list(c):
    try:
        items, faults = repairs(c)
    except PermissionError as e:
        return bad("CANNOT_READ", f"{c['P']['REPAIRS']}: {e}")
    except (OSError, ValueError) as e:
        return bad("REPAIRS_BROKEN", f"{c['P']['REPAIRS']}: {e}")
    if faults:
        return bad("REPAIRS_BROKEN", "; ".join(faults))
    return ok(f"{len(items)} items: " + ", ".join(f"{x['id']} {x['step']}" for x in items))


def _items(c):
    try:
        items, faults = repairs(c)
    except (OSError, ValueError):
        return None
    return None if faults else items


def r2_one_at_a_time(c):
    items = _items(c)
    if items is None:
        return {"skip": True, "evidence": "the list is broken (R1)"}
    on = [x for x in items if x["step"] in ACTIVE]
    if len(on) > 1:
        return bad("REPAIR_TOO_MANY", "more than one item at work: " + ", ".join(f"{x['id']} {x['name']} ({x['step']})" for x in on))
    return ok(f"at work: {on[0]['id']} {on[0]['name']} ({on[0]['step']})" if on else "no item at work")


def r3_evidence(c):
    items = _items(c)
    if items is None:
        return {"skip": True, "evidence": "the list is broken (R1)"}
    missing, unread = [], []
    for x in items:
        if x["step"] in ACTIVE + ("done",):
            try:
                if not present(x["evidence"]):
                    missing.append(f"{x['id']} {x['step']}: {x['evidence']}")
            except PermissionError:
                unread.append(f"{x['id']}: {x['evidence']}")
    if unread:
        return bad("CANNOT_READ", "the keeper may not look at: " + "; ".join(unread))
    if missing:
        return bad("REPAIR_NO_EVIDENCE", "the file that shows the step is not there: " + "; ".join(missing))
    return ok("every step's file is there")


def days_since(c, x):
    return (c["t"] - x["_t"]).total_seconds() / 86400


def r4_moving(c):
    items = _items(c)
    if items is None:
        return {"skip": True, "evidence": "the list is broken (R1)"}
    late = [f"{x['id']} {x['name']} at {x['step']} for {days_since(c, x):.1f} days; next: {x['next']}"
            for x in items if x["step"] in ACTIVE and days_since(c, x) > REPAIR_STALL_DAYS]
    if late:
        return bad("REPAIR_STALLED", "; ".join(late))
    return ok(f"no item at work for over {REPAIR_STALL_DAYS} days without a step")


def r5_held(c):
    items = _items(c)
    if items is None:
        return {"skip": True, "evidence": "the list is broken (R1)"}
    long = [f"{x['id']} {x['name']} waits on {x['waiting_on']} for {days_since(c, x):.0f} days ({x['said']})"
            for x in items if x["step"] == "held" and days_since(c, x) > HELD_ASK_DAYS]
    if long:
        return bad("REPAIR_HELD_LONG", "; ".join(long) + " - raise it again in the morning file")
    return ok(f"no held item waits over {HELD_ASK_DAYS} days")


CHECKS.update({"R1": r1_list, "R2": r2_one_at_a_time, "R3": r3_evidence, "R4": r4_moving, "R5": r5_held})


# ---------------------------------------------------------------- P4 known fixes
def stamp(c):
    return c["t"].strftime("%Y%m%dT%H%M%SZ")


def restart_day(c, failure):
    """the owner yes: set aside BOTH the day's state folder and its go marker (NB20); the next tick files a new go."""
    queued = supervisor_jobs(c)
    if queued:
        return False, f"not restarted: {c['D']}'s build job is in a lane ({os.path.relpath(queued[0], c['P']['RUN'])})"
    if os.path.exists(c["built"]):
        return False, f"not restarted: {c['D']} is built"
    done = []
    for p in (c["state_dir"], c["go"]):
        if os.path.exists(p):
            dst = f"{p}.aside_BAKER_{failure}_{stamp(c)}"
            os.rename(p, dst)
            done.append(os.path.basename(dst))
    if not done:
        return False, f"nothing to set aside for {c['D']}: no state, no go marker"
    return True, "set aside " + ", ".join(done) + "; the next tick (minute 12) files a new go"


def set_go_aside(c, failure):
    if not os.path.exists(c["go"]):
        return False, "no go marker"
    dst = f"{c['go']}.aside_BAKER_{failure}_{stamp(c)}"
    os.rename(c["go"], dst)
    return True, f"set aside {os.path.basename(dst)}"


def tick_alive(c):
    r = subprocess.run(["pgrep", "-f", os.path.basename(c["P"]["TICK"])], capture_output=True, text=True)
    return r.stdout.split()


def spawn(c, name, cmd):
    """Start a fix detached (the crew's tick never waits for it); its output goes to ops/proc/fix_logs; the next run checks."""
    d = os.path.join(os.environ.get("PROC_OPS") or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))))), "ops", "proc"), "fix_logs")
    os.makedirs(d, exist_ok=True)
    lp = os.path.join(d, f"{name}_{stamp(c)}.log")
    with open(lp, "a") as fh:
        p = subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
    return p.pid, lp


def run_tick_once(c, failure):
    """The build's own hourly command, once, as launchd runs it; never while a tick is running."""
    pids = tick_alive(c)
    if pids:
        return True, f"a tick is running now (pid {pids[0]}): left to finish, not started again; the next run checks"
    pid, lp = spawn(c, "tick", ["/bin/bash", c["P"]["TICK"]])
    return True, f"the build's tick started (pid {pid}, log {lp}); the next run checks its lines"


def file_holes(c, failure):
    pid, lp = spawn(c, "holes", [c["P"]["PY"], "-B", c["P"]["HOLES"], "--day", c["D"]])
    return True, f"the tick's hole filer started for {c['D']} (pid {pid}, log {lp})"


def file_hl_copy(c, failure):
    """HL_COPY_MISSING: Baker's filer writes ONE copy job of D into Q_FAST (it sets an old receipt aside, never deletes)."""
    pid, lp = spawn(c, "hlcopy", [c["P"]["PY"], "-B", c["P"].get("HLCOPY", DEFAULT["HLCOPY"]), "--day", c["D"]])
    return True, f"the HL copy filer started for {c['D']} (pid {pid}, log {lp}); the next run checks"


def unstick_day(c, failure):
    """DAY_STALLED: no go marker and no job -> the build's tick files the go; a state gone quiet with no job -> restart."""
    if supervisor_jobs(c):
        return False, f"{c['D']}'s build job is in a lane: nothing to unstick from here (runners? see W2)"
    if not os.path.exists(c["go"]):
        return run_tick_once(c, failure)
    return restart_day(c, failure)


def check_runner_keeper(c, failure):
    """RUNNERS_DOWN: Maestro's runner keeper (launchd, every 120 s) restarts the lanes; here only: is it loaded?"""
    r = subprocess.run(["launchctl", "list", c["P"]["RK_LABEL"]], capture_output=True, text=True)
    if r.returncode == 0:
        return True, f"{c['P']['RK_LABEL']} is loaded: it restarts dead lanes within 2 min; the next run checks"
    return False, f"{c['P']['RK_LABEL']} is NOT loaded (launchctl list rc {r.returncode}): nobody restarts the lanes"


def ask_tidy(c, failure):
    """G1: what Baker's keeper made and nothing needs now goes to Tidy as one ask (Baker deletes nothing in the build's folders)."""
    out = leftovers(c)
    inbox = os.environ.get("PROC_INBOX") or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))))), "tools", "inbox.py")
    text = ("Baker's weekly clean-up (docs/procedures/EVERY_SEAT.md G1). These were set aside or written by Baker's procedure "
            f"keeper ({ASIDE_DAYS}+ days for set-aside build states and go markers, {FIXLOG_DAYS}+ days for fix logs) and nothing "
            "reads them now. Keep or remove them by your own rules:\n" + "\n".join(out))
    r = subprocess.run([sys.executable, inbox, "send", "keeper", "tidy", f"leftovers of baker ({len(out)})", "--text", text],
                       capture_output=True, text=True, timeout=60)
    return r.returncode == 0, f"asked Tidy about {len(out)} leftovers (inbox rc {r.returncode})"


FIXES = {"ask_tidy": ask_tidy, "check_runner_keeper": check_runner_keeper, "restart_day": restart_day, "set_go_aside": set_go_aside, "run_tick_once": run_tick_once, "file_holes": file_holes, "file_hl_copy": file_hl_copy,
         "unstick_day": unstick_day}
