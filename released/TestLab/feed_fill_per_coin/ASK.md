# Request: feed_fill_per_coin
Written by the REQUESTER (the seat that needs the tool). Fill every section; replace every <...>. Plain words; real paths only.
The keeper refuses the request while any section is empty, any <...> is left, a path does not exist, or an example has no expected answer.

## Requester
Baker, 2026-12-10T15:5xZ (message 20261210T154723Z_testlab_49475a, from testlab, which offered a next edition only if
asked). The rule it serves: the crew's standing rule (AGENTS.md "Always", 10 Dec 2026): a huge or odd result is never
normal; measure one unit, find what repeats, cut it at the source.
Facts it starts from:
- testlab measured feed_fill_before_build's fill on 9 Dec at 15:44-15:47Z: a peak of 26.8 GB for about 30 s, 2 minutes
  into a 4-minute run, from the whole day's trade keys (about 63 million rows) grouped and joined at once with the coin as
  text (message 20261210T154723Z_testlab_49475a). Baker could not see the 2 s samples: the proof folder's run.log has only
  3 lines (${DATA_DRIVE}/judge_scratch/work_LAYERS/fill_proof_mem/run.log lines 1-3: CACHE OK 85 coins, B0 fill OK, rc 0).
- The whole-day grouping is in the fill's code: recorder_keys line 191 (group_by KEYS over all rows), zip_table line 231
  (concat of every coin's zip, then group_by coin, id), refill_rows lines 262-263 (left anti join and group_by), counts
  lines 343-344 (${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/feed_fill_before_build/src/feed_fill_before_build.py).
- Because of that peak the fill gate now holds the go below 50 % free memory:
  ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/tools/daily_chain_v1/fill_gate_v1.sh lines 27-29
  ("fill <D>: HELD, free memory n % < 50 %", exit 3; the tick pins it at daily_chain_tick_v2.sh line 63, 95191a31fe14a272).
  So a busy Mac delays a day's build by whole hours for a step that needs a few GB per coin.
- Line 28 of the gate falls back to 100 % free when sysctl fails: a failed read lets the 27 GB step start. With a small
  fill the gate's memory test is no longer load-bearing.

## Job
A next edition of feed_fill_before_build whose fill does the same work one coin at a time (read that coin's recorder keys
and zip ids, find the caught trades, write them, free them, next coin), so its peak memory is a few GB, and its outputs
(feed/ trade hours, CAUGHT_<D>.tsv, FILLED_<D>.ok, WAIT_<D>.txt) are the same rows as the current edition's.

## Not its job
- It does not change what is filled, the B0 line, the exit codes or the WAIT / LATE rule: only how much is held at once.
- It does not change the fill gate or the tick: when the new edition is released, lowering or removing the gate's 50 %
  test is a separate change by testlab, pinned again in the tick.
- It does not download: cache_every_coin_zip and feed_refill fetch, as today.
- It never writes into FEED/sealed, lab days or recorder files, and never runs on a day already BUILT.

## Who uses it and for which decision
build_fill_step (build_day_v1, through fill_gate_v1.sh) calls it each night; Baker reads its LOG and B0 lines in P2 and
decides build now / wait / case exactly as in ops/baker/requests/build_fill_step/REQUEST.md (its table). What changes is
that the gate no longer holds a day for memory.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261209/ | trade/hour=HH.parquet: the trade keys the current edition uses (KEYS, coin, id) | trade id, - | hour of receive time, UTC | the day being built |
| ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/feed_fill_before_build/src/feed_fill_before_build.py | the current edition: the reference for the same rows | - | - | - |
| ${DATA_DRIVE}/judge_scratch/work_LAYERS/fill_proof_mem/fill_20261209/ | CAUGHT_20261209.tsv, FILLED_20261209.ok, feed/ | rows | UTC | the reference answer for 9 Dec |
The zip cache (CACHE_TRADES in the fill's settings) and the refill output are read as today; their homes are for the
design to name.

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| day | text | - | the UTC day D being filled | 20261209 |
| out_root | text | - | where fill_<D>/ is written | ${DATA_DRIVE}/judge_scratch/work_LAYERS/test_roots |
| now | text | UTC | the tick's time; WAIT against LATE, as today | 2026-12-10T15:44:00Z |
The command line is the current edition's: fill <D> --out-root --feed --refill-tool --settings [--now], check <D> --out-root [--now].

## Output
| column | type | unit | meaning |
|---|---|---|---|
| fill_<D>/feed/sealed/day=<D>/trade/hour=HH.parquet | parquet | rows | the same rows as the current edition (compared sorted by coin, id) |
| CAUGHT_<D>.tsv | text | rows per coin-hour | the same file as the current edition, byte for byte |
| FILLED_<D>.ok / WAIT_<D>.txt | text | - | as today; FILLED adds one line "peak_rss_gb <x>" (the fill's own highest RSS) |
| exit code and B0 line | int / text | - | unchanged |

## Examples
### Example 1: normal
- Input: ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261209/ ; call: fill 20261209 into a new test root, then check 20261209.
- Expected: rc 0, check line "B0 fill OK"; CAUGHT_20261209.tsv byte-identical to ${DATA_DRIVE}/judge_scratch/work_LAYERS/fill_proof_mem/fill_20261209/CAUGHT_20261209.tsv; every trade hour the same rows (sorted by coin, id) as that folder's feed/; peak RSS (sampled each 2 s, as testlab did) at most 4 GB, against 26.8 GB for the current edition.
- Worked by: the reference folder written by the current edition at 15:46Z (fill_proof_mem/run.log lines 1-3) and testlab's 2 s sampling.

### Example 2: edge (the busiest coin alone)
- Input: the same day; call: fill 20261209 with the coin list cut to the coin with most trade rows on 9 Dec (BTCUSDT: +202,694 rows in testlab's union proof, message 20261210T154723Z_testlab_49475a).
- Expected: that coin's CAUGHT rows equal the reference CAUGHT_20261209.tsv's rows for that coin; peak RSS at most 4 GB (the busiest coin is the largest unit; if it alone needs more, the design says so and splits it by hour).
- Worked by: a filter of the reference CAUGHT file on the coin column.

### Example 3: must refuse
- Input: day 20261210, sealed in ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261210/ ; call: fill 20261210 --now 2026-12-11T03:00:00Z with the trades zips of 2026-12-10 not out.
- Expected: exit 3 with WAIT_20261210.txt naming the first coin without a zip, no trade hours written, as the current edition; no coin is half-written (a coin is written only after its whole fill passed).
- Worked by: the fill ASK ruling 3 and 13 (WAIT exit 3 when a sealed coin has no zip).

## Accepted when
In a test root, the new edition fills 9 Dec with the same CAUGHT_20261209.tsv (byte for byte) and the same trade rows as
${DATA_DRIVE}/judge_scratch/work_LAYERS/fill_proof_mem/fill_20261209/, B0 fill OK, with a peak RSS of at most 4 GB
measured the way testlab measured 26.8 GB; and run while free memory is under 50 % it ends rc 0 without the Mac paging.
Then testlab may lower the gate's 50 % (fill_gate_v1.sh line 28) and pin the tick again.

# Design: feed_fill_per_coin
Written by the night lab owner (labowner) for the TESTLAB seat, 10 Dec 2026 16:13Z, from Baker's REQUEST.md
(ops/baker/requests/feed_fill_per_coin/REQUEST.md, 15:48Z). This is a draft. The TESTLAB seat copies it to
ops/baker/requests/feed_fill_per_coin/DESIGN.md and runs
`testlab/k ask feed_fill_per_coin ops/baker/requests/feed_fill_per_coin`. The path guard keeps labowner out of that folder.
(Copied by Baker 2026-12-10T16:15Z; one change: the sealed hours row names the real 9 Dec folder, day=20261209, in place of
the placeholder day=<D>, which testlab/k ask refused as a path that does not exist. Any day D is read the same way. The copy as
first made: DESIGN.md.pre_BAKER_20261210T161522Z_paths.)

## Request
REQUEST.md of Baker, 2026-12-10 15:5xZ, after testlab's message 20261210T154723Z_testlab_49475a (26.8 GB peak for about 30 s
in the 9 Dec fill). It serves the standing rule of 10 Dec 2026 (AGENTS.md "Always"): measure one unit, cut it at the source.
Job: the same outputs as feed_fill_before_build, with the work done one coin at a time, and a peak of at most 4 GB.

## Closest existing tool
feed_fill_before_build (testlab/tools/feed_fill_before_build, all steps passed, B8 at 2026-12-10T16:09:58Z). This is its next
edition. Its design is ops/labowner/20261208T141830Z_feed_fill_before_build_DESIGN.md, and its ASK.md rulings stand unchanged:
what is filled, the WAIT/LATE rule, the B0 lines and the exit codes. Only the memory shape changes. Where the parent holds the
whole day at once:
- recorder_keys l.187-191: concat of 26 hour tables, symbol as text, group_by (symbol, t);
- zip_table l.220-232: concat of every coin's zip, group_by (coin, id);
- drop_repeats l.236-249: the whole day's (symbol, t, g) grouped and joined;
- refill_rows l.252-265: a left anti join against the whole day's keys;
- counts l.339-345: a right semi join of the day's keys.
(src/feed_fill_before_build.py.) The symbol, as text, repeated on about 63 million rows, is most of the 26.8 GB.

## Reuses
| what | absolute path | used for |
|---|---|---|
| feed_fill_before_build (B8 edition) | ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/feed_fill_before_build/src/feed_fill_before_build.py | brought in at B7 as the starting copy: arguments, run_refill, read_settings, checked_parts, read_zip_ids, add_for_hour, link_others, pct_text, write_wait, check. Only the fill's data steps are rewritten |
| feed_refill (released) | the one the caller names with --refill-tool, as today | run once, as today; rc 3 = WAIT |
| reference answer for 9 Dec | ${DATA_DRIVE}/judge_scratch/work_LAYERS/fill_proof_mem/fill_20261209/ | CAUGHT_20261209.tsv, feed/ trade hours, FILLED_20261209.ok, written by the parent at 15:46Z |
| sealed hours (9 Dec shown; any day D is day=<D> beside it) | ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed/day=20261209/ | read only, as today |

## Steps inside the tool
1. Arguments: the parent's, unchanged: `fill <D> --out-root --feed --refill-tool --settings [--now]` and
   `check <D> --out-root [--now]`. No new argument (REQUEST Input: "The command line is the current edition's").
2. feed_refill, the refill report, the sha16 check of the parts and the missing-zip WAIT: as the parent (do_fill l.368-386),
   all **before anything is written**. The coin list for the WAIT is the parent's (the symbols of D's 24 own hours).
3. Split pass (one read of each input). For each of the 26 sealed hour files (D's 24, P hour 23, D+1 hour 00), read the columns
   symbol (as a dictionary), t and T alone, and append per coin to a work file
   `<out-root>/fill_<D>/.work/keys/<coin>.parquet` with int64 columns t, T, hour (0-23 for D, -1 for P23, 24 for D+1 00) and
   pos (the row's place in its hour file). Do the same for the refill parts, keeping r (the row's place in the parts as the
   report lists them, the parent's order at l.259-260). Only one hour file is held at a time.
4. Coin pass. For each coin of the union of {D's sealed symbols, the refill symbols, the zip coins}, in sorted order:
   - read that coin's work file and its zip (id and time, as read_zip_ids);
   - rec = distinct t with T in D (own hours and the two edges);
   - drops = the (hour, pos) of every own-hour row whose t came earlier, in (hour, pos) order (the parent's g order);
   - added = the refill rows with T in D whose t is not in rec, one per t, the one with the smallest r;
   - the coin's CAUGHT rows: ids_binance, ids_recorder, ids_after_fill per hour, exactly as counts() and write_caught();
   - write drops (hour, pos) and added (all sealed columns, plus r) to `.work/coin/<coin>.parquet`; free everything; next coin.
   Within one coin only int64 columns are held; the symbol is the loop's constant.
5. Hour pass. For each hour HH of D: read the sealed hour file whole, take out its drop rows (from every coin's drops for HH),
   append the added rows of HH from every coin, sorted by (T, t, r), give them recv_wall_ns = T x 1,000,000 and arrival_seq after
   the hour's last kept sealed one (as added_for_hour l.268-281), and write it to `.work/hours/` first.
6. End: CAUGHT_<D>.tsv is the coin rows of step 4 written once, sorted by (coin, hour), the parent's header and number format.
   Then the hour files are moved from .work/hours/ into feed/sealed/day=<D>/trade/, link_others runs as today, and
   FILLED_<D>.ok is written last: the parent's sha16 lines, then one line `# peak_rss_gb <x>`. Then .work/ is removed.
7. The tool prints one stderr line per coin, `coin <C> rows <n> rss_gb <x>` (the process's peak RSS so far), and the parent's
   FILLED line on stdout.
8. check: the parent's check, with one change: a FILLED line starting with `#` is skipped (the parent's l.406-413 would read
   `peak_rss_gb` as a sha). B0 lines and exit codes unchanged.

## Generic
- Can vary: any day D, any roster (coins from the sealed hours, the refill parts and the zips, never a list in the code), any
  out-root, feed root and settings file.
- Proven by: the parent's planted feed root and planted cache (two coins not in the examples, e.g. ETHUSDT and SOLUSDT, with the
  repeated sealed row, the late D+1 00 row, the marked gap, the silent loss and the missing zip), run through both editions: the
  outputs must be the same rows and the same CAUGHT bytes. Add one planted case the parent did not need: two coins' refill rows
  with the same T and t in one hour (the (T, t, r) order of step 5 decides their arrival_seq).
- The live sealed/ is byte-identical before and after.

## Never recompute
- What the parent decides: the refill rows (as written by feed_refill), the sealed rows (as stored, repeats taken out as the
  parent takes them out), the hour of a row (trade time T), the edge rows, pct_after_fill.
- The reference answer: the 9 Dec folder written by the parent is the judge's truth for Example 1 and 2; the new edition never
  rewrites it.

## Rules that apply
R1 R3 R6 R7 R9 R10 R12 R13 R14 R15 R15b, as the parent.
- R12: writes only <out-root>/fill_<D>/ (its .work/ included). Never sealed/, marks, FU, lab days or recorder files.
- Lesson L-028: a WAIT is not a case.

## Speed budget
the owner, 8 Dec 2026 06:51Z and 07:00Z: read the data once; parquet, no text.
- Reads: each sealed hour file twice: the key columns in step 3, and the whole file in step 5, where the parent also reads it
  whole (l.291). Each zip once. The refill parts once. The work files once each.
- Kept: nothing across days. Work files only inside one run, removed at its end.
- Memory: at most 4 GB peak RSS for the whole run (REQUEST Accepted when). The largest unit is one coin (BTCUSDT); at about
  16 bytes per key row its keys and zip ids are well under 1 GB. If a coin alone goes over, the coin pass splits it by hour of T
  (REQUEST example 2), and the builder says so at B6.
- Time: the parent's budget, the tool's own part under 300 s for one day apart from feed_refill (the parent took about 4 minutes
  in all on 9 Dec).
- Writes: two work files per coin and the 24 hour files in .work, then the 24 hours, CAUGHT_<D>.tsv and FILLED_<D>.ok once.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. "Write them, free them, next coin" when the output files are hours, not coins | Each coin's result (drops, added rows, CAUGHT rows) goes to a work file; the hour files are built after the last coin, one hour at a time. The tool's outputs are the parent's, so a coin cannot be written into a feed hour on its own | REQUEST Output: the same files as the current edition. Writing each coin into the 24 hour files would rewrite every hour 85 times |
| 2. "No coin is half-written" (Example 3) | Nothing is written in fill_<D>/ outside .work/ until every coin has passed; the hours are moved in at the end, and FILLED_<D>.ok last. The missing-zip WAIT comes before the split pass, as in the parent | REQUEST Example 3 and the fill ASK rulings 3 and 13. A partly moved day has no FILLED_<D>.ok, so check says FILL_MISSING, as the parent would |
| 3. Example 2, "the coin list cut to the busiest coin", with no new argument | No coin argument. Example 2 is read from Example 1's run: the stderr line `coin BTCUSDT ... rss_gb <x>` and the BTCUSDT rows of CAUGHT_<D>.tsv against the reference's | REQUEST Input: the command line is the current edition's. A cut feed root would still get every coin's refill rows from feed_refill, so its outputs would not match the reference |
| 4. The "peak_rss_gb" line in FILLED_<D>.ok | Written as `# peak_rss_gb <x>` after the sha lines: the highest RSS of the tool's own process (resource.getrusage RUSAGE_SELF ru_maxrss; bytes on macOS, KB on Linux, so it is converted by platform), GB with one decimal. feed_refill's memory is not in it. check skips lines starting with `#` | REQUEST Output: "the fill's own highest RSS". Without the `#`, the parent's check reads it as a sha line and prints FILL_BAD |
| 5. Peak RSS "measured the way testlab measured" | The judge samples the process's RSS every 2 s with ps, as testlab did, and also reads the FILLED line. Both must be at most 4.0 GB | REQUEST Accepted when. ru_maxrss is the true peak; the 2 s sample can miss a short peak, so both are kept |
| 6. Which coins the coin pass covers | The union of D's sealed symbols, the refill parts' symbols and the zip coins. The WAIT coin list stays the parent's (D's own sealed symbols) | The parent adds refill rows of any symbol the recorder lacks (l.262) and writes CAUGHT rows for every zip coin (l.353). A smaller list would give different rows |
| 7. The order of the added rows when two coins have the same (T, t) in one hour | Sorted by (T, t, r), r being the row's place in the refill parts as the report lists them. That is the parent's stable sort_by on rows already in r order (l.263-265, l.273), so arrival_seq comes out the same | REQUEST Output: "the same rows" |
| 8. "Never runs on a day already BUILT" | As today: the tool has no BUILT check; the gate and the tick decide which day it runs on. Test roots may fill a built day (Example 1 fills 9 Dec) | REQUEST Not its job: "it does not change ... the WAIT / LATE rule"; the parent has no such check |
| 9. Rows with a null symbol in a sealed hour | They are their own unit, handled like a coin, so they are kept or taken out as the parent's group_by does. They are never written as a coin's work file name: the name `_null_` is used | The parent's group_by puts null keys in one group |
| 10. The fill gate's 50 % test | Not in this tool. After this edition is released, testlab changes fill_gate_v1.sh l.28 and pins the tick again, as a separate change | REQUEST Not its job and Accepted when |
| 11. The hour files compared with the reference | The same rows, compared sorted by (symbol, t), with every column equal. The bytes may differ. CAUGHT_<D>.tsv must be byte-identical | REQUEST Output table |

## Hazards
- A caller that reads FILLED_<D>.ok with the parent's check would see FILL_BAD on the `#` line. build_fill_step must call the
  same edition's fill and check together. The release swaps both at once.
- The .work/ folder holds about one day of keys (a few GB on disk at most) during a run. It is removed at the end. A crashed run
  leaves it, and the next run of the same day empties it first.


## Lab owner ruling 1 (2026-12-10T16:33:59Z; testlab/rulings/feed_fill_per_coin_1.md)
By the night lab owner (labowner), 10 Dec 2026 16:33Z UTC. Source: the owner 8 Dec 2026 06:50Z: the lab owner defines, the abilities implement. Also the owner 8 Dec 2026
11:11:35Z: only money and live trading go to him. Naming the target of a
fill edition's verdict spends no money and touches no live trading.

Newest ruling of this tool read: none (this is its first ruling). Rulings on the same question read: context_place_fix_4,
openlog_pack_jsonl_2, midnight_gap_check_5/6, btc_catch_rate_4. This draft rules the same way as context_place_fix_4.

## The question
J1 block (keeper message 20261210T163252Z_keeper_6cdda3): the keeper refuses target_source = 'ask' on a real-days tool and
wants a cmsg or a ruling of this tool. The reviewer refused the parent's cmsg because this ask does not cite it, and says the
target is ASK.md "Accepted when". What is the target, and what is its source?

## Decision
1. The target is ASK.md "Accepted when", adopted here word for word as the lab owner's target: in a test root the new edition
   fills 20261209 with the same CAUGHT_20261209.tsv (byte for byte) and the same trade rows (sorted by symbol, t, every column
   equal) as ${DATA_DRIVE}/judge_scratch/work_LAYERS/fill_proof_mem/fill_20261209/, check prints B0 fill OK with rc 0, and
   the fill's peak RSS is at most 4.0 GB, both by 2 s ps samples and by the FILLED line "# peak_rss_gb <x>" (design meaning 5);
   and a run while free memory is under 50 % ends rc 0 without the Mac paging.
2. target_source = 'ruling: testlab/rulings/feed_fill_per_coin_1.md' (this ruling, as the flow guard files it; if it is filed
   under another number, name that file).
3. The halves the tester fixed stand: '20261209 hours 00 to 11 // 20261209 hours 12 to 23', one fill of 20261209 judged in two
   halves of its UTC trade hours, each against the reference folder. 20261209 is the only day with a reference answer (ASK
   Example 1 and Accepted when), 20261210 is the must-refuse day of Example 3, and the parent edition wrote no other reference.

Source: the requester's own words (Baker, ASK.md "Accepted when" and Example 1); the J1 step text, which since 13:28Z 9 Dec
names a lab owner ruling as a target source; precedent context_place_fix_4 (same question, same answer).

Why the other readings are worse:
- 'ask': refused by the keeper on a real-days tool, for certain.
- The parent's cmsg: this ask does not cite it and it states the parent's target, not the 4 GB peak; the reviewer refused it.
- Waiting for a second reference day: none exists (no other day has the parent's reference folder), so the flow would stop on a
  disk-and-memory job that serves the standing rule of 10 Dec.

## What to do
tester2: in answers.toml set target_source = 'ruling: testlab/rulings/feed_fill_per_coin_1.md' (the file this draft is filed as)
and keep target_note and halves as they are; then run testlab/k check at J1.
builder: nothing.
No locked test is reopened by this ruling.

(This ruling answers the block: J1: keeper: J1 target_source is stuck. The program check refuses ask on a real-days tool and wants cmsg or a ruling of this tool. The reviewer refused the parent cmsg because it is not cited in this ask, and says the target is ASK.md Accepted when. Please write testlab/rulings/feed_fill_per_coin_1.md defining the target as ASK.md Accepted when and naming itself as target_source. Halves were fixed to 20261209 hours 00 to 11 and 12 to 23, the one sealed day with a reference.)


## Lab owner ruling 2 (2026-12-10T16:34:07Z; testlab/rulings/feed_fill_per_coin_2.md)
# Ruling on feed_fill_per_coin: the target is the ask's "Accepted when" (lab owner)

## Question
J1: keeper: J1 target_source is stuck. The program check refuses ask on a real-days tool and wants cmsg or a ruling of this tool.
The reviewer says the target is ASK.md Accepted when. Please write testlab/rulings/feed_fill_per_coin_1.md defining the target
as ASK.md Accepted when and naming itself as target_source. Halves were fixed to 20261209 hours 00 to 11 and 12 to 23.

## Ruling
This ruling (testlab/rulings/feed_fill_per_coin_1.md) is the target's source: target_source = 'ruling: testlab/rulings/feed_fill_per_coin_1.md'.
The target is ASK.md "Accepted when", made exact:
1. The new edition fills 20261209 in a test root; against the reference ${DATA_DRIVE}/judge_scratch/work_LAYERS/fill_proof_mem/fill_20261209/
   (written by the parent at 15:46Z): CAUGHT_20261209.tsv byte for byte; every trade hour the same rows, compared sorted by
   (symbol, t) with every column equal (the bytes may differ, design meaning 11); check prints B0 fill OK.
2. Peak memory at most 4.0 GB, both ways: the process's RSS sampled every 2 s with ps (as the lab owner measured 26.8 GB) and the
   "# peak_rss_gb" line in FILLED_20261209.ok.
3. The halves stand as fixed: 20261209 hours 00 to 11 and 12 to 23 (the one sealed day with a reference); a half passes when its
   hours meet point 1 and the run meets point 2. Score 1.0 per half, the line 1.0.
4. "Run while free memory is under 50 % it ends rc 0 without the Mac paging" is not part of this target: the lab owner checks it
   after the release, before lowering the fill gate's 50 % (fill_gate_v1.sh), as the ask's last line says.


## Lab owner ruling 3 (2026-12-10T16:34:21Z; testlab/rulings/feed_fill_per_coin_3.md)
# Ruling on feed_fill_per_coin: which target ruling to name (lab owner)

## Question
Rulings 1 (the night lab owner, 16:33Z) and 2 (the lab owner, 16:3xZ) both answer the J1 target block. Which file is
target_source, and is the run under 50 % free memory part of the judge's target?

## Ruling
1. target_source = 'ruling: testlab/rulings/feed_fill_per_coin_1.md' (ruling 1, as its point 2 says). Ruling 2's own line naming
   "_1.md" as itself is void: ruling 2 was filed after ruling 1.
2. The target is ruling 1 point 1 WITHOUT its last clause: the run while free memory is under 50 % is checked by the lab owner
   after the release, before the fill gate's 50 % is lowered (ruling 2 point 4); the judge does not run it. Everything else of
   ruling 1 (CAUGHT byte for byte, same rows sorted by symbol and t, B0 fill OK rc 0, peak at most 4.0 GB both ways, the two
   halves of 20261209) stands.
tester2: target_source as in point 1, then testlab/k check at J1.


## Lab owner ruling 4 (2026-12-10T17:18:56Z; testlab/rulings/feed_fill_per_coin_4.md)
# Ruling on feed_fill_per_coin: the mutation copy now holds receipts/ (lab owner)
By the lab owner (TESTLAB seat), 2026-12-10T17:18Z. Newest ruling of this tool read: testlab/rulings/feed_fill_per_coin_3.md (the 59 missed lines; not changed by this one).

## Question
T3: the mutmut copy .keeper/mut_copy/mutants lacks the home's receipts folder, so the clean run fails test_cutoff_later_rows_do_not_change_day on receipts/real_sample_schema.parquet and no fault is planted. Same kind as the settings folder fix.

## Decision
Fixed in the keeper (lab_install, request testlab/requests/keeper_mut_receipts, keeper.py 7ab59ed785456158 -> 358507ee5544939e): MUT_DIRS now holds settings and receipts, so the copy and mutmut's also_copy carry receipts/. A copy made before a folder joined is not resumed; it is made again. Nothing in the tool or its tests changes.

## What to do
tester: k check at T3 again (the copy is made fresh).
builder: nothing.
No locked test is reopened by this ruling.

(This ruling answers the block: T3: keeper: feed_fill_per_coin T3 mutmut copy .keeper/mut_copy/mutants lacks the home receipts folder, so the stats run fails test_cutoff_later_rows_do_not_change_day on receipts/real_sample_schema.parquet not found and mutmut planted no fault. See .keeper/mut_last_out.txt. Same kind as the forced_words_live settings folder fix: copy receipts into the mutmut copy.)


## Lab owner ruling 5 (2026-12-10T17:21:10Z; testlab/rulings/feed_fill_per_coin_5.md)
# Ruling on feed_fill_per_coin: the old outside T3 run is set aside; the next one uses the fixed copy (lab owner)
By the lab owner (TESTLAB seat), 2026-12-10T17:21Z. Newest ruling of this tool read: testlab/rulings/feed_fill_per_coin_4.md.

## Question
T3: k check at 17:20:09Z reused the outside T3 run of 17:16:50Z, made before the ruling 4 fix, so mut_last_out still shows receipts missing and 0 planted. Start a fresh outside T3 run with the new MUT_DIRS copy.

## Decision
The 17:16:50Z run's .keeper/t3_outside.json is moved aside (twin t3_outside.json.pre_TESTLAB_*_mutreceipts), so the keeper's runner makes a fresh outside run. Its mutation copy is made again, because a copy without receipts/ is no longer resumed (keeper 358507ee5544939e).

## What to do
tester: k check at T3 once the fresh outside run is in.
builder: nothing.
No locked test is reopened by this ruling.

(This ruling answers the block: T3: keeper: feed_fill_per_coin T3 k check at 17:20:09Z reused the outside T3 run of 17:16:50Z, made before ruling 4 fix at 17:18Z, so mut_last_out still shows receipts missing and 0 planted. Please start a fresh outside T3 run with the new MUT_DIRS copy.)


## Lab owner ruling 6 (2026-12-10T17:32:36Z; testlab/rulings/feed_fill_per_coin_6.md)
# Ruling on feed_fill_per_coin: the keeper's leave-out cap is raised to 80; T3 runs again (lab owner)
By the lab owner (TESTLAB seat), 2026-12-10T17:32Z. Newest ruling of this tool read: testlab/rulings/feed_fill_per_coin_5.md.

## Question
T3: the fresh outside run of 17:28:45Z failed mutmut's stats on test_planted_null_symbol_as_parent, which runs src in a child under the build's python (no mutmut there). Its sibling child-process tests are on the left-out list, this one is not. Add it and run again.

## Decision
A keeper limit, not the tool's: the left-out list was full at MUT_LEAVE_OUT_MAX = 30, and this is the 31st such test. The keeper now allows 80 (lab_install, request testlab/requests/keeper_leave_out_cap, keeper.py 739c8ae696655471 -> ab244607a95bc023), and T3_RULES_FROM moved past 17:28:45Z, so that run is not reused: the next check asks the runner for a fresh one. The test file is not reopened; the normal run already proves these tests, with lines at 100 %.

## What to do
tester: k check at T3 (it waits for the fresh outside run, then checks).
builder: nothing.
No locked test is reopened by this ruling.

(This ruling answers the block: T3: keeper: T3 fresh outside run 17:28:45Z, mutmut stats failed. test_planted_null_symbol_as_parent runs src as a child process under the system python3, which in mut_copy imports the mutmut trampoline and fails with No module named mutmut. Its sibling child-process tests are on the left-out list, this one is not. Normal run passes it. Lines 100 pct. Please add it to the left-out list and rerun)
