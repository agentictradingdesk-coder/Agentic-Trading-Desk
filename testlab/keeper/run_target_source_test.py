"""J1 target_source test (8 Dec 2026 TESTLAB): the staged keeper's check_J1 on a copy of a real-day tool's card (its TL is the
scratch folder; nothing in the lab is written). Only the target_source lines of the result are judged."""
import os, sys, json, shutil, importlib.util
kd, real = sys.argv[1], sys.argv[2]
TLs = os.path.dirname(kd); name = os.path.basename(real.rstrip("/")); h = os.path.join(TLs, "tools", name); rd = os.path.join(TLs, "rulings")
shutil.rmtree(os.path.join(TLs, "tools"), ignore_errors=True); shutil.rmtree(rd, ignore_errors=True)
shutil.copytree(real, h, ignore=shutil.ignore_patterns("mut_copy", "mutants", "__pycache__", ".pytest_cache", "*.arrow", "*.parquet", "real_stacks"))
os.makedirs(rd)
open(os.path.join(rd, f"{name}_3.md"), "w").write("Lab owner ruling. Source: the owner (cmsg_01CCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC).\n")
open(os.path.join(rd, f"{name}_6.md"), "w").write("Lab owner ruling with no message id.\n")
open(os.path.join(rd, "other_tool_2.md"), "w").write("cmsg_01CCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC\n")
os.environ["KEEPER_HOME"] = h
spec = importlib.util.spec_from_file_location("K", os.path.join(kd, "keeper.py")); K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
assert K.TL == TLs
s = K.load(h); assert K.owner_needed(s), "not a real-day tool"
res = []
def ok(n, c, x=""):
    res.append(bool(c)); print(("PASS " if c else "FAIL ") + n, str(x)[:200])
def tmiss(v):
    s["card"]["target_source"] = v
    return [m for m in K.check_J1(h, s) if "target" in m]
ok("T1 'ask' on a real-day tool: refused, and the message names the ruling way", any("ruling: testlab/rulings" in m for m in tmiss("ask")), tmiss("ask"))
ok("T2 the owner's message id: accepted", tmiss("cmsg_01EEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEEE") == [])
ok("T3 a ruling of this tool that cites the owner's message: accepted", tmiss(f"ruling: testlab/rulings/{name}_3.md") == [])
ok("T4 a ruling of this tool with no message id: refused", tmiss(f"ruling: testlab/rulings/{name}_6.md") != [], tmiss(f"ruling: testlab/rulings/{name}_6.md"))
ok("T5 a ruling that is not there: refused", tmiss(f"ruling: testlab/rulings/{name}_9.md") != [])
ok("T6 another tool's ruling: refused", tmiss("ruling: testlab/rulings/other_tool_2.md") != [])
ok("T7 any other text: refused", tmiss("the lab owner said so") != [])
shutil.rmtree(os.path.join(TLs, "tools")); shutil.rmtree(rd)
print(f"{sum(res)}/{len(res)}")
