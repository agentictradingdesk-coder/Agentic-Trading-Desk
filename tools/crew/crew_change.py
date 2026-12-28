#!/usr/bin/env python3
"""Maestro's changes to how the crew works: applied from its change file, kept as one git commit with its reason and
evidence, taken back when the day after is worse (card tools/cards/crew_change.md).

usage: python3 tools/crew_change.py apply <id> [--now <UTC>]       apply ops/changes/proposed/<id>.toml; exit 2 refused
       python3 tools/crew_change.py back <id> --why <text> [--now <UTC>]   revert one change's commit
       python3 tools/crew_change.py judge [--now <UTC>]             each change a day old: kept, or taken back
       python3 tools/crew_change.py list                            every change and its state
why: Maestro makes the crew changes itself: accurate, truthful, tidy and fast.
A change file (TOML): id, what, why, member (a member of team.toml [inbox] members, or "crew"), evidence (lab paths),
and [[edit]] blocks, each with file and either replace + with (old text found once) or add (appended at the end).
Only a member's role file (below its front matter), prompts/start_inbox.md, a skill's SKILL.md, or the title, text and
time of an existing [[inbox.duty]] in team.toml can change; never a text that holds a limit (never, refuse, only the
owner, BLOCKED, may not, must not, do not): a change adds or sharpens a rule, it never takes one away.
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
import datetime
import fnmatch
import glob
import os
import re
import shutil
import subprocess
import sys
import tomllib

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
import inbox  # noqa: E402  (reuse: cfg, ledger_rows, the clock's format)
import session_record  # noqa: E402  (reuse: the record names and their refused steps)

LAB = inbox.LAB
CH = os.path.join(LAB, "ops", "changes")
LEDGER = os.path.join(CH, "LEDGER.tsv")
COLS = ("time", "id", "member", "event", "commit", "detail")
ID = re.compile(r"[A-Za-z0-9-]+")
LIMIT = re.compile(r"\bnever\b|\brefus|only the owner|\bBLOCKED\b|\bmay not\b|\bmust not\b|\bdo not\b|\bdon't\b", re.I)
DUTY_KEYS = ("title", "text", "every_hour_at", "daily_at")       # what a change may set in a duty (R2)
DAY = datetime.timedelta(hours=24)


class Refused(Exception):
    pass


# ---------- the ledger ----------
def rows():
    if not os.path.isfile(LEDGER):
        return []
    with open(LEDGER, encoding="utf-8") as fh:
        return [dict(zip(COLS, ln.rstrip("\n").split("\t"))) for ln in fh.readlines()[1:] if ln.count("\t") == len(COLS) - 1]


def log(now, cid, member, event, commit, detail):
    os.makedirs(CH, exist_ok=True)
    new = not os.path.isfile(LEDGER)
    with open(LEDGER, "a", encoding="utf-8") as fh:
        if new:
            fh.write("\t".join(COLS) + "\n")
        fh.write("\t".join(" ".join(str(x).split()) for x in (inbox.iso(now), cid, member, event, commit, detail)) + "\n")


def git(*a):
    return subprocess.run(["git", "-c", "commit.gpgsign=false", *a], cwd=LAB, capture_output=True, text=True, stdin=subprocess.DEVNULL)


# ---------- what may change (R2) ----------
def front(text):
    m = re.match(r"---\n.*?\n---\n", text, re.S)
    return m.group(0) if m else ""


def allowed(rel, members):
    return (any(rel == f".claude/agents/{m}.md" for m in members) or rel == "prompts/start_inbox.md"
            or fnmatch.fnmatch(rel, ".claude/skills/*/SKILL.md") and rel.count("/") == 3 or rel == "team.toml")


def duties_only(old_text, new_text):
    """team.toml: everything but the title, text and time of the existing duties stays as it was (R2, R3)."""
    try:
        a, b = tomllib.loads(old_text), tomllib.loads(new_text)
    except tomllib.TOMLDecodeError as e:
        raise Refused(f"team.toml would not load: {e}") from e
    da, db = a.get("inbox", {}).pop("duty", []), b.get("inbox", {}).pop("duty", [])
    if a != b:
        raise Refused("team.toml: only the title, text and time of a duty can change; this changes another setting")
    if len(da) != len(db):
        raise Refused("team.toml: a change may not add or remove a duty")
    for x, y in zip(da, db):
        if {k: v for k, v in x.items() if k not in DUTY_KEYS} != {k: v for k, v in y.items() if k not in DUTY_KEYS}:
            raise Refused(f"team.toml: duty {x.get('name')}: only its title, text and time can change")
        if "every_hour_at" in y and not (isinstance(y["every_hour_at"], int) and 0 <= y["every_hour_at"] <= 59):
            raise Refused(f"team.toml: duty {y.get('name')}: every_hour_at must be a minute 0-59")
        if "daily_at" in y and not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", str(y["daily_at"])):
            raise Refused(f"team.toml: duty {y.get('name')}: daily_at must be HH:MM")
        for k in ("title", "text"):
            if k in y and not (isinstance(y[k], str) and y[k].strip()):
                raise Refused(f"team.toml: duty {y.get('name')}: its {k} must be words, not empty")


def read_change(cid, members):
    if not ID.fullmatch(cid):
        raise Refused(f"the id {cid!r} is not letters, digits and -")
    p = os.path.join(CH, "proposed", cid + ".toml")
    if not os.path.isfile(p):
        raise Refused(f"no change file ops/changes/proposed/{cid}.toml")
    try:
        with open(p, "rb") as fh:
            c = tomllib.load(fh)
    except tomllib.TOMLDecodeError as e:
        raise Refused(f"the change file does not load: {e}") from e
    if c.get("id") != cid:
        raise Refused(f"the change file's id {c.get('id')!r} is not its name {cid!r}")
    for k in ("what", "why"):
        if not str(c.get(k, "")).strip():
            raise Refused(f"the change has no {k}")
    if c.get("member") not in list(members) + ["crew"]:
        raise Refused(f"member {c.get('member')!r} is not a member of team.toml [inbox] members, nor crew")
    ev = c.get("evidence")
    if not isinstance(ev, list) or not ev:
        raise Refused("the change names no evidence file")
    for e in ev:
        if not isinstance(e, str) or os.path.isabs(e) or ".." in e.split("/") or not os.path.exists(os.path.join(LAB, e)):
            raise Refused(f"evidence {e!r} is not a lab path that exists")
    if not isinstance(c.get("edit"), list) or not c["edit"]:
        raise Refused("the change has no [[edit]]")
    return p, c


def plan(c, members):
    """The new text of each file, or Refused (R1, R2)."""
    new = {}
    for k, e in enumerate(c["edit"], 1):
        rel = str(e.get("file", ""))
        if os.path.isabs(rel) or ".." in rel.split("/") or not allowed(rel, members):
            raise Refused(f"edit {k}: {rel!r} is not a file a change may touch (a member's role, prompts/start_inbox.md, "
                          "a skill, or a duty in team.toml)")
        path = os.path.join(LAB, rel)
        if rel not in new:
            if not os.path.isfile(path):
                raise Refused(f"edit {k}: {rel} does not exist")
            with open(path, encoding="utf-8") as fh:
                new[rel] = fh.read()
        text = new[rel]
        if "replace" in e and "with" in e and "add" not in e:
            old = str(e["replace"])
            if not old or text.count(old) != 1:
                raise Refused(f"edit {k}: the text to replace is found {text.count(old) if old else 0} times in {rel}, not once")
            if LIMIT.search(old):
                raise Refused(f"edit {k}: the text to replace holds a limit ({LIMIT.search(old).group(0)!r}): a change may "
                              "add or sharpen a rule, never take one away")
            text = text.replace(old, str(e["with"]), 1)
        elif "add" in e and "replace" not in e and "with" not in e:
            text = text + ("" if text.endswith("\n") else "\n") + str(e["add"]).rstrip("\n") + "\n"
        else:
            raise Refused(f"edit {k}: give replace and with, or add")
        new[rel] = text
    return new


def apply(cid, now):
    c0 = inbox.cfg()
    members = list(c0["members"])
    if any(r["id"] == cid for r in rows()):
        raise Refused(f"change {cid} is already in ops/changes/LEDGER.tsv")
    p, c = read_change(cid, members)
    new = plan(c, members)
    files = sorted(new)
    dirty = git("status", "--porcelain", "--", *files)
    if dirty.returncode != 0 or dirty.stdout.strip():
        raise Refused(f"uncommitted changes in {', '.join(files)} (or no git): commit or clear them first "
                      f"({(dirty.stdout or dirty.stderr).strip()[:200]})")
    olds = {}
    for rel in files:
        with open(os.path.join(LAB, rel), encoding="utf-8") as fh:
            olds[rel] = fh.read()
        if rel.startswith(".claude/agents/") and front(new[rel]) != front(olds[rel]):
            raise Refused(f"{rel}: the front matter (name, tools, model) never changes")
        if rel == "team.toml":
            duties_only(olds[rel], new[rel])
    try:
        for rel in files:                                            # each whole: a temporary file, then a rename (R3)
            tmp = os.path.join(LAB, rel + ".crew_change.tmp")
            with open(tmp, "w", encoding="utf-8") as fh:
                fh.write(new[rel])
            os.replace(tmp, os.path.join(LAB, rel))
        msg = f"crew change {cid} (Maestro): {c['what']}. Why: {c['why']}. Evidence: {', '.join(c['evidence'])}"
        for args in (("add", "--", *files), ("commit", "-q", "-m", msg, "--", *files)):
            g = git(*args)
            if g.returncode != 0:
                raise Refused(f"git {args[0]} failed: {(g.stderr or g.stdout).strip()[:300]}")
        commit = git("rev-parse", "--short=12", "HEAD").stdout.strip()
    except Exception as e:  # noqa: BLE001  (whatever failed, every file goes back: R3)
        for rel in files:
            with open(os.path.join(LAB, rel), "w", encoding="utf-8") as fh:
                fh.write(olds[rel])
            if os.path.exists(os.path.join(LAB, rel + ".crew_change.tmp")):
                os.remove(os.path.join(LAB, rel + ".crew_change.tmp"))
        git("reset", "-q", "--", *files)
        raise e if isinstance(e, Refused) else Refused(f"after writing, a check failed ({type(e).__name__}: {e}); every file put back") from e
    log(now, cid, c["member"], "applied", commit, c["what"])
    os.makedirs(os.path.join(CH, "applied"), exist_ok=True)
    shutil.move(p, os.path.join(CH, "applied", cid + ".toml"))
    print(f"crew_change: applied {cid} as commit {commit}: {c['what']} ({', '.join(files)})")
    return 0


def back(cid, why, now):
    mine = [r for r in rows() if r["id"] == cid]
    ap = next((r for r in mine if r["event"] == "applied"), None)
    if ap is None:
        raise Refused(f"no applied change {cid} in ops/changes/LEDGER.tsv")
    if any(r["event"] == "back" for r in mine):
        raise Refused(f"change {cid} was already taken back")
    files = [f for f in git("show", "--name-only", "--format=", ap["commit"]).stdout.split() if f]
    if not files:
        raise Refused(f"commit {ap['commit']} of change {cid} not found in git")
    later = git("diff", "--name-only", ap["commit"], "HEAD", "--", *files).stdout.strip()
    dirty = git("status", "--porcelain", "--", *files).stdout.strip()
    if later or dirty:
        raise Refused(f"{later or dirty} changed since change {cid}: taking it back would undo that too; take back the later change "
                      "first, or ask the owner")
    g = git("revert", "--no-edit", ap["commit"])
    if g.returncode != 0:
        git("revert", "--abort")
        raise Refused(f"git revert failed: {(g.stderr or g.stdout).strip()[:300]}")
    commit = git("rev-parse", "--short=12", "HEAD").stdout.strip()
    log(now, cid, ap["member"], "back", commit, why)
    src = os.path.join(CH, "applied", cid + ".toml")
    if os.path.isfile(src):
        os.makedirs(os.path.join(CH, "back"), exist_ok=True)
        shutil.move(src, os.path.join(CH, "back", cid + ".toml"))
    print(f"crew_change: took back {cid} (commit {commit}): {why}")
    return 0


def trouble(members, a, b):
    """Failed runs, held lines, runs with no Result line and refused steps of these members in [a, b) (R6)."""
    n = 0
    for r in inbox.ledger_rows():
        t = inbox.parse_iso(r["time"])
        if r["member"] not in members or not (a <= t < b):
            continue
        if r["event"] in ("failed", "held"):
            n += 1
        elif r["event"] == "done" and r["task"].startswith("inbox-"):
            hb = os.path.join(LAB, "work", r["task"], "HANDBACK.txt")
            text = inbox._text(hb) if os.path.isfile(hb) else ""
            n += not any(line.startswith("Result:") for line in text.splitlines())
    for p in glob.glob(os.path.join(LAB, "work", "*", "records", "*.jsonl")):
        m = session_record.STAMP.fullmatch(os.path.basename(p))
        if m and m.group(2) in members:
            t = datetime.datetime.strptime(m.group(1), "%Y%m%dT%H%M%SZ").replace(tzinfo=datetime.timezone.utc)
            if a <= t < b:
                n += len(session_record.refusals(p))
    return n


def judge(now):
    members = list(inbox.cfg()["members"])
    done = {r["id"] for r in rows() if r["event"] in ("kept", "back")}
    for r in [r for r in rows() if r["event"] == "applied" and r["id"] not in done]:
        t = inbox.parse_iso(r["time"])
        if now - t < DAY:
            continue
        who = members if r["member"] == "crew" else [r["member"]]
        before, after = trouble(who, t - DAY, t), trouble(who, t, t + DAY)
        counts = f"{before} before, {after} after (failed runs, held lines, runs with no Result line, refused steps)"
        if after > before:
            try:
                back(r["id"], f"the day after was worse: {counts}", now)
            except Refused as e:
                print(f"crew_change: {r['id']} was worse the day after but cannot be taken back: {e}")
                log(now, r["id"], r["member"], "worse", "-", f"{counts}; not taken back: {e}")
        else:
            log(now, r["id"], r["member"], "kept", "-", counts)
            print(f"crew_change: kept {r['id']}: {counts}")
    return 0


def show():
    state = {}
    for r in rows():
        state.setdefault(r["id"], {})[r["event"]] = r
    for cid, ev in state.items():
        ap = ev.get("applied", {})
        last = next((e for e in ("back", "kept", "worse") if e in ev), "applied")
        print(f"{cid}\t{last}\t{ap.get('time', '-')}\t{ap.get('member', '-')}\t{ap.get('detail', '-')}")
    return 0


def main(a):
    now = None
    if "--now" in a:
        i = a.index("--now")
        try:
            now = inbox.parse_iso(a[i + 1])
        except (IndexError, ValueError):
            return inbox.refuse("--now must be YYYY-MM-DDTHH:MM:SSZ")
        a = a[:i] + a[i + 2:]
    now = inbox.utc(now)
    try:
        if len(a) == 2 and a[0] == "apply":
            return apply(a[1], now)
        if len(a) == 4 and a[0] == "back" and a[2] == "--why" and a[3].strip():
            return back(a[1], a[3], now)
        if a == ["judge"]:
            return judge(now)
        if a == ["list"]:
            return show()
    except Refused as e:
        print(f"crew_change: REFUSED: {e}", file=sys.stderr)
        return 2
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
