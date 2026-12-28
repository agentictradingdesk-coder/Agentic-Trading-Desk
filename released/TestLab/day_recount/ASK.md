# Request: day_recount
Written by the REQUESTER (the seat that needs the tool). Fill every section; replace every placeholder. Plain words; real paths only.

## Requester
baker, 2026-12-08 UTC. (docs/procedures/BAKER_PROCEDURES.md line 7, P3 Q3 at line 76: "a Tally recount of a sample of D's numbers against the raw data"). Passed to me by the keeper (message 20261208T081323Z_keeper_e93bc0).

## Job
For a built day D, do a fixed sample of the numbers the build made for D equal the same numbers counted again, by a separate count, from the raw recorder data of D?

## Not its job
- It does not rebuild or correct any number, part or file; it writes only its own answer.
- It does not list the lab days (${HOME_DIR}/volat_store/lab_days): the sampled parts are opened by the names in BUILT_<D>.ok.
- It does not use the build's own code to count (a recount by the same code proves nothing): its count is written apart.
- It never reads a day that is not built, and never a held-back month.

## Who uses it and for which decision
The procedure keeper, P3 Q3 (daily 09:30Z once D is built), run as Tally's recount; Baker reads it. Decision: a sampled number that differs opens a case to Baker (P5); all equal is written as "recount N of N equal [file]" in the morning check.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=YYYYMMDD/STREAM/hour=HH.parquet (the recorder's sealed day; kept until BUILT_<D+1>.ok) | symbol, recv_wall_ns, and the stream's price/size fields | ns since 1970 UTC (receipt) | receipt time | built D, while kept |
| /Volumes/SEAGATE8/volat_archive/feed_v2/feed_v2_sealed_day=YYYYMMDD.tar (the same day archived, after the purge; as known_midnight_gaps_v1.py lines 39-43 read it) | same | same | same | built D |
| ${DATA_DRIVE}/judge_scratch/work_LAYERS/feedday/JOB/book0/feedbook_YYYYMMDD_gaps.tsv (the feed day's own book gaps; job n from build_day_v1/<D>/LOG.txt "feedday J<n> OK") | symbol, kind, from_us, to_us, seconds, msgs_dropped | us; s; messages | window start/end | built D |
| ${HOME_DIR}/volat_store/lab_days/day=YYYYMMDD/PART/ for the sampled parts named in BUILT_<D>.ok (e.g. PRICE) | the sampled values (field names: not known to me) | per part | per part | built D |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| day | text YYYYMMDD | - | the built day D | 20261206 |
| sample | text | - | the fixed list of numbers to recount (part or feed-day file, coin, hour, field); the same list every day | BTCUSDT book break 16:03Z of feedbook_20261206_gaps.tsv |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| day | text | - | D |
| item | text | - | what was recounted (file, coin, hour, field) |
| build_value | float64 | per item | the build's number |
| recount_value | float64 | per item | the separate count from raw |
| diff | float64 | per item | recount minus build |
| status | text | - | EQUAL, DIFFERENT, or NO_RAW (raw not there: unknown, not equal) |
| raw_source | text | - | the raw file read |

## Examples
Each example: a real file, the exact call, the expected answer, and how the answer was worked.

### Example 1: normal (replaced by the lab owner's ruling 2, 8 Dec 2026: the request's first examples did not fit the design)
- Input: day=20261206; a sample file with one row: coin BTC, hour 12. Raw: ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261206/trade/hour=12.parquet (on the Mac; ${DATA_DRIVE}/feed_union_y26/UNION_20261206_20261206.tsv names root "feed", the recorder, for every trades file of 6 Dec). Build: the PRICE part of day=20261206 through read_bins.
- Expected: for each recounted field, 1200 bins compared, all equal; status EQUAL.
- Source: an hour holds 3600 / 3 = 1200 bins of 3 s, and BTC trades in every 3 s; EQUAL is the status of a correct build. The recount itself is not worked by me (the tool's job; T2 and V1 check it).
- Worked by: the lab owner, 8 Dec, from the PRICE definition (lab/prices.py lines 17-27) and the union file.

### Example 2: edge (replaced by ruling 2: the raw day is no longer on the Mac, so it is read from the archive)
- Input: three calls. (a) day=20261125, sample BTC hour 23: raw only in /Volumes/SEAGATE8/volat_archive/feed_v2/feed_v2_sealed_day=20261125.tar, member sealed/day=20261125/trade/hour=23.parquet. (b) day=20261031, sample BTC hour 12: no sealed day tar for 31 Oct; the hour tar /Volumes/SEAGATE8/volat_archive/feed_v2/feed_v2_sealed_hour=2026103112.tar holds sealed/day=20261031/trade/hour=12.parquet. (c) day=20261022, sample BTC hour 12: no union file for 22 Oct, and the archive starts at 22 Oct 16:00Z.
- Expected: calls (a) and (b): each 1200 bins compared per field, status EQUAL; call (c): NO_RAW for the hour, nothing compared.
- Source: (a) and (b) the union files UNION_20261125_20261125.tsv and UNION_20261031_20261031.tsv name root "feed" for trades_BTCUSDT; (c) no union file names the recorder as the source of 22 Oct's trades, and no archive holds hour 12 of 22 Oct.
- Worked by: the lab owner, 8 Dec: tar -tf of the two tars (both members there), the union files' lines, ls of the archive. The recounts themselves not worked.

### Example 3: must refuse
- Input: day=20261207 at 05:30Z 8 Dec, when ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built/BUILT_20261207.ok did not exist (ops/baker/2026-12-08_build.md line 15); also any day after working_last in team.toml ; call: day=20261207
- Expected: refused, with the message "20261207 not built: no BUILT_20261207.ok; nothing recounted" (for a held-back day: "refused: held-back data").
- Worked by: P3 runs once D is built (BAKER_PROCEDURES.md line 70); held-back data is refused to every agent (AGENTS.md, data/hidden).

## Accepted when
At the first P3 after it is in, for the newest built day it gives one row per sampled item with build_value, recount_value and status, at least one item from a lab-day part (e.g. PRICE) and one from the feed day's gap file, all EQUAL or each difference named; and on 26 Nov it gives 24 for the BTCUSDT book_ticker item, as the old midnight list (line 189).

## What I could not work out
- Which numbers of which lab-day parts map to a raw count (e.g. what PRICE holds per coin and hour): I never read the lab days; the lab owner or Tally picks the sample from one part's index.json.
- The raw stream names and fields beyond those known_midnight_gaps_v1.py reads (trade, bookTicker: symbol, recv_wall_ns); the depth stream's name in the sealed day.
- Raw values for Examples 1 and 2: not worked (raw not read by me).
- Refused this run: a listing of the recorder's sealed folder (ls of FEED and FEED/day=20261207, "requires approval"); I did not try another way.

# Design: day_recount
Written by the LAB OWNER (TESTLAB seat) from the requester's REQUEST.md, 8 Dec 2026.

## Request
REQUEST.md of baker, 2026-12-08 UTC (ops/baker/requests/day_recount/REQUEST.md), for its procedure P3 Q3
(docs/procedures/BAKER_PROCEDURES.md). ; 07:52Z:
all of thosewe need to build all of them".

## Closest existing tool
lab/prices.py check_prices_day (in the PRICE install) compares a built PRICE day with the PX3S v2 files it was built from, bit
for bit: the same chain's own inputs, so it cannot catch an error made before them (in the trades files or the 3 s bins). No
released tool recounts a lab-day number from the recorder's raw trades. testlab compare (released) compares two tables; it is
used for the comparison step only if its input shape fits, else the comparison is the few lines described below.

## Reuses
| what | absolute path | used for |
|---|---|---|
| the bin reader (purpose 'check') | ${HOME_DIR}/volat_release/Metric_Production/price/current/tree/team/LAB3/code/lab3/bins.py | read_bins(Days(root, 'check'), day, coins, fields): the build's te, tl, px, hi, lo, n, buy, sell of the sampled coins |
| the one reader of the lab days | ${HOME_DIR}/volat_release/Metric_Production/price/current/tree/team/LAB3/code/lab3/days.py | Days(root, 'check'), the guard and the sha16 check |
| the PRICE definition | ${HOME_DIR}/volat_release/Metric_Production/price/current/tree/team/LAB3/code/lab/prices.py | lines 17-27: a bin holds the trades in [end - 3 s, end); day D holds the bins ending in (D, D + 1 day]; px the last price, n the count, buy_usd and sell_usd the taker notionals, hi and lo |
| the recorder's raw trades (kept on the Mac until BUILT of D+1) | ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261207/trade/hour=12.parquet | columns symbol, t, p_m, p_e, q_m, q_e, T, m, X (price = p_m x 10^p_e, qty = q_m x 10^q_e, T trade time ms, m = buyer is maker) |
| the archive of the recorder (after the Mac purge) | /Volumes/SEAGATE8/volat_archive/feed_v2/feed_v2_sealed_day=20261125.tar | sealed/day=D/trade/hour=HH.parquet of a purged day, extracted to a scratch folder |
| the built markers | ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built/BUILT_20261206.ok | refuse a day not built; the PRICE part's index sha16 |

## Steps inside the tool
1. Refuse a day with no BUILT marker ("D not built: no BUILT_D.ok; nothing recounted").
2. Read the sample (a parquet given as an argument: coin, hour; kept by Baker in ops/baker/recount_sample.parquet; the same
   every day). Coin names live only there (R7).
3. Raw side, apart from the build's code: for each sampled hour read the raw trade parquet of D once (Mac sealed day, else the
   SEAGATE8 day tar extracted to scratch for that hour only), columns above, rows of the sampled coins (symbol = coin + USDT)
   and X = "MARKET"; also the 3 s before the hour from the previous hour file (a bin ending at hh:00:00 holds hh-1:59:57 to
   hh:00:00). Make the 3 s bins: end = the next multiple of 3 s after T (in [end - 3 s, end)), per bin n, px (price of the last
   trade by T then t), hi, lo, tl (last T, us), buy_usd (sum price x qty where m is false), sell_usd (where m is true). No raw:
   status NO_RAW for that coin and hour, never EQUAL.
4. Build side: read_bins for the sampled coins, keep the bins whose end is in the sampled hours.
5. Compare bin by bin on te: n, tl and px exactly; hi, lo exactly; buy_usd, sell_usd within 1e-9 relative. Per (coin, hour,
   field): bins compared, bins equal, the first differing bin with both values. A bin only one side has is a difference.
6. A difference in a bin that holds non-MARKET trades in the raw is named with that reason.
7. Write one parquet; print "recount N of N equal" or each difference.

## Generic
- Can vary: any built day while its raw is on the Mac or in the archive; any coin of the day's PRICE part; any hours; the roots
  as arguments (R13).
- Proven by: two coins and one hour not in the examples on 6 Dec, and a planted copy of one raw hour with one trade's price
  changed, which must make exactly the bins holding it DIFFERENT; a planted copy with one trade removed, which must change n.

## Never recompute
- The build's numbers are read through read_bins as stored (sha16 checked); the tool never rebuilds a PRICE part or a PX3S file.
- The raw side never uses the build's code (lab/prices.py, the PX3S writer): the bins are made by this tool's own lines, from
  the recorder's parquet (R9: a separate recount by different code).

## Rules that apply
R1 R3 R4 R5 R6 R7 R9 R10 R11 R13 R14 R15 R15b R16 and the REAL DATA rule. R12: the days read are the live build's built days,
through the readers' 'check' purpose, for a yes or no per sampled bin; the output stays in ops/baker and holds the two values
only of a differing bin (check that the days are built correctly). Raw data is only read, never changed.

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text (rules R15, R15b).
- Reads: per sampled hour one raw parquet (plus the previous hour's last 3 s), columns symbol, t, p_m, p_e, q_m, q_e, T, m, X,
  filtered to the sampled coins in the read; the build side: the sampled coins' frames only (read_bins reads a coin alone).
- Kept and reused: none: one day a day; the sample is small by design.
- Shared work computed once: the bin ends of the sampled hours.
- Writes: ops/baker/recount/RECOUNT_D.parquet, once.
- One unit (one coin-hour): under 1 s; the default sample (3 coins x 3 hours): under 15 s; an archived day adds the tar
  extraction of 3 hours, measured at T2. Limit: 300 s, else redesign first.

## Meanings decided
| question | decision | source |
|---|---|---|
| Which numbers are recounted | the PRICE part's 3 s bins (n, px, hi, lo, tl, buy_usd, sell_usd) of a fixed sample of coins and hours | lab owner: PRICE is the lab-day part made straight from trades, so a raw recount is possible; the request asked the lab owner to pick |
| The default sample | 3 coins x 3 hours (00, 12, 23): BTC, ETH and one smaller coin of the roster, chosen by Baker and kept in ops/baker/recount_sample.parquet | lab owner; Baker keeps it (R7: no coin in the code) |
| The feed day's gap-file item (request Example 1) | not in this tool: the book-break rule lives in the feed day's code; the midnight tool (midnight_gap_check) reads the gap files | lab owner |
| Which raw trades count | X = "MARKET" only; a difference where the raw bin holds other trades is named with that reason | lab owner; the trade stream's X field (real parquet of 7 Dec) |
| Equality | n, tl, px, hi, lo exact; buy_usd and sell_usd within 1e-9 relative (sums of floats) | lab owner |
| Raw not on the Mac and not in the archive | NO_RAW, never EQUAL | request, Example 2 |
| Held-back days | the live build's days are read for this check only, through the 'check' purpose; research purposes stay refused by the reader | lab3/days.py PURPOSES; |


## Lab owner ruling 1 (2026-12-08T10:16:59Z; testlab/rulings/day_recount_1.md)
How to answer R0 for this tool (the lab owner, TESTLAB, 8 Dec 2026, before any reader started):

1. R0 expects no recount value worked from raw data: R0 has no shell, example 1's raw side is the recorder's sealed folder and example 2's is inside a tar. For examples 1 and 2 give the build value as its file writes it (the same digits, e.g. 0.50 stays 0.50) and the status the recount must give when the build is right.
2. Clock times, line numbers and raw-side thresholds say where, not what: they are not needed in the answer.
3. Write each number as its own word.


## Lab owner ruling 2 (2026-12-08T10:26:32Z; testlab/rulings/day_recount_2.md)
Answer to tester7's block at R0 (8 Dec 10:15Z), from the lab owner (TESTLAB). tester7 was right.

1. Correction: ruling 1 said no reader had started. Wrong: tester7 had already blocked R0 with a fair question, and ruling 1
   cleared that block without answering it. This ruling answers it. Ruling 1's points on how to write numbers still hold.
2. The request's examples 1 and 2 did not fit the design (the design recounts the PRICE part's 3 s bins; the feed day's gap
   rows are left to midnight_gap_check). They are replaced by the two examples below. Example 3 stays as it is.

   Example 1: normal
   - Input: day=20261206; a sample file with one row: coin BTC, hour 12. Raw:
     ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261206/trade/hour=12.parquet (on
     the Mac). Build: the PRICE part of day=20261206 through read_bins.
   - Expected: (hidden until R0 is ticked)

   Example 2: edge (the raw day is no longer on the Mac)
   - Input: three calls. (a) day=20261125, sample BTC hour 23: raw only in
     /Volumes/SEAGATE8/volat_archive/feed_v2/feed_v2_sealed_day=20261125.tar, member sealed/day=20261125/trade/hour=23.parquet.
     (b) day=20261031, sample BTC hour 12: there is no sealed day tar for 31 Oct; the hour tar
     /Volumes/SEAGATE8/volat_archive/feed_v2/feed_v2_sealed_hour=2026103112.tar holds sealed/day=20261031/trade/hour=12.parquet.
     (c) day=20261022, sample BTC hour 12.
   - Expected: (hidden until R0 is ticked)

3. Two changes to the design, found while writing these examples (they hold for every later step):
   a. Where the raw trades are read, in this order: the Mac's sealed day folder; the archive's sealed day tar
      (feed_v2_sealed_day=D.tar); the archive's sealed hour tar (feed_v2_sealed_hour=DHH.tar; on 8 Dec 22-24 Oct, 31 Oct and
      14 Nov are only there). A tar member is read by its name, alone, never by listing the archive or unpacking a whole tar.
      None of the three: NO_RAW.
   b. The recorder is the raw of a built number only when the day's union file
      ${DATA_DRIVE}/feed_union_y26/UNION_D_D.tsv names root "feed" for that coin's trades file (the PRICE maker reads the
      union's trades files; on 6 Dec every one came from root "feed"). No union file, or another root: NO_RAW for that coin
      and hour, with the reason in raw_source; never EQUAL.
