"""test_t2_stand.py (TESTLAB 8 Dec 2026): T2 passed again after a ruling sent a tool back (same round, code there, tests
unchanged) lets the locks stand; a changed locked test is still refused. On a copy of old_day_part_swap's home.
Args: <keeper dir> <scratch> <tool home>."""
import json, os, shutil, sys, tempfile
sys.path.insert(0, sys.argv[1]); import keeper as K
ok = []
def check(n, c): ok.append(bool(c)); print(("PASS " if c else "FAIL ") + n)
d = tempfile.mkdtemp(dir=sys.argv[2]); h = os.path.join(d, os.path.basename(sys.argv[3]))
shutil.copytree(sys.argv[3], h, ignore=shutil.ignore_patterns("scratch", "receipts", "__pycache__", ".pytest_cache"))
s = K.load(h)
check("the copy has locks of this round and code", bool(s.get("locks")) and s.get("locks_round") == s.get("round", 1) and bool(K.files(h, "src")))
m = K.check_T2(h, s)
check("T2 again with nothing changed: the locks stand", m == [])
p = os.path.join(h, sorted(s["locks"])[0]); open(p, "a").write("\n# changed\n")
m = K.check_T2(h, K.load(h))
check("a locked test changed without a reopen is refused", any("locked test changed" in x for x in m))
shutil.rmtree(d)
print("ALL PASS" if all(ok) else "FAILED", f"{sum(ok)}/{len(ok)}"); sys.exit(0 if all(ok) else 1)
