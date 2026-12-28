By the night lab owner (labowner), 9 Dec 2026 11:54Z UTC. Source: .
Also : only money and live trading go to him; this ruling
spends no money and touches no live trading. Newest ruling read: ruling 2 (testlab/rulings/cache_every_coin_zip_2.md).

## The question
builder2 at B7 (message 20261209T115300Z_builder2_1054be): the level 1 check refuses src/cache_every_coin_zip.py line 25, "a machine
path '${HOME_DIR}/volat_release/Live/feed_refill/LIVE_FEED_REFILL_V1_3_1/code/fr_l0_base.py' in the code (rule R13)". The card says the
fetch is the released fr_l0_base loaded by path with pin 15699ac599a971e2 checked; the locked tests call only `check D --settings S`
with S a temp feed_refill settings file, and no key of feed_refill's settings names the code (SETTINGS_MAC_MINI.env has no such key).
Readings asked: A) let this one pinned path stand in src; B) B5 gains a key or argument for it and the tests pass it.

## Decision
Neither A nor B. The same way as sequence_reader_v0_18 rulings 8 and 9 (9 Dec 04:24Z and 04:27Z), the same question (a path the
locked command has no place for, refused by R7/R13): the command does not change, and the path comes from ONE settings file of the
tool, src/settings.json, beside the main file.
1. src/settings.json holds one key: "refill_base": "${HOME_DIR}/volat_release/Live/feed_refill/LIVE_FEED_REFILL_V1_3_1/code/fr_l0_base.py".
   The TESTLAB seat places it (the hook lets the builder write only src/*.py at B7; ruling 9 of sequence_reader_v0_18). The builder
   does not write it.
2. The code may use its own location for this one thing only: to find src/settings.json beside the main file. It reads it once at
   start with json.load inside a with-statement. A missing file, a missing key or a path that does not exist: REFUSED with one line
   naming the key, exit 2, nothing written; no default.
3. The pin check stays in the code exactly as now: PIN = '15699ac599a971e2' is a pin, not a path; the loaded fr_l0_base's REFILL_PIN
   and the sha16 of its REFILL_LIB must both equal it, or REFUSED. So the settings file can point only at the one release the card
   names; any other code is refused by the pin, as the builder wanted in reading A.
4. FEED_ROOT, CACHE_TRADES and OUT still come only from --settings (feed_refill's file); nothing else moves into src/settings.json.
Source: R13 (testlab/keeper/RULES.md l.14: "no machine path typed in the code (paths come in as arguments)") and the lab's own ruling
on the same question (sequence_reader_v0_18_8 points 1-3, _9 point 1).
Why the others are worse: A cannot pass, a ruling does not change the keeper's scan (keeper.py scan_code l.1314 flags every string
starting /Users, /Volumes or /home in src/*.py); B is a contract change through B5 plus a reopen of the locked tests for a path that
never varies by call, one more round for nothing the settings file does not already give.

## What to do
- builder (next B7): replace BASE_PATH (line 25) with the read of src/settings.json key "refill_base" as in points 2-3; no other
  change; then testlab/k test and testlab/k check. If the file is not there yet, block once naming it; do not type the path anywhere
  in src/*.py and do not write the file yourself.
- tester (T2, now): no test changes for this ruling; the dispute you hold (empty hour list in the helper) is separate.
- No locked test is reopened by this ruling.
