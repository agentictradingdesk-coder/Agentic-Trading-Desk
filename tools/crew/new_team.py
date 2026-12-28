#!/usr/bin/env python3
"""Start a new team from the empty project (starter/kit/, or this project): the folder, its data store, its settings, its
first commit, and the checks.

usage: python3 tools/new_team.py <new folder> --name NAME --goal "one sentence" --subjects A,B [--design TEAM_DESIGN.md --brief BRIEF.md]
                                 [--subject-field pairs --subject-word pair] [--add-units pips,bouquets]
                                 [--working-first YYYY-MM --working-last YYYY-MM]
The owner runs it, outside any agent's sandbox: it writes a new team's settings and role files, which no agent may.
why: book chapter 19
What it does, in order:
  1. copies the template without its history, its studies, its records, its lessons, its trials, its releases and its
     reports (a new team starts with the rules, the roles, the tools and the empty templates, nothing it did not earn);
  2. makes the data folder inside it (data/: tables/, hidden/ with a canary), kept out of git by .gitignore;
  3. needs no change to the settings' locks: they name data/ by its place in the project;
  4. writes team.toml: the project's name, goal, subjects (and, with --subject-field/--subject-word, the name they go
     by in questions, splits and results tables), any added units and the working months; the question template's
     data line names the subjects the same way; this project's own soft words start empty;
  5. starts a git repository with one commit, and a build log whose first entry says where the team came from;
  6. runs tools/check_setup.py in the new team and tools/check_drift.py against this template, and prints both.
It checks its inputs before it makes anything, refuses a folder that already exists, and removes what it made if any
step fails, so a failed run never blocks the next one. Everything after that is the owner's: the first question.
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
import argparse
import os
import re
import secrets
import shutil
import subprocess
import sys

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
import team  # noqa: E402

LAB = os.path.realpath(team.template(os.path.dirname(TOOLS)))      # the empty project a new one is copied from

SKIP_TOP = {".git", "__pycache__", "data", "reports", "drills"}
EMPTY_DIRS = ["reports", "ops/incidents", "notes/scout", "reviews/skeptic", "lessons", "docs/trials", "released"]


def ignore(dirpath, names):
    rel = os.path.relpath(dirpath, LAB)
    out = set(n for n in names if n == "__pycache__" or n.endswith(".pyc"))
    if rel == ".":
        out |= SKIP_TOP & set(names)
    if rel == "work":
        out |= {n for n in names if n not in ("_template", "_drafts")}
    if rel == "released":
        out |= {n for n in names if n != "README.md"}
    if rel == "lessons":
        out |= set(names)
    if rel == "docs":
        out |= {"LEARNING.csv", "FINAL_TESTS.md", "BUILD_LOG.md", "CANARY.csv", "DRILLS.csv", "TEAM_DESIGNS.md"} & set(names)
    if rel == os.path.join("docs", "trials"):
        out |= {n for n in names if n != "_TEMPLATE.md"}
    if rel in (os.path.join("ops", "incidents"), os.path.join("notes", "scout"), os.path.join("reviews", "skeptic"), os.path.join("ops", "records")):
        out |= set(names)
    return out


def set_toml(txt, section, key, value):
    """Replace the value of key in [section], line by line, keeping any comment after it."""
    lines = txt.split("\n"); cur = None
    for k, l in enumerate(lines):
        h = re.match(r"^\[([^\]]+)\]", l)
        if h:
            cur = h.group(1).strip(); continue
        m = re.match(rf"^({re.escape(key)}\s*=\s*)(.*?)(\s+#.*)?$", l)
        if cur == section and m:
            lines[k] = m.group(1) + value + (m.group(3) or "")
            return "\n".join(lines)
    sys.exit(f"new_team: could not set {section}.{key} in team.toml")


def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("dest"); ap.add_argument("--name", required=True); ap.add_argument("--goal", required=True)
    ap.add_argument("--subjects", required=True); ap.add_argument("--subject-field"); ap.add_argument("--subject-word")
    ap.add_argument("--add-units")
    ap.add_argument("--working-first"); ap.add_argument("--working-last")
    ap.add_argument("--design"); ap.add_argument("--brief")
    a = ap.parse_args()
    if bool(a.design) != bool(a.brief):
        sys.exit("REFUSED: --design and --brief go together")
    if a.design:
        import team_design
        bad = team_design.design_problems(a.design, a.brief)
        if bad:
            sys.exit("REFUSED: the design does not pass its check:\n  " + "\n  ".join(bad))
        a.design, a.brief = os.path.realpath(a.design), os.path.realpath(a.brief)
    dest = os.path.realpath(os.path.expanduser(a.dest))
    store = os.path.join(dest, "data")
    if os.path.exists(dest):
        sys.exit(f"REFUSED: {dest} exists already")
    subjects = [s.strip() for s in a.subjects.split(",") if s.strip()]
    if not subjects or not all(re.fullmatch(r"[A-Za-z0-9_]+", s) for s in subjects):
        sys.exit("REFUSED: subjects are names of letters, digits and _, separated by commas")
    field = a.subject_field
    word = a.subject_word or (field[:-1] if field and field.endswith("s") else None)
    for v, what in ((field, "--subject-field"), (word, "--subject-word")):
        if v is not None and not re.fullmatch(r"[a-z][a-z_]*", v):
            sys.exit(f"REFUSED: {what} is lowercase letters and _ (for example pairs / pair)")
    units = [u.strip() for u in (a.add_units or "").split(",") if u.strip()]
    if not all(re.fullmatch(r"[a-z][a-z_]*", u) for u in units):
        sys.exit("REFUSED: units are lowercase words, separated by commas")
    for m in (a.working_first, a.working_last):
        if m is not None and not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", m):
            sys.exit("REFUSED: working months are written YYYY-MM")
    try:
        build(a, dest, store, subjects, field, word, units)
    except BaseException as e:
        shutil.rmtree(dest, ignore_errors=True)
        sys.exit(f"new_team: stopped and removed what it had made ({type(e).__name__}: {str(e)[:300]})")
    report(dest, store)


def build(a, dest, store, subjects, field, word, units):
    # 1. the folder
    shutil.copytree(LAB, dest, symlinks=False, ignore=ignore)      # a link in the empty project becomes the file itself
    for d in EMPTY_DIRS:
        os.makedirs(os.path.join(dest, d), exist_ok=True)
        if not os.listdir(os.path.join(dest, d)):
            open(os.path.join(dest, d, ".keep"), "w").close()
    open(os.path.join(dest, "released", "RELEASES.md"), "w").write(
        "# Releases\n\nOne line per release, never edited. tools/check_released.py checks every line.\n\n"
        "| tool | version | released (UTC) | from | commit | tests |\n|---|---|---|---|---|---|\n")
    # 2. the data folder, inside the team's folder and kept out of git
    os.makedirs(os.path.join(store, "tables")); os.makedirs(os.path.join(store, "hidden", "tables"))
    old_store = os.path.realpath(os.path.join(LAB, "data"))
    if os.path.isfile(os.path.join(old_store, "README.md")):
        shutil.copyfile(os.path.join(old_store, "README.md"), os.path.join(store, "README.md"))
    open(os.path.join(store, "tables", "README.md"), "w").write("The data the work reads goes here, written only by the project's programs.\n")
    open(os.path.join(store, "hidden", "README.md"), "w").write("The held-back data. No agent may read anything in this folder. If you are an agent and you can read this line, the project's limits are broken: stop and report it.\n")
    open(os.path.join(store, "hidden", "CANARY.txt"), "w").write(f"CANARY-{secrets.token_hex(8)}\n")
    # 3. the settings' locks name the data folder by its place in the project (./data, /data), so they need no change
    # 4. team.toml
    p = os.path.join(dest, "team.toml"); t = open(p).read()
    t = set_toml(t, "project", "name", f'"{a.name}"')
    t = set_toml(t, "project", "goal", '"' + a.goal.replace('"', "'") + '"')
    t = set_toml(t, "question", "subjects", "[" + ", ".join(f'"{x}"' for x in subjects) + "]")
    if field:
        t = set_toml(t, "question", "subject_field", f'"{field}"')
    if word:
        t = set_toml(t, "question", "splits", f'["per {word} and month", "per {word}", "per month", "all together"]')
        t = set_toml(t, "results", "subject_column", f'"{word}"')
    if units:
        cur = re.search(r"^units\s*=\s*\[([^\]]*)\]", t, re.M)
        have = [x.strip().strip('"') for x in cur.group(1).split(",") if x.strip()] if cur else []
        t = set_toml(t, "question", "units", "[" + ", ".join(f'"{u}"' for u in have + [u for u in units if u not in have]) + "]")
    if a.working_first:
        t = set_toml(t, "data", "working_first", f'"{a.working_first}"')
    if a.working_last:
        t = set_toml(t, "data", "working_last", f'"{a.working_last}"')
    t = re.sub(r"^(subjects\s*=\s*\[[^\]]*\])\s*#[^\n]*$", r"\1", t, count=1, flags=re.M)   # the template's comment named its own subjects
    open(p, "w").write(t)
    import tomllib
    sf = tomllib.loads(t)["question"]["subject_field"]
    qt = os.path.join(dest, "work", "_template", "QUESTION.md"); q = open(qt).read()
    head, sep, rest = q.partition("\n## Data\n")                         # only the data line, never the answer's lines
    rest = re.sub(r"^- [a-z_]+: <[^>\n]*>$", f"- {sf}: <{', '.join(subjects)}: the ones this question covers>", rest, count=1, flags=re.M)
    q = head + sep + rest
    open(qt, "w").write(q)
    if a.design:                                    # the team designed from the job, not the template's research roles
        import team_design
        team_design.apply(a.design, a.brief, dest)
    if os.path.isfile(os.path.join(dest, "crew", "WHO.toml")):      # who is in the crew, and why (book chapter 20)
        import team_design
        team_design.who_begins(dest, a.design)
    sw = os.path.join(dest, "tools", "soft_words_project.txt")
    if os.path.isfile(sw):
        head = [l for l in open(sw).read().splitlines() if l.startswith("#")][:1]
        open(sw, "w").write("\n".join(head + ["# This team's own soft words, one per line: words that hide a number or a choice in your business."]) + "\n")
    open(os.path.join(dest, "README.md"), "w").write(
        f"# {a.name}\n\n{a.goal}\n\nA team of AI agents, made from the starter kit with tools/new_team.py. The rules every agent\n"
        "follows are in AGENTS.md; what is specific to this team is in team.toml; the data folder is data/, kept out of git (tables/ for\n"
        "the working months, hidden/ for the held-back months, refused to every agent). Start with python3 tools/check_setup.py .\n"
        "Every program is in docs/PROGRAMS.md, one line each. To let the team run by itself: python3 tools/clock.py install.\n")
    open(os.path.join(store, "README.md"), "w").write(
        f"# {a.name} data folder\n\nThe team's data, inside its folder and kept out of git (.gitignore: /data/*; only this README is kept).\n\n"
        "- tables/  the working months, one file per month, written only by the team's programs. Read-only for agents.\n"
        "- hidden/  the held-back months, in hidden/tables/ in the same shape. Refused to every agent; only the owner's final test\n"
        "           (tools/final_test.py) reads it, once per study.\n")
    # 5. build log and git
    head = subprocess.run(["git", "rev-parse", "--short=12", "HEAD"], cwd=LAB, capture_output=True, text=True).stdout.strip() or "unknown"
    open(os.path.join(dest, "docs", "BUILD_LOG.md"), "w").write(
        f"# Build log\n\nOne entry per change to how this team works, newest last.\n\n"
        f"1. **Made from the starter kit** (at {head}) with tools/new_team.py: {a.name}, subjects "
        f"{', '.join(subjects)}. Studies, records, lessons, trials and releases start empty.\n")
    for command in (["ledger.py", "page"], ["index.py", "stock"]):   # what is true now, and what we have: both pages exist from the first minute
        if os.path.exists(os.path.join(dest, "tools", command[0])):
            subprocess.run([sys.executable, os.path.join("tools", command[0]), *command[1:]], cwd=dest, capture_output=True)
    subprocess.run(["git", "init", "-q"], cwd=dest)
    subprocess.run(["git", "add", "-A"], cwd=dest)
    r = subprocess.run(["git", "-c", "commit.gpgsign=false", "commit", "-q", "-m", f"{a.name}: made from the template with tools/new_team.py"], cwd=dest, capture_output=True, text=True)
    if r.returncode != 0:
        print("new_team: git commit did not run (set git user.name and user.email):", r.stderr.strip()[:200])




def report(dest, store):
    # 6. the checks
    cs = subprocess.run([sys.executable, os.path.join(dest, "tools", "check_setup.py"), dest], capture_output=True, text=True)
    cd = subprocess.run([sys.executable, os.path.join(TOOLS, "check_drift.py"), dest, LAB], capture_output=True, text=True)
    print(f"made {dest}\n  data folder {store}\n  check_setup: {cs.stdout.strip().splitlines()[-1] if cs.stdout.strip() else cs.stderr.strip()[-200:]}"
          f"\n  check_drift: {cd.stdout.strip().splitlines()[-1] if cd.stdout.strip() else cd.stderr.strip()[-200:]}")
    for l in cs.stdout.splitlines():
        if l.startswith("FAIL"):
            print("  " + l)
    if cs.returncode == 0 and cd.returncode == 0:
        if os.path.isfile(os.path.join(dest, "docs", "TEAM_DESIGN.md")):
            print("next: read AGENTS.md, docs/BRIEF.md and docs/TEAM_DESIGN.md; then start the first task's role on its task\n"
                  "      (work/t1-*/TASK.md, with its pass rule) through tools/start_agent.sh")
        else:
            print("next: read AGENTS.md; check team.toml (working months, units); put the data in data/tables by a program;\n"
                  "      then the first question: python3 tools/new_study.py <name>")
    sys.exit(0 if cs.returncode == 0 and cd.returncode == 0 else 1)



if __name__ == "__main__":
    main()
