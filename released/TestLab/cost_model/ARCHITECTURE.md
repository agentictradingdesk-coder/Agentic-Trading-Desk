# ARCHITECTURE: cost_model V0.1 (builder2, 2026-12-08; synced to the code at B8 by builder3; rulings cost_model_1, cost_model_2 and cost_model_5)

## 1. Identity
cost_model (testlab/tools/cost_model), V0.1, first edition; test lab analysis shelf (ASK.md line 3, job J12); seat builder2, reviewed by the keeper's review and the tester (T1-T3). Asked by ASK.md, owner's yes. Built to lab owner rulings testlab/rulings/cost_model_1.md and cost_model_2.md. Related: testlab/keeper/make_real_cut.py makes the cuts (through guard_v9g); testlab/tools/receipt is run as its own command.

## 2. Purpose and scope
2.1 Question: "does an edge survive the cost of trading?" (ASK.md line 1): per trade each cost part and the total, one summary row per coin, on request the return after costs.
2.2 Not done here: finding trades, cutting the stores (make_real_cut.py, ruling 1 point 1), running guard_v9g (ruling 1 point 2: never run, no --guard), the receipt format (receipt tool), any impact model, judging trades.
2.3 Users: a member runs the one command (7.1) and reads trades_cost.parquet and coin_summary.parquet.
2.4 Done: every locked test passes; a test_real_* passes on testlab/real_cases/cuts/CUT_SOL_20251014.parquet (ruling 1 point 4) with none failing or skipped.

## 3. Requirements
| id | the tool must |
|---|---|
| F1 | write one row per input trade: fee_pct, book_buy_bp, book_sell_bp, book_pct, fixed_pct, total_pct, total_usd (percent of notional) |
| F2 | read the book lines from the coin's cut row whose minute_t equals the trade minute_t, no other minute (ruling 1 point 6) |
| F3 | taker book row: fee_pct = --taker-fee-pct once, the round-trip taker fee of the row; book_pct = (cost_buy_10k + cost_sell_10k) / 100; no spread added (ruling 2 point 1, ruling 1 points 5 and 6) |
| F4 | taker row with the minute missing or a book line empty: fixed_pct = --fixed-pct (0.17) or the coin's --fixed-pct-coin (lab HYPE=0.13, ruling 5 point 1), once in full, fee and book null, source fixed (owner choice 1, ruling 1 point 6) |
| F5 | maker row (--maker flag 1): 0.015 per leg, fee_pct = 0.030, total_pct = 0.030, book_pct and fixed_pct null, source maker (ruling 2 point 2) |
| F6 | with --horizon N: gross_pct = side x sum of move_1m_pct over minute_t + 60 .. minute_t + 60N, null if any is missing or empty; net_pct per 6.3 (ruling 1 point 5, ruling 2 point 3) |
| F7 | one summary row per coin: n_trades, total_usd, total_net_pct, mean_net_pct, n_net_above_0 (owner choice 2) |
| F8 | refuse any minute_t at or after 1780272000 in a cut or the trades: exit non-zero, message naming the minute, no tables, FAIL receipt (ruling 1 point 2, R12) |
| F9 | write one receipt through the receipt tool; zero trades give both tables with zero rows and their columns |

Non-functional: seconds per coin-day; one core; byte-identical re-run; types as stored (minute_t int64 s, side int8, flags 0/1, never cast). Constraints: testlab/.venv_analysis, pyarrow 25.0.0, no network, inputs only read.

## 4. Context
TRADES.parquet + CUT_*.parquet -> cost_model -> trades_cost.parquet, coin_summary.parquet, receipt (receipt tool run once by subprocess).

