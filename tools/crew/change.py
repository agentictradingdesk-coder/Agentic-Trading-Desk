#!/usr/bin/env python3
"""Changes to the running system that can be undone: planned, the way back rehearsed on a copy, applied, checked the
first hour, at every page about a job it touched and the first morning, taken back when a check fails, and every change
counted in the ledger.

usage: python3 tools/change.py plan <change.toml> --ops <ops> [--now T] [--ledger <CHANGES.md>] [--lab <lab>]
       python3 tools/change.py rehearse <id> --ops <ops> [--now T]
       python3 tools/change.py apply <id> --ops <ops> [--now T] [--ledger ...]
       python3 tools/change.py check <id> --ops <ops> [--now T] [--night] [--ledger ...]
       python3 tools/change.py back <id> --ops <ops> [--now T] [--ledger ...]
       python3 tools/change.py config --ops <ops>                 the configuration check alone
       python3 tools/change.py rates [--ledger ...]                change fail rate and mean restore time
       python3 tools/change.py record <LIMITS.toml | running/permissions.json> --ops <ops> --why <text> [--now T] [--ledger ...]
                                                                   the owner records a hand edit of a file whose
                                                                   fingerprint the morning checks (book chapter 23)
       (T is YYYY-MM-DDTHH:MM:SSZ, default now)
why: book chapter 55; DORA: change fail rate and failed deployment recovery time; Google SRE Workbook, error budget policy
     (a spent budget stops every change that is not a fix); the lab's PROTOCOL_LIVE_V1 (window, way back, first hour,
     first midnight, previous edition kept).
A change file (TOML): id, what, kind ("normal" or "fix"), why, fixes (for a fix: the requirement ids it repairs, such as
["R3"]; a fix that names none, or one MORNING.toml does not have, is refused at plan), and [[edit]] blocks, each with
file (a path under the ops folder: running/... or MORNING.toml) and one of: replace + with (exact text, found once),
content (the whole new file), delete = true. MORNING.toml holds the owner's requirements: a change may only move a job's time there ([[job]] at or
at_minute), so that a schedule and what the dead man's switch expects move together, in one change with one way back.
A file outside the ops folder (an administrator-rights switch, such as a file in /Library/LaunchDaemons) cannot be
rehearsed on a copy: such a change is refused here and stays the owner's paste, with its way back written beside it.
The steps refuse: apply without a rehearsed way back, or when the running files changed since the plan; apply outside
the change window ([change] in MORNING.toml, "a window after the previous hour's seal": never while a [[job]] is due or
running, from its start time to its start + max_minutes, an hourly job every hour); apply while any requirement's budget
for the month is spent (ops/morning/MORNINGS.csv, counting only the mornings already judged at the apply time: the
morning of day d at d+1 judge_at), unless the change is a fix that names a spent requirement; the first-morning check
before the first-hour check has passed. The way back is never held to the window. Exclusive write: after each apply
and each way back, the running files' fingerprint goes to <ops>/changes/RUNNING_FINGERPRINT.json (after a way back,
the fingerprint from before the change: what it had to give back), and the configuration check fails "running files
edited outside change.py" whenever the files' fingerprint is not the last one written there (before the first change
there is no record, and nothing to compare).
A page during the night: `check <id>` may run at any time after apply (the owner runs it when paged): a page in the
alert ledger (ops/alerts/ALERTS.csv), opened after the apply and by the check's time, about a job the change touched,
fails the check; a page about any other job does not. The jobs a change touches, worked out at plan from its edits: a
job whose schedule (running/schedule/*.plist) it edits; whose [[job]] entry in MORNING.toml it edits; whose schedule
names a pointer whose value it changes (pointers.toml); and the job that reads a settings section whose values it
changes (settings.toml: [recorder] the seal, [paper] the paper job, [archive] the archive). A settings or pointers file
that does not parse before or after, or a changed section no job is named for, touches every job; a comment touches
none. An alert is about the job its key names (A3:archive, A7:build:<day>, A6:seal; A7:ledger the paper job). (In the
book's real lab this stays the owner's decision; the example lab implements it.)
The checks: the configuration check (every expected job has a schedule that parses, carries the heartbeat wrapper,
starts a program that exists, at the time MORNING.toml expects; settings and pointers parse; every pointer names a
released version that exists; the settings are no looser than the requirements; the build and the archive start after
the seal window; the permission file has the approved fingerprint), at the first hour and again at the first morning;
and at the first morning, every requirement in MORNING.toml on the morning page of the first whole day after the
change, and every one MET (a requirement missing from the page fails the check).
The state of each change is in <ops>/changes/<id>/; the ledger is a table in docs/CHANGES.md (section "The running
system"), one row when a change ends: kept, taken back, taken back NOT EQUAL (the way back ran but the files' fingerprint is not
the one before the change), or refused. Change fail rate = taken back (both kinds) / (kept + taken back); restore time =
from the change applied to the way back done, over the ways back that returned the files equal only.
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
import datetime as dt
import hashlib
import json
import os
import plistlib
import shutil
import sys
import tempfile
import tomllib

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
import alerts  # noqa: E402
import heartbeat as hb  # noqa: E402
import morning  # noqa: E402
import night_world as nw  # noqa: E402

SECTION = "## The running system (tools/change.py)"
COLS = ["id", "what", "kind", "way back rehearsed", "applied (UTC)", "first hour", "first morning", "result",
        "restored (UTC)", "minutes on the change"]
SCOPE = ("running", "MORNING.toml", "LIMITS.toml")
# The files whose approved fingerprint a requirement holds (MORNING.toml approved_sha16): R9 the permissions, R11 the
# owner's limits (book chapter 23). A planned change to one moves its approved fingerprint in the same change.
FINGERPRINTED = {"running/permissions.json": "guard", "LIMITS.toml": "limits"}
SETTINGS_READ_BY = {"recorder": ["seal"], "paper": ["paper"], "archive": ["archive"]}     # settings.toml section: its jobs


# ---------- the files a change may touch, and their fingerprint ----------
def lab_path(ops, key):
    """The file a key names: lab:<path> is a file of the lab (the folder that holds the ops folder), any other key a file
    of the ops folder."""
    if key.startswith("lab:"):
        return os.path.join(os.path.dirname(os.path.abspath(ops)), key[4:])
    return os.path.join(ops, key)


def catalog_ok(ops, key):
    """A lab:<path> key is in scope only when the owner's catalog (docs/STANDARD_CHANGES.toml, book chapter 55)
    names the path in a kind and does not protect it: tools/standard_change.py's changes, and no others."""
    import fnmatch
    rel = os.path.normpath(key[4:])
    if os.path.isabs(rel) or rel.startswith(".."):
        return False
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(ops)), "docs", "STANDARD_CHANGES.toml"), "rb") as fh:
            cat = tomllib.load(fh)
    except (OSError, tomllib.TOMLDecodeError):
        return False
    if any(fnmatch.fnmatch(rel, pat) for pat in cat.get("protected", {}).get("paths", [])):
        return False
    return any(fnmatch.fnmatch(rel, pat) for k in cat.get("kind", []) for pat in k.get("paths", []))


