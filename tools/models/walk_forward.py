#!/usr/bin/env python3
"""Walk a forecast forward month by month: each month forecast by a model trained only on the months before it.

usage: python3 tools/walk_forward.py work/<study> run_NNN -- <the model's command>          one try, on the working months
       python3 tools/walk_forward.py work/<study> run_NNN --held-back                          the referee's: the final opening
       python3 tools/walk_forward.py work/<study> run_NNN --truth <folder> <YYYY-MM>            the simulator: true skill
why: book chapter 37
What forecasters call evaluation on a rolling origin, and what the real lab asks of every model: judge it by how it
learns over time, month after month, never by one total. For every month m from the second one on, the walk writes
train.csv with the owner's count (tools/measures.py): every case whose outcome was known before m began (subject, when,
month, each reading, outcome; shop: also usual). It starts the model's command with --train <train.csv> --serve (the
model uses tools/model_io.py: fit once, then forecast), in a sandbox with no network and no reading of the project's data
or the tables the walk was given, and sends it month m's cases one hour at a time, waiting for each hour's forecasts
before the next hour exists for it. A forecast can use the training file and its own hour, never a later one: a leak
through the walk cannot be written. A reading the tables hold beyond the question's own facts is sent only when
tools/check_readings.py, on the project's working tables as they stood when the month began (only hours whose next hour
came before it), does not flag it as made from the next hour (a flagged one is left out of that month's training file and
hours, with a note; review of book Part 5, L-5.5, 3 Dec 2026: before, it was sent; review of the money count, 4 Dec 2026:
before, one list from the whole working window, so a later price could decide what an earlier month was sent). A chance
outside 0 to 1, or an answer of the wrong length, stops the walk.
Every month is scored with tools/score.py (the score, the floor, the skill). The first warm_up_months months (team.toml
[forecast], default 2) are shown and not counted (measures warmup_*): a model needs something to learn from. Writes results/run_NNN.csv
(skill_pct, score and floor_score for every month and for ALL counted months) and prints the learning curve. A working
walk is named run_NNN (no other name is counted) and, once the plan allows it, saves its own command, results/run_NNN.cmd
(python3 tools/walk_forward.py work/<study> run_NNN -- <the model's command>), before the model runs, so every walked try
is counted, a failed one too; a run_NNN.cmd already there with another command is refused: a new model is a new try
(review of book Part 5, L-9.1, 3 Dec 2026: before, the study wrote the file itself, and a try walked without one, or
under another name, went uncounted). A run_NNN that already has its results/run_NNN.csv is refused whatever its command:
a result is never overwritten (review B2, 3 Dec 2026: before, the same command walked again, its program changed, rewrote
the result unseen), and the result and the command are each created whole and only while their name is free, so of two
walks of one name at once the second is refused (review of the money count, 4 Dec 2026, finding 3). Beside the result the
walk writes results/run_NNN_model.sha256: the model's command and the sha256 of every file the model may read; tools/trade.py
counts money only for the model it names (finding 5: before, a model edited after its walk was counted as the old try).
--held-back: the owner's final opening, once per study (the book of openings, shared with tools/final_test.py and
tools/referee.py), started only by the referee (python3 tools/referee.py work/<study>), which first checks the readings,
the study's recount and, for a market forecast, its luck; run directly, it is refused before the opening (review of the
money count, 4 Dec 2026: before, the direct entry could spend the opening while the recount failed). The command is read
from results/run_NNN.cmd; every held-back month is forecast by the model trained on every month before it, working months
included; skill_pct for ALL held-back months is judged by the sealed bar. Only the question's own subjects, and of the working
months only its own, are trained on, sent, floored and scored, as in the referee's luck walk (Skeptic's round 2 of 4 Dec
2026, #7: before, every coin and month of the tables).
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
if __name__ == "__main__" and _os.path.dirname(_TOOLFILE) not in _sys.path:
    _sys.path.insert(0, _os.path.dirname(_TOOLFILE))   # sibling tools are imported from tools/
import csv
import datetime
import hashlib
import io
import json
import math
import os
import re
import select
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import final_test  # noqa: E402
import measures  # noqa: E402
import score  # noqa: E402
import seal as sealmod  # noqa: E402
import team  # noqa: E402

LAB = os.path.realpath(team.ROOT)


def refuse(why):
    sys.exit("REFUSED: " + why)


ANSWER_SECONDS = float(os.environ.get("WALK_ANSWER_SECONDS", "600"))
RESERVED = {"subject", "when", "month", "outcome", "usual", "forecast", "known"}


def held_back_readings(kind, cases, before):
    """{reading: gap in points}: the readings beyond the question's own facts that tools/check_readings.py flags as made
    from the next hour on the project's working tables as they stood at before (a month's first hour): only the hours
    whose next hour came before it, so a later price never decides what an earlier month's model is sent (review of
    4 Dec 2026, money count finding 1: before, one list from the whole working window). The walk never sends them
    (market only; none when the cases hold no other reading)."""
    extra = {k for c in cases for k in c["facts"]} - set(measures.fact_names(kind)) - {"time", "coin", "date", "temp_c"}
    if kind != "market" or not extra:
        return {}
    import check_readings
    g = check_readings.gaps(os.path.join(os.path.realpath(os.path.join(LAB, "data")), "tables"), before)
    return {n: g[n][0] for n in sorted(extra) if n in g and abs(g[n][0]) > check_readings.LINE}


def write_cases(path, cases, kind, with_outcome, leave_out=()):
    names = measures.fact_names(kind)
    if cases:      # every other reading the tables hold goes to the model too, from every row (but one the leak check flags)
        names = names + sorted({k for c in cases for k in c["facts"]} - set(names) - {"time", "coin", "date", "temp_c"} - set(leave_out))
    clash = sorted(set(names) & RESERVED)
    if clash:
        refuse(f"a reading is named like a column the walk writes itself ({', '.join(clash)}): rename it in the tables")
    cols = ["subject", "when", "month"] + names + (["usual"] if kind == "shop" else []) + (["outcome"] if with_outcome else [])
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(cols)
        for c in cases:
            row = [c["subject"], c["when"], c["month"]] + [c["facts"].get(n, "") for n in names]
            if kind == "shop":
                row.append(f"{c['usual']:.4f}")
            if with_outcome:
                row.append(f"{c['outcome']:g}")
            w.writerow(row)


def walk(study_dir, model_cmd, folders, months_to_score, warm_up, need_all=False, notes=None, every_month=False, scope=None):
    """{month: forecasts} for every month in months_to_score, each from a model trained on all earlier cases (of scope, when
    given: see forecast_all)."""
    kind, settings, cases, fc = forecast_all(study_dir, model_cmd, folders, months_to_score, notes, scope)
    due = [c for c in cases if c["month"] in set(months_to_score) and c["month"] not in warm_up]   # the counted months
    lost = [c for c in due if (c["subject"], c["when"]) not in fc]
    empty = sorted(set(months_to_score) - set(warm_up) - {c["month"] for c in due}) if every_month else []
    if empty:      # the held-back walk: a month it was given that holds no case is no month judged; nothing is judged as ALL
        msg = f"note: the month(s) {', '.join(empty)} hold no case to forecast: the held-back walk is not judged"
        (notes.append(msg) if notes is not None else print(msg, file=sys.stderr))
        return kind, {}, None
    if lost:      # a month skipped (nothing to train on yet) or a case left out
        note = (f"note: {len(lost)} of {len(due)} cases in the counted months have no forecast (for example {lost[0]['subject']} "
                f"{lost[0]['when']}, month {lost[0]['month']})")
        if notes is None:
            print(note, file=sys.stderr)
        else:
            notes.append(note)         # the held-back walk shows it only after its verdict is written
        if need_all:      # the rest is never judged or written as ALL
            floor = score.floor_forecasts(cases, kind)
            scored = [c for c in cases if (c["subject"], c["when"]) in fc]
            return kind, score.score(kind, scored, fc, floor, settings) if scored else {}, None
    scored = [c for c in cases if (c["subject"], c["when"]) in fc]
    floor = score.floor_forecasts(cases, kind)
    by_month = score.score(kind, scored, fc, floor, settings)
    counted = [c for c in scored if c["month"] not in warm_up]
    total = score.score(kind, counted, fc, floor, settings)["ALL"] if counted else None
    return kind, by_month, total


def schema(known_cases, kind, leave_out=()):
    """The readings a month's model is sent: the question's facts and every other reading already seen in the cases known
    before the month (the training cases), fixed before the first forecast; a reading first seen later is not sent, nor one
    in leave_out (a reading the leak check flags)."""
    names = measures.fact_names(kind)
    extra = {k for c in known_cases for k in c["facts"]} - set(names) - {"time", "coin", "date", "temp_c"} - set(leave_out)
    return names + sorted(extra)


def case_rows(cases, kind, names=None):
    """The cases as the model sees them, one dict per case, without the outcome (the columns of predict rows)."""
    if names is None:
        names = measures.fact_names(kind)
        if cases:      # the readings of every row, not only the first: a later row cannot slip in a reserved column
            names = names + sorted({k for c in cases for k in c["facts"]} - set(names) - {"time", "coin", "date", "temp_c"})
    for c in cases:    # a reserved name anywhere is refused, whether or not it is sent
        clash_c = sorted(set(c["facts"]) & RESERVED)
        if clash_c:
            refuse(f"a reading is named like a column the walk writes itself ({', '.join(clash_c)}): rename it in the tables")
    clash = sorted(set(names) & RESERVED)
    if clash:
        refuse(f"a reading is named like a column the walk writes itself ({', '.join(clash)}): rename it in the tables")
    out = []
    for c in cases:
        row = {"subject": c["subject"], "when": c["when"], "month": c["month"], **{n: c["facts"].get(n, "") for n in names}}
        if kind == "shop":
            row["usual"] = f"{c['usual']:.4f}"
        out.append(row)
    return out


SYSTEM_READ = ["/usr", "/System", "/Library", "/bin", "/sbin", "/private/etc", "/etc", "/dev", "/opt/homebrew",
               "/private/var/db", "/private/var/select"]


def sandbox_profile(allowed, denied=(), files=(), scratch=None):
    """No network, and file contents readable only from an allowlist: the system and Python, the lab's tools, the study's
    own folder (its model code) and the walk's scratch folder (the training file); the project's data, and any tables
    or feed named, are denied even inside those (the last rule wins). Nothing else can be read."""
    paths = set(SYSTEM_READ) | {sys.base_prefix, sys.prefix, os.path.realpath(sys.base_prefix)}
    for p in allowed:
        paths |= {p, os.path.realpath(p)}
    allow = "".join(f'(subpath "{p}")' for p in sorted(paths))
    lits, d = set(), os.path.realpath(LAB)          # the project folder and its parents, as folders only (the working
    while d and d != "/":                            # directory must be readable to exist): never what is inside them
        lits.add(d)
        d = os.path.dirname(d)
    allow += "".join(f'(literal "{p}")' for p in sorted(lits))
    deny_set = {os.path.join(LAB, "data"), os.path.realpath(os.path.join(LAB, "data"))}
    for p in denied:
        deny_set |= {p, os.path.realpath(p)}
    allow += "".join(f'(literal "{f}")' for f in sorted(set(files) | {os.path.realpath(f) for f in files}))
    deny = "".join(f'(deny file-read-data (subpath "{p}"))' for p in sorted(deny_set))
    write = '(deny file-write*)(allow file-write* (subpath "/dev")' + (f' (subpath "{scratch}") (subpath "{os.path.realpath(scratch)}")' if scratch else "") + ")"
    return f'(version 1)(allow default)(deny network*)(deny file-read-data)(allow file-read-data (literal "/") {allow}){deny}{write}'


def linux_room(allowed, denied=(), files=(), scratch=None):
    """The same room on Linux, with bubblewrap: an empty root where only the system, Python and the allowed folders appear,
    read-only; the project's data and the folders named are covered by an empty one; no network; writing only in scratch."""
    real = os.path.realpath
    data = {real(os.path.join(LAB, "data")), os.path.join(LAB, "data")} | {q for p in denied for q in (p, real(p))}
    show = {p for p in ("/usr", "/bin", "/sbin", "/lib", "/lib32", "/lib64", "/etc", "/opt", sys.prefix, sys.base_prefix,
                        real(sys.base_prefix)) if os.path.exists(p)} | {q for p in allowed for q in (p, real(p))}
    cmd = ["bwrap", "--tmpfs", "/", "--dev", "/dev", "--proc", "/proc", "--dir", LAB]
    for p in sorted(show, key=len):
        cmd += ["--ro-bind", p, p]
    for p in sorted(data, key=len):          # after the folders it may lie in: the last mount wins
        if os.path.isdir(p) and any(p == s or p.startswith(s.rstrip("/") + "/") for s in show):
            cmd += ["--tmpfs", p]
    for f in sorted(set(files) | {real(f) for f in files}):
        cmd += ["--ro-bind", f, f]
    if scratch:
        cmd += ["--bind", real(scratch), scratch]
    me = sys.executable
    if os.path.islink(me) and not any(me.startswith(s.rstrip("/") + "/") for s in show):      # Python was called through a link that lies elsewhere
        cmd += ["--symlink", real(me), me]
    return cmd + ["--remount-ro", "/", "--unshare-net", "--unshare-pid", "--unshare-ipc", "--die-with-parent", "--chdir", LAB]


