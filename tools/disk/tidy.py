#!/usr/bin/env python3
"""Tidy: what the crew's work leaves behind, measured; what may go, decided by written rules; every delete in two steps.

usage: python3 tools/tidy.py report [--log]       sizes per area (bytes on disk), free space, growth, days until full,
                                                  and result files nothing reads
       python3 tools/tidy.py plan                 a dry run: what the rules would move to the trash, what they keep, why;
                                                  writes ops/tidy/PLAN_<stamp>.tsv and changes nothing else
       python3 tools/tidy.py check                the rules in team.toml [tidy] are well formed and touch no kept path
       python3 tools/tidy.py trash <plan.tsv>     the owner: moves the plan's paths into .trash/<stamp>/, each checked again
       python3 tools/tidy.py restore <stamp>      the owner: puts a trashed batch back where it was
       python3 tools/tidy.py empty [--yes]        the owner: deletes the trashed batches older than [tidy] trash_days
why: book chapter 30
A path goes only if every one of these holds: a rule in team.toml [tidy] covers it (what it is, who owns it, how it is made
again); it is not on the never list and holds no file git tracks; its NEWEST file inside is older than the rule's keep_days
(a folder's own date says nothing about what was written inside it); no tracked file names it (a report, a saved command, a
test); no running program has it open. Sizes are bytes on disk (allocated blocks), not file lengths. Links are never
followed: a link is moved, never what it points to. The trash is locked against agents (sandbox, deny rule, guard), so
trash, restore and empty run in the owner's own terminal; the agents' share is the report and the plan.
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
import datetime as dt
import fnmatch
import os
import shutil
import subprocess
import sys

LAB = os.path.dirname(os.path.dirname(_TOOLFILE))
sys.path.insert(0, os.path.join(LAB, "tools"))
import team  # noqa: E402

# Never in any rule, whatever team.toml says: the data link, released tools, the records and questions, the lessons, the
# docs, the rules and settings, git itself, the trash and the archive.
NEVER = ["data", "data/**", "released/**", "work/*/records/**", "work/*/QUESTION.md", "work/*/SEAL.json", "work/*/REPORT.md",
         "work/*/PROGRESS.md", "work/*/CLOSE.md", "lessons/**", "docs/**", ".git/**", ".claude/**", "tools/**", "prompts/**",
         "crew/**", "AGENTS.md", "CLAUDE.md", "team.toml", ".mcp.json", ".trash", ".trash/**", "ops/tidy/**",
         # the archive's sealed copies leave only through tools/archive.py drop, once their period is over (found by the
         # book's review: an ordinary rule could reach them without reading their period)
         "archive", "archive/**"]
# Kept although they sit inside a leftover area: the run files of programs running now (tools/run_budget.py). A rule may
# cover their area; the plan keeps them.
KEEP_INSIDE = ["scratch/.budget_runs", "scratch/.budget_runs/**"]
TEXT = (".py", ".sh", ".md", ".toml", ".json", ".jsonl", ".csv", ".tsv", ".txt", ".yml", ".yaml")
NOW = dt.datetime.now(dt.timezone.utc)


def stamp():
    return NOW.strftime("%Y%m%dT%H%M%SZ")


def match(rel, pattern):
    """rel matches pattern segment by segment; '*' stays inside one segment, '**' spans any number of them."""
    r, p = rel.split("/"), pattern.split("/")

    def go(i, j):
        if j == len(p):
            return i == len(r)
        if p[j] == "**":
            return any(go(k, j + 1) for k in range(i, len(r) + 1))
        return i < len(r) and fnmatch.fnmatchcase(r[i], p[j]) and go(i + 1, j + 1)
    return go(0, 0)


def never(rel):
    return any(match(rel, n) for n in NEVER + KEEP_INSIDE)


# Records kept for a number of years (team.toml [retention]; book chapter 52): a path that is a record, lies inside
# one or holds one is never moved while it is inside its period, unless the archive (tools/archive.py) holds a sealed copy
# of every record in it that reads back equal to it now. No [tidy] rule may reach a record (check).
ARCHIVE_INDEX = "archive/SEALED.tsv"
RETAINED_AREA = "[retention] archived"     # the area of a plan row the archive step writes for a working copy it sealed


def retention():
    r = team.load(LAB).get("retention", {})
    return r, r.get("kind", [])


def record_kind(rel):
    """The [retention] kind that rel is, lies inside, or holds; None when it is no record."""
    _, kinds = retention()
    parts = rel.split("/")
    for k in kinds:
        if any(match("/".join(parts[:i]), p) for p in k.get("paths", []) for i in range(1, len(parts) + 1)):
            return k
    full = os.path.join(LAB, rel)
    if os.path.isdir(full) and not os.path.islink(full):
        for sub, _ in walk(full):
            for k in kinds:
                if any(match(sub, p) for p in k.get("paths", [])):
                    return k
    return None


def _sha(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def archived_equal(rel):
    """Every file at rel has a sealed copy in the archive, and the copy and the file both read back equal to its
    fingerprint now."""
    idx = os.path.join(LAB, ARCHIVE_INDEX)
    full = os.path.join(LAB, rel)
    if not os.path.isfile(idx) or not os.path.lexists(full):
        return False
    with open(idx, newline="") as f:
        sealed = {r["path"]: r for r in csv.DictReader(f, delimiter="\t")}
    files = [rel] if not os.path.isdir(full) else [s for s, st in walk(full) if not os.path.isdir(os.path.join(LAB, s))]
    for p in files:
        r = sealed.get(p)
        copy = os.path.join(LAB, r["copy"]) if r else ""
        if not r or not os.path.isfile(copy) or _sha(copy) != r["sha256"] or _sha(os.path.join(LAB, p)) != r["sha256"]:
            return False
    return bool(files)


def held(rel):
    """Why rel may not be moved because of [retention], or None."""
    k = record_kind(rel)
    if k is None or archived_equal(rel):
        return None
    return (f"a record [retention] keeps {k.get('years')} years ({k.get('kind')}); it leaves the working copy only through "
            "the archive step (tools/archive.py), once a sealed copy reads back equal")


def walk(root):
    """Every path under root, never following a link; yields (relative path, lstat)."""
    for d, dirs, files in os.walk(root, followlinks=False):
        rel_d = os.path.relpath(d, LAB).replace(os.sep, "/")
        dirs[:] = [x for x in dirs if not (rel_d == "." and x in (".git", ".trash"))]
        for name in dirs + files:
            p = os.path.join(d, name)
            yield os.path.relpath(p, LAB).replace(os.sep, "/"), os.lstat(p)


def measure(path):
    """(bytes on disk, number of files, newest change as UTC datetime) of a file, link or folder, links not followed."""
    st = os.lstat(path)
    used, n, newest = st.st_blocks * 512, 1, st.st_mtime
    if os.path.isdir(path) and not os.path.islink(path):
        for d, dirs, files in os.walk(path, followlinks=False):
            for name in dirs + files:
                s = os.lstat(os.path.join(d, name))
                used += s.st_blocks * 512
                n += 1
                newest = max(newest, s.st_mtime)
    return used, n, dt.datetime.fromtimestamp(newest, dt.timezone.utc)


def git(*args):
    return subprocess.run(["git", "-C", LAB, *args], capture_output=True, text=True)


def tracked():
    r = git("ls-files", "-z")
    return [x for x in r.stdout.split("\0") if x] if r.returncode == 0 else []


def tracked_text(files):
    """The text of every tracked text file outside the never-read places, to find who names a path."""
    out = []
    for f in files:
        if f.endswith(TEXT) and not f.startswith("ops/tidy/"):
            try:
                with open(os.path.join(LAB, f), errors="replace") as fh:
                    out.append((f, fh.read()))
            except OSError:
                pass
    return out


def _keys(rel):
    """The ways a tracked file can name rel: its path from the project root, and, inside a study, its path from the
    study's folder (results/run_014.csv) when that has at least two parts, so a lone word like 'scratch' names nothing."""
    keys = {rel}
    parts = rel.split("/")
    if len(parts) > 3 and parts[0] == "work":
        keys.add("/".join(parts[2:]))
    return keys


