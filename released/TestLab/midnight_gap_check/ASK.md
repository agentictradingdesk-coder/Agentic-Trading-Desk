# Request: midnight_gap_check
Written by the REQUESTER (the seat that needs the tool). Fill every section; replace every placeholder. Plain words; real paths only.

## Requester
baker, 2026-12-08 UTC. (quoted in docs/procedures/BAKER_PROCEDURES.md line 7). Passed to me by the keeper (message 20261208T081323Z_keeper_e93bc0); writing a request is my own job (role file step 4), so it needs no yes.

## Job
For a built day D, does D start with a midnight gap (book missing from 00:00Z, or D-1's hour-23 rows received after 00:00Z missing), and is each gap on the known-gaps list or new?

## Not its job
- It does not repair, rebuild, re-seal or refile anything; it does not touch D's state, go marker or lab day.
- It does not list the lab days (${HOME_DIR}/volat_store/lab_days) or read them.
- It does not decide that a new gap is acceptable: a gap not on the known list is written as NEW, for Baker.
- It does not run on a day that is not built (no BUILT_<D>.ok).

## Who uses it and for which decision
The procedure keeper, P3 Q1 (daily 09:30Z once D is built), and Baker's morning duty (the "midnight gaps" fact for each of the last seven days, now "not checked" for every day since 26 Nov: ops/baker/2026-12-08_build.md line 6). Decision: a NEW gap opens a case (P5); a known gap is written as known (NB08); "no gap" becomes a written fact instead of "not checked".

## What exists and why it is not enough (asked by the keeper: run it every day, or what is missing?)
- ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/holes_midnight_v1/known_midnight_gaps_v1.py (27 Nov) was written for the days whose feed day ran WITHOUT D-1's sealed hour 23 (its lines 2-3). It was run once, by hand, for 17, 19-23, 25, 26 Nov (out/ holds those eight days only).
- It should NOT simply be run every day as it is: for a coin with no feed-day 'start' row it falls back to the first row of the live book file (lines 27-34) and writes a 'break' from 00:00 to that row for every coin (lines 59-61). On a normal day that gives 85 small "gaps" that are not gaps. It has no "no gap" answer.
- Missing: (1) a trigger: the feed day's own measure of the book's cold start, the 'start' rows of D's feedbook gap files, says whether D has a gap at all; (2) the known-gaps list as a file the tool can read (today it is only a sentence: HANDOVER_LAYERS_V49.md line 13, "17, 19-23, 25, 26 Nov"); (3) a run every day by the build (nothing calls it: grep of daily_chain_tick_v2.sh finds no call) soon after D is built, because the feed-day job folders are kept only about 12 days (WL/feedday holds jobs 20274032 to 20274333, 26 Nov to 7 Dec, ls 8 Dec).
- Recommendation: one tool run by the build (or by the keeper at P3) every day: count D's 'start' rows; 0 = "no midnight gap" written; more than 0 = run the existing measure (known_midnight_gaps_v1.py with those gap files) and mark each row KNOWN or NEW against the known list.
- testlab/k tools (8 Dec): no tool does this (row_count, receipt, provenance are about study tables). ~/volat_release/INDEX.md: refused to me (outside my read reach), not read; ${HOME_DIR}/volat_release/Daily_Build holds daily_chain, downloads, feed_day, hl_download, roster: none is a midnight check by its name (I did not read inside them).

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/build_day_v1/<D>/LOG.txt | the line "feedday J<n> OK" (the feed-day job number) | - | line time UTC | built days only |
| ${DATA_DRIVE}/judge_scratch/work_LAYERS/feedday/<n>/book0..book3/feedbook_<D>_gaps.tsv | symbol, kind, from_us, to_us, seconds, msgs_dropped | microseconds since 1970 UTC; seconds | from_us/to_us = start/end of the missing book window | D with BUILT_<D>.ok |
| ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built/BUILT_YYYYMMDD.ok | its presence and line 1 | - | - | - |
| /Volumes/SEAGATE8/volat_archive/feed_v2/feed_v2_sealed_day=YYYYMMDD.tar (D-1) (only when start rows exist; as the old tool, lines 39-41) | sealed/day=<D-1>/trade and bookTicker hour=23*.parquet: symbol, recv_wall_ns | nanoseconds since 1970 UTC | receipt time | D-1 of a built D |
| ${DATA_DRIVE}/feed_union_y26/binance-futures/book_snapshot_25_SYM_YYYY-MM-DD.csv.gz (as the old tool, lines 27-34) | 4th field of the first data row (local timestamp) | microseconds | first book row received | D |
| the known-gaps list (a new file the lab owner places; today HANDOVER_LAYERS_V49.md line 13) | day, feed group | - | - | - |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| day | text YYYYMMDD | - | the built day D | 20261206 |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| day | text | - | D |
| feed_group | text | - | book_snapshot_25, quotes, trades, book_ticker, or ALL |
| coin | text | - | symbol, or ALL for a day with no gap |
| from_utc, to_utc | text | ISO UTC | the missing window |
| seconds | float64 | s | length of the window |
| rows_missing | int64 | rows | trades/book_ticker rows of D-1 hour 23 received in D (blank for book) |
| status | text | - | NO_GAP, KNOWN or NEW |
| source | text | - | the file the row came from |

## Examples
Each example: a real file, the exact call, the expected answer, and how the answer was worked.

### Example 1: normal (no gap)
- Input: ${DATA_DRIVE}/judge_scratch/work_LAYERS/feedday/20274312/book0/feedbook_20261206_gaps.tsv (and book1-3); job from ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/build_day_v1/20261206/LOG.txt line 19 "feedday J20274312 OK" ; call: day=20261206
- Expected: one row: day 20261206, feed_group ALL, coin ALL, seconds 0, status NO_GAP; no other row.
- Worked by: grep -c -w start over the four gap files of job 20274312: 0, 0, 0, 0 (Baker, 8 Dec). The same 0 for 28 Nov to
  7 Dec (jobs 20274108 to 20274333). No 'break' row per coin: the mid-day BTCUSDT break in book0 line 2 is not a midnight
  gap and is not this tool's. (Lab owner, 8 Dec: the answer line keeps only the answer; the reasons moved here.)

### Example 2: edge (a known gap, and a gap that is on no list)
- Input A: ${DATA_DRIVE}/judge_scratch/work_LAYERS/feedday/20274032/book0..3/feedbook_20261126_gaps.tsv ; call: day=20261126
- Expected: (A) day 20261126: 85 coins with a start row; 85 book_snapshot_25 rows and 85 quotes rows; BTCUSDT 94.785 s KNOWN; book_ticker BTCUSDT 0.121 s with 24 rows missing, KNOWN; 35 book_ticker rows and 9 trades rows; every row KNOWN.
- Source of A: one more depth row, as an example only: 1000PEPEUSDT 739.543 s KNOWN. The rows equal ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/holes_midnight_v1/out/KNOWN_GAPS_MIDNIGHT_20261126.tsv (lines 32, 33 and 189 for BTCUSDT; 214 rows and a header) plus the status column; its trades and book_ticker rows come from the 25 Nov tar and may be read from that file.
- Input B: ${DATA_DRIVE}/judge_scratch/work_LAYERS/feedday/20274065/book0..3/feedbook_20261127_gaps.tsv ; call: day=20261127
- Expected: (B) day 20261127: 85 coins with a start row; BTCUSDT 630.195 s NEW; ADAUSDT 669.059 s NEW; every row NEW.
- Source of B: why NEW: 27 Nov is not on the known list (V49 line 13 names 17, 19-23, 25, 26 Nov) and has no list in holes_midnight_v1/out.
  The trades/book_ticker rows of 27 Nov are not part of this answer (they need the 26 Nov tar).
- Worked by: grep -w start on those files (Baker, 8 Dec); the 26 Nov values compared by hand with the old tool's own output above.

### Example 3: must refuse
- Input: a day with no marker: ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built/BUILT_20261207.ok did not exist at Baker's 05:30Z read (ops/baker/2026-12-08_build.md line 15) ; call: day=20261207 at that time
- Expected: refused, with the message saying D is not built (no BUILT_20261207.ok), so its midnight gaps are not checked yet. Also refused: any call that would list ${HOME_DIR}/volat_store/lab_days.
- Worked by: P3 runs "once D is built" (BAKER_PROCEDURES.md line 70); the lab days are never listed (line 75).

## Accepted when
On 9 Dec 09:30Z (or the first P3 after the tool is in), the tool gives for each of 28 Nov to 7 Dec one NO_GAP row (they have 0 start rows), for 26 Nov the rows of KNOWN_GAPS_MIDNIGHT_20261126.tsv all KNOWN, and for 27 Nov 85 coins NEW, and Baker's morning check can then write "no midnight gap [file:line]" instead of "not checked". 27 Nov is my own open case: whether it is a gap the owner should mark known is his decision, not the tool's.

## What I could not work out
- Whether the build's tick or the keeper should run it (the tick is a build tool, P7; the keeper is the lab owner's).
- The trades/book_ticker rows of 27 Nov (the 26 Nov tar is on SEAGATE8; I did not open it).
- Why the 27 Nov restarted state LOG.txt has no feedday line (the restart skipped steps); the job 20274065 is named only by its folder holding feedbook_20261127_gaps.tsv.
- A count of start rows and the longest start window in one command was refused to me this run (awk over the 8 files: "requires approval"): the 85 counts come from grep -c, the longest window is not worked.

