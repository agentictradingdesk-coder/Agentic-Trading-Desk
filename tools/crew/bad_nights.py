#!/usr/bin/env python3
"""The lab's bad nights, played again: what broke, and what the keepers do about it. No AI runs here, and no key is needed.

usage: python3 tools/bad_nights.py                 all of them, the five keepers side by side; about a minute
       python3 tools/bad_nights.py <who> ...       only these: baker, tidy, crew, maestro, testlab
       python3 tools/bad_nights.py <who> <night>   one night in full: everything that the keeper had to do right, for example baker C02
       python3 tools/bad_nights.py break [<who>]   break the keeper itself, once for each planted fault: the nights have to notice every one
first: the nights of the test lab need polars (python3 -m pip install polars). Everything else runs with Python 3.11 alone
why: book chapters 11 and 54. A keeper that has never seen a bad night is a hope. Each of these nights builds a small copy of the lab in
a temporary folder, breaks one thing in it, sets the clock, lets the real keeper (tools/proc/proc_keeper.py) look, and checks what it did:
what it saw, what it repaired, whom it woke, and whom it let sleep. Many of them are nights that this lab really had. Nobody changes a
keeper, a repair or a clock before all of its nights have passed again. exit 1 when one check fails.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
import concurrent.futures
import importlib.util
import os
import re
import subprocess
import sys
import time

TOOLS = os.path.dirname(_TOOLFILE)
MINUTES = 5
MINUTES_BROKEN = 60

WHO = {
    "baker": ("proc/proc_drill.py", "BAKER, who sees that every day is built", {
        "C01": "A good day. Nothing is broken, and nobody is woken",
        "C02": "The night of 7 December: the clock of the build stood still after midnight, and every worker was dead",
        "C03": "The build of the day has ended with an error",
        "C04": "Somebody has cleared away one half of a failed day by hand, and left the other",
        "C05": "The day is built, and the list of its missing seconds never came",
        "C06": "The list of the week's coins never came",
        "C07": "The new day has taken its place, and the readers do not see what was planned",
        "C08": "The last hour of the day was not recorded",
        "C09": "The day says that it has failed, and somebody is still working on it",
        "C10": "The repair was tried twice, and it does not help",
        "C11": "The build has said nothing for four hours, and nobody is working on it",
        "C12": "The build is slow, and that is all. Nobody is woken before ten o'clock",
        "C13": "A quiet night: every look comes at its own time, and not more often",
        "C14": "It is the look itself that is broken",
        "C15": "Baker proposes a new repair, and it has to pass these nights before it counts",
        "C16": "Old leftovers lie about. Tidy is asked once, and nothing is thrown away",
        "C17": "A file may not be opened. That is not the same as a bad file",
        "C18": "The clock of the build hangs. A second one must not be started beside it",
        "C19": "A folder may not be looked into. That is not the same as an empty one",
        "C20": "The list of old days that need a repair, as it really was",
        "C21": "Two old days are being repaired at the same time",
        "C22": "A repair says that it is done, and the file that shows it is gone",
        "C23": "A repair has not moved for days, and another one has waited for more than a week",
        "C24": "The list of repairs is itself broken",
        "C25": "The build has stopped at its own limit, and waits for somebody to go on",
        "C26": "The same, but somebody is already on the way",
        "C27": "The day is late. It asks again every hour until it is there",
        "C28": "A part of the day comes late from outside. Is it still coming, or is it lost?",
        "C29": "A day was started again, so the proof of its last step lies in another place",
        "C30": "The clock strikes every hour, and the build stops at its first look: a file that it trusts has changed",
        "C31": "The day is built, and one part of it never reached the place where the others read it"}),
    "tidy": ("proc/proc_drill_tidy.py", "TIDY, who looks after the drives and the memory", {
        "C01": "The machine as it really was on 8 December. Nothing to do",
        "C02": "The memory is short once. Then twice in a row, and only that counts",
        "C03": "The memory has spilled over onto the drive",
        "C04": "Two heavy jobs at the same time, and the machine can carry one",
        "C05": "A part of the system itself has grown too large",
        "C06": "A drive is filling up, and somebody has to be asked",
        "C07": "A drive is nearly full. This one goes straight to the owner",
        "C08": "The list of everything on the drives is old, or was never finished",
        "C09": "The night of 8 December: one round sat there for six hours, and all the others waited behind it",
        "C10": "A round was made, and nobody wrote down what it saw",
        "C11": "Somebody said yes, it may go, and it is still there",
        "C12": "Something waits to be thrown away, and its day is over",
        "C13": "A recorded day should have moved to the other drive, and has not",
        "C14": "A quiet day: every look comes at its own time",
        "C15": "The machine gives no answer. That is not the same as a good answer",
        "C16": "A repair that nobody has built is refused",
        "C17": "A drive is falling. The letter names the folders that grew, and whose they are",
        "C18": "The morning of 8 December: one program ran away with 25 gigabytes",
        "C19": "Twice in a row means two looks, and not the same one read twice",
        "C20": "The memory looks odd in one place only. No alarm",
        "C21": "Whose program is it? Six steps up from the one that is too large stands the one who started it",
        "C22": "The long walk through the second drive takes an hour more, and that is no fault",
        "C23": "What runs live is always large. It counts only when it is larger than it usually is"}),
    "crew": ("proc/proc_drill_crew.py", "THE OTHERS: did everybody do what they had to do?", {
        "C01": "The evening of 7 December, as it really was. Nothing to do",
        "C02": "Somebody missed the review of the evening. They are asked once more",
        "C03": "They have done it now, and nobody asks a third time",
        "C04": "They have still not done it. Now somebody else hears of it",
        "C05": "Somebody worked all day and wrote down nothing that they learned",
        "C06": "A run stopped because it had used up its turns",
        "C07": "A run stopped because the money was gone. Only the owner can help there",
        "C08": "A letter has lain unread for 90 minutes",
        "C09": "A run hangs",
        "C10": "The hourly look at everything that is live was not made",
        "C11": "A report is finished, and nobody has counted its numbers again",
        "C12": "A question was not read before the work began, and a report not after it",
        "C13": "A study is closed, and its lessons are nowhere",
        "C14": "A quiet evening: every look comes at its own time",
        "C15": "Everybody's list of duties can be read, and every duty has somebody who looks",
        "C16": "New lessons arrive during the day, and wait to be sorted and tested",
        "C17": "The big clearing-up on Sundays"}),
    "maestro": ("proc/proc_drill_maestro.py", "MAESTRO, who keeps the others moving", {
        "C01": "Two real mornings, as they were. Nothing to do",
        "C02": "The page for the morning leaves somebody out",
        "C03": "There is no page this morning",
        "C04": "The morning of 8 December: something stood still, Maestro was told, and wrote nothing",
        "C05": "Something stands still, and Maestro has not been told yet",
        "C06": "The evening does not say what became of the morning's goals",
        "C07": "Maestro's own run has failed",
        "C08": "A letter to Maestro has lain unread for more than an hour",
        "C09": "Maestro hangs",
        "C10": "A quiet day: every look comes at its own time",
        "C11": "The list that everything is read from is gone. That is a fault, and not a quiet day"}),
    "testlab": ("../testlab/keeper/flow_drill.py", "THE TEST LAB: no tool and no builder stays stuck", {
        "S1": "Nobody has taken a case for 20 minutes. The night lab owner is woken, and what they decide is carried out, or refused",
        "S2": "Somebody has gone to sleep in the middle of their work, and no letter will wake them",
        "S3": "Somebody's runs break off at the start, twice in a row",
        "S4": "A tool waits because of a question that nobody has answered",
        "S5": "The same step has been looked at eight times, and it never passes",
        "S6": "A tool waits for a yes that is not needed any more",
        "S7": "A helper that should be running is not",
        "S10": "Somebody asks for a new tool",
        "S11": "Somebody proposes a new repair",
        "S12": "A locked test has to be opened again, and only at the right moment"})}
NEEDS = {"testlab": "polars"}


def missing(who):
    """The package that this keeper needs and that is not here, or None."""
    need = NEEDS.get(who)
    return need if need and importlib.util.find_spec(need) is None else None


def drill(who, *more, minutes=MINUTES):
    """(everything it printed, did it end well?)"""
    env = dict(os.environ, PROC_DRILL_NO_PROOF="1")               # a visitor's folder stays as it is
    if missing(who):
        return "", True
    try:
        r = subprocess.run([sys.executable, "-B", os.path.join(TOOLS, WHO[who][0]), *more], capture_output=True, text=True, check=False, env=env,
                           timeout=minutes * 60, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return f"FAIL  C00 {who}: no answer after {minutes} minutes", False
    return r.stdout + ("" if r.returncode in (0, 1) else r.stderr[-800:]), r.returncode == 0


def nights(text):
    """{night: [(passed?, what the keeper had to do, what was seen instead)]}, in the order in which they were played."""
    out = {}
    for line in text.splitlines():
        m = re.match(r"(PASS|FAIL)  (?:[Cc](\d\d)[^:]*: |(S\d+) )?(.*)$", line)          # the test lab's own: S and a number, or none
        if m:
            what, _, seen = m.group(4).partition("   seen: ")
            out.setdefault(f"C{m.group(2)}" if m.group(2) else m.group(3) or "S1", []).append((m.group(1) == "PASS", what, seen))
    return out


def show(who, text, well):
    """Prints one keeper's nights. (how many nights, how many checks, how many of them failed)"""
    _, title, words = WHO[who]
    played = nights(text)
    print(f"\n{title}")
    if missing(who):
        print(f"  left out: it needs {missing(who)}. python3 -m pip install {missing(who)}")
        return 0, 0, 0
    for n in sorted({*words, *played}, key=lambda n: (n[0], int(n[1:]))):
        checks = played.get(n)
        bad = [c for c in checks or [] if not c[0]]
        print(f"  {'left out' if not checks else 'NOT RIGHT' if bad else 'ok':<9} {n:<4} {words.get(n, 'a night without a name')}")
        for _, what, seen in bad:
            print(f"                 {what}: seen {seen[:160]}")
    for line in text.splitlines():
        if line.startswith("left out: "):
            print(f"  {line}")
    failed = sum(not c[0] for v in played.values() for c in v)
    if not played or (not well and not failed):
        print(f"  it did not get to the end: {' '.join(text.split())[-300:] or 'no word from it'}")
        failed += 1
    return len(played), sum(map(len, played.values())), failed