def room(allowed, denied=(), files=(), scratch=None):
    """The words in front of the model's command that lock it in, or None: this program never runs a model without the lock."""
    if shutil.which("sandbox-exec"):
        return ["sandbox-exec", "-p", sandbox_profile(allowed, denied, files, scratch)]
    if shutil.which("bwrap"):
        return linux_room(allowed, denied, files, scratch)
    return None


def model_files(model_cmd, study_dir=None, refuse_outside=True):
    """The model's code: every .py file in the folder of the model's program (never its data or results). A model
    file outside work/ is refused (refuse_outside=False: only listed, as model_changed compares a walked model)."""
    out = set()
    for t in model_cmd:
        f = os.path.realpath(os.path.join(LAB, t))
        if os.path.isfile(f) and f.endswith(".py"):
            if refuse_outside and not f.startswith(os.path.realpath(os.path.join(LAB, "work")) + os.sep):
                refuse(f"the model's program {t} is not in a study's folder under work/: a model lives in work/<study>/")
            out |= {os.path.join(os.path.dirname(f), x) for x in os.listdir(os.path.dirname(f)) if x.endswith(".py")}
    return sorted(out)


def model_record(model_cmd):
    """What a walk's result is of (results/run_NNN_model.sha256): the model's command, then the sha256 of every file the
    walk lets the model read (model_files), by its path in the project. tools/trade.py counts money only for a try whose
    model still matches it (review of the money count, 4 Dec 2026, finding 5)."""
    out = ["cmd  " + " ".join(model_cmd)]
    for f in model_files(model_cmd):
        with open(f, "rb") as fh:
            out.append(f"{hashlib.sha256(fh.read()).hexdigest()}  {os.path.relpath(f, LAB)}")
    return "\n".join(out) + "\n"


