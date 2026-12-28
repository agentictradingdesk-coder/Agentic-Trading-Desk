#!/usr/bin/env python3
"""Check a study's PROGRESS.md: four sections, NOW as new as the last LOG line, and nothing removed since the last commit.

usage: python3 tools/check_progress.py work/<study> [--against <older PROGRESS.md> | --since <git commit>]
why: book chapter 17 (chapter 5's rules).
Rules checked: NOW, CHECKLIST, FAILED and LOG exist; NOW has an 'Updated:' time not older than the newest LOG line; every
checklist item, FAILED entry and LOG line of the committed version is still there (status may change); an entry is its
"- " line with the indented lines that continue it, compared whole. When team.toml has [state] page_words, NOW is no longer
than that many words: in our own house 785 of 960 changes made such a page longer, and nobody ever only crossed something out.
Exit 1 on any FAIL.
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
import os
import re
import subprocess
import sys
sys.path.insert(0, os.path.dirname(_TOOLFILE))
import team  # noqa: E402
import lines as checklines  # noqa: E402  (failures always printed, passes only with --all: book chapter 4)

TIME = r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2})"


def sections(txt):
    out, cur = {}, None
    for line in txt.splitlines():
        m = re.match(r"^## (NOW|CHECKLIST|FAILED|LOG)\b", line)
        if m:
            cur = m.group(1)
            out[cur] = []
        elif cur:
            out[cur].append(line)
    return out


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def page_words():
    """How long NOW may be (team.toml [state] page_words); 0 when the project has no such rule, or no team.toml here."""
    try:
        return team.load().get("state", {}).get("page_words", 0)
    except (OSError, KeyError, ValueError):       # a broken team.toml is tools/check_setup.py's to report
        return 0


def items(lines):
    return {m.group(1): m.group(2).strip() for l in lines if (m := re.match(r"^\s*(\d+)\.\s+(.*?)\s{2,}(open|done|failed)\s*$", l))}


def entries(lines, prefix="- "):
    """Each entry: its "- " line with the indented lines that continue it, as one text (a rewritten second line is a
    rewritten entry)."""
    out = []
    for l in lines:
        if l.startswith(prefix):
            out.append(l.rstrip())
        elif out and l.strip() and l[:1] in (" ", "\t"):
            out[-1] += "\n" + l.strip()
    return out


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__)
        return
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    path = args[0]
    if os.path.isdir(path):
        path = os.path.join(path, "PROGRESS.md")
    older = None
    if "--against" in args:
        older = read(args[args.index("--against") + 1])
    elif "--since" in args:
        # compare with the version at the start of the session (Maestro records that commit), so a session cannot
        # hide a removal by committing it
        ref = args[args.index("--since") + 1]
        d = os.path.dirname(os.path.abspath(path))
        older = subprocess.run(["git", "-C", d, "show", f"{ref}:./{os.path.basename(path)}"],
                               capture_output=True, text=True, check=True).stdout
    else:
        try:
            d = os.path.dirname(os.path.abspath(path))
            older = subprocess.run(["git", "-C", d, "show", f"HEAD:./{os.path.basename(path)}"],
                                   capture_output=True, text=True, check=True).stdout
        except Exception:
            older = None  # not committed yet: nothing to compare with
    s = sections(read(path))
    fails = []

    def check(ok, what):
        checklines.line(ok, what)
        if not ok:
            fails.append(what)

    for sec in ["NOW", "CHECKLIST", "FAILED", "LOG"]:
        check(sec in s, f"section {sec} present")
    if "NOW" in s and "LOG" in s:
        upd = re.search(r"Updated:\s*" + TIME, "\n".join(s["NOW"]))
        logs = [m.group(1) for l in s["LOG"] if (m := re.match(r"^- " + TIME, l))]
        check(bool(upd), "NOW has an 'Updated: YYYY-MM-DD HH:MM' time" + ("" if upd else
              " (add, under ## NOW, the line 'Updated: " + datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M") + "')"))
        if upd and logs:
            check(upd.group(1) >= max(logs), f"NOW ({upd.group(1)}) is not older than the newest LOG line ({max(logs)})")
    allowed = page_words()
    if allowed and "NOW" in s:
        n = len(" ".join(s["NOW"]).split())
        check(n <= allowed, f"NOW is one page ({n} words of {allowed}" + (")" if n <= allowed else "): replace it; how we got here belongs in LOG"))
    if older:
        o = sections(older)
        old_items, new_items = items(o.get("CHECKLIST", [])), items(s.get("CHECKLIST", []))
        gone = [k for k in old_items if k not in new_items]
        check(not gone, "no checklist item removed" + (f" (missing: {', '.join(gone)})" if gone else ""))
        changed = [k for k in old_items if k in new_items and old_items[k] != new_items[k]]
        check(not changed, "checklist item texts unchanged (only status may change)" + (f" (changed: {', '.join(changed)})" if changed else ""))
        old_failed, new_failed = entries(o.get("FAILED", [])), entries(s.get("FAILED", []))
        check(all(any(e in n for n in new_failed) for e in old_failed), "no FAILED entry removed or rewritten")
        old_log, new_log = entries(o.get("LOG", [])), entries(s.get("LOG", []))
        check(all(any(n == l or n.startswith(l + "\n") for n in new_log) for l in old_log), "no LOG line removed or rewritten")
    else:
        print("INFO  no committed version to compare with (first session)")
    checklines.passed_note()
    print(f"\n{len(fails)} FAIL" if fails else "\nall PASS")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
