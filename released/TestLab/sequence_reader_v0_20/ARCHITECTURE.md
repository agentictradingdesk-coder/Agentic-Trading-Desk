# ARCHITECTURE: sequence_reader_v0_20 V0.20-lab (builder, 2026-12-09; status: registered at B8, equal to the code)

Sources: ASK.md (request, Design, lab owner rulings 1-3), SCOPE.md, answers.toml, decisions.toml, B3 rows, B4 imports (os, sys, json, hashlib, calendar, time, numpy, pandas, pyarrow, pyarrow.parquet, guard_v9g, sequence_reader_v0_19, sequence_reader_v0_18 src).

Command (answers.toml, word for word, in section 7): ${HOME_DIR}/volat_lab/envs/patterns/bin/python -I testlab/tools/sequence_reader_v0_20/src/sequence_reader_v0_20.py read COIN DAY HH:MM LO HI --out OUT_DIR

Files of src/ (all of them):
| file | holds |
|---|---|
| src/sequence_reader_v0_20.py | the whole tool: entry, loader of v0_18 and v0_19 from the lab src, the swapped levels step, def_hash, LEGS3/TEXT3 write |

Defs of src/sequence_reader_v0_20.py:
| def | does |
|---|---|
| Chain | holds the loaded v0_18 and v0_19 modules, once per call |
| find_lab_src | finds testlab/tools/sequence_reader_v0_18/src and _v0_19/src by searching upward from this file and the working folder (no machine path) |
| load | puts those two folders on sys.path and imports sequence_reader_v0_18 (its chain loads guard_v9g) and sequence_reader_v0_19 |
| levels | a copy of v0_14's levels with the swaps: TODAY/YDAY HIGH/LOW from REGFIX_C11_V0_1 C11.S01, S02, S06, S07 with sign +1, NaN gives no row; place columns from CONTEXT_V0_2 price_picture; SWINGS_V0_1 and REG_UNIT (NAUTILUS.S09, D3.S09, D3.S10) as before |
| def_hash_of | v0_20's def_hash from v0_18's DEF_HASH, v0_19's HASH_NOTES and the swap constants |
| parse | argument check: read COIN DAY HH:MM LO HI --out OUT_DIR with LO < 0 <= HI |
| minute_end | t0, the END of minute HH:MM of DAY, int64 unix seconds |
| main | refuses a not allowed coin-day through v0_18's refuse (guard text, exit 2), swaps V14.levels, sets TOOL, DEF_HASH, OUTDIR, runs v0_18's run, then v0_19's legs3_table and text3_table on v0_20's own LEGS and TEXT2, and writes LEGS3 and TEXT3 |

## 1. Identity
Tool sequence_reader_v0_20 (testlab/tools/sequence_reader_v0_20), V0.20-lab: sequence_reader_v0_18's chain imported unchanged from the lab src with its one levels step replaced (two source swaps, SWINGS unchanged), plus v0_19's LEGS3/TEXT3 step on top (ask Job). Area Strategy. Seats: builder code, tester tests, keeper steps. Asked by the lab owner for Sleuth (STRATEGY), 09 Dec 2026 14:25Z, priority 1. Related: guard_v9g (every read), sequence_reader_v0_18 (code copied), sequence_reader_v0_19 (wrapper reused), context_place_fix (made CONTEXT_V0_2), yday_high_fix (proved the REGFIX sign). Status: draft until B8.

## 2. Purpose and scope
For any allowed coin and minute: the reader's tables and page (v0_18's tables, LEGS3, TEXT3) with the levels read from REGFIX_C11_V0_1 and the context place read from CONTEXT_V0_2, so YDAY/TODAY high and low lines and the "now at N% of the range" line are right (ask Job; Examples 1, 2, 4).
Not this: changing words, sizes, chains or rules of the reader (ask Not its job); changing or recomputing a number edition (Never recompute); the swings fix (next edition, ask Job 2); filling a level not known (Example 3); changing v0_18 or v0_19; days outside guard_v9g ALLOWED_CD.
Users: Sleuth (STRATEGY), one command per search-day minute, reads TEXT3 and LEGS3 to rebuild the search-day pictures and words.
Done: Examples 1, 2, 4 give the ruled lines (ruling 1); Example 3 gives no YDAY line; on 30 random allowed coin-days every line not from LEVELS or CONTEXT is byte for byte v0_19's (ask Accepted when); no slower than v0_19 by more than 10 percent (Speed budget).