## 5. Data
5.1 In: --trades (minute_t int64, coin text, side int8, size_usd float64, optional --maker int8 0/1 column); --cuts one or more cut parquets (coin, minute_t int64, move_1m_pct, cost_buy_10k, cost_sell_10k float64; other columns not read). Columns and stored types checked, never cast.
5.2 Out: trades_cost.parquet = row, minute_t, coin, side, size_usd, leg, source, fee_pct, book_buy_bp, book_sell_bp, book_pct, fixed_pct, total_pct, total_usd (+ gross_pct, net_pct with --horizon); coin_summary.parquet = coin, n_trades, total_usd, total_net_pct, mean_net_pct, n_net_above_0; the receipt per answers.toml.
5.3 Time: minute_t only, int64 unix seconds, minute end (ruling 1 point 3); a trade reads the cut row of exactly its minute_t. The cuts carry guard days (d0, d0+86400], so a minute_t at 00:00 is the day before's last minute and is matched by value, never by date.
5.4 Empty: a part that does not apply is null, never zero; a sum over only nulls is null. Refused run: no tables, receipt FAIL.

## 6. Design
6.1 Layers (the functions of src/cost_model.py): L1 parse_args, coin_pct, fixed_of (argparse, the only place paths enter); L2 type_faults, load_columns (pq.ParquetFile(...).read(columns=...)), file_fp, count_trades; L3 late_minutes; L4 empty, index_cuts, trade_costs, forward_gross, net_of, cost_rows, coin_summary, trades_table; L5 find_lab_tool, write_receipt; L6 run, main. Class Refused carries the exit code.
6.2 main -> parse_args -> run (load_columns -> type_faults -> late_minutes -> cost_rows (index_cuts -> trade_costs -> forward_gross -> net_of) -> trades_table, coin_summary -> pq.write_table) -> write_receipt (find_lab_tool, the receipt tool by subprocess).
6.3 Quantities (percent of notional): taker book row fee_pct = --taker-fee-pct (once per row, the round-trip fee; a per-fill fee f is passed as 2f, ruling 2 point 1), book_pct = (cost_buy_10k + cost_sell_10k) / 100; taker fixed row fixed_pct = --fixed-pct (0.17) or the coin's --fixed-pct-coin (lab: HYPE=0.13; no coin name in code, ruling 5 point 1); maker row fee_pct = 0.030 (0.015 per leg x 2, ruling 2 point 2); total_pct = sum of non-null parts; total_usd = total_pct / 100 x size_usd. net_pct with --net-cost fixed (default) = gross_pct - the coin's fixed round trip (fixed_of); with --net-cost book = gross_pct - total_pct for source book or maker, null for source fixed (ruling 2 point 3). Summary: total_net_pct = sum of net_pct, mean_net_pct = total_net_pct / non-null count, n_net_above_0 = count net_pct > 0 (null, null, 0 without --horizon).
6.4 One process; the receipt child runs once with a time limit; a hang or non-zero exit stops the run.
6.5 Exit 2: column missing or wrong type, bad argument. Exit 3: minute_t from 1780272000, child failure. Exit 0: tables and receipt PASS. Each refusal: FAIL receipt and stderr.
6.6 Column projection; cuts keyed by (coin, minute_t) for an exact match; no cache.
6.7 Input order kept with row; summary sorted by coin; no wall clock in the tables, no random.
6.8 A new part is one column plus one sum.

## 7. Interfaces
7.1 The card's one command, word for word (answers.toml command):
testlab/.venv_analysis/bin/python -B testlab/tools/cost_model/src/cost_model.py --trades TRADES.parquet --cuts CUT_1.parquet [CUT_2.parquet ...] --taker-fee-pct F [--maker COL] [--horizon N [--net-cost fixed|book]] --out OUT_DIR (ruling testlab/rulings/cost_model_1.md point 6: two inputs, the trades --trades and the cuts of those coin-days --cuts, one parquet per coin-day made by testlab/keeper/make_real_cut.py. Point 2: no --guard argument, the tool never runs guard_v9g. Ask line 1: taker fee plus the book lines, or the measured fixed round trip, maker legs at 0.015 percent. The ask gives no taker fee number, so the caller gives it, in percent of notional, for the whole trade row. --maker names an optional 0/1 flag column of the trades. Ask line 10 to 12 and ruling point 5: --horizon N asks for the return after costs, --net-cost book when the caller asks for the cut own cost lines, fixed by default)
The code also takes [--fixed-pct PCT] (default 0.17) and [--fixed-pct-coin COIN=PCT ...] (ruling cost_model_5 point 1: no coin name in code; the lab passes --fixed-pct-coin HYPE=0.13). Exit 0/2/3.
7.2 The two tables and the receipt; a column change is a new version.
7.3 N/A: the command is in answers.toml and the keeper's card.