def model_changed(study_dir, run_id, model_cmd):
    """None when the try's model is the one its walk used: the same command, the same set of files the model may read
    (model_files: a .py added beside it later, or one gone, is a change, since the model may import it; review of the
    money count round 2, finding 2) and every file's bytes unchanged; else why not."""
    p = os.path.join(study_dir, "results", run_id + "_model.sha256")
    if not os.path.isfile(p):
        return (f"{run_id} has no record of the model its walk used (results/{run_id}_model.sha256, written with the "
                "result since 4 Dec 2026), so its money cannot be bound to that model: walk it as the next run_NNN")
    with open(p) as fh:
        lines = fh.read().splitlines()
    if not lines or lines[0] != "cmd  " + " ".join(model_cmd):
        return f"{run_id}'s command is not the one its walk used ({lines[0][5:] if lines else 'nothing recorded'})"
    now = {os.path.relpath(f, LAB) for f in model_files(model_cmd, refuse_outside=False)}
    then = {l.partition("  ")[2] for l in lines[1:]}
    if now != then:
        return (f"the files {run_id}'s model may read are not the ones its walk recorded (added: {', '.join(sorted(now - then)) or 'none'}; "
                f"gone: {', '.join(sorted(then - now)) or 'none'}): walk the model as it is now as the next run_NNN")
    for l in lines[1:]:
        sha, _, rel = l.partition("  ")
        f = os.path.join(LAB, rel)
        if not os.path.isfile(f):
            return f"{rel}, a file of {run_id}'s model, is gone since its walk"
        with open(f, "rb") as fh:
            if hashlib.sha256(fh.read()).hexdigest() != sha:
                return (f"{rel} changed since {run_id}'s walk: money is counted only for the model a try's walk scored; "
                        "walk the changed model as the next run_NNN")
    return None


