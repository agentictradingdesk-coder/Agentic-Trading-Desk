import os, sys, tempfile, types
sys.path.insert(0, sys.argv[1]); import keeper as K
ok = []
def check(name, cond):
    ok.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name)
sent = []
class R: returncode = 0; stdout = ""; stderr = ""
K.subprocess = types.SimpleNamespace(run=lambda cmd, **kw: (sent.append(cmd[4]), R())[1])
K.balance_tester = lambda h, s: None; K.pull_queue = lambda: None; K.queued = lambda t: False
K.save = lambda h, s: None; K.retro = lambda h, s: None
K.INBOX = __file__                                   # exists: sends are allowed
root = tempfile.mkdtemp(dir=sys.argv[2]); h = os.path.join(root, "toolx"); os.makedirs(os.path.join(h, ".keeper"))
F = {"step": [{"id": "B6", "who": "builder", "name": "b6"}, {"id": "Y1", "who": "owner", "name": "yes"},
              {"id": "X1", "who": "door", "name": "door"}, {"id": "B8", "who": "builder", "name": "b8"}]}
K.flow = lambda s, *a: F
def run(pos, blocked, before="builder"):
    sent.clear(); s = {"pos": pos, "blocked": blocked, "crew": {"builder": "builder3"}, "retro_sent": "x"}
    K.notify(h, s, before); return list(sent), s
to, s = run(0, "B6: decision 1 has no source")
check("a block goes to the lab owner, not the owner", to == ["labowner"])
check("its subject says the lab owner", s["sent"][-1]["subject"] == "toolx: waits for the lab owner")
to, s = run(1, "")
check("Y1 (his yes before real days) still goes to the owner", to == ["owner"] and s["sent"][-1]["subject"] == "toolx: waits for the owner")
to, s = run(1, "Y1: something blocked")
check("a block at Y1 goes to the lab owner", to == ["labowner"])
to, s = run(2, "")
check("X1 (the door runs it) sends nothing", to == [] and "sent" not in s)
to, s = run(2, "X1: door failed twice")
check("a block at X1 goes to the lab owner", to == ["labowner"])
to, s = run(3, "")
check("a builder step still goes to its builder", to == ["builder3"])
to, s = run(4, "B8: blocked after the last step")
check("a block after the last step goes to the lab owner", to == ["labowner"])
print("ALL PASS" if all(ok) else "FAILED", f"{sum(ok)}/{len(ok)}")
sys.exit(0 if all(ok) else 1)