def one_night(who, night):
    if missing(who):
        sys.exit(f"this one needs {missing(who)}: python3 -m pip install {missing(who)}")
    text, _ = drill(who)
    checks = nights(text).get(night)
    if not checks:
        sys.exit(f"{who} has no night {night} today. There are: {', '.join(sorted(WHO[who][2]))}")
    print(f"{WHO[who][1]}\n{night}  {WHO[who][2].get(night, '')}\n")
    for good, what, seen in checks:
        print(f"  {'ok' if good else 'NOT RIGHT':<9} {what}" + ("" if good else f"\n            seen: {seen}"))
    return 0 if all(c[0] for c in checks) else 1


def broken_keepers(names):
    """Every drill has a list of faults that it plants in its own keeper. A fault that no night notices is a night that is missing."""
    bad = 0
    for who in names:
        t = time.time()
        text, well = drill(who, "--mutants", minutes=MINUTES_BROKEN)
        lines = [x.strip() for x in text.splitlines() if re.match(r"  (CAUGHT|MISSED|NOT APPLIED)  ", x)]
        caught = sum(x.startswith("CAUGHT") for x in lines)
        print(f"\n{WHO[who][1]}: {caught} of {len(lines)} broken keepers were noticed, {time.time() - t:.0f} s", flush=True)
        for x in lines:
            print(f"  {'noticed' if x.startswith('CAUGHT') else 'NOT NOTICED':<12} {re.sub(r'^(CAUGHT|MISSED|NOT APPLIED) +', '', x).split(': ')[0]}", flush=True)
        bad += not well or not lines or caught != len(lines)
    return 1 if bad else 0


def main(a):
    if a[:1] == ["break"] and all(x in WHO for x in a[1:]):
        return broken_keepers([w for w in a[1:] or WHO if w != "testlab"])          # the test lab's nights have no list of faults yet
    if len(a) == 2 and a[0] in WHO and a[1] not in WHO:
        return one_night(a[0], a[1].upper())
    if any(x not in WHO for x in a):
        print(__doc__.split("why:")[0].strip())
        return 2
    names, t = a or list(WHO), time.time()
    print("Each of these nights builds a small copy of the lab, breaks one thing in it, and looks what the keeper does.", flush=True)
    total = [0, 0, 0]
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(names)) as ex:
        for who, (text, well) in zip(names, ex.map(drill, names)):
            total = [x + y for x, y in zip(total, show(who, text, well))]
            sys.stdout.flush()
    n, checks, failed = total
    if not checks and not failed:
        print("\nNothing was played.")
        return 1
    print(f"\n{n} nights and {checks} checks in {time.time() - t:.0f} s: " + ("everything was right." if not failed else f"{failed} NOT RIGHT."))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