## 3. Requirements
| id | must | proof |
|---|---|---|
| F1 | TODAY_HIGH, TODAY_LOW, YDAY_HIGH, YDAY_LOW from REGFIX_C11_V0_1 C11.S01, C11.S02, C11.S06, C11.S07, sign +1 for all four | Example 1, ruling 1 |
| F2 | NAUTILUS.S09, D3.S09, D3.S10 still from REG_UNIT | ask Job 1 |
| F3 | a NaN REGFIX level gets no line, never a value from the old REG | Example 3 |
| F4 | a row with t = d0 + 86400 belongs to day d0 (guard edge) | Example 2 |
| F5 | CONTEXT from CONTEXT_V0_2 price_picture, same columns, place at minute t | Example 4 |
| F6 | SWINGS stays SWINGS_V0_1; every other source as v0_18 | ask Job 2 |
| F7 | LEGS3 and TEXT3 made by v0_19's step on v0_20's own LEGS and TEXT2 | Design step 3 |
| F8 | every line not from LEVELS or CONTEXT byte equal to v0_19's | Accepted when |
| F9 | tool = sequence_reader_v0_20 and def_hash of v0_20 in every table | ask Output |
| F10 | refused call: guard text, exit 2, nothing written | answers.toml output_row |
| F11 | real runs on the real stores, day edge covered | test_real_ tests |
| N1 | speed: no slower than v0_19 by more than 10 percent | Speed budget |
| N2 | same cells on a re-run | equality test |
| N3 | named columns, each source read once per call, parquet only | R15, R15b |
Constraints: python ${HOME_DIR}/volat_lab/envs/patterns with -I; B4 imports only. Owner laws: fast reads, parquet only (the owner 8 Dec 06:51Z, 07:00Z); real cases (7 Dec 21:03Z); nothing outside the allowed days.

## 4. Context
guard_v9g reads REGFIX_C11_V0_1, CONTEXT_V0_2, REG_UNIT, SWINGS_V0_1, big table layers, 3-second prices; then v0_20's copied chain writes v0_18's tables (LEGS, STORY2, TEXT2) in OUT_DIR; then v0_19's step writes LEGS3, TEXT3 in OUT_DIR; Sleuth reads them.

## 5. Data
Inputs (read through guard_v9g only, named columns, types as stored, never copied): REGFIX_C11_V0_1/COIN.parquet (t int64 unix s minute END; C11.S01, C11.S02, C11.S06, C11.S07 float64 % from close; why string); CONTEXT_V0_2/COIN/price_picture.parquet (t int64, the price_picture columns v0_18 reads from CONTEXT_V0_1); everything else as v0_18. Exact schema: receipts/real_sample_schema.parquet.
Outputs: COIN_DAY_HHMM_NAME.parquet in OUT_DIR for v0_18's tables, LEGS3 and TEXT3, each once at the end, each with coin, t0, tool, def_hash.
Time: t0 int64 unix seconds, END of minute 0. Day edge (d0, d0+86400], the guard's: a minute ending at 00:00 belongs to the day before. No value after the window's minute is read for a level or a place (as v0_18).
Empty: NaN level gives no line (not known), never 0 and never the old REG; refused call writes nothing.

## 6. Design
| layer | holds | contract |
|---|---|---|
| L1 entry | main, read subcommand, argument check | writes nothing when anything fails |
| L2 readers | v0_18's readers imported unchanged; the levels step (levels in src) reads REGFIX (4 columns) and CONTEXT_V0_2 | through guard_v9g only (V14.numbers_window), named columns, no cast |
| L3 compute | v0_18's chain imported unchanged; level sign +1 for all four REGFIX columns; NaN level skipped as v0_18 skips a NaN register value | decisions.toml |
| L4 wrapper | v0_19's LEGS3/TEXT3 functions on v0_20's LEGS and TEXT2 | same words and sums as v0_19 |
| L5 writer | all tables once each at the end | tool and def_hash of v0_20 |
Quantities: one definition each, all as v0_18 and v0_19; only the level values (REGFIX, sign +1) and the place (CONTEXT_V0_2 coin place columns) change their source.
Processes: one process per call; parallel calls are the caller's.
Exits: guard refusal 2 with NotAllowedDay text, bad arguments 2 (usage), missing column 3, done 0.
Same output: no clock, no random; sort as v0_18. Extension: a new edition through the keeper (the swings fix is the next one).

## 7. Interfaces
The card's one command, word for word:
```
${HOME_DIR}/volat_lab/envs/patterns/bin/python -I testlab/tools/sequence_reader_v0_20/src/sequence_reader_v0_20.py read COIN DAY HH:MM LO HI --out OUT_DIR (ask: Input "as v0_19 read", Output). COIN is one of guard_v9g.COINS, DAY is YYYY-MM-DD UTC (the day of minute 0), HH:MM is the END of minute 0 UTC, and LO and HI are int64 minutes with LO < 0 <= HI, as v0_19. The code is v0_18's src and its chain, copied into src/ with three source swaps and nothing else (ask Job: LEVELS from REGFIX_C11_V0_1 with all four signs +1, CONTEXT from CONTEXT_V0_2, SWINGS unchanged). v0_19's LEGS3/TEXT3 step runs on top of v0_20's own LEGS and TEXT2 in the same OUT_DIR (Design step 3). v0_18 and v0_19 are not changed (ask Job). OUT_DIR is the one folder the caller names, and nothing is written elsewhere. Every read goes through guard_v9g, loaded as v0_18 loads it (Design Reuses)
```
Files others read: every table in OUT_DIR, LEGS3 and TEXT3 first. TOOL.json: N/A, the keeper registers at B8.

