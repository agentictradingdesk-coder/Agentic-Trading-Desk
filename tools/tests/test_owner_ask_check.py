"""Tests of tools/owner_ask_check.py and of the inbox's gate to the owner (book chapter 21).
usage: python3 tools/tests/test_owner_ask_check.py     STAGED and INBOX may name other copies of the two programs
The questions are written after real ones that agents put to the owner in December 2026: none of the refused ones is about money,
live trading or safety."""
import importlib.util, json, os, subprocess, sys, tempfile
TMP = tempfile.mkdtemp(prefix="owner_ask_test_")
os.environ["OWNER_ASKS_LOG"] = os.path.join(TMP, "OWNER_ASKS.tsv")      # never the live log
_crew = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "crew")
os.environ.setdefault("STAGED", os.path.join(_crew, "owner_ask_check.py"))
os.environ.setdefault("INBOX", os.path.join(_crew, "inbox.py"))

def load(p, name):
    s = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m

C = load(os.environ["STAGED"], "owner_ask_check")
REFUSE = ["Shall I build it?", "Which do you want?", "Go?", "**Shall I go with it?**",
          "I need your yes on one thing: may the lab pack the day guard's open log every hour, by the clock?",
          "May I switch the reader to the new guard as soon as it's ready?",
          "Is that the direction you want, or do you see something else in these tables?",
          "Can I restart the news service with this?", "Should I move these to the second drive rather than delete them?",
          "Why it is yours: one of the two copies changed. You decide which copy is right.",
          "One question: may these three go?", "May Tidy delete it?", "Is 09:10 to 09:20 a real break for you?",
          "Should short days count as days, or as holes?",
          "Done. Still open: do you want an account at calendar.example so I can add the holidays?"]
PASS = ["The build is running; I restored the 7 files from the second drive and the day rebuilds at 06:30.",
        "Nothing is waiting on you.", "Only money and live trading need your yes.",
        "Did the oven fail, or did the clock? The clock: the oven was warm.",
        "Why is it so big? One read opens 1,000 files, so it writes 10 MB.",
        "MONEY: OK to spend about $20 once on the old files, then about $2 a day?",
        "SAFETY: a raw day file differs between its two copies. Should I stop the build until one is checked?",
        "LIVE TRADING: may the desk switch BTC from paper to live with $500?", ""]
fails = 0
for t in REFUSE:
    if C.refusal(t) is None:
        print("FAIL not refused:", t); fails += 1
for t in PASS:
    if C.refusal(t) is not None:
        print("FAIL refused:", t); fails += 1
def hook(tool, inp):
    r = subprocess.run([sys.executable, os.environ["STAGED"], "hook"], input=json.dumps(
        {"tool_name": tool, "tool_input": inp, "cwd": "/test", "session_id": "test0000"}), capture_output=True, text=True)
    return r.returncode, r.stderr
for tool, inp, want in [("mcp__hearthbot__post_message", {"text": "Shall I?"}, 2),
                        ("mcp__hearthbot__post_message", {"text": "Done: the guard is cut."}, 0),
                        ("mcp__hearthbot__request_decision", {"question": "A or B", "options": ["A", "B"]}, 2),
                        ("mcp__hearthbot__request_decision", {"question": "MONEY: pay $20 for the feed?"}, 0),
                        ("Bash", {"command": "echo shall i?"}, 0)]:
    rc, err = hook(tool, inp)
    if rc != want or (want == 2 and "asks the owner for a decision" not in err):
        print("FAIL hook", tool, inp, rc, err[:120]); fails += 1
# the audit: a thread transcript with one non-money question, read once
proj = os.path.join(TMP, "projects", "-Volumes-WDBLACK"); os.makedirs(proj)
tr = os.path.join(proj, "s1.jsonl")
def row(text, name="mcp__hearthbot__post_message"):
    return json.dumps({"timestamp": "2026-12-10T06:30:00Z", "message": {"content": [{"type": "tool_use", "name": name,
                       "input": {"text": text}}]}}) + "\n"
with open(tr, "w") as fh:
    fh.write(json.dumps({"x": "read /Volumes/WDBLACK/LAB_DATA/SEATS/STRATEGY/RESUME_STRATEGY.md"}) + "\n")
    fh.write(row("Done: 3 cases read.") + row("Shall I build the score next?") + row("MONEY: may I pay $5 a day for it?"))
if not hasattr(C, "audit"):
    print("FAIL no audit"); fails += 1
else:
    st = os.path.join(TMP, "state.json")
    f1 = C.audit(projects=os.path.join(TMP, "projects"), state_path=st)
    f2 = C.audit(projects=os.path.join(TMP, "projects"), state_path=st)
    with open(tr, "a") as fh:
        fh.write(row("Which do you want?"))
    f3 = C.audit(projects=os.path.join(TMP, "projects"), state_path=st)
    if list(f1) != ["STRATEGY"] or len(f1["STRATEGY"]) != 1 or f2 or len(f3.get("STRATEGY", [])) != 1:
        print("FAIL audit", f1, f2, f3); fails += 1
if os.environ.get("INBOX"):
    sys.path.insert(0, os.path.dirname(os.path.abspath(os.environ["STAGED"])))
    I = load(os.environ["INBOX"], "inbox_under_test")
    if not hasattr(I, "owner_gate"):
        print("FAIL inbox has no owner_gate"); fails += 1
    else:
        if I.owner_gate("maestro", "owner", "build stopped", "Why it is yours: you decide which copy is right.") is None:
            print("FAIL inbox lets a decision through to owner"); fails += 1
        if I.owner_gate("maestro", "owner", "spend", "MONEY: may I pay $10?") is not None:
            print("FAIL inbox refuses money"); fails += 1
        if I.owner_gate("maestro", "baker", "x", "Shall I build it?") is not None:
            print("FAIL inbox refuses a question to a seat"); fails += 1
        if I.owner_gate("tidy", "owner", "disk round", "Free space: wdblack 242 GB. Growers: guard_log +14 GB.") is not None:
            print("FAIL inbox refuses a notice"); fails += 1
print("FAILS", fails)
sys.exit(1 if fails else 0)
