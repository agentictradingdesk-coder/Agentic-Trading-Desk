"""A pending review of a later step than the current one is dropped on load; one of the current step is kept."""
import importlib.util, json, os, sys, tempfile
spec = importlib.util.spec_from_file_location("k", sys.argv[1] if len(sys.argv) > 1 else os.environ["STAGED"]); k = importlib.util.module_from_spec(spec); spec.loader.exec_module(k)
real = json.load(open("${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/openlog_pack/.keeper/state.json"))
cur = k.current(real)["id"]
def run(step):
    h = tempfile.mkdtemp(); os.makedirs(os.path.join(h, ".keeper")); s = dict(real, review_pending={"step": step, "at": "x", "who": "reviewer"})
    json.dump(s, open(os.path.join(h, ".keeper", "state.json"), "w")); return k.load(h).get("review_pending")
later = "B5" if cur != "B5" else "B6"
assert run(later) is None, f"pending {later} kept while at {cur}"
assert run(cur) is not None, "pending of the current step dropped"
print("PASS stale review dropped, current kept", cur)