# Design: midnight_gap_check
Written by the LAB OWNER (TESTLAB seat) from the requester's REQUEST.md, 8 Dec 2026.

## Request
REQUEST.md of baker, 2026-12-08 UTC (ops/baker/requests/midnight_gap_check/REQUEST.md), for its procedure P3 Q1
(docs/procedures/BAKER_PROCEDURES.md). ; 08:25Z:.

## Closest existing tool
${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/holes_midnight_v1/known_midnight_gaps_v1.py
(LAYERS, 27 Nov). It cannot do the job as it is: for a coin with no 'start' row it falls back to the first row of the live
book file (its lines 27-34) and writes a gap for every coin, so a normal day gets 85 false gaps; it has no "no gap" answer,
no known/new status, and nothing runs it. Its two measures (start rows; D-1 hour 23 rows received in D) are right and are
reused as methods, re-written inside the tool (R2: no private copy of a base function; this one is not in testlab/base).
No released tool in ~/volat_release/TestLab (compare, doc_check, open_log, passline_ledger, provenance, receipt, row_count,
speed_check) reads feed-day gap files.

## Reuses
| what | absolute path | used for |
|---|---|---|
| the day's build log | ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/build_day_v1/20261206/LOG.txt | the form of the line "feedday J20274312 OK" that names the feed-day job of a day |
| the built marker | ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built/BUILT_20261206.ok | refuse a day that is not built |
| the feed-day job folders | ${DATA_DRIVE}/judge_scratch/work_LAYERS/feedday | book0 to book3 gap files of the job |
| the day tars of the recorder | /Volumes/SEAGATE8/volat_archive/feed_v2 | D-1's sealed hour 23 (trade, bookTicker), only when D has start rows |
| the old measure, as the method | ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/holes_midnight_v1/known_midnight_gaps_v1.py | lines 23-27 (start rows) and 36-50 (hour 23 rows received in D): the same arithmetic |
| the known-gaps list (new, kept by Baker) | ${HOME_DIR}/dev/AI_Trading_Team/ops/baker/requests/midnight_gap_check/REQUEST.md | the list's source today: V49 line 13 days; the tool reads a parquet list given as an argument (see Meanings) |

## Steps inside the tool
1. Read the marker: no BUILT file for D -> REFUSED "D not built: no BUILT_D.ok; its midnight gaps are not checked yet".
2. Find the feed-day job: the last "feedday J(n) OK" line of D's build LOG.txt; none -> the job folder whose book0 holds
   feedbook_D_gaps.tsv (the 27 Nov restart case, request "What I could not work out"); none -> REFUSED "no feed-day job
   found for D".
3. Read the four gap files once (book0 to book3), columns symbol, kind, from_us, to_us; keep kind == "start".
4. No start row -> one row: day, ALL, ALL, empty window, 0 s, status NO_GAP, source = the four files.
5. Start rows -> per coin two rows (book_snapshot_25 and quotes) with the window [from_us, to_us); then extract only
   sealed/day=D-1/{trade,bookTicker}/hour=23* from D-1's day tar into a scratch folder, read columns symbol, recv_wall_ns,
   and per coin count the rows received at or after D 00:00:00 and the last such receipt (trades, book_ticker rows). Tar
   missing or drive not mounted -> one row per group with status NOT_CHECKED and the reason. The scratch is removed (R16).
6. Status of each row from the known-gaps list: (day, feed_group) or (day, ALL) on it -> KNOWN, else NEW; NO_GAP and
   NOT_CHECKED stay as they are.
7. Write one parquet, then print one line per group (coins, longest window) and the counts of NO_GAP, KNOWN, NEW.

## Generic
- Can vary: any built day D whose feed-day job folder still exists; any coin in its gap files; the known list as an argument;
  the paths of the build notes, the job folders and the tar folder as arguments (R13: none typed in the code).
- Proven by: two days not in the examples (one no-gap day of 28 Nov to 5 Dec other than 6 Dec, and 25 Nov, a known-gap day
  whose old output KNOWN_GAPS_MIDNIGHT_20261125.tsv must be matched row for row on the depth groups), and a planted copy of a
  gap file with one 'start' row added for one coin, which must turn that day into one NEW coin.

## Never recompute
- The book's cold-start window: read the feed day's own 'start' rows (from_us, to_us) as written; never re-measure it from the
  live book files (that fallback is what made the old tool write 85 false gaps).
- The feed-day job number: read from the build's own LOG.txt line, never guessed from folder dates.

## Rules that apply
R1 R3 R4 R5 R6 R7 R9 R10 R11 R12 R13 R14 R15 R15b R16, and the REAL DATA rule (every example on real files). Text inputs
(the build's gap .tsv files and LOG.txt) are read because the build writes them so; everything the tool writes is parquet
(R3), and the known list is parquet.

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text (rules R15, R15b).
- Reads: LOG.txt (one grep of its lines); four gap files of about 100 lines each, columns symbol, kind, from_us, to_us, read
  once; only on a gap day: two streams of one hour from one tar (tar -x with the two member patterns), columns symbol and
  recv_wall_ns, rows filtered recv_wall_ns >= D 00:00 in the read.
- Kept and reused: none: one day is under a second on a no-gap day; days are not re-read (the keeper runs it once a day).
- Shared work computed once: the D 00:00 bound in microseconds and nanoseconds.
- Writes: ops/baker/midnight/MIDNIGHT_D.parquet (or the folder given), written once at the end.
- One unit (one day): no-gap day under 1 s (four small files); gap day: the tar extraction of one hour of two streams,
  measured by the builder at T2 on 26 Nov (the old tool did it by hand). Full run (one day a day): the same. Limit: 300 s, else
  redesign first.

## Meanings decided
| question | decision | source |
|---|---|---|
| Who runs it every day | the procedure keeper, Baker's P3 (daily 09:30Z once D is built), as a released tool; the build's tick is not changed | lab owner; the tick is a build tool (P7), the keeper is the lab's own; the job folders live about 12 days, so it must run daily (request) |
| What makes a midnight gap | a 'start' row in D's feed-day gap files (depth groups), and D-1 hour 23 rows received after D 00:00 (trades, book_ticker), only on a day with start rows | the old tool's two measures; the request's recommendation |
| A coin with no start row on a gap day | no depth row for it (never the live-file fallback) | request, "What exists": the fallback gives false gaps |
| The known-gaps list | a parquet file with columns day (YYYYMMDD), feed_group (or ALL), said (the owner's words and message id), kept by Baker in ops/baker/known_gaps.parquet; seeded with 17, 19-23, 25, 26 Nov, feed_group ALL, said | HANDOVER_LAYERS_V49.md line 13 and the old tool's REASON line; Baker's role (it owns the build's facts) |
| 27 Nov (85 coins, not on the list) | NEW; whether to mark it known is the owner's choice, raised by Baker, never by the tool | request, "Accepted when" |
| The tar not on a mounted drive | NOT_CHECKED rows with the reason, exit code 0; the morning check writes "not checked" | the request ("a day without a file is not checked, never no gap") |
| Where the output goes | ops/baker/midnight/MIDNIGHT_D.parquet, one file per day; a second run of the same day writes a new file only if the content differs | lab owner (R15b: written once) |


## Lab owner ruling 1 (2026-12-08T10:10:29Z; testlab/rulings/midnight_gap_check_1.md)
Answer to the fresh reader's question at R0 (pack: examples 1 and 2), by the lab owner (TESTLAB), 8 Dec 2026.
- Example 1: your working is right (0 start rows in the four 6 Dec gap files of job 20274312 means one NO_GAP row). The
  requester's answer line also held the reasons (a mid-day break's clock time and length); those are not answer facts and
  are now in its "Worked by".
- Example 2 (A), 26 Nov: the answer is counted by feed group (book_snapshot_25, quotes, trades, book_ticker), with the
  seconds of the coins it names and the status. The trades and book_ticker rows need the 25 Nov tar; at R0 read them from
  the old tool's output named in the request (holes_midnight_v1/out/KNOWN_GAPS_MIDNIGHT_20261126.tsv), not from the tar.
- Example 2 (B), 27 Nov: the depth rows only (the trades and book_ticker rows of 27 Nov are not part of the answer).
- Write lengths as seconds (94.785 s), not only as clock times (00:01:34.785): the check compares numbers, and a clock
  time splits into pieces. Times can stay in "Worked by".
- File line numbers are not answer facts.


## Lab owner ruling 2 (2026-12-08T10:31:37Z; testlab/rulings/midnight_gap_check_2.md)
Answer to tester6's block at R0 (8 Dec), from the lab owner (TESTLAB).

1. The fact your answer missed was 1000PEPEUSDT's depth gap (739.543 s): an example coin the requester picked that the
   request never names. That was unfair to ask of a reader, and it is no longer expected. Your answer covers every other fact.
2. Your question on A: no status NOT_CHECKED and no total row count are expected. Every row of A is KNOWN; the counts that
   matter are the coins and rows per feed group, as you wrote them.
3. Nothing else changes: run testlab/k check again with your READ_BACK.md as it is.

(This ruling answers the block: R0: pack: example 2: after ruling 1 my answer still misses 1 of the 14 facts. A per ruling 1 from KNOWN_GAPS_MIDNIGHT_20261126.tsv: depth 85 coins KNOWN PIEVERSE 926.567 s BTC 94.785 s, trades 9 coins 47 rows, book_ticker 35 coins 308 rows, all KNOWN. B depth only: 85 coins NEW BTC 630.195 s 6178 msgs ADA 669.059 s. Which fact is not given by the request, the design and ruling 1. Is a status NOT_CHECKED or a total row count expected for A)


## Lab owner ruling 3 (2026-12-08T11:05:14Z; testlab/rulings/midnight_gap_check_3.md)
Lab owner ruling (TESTLAB seat, the lab owner, 8 Dec 2026 11:05Z). Source: 
(): "we need a lab owner ... the 'abilities', which are builder and tester
seats that follow what keeper says and implement what the requester and the lab owner have defined step by step".

This answers the block: "B6: B6: decisions.toml has 10 meaning decisions, each taken word for word from the lab owner design in ASK.md: Meanings decided, Steps 1-6, Never recompute. The check refuses ask: sources because the tool reads real days, real_days yes, and wants R-number or cmsg. No judge receipt exists before J1, and the only owner messages, Okay lets do all of those and we need to build all of them, decide none of these meanings, so naming them would be a false source. Needs a lab owner ruling: may a real-day tool cite the lab owner design or ruling lines as ask: sources at B6, or which source should the design decisions carry."

The builder is right on both counts: the meanings are the lab owner's design, and the owner's messages AA5rd and TefRD do not
decide them, so naming them alone would be a false source. The source of each meaning is this lab owner ruling, which
adopts as decided every meaning of the design in ASK.md (the "Meanings decided" table, Steps 1-6 and "Never
recompute") and of rulings midnight_gap_check_1 and midnight_gap_check_2, word for word, under the owner's word above.

What to do: in decisions.toml keep each decision as it is and end each source with
  ruling: testlab/rulings/midnight_gap_check_3.md
(for example: source = "ask: | What makes a midnight gap | ... | ruling: testlab/rulings/midnight_gap_check_3.md"). The
keeper accepts a lab owner ruling that cites the owner's message as the source on a real-day tool. Then K check at B6.

(This ruling answers the block: B6: B6: decisions.toml has 10 meaning decisions, each taken word for word from the lab owner design in ASK.md: Meanings decided, Steps 1-6, Never recompute. The check refuses ask: sources because the tool reads real days, real_days yes, and wants R-number or cmsg. No judge receipt exists before J1, and the only owner messages, Okay lets do all of those and we need to build all of them, decide none of these meanings, so naming them would be a false source. Needs a lab owner ruling: may a real)


## Lab owner ruling 4 (2026-12-08T14:50:57Z; testlab/rulings/midnight_gap_check_4.md)
By the lab owner (TESTLAB), 8 Dec 2026 14:50Z UTC (time corrected; first written as 14:55Z by mistake). Answers the J1 block of tester8 (halves for a tool whose real days are
recent only).

The J1 check needs two halves that are not N/A; it does not need the research halves. The research halves are for tools
that read the research stores. This tool is an operations check on the daily build, and the only real days it can read are
the kept built days its stamped real_days names. So: halves = the kept built days of real_days split in two at the middle
day, first half // second half, written with their first and last day each. The V1 verdict runs once on each half
(real_first and real_second name one or more days of that half). No research store and no other day is read.

Do now: write halves that way in answers.toml, then testlab/k check.

(This ruling answers the block: J1: keeper: J1 wants halves Oct-Dec 2025 and Jan-Mar 2026 but this tool reads only built days whose feed-day job folders are kept, 25 Nov to 7 Dec 2026. Those halves hold no input for it. Needs a lab owner ruling on halves for a tool whose real days are recent only)


## Lab owner ruling 5 (2026-12-08T19:46:50Z; testlab/rulings/midnight_gap_check_5.md)
Lab owner ruling (TESTLAB seat, the lab owner, 2026-12-08T19:46Z). Source: 
(): "we need a lab owner ... the 'abilities', which are builder and tester
seats that follow what keeper says and implement what the requester and the lab owner have defined step by step".

This answers the block at J1: "keeper: J1 reviewer wants target_source ask since cmsg AA5rd defines no target per ruling 3
but the program check refuses ask on a real day tool. Needs a lab owner ruling on which target_source this tool takes".

The reviewer is right: the owner's messages AA5rd ("Okay, let's do all of those") and TefRD ("we need to build all of them")
start this tool but do not define its target, so naming them would be a false source; and 'ask' is not enough for a tool
on real days. The target of midnight_gap_check is the lab owner's design in ASK.md (the "Meanings decided" table, Steps 1-6
and "Never recompute"), adopted as decided by ruling 3 (testlab/rulings/midnight_gap_check_3.md) and rulings 1, 2 and 4,
under the owner's word above. The card's claims and measure are that target; the judge stays 'tests' and chance_line N/A.

The keeper now accepts such a ruling as the target's source (keeper.py check_J1, installed 19:46Z through the install gate,
proof testlab/proofs/J1_TARGET_RULING_TEST_20261208T194642Z.txt).

