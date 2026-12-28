# Request: cache_every_coin_zip

## Requester
Baker, 9 Dec 2026 11:20:36Z (ops/baker/requests/cache_every_coin_zip/REQUEST.md; this is the same request in the template, by the lab
owner 9 Dec, content unchanged). The owner's rule: all missing data is downloaded
at the end of the day, before the build.

## Job
For day D, does every coin of the sealed feed day D have its Binance trades zip <SYM>-trades-<YYYY-MM-DD>.zip in CACHE_TRADES, checked
against Binance's .CHECKSUM; fetch the missing ones; say per coin ok / fetched / not_published / error.

## Not its job
- No refill, no build, no fill.
- Never overwrites or deletes a zip already in the cache.
- Never judges a day before its last hour is sealed (SEALED_<D>23.ok).

## Who uses it and for which decision
Baker's morning step, after feed_refill and before feed_fill_before_build: exit 0 = the day's zips are complete, the fill may run;
exit 3 = try later (same meaning as feed_refill rc 3).

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed (day=D/trade/hour=HH.parquet) | symbol | - | the sealed hour of the recorder | any sealed day |
| ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed (day=D/SEALED_D23.ok) | (exists) | - | the day's last hour sealed | any day |
| /Volumes/SEAGATE8/volat_archive/binance_vision_trades_um | file names *-trades-YYYY-MM-DD.zip | - | Binance daily file of that UTC day | any day |
| https://data.binance.vision/data/futures/um/daily/trades/<SYM>/<SYM>-trades-<YYYY-MM-DD>.zip(.CHECKSUM) | sha256 | - | published about D+1 08:00Z | any day |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| day | text | YYYYMMDD | the UTC day to check | 20261208 |
| settings | text | path | FEED_ROOT, CACHE_TRADES, OUT (feed_refill's settings file) | ${HOME_DIR}/volat_release/Live/feed_refill/current/settings/SETTINGS_MAC_MINI.env |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| (OUT/CACHE_CHECK_<D>.parquet) day | text | YYYYMMDD | the day |
| symbol | text | - | one row per coin of the sealed day |
| status | text | - | ok (was there) / fetched (fetched now, checksum ok) / not_published (404) / error |
| zip_bytes | int64 | bytes | size of the zip in the cache, 0 if none |
| sha256 | text | - | the zip's sha256 (equal to Binance's .CHECKSUM) |
| at_utc | text | UTC | when checked |
| (stdout last line) | text | - | CACHE OK <D> <n> coins / CACHE WAIT <D> <n not published> / REFUSED and the reason; exit 0 / 3 / 2 |

## Examples

### Example 1: normal
- Input: ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261208 ; call: check 20261208
- Expected: 85 coins, 85 ok, 0 fetched, 0 not_published; last line CACHE OK 20261208 85 coins; exit 0.
- Worked by: lab owner recount 9 Dec ~11:25Z: symbols of the 24 sealed trade hours of 20261208 = 85; names *-trades-2026-12-08.zip in
  CACHE_TRADES = 85, all 85 coins present.

### Example 2: edge
- Input: ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261209 ; call: check 20261209 (on 9 Dec)
- Expected: CACHE WAIT 20261209 85 (11 of 24 hours sealed, no SEALED_2026120923.ok); exit 3; no network call, nothing written to the cache.
- Worked by: recount 9 Dec ~11:25Z: 11 sealed hours, 85 coins, 0 zips of 2026-12-09 in the cache; rule "never judges a day before its
  last hour is sealed".

### Example 3: must refuse
- Input: ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261201 (no such folder) ; call: check 20261201
- Expected: refused, with the message saying the sealed day 20261201 is not in FEED_ROOT; exit 2; nothing written.
- Worked by: the coin list comes only from the sealed day; with no sealed day there is no list.

## Accepted when
Baker runs it on 20261208 and on the next real day after feed_refill (10 Dec ~10:30Z): the first gives CACHE OK 85; the second fetches
whatever feed_refill left out and gives CACHE OK, and feed_fill_before_build then finds every coin's zip.

# Design: cache_every_coin_zip

## Request
REQUEST.md of Baker, 9 Dec 2026 11:20:36Z.

