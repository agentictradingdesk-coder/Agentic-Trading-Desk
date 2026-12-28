"""Drill for tools/archie/where.py (lab owner, TESTLAB seat, 9 Dec 2026; the lessons table, 9 Dec 2026 evening). Exit 0 = every
check passes."""
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import where  # noqa: E402

FAILS = []


def say(ok, what, seen=""):
    print(f"{'PASS' if ok else 'FAIL'}  {what}" + ("" if ok else f"   seen: {str(seen)[:300]}"))
    if not ok:
        FAILS.append(what)


T = tempfile.mkdtemp(prefix="drill_where_")
try:
    L = where.lib()       # the lessons table (lessons/LESSONS.tsv) is where the places are now
    rows = []
    for i, page, ap, rule, st in (("CA001", "CODING", "builder:B7", "read only the columns a step uses", "held"),
                                  ("DA001", "DISK", "tidy:hourly_disk", "list the receipts folder before writing not checked", "held"),
                                  ("CA002", "CODING", "all", "read a file before you write over it", "held"),
                                  ("TA001", "TESTING", "tester:T2,builder:B7", "a test on planted data only proves nothing", "held"),
                                  ("CA003", "CODING", "builder:B7", "an old rule", "retired"),
                                  ("L-001", "LESSONS", "", "a register lesson has no place: it is in the brief", "provisional")):
        r = {c: "" for c in L.COLS}
        r.update(id=i, page=page, applies_to=ap, rule=rule, status=st)
        rows.append(r)
    L.write_table(rows, T)
    got = [i for i, _ in where.lessons_for(["builder", "builder:B7"], T)]
    say(got == ["CA001", "TA001", "CA002"], "W1 the step's own rules first, then the ones for every agent; nothing else", got)
    say("CA003" not in got, "W2 a retired rule is not shown")
    k = where.member_keys("tidy", ["duty: hourly_disk (2026-12-09T06:10:00Z)"])
    say(k == ["tidy", "tidy:hourly_disk"], "W3 a duty run's keys: the member and member:duty", k)
    say(where.member_keys("builder3", []) == ["builder3", "builder"], "W4 builder3 is a builder")
    b = where.block(where.member_keys("tidy", ["duty: hourly_disk (x)"]), T)
    say("DA001" in b and "CA002" in b and "CA001" not in b, "W5 the block for Tidy's hourly duty: its rule and the rule for all", b)
    say(where.block(["nobody"], T + "/none") == "", "W6 no lessons table: no block, no error")
    say("L-001" not in [i for i, _ in where.lessons_for(["all", "builder"], T)], "W7 a lesson with no place is shown at no step")
    say("lessons/LESSONS.tsv" in b and "WHERE.tsv" not in b, "W8 the block names the table it comes from", b[:200])
    say(not os.path.exists(f"{T}/WHERE.tsv"), "W9 nothing reads or writes lessons/WHERE.tsv any more")
finally:
    shutil.rmtree(T, ignore_errors=True)
print("ALL PASS" if not FAILS else f"{len(FAILS)} FAILED")
sys.exit(1 if FAILS else 0)