def scope_files(ops, extra=()):
    """{relative path: bytes} of every file under ops/running and ops/MORNING.toml, and the lab files named in extra
    (lab:<path>, book chapter 55)."""
    out = {}
    run = os.path.join(ops, "running")
    for root, _, files in os.walk(run):
        for f in files:
            p = os.path.join(root, f)
            with open(p, "rb") as fh:
                out[os.path.relpath(p, ops)] = fh.read()
    for name in ("MORNING.toml", "LIMITS.toml"):
        mp = os.path.join(ops, name)
        if os.path.isfile(mp):
            with open(mp, "rb") as fh:
                out[name] = fh.read()
    for k in extra:
        if os.path.isfile(lab_path(ops, k)):
            with open(lab_path(ops, k), "rb") as fh:
                out[k] = fh.read()
    return out


def fingerprint(files):
    h = hashlib.sha256()
    for k in sorted(files):
        h.update(k.encode() + b"\0" + hashlib.sha256(files[k]).digest())
    return h.hexdigest()[:16]


def in_scope(rel, ops=None):
    if rel.startswith("lab:"):
        return ops is not None and catalog_ok(ops, rel)
    rel = os.path.normpath(rel)
    return not os.path.isabs(rel) and not rel.startswith("..") and (rel in ("MORNING.toml", "LIMITS.toml") or rel.startswith("running" + os.sep))


def with_approved(morning_bytes, name, sha16):
    """MORNING.toml's text with the approved_sha16 of the requirement named `name` set to sha16 (text edit: the file's
    comments and order are kept)."""
    text = morning_bytes.decode()
    blocks = text.split("[[requirement]]")
    for i, b in enumerate(blocks):
        if f'name = "{name}"' in b and "approved_sha16" in b:
            import re as _re
            blocks[i] = _re.sub(r'approved_sha16 = "[0-9a-f]*"', f'approved_sha16 = "{sha16}"', b, count=1)
    return "[[requirement]]".join(blocks).encode()


def approved_only(before, after):
    """True when two MORNING.toml texts differ only in the approved fingerprints of R9 and R11."""
    try:
        a, b = tomllib.loads(before.decode()), tomllib.loads(after.decode())
    except (tomllib.TOMLDecodeError, UnicodeDecodeError):
        return False
    for x in (a, b):
        for r in x.get("requirement", []):
            if r.get("name") in FINGERPRINTED.values():
                r.pop("approved_sha16", None)
    return a == b


