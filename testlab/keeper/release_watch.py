#!/usr/bin/env python3
"""Release watch: a tested tool is finished only when it is released, and is called only from the release (TESTLAB, 9 Dec 2026;
). Procedure page: docs/procedures/RELEASE_PROCEDURES.md.

  release_watch.py held      every lab tool whose steps all passed and that has no released `current`: one row each in
                             ops/labowner/RELEASE_HELD.md with its reason (the last NOT RELEASED / HELD line of its own release
                             log ops/flow_guard/release_<tool>.log, or of the shared release.log); a tool held for the first time
                             gets a lab owner note ops/labowner/<UTC>_release_held_<tool>.md. A held tool whose home changed after
                             it was held (a fix) has its held marker set aside, so the flow guard tries the release again. rc 1 if any.
  release_watch.py callers   code that calls a tool from a work folder: a MODEL1 path, or testlab/tools/<tool>/src of a released
                             tool, in .py .sh .json .toml files of the team folder and the GitHub lab folder (twins, ASK, answers,
                             decisions, receipts and keeper files left out). Rows to ops/labowner/CALLS_FROM_WORK.md; a file
                             not in the last list gets a lab owner note ops/labowner/<UTC>_calls_from_work.md; rc 1 if any.
Paths from the environment for drills: RW_LAB (team folder), RW_REL (~/volat_release), RW_TLAB (~/dev/trading_lab)."""
import datetime, glob, os, re, shutil, sys
LAB = os.environ.get("RW_LAB", "${HOME_DIR}/dev/AI_Trading_Team")
REL = os.environ.get("RW_REL", os.path.expanduser("~/volat_release"))
TLAB = os.environ.get("RW_TLAB", os.path.expanduser("~/dev/trading_lab"))
TL = os.path.join(LAB, "testlab"); FG = os.path.join(LAB, "ops", "flow_guard"); LO = os.path.join(LAB, "ops", "labowner")
NOW = datetime.datetime.now(datetime.timezone.utc); U = NOW.strftime("%Y%m%dT%H%M%SZ")
BAD = re.compile(r"^(NOT RELEASED|HELD)\b.*")


def finished():
    out = []
    for st in sorted(glob.glob(os.path.join(TL, "tools", "*", "STATUS.md"))):
        if "All steps passed" in open(st, encoding="utf-8", errors="replace").read():
            out.append(os.path.basename(os.path.dirname(st)))
    return out


def reason(t):
    own = os.path.join(FG, f"release_{t}.log")
    for p in (own, os.path.join(FG, "release.log")):
        if os.path.exists(p):
            lines = [l.strip() for l in open(p, encoding="utf-8", errors="replace") if BAD.match(l.strip())]
            if p == own and lines:
                return lines[-1]
            if p != own:
                return "not named in the shared release.log (before 9 Dec 12:10Z the log did not say which tool failed); " \
                       "run testlab/keeper/release_testlab.py " + t + " to see it"
    return "no release tried yet"


def newest(h):
    """newest change of the tool's code or tests (src, tests, judge): the keeper's own pages change on every check"""
    m = 0.0
    for r, ds, fs in (x for sub in ("src", "tests", "judge") for x in os.walk(os.path.join(h, sub))):
        ds[:] = [d for d in ds if d not in (".keeper", "__pycache__", ".pytest_cache")]
        for f in fs:
            if ".pre_" not in f:
                m = max(m, os.path.getmtime(os.path.join(r, f)))
    return m


