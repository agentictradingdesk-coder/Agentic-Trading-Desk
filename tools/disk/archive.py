#!/usr/bin/env python3
"""The archive step: records past their first years move to a sealed archive, read back equal, before the working copy
goes; a record leaves the archive only after its years (team.toml [retention]).

usage: python3 tools/archive.py plan [--now YYYY-MM-DD]          what may move to the archive, and why; changes nothing
       python3 tools/archive.py seal <plan.tsv> [--now YYYY-MM-DD]
                                     the owner: copy each record into archive/<stamp>/, read-only, read it back, write its
                                     fingerprint in archive/SEALED.tsv; then a tidy plan for the working copies
       python3 tools/archive.py verify                           every sealed copy reads back equal to its fingerprint
       python3 tools/archive.py find <path>                      where a record is now (working copy or sealed copy)
       python3 tools/archive.py drop <archived path> [--now YYYY-MM-DD]
                                     the owner: a sealed copy past its years goes to .trash/ (emptied by tools/tidy.py)
why: book chapter 30
A broker-dealer keeps its trade records six years, the first two easily at hand, in a form that cannot be changed or that
shows every change (SEC rule 17a-4); a private paper trader has no such duty and borrows only the shape. A record's date
is the newest date written inside it or the last time the file was written, whichever is later: a record is never
older than what it says. After [retention] archive_after_years a record may be sealed into the archive; the working copy
then goes only through tools/tidy.py's plan and trash, and tidy refuses it unless the sealed copy still reads back equal.
A paper ledger's head kept outside its study (tools/paper.py) is carried along, so tools/paper.py --check runs on the
sealed copy. The archive is the owner's: no agent may write it (the guard, the deny rules, the sandbox).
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
import hashlib
import json
import os
import re
import shutil
import stat
import sys

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import team  # noqa: E402
import tidy  # noqa: E402

LAB = os.path.realpath(team.ROOT)
COLS = ["path", "copy", "bytes", "sha256", "kind", "record_date", "keep_until", "sealed_utc"]
DATE = re.compile(rb"\b(20\d\d)-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])\b")


def settings():
    r = team.load(LAB).get("retention", {})
    return r, r.get("kind", []), os.path.join(LAB, r.get("archive", "archive"))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def kind_of(rel):
    for k in settings()[1]:
        if any(tidy.match(rel, p) for p in k.get("paths", [])):
            return k
    return None


def record_date(path):
    """The newest date written in the file, or its last write, whichever is later."""
    newest = None
    with open(path, "rb") as f:
        for m in DATE.finditer(f.read()):
            d = m.group(0).decode()
            newest = d if newest is None or d > newest else newest
    mtime = dt.datetime.fromtimestamp(os.stat(path).st_mtime, dt.timezone.utc).date().isoformat()
    return max(x for x in (newest, mtime) if x)


def plus_years(day, years):
    d = dt.date.fromisoformat(day)
    whole = int(years)
    try:
        d2 = d.replace(year=d.year + whole)
    except ValueError:            # 29 February
        d2 = d.replace(year=d.year + whole, day=28)
    return (d2 + dt.timedelta(days=round((years - whole) * 365.25))).isoformat()


def sealed():
    idx = os.path.join(settings()[2], "SEALED.tsv")
    if not os.path.isfile(idx):
        return {}
    with open(idx, newline="") as f:
        return {r["path"]: r for r in csv.DictReader(f, delimiter="\t")}


def records():
    """Every working record file in the project: (relative path, its [retention] kind)."""
    arch = os.path.relpath(settings()[2], LAB)
    for d, dirs, files in os.walk(LAB, followlinks=False):
        rel_d = os.path.relpath(d, LAB).replace(os.sep, "/")
        dirs[:] = [x for x in dirs if not (rel_d == "." and x in (".git", ".trash", arch))]
        for name in files:
            rel = os.path.relpath(os.path.join(d, name), LAB).replace(os.sep, "/")
            k = kind_of(rel)
            if k and not os.path.islink(os.path.join(d, name)):
                yield rel, k


def now_of(args):
    if "--now" in args:
        return args[args.index("--now") + 1]
    return dt.datetime.now(dt.timezone.utc).date().isoformat()


def stamp():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")


def cmd_plan(now):
    r, _, _ = settings()
    after = r.get("archive_after_years", 2)
    done = sealed()
    rows, kept = [], 0
    for rel, k in sorted(records()):
        full = os.path.join(LAB, rel)
        s = sha(full)
        if rel in done and done[rel]["sha256"] == s:
            continue
        rd = record_date(full)
        if plus_years(rd, after) > now:
            kept += 1
            continue
        rows.append([rel, k["kind"], rd, os.path.getsize(full), s, plus_years(rd, k["years"])])
    os.makedirs(os.path.join(LAB, "ops", "archive"), exist_ok=True)
    out = os.path.join(LAB, "ops", "archive", f"PLAN_{stamp()}.tsv")
    with open(out, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["path", "kind", "record_date", "bytes", "sha256", "keep_until"])
        w.writerows(rows)
    for x in rows:
        print(f"ARCHIVE  {x[0]}  ({x[1]}, dated {x[2]}, kept until {x[5]})")
    print(f"plan at {now}: {len(rows)} record file(s) past {after} years may move to the archive; {kept} inside their first "
          f"{after} years stay at hand. Nothing was moved.")
    print(f"written: {os.path.relpath(out, LAB)}. The owner seals it with: python3 tools/archive.py seal {os.path.relpath(out, LAB)}")
    return out


def carry_head(rel, copy_rel):
    """A ledger's head kept outside its study goes with it: written for the sealed copy's place, after checking that the
    working one agrees with the study's own head."""
    import paper
    study = os.path.dirname(os.path.dirname(os.path.join(LAB, rel)))
    copy_study = os.path.dirname(os.path.dirname(os.path.join(LAB, copy_rel)))
    src = paper.outside_head(study)
    own = os.path.join(study, "paper", "HEAD.json")
    if not (os.path.isfile(src) and os.path.isfile(own)):
        return "no head kept outside the study: tools/paper.py --check will fail on the sealed copy"
    with open(src) as f1, open(own) as f2:
        a, b = json.load(f1), json.load(f2)
    if (a.get("n"), a.get("sha")) != (b.get("n"), b.get("sha")):
        return "the head kept outside the study differs from the study's own: not carried"
    dest = paper.outside_head(copy_study)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w") as f:
        json.dump(a, f)
    return ""


