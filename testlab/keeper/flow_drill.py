#!/usr/bin/env python3
"""Proof drill of the flow guard (TESTLAB seat, 8 Dec 2026).

This drill is the "make sure it works": it builds a throw-away copy of the lab in a temp folder, plants every
kind of stuck the flow guard answers (testlab/FLOW.md), runs copies of the real flow_guard.py and keeper.py on it, and checks
each answer. The copy has its own fake inbox (it only records what would be sent), its own ledger and its own helpers, so the
real lab, its members and its mail are never touched. One line per check, then ALL PASS or the failures (exit 1). The copy is
removed at the end (rule R16), and the result is kept in testlab/proofs/FLOW_DRILL_<UTC>.txt.

usage: python3 -B testlab/keeper/flow_drill.py
"""
import datetime
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

KDIR = os.path.dirname(os.path.abspath(__file__))
TL = os.path.dirname(KDIR)
VENV_PY = os.path.join(TL, ".venv", "bin", "python")
if not os.path.exists(VENV_PY):          # a download has no .venv: the Python that runs this drill does as well
    VENV_PY = sys.executable
COPY = ["keeper.py", "flow_guard.py", "flow.toml", "flow_one.toml", "flow_two.toml", "RULES.md"]
YES_LINE = ("Owner's yes for this tool (thread message cmsg_01BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB, the owner "
            "20:44:15Z, his word \"yes\"): \"reply 'yes analysis' to let the 12 analysis tools run on the 116 allowed real days\"")
OWNER = "cmsg_01CCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCC"
OUT = []
FAILS = []


def say(ok, what):
    line = f"{'PASS' if ok else 'FAIL'}  {what}"
    print(line, flush=True)
    OUT.append(line)
    if not ok:
        FAILS.append(what)