def named_by(rel, texts):
    """The tracked files that name rel, or a file inside it."""
    full = os.path.join(LAB, rel)
    wanted = [rel]
    if os.path.isdir(full) and not os.path.islink(full):
        for d, _, fs in os.walk(full, followlinks=False):
            for x in fs:
                wanted.append(os.path.relpath(os.path.join(d, x), LAB).replace(os.sep, "/"))
                if len(wanted) > 2000:
                    break
    hits = set()
    for r in wanted:
        keys = _keys(r)
        hits.update(f for f, t in texts if any(k in t for k in keys))
        if hits:
            break
    return sorted(hits)


def in_use(path):
    """A running program with a file open under path (lsof, 15 s at most); None when lsof cannot answer."""
    if not shutil.which("lsof"):
        return None
    args = ["lsof", "-Fc", "+D", path] if os.path.isdir(path) and not os.path.islink(path) else ["lsof", "-Fc", path]
    try:
        r = subprocess.run(args, capture_output=True, text=True, timeout=15)
    except subprocess.TimeoutExpired:
        return "lsof took too long: treated as in use"
    cmds = sorted({line[1:] for line in r.stdout.splitlines() if line.startswith("c")})
    return ", ".join(cmds) if cmds else ""


def rules():
    t = team.load(LAB).get("tidy", {})
    return t, t.get("area", [])


