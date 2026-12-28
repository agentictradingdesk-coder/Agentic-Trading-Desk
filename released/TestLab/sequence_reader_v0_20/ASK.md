# Request: sequence_reader_v0_20

## Requester
Lab owner for Sleuth (STRATEGY), 09 Dec 2026 14:25Z. Priority 1. Two of the three reader fixes of
${DATA_DRIVE}/LAB_DATA/SEATS/STRATEGY/READER_ISSUES_20261209.md (issues 1-3) are new number editions; the reader must read them.

## Job
sequence_reader_v0_18 (and v0_19, which runs it) with three sources swapped, nothing else:
1. LEVELS: TODAY_HIGH/LOW and YDAY_HIGH/LOW from numbers/REGFIX_C11_V0_1/<COIN>.parquet (columns C11.S01, C11.S02, C11.S06,
   C11.S07) instead of numbers/REG_<UNIT>. REGFIX's sign: every column is (level - close)/close*100, so a low below the close is
   NEGATIVE; v0_14 line 100 negates S02 and S07 for the old REG: with REGFIX all four use sign +1.
   NaN in REGFIX (previous day not allowed, its "why" column says so) means the level is not known: it is left out, never filled.
   The other REG columns (NAUTILUS.S09, D3.S09, D3.S10) still come from REG_<UNIT>.