def new_files(files, edits):
    """The files after the edits, or raise ValueError naming the edit that cannot be made."""
    out = dict(files)
    for e in edits:
        f = os.path.normpath(e["file"])
        if e.get("delete"):
            if f not in out:
                raise ValueError(f"delete {f}: no such file")
            del out[f]
        elif "content" in e:
            out[f] = e["content"].encode()
        elif "replace" in e:
            if f not in out:
                raise ValueError(f"replace in {f}: no such file")
            text = out[f].decode()
            n = text.count(e["replace"])
            if n != 1:
                raise ValueError(f"replace in {f}: the text is found {n} times, not once")
            out[f] = text.replace(e["replace"], e.get("with", "")).encode()
        else:
            raise ValueError(f"edit of {f}: no replace, content or delete")
    return out


def morning_moves_only_job_times(before, after):
    """'' when MORNING.toml differs only in [[job]] at / at_minute, else what else changed."""
    if before == after:
        return ""
    try:
        a, b = tomllib.loads(before.decode()), tomllib.loads(after.decode())
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as e:
        return f"MORNING.toml does not parse after the change: {e}"
    ja, jb = a.pop("job", []), b.pop("job", [])
    if a != b:
        return "the change touches the owner's requirements, alerts or morning settings, not only a job's time"
    if [j["name"] for j in ja] != [j["name"] for j in jb]:
        return "the change adds or removes a job in MORNING.toml"
    for x, y in zip(ja, jb):
        x2 = {k: v for k, v in x.items() if k not in ("at", "at_minute")}
        y2 = {k: v for k, v in y.items() if k not in ("at", "at_minute")}
        if x2 != y2:
            return f"the change touches job {x['name']} beyond its time"
    return ""


def write_files(ops, before, after):
    """Make the ops folder's scope hold `after` (written, created, deleted), touching only the files that differ."""
    for k in sorted(set(before) | set(after)):
        p = lab_path(ops, k)
        if k not in after:
            if os.path.isfile(p):
                os.remove(p)
        elif before.get(k) != after[k]:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as fh:
                fh.write(after[k])


def _toml(b):
    try:
        return tomllib.loads(b.decode()) if b is not None else None
    except (tomllib.TOMLDecodeError, UnicodeDecodeError):
        return None


def _plist(b):
    try:
        return plistlib.loads(b) if b is not None else {}
    except (plistlib.InvalidFileException, ValueError):
        return {}


def jobs_touched(before, after):
    """The jobs a change touches (see the docstring), sorted: from the files before and after the change."""
    sched = os.path.join("running", "schedule") + os.sep
    scheds = {k: os.path.basename(k)[:-len(".plist")].rsplit(".", 1)[-1] for k in set(before) | set(after)
              if k.startswith(sched) and k.endswith(".plist")}
    every = set(scheds.values()) | {j["name"] for j in (_toml(after.get("MORNING.toml")) or {}).get("job", [])}
    out = set()
    for k in set(before) | set(after):
        b0, b1 = before.get(k), after.get(k)
        if b0 == b1:
            continue
        if k in scheds:
            out.add(scheds[k])
        elif k == "MORNING.toml":
            j0 = {j["name"]: j for j in (_toml(b0) or {}).get("job", [])}
            j1 = {j["name"]: j for j in (_toml(b1) or {}).get("job", [])}
            out |= {n for n in set(j0) | set(j1) if j0.get(n) != j1.get(n)}
        elif k in (os.path.join("running", "settings.toml"), os.path.join("running", "pointers.toml")):
            t0, t1 = _toml(b0), _toml(b1)
            if t0 is None or t1 is None:
                out |= every
                continue
            changed = {n for n in set(t0) | set(t1) if t0.get(n) != t1.get(n)}
            if k.endswith("settings.toml"):
                for sec in changed:
                    out |= set(SETTINGS_READ_BY.get(sec, every))
            else:
                for sk, job in scheds.items():
                    args = " ".join(str(x) for side in (before, after) for x in _plist(side.get(sk)).get("ProgramArguments", []))
                    if any("{" + n + "}" in args for n in changed):
                        out.add(job)
    return sorted(out)


def job_of(key):
    """The job an alert's key is about: its second field (A3:archive, A7:build:2026-09-11); A7:ledger is the paper job's."""
    f = key.split(":")
    return {"ledger": "paper"}.get(f[1], f[1]) if len(f) > 1 else ""


