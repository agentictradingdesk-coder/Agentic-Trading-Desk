#!/usr/bin/env python3
"""Make or remove a bench: a separate working copy of the project for one study (a git worktree on its own branch).

usage: python3 tools/new_bench.py <study>            the owner makes a bench for work/<study>
       python3 tools/new_bench.py <study> --remove   the owner removes it, after merging or dropping its branch
why: book chapter 22 (W4).
A bench lives next to the project, in <project>_benches/<study>, on the branch bench/<study>. Agents started there
(<bench>/tools/start_agent.sh) change only the bench; nothing reaches the project's main branch until the owner merges
it. The bench has the same rules and limits as the project (they are in git). The data folder is kept out of git, so the
bench gets a link to the project's working tables only (data/tables); the held-back months never reach a bench.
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
import filecmp
import os
import subprocess
import sys

lab = os.path.dirname(os.path.dirname(_TOOLFILE))


def git(*args, cwd=lab):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    study = args[0]
    bench = os.path.join(os.path.dirname(lab), os.path.basename(lab) + "_benches", study)
    branch = f"bench/{study}"
    if "--remove" in sys.argv:
        r = git("worktree", "remove", bench)   # git refuses when the bench has changes not committed
        if r.returncode:
            sys.exit(f"not removed: {r.stderr.strip()}")
        print(f"removed {bench} (the branch {branch} stays until you delete it)")
        return
    if git("rev-parse", "--is-inside-work-tree").returncode:
        sys.exit("the project is not a git repository: a bench is a git worktree")
    if git("ls-files", "--error-unmatch", f"work/{study}/QUESTION.md").returncode:
        sys.exit(f"work/{study}/QUESTION.md is not committed: create the study (tools/new_study.py) and commit it first")
    if os.path.exists(bench):
        sys.exit(f"exists already: {bench}")
    r = git("worktree", "add", "-b", branch, bench)
    if r.returncode:
        sys.exit(f"git worktree add failed: {r.stderr.strip()}")
    os.makedirs(os.path.join(bench, "data"), exist_ok=True)
    os.symlink(os.path.join(lab, "data", "tables"), os.path.join(bench, "data", "tables"))
    os.makedirs(os.path.join(bench, "data", "hidden"), exist_ok=True)   # empty: the held-back months never reach a bench
    open(os.path.join(bench, "data", "hidden", "README.md"), "w").write("Empty on purpose: the held-back months stay in the project, never in a bench.\n")
    same_data = os.path.realpath(os.path.join(bench, "data", "tables")) == os.path.realpath(os.path.join(lab, "data", "tables"))
    same_limits = filecmp.cmp(os.path.join(lab, ".claude", "settings.json"), os.path.join(bench, ".claude", "settings.json"), shallow=False)
    if not (same_data and same_limits):
        sys.exit(f"made {bench}, but its tables link or its limits differ from the project's: remove it and check")
    print(f"made {bench} on the branch {branch}, with the project's limits and a link to its working tables.\n"
          f"start an agent there:  {bench}/tools/start_agent.sh doc {study} --night\n"
          f"when done: review, then merge {branch} into the main branch, then: python3 tools/new_bench.py {study} --remove")


if __name__ == "__main__":
    main()
