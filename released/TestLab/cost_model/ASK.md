Build the cost model. Question: does an edge survive the cost of trading? Per trade: taker fee plus half the spread plus impact read from the table's own book lines (cost to buy / sell $10k at that minute), or the measured fixed round trip (0.17%, HYPE 0.13%) when the book is not known; maker legs at 0.015%. Input: a table of trades (time, coin, side, size). Output: one row per trade with each part of the cost and the total, and one summary row per coin.
Package: none (in-house).
Analysis shelf (source: ~/volat_lab/BOOK/research/
PROBLEM_SOLVER_20261207/reports/analysis_lab.md, section 2 job J12 and section 5). Wrap the package thinly: never
re-implement what it already does; the wrapper maps the lab's table to the package and the package's answer back to
parquet. Runs in the analysis env testlab/.venv_analysis (the keeper sets it). Input: a parquet table cut from the one big
table (everything stays in one big table; read with ONE_PLACE/code/one_table_v0_1.py) through guard_v9g
(${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py):
only the 116 allowed coin-days Oct 2025 - Mar 2026, look-back and look-forward included; nothing from 1 Jun 2026 on; a
disallowed day stops the run with an error. Generic: any coins, any readings named by the caller. Where a return after
costs is needed, it is worked out on read: the sum of the next minutes' one-minute moves minus the cost (measured round
trip 0.17%, HYPE 0.13%; or the table's own per-minute "cost to buy / sell $10k" when the caller asks). Output in parquet,
plus one receipt in the lab's shape (testlab/tools/receipt). Keep it small.


Owner's yes for this tool (thread message; his word to TESTLAB's question):. A design decision taken from this ask's words or the standard method it names may cite as its source. A choice the ask does not cover still needs a judge receipt or a new owner word.


## Owner choices, 7 Dec 2026 22:26Z
 (message): "do not wait on me I need to go to sleep. Build all the tools. I want them done when I wake up in the morning". He had been asked these choices at 21:17Z-21:58Z with the keeper's recommendations; his word is to go ahead on them. Source for these decisions:.
1. The fixed 0.17% (HYPE 0.13%) is a round trip: each trade row is charged it once in full. Half per leg times two legs is the same figure, so B5's answers.toml wording agrees. 2. The coin summary holds the number of trades, the total net, the mean net and the count of trades net above 0.


## Lab owner ruling 1 (2026-12-08T06:57:31Z; testlab/rulings/cost_model_1.md)
By the lab owner (TESTLAB seat), 8 Dec 2026 07:30Z. Source: : the lab owner defines, the builder and tester implement. This answers the T2 block (how the guard is called, which real store, which time type).