def window_problem(conf, t):
    """'' when t is inside the change window ([change] of MORNING.toml), else why not: no [[job]] due or running, from its
    start time to its start + max_minutes (an hourly job every hour, a daily one at its time)."""
    if not conf.get("change", {}).get("not_while_jobs_run", True):
        return ""
    for j in conf.get("job", []):
        if j["every"] == "hour":
            starts = [t.replace(minute=int(j["at_minute"]), second=0) + dt.timedelta(hours=k) for k in (-1, 0)]
        else:
            hh, mm = map(int, j["at"].split(":"))
            starts = [t.replace(hour=hh, minute=mm, second=0) + dt.timedelta(days=k) for k in (-1, 0)]
        for s0 in starts:
            e = s0 + dt.timedelta(minutes=j["max_minutes"])
            if s0 <= t < e:
                return (f"{t:%H:%M} is outside the change window: job {j['name']} is due or running from {s0:%H:%M} to "
                        f"{e:%H:%M} (MORNING.toml [change]: after the previous hour's seal, while no job is due or running)")
    return ""


def fp_path(ops):
    return os.path.join(ops, "changes", "RUNNING_FINGERPRINT.json")


def record_fp(ops, cid, step, now, fp):
    """The running files' fingerprint as change.py last left them: the configuration check compares the files with it."""
    os.makedirs(os.path.dirname(fp_path(ops)), exist_ok=True)
    with open(fp_path(ops), "w") as fh:
        json.dump({"fingerprint": fp, "change": cid, "step": step, "at": hb.stamp(now)}, fh)


def last_fp(ops):
    """(the record change.py wrote last, or None when it never wrote one; a problem when the record cannot be read)."""
    if not os.path.isfile(fp_path(ops)):
        return None, ""
    try:
        with open(fp_path(ops)) as fh:
            rec = json.load(fh)
        return rec, ("" if isinstance(rec, dict) and rec.get("fingerprint") else "the record of change.py's last write cannot be read")
    except (OSError, ValueError) as e:
        return None, f"the record of change.py's last write cannot be read: {e}"


# ---------- the configuration check ----------
def config_check(ops, lab):
    """The problems of the running files against MORNING.toml ([] when none)."""
    probs = []
    try:
        conf = morning.load(os.path.join(ops, "MORNING.toml"))
    except (OSError, tomllib.TOMLDecodeError) as e:
        return [f"MORNING.toml cannot be read: {e}"]
    R = nw.load_running(ops, lab)
    probs += R["problems"]
    jobs = {j["name"]: j for j in conf.get("job", [])}
    for name, j in jobs.items():
        p = R["jobs"].get(name)
        if p is None:
            probs.append(f"job {name}: no schedule in running/schedule")
            continue
        wrapped, runs, why = nw.launch(p, lab, R["pointers"])
        if not wrapped:
            probs.append(f"job {name}: its schedule does not run it through tools/heartbeat.py (no beats: the switch is blind)")
        if not runs:
            probs.append(f"job {name}: {why}")
        cal = p.get("StartCalendarInterval")
        cals = cal if isinstance(cal, list) else ([cal] if cal else [])
        if j["every"] == "hour":
            want = [{"Minute": int(j["at_minute"])}]
        else:
            hh, mm = map(int, j["at"].split(":"))
            want = [{"Hour": hh, "Minute": mm}]
        got = [{k: int(v) for k, v in c.items()} for c in cals]
        if got != want:
            probs.append(f"job {name}: scheduled at {got}, MORNING.toml expects {want}")
    for name, p in R["jobs"].items():
        if name not in jobs and not nw.launch(p, lab, R["pointers"])[0]:
            probs.append(f"schedule {name}: not run through tools/heartbeat.py")
    for tool, ver in (R["pointers"] or {}).items():
        if not os.path.isdir(os.path.join(lab, "released", tool, str(ver))):
            probs.append(f"pointer {tool} = {ver}: no such released version")
    st = R["settings"]
    req = morning.req_by_name(conf)
    if st is not None:
        pa = st.get("paper", {})
        fr = req.get("fresh values", {})
        for key in ("fresh_minutes", "venue_gap_pct"):
            if key in fr and float(pa.get(key, float("inf"))) > float(fr[key]):
                probs.append(f"settings paper.{key} = {pa.get(key)} is looser than the requirement's {fr[key]}")
    seal = jobs.get("seal")
    if seal:
        window_end = int(seal["at_minute"]) + int(seal["max_minutes"])     # minutes after midnight: the last hour sealed
        for name in ("build", "archive"):
            p = R["jobs"].get(name)
            c = (p or {}).get("StartCalendarInterval")
            c = c[0] if isinstance(c, list) and c else c
            if c and "Hour" in c and int(c["Hour"]) * 60 + int(c.get("Minute", 0)) < window_end:
                probs.append(f"job {name} starts at {int(c['Hour']):02d}:{int(c.get('Minute', 0)):02d}, inside the seal "
                             f"window (the day's last hour is sealed by 00:{window_end:02d})")
    g = req.get("guard")
    if g and R["perm_sha16"] != g.get("approved_sha16"):
        probs.append(f"permissions.json fingerprint {R['perm_sha16']} is not the approved {g.get('approved_sha16')}")
    rec, why = last_fp(ops)
    cur = fingerprint(scope_files(ops))
    if why:
        probs.append(why)
    elif rec and cur != rec["fingerprint"]:
        probs.append(f"running files edited outside change.py: their fingerprint is {cur}, the last change.py left is "
                     f"{rec['fingerprint']} ({rec.get('change')} {rec.get('step')} at {rec.get('at')})")
    return probs