def held():
    rows = []
    for t in finished():
        if os.path.exists(os.path.join(REL, "TestLab", t, "current")):
            continue
        mark = os.path.join(FG, f"release_held_{t}")
        why = reason(t)
        if os.path.exists(mark) and newest(os.path.join(TL, "tools", t)) > os.path.getmtime(mark):
            shutil.move(mark, f"{mark}.aside_RELEASEWATCH_{U}_fixed")      # the home changed after the hold: try again
            why = "home changed after the hold: release tried again by the flow guard; before: " + why
        rows.append((t, why))
        seen = glob.glob(os.path.join(LO, f"*_release_held_{t}.md"))
        if not seen:
            os.makedirs(LO, exist_ok=True)
            open(os.path.join(LO, f"{U}_release_held_{t}.md"), "w").write(
                f"# Release held: {t} ({U})\n\nIts steps all passed but it is not released, so nobody may call it yet.\n"
                f"Reason: {why}\nWhat to do: fix it in its home through the keeper (a ruling or a new ask); the release is tried "
                f"again once the home changes (release_watch.py held). Procedure: docs/procedures/RELEASE_PROCEDURES.md.\n")
    os.makedirs(LO, exist_ok=True)
    with open(os.path.join(LO, "RELEASE_HELD.md"), "w") as f:
        f.write(f"# Tested but not released ({U})\n\n| tool | reason |\n|---|---|\n")
        f.writelines(f"| {t} | {w} |\n" for t, w in rows)
    for t, w in rows:
        print("HELD", t, "-", w)
    print(len(rows), "tested tools not released")
    return 1 if rows else 0


SKIP = re.compile(r"(\.pre_|\.aside_|/ASK\.md$|answers\.toml$|decisions\.toml$|/receipts/|/\.keeper/|/__pycache__/|"
                  r"/\.release_runs/|/scratch|/rulings/|/asks/|/proofs?/)")


def callers():
    rel_tools = sorted(os.path.basename(os.path.dirname(c)) for c in glob.glob(os.path.join(REL, "TestLab", "*", "current")))
    pat = re.compile(r"MODEL1/tool_v4|testlab/tools/(" + "|".join(map(re.escape, rel_tools)) + r")/src" if rel_tools
                     else r"MODEL1/tool_v4")
    rows = []
    for root in (os.path.join(LAB, "work"), os.path.join(LAB, "tools"), os.path.join(LAB, "ops"), os.path.join(TL, "keeper"),
                 os.path.join(TL, "tools"), os.path.join(TLAB, "work")):
        for r, ds, fs in os.walk(root):
            ds[:] = [d for d in ds if not d.startswith(".") and d != "__pycache__"]
            for f in fs:
                p = os.path.join(r, f)
                if not f.endswith((".py", ".sh", ".json", ".toml")) or SKIP.search(p):
                    continue
                own = re.match(re.escape(os.path.join(TL, "tools")) + r"/([^/]+)/", p)
                try:
                    s = open(p, encoding="utf-8", errors="replace").read()
                except OSError:
                    continue
                for m in pat.finditer(s):
                    if own and m.group(1) == own.group(1):
                        continue                                           # a tool's own home names its own src
                    rows.append((p, m.group(0)))
    os.makedirs(LO, exist_ok=True)
    cf = os.path.join(LO, "CALLS_FROM_WORK.md")
    before = {l.split(" | ")[0][2:] for l in open(cf).read().splitlines() if l.startswith("| /")} if os.path.exists(cf) else set()
    new = sorted({p for p, _ in rows} - before)
    if new:                                                                # a new call from a work folder: a lab owner note
        open(os.path.join(LO, f"{U}_calls_from_work.md"), "w").write(
            f"# New calls of a tool from a work folder ({U})\n\nCall the released edition instead (RELEASE_PROCEDURES.md). Files:\n"
            + "".join(f"- {p}\n" for p in new))
    with open(cf, "w") as fh:
        fh.write(f"# Calls of a tool from a work folder ({U})\n\nCall the released edition instead: "
                 f"~/volat_release/TestLab/<tool>/current/src (the day guard: day_guard/current/src).\n\n| file | calls |\n|---|---|\n")
        fh.writelines(f"| {p} | {w} |\n" for p, w in sorted(set(rows)))
    for p, w in sorted(set(rows)):
        print("FROM WORK", p, "-", w)
    print(len(set(rows)), "calls from work folders")
    return 1 if rows else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(held() if a == ["held"] else callers() if a == ["callers"] else __doc__)