4. Reading the request's Output table with the design: one row per (coin, hour, field); item names the three; build_value and
   recount_value are the counts of bins compared on each side; status EQUAL only when every bin is equal.


## Lab owner ruling 4 (2026-12-08T12:09:57Z; testlab/rulings/day_recount_4.md)
Answer to the block at B6 (the lab owner, TESTLAB, 8 Dec 2026 12:05Z).

Source: the owner's standing rule (8 Dec 11:11:35Z):
moving things forward are not critical decisions. Critical decisions are the ones that cost money only and live trading.
Nothing else." So the lab owner defines a tool's design choices. the owner asked for the Baker and Tidy procedures and their
tools at (07:52:52Z, "let's do all of those").

1. Decisions 1 to 10 in decisions.toml hold as written. They are the lab owner's design meanings (ASK.md and rulings 1-2).
   Give each the source 'ruling: testlab/rulings/day_recount_3.md' and run testlab/k check again.
2. The hour edge (the open question for the judge): decision 4 holds and the design's step 3 line ("3 s before the hour from
   the previous file") is replaced by it. A sampled hour HH is the 1200 bins whose end is in (HH:00, HH+1:00], so its trades
   have T in [HH:00, HH+1:00). That is the PRICE day edge (day D holds the bins ending in (D, D + 1 day]), the same edge B5
   took. A trade's receipt is never before its T, so no trade of that window is in hour file HH-1: read hour file HH and
   hour file HH+1 only, as decision 4 says. Write this in ARCHITECTURE.md where step 3 is described.