## 8. Implementation
Python from ${HOME_DIR}/volat_lab/envs/patterns, pyarrow 25.0.0, numpy and pandas as v0_18 uses them. docs/CODING.md, pyright and ruff at level 1. No machine path in src (R13): the guard is loaded as v0_18 loads it. No copies: src/sequence_reader_v0_20.py finds testlab/tools/sequence_reader_v0_18/src and sequence_reader_v0_19/src by an upward search, imports both, and replaces only V14.levels with its own levels (a copy of v0_14's with the swaps), V18.TOOL, V18.DEF_HASH, V18.OUTDIR and V5.BASEDIR (OUT_DIR/BASE). v0_19's legs3_table and text3_table are called as functions, not run as a command, so one call makes all tables with v0_20's tool name.

## 9. Where everything is placed
Home: ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, src/sequence_reader_v0_20.py (the one src file), tests/ (tester), receipts/ (keeper). Read from the lab, unchanged: testlab/tools/sequence_reader_v0_18/src and its chain, testlab/tools/sequence_reader_v0_19/src. Outside: all tables in the caller's OUT_DIR, plus OUT_DIR/BASE for v0_18's base tables (tests: tmp_path).

## 10. Settings
COIN (guard_v9g.COINS, e.g. HYPE), DAY (2026-02-17), HH:MM (01:05), LO HI (as v0_19), --out (run folder). All required, no defaults in code.

## 11. Running it on the Mac
N/A: no runner job and no service; run as the one command.

## 12. Tests
The tester's at T2 (the builder does not read tests/ before B7). Example 1 HYPE 2026-02-17 01:05: YDAY_HIGH +0.024% above, YDAY_LOW -5.41%, TODAY_HIGH +0.48%, TODAY_LOW -0.54%. Example 2 BTC t 1761091200: TODAY_HIGH +5.24% (day edge). Example 3: previous day not allowed, no YDAY lines. Example 4 BTC 2026-01-02 12:04-12:06: now at 18% / 31% / 27% of the range. Change gate: v0_19 and v0_20 side by side on 30 random allowed coin-days, every other line byte equal. Speed against v0_19.

## 13. Release and install
N/A: B8 registers; a release copy is a later step.

## 14. Operations
Watch the exit code and OUT_DIR. Exit 2 with guard text: choose an allowed coin-day. A level line missing: check the REGFIX why column. Slower than v0_19 by over 10 percent: profile one call.

## 15. Safety
Reads only through guard_v9g; writes only OUT_DIR; never v0_18, v0_19, the number editions or raw data.

## 16. Documents of the tool
ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml.

## 17. Decisions
All in decisions.toml (6 entries: LEVELS source, sign of the REGFIX levels, a level not known, day of a 00:00 row, CONTEXT source, nothing else changes), each sourced to a lab owner ruling of this tool.

## 18. Words used
level: TODAY_HIGH, TODAY_LOW, YDAY_HIGH or YDAY_LOW, in % from the close. not known: NaN in REGFIX, no line. place: the coin's place in the 1h range at minute t, from CONTEXT_V0_2. tag: COIN_DAY_HHMM. leg: a LEGS row.

## 19. Risks, open questions, what to revisit
| item | kind | when | who |
|---|---|---|---|
| v0_18's chain is imported from the lab src, not copied: a change to v0_18 or v0_19's src would change v0_20; both are ticked tools and must not change | risk | release | lab owner |
| Example 4 at 12:06Z: edition 26.59 against Sleuth's 28.5, ruled for the edition (ruling 1) | risk | T2 | tester |
| a lead or driver word that reads a level could change with the sign; only LEVELS and CONTEXT lines may differ | question | still open outside the tester's tests | builder |
| speed: REGFIX is one more file read than v0_18 | risk | still open beyond the tester's speed test | builder |
| memory peak not measured | revisit | still open | tester |

## 20. Release checklist
- [x] every section filled or N/A
- [x] tester's tests pass, the test_real_ tests included: at B7 and T3, receipt receipts/receipts.parquet
- [ ] 30 random coin-days equal to v0_19 outside LEVELS and CONTEXT: still open as a separate run (only the tester's change-gate tests, at T3)
- [ ] speed within N1: still open beyond the tester's speed test
- [x] registered at B8 (testlab/k check writes the tools index row)
