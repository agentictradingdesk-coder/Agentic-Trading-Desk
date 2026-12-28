#!/usr/bin/env python3
"""The crew's work lists: what each scheduled crew job has to do tonight, read from files only, the same answer every time.

usage: python3 tools/crew_lists.py <kind> --lab <lab> --ops <ops> --slot YYYY-MM-DDTHH:MM:SSZ
why: book chapter 9 (the conductor)
Prints a header line "# <kind> at <slot>: N items", then one item per line, sorted. The conductor (tools/conductor.py)
runs this program before every crew job and reads the header back: no header means the list could not be made, and the
job stops (an empty answer is never read as "everything", the lesson of a disk-erasing tool that read an empty list of
machines as all of them). A header saying 0 items means nothing to do: the job runs, writes its line and changes nothing.
Kinds:
  ready_studies    work/<study>/ whose QUESTION.md says "Status: ready (...)", with an open checklist item ("- [ ]"),
                   no BLOCKED in its NOW and no HOLD file
  scored_runs      work/<study>/results/run_NNN.csv holding a 'score' row, with no run_NNN_autopsy.md yet
  idea_board       one item, the idea board (ideas/BOARD.md), once a night
  lessons_to_file  work/<study> with a line under FAILED in PROGRESS.md that lessons/FILED.tsv does not hold yet
  morning_report   one item, the night the morning page judged (needs its rows in <ops>/morning/MORNINGS.csv)
  autopsies_to_draft work/<study> whose newest autopsy (results/run_NNN_autopsy.md) no draft names yet in its WHY.md
                   ("- from: autopsy <study> run_NNN"): Doc drafts the next question from it (book chapter 61)
  drafts_waiting   work/_drafts/<name> with a DRAFT_QUESTION.md and no DECIDED file (book chapter 61: the charter job)
  proposals_waiting work/<study> sealed under the charter (docs/QUESTION_REGISTER.tsv), its PROPOSAL.md claiming yes, its
                   seal at least 7 days before the slot, and no line in docs/FORWARD.md yet (the forward referee's job:
                   it judges once, when the hours after the seal hold the question's min_drops; until then it waits)
  moves_due        a strategy that a rule of the ladder moves now (tools/lifecycle.py judges; book chapter 60)
A study folder whose name starts with _ (templates, drafts) is never on a list. Agents never write these lists.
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
import glob
import hashlib
import os
import re
import sys


def studies(lab):
    return sorted(d for d in glob.glob(os.path.join(lab, "work", "*")) if os.path.isdir(d) and not os.path.basename(d).startswith("_"))


def section(text, name):
    m = re.search(rf"(?ms)^## {name}\s*$(.*?)(?=^## |\Z)", text)
    return m.group(1) if m else ""


def ready_studies(lab, ops, slot):
    out = []
    for d in studies(lab):
        p = os.path.join(d, "PROGRESS.md")
        if not os.path.isfile(p) or os.path.exists(os.path.join(d, "HOLD")):
            continue
        q = os.path.join(d, "QUESTION.md")       # only a question marked ready (by the owner or the charter) gets a turn
        if not os.path.isfile(q) or not re.search(r"(?m)^Status: ready \(", open(q).read()):
            continue
        t = open(p).read()
        if "- [ ]" in section(t, "CHECKLIST") and "BLOCKED" not in section(t, "NOW"):
            out.append(os.path.basename(d))
    return out


def scored_runs(lab, ops, slot):
    out = []
    for d in studies(lab):
        for f in sorted(glob.glob(os.path.join(d, "results", "run_[0-9][0-9][0-9].csv"))):
            run = os.path.basename(f)[:-4]
            if os.path.exists(os.path.join(d, "results", run + "_autopsy.md")):
                continue
            with open(f, newline="") as fh:
                if any("score" in row for row in csv.reader(fh)):
                    out.append(f"{os.path.basename(d)} {run}")
    return out


def idea_board(lab, ops, slot):
    return ["ideas/BOARD.md"]


def failed_lines(study_dir):
    p = os.path.join(study_dir, "PROGRESS.md")
    if not os.path.isfile(p):
        return []
    return [ln.strip() for ln in section(open(p).read(), "FAILED").splitlines() if ln.strip().startswith("-")]


def line_id(study, ln):
    return hashlib.sha256(f"{study}\t{ln}".encode()).hexdigest()[:16]


def filed(lab):
    p = os.path.join(lab, "lessons", "FILED.tsv")
    return {ln.split("\t")[0] for ln in open(p)} if os.path.isfile(p) else set()


def lessons_to_file(lab, ops, slot):
    have = filed(lab)
    return [os.path.basename(d) for d in studies(lab) if any(line_id(os.path.basename(d), ln) not in have for ln in failed_lines(d))]


def morning_report(lab, ops, slot):
    night = (slot - dt.timedelta(days=1)).strftime("%Y-%m-%d") if slot.hour < 12 else slot.strftime("%Y-%m-%d")
    return [night]


def drafted_from(lab):
    out = set()
    for w in glob.glob(os.path.join(lab, "work", "_drafts", "*", "WHY.md")):
        out |= set(re.findall(r"(?m)^- from: autopsy ([a-z0-9][a-z0-9-]*) (run_\d{3})\s*$", open(w).read()))
    return out


def newest_autopsy(study_dir):
    a = sorted(glob.glob(os.path.join(study_dir, "results", "run_[0-9][0-9][0-9]_autopsy.md")))
    return os.path.basename(a[-1])[:7] if a else None


def autopsies_to_draft(lab, ops, slot):
    done = drafted_from(lab)
    return [os.path.basename(d) for d in studies(lab) if newest_autopsy(d) and (os.path.basename(d), newest_autopsy(d)) not in done]


def drafts_waiting(lab, ops, slot):
    return [os.path.basename(d) for d in sorted(glob.glob(os.path.join(lab, "work", "_drafts", "*")))
            if os.path.isfile(os.path.join(d, "DRAFT_QUESTION.md")) and not os.path.exists(os.path.join(d, "DECIDED"))]


def proposals_waiting(lab, ops, slot):
    reg = os.path.join(lab, "docs", "QUESTION_REGISTER.tsv")
    names = {ln.split("\t")[1] for ln in open(reg) if ln.count("\t") >= 2 and not ln.startswith("utc\t")} if os.path.isfile(reg) else set()
    fw = os.path.join(lab, "docs", "FORWARD.md")
    judged = set(re.findall(r"(?m)^\| [0-9-]+ [0-9:]+ \| ([a-z0-9][a-z0-9-]*) \|", open(fw).read())) if os.path.isfile(fw) else set()
    out = []
    for name in sorted(names - judged):
        d = os.path.join(lab, "work", name)
        sp, pp = os.path.join(d, "SEAL.json"), os.path.join(d, "PROPOSAL.md")
        if not (os.path.isfile(sp) and os.path.isfile(pp)) or not re.search(r"(?m)^- claim: yes\s*$", open(pp).read()):
            continue
        m = re.search(r'"sealed_at": "([0-9TZ:-]+)"', open(sp).read())
        if m and dt.datetime.strptime(m.group(1), "%Y-%m-%dT%H:%M:%SZ") <= slot - dt.timedelta(days=7):
            out.append(name)
    return out


def moves_due(lab, ops, slot):
    """Strategies a rule of the ladder moves now (tools/lifecycle.py judges; book chapter 60)."""
    import lifecycle
    if not os.path.isfile(os.path.join(lab, "docs", "CHARTER.toml")):
        return []
    return lifecycle.moves_due(lab, slot)


def changes_due(lab, ops, slot):
    """Standard changes to decide or to end (tools/standard_change.py due; book chapter 55): proposals not yet
    decided, and changes in force whose weeks are up."""
    import standard_change
    if not os.path.isfile(os.path.join(lab, "docs", "STANDARD_CHANGES.toml")):
        return []
    return standard_change.due(lab, slot)


KINDS = {"ready_studies": ready_studies, "scored_runs": scored_runs, "idea_board": idea_board,
         "lessons_to_file": lessons_to_file, "morning_report": morning_report, "drafts_waiting": drafts_waiting, "autopsies_to_draft": autopsies_to_draft,
         "proposals_waiting": proposals_waiting, "moves_due": moves_due,
         "changes_due": changes_due}


def make(kind, lab, ops, slot):
    """The list's text (header and items)."""
    items = sorted(KINDS[kind](lab, ops, slot))
    return f"# {kind} at {slot:%Y-%m-%dT%H:%M:%SZ}: {len(items)} items\n" + "".join(i + "\n" for i in items)


def main():
    a = sys.argv[1:]
    if not a or a[0] not in KINDS or "--lab" not in a or "--ops" not in a or "--slot" not in a:
        sys.exit(__doc__)
    slot = dt.datetime.strptime(a[a.index("--slot") + 1], "%Y-%m-%dT%H:%M:%SZ")
    sys.stdout.write(make(a[0], a[a.index("--lab") + 1], a[a.index("--ops") + 1], slot))


if __name__ == "__main__":
    main()
