#!/usr/bin/env python3
"""Nothing leaves without you: a trading report is copied to approved/ only when the owner's approval names its exact
fingerprint and has seen every alarm in it, and an audit finds anything in approved/ that got there another way.

usage: python3 tools/publish_report.py fingerprint <report folder>    the report's fingerprint (its four files)
       python3 tools/publish_report.py view <report folder>           what the owner must look at before saying yes
       python3 tools/publish_report.py publish <report folder>        the owner: copy it to approved/, if approved
       python3 tools/publish_report.py waiting <study> [<study> ...]  reports with no approval naming them
       python3 tools/publish_report.py audit                          every report in approved/ has its approval
why: book chapter 25
A bank's daily P&L is approved by the business before it is final; an agent's draft is the person's to send (the
product rule of smart replies; OWASP's "excessive agency"). Here the approval is a line the owner writes, by hand, in
docs/APPROVALS.md, a file no agent may write (the guard, the deny rules and the sandbox; tools/check_setup.py):
  - <YYYY-MM-DD> approve <fingerprint> alarms <N>: <the owner's words>
The fingerprint is the sha256 of the report's REPORT.md, FACTS.csv, results/run_001.csv and results/run_001.cmd: any edit
after the approval changes it, and the approval no longer names the report. N must equal the number of problems the
report lists under what went wrong: an approval that has not counted the alarms is no approval (97 warning e-mails were
sent before Knight Capital's open in 2012 and nobody acted on them). publish also refuses a report that fails any of its
checks (tools/check_report.py, tools/check_facts.py, tools/reconcile.py, tools/recount.py) or whose ledger fails
tools/paper.py --check. approved/ is written only here, by the owner; no agent role has a publish step.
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
import hashlib
import os
import re
import shutil
import subprocess
import sys

TOOLS = os.path.dirname(_TOOLFILE)
LAB = os.path.realpath(os.path.dirname(TOOLS))
FILES = ["REPORT.md", "FACTS.csv", "results/run_001.csv", "results/run_001.cmd"]
APPROVALS = os.path.join(LAB, "docs", "APPROVALS.md")
APPROVED = os.path.join(LAB, "approved")
LINE = re.compile(r"^- (\d{4}-\d{2}-\d{2}) approve ([0-9a-f]{64}) alarms (\d+): (.+)$")


def fingerprint(folder):
    h = hashlib.sha256()
    for f in FILES:
        p = os.path.join(folder, f)
        if not os.path.isfile(p):
            return None
        h.update(f.encode() + b"\0" + hashlib.sha256(open(p, "rb").read()).hexdigest().encode() + b"\n")
    return h.hexdigest()


def approvals():
    out = {}
    if os.path.isfile(APPROVALS):
        for l in open(APPROVALS).read().splitlines():
            m = LINE.match(l.strip())
            if m:
                out[m.group(2)] = {"date": m.group(1), "alarms": int(m.group(3)), "words": m.group(4), "line": l.strip()}
    return out


def alarms(folder):
    text = open(os.path.join(folder, "REPORT.md")).read()
    m = re.search(r"(?ms)^## Answer\s*$(.*?)(?=^## )", text)
    ans = m.group(1) if m else ""
    if "What went wrong, listed first:" not in ans:
        return []
    block = ans.split("What went wrong, listed first:", 1)[1].split("\n\n", 1)[0]
    return [l[2:] for l in block.strip().splitlines() if l.startswith("- ")]


def checks(folder):
    out = []
    for tool in ("check_report.py", "check_facts.py", "reconcile.py", "recount.py"):
        r = subprocess.run([sys.executable, os.path.join(TOOLS, tool), folder], capture_output=True, text=True, cwd=LAB)
        out.append((tool, r.returncode == 0, [l for l in r.stdout.splitlines() if l.startswith("FAIL")][:5]))
    return out


def study_of(folder):
    return os.path.dirname(os.path.dirname(os.path.realpath(folder)))


def view(folder):
    fp = fingerprint(folder)
    al = alarms(folder)
    print(f"report: {os.path.relpath(os.path.realpath(folder), LAB)}")
    print(f"fingerprint: {fp}")
    print(f"alarms to acknowledge: {len(al)}")
    for x in al:
        print(f"  - {x}")
    for tool, ok, fl in checks(folder):
        print(f"{'PASS' if ok else 'FAIL'}  {tool}" + "".join(f"\n        {x}" for x in fl))
    print("to approve, write by hand in docs/APPROVALS.md:")
    print(f"  - {datetime.date.today().isoformat()} approve {fp} alarms {len(al)}: <what you checked>")


def publish(folder):
    fp = fingerprint(folder)
    if fp is None:
        sys.exit("REFUSED: the report folder lacks one of " + ", ".join(FILES))
    ap = approvals().get(fp)
    if ap is None:
        sys.exit(f"REFUSED: no approval in docs/APPROVALS.md names this report's fingerprint ({fp[:16]}...): "
                 "unapproved, edited since it was approved, or approved under another report's fingerprint")
    al = alarms(folder)
    if ap["alarms"] != len(al):
        sys.exit(f"REFUSED: the report lists {len(al)} problems under what went wrong; the approval acknowledges {ap['alarms']}: "
                 "every alarm is seen before the yes")
    bad = [(t, fl) for t, ok, fl in checks(folder) if not ok]
    if bad:
        sys.exit("REFUSED: the report fails its checks: " + "; ".join(f"{t}: {fl[:1]}" for t, fl in bad))
    r = subprocess.run([sys.executable, os.path.join(TOOLS, "paper.py"), study_of(folder), "--check"], capture_output=True, text=True, cwd=LAB)
    if r.returncode != 0:
        sys.exit("REFUSED: the report's ledger fails tools/paper.py --check: " + r.stdout.strip().splitlines()[-1][:160])
    dest = os.path.join(APPROVED, os.path.basename(study_of(folder)), os.path.basename(os.path.realpath(folder)))
    if os.path.exists(dest):
        sys.exit(f"REFUSED: {os.path.relpath(dest, LAB)} exists: a published report is never replaced")
    # copied beside its place first, its fingerprint checked again there, and only then put in place in one step: a report
    # edited while it is copied never becomes visible under an approval that does not name it (found by the book's review)
    part = os.path.join(os.path.dirname(dest), "." + os.path.basename(dest) + ".incoming")
    shutil.rmtree(part, ignore_errors=True)
    for f in FILES:
        os.makedirs(os.path.dirname(os.path.join(part, f)), exist_ok=True)
        shutil.copy2(os.path.join(folder, f), os.path.join(part, f))
    if fingerprint(part) != fp:
        shutil.rmtree(part, ignore_errors=True)
        sys.exit("REFUSED: the copy's fingerprint differs from the approved one (the report changed while it was copied)")
    with open(os.path.join(part, "APPROVED.txt"), "w") as fh:
        fh.write(ap["line"] + "\n")
    os.rename(part, dest)
    print(f"published: {os.path.relpath(dest, LAB)} (approved {ap['date']})")


def audit():
    ap, bad, n = approvals(), [], 0
    if os.path.isdir(APPROVED):           # approved/<study>/<report>/: every report folder, and anything else put there
        for st in sorted(os.listdir(APPROVED)):
            sp = os.path.join(APPROVED, st)
            for rp in sorted(os.listdir(sp)) if os.path.isdir(sp) else [None]:
                root = os.path.join(sp, rp) if rp else sp
                n += 1
                fp = fingerprint(root) if os.path.isdir(root) else None
                if fp is None or fp not in ap:
                    bad.append((os.path.relpath(root, LAB), "in approved/ without an approval naming its exact fingerprint "
                                "(copied by hand, or edited after its approval)"))
                elif ap[fp]["alarms"] != len(alarms(root)):      # the alarm count is checked again too (the review)
                    bad.append((os.path.relpath(root, LAB), f"its approval acknowledges {ap[fp]['alarms']} alarm(s), the report "
                                f"lists {len(alarms(root))}"))
    for b, why in bad:
        print(f"FAIL  {b}: {why}")
    print(f"{n} reports in approved/; " + ("all PASS" if not bad else f"{len(bad)} FAIL"))
    return not bad


def waiting(studies):
    ap = approvals()
    for s in studies:
        for f in sorted(os.listdir(os.path.join(s, "reports"))) if os.path.isdir(os.path.join(s, "reports")) else []:
            folder = os.path.join(s, "reports", f)
            fp = fingerprint(folder)
            if fp and fp not in ap:
                print(f"waiting  {os.path.relpath(folder, LAB)}  alarms {len(alarms(folder))}")


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("fingerprint", "view", "publish", "waiting", "audit"):
        sys.exit(__doc__)
    if a[0] == "fingerprint":
        print(fingerprint(a[1]))
    elif a[0] == "view":
        view(a[1])
    elif a[0] == "publish":
        publish(a[1])
    elif a[0] == "waiting":
        waiting(a[1:])
    else:
        sys.exit(0 if audit() else 1)


if __name__ == "__main__":
    main()
