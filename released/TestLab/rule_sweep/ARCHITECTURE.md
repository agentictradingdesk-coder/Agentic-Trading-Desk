# ARCHITECTURE: rule_sweep V0.1 (builder9, 7 Dec 2026; brought equal to the code at B8 by builder4, 8 Dec 2026)

## 1. Identity
rule_sweep V0.1, testlab/tools/rule_sweep, analysis shelf J11; seat builder9; reviewed by the keeper's review, then the tester; asked (ASK.md line 3). Calls testlab/tools/receipt as a command.

## 2. Purpose and scope
- Answers: for a grid of entry signals and exit shapes (target, stop, time limit), each trade's path and each rule's result after costs (ASK.md line 1).
- Not: re-implement vectorbt, cut the table, pick coins or rules, write text documents (SCOPE.md).
- Users: J11 callers and the tester, through the one command. Done: tester's tests pass at B7 and T3; the hand-worked path matches (research row proof).

## 3. Requirements
| id | the tool must |
|---|---|
| F1 | refuse (exit 2, no tables) a PRICES row on a coin-day outside guard_v9g's list (D8, D9) or on/after 2026-06-01 (D7) |
| F2 | per rule, entries from entry_reading entry_op entry_level (D1); vbt Portfolio.from_signals with tp_stop, sl_stop and a time-limit exit, long and short (D2) |
| F3 | one trades.parquet row per vectorbt trade, answers.toml output_row columns |
| F4 | worst_against, best_for, time_to_target_min, first from minutes entry+1 to exit (D3) |
| F5 | net_after_cost per D5 with cost D4: --round-trip (default 0.0017) for a coin not named, --round-trip-coin COIN=FRACTION for a named one; no coin name in src/ |
| F6 | one rules.parquet row per rule and side: trades, win_rate (D6), net_per_trade; null, never 0, with no trade |
| F7 | one receipt through the receipt tool |
Non-functional: inside the keeper's test time; same output each run (sorted, no wall clock); memory, disk, cores N/A: the ask sets none ("Keep it small", line 13). Constraint: testlab/.venv_analysis, B4 imports only (vectorbt, numpy, pandas, pyarrow, subprocess, argparse, pathlib). Owner laws: wrap the package thinly (line 4); one big table (line 7); nothing from 1 Jun 2026 (line 9).

## 4. Context
PRICES (cut by one_table_v0_1.py through guard_v9g) + RULES + guard list (D8) -> rule_sweep -> trades.parquet, rules.parquet; receipt tool (subprocess) -> receipt parquet.

## 5. Data
| file | in/out | columns | check |
|---|---|---|---|
| --prices | in | coin, t (int64 s), price column, readings, optional cost columns | columns there; every coin-day (D9) in guard list; no t from 2026-06-01 |
| --rules | in | answers.toml columns | entry_reading is a PRICES column; entry_op in (>=, <=); a side column is ignored, both sides run (D2) |
| --guard | in, path of guard_v9g.py (D8) | not opened; its folder is used | required |
| ALLOWED_DAYS.parquet | in, in the folder of --guard (D8) | coin, day | missing or unreadable: exit 2 |
| trades.parquet | out | answers.toml output_row | |
| rules.parquet | out | rule_id, side, trades, win_rate, net_per_trade | |
| receipt | out, by receipt tool | RECEIPT_SCHEMA | |
Time: UTC; a minute ending at t is on the date of t - 1 s (D9). Entries use only their own minute's reading; later minutes are the trade's own path. Empty: target not reached = time_to_target_min null; no trade = trades 0, others null; data ends before exit = first 'open'.

## 6. Design
- One file src/rule_sweep.py. Layers: read_table, read_guard_list (read only); refuse_days, check_rules (no I/O); entries, run_vbt, trade_path, net_after_cost, rule_summary (one definition each); write_tables, write_receipt; main(argv) refuses before any output.
- Flow per coin, rule, side: entries -> vbt.Portfolio.from_signals -> trades.records_readable -> path columns -> rows.
- Re-entry while a trade is open: from_signals' default, no stacking (thin wrapper, line 4).
- Exit codes: 2 bad input or disallowed day (stderr names it, no tables); 3 an output name already taken or the receipt tool failed; 0 done.
- Outputs in --out: trades.parquet, rules.parquet, draft_of_receipt.parquet (the draft handed to the receipt tool), and the receipt the receipt tool writes.
- Sort trades by rule_id, side, coin, entry_t; rules by rule_id, side. One process plus the receipt child, waited on. Extension N/A ("Keep it small").

## 7. Interfaces
The one command, word for word as the card holds it:
testlab/.venv_analysis/bin/python -B testlab/tools/rule_sweep/src/rule_sweep.py --prices PRICES.parquet --rules RULES.parquet --guard GUARD_V9G.py --price-col PRICE_COL --out OUT_DIR [--round-trip FRACTION] [--round-trip-coin COIN=FRACTION ...] [--cost-from-table]