2. SWINGS: unchanged (SWINGS_V0_1). The swings fix is still in its checks; it comes in the next reader edition.
3. CONTEXT: numbers/CONTEXT_V0_2/<COIN>/price_picture.parquet instead of CONTEXT_V0_1 (same columns; place at minute t).
The run is a new tool sequence_reader_v0_20 (v0_18's code copied with the swaps) plus the v0_19 wrapper's LEGS3/TEXT3 on top;
v0_18 and v0_19 stay as they are.

## Not its job
No change to words, sizes, chains or any rule of the reader. No change to the number editions.

## Who uses it and for which decision
Sleuth rebuilds the search-day pictures and words from it (45 + 2 minutes) for the strategy cases.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/REGFIX_C11_V0_1/<COIN>.parquet | t, C11.S01, C11.S02, C11.S06, C11.S07, why | % from close | minute END, unix s | guard_v9g ALLOWED_CD |
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/CONTEXT_V0_2/<COIN>/price_picture.parquet | as v0_18 reads CONTEXT_V0_1 | as v0_18 | minute END | guard_v9g ALLOWED_CD |
| everything else v0_18 reads | unchanged | | | |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| coin day HH:MM lo hi | as v0_19 read | - | as v0_19 | HYPE 2026-02-17 01:05 |

## Output
Same tables and columns as v0_19 (LEGS3, TEXT3 and v0_18's tables), with tool name and def hash of v0_20.

## Examples

### Example 1: normal (levels)
- Input: HYPE 2026-02-17 01:05Z
- Expected: YDAY_HIGH level at +0.024% above the close (31.253 against close 31.2455), so ABOVE the price; old reader said below
- Worked by: lab owner from REGFIX_C11_V0_1/HYPE.parquet, 14:15Z; Sleuth's 3-second recount (issue 1)

### Example 2: edge (day edge)
- Input: BTC 2025-10-22 00:00Z row (minute 21 Oct 23:59-24:00)
- Expected: TODAY_HIGH +5.24% (the 21 Oct high), not +0.10%; the row belongs to the previous day (t is a minute END)
- Worked by: Sleuth's REGFIX impact check, REGFIX_IMPACT_20261209.md, Q2 ruled by the lab owner 14:19Z

### Example 3: must refuse / not known
- Input: a search day whose previous day is not allowed
- Expected: no YDAY_HIGH / YDAY_LOW lines at all (not known), never a value from the old REG
- Worked by: REGFIX "why" column; Q1 ruled by the lab owner 14:19Z

### Example 4: context
- Input: Sleuth's issue 3 calls in READER_ISSUES_20261209.md
- Expected: the 1h place at minute t, as context_place_fix passes them (600 of 600 minutes within 1 point of the 3-second recount)
- Worked by: Sleuth, 3-second prices (READER_ISSUES_20261209.md issue 3)

## Accepted when
On Sleuth's examples of issues 1 and 3 the reader's lines match; on 30 random allowed coin-days every line not touched by the two
sources is byte for byte the same as v0_19's.

# Design: sequence_reader_v0_20

## Request
REQUEST.md of the lab owner for Sleuth (STRATEGY), 09 Dec 2026 14:25Z.

## Closest existing tool
sequence_reader_v0_19 (${HOME_DIR}/volat_release/TestLab/sequence_reader_v0_19/current), which runs sequence_reader_v0_18
(${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/sequence_reader_v0_18). It cannot do the job: its sources are fixed in v0_14/v0_15.

## Reuses
| what | absolute path | used for |
|---|---|---|
| reader v0_18 code | ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/sequence_reader_v0_18/src | copied; only two paths and four signs change |
| reader v0_19 wrapper | ${HOME_DIR}/volat_release/TestLab/sequence_reader_v0_19/current/src/sequence_reader_v0_19.py | LEGS3 and TEXT3, run on v0_20's tables |
| day guard | ${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py | every read (open_numbers per allowed coin-day) |
| fixed levels | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/REGFIX_C11_V0_1 | TODAY/YDAY high and low |
| fixed context | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/CONTEXT_V0_2 | place in the range at minute t |

## Steps inside the tool
1. copy v0_18's modules; in v0_14 read LEVELS from REGFIX (all four signs +1), CONTEXT from CONTEXT_V0_2 (SWINGS unchanged) -> same tables as v0_18
2. a NaN level is skipped as v0_18 skips a NaN register value -> no line for a level not known
3. v0_19's LEGS3/TEXT3 on v0_20's tables -> same files as v0_19, tool name and def hash of v0_20

## Generic
- Can vary: any coin of guard_v9g.COINS, any allowed day and minute.
- Proven by: 30 random allowed coin-days, lines not from LEVELS or CONTEXT byte for byte the same as v0_19.

## Never recompute
- REGFIX, CONTEXT_V0_2 and every other number edition: read as stored.

## Rules that apply
R3 R6 R7 R9 R12 R13 R15 R15b.

## Speed budget
Read and write as fast as possible; read the data once; parquet only (rules R15, R15b).
- Reads: as v0_18, each source once per call, only the named columns.
- Kept and reused: nothing new.
- Shared work computed once: as v0_18.
- Writes: as v0_19.
- One unit (one coin, one minute read): as v0_19 (seconds); full: Sleuth's rebuild of search-day pictures, 45 minutes. Limit: no slower than v0_19 by more than 10 percent.

## Meanings decided
| question | decision | source |
|---|---|---|
| sign of REGFIX levels | (level - close)/close*100 for all four; no negation | testlab/tools/yday_high_fix/answers.toml claims; lab owner check 14:18Z |
| previous day not allowed | level not known, left out; old REG never used | lab owner ruling for Sleuth Q1, 09 Dec 14:19Z |
| row t = 00:00:00 | belongs to the previous day (t is a minute END) | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/HOW_TO_READ_THE_MAIN_TABLE.md line 54 |


## Lab owner ruling 1 (2026-12-09T17:05:22Z; testlab/rulings/sequence_reader_v0_20_1.md)
# Ruling on sequence_reader_v0_20, step R0 (lab owner)
Question: R0 cannot read REGFIX_C11_V0_1 and CONTEXT_V0_2, so examples 1, 2 and 4 lack their input rows.

Decision: the input rows, read by the lab owner through guard_v9g.open_numbers at 17:15Z:
- Example 1: REGFIX_C11_V0_1/HYPE.parquet, t = 1771290300 (17 Feb 2026 01:05Z): close 31.2455, yday_high 31.253, yday_low
  29.556, today_high 31.395, today_low 31.077; C11.S06 = +0.024003, C11.S07 = -5.407179, C11.S01 = +0.478469, C11.S02 = -0.539278.
  So the reader's YDAY_HIGH line is +0.024% (above the price), YDAY_LOW -5.41%, TODAY_HIGH +0.48%, TODAY_LOW -0.54%.
- Example 2: REGFIX_C11_V0_1/BTC.parquet, t = 1761091200 (22 Oct 2025 00:00:00Z, the minute 21 Oct 23:59-24:00): close
  108253.75, today_high 113925.7, C11.S01 = +5.239495 (TODAY_HIGH +5.24%), C11.S02 = -0.774708, C11.S06 = +3.12622,
  C11.S07 = -0.809533.
- Example 4: CONTEXT_V0_2/BTC/price_picture.parquet, coin_1h_place at 2 Jan 2026 12:04Z = 17.655321, 12:05Z = 30.890745,
  12:06Z = 26.592630. Sleuth's recount gives 17.6, 30.9 and 28.5. At 12:06Z the edition's 26.59 is the 3-second recount ruled for
  context_place_fix (its ruling 7), within 2.5 points of Sleuth's figure. The reader prints "now at 18% / 31% / 27% of the range".
Tester: K check R0 with these rows.

(This ruling answers the block: R0: pack: examples 1 2 4 need values stored in REGFIX_C11_V0_1 and CONTEXT_V0_2 which R0 cannot read since python is refused. My answers use the recounts in READER_ISSUES_20261209.md issues 1 and 3 and miss 2 of 4, 2 of 3 and 3 of 3 facts. Please give the input rows or tick R0 by the read-back)


## Lab owner ruling 2 (2026-12-09T17:07:08Z; testlab/rulings/sequence_reader_v0_20_2.md)
# Ruling on sequence_reader_v0_20, step B1 (lab owner)
Newest ruling of this tool: sequence_reader_v0_20_1.md.

Question: the R0 read-back holds every value of ruling 1 and still misses facts that only the requester's summary words carry (example 2: "not +0.10%"; example 4: "600 of 600 minutes, within 1 point").

Decision: the fresh reader has every input number and reads them right; the missing facts are the requester's background, not inputs. R0 is passed by this ruling and the hidden answers go into ASK.md as written in the request. Builder: B1.

(This ruling answers the block: R0: keeper: R0 read-back now holds every value of ruling 1 and still misses example 2 by 1 of 3 facts and example 4 by 2 of 3 facts. The hidden answers seem to hold values neither the request nor ruling 1 gives. Please tick R0 by ruling 1 or name the missing facts)


## Lab owner ruling 3 (2026-12-09T17:07:25Z; testlab/rulings/sequence_reader_v0_20_3.md)
# Ruling on sequence_reader_v0_20, step B1 (lab owner)
Newest ruling of this tool: sequence_reader_v0_20_2.md.

Question: after ruling 2 the answers in ASK.md were still hidden.

Decision: the lab owner put the full request back into ASK.md (as the keeper does when R0 passes). Builder: B1 from the full ASK.md.


## Lab owner ruling 4 (2026-12-09T18:35:24Z; testlab/rulings/sequence_reader_v0_20_4.md)
By the night lab owner (labowner), 9 Dec 2026 18:34Z UTC. Source: the owner 8 Dec 2026 06:50Z. Newest ruling read: ruling 3 (testlab/rulings/sequence_reader_v0_20_3.md).

Question (the block at T3, from the keeper, 18:32Z): the outside T3 run passed its 1800 s limit (.keeper/t3_outside.json, 18:30:25Z, hash 011556633a15e9ee). The `runs` fixture of the locked tests/test_sequence_reader_v0_20.py makes 34 v0_20 + 34 v0_19 calls (3 examples, ex3, 30 drawn coin-days), and test_speed_against_v0_19 makes 16 more calls one after another. One real call takes minutes (the 3 parallel calls of `real_runs` took 152 s, .keeper/real_run.log). Raise the limit, or reopen the test so the fixture is cut?

Decision:
- The limit stays. It is the keeper's constant (keeper.py l.1661 T3_LIMIT_OUTSIDE = 1800), not a lab owner's setting, and every T3 rerun would cost the same 30+ minutes.
- The 30 coin-days stay too, but they move to V1. The requester's own words put them under "Accepted when": "on 30 random allowed coin-days every line not touched by the two sources is byte for byte the same as v0_19's". That is an acceptance check on real days. The stamped measure (answers.toml `measure`) already counts "on the ask examples and on 30 random allowed coin-days", and the stamped halves are Oct-Dec 2025 // Jan-Mar 2026. draw_days already draws 15 a half. So V1 is where they belong: "the verdict on real days, both halves", 15 coin-days per half.
- T3 keeps a small seeded sample of the same draw, so every T3 test still runs its check on real calls.

Standard method: the test pyramid (Cohn; Fowler, "TestPyramid"). Fast tests at every commit. The slow acceptance run on production-like data is its own later stage, here V1.

Why the other readings are worse:
- Raising the limit is a keeper change, which I cannot make.
- Dropping the 30 days from everywhere loses the requester's acceptance check.
- Keeping 30 days in T3 cannot fit 1800 s while v0_19, the released tool, takes minutes per call.

Nothing here touches money, live trading, the days or the coins.

What to do:
- tester, T2 (after the reopen, which is queued in reopen_pending.tsv): change only tests/test_sequence_reader_v0_20.py, as follows.
  1. The `runs` fixture draws `draw_days(allowed, 6)`: the same seed, 3 coin-days a half.
  2. test_known_same_as_v0_19_on_30_days asserts `len(runs["days"]) == 6` and loops over `range(len(runs["days"]))`. Every loop that names `range(30)` uses `range(len(runs["days"]))` (l.347, 362, 372, 401). The test names stay.
  3. test_speed_against_v0_19 uses 2 windows, `runs["days"][0]` and `runs["days"][3]` (one per half). Each tool still runs twice in turn, the faster run is kept, and the bound stays 1.10.
  4. No other assert, expected value, test name or fixture changes. `real_runs` stays as it is.
  Then run testlab/k check at T2. The new hash makes the outside runner do a fresh T3 run.
- tester, V1: write the judge as the V1 step text says (judge/recount_real.py, real_first / real_second). For each half, take the 15 coin-days of draw_days(allowed, 30) with SEED 20261209 that fall in that half. Run v0_20 and the released v0_19 (the card's command) on each, and recount the stamped measure. That means one row per check with `ok`: each LEVELS/CONTEXT line equals REGFIX/CONTEXT_V0_2 at minute t, no line where REGFIX is NaN, and every other line and cell is byte for byte the same as v0_19. Use a thread pool so each half fits the judge's 900 s (keeper.py l.956).
- If the T3 planted-fault run later fails because the tests call the tool in a child process, the fix is the one already ruled for v0_19 (draft sequence_reader_v0_19__T2__20261209T054048Z: in-process main under KEEPER_MUTATION).
- builder: nothing.

(This ruling answers the block: T3: keeper: T3 whole test run passed its 1800 s limit. The slow part is the locked T2 runs fixture, 68 tool calls of v0_20 and v0_19 for the 30 asked coin-days, and the speed test, 16 calls. The ask wants 30 days, so the tester cannot cut it without a reopen. Please raise the limit for this tool or reopen the T2 file so the runs fixture is cut)


## Lab owner ruling 5 (2026-12-09T18:52:14Z; testlab/rulings/sequence_reader_v0_20_5.md)
By the night lab owner (labowner), 9 Dec 2026 18:51Z UTC. Source: the owner 8 Dec 2026 06:50Z. Newest ruling read: ruling 4 (testlab/rulings/sequence_reader_v0_20_4.md).

Question (the block at T3, from the tester through the keeper, 18:47Z): T3 fails on two faults in the locked tests/test_sequence_reader_v0_20.py, not in the builder's code. Reopen the file at T2 for those two changes?

1. test_known_example1_in_process (l.234) imports the tool, and so guard_v9g, into the pytest process. From then on the guard refuses the test's own raw reads of the stores: pq.ParquetFile on REGFIX in regfix_rows (l.106), on CONTEXT_V0_2 in place_rows (l.112), and pq.read_schema in the ctx_cols fixture (l.323). 8 tests fail with "RawAllDays: REFUSED: a file of the numbers store or PX_ read without the guard" (.keeper/state.json).
2. test_known_legs_and_pages_byte_equal (l.345-351) compares the LEGS table with all its columns. LEGS has the columns setting and so_far_setting, which are made from the levels. untouched() (l.311) already drops them for the 30-day test. So day2 differs in every row.

Decision: yes, both changes, and only these.
- Point 1: the lab's rule (and the ASK's "Reuses": "day guard ... every read (open_numbers per allowed coin-day)") is that every read of the numbers store goes through guard_v9g. The tester's recount is separate code, but its reads are still reads of the store. The test file already has the way to do it: guard_py (l.76) runs a script in a child process with guard_v9g on its path. Reading through the guard there also works whatever order the tests run in.
- Point 2: the requester's own words in "Accepted when" are "every line not touched by the two sources is byte for byte the same as v0_19's". setting and so_far_setting are made from the LEVELS source, so they are touched. The test file already puts them aside in untouched() and in the 'setting: room ...' words (RX_SETTING). Dropping the two columns in the LEGS compare brings that test into line with the requester and with the rest of the file.

Standard method: test isolation (xUnit Test Patterns, Meszaros: a test must not depend on what another test left in the process). The in-process test changes the process state: it installs the guard's refusal.

Why the other readings are worse:
- Moving or deleting test_known_example1_in_process would lose the card's in-process call, which ruling 4 and the v0_19 ruling keep for the mutation run.
- Reading the stores raw outside the guard breaks the lab's every-read-through-the-guard rule.
- Keeping setting in the LEGS compare asks v0_20 to leave level-made words unchanged, which is against the job (swap the levels).

Nothing here touches money, live trading, the days or the coins.

What to do:
- tester, T2 (after the reopen, which is queued in reopen_pending.tsv): change only tests/test_sequence_reader_v0_20.py, as follows.
  1. regfix_rows, place_rows and the ctx_cols fixture read through guard_py: a child-process script that imports guard_v9g as g and reads the same columns with g.open_numbers (or open_numbers_meta for the column names), for the allowed coin-days of the window only. It prints JSON, and the test builds the same DataFrame (t index, same columns) from it. No raw pq read of REGFIX_C11_V0_1 or CONTEXT_V0_2 stays in the pytest process. Reads of the tool's own output tables in the tmp folders stay as they are.
  2. In test_known_legs_and_pages_byte_equal, the LEGS, LEGS3 and STORY2 compare also drops setting and so_far_setting where they are in the columns, as untouched() l.311 does. The TEXT2/TEXT3 check is unchanged.
  3. No other assert, expected value, test name or fixture changes. Ruling 4's 6 days and 2 speed windows stay.
  Then run testlab/k check at T2. The new hash makes the outside runner do a fresh T3 run.
- builder: nothing.

(This ruling answers the block: T3: keeper: T3 fails on two faults in my locked T2 file, not the builder's. One: after test_known_example1_in_process imports the tool, guard_v9g refuses the raw pq reads of REGFIX and CONTEXT_V0_2 in regfix_rows, place_rows and ctx_cols, so 8 tests fail with RawAllDays REFUSED. Fix: read them through guard_py with g.open_numbers in a child process. Two: test_known_legs_and_pages_byte_equal compares the LEGS column setting, which is made from the levels, so day2 differs in every row. Fix: drop setting and so_far_setting there as untouched already does. Please reopen tests/test_sequence_reader_)