def valid_forecast(kind, v):
    if not isinstance(v, (int, float)) or isinstance(v, bool):
        return False
    try:
        v = float(v)          # an integer too large for a float is no forecast (never an error that escapes)
    except OverflowError:
        return False
    return math.isfinite(v) and (0 <= v <= 1 if kind == "market" else v >= 0)


def kill_all(proc):
    """Stop the model and everything it started (its own process group), without waiting on them past a moment."""
    try:
        os.killpg(proc.pid, 9)
    except (ProcessLookupError, PermissionError):
        pass
    try:
        proc.wait(timeout=2)
    except subprocess.TimeoutExpired:
        pass


def serve_model(model_cmd, train_path, hours, kind, extra_allowed=(), study_dir=None, blocked=()):
    """Start the model once (--train, --serve) and send it one hour's rows at a time, waiting for each complete answer
    (within ANSWER_SECONDS) before the next hour exists for it. Returns ({(subject, when): forecast}, problem or None)."""
    train_dir = os.path.dirname(os.path.realpath(train_path))      # readable, never writable: the evaluator's input
    scratch = tempfile.mkdtemp(prefix="model_scratch_")             # the model's own place to write
    allowed = [os.path.join(LAB, "tools"), train_dir, scratch] + list(extra_allowed)
    lock = room(allowed, blocked, model_files(model_cmd, study_dir), scratch)
    if lock is None:
        shutil.rmtree(scratch, ignore_errors=True)
        return {}, "no lock for the model on this computer (macOS has sandbox-exec, Linux needs bubblewrap: apt install bubblewrap), so it does not run"
    errf = tempfile.TemporaryFile()        # the model's error stream: a file, so a talkative model never blocks on it
    proc = subprocess.Popen(lock + model_cmd + ["--train", train_path, "--serve"],
                            cwd=LAB, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=errf,
                            env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), start_new_session=True)
    got, buf, fd = {}, b"", proc.stdout.fileno()
    wfd = proc.stdin.fileno()
    os.set_blocking(wfd, False)

    def stop(why):
        kill_all(proc)
        try:
            errf.seek(0, 2)
            size = errf.tell()
            errf.seek(max(0, size - 4096))
            err = errf.read().decode(errors="replace")[-300:].strip()     # the end of what the model left on its error stream
        except OSError:
            err = ""
        return got, why + (f": {err}" if err else "")
    try:
        for rows in hours:
            deadline = time.monotonic() + ANSWER_SECONDS
            data = (json.dumps(rows) + "\n").encode()
            while data:                # the deadline covers the whole exchange: sending the hour, then the answer
                left = deadline - time.monotonic()
                ready = select.select([], [wfd], [], max(0.0, left))[1] if left > 0 else []
                if not ready:
                    return stop(f"the model did not take the hour {rows[0]['when']} within {ANSWER_SECONDS} s")
                try:
                    n = os.write(wfd, data[:4096])
                except BlockingIOError:
                    continue
                except (BrokenPipeError, OSError):
                    return stop(f"the model stopped before answering the hour {rows[0]['when']}")
                data = data[n:]
            while b"\n" not in buf:
                left = deadline - time.monotonic()
                ready = select.select([fd], [], [], max(0.0, left))[0] if left > 0 else []
                if not ready:      # no complete answer in time: a model that waits for more input is reading ahead
                    return stop(f"the model did not answer the hour {rows[0]['when']} within {ANSWER_SECONDS} s")
                chunk = os.read(fd, 65536)
                if not chunk:
                    return stop(f"the model stopped before answering the hour {rows[0]['when']}")
                buf += chunk
            line, buf = buf.split(b"\n", 1)
            if buf.strip():
                return stop(f"the model answered more than it was asked at {rows[0]['when']}")
            try:
                ans = json.loads(line)
            except ValueError:
                return stop(f"the model's answer for {rows[0]['when']} is not a JSON list")
            if not isinstance(ans, list) or len(ans) != len(rows):
                return stop(f"the model answered {rows[0]['when']} with {len(ans) if isinstance(ans, list) else 'no'} forecasts for {len(rows)} cases")
            for r, v in zip(rows, ans):
                if not valid_forecast(kind, v):
                    return stop(f"the forecast for {(r['subject'], r['when'])} is {v!r}: " + (
                        "a chance must be a number from 0 to 1" if kind == "market" else "a forecast must be a number of 0 or more"))
                got[(r["subject"], r["when"])] = float(v)
        try:                                   # every hour answered: the model must now end cleanly, or nothing counts
            proc.stdin.close()
        except OSError:
            pass
        try:
            code = proc.wait(timeout=ANSWER_SECONDS)
        except subprocess.TimeoutExpired:
            return stop("the model did not end after its last answer")
        if code != 0:
            return stop(f"the model ended with status {code} after its last answer: a model that fails gives no forecasts")
        return got, None
    finally:
        if proc.poll() is None:
            try:
                proc.stdin.close()
            except OSError:
                pass
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                kill_all(proc)
        else:
            kill_all(proc)            # workers the model started do not outlive it
        shutil.rmtree(scratch, ignore_errors=True)