The card's command line in full (answers.toml command):
testlab/.venv_analysis/bin/python -B testlab/tools/rule_sweep/src/rule_sweep.py --prices PRICES.parquet --rules RULES.parquet --guard GUARD_V9G.py --price-col PRICE_COL --out OUT_DIR [--round-trip FRACTION] [--round-trip-coin COIN=FRACTION ...] [--cost-from-table] (ask: "Runs in the analysis env testlab/.venv_analysis (the keeper sets it)", "Generic: any coins, any readings named by the caller". Every file, the guard path, the price column and the costs are arguments, so the tool picks no coin, reading, day or path itself, lab ruling rule_sweep_1. --guard is required: the path of guard_v9g.py, whose folder holds the ALLOWED_DAYS.parquet the guard uses, decisions.toml D8. --round-trip is the round trip of every coin not named, default 0.0017, and --round-trip-coin, given once per coin, sets one coin round trip; the lab real command passes --round-trip-coin HYPE=0.0013, decisions.toml D4. There is no --allowed-days argument. The table is cut beforehand with ONE_PLACE/code/one_table_v0_1.py through guard_v9g, and the receipt tool testlab/tools/receipt is run as its own command through subprocess, never imported, research row lab_tools and B4 imports)

Its arguments: --prices, --rules, --guard (required, D8), --price-col, --out, --round-trip FRACTION (default 0.0017), --round-trip-coin COIN=FRACTION (repeatable; a bad pair is exit 2), --cost-from-table (D4); no --allowed-days (lab ruling rule_sweep_1). The lab's real command passes the guard_v9g.py path of ASK.md line 8 and --round-trip-coin HYPE=0.0013. Outputs as in 5. TOOL.json N/A: the keeper's card holds command and fields.

## 8. Implementation
Python and packages as in testlab/.venv_analysis (keeper-set, line 6); docs/CODING.md, B2 rules and lessons, pyright and ruff clean, run with -B. Nothing copied; receipt run, not imported.

## 9. Where everything is placed
Home: ASK.md SCOPE.md answers.toml decisions.toml ARCHITECTURE.md, src/ (one file: src/rule_sweep.py), tests/ (tester's), judge/recount_real.py (tester's, the V1 judge of ruling rule_sweep_2). Outputs only in --out.

## 10. Settings
N/A: paths, guard path, price column and costs are arguments; no coin name and no machine path in src/ (R7, R13, lab ruling rule_sweep_1).

## 11. Running it on the Mac
N/A: run by callers and the keeper, no job or service.

## 12. Tests
Tester's tests at T2 (not read before B7); hand-worked path with target-first, stop-first and time-limit trades; keeper's type, lint and R scans; mutants at T3; refactor gate N/A (first edition).

## 13. Release and install
N/A: registered by the keeper at B8.

## 14. Operations
The receipt of each run; exit 2 = no tables; missing vectorbt = import error, no tables. Runbook: the command.

## 15. Safety
Inputs only read; writes only in --out; no data from 1 Jun 2026.

## 16. Documents of the tool
SCOPE.md, answers.toml, decisions.toml, ARCHITECTURE.md.

## 17. Decisions
| id | decision | source |
|---|---|---|
| D1 | entry = reading >= or <= level, each its own rule | cmsg_...AwQ78 (owner choice 3) |
| D2 | every rule runs long and short | cmsg_...AwQ78 (owner choice 2) |
| D3 | path minutes entry+1 to exit; time limit entry + time_limit_min | cmsg_...QoSBM |
| D4 | cost by arguments: --round-trip default 0.0017, lab command --round-trip-coin HYPE=0.0013, or table cost (buy 10k + sell 10k, over 10k) | cmsg_...QoSBM, ruling rule_sweep_1 |
| D5 | net = signed sum of one-minute moves entry+1..exit minus cost | cmsg_...QoSBM |
| D6 | win = net_after_cost > 0 | cmsg_...AwQ78 (owner choice 1) |
| D7 | disallowed day: exit 2, no tables | cmsg_...QoSBM |
| D8 | allowed days = ALLOWED_DAYS.parquet in the folder of --guard | cmsg_...QoSBM, ruling rule_sweep_1 |
| D9 | minute ending at t is on day of t - 1 s | cmsg_...QoSBM |

## 18. Words used
trade = one vectorbt trade record; rule = one RULES row; one-minute move = price(t)/price(t-1) - 1; first = target, stop, time_limit or open.

## 19. Risks, open questions, what to revisit
| item | who |
|---|---|
| receipt pass_line text: ask gives none, DRAFT_SCHEMA refuses empty | judge |
| vectorbt not seen by k libs | keeper |
| target and stop in one minute: vectorbt's order decides | judge |
| B5 answers.toml keys rules by rule_id and lists side as input; D2 makes it rule_id and side | tester, judge |
| locked tests still use the old command until TESTLAB's reopen at T2 (ruling rule_sweep_1) | tester |
| guard list has 580 coin-days on 116 days; ask's "116 coin-days" read as those days | judge |

## 20. Release checklist
- [x] every section filled or N/A
- [ ] every requirement has a passing test: the keeper's steps B7 and T3 ticked; their receipts are the keeper's, under receipts/
- [ ] mutants caught at T3: the keeper's T3 record
- [ ] verdict on real days: V1, judge/recount_real.py first and second (ruling rule_sweep_2)
- [ ] registered at B8: written by testlab/k check in the lab's tools index
