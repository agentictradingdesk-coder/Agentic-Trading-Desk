# Request: build_fill_step
Written by the REQUESTER (the seat that needs the tool). Fill every section; replace every <...>. Plain words; real paths only.
The keeper refuses the request while any section is empty, any <...> is left, a path does not exist, or an example has no expected answer.

## Requester
Baker, 2026-12-10T12:53Z (message 20261210T125100Z_testlab_96253c, from testlab). The rule it serves: the owner's rule that
all missing data is downloaded at the end of the day, before the build, as written in
${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/feed_fill_before_build/ASK.md lines 8-10 (passed on by the lab owner; not
the owner's yes to this step). This is the WHAT only; testlab writes the HOW (DESIGN.md) and the B0 playbook change.
Facts it starts from (Baker read each one, 10 Dec 12:5xZ):
- 8 and 9 Dec were built from the recorder alone. 9 Dec: the union was made at the first try, feedday J20274386 FILED
  00:13:36Z, OK 01:07:27Z (LAY/notes/build_day_v1/20261209.aside_LAYERS_FAIL_go8_20261210T011205Z/LOG.txt lines 1, 3, 21;
  LAY/receipts/q_20274386/run.log line 26), hours before Binance's zips (about 08:00Z of D+1). The final try then skipped
  the feed day: "SKIP feed day: UNION_20261209_20261209.tsv covers 20261209" (LAY/notes/build_day_v1/20261209/LOG.txt
  line 1) and built at line 22 (08:39:59Z). 8 Dec the same: LAY/notes/build_day_v1/20261208/LOG.txt line 1, BUILT line 18.
- The skip is decided by the filer: LAY/scripts/daily_v10/daily_day_v10.py lines 235-238 (any FU/UNION_<a>_<b>.tsv with
  a <= D <= b "covers" D). The feedday job itself also stops when the union exists: RUN/Q_DL/DONE/
  20274386_judge_LAYERS_feedday_20261209.job.sh line 33 ("nothing done"). Its only gate is SEALED_<D>23.ok, for at most
  21600 s (lines 24-25).
- pull_f ended UNKNOWN twice on both days (20261208/LOG.txt lines 12, 14; 20261209/LOG.txt lines 16, 18), "best effort:
  the day goes on (a HOLE)".
- The fill tool feed_fill_before_build passed every step (testlab/tools/feed_fill_before_build/STATUS.md, B8 2026-12-09
  11:36:52Z): `fill <D> --out-root --feed --refill-tool --settings [--now]` and `check <D> --out-root [--now]`
  (src/feed_fill_before_build.py lines 451-461). It writes WAIT_<D>.txt and exits 3 when a sealed coin of D has no trades
  zip in CACHE_TRADES (ASK.md ruling 13). cache_every_coin_zip (testlab/tools/cache_every_coin_zip, STATUS.md: V1 open)
  makes every coin's zip present: last line CACHE OK / CACHE WAIT / REFUSED, exit 0 / 3 / 2 (its ASK.md line 44).
- Baker runs no refill today by any path (ops/baker/20261210T124852Z_inbox.md).

Short names: LAY = ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS,
RUN = ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/orch1_20260817/runner, FU = ${DATA_DRIVE}/feed_union_y26
(FU is outside Baker's read reach), FEED = ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2.

## Job
One new step in the day's build (build_day_v1, filed by daily_day_v10.py), between the downloads and the feed day:
cache every coin's trades zip of D (cache_every_coin_zip), fill D (feed_fill_before_build fill), check it (B0), and only
then make the feed day's trades from OUT/fill_<D>/feed; so no day is built from the recorder alone, and the step's lines
in the day's LOG.txt say which of OK / WAIT / LATE / SHORT / MISSING / FAILED it ended in.

## Not its job
- It does not fill: feed_fill_before_build (as registered) fills; this step only calls it, in order, and reads its answer.
- It does not download outside the released tools: cache_every_coin_zip and feed_refill (inside the fill) fetch.
- It does not repair a day already BUILT (8, 9 Dec and every day from 29 Nov): that is the old_day_part_swap command and the
  repair list, not the nightly step.
- It does not touch the book, HL, aggTrades or topLongShort parts of the feed day: they keep the live feed (fill design
  step 5, meaning 11).
- It never writes into FEED/sealed, the marks, lab days or recorder files, and never deletes a union or a state folder.
- It does not set a day aside, restart it or decide a case: those are the keeper's fixes and Baker's P5.

## Who uses it and for which decision
The build (build_day_v1) runs it; Baker reads its LOG lines and the B0 line (proc_keeper.py check baker P2) and decides:
| answer | B0 line | Baker's decision |
|---|---|---|
| fill OK | B0 fill OK | build now: feedday makes the union from fill_<D>/feed, then l0 and the rest; the day is built when BUILT_<D>.ok has its 131 parts |
| zips not out, before 10:00Z of D+1 | FILL_WAITING <D> <coin> expected <D+1>T08:00Z | wait, not a case: the next tick tries again; no feed day, no layer 0 |
| zips still not out at or after 10:00Z of D+1 | DAY_LATE <D> <coin> | a case (P5): the day stays unbuilt (never from the recorder alone); Baker reads the WAIT file, cache_every_coin_zip's last line and feed_refill's report, then writes the incident and a proposal or request |
| filled, some coin-hour under 100.0 | FILL_SHORT <coin> <hour> <pct> | build now from the filled root (it never holds fewer trades than the recorder, and waiting does not change the zips), and a case (P5) for the short coin-hours: they go to the repair list |
| no table, no WAIT | FILL_MISSING <D> | a case (P5): no feed day until the step has run; Baker first reads the step's LOG line and the fill's exit code |
| fill exit 1 or 2, or cache REFUSED | FILL_MISSING (no table) | a case (P5), as above |
The latest hour a day may wait is 10:00Z of D+1 (fill ASK meaning 9: zips at about D+1 08:00Z, DAY_LATE at D+1 10:00Z).
After it the day still waits; it is late and a case, never built from the recorder alone.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261209/ | SEALED_<D><HH>.ok (24 of them), MANIFEST.tsv | - | hour of receive time, UTC | the day being built |
| ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/cache_every_coin_zip/src/cache_every_coin_zip.py | its last stdout line and exit code | - | - | the day being built |
| ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/feed_fill_before_build/src/feed_fill_before_build.py | exit code of fill; the one line of check | - | --now UTC | the day being built |
| ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/scripts/daily_v10/daily_day_v10.py | lines 235-242: the cover test and the feedday filing | - | - | - |
| ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/receipts/q_20274386/run.log | the feedday receipt: which --feed the union was made from | - | UTC | the day being built |
The registered homes of the two tools (if not the testlab src paths above) and FU's UNION receipt columns are for the
design to name: FU is outside Baker's reach.

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| day | text | - | the UTC day D being built | 20261209 |
| now | text | UTC | the tick's time; decides FILL_WAITING against DAY_LATE | 2026-12-10T09:12:00Z |
| out_root | text | - | where fill_<D>/ is written; the build's own folder once adopted, a test root until then | ${DATA_DRIVE}/judge_scratch/work_LAYERS/test_roots |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| LOG.txt line "fill <D>: CACHE <last line>" | text | - | cache_every_coin_zip's answer, before the fill |
| LOG.txt line "fill <D>: OK / WAIT / LATE / SHORT / MISSING / FAILED <detail>" | text | - | the step's end, with the B0 line word for word and the fill's exit code |
| OUT/fill_<D>/ (FILLED_<D>.ok, CAUGHT_<D>.tsv or WAIT_<D>.txt) | files | - | the fill tool's own outputs, unchanged |
| feedday's union call | text | - | `--feed <out_root>/fill_<D>/feed` for the trades; filed only after FILLED_<D>.ok |
| the cover rule | text | - | a UNION covers D only when its receipt shows it was made from fill_<D>/feed; else LOG says "NOT COVERED: union of <D> made from the recorder alone" |

## Examples
### Example 1: normal
- Input: day 20261208 as the fill tool's V1 ran it (receipt ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/feed_fill_before_build/receipts/REAL_SECOND.parquet: fill rc 0, 2,040 CAUGHT rows, 3,022,934 rows added, B0 line OK) in a test root, now 2026-12-09T10:30Z, no union of 20261208 in the test root.
- Expected: LOG "fill 20261208: CACHE CACHE OK 20261208 85 coins", then "fill 20261208: OK B0 fill OK"; feedday filed after FILLED_20261208.ok, its union call with --feed <test root>/fill_20261208/feed; Baker's decision: build now.
- Worked by: the V1 receipt (ASK.md ruling 10: six of seven rows pass, B0 OK; the seventh a judge fault, cleared) and cache_every_coin_zip ruling 13 (85 zips for 2026-12-08).

### Example 2: edge (the drill question: a union of D already exists)
- Input: day 20261209, a test-root copy of the 10 Dec state: UNION_20261209_20261209.tsv made from the recorder alone at 01:07:25Z by feedday J20274386 (${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/receipts/q_20274386/run.log line 26; its union call had --feed FEED, job file line 73), no fill_20261209 yet; now 2026-12-10T09:12Z (zips out).
- Expected: the cover test does NOT skip the feed day: LOG "NOT COVERED: union of 20261209 made from the recorder alone"; the step caches, fills (B0 fill OK or FILL_SHORT), then the union of D is made again by the feed day job from fill_20261209/feed (whole: its book, HL, agg and metrics parts come from the same sealed files, linked, so they come out the same) and UNION_20261209_20261209.from.txt names that root; the step itself makes no union; layer 0 waits for the new union. A union whose receipt shows fill_20261209/feed IS covering: SKIP as today. (For the build, not this tool's output: a day already built is never redone by this step; old_day_part_swap does that.)
- Worked by: daily_day_v10.py lines 235-238 (today any union covers) and 20261209/LOG.txt line 1 (today's skip); Baker's answer to the drill question: going forward a union is made only after FILLED_<D>.ok, and a recorder-only union found for an unbuilt day has its trades part remade.

### Example 3: must refuse (wait, then late)
- Input: day 20261210, sealed in ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261210/ ; tick at 2026-12-11T03:00Z, Binance trades zips of 2026-12-10 not out.
- Expected: cache_every_coin_zip "CACHE WAIT 20261210 <n>" (exit 3), so the fill is not run (it would only wait too); LOG "fill 20261210: WAIT FILL_WAITING 20261210 <coin> expected 20261211T08:00Z"; no feedday filed, no union, no layer 0, the day not built; not a case. The same state at 2026-12-11T10:00Z: LOG "fill 20261210: LATE DAY_LATE 20261210 <coin>", a case for Baker; still no build from the recorder alone.
- Worked by: the fill ASK meaning 9 and ruling 3 (WAIT exit 3, FILL_WAITING exit 0, DAY_LATE from D+1 10:00Z) and the owner's rule above.

## Accepted when
In a test root replaying 9 Dec as it was at 10 Dec 06:21Z (the final try, LAY/notes/build_day_v1/20261209/LOG.txt line 1,
with UNION_20261209_20261209.tsv already made from the recorder alone): the step does not skip the feed day, caches 85
coins, fills (B0 fill OK or FILL_SHORT with its coin-hours), remakes the trades part from fill_20261209/feed, and the
build's next step reads that union; and in the same replay at 2026-12-10T03:00Z with no zips it writes WAIT and files no
feedday, at 10:00Z DAY_LATE. The 21600 s feedday gate (job line 24) no longer ends the day's wait before the zips are out.

# Design: build_fill_step
Written by the LAB OWNER (TESTLAB seat) from the requester's REQUEST.md. 10 Dec 2026.

## Request
REQUEST.md of Baker, 2026-12-10T12:53Z (ops/baker/requests/build_fill_step/REQUEST.md, copied here).

## Closest existing tool
feed_fill_before_build (testlab/tools/feed_fill_before_build, B8 9 Dec): it fills one day and checks it, but it neither makes
every coin's zip present first (cache_every_coin_zip does), nor turns the three answers (cache, fill, check) into one build
word with the clock rule (WAIT before 10:00Z of D+1, LATE after), nor answers whether a union of D was made from the filled
root. This tool is that small step: it calls both tools as they are and reads their answers; it fills and downloads nothing
itself.

## Reuses
| what | absolute path | used for |
|---|---|---|
| cache_every_coin_zip | ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/cache_every_coin_zip/src/cache_every_coin_zip.py | `check D --settings S`: last stdout line CACHE OK / CACHE WAIT / CACHE ERROR / REFUSED, exit 0 / 3 / 1 / 2 (its answers.toml) |
| feed_fill_before_build | ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/feed_fill_before_build/src/feed_fill_before_build.py | `fill D --out-root R --feed F --refill-tool T --settings S [--now]` (exit 0 FILLED_<D>.ok, 3 WAIT_<D>.txt) and `check D --out-root R [--now]` (the B0 line) |
| feed_refill (released) | ${HOME_DIR}/volat_release/Live/feed_refill/current/feed_refill.sh | passed to fill as --refill-tool, never run by this tool itself |
| feed_refill settings | ${HOME_DIR}/volat_release/Live/feed_refill/current/settings/SETTINGS_MAC_MINI.env | --settings of both tools (CACHE_TRADES, REFILL_OUT) |
| the recorder's sealed days | ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2 | --feed of fill (read only) |
| the feed union folder | ${DATA_DRIVE}/feed_union_y26 | `covers`: UNION_<D>_<D>.tsv and UNION_<D>_<D>.from.txt (read only) |
| the build filer's cover test today | ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/scripts/daily_v10/daily_day_v10.py | lines 235-238: the rule `covers` replaces (any union covering D) |

## Steps inside the tool
1. `run D --out-root R --feed F --refill-tool T --settings S [--now UTC]`: R, F, T, S from the arguments only (R7).
   a. cache: run cache_every_coin_zip check D --settings S; print `fill D: CACHE <its last line>`. Exit 2 or 1 -> print
      `fill D: FAILED cache exit <n>` and exit 1. Exit 3 (a zip not out) -> step d with the coin it names.
   b. fill: run feed_fill_before_build fill D with R F T S --now. Exit 3 -> step d with WAIT_<D>.txt's line. Any exit other
      than 0 or 3 -> `fill D: FAILED fill exit <n>`, exit 1.
   c. check: run feed_fill_before_build check D --out-root R --now; its one line L. L starts "B0 fill OK" -> print
      `fill D: OK <L>`, exit 0. L starts FILL_SHORT -> `fill D: SHORT <L>`, exit 0 (build now and a case). L starts
      FILL_MISSING -> `fill D: MISSING <L>`, exit 1. Anything else -> `fill D: FAILED check said <L>`, exit 1.
   d. waiting: now < D+1 10:00:00Z -> `fill D: WAIT FILL_WAITING D <coin or WAIT line>`, exit 3; else `fill D: LATE
      DAY_LATE D <coin or WAIT line>`, exit 4. Nothing else is run in that call.
2. `covers D --fu U --out-root R`: COVERED when U/UNION_D_D.tsv and U/UNION_D_D.from.txt both exist and from.txt's first line
   equals R/fill_D/feed; prints `COVERED D` exit 0. Else `NOT COVERED D: <why>` exit 3, why = "no union of D", or "union of D
   made from the recorder alone" (tsv without from.txt), or "union of D made from <other root>".
Every printed line is one line, no secrets, at most 300 characters; the caller appends it to the day's LOG.txt.

## Generic
- Can vary: any day D whose sealed day is in F; any R, F, T, S, U given by the caller; any coin the cache or the fill names.
- Proven by: planted roots for three days not in the examples (one OK, one SHORT, one WAIT then LATE by --now), stand-in cache
  and fill programs given by path (tests pass --cache-tool and --fill-tool overrides, defaulting to the two paths above), and a
  planted union folder for each covers answer.

## Never recompute
- The B0 line: printed by feed_fill_before_build check, carried word for word (never re-read CAUGHT_<D>.tsv here).
- The cache answer: its last stdout line as printed; the WAIT line: WAIT_<D>.txt's first line as written.
- The coin set: never listed here (the cache tool reads it from the sealed trade hours).

## Rules that apply
R3 R6 R7 R9 R12 (the build's own recent days are its job: the recorder's days, not research data; no test reads a real day
after 31 May 2026: tests use planted roots only), R15, R15b, R16. Lessons: L-258 (open files: subprocess pipes closed, no
memmap), the lesson that a step must never be silent (every exit prints its word).

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text (rules R15, R15b).
- Reads: none of its own beyond two small text files (from.txt, WAIT_<D>.txt first line) and the children's stdout.
- Kept and reused: none: each call is one look; the hourly tick calls again (state lives in the fill tool's own files).
- Shared work computed once: none.
- Writes: none (stdout only); the children write their own outputs.
- One unit (one day): the tool's own part under 1 s; cache_every_coin_zip's download and the fill's 300 s budget are theirs.
  Full run (one day): the children's time plus under 1 s. Limit: 300 s for the tool's own part.

## Meanings decided
| question | decision | source |
|---|---|---|
| where the wait lives | not in this tool: each call looks once and returns; the hourly tick (daily_chain_tick_v2.sh, :12) calls it again. The day's build (supervisor) is filed only after OK or SHORT, so no gate of daily_day_v10 (7200 s, 21600 s) starts before the zips are out | request Output and Example 3; daily_day_v10.py gates; lab owner |
| exit codes | 0 OK and SHORT, 3 WAIT, 4 LATE, 1 FAILED or MISSING | request decision table; lab owner |
| LATE | at or after 10:00:00Z of D+1, by --now (default the call's UTC time) | request: latest hour 10:00Z of D+1 |
| SHORT | builds now (exit 0), and the B0 line names the coin-hours for Baker's case | request table row FILL_SHORT |
| what makes a union "made from the fill" | a one-line file U/UNION_D_D.from.txt naming R/fill_D/feed, written by the feed day job right after the union (the lab owner's build change, not this tool); a union with no from.txt is the recorder alone | request Output "the cover rule"; FU's UNION_*.tsv has no feed column (venue, name, root, bytes, mtime_ns) |
| out_root of the build | ${DATA_DRIVE}/judge_scratch/work_LAYERS/fill_days (the caller's argument; tests use their own temp roots) | lab owner |
| the build changes around it | by the lab owner through lab_install after this tool is released: the go files D's supervisor only after `run` exit 0; the feed day job reads --feed R/fill_D/feed (union call and coin list), writes from.txt, and is skipped only when `covers` says COVERED; a recorder-only union of an unbuilt day is made again whole from the fill root (the other streams are links to the same sealed files) | request Job, Example 2, Accepted when; fill tool link_others |
| paths in the code | none: every path is an argument; the two child tools' paths are defaults of --cache-tool and --fill-tool | rule R7 |


## Lab owner ruling 1 (2026-12-10T13:06:50Z; testlab/rulings/build_fill_step_1.md)
# Ruling on build_fill_step: R0, the two hidden facts were the request's, the design decided otherwise (lab owner)
10 Dec 2026. First ruling on this tool.

## Question
"R0: pack: example 2 and 3: after two tries one hidden fact each is not in my answer. Ex 2: is it the union remade from the
fill root or a WAIT word. Ex 3: is the wait line naming a coin, the cache count, or the hour 10:00Z of D+1 in another form."

## Answer
Your READ_BACK.md follows DESIGN.md, and where the request and the design differ the design decides the how:
- Ex 2: the union of 20261209 is made again, whole, by the feed day job from fill_20261209/feed (not only its trades part;
  the other parts come from the same linked sealed files), and from.txt names that root. This tool makes no union: it says
  NOT COVERED and runs the fill. Your answer says that.
- Ex 3: when the cache answers CACHE WAIT (exit 3), the fill is not run; the step prints "fill 20261210: WAIT FILL_WAITING
  20261210 <coin> expected 20261211T08:00Z" (the coin from the cache's or the WAIT line) and exits 3; at or after
  2026-12-11T10:00:00Z it prints "fill 20261210: LATE DAY_LATE 20261210 <coin>" and exits 4. Your answer says that.
The hidden answers were the requester's earlier words (trades part only; the fill run and exiting 3). The lab owner wrote them
as the design decided (twin .keeper/ASK_FULL.md.pre_TESTLAB_*_ex23). Nothing in READ_BACK.md needs to change: k check.

(This ruling answers the block: R0: pack: example 2 and 3: after two tries one hidden fact each is not in my answer. Ex 2: is it the union remade from the fill root or a WAIT word. Ex 3: is the wait line naming a coin, the cache count, or the hour 10:00Z of D+1 in another form. Please name the expected words or tick R0 by READ_BACK.md)


## Lab owner ruling 2 (2026-12-10T13:10:35Z; testlab/rulings/build_fill_step_2.md)
# Ruling on build_fill_step: R0, the last hidden word was the build's, not this tool's (lab owner)
10 Dec 2026, after ruling 1 (build_fill_step_1.md).

## Question
"R0 still not ticked after ruling 1 with READ_BACK.md unchanged as the ruling said. Ex 2 misses 1 of 5 facts and ex 3 misses
1 of 9. The hidden answers may not hold the ruling's words yet. Please tick R0 by READ_BACK.md or name the missing words".

## Answer
The one missing fact in both was the word BUILT: ex 2 "A day already BUILT is never redone by this step (old_day_part_swap)"
and ex 3 "no BUILT". Both describe the build around this tool, not what the tool prints or returns, so your answer was right
to leave them out. The lab owner rewrote them as notes on the build (twin .keeper/ASK_FULL.md.pre_TESTLAB_*_built); the
keeper's own comparison now finds no missing fact in any example. READ_BACK.md stays as it is: k check.

(This ruling answers the block: R0: keeper: R0 still not ticked after ruling 1 with READ_BACK.md unchanged as the ruling said. Ex 2 misses 1 of 5 facts and ex 3 misses 1 of 9. The hidden answers may not hold the ruling's words yet. Please tick R0 by READ_BACK.md or name the missing words)


## Lab owner ruling 3 (2026-12-10T13:18:49Z; testlab/rulings/build_fill_step_3.md)
# Ruling on build_fill_step: B2, lesson L-258 now counts; the keeper read only builder and tester lessons (lab owner)
10 Dec 2026, after ruling 2 (build_fill_step_2.md).

## Question
"B2 lessons: DESIGN.md names lesson L-258, but the lessons register printed by k status goes from L-257 to L-259, so k set
lessons L-258 is refused as not in" the register.

## Answer
L-258 is in the register (lessons/LESSONS.md and LESSONS.tsv: the lab owner's lesson that the keeper's launchd runners have
an open-file limit of 256). The keeper's list skipped it because it took only lessons filed by a builder or a tester. Fixed
through lab_install (keeper.py e8b20e2055113d90 -> 089d79c9096a9eb6, proof
testlab/requests/keeper_lessons_labowner/PROOF.md): lessons filed by the lab owner count too, so L-258 and L-265 are offered.
Builder: k set lessons with L-258 as the design says, then k check.

(This ruling answers the block: B2: B2 lessons: DESIGN.md names lesson L-258, but the lessons register printed by k status goes from L-257 to L-259, so k set lessons L-258 is refused as not in the register. The reviewer disagreed twice: first with the design ids, then with L-199,L-173, where L-199 is the register's open-files lesson for memmap views and L-173 says to name only register ids. k set lessons splits on commas, so no reason can be added to the value. Lab owner: file L-258 in the register, or change DESIGN.md to name L-199, or rule that L-199,L-173 stand for it. The never-silent lesson in the design has no register)


## Lab owner ruling 4 (2026-12-10T13:31:28Z; testlab/rulings/build_fill_step_4.md)
# Ruling on build_fill_step: B6, the six decisions are the lab owner's; recorder days in a build tool's tests stand (lab owner)
10 Dec 2026, after ruling 3 (build_fill_step_3.md).

## Question
"B6: the program check and the reviewer disagree on decision sources ... Lab owner: write a ruling that ... adopts DESIGN steps
1a-1d, step 2 and Meanings decided as the source of the 6 decisions, so a bare ruling path passes both. Also rule on the
reviewer second point. ARCHITECTURE 12.2 now gives the reason test_real_ reads 20261209 read only ... Say if that stands".

## Answer
1. The lab owner wrote DESIGN.md; its steps 1a-1d, step 2 and "Meanings decided" are the lab owner's decisions, adopted here.
   Owner message ids are no longer written in lab files; a lab owner ruling is a source by itself (keeper lab_owner_ruling).
   The six decisions, as decided:
   a. Order: cache_every_coin_zip check D first; cache exit 3 = a zip not out yet: the fill is not run, the call goes to
      waiting with the coin the cache names; cache exit 1 or 2 = FAILED cache exit n, exit 1. Fill only after cache exit 0;
      the check only after fill exit 0.
   b. Exit codes: 0 OK and SHORT, 3 WAIT, 4 LATE, 1 FAILED or MISSING.
   c. WAIT against LATE: LATE at or after 10:00:00Z of D+1 by --now (default the call's UTC time), WAIT before it; nothing
      else run in that call.
   d. The check's one line L is carried word for word: "B0 fill OK" -> OK exit 0; "FILL_SHORT" -> SHORT exit 0 (build now
      and a case); "FILL_MISSING" -> MISSING exit 1; anything else -> FAILED check said L, exit 1. Never recomputed,
      CAUGHT_D.tsv never read.
   e. covers: COVERED only when U/UNION_D_D.tsv and U/UNION_D_D.from.txt both exist and from.txt's first line equals
      R/fill_D/feed; else NOT COVERED with the reason, exit 3. This tool makes no union and writes no from.txt.
   f. The real day of test_real_*: day 20261209, read only, every write to a temp test root.
   In decisions.toml, source = 'ruling: testlab/rulings/build_fill_step_4.md' for all six. The reviewer: these are the lab
   owner's decisions, and the program check takes this ruling as their source.
2. ARCHITECTURE 12.2 stands. R12 keeps research and strategy work off every day from 1 June 2026. A build or feed tool's job
   is the recorder's own days, and its tests read files, ids and counts, never market values for any decision; the lab's
   feed tools have been tested this way (feed_fill_before_build, cache_every_coin_zip, day_recount, feed_day_move). Never for
   a research or strategy tool.
3. Lesson L-265 for this tool: day 20261209 leaves the Mac's recorder store after tonight's build (BUILT_20261210). The card's
   real_sample now names a pinned copy every member can read: ${HOME_DIR}/volat_store/recorder_reference/feed_v2/sealed/day=20261209/trade/hour=00.parquet
   (sha checked against the day's own MANIFEST.tsv; twin .keeper/state.json.pre_TESTLAB_*_refstore). test_real_* must take
   the day from the live sealed folder while it is there and otherwise rebuild it, read only, from
   /Volumes/SEAGATE8/volat_archive/feed_v2/feed_v2_sealed_hour=20261209HH.tar (sha256 against each tar's .sha256.tsv), as
   feed_fill_before_build ruling 15 b does; the keeper's runner reads that drive.

(This ruling answers the block: B6: B6: the program check and the reviewer disagree on decision sources. Try 1 had all 5 sources as ruling: testlab/rulings/build_fill_step_1.md, the program check passed, the reviewer refused them, saying the step allows only R n, cmsg_ or ask: lines, and that the exit codes, check-line mapping and covers rule come from DESIGN Meanings decided, not ruling 1. Try 2 had each source as the ASK.md line word for word, and the program check refused all 6 as no source because this is a real-days tool. Lab owner: write a ruling that cites the owner message a message of the owner)


## Lab owner ruling 5 (2026-12-10T13:31:52Z; testlab/rulings/build_fill_step_5.md)
By the night lab owner (labowner), 10 Dec 2026 13:30Z UTC. Source: the owner 8 Dec 2026 06:50Z: the lab owner defines, the abilities implement. Also the owner's rule
that all missing data is downloaded at the end of the day, before the build. That is the rule this tool serves (ASK.md Requester).

Newest ruling of this tool read: ruling 3 (testlab/rulings/build_fill_step_3.md); also ruling 1 and ruling 2. Same path as
guard_compact_log ruling 1 and openlog_pack_v1_2 ruling 1 (B6, real-day tool, 'ask:' sources refused).

## The question
B6 block (keeper message 20261210T132855Z_keeper_db90c2): the program check accepts only a ruling path on this real-day tool,
and the reviewer refused a ruling path that pointed at ruling 1 (which is about R0, not these values), saying the exit codes,
the check-line mapping and the covers rule come from DESIGN "Meanings decided". Which source do the six decisions take? And
does ARCHITECTURE 12.2 (test_real_ reads day 20261209, read only) stand?

## Decision
The lab owner defines the six decisions in decisions.toml, with their values as they are now, word for word, and adopts as
their source the DESIGN part of ASK.md written by the lab owner ("# Design: build_fill_step"):
1. order of the children and when the fill is not run: DESIGN "Steps inside the tool" 1a, 1b, 1c (cache first; cache exit 3
   -> waiting, fill not run; cache exit 1 or 2 -> FAILED cache exit n, exit 1; fill only after cache 0; check only after fill 0).
2. exit codes: DESIGN "Meanings decided", row "exit codes": 0 OK and SHORT, 3 WAIT, 4 LATE, 1 FAILED or MISSING.
3. WAIT against LATE: DESIGN step 1d and "Meanings decided", row "LATE": LATE at or after 10:00:00Z of D+1 by --now (default
   the call's UTC time), WAIT before it; nothing else run in that call.
4. the check line to the end word: DESIGN step 1c, "Meanings decided" row "SHORT", and "Never recompute" (the B0 line carried
   word for word; CAUGHT_<D>.tsv never read).
5. covers: DESIGN step 2 and "Meanings decided" row "what makes a union made from the fill": COVERED only with both
   UNION_D_D.tsv and UNION_D_D.from.txt and from.txt's first line equal to R/fill_D/feed; else NOT COVERED with one of the
   three reasons, exit 3; this tool makes no union and writes no from.txt.
6. the real day the test_real_ tests read: day 20261209, read only, from the recorder's sealed day folder; every write to a
   temp test root (ARCHITECTURE 12.2 and answers.toml real_days).

On the reviewer's second point: yes, these values come from DESIGN, and that is the point. The DESIGN is the lab owner's text,
and this ruling (put into ASK.md when filed, so the reviewer sees it) is the lab owner's statement that those DESIGN lines are
the decisions. Ruling 1 alone was the wrong file to cite: it rules R0 examples 2 and 3, not exit codes or covers.

ARCHITECTURE 12.2 stands. Reason, from the lab's own files: this is a real-day tool (the keeper treats it as owner_needed), and
the lab's sibling real-day tools on the same recorder read December days the same way (feed_fill_before_build: test_real_
and V1 on 20261207/20261208, ASK.md rulings 10 and 16; cache_every_coin_zip: 2026-12-08, its ruling 13). The request's
Accepted when names a replay of 9 Dec. R12 is not lifted by this ruling: the tool only reads that day, writes nothing in
sealed/, and no research day after 31 May is read; every other test uses planted roots.

Why the other readings are worse:
- A bare 'ask:' source fails the keeper's real-day check for certain (try 2).
- Ruling 1 as source points at a ruling on another question; the reviewer was right to refuse it (try 1).
- The cmsg alone as each source would be false: the owner's words state the goal (fill before building), not these values; the
  lab owner, who wrote the DESIGN, adopts them here.
- Reading R12 to forbid 20261209 would leave the REAL GATE with no possible day (the recorder holds no day before December)
  and the tool unable to pass, against the owner's rule the tool serves.

## What to do
builder: in decisions.toml set every one of the six decisions' source to exactly
  source = 'ruling: testlab/rulings/build_fill_step_4.md'
That is the file this draft becomes when the flow guard files it (newest is ruling 3). If the flow guard's message names
another number, use that number. Keep every what and value as they are. Then run testlab/k check at B6.
tester: nothing now. At T2, 12.2 stands as ruled here; a test_real_ on 20261209 read only is not an R12 dispute.
No locked test is reopened by this ruling.
