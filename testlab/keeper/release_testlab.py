#!/usr/bin/env python3
"""Release a test-lab tool whose steps are all ticked (TESTLAB seat, 7 Dec 2026).

usage: python3 -B testlab/keeper/release_testlab.py <tool> [--version 1.0.0]
  1. ~/volat_release/TestLab/<tool>/<TOOL>_V1_0/: src, tests, pages, proof, receipts; README.md, TOOL_CARD.md and
     CHANGELOG.md naming the edition; tests run from a writable copy proven equal (diff -rq); files made read-only;
     `current` points at the edition; TestLab/AGENTS.md gets the tool's row; release_index check, then write.
  2. ~/dev/trading_lab/work/_candidates/<tool>/: the same files, CARD.md with the six sections, and a unittest file that
     runs the pytest suite, so tools/release.py (the owner's own command) can release it. Prints the owner's paste lines.
Refuses when a step is not ticked, or a test fails from the copy. Never touches an existing edition.
"""
import datetime, json, os, re, shutil, stat, subprocess, sys, tempfile, tomllib

TL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REL = os.path.expanduser("~/volat_release")
AREA = os.path.join(REL, "TestLab")
TLAB = os.path.expanduser("~/dev/trading_lab")
IDX = os.path.join(REL, "Strategy/home_kit/current/release_index_v1.py")
COPY = ("src", "tests", "proof", "receipts", "ARCHITECTURE.md", "SCOPE.md", "ASK.md", "STATUS.md", "answers.toml",
        "decisions.toml", "card.parquet")
NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sh(cmd, cwd=None, env=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env)
    return r.returncode, (r.stdout + r.stderr).strip()