# ---------- the ledger ----------
def default_ledger(lab):
    return os.path.join(lab, "docs", "CHANGES.md")


def ledger_rows(path):
    if not os.path.isfile(path):
        return []
    with open(path) as fh:
        text = fh.read()
    if SECTION not in text:
        return []
    rows = []
    for ln in text.split(SECTION, 1)[1].splitlines():
        if ln.startswith("## "):
            break
        if ln.startswith("| ") and not ln.startswith("| id ") and not ln.startswith("|---"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if len(cells) == len(COLS):
                rows.append(dict(zip(COLS, cells)))
    return rows


def ledger_add(path, row):
    text = ""
    if os.path.isfile(path):
        with open(path) as fh:
            text = fh.read()
    line = "| " + " | ".join(str(row.get(c, "")).replace("|", "/") for c in COLS) + " |\n"
    if SECTION not in text:
        text = text.rstrip("\n") + ("\n\n" if text else "") + SECTION + "\n\n" + (
            "One row per change to the running system (ops/running and the job times in ops/MORNING.toml), when it ends:\n"
            "kept after its first morning, taken back, or refused. Change fail rate and restore time: "
            "python3 tools/change.py rates.\n\n") + "| " + " | ".join(COLS) + " |\n" + "|" + "---|" * len(COLS) + "\n"
        text += line
    else:
        head, tail = text.split(SECTION, 1)
        lines = tail.splitlines(keepends=True)
        end = len(lines)
        for i, ln in enumerate(lines[1:], 1):
            if ln.startswith("## "):
                end = i
                break
        last = max((i for i in range(end) if lines[i].startswith("|")), default=end - 1)
        lines.insert(last + 1, line)
        text = head + SECTION + "".join(lines)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w") as fh:
        fh.write(text)


def rates(path):
    rows = ledger_rows(path)
    kept = [r for r in rows if r["result"] == "kept"]
    back = [r for r in rows if r["result"].startswith("taken back")]
    n = len(kept) + len(back)
    mins = [float(r["minutes on the change"]) for r in back if r["result"] == "taken back"]   # failed ways back restore nothing
    return {"changes": n, "kept": len(kept), "taken_back": len(back), "refused": sum(r["result"].startswith("refused") for r in rows),
            "change_fail_rate": round(len(back) / n, 4) if n else None,
            "mean_restore_minutes": round(sum(mins) / len(mins), 1) if mins else None,
            "ways_back_not_equal": sum(r["result"] == "taken back, NOT EQUAL" for r in rows)}


# ---------- the steps ----------
def cdir(ops, cid):
    return os.path.join(ops, "changes", cid)


def load_state(ops, cid):
    p = os.path.join(cdir(ops, cid), "state.json")
    if not os.path.isfile(p):
        raise SystemExit(f"REFUSED  no planned change {cid} in {os.path.join(ops, 'changes')}")
    with open(p) as fh:
        return json.load(fh)


def save_state(ops, st):
    os.makedirs(cdir(ops, st["id"]), exist_ok=True)
    with open(os.path.join(cdir(ops, st["id"]), "state.json"), "w") as fh:
        json.dump(st, fh, indent=1)


def kind_cell(st):
    return st["kind"] + (f" ({', '.join(st['fixes'])})" if st.get("fixes") else "")


def refuse(ledger, st, why):
    ledger_add(ledger, {"id": st["id"], "what": st["what"], "kind": kind_cell(st), "way back rehearsed": "yes" if st.get("rehearsed") else "no",
                        "applied (UTC)": "-", "first hour": "-", "first morning": "-", "result": f"refused: {why}",
                        "restored (UTC)": "-", "minutes on the change": "-"})
    return f"REFUSED  {st['id']}: {why}"


def plan(ops, path, now, ledger):
    with open(path, "rb") as fh:
        ch = tomllib.load(fh)
    for k in ("id", "what", "kind", "why"):
        if not ch.get(k):
            raise SystemExit(f"REFUSED  the change file has no {k}")
    if ch["kind"] not in ("normal", "fix"):
        raise SystemExit("REFUSED  kind is 'normal' or 'fix'")
    fixes = ch.get("fixes", [])
    st = {"id": ch["id"], "what": ch["what"], "kind": ch["kind"], "why": ch["why"], "planned": hb.stamp(now),
          "fixes": [str(x) for x in fixes] if isinstance(fixes, list) else []}
    if ch["kind"] == "fix":
        ids = [q["id"] for q in morning.load(os.path.join(ops, "MORNING.toml")).get("requirement", [])]
        if not isinstance(fixes, list) or not fixes:
            print(refuse(ledger, st, 'a fix names the requirement(s) it repairs (fixes = ["R3"]): this one names none'))
            return 3
        unknown = [x for x in st["fixes"] if x not in ids]
        if unknown:
            print(refuse(ledger, st, f"a fix names requirements MORNING.toml does not have: {', '.join(unknown)}"))
            return 3
    outside = [e["file"] for e in ch.get("edit", []) if not in_scope(e["file"], ops)]
    if outside:
        way_back = ch.get("way_back", "(none written: write the exact commands that undo it before pasting)")
        msg = (f"the change touches {', '.join(outside)}, outside the running files: a switch that needs administrator "
               f"rights cannot be rehearsed on a copy. It stays the owner's paste. Its way back: {way_back}")
        print(refuse(ledger, st, "owner's paste (cannot be rehearsed on a copy)"))
        print(msg)
        return 3
    if not ch.get("edit"):
        raise SystemExit("REFUSED  the change has no [[edit]]")
    extra = sorted({e["file"] for e in ch["edit"] if e["file"].startswith("lab:")})
    before = scope_files(ops, extra)
    try:
        after = new_files(before, ch["edit"])
    except ValueError as e:
        print(refuse(ledger, st, str(e)))
        return 3
    for f, req in FINGERPRINTED.items():      # a change to a fingerprinted file moves its approved fingerprint with it
        if f in after and before.get(f) != after.get(f) and "MORNING.toml" in after:
            after["MORNING.toml"] = with_approved(after["MORNING.toml"], req, hashlib.sha256(after[f]).hexdigest()[:16])
    mb, ma = before.get("MORNING.toml", b""), after.get("MORNING.toml", b"")
    if approved_only(mb, ma):
        ma = mb
    why_not = morning_moves_only_job_times(mb, ma)
    if why_not:
        print(refuse(ledger, st, why_not))
        return 3
    st.update({"edits": ch["edit"], "before": fingerprint(before), "after": fingerprint(after), "lab_files": extra,
               "touches": sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k)),
               "jobs_touched": jobs_touched(before, after)})
    save_state(ops, st)
    print(f"PLANNED  {st['id']}: {st['what']} ({len(st['touches'])} file(s): {', '.join(st['touches'])}; jobs touched: "
          f"{', '.join(st['jobs_touched']) or 'none'}); before {st['before']}, after {st['after']}. Next: rehearse the way back.")
    return 0