def check_rules(verbose=True):
    t, areas = rules()
    bad = []
    if not areas:
        bad.append("team.toml [tidy] has no [[tidy.area]] rule")
    for k in ("trash_days", "free_alarm_gb", "full_alarm_days"):
        if not isinstance(t.get(k), (int, float)) or t.get(k) < 0:
            bad.append(f"[tidy] {k} is a number of 0 or more")
    for a in areas:
        p = a.get("path", "")
        for k in ("path", "what", "owner", "remake"):
            if not str(a.get(k, "")).strip():
                bad.append(f"area {p!r}: '{k}' is written")
        if not isinstance(a.get("keep_days"), (int, float)) or a.get("keep_days") < 0:
            bad.append(f"area {p!r}: keep_days is a number of 0 or more")
        if p.startswith("/") or ".." in p.split("/"):
            bad.append(f"area {p!r}: the path is inside the project")
        probe = p.replace("**", "x").replace("*", "x")
        if any(match(probe, n) for n in NEVER) or any(match(n.replace("/**", "").replace("**", "x").replace("*", "x"), p) for n in NEVER):
            bad.append(f"area {p!r}: it would reach a path that is never deleted")
        for k in retention()[1]:
            for kp in k.get("paths", []):
                kprobe = kp.replace("/**", "").replace("**", "x").replace("*", "x").split("/")
                pp = probe.split("/")
                if any(match("/".join(pp[:i]), kp) for i in range(1, len(pp) + 1)) or any(match("/".join(kprobe[:i]), p) for i in range(1, len(kprobe) + 1)):
                    bad.append(f"area {p!r}: it would reach a record [retention] keeps {k.get('years')} years ({k.get('kind')}): "
                               "records leave only through the archive step (tools/archive.py)")
    r, kinds = retention()
    if kinds:
        after = r.get("archive_after_years")
        if not isinstance(after, (int, float)) or after <= 0:
            bad.append("[retention] archive_after_years is a number above 0")
        for k in kinds:
            for key in ("kind", "what"):
                if not str(k.get(key, "")).strip():
                    bad.append(f"[retention] kind {k.get('kind')!r}: '{key}' is written")
            if not k.get("paths") or not all(isinstance(x, str) and x and not x.startswith("/") for x in k.get("paths", [])):
                bad.append(f"[retention] kind {k.get('kind')!r}: paths is a list of paths inside the project")
            if not isinstance(k.get("years"), (int, float)) or (isinstance(after, (int, float)) and k.get("years") <= after):
                bad.append(f"[retention] kind {k.get('kind')!r}: years is a number above archive_after_years")
    if verbose:
        for b in bad:
            print("FAIL  " + b)
        print("all PASS" if not bad else f"{len(bad)} FAIL")
    return bad


