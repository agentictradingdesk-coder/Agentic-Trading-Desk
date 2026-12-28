#!/usr/bin/env python3
"""The final test: one try of a sealed study, run once on the held-back data, judged by the sealed rule.

usage: python3 tools/final_test.py work/<study> run_NNN      (the owner only; agents cannot read the held-back data)
why: book chapter 42
What a held-out test set is for, kept honest the way trial registries keep it: the study must pass check_seal; the try
named must be one of its saved commands; the study must never have been opened before (docs/FINAL_TESTS.md). The
command runs unchanged in a scratch copy of the project whose data/tables are the held-back tables (data/hidden/tables),
so a study's program must read the months it is given and never pick months itself. The value of the sealed measure
for the sealed row, from the results table's row for month ALL (the one shape tools/check_results.py checks), is
compared with the sealed bar, and one line is added to docs/FINAL_TESTS.md, PASS or FAIL. A second opening of the
same study is refused: tuning on the held-back data would make it one more working month. Nothing is opened while the
study's recount fails (tools/recount.py: every saved command rerun and compared, every number of the report checked);
its FAIL lines are shown (the owner's call of 3 Dec 2026 on the review of book Part 5, L-11.2; before, a study whose
recount failed could be opened).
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
import re
import shutil
import subprocess
import sys
import tempfile
import json
import math

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import team  # noqa: E402

TOOLS = os.path.dirname(_TOOLFILE)
LAB = os.path.realpath(os.path.dirname(TOOLS))
LEDGER = os.path.join(LAB, "docs", "FINAL_TESTS.md")
HEAD = ("# Final tests\n\nOne line per opening of the held-back data (tools/final_test.py). A study is opened once; never edit a line.\n\n"
        "| date (UTC) | study | try | measure | row | bar | value | result |\n|---|---|---|---|---|---|---|---|\n")


def refuse(why):
    sys.exit("REFUSED: " + why)


OPENINGS = os.path.join(LAB, "docs", "openings")


def reserve(study):
    """Reserve the study's one opening before any held-back month is read: a file created only if it does not exist,
    so two programs at once cannot both open the study, and an opening that ends without a verdict still counts."""
    os.makedirs(OPENINGS, exist_ok=True)
    final = os.path.join(OPENINGS, study + ".open")
    if os.path.exists(final):
        refuse(f"{study} was opened on the held-back data before (docs/openings/{study}.open); a study is opened once")
    tmp = os.path.join(OPENINGS, f".{study}.{os.getpid()}.tmp")       # written whole first, then linked in one step
    with open(tmp, "w") as fh:
        fh.write(datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC") + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    try:
        os.link(tmp, final)              # fails if the opening exists: two programs at once cannot both take it
    except FileExistsError:
        _quiet_remove(tmp)
        refuse(f"{study} was opened on the held-back data before (docs/openings/{study}.open); a study is opened once")
    _quiet_remove(tmp)                   # the opening is taken: tidying the temporary name can never undo or spend it


def _quiet_remove(path):
    try:
        os.remove(path)
    except OSError:
        pass


def record(line, study=None):
    """Write one verdict to the book under the book's lock (two openings finishing at once both keep theirs), the whole
    book rewritten and renamed in one step. If it cannot be written now, it is tried again; if it still cannot, it is
    kept beside its opening (docs/openings/<study>.verdict) and the next verdict written publishes it first."""
    import time as _t
    line = line if line.endswith("\n") else line + "\n"
    for attempt in range(3):
        try:
            _write_book([line])
            return
        except OSError:
            _t.sleep(0.2 * (attempt + 1))
    if study:                            # kept whole (a temporary, then one rename), so a reader sees all of it or none
        os.makedirs(OPENINGS, exist_ok=True)
        tmpv = os.path.join(OPENINGS, f".{study}.verdict.{os.getpid()}.tmp")
        with open(tmpv, "w") as fh:
            fh.write(line)
            fh.flush()
            try:
                os.fsync(fh.fileno())        # best effort: the same fault may still be there; the rename keeps it whole
            except OSError:
                pass
        os.replace(tmpv, os.path.join(OPENINGS, study + ".verdict"))
    raise OSError("the verdict could not be written to docs/FINAL_TESTS.md now; it is kept with its opening and published by the next verdict")


def _write_book(lines):
    import fcntl
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    with open(LEDGER + ".lock", "a") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)       # held from the first look at the book to the rename
        old = open(LEDGER).read() if os.path.isfile(LEDGER) else ""
        if old and not old.endswith("\n"):
            old += "\n"                         # never join a new verdict to a row someone else left unfinished
        pending = sorted(f for f in os.listdir(OPENINGS) if f.endswith(".verdict")) if os.path.isdir(OPENINGS) else []
        seen = {f: open(os.path.join(OPENINGS, f)).read() for f in pending}
        new = []
        for w in list(seen.values()) + list(lines):     # each verdict once: never one already in the book, never twice
            w = w if w.endswith("\n") else w + "\n"
            if w.strip() and w not in old and w not in new:
                new.append(w)
        tmp = LEDGER + ".tmp"
        with open(tmp, "w") as f:               # the whole book, then one rename: a verdict is in it whole or not at all
            f.write((old or HEAD) + "".join(new))
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, LEDGER)
    for f, text in seen.items():                # after the book is in place: tidying never fails the verdict
        try:
            pth = os.path.join(OPENINGS, f)
            if open(pth).read() == text:        # only the verdict that was published, never one written since
                os.remove(pth)
        except OSError:
            pass


def opened(study):
    if os.path.isfile(os.path.join(OPENINGS, study + ".open")):
        return True
    if not os.path.isfile(LEDGER):
        return False
    return any(re.match(r"\| \d{4}-\d{2}-\d{2} ", l) and l.split("|")[2].strip() == study for l in open(LEDGER).read().splitlines())


def judge(value, bar):
    m = re.fullmatch(r"(above|below) (-?\d+(?:\.\d+)?)", bar)
    if not m:
        refuse(f"the sealed bar '{bar}' is not 'above N' or 'below N'")
    v, b = float(value), float(m.group(2))
    return v > b if m.group(1) == "above" else v < b


def main():
    if len(sys.argv) != 3 or not re.fullmatch(r"run_\d{3}", sys.argv[2]):
        sys.exit(__doc__)
    study_dir, run_id = os.path.realpath(sys.argv[1]), sys.argv[2]
    if not study_dir.startswith(LAB + os.sep):
        refuse(f"{study_dir} is not inside the project {LAB}")
    study = os.path.basename(study_dir)
    rel = os.path.relpath(study_dir, LAB)
    if opened(study):
        refuse(f"{study} was opened on the held-back data before (docs/FINAL_TESTS.md); a study is opened once")
    cmd_p = os.path.join(study_dir, "results", run_id + ".cmd")
    if not os.path.isfile(cmd_p):
        refuse(f"{run_id} is not one of the study's tries")
    pp = os.path.join(study_dir, "PROPOSAL.md")
    qtext = open(os.path.join(study_dir, "QUESTION.md")).read() if os.path.isfile(os.path.join(study_dir, "QUESTION.md")) else ""
    if re.search(r"^- measure: (skill_pct|uplift_pct)\s*$", qtext, re.M):
        refuse("a forecast or kind study (measure skill_pct or uplift_pct) is opened by the referee, through its own count and "
               "checks: python3 tools/referee.py")
    if os.path.isfile(pp) and any(not v.strip().startswith("<") for v in re.findall(r"^- claim:(.*)$", open(pp).read(), re.M)):
        refuse("this study's PROPOSAL.md is filled in: it is judged by the referee (python3 tools/referee.py), which applies its own "
               "count and checks before the one opening")
    r = subprocess.run([sys.executable, os.path.join(TOOLS, "check_seal.py"), study_dir], capture_output=True, text=True)
    if r.returncode != 0:
        refuse("the study does not pass check_seal:\n" + "\n".join(l for l in r.stdout.splitlines() if l.startswith("FAIL")))
    rp = os.path.join(study_dir, "REPORT.md")
    answer = re.search(r"^## Answer\s*$(.*?)(?=^## |\Z)", open(rp).read(), re.M | re.S) if os.path.isfile(rp) else None
    chosen = re.findall(r"^Kept: (run_\d{3})\s*$", answer.group(1), re.M) if answer else []
    if chosen != [run_id]:
        refuse(f"the answer in REPORT.md must keep exactly one try, on a line of its own: 'Kept: {run_id}'; it keeps {chosen or 'none'}")
    rc = subprocess.run([sys.executable, os.path.join(TOOLS, "recount.py"), study_dir], capture_output=True, text=True, cwd=LAB)
    if rc.returncode != 0:
        refuse("the study's recount fails (tools/recount.py work/<study>), and nothing is opened while it fails:\n  "
               + "\n  ".join([l for l in rc.stdout.splitlines() if l.startswith("FAIL")] or [(rc.stdout + rc.stderr).strip()[-300:]]))
    cmd = open(cmd_p).read().strip()
    rule = json.load(open(os.path.join(study_dir, "SEAL.json")))["success"]
    hidden = os.path.join(os.path.realpath(os.path.join(LAB, "data")), "hidden", "tables")
    if not os.path.isdir(hidden) or not any(f.endswith(".csv") for f in os.listdir(hidden)):
        refuse(f"no held-back tables in {hidden}")

    reserve(study)                 # the one opening is taken before the held-back months are read
    try:
        meas, row, value, ok = _run_opened(study, run_id, rel, cmd, rule, hidden)
    except BaseException as e:     # whatever stops it after the opening, the opening gets its verdict: FAIL
        when = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
        why = (str(e) if not isinstance(e, KeyboardInterrupt) else "interrupted").replace("|", "/").replace("\n", " ")[:120]
        record(f"| {when} | {study} | {run_id} | {rule['measure']} | {rule['row']} | {rule['pass if']} | stopped: {why} | FAIL |", study)
        raise
    when = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")
    record(f"| {when} | {study} | {run_id} | {meas} | {row} | {rule['pass if']} | {value} | {'PASS' if ok else 'FAIL'} |", study)
    try:                           # shown after it is recorded: a closed screen changes nothing recorded
        print(f"{study} {run_id} on the held-back data: {meas} for {row} = {value}; sealed bar: {rule['pass if']} -> {'PASS' if ok else 'FAIL'}")
        print("recorded in docs/FINAL_TESTS.md; the study cannot be opened again")
    except Exception:
        pass


def _run_opened(study, run_id, rel, cmd, rule, hidden):
    tmp = tempfile.mkdtemp(prefix="final_test_")
    try:
        copy = os.path.join(tmp, "project")
        import team; team.copy_project(LAB, copy, (".git", "__pycache__"))
        os.remove(os.path.join(copy, "data"))
        os.makedirs(os.path.join(copy, "data"))
        os.symlink(hidden, os.path.join(copy, "data", "tables"))
        out = os.path.join(copy, rel, "results", run_id + ".csv")
        if os.path.exists(out):
            os.remove(out)
        p = subprocess.run(["bash", "-c", cmd], cwd=copy, capture_output=True, text=True, timeout=1800,
                           env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        if p.returncode != 0 or not os.path.isfile(out):
            refuse(f"the try did not run on the held-back data (exit {p.returncode}): {(p.stderr or p.stdout).strip()[-200:]}"
                   " -- recorded as FAIL")
        shape = subprocess.run([sys.executable, os.path.join(TOOLS, "check_results.py"), out], capture_output=True, text=True)
        if shape.returncode != 0:     # a result outside the team's one shape is not judged
            refuse("the try's result is not in the team's results shape (tools/check_results.py) -- nothing judged:\n"
                   + "\n".join(l for l in shape.stdout.splitlines() if l.startswith("FAIL"))[:600] + "\n-- recorded as FAIL")
        rows = list(csv.DictReader(open(out)))
        meas, row = rule["measure"], rule["row"]
        subj_col = team.load()["results"]["subject_column"]
        hits = [x for x in rows if x.get("measure") == meas and x.get(subj_col) == row and x.get("month") == "ALL"
                and x.get("study") == study]          # the result must name this study: a row of another, or of none, is not its result
        if len(hits) != 1:
            refuse(f"the result has {len(hits)} rows with measure {meas}, {subj_col} {row}, month ALL and study {study}, not one -- recorded as FAIL")
        value = hits[0].get("value")
        try:
            ok = math.isfinite(float(value)) and judge(value, rule["pass if"])    # an infinite or missing number never passes
        except (ValueError, TypeError):
            value, ok = f"not a number ({value!r})", False
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return meas, row, value, ok


if __name__ == "__main__":
    main()
