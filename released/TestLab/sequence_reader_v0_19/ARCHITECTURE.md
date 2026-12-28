# ARCHITECTURE: sequence_reader_v0_19 V0.19-lab (builder3, 2026-12-09; status: REGISTERED at B8)

Sources: ASK.md (request, Design, rulings 1-3), SCOPE.md, answers.toml, decisions.toml, B3 rows, B4 imports (pyarrow, pyarrow.parquet, subprocess, sys, os, json, hashlib, math), the requester's sequence_reader_v0_19.py (def hash 70849361c9e0, names only).

## 1. Identity
Tool sequence_reader_v0_19 (testlab/tools/sequence_reader_v0_19), V0.19-lab: the requester's LEGS3/TEXT3 code on top of the lab tool sequence_reader_v0_18 run as a command (Design meanings 1, 4). Area Strategy. Seats: builder3 code, tester3 tests, keeper steps. Asked by STRATEGY 2026-12-09, sent to the lab by the owner. Status: registered at B8. Input: no input file; the call is the input (ruling 7).

## 2. Purpose and scope
For each price leg of a window: which side of the coin's flow led and what drove the leg, parts added up, in one line whose words and sums agree with its printed numbers (ask Job).
Not this: reading stores or making LEGS/TEXT2 (v0_18 through guard_v9g); forecasts or trades; days outside ALLOWED_CD or from 2026-06-01 (refused by v0_18's guard); weaknesses (a)-(c) (ask Accepted when 5); release (Design meaning 12).
Deviation from the ask, stated: the ask's Output names CASES/SEQREADER_V0_19_{tag}_NOT_CHECKED.txt; the lab tool does not write it, because Design meaning 9 and step 5 say write only into the caller's --out, and a tool's output is parquet only.
Users: STRATEGY (one command per case, reads LEGS3, TEXT3); its case tools later (LEGS3).
Done: Examples 1-3 of the ask as in section 12; every R3 window's LEGS3 and TEXT3 equal the stored files; about 23 windows, 5 workers, within 300 s.

## 3. Requirements
| id | must | proof |
|---|---|---|
| F1 | run v0_18's lab command for the same call and --out, never import it | Design meaning 1 |
| F2 | on v0_18 exit non-zero, exit with that code, write nothing | Example 3 |
| F3 | LEGS3 = LEGS columns unchanged plus dside, own_side, mkt_side, together, buy_p, sell_p, own_p, mkt_p, tog_p, driver3, against_what, lead | Examples 1, 2 |
| F4 | TEXT3 header and important lines byte-equal to TEXT2, one leg line per leg | ruling 1 point 3 |
| F5 | each table once, parquet, in OUT_DIR, with coin, t0, tool, def_hash | answers.toml |
| F6 | equal to every R3 window's stored files | Design meaning 4 |
| F7 | nothing under the requester's folder | Design meaning 9 |
| F8 | real runs on the real stores | test_real_ tests |
| N1 | speed: v0_18 plus well under 1 s a window | Design Speed budget |
| N2 | same cells on a re-run | equality test |
| N3 | named columns, one read per table, parquet only | R15, R15b |
Constraints: patterns python with -I (Design meaning 11); B4 imports only; B7 waits for v0_18 to pass (Design meaning 2). Owner laws: fast reads, parquet only; real cases (7 Dec 21:03Z); nothing outside the allowed days.

## 4. Context
guard_v9g, then v0_18 (writes TAG_LEGS, TAG_TEXT2 in OUT_DIR), then v0_19 (writes TAG_LEGS3, TAG_TEXT3 in OUT_DIR), read by STRATEGY.

## 5. Data
Inputs: OUT_DIR/TAG_LEGS.parquet and TAG_TEXT2.parquet from v0_18's run, checked by exit 0 and named columns. Outputs: TAG_LEGS3 (answers.toml output_row) and TAG_TEXT3 (kind, line, text, coin, t0, tool, def_hash) in OUT_DIR.
Time: t0 int64 unix seconds, END of minute 0; m_start, m_end, m_known minutes from minute 0. Day edge (d0, d0+86400] applied by v0_18; v0_19 adds numbers within one leg row only, no look ahead.
Empty: v0_18 refused gives its code, nothing written; dside 0 gives driver3 flat, against_what empty.

## 6. Design
| layer | holds | contract |
|---|---|---|
| L1 entry | main, read subcommand | writes nothing when anything fails |
| L2 runner | run_v018, subprocess, sys.executable -I | never imports v0_18 |
| L3 reader | read_tables, LEGS and TEXT2 once each | named columns, no cast |
| L4 compute | r1, word1, driver3, lead_of, legs3, drv3_text, lead_text, text3 | decisions.toml |
| L5 writer | write_tables | once each, at the end |
Quantities: dside (side, price_costs); own_side, mkt_side, together (net_mean, mkt_mean, dside); buy_p, sell_p, own_p, mkt_p, tog_p (1 decimal); driver3, against_what; lead; push-size word (ruling 1 point 2).
Processes: one per window plus one child for v0_18, waited on. Parallel windows are the caller's.
Exits: guard refusal 2 (v0_18's), other v0_18 failure its code, missing LEGS/TEXT2 column 3, bad arguments 2 (usage), done 0.
Same output: no clock, no random. Extension: a new version through the keeper.

## 7. Interfaces
The card's one command, word for word:
```
${HOME_DIR}/volat_lab/envs/patterns/bin/python -I testlab/tools/sequence_reader_v0_19/src/sequence_reader_v0_19.py read COIN DAY HH:MM LO HI --out OUT_DIR (ask: Input, the Call line, the requester's python run with -I, Design meaning 11). COIN is one of guard_v9g.COINS. DAY is YYYY-MM-DD UTC, the day of minute 0. HH:MM is the END of minute 0, UTC. LO and HI are int64 minutes with LO < 0 <= HI; the ask's -5 24 is the caller's default and is not a literal in the code (Design Generic). The tool first runs the lab tool sequence_reader_v0_18 as its own command (testlab/tools/sequence_reader_v0_18/src/sequence_reader_v0_18.py read COIN DAY HH:MM LO HI --out OUT_DIR, with the same python and -I). It never imports or copies v0_18 or its chain (Design meaning 1 and step 2). It then reads that run's LEGS and TEXT2 and writes LEGS3 and TEXT3 into the same OUT_DIR, the one folder the caller names; nothing is written under the requester's folder (Design meaning 9). If v0_18's command exits non-zero (a guard refusal is exit 2), v0_19 passes that exit code on and writes nothing (Design step 1 and meaning 10)
```
Files others read: LEGS3, TEXT3. TOOL.json: N/A, the keeper registers at B8.

## 8. Implementation
Python from ${HOME_DIR}/volat_lab/envs/patterns, pyarrow 25.0.0. docs/CODING.md, pyright and ruff at level 1. No machine path in src (R13): v0_18 found from the tool's own file, python is sys.executable. The requester's compute is rewritten on pyarrow and plain Python (no numpy, pandas in B4), proven equal on R3 at T3, receipt receipts/receipts.parquet; v0_18 is run, not copied.

## 9. Where everything is placed
Home: ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, src/sequence_reader_v0_19.py (B7), tests/ (tester). Outside: all tables in the caller's OUT_DIR (tests: tmp_path, R16).

## 10. Settings
COIN (guard_v9g.COINS, e.g. SOL), DAY (2025-10-15), HH:MM (08:29), LO HI (-5 24), --out (run folder). All required.

## 11. Running it on the Mac
N/A: no runner job and no service; run as the one command.

## 12. Tests
The tester's at T2 (the builder does not read tests/ before B7). Example 1 SOL 2025-10-15 08:29 leg 3: buy_p 1.0, sell_p 0.4, own_p 0.6, mkt_p 0.9, tog_p 1.5, together, lead buyers. Example 2 ZEC 2026-03-18 17:36 leg 3: together 0.982, tog_p 1.0, together, lead sellers; leg 0 flat. Example 3 ETH 2026-04-15 12:00: exit 2, nothing written. R3 equality, v0_18 word constants checked against v0_18 src, no machine path, mutants at T3, timing with 5 workers.

## 13. Release and install
N/A: B8 registers; a release copy is a later step (Design meaning 12).

## 14. Operations
Watch the exit code and OUT_DIR. Exit 2 with guard text: choose an allowed coin-day. Other code: see v0_18. Over 300 s: profile one window.

## 15. Safety
Reads only v0_18's tables of the same call; writes only OUT_DIR; never the requester's folders, R3 files or raw data.

## 16. Documents of the tool
ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml.

## 17. Decisions
All in decisions.toml (15 entries: runner, dside, exact parts, rounding, driver3, against_what, lead, push-size words, v0_18 constants, TEXT3 lines, R3 equality, refusal, where it writes, window from caller, python). Values come from the ask's Output, Design meanings and ruling 1; the source field carries the owner's cmsg that sent the tool to the lab.

## 18. Words used
leg: a LEGS row of v0_18. dside: the leg's side for the driver. printed number: rounded once to 1 decimal. tag: COIN_DAY_HHMM. R3 window: a stored run in SEQREADER_V0_19.

## 19. Risks, open questions, what to revisit
| item | when | who |
|---|---|---|
| requester's TEXT3 has a leg column beside kind, line, text; follow real_sample | B7 | builder3 |
| leg line reads LEGS before_costs and setting, not in answers.toml input; take from real LEGS schema | B7 | builder3 |
| tool and def_hash differ from R3 files; equality compares the other cells | B7 | builder3, tester3 |
| R3 names R3_W053_SOL_2025-10-15_*, lab tag COIN_DAY_HHMM | T2 | tester3 |
| bad arguments and guard refusal both exit 2, so the code alone does not tell them apart; the usage text does | B7 judge | builder3 |
| memory peak not measured | T3 | tester3 |

## 20. Release checklist
- [ ] every section filled or N/A
- [ ] every R3 window equal
- [ ] every requirement has a passing test
- [ ] speed within N1
- [ ] registered at B8