def candidates(texts, tracked_set):
    """(trash rows, keep rows) as dicts, from the rules."""
    _, areas = rules()
    seen, trash, keep = set(), [], []
    for rel, st in walk(LAB):
        if rel in seen:
            continue
        area = next((a for a in areas if match(rel, a["path"])), None)
        if area is None:
            continue
        seen.add(rel)
        full = os.path.join(LAB, rel)
        used, n, newest = measure(full)
        row = {"path": rel, "area": area["path"], "bytes": used, "files": n, "newest_utc": newest.strftime("%Y-%m-%dT%H:%M:%SZ")}
        age = (NOW - newest).total_seconds() / 86400
        why = None
        inside = [f for f in tracked_set if f == rel or f.startswith(rel + "/")]
        if never(rel):
            why = "never deleted"
        elif held(rel):
            why = held(rel)
        elif inside:
            why = f"git tracks {len(inside)} file(s) in it, e.g. {inside[0]}"
        elif age < area["keep_days"]:
            why = f"its newest file is {age:.1f} days old; the rule keeps {area['keep_days']} days"
        else:
            names = named_by(rel, texts)
            if names:
                why = "named in " + ", ".join(names[:3]) + (" ..." if len(names) > 3 else "")
            else:
                use = in_use(full)
                if use:
                    why = f"in use by {use}"
        row["reason"] = why or f"older than {area['keep_days']} days, named nowhere, not in use; {area['remake']}"
        (keep if why else trash).append(row)
        if os.path.isdir(full) and not os.path.islink(full):
            for r2, _ in walk(full):
                seen.add(r2)
    return trash, keep


def gb(b):
    return f"{b / 1e9:.2f} GB"


def cmd_plan():
    files = tracked()
    trash, keep = candidates(tracked_text(files), set(files))
    os.makedirs(os.path.join(LAB, "ops", "tidy"), exist_ok=True)
    out = os.path.join(LAB, "ops", "tidy", f"PLAN_{stamp()}.tsv")
    with open(out, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["action", "path", "area", "bytes", "files", "newest_utc", "reason"])
        for act, rows in (("trash", trash), ("keep", keep)):
            for r in rows:
                w.writerow([act, r["path"], r["area"], r["bytes"], r["files"], r["newest_utc"], r["reason"]])
    for r in keep:
        if r["reason"] != "never deleted":
            print(f"KEEP   {r['path']}  ({r['reason']})")
    for r in trash:
        print(f"TRASH  {r['path']}  {gb(r['bytes'])}, {r['files']} files, newest {r['newest_utc']}")
    print(f"plan: {len(trash)} to the trash ({gb(sum(r['bytes'] for r in trash))}), {len(keep)} kept. Nothing was moved.")
    print(f"written: {os.path.relpath(out, LAB)}. The owner moves it with: python3 tools/tidy.py trash {os.path.relpath(out, LAB)}")


def free_bytes(path):
    return shutil.disk_usage(path).free


def snapshots_note():
    if sys.platform == "darwin" and shutil.which("tmutil"):
        r = subprocess.run(["tmutil", "listlocalsnapshots", "/"], capture_output=True, text=True)
        n = sum(1 for line in r.stdout.splitlines() if "com.apple" in line)
        if n:
            return f"note: {n} local Time Machine snapshot(s) can hold deleted files' space until macOS thins them"
    return ""


