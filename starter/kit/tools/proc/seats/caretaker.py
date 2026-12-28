#!/usr/bin/env python3
"""A member's checks and repairs for the keeper, written as settings only: no new code for a new step.

usage: python3 -B tools/proc/seats/caretaker.py      are the settings well formed? prints each problem; exit 1 on any
why: book chapters 9 and 54: a program checks each step on a clock and repairs what it knows; only the rest wakes an agent.
The keeper (tools/proc/proc_keeper.py) loads this file and reads what to check from tools/proc/procedures/<this file's
name>.toml. For another member: a link to this file under the member's name (ln -s caretaker.py <member>.py) and its own
settings page, nothing else.

Four kinds of check ([[check]] blocks, each with id, kind and say = the failure's name):
  file_ready   path; min_kb (default: not empty); max_age_hours: the newest file that fits the path is there, big enough, fresh
  rows         path; min_rows; columns = [...]; filled = [...]: a CSV table has its rows, its columns, and no empty cell in "filled"
  command_ok   command = [...]; seconds (at most 60): the command ends with exit 0 in time
  disk_free    path; min_gb: the drive that holds the path has room
One kind of repair ([[action]] blocks, named by a [[fix]] row):
  command = [...]; seconds (at most 60), or background = true for a longer one: it runs on its own and writes its log in
  ops/proc/runs/; the step's next check says whether it held.
In a path or a command: {today}, {yesterday} (YYYY-MM-DD), {month} (YYYY-MM), all UTC, and {python} (this Python).
A case goes to the check's "to", else to the settings page's "cases_to"; a name that is not in the team goes to the owner.
The commands run as the owner, outside any agent's limits: only the owner changes tools/.
"""
import csv
import datetime
import glob
import json
import os
import shutil
import subprocess
import sys
import tomllib

SEAT = os.path.splitext(os.path.basename(__file__))[0]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFS = os.environ.get("PROC_DEFS") or os.path.join(HERE, "procedures")
DOC = "docs/procedures/CARETAKER_PROCEDURES.md"
INVESTIGATE = "part 3"
LONGEST = 60          # seconds: the keeper itself is stopped after 90, so one step never holds the others


def lab():
    """The project's folder; a drill names its own in the file PROC_PATHS_<MEMBER>."""
    f = os.environ.get(f"PROC_PATHS_{SEAT.upper()}")
    if f:
        with open(f, encoding="utf-8") as fh:
            return json.load(fh)["LAB"]
    return os.path.dirname(os.path.dirname(HERE))


def settings():
    with open(os.path.join(DEFS, f"{SEAT}.toml"), "rb") as fh:
        return tomllib.load(fh)


def context(t):
    return {"t": t, "D": t.strftime("%Y%m%d"), "LAB": lab()}


def fill(text, ctx):
    t = ctx["t"]
    for name, value in (("{today}", t.strftime("%Y-%m-%d")), ("{month}", t.strftime("%Y-%m")), ("{python}", sys.executable),
                        ("{yesterday}", (t - datetime.timedelta(days=1)).strftime("%Y-%m-%d"))):
        text = text.replace(name, value)
    return text


def place(ctx, c):
    p = os.path.expanduser(fill(c["path"], ctx))
    return p if os.path.isabs(p) else os.path.join(ctx["LAB"], p)


def taker(ctx, c):
    """Who takes the case: a member or reader of team.toml [inbox], else the owner."""
    want = c.get("to") or settings().get("cases_to") or SEAT
    try:
        with open(os.path.join(ctx["LAB"], "team.toml"), "rb") as fh:
            box = tomllib.load(fh).get("inbox", {})
    except OSError:
        return want
    return want if want in list(box.get("members", [])) + list(box.get("readers", [])) else "owner"


def result(ctx, c, ok, evidence):
    if ok:
        return {"ok": True, "evidence": evidence}
    return {"ok": False, "failure": c["say"], "evidence": evidence, "to": taker(ctx, c)}


# ---------- the four kinds of check ----------
def newest(ctx, c):
    found = [p for p in glob.glob(place(ctx, c)) if os.path.isfile(p)]
    return max(found, key=os.path.getmtime) if found else None


def file_ready(ctx, c):
    want = fill(c["path"], ctx)
    p = newest(ctx, c)
    if p is None:
        return result(ctx, c, False, f"no file {want}")
    kb = os.path.getsize(p) / 1024
    if kb < c.get("min_kb", 0) or kb == 0:
        return result(ctx, c, False, f"{want}: {kb:.1f} KB, expected at least {c.get('min_kb', 'something')}")
    hours = (ctx["t"].timestamp() - os.path.getmtime(p)) / 3600
    if "max_age_hours" in c and hours > c["max_age_hours"]:
        return result(ctx, c, False, f"{want}: last written {hours:.1f} hours ago, expected within {c['max_age_hours']}")
    return result(ctx, c, True, f"{want}: {kb:.1f} KB, {hours:.1f} hours old")