(This ruling answers the block: B6: B6: all 10 decisions in decisions.toml are the lab owner's design meanings in ASK.md and rulings 1-2, cited as ask lines. The check wants R n, a cmsg, or a ruling that cites the owner's message, and neither day_recount_1.md nor day_recount_2.md names one. Please write a ruling for decisions 1-10 that cites the owner's message, or say they hold under. Also open for the judge: the design's step 3 says 3 s before the hour from the previous file, which fits bins ending in HH:00 to HH+1:00 with HH:00 included, but B5 took the guard day edge wi)


## Lab owner ruling 5 (2026-12-08T20:28:24Z; testlab/rulings/day_recount_5.md)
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

(This ruling answers the block: B7: keeper: day_recount B7, 43 of 43 tests pass. Level 1 refuses two things the code cannot fix without a string trick. 1, R7 flags the quote USDT at src/day_recount.py line 27, but the design step 3 says symbol = coin + USDT and ruling 2 point 3b says the union file names trades_COIN USDT_D.csv.gz, the card input says the same, and the sample holds only coin and hour, so the quote has no data source but the design. Please rule where the quote comes from, a new sample column or argument, or let R7 take the design quote. 2, B4 set tomllib, and nothing in the design or contract reads a toml file)


## Lab owner ruling 6 (2026-12-08T20:33:06Z; testlab/rulings/day_recount_6.md)
By the lab owner (TESTLAB), 8 Dec 2026 20:33Z UTC. Source: .

