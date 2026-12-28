"""V1 verdict clear test (8 Dec 2026 TESTLAB): the staged keeper's _rule on a copy of a tool's state with a kept FAIL (its TL
is the scratch folder; notify replaced, nobody woken)."""
import os, sys, json, shutil, importlib.util, io, contextlib, time
kd, real = sys.argv[1], sys.argv[2]
TLs = os.path.dirname(kd); h = os.path.join(TLs, "tools", "faketool"); rd = os.path.join(TLs, "rulings")
shutil.rmtree(os.path.join(TLs, "tools"), ignore_errors=True); shutil.rmtree(rd, ignore_errors=True); os.makedirs(os.path.join(h, ".keeper")); os.makedirs(rd)
s0 = json.load(open(os.path.join(real, ".keeper", "state.json")))
s0["verdict_failed"] = "real_second: score 0.7143 below the stamped line 1.0"
s0["blocked"] = "V1: FAIL on real days (real_second: score 0.7143 below the stamped line 1.0). A FAIL stays a FAIL; the owner reads it."
json.dump(s0, open(os.path.join(h, ".keeper", "state.json"), "w")); open(os.path.join(h, "ASK.md"), "w").write("# ask\n")
os.environ["KEEPER_HOME"] = h
spec = importlib.util.spec_from_file_location("K", os.path.join(kd, "keeper.py")); K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
assert K.TL == TLs
K.notify = lambda *a, **k: None
res = []
def ok(n, c, x=""):
    res.append(bool(c)); print(("PASS " if c else "FAIL ") + n, str(x)[:200])
def rule(text, *step):
    d = os.path.join(TLs, f"d{time.time_ns()}.md"); open(d, "w").write(text)
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        rc = K.main(["_rule", "faketool", d, *step])
    os.remove(d); return rc, b.getvalue().strip(), K.load(h)
rc, out, s = rule("Answers the block: wait for the owner.")
ok("V1 a ruling with no step: the FAIL stays", rc == 0 and s.get("verdict_failed") and not s.get("verdicts_cleared"), out)
s["verdict_failed"] = s0["verdict_failed"]; s["blocked"] = s0["blocked"]; K.save(h, s)
rc, out, s = rule("Answers the block: the judge stopped on a missing file; fix it.", "V1")
vc = s.get("verdicts_cleared") or []
ok("V2 a ruling that reopens V1: the FAIL is cleared and kept with the ruling", rc == 0 and not s.get("verdict_failed") and len(vc) == 1
   and "0.7143" in vc[0]["verdict"] and vc[0]["ruling"].startswith("rulings/faketool_"), vc)
ok("V3 the open step is V1 and the block is gone", K.current(s)["id"] == "V1" and s.get("blocked") is None)
ok("V4 check_V1 no longer answers 'A FAIL stays a FAIL'", not any("stays a FAIL" in m for m in K.check_V1(h, s) if isinstance(m, str)) if K.real_days(s) else True)
s["verdict_failed"] = "real_first: score 0.5"; K.save(h, s)
rc, out, s = rule("Answers the block: go to T3.", "T3")
ok("V5 a ruling that reopens another step: the FAIL stays", s.get("verdict_failed") == "real_first: score 0.5")
shutil.rmtree(os.path.join(TLs, "tools")); shutil.rmtree(rd)
print(f"{sum(res)}/{len(res)}")