def rows(ctx, c):
    want = fill(c["path"], ctx)
    p = newest(ctx, c)
    if p is None:
        return result(ctx, c, False, f"no table {want}")
    count, empty = 0, None
    with open(p, encoding="utf-8", newline="") as fh:
        table = csv.DictReader(fh)
        missing = [x for x in list(c.get("columns", [])) + list(c.get("filled", [])) if x not in (table.fieldnames or [])]
        if missing:
            return result(ctx, c, False, f"{want}: no column {', '.join(missing)}")
        for row in table:
            count += 1
            hole = next((x for x in c.get("filled", []) if not (row[x] or "").strip()), None)
            if hole and empty is None:
                empty = f"{want}: row {count} has nothing in {hole}"
    if empty:
        return result(ctx, c, False, empty)
    if count < c.get("min_rows", 1):
        return result(ctx, c, False, f"{want}: {count} rows, expected at least {c.get('min_rows', 1)}")
    return result(ctx, c, True, f"{want}: {count} rows")


def run(ctx, c):
    """(exit code or None when it was stopped, its last words) of a short command."""
    command = [fill(x, ctx) for x in c["command"]]
    limit = min(int(c.get("seconds", LONGEST)), LONGEST)
    try:
        r = subprocess.run(command, cwd=ctx["LAB"], capture_output=True, text=True, timeout=limit, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return None, f"stopped after {limit} seconds"
    except OSError as e:
        return 127, f"could not start: {e}"
    words = " / ".join((r.stdout + "\n" + r.stderr).strip().splitlines()[-3:])
    return r.returncode, words


def command_ok(ctx, c):
    code, words = run(ctx, c)
    shown = " ".join(c["command"])
    return result(ctx, c, code == 0, f"{shown}: exit {'none' if code is None else code}: {words}")


def disk_free(ctx, c):
    p = place(ctx, dict(c, path=c.get("path", ".")))
    gb = shutil.disk_usage(p).free / 1e9
    return result(ctx, c, gb >= c["min_gb"], f"{gb:.0f} GB free where {c.get('path', 'the project')} is, the line is {c['min_gb']}")


KINDS = {"file_ready": (file_ready, {"path"}, {"min_kb", "max_age_hours"}),
         "rows": (rows, {"path"}, {"min_rows", "columns", "filled"}),
         "command_ok": (command_ok, {"command"}, {"seconds"}),
         "disk_free": (disk_free, {"min_gb"}, {"path"})}


# ---------- the one kind of repair ----------
def repair(ctx, a):
    if not a.get("background"):
        code, words = run(ctx, a)
        return code == 0, f"exit {'none' if code is None else code}: {words}"
    folder = os.path.join(ctx["LAB"], "ops", "proc", "runs")
    os.makedirs(folder, exist_ok=True)
    out = os.path.join(folder, f"{a['id']}_{ctx['t'].strftime('%Y%m%dT%H%M%SZ')}.log")
    with open(out, "w", encoding="utf-8") as fh:
        p = subprocess.Popen([fill(x, ctx) for x in a["command"]], cwd=ctx["LAB"], stdout=fh, stderr=subprocess.STDOUT,
                             stdin=subprocess.DEVNULL, start_new_session=True)
    return True, f"started on its own (process {p.pid}), its log is {os.path.relpath(out, ctx['LAB'])}"


def _check(c):
    def one(ctx):
        if c.get("kind") not in KINDS:
            raise ValueError(f"unknown kind {c.get('kind')!r}: one of {', '.join(sorted(KINDS))}")
        return KINDS[c["kind"]][0](ctx, c)
    return one


CHECKS = {c["id"]: _check(c) for c in settings().get("check", [])}
FIXES = {a["id"]: (lambda ctx, failure, a=a: repair(ctx, a)) for a in settings().get("action", [])}


# ---------- is the settings page well formed ----------
def problems(d):
    bad = []
    checks = {c.get("id"): c for c in d.get("check", [])}
    actions = {a.get("id") for a in d.get("action", [])}
    if d.get("seat") != SEAT:
        bad.append(f"seat is {d.get('seat')!r}, and the file is {SEAT}.toml")
    for p in d.get("procedure", []):
        bad += [f"procedure {p.get('id')}: no [[check]] named {x!r}" for x in p.get("checks", []) if x not in checks]
        if p.get("every") not in ("minute", "hour", "day", "week"):
            bad.append(f"procedure {p.get('id')}: every is {p.get('every')!r}: minute, hour, day or week")
        if p.get("every") in ("day", "week") and not p.get("at"):
            bad.append(f"procedure {p.get('id')}: no time (at = \"HH:MM\")")
    for name, c in checks.items():
        kind = KINDS.get(c.get("kind"))
        if not kind:
            bad.append(f"check {name}: unknown kind {c.get('kind')!r}")
            continue
        bad += [f"check {name}: needs {x}" for x in sorted((kind[1] | {"say"}) - set(c))]
        bad += [f"check {name}: unknown setting {x}" for x in sorted(set(c) - kind[1] - kind[2] - {"id", "kind", "say", "to"})]
    said = {c.get("say") for c in checks.values()}
    for f in d.get("fix", []):
        if f.get("failure") not in said:
            bad.append(f"fix for {f.get('failure')!r}: no check says it")
        if f.get("action") not in actions:
            bad.append(f"fix for {f.get('failure')!r}: no [[action]] named {f.get('action')!r}")
    bad += [f"action {a.get('id')}: needs a command" for a in d.get("action", []) if not a.get("command")]
    return bad


def main():
    bad = problems(settings())
    for b in bad:
        print("FAIL  " + b)
    print("PASS" if not bad else f"{len(bad)} problem(s) in {SEAT}.toml")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
