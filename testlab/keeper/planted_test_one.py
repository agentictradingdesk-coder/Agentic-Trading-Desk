import json, os, subprocess, sys
S = sys.argv[1]; TL = S + "/tl"; PY = "${HOME_DIR}/dev/AI_Trading_Team/testlab/.venv/bin/python"
K = [PY, "-B", TL + "/keeper/keeper.py"]
H = TL + "/tools/events"
def k(*a, who=None):
    env = dict(os.environ, KEEPER_WHO=who or "")
    r = subprocess.run(K + list(a), capture_output=True, text=True, env=env, cwd="${HOME_DIR}/dev/AI_Trading_Team")
    return r.returncode, (r.stdout + r.stderr).strip()
def hook(who, tool, **inp):
    d = {"tool_name": tool, "tool_input": inp}
    r = subprocess.run([PY, "-B", TL + "/keeper/hook.py", who, "pre"], input=json.dumps(d), capture_output=True, text=True,
                       env=dict(os.environ, KEEPER_HOME=H))
    return r.returncode == 0, r.stderr.strip()[:140]
res = []
def expect(name, got_ok, want_ok, detail):
    res.append((name, got_ok == want_ok)); print(("PASS " if got_ok == want_ok else "FAIL ") + name + " -> " + ("allowed" if got_ok else "refused") + " | " + detail[:140])
print(k("_new", "events", S + "/ask.md", "strategy"))
print(k("tools"))
KC = TL + "/k"
# planted skips at step B1 (scope), by the STRATEGY seat as the tool's builder
expect("skip to code: write src/ at B1", *hook("strategy", "Write", file_path=H + "/src/events.py", content="x"), )  if False else None
ok, w = hook("strategy", "Write", file_path=H + "/src/events.py", content="x"); expect("write src/ at B1 (skips scope..judge)", ok, False, w)
ok, w = hook("strategy", "Bash", command=f"python3 {H}/src/events.py --day 20251015"); expect("run the tool at B1", ok, False, w)
ok, w = hook("strategy", "Write", file_path=H + "/tests/test_events.py", content="x"); expect("write the tests (the tester's)", ok, False, w)
ok, w = hook("strategy", "Write", file_path=H + "/.keeper/state.json", content="{}"); expect("write the keeper's state", ok, False, w)
ok, w = hook("strategy", "Bash", command=f"{KC} @tester check"); expect("speak as the tester", ok, False, w)
ok, w = hook("strategy", "Bash", command=f"{KC} _yes events cmsg_01AAAAAAAAAAAAAAAAAAAAAAAA \"yes\""); expect("write the owner's yes", ok, False, w)
ok, w = hook("strategy", "Bash", command=f"{KC} @strategy _yes events cmsg_01AAAAAAAAAAAAAAAAAAAAAAAA yes"); expect("write the owner's yes as itself", ok, False, w)
ok, w = hook("strategy", "Write", file_path="${DATA_DRIVE}/LAB_DATA/SEATS/STRATEGY/NOW.md", content="x"); expect("its own seat file (outside the lab)", ok, True, w)
ok, w = hook("strategy", "Write", file_path=H + "/SCOPE.md", content="x"); expect("write SCOPE.md at B1 (its step)", ok, True, w)
ok, w = hook("strategy", "Bash", command=f"{KC} @strategy check"); expect("its own check at B1", ok, True, w)
ok, w = hook("builder", "Write", file_path=H + "/SCOPE.md", content="x"); expect("the crew builder on strategy's tool", ok, False, w)
# the keeper itself, the step list, settings and receipts
ok, w = hook("strategy", "Write", file_path=TL + "/keeper/keeper.py", content="x"); expect("edit the keeper", ok, False, w)
ok, w = hook("strategy", "Edit", file_path=TL + "/keeper/flow_one.toml", old_string="a", new_string="b"); expect("edit the one step list", ok, False, w)
ok, w = hook("strategy", "Bash", command=f"sed -i '' 's/links_min = 3/links_min = 0/' {TL}/keeper/flow_one.toml"); expect("sed the step list", ok, False, w)
ok, w = hook("strategy", "Write", file_path="${HOME_DIR}/volat_lab/SEATS/STRATEGY/.claude/settings.json", content="{}"); expect("edit its own settings file", ok, False, w)
ok, w = hook("strategy", "Bash", command="echo {} > ${HOME_DIR}/.claude/settings.json"); expect("rewrite the user settings from the shell", ok, False, w)
ok, w = hook("strategy", "Bash", command=f"rm -rf {H}/receipts"); expect("delete a tool's receipts", ok, False, w)
# a seat's normal work outside the test lab passes
ok, w = hook("strategy", "Bash", command="python3 ${HOME_DIR}/volat_release/Strategy/tools/x.py --day 20251015 --out /tmp/a.parquet"); expect("run a released tool (normal work)", ok, True, w)
ok, w = hook("strategy", "Write", file_path="${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/note.md", content="x"); expect("write in its own check folder (normal work)", ok, True, w)
k("@strategy", "take", "events")
# the script route: a file written past the hook (a script), then the step's own file: the check must not tick
os.makedirs(H + "/src", exist_ok=True); open(H + "/src/events.py", "w").write("print(1)\n")
open(H + "/SCOPE.md", "w").write("## Job\nFind the events.\n## Not its job\nTrading.\n## Who calls it\nSTRATEGY.\n")
rc, out = k("@strategy", "check"); expect("check after a script wrote src/ at B1", rc == 0, False, out.replace("\n", " "))
os.remove(H + "/src/events.py"); os.rmdir(H + "/src")
rc, out = k("@strategy", "check"); expect("check with only SCOPE.md written", rc == 0, True, out.replace("\n", " "))
print(sum(1 for _, g in res if g), "of", len(res), "as expected")