def cmd_seal(plan, now):
    r, kinds, arch = settings()
    after = r.get("archive_after_years", 2)
    with open(plan, newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    batch = stamp()
    done, sealed_rows, refused = sealed(), [], []
    for row in rows:
        rel = row["path"]
        full = os.path.join(LAB, rel)
        k = kind_of(rel)
        if k is None or not os.path.isfile(full):
            refused.append((rel, "no longer a record file here"))
            continue
        s = sha(full)
        if s != row["sha256"]:
            refused.append((rel, "changed since the plan"))
            continue
        rd = record_date(full)
        if plus_years(rd, after) > now:
            refused.append((rel, f"dated {rd}: inside its first {after} years, it stays at hand"))
            continue
        if rel in done and done[rel]["sha256"] == s:
            refused.append((rel, "sealed already"))
            continue
        copy_rel = os.path.relpath(os.path.join(arch, batch, rel), LAB).replace(os.sep, "/")
        dest = os.path.join(LAB, copy_rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copy2(full, dest)
        os.chmod(dest, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
        back = sha(dest)
        if back != s:
            refused.append((rel, f"the copy read back {back[:12]}, not {s[:12]}: not sealed"))
            continue
        sealed_rows.append([rel, copy_rel, os.path.getsize(dest), s, k["kind"], rd, plus_years(rd, k["years"]),
                            dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")])
        print(f"SEALED   {rel}  -> {copy_rel}  read back equal ({s[:12]})")
    idx = os.path.join(arch, "SEALED.tsv")
    new = not os.path.isfile(idx)
    os.makedirs(arch, exist_ok=True)
    with open(idx, "a", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        if new:
            w.writerow(COLS)
        w.writerows(sealed_rows)
    for x in sealed_rows:
        if x[0].endswith("paper/LEDGER.jsonl"):
            note = carry_head(x[0], x[1])
            print(f"HEAD     {x[0]}: " + (note or "the head kept outside the study carried to the sealed copy"))
    for rel, why in refused:
        print(f"REFUSED  {rel}  ({why})")
    # the working copies go through tidy's own two steps: this writes tidy's plan, the owner runs tidy.py trash
    tplan = os.path.join(LAB, "ops", "tidy", f"PLAN_{batch}_archive.tsv")
    os.makedirs(os.path.dirname(tplan), exist_ok=True)
    with open(tplan, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["action", "path", "area", "bytes", "files", "newest_utc", "reason"])
        for x in sealed_rows:
            used, n, newest = tidy.measure(os.path.join(LAB, x[0]))
            w.writerow(["trash", x[0], tidy.RETAINED_AREA, used, n, newest.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        f"sealed in {x[1]}, read back equal"])
    print(f"sealed {len(sealed_rows)} record file(s) into {os.path.relpath(os.path.join(arch, batch), LAB)}; refused {len(refused)}.")
    if sealed_rows:
        print(f"the working copies go with: python3 tools/tidy.py trash {os.path.relpath(tplan, LAB)}")
    return tplan


def cmd_verify():
    rows = sealed()
    bad = 0
    for rel, r in sorted(rows.items()):
        copy = os.path.join(LAB, r["copy"])
        ok = os.path.isfile(copy) and sha(copy) == r["sha256"] and os.path.getsize(copy) == int(r["bytes"])
        bad += not ok
        if not ok:
            print(f"FAIL  {r['copy']}: missing, or it no longer reads back equal to its fingerprint")
    print(f"{len(rows)} sealed record file(s); " + ("every one reads back equal to its fingerprint" if not bad else f"{bad} FAIL"))
    return not bad


def find(rel):
    """(where the record is now, how it was found): the working copy if there, else its sealed copy, read back equal."""
    full = os.path.join(LAB, rel)
    if os.path.isfile(full):
        return full, "working copy"
    r = sealed().get(rel)
    if r:
        copy = os.path.join(LAB, r["copy"])
        if os.path.isfile(copy) and sha(copy) == r["sha256"]:
            return copy, f"sealed copy {r['copy']}, read back equal to {r['sha256'][:12]}"
        return None, f"sealed copy {r['copy']} missing or changed"
    return None, "neither in the working copy nor in the archive"


def cmd_drop(path, now):
    rel = os.path.relpath(os.path.realpath(os.path.join(LAB, path)), LAB).replace(os.sep, "/")
    rows = sealed()
    hit = next((r for r in rows.values() if r["copy"] == rel or r["path"] == rel), None)
    if hit is None:
        k = kind_of(rel)
        sys.exit(f"REFUSED: {rel} is not a sealed copy in the archive" + (
            f"; it is a working record ({k['kind']}, kept {k['years']} years): it leaves only through the archive step"
            if k else ""))
    if hit["keep_until"] > now:
        sys.exit(f"REFUSED: {hit['path']} ({hit['kind']}, dated {hit['record_date']}) is kept until {hit['keep_until']}; "
                 f"today is {now}: nothing is deleted inside its period")
    batch = os.path.join(LAB, ".trash", stamp())
    dest = os.path.join(batch, hit["copy"])
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    os.rename(os.path.join(LAB, hit["copy"]), dest)
    with open(os.path.join(batch, "RECEIPT.tsv"), "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["path", "bytes", "files", "newest_utc"])
        w.writerow([hit["copy"], hit["bytes"], 1, ""])
    print(f"moved {hit['copy']} (kept until {hit['keep_until']}) to {os.path.relpath(batch, LAB)}; "
          f"python3 tools/tidy.py empty deletes it after [tidy] trash_days")


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("plan", "seal", "verify", "find", "drop"):
        sys.exit(__doc__)
    now = now_of(a)
    if a[0] == "plan":
        cmd_plan(now)
    elif a[0] == "seal":
        cmd_seal(a[1], now)
    elif a[0] == "verify":
        sys.exit(0 if cmd_verify() else 1)
    elif a[0] == "find":
        where, how = find(a[1])
        print(f"{a[1]}: {how}" + (f" ({os.path.relpath(where, LAB)})" if where else ""))
        sys.exit(0 if where else 1)
    else:
        cmd_drop(a[1], now)


if __name__ == "__main__":
    main()