def forecast_all(study_dir, model_cmd, folders, months_to_score, notes=None, scope=None):
    """(kind, settings, every case, {(subject, when): forecast}) for the cases of months_to_score, each month forecast by
    the model trained on the cases whose outcome was known before the month began, one hour at a time. scope, (subjects,
    months), each a set or None: only the cases of those subjects and months are trained on, sent, returned (so floored)
    and scored (the referee's walks: the question's own; Skeptic's round 2 of 4 Dec 2026, #7)."""
    kind = measures.world_kind(LAB)
    settings = score.settings_of(study_dir)
    subj_, mon_ = scope or (None, None)
    inside = lambda c: (not subj_ or c["subject"] in subj_) and (not mon_ or c["month"] in mon_)     # noqa: E731
    cases = [c for c in measures.forecast_cases(folders, kind, settings) if inside(c)]
    held = {m: held_back_readings(kind, cases, m + "-01T00:00:00") for m in months_to_score}     # each month its own
    flagged = {}
    for m in months_to_score:
        for n, g in held[m].items():
            flagged.setdefault(n, []).append((m, g))
    for n, mg in sorted(flagged.items()):
        msg = (f"note: the walk does not send the reading {n} to the model in {', '.join(m for m, _ in mg)}: "
               f"tools/check_readings.py flags it on the working tables' hours before each month (a gap of up to "
               f"{max(abs(g) for _, g in mg):.2f} points; it looks made from the next hour). Find out when it is really known")
        (notes.append(msg) if notes is not None else print(msg, file=sys.stderr))
    if kind == "market":        # what the model is sent: what was known at the hour or before the day, never what came after
        entry = measures.entry_cases(measures.read_rows(folders, "prices"), measures.read_rows(folders, "readings"),
                                     float(settings["drop_pct"]))
    else:
        entry = measures.entry_shop(measures.read_rows(folders, "sales"), measures.read_rows(folders, "days"),
                                    int(float(settings["usual_weeks"])))
    entry = [c for c in entry if inside(c)]
    tmp = tempfile.mkdtemp(prefix="walk_")
    fc, failed = {}, []
    try:
        for m in months_to_score:
            start = m + "-01T00:00:00"
            train = [c for c in cases if c["month"] < m and c["known"] < start]   # only outcomes known before the month
            pred = [c for c in entry if c["month"] == m]
            if not train or not pred:
                continue
            os.makedirs(os.path.join(tmp, m))
            tp = os.path.join(tmp, m, "train.csv")
            write_cases(tp, train, kind, True, held[m])
            rows = case_rows(pred, kind, schema(train, kind, held[m]))
            hours = {}
            for r in rows:
                hours.setdefault(r["when"], []).append(r)
            order = [hours[h] for h in sorted(hours)]
            got, problem = serve_model(model_cmd, tp, order, kind, study_dir=study_dir, blocked=folders)
            if problem:
                failed.append(f"{m}: {problem}")
                continue
            again, problem = serve_model(model_cmd, tp, order, kind, study_dir=study_dir, blocked=folders)
            if problem or any(abs(again[k] - got[k]) > 1e-12 for k in again):
                failed.append(f"{m}: the model gave other forecasts from the same training file on a second run: a model "
                              "must be the same every time it is fitted on the same file (paper trading refits it)")
                continue
            fc.update(got)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if failed:
        refuse("the model failed in some months, nothing scored:\n  " + "\n  ".join(failed))
    return kind, settings, cases, fc


