"""board feed: every message of the last 24 h, no cap (the owner via Scribe). Real lab data. Run with BOARD=<file to test>."""
import os, sys, glob, datetime, importlib.util
LAB = "${HOME_DIR}/dev/AI_Trading_Team"
sys.path.insert(0, os.path.join(LAB, "tools")); sys.path.insert(0, os.path.join(LAB, "tools", "crew"))
spec = importlib.util.spec_from_file_location("board_t", (os.environ.get("BOARD") or os.environ["STAGED"])); B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B); B.LAB = LAB   # real lab data, wherever the tested copy sits
inbox = B.inbox
now = datetime.datetime.now(datetime.timezone.utc); since = now - datetime.timedelta(hours=24)
paths = glob.glob(os.path.join(inbox.BOX, "*", "*.md")) + glob.glob(os.path.join(LAB, "work", "inbox-*", "messages", "*.md"))
want = set()
for p in paths:
    h, _ = inbox.read_msg(p); t = inbox.parse_iso(h["Sent"])
    if since <= t <= now: want.add(h["Id"])
d = B.feed(now)
got = [m["id"] for m in d["messages"]]
ok = d.get("messages_hours") == 24 and set(got) == want and len(got) == len(set(got))
print(f"want {len(want)} got {len(got)} distinct {len(set(got))} hours {d.get('messages_hours')} -> {'PASS' if ok else 'FAIL'}")
sys.exit(0 if ok else 1)