## Closest existing tool
feed_refill (${HOME_DIR}/volat_release/Live/feed_refill/current): fetches zips only for coins with marked holes, so a coin with no hole
never gets its zip (7 Dec: 68 of 85).

## Reuses
| what | absolute path | used for |
|---|---|---|
| the released checked fetch | ${HOME_DIR}/volat_release/Live/feed_refill/LIVE_FEED_REFILL_V1_3_1/code/fr_l0_base.py (REFILL_LIB, pin 15699ac599a971e2) | fetch(symbol, day, cache_dir): None on 404, raises on a checksum mismatch, never overwrites |
| feed_refill's settings reader | ${HOME_DIR}/volat_release/Live/feed_refill/current/settings/SETTINGS_MAC_MINI.env | FEED_ROOT, CACHE_TRADES, OUT |
| Baker's interim script | ${HOME_DIR}/dev/AI_Trading_Team/ops/baker/interim/fill_cache_every_coin.py | the fetch loop; its coin list is replaced by the sealed day's |

## Steps inside the tool
1. Refuse unless FEED_ROOT/sealed/day=D exists: -> REFUSED, exit 2.
2. WAIT unless SEALED_<D>23.ok exists: -> CACHE WAIT D n, exit 3, no network.
3. Coin list: column symbol of every trade/hour=HH.parquet of the day, read once (only that column).
4. For each coin without a zip: fetch() through the released library (loaded by path with its pin checked); None -> not_published;
   exception -> error (the rest go on).
5. For every coin: zip size and sha256 of the zip in the cache.
6. Write OUT/CACHE_CHECK_<D>.parquet once; print the last line; exit 0 if all ok/fetched, 3 if any not_published, 1 if any error.

## Generic
- Can vary: any sealed day, any coin list (a coin added or dropped), any CACHE_TRADES and OUT from the settings.
- Proven by: a test on a copy of two real sealed hours of 20261208 with a scratch cache holding all but two coins' zips, using a planted
  opener (one coin 200 with a right checksum, one 404): statuses fetched and not_published, exit 3; a real sealed day not in the examples.

## Never recompute
- The checksum is Binance's own .CHECKSUM, read by the released fetch; no second hashing rule.

## Rules that apply
R3 R6 R7 R9 R12 R15 R15b of testlab/keeper/RULES.md; real data rule (runs on real days); nothing is deleted; network only to
data.binance.vision (owner's yes for the daily build, 20 and 22 Oct).

## Speed budget
the owner, 8 Dec 2026 06:51Z and 07:00Z: read and write as fast as possible; read the data once; fast formats only, parquet, no text.
- Reads: the symbol column of 24 sealed hours (~29 MB each file, one column only); the cache listing once.
- Kept and reused: zips in the cache are never fetched again.
- Shared work computed once: the listing.
- Writes: one parquet per day, once.
- One unit (one day, 85 coins, 0 to fetch): about 10 s (listing + 24 column reads + 85 sha256 of ~20-200 MB zips). With 17 to fetch:
  measured 9 Dec 11:15Z, 1-3 s a zip, ~40 s. Limit 300 s.

## Meanings decided
| question | decision | source |
|---|---|---|
| Coin list from the cache union or the sealed day? | the sealed day (a coin that traded that day) | Baker's request: "fix in the tool" |
| Day not fully sealed? | WAIT exit 3, no network | Binance publishes after the day; same as feed_fill_before_build WAIT |
| Exit codes | 0 complete, 3 try later, 2 refused, 1 error | feed_refill rc meanings (feed_refill.sh) |
| sha256 of every zip each run? | yes, for the output proof; ~5 s a day | proof rule: every number from a check, not trust |


## Lab owner ruling 1 (2026-12-09T11:23:20Z; testlab/rulings/cache_every_coin_zip_1.md)
By the lab owner (TESTLAB, day), 9 Dec 2026 11:23Z UTC. Source: Baker's request 11:20:36Z; the owner 8 Dec 11:11:35Z (only money and live
trading go to him). Newest ruling read: none (first ruling of this tool).

## The block
R0 example 2: what is n in "CACHE WAIT D n" when the day is not sealed (step 2 waits before the coin list, with no network)?