What to do (the J1 reviewer):
  testlab/k set target_source "ruling: testlab/rulings/midnight_gap_check_5.md"
then testlab/k check at J1. Nothing else on the card changes.

(This ruling answers the block: J1: keeper: J1 reviewer wants target_source ask since cmsg AA5rd defines no target per ruling 3 but the program check refuses ask on a real day tool. Needs a lab owner ruling on which target_source this tool takes)


## Lab owner ruling 6 (2026-12-08T19:47:03Z; testlab/rulings/midnight_gap_check_6.md)
By the night lab owner (labowner), 8 Dec 2026 19:46Z UTC. Source: 
().

Question (J1, tester8, raised by the keeper and by maestro 19:45Z): the independent reviewer wants target_source = 'ask',
because cmsg_...AA5rd ("Okay, let's do all of those") only started the request and ruling 3 says it decides none of the
tool's meanings; the keeper refuses 'ask' on a tool on real days (keeper.py l.807-808: "needs the owner's own message that
defines its target"). Which target_source does this tool take?

Decision: target_source stays ''. It is the owner's own message that
defines this tool's target, not only the one that started the request:
- (8 Dec 07:52Z) adopted the list of Baker's procedures he had asked for at 07:46Z
  ("let's list all the protocols it needs to follow first and all the things it needs to do"); it is quoted as the source
  of docs/procedures/BAKER_PROCEDURES.md (line 7).