def months_in(folder):
    return sorted({f[-11:-4] for f in os.listdir(folder) if f.endswith(".csv") and f[-11:-4][:4].isdigit()}) if os.path.isdir(folder) else []


def create_new(path, text):
    """Write text to path only while no file has that name: written whole under a temporary name, then linked in one step,
    so of two walks at once only one gets the name (review of the money count, 4 Dec 2026, finding 3: before, both passed
    the check and the second overwrote the first). False when the name was taken."""
    tmp = os.path.join(os.path.dirname(path), f".{os.path.basename(path)}.{os.getpid()}.tmp")
    with open(tmp, "w", newline="") as fh:
        fh.write(text)
    try:
        os.link(tmp, path)
        return True
    except FileExistsError:
        return False
    finally:
        os.remove(tmp)


def write_results(path, study, by_month, total, warm_up, kind, source):
    subj = team.load(LAB)["results"]["subject_column"]
    unit = "ratio" if kind == "market" else "money"
    fh = io.StringIO()
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["study", subj, "month", "measure", "value", "unit", "n_events", "source"])
    for m in sorted(k for k in by_month if k != "ALL"):
        n, s, f, sk = by_month[m]
        pre = "warmup_" if m in warm_up else ""      # warm-up months are shown, never counted in ALL
        w.writerow([study, "ALL", m, pre + "skill_pct", f"{sk:.4f}", "pct", n, source])
        w.writerow([study, "ALL", m, pre + "score", f"{s:.6f}", unit, n, source])
        w.writerow([study, "ALL", m, pre + "floor_score", f"{f:.6f}", unit, n, source])
    n, s, f, sk = total
    w.writerow([study, "ALL", "ALL", "skill_pct", f"{sk:.4f}", "pct", n, source])
    w.writerow([study, "ALL", "ALL", "score", f"{s:.6f}", unit, n, source])
    w.writerow([study, "ALL", "ALL", "floor_score", f"{f:.6f}", unit, n, source])
    if not create_new(path, fh.getvalue()):      # the whole file in one step, and only while the name is free
        refuse(f"{os.path.basename(path)[:-4]} has a result already (results/{os.path.basename(path)}), written by another walk "
               "meanwhile: a result is never overwritten")


def judge_held_back(study_dir, study, run_id, model, folders, months, rule):
    """The held-back walk and its one verdict, written to the final tests ledger: PASS only on a finite ALL over every
    case of the months (a case without a forecast leaves no total, and that is a FAIL). The verdict is written before
    anything is printed: no output failure can stand between the opening and its verdict."""
    stopped, notes = None, []
    try:
        import referee           # the question's own subjects, and its working months with the held-back ones (round 2, #7);
        scope = None             # main reads the sealed rule from QUESTION.md first, so a real walk always has one
        if os.path.isfile(os.path.join(study_dir, "QUESTION.md")):
            subjects, q_months = referee.question_scope(study_dir)
            scope = (subjects, (q_months | set(months)) if q_months else None)
        kind, by_month, total = walk(study_dir, model, folders, months, set(), need_all=True, notes=notes, every_month=True,
                                     scope=scope)
    except BaseException as e:      # the model or the walk failed or was interrupted after the opening: it is a FAIL, recorded
        stopped, by_month, total = e, {}, None
    if total is None:
        total = (0, math.nan, math.nan, math.nan)     # nothing scored, or a case left without a forecast: recorded, and it fails
    try:
        ok = math.isfinite(total[3]) and final_test.judge(repr(total[3]), rule["pass if"])
    except BaseException:
        ok = False
    when = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
    final_test.record(f"| {when} | {study} | {run_id} (walked forward) | skill_pct | ALL | {rule['pass if']} | {total[3]:.2f} | {'PASS' if ok else 'FAIL'} |", study)
    if isinstance(stopped, KeyboardInterrupt):
        raise stopped
    try:                                 # only now, what is shown: a closed screen changes nothing recorded
        for n_ in notes:
            print(n_, file=sys.stderr)
        if stopped is not None:
            print(f"the walk stopped: {stopped}", file=sys.stderr)
        print_curve(by_month, None if math.isnan(total[3]) and not total[0] else total, set())
        print(f"{study} {run_id} on the held-back months, walked forward: skill_pct {total[3]:.2f}; sealed bar {rule['pass if']} -> {'PASS' if ok else 'FAIL'}")
        print("recorded in docs/FINAL_TESTS.md; the study cannot be opened again")
    except Exception:
        pass
    return ok


