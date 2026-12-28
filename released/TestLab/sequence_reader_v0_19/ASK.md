# Request: sequence_reader_v0_19

## Requester
STRATEGY (Sleuth), 2026-12-09 UTC. Owner's words that started it (-12-08T23:54Z):
"and one more thing, once the tool is done you can send it to the test lab so it can be properly tested". TESTLAB asked (9 Dec) that
v0_19 come as its own request, not as an update of sequence_reader_v0_18 (whose modules the lab pinned by sha16; they are unchanged).
v0_19 passes the builder's own proof (14 of 14 lines, CASES/proof_v0_19_run3.log); nobody but the builder has checked it.

## Job
Everything sequence_reader_v0_18 does (request beside this one: ops/strategy/requests/sequence_reader_v0_18/REQUEST.md, all its tables
unchanged), plus, for each price leg of the 30 minutes: which side of the coin's own flow led (buyers, sellers, both, none) and what drove
the leg with both parts added up (the coin's own net push and the other coins' push, each on the leg's side), told in one line whose words
and sums always agree with the numbers the line prints.

## Not its job
- It does not forecast: it describes the same minutes (v0_18 lesson: the push agrees with the same minute's price ~90%, the next 49%).
- It does not decide trades, entries, exits, targets or stops, and does not judge "good" minutes.
- It does not recompute the table's readings: it reads them through guard_v9g and only adds them up.
- It does not read any day outside the 116 allowed coin-days (2025-10-11 to 2026-03-28), metadata included, nor anything from 2026-06-01 on.

## Who uses it and for which decision
STRATEGY, on each flush case: step 1 (the initial picture) and the "why" of each leg and minute, to decide which situations and readings
a case adds to the rules book. The case tools later read LEGS3 instead of measuring by hand.

## Data it reads
Exactly as sequence_reader_v0_18 (its request's "Data it reads" table, through guard_v9g only). v0_19 adds no data source: LEGS3 and
TEXT3 are made from v0_18's LEGS and TEXT2 of the same call.

## Input
Same as v0_18: COIN (BTC, ETH, SOL, HYPE, ZEC), DAY (YYYY-MM-DD UTC), HH:MM (UTC END of minute 0), LO, HI (minutes, usually -5 24).
Call: `${HOME_DIR}/volat_lab/envs/patterns/bin/python -I ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/sequence_reader_v0_19.py read COIN DAY HH:MM LO HI`
(code: sequence_reader_v0_19.py, def hash 70849361c9e0; it imports sequence_reader_v0_18 (def b8c2950bbda8) and its chain, unchanged).

## Output
Written to READER19_DIR (default flush10/SEQREADER_V0_19)/{tag}_{NAME}.parquet, every file with coin, t0, tool, def_hash; and
CASES/SEQREADER_V0_19_{tag}_NOT_CHECKED.txt. All v0_18 tables as v0_18 makes them, and two new tables:

| column | type | unit | meaning |
|---|---|---|---|
| LEGS3 (all LEGS columns, unchanged) | - | - | as v0_18 LEGS |
| LEGS3.dside | int64 | - | the leg's side for the driver: LEGS.side, or the sign of price_costs when side is 0 and abs(price_costs) >= 0.5 costs; else 0 |
| LEGS3.own_side, mkt_side, together | float64 | push size | exact: net_mean x dside, mkt_mean x dside, their sum |
| LEGS3.buy_p, sell_p | float64 | push size | printed: round(buy_mean, 1), round(sell_mean, 1) |
| LEGS3.own_p | float64 | push size | printed: round((buy_p - sell_p) x dside, 1) |
| LEGS3.mkt_p | float64 | push size | printed: round(mkt_mean x dside, 1) |
| LEGS3.tog_p | float64 | push size | printed: round(own_p + mkt_p, 1) |
| LEGS3.driver3 | text | - | from own_p, mkt_p, tog_p: a part >= 1 names it (own / market; both >= 1: own+market or market+own, larger first); else together when tog_p >= 1; against when tog_p <= -1; else weak; flat when dside = 0 |
| LEGS3.against_what | text | - | for against: the parts below 0, most negative first (own / market / own+market / market+own) |
| LEGS3.lead | text | - | from buy_p, sell_p: buyers or sellers when the larger >= 0.5 and >= 2 x the smaller; both when the larger >= 1 and the smaller > half of it; else none |
| TEXT3.kind, line, text | text | - | header and important-minutes lines = TEXT2; one leg line each: price, driver words, lead words, both sides with parts, other coins, book, setting |

Rounding is Python round(x, 1) on float64 (a value stored just under x.x5 rounds down); -0.0 prints as 0.0 / +0.0. The words are made
from the printed numbers only (plan 21.37 correction 3), so every "x + y = z" adds up as printed and no line says "no side led" beside
printed sides that meet the lead rule.

## Examples
Each is a real window of the builder's run (pages in SEQREADER_V0_19/R3/PNG/), with the call, the expected answer and how it was worked.

### Example 1: normal
- Input: ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/SEQREADER_V0_19/R3_W053_SOL_2025-10-15_LEGS3.parquet (window W053) ; call: read SOL 2025-10-15 08:29 -5 24
- Expected: leg 3: side +1, m_start +1, m_end +4, price_costs +3.944, buy_mean 1.0417, sell_mean 0.3750, mkt_mean 0.8750; buy_p 1.0,
  sell_p 0.4, own_p 0.6, mkt_p 0.9, tog_p 1.5; driver3 together (no part >= 1, sum 1.5 >= 1); lead buyers (1.0 >= 0.5 and >= 2 x 0.4).
  TEXT3 line begins "+1..+4 (4 min) UP leg +3.9 costs, range 3.9: driven by the coin's own buyers and the other coins buying together
  (0.6 + 0.9 = 1.5); buyers led 1.0 to 0.4; buyers clear 1.0 (...); sellers small 0.4 (takers 0.4); other coins small buying 0.9".
  The exact own push is 0.667 (would print 0.7); the line prints 1.0 - 0.4 = 0.6 so the sum adds up.
- Worked by: the proof's own typed functions (T1 0 mismatches on 112 windows, S7 0), and the page W053.png: a 4-minute rise of about 4
  costs with blue bars and the other coins buying.

### Example 2: edge (the printed line decides)
- Input: ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/SEQREADER_V0_19/R3_W100_ZEC_2026-03-18_LEGS3.parquet (window W100) ; call: read ZEC 2026-03-18 17:36 -5 24
- Expected: leg 3: side -1, m_start +4, m_end +10, price_costs -6.762, buy_mean 0.2321, sell_mean 1.0714, mkt_mean -0.1429; exact together
  0.982 (under 1) but buy_p 0.2, sell_p 1.1, own_p 0.9, mkt_p 0.1, tog_p 1.0, so driver3 together and lead sellers. TEXT3 line begins
  "+4..+10 (7 min) DOWN leg -6.8 costs, range 6.8: driven by the coin's own sellers and the other coins selling together (0.9 + 0.1 =
  1.0); sellers led 1.1 to 0.2". The builder's first run, deciding on exact means, printed "no clear net push behind it (own and other
  coins add +1.0 on its side)" here: the fault this version removes. Also in this window: leg 0 (minute -5, price +0.43, under 0.5 costs)
  is flat (dside 0, driver3 flat, "no clear direction") and still gets lead words ("buyers led 1.3 to 0.0").
- Worked by: S7 of the proof (0 legs whose words or sums disagree with the printed numbers, of 277), my reading of page W100.png and of
  CASES/SEQREADER_V0_19_R3_W100_ZEC_2026-03-18_NOT_CHECKED.txt.

### Example 3: must refuse
- Input: a day that is not allowed ; call: read ETH 2026-04-15 12:00 -5 24
- Expected: refused by guard_v9g with NotAllowedDay before any read; the refusal text holds no date; the refusal is logged; no parquet and
  no text file is written for that tag (v0_19 reads only through v0_18's calls, which go through the guard).
- Worked by: the rule it breaks: 2026-04-15 is after the last allowed day 2026-03-28 (guard_v9g ALLOWED_CD); the owner's standing rule "never
  open anything outside the 116 allowed days, metadata included". I did not run this call (the guard must refuse it; the tester proves it).

## Accepted when
1. The tester's own tests, written from this page before reading the code, give the three examples' answers exactly.
2. An independent recount (the tester's own code) of LEGS3 from LEGS on 10 windows of the tester's choosing, on coins and days not in the
   examples, gives 0 differences in dside, own_p, mkt_p, tog_p, driver3, against_what and lead; every TEXT3 leg line's words and sums agree
   with its printed numbers (0 disagreements); v0_18's tables of the same calls equal v0_18's own output (0 differences).
3. The tester reads 20 story pages of their own choosing by the S4 types of plan 21.36 (number, side, part, context, missed): at least 17
   of 20 clean (builder: 100 of 100).
4. 100 windows in at most 900 s with 5 workers, cold cache said (builder: 263 s cold).
5. Known weaknesses, NOT failures of this version: (a) the parts after a side are v0_18's words, each part rounded on its own: 115 of 554
   sides (21%) miss their printed total by 0.1 or more (proof autopsy A7); (b) a part >= 1 names that part alone even when the other part
   is large (e.g. "driven by the coin's own sellers" with the other coins at 0.8, said in the same line); (c) 134 of 202 up/down legs are
   "weak": the leg's mean pushes stay under 1 even added up; that is the market, not a fault (big minutes inside the legs carry the why).

Builder's proof pack: proof_sequence_reader_v0_19.py (lines T1-T7, S1-S7, S4m, autopsy A0-A7; modes run, s7 DIR, a6show, legs WID),
CASES/proof_v0_19_run3.log, the 100 pages SEQREADER_V0_19/R3/STORY_PAGES_V0_19.pdf, my reading CASES/story_read_v0_19_VERDICT.tsv (and
the first run's story_read_v0_19_run1_VERDICT.tsv), the measure gate receipt MEASURE_GATE/RECEIPT_G2_C8_70849361c9e0.json (PASS), the
first run kept as SEQREADER_V0_19.run1_035538Z with its S7 count CASES/s7_v0_19_run1_before_fix.log, and the plan
${DATA_DRIVE}/LAB_DATA/ONE_PLACE/plans/PLAN_MINE_ACROSS_CASES_20261208.md sections 21.37 (rules and lines before code, its S6 and (b)
corrections, correction 3 labelled, RESULT).

# Design: sequence_reader_v0_19
Written by the LAB OWNER (TESTLAB seat), 9 Dec 2026 UTC, from STRATEGY's (Sleuth's) REQUEST.md beside this file.

## Request
REQUEST.md of STRATEGY (Sleuth), 2026-12-09 UTC (sent through the coordinator 04:09Z). The owner's words on these tools: the owner
2026-12-08T23:54Z, ("once the tool is done you can send it to the test lab so it
can be properly tested").

## Closest existing tool
The lab tool sequence_reader_v0_18 (${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/sequence_reader_v0_18, in the lab now): it makes
LEGS and TEXT2, from which v0_19's two new tables are made, but it has no LEGS3 or TEXT3. The requester's own
sequence_reader_v0_19.py (${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/sequence_reader_v0_19.py, def hash
70849361c9e0) makes them, but imports v0_18 in-process, writes into the requester's folders and is checked by nobody but its builder.

## Reuses
| what | absolute path | used for |
|---|---|---|
| the lab tool sequence_reader_v0_18 | ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/sequence_reader_v0_18 | run as its own command for the same call; its LEGS and TEXT2 parquet are v0_19's only input; never imported, never copied |
| the requester's v0_19 module | ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/sequence_reader_v0_19.py | the LEGS3 and TEXT3 code (dside, the printed sums, driver3, against_what, lead, the leg line), brought into the home at B7 with its sha16 recorded at B4 |
| guard_v9g | ${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py | the refusal of a day not allowed, through v0_18's command (v0_19 reads no data itself) |
| the builder's stored answers | ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/SEQREADER_V0_19 | the R3 windows' LEGS3 and TEXT3, the "before" of the equality proof (read only) |

## Steps inside the tool
1. Refuse first: COIN not in guard_v9g.COINS, or DAY not allowed, or on or after 2026-06-01 -> exit 2 before any read, nothing written
   (v0_18's command refuses through guard_v9g; v0_19 passes its exit code on and writes nothing).
2. v0_18: run the lab tool sequence_reader_v0_18 as its own command for the same COIN DAY HH:MM LO HI into the run's folder -> its tables.
3. LEGS3: LEGS (one read, named columns) -> every LEGS column unchanged plus dside, own_side, mkt_side, together, buy_p, sell_p, own_p,
   mkt_p, tog_p, driver3, against_what, lead, exactly as the request's Output defines them.
4. TEXT3: TEXT2 and LEGS3 -> the header and important-minutes lines of TEXT2 unchanged, and one leg line each made from the printed
   numbers only.
5. Write: LEGS3 and TEXT3 once each, parquet, into the run's folder, each with coin, t0, tool, def_hash.

## Generic
- Can vary: any coin of guard_v9g.COINS, any allowed day and minute, any LO < 0 <= HI that v0_18 accepts.
- Proven by: 10 windows the tester draws with a fixed seed (every coin at least once, none on an example's coin-day), LEGS3 recounted
  from LEGS by the tester's own code and every TEXT3 leg line checked against its printed numbers; plus all R3 windows equal to the
  builder's stored LEGS3 and TEXT3.

## Never recompute
- v0_18's tables: v0_19 reads LEGS and TEXT2 as the lab tool sequence_reader_v0_18 writes them, and never makes them again.
- The table's readings: v0_19 reads none (request "Data it reads": no data source of its own).
- The builder's stored R3 files: read only, never rewritten.

## Rules that apply
R1 R2 R3 R6 R7 R9 R10 R12 R13 R14 R15 R15b R16, REAL DATA, ALWAYS, and THE TEAM KEEPS MOVING. In words, with no lesson id: iterate on a
slice and prove equality there before one full run; every code change that touches an output is kept only with a cell-by-cell proof
against the builder's stored R3 tables.

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text (rules R15, R15b).
- Reads: LEGS and TEXT2 of the call, once each, named columns; v0_18's own reads are v0_18's.
- Kept and reused: none of its own; v0_18 keeps its baseline cache in the lab's cache folder.
- Shared work computed once: none beyond v0_18's.
- Writes: LEGS3 and TEXT3 once per window, parquet.
- One unit (one window): v0_18's time plus well under 1 s for LEGS3 and TEXT3 (builder: 263 s cold for 100 windows with 5 workers);
  the tester times one window with time.perf_counter. Full lab run (3 examples, 10 recount windows, 10 new page windows, about 23
  windows, 5 workers): about 90 s cold. Limit 300 s. The requester's line 4 (100 windows in at most 900 s) is measured once at V1.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. How v0_19 gets v0_18's tables | It runs the lab tool sequence_reader_v0_18 as its own command and reads its LEGS and TEXT2; it never imports or copies v0_18 or its chain. | request "Data it reads" (LEGS3 and TEXT3 are made from v0_18's LEGS and TEXT2 of the same call); R2 (no private copy) |
| 2. Order | v0_19's B7 waits until sequence_reader_v0_18 has passed all its steps; B1 to B6 may go on before. | meaning 1 (v0_19 runs v0_18's lab command) |
| 3. v0_18's words that v0_19 needs (the word for a push size, the driver phrases) | Kept as named constants in v0_19's own code, with a test that reads them from sequence_reader_v0_18's lab src and finds them equal, so a later change in v0_18 fails v0_19's test and does not drift silently. | request Output (TEXT3 words); R2 |
| 4. What proves the lab tool is the requester's v0_19 | LEGS3 and TEXT3 of every R3 window equal the builder's stored files cell by cell (floats exact, same rows and order) and the text byte-equal. | request Accepted when 2; R9 |
| 5. Rounding and the minus zero | Python round(x, 1) on float64, words from the printed numbers only; -0.0 prints as 0.0 or +0.0, as the request's Output says. | request Output |
| 6. The known weaknesses | (a), (b) and (c) of Accepted when 5 are listed where they show and do not make a page unclean or a test fail; any other fault of the S4 types does. | request Accepted when 3 and 5 |
| 7. Which 20 pages | 10 drawn with a fixed seed from the builder's R3 pages and 10 from the tester's new windows, read before the builder's verdicts. | request Accepted when 3 |
| 8. The independent recount | The tester's own code, from LEGS as the lab tool sequence_reader_v0_18 writes it, recounts dside, own_p, mkt_p, tog_p, driver3, against_what and lead, and an own checker finds 0 leg lines whose words or sums disagree with their printed numbers. | request Accepted when 2 |
| 9. Where it writes | Only into the folder the caller names: READER19_DIR, CASE_OUT_DIR and the folders it gives v0_18's command point there (tests: pytest tmp_path). A test proves a run writes nothing under the requester's folder. | R16; R6 |
| 10. The refusal | v0_18's command refuses through guard_v9g before any read; v0_19 exits 2 and writes no parquet and no text for that tag. | request Example 3; R12 |
| 11. Which Python | ${HOME_DIR}/volat_lab/envs/patterns/bin/python with -I, as the request's Call. | request "Input" (Call) |
| 12. When it may be used | When all steps pass in the lab; a copy into ~/volat_release is a later step of its own. | volat-release skill |


## Lab owner ruling 1 (2026-12-09T04:15:36Z; testlab/rulings/sequence_reader_v0_19_1.md)
By the lab owner (TESTLAB), 9 Dec 2026 04:15Z. Answers the block at R0 (the tester's question: the inputs of examples 1 and 2 are parquet files that cannot be read at R0; their LEGS rows are needed as text). Newest ruling read: none (this is the tool's first ruling). Same path as btc_catch_rate ruling 1 and sequence_reader_v0_18 ruling 1: the values that need code are given here; the reader works the rest from the request's Output.

1. The input rows, read by the lab owner just now with pandas from the builder's stored files in
   ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/SEQREADER_V0_19 (LEGS and TEXT2 as v0_18 writes them, floats to
   6 decimals). No wrapped lines: each table row is one line.

R3_W053_SOL_2025-10-15 leg 3 (LEGS, as v0_18 writes it):
| leg | side | m_start | m_end | m_known | minutes | price_costs | range_costs | buy_mean | sell_mean | net_mean | mkt_mean | buy_word | sell_word | parts_buy | parts_sell | driver | push_n | with_n | against_n | none_n | thin_n |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 1 | 1 | 4 | 1 | 4 | 3.943809 | 3.943809 | 1.041667 | 0.375 | 0.666667 | 0.875 | clear | small | takers 0.4, forced against the flow 0.2, forced 0.2, push 0.2 | takers 0.4 | none | 0 | 0 | 0 | 0 | 3 |
TEXT2 leg line: "+1..+4 (4 min) UP leg +3.9 costs, range 3.9: driven by no unusual push on either side; buyers clear 1.0 (takers 0.4, forced against the flow 0.2, forced 0.2, push 0.2); sellers small 0.4 (takers 0.4); other coins small buying 0.9; book: no takers push to answer; book thin 3 of 4 min (moves run bigger); known at minute +1; 14 min before +1.9; setting: room up 0.8 / down 4.7 costs (location only)."

R3_W100_ZEC_2026-03-18 leg 0 (LEGS, as v0_18 writes it):
| leg | side | m_start | m_end | m_known | minutes | price_costs | range_costs | buy_mean | sell_mean | net_mean | mkt_mean | buy_word | sell_word | parts_buy | parts_sell | driver | push_n | with_n | against_n | none_n | thin_n |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | -5 | -5 | -5 | 1 | 0.428223 | 0.428223 | 1.333333 | 0.0 | 1.333333 | -1.0 | clear | none | takers 1.0, push 0.3 | nobody | flat | 1 | 0 | 0 | 1 | 1 |
TEXT2 leg line: "-5..-5 (1 min) FLAT +0.4 costs, range 0.4: no clear direction; buyers clear 1.3 (takers 1.0, push 0.3); sellers none 0.0 (nobody); other coins clear selling 1.0; book on 1 takers-push minutes: with 0, against 0, none 1; book thin 1 of 1 min (moves run bigger); known at minute -5; 14 min before +1.4; setting: room up 0.1 / down 2.6 costs (location only); macro print FOMC_STMT in 29 min."

R3_W100_ZEC_2026-03-18 leg 3 (LEGS, as v0_18 writes it):
| leg | side | m_start | m_end | m_known | minutes | price_costs | range_costs | buy_mean | sell_mean | net_mean | mkt_mean | buy_word | sell_word | parts_buy | parts_sell | driver | push_n | with_n | against_n | none_n | thin_n |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | -1 | 4 | 10 | 5 | 7 | -6.762221 | 6.762221 | 0.232143 | 1.071429 | -0.839286 | -0.142857 | small | clear | push 0.1, takers 0.1 | takers 0.7, push 0.3, forced against the flow 0.1 | none | 1 | 0 | 0 | 1 | 6 |
TEXT2 leg line: "+4..+10 (7 min) DOWN leg -6.8 costs, range 6.8: driven by no unusual push on either side; buyers small 0.2 (push 0.1, takers 0.1); sellers clear 1.1 (takers 0.7, push 0.3, forced against the flow 0.1); other coins small selling 0.1; book on 1 takers-push minutes: with 0, against 0, none 1; book thin 6 of 7 min (moves run bigger); known at minute +5; 14 min before +0.6; setting: room up 0.5 / down 1.0 costs (location only); macro print FOMC_STMT in 20 min."

2. The word for a push size, from v0_18's chain (sequence_reader_v0_17.py WORDS, used by v0_18 and v0_19): at least 4.0 very strong,
   at least 2.0 strong, at least 1.0 clear, at least 0.05 small, under 0.05 none. v0_19 applies it to the printed number (round(x, 1)).
3. Work LEGS3 and the TEXT3 leg line from these rows and the request's Output: dside, own_side, mkt_side, together, buy_p, sell_p, own_p,
   mkt_p, tog_p, driver3, against_what and lead. Write the numbers as the request writes them (LEGS means to 4 decimals and costs to
   3 in the table line, printed values to 1 decimal); the text line writes the leg's side in capitals (UP, DOWN, FLAT).
4. These rows are the builder's, not yet proven. The tester's own recount at T1/T2 checks them (request Accepted when 2).

(This ruling answers the block: R0: keeper: R0 inputs of examples 1 and 2 are parquet files and the hook refuses any command that could read them. Need their LEGS rows as text or one read-only python command allowed at R0)


## Lab owner ruling 2 (2026-12-09T04:23:07Z; testlab/rulings/sequence_reader_v0_19_2.md)
By the lab owner (TESTLAB), 9 Dec 2026 04:23Z. Answers the block at R0 (the tester's question: the worked LEGS3 values follow the request and ruling 1, yet 4 of 17 facts of example 1 and 2 of 23 of example 2 are missing; which ones). Newest ruling read: sequence_reader_v0_19_1 (ruling 1).

Your LEGS3 values are not wrong. The missing facts are numbers of the requester's WORKING, which the request writes in its Expected
lines next to the results. Write them in your Expected lines too, worked from ruling 1's rows; the values are not given here.
1. Example 1: the exact own push on the leg's side (own_side = net_mean x dside), to 3 decimals, and that value rounded to 1 decimal
   (the request shows why the line prints 1.0 - 0.4 instead of it). Also the lead rule's two thresholds as you check them: the
   larger side against its minimum size, and against the times-the-smaller factor (write the check out with both numbers, as
   "x >= <minimum> and >= <factor> x y").
2. Example 2: leg 0's price move in costs to 2 decimals (the reason it is flat: under 0.5 costs), and leg 3's exact together
   (own_side + mkt_side) to 3 decimals, before printing (the reason the request calls it the edge case).
3. Nothing else is missing. Change no value you already have.

(This ruling answers the block: R0: pack: examples 1 and 2: my worked LEGS3 values follow the request Output and ruling 1 rows exactly but the keeper still finds 4 of 17 and 2 of 23 facts missing after three checks. Which numbers or words of the hidden answers are not in READ_BACK.md)


## Lab owner ruling 3 (2026-12-09T04:23:26Z; testlab/rulings/sequence_reader_v0_19_3.md)
By the night lab owner (labowner), 9 Dec 2026 04:23Z UTC. Source: . Newest ruling read: sequence_reader_v0_19_1 (ruling 1).

Question (the R0 block, keeper message 20261209T041733Z_keeper_c506e5): tester3's LEGS3 values follow the request's Output and ruling 1's
rows, but the keeper still finds 4 of 17 (example 1) and 2 of 23 (example 2) facts missing. Which numbers or words are missing?

Decision: the working is right. Nothing in the request is unclear, and no value changes. The keeper's R0 check (testlab/keeper/keeper.py
l.1928-1941, expected_of) compares the number tokens and the capital words of the '- Expected:' lines as text. It does not read
'- Worked by:'. The six missing tokens are numbers the read-back gives in another rounding, or gives only under 'Worked by':
- Example 1, 4 missing: 0.667 (the read-back writes 0.6667), 0.7 (what the exact own push 0.666667 would print), and 0.5 and 2 (the lead
  rule's constants: the larger >= 0.5 and >= 2 x the smaller; they appear only under 'Worked by').
- Example 2, 2 missing: 0.982 (the exact together 0.982143, which the read-back writes as 0.9821) and 0.43 (leg 0's price_costs 0.428223
  at 2 decimals, which the read-back writes as 0.428).
All six follow from ruling 1's rows and the request's Output, by plain rounding. They show no value that cannot be worked out. Ruling 1
point 3 ("means to 4 decimals and costs to 3") caused the rounding part. It set how the table line is written, not the only form that
counts. This ruling does not change ruling 1. It adds the forms below.
Why the other readings are worse: moving these numbers out of the hidden answers (as in news_watch ruling 2) would drop real facts of the
edge. 0.982 under 1 against the printed 1.0 is the very edge example 2 tests. Asking for a new reader would redo correct work.

What to do:
- tester3 (R0): keep READ_BACK.md as it is and add these phrases to the '- Expected:' lines, not to 'Worked by':
  Example 1: "the exact own push is 0.667 (would print 0.7); the line prints 1.0 - 0.4 = 0.6" and "lead buyers (1.0 >= 0.5 and 1.0 >= 2 x 0.4)".
  Example 2: "exact together 0.982 (under 1) but tog_p 1.0 decides" and "leg 0 price +0.43 costs (under 0.5), so dside 0".
  Then run testlab/k check. A finding that stays after this is a new block. Name the token the keeper still finds missing.
- builder: nothing.


## Lab owner ruling 4 (2026-12-09T05:18:06Z; testlab/rulings/sequence_reader_v0_19_4.md)
By the lab owner (TESTLAB), 9 Dec 2026 05:17Z. Newest ruling read: sequence_reader_v0_19_3 (ruling 3, the R0 answer of the night lab owner; nothing in it bears on T3). Answers the block at T3, which the lab owner had first turned into a timed wait by itself (still failing after 3 rounds on speed alone: test_speed_lab_batch_within_limit, 18 windows took 313 s with 5 workers, limit 300 s).

Facts (read now):
- All three rounds read the same one record: .keeper/t3_outside.json, written 05:09:09Z on code hash 2273769373ebb000; the keeper keeps a record until the code changes, so the builder's rounds could not change it. Every other level passed: 86 tests, 1 failed, every line run, the recount 5 of 5, the real sample 5 of 5.
- That run (about 05:03-05:09Z) shared the machine with Baker's day build, sequence_reader_v0_18's real run (6 workers of about 1 GB each) and a disk scan: load average 26 to 34 on 15 cores (uptime at 05:16-05:17Z: 33.8 over 15 minutes). The miss is 13 s, 4 %; on a machine at twice its cores that is the machine, not the tool.

Decision:
1. No change to the code, the test or the 300 s limit (the test is locked; the design's limit stands).
2. The speed is measured again on a quiet machine: the lab owner moves the record aside (twin name t3_outside.json.pre_TESTLAB_<UTC>_load, never deleted) when the 1-minute load average is under 15, so the keeper's runner runs T3 again on the same code; the tool waits until then (a timed wait, renewed while the machine stays busy).
3. If the quiet run also takes more than 300 s, it is the tool: back to the builder at B7 to make the batch faster (the builder's own 263 s for 100 windows says it can be).

(This ruling answers the block: WAIT UNTIL 2026-12-09T05:47Z: T3: T3: speed measured again on a quiet machine (ruling sequence_reader_v0_19_3): the lab owner moves t3_outside.json aside when the 1-minute load is under 15 (the lab owner turned this block into the wait: T3: still failing after 3 rounds: speed: not passed. FAILED test_speed_lab_batch_within_limit: AssertionError: 18 windows took 313 s with 5 workers
assert 312.7777522909455 <= 300.0))


## Lab owner ruling 5 (2026-12-09T05:31:03Z; testlab/rulings/sequence_reader_v0_19_5.md)
By the lab owner (TESTLAB), 9 Dec 2026 05:31Z. Newest ruling read: sequence_reader_v0_19_4 (ruling 4). Ends the timed wait of ruling 4 (the block it held: T3 speed, 313 s on a loaded machine).

The machine is quiet: 1-minute load 14.74 at 05:30:50Z, under 15 twice in a row 30 s apart (uptime 05:30:54Z: 13.88). As ruling 4 point 2 says, the lab owner moved the record aside: testlab/tools/sequence_reader_v0_19/.keeper/t3_outside.json is now t3_outside.json.pre_TESTLAB_20261209T053103Z_load (kept, not deleted). tester3: run testlab/k check sequence_reader_v0_19; the keeper asks its runner for a new T3 run on the same code (hash 2273769373ebb000). Ruling 4 point 3 stands: a quiet run over 300 s goes back to the builder at B7.

(This ruling answers the block: WAIT UNTIL 2026-12-09T05:48Z: T3: T3: speed measured again on a quiet machine (ruling sequence_reader_v0_19_4): the lab owner moves t3_outside.json aside when the 1-minute load is under 15)


## Lab owner ruling 6 (2026-12-09T05:41:18Z; testlab/rulings/sequence_reader_v0_19_6.md)
By the night lab owner (labowner), 9 Dec 2026 05:40Z UTC. Source: . Newest ruling read: ruling 5 (testlab/rulings/sequence_reader_v0_19_5.md). Ruling 4 point 3 and ruling 5 stand: the speed passed on the quiet run (86 of 86 tests, 100 % lines, 05:36:27Z).

Question (the block at T3, from the keeper): the outside T3 run on hash 2273769373ebb000 passed every test, but mutmut stopped after 3.4 s with rc 1 and every planted fault "not checked". What was the error, and what must change?

What the error is (read from .keeper/t3_outside.json "mut" and testlab/keeper/keeper.py):
- mutmut first makes a clean run in its copy (.keeper/mut_copy/mutants/, src/ rewritten). That clean run failed. The keeper then leaves failing tests out of the copy one by one, at most 5 (keeper.py l.1477-1487: "At most 5; beyond that the run stays failed"). The record names 5 left out: test_known_example1_w053_leg3, test_known_example1_w053_text_line, test_known_example2_w100_leg3_edge, test_known_example2_w100_text_lines, test_known_example2_w100_leg0_flat. A 6th test still failed, so the run stopped with rc 1. A forced rerun on the same hash gives the same result.
- Why they fail: every test that uses the session fixture `batch`, and every refusal test, runs the tool in a child process (run_tool, tests/test_sequence_reader_v0_19.py l.74-84: `PY -I <tool file>`). In the copy the tool file is mutmut's rewritten src/, which does not run in a child process. The keeper says the same of such tests (keeper.py l.1471-1475; same cause as tick_step_lines ruling 7). Over 20 tests use `batch`, so the 5-test allowance can never cover them. A child process also catches no planted fault, even if it ran.
- This is not the code's fault and not a keeper crash. The keeper behaves as written. The tests must run the tool in this process when they run in the planted-fault copy.

Decision: the tool goes back to T2 for one change to tests/test_sequence_reader_v0_19.py (locked; reopen queued in reopen_pending.tsv). The normal run does not change. Only the run in the planted-fault copy changes.
1. When os.environ.get('KEEPER_MUTATION') == '1' (the keeper sets this only in the planted-fault copy, keeper.py l.1440; the keeper's conftest already reads it), run_tool calls the tool in this process: `import sequence_reader_v0_19 as tool` (as test_known_in_process_main_example1 does), `code = tool.main([ 'read', coin, day, hhmm, str(lo), str(hi), '--out', str(out) ])`, with stdout and stderr caught by contextlib.redirect_stdout / redirect_stderr into the same 'out' text. The dict it returns stays the same. Outside mutation, run_tool stays as it is (the contract's command in a child process).
2. Under KEEPER_MUTATION only, the `batch` fixture runs just the three hand-worked windows EX1, EX2 and EDGE, one after another (no thread pool, because the redirect is process-wide). Tests that need the full batch (the recount_* tests, made_legs and the property tests that use it, test_planted_writes_nothing_under_requester) call pytest.skip('normal run only: needs the full batch in a child process') under KEEPER_MUTATION only. test_speed_* and test_real_* are already left out of the copy by the keeper's conftest.
3. Change no assert, no expected value and no test name, and add no test. In the normal run all 86 tests run exactly as now.
4. src/ does not change. test_extra_branches.py, test_real_sample_stores.py and conftest.py do not change.

Why this way: the requester's ask needs the planted faults run at T3 (PROCEDURE_TOOL_V1, T3). mutmut (3.x) can only see a fault in code that runs in the test's own process, so the standard fix is to call the code in-process (tool.main exists, src l.247). The other readings are worse:
- Asking the keeper to leave out more than 5 tests: the faults would then be checked by almost no end-to-end test. The keeper also caps this on purpose.
- Forcing a rerun on the same hash: it is deterministic and fails the same way.
- Running all ~18 windows in process for every fault: about 136 s or more per fault, over the keeper's 2700 s limit for the 60-fault sample.
Nothing here touches money, live trading, the days or the coins.

What to do:
- tester (T2, after the reopen): make items 1-3 in tests/test_sequence_reader_v0_19.py only. Run testlab/k check sequence_reader_v0_19 at T2. The new code hash makes the keeper's runner do a fresh T3 run by itself, so nobody needs to move t3_outside.json. If a test other than the five named above still fails in the copy, write its name and its first error line in your note. Do not make further changes.
- builder: nothing. Expect the T3 survivors (if any) as usual.

(This ruling answers the block: T3: keeper: T3 outside run 05:36:27Z on hash 2273769373ebb000 passed 86 of 86 tests, speed and 100 percent lines, but mutmut stopped after 3.4 s with rc 1 and every mutant not checked. Planted faults never ran, not a tool fault. The check reuses that record while the hash matches. Need the runner's mutmut error read and a forced planted-fault rerun)


## Lab owner ruling 7 (2026-12-09T06:10:58Z; testlab/rulings/sequence_reader_v0_19_7.md)
By the lab owner (TESTLAB), 9 Dec 2026 06:10Z. Newest ruling read: sequence_reader_v0_19_6 (ruling 6, the night lab owner's in-process change for the planted faults). Answers the block at X1 (the fresh agent's trial failed: "22 output parquet ... the card's outputs ['COIN_DAY_HHMM_LEGS.parquet', 'COIN_DAY_HHMM_TEXT2.parquet'] found: -").

Read in full (.keeper/x1_trial_20261209T060833Z.json): the trial worked. The fresh agent ran the documented command (testlab/.venv/bin/python -I src/sequence_reader_v0_19.py read SOL 2025-10-15 08:29 -5 24 --out <trial>/out), exit 0, in 74 s; out/ holds SOL_2025-10-15_0829_LEGS3.parquet and _TEXT3.parquet beside v0_18's tables; it says leg 3 matches example 1 (own_p 0.6, mkt_p 0.9, tog_p 1.5, driver3 together, lead buyers). Code unchanged. The failure was the door's: the card writes its placeholders as capital words (COIN_DAY_HHMM_...), and the door kept a name of capital words only as a literal file name, so it found nothing.

Done: the door is fixed through lab_install (door.py 3d6f5b71d307c4a1 -> f7734df5c3f20509; proof testlab/proofs/DOOR_CAPS_X1_TEST_20261209T061046Z.txt): in an all-capital name the lab's placeholder words (COIN, DAY, DATE, HHMM, YYYYMMDD, MOMENT, HOUR, MINUTE, WINDOW) are wildcards; every other tool's card reads as before (checked on all of testlab/tools). The door runs X1 again by itself.

The agent's two "unclear" points are for the card, not faults: (1) the tool takes no input file, only the call; (2) the documents name the patterns Python, the trial used testlab/.venv's. Neither stops X1. The builder may make the card's input field say "no input file: the call is the input" at B8, without changing code.

(This ruling answers the block: X1: the fresh agent's trial failed: full reply: .keeper/x1_trial_20261209T060833Z.json; 22 output parquet in /var/folders/76/8vnyx_fj3db9p2s5fr3vz5g80000gn/T/fresh_trial_gij_66os/out; the card's outputs ['COIN_DAY_HHMM_LEGS.parquet', 'C)