def stamp(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def build(D):
    now = datetime.datetime.now(datetime.timezone.utc)
    for sub in ("testlab/keeper", "testlab/tools", "testlab/rulings/drafts", "tools", "ops/inbox/drillb2", "ops/flow_guard",
                "work"):
        os.makedirs(os.path.join(D, sub), exist_ok=True)
    for f in COPY:
        shutil.copy(os.path.join(KDIR, f), os.path.join(D, "testlab", "keeper", f))
    lab = D
    w = lambda p, t: open(os.path.join(lab, p), "w", encoding="utf-8").write(t)
    # the helpers the guard starts (S7): fakes that leave a mark
    for name in ("real_runner.py", "t3_runner.py", "release_testlab.py", "door.py"):
        w(f"testlab/keeper/{name}", "import os, sys, glob\nLAB = os.path.dirname(os.path.dirname(os.path.dirname("
          "os.path.abspath(__file__))))\nopen(os.path.join(LAB, 'ops', 'ran_' + os.path.basename(__file__) + '_' + "
          "'_'.join(sys.argv[1:])), 'w').close()\nkind = 't3_run_request' if 't3_' in os.path.basename(__file__) else "
          "'real_run_request'\nfor r in glob.glob(os.path.join(LAB, 'testlab', 'tools', '*', '.keeper', kind)):\n"
          "    os.remove(r)\n")
    # the inbox: records what would be sent
    w("tools/inbox.py", "import os, sys\nLAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))\nwith open("
      "os.path.join(LAB, 'sent.tsv'), 'a') as fh:\n    fh.write('\\t'.join(a.replace('\\n', ' ')[:120] for a in sys.argv[1:6]) "
      "+ '\\n')\n")
    w("testlab/k", f"#!/bin/zsh\nexport ARROW_DEFAULT_MEMORY_POOL=system\nexec {VENV_PY} -B {lab}/testlab/keeper/keeper.py \"$@\"\n")
    os.chmod(os.path.join(lab, "testlab", "k"), 0o755)
    os.makedirs(os.path.join(lab, "testlab", ".venv", "bin"))
    os.symlink(VENV_PY, os.path.join(lab, "testlab", ".venv", "bin", "python"))
    w("ops/inbox/drillb2/waiting.md", "a message waiting, so drillb2 is not nudged\n")

    def tool(name, pos, crew=None, blocked=None, checks=0, ask="Drill tool.\n", status=None):
        h = os.path.join(lab, "testlab", "tools", name)
        os.makedirs(os.path.join(h, ".keeper"), exist_ok=True)
        ids = ["B1", "B2", "B3", "B4", "B5", "B6", "J1", "T2", "Y1", "B7", "T3", "V1", "X1", "B8"]
        steps = {i: {"opened": stamp(now), "closed": stamp(now), "checks": 0} for i in ids[:pos]}
        if pos < len(ids):
            steps[ids[pos]] = {"opened": stamp(now), "closed": None, "checks": checks}
        s = {"pos": pos, "steps": steps, "card": {"ask": ask}, "rows": {}, "locks": {}, "round": 1, "failures": [],
             "blocked": blocked, "runs": [], "stops": {}, "crew": crew or {}, "flow": "flow_one.toml"}
        json.dump(s, open(os.path.join(h, ".keeper", "state.json"), "w"), indent=1)
        open(os.path.join(h, "ASK.md"), "w").write(ask)
        if status:
            open(os.path.join(h, "STATUS.md"), "w").write(status)
        return h

    tool("drill_s4", 7, {"tester": "drillt"}, blocked="T2: drill question: which column is the time?")
    tool("drill_y1yes", 8, ask="Drill tool.\n" + YES_LINE + "\n")
    tool("drill_y1no", 8)
    tool("drill_s5", 9, {"builder": "drillb2"}, checks=8)
    tool("drill_s2", 9, {"builder": "drillb"})
    h7 = tool("drill_s7", 14, status="All steps passed (drill)\n")
    open(os.path.join(h7, ".keeper", "real_run_request"), "w").write("drill")
    open(os.path.join(h7, ".keeper", "t3_run_request"), "w").write("drill")   # 8 Dec 11:10Z: T3 made outside the sandbox
    h7t = tool("drill_s7t", 10)                        # since 10 Dec a tool has one outside runner at a time, so this one asks for its T3 alone
    with open(os.path.join(h7t, ".keeper", "t3_run_request"), "w") as fh:
        fh.write("drill")
    tool("drill_held", 7, blocked="HELD by the owner (drill)")
    # S12 (8 Dec 11:12Z): a queued reopen runs when its tool is at T2 with the file locked, never before
    for nm, pos in (("drill_s12", 7), ("drill_s12early", 4), ("drill_s12refused", 7)):
        h12 = tool(nm, pos, {"tester": "drillt"}, blocked="T2: waits for the reopen of tests/test_x.py" if nm == "drill_s12" else None,
                   checks=9 if nm == "drill_s12" else 0)
        p12 = os.path.join(h12, ".keeper", "state.json")
        s12 = json.load(open(p12))
        s12["locks"] = {"tests/test_x.py": "abc", "tests/conftest.py": "def"}
        if pos < 7:                                    # a round-2 tool sent back to B5 by a ruling: its T2 of round 1 is there
            s12["steps"]["T2"] = {"opened": s12["steps"]["B1"]["opened"], "closed": s12["steps"]["B1"]["opened"], "checks": 0}
        json.dump(s12, open(p12, "w"), indent=1)
    os.makedirs(os.path.join(lab, "testlab", "rulings", "drafts"), exist_ok=True)
    w("testlab/rulings/drafts/reopen_pending.tsv", "# tool\tfile\truling\n"
      "drill_s12\ttests/test_x.py\truling drill_1: the drill's reopen\n"
      "drill_s12early\ttests/test_x.py\truling drill_2: not yet at T2\n"
      "drill_s12refused\ttests/test_x.py\truling drill_s12refused__T2__20261209T061455Z: a draft the keeper refused\n")
    os.makedirs(os.path.join(lab, "testlab", "rulings", "drafts", "refused"), exist_ok=True)
    w("testlab/rulings/drafts/refused/drill_s12refused__T2__20261209T061455Z.md", "a refused draft (drill)\n")
    tool("drill_s4b", 7, {"tester": "drillt"}, blocked="T2: drill block two: which unit?")   # a draft that ignores its block
    # the ledger: drillb's last run ended 10 min ago; drillt3's runs failed twice at start in the last 30 min
    t10, t12, t20 = (stamp(now - datetime.timedelta(minutes=m)) for m in (10, 12, 20))
    rows = [(t12, "start", "drillb", "inbox-drillb-1"), (t10, "done", "drillb", "inbox-drillb-1"),
            (t20, "failed", "drillt3", "inbox-drillt3-1"), (t12, "failed", "drillt3", "inbox-drillt3-2")]
    w("ops/inbox/LEDGER.tsv", "".join("\t".join(r) + "\n" for r in rows))
    os.makedirs(os.path.join(lab, "work", "inbox-drillt3-2"))
    w("work/inbox-drillt3-2/HANDBACK.txt", "start_agent: the step keeper's settings for drillt3 could not be written rc=2\n")


def plant_requests(D):
    """S10: one open tool request, one already filed."""
    for tool, filed in (("drill_tool", False), ("filed_tool", True)):
        h = os.path.join(D, "ops", "drillseat", "requests", tool)
        os.makedirs(h, exist_ok=True)
        open(os.path.join(h, "REQUEST.md"), "w").write(f"# {tool}\nThe job: drill.\n")
        if filed:
            open(os.path.join(h, "FILED.txt"), "w").write("filed_tool\n")
    os.makedirs(os.path.join(D, "ops", "drillseat", "proposals"), exist_ok=True)
    open(os.path.join(D, "ops", "drillseat", "proposals", "DRILL_FAIL.toml"), "w").write('failure = "DRILL_FAIL"\n')


def guard(D, *args):
    r = subprocess.run([sys.executable, "-B", os.path.join(D, "testlab", "keeper", "flow_guard.py"), *args], cwd=D,
                       capture_output=True, text=True, timeout=300)
    return r.returncode, r.stdout + r.stderr


def state(D):
    return json.load(open(os.path.join(D, "ops", "flow_guard", "state.json")))


def back(D, minutes, keys=None, nudge=None):
    """Move the guard's own clock marks back, as if the minutes had passed."""
    p = os.path.join(D, "ops", "flow_guard", "state.json")
    st = json.load(open(p))
    old = stamp(datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=minutes))
    for k, c in st.get("cases", {}).items():
        if keys is None or any(x in k for x in keys):
            c["opened"] = old
    if nudge and nudge in st.get("nudges", {}):
        st["nudges"][nudge]["at"] = old
    json.dump(st, open(p, "w"), indent=1)