def cmd_trash(plan):
    with open(plan) as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    files = tracked()
    texts, tset = tracked_text(files), set(files)
    _, areas = rules()
    batch = os.path.join(LAB, ".trash", stamp())
    moved, skipped = [], []
    for r in rows:
        if r["action"] != "trash":
            continue
        rel, full = r["path"], os.path.join(LAB, r["path"])
        if not os.path.lexists(full):
            skipped.append((rel, "gone since the plan"))
            continue
        area = next((a for a in areas if match(rel, a["path"])), None)
        if area is None and r["area"] == RETAINED_AREA and record_kind(rel) and archived_equal(rel):
            area = {"path": RETAINED_AREA}     # a working copy the archive step sealed: the archive holds it now
        used, n, newest = measure(full)
        if held(rel):
            skipped.append((rel, held(rel)))
        elif area is None or never(rel):
            skipped.append((rel, "no rule covers it now"))
        elif newest.strftime("%Y-%m-%dT%H:%M:%SZ") != r["newest_utc"]:
            skipped.append((rel, f"changed since the plan (newest file now {newest:%Y-%m-%dT%H:%M:%SZ})"))
        elif any(f == rel or f.startswith(rel + "/") for f in tset):
            skipped.append((rel, "git tracks a file in it now"))
        elif area["path"] != RETAINED_AREA and named_by(rel, texts):
            # (an archived record is still found where a tracked page names it: archive.py find, journal.py)
            skipped.append((rel, "named in a tracked file now"))
        elif in_use(full):
            skipped.append((rel, "in use now"))
        else:
            dest = os.path.join(batch, rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            os.rename(full, dest)
            moved.append((rel, used, n, r["newest_utc"]))
    if moved:
        with open(os.path.join(batch, "RECEIPT.tsv"), "w", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["path", "bytes", "files", "newest_utc"])
            w.writerows(moved)
    for rel, why in skipped:
        print(f"SKIP   {rel}  ({why})")
    total = sum(m[1] for m in moved)
    print(f"moved {len(moved)} path(s), {gb(total)}, to {os.path.relpath(batch, LAB) if moved else 'nowhere'}; skipped {len(skipped)}.")
    if moved:
        print(f"Nothing is freed yet: the space comes back when the batch is emptied (python3 tools/tidy.py empty, after "
              f"{rules()[0].get('trash_days')} days). Undo with: python3 tools/tidy.py restore {os.path.basename(batch)}")


def cmd_restore(batch_name):
    batch = os.path.join(LAB, ".trash", batch_name)
    receipt = os.path.join(batch, "RECEIPT.tsv")
    if not os.path.isfile(receipt):
        sys.exit(f"no receipt in .trash/{batch_name}")
    back, refused = 0, 0
    with open(receipt) as f:
        receipt_rows = list(csv.DictReader(f, delimiter="\t"))
    for r in receipt_rows:
        src, dest = os.path.join(batch, r["path"]), os.path.join(LAB, r["path"])
        if os.path.lexists(dest):
            print(f"REFUSED  {r['path']}  (something is already there)")
            refused += 1
            continue
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        os.rename(src, dest)
        back += 1
    if not refused:
        shutil.rmtree(batch)
    print(f"restored {back} path(s); refused {refused}.")


def _force_rmtree(p):
    def again(func, q, _exc):
        for x in (os.path.dirname(q), q):
            try:
                os.chmod(x, 0o755 if os.path.isdir(x) else 0o644)
            except OSError:
                pass
        func(q)
    if sys.version_info >= (3, 12):
        shutil.rmtree(p, onexc=again)
    else:
        shutil.rmtree(p, onerror=again)


def cmd_empty(yes):
    days = rules()[0].get("trash_days")
    root = os.path.join(LAB, ".trash")
    old = []
    for name in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        try:
            t = dt.datetime.strptime(name, "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.timezone.utc)
        except ValueError:
            continue
        if (NOW - t).total_seconds() / 86400 >= days:
            old.append(name)
    if not old:
        print(f"nothing in the trash is older than {days} days.")
        return
    used = sum(measure(os.path.join(root, n))[0] for n in old)
    if not yes:
        print(f"would delete {len(old)} batch(es), {gb(used)}: {', '.join(old)}. Run again with --yes to delete them for good.")
        return
    before = free_bytes(LAB)
    for n in old:
        _force_rmtree(os.path.join(root, n))
    after = free_bytes(LAB)
    print(f"deleted {len(old)} batch(es); files counted {gb(used)}; free space rose by {gb(after - before)} (the disk's own count).")
    note = snapshots_note()
    if note:
        print(note)


def unread_results(texts):
    """Files in work/<study>/results/ that no tracked file names: written, and read by nothing."""
    out = []
    work = os.path.join(LAB, "work")
    for study in sorted(os.listdir(work)) if os.path.isdir(work) else []:
        res = os.path.join(work, study, "results")
        if not os.path.isdir(res):
            continue
        for name in sorted(os.listdir(res)):
            rel = f"work/{study}/results/{name}"
            if not named_by(rel, texts):
                out.append((rel, measure(os.path.join(LAB, rel))[0]))
    return out


def ledger_trend(path, free_now):
    """Days until full from the ledger's last 7 days of free space (a straight line), or None when it is not falling."""
    if not os.path.isfile(path):
        return None, None
    pts = []
    with open(path) as f:
        ledger_rows = list(csv.DictReader(f))
    for r in ledger_rows:
        try:
            t = dt.datetime.strptime(r["date_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
            pts.append(((t - NOW).total_seconds() / 86400, float(r["free_bytes"])))
        except (KeyError, ValueError):
            continue
    pts = [p for p in pts if p[0] >= -7] + [(0.0, float(free_now))]
    if len(pts) < 3:
        return None, None
    mx = sum(p[0] for p in pts) / len(pts)
    my = sum(p[1] for p in pts) / len(pts)
    den = sum((p[0] - mx) ** 2 for p in pts)
    if den == 0:
        return None, None
    slope = sum((p[0] - mx) * (p[1] - my) for p in pts) / den   # bytes per day
    if slope >= 0:
        return slope, None
    return slope, free_now / -slope


def cmd_report(log):
    t, areas = rules()
    files = tracked()
    texts = tracked_text(files)
    sizes = {a["path"]: 0 for a in areas}
    counted = set()
    for rel, _ in walk(LAB):
        if any(rel.startswith(c + "/") for c in counted):
            continue
        a = next((a for a in areas if match(rel, a["path"])), None)
        if a:
            sizes[a["path"]] += measure(os.path.join(LAB, rel))[0]
            counted.add(rel)
    trash = measure(os.path.join(LAB, ".trash"))[0] if os.path.isdir(os.path.join(LAB, ".trash")) else 0
    free = free_bytes(LAB)
    store = os.path.realpath(os.path.join(LAB, "data"))
    for p, b in sizes.items():
        print(f"{gb(b):>10}  {p}")
    print(f"{gb(trash):>10}  .trash (comes back when emptied)")
    print(f"free on the project's disk: {gb(free)}" + (f"; on the data store's disk: {gb(free_bytes(store))}" if os.path.isdir(store) else ""))
    ledger = os.path.join(LAB, "docs", "DISK.csv")
    slope, days = ledger_trend(ledger, free)
    if days is not None:
        print(f"at the last week's rate ({gb(-slope)} a day) the disk is full in {days:.1f} days")
    for rel, b in unread_results(texts):
        print(f"UNREAD  {rel}  {gb(b)}  (no report, command or test names it)")
    alarms = []
    if free < t.get("free_alarm_gb", 0) * 1e9:
        alarms.append(f"FREE LOW: {gb(free)} free, under the alarm of {t.get('free_alarm_gb')} GB")
    if days is not None and days < t.get("full_alarm_days", 0):
        alarms.append(f"FILLING: full in {days:.1f} days, under the alarm of {t.get('full_alarm_days')} days")
    for a in alarms:
        print("ALARM  " + a)
    if log:
        new = not os.path.isfile(ledger)
        os.makedirs(os.path.dirname(ledger), exist_ok=True)
        with open(ledger, "a", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            if new:
                w.writerow(["date_utc", "areas_bytes", "trash_bytes", "free_bytes"])
            w.writerow([NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), sum(sizes.values()), trash, free])
        print("logged: docs/DISK.csv")
    print("all PASS" if not alarms else f"{len(alarms)} ALARM")
    return 1 if alarms else 0


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "report":
        sys.exit(cmd_report("--log" in a))
    if a[0] == "plan":
        if check_rules(verbose=False):
            sys.exit("the rules in team.toml [tidy] are not well formed: python3 tools/tidy.py check")
        return cmd_plan()
    if a[0] == "check":
        sys.exit(1 if check_rules() else 0)
    if a[0] == "trash" and len(a) == 2:
        return cmd_trash(a[1])
    if a[0] == "restore" and len(a) == 2:
        return cmd_restore(a[1])
    if a[0] == "empty":
        return cmd_empty("--yes" in a)
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
