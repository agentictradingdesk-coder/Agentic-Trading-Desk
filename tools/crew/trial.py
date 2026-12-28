#!/usr/bin/env python3
"""A paired trial for a change to how the crew works: the rule written before the runs, the runs, and the verdict.

usage: python3 tools/trial.py check docs/trials/<name>.md
why: book chapter 56
A change to a rule, a skill or the lessons is kept only if it beats the way things are now on a measure written before
the runs (randomised experiments on memory: arXiv 2610.18427; a harm-limited gate confirmed on held-out runs:
arXiv 2611.11342). The trial file says what is measured, which way is better, the margin, what must not get worse and
by how much, and how many runs per arm; then one table row per run (arms "now" and "changed"), each with its record.
This program computes the means and the verdict, and checks:
  1. every part is filled in, and the margin and harm limit are numbers;
  2. in git, the "What is measured" section was committed before any row of "Runs" (the rule came first), and the
     change, the observable, which way is better, the margin, the harm, the harm limit and the runs per arm are word for
     word what that first commit said;
  3. each arm has the stated number of runs, each run listed once; every record named exists and is used once, and was
     made after the rule was committed (the UTC stamp in its name, or else when git first saw it);
  4. the decision written matches the computed one: adopt only if the change beats "now" by the margin and harm rises
     by no more than the limit; "repeat" is allowed when the margin is missed by less than the run-to-run spread.
Prints PASS/FAIL lines and the verdict; exit 1 on any FAIL.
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
import statistics
import subprocess
import sys
sys.path.insert(0, os.path.dirname(_TOOLFILE))
import lines as checklines  # noqa: E402  (failures always printed, passes only with --all: book chapter 4)

LAB = os.path.dirname(os.path.dirname(_TOOLFILE))
PARTS = ["the change", "why", "what is measured", "runs", "decision"]
fails = []


def check(ok, what):
    checklines.line(ok, what)
    if not ok:
        fails.append(what)


def parts(txt):
    out, order, cur = {}, [], None
    for line in txt.split("\n"):
        m = re.match(r"^## (.+?)\s*$", line)
        if m:
            cur = m.group(1).strip().lower(); order.append(cur); out.setdefault(cur, [])
        elif cur:
            out[cur].append(line)
    return out, order


def fields(lines):
    return {m.group(1): m.group(2).strip() for m in (re.fullmatch(r"- ([a-z ]+): (.+)", l.strip()) for l in lines) if m}


def made_at(record, rule_commit):
    """When a run's record was made, in seconds since 1970: the UTC stamp in its name (tools/keep_record.py writes one),
    else the time git first saw it (never the rule's own commit); None when neither tells."""
    m = re.search(r"(\d{8}T\d{6}Z)", os.path.basename(record))
    if m:
        return int(datetime.datetime.strptime(m.group(1), "%Y%m%dT%H%M%SZ").replace(tzinfo=datetime.timezone.utc).timestamp())
    added = subprocess.run(["git", "log", "--diff-filter=A", "--format=%H %ct", "--", record], cwd=LAB, capture_output=True,
                           text=True).stdout.split()[-2:]
    if len(added) == 2 and added[0] != rule_commit:
        return int(added[1])
    return None


def verdict(rows, better, margin, harm_limit):
    by = {a: [r for r in rows if r["arm"] == a] for a in ("now", "changed")}
    m = {a: statistics.mean(r["obs"] for r in by[a]) for a in by}
    h = {a: statistics.mean(r["harm"] for r in by[a]) for a in by}
    gain = (m["changed"] - m["now"]) * (1 if better == "higher" else -1)
    spread = max(statistics.pstdev([r["obs"] for r in by[a]]) for a in by)
    if gain >= margin and h["changed"] - h["now"] <= harm_limit:
        v = "adopt"
    elif gain > 0 and margin - gain < spread and h["changed"] - h["now"] <= harm_limit:
        v = "repeat"
    else:
        v = "refuse"
    return v, m, h, gain, spread


def main():
    if len(sys.argv) != 3 or sys.argv[1] != "check":
        sys.exit(__doc__)
    p = os.path.realpath(sys.argv[2]); txt = open(p).read()
    s, order = parts(txt)
    check(order == PARTS, "the five parts, in order: " + ", ".join(PARTS))
    check(not re.search(r"<[^<>\n]+>", txt), "no placeholder left")
    f = fields(s.get("what is measured", []))
    need = ["observable", "better is", "margin", "harm", "harm limit", "runs per arm"]
    check(all(k in f for k in need), "what is measured gives: " + ", ".join(need))
    num = lambda k: float(f[k]) if k in f and re.fullmatch(r"-?\d+(\.\d+)?", f[k]) else None
    margin, limit = num("margin"), num("harm limit")
    n = int(f["runs per arm"]) if f.get("runs per arm", "").isdigit() else None
    check(margin is not None and margin > 0 and limit is not None and limit >= 0 and n and n >= 2 and f.get("better is") in ("lower", "higher"),
          "the margin, harm limit and runs per arm are numbers (margin > 0, at least 2 runs per arm), better is lower or higher")
    rows = []
    for l in s.get("runs", []):
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if len(c) == 5 and c[0] in ("now", "changed"):
            try:
                rows.append({"arm": c[0], "run": c[1], "obs": float(c[2]), "harm": float(c[3]), "record": c[4]})
            except ValueError:
                check(False, f"run row '{l.strip()[:60]}' has numbers for observable and harm")
    for a in ("now", "changed"):
        k = sum(1 for r in rows if r["arm"] == a)
        check(n is not None and k == n, f"arm '{a}' has {n} runs (found {k})")
    for a in ("now", "changed"):
        ids = [r["run"] for r in rows if r["arm"] == a]
        check(len(ids) == len(set(ids)), f"arm '{a}': each run is listed once")
    recs = [os.path.normpath(r["record"]) for r in rows]
    check(len(recs) == len(set(recs)), "each record is used once (one record for one run)")
    for r in rows:
        rec = os.path.join(LAB, r["record"])
        check(os.path.exists(rec), f"run {r['arm']} {r['run']}: its record {r['record']} exists")
    # the rule before the runs: the first commit of this file had "What is measured" filled in and no run rows
    rel = os.path.relpath(p, LAB)
    first = subprocess.run(["git", "log", "--diff-filter=A", "--format=%H", "--", rel], cwd=LAB, capture_output=True, text=True).stdout.split()
    if first:
        old = subprocess.run(["git", "show", f"{first[-1]}:{rel}"], cwd=LAB, capture_output=True, text=True).stdout
        so, _ = parts(old)
        fo = fields(so.get("what is measured", []))
        oldrows = [l for l in so.get("runs", []) if re.match(r"\|\s*(now|changed)\s*\|", l.strip())]
        frozen = ["observable", "better is", "margin", "harm", "harm limit", "runs per arm"]
        changed = [k for k in frozen if fo.get(k) != f.get(k)]
        change_text = lambda x: " ".join(" ".join(x.get("the change", [])).split())
        if change_text(so) != change_text(s):
            changed.insert(0, "the change")
        check(not changed and not oldrows,
              "the measure, margin and harm limit were committed before any run, and have not changed since (nor the change, "
              "which way is better, the harm or the runs per arm)" + (": changed after the first commit: " + ", ".join(changed) if changed else ""))
        t_rule = int(subprocess.run(["git", "log", "-1", "--format=%ct", first[-1]], cwd=LAB, capture_output=True, text=True).stdout.strip() or 0)
        for r in rows:
            made = made_at(r["record"], first[-1])
            check(made is not None and made >= t_rule, f"run {r['arm']} {r['run']}: its record was made after the rule was committed"
                  + ("" if made is not None else " (no UTC stamp in its name and not in git: when it was made cannot be told)"))
    else:
        check(False, "the trial file is committed in git (so the order of rule and runs can be checked)")
    if margin is not None and limit is not None and all(sum(1 for r in rows if r["arm"] == a) >= 2 for a in ("now", "changed")):
        v, m, h, gain, spread = verdict(rows, f.get("better is"), margin, limit)
        print(f"\nmeans: now {m['now']:.2f}, changed {m['changed']:.2f}; gain {gain:+.2f} (margin {margin}); "
              f"harm now {h['now']:.2f}, changed {h['changed']:.2f} (limit +{limit}); run-to-run spread {spread:.2f} -> {v}")
        written = " ".join(s.get("decision", [])).strip()
        wd = re.match(r"(adopt|refuse|repeat):", written)
        check(bool(wd) and wd.group(1) == v, f"the decision written ({wd.group(1) if wd else 'none'}) is the computed one ({v})")
    checklines.passed_note()
    print(f"\n{len(fails)} FAIL" if fails else "\nall PASS")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
