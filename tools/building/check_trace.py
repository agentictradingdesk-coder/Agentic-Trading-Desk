#!/usr/bin/env python3
"""Check that every tool with a card is built the lab's way: requirements, hazards with guards, every requirement proved
by a passing test, and, for level C, a review of the version in use.

usage: python3 tools/check_trace.py --run --release tool.py[,tool.py]      the release check: runs the tests itself
       python3 tools/check_trace.py <test output file> [--strict] [--scope tool.py,tool.py]     while building
       python3 tools/check_trace.py --fingerprint <tool file> <test output file>   the fingerprint a review line must carry
why: book chapter 8; docs/BUILDING_TOOLS.md
The test output is what python3 tools/tests/run_tests.py prints. A test proves requirements by naming them in brackets in
its name, "[trade R2, R3]" (several tools: "[trade R2; referee R5]"). For every card in tools/cards/ (not _TEMPLATE.md):
  - the level is A, B or C; the purpose is written; there is at least one requirement R1, R2 ...;
  - level B or C: at least one hazard, each with a harm and a guard that names a requirement of the card;
  - level B or C: every requirement is named by at least one PASS line of the test output, and by no FAIL line;
  - every bracket in the test output names a tool with a card and a requirement that card has;
  - level C: the last review line is PASS, by a reviewer, for the current fingerprint (sha256, first 16 hex, of the tool
    file, its card without the review section, the whole test program, every tool its card says it reuses, and the names
    of the tests that prove it): a review of another version of any of them does not count; the review file it names
    must exist, say PASS alone on its first line, and name that fingerprint.
  - the test output is a complete run: its last line is "N/N as expected", N is the number of test lines in it, and no
    line of it is a FAIL;
  - every section of a card appears once;
  - nothing in a card's requirements, hazards or review is written in another shape, and no requirement id is used twice;
    a bracket in a test name that looks like a requirement tag must be one.
Tools in tools/ with no card are listed (a tool without a card counts as level C); with --strict they fail, and so does
any tool named in --scope without a card. A release (--release) runs the tests itself (--run) and needs a card, and for
level C a review of this version, for every released tool and every tool it runs.
Prints PASS/FAIL lines; exit 1 on any FAIL.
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
import glob
import hashlib
import os
import re
import subprocess
import sys
import tempfile

LAB = os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE)))
CARDS = os.path.join(LAB, "tools", "cards")
UNSAFE = ("done when it should not be", "not done when it should", "too early or too late", "too long or too short")


def fingerprint(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


TESTS = os.path.join(LAB, "tools", "tests", "run_tests.py")


def closure(tool_path):
    """Every tools/*.py file the tool runs, directly or through others: imported modules and programs it starts by name."""
    seen, todo = set(), [os.path.realpath(tool_path)]
    while todo:
        f = todo.pop()
        if f in seen or not os.path.isfile(f):
            continue
        seen.add(f)
        text = open(f).read()
        names = {n.strip().split(" as ")[0] for line in re.findall(r"^\s*import ([a-z_][a-z_, ]*)", text, re.M) for n in line.split(",")}
        names |= set(re.findall(r"^\s*from ([a-z_]+) import", text, re.M))
        names |= set(re.findall(r"[\"'/]([a-z_]+)\.py[\"']", text))
        for n in names:
            q = os.path.realpath(os.path.join(LAB, "tools", n + ".py"))
            if os.path.isfile(q) and q not in seen:
                todo.append(q)
    seen.discard(os.path.realpath(tool_path))
    return sorted(seen)


def declared(card_text):
    """The tools/*.py files a card's 'reuses:' line names."""
    m = re.search(r"^- reuses: (.+)$", card_text, re.M)
    names = set(re.findall(r"\b([a-z_]+)(?:\.[a-z_]+)?\b", m.group(1))) if m else set()
    return {os.path.realpath(os.path.join(LAB, "tools", n + ".py")) for n in names if os.path.isfile(os.path.join(LAB, "tools", n + ".py"))}


def full_deps(tool_path):
    """Everything a tool runs: what its code reaches (closure) and what its card, and the card of every tool it reaches,
    declares (a protocol, a program it starts), followed to the end."""
    root = os.path.realpath(tool_path)
    seen, todo = set(), [root]
    while todo:
        f = todo.pop()
        if f in seen:
            continue
        seen.add(f)
        nxt = set(closure(f))
        card = os.path.join(CARDS, os.path.basename(f)[:-3] + ".md")
        if os.path.isfile(card):
            nxt |= declared(open(card).read())
        todo += [n for n in nxt if n not in seen]
    seen.discard(root)
    return sorted(seen)


def deps(card_text, tool_path=None):
    """The tools/*.py files the tool runs (full_deps); without a tool path, the modules the card's 'reuses:' line names."""
    if tool_path:
        return full_deps(tool_path)
    return sorted(declared(card_text))


def fingerprint_all(tool_path, card_path, test_names):
    """sha256 (first 16 hex) of the tool, its card without the review section, the whole test program, every tool it runs
    directly or through others, and the names of the tests that prove it: a change to any of them needs a new review."""
    card = open(card_path).read()
    body = re.sub(r"^## Review\s*$.*?(?=^## |\Z)", "", card, flags=re.M | re.S)     # all of the card but its review
    h = hashlib.sha256()
    for part in [open(tool_path, "rb").read(), body.encode(), open(TESTS, "rb").read() if os.path.isfile(TESTS) else b""]:
        h.update(part + b"\0")
    for d in deps(card, tool_path):
        h.update(os.path.basename(d).encode() + b"\0" + open(d, "rb").read() + b"\0")
    h.update("\n".join(sorted(test_names)).encode())
    return h.hexdigest()[:16]


def section(text, name):
    m = re.search(rf"^## {name}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def read_card(path):
    text = open(path).read()
    tool = re.search(r"^# Card: (\S+)", text, re.M)
    level = re.search(r"^- level: ([ABC])\s*$", text, re.M)
    bad = []
    reqs, hazards, reviews = [], [], []
    for line in section(text, "Requirements").splitlines():
        if line.strip():
            m = re.fullmatch(r"- (R\d+): (.+)", line.strip())
            (reqs.append(m.groups()) if m else bad.append(f"a requirement line in another shape: {line.strip()[:60]}"))
    for line in section(text, "Hazards").splitlines():
        if line.strip():
            m = re.fullmatch(r"- (H\d+): (.+)", line.strip())
            (hazards.append(m.groups()) if m else bad.append(f"a hazard line in another shape: {line.strip()[:60]}"))
    for line in section(text, "Review").splitlines():
        if line.strip():
            m = re.fullmatch(r"- (\d{4}-\d{2}-\d{2}) \| ([^|]+?) \| ([0-9a-f]{16}) \| (PASS|BLOCK) \| (.+)", line.strip())
            (reviews.append(m.groups()) if m else bad.append(f"a review line in another shape: {line.strip()[:60]}"))
    heads = re.findall(r"^## (\S.*)$", text, re.M)
    if heads and heads[-1].strip() != "Review":
        bad.append("the Review section is not the card's last")
    if len(re.findall(r"^- level:", text, re.M)) != 1:
        bad.append("the level is declared more or less than once")
    for head in ("Purpose", "Requirements", "Design", "Hazards", "Review"):
        n = len(re.findall(rf"^## {head}\s*$", text, re.M))
        if n != 1:
            bad.append(f"the section '## {head}' appears {n} times, not once")
    for kind, ids in (("requirement", [r for r, _ in reqs]), ("hazard", [h for h, _ in hazards])):
        dup = sorted({x for x in ids if ids.count(x) > 1})
        if dup:
            bad.append(f"{kind} id used twice: {', '.join(dup)}")
    return {"tool": tool.group(1) if tool else None, "level": level.group(1) if level else None,
            "purpose": section(text, "Purpose").strip(), "reqs": dict(reqs), "hazards": hazards, "reviews": reviews,
            "placeholder": bool(re.search(r"<[a-z][^>]*>", text)), "bad": bad}


TAG = re.compile(r"\[([a-z_]+ R\d+(?:, ?R\d+)*(?:; ?[a-z_]+ R\d+(?:, ?R\d+)*)*)\]")
LOOKS_LIKE_TAG = re.compile(r"\[[^\]]*\bR\d+[^\]]*\]")


def test_lines(path):
    """([(passed, {(tool, R)}, name)], problems) for every PASS/FAIL line of the test output, and whether it is complete."""
    out, problems = [], []
    lines = open(path).read().splitlines()
    for line in lines:
        m = re.match(r"^(PASS|FAIL)  (.*)$", line)
        if not m:
            continue
        name = re.split(r"  \(", m.group(2))[0]
        tags = set()
        for br in LOOKS_LIKE_TAG.findall(name):
            t = TAG.fullmatch(br)
            if not t:
                problems.append(f"a requirement tag in another shape: {br} in '{name[:60]}'")
                continue
            for part in t.group(1).split(";"):
                tool, *rs = part.strip().replace(",", " ").split()
                tags |= {(tool, r) for r in rs}
        out.append((m.group(1) == "PASS", tags, name))
    summary = next((l for l in reversed(lines) if l.strip()), "")
    m = re.fullmatch(r"(\d+)/(\d+) as expected", summary.strip())
    if not m or m.group(1) != m.group(2) or m.group(2) == "0":
        problems.append(f"the test output is not a complete passing run (its last line: '{summary.strip()[:60]}')")
    elif int(m.group(2)) != len(out) or int(m.group(1)) != sum(1 for ok, _, _ in out if ok):
        problems.append(f"the test output's last line says {m.group(1)}/{m.group(2)}, but it holds {len(out)} test lines: lines were lost")
    nfail = sum(1 for ok, _, _ in out if not ok)
    if nfail:
        problems.append(f"{nfail} test(s) failed in this run")
    return out, problems


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__)
        return
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "--fingerprint":
        tool = os.path.realpath(a[1])
        tests, _ = test_lines(a[2])
        stem = os.path.basename(tool).rsplit(".", 1)[0]
        print(fingerprint_all(tool, os.path.join(CARDS, stem + ".md"), [n for _, tags, n in tests if any(t == stem for t, _ in tags)]))
        return
    if a[0] == "--run":         # the suite is run here and now: its output is not a file anyone could have shortened
        out = os.path.join(tempfile.mkdtemp(prefix="trace_"), "tests.txt")
        r = subprocess.run([sys.executable, os.path.join(LAB, "tools", "tests", "run_tests.py")], cwd=LAB, capture_output=True, text=True)
        open(out, "w").write(r.stdout)
        run_failed = r.returncode != 0
        a = [out] + a[1:]
        ran = True
    else:
        ran, run_failed = False, False
    tests, tproblems = test_lines(a[0])
    print(f"evidence: the suite run here, {len(tests)} tests" if ran else
          f"evidence: a saved log of {len(tests)} tests: it shows only what is written in it; whether that is the whole "
          "suite is proved only by --run (a release check always runs the suite itself)")
    strict = "--strict" in a
    release = [os.path.basename(x.strip()) for x in a[a.index("--release") + 1].split(",")] if "--release" in a else []
    scope = [os.path.basename(x.strip()) for x in a[a.index("--scope") + 1].split(",")] if "--scope" in a else []
    fails, cards = list(tproblems), {}
    if run_failed:
        fails.append("the test run ended with a failure (non-zero exit), whatever its last line says")
    if release and not ran:
        fails.append("a release check runs the tests itself (--run), never on a saved log")
    for t in release:          # a released tool, and every tool it runs, needs a card (an uncarded tool counts as level C)
        tp = os.path.join(LAB, "tools", t)
        if not os.path.isfile(tp):
            fails.append(f"{t}: in the release, not a tool in tools/")
            continue
        scope += [t] + [os.path.basename(d) for d in full_deps(tp)]
    for p in sorted(glob.glob(os.path.join(CARDS, "*.md"))):
        if os.path.basename(p) == "_TEMPLATE.md":
            continue
        c = read_card(p)
        name = os.path.basename(p)
        stem = (c["tool"] or "").rsplit(".", 1)[0]
        cards[stem] = c
        if not c["tool"] or not os.path.isfile(os.path.join(LAB, "tools", c["tool"])):
            fails.append(f"{name}: names no tool in tools/ ({c['tool']})")
            continue
        if c["level"] is None:
            fails.append(f"{name}: no level (A, B or C)")
        if c["placeholder"]:
            fails.append(f"{name}: a placeholder <...> is left")
        fails += [f"{name}: {b}" for b in c["bad"]]
        if len(c["purpose"].split()) < 8:
            fails.append(f"{name}: the purpose is not written")
        if not c["reqs"]:
            fails.append(f"{name}: no requirement")
        for r in (c["reqs"] if c["level"] == "A" else []):      # level A: every requirement proved too
            if [t for ok, tags, t in tests if not ok and (stem, r) in tags]:
                fails.append(f"{name}: {r} is named by a failing test")
            elif not [t for ok, tags, t in tests if ok and (stem, r) in tags]:
                fails.append(f"{name}: {r} is proved by no passing test")
        if c["level"] in ("B", "C"):
            if not c["hazards"]:
                fails.append(f"{name}: level {c['level']} with no hazard")
            for hid, h in c["hazards"]:
                parts = [x.strip() for x in h.split("|")]
                g = re.fullmatch(r"guard: (R\d+(?:, ?R\d+)*)", parts[-1]) if parts else None
                if len(parts) != 4 or not any(u in parts[1] for u in UNSAFE):
                    fails.append(f"{name}: {hid} is not 'action | one of the four unsafe ways | harm | guard: R..'")
                elif not g or any(r.strip() not in c["reqs"] for r in g.group(1).split(",")):
                    fails.append(f"{name}: {hid}'s guard names no requirement of this card")
            for r in c["reqs"]:
                passed = [t for ok, tags, t in tests if ok and (stem, r) in tags]
                failed = [t for ok, tags, t in tests if not ok and (stem, r) in tags]
                if failed:
                    fails.append(f"{name}: {r} is named by a failing test: {failed[0]}")
                elif not passed:
                    fails.append(f"{name}: {r} is proved by no passing test")
        if c["level"] == "C":
            fp = fingerprint_all(os.path.join(LAB, "tools", c["tool"]), p, [n for _, tags, n in tests if any(t == stem for t, _ in tags)])
            last = c["reviews"][-1] if c["reviews"] else None
            if not last:
                fails.append(f"{name}: level C with no independent review (fingerprint {fp})")
            elif last[3] != "PASS" or last[2] != fp:
                fails.append(f"{name}: the last review is {last[3]} for {last[2]}; the tool, its card or its tests are now {fp}: review this version")
            else:
                rf = os.path.join(LAB, last[4].strip())
                text = open(rf).read() if os.path.isfile(rf) else None
                first = next((l.strip() for l in text.splitlines() if l.strip()), "") if text is not None else None
                if text is None:
                    fails.append(f"{name}: the review file {last[4].strip()} does not exist")
                elif first != "PASS":
                    fails.append(f"{name}: the review file {last[4].strip()} does not say PASS on its first line")
                elif fp not in text:
                    fails.append(f"{name}: the review file {last[4].strip()} does not name the fingerprint {fp} it passed")
    for ok, tags, t in tests:
        for tool, r in sorted(tags):
            if tool not in cards:
                fails.append(f"test '{t}' names {tool}, which has no card")
            elif r not in cards[tool]["reqs"]:
                fails.append(f"test '{t}' names {tool} {r}, which the card does not have")
    tools = sorted(os.path.basename(f) for f in glob.glob(os.path.join(LAB, "tools", "*.py")))
    no_card = [t for t in tools if t.rsplit(".", 1)[0] not in cards]
    for f in fails:
        print("FAIL  " + f)
    print(f"{len(cards)} card(s); {len(tools) - len(no_card)} of {len(tools)} tools carded"
          + (f"; without a card (level C until set): {', '.join(no_card)}" if no_card else ""))
    if strict and no_card:
        fails.append("tools without a card")
        print(f"FAIL  {len(no_card)} tool(s) without a card (--strict)")
    for t in sorted(set(scope)):
        if t in no_card or not os.path.isfile(os.path.join(LAB, "tools", t)):
            fails.append(f"{t}: in the release scope with no card")
            print(f"FAIL  {t}: in the release scope with no card")
    print("PASS  every card is complete and every requirement is proved" if not fails else f"{len(fails)} problem(s)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