## 8. Implementation
8.1 testlab/.venv_analysis Python; pyarrow 25.0.0 (Apache-2.0).
8.2 docs/CODING.md, B2 rules and lessons: -B, pyright and ruff clean, pc.call_function, no helper named read_table.
8.3 N/A: the receipt tool is run by path, never copied.

## 9. Where everything is placed
testlab/tools/cost_model/: ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, src/, tests/, receipts/.
Files of src/: src/cost_model.py (the one file; every function is named in 6.1). Run outputs in the caller's OUT_DIR. Caches, jobs: N/A, none.

## 10. Settings
Required: --trades, --cuts, --taker-fee-pct (no default: the ask gives no number), --out. Optional: --maker, --horizon, --net-cost (fixed or book, default fixed), --fixed-pct (default 0.17), --fixed-pct-coin COIN=PCT (repeatable; ruling 5 point 1). Unknown arguments refused.

## 11. Running it on the Mac
N/A: one command, no runner job or service.

## 12. Tests
12.1 The tester's at T2, tables copying receipts/real_sample_schema.parquet.
12.2 Hand table: a taker book row, a fixed row (HYPE and not), a maker row at 0.030, a trade whose minute is missing (fixed); parts sum to total; --net-cost book takes off total_pct; summary sums equal rows.
12.3 Guards: test_real_* on the four cuts of ruling 1 point 4; the 1 Jun 2026 refusal; pyright clean; byte-identical re-run; mutants at T3.
12.4 N/A: first edition. 12.5 The keeper's run times.

## 13. Release and install
N/A: registered at B8 by the keeper.

## 14. Operations
Watch the receipt (result, n_cases, n_fail). Failures: missing column exit 2; minute from 1 Jun 2026 exit 3; child hang exit 3. A re-run uses a new OUT_DIR.

## 15. Safety
Inputs only read; deletes only the run's own partial files; no secrets; nothing from 1 Jun 2026 on.

## 16. Documents of the tool
ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml.

## 17. Decisions
All in decisions.toml with their sources: ruling 1 (input is a cut, the guard, the time column, which book lines, no spread added, no size scaling, book not known), owner choices (fixed once in full, summary columns), ruling 2 (taker fee once per row as the round-trip fee, maker 0.015 per leg = 0.030, net with --net-cost book minus total_pct), and the ask (receipt rule, row order).

## 18. Words used
trade: one row, a round trip of two legs (owner choice 1). own minute: the cut row with the trade's minute_t. book known: that row exists with both lines non-null. percent: cost / notional x 100. guard day: (d0, d0+86400].

## 19. Risks, open questions, what to revisit
- ruling 2 reopened the tests at T2 for maker 0.030 and net minus total_pct; the code follows ruling 2 and passed T3 (receipt receipts/receipts.parquet)
- the 10k book line is used as stored for any size, so large trades are under-priced; the row carries size_usd (ruling 1 point 6)

## 20. Release checklist
- [x] every section filled or N/A
- [x] every requirement tested; guards pass; mutants caught (proven at T3, receipt receipts/receipts.parquet)
- [x] test_real_ tests pass (proven at T3, receipt receipts/receipts.parquet)
- [x] docs up to date with the code (src/cost_model.py, rulings 1, 2 and 5); registered at B8 by testlab/k check