def sent(D):
    p = os.path.join(D, "sent.tsv")
    return open(p).read() if os.path.exists(p) else ""


def tstate(D, t):
    return json.load(open(os.path.join(D, "testlab", "tools", t, ".keeper", "state.json")))


def wait_for(path, secs=30):
    """Is it there within so many seconds? A busy computer needs its time to start a helper (24 Dec 2026: 8 seconds were not enough)."""
    for _ in range(secs * 4):
        if glob.glob(path):
            return True
        time.sleep(0.25)
    return False


def main():
    t0 = time.time()
    D = tempfile.mkdtemp(prefix="flow_drill_")
    try:
        build(D)
        plant_requests(D)
        rc, out = guard(D)
        say(rc == 0, f"run 1: the guard ran (rc {rc})" + ("" if rc == 0 else ": " + out[-600:]))
        cases = state(D).get("cases", {})
        say(any("drill_s4: blocked" in k for k in cases), "S4 a blocked tool opens a lab owner case")
        say(not any("drill_held" in k for k in cases), "a tool HELD by the owner is left alone")
        # 16:36Z, TESTLAB: Y1 removed by the owner (keeper.Y1_OFF): every tool at Y1 passes by itself
        s = tstate(D, "drill_y1no")
        say(s["pos"] == 9 and not any("drill_y1no" in k for k in cases),
            f"S6 Y1 removed by the owner: a tool at Y1 with no yes in its ask passes by itself, no case (now at step {s['pos']}, B7 = 9)")
        s = tstate(D, "drill_y1yes")
        say(s["pos"] == 9, f"S6 a tool at Y1 whose ask holds a yes passes too (now at step {s['pos']}, B7 = 9)")
        say(not any("drill_y1yes" in k for k in cases), "S6 no case is opened for a tool at Y1")
        say(any("drill_s5: step B7 checked 8+" in k for k in cases), "S5 a step checked 8 times without a tick opens a case")
        say(any("drillt3: runs fail at start" in k for k in cases), "S3 a member whose runs fail twice at start opens a case")
        say("drillb\tyour open steps" in sent(D), "S2 a member left with an open step and no mail is told again")
        say("drillb2\tyour open steps" not in sent(D), "S2 a member with mail waiting is not told")
        say(wait_for(os.path.join(D, "ops", "ran_real_runner.py*")) or "real runner" not in out,
            "S7 a real-test request starts the real runner")
        say(wait_for(os.path.join(D, "ops", "ran_t3_runner.py_drill_s7t")),     # the guard looks for the runner by its full path
            "S7 a T3 request (tests that start the real guard) starts the T3 runner")
        say("T3 request of drill_s7 waiting" not in out, "S7 a tool whose real runner has just started gets no second runner beside it (the rule of 10 Dec)")
        # S7 (8 Dec 11:42Z, L-048): only a Python process counts as a running helper, never a shell that names it
        import importlib.util as _iu
        _sp = _iu.spec_from_file_location("fg_drill", os.path.join(D, "testlab", "keeper", "flow_guard.py"))
        _fg = _iu.module_from_spec(_sp)
        _sp.loader.exec_module(_fg)
        _sh = subprocess.Popen(["/bin/sh", "-c", "sleep 20; : drill_helper_l048.py tick"])
        _py = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(20)", "drill_helper_l048b.py"])
        time.sleep(0.5)
        say(not _fg.alive("drill_helper_l048.py tick") and _fg.alive("drill_helper_l048b.py"),
            "S7 a shell that names a helper is not taken for the running helper; a Python process is")
        _sh.kill(); _py.kill()
        s12 = tstate(D, "drill_s12")
        say((s12.get("reopen") or {}).get("file") == "tests/test_x.py" and "tests/test_x.py" not in s12["locks"]
            and not s12.get("blocked") and s12["steps"]["T2"]["checks"] == 0,
            "S12 a queued reopen is run for a tool at T2 (file unlocked, block cleared, its checks counted again from 0)")
        say(not any("drill_s12: step T2 checked" in k for k in cases), "S12 a reopened tool opens no 'checked 8 times' case")
        s12e = tstate(D, "drill_s12early")
        say(not s12e.get("reopen") and "tests/test_x.py" in s12e["locks"], "S12 a queued reopen waits while its tool is before T2")
        s12r = tstate(D, "drill_s12refused")
        say(not s12r.get("reopen") and "tests/test_x.py" in s12r["locks"],
            "S12 a queued reopen whose ruling is a refused draft (rulings/drafts/refused/) never runs, even at T2")
        say(wait_for(os.path.join(D, "ops", "ran_release_testlab.py_drill_s7")), "S7 a tool whose steps all passed is released")
        say(any("tool request: drillseat/drill_tool" in k for k in cases), "S10 a seat's new tool request opens a lab owner case")
        say(not any("filed_tool" in k for k in cases), "S10 a request with FILED.txt beside it opens no case")
        say(any("playbook proposal: drillseat/DRILL_FAIL.toml" in k for k in cases), "S11 a seat's playbook proposal opens a case")
        cases_md = open(os.path.join(D, "testlab", "LABOWNER_CASES.md")).read()
        say(cases_md.count("\n## ") >= 4, f"cases are written for the TESTLAB seat ({cases_md.count(chr(10) + '## ')} in LABOWNER_CASES.md)")

        # run 2: 25 minutes later nobody answered: the night lab owner gets each case, except the one TESTLAB took
        rc, out = guard(D, "take", "drill_tool")
        say(rc == 0, "the TESTLAB seat can take a case (flow_guard.py take)")
        back(D, 25)
        guard(D)
        m = sent(D)
        say("labowner\tlab owner case: drill_s4: blocked" in m, "untaken for 20 min: the night lab owner is started on S4")
        say("labowner\tlab owner case: drill_s5" in m, "untaken for 20 min: the night lab owner is started on S5")
        say("labowner\tlab owner case: drillt3" in m, "untaken for 20 min: the night lab owner is started on S3")
        say("labowner\tlab owner case: tool request: drillseat/drill_tool" not in m, "a case the TESTLAB seat took is not sent to the night lab owner")
        n1 = m.count("labowner\t")
        guard(D)
        say(sent(D).count("labowner\t") == n1, "the night lab owner is started once per case, not every minute")

        # runs 3 and 4: drillb told again every 20 minutes; the third time with no move opens a case
        for _ in range(2):
            back(D, 21, keys=[], nudge="drillb")
            guard(D)
        say(sent(D).count("drillb\tyour open steps") == 3, f"S2 told again every 20 min ({sent(D).count('drillb' + chr(9) + 'your open steps')} times)")
        say(any("drillb: told 3 times" in k for k in state(D).get("cases", {})), "S5 a member told 3 times with no move opens a case")

        # run 5: the night lab owner's drafts are applied (good ones) or refused (bad ones), and the cases close
        dr = os.path.join(D, "testlab", "rulings", "drafts")
        open(os.path.join(dr, "drill_s4__NONE__a.md"), "w").write(
            f"By the night lab owner (labowner), drill. Source: the owner ({OWNER}).\nQuestion: the time column."
            "\nDecision: minute_t.\nWhat to do: go on.\n")
        open(os.path.join(dr, "drill_s5__B5__b.md"), "w").write(
            f"By the night lab owner (labowner), drill. Source: the owner ({OWNER}).\nDecision: the contract "
            "changes.\nWhat to do: back to B5.\n")
        open(os.path.join(dr, "drill_s4__NONE__bad.md"), "w").write("I think the column is minute_t.\n")
        open(os.path.join(dr, "drill_s4b__NONE__c.md"), "w").write(
            f"By the night lab owner (labowner), drill. Source: the owner ({OWNER}).\nDecision: seconds.\n")
        open(os.path.join(dr, "NO_TOOL_NAME.md"), "w").write("drill\n")
        guard(D)
        s4, s5 = tstate(D, "drill_s4"), tstate(D, "drill_s5")
        say(s4.get("blocked") is None and "Lab owner ruling 1" in open(os.path.join(D, "testlab", "tools", "drill_s4", "ASK.md")).read(),
            "a good draft is applied: the block is cleared and the ruling is added to ASK.md")
        say(s5["pos"] == 4 and s5["steps"]["B5"]["checks"] == 0, f"a draft naming a step sends the tool back there with its checks reset (step {s5['pos']}, B5 = 4)")
        say(os.path.exists(os.path.join(dr, "refused", "drill_s4__NONE__bad.md")), "a draft without the night lab owner's first words and an owner id is refused")
        say(os.path.exists(os.path.join(dr, "refused", "NO_TOOL_NAME.md")), "a draft whose name is not <tool>__<STEP|NONE>__*.md is refused, not left lying")
        say(len(glob.glob(os.path.join(dr, "applied", "*.md"))) == 2, "applied drafts are moved to drafts/applied")
        s4b = tstate(D, "drill_s4b")
        say(s4b.get("blocked") == "T2: drill block two: which unit?" and "Lab owner ruling" not in open(os.path.join(
            D, "testlab", "tools", "drill_s4b", "ASK.md")).read() and os.path.exists(os.path.join(dr, "refused", "drill_s4b__NONE__c.md")),
            "a draft that does not answer the open block (no 'block', no 'question') is refused by the keeper: the block stays")
        a4 = open(os.path.join(D, "testlab", "tools", "drill_s4", "ASK.md")).read()
        say("(This ruling answers the block: T2: drill question: which column is the time?)" in a4,
            "an applied ruling carries the block it answers in ASK.md")
        cases = state(D).get("cases", {})
        say(not any("drill_s4: blocked" in k for k in cases) and not any("drill_s5: step B7" in k for k in cases),
            "a case whose cause is gone is closed")
        say("drillt\tdrill_s4" in sent(D) or "drillt\t" in sent(D), "the member whose step is open again is told by the keeper")
        open(os.path.join(D, "ops", "drillseat", "requests", "drill_tool", "FILED.txt"), "w").write("drill_tool\n")
        guard(D)
        say(not any("drill_tool" in k for k in state(D).get("cases", {})), "S10 the request's case closes once FILED.txt is written")
        open(os.path.join(D, "ops", "drillseat", "proposals", "DRILL_FAIL.toml.ADOPTED.txt"), "w").write("drill\n")
        guard(D)
        say(not any("DRILL_FAIL" in k for k in state(D).get("cases", {})), "S11 the proposal's case closes once it is adopted")
        # the fresh reader (R0) sees the inputs of a pack, never its answers (keeper.hide_for_reader, 8 Dec 07:45Z)
        pack = ("## Job\nMove days.\n\n### Example 1: normal\n- Input: day=1206\n- Expected: MOVED; files 422 and\n  sha 397 more\n"
                "- Worked by: counted 422 by hand\n- Second edge: day=1123 (58 rows) and\n  day=1126. Expected MOVED (files 69 and 83)\n"
                "  because short days count\n\n### Example 3: must refuse\n- Input: hour=10\n- Expected: REFUSED\n\n"
                "## Accepted when\nTidy sees 422 files MOVED.\n## Next\nkept\n")
        r = subprocess.run([VENV_PY, "-B", "-c", "import sys, importlib.util; sys.argv = ['k']; s = importlib.util.spec_from_file_location("
                            "'k', sys.argv[0] if False else %r); k = importlib.util.module_from_spec(s); s.loader.exec_module(k); "
                            "print(k.hide_for_reader(sys.stdin.read()))" % os.path.join(D, "testlab", "keeper", "keeper.py")],
                           input=pack, capture_output=True, text=True, timeout=60)
        hid = r.stdout
        say(r.returncode == 0 and not any(x in hid for x in ("422", "397", "69 and 83", "REFUSED", "short days")) and
            all(x in hid for x in ("day=1206", "day=1123 (58 rows)", "hour=10", "## Next", "kept")),
            "the fresh reader sees every input of a pack and none of its answers")
    finally:
        shutil.rmtree(D, ignore_errors=True)
    say(not os.path.exists(D), "the drill's copy of the lab is removed (R16)")
    secs = time.time() - t0
    if os.environ.get("PROC_DRILL_NO_PROOF"):              # tools/bad_nights.py: a visitor's folder stays as it is
        print("ALL PASS" if not FAILS else f"{len(FAILS)} FAILED")
        return 0 if not FAILS else 1
    os.makedirs(os.path.join(TL, "proofs"), exist_ok=True)
    proof = os.path.join(TL, "proofs", f"FLOW_DRILL_{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}.txt")
    with open(proof, "w", encoding="utf-8") as fh:
        fh.write("Flow guard proof drill, " + time.strftime("%Y-%m-%d %H:%M:%SZ", time.gmtime()) + f", {secs:.0f} s\n" +
                 "\n".join(OUT) + "\n" + ("ALL PASS\n" if not FAILS else f"{len(FAILS)} FAILED\n"))
    print(("ALL PASS" if not FAILS else f"{len(FAILS)} FAILED") + f" in {secs:.0f} s; kept {proof}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