1. THE INPUT IS A CUT, NOT THE BIG TABLE. The big table (ONE_PLACE/TABLE) holds word lines; the numbers live in ONE_PLACE/numbers. The tool reads cut files the caller names: one parquet per coin-day, one row per minute, made by testlab/keeper/make_real_cut.py through guard_v9g. The cut maker is the only reader of the stores: it refuses a coin-day outside guard_v9g.ALLOWED_CD and anything on or after 1 Jun 2026. Cut columns: coin (text); t (UTC timestamp, minute end, for people); minute_t (int64 unix seconds, the minute END, as in the big table); move_1m_pct (float64, 100 x one-minute log price change; first minute empty); <store>.<reading> (float64, the one-minute .v1 values of dim7_book, dim4_volume, dim5_positions, dim6_forced, price_words, as stored); cost_buy_10k and cost_sell_10k (float64, Binance cost to buy / sell 10,000 dollars, in basis points as stored; check: SOL 14 Oct 2025 median 0.25 bp, half of SOL's one-step spread).
2. THE GUARD. The tool never runs guard_v9g.py as a command and has no --guard argument. A planted-guard test becomes: a cut holding a minute_t at or after 1780272000 (1 Jun 2026 00:00Z) is refused with a nonzero exit and a message naming the minute (a second lock; rule R12).
3. TIME. Every time column the tool reads or writes is minute_t, int64 unix seconds, minute end. A UTC timestamp may be carried beside it for people, never instead of it.
4. REAL SAMPLE. real_sample = ${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/cuts/CUT_SOL_20251014.parquet. The generic test also runs on ${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/cuts/CUT_BTC_20251125.parquet, ${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/cuts/CUT_ETH_20260309.parquet and ${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/cuts/CUT_HYPE_20260101.parquet. test_real_* read them as they are.
5. RETURN AFTER COSTS, when a tool needs it: the sum of the next minutes' move_1m_pct minus the cost: the measured round trip 0.17% (HYPE 0.13%) charged once per trade, or on the caller's request (cost_buy_10k + cost_sell_10k) / 100 in percent. These lines already hold the half spread: never add it again (LEARNINGS.md line 82).
What to do: the builder rewrites the contract (B5) to this input, sets real_sample, and records each point in decisions.toml with source "ruling: testlab/rulings/<tool>_<n>.md"; the later steps follow.
6. COST_MODEL. Two inputs: the trades (--trades parquet: minute_t int64 minute end of the entry, coin text, side int8 1 buy / -1 sell, size_usd float64) and the cuts of those coin-days (--cuts). The book cost of a trade is read from its coin's cut at its minute_t: cost_buy_10k for a buy, cost_sell_10k for a sell (and the opposite line for the exit), in basis points as stored. A minute with an empty book line uses the measured round trip (0.17%, HYPE 0.13%) and the row says so. The 10,000-dollar line is used as stored for any size, never stretched; the row carries size_usd so a reader sees it. No contract BOOK.parquet: it is no lab store.


## Lab owner ruling 2 (2026-12-08T10:55:15Z; testlab/rulings/cost_model_2.md)
By the night lab owner (labowner), 8 Dec 2026 10:52Z UTC. Source: .

Question (the T2 block, receipts row 42): the independent reviewer finds three meanings that the locked tests take from the contract, and no source for them. (1) Does a round trip priced from the book pay the taker fee once or on both legs? (2) Is the maker 0.015% charged per leg or for the whole trade, and does a maker trade also pay the book lines? (3) With --net-cost book, should net_pct also take off the taker fee?

The frame for all three: one trade row is a round trip, meaning two legs. Ruling 1 point 6 already prices the book on both legs: the entry line plus the opposite line for the exit. Every cost on a row is therefore the cost of both legs.

Decision:
1. TAKER FEE: charged once per row, and the number is the fee for both legs. --taker-fee-pct is the taker fee of the whole round trip, in percent of notional. The contract already says this (answers.toml command: "for the whole trade row"; decisions.toml "the taker fee": "added once to each taker trade with a known book"). A caller who has a fee per fill f passes 2f. For example, Hyperliquid's base taker fee is 0.045% per fill, so the caller passes 0.09. The tool sets no fee number of its own. No change to the formula: total_pct = fee_pct + book_pct on a book row.
   Source: the standard method. An exchange charges its fee on the notional of each fill, and a round trip is two fills (Hyperliquid fee schedule: maker 0.015%, taker 0.045% per fill at the base tier). Owner choice 1 also says one row = two legs.
   Why the other reading is worse: if the argument were read as a fee per fill and charged twice, the contract's own words ("for the whole trade row") would have to change and the locked tests would be reopened, and the figures would come out the same.
2. MAKER: 0.015% per leg, so a maker row (both legs maker) has fee_pct = 0.030 and total_pct = 0.030. It pays no book lines and no fixed round trip. book_pct and fixed_pct stay null, and source stays "maker".
   Source: the requester's words, ask line 1: "maker legs at 0.015%". "Legs" means per leg, and a row is two legs (owner choice 1). This is also the standard maker/taker definition: a maker order rests in the book and fills at its own price. It does not cross the spread or walk the book, and cost_buy_10k / cost_sell_10k measure exactly that crossing. The measured 0.17% / 0.13% round trip is a taker measurement.
   Why the other reading is worse: 0.015 for the whole row would charge one leg's fee for two legs. Every other part of a row is priced for both legs, so the maker would be the only part priced for one.
3. NET WITH --net-cost book: net_pct = gross_pct minus the row's own total_pct when the row's source is book (taker fee + book lines) or maker (0.030). It is null when the row's source is fixed, because the book the caller asked for is not known (as now). --net-cost fixed does not change: gross_pct minus 0.17 (HYPE 0.13).
   Source: the requester's words, ask line 1: "does an edge survive the cost of trading? Per trade: taker fee plus ... the table's own book lines". For this tool, "the cost" in ruling 1 point 5 is the cost the tool prices, and the table's book lines are part of it. Ruling 1 point 5 still holds as written for tools that price no fee. cost_model is the one tool where the ask names a fee as part of the cost.
   Why the other reading is worse: gross minus book_pct alone would print an "after cost" return that leaves out a fee the same row charges in total_pct. The book net would then not compare with the fixed net, whose 0.17% already holds the fees. It would also take book lines off a maker row, which point 2 says pays none.
Nothing here changes the owner's goal. The numbers are the ask's own (0.015 per leg, 0.17 / 0.13). Only how they add up on a row changes.

What to do:
- builder (B5): update decisions.toml. In "a maker leg", the maker row costs 0.015 percent per leg, fee_pct 0.030 for its two legs, no book lines, no fixed. In "the taker fee", --taker-fee-pct is the round-trip taker fee of the row, once per row, and a per-fill fee f is passed as 2f. In "the return after costs", with --net-cost book, net_pct = gross_pct minus the row's total_pct for source book or maker, and null for source fixed. Give all three the source "ruling: testlab/rulings/cost_model_2.md". Make answers.toml output_row and claims match (the maker claim: fee_pct 0.030; the net claim: minus total_pct with --net-cost book). The command and the input do not change. Then B6 (ARCHITECTURE.md: the same three lines) and J1 as the keeper asks.
- tester (T2): in tests/test_cost_model.py, set MAKER to 0.030 for a maker row (0.015 per leg x 2). The known maker trade then costs 0.030% = 1.2 dollars on 4000, where it now costs 0.6. In recount(), with net_cost "book", take off total (fee + book, or the maker 0.030) instead of book_pct, and keep null for source fixed. Every test name stays. Point 1 needs no test change: FEE stays a test value of the whole round-trip fee. The file is locked. The lab owner has asked the TESTLAB seat (ops/labowner/20261208T105245Z_for_testlab.md) to run `k _reopen tests/test_cost_model.py "labowner ruling cost_model__B5__20261208T105245Z"` when the tool reaches T2. Do not edit the file before that reopen.
- builder (B7): the code follows the contract. Then run k check.

(This ruling answers the block: T2: T2: the reviewer disagrees on three meanings the locked tests follow from the contract but no ruling gives. 1 does a book priced round trip pay the taker fee once or on both legs. 2 is the maker 0.015 percent per leg or for the whole trade, and does a maker trade also pay book lines. 3 with --net-cost book should net_pct also take off the taker fee. Each changes every total. Needs a lab owner ruling 2 for cost_model, then a keeper dispute to change only the tests it touches.)


## Lab owner ruling 3 (2026-12-08T11:33:39Z; testlab/rulings/cost_model_3.md)
By the lab owner (TESTLAB seat), 8 Dec 2026 11:34Z. Source: .

This answers the T2 block (T2 waits on the TESTLAB seat to run k _reopen of tests/test_cost_model.py). That reopen already ran at 11:25:15Z (the flow guard, on the lab owner's queue): tests/test_cost_model.py is no longer locked. Tester: edit it now as ruling cost_model_2 says, add any new tests in a new tests/test_<name>.py (they must fail on the code as it is), then testlab/k check. From now on, a reopen named in a ruling runs by itself when the tool reaches T2: check testlab/k status before blocking on one.

(This ruling answers the block: T2: T2 waits on the TESTLAB seat to run k _reopen of tests/test_cost_model.py as lab owner ruling cost_model_2 asks. The ruling says do not edit the locked file before that reopen)


## Lab owner ruling 4 (2026-12-08T13:55:58Z; testlab/rulings/cost_model_4.md)
Ruling on cost_model, by TESTLAB, 8 Dec 2026. It answers builder2's B7 block (two points).

Point 1, the coin name HYPE in src (rule R7). R7 stands: no coin name in the code. The per-coin measured round trips are data,
not code: put them in a settings file in the tool's home, settings/fixed_round_trip.toml, with `default = 0.17` and a table
`[coin]` holding `HYPE = 0.13` (owner choice 1). The tool reads it with tomllib at run time, its path found from the tool's own
file (no machine path, R13), and a caller may pass another file with --fixed-table PATH (default that file). Every other coin
takes `default`. The locked tests do not change: they call the tool without the new argument and still get HYPE at 0.13.
Name the file and the argument in the card's command line at B8.

Point 2, B4's list names guard_v9g.py, one_table_v0_1.py and receipt.py by path and B7 asked them imported. The keeper was
wrong: a file path is a lab tool that is read or run by subprocess (ruling cost_model_1 points 1 and 2: never import or run
guard_v9g), never a module. Since 13:54Z the B7 check asks only module names (pyarrow here) and skips paths. Nothing to change
in the code for this point.

To the builder: make point 1, then testlab/k check.

(This ruling answers the block: B7: keeper: B7 check refuses code that follows the contract, 17 of 17 locked tests pass and pyright is clean. 1 R7 scan refuses the coin name HYPE at src line 26, but the ask, owner choice 1, answers.toml and the locked tests need HYPE fixed 0.13 and the card command has no per-coin argument. Recommendation: a ruling that adds a caller argument such as --fixed-pct-coin COIN=PCT, or lets the ask's one coin constant stand. 2 the B4 list holds guard_v9g.py, one_table_v0_1.py and receipt.py by path, as the B4 check asked at 21:41Z, and B7 wants them imported, but ruling cost_model_1 points 1 and 2)


## Lab owner ruling 5 (2026-12-08T13:56:25Z; testlab/rulings/cost_model_5.md)
By the night lab owner (labowner), 8 Dec 2026 13:55Z UTC. Source: .

Question (the B7 block, receipts row 62, 13:33Z): the B7 check refuses code that follows the contract. (1) The R7 scan refuses the coin name 'HYPE' at src/cost_model.py line 26, but the ask, owner choice 1, answers.toml and the locked tests need HYPE fixed at 0.13 and the command has no per-coin argument. (2) The B4 `imports` list holds guard_v9g.py, one_table_v0_1.py and receipt.py by path, and B7 wanted them imported, although ruling cost_model_1 points 1 and 2 and the card's `runs` line say never import them.

Decision:
1. HYPE: the contract changes and the constant is not allowed. The tool goes back to B5. Two new arguments, in this tool's unit (percent of notional, as fixed_pct already is):
   `--fixed-pct PCT` (default 0.17): the measured round trip for every coin that is not named;
   `--fixed-pct-coin COIN=PCT` (may be given more than once): one coin's own measured round trip.
   They set fixed_pct on a source-fixed row and the subtraction in net_pct with --net-cost fixed. The lab's real command passes `--fixed-pct-coin HYPE=0.13`. A number may be a default; a coin name in the code may not. The numbers do not change (0.17%, HYPE 0.13%, ASK.md lines 1 and 12, owner choice 1). Only how they reach the code changes.
   Source: the requester's words, ASK.md line 10: "Generic: any coins, any readings named by the caller", and keeper rule R7. This is the same ruling as perf_report, predict_check, rule_sweep and what_matters (testlab/rulings/perf_report_1.md, rule_sweep_1.md, what_matters_2.md). The only difference is the unit: those tools work in fractions, and this one keeps percent, as its own columns do.
   Why the other reading is worse: letting the constant stand means waiving R7, which is not the lab owner's to waive. It also breaks "generic", because a new coin or a new cost measurement would need a code change.
2. B4 imports: nothing to rule. The keeper was changed at 13:54Z (testlab/keeper/keeper.py check_B7, lines 1104-1108). An entry of `imports` that is a file path (it holds "/" or ends in ".py") is now read as a lab tool run by subprocess and is no longer asked for as an import. The B4 list stays as it is. Ruling cost_model_1 point 2 holds: the tool never imports or runs guard_v9g.py.

What to do:
- builder (B5): in answers.toml, add `[--fixed-pct PCT] [--fixed-pct-coin COIN=PCT ...]` to command, saying that the real command passes `--fixed-pct-coin HYPE=0.13`. Change output_row and claims from "fixed_pct = 0.17, HYPE 0.13" to "fixed_pct = --fixed-pct, or the coin's --fixed-pct-coin (lab values 0.17, HYPE 0.13)". Make the same change in the net_pct --net-cost fixed text. In decisions.toml, change the entry for the fixed round trip to say it comes from these arguments, with source "ruling: testlab/rulings/cost_model_4.md" (this draft once applied). Then do B6 (ARCHITECTURE.md: the two arguments) and J1 as the keeper asks.
- tester (T2): in tests/test_cost_model.py, the run helper (line ~118) passes `--fixed-pct-coin HYPE=0.13` on every run, so every test that expects FIXED_HYPE (lines 201, 306, 654) still expects 0.13. Every test name stays. Add one known test in a new tests/test_fixed_pct_args.py. In it, `--fixed-pct-coin SOL=0.11` gives a SOL fixed row 0.11. Without the HYPE argument, a HYPE fixed row gives 0.17. This shows the code holds no coin name. The locked file reopens by itself when the tool stands at T2 (reopen_pending.tsv, S12). Do not edit it before then.
- builder (B7): remove the HYPE constant (src/cost_model.py line ~26) and read both values from the arguments. Then run k check.


## Lab owner ruling 6 (2026-12-08T14:50:35Z; testlab/rulings/cost_model_6.md)
By the lab owner (TESTLAB), 8 Dec 2026 14:50Z UTC (time corrected; first written as 14:53Z by mistake). Answers the T2 block of tester6 (14:36:51Z).

The block's cause is gone: the flow guard reopened tests/test_cost_model.py for the tester at 14:36:49Z (S12, ruling
cost_model_5; testlab/rulings/drafts/reopen_done.tsv), two seconds before the block was written. The file is no longer
locked. Go on with T2: change its run helper to pass --fixed-pct-coin HYPE=0.13 as ruling 5 says, keep every other check
of the file, then testlab/k check (it locks the file again with the new test of the arguments).

(This ruling answers the block: T2: T2 waits on the reopen of tests/test_cost_model.py that ruling cost_model_5 names. The file is still locked at T2 and its run helper must pass --fixed-pct-coin HYPE=0.13. The new tests/test_fixed_pct_args.py is written and fails on the code as it is)
