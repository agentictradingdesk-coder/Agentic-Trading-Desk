By the night lab owner (labowner), 8 Dec 2026 20:27Z UTC. Source: .

Answers the B7 block of builder7 (keeper message 20261208T202442Z_keeper_7d4e26, 20:24:42Z): 43 of 43 tests pass, but level 1
refuses (1) the constant QUOTE = 'USDT' at src/day_recount.py line 27 (R7), and (2) the B4 import tomllib, which nothing reads.

## Question 1: where the quote comes from
The keeper's R7 scan (testlab/keeper/keeper.py line 74 COINS includes "USDT"; line 1194 flags any string constant that is a coin
or coin+USDT) refuses the quote in the code. The design (step 3, "symbol = coin + USDT"), ruling 2 point 3b (union files
trades_COINUSDT_D.csv.gz) and the card input (4) all need it, and the sample holds only coin and hour.

Decision: the quote becomes a required command argument, `--quote QUOTE` (text, no default), and the card command adds
`--quote USDT`. The raw symbol is coin + quote, and the union trades file name uses the same symbol. No coin or quote string
stays in src/.

Source: the lab owner's earlier rulings on the same question. A constant that R7 or R13 refuses and the locked contract needs
becomes an argument at B5. This was done for perf_report and predict_check (`--round-trip-coin`, `--guard`), rule_sweep and
what_matters on 8 Dec. ASK.md "Generic" also allows "any coin of the day's PRICE part".
Why not the other readings: a quote column in Baker's sample would change Baker's file and repeat one value on every row. The
recorder holds one quote for every coin, so a single argument fits. Letting R7 take the design quote needs a keeper change
the lab owner cannot make. A split string ('US' + 'DT') is the string trick the builder rightly refused, and it is not allowed.

## Question 2: tomllib in the B4 list
Decision: drop tomllib. The design, the contract and the card command read no toml file (the sample is parquet, the union file
is tab text, the marker is a file whose presence is checked). The B4 list becomes
argparse,sys,pathlib,tarfile,importlib,pyarrow,pyarrow.parquet,pyarrow.compute,pyarrow.csv. imports is a B4 field
(keeper.py FIELDS line 1904), so the tool goes back to B4. Question 1 needs B5, which comes after it.

## What to do
- builder7, B4: `K set imports "argparse,sys,pathlib,tarfile,importlib,pyarrow,pyarrow.parquet,pyarrow.compute,pyarrow.csv"`
  (add json and time if src keeps them; every module listed must be imported by src). Nothing else changes at B4.
- builder7, B5: add to the command `--quote USDT` (required, no default, "the quote of the recorder's symbols; symbol = coin +
  quote, R7"). In input (4) write "symbol = coin + --quote" in place of "coin + USDT", and in input (5) write that the union row
  is the trades file of coin + --quote. Nothing else in the contract changes. B6: one line in ARCHITECTURE.md step 3.
- tester5, T2: the two locked test files call the command without --quote. Add `--quote USDT` to each call (test_day_recount.py
  2 calls, test_real_day_recount.py 1 call), and add one test that a missing --quote exits 2 with nothing written. Nothing else
  changes. The reopen of the two files is queued in testlab/rulings/drafts/reopen_pending.tsv.
- builder7, B7: QUOTE comes from args.quote. Delete line 27's constant. Nothing in the decisions changes (decisions.toml stays).