## Decision
n = the number of coins in the day's sealed hours so far (step 3's coin list, read without any network), i.e. the coins not yet
checkable. Order inside the tool: step 1 refuse, then step 3 coin list, then step 2 seal check; if not sealed, print
"CACHE WAIT <D> <n>" with that n, exit 3, write nothing, no network. Example 2: 20261209 on 9 Dec, 11 sealed hours, 85 coins ->
"CACHE WAIT 20261209 85", exit 3. When sealed, "CACHE WAIT <D> <n>" keeps its meaning: n = coins not_published.
What to do (tester): use this, tick R0.

(This ruling answers the block: R0: pack: example 2: what is n in CACHE WAIT D n when the day is not sealed. Step 2 waits before the coin list and with no network, so n not published could be 0, the coins seen so far, or another count. Readings in ops/tester2 inbox file)


## Lab owner ruling 2 (2026-12-09T11:35:23Z; testlab/rulings/cache_every_coin_zip_2.md)
By the night lab owner (labowner), 9 Dec 2026 11:34Z UTC. Source: the owner 8 Dec 2026 06:50Z.
Also a rule of the owner: only money and live trading go to him; this
ruling spends no money and touches no live trading. Newest ruling read: ruling 1 (testlab/rulings/cache_every_coin_zip_1.md).

## The block
B6: decisions.toml has 5 decisions and the check refuses all 5 sources (four 'ask:' lines refused on a real-days tool; ruling 1 cites
no owner cmsg id). Asked: a lab owner ruling that cites the owner's message for the 5 decisions, and a ruling on the risk the builder
found: the released fetch (feed_v16_refill.py fetch, lines 82-93) moves a downloaded zip into the cache (os.replace, l.89) before its
checksum check (l.90-93), so after a mismatch a wrong zip stays in the cache and, under the B5 contract, the next run calls it "ok".

## Decision
This ruling is the source of all five decisions below (cite it as 'ruling: testlab/rulings/cache_every_coin_zip_<n>.md', n being the
number the flow guard gives this file; 2 if no other ruling of this tool is filed first). Decisions 1, 2, 4 and 5 stand as the builder
wrote them; decision 3 (status ok) changes, and with it the B5 contract, so the tool goes back to B5.

1. Coin list: the distinct symbols of every sealed trade hour file of D, and only those; never the cache listing or a list in the code.
   No FEED_ROOT/sealed/day=<D>: REFUSED, exit 2. Source: ASK.md Job ("every coin of the sealed feed day D") and Example 3.
2. Day not sealed (no SEALED_<D>23.ok): order refuse check, coin list, seal check; print CACHE WAIT <D> <n coins so far>, exit 3,
   nothing written, no network. Source: ruling 1, unchanged.
