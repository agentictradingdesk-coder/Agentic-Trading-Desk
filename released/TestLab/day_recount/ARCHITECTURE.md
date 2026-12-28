# ARCHITECTURE: day_recount V0.1 (BUILDER7, 8 Dec 2026; status: DRAFT)

## 1. Identity
| field | value |
|---|---|
| tool | day_recount (testlab/tools/day_recount), V0.1, test lab, owner seat BUILDER7, status DRAFT |
| reviewers | tester7 T1-T3, judge J1 (testlab/keeper/flow_one.toml) |
| asked by | baker, ASK.md; the owner ("Okay, let's do all of those", 07:52Z); design and rulings 1-2 by the lab owner (testlab/rulings/day_recount_1.md, _2.md); decisions held by ruling 3/4 (testlab/rulings/day_recount_3.md, under the owner's) |
| related | reads BUILT_D.ok, the PRICE part through lab3 bins.py read_bins and days.py Days (check purpose), the recorder trade parquet (Mac or SEAGATE8 tars), UNION_D_D.tsv; read by Baker at P3 Q3 |

## 2. Purpose and scope
2.1 Question: for a built day D, do the PRICE part's 3 s bins of a fixed sample of coin-hours equal the same bins made again from the recorder's raw trades by this tool's own code (ASK.md Job, SCOPE.md).
2.2 Not done (SCOPE.md): rebuild or correct anything; use the build's code (lab/prices.py, the PX3S writer) for the raw side; list lab days or the archive, or unpack a whole tar; read a day not built or held back; the feed day's gap rows (midnight_gap_check); choose the sample or name a coin; change raw data; write text as output.
2.3 Users: the procedure keeper runs it at P3 Q3 (09:30Z once D is built) as Tally's recount; Baker reads RECOUNT_D.parquet and the printed line.
2.4 Done: the tester's tests pass, including the ask examples (6 Dec Mac, 25 Nov day tar, 31 Oct hour tar, 22 Oct NO_RAW, 7 Dec refused) and the planted raw copies (one price changed: exactly the bins holding it DIFFERENT; one trade removed: n changes), ASK.md Generic.

## 3. Requirements
| id | the tool must (tests: tester7, T2) |
|---|---|
| F1 | refuse a day with no BUILT_D.ok: "D not built: no BUILT_D.ok; nothing recounted", exit 3, nothing written |
| F2 | refuse a day the Days check reader refuses: "refused: held-back data", exit 3, nothing written |
| F3 | read the sample parquet (coin, hour); no coin name in the code (R7) |
| F4 | find each raw hour file in order: --feed-root day folder, day tar, hour tar; a tar member by its name alone |
| F5 | NO_RAW (never EQUAL) when no raw is found, or UNION_D_D.tsv is missing or does not name root feed for the coin's trades file; reason in raw_source |
| F6 | make the raw 3 s bins with its own code from X = MARKET trades (decisions.toml) |
| F7 | read the build's bins through read_bins, sha16 checked by the reader, never rebuilt |
| F8 | compare bin by bin on te: n, tl, px, hi, lo exact; buy_usd, sell_usd within 1e-9 relative; a bin on one side only is a difference; a differing bin holding non-MARKET raw trades gets that reason |
| F9 | write RECOUNT_D.parquet once, one row per (coin, hour, field), columns of answers.toml output_row, receipt fields in file metadata; never overwrite |
| F10 | print "recount N of N equal" or each DIFFERENT and NO_RAW row |
Non-functional (ASK.md Speed budget): one coin-hour under 1 s; 3 coins x 3 hours under 15 s; an archived day adds the member reads; limit 300 s. 1 core. A re-run gives the same rows in the same order (only started_utc and run_s in metadata change). Availability N/A (not a service).
Constraints: testlab/.venv, pyarrow 25.0.0; imports set at B4 (ruling 5): argparse, sys, pathlib, tarfile, importlib, json, time, pyarrow, pyarrow.parquet, pyarrow.compute, pyarrow.csv.
Owner laws: RULES.md R1, R3-R7, R9-R16, R15b (set at B2); REAL DATA rule; speed (read once, parquet only).

## 4. Context
BUILT_D.ok + sample parquet + lab_days PRICE (read_bins) + recorder trades (Mac / day tar / hour tar) + UNION_D_D.tsv -> [day_recount] -> --out/RECOUNT_D.parquet + one printed line -> Baker (P3 Q3, P5). Contracts: answers.toml (B5); decisions.toml.

## 5. Data
5.1 Inputs (all arguments, read only, never copied; answers.toml input):
| input | argument | form as stored | checked before start |
|---|---|---|---|
| sample | --sample | parquet: coin text (BTC), hour int 0..23 | exists, both columns, hours 0..23, else exit 2 |
| built marker | --built-root/BUILT_D.ok | tab text, '#' header lines, then PART and sha16 per line (BUILT_20261206.ok) | present, else F1; the PRICE line's sha16 kept for the receipt |
| build bins | --lab-days, --lab3-code | read_bins(Days(root, 'check'), D, coins, fields): te, tl int64 us; px, hi, lo, buy, sell float64; n int32 | the reader's own sha16 check |
| raw trades | --feed-root, --archive-root | parquet sealed/day=D/trade/hour=HH.parquet: symbol, t, p_m, p_e, q_m, q_e, T (ms), m, X, types as stored (receipts/real_sample_schema.parquet) | read with columns and a symbol filter |
| union | --union-root/UNION_D_D.tsv | tab text: venue, name, root, bytes, mtime_ns (UNION_20261206_20261206.tsv) | missing: NO_RAW |
5.2 Output: --out/RECOUNT_D.parquet, columns day, item, build_value, recount_value, diff, status, raw_source, bins_equal, first_diff_te, first_build, first_recount, reason; keys day, item; metadata day, sample_sha16, built_marker, price_index_sha16, rows, rows_equal, rows_different, rows_no_raw, started_utc, run_s (answers.toml).
5.3 Time: UTC. Raw T is ms since 1970, compared as us (T x 1000) with te and tl. A bin with end e holds trades with T in [e - 3 s, e). Day D holds bins ending in (D 00:00, D+1 00:00] (the guard day edge). Hour HH = bins ending in (HH:00, HH+1:00], i.e. trades with T in [HH:00, HH+1:00), taken from raw hour files HH and HH+1 only, D+1 hour 00 for hour 23; hour file HH-1 is never read, because every sealed hour file holds only the trade times of its own hour (ruling 10, testlab/rulings/day_recount_10.md; ruling 12). Each file is looked for in the Mac day folder, the day tar, the hour tar; only a missing HH gives NO_RAW, a missing HH+1 is named in reason (ruling 13, testlab/rulings/day_recount_13.md). Raw symbol = coin + --quote (a required argument, no default; no coin or quote string in src, R7; ruling 5, testlab/rulings/day_recount_5.md); the union trades file is the one of that symbol. This replaces the design's step 3 line ("3 s before the hour from the previous file"); ruling 8's HH-1 change is withdrawn by ruling 10.
5.4 Empty and refused: no raw or union not feed: NO_RAW, build_value and recount_value null, nothing compared; all bins equal: EQUAL with first_* null; a refusal: message on stderr, exit 3, no file.

## 6. Design
6.1 Layers (calls go down only):
| layer | functions | job |
|---|---|---|
| L2 readers | read_sample, read_built, read_union_root, find_raw_hour (Mac, day tar, hour tar member by name), read_raw_trades, load_lab3 (importlib from --lab3-code), read_build_bins | values as stored, with their source |
| L3 compute | raw_bins, hour_window, compare_field | no reads, no writes |
| L4 writers | write_recount (parquet with metadata, never overwrite), summary_line | one output |
| L5 entry | main | arguments, refusals, exit codes |
6.2 Flow: parse arguments -> BUILT_D.ok or refuse -> sample -> load lab3 Days(check), refuse held-back -> per coin: union root -> per hour: raw files HH, HH+1 -> raw_bins -> read_build_bins once per coin, kept to the hour window -> per field compare_field -> rows -> write -> print.
6.3 Quantity register:
| quantity | defined in | source |
|---|---|---|
| raw bin (n, px, hi, lo, tl, buy_usd, sell_usd) | raw_bins | decisions.toml a raw 3 s bin; which raw trades count |
| bins of a sampled hour | hour_window | decisions.toml the bins of a sampled hour HH |
| bin equal, status | compare_field | decisions.toml when a bin is equal; one output row |
| raw found or NO_RAW | find_raw_hour, read_union_root | decisions.toml where the raw is read; when the recorder is the raw |
6.4 One process, no threads, no subprocess.
6.5 Exit codes: 0 written; 2 bad or missing argument or sample, or output exists; 3 refused (not built: no marker, or a PRICE part the Days check reader cannot open, NotBuilt, StaleInput, BlockChanged, "D not built: PRICE part not readable (reason); nothing recounted", ruling 13; or held-back).
6.6 Speed: each raw hour file read once with 9 columns and a symbol filter for the sampled coins; a tar member streamed by name into memory; read_bins once per coin.
6.7 Rows sorted by coin, hour, field in the fixed order n, px, hi, lo, tl, buy_usd, sell_usd; fixed types; wall clock only in metadata.
6.8 Extension N/A: one job.

## 7. Interfaces
The command in answers.toml (testlab/.venv/bin/python -B testlab/tools/day_recount/src/day_recount.py --day YYYYMMDD --sample ... --built-root ... --lab-days ... --lab3-code ... --feed-root ... --archive-root ... --union-root ... --quote USDT --out ...). TOOL.json N/A: the lab card holds the command.
The card's one command (answers.toml command), word for word:
```
testlab/.venv/bin/python -B testlab/tools/day_recount/src/day_recount.py --day YYYYMMDD --sample ops/baker/recount_sample.parquet --built-root ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built --lab-days ${HOME_DIR}/volat_store/lab_days --lab3-code ${HOME_DIR}/volat_release/Metric_Production/price/current/tree/team/LAB3/code --feed-root ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed --archive-root /Volumes/SEAGATE8/volat_archive/feed_v2 --union-root ${DATA_DRIVE}/feed_union_y26 --quote USDT --out ops/baker/recount (every root an argument, R13, ask Generic: "the roots as arguments"; --quote required, no default, the quote of the recorder symbols, symbol = coin + quote, R7, ask ruling 5; read_bins and Days are loaded by importlib from --lab3-code, never copied, and lab/prices.py is never loaded, ask Never recompute; exit 0 on a run that writes its parquet, exit 2 on a bad or missing argument or sample, exit 3 on a refusal: not built (no marker, or a PRICE part not readable) or held-back, nothing written, ask ruling 13) Real values: --day 20261207 --sample ops/baker/recount_sample.parquet (sha16 c73a78d7f06c227d); BUILT_20261207.ok in --built-root names PRICE 28a86b27c7fbe391; every root as in the command above, read only; --out is the trial's own folder.
```
src/ holds one file, src/day_recount.py.

## 8. Implementation
Python 3.11 (testlab/.venv), pyarrow 25.0.0 (pq.ParquetFile(...).read(columns=...), pc.call_function for compute), tarfile getmember/extractfile, pyarrow.csv for the tab files, importlib for lab3 code. R13: every root an argument, with for every open, no bare except, -B, ruff and pyright clean. Shared code N/A (testlab/base empty).

## 9. Where everything is placed
Home testlab/tools/day_recount: ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, src/day_recount.py, tests/. Outside: inputs and --out from arguments; no cache on disk, no scratch extraction (members read in memory).

## 10. Settings
N/A: all arguments (R7, R13).

## 11. Running it on the Mac
N/A: run directly at P3 Q3, seconds.

## 12. Tests
Tester7's tests at T2: ask examples 1-3, test_real_* on the real_sample store with the day edge (hour 23 and hour 00). Proof of meaning: planted raw copies (one price changed, one trade removed) must turn exactly the bins holding them DIFFERENT (ASK.md Generic); two coins and one hour not in the examples on 6 Dec. Guards: paths at B7 level 1, mutants at T3. Change gate N/A (first edition).

## 13. Release and install
N/A: test lab tool; B8 registers it.

## 14. Operations
Watch the exit code, the printed line and the metadata counts. Runbook: the section 7 command for D after BUILT_D.ok.

## 15. Safety
Raw data and lab days read only; never overwrites; writes only RECOUNT_D.parquet in --out; refuses before any read of a day not built or held back.

## 16. Documents of the tool
ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml.

## 17. Decisions (each in decisions.toml; source: ruling: testlab/rulings/day_recount_3.md, D4 ruling: testlab/rulings/day_recount_10.md, D10 also ruling: testlab/rulings/day_recount_13.md)
| id | decision |
|---|---|
| D1 | recount the PRICE 3 s bins, fields n, px, hi, lo, tl, buy_usd, sell_usd; no gap files |
| D2 | sample = the --sample parquet, kept by Baker; no coin in the code |
| D3 | raw bin: end = next multiple of 3 s after T; px last by T then t; buy_usd where m false, sell_usd where m true |
| D4 | hour HH = bins ending in (HH:00, HH+1:00], raw by T from files HH and HH+1; HH-1 is never read (every sealed hour file holds only its own hour's trade times); only a missing HH gives NO_RAW |
| D5 | X = MARKET only; a differing bin with other X named with that reason |
| D6 | n, tl, px, hi, lo exact; buy_usd, sell_usd within 1e-9 relative; one side only is a difference |
| D7 | raw order: Mac day folder, day tar, hour tar, member by name; none: NO_RAW |
| D8 | the recorder is the raw only when UNION_D_D.tsv names root feed; else NO_RAW |
| D9 | one row per (coin, hour, field); build_value, recount_value = bins on each side |
| D10 | not built (no marker, or a PRICE part the Days check reader cannot open) or held back: refused, exit 3, nothing written |

## 18. Words used
D: the built day, YYYYMMDD. bin: 3 s, named by its end te. coin-hour: one sample row. raw: the recorder's trade parquet. build: the PRICE part read through read_bins. union root: the root column of UNION_D_D.tsv for the coin's trades file. EQUAL, DIFFERENT, NO_RAW: as in 5.4 and decisions.toml.

## 19. Risks, open questions, what to revisit
| item | kind | who |
|---|---|---|
| decision sources: ruling 4 (testlab/rulings/day_recount_3.md); the hour edge: ruling 10 (testlab/rulings/day_recount_10.md) withdrew ruling 8, HH-1 is never read; a PRICE part not readable: ruling 13 (testlab/rulings/day_recount_13.md); no open meaning left | closed | lab owner |
| which UNION row is "that coin's trades file" (the name pattern, e.g. trades_BTCUSDT_D.csv.gz, is not seen in the first rows read) | risk | B7, from the real file |
| tomllib dropped from the B4 list and the quote made the --quote argument by ruling 5 (testlab/rulings/day_recount_5.md) | closed | lab owner |
| SEAGATE8 and the Mac sealed folder may sit outside the sandbox at test time | risk | owner |
| the build side runs lab3 code by importlib from --lab3-code; Days may refuse a day after working_last even for 'check' | risk | tester7 at T2 |

## 20. Release checklist
N/A: not released; the keeper's steps stand in for it.
