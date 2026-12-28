#!/usr/bin/env python3
"""The lab owner's install gate: TESTLAB's own keeper, part 1 (8 Dec 2026). On 8 Dec TESTLAB changed six lab programs while they ran
before testing them (keeper.py, scheduler.py, flow_guard.py, hook.py, real_runner.py, door.py); nothing stopped it.

A lab program (testlab/keeper/*.py and testlab/keeper/stacks/*.py, without test_*, run_*, planted_*) goes live only through
  python3 testlab/keeper/lab_install.py install <staged file> <live file> <proof file> <label> -- <test command ...>
which refuses unless the staged file differs from the live one, the proof file exists, is newer than the staged file and names
the live file, and the test command exits 0 (run from the team folder with STAGED=<staged file> in its environment). It keeps
the live file as <live>.pre_TESTLAB_<UTC>_<label>, copies the staged file in, compiles it, and writes a row to INSTALLS.tsv
(utc, live, sha16 before, sha16 after, proof, label, test command).
  lab_install.py check      the watched programs whose bytes differ from their last row (or that have no row); rc 1 if any
  lab_install.py baseline   a row for every watched program as it is now (once, when the gate starts)
The flow guard runs check() every minute (S16): a change with no row is written to LIVE_EDITS.tsv and is a lab owner case.

Procedures (9 Dec 2026): the lab owns every procedure, so the procedure files are watched too (PROC_GLOBS: the keeper of procedures
tools/proc, its procedure lists, the procedure pages docs/procedures, Archie's tools tools/archie). A procedure file changes
only by testlab/PROCEDURE_CHANGE_V1.md:
  ... install <staged> <live> <proof> <label> --request <request.md> -- <test command ...>
which also refuses unless the request (testlab/templates/PROCEDURE_CHANGE_REQUEST.md) names the live file and has from:, why:
and evidence: lines whose paths exist, and unless the test command FAILS on the live file as it is (STAGED=<live>): a test that
fails before the change and passes after it. A new file has no before. testlab/keeper/run_staged.py runs a test on a copy of
the file's folder with the staged file in place.
"""
import glob, hashlib, os, re, shutil, subprocess, sys, time
KDIR = os.path.dirname(os.path.abspath(__file__))
TL = os.path.dirname(KDIR)
TEAM = os.path.dirname(TL)
ROWS = os.path.join(KDIR, "INSTALLS.tsv")
HEAD = "utc\tlive\tsha16_before\tsha16_after\tproof\tlabel\ttest\n"


def sha16(p):
    try:
        return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
    except OSError:
        return "-"


PROC_GLOBS = ("tools/proc/*.py", "tools/proc/seats/*.py", "tools/proc/procedures/*.toml", "docs/procedures/*.md",
              "tools/archie/*.py")


def is_procedure(rel):
    return not rel.startswith("testlab/")


def watched():
    out = []
    for g in PROC_GLOBS:
        out += [os.path.relpath(p, TEAM) for p in sorted(glob.glob(os.path.join(TEAM, g))) if ".pre_" not in os.path.basename(p)]
    for p in sorted(glob.glob(os.path.join(KDIR, "*.py")) + glob.glob(os.path.join(KDIR, "stacks", "*.py"))):
        b = os.path.basename(p)
        if not b.startswith(("test_", "run_", "planted_")):
            out.append(os.path.relpath(p, TEAM))
    return out


def last_rows():
    last = {}
    if os.path.exists(ROWS):
        for line in open(ROWS, encoding="utf-8").read().splitlines()[1:]:
            f = line.split("\t")
            if len(f) >= 4:
                last[f[1]] = f[3]
    return last


def write_row(live, before, after, proof, label, test):
    new = not os.path.exists(ROWS)
    with open(ROWS, "a", encoding="utf-8") as fh:
        if new:
            fh.write(HEAD)
        fh.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\t{live}\t{before}\t{after}\t{proof}\t{label}\t{test}\n")


def check():
    """[(live, sha16 now, sha16 of its last row or None)] for every watched program that differs from its last row"""
    last = last_rows()
    return [(r, sha16(os.path.join(TEAM, r)), last.get(r)) for r in watched() if last.get(r) != sha16(os.path.join(TEAM, r))]


def request_faults(req, live):
    if not req:
        return ["a procedure file changes only with --request <file> (testlab/templates/PROCEDURE_CHANGE_REQUEST.md)"]
    if not os.path.isfile(req):
        return [f"no request file {req}"]
    t = open(req, encoding="utf-8", errors="replace").read()
    why = []
    if os.path.basename(live) not in t:
        why.append(f"the request does not name {os.path.basename(live)}")
    for k in ("from", "why", "evidence"):
        if not re.search(rf"(?mi)^-?\s*\**{k}\**\s*:\s*\S", t):
            why.append(f"the request has no {k}: line")
    m = re.search(r"(?mi)^-?\s*\**evidence\**\s*:\s*(.+)$", t)
    if m:
        paths = [x.strip(" `,;") for x in re.split(r"[\s,;]+", m.group(1)) if "/" in x]
        if not paths:
            why.append("the evidence: line names no file")
        for x in paths:
            if not os.path.exists(x if os.path.isabs(x) else os.path.join(TEAM, x)):
                why.append(f"the evidence {x} is not there")
    return why