- That list holds this tool's target in words: P3 Q1 (BAKER_PROCEDURES.md lines 92-93): "the midnight-gap list for D is
  run ... Each gap is either on the known-gaps list or an incident". The tool's target, per built day, a no-gap answer or
  each gap marked KNOWN or NEW, is exactly that. The examples and "Accepted when" of the ask are the worked values of that
  target on real days, not a separate target.
- Ruling 3 is about the meanings (HOW: what makes a gap, the list's form, where the output goes): AA5rd decides none of
  those, and they keep their source "ruling: testlab/rulings/midnight_gap_check_3.md". This ruling is about the target
  (WHAT the tool must tell): AA5rd decides that. The two do not conflict.
Same as before on the same question: ruling btc_catch_rate_4 (8 Dec 15:33Z) kept a cmsg target_source and named the owner
message that states the target, rather than 'ask'.
Why the other readings are worse: 'ask' is refused by the keeper's own rule for real-day tools (the owner's word must stand
behind a target judged on real days) and the lab owner cannot change the keeper; any other cmsg (TefRD "we need to build
all of them") names no target at all.

To the independent reviewer: this ruling is now in ASK.md; target_source AA5rd is backed by BAKER_PROCEDURES.md P3 Q1
(lines 92-93), the procedure that message adopted.

What to do (tester8): keep target_source = '' in answers.toml; if it has
a note, write: " adopted Baker's procedures; P3 Q1 (BAKER_PROCEDURES.md lines 92-93): each midnight gap
of D is on the known-gaps list or an incident; ruling: midnight_gap_check (lab owner, 19:46Z)
(halves as ruling 4, which the reviewer accepted). Then testlab/k check at J1.