def print_curve(by_month, total, warm_up):
    print(f"{'month':8} {'cases':>6} {'skill %':>8}  learning curve (each month forecast by a model trained on the months before)")
    for m in sorted(k for k in by_month if k != "ALL"):
        n, s, f, sk = by_month[m]
        if not math.isfinite(sk):      # the floor was perfect, or nothing was scored: skill is undefined, never a number
            print(f"{m:8} {n:6d} {'undefined':>9}{'   (warm-up, not counted)' if m in warm_up else ''}")
            continue
        width = int(round(min(40.0, abs(sk) * 4.0)))       # capped before it becomes an integer: a huge skill never overflows
        bar = ("+" if sk > 0 else "-") * width
        print(f"{m:8} {n:6d} {sk:8.2f}  {bar}{'   (warm-up, not counted)' if m in warm_up else ''}")
    if total:
        print(f"{'ALL':8} {total[0]:6d} " + (f"{total[3]:8.2f}" if math.isfinite(total[3]) else "undefined") + "  (counted months only)")


def main():
    a = sys.argv[1:]
    if len(a) < 3:
        sys.exit(__doc__)
    study_dir, run_id = os.path.realpath(a[0]), a[1]
    if not study_dir.startswith(LAB + os.sep):
        refuse(f"{study_dir} is not inside the project {LAB}")
    study = os.path.basename(study_dir)
    warm_n = int(team.load(LAB).get("forecast", {}).get("warm_up_months", 2))
    data = os.path.realpath(os.path.join(LAB, "data"))
    tables, hidden = os.path.join(data, "tables"), os.path.join(data, "hidden", "tables")
    if a[2] == "--held-back":
        if final_test.opened(study):
            refuse(f"{study} was opened on the held-back data before (docs/FINAL_TESTS.md); a study is opened once")
        cmd_p = os.path.join(study_dir, "results", run_id + ".cmd")
        if not os.path.isfile(cmd_p):
            refuse(f"{run_id} is not one of the study's tries")
        with open(cmd_p) as fh:
            saved = fh.read().split()
        rel = os.path.relpath(study_dir, LAB)
        if saved[:4] != ["python3", "tools/walk_forward.py", rel, run_id] or len(saved) < 6 or saved[4] != "--":
            refuse(f"{run_id}.cmd is not this study's walk-forward try (python3 tools/walk_forward.py {rel} {run_id} -- ...)")
        import referee           # the referee's own reading of the proposal: its shape, its try, its count of tries
        ptxt = open(os.path.join(study_dir, "PROPOSAL.md")).read() if os.path.isfile(os.path.join(study_dir, "PROPOSAL.md")) else ""
        if not re.search(r"^- claim: yes\s*$", ptxt, re.M):
            refuse(f"the held-back walk opens only the try the study's PROPOSAL.md puts forward with claim yes; run it through "
                   f"the referee: python3 tools/referee.py {rel}")
        prop = referee.read_proposal(study_dir, True)
        if prop.get("claim") != "yes" or prop.get("try") != run_id:
            refuse(f"the held-back walk opens only the try the study's PROPOSAL.md puts forward with claim yes; run it through "
                   f"the referee: python3 tools/referee.py {rel}")
        if int(prop["tries"]) != len(referee.tries_counted(study_dir)):
            refuse(f"PROPOSAL.md says {prop['tries']} tries; the study has {len(referee.tries_counted(study_dir))}")
        r = subprocess.run([sys.executable, os.path.join(LAB, "tools", "check_seal.py"), study_dir], capture_output=True, text=True)
        if r.returncode != 0:
            refuse("the study does not pass check_seal:\n" + "\n".join(l for l in r.stdout.splitlines() if l.startswith("FAIL")))
        if os.environ.get("WALK_REFEREE_CLEARED") != f"{study_dir}:{run_id}":      # review of 4 Dec 2026, money count finding 2
            refuse(f"the held-back walk opens only through the referee, which first checks the readings, the study's recount "
                   f"and, for a market forecast, its luck on the working months: python3 tools/referee.py {rel}")
        model = saved[saved.index("--") + 1:]
        hb = months_in(hidden)
        if not hb:
            refuse(f"no held-back tables in {hidden}")
        with open(os.path.join(study_dir, "QUESTION.md")) as fh:
            rule = sealmod.success_rule(fh.read())
        if rule.get("measure") == "skill_pct" and rule.get("row") == "ALL":
            final_test.reserve(study)      # the one opening is taken before the held-back months are read
        if rule.get("measure") != "skill_pct" or rule.get("row") != "ALL":
            refuse(f"the sealed rule is {rule}; the held-back walk judges skill_pct for row ALL")
        judge_held_back(study_dir, study, run_id, model, [tables, hidden], hb, rule)
        return
    if a[2] == "--truth":       # the simulator's owner: the try's true skill on fresh months of the same world
        folder, first = a[3], a[4]
        cmd_p = os.path.join(study_dir, "results", run_id + ".cmd")
        with open(cmd_p) as fh:
            saved = fh.read().split()
        if "--" not in saved:
            refuse(f"{run_id}.cmd is not a walk-forward try (no -- before the model's command)")
        fresh = [m for m in months_in(folder) if m >= first]
        kind, by_month, total = walk(study_dir, saved[saved.index("--") + 1:], [folder], fresh, set())
        print(f"TRUE SKILL {total[3]:.4f} over {total[0]} cases in {len(fresh)} fresh months")
        return
    if a[2] != "--" or len(a) < 4:
        sys.exit(__doc__)
    if not re.fullmatch(r"run_\d{3}", run_id):     # only run_NNN.cmd files are counted as tries
        refuse(f"{run_id} is not a try's name (run_001, run_002, ...): a walk under another name would not be counted")
    if team.load(LAB).get("forecast", {}).get("plan_first", False):     # chapter 9: the plan before the first result
        import plan
        ok, why, planned = plan.state(study_dir)
        if not ok:
            refuse(why)
        done = {f[:-4] for f in plan.runs(study_dir)} | {run_id}
        if len(done) > planned:
            refuse(f"{run_id} would be try {len(done)}; the plan holds {planned}. Add it to PLAN.md as an amendment first "
                   "(python3 tools/plan.py work/<study> --amend): the report must say it was added after results")
    save_command(study_dir, run_id, a[3:])
    if os.path.exists(os.path.join(study_dir, "results", run_id + ".csv")):     # a result is never overwritten (review B2, item 3)
        refuse(f"{run_id} has a result already (results/{run_id}.csv): a result is never overwritten, whatever the command; "
               "a model walked again is a new try: walk it as the next run_NNN")
    work_walk(study_dir, study, run_id, a[3:], tables, warm_n)


