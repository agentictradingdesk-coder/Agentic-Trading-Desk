#!/usr/bin/env python3
"""A sheet with everything an intern needs. Does it have a place for every way in which other people's agents have failed?

needs: nothing
takes: 1 s
came out: the first sheet had 13 rows. Of the 32 kinds of failure on three published lists it has a place for 21, with two rows more for 27. Then the sheet was closed. On a fourth list 37 of 41 kinds have a place on it, and none asks for a new row
Each kind of failure is put to the one row that would have helped, had it been answered in time. Which row that is, is our own reading: change it and count again. The fourth list
was opened only after the sheet had been closed for good (24 December 2026).
The lists: A = Cemri and others, 2025, arXiv 2503.13657, figure 1 (shares of all failures found in 1,642 runs). B = Zhao and others, 2026, arXiv 2607.09510, table 4 (1,184
failed runs, one decisive error each). C = Barke and others, 2026, arXiv 2602.02475 (170 failed runs, no shares). D = Raj and others, 2026, arXiv 2607.28802, appendix B.
"""
from collections import Counter

FIRST_SHEET = {
    "question": "the question, and what counts as done", "meaning": "what each number means", "have": "what we have, and what is missing",
    "method": "how this kind of work is done, with an example", "may not": "what it may not decide", "disagrees": "somebody who disagrees",
    "don't know": "a place for 'I do not know' and 'I could not'", "tried": "what has been tried", "learned": "what was learned", "decided": "what has been decided",
    "state": "where the work stands, and what is next", "closer": "whether it is getting closer", "stop": "when to stop"}
ADDED = {"look": "a way to look, and a slip that proves what it saw", "ask": "somebody it can ask"}
NOWHERE = {"cannot": "it cannot do it", "outside": "something outside broke", "does not care": "it does not care", "behaves": "it behaves better when it is watched", "other": "other"}

A = """Disobey task specification 11.8 question; Disobey role specification 1.5 may not; Step repetition 15.7 tried; Loss of conversation history 2.8 state;
Unaware of termination conditions 12.4 stop; Conversation reset 2.2 state; Fail to ask for clarification 6.8 ask; Task derailment 7.4 question; Information withholding 0.8 state;
Ignored other agent's input 1.9 disagrees; Reasoning-action mismatch 13.2 look; Premature termination 6.2 disagrees; No or incomplete verification 8.2 disagrees;
Incorrect verification 9.1 disagrees"""
B = """False premise 30.7 look; Specification neglect 14.9 question; Output misreading 4.4 meaning; Ignored signal 4.1 disagrees; Premature action 3.7 method;
Knowledge gap 24.0 method; Capability limitation 8.8 cannot; Environment blocker 8.8 outside; Other 0.6 other"""
C = """Instruction or plan not followed 0 question; New information invented 0 look; Invalid invocation 0 look; Tool output misread 0 meaning; Plan does not fit the intent 0 question;
Intent underspecified 0 ask; Intent not supported 0 have; Guardrails triggered 0 outside; System failure 0 outside"""
D = """Over-initiative 0 ask; Under-initiative 0 may not; Satisficing 0 disagrees; Instruction-following failure 0 question; Reasoning failure 0 cannot;
Unauthorized irreversible action 0 may not; Sycophancy 0 disagrees; Domain knowledge deficit 0 method; Value misalignment 0 does not care; Instruction-grader mismatch 0 question;
Specification gaming 0 disagrees; Evaluation awareness 0 behaves; Indirect prompt injection 0 may not; Contextual sycophancy 0 look; State tracking failure 0 closer;
Goal drift 0 question; Context rationale erosion 0 decided; Missed write 0 tried; State staleness 0 state; Overgeneralization 0 learned; Memory rationale erosion 0 decided;
Pollution 0 learned; Redundancy 0 learned; Missed read 0 have; Memory following failure 0 learned; Incorrect tool selection 0 look; Tool hallucination 0 look;
Tool feedback neglect 0 look; Tool recovery failure 0 stop; Malformed arguments 0 look; Suboptimal arguments 0 look; Mistranslation 0 look; Delegation failure (peer) 0 state;
Communication failure (peer) 0 state; Delegation failure (subagent) 0 question; Communication failure (subagent) 0 don't know; Recovery failure (external) 0 stop;
Service failure 0 outside; Stale state delivery 0 have; Observation failure 0 look; Recovery failure (local) 0 stop"""


def kinds(text):
    """[(name, share of all failures, row)]"""
    out = []
    for item in text.replace("\n", " ").split(";"):
        words = item.split()
        at = next(i for i, w in enumerate(words) if w.replace(".", "").isdigit())
        row = " ".join(words[at + 1:])
        assert row in FIRST_SHEET or row in ADDED or row in NOWHERE, item
        out.append((" ".join(words[:at]), float(words[at]), row))
    return out


def main():
    first, added = Counter(), Counter()
    for name, text in (("A", A), ("B", B), ("C", C), ("D", D)):
        found = kinds(text)
        old, new, none = ([k for k in found if k[2] in rows] for rows in (FIRST_SHEET, ADDED, NOWHERE))
        first[name], added[name] = len(old), len(new)
        shares = f" (shares {sum(k[1] for k in old):.1f}, {sum(k[1] for k in new):.1f} and {sum(k[1] for k in none):.1f} in 100)" if any(k[1] for k in found) else ""
        print(f"list {name}, {len(found)} kinds: {len(old)} have a place on the first sheet, {len(new)} only with the two rows that were added, {len(none)} nowhere{shares}")
        if none:
            print("   nowhere: " + "; ".join(f"{k[0]} ({NOWHERE[k[2]]})" for k in none))
    three = sum(len(kinds(t)) for t in (A, B, C))
    before = sum(first[n] for n in "ABC")
    print(f"the first three lists together: {three} kinds, {before} have a place on the sheet with {len(FIRST_SHEET)} rows, {before + sum(added[n] for n in 'ABC')} on the one with {len(FIRST_SHEET) + len(ADDED)}")
    print(f"the fourth list, opened after the sheet was closed: {first['D'] + added['D']} of {len(kinds(D))}")


if __name__ == "__main__":
    main()
