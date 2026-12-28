#!/usr/bin/env python3
"""Mark a finished test's folder for Tidy: one row in the seat's own release list (card tools/cards/test_done.md).

usage: python3 tools/test_done.py <SEAT> <folder> --why <what the test was> [--result <file it leaves>] [--dry]
           at the end of each test: the folder goes on the seat's list (team.toml [[tidy_drive.release]], its "list"),
           and Tidy's hourly round deletes it (tools/tidy_drive.py release, then purge). --dry prints the row and writes
           nothing. --now <UTC> is for the tests only.
why: each member cleans up its tests from the disk when they are done, so the disk never fills up.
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
import os
import sys

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
import tidy_drive  # noqa: E402  (reuse: the settings, the reach, the never list, the keep lists, sizes, the receipts)

COLS = ["path", "bytes", "GB", "test_id", "result_file", "time_utc", "note"]   # the columns tidy_drive release reads, and more


class Refused(Exception):
    pass


def block(s, seat):
    for r in tidy_drive.release_regs(s):
        if r["seat"] == seat:
            return r
    raise Refused(f"{seat} has no release list: team.toml [[tidy_drive.release]] needs a block for it (seat, list, roots, said)")


def why_not(seat, path, why, result, s):
    """The reason this mark is refused, or None (R2)."""
    reg = block(s, seat)
    if not why.strip():
        return "say what the test was: --why <text>"
    r = tidy_drive.reach_reason(path, s)
    if r:
        return f"{path}: {r}"
    roots = [os.path.realpath(x) for x in reg["roots"]]
    if not any(path.startswith(x + "/") for x in roots):
        return f"{path}: not inside {seat}'s test folders ({', '.join(roots)}), or one of them itself"
    lst = os.path.realpath(reg["list"])
    if path == lst or lst.startswith(path + "/"):
        return f"{path}: it is or holds {seat}'s list"
    r = tidy_drive.never_reason(path, s) or tidy_drive.use_reason(path, s, opened=[])
    if r:
        return f"{path}: {r}"
    if os.path.isfile(lst):
        held = tidy_drive.done_before()
        if any(x["path"].rstrip("/") == path and (x["path"].rstrip("/"), x["time_utc"]) not in held
               for x in tidy_drive.read_tsv(lst, ["path", "time_utc"])):
            return f"{path}: on {seat}'s list already, and Tidy has not taken it yet"
    if result is not None:
        if not os.path.isfile(result):
            return f"the result {result} is not there"
        if os.path.realpath(result).startswith(path + "/"):
            return f"the result {result} lies inside the folder that goes: keep the result outside it"
    return None


def mark(seat, path, why, result, now, dry):
    s = tidy_drive.settings()
    path = path.rstrip("/") if path != "/" else path
    reason = why_not(seat, path, why, result, s)
    if reason:
        raise Refused(reason)
    lst = os.path.realpath(block(s, seat)["list"])
    size = tidy_drive.size_newest(path)[0]
    row = {"path": path, "bytes": str(size), "GB": f"{size / 1e9:.2f}", "test_id": " ".join(why.split()),
           "result_file": result or "-", "time_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
           "note": f"marked by tools/test_done.py: {seat}'s finished test, not needed"}
    print("\t".join(row[c] for c in COLS))
    if dry:
        print(f"test_done --dry: nothing written ({lst})")
        return 0
    cols = COLS
    if os.path.isfile(lst) and os.path.getsize(lst):
        with open(lst, newline="") as fh:
            head = next((ln for ln in fh if not ln.startswith("#")), "")
        cols = head.rstrip("\n").split("\t")
        if "path" not in cols or "time_utc" not in cols:
            raise Refused(f"{lst} has no path and time_utc columns: Tidy could not read it")
    new = not os.path.isfile(lst) or not os.path.getsize(lst)
    os.makedirs(os.path.dirname(lst), exist_ok=True)
    with open(lst, "a", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        if new:
            w.writerow(cols)
        w.writerow([row.get(c, "-") for c in cols])
    print(f"test_done: {path} ({row['GB']} GB) is on {seat}'s list ({lst}). Tidy deletes it at its next hourly round, "
          f"unless a file in it changes after {row['time_utc']}: then Tidy refuses the row, and you mark it again when the "
          "test is really done.")
    return 0


def main(a):
    dry = "--dry" in a
    a = [x for x in a if x != "--dry"]
    opts, pos, k = {}, [], 0
    while k < len(a):
        if a[k] in ("--why", "--result", "--now") and k + 1 < len(a):
            opts[a[k]] = a[k + 1]
            k += 2
        else:
            pos.append(a[k])
            k += 1
    if len(pos) != 2 or "--why" not in opts:
        print(__doc__)
        return 2
    try:
        now = (datetime.datetime.strptime(opts["--now"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
               if "--now" in opts else datetime.datetime.now(datetime.timezone.utc))
        return mark(pos[0], pos[1], opts["--why"], opts.get("--result"), now, dry)
    except (Refused, tidy_drive.Refused, ValueError) as e:
        print(f"test_done: REFUSED: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