def save_command(study_dir, run_id, model):
    """results/run_NNN.cmd, written by the walk before the model runs: every walked try is counted (tools/referee.py,
    tools/plan.py count these files), a failed one too. A file already there must hold this same walk."""
    if not model or any(not w or re.search(r"\s", w) for w in model):
        refuse("a word of the model's command is empty or holds a space: the saved command could not give it back")
    rel = os.path.relpath(study_dir, LAB)
    line = " ".join(["python3", "tools/walk_forward.py", rel, run_id, "--", *model])
    path = os.path.join(study_dir, "results", run_id + ".cmd")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if create_new(path, line + "\n"):          # the name was free: this walk's command, in one step
        return
    with open(path) as fh:
        saved = fh.read()
    if saved.split() != line.split():
        refuse(f"{run_id}.cmd holds another command ({saved.strip()[:200]}); a new model is a new try: walk it as the next "
               "run_NNN")


def work_walk(study_dir, study, run_id, model, tables, warm_n):
    """The working walk: the first month trains only, the next warm_n are shown and not counted, and ALL is written only
    when every case of the counted months has a forecast."""
    wm = months_in(tables)
    warm_up = set(wm[1:1 + warm_n])
    rec = model_record(model)       # the model's files as this walk uses them, read before it runs
    kind, by_month, total = walk(study_dir, model, [tables], wm[1:], warm_up, need_all=True)
    if total is None:
        refuse("no month left to count after the warm-up, or a case in a counted month has no forecast (often a counted "
               "month with nothing earlier to train on): raise warm_up_months in team.toml [forecast]; a part is never written as ALL")
    out = os.path.join(study_dir, "results", run_id + ".csv")
    if os.path.exists(out):          # written meanwhile by another walk of the same name: never overwritten
        refuse(f"{run_id} has a result already (results/{run_id}.csv): a result is never overwritten")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    program = next((t for t in model if os.path.isfile(os.path.join(LAB, t))), os.path.relpath(study_dir, LAB))
    write_results(out, study, by_month, total, warm_up, kind, program)
    rp = os.path.join(study_dir, "results", run_id + "_model.sha256")      # the model this result is of, beside it
    with open(rp + f".{os.getpid()}.tmp", "w") as fh:
        fh.write(rec)
    os.replace(rp + f".{os.getpid()}.tmp", rp)
    print_curve(by_month, total, warm_up)
    print(f"written: {os.path.relpath(out, LAB)}")

if __name__ == "__main__":
    main()