def rehearse(ops, cid, now):
    """Apply the change to a copy, take it back there, and compare: the way back is proven before the change is made."""
    st = load_state(ops, cid)
    tmp = tempfile.mkdtemp(prefix="change_rehearse_")
    try:
        cp = os.path.join(tmp, "ops")
        os.makedirs(cp)
        shutil.copytree(os.path.join(ops, "running"), os.path.join(cp, "running"))
        for name in ("MORNING.toml", "LIMITS.toml"):
            if os.path.isfile(os.path.join(ops, name)):
                shutil.copy2(os.path.join(ops, name), os.path.join(cp, name))
        extra = st.get("lab_files", [])
        for k in extra:                       # the lab's files beside the copy, as beside the ops folder
            if os.path.isfile(lab_path(ops, k)):
                os.makedirs(os.path.dirname(lab_path(cp, k)), exist_ok=True)
                shutil.copy2(lab_path(ops, k), lab_path(cp, k))
        b = scope_files(cp, extra)
        saved = {k: b[k] for k in st["touches"] if k in b}
        a = new_files(b, st["edits"])
        write_files(cp, b, a)
        got_after = fingerprint(scope_files(cp, extra))
        cur = scope_files(cp, extra)
        restored = {k: v for k, v in cur.items() if k not in st["touches"]}
        restored.update(saved)
        write_files(cp, cur, restored)
        got_back = fingerprint(scope_files(cp, extra))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    ok = got_back == st["before"] and got_after == st["after"]
    st["rehearsal"] = {"at": hb.stamp(now), "after": got_after, "back": got_back, "ok": ok}
    st["rehearsed"] = ok
    save_state(ops, st)
    print(f"{'REHEARSED' if ok else 'FAILED'}  {cid}: on a copy, the change gives {got_after}, the way back gives "
          f"{got_back} (before: {st['before']})")
    return 0 if ok else 1