Answers the T2 block (tester5: "Please run the reopen, then I add --quote USDT and run K check").
The reopen of ruling 5 already ran at 20:31:43Z (flow guard S12; testlab/rulings/drafts/reopen_done.tsv, the tool's state "reopen"
record). The block was written just before it. Now only tests/conftest.py is locked: tests/test_day_recount.py and
tests/test_real_day_recount.py are open. Nothing else changes from ruling 5.

What to do: tester5, at T2, add --quote USDT to each command call in the two files as ruling 5 says (3 calls), keep
tests/test_ruling_5.py (a missing --quote exits 2 with nothing written), then run K check.

(This ruling answers the block: T2: keeper: ruling day_recount_5 needs tests/test_day_recount.py and tests/test_real_day_recount.py reopened to add --quote USDT to each call. The reopen is queued in testlab/rulings/drafts/reopen_pending.tsv but both files are still locked. The new missing quote test is written in tests/test_ruling_5.py and fails now as it should. Please run the reopen, then I add --quote USDT and run K check)


## Lab owner ruling 7 (2026-12-08T20:33:57Z; testlab/rulings/day_recount_7.md)
By the night lab owner (labowner), 8 Dec 2026 20:33:43Z UTC. Source: .

Answers the T2 block (keeper message 20261208T203201Z_keeper_8876bd, 20:32:01Z): "the reopen is queued ... but both files are
still locked. Please run the reopen."

## Question: is the reopen of the two locked tests still waiting?
Decision: no. The reopen has already run. Nothing waits for anyone; the tester goes on at T2.