def ro(path):
    for root, dirs, files in os.walk(path):
        for f in files:
            p = os.path.join(root, f)
            os.chmod(p, os.stat(p).st_mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    tool = a[0]
    ver = a[a.index("--version") + 1] if "--version" in a else "1.0.0"
    ed = f"{tool.upper()}_V{ver.split('.')[0]}_{ver.split('.')[1]}"
    h = os.path.join(TL, "tools", tool)
    s = json.load(open(os.path.join(h, ".keeper", "state.json")))
    flow = tomllib.load(open(os.path.join(TL, "keeper", "flow_one.toml"), "rb"))
    nsteps = len(flow.get("step", flow.get("steps", [])))
    stx = open(os.path.join(h, "STATUS.md")).read() if os.path.exists(os.path.join(h, "STATUS.md")) else ""
    if s.get("blocked") or "All steps passed" not in stx:
        sys.exit(f"NOT RELEASED: {tool} is at step {s.get('pos')} of {nsteps} or blocked")
    c = s["card"]
    envbin = os.path.join(TL, ".venv_analysis/bin") if os.path.exists(os.path.join(h, ".keeper/env")) and \
        "analysis" in open(os.path.join(h, ".keeper/env")).read() else os.path.join(TL, ".venv/bin")

    # 1. stage the edition
    tmp = tempfile.mkdtemp(prefix=f"rel_{tool}_")
    stg = os.path.join(tmp, ed)
    os.makedirs(stg)
    for x in COPY:
        p = os.path.join(h, x)
        if os.path.isdir(p):
            shutil.copytree(p, os.path.join(stg, x), ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
        elif os.path.isfile(p):
            shutil.copy2(p, stg)
    scope = open(os.path.join(h, "SCOPE.md")).read() if os.path.exists(os.path.join(h, "SCOPE.md")) else ""
    job = re.search(r"## Job\n(.+?)(\n## |\Z)", scope, re.S)
    job = (job.group(1).strip() if job else c.get("ask", "")[:600]).replace("\n", " ")
    readme = f"""# {tool} ({ed})

Edition {ed}, released {NOW} by the TESTLAB seat. Every step of the test lab's fixed path (flow_one: scope, rules,
research, contract, architecture, judge, tests before code, owner's yes, build, every test level, verdict, a fresh
agent's trial, register) passed with an independent review; STATUS.md lists each step and its receipt.

What it does: {job}

Run: `{c.get('command', '')}` from this folder, with `{envbin}/python`.
Input: {c.get('input', '')}
Output: {c.get('output_row', '')}
Real days: {c.get('real_days', '')}

## How to change
A change is a new edition, never an edit here: ask the test lab (testlab/k ask {tool} <ask file>), the keeper takes the
tool through every step again, then `python3 -B testlab/keeper/release_testlab.py {tool} --version <next>` releases it.
"""
    card = f"""# {tool}: tool card ({ed})

## What it does
{job}

## Command
`{c.get('command', '')}`

## Inputs
{c.get('input', '')}

## Outputs
{c.get('output_row', '')}  Key columns: {c.get('key_columns', '')}. Receipt: {c.get('receipt_fields', '')}.

## Limits
Real days: {c.get('real_days', '')}. Imports: {c.get('imports', '')}. Mutation survivors: {c.get('survivors', '')} \
{c.get('survivor_reasons', '')}

## Tests
tests/ (pytest). Pass lines: {c.get('pass_lines', '')}. Judge: {c.get('judge', '')}.

## How to change
A change is a new edition through the test lab's keeper and release_testlab.py; never edit an installed edition.

## Owner
the owner (asked 7 Dec 2026). Built by {s.get('crew', {}).get('builder')}, tested by {s.get('crew', {}).get('tester')},
kept by the TESTLAB seat.
"""
    open(os.path.join(stg, "README.md"), "w").write(readme)
    open(os.path.join(stg, "TOOL_CARD.md"), "w").write(card)
    open(os.path.join(stg, "CARD.md"), "w").write(card)
    open(os.path.join(stg, "CHANGELOG.md"), "w").write(
        f"# {tool} changelog\n\n- {ed} ({NOW}): first edition: analysis and testing tools are released "
        f"in the volat_release folder.\n")
    open(os.path.join(stg, "test_release_wrapper.py"), "w").write(
        "import os, subprocess, sys, unittest\n\n\nclass Suite(unittest.TestCase):\n    def test_pytest_suite(self):\n"
        "        d = os.path.dirname(os.path.abspath(__file__))\n"
        f"        py = os.environ.get('TESTLAB_PY', {os.path.join(envbin, 'python')!r})\n"
        "        import tempfile\n        w = tempfile.mkdtemp()\n"
        f"        os.symlink({os.path.join(AREA, 'tools')!r}, os.path.join(w, 'tools'))\n"
        "        import shutil\n"
        f"        x = os.path.join({os.path.join(TL, '.release_runs')!r}, 'tl_%d' % os.getpid(), os.path.basename(d))\n"
        "        shutil.copytree(d, x)   # inside the lab, so tests find the lab's real stores as they are\n"
        "        r = subprocess.run([py, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '--rootdir', x, os.path.join(x, 'tests')], cwd=w)\n"
        "        self.assertEqual(r.returncode, 0)\n")

    # tests from a writable copy, proven equal
    # the test copy sits inside the lab (testlab/.release_runs) so tests that find the lab's real stores by walking up
    # find them as they are; the edition's own files are proven equal first
    run = os.path.join(TL, ".release_runs", f"{tool}_{NOW.replace(':', '')}", ed)
    os.makedirs(os.path.dirname(run), exist_ok=True)
    shutil.copytree(stg, run)
    rc, out = sh(["diff", "-rq", stg, run])
    if rc:
        sys.exit("NOT RELEASED: the test copy differs: " + out)
    os.makedirs(os.path.join(AREA, "tools"), exist_ok=True)
    os.symlink(os.path.join(AREA, "tools"), os.path.join(tmp, "tools"))   # sibling lab tools (receipt) as released
    rc, out = sh([os.path.join(envbin, "python"), "-m", "pytest", "-q", "-p", "no:cacheprovider", "--rootdir", run,
                  os.path.join(run, "tests")], cwd=tmp,
                 env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1", ARROW_DEFAULT_MEMORY_POOL="system"))
    last = out.splitlines()[-1] if out else ""
    if rc:
        sys.exit(f"NOT RELEASED: tests failed from the copy: {last}")
    print(f"tests from the copy: {last}")
    shutil.rmtree(os.path.dirname(run), ignore_errors=True)   # : clean up (the copy was proven equal and tested)

    # install
    dst = os.path.join(AREA, tool, ed)
    if os.path.exists(dst):
        sys.exit(f"NOT RELEASED: {dst} exists; a fix is a new edition")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copytree(stg, dst)
    ro(dst)
    ag = os.path.join(AREA, "AGENTS.md")
    if not os.path.exists(ag):
        open(ag, "w").write("# TestLab: start here (area page)\n\nThe test lab's analysis and testing tools, each built "
                            "through the keeper's fixed path (~/dev/AI_Trading_Team/testlab, flow_one) by the TESTLAB seat "
                            "for the owner. Data: 12 Sep 2025 to 31 May 2026; June 2026 on is closed.\n\n"
                            "| tool | edition | the question it answers |\n|---|---|---|\n")
    else:
        shutil.copy2(ag, f"{ag}.pre_TESTLAB_{NOW.replace('-', '').replace(':', '')}")
    rows = [l for l in open(ag).read().splitlines() if not l.startswith(f"| `{tool}` |")]
    rows.append(f"| `{tool}` | {ed} | {job[:300]} |")
    open(ag, "w").write("\n".join(rows) + "\n")
    rc, out = sh([sys.executable, "-B", IDX, "check", REL, "--tool", f"TestLab/{tool}", "--edition", ed])
    print(f"index check: rc {rc}: {out[-600:]}")
    if rc != 0:
        sys.exit(f"HELD: {dst} installed, current not moved (the document gate refused)")
    cur = os.path.join(AREA, tool, "current")
    if os.path.islink(cur):
        os.unlink(cur)
    os.symlink(ed, cur)
    lk = os.path.join(AREA, "tools", tool)                # TestLab/tools/<tool>: how a lab tool finds a sibling
    if os.path.islink(lk):
        os.unlink(lk)
    os.symlink(os.path.join("..", tool, "current"), lk)
    if rc == 0:
        rc2, out2 = sh([sys.executable, "-B", IDX, "write", REL])
        print(f"index write: rc {rc2}: {out2[-300:]}")
        print(mark_released(os.path.join(TL, "TOOLS_INDEX.parquet"), tool, ed, NOW))

    # 2. trading_lab candidate
    cand = os.path.join(TLAB, "work", "_candidates", tool)
    if os.path.exists(cand):
        shutil.move(cand, f"{cand}.pre_TESTLAB_{NOW.replace('-', '').replace(':', '')}")
    shutil.copytree(stg, cand)
    print(f"\nvolat_release: {dst} (current -> {ed})\ntrading_lab candidate: {cand}\nowner's paste lines:\n"
          f"  cd {TLAB} && git add work/_candidates/{tool} && git commit -m 'candidate {tool} {ver}' && "
          f"python3 tools/release.py {tool} {ver} work/_candidates/{tool}")
    shutil.rmtree(tmp, ignore_errors=True)
    paste()


def mark_released(idx, tool, ed, when):
    """The lab's index row of the tool says the edition now current (8 Dec 2026: the ten released tools still said
    "TRIAL, not reviewed", the words step B8 writes at registration)."""
    import polars as pl
    d = pl.read_parquet(idx)
    if tool not in d["tool"].to_list():
        return f"TOOLS_INDEX: {tool} has no row (step B8 writes it); not marked"
    d.with_columns(pl.when(pl.col("tool") == tool).then(pl.lit(f"released {ed} ({when})")).otherwise(pl.col("state"))
                   .alias("state")).write_parquet(idx)
    return f"TOOLS_INDEX: {tool} marked released {ed}"


def paste():
    """The owner's paste script for ~/dev/trading_lab/released: every TestLab tool's current edition, rewritten each time."""
    P = "${DATA_DRIVE}/LAB_DATA/SEATS/TESTLAB/TRADING_LAB_RELEASE_PASTE.sh"
    rows = []
    for tool in sorted(os.listdir(AREA)):
        cur = os.path.join(AREA, tool, "current")
        if tool == "tools" or not os.path.islink(cur):
            continue
        m = re.search(r"_V(\d+)_(\d+)$", os.readlink(cur))
        if m and os.path.isdir(os.path.join(TLAB, "work", "_candidates", tool)):
            rows.append((tool, f"{m.group(1)}.{m.group(2)}.0"))
    lines = ["#!/bin/zsh", "# the owner's paste lines (generated by testlab/keeper/release_testlab.py): release the test-lab tools",
             "# into ~/dev/trading_lab/released (owner only). A tool already released at that version is refused and skipped.",
             "cd ~/dev/trading_lab", "git add " + " ".join(f"work/_candidates/{t}" for t, _ in rows),
             'git commit -m "test-lab candidates" || true']
    lines += [f"python3 tools/release.py {t} {v} work/_candidates/{t} || true" for t, v in rows]
    open(P, "w").write("\n".join(lines) + "\n")
    os.chmod(P, 0o755)


if __name__ == "__main__":
    main()