def apply(ops, cid, now, ledger):
    st = load_state(ops, cid)
    if not st.get("rehearsed"):
        print(refuse(ledger, st, "no rehearsed way back"))
        return 3
    conf = morning.load(os.path.join(ops, "MORNING.toml"))
    why = window_problem(conf, now)
    if why:
        print(refuse(ledger, st, why))
        return 3
    cur = scope_files(ops, st.get("lab_files", []))
    if fingerprint(cur) != st["before"]:
        print(refuse(ledger, st, f"the running files changed since the plan ({fingerprint(cur)}, planned on {st['before']})"))
        return 3
    gone = morning.spent(ops, conf, now.strftime("%Y-%m-%d"), asof=now)
    if gone and st["kind"] != "fix":
        print(refuse(ledger, st, f"the month's budget is spent for {', '.join(gone)} (the mornings judged by "
                                 f"{hb.stamp(now)}): only a fix naming one of them until it is not"))
        return 3
    if gone and not set(st.get("fixes", [])) & set(gone):
        print(refuse(ledger, st, f"the month's budget is spent for {', '.join(gone)}, and this fix names "
                                 f"{', '.join(st.get('fixes', [])) or 'none'}: a fix while the budget is spent repairs a spent requirement"))
        return 3
    os.makedirs(os.path.join(cdir(ops, cid), "before"), exist_ok=True)
    st["saved"] = {}
    for k in st["touches"]:
        if k in cur:
            name = k.replace(os.sep, "__")
            with open(os.path.join(cdir(ops, cid), "before", name), "wb") as fh:
                fh.write(cur[k])
            st["saved"][k] = name
    write_files(ops, cur, new_files(cur, st["edits"]))
    st["applied"] = hb.stamp(now)
    st["applied_fp"] = fingerprint(scope_files(ops, st.get("lab_files", [])))
    record_fp(ops, cid, "apply", now, st["applied_fp"])
    save_state(ops, st)
    print(f"APPLIED  {cid} at {st['applied']} ({st['applied_fp']}). Next: check at the first hour, at any page in the night "
          f"about {', '.join(st.get('jobs_touched', [])) or 'a job it touched (it touches none)'}, and at the first morning.")
    return 0


def first_whole_day(applied):
    """The first UTC day that the change ran for from its start: the day after the change, or the same day when the
    change was made at 00:00."""
    d = applied.replace(hour=0, minute=0, second=0)
    return d if d == applied else d + dt.timedelta(days=1)


def check(ops, cid, now, night, lab, ledger):
    st = load_state(ops, cid)
    if "applied" not in st or st.get("ended"):
        raise SystemExit(f"REFUSED  {cid} is not applied and open")
    if night and st.get("first hour") != "pass":
        raise SystemExit(f"REFUSED  {cid}: the first-morning check needs the first-hour check passed first")
    probs = config_check(ops, lab)
    res = {"at": hb.stamp(now), "config": probs}
    touched = st.get("jobs_touched", [])
    res["pages"] = [f"page {r['utc']} {r['key']}: {r['detail']} (a job the change touched)" for r in alerts.rows(ops)
                    if r["state"] == "open" and r["level"] == "page" and st["applied"] < r["utc"] <= hb.stamp(now)
                    and job_of(r["key"]) in touched]
    if night:
        day = first_whole_day(hb.parse(st["applied"])).strftime("%Y-%m-%d")
        rows = [r for r in morning.history(ops) if r["day"] == day]
        if not rows:
            res["morning"] = [f"no morning page for {day} yet: the first morning check cannot be made"]
        else:
            res["morning"] = [f"{r['id']} {r['status']} ({r['value']})" for r in rows if r["status"] != "MET"]
            want = [q["id"] for q in morning.load(os.path.join(ops, "MORNING.toml")).get("requirement", [])]
            res["morning"] += [f"{q} not on the morning page" for q in want if q not in {r["id"] for r in rows}]
        res["morning_day"] = day
    ok = not probs and not res.get("morning") and not res["pages"]
    res["ok"] = ok
    st.setdefault("checks", []).append(res)
    which = "first morning" if night else ("night" if st.get("first hour") == "pass" else "first hour")
    st[which] = "pass" if ok else "FAIL"
    if which == "night" and not ok:
        st["night failed at"] = hb.stamp(now)
    save_state(ops, st)
    for p in probs + res.get("morning", []) + res["pages"]:
        print(f"  {p}")
    if ok and night:
        st["ended"] = "kept"
        save_state(ops, st)
        ledger_add(ledger, row_of(st, "kept"))
        print(f"KEPT     {cid}: the first hour and the first morning ({res['morning_day']}) pass")
        return 0
    print(f"{'PASS' if ok else 'FAIL'}     {cid}: the {which} check" + ("" if ok else f". Take it back: python3 tools/change.py back {cid} --ops {ops}"))
    return 0 if ok else 1


