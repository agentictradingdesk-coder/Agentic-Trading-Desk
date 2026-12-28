"""test_door_stdout.py (TESTLAB 8 Dec 2026): the door's X1 knows a tool that prints its answer (btc_catch_rate's card: no file
written, one line on stdout) from a tool that writes OUT_DIR files. Args: <dir with door.py> <keeper dir> <lab tools dir>."""
import importlib.util, json, os, sys
sys.path.insert(0, sys.argv[2])
spec = importlib.util.spec_from_file_location("door_t", os.path.join(sys.argv[1], "door.py")); D = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)
ok = []
def check(n, c): ok.append(bool(c)); print(("PASS " if c else "FAIL ") + n)
card = lambda t: json.load(open(os.path.join(sys.argv[3], t, ".keeper", "state.json")))
check("btc_catch_rate (prints one line, writes no file) is a printing tool", D.stdout_only(card("btc_catch_rate")))
named = [t for t in sorted(os.listdir(sys.argv[3])) if os.path.exists(os.path.join(sys.argv[3], t, ".keeper", "state.json"))
         and D.card_outputs(card(t))]
check(f"no tool whose card names OUT_DIR files is taken for a printing one ({len(named)} such tools)",
      named and not any(D.stdout_only(card(t)) for t in named))
check("midnight_gap_check (writes a parquet, then prints lines) is not a printing tool", not D.stdout_only(card("midnight_gap_check")))
check("a card with no output words is not a printing tool", not D.stdout_only({"card": {"command": "python src/x.py IN OUT"}}))
check("a card saying 'No parquet and no file are written' is", D.stdout_only({"card": {"output_row": "No parquet and no file are written: it prints"}}))
# the trial itself, with the agent stubbed: what it leaves in out/ decides
import tempfile, types
def trial(card_state, write):
    def run(cmd, input=None, capture_output=None, text=None, cwd=None, env=None, timeout=None):
        os.makedirs(os.path.join(cwd, "out"), exist_ok=True)
        for name, body in write.items():
            open(os.path.join(cwd, "out", name), "w").write(body)
        return types.SimpleNamespace(stdout=json.dumps({"result": "I ran src/btc_catch_rate.py on my input", "total_cost_usd": 0}), stderr="")
    D.subprocess = types.SimpleNamespace(run=run)
    D.credit_settings = lambda base: tempfile.mkstemp(dir=tempfile.gettempdir())[1]
    D.record = lambda *a: None
    D.src_sha = lambda h: "same"
    h = os.path.join(sys.argv[3], "btc_catch_rate")
    return D.fresh_any(h, card_state)
bc = card("btc_catch_rate")
r = trial(bc, {"stdout.txt": "20261207 16 made=8 caught=5 missed=3 pct=62.5 late=no late_files=0\n"})
check("a printing tool passes on its printed line in out/stdout.txt", r[0] and "holds the line: 20261207 16 made=8" in r[1])
r = trial(bc, {"btc_catch_rate_20261207_16.txt": "20261207 16 made=8 caught=5 missed=3 pct=62.5\n"})
check("... or saved under another .txt name (as the 16:55Z agent did)", r[0])
r = trial(bc, {})
check("... and fails when nothing was printed into out/", not r[0] and "holds no printed line" in r[1])
pq = card(named[0])
r = trial(pq, {"stdout.txt": "something"})
check(f"a tool whose card names OUT_DIR files ({named[0]}) does not pass on a text line", not r[0])
print("ALL PASS" if all(ok) else "FAILED", f"{sum(ok)}/{len(ok)}"); sys.exit(0 if all(ok) else 1)
