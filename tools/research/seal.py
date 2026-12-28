#!/usr/bin/env python3
"""Seal a study's question before its first try: what counts as success can no longer move.

usage: python3 tools/seal.py work/<study>          (the owner, once, before any try; then commit SEAL.json)
       python3 tools/seal.py work/<study> --at YYYY-MM-DDTHH:MM:SSZ   the seal's time given (simulated weeks; Part 8)
why: book chapter 5
What a trial registry does for medicine: the outcome and the bar are written down, dated and fixed before any result
exists. The seal holds a fingerprint of every section of QUESTION.md except the owner's answers to agents' questions
(those explain meanings and never change Data or Settings). tools/check_seal.py compares the question with it.
Refuses: a question that does not pass check_question, one without "What counts as success", a study that already has
a try (a results/run_NNN file), and a study already sealed.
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
import json
import os
import re
import subprocess
import sys

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
from check_question import sections  # noqa: E402

UNSEALED = {"answers to agents' questions"}


def fingerprints(question_text):
    s, order = sections(question_text)
    out = {}
    for sec in order:
        if sec in UNSEALED or sec in out:
            continue
        lines = [l.strip() for l in s.get(sec, []) if l.strip()]
        out[sec] = hashlib.sha256("\n".join(lines).encode()).hexdigest()
    return out


def success_rule(question_text):
    s, _ = sections(question_text)
    rule = {}
    for l in s.get("what counts as success", []):
        m = re.fullmatch(r"- (measure|row|pass if): (.+)", l.strip())
        if m:
            rule[m.group(1)] = m.group(2).strip()
    return rule


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__)
        return
    if len(sys.argv) not in (2, 4) or (len(sys.argv) == 4 and sys.argv[2] != "--at"):
        sys.exit(__doc__)
    at = sys.argv[3] if len(sys.argv) == 4 else None
    study = os.path.realpath(sys.argv[1])
    q = os.path.join(study, "QUESTION.md")
    if not os.path.isfile(q):
        sys.exit(f"REFUSED: no QUESTION.md in {study}")
    r = subprocess.run([sys.executable, os.path.join(TOOLS, "check_question.py"), study], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("REFUSED: the question does not pass check_question:\n" + "\n".join(l for l in r.stdout.splitlines() if l.startswith("FAIL")))
    txt = open(q).read()
    rule = success_rule(txt)
    if set(rule) != {"measure", "row", "pass if"}:
        sys.exit("REFUSED: the question has no complete 'What counts as success' (- measure:, - row:, - pass if:)")
    seal = os.path.join(study, "SEAL.json")
    if os.path.exists(seal):
        sys.exit(f"REFUSED: {os.path.relpath(seal)} exists; a study is sealed once")
    rdir = os.path.join(study, "results")
    tries = [f for f in os.listdir(rdir) if re.match(r"run_\d{3}\.", f)] if os.path.isdir(rdir) else []
    if tries:
        sys.exit(f"REFUSED: the study already has tries ({', '.join(sorted(tries)[:3])}); a seal comes before the first try")
    data = {"study": os.path.basename(study),
            "sealed_at": at or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "success": rule, "fingerprints": fingerprints(txt)}
    with open(seal, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    os.chmod(seal, 0o444)
    print(f"sealed {os.path.basename(study)}: pass if {rule['measure']} for {rule['row']} is {rule['pass if']}")
    print(f"now commit it: git add {os.path.relpath(seal)} && git commit -m 'seal {os.path.basename(study)}'")


if __name__ == "__main__":
    main()