def row_of(st, result, restored="-", minutes="-"):
    fh = st.get("first hour", "-") + (f"; FAIL in the night at {st['night failed at']}" if st.get("night failed at") else "")
    return {"id": st["id"], "what": st["what"], "kind": kind_cell(st), "way back rehearsed": "yes" if st.get("rehearsed") else "no",
            "applied (UTC)": st.get("applied", "-"), "first hour": fh,
            "first morning": st.get("first morning", "-"), "result": result, "restored (UTC)": restored,
            "minutes on the change": minutes}


def back(ops, cid, now, ledger):
    st = load_state(ops, cid)
    if "applied" not in st or st.get("ended"):
        raise SystemExit(f"REFUSED  {cid} is not applied and open")
    cur = scope_files(ops, st.get("lab_files", []))
    restored = {k: v for k, v in cur.items() if k not in st["touches"]}
    for k, name in st["saved"].items():
        with open(os.path.join(cdir(ops, cid), "before", name), "rb") as fh:
            restored[k] = fh.read()
    write_files(ops, cur, restored)
    fp = fingerprint(scope_files(ops, st.get("lab_files", [])))
    ok = fp == st["before"]
    record_fp(ops, cid, "back", now, st["before"])        # what the way back had to give: any other file is not change.py's
    mins = round((now - hb.parse(st["applied"])).total_seconds() / 60, 1)
    res = "taken back" if ok else "taken back, NOT EQUAL"   # a way back that did not return the files is not a restore
    st.update({"back": hb.stamp(now), "back_fp": fp, "back_ok": ok, "ended": res})
    save_state(ops, st)
    ledger_add(ledger, row_of(st, res, hb.stamp(now), mins))
    print(f"{'BACK' if ok else 'BACK, NOT EQUAL'}     {cid}: the running files are {fp} (before the change: {st['before']}); "
          f"{mins} minutes on the change")
    return 0 if ok else 1


def record(ops, rel, why, now, ledger):
    """The owner records a hand edit of a fingerprinted file: its new fingerprint becomes the approved one in
    MORNING.toml, and the ledger gets a row naming the old and the new. Nothing else changes."""
    rel = os.path.normpath(rel)
    if rel not in FINGERPRINTED:
        raise SystemExit(f"REFUSED  record is for {', '.join(FINGERPRINTED)} only")
    mp = os.path.join(ops, "MORNING.toml")
    with open(os.path.join(ops, rel), "rb") as fh:
        new = hashlib.sha256(fh.read()).hexdigest()[:16]
    with open(mp, "rb") as fh:
        mb = fh.read()
    req = FINGERPRINTED[rel]
    old = next((r.get("approved_sha16") for r in tomllib.loads(mb.decode()).get("requirement", []) if r.get("name") == req), None)
    if old == new:
        print(f"NOTHING  {rel} already has the approved fingerprint {new}")
        return 0
    with open(mp, "wb") as fh:
        fh.write(with_approved(mb, req, new))
    stamp = hb.stamp(now)
    ledger_add(ledger, {"id": f"record-{os.path.basename(rel)}-{stamp}", "what": f"hand edit of {rel} recorded by the owner: {why} "
                        f"(fingerprint {old} -> {new})", "kind": "recorded", "way back rehearsed": "no", "applied (UTC)": stamp,
                        "first hour": "-", "first morning": "-", "result": "recorded", "restored (UTC)": "-", "minutes on the change": "-"})
    print(f"RECORDED  {rel}: approved fingerprint {old} -> {new}, in MORNING.toml and the ledger")
    return 0


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("plan", "rehearse", "apply", "check", "back", "config", "rates", "record"):
        sys.exit(__doc__)

    def opt(k, default=None):
        return a[a.index(k) + 1] if k in a else default
    lab = opt("--lab", os.path.dirname(TOOLS))
    ledger = opt("--ledger", default_ledger(lab))
    if a[0] == "rates":
        print(json.dumps(rates(ledger)))
        return 0
    ops = opt("--ops")
    if not ops:
        sys.exit(__doc__)
    now = hb.parse(opt("--now")) if "--now" in a else hb.utc_now()
    if a[0] == "config":
        probs = config_check(ops, lab)
        for p in probs:
            print(f"  {p}")
        print(f"{len(probs)} problem(s)")
        return 1 if probs else 0
    if a[0] == "record":
        if not opt("--why"):
            sys.exit("REFUSED  --why <the owner's reason> is needed")
        return record(ops, a[1], opt("--why"), now, ledger)
    if a[0] == "plan":
        return plan(ops, a[1], now, ledger)
    if a[0] == "rehearse":
        return rehearse(ops, a[1], now)
    if a[0] == "apply":
        return apply(ops, a[1], now, ledger)
    if a[0] == "check":
        return check(ops, a[1], now, "--night" in a, lab, ledger)
    return back(ops, a[1], now, ledger)


if __name__ == "__main__":
    sys.exit(main())
