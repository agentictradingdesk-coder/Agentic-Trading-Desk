"""zero_cover test (8 Dec 2026 TESTLAB): the staged keeper's zero_cover() on real coverage reports."""
import os, sys, json, importlib.util
kd = sys.argv[1]
spec = importlib.util.spec_from_file_location("K", os.path.join(kd, "keeper.py")); K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
res = []
def ok(n, c, x=""):
    res.append(bool(c)); print(("PASS " if c else "FAIL ") + n, str(x)[:160])
tc = json.load(open(sys.argv[2]))["rep"]; pc = json.load(open(sys.argv[3]))["rep"]
ok("Z1 together_check's real report (266 of 266 missed): named", K.zero_cover(tc) == ["src/together_check.py"], K.zero_cover(tc))
ok("Z2 predict_check's real report (100%): nothing named", K.zero_cover(pc) == [], K.zero_cover(pc))
part = "\n".join(["Name Stmts Miss Cover Missing", "src/a.py 10 3 70% 1-3", "src/b.py 0 0 100%", "TOTAL 10 3 70%"])
ok("Z3 a file partly run, and an empty file: nothing named (4 lines)", len(part.splitlines()) == 4 and K.zero_cover(part) == [])
z4 = "\n".join(["src/a.py     12     12     0%   1-20", "src/b.py   8  0  100%", "src/c.py  5  5  0%  1-5"]); ok("Z4 three files, two at 0%: those two", len(z4.splitlines()) == 3 and K.zero_cover(z4) == ["src/a.py", "src/c.py"], K.zero_cover(z4))
print(f"{sum(res)}/{len(res)}")