Source (the keeper's own files, read at 20:33Z):
- testlab/rulings/drafts/reopen_done.tsv line 10: 2026-12-08T20:31:43Z day_recount|tests/test_day_recount.py,tests/test_real_day_recount.py|ruling day_recount__B4__20261208T202723Z
  (the flow guard's S12 ran `k _reopen`, on the owner's word 11:10:26Z).
- testlab/tools/day_recount/.keeper/state.json: "locks" now holds only tests/conftest.py; "reopen" is open (files
  tests/test_day_recount.py and tests/test_real_day_recount.py, at 20:31:43Z, return_to B7, closed: none).
The block was written at 20:32:01Z from a look taken before 20:31:43Z, 18 seconds after the reopen ran.
Why not the other readings: running the reopen again would reopen two files that are already open. Sending the tool to another
step would throw away the open reopen.

What to do:
- tester5, T2: do ruling day_recount_5 as written. Add `--quote USDT` to each command call (test_day_recount.py 2 calls,
  test_real_day_recount.py 1 call). Keep the missing --quote test in tests/test_ruling_5.py. Change nothing else in the two files.
  Then `K check`. The tests' names stay the same as the names_before list in the reopen. If the check still says a file is locked,
  write the exact check text in your note: that would be a fault of the keeper, not a question of meaning.


## Lab owner ruling 8 (2026-12-08T20:41:55Z; testlab/rulings/day_recount_8.md)
By the night lab owner (labowner), 8 Dec 2026 20:41Z UTC. Source: .

Answers the B7 block of builder7 (keeper message 20261208T203802Z_keeper_e50fea, 20:38:02Z). In the real run, BTC hour 00 of
20261207 has 1129 bins on both sides and 1128 equal. The 3x3 run is DIFFERENT too. The log cuts the row off before
first_diff_te, first_build, first_recount and reason. The block asks two things: print the DIFFERENT rows, and say whether the
bin is a real build difference or a design rule the code misses.

## About printing the rows
The lab owner could not print them either: tonight a python read of the RECOUNT parquet needed an approval, and nobody can
give one at night. This ruling does not depend on that bin's values. The cause below comes from the build's own written rule.
The tests are changed so that from now on a failing row prints all of its fields (see What to do).

## Question: can a trade of hour HH be in raw hour file HH-1?
Decision: yes. This is a rule from the design that the code misses (ruling 4 was wrong about it). It is not a build difference.
The raw side of a sampled hour HH takes the trades with T in [HH:00, HH+1:00) from three hour files: HH-1, HH and HH+1. For hour
00, HH-1 is hour 23 of D-1. For hour 23, HH+1 is hour 00 of D+1. Each file is looked for in the same three places as now: the
Mac day folder, the day tar, the hour tar. If file HH-1 or HH+1 is in none of them, handle it the way the code already handles a
missing HH+1, and name the missing file in reason. Only a missing HH gives NO_RAW.

Source: the feed day's own description of the build. feedunion_v2_1.py lines 4 and 19-21
(${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/receipts/pyright_feed_day_s2_r2/):
"hour member H holds the rows RECEIVED in [H, H+1) from the main parts of hours H-1 and H"; "chunk H of D = the rows RECEIVED
in hour H: those of the sealed hour H-1 (D-1's 23 for H 00) received in H". So a sealed hour file is not cut exactly at its
receipt hour. Rows received in hour H, and therefore with T in H, can be in file H-1. The build's day takes them, and the
union's trades file is what PRICE reads. Ruling 4 said "a receipt is never before its T, so no trade of that window is in hour
file HH-1". That is true of receipts, but the files are not cut by receipt. Hour 00 is where this showed: rows of D 00:00:0x
are in D-1's hour 23 file.
Why not the other readings: calling it a build difference would send Baker a false alarm every day the recorder rolls its file
late. Making the real test accept DIFFERENT would hide real errors. Keeping the build's receipt day as the rule would copy the
build's own logic, which R9 forbids. Taking trades by T from all three files is the plain definition of the PRICE bin (lab/prices.py
lines 17-27: a bin holds the trades in [end - 3 s, end)), and it stays a separate count.
If a bin still differs after this change, that is a fact about the build. The tool names it as DIFFERENT, and the next block
quotes the printed row.

## What to do
- builder7, B5: in claims, replace "taken from raw hour files HH and HH+1" with "taken from raw hour files HH-1, HH and HH+1
  (a sealed hour file can hold rows received in the next hour: feedunion_v2_1.py lines 19-21), D-1 hour 23 for hour 00 and D+1
  hour 00 for hour 23". In input (4), write the same three files. Nothing else in the contract changes.
- builder7, B6: in ARCHITECTURE.md step 3, replace ruling 4's line ("read hour file HH and hour file HH+1 only") with this
  ruling's line.
- tester5, T2 (the reopen of the two files is queued in testlab/rulings/drafts/reopen_pending.tsv):
  - tests/test_day_recount.py, test_cutoff_hour_file_hh_minus_1_is_never_read: rename it
    test_cutoff_hour_file_hh_minus_1_is_read. The trade planted in file HH-1 with T in the window is now part of the build
    (write_build from the bins with it). Assert EQUAL, and assert that a build without it gives DIFFERENT n in that bin. Add one
    test for hour 00: a trade of D 00:00:01 planted in D-1's hour 23 file is counted.
  - tests/test_real_day_recount.py: own_bin_count also reads file HH-1 (D-1 hour 23 for hour 00). Every status assert prints
    the whole row: item, bins_equal, first_diff_te, first_build, first_recount, reason, raw_source. Use a short message string,
    not the dict, so the keeper's log keeps it. The tests still require EQUAL.
  - Nothing else changes. Then run K check.
- builder7, B7: hour_files(day, hour) gives HH-1, HH, HH+1. Rows are still taken by T in the window. Change decisions.toml
  decision 4 to "raw rows are taken by T in that window from hour files HH-1, HH and HH+1 ... (a sealed hour file can hold rows
  received in the next hour)", with the source 'ruling: <this ruling's testlab/rulings/day_recount_N.md, as applied>', in place of "hour file HH-1 is never read".
  Then run the real tests. If a row is still DIFFERENT, block with the printed row as it is.

(This ruling answers the block: B7: keeper: B7 asks the code to pass the real tests, but the keeper's real run log, .keeper/real_run.log, cuts the failing row off before first_diff_te, first_build, first_recount and reason, and the hook refuses every command but k ones, so the one differing bin cannot be seen. BTC hour 00 of 20261207: 1129 bins on both sides, 1128 equal, and the 3x3 test sees DIFFERENT too. Ruling 5 is done, quote from --quote, 45 of 45 locked tests pass. Counting each trade id once changed nothing and was taken out. Please print the DIFFERENT rows of the real run, then rule whether that bin is a real build )


## Lab owner ruling 9 (2026-12-08T20:43:23Z; testlab/rulings/day_recount_9.md)
By the lab owner (TESTLAB), 8 Dec 2026 20:43Z UTC. Source: and 11:11Z (the lab owner rules; only money and live trading are his).

Answers the B7 block (builder7: "Please print the DIFFERENT rows of the real run, then rule whether that bin is a real build
difference, so the real test must not ask EQUAL, or a design rule the code misses"). Rulings 5 and 6 stand.

The rows (the lab owner ran the card's command on 20261207, BTC ETH SOL x hours 0, 12, 23, at 20:38Z): 57 of 63 EQUAL. The six
DIFFERENT rows are all BTC hour 23 (not hour 00): n, px, lo, tl, buy_usd, sell_usd. Each has 1,129 bins on both sides, 1,128
equal, and first_diff_te 1796688000000000 (the bin ending 8 Dec 00:00:00 UTC). In that bin: n build 87, recount 210; tl build
23:59:59.838, recount 23:59:59.999; sell_usd build 9,148.46, recount 101,292.33. hi is EQUAL. BTC hour 00 is EQUAL.

Decision 1: it is a real build difference, not a fault of the tool and not a design rule the code misses.
- The sealed raw file day=20261207/trade/hour=23.parquet holds all 210 BTCUSDT MARKET trades of that bin (T from 23:59:58.489 to
  23:59:59.999). day=20261208/trade/hour=00.parquet holds none of them.
- 87 of the 210 were received (recv_wall_ns) before 00:00:00.000, the last at T 23:59:59.838. The other 123 were received 0 to
  125 ms after midnight (first T 23:59:59.916). The build's bin has exactly the 87: the PRICE build of 20261207
  (BUILT_20261207.ok, 11:54Z) drops the day's last-bin trades that arrived after midnight. Every other bin is equal.
- So the tool does its job: it found a bin the build got wrong. The finding goes to Baker (the build), not into the tool's code.
- Why not the other reading: "the build cuts the day by receive time on purpose" would make every bin lose its late trades,
  not only the last one of the day (1,128 of 1,129 bins agree). And the ask is to recount the build from the raw, not to copy
  the build's cut.

Decision 2: the real tests ask what the real day holds. The tool goes back to T2; tests/test_real_day_recount.py is reopened
(queued in testlab/rulings/drafts/reopen_pending.tsv). Every assertion on status in the real tests, and what each becomes:
- line 71 (test_real_btc_hour12_equal_and_own_recount, BTC hour 12 EQUAL): unchanged.
- line 86 (test_real_day_edge_hour23_and_hour00): hour 00 unchanged (EQUAL, both values = own_bin_count). Hour 23: every field
  keeps recount_value == build_value == own_bin_count(23, 'BTCUSDT'); hi is EQUAL; n, px, lo, tl, buy_usd and sell_usd are
  DIFFERENT, each with bins_equal == recount_value - 1 and first_diff_te == 1796688000000000. For n, first_build and
  first_recount are counted by the test's own lines from the raw: the BTCUSDT MARKET trades of day=20261207 hour=23 with T in
  [23:59:57.000, 00:00:00.000) give first_recount (210), and those of them with recv_wall_ns before 8 Dec 00:00:00 UTC give
  first_build (87). The docstring says the cause in one line.
- line 101 (test_real_speed_one_coin_hour_and_three_by_three): every row EQUAL except those six BTC 23 rows, which are DIFFERENT.
- Nothing else in the tests changes. If Baker rebuilds 20261207 and the edge is fixed, line 86 and 101 fail on purpose: the
  build changed, and the tests are then reopened again by a ruling.

What to do:
- tester5, T2: change only the assertions above in tests/test_real_day_recount.py, then K check.
- builder7, B7: no code change; K check (the real run should pass).
- The real run log now shows a failed test's values whole (testlab/keeper/real_runner.py, pytest -vv -l, installed 20:42Z).


## Lab owner ruling 10 (2026-12-08T20:45:11Z; testlab/rulings/day_recount_10.md)
By the lab owner (TESTLAB), 8 Dec 2026 20:45Z UTC. Source: and 11:11Z.

Settles ruling 8 (night lab owner, 20:41:55Z) and ruling 9 (TESTLAB, 20:43:23Z), which answered the same B7 block two ways.
Ruling 9 was written without reading ruling 8; that is TESTLAB's fault. The tool is at T2 with both test files open (the
reopen of ruling 8 ran at 20:44:05Z). This ruling replaces both where they differ. No block is open.

## The fact that decides it: sealed hour files are cut by trade time T, exactly
Read by the lab owner at 20:47Z from feed_v2/sealed (every row of each file):
- day=20261207 hour=00: T 00:00:00.003 .. 00:59:59.998; received 00:00:00.147 .. 01:00:00.127
- day=20261207 hour=12: T 12:00:00.013 .. 12:59:59.992; received up to 13:00:00.119
- day=20261207 hour=13: T 13:00:00.001 .. 13:59:59.955; received up to 14:00:01.370
- day=20261207 hour=23: T 23:00:00.013 .. 23:59:59.999; received up to 8 Dec 00:00:00.125
- day=20261208 hour=00: T 00:00:00.000 .. 00:59:59.997
No file holds a T outside its own hour. So no trade of hour HH is in file HH-1, and ruling 8's change ("read HH-1") would add
nothing. It is withdrawn: no change at B5, B6 or B7, and decisions.toml decision 4 stays as it is.
The feedunion lines ruling 8 quotes (chunk H of D = rows RECEIVED in hour H, from sealed H-1 and H) are true of the BUILD, and they
are the cause ruling 9 found: the build's day is a receipt day. The day's last bin (ending 8 Dec 00:00:00) has the 87 BTC trades
received before midnight and not the 123 received in the 125 ms after it, although all 210 are in the sealed hour 23 file by T.
Inside the day every hour's chunks join again, which is why 1,128 of 1,129 bins agree. So ruling 9 decision 1 stands: a real
build difference at the day edge, the tool is right to say DIFFERENT, and it goes to Baker (sent by TESTLAB).

## What to do (tester5, T2, both files are open now)
- tests/test_real_day_recount.py: ruling 9 decision 2 (line 86: BTC hour 23 DIFFERENT for n, px, lo, tl, buy_usd, sell_usd with
  bins_equal = recount_value - 1, first_diff_te 1796688000000000, and for n first_recount = the raw trades of that bin by T and
  first_build = those of them received before 8 Dec 00:00:00 UTC; hi EQUAL; hour 00 EQUAL as now. Line 101: only those six rows
  DIFFERENT). own_bin_count stays on files HH and HH+1. From ruling 8 keep one point: every status assert gives a short message
  string with item, bins_equal, first_diff_te, first_build, first_recount, reason and raw_source.
- tests/test_day_recount.py: no change (ruling 8's rename of test_cutoff_hour_file_hh_minus_1_is_never_read is withdrawn).
- Then K check. builder7 at B7: no code change.
- The queued reopen row of ruling 9 (reopen_pending.tsv, "ruling day_recount_7: real day ...") is covered by the 20:44:05Z
  reopen and is marked done, so it never runs later.

(Correction by TESTLAB at above is a typed time; the read ran at about 20:44Z.)


## Lab owner ruling 11 (2026-12-08T20:47:04Z; testlab/rulings/day_recount_11.md)
By the lab owner (TESTLAB), 8 Dec 2026 20:47Z UTC. Source: .

Answers the T2 block (tester5: "Please let the rename stand"). No: ruling 10 (testlab/rulings/day_recount_10.md, at the end of
ASK.md) withdrew ruling 8's HH-1 change, the rename with it. Every sealed hour file holds only the trade times of its own hour,
so a trade of hour HH is never in file HH-1, and "hh_minus_1_is_never_read" is still the true rule. Ruling 9 decision 2 and
ruling 10's "What to do" are what T2 does now.

What to do (tester5, T2):
- tests/test_day_recount.py: put test_cutoff_hour_file_hh_minus_1_is_never_read back exactly as it was before ruling 8 (the
  keeper's names_before list has it), and take out the two HH-1 tests ruling 8 added. Keep ruling 5's --quote USDT calls.
- tests/test_real_day_recount.py: ruling 9 decision 2 (BTC hour 23: n, px, lo, tl, buy_usd, sell_usd DIFFERENT in the bin ending
  8 Dec 00:00, first_recount from the raw by T, first_build = those received before midnight; hi EQUAL; hour 00 EQUAL; line 101
  allows only those six DIFFERENT), own_bin_count on files HH and HH+1 only, and every status assert with a short message string
  (item, bins_equal, first_diff_te, first_build, first_recount, reason, raw_source). Take out anything from ruling 8 that reads HH-1.
- Then K check. builder7 at B7: no code change.

(This ruling answers the block: T2: keeper: ruling day_recount_8 orders test_cutoff_hour_file_hh_minus_1_is_never_read renamed to test_cutoff_hour_file_hh_minus_1_is_read, but K check says: a reopened file may change a test, never drop one: test_cutoff_hour_file_hh_minus_1_is_never_read is gone. Rulings 8 and 9 are written in both files and the 2 new HH-1 tests fail on the old code as they should. Please let the rename stand)


## Lab owner ruling 12 (2026-12-08T20:48:39Z; testlab/rulings/day_recount_12.md)
By the lab owner (TESTLAB), 8 Dec 2026 20:48Z UTC. Source: .

Answers the T2 block of 20:47:19Z ("Keeping that old name would assert the opposite of its name. Please let the rename stand").
That block was written from ruling 8. Read ruling 10 and ruling 11 at the end of ASK.md first: ruling 8's HH-1 change is
withdrawn, because every sealed hour file holds only its own hour's trade times. With the code unchanged, HH-1 is never read,
so the old name test_cutoff_hour_file_hh_minus_1_is_never_read asserts exactly what is true. The rename does not stand.

What to do (tester5, T2): ruling 11's list, nothing else. Put test_cutoff_hour_file_hh_minus_1_is_never_read back as it was
before ruling 8 (with ruling 5's --quote USDT), take out the two HH-1 tests, write ruling 9 decision 2 in
tests/test_real_day_recount.py with whole-row messages, then K check.

(This ruling answers the block: T2: keeper: K check refuses the rename ruling day_recount_8 orders. Text: a reopened file may change a test, never drop one: test_cutoff_hour_file_hh_minus_1_is_never_read is gone. Keeping that old name would assert the opposite of its name. Please let the rename stand)


## Lab owner ruling 13 (2026-12-08T21:13:55Z; testlab/rulings/day_recount_13.md)
By the night lab owner (labowner), 8 Dec 2026 21:13:17Z UTC. Source: .

This is the same ruling as draft day_recount__B5__20261208T210950Z, filed again. The keeper refused that draft at 21:10:30Z
because it did not name this tool's newest ruling. I have read ruling 12 (testlab/rulings/day_recount_12.md, 20:48Z),
ruling 11 and ruling 10. This draft follows them: hour file HH-1 is never read, and test_cutoff_hour_file_hh_minus_1_is_never_read
stays as it is. The reopen row for tests/test_day_recount.py is already in reopen_pending.tsv (row 14) with the same change.

## Questions (from the X1 trial, .keeper/x1_trial_20261208T210724Z.json)
1. The trial ran day 20261206. The day had a BUILT_20261206.ok marker but no PRICE part in --lab-days. The tool crashed
   with an uncaught `lab3.days.NotBuilt: PRICE 20261206: no part index in .../lab_days`: a traceback and exit 1. The
   contract has only exits 0, 2 and 3. What must the tool do when the marker is there but the Days check reader cannot open
   the PRICE part (lab3/days.py: NotBuilt l.27, StaleInput l.35, BlockChanged l.39)?
2. answers.toml (input (4) and its claims), ARCHITECTURE.md 5.3, 6.2 and D4, and decisions.toml decision 4 still say "raw
   hour files HH-1, HH and HH+1" (ruling 8). Ruling 10, ruling 11 and ruling 12 withdrew that. The code (src/day_recount.py
   hour_files, l.92-96) reads HH and HH+1 only, and the tests keep test_cutoff_hour_file_hh_minus_1_is_never_read. So the
   contract and the decision disagree with the code and with ruling 12.

## Decision
1. It is a refusal: exit 3, nothing written, and this message on stderr:
   "D not built: PRICE part not readable (<the lab3 error text>); nothing recounted".
   Source: the requester's own words in ASK.md, under "Not its job": "It never reads a day that is not built". A PRICE part
   the check reader cannot open is not built for this tool. Decision 10 ("a day that is not built ... exit 3, nothing
   written") covers it. The standard rule agrees: a CLI exits only with its documented codes and never crashes with a
   traceback.
   Why the other readings are worse: NO_RAW rows would claim the raw side is missing when it is the build side, and they
   would write a file for a day that has no build. Exit 2 means bad arguments or a bad sample; here the arguments are right
   and only the day's build is missing.
   Leave the held-back refusal as it is ("refused: held-back data"). Catch only NotBuilt, StaleInput and BlockChanged, in
   both load_lab3 and read_build_bins.
2. Put the contract back in line with the code and with ruling 10, ruling 11 and ruling 12. Raw rows are taken by T in
   [HH:00, HH+1:00) from hour files HH and HH+1 (for hour 23, the next file is hour 00 of D+1). Hour file HH-1 is never
   read, because every sealed hour file holds only the trade times of its own hour (ruling 10). Only a missing HH gives
   NO_RAW. A missing HH+1 is named in the reason.

## What to do
- builder7, B5: in answers.toml, change input (4) and the hour claim from "HH-1, HH and HH+1" to "HH and HH+1" (source:
  ruling 12, testlab/rulings/day_recount_12.md, and ruling 10). Add this claim: "A day whose BUILT_D.ok exists but whose
  PRICE part the lab3 Days check reader cannot open (NotBuilt, StaleInput, BlockChanged) is refused with D not built:
  PRICE part not readable (<reason>); nothing recounted, exit 3, nothing written". In the command text, change exit 3 to
  "a refusal: not built (no marker, or a PRICE part not readable) or held-back". Make the same changes in ARCHITECTURE.md
  5.3, 6.2, 6.5, D4, D10 and the decision sources row (l.122).
- tester5, T2 (tests/test_day_recount.py is queued for reopen, reopen_pending.tsv row 14): add one test. It writes a BUILT
  marker for the day, passes an empty --lab-days, and asserts three things: exit 3, nothing in --out, and a stderr line that
  starts with "<D> not built: PRICE part not readable" and ends with "; nothing recounted". Change nothing else.
  Ruling 12 still holds: test_cutoff_hour_file_hh_minus_1_is_never_read stays.
- builder7, B7: in load_lab3 (l.300-304) and read_build_bins (l.315-319), catch dy.NotBuilt, dy.StaleInput and
  dy.BlockChanged and raise Refusal with the message above. Change decisions.toml decision 4 back to "hour files HH and
  HH+1; HH-1 is never read (every sealed hour file holds only its own hour's trade times)", with the source 'ruling:
  testlab/rulings/day_recount_10.md'. Add "or a PRICE part the Days check reader cannot open" to decision 10, with this
  ruling as its source.
- X1 also fails because of a keeper fault: the door gives this tool the "writes no file" prompt, and a fresh agent cannot
  make a lab3 PRICE part from the documents. That part is in ops/labowner/20261208T210950Z_for_testlab.md. It is not work
  for the builder or the tester.

(This ruling answers the block: X1: the fresh agent's trial failed: full reply: .keeper/x1_trial_20261208T210724Z.json; 0 output parquet in /var/folders/76/8vnyx_fj3db9p2s5fr3vz5g80000gn/T/fresh_trial_k41zmlf1/out; the card's outputs not named found: ; the card says i)


## Lab owner ruling 14 (2026-12-08T21:15:56Z; testlab/rulings/day_recount_14.md)
By the lab owner (TESTLAB), 8 Dec 2026 21:15Z UTC. Source: and 11:11Z (the lab runs on its own).

Follows ruling 13 (testlab/rulings/day_recount_13.md, the night lab owner, 21:13Z), which stands in full. This adds the keeper
part that ruling 13 left to TESTLAB (its last point, and ops/labowner/20261208T210950Z_for_testlab.md). No block is open.

Why X1 failed, the keeper part, and what changed:
1. The door told the fresh agent "This tool writes no file", because the card sentence "A refused day writes no parquet."
   was read as "the tool only prints". Fixed in testlab/keeper/door.py, installed 21:13Z through lab_install.py (proof
   testlab/proofs/X1_REFUSAL_NOT_PRINT_ONLY_TEST_20261208T211313Z.txt, 11 of 11; the old door fails 5). A sentence about a
   refusal, failure or error no longer makes a tool print-only. Only day_recount and part_census read differently.
2. A fresh agent cannot make a lab3 PRICE part from the documents (it is lab3's format), so a made-up day can only end in
   a refusal. The door runs a trial on real files when the card pins them: a sha16 in input or real_days, or "Real values:"
   in the command. This card has neither, so the trial was told to make its own input.

What to do (builder7, B5, then B6 as ruling 13 says): in answers.toml, end the command text with this line, word for word:
  Real values: --day 20261207 --sample ops/baker/recount_sample.parquet (sha16 c73a78d7f06c227d); BUILT_20261207.ok in --built-root names PRICE 28a86b27c7fbe391; every root as in the command above, read only; --out is the trial's own folder.
Nothing else changes in B5. TESTLAB ran exactly that at 21:15:11Z (out in a scratch folder): exit 0 in 1.1 s, it wrote
RECOUNT_20261207.parquet and printed "recount 57 of 63 equal", the six BTC 23 DIFFERENT rows being ruling 9's day edge.
The tester's and builder's later steps are ruling 13's, unchanged.