def run_test(test, staged):
    try:
        r = subprocess.run(test, cwd=TEAM, capture_output=True, text=True, timeout=1800, env=dict(os.environ, STAGED=os.path.abspath(staged)))
        return r.returncode, (r.stdout + r.stderr)
    except subprocess.TimeoutExpired:
        return 124, "the test command passed 1800 s"


def publish_faults(staged):
    """The crew folder is published: a staged file must hold no person's name, message id, dated owner quote or bad word
    (tools/crew/check_publish_clean.py and its allow list)."""
    chk = os.path.join(TEAM, "tools", "crew", "check_publish_clean.py")
    if not os.path.isfile(chk):
        return [f"the publish check {chk} is missing"]
    r = subprocess.run([sys.executable, chk, staged], capture_output=True, text=True)
    if r.returncode == 0:
        return []
    hits = [l for l in r.stdout.splitlines() if "\t" in l][:3]
    return ["the staged file is not fit to publish (no name, message id, dated owner quote or bad word): " + " | ".join(hits)]


def install(staged, live, proof, label, test, req=None):
    live_r = os.path.relpath(os.path.abspath(live), TEAM)
    why = []
    proc = is_procedure(live_r)
    if proc:
        if live_r not in watched():
            why.append(f"{live_r} is not a watched procedure file ({', '.join(PROC_GLOBS)})")
        why += request_faults(req, live)
    if not os.path.isfile(staged):
        why.append(f"no staged file {staged}")
    elif os.path.exists(live) and sha16(staged) == sha16(live):
        why.append("the staged file is the same as the live one")
    if not os.path.isfile(proof):
        why.append(f"no proof file {proof}")
    else:
        if os.path.isfile(staged) and os.path.getmtime(proof) < os.path.getmtime(staged):
            why.append("the proof is older than the staged file: test the file you install, then write the proof")
        if os.path.basename(live) not in open(proof, encoding="utf-8", errors="replace").read():
            why.append(f"the proof does not name {os.path.basename(live)}")
    if os.path.isfile(staged):
        why += publish_faults(staged)
    if not test:
        why.append("no test command after --")
    if not label or not label.replace("_", "").isalnum():
        why.append("the label is one word (letters, digits, _)")
    if why:
        print("REFUSED: " + "; ".join(why))
        return 1
    before_rc = "-"
    if proc and os.path.exists(live):
        before_rc, out = run_test(test, live)
        if before_rc == 0:
            print("REFUSED: the test command passes on the live file as it is: it does not show the change (a test must fail "
                  "before the change and pass after it)\n" + out[-800:])
            return 1
    rc, out = run_test(test, staged)
    if rc != 0:
        print(f"REFUSED: the test command exited {rc}:\n" + out[-1500:])
        return 1
    if staged.endswith(".py"):
        try:
            compile(open(staged, encoding="utf-8").read(), staged, "exec")
        except SyntaxError as e:
            print(f"REFUSED: the staged file does not compile: {e}")
            return 1
    before = sha16(live)
    if os.path.exists(live):
        shutil.copy2(live, f"{live}.pre_TESTLAB_{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}_{label}")
    else:
        os.makedirs(os.path.dirname(os.path.abspath(live)), exist_ok=True)
    tmp = live + ".installing"
    shutil.copy2(staged, tmp)
    os.replace(tmp, live)                    # one step: a run never reads half a file
    note = (f"request {os.path.relpath(os.path.abspath(req), TEAM)}; before rc {before_rc}; " if proc else "")
    write_row(live_r, before, sha16(live), os.path.relpath(os.path.abspath(proof), TEAM), label, (note + " ".join(test))[:400])
    print(f"installed {live_r} ({before} -> {sha16(live)}); test rc 0" + (f" (rc {before_rc} on the old file)" if proc else "")
          + f"; proof {proof}")
    return 0


def main(a):
    if len(a) >= 1 and a[0] == "check":
        bad = check()
        for r, now_, was in bad:
            print(f"CHANGED WITHOUT THE GATE: {r} (now {now_}, last installed {was or 'never'})")
        if not bad:
            print("every watched lab program and procedure file is as installed")
        return 1 if bad else 0
    if a == ["baseline"]:
        last = last_rows()
        n = 0
        for r in watched():
            if r not in last:
                write_row(r, "-", sha16(os.path.join(TEAM, r)), "-", "baseline", "the gate started: the program as it was")
                n += 1
        print(f"baseline: {n} rows written ({len(watched())} watched)")
        return 0
    if len(a) >= 6 and a[0] == "install" and "--" in a:
        i = a.index("--")
        if i == 5:
            return install(a[1], a[2], a[3], a[4], a[i + 1:])
        if i == 7 and a[5] == "--request":
            return install(a[1], a[2], a[3], a[4], a[i + 1:], a[6])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