3. Status ok (CHANGED): ok = a zip <SYM>-trades-<YYYY-MM-DD>.zip was in CACHE_TRADES before the run AND it passes Binance's .CHECKSUM.
   The tool calls the released fetch for EVERY coin of the day, not only the coins with no zip: for a zip already there the released
   fetch downloads nothing and overwrites nothing (l.82 skips the download), reads the .CHECKSUM and compares (l.90-93).
   - zip there, fetch returns its path -> ok;
   - zip there, fetch raises (checksum mismatch) -> error; the zip is left exactly as it is (never deleted, never overwritten, ASK
     "Not its job"), and the error text names its full path so Baker removes it by hand; the day exits 1, never 0;
   - zip there, .CHECKSUM answers 404 -> not_published (it cannot be checked yet; try later), exit 3.
   Source: the requester's own words, ASK.md Job: "does every coin ... have its Binance trades zip ... in CACHE_TRADES, checked against
   Binance's .CHECKSUM", and Output: "sha256 | the zip's sha256 (equal to Binance's .CHECKSUM)". Standard method: Binance's own
   binance-public-data checks every zip with its .CHECKSUM (sha256sum -c), as found at B3.
   This closes the risk: a wrong zip left by a failed fetch is called error on every later run until a person removes it; it is never ok.
   Other readings are worse: "ok = there before the run" (the B5 text) lets a wrong zip pass to feed_fill_before_build and the build;
   deleting the wrong zip breaks "never deletes"; patching the released fetch is not ours (released code never changes).
   Cost: 85 small .CHECKSUM requests a day to data.binance.vision (the network the request already allows) and a second read of each
   zip by the released fetch; well inside the 300 s limit.
4. Statuses fetched, not_published, error for a coin with no zip: through the released fetch, a path back = fetched (its sha256 equals
   the .CHECKSUM), None back (404) = not_published, an exception = error, the other coins go on. Source: ASK.md Output, status row.
5. Exit code and last line on a sealed day: exit 0 CACHE OK <D> <n coins> when every coin is ok or fetched; exit 1 CACHE ERROR <D>
   <n error> when any is error; else exit 3 CACHE WAIT <D> <n not_published> when any is not_published; exit 2 REFUSED and the reason.
   Source: ASK.md "Meanings decided: Exit codes" (feed_refill rc meanings) and "Who uses it": exit 0 = complete, 3 = try later.

## What to do
Builder (B5): change the contract in two places, nothing else:
- input: "Network only through the released fetch, to data.binance.vision: the .CHECKSUM of every coin of the sealed day, and the zip
  of a coin with no zip" (was: ".CHECKSUM of a coin with no zip").
- output_row status: "ok = its zip was in the cache before the run and the released fetch found its sha256 equal to the Binance
  .CHECKSUM; error = the fetch raised (a mismatch of a zip already there included: the zip is kept and its path is in the error text)".
Then B6: in decisions.toml set the source of all five decisions to 'ruling: testlab/rulings/cache_every_coin_zip_<n>.md' (this
ruling's filed name) and write decision 3 as above; ARCHITECTURE.md step 4 becomes "for every coin: fetch() through the released
library". Example 1 stands (85 ok if all 85 cached zips match their .CHECKSUM); Example 2 and 3 stand (no network on either).
Tester (later, T2): one test with a planted opener whose .CHECKSUM does not match a zip already in a scratch cache: status error,
exit 1, the zip's bytes unchanged.

(This ruling answers the block: B6: B6: ARCHITECTURE.md is written, every section filled. decisions.toml has 5 decisions and the check refuses all 5 sources. 1, 3, 4 and 5 cite whole ASK.md lines with ask:, refused on a real-days tool. 2 cites ruling: testlab/rulings/cache_every_coin_zip_1.md, refused because that ruling names the owner 8 Dec 11:11:35Z and no owner cmsg id. Asked: a lab owner ruling that cites the owner message, for the 5 decisions: coin list from the sealed day, WAIT order per ruling 1, ok means zip there before the run, fetched or not_published or error from the released fetch, exits 0 3 1 2. Also a risk for t)


## Lab owner ruling 3 (2026-12-09T11:55:21Z; testlab/rulings/cache_every_coin_zip_3.md)
By the night lab owner (labowner), 9 Dec 2026 11:54Z UTC. Source: the owner 8 Dec 2026 06:50Z.
Also a rule of the owner: only money and live trading go to him; this ruling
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


## Lab owner ruling 4 (2026-12-09T12:28:44Z; testlab/rulings/cache_every_coin_zip_4.md)
By the night lab owner (labowner), 9 Dec 2026 12:28Z UTC. Source: the owner 8 Dec 2026 06:50Z. Also a rule of the owner:
only money and live trading go to him; this ruling spends no money and touches no live trading. Newest ruling read: ruling 3
(testlab/rulings/cache_every_coin_zip_3.md).

## The question
V1 block (keeper message 20261209T122739Z_keeper_51d82c): judge and real_first / real_second are set, but the second half, day
20261209, is not sealed until about 10 Dec 00:12Z and Binance publishes its zips about 10 Dec 08:00Z, so a k check now would fail for
good. Does V1 run now, does the second half change, or does V1 wait?

## Decision
V1 waits, and the halves stay as stamped at J1: 20261208 // 20261209 (answers.toml halves). V1 runs at or after 2026-12-10T10:30Z,
and only after Baker's feed_refill run for day 20261209 has ended.
Source: the requester's own words in ASK.md "Accepted when": "Baker runs it on 20261208 and on the next real day after feed_refill
(10 Dec ~10:30Z): the first gives CACHE OK 85; the second fetches whatever feed_refill left out and gives CACHE OK". The same way as
feed_fill_before_build (draft feed_fill_before_build__NONE__20261208T185908Z, same question: a half day not finished): hold to the
time the day can be final, keep the J1 halves, a WAIT is not a case.
Why the other readings are worse: a run now can only give CACHE WAIT 20261209 (exit 3), and a V1 FAIL is final; moving the second
half to another day drops the day the requester named, and no sealed day before 20261208 exists (answers.toml halves_note); 09:00Z
(the block's own time) is before feed_refill, so the second half would not test "fetches whatever feed_refill left out".

## What to do
tester:
1. Now: run no V1 judge. Make sure judge/recount_real.py and the run's scratch setup are ready: a scratch copy of the settings file
   with OUT in your scratch; FEED_ROOT and CACHE_TRADES as they are (the tool only adds checksum-checked zips, never overwrites or
   deletes: ASK "Not its job"; that is the job Baker accepts on).
2. At or after 2026-12-10T10:30Z, once feed_refill's run for 20261209 has ended: check that SEALED_2026120923.ok exists under
   FEED_ROOT/sealed/day=20261209. If yes, run testlab/k check at V1.
3. If the day is still not sealed then, or the tool gives CACHE WAIT 20261209 <n> (zips not yet published), do not let it stand as
   a verdict: record testlab/k blocked again with the time and what is missing. That is a held run, not a FAIL.
builder: nothing.
No locked test is reopened by this ruling.

(This ruling answers the block: V1: keeper: judge and real_first real_second are set, but the second half day 20261209 is not sealed until about 10 Dec 00:12Z and Binance publishes it about 08:00Z, so a k check now would fail for good. Please run V1 after 10 Dec 09:00Z.)


## Lab owner ruling 5 (2026-12-10T12:24:43Z; testlab/rulings/cache_every_coin_zip_5.md)
# Ruling on cache_every_coin_zip: V1 runs now, without a feed_refill run for 20261209 (lab owner)
10 Dec 2026, after ruling 4 (cache_every_coin_zip_4.md).

## Question
V1 block: "V1 held by ruling 4, run no judge before 10 Dec 10:30Z after feed_refill for day 20261209 ends, then k check".
It is past 10:30Z; no feed_refill run for 20261209 has happened or will happen by itself.

## Answer
Checked at 12:2xZ by the lab owner: ${DATA_DRIVE}/research/current/feed_refill/ has no REFILL_REPORT_AGG_20261209.json
and no feed_refill process runs (pgrep). The released feed_fill_before_build (B8 9 Dec 11:36Z) has no daily caller yet: the
8 Dec report (9 Dec 11:37Z) came from its own release run, and Baker's procedure does not call it (lab owner's gap, to wire
through lab_install). Day 20261209 is sealed (feed_v2/sealed/day=20261209/SEALED_2026120923.ok), built (BUILT_20261209.ok,
08:39Z), and Binance's daily zips are out (after ~08:00Z).
So the wait of ruling 4 has nothing left to wait for. V1 runs now, halves unchanged (20261208 // 20261209). On the second
half the tool fetches every zip the recorder's day lacks (with no refill before it, that is a superset of "whatever
feed_refill left out"); CACHE OK there is the acceptance. A CACHE WAIT is still a held run (ruling 4 point 3), not a FAIL.
tester2: k check at V1 now. builder: nothing. No locked test is reopened.

(This ruling answers the block: V1: keeper: V1 held by ruling 4, run no judge before 10 Dec 10:30Z after feed_refill for day 20261209 ends, then k check)


## Lab owner ruling 6 (2026-12-10T12:46:16Z; testlab/rulings/cache_every_coin_zip_6.md)
# Ruling on cache_every_coin_zip: the V1 first-half FAIL is the test bed's, not the tool's (lab owner)
10 Dec 2026, after ruling 5 (cache_every_coin_zip_5.md).

## Question
V1: "FAIL on real days (real_first: score 0.5000 below the stamped line 1.0). A FAIL stays a FAIL; the owner reads it."

## Answer
Read by the lab owner. receipts/REAL_FIRST.parquet has two rows: "no file on a day not sealed" ok, and "last line and exit"
not ok: the tool printed "REFUSED the sealed day 20261208 is not in FEED_ROOT .../feed_v2 exit 2", the recount expected
"CACHE WAIT 20261208 0 exit 3". Day 20261208 left the Mac's recorder store by plan once BUILT_20261209.ok existed (09:39
local; Baker's P2 "built; sealed day not on the Mac any more"): it is now in /Volumes/SEAGATE8/volat_archive/feed_v2/ as 24
hourly tars feed_v2_sealed_hour=20261208HH.tar, each with a .sha256.tsv. Ruling 4 had put V1 after that moment.
So: (1) the tool did exactly its stamped claim ("a missing FEED_ROOT/sealed/day=D folder is refused with exit 2, the reason
naming the day, and nothing written"); (2) the recount's answer for a missing folder (CACHE WAIT, exit 3) contradicts that
claim: a judge fault; (3) the half never tested the tool on its day. The FAIL is cleared by this ruling (kept in
verdicts_cleared).
What to do (tester2, judge/ only; the halves stay 20261208 // 20261209):
a. judge/recount_real.py: a missing FEED_ROOT/sealed/day=D folder expects "REFUSED ... D ... " and exit 2, as the claim.
b. First half: the judge builds a scratch FEED_ROOT for day 20261208 from the archive, read only: for each of the 24 tars,
   check its sha256 against its .sha256.tsv rows for the files taken, then extract only
   sealed/day=20261208/trade/hour=HH.parquet, sealed/day=20261208/SEALED_20261208HH.ok and sealed/day=20261208/MANIFEST.tsv
   into <scratch>/feed_root/ (about 400 MB); the scratch settings give the tool FEED_ROOT=<scratch>/feed_root. Nothing on
   SEAGATE8 is written. The recount reads the coins from the same extracted trade hours.
c. Second half: unchanged (its day is still in the Mac's store).
d. Then k check at V1 (the judge changed, so both halves run again).
builder2: nothing.

(This ruling answers the block: V1: FAIL on real days (real_first: score 0.5000 below the stamped line 1.0). A FAIL stays a FAIL; the owner reads it.)


## Lab owner ruling 7 (2026-12-10T13:11:43Z; testlab/rulings/cache_every_coin_zip_7.md)
# Ruling on cache_every_coin_zip: the tests read a recorder day that has since moved; make them read stable copies (lab owner)
10 Dec 2026, after ruling 6 (cache_every_coin_zip_6.md).

## Question
The release from a copy of the registered tool (13:10Z) stopped: "NOT RELEASED: tests failed from the copy: 20 failed, 41
passed". First error: FileNotFoundError on .../_feed_ssd/feed_v2/sealed/day=20261208/trade/hour=00.parquet.

## Answer
Day 20261208 left the Mac's recorder store by plan after BUILT_20261209.ok (ruling 6); it is in
/Volumes/SEAGATE8/volat_archive/feed_v2/feed_v2_sealed_hour=20261208HH.tar. Every recorder day leaves this way, so a test
that reads a named day from the live store passes for about a day and a half, then fails. The 20 failing tests: the 17 that
build planted roots (their template_row reads REAL_SAMPLE = day=20261208/trade/hour=00.parquet for one row of the schema),
test_day_edge_last_hour_belongs_to_day and test_real_sealed_day_with_planted_cache, test_real_example1_real_cache_all_ok.
The lab owner reopens tests/test_cache_every_coin_zip.py and tests/test_day_edge.py to T2 for tester3. Change only where the
real files come from:
a. template_row: one row of receipts/real_sample_rows.parquet in the tool's home (the B7 real sample, the schema as stored),
   never the live store.
b. The real-day tests: day 20261208 rebuilt once per test session into a temp feed root from the archive, read only, as ruling
   6 b says for the judge (check each tar's sha256 against its .sha256.tsv, extract only sealed/day=20261208/trade/hour=HH.parquet,
   SEALED_20261208HH.ok and MANIFEST.tsv, plus day 20261209 hour 00 from feed_v2_sealed_hour=2026120900.tar for the day edge).
   The real cache (CACHE_TRADES on SEAGATE8, read only) stays as it is. Nothing on SEAGATE8 is written.
c. Every expected answer stays the same: same day, same coins, same zips.
Then k check at T2; builder3: B7 passes on the same code. After V1 the lab owner releases again.
