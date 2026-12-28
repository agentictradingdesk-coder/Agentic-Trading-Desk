# Request: news_drift_v1_1
Written by the TESTLAB seat for the owner (no other seat requested it). Plain words; real paths only.

## Requester
TESTLAB, 2026-12-09 05:05Z. (2026-12-08T22:03:34Z). This version exists because news_drift V1.0 (released ~/volat_release/TestLab/news_drift/NEWS_DRIFT_V1_0) cannot give a usable table on the real 116 days, found by TESTLAB's autopsy on 9 Dec 2026 04:42-05:05Z:
- Every 15-minute GDELT batch holds a kept story: per coin and day about 3,400 P3 stories, 35 to 140 P2 and 6 P1, 99% of them MARKET (V1.0 run on 20251011..20251020: 466,908 events, 864 distinct first-known times in 9 days = one every 15 minutes). So V1.0's control 1, minutes with no kept story within 60 minutes, is empty (MATCHED 0 rows), every excess is empty and no cell can pass.
- BIG_FALLS lists hundreds of stories per fall (42,254 rows in 9 days).
- The full run did not fit: about 0.2 GB per day (9 days 1.8 GB, 17 days 3.4 GB); stopped at a 10 GB cap after 896 s.
The tool did what its request said; the request (TESTLAB's) assumed sparse news. V1.0's outputs on two slices are kept as the "before": ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_drift_v0_1/v1_0_slices.

## Job
The same as news_drift V1.0 (its request: ${HOME_DIR}/dev/AI_Trading_Team/testlab/asks/news_drift_pack/REQUEST.md, every part not named here unchanged), with four changes:
1. Events are the stories whose best level known at the checkpoint is P1 or P2. A checkpoint whose best level is P3 only is not an event; it is counted (never silent).
2. Control 1 becomes every minute end of the asked days for the same coin and half (no news filter, because a news-free minute does not exist in this feed), in the state the cell's direction gives, signed in that direction. Minutes whose prior or forward move is not measurable are left out and counted.
3. Each TABLE cell also gives n_batches per half: the number of distinct clock times (t_c) among its events, because stories of one 15-minute batch share one price path.
4. BIG_FALLS lists only P1 and P2 stories known in the 6 hours before a fall, and gives per fall the count of P3 stories in the same 6 hours.
And it must run the full 116 days and five coins within the speed and memory line below.

## Not its job
- Everything V1.0's request lists as not its job (no new labels, no live warning, no trading, no day outside guard_v9g ALLOWED_CD or on or after 2026-06-01, BIG_FALLS is a description, not a test).
- It does not change news_class's levels: P1, P2, P3 are read as stored.

## Who uses it and for which decision
As V1.0: STRATEGY (Sleuth) in the news step of every case; TESTLAB reports the table to the owner, who decides whether news earns a live warning.

## Data it reads
The same four sources as V1.0, unchanged:
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed | as V1.0 (item_id, coin, stream, kind, level, cluster_id, n_sources, known_at_utc, title, ...) | as V1.0 | known_at_utc int64 microseconds, when we could first read the row | guard_v9g ALLOWED_CD |
| ${HOME_DIR}/volat_store/news_class_v1/packs/news_v4 (through the reader ${HOME_DIR}/volat_release/Live/news_class/current/tree/team/LAYERS/tools/news_reader_v3, for_root ${HOME_DIR}/volat_store/news_class_v1/frozen_root/volat-agent/forensics) | GDELT tone per item | GDELT tone | as V1.0 | ALLOWED_CD |
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/story_states_v0_1/picture_v1/cont_model_v1/plan_ab/MODEL1/tool_v4/guard_v9g.py | prices(coin, t_from, t_to) | log price | 3-second bin END, unix s | ALLOWED_CD |
| ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/PASS_LINE_20261207T172455Z.txt | cost 0.17% round trip (HYPE 0.13%) | percent | - | - |
The caches V1.0 made (${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_drift_v0_1/cache, class and tone per day, named by the input's sha16) are complete for all 116 days and are read as they are.

## Input
As V1.0: coins, ref-coin, days, class-root, guard, class-code, reader-home, for-root, packs, cost-line, cache, out (the same command with the new tool's path).

## Output
As V1.0, with these changes:
- EVENTS.parquet: the same columns; only checkpoints with level_at P1 or P2.
- TABLE.parquet: the same cells and columns, plus n_batches_h1 and n_batches_h2 (distinct t_c among the cell's events with a measurable move, per half); "matched" and "excess" now use control 1 as defined in the Job; ctrl2 (the neutral placebo) as V1.0, from the P1/P2 events with direction none.
- MATCHED.parquet: the control 1 pools as defined in the Job: coin, half, direction, state, horizon_min, n_minutes, mean_signed_cu, mean_abs_cu, plus n_left_out (minutes not measurable).
- BIG_FALLS.parquet: the same columns, only P1/P2 stories, plus n_p3_6h (P3 stories known in the 6 hours before the fall).
- COUNTS.parquet: as V1.0, plus checkpoints_left_out_p3_only and control1_minutes_left_out.

## Examples
Each example: a real file, the exact call, the expected answer, and how the answer was worked.

### Example 1: normal
- Input: ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed ; call: coins BTC,ETH,SOL,HYPE,ZEC ; days 20251011..20251020 (9 allowed days)
- Expected: (the R0 answer, structure only, lab owner ruling news_drift_v1_1_2) five parquet files, EVENTS, MATCHED, TABLE, BIG_FALLS and COUNTS, plus the receipt. Every EVENTS row has level_at P1 or P2, never P3. A MARKET story gives one row per asked coin for each kept checkpoint (0, 15, 30). cost_bps is 17 for BTC, ETH, SOL and ZEC and 13 for HYPE. half is H1 on every row (all nine days are in H1), so every n_h2 and n_batches_h2 is 0. In every cell n_batches is at most n, per half. excess = the cell mean minus the control 1 mean of the same coin, half, direction, state and horizon. Control 1 counts minute ends of the asked allowed days only, so its n_minutes for one coin and half is at most 12,960 (9 x 1,440), minus the minutes left out (n_left_out). TABLE adds n_batches_h1 and n_batches_h2; MATCHED adds n_left_out; COUNTS adds checkpoints_left_out_p3_only and control1_minutes_left_out.
- Values, checked at T2 and V1 (not an answer fact at R0; ruling news_drift_v1_1_2 point 1): EVENTS has 7,513 rows (level P1 510, P2 7,003; BTC 3,647, ETH 1,196, HYPE 836, SOL 1,043, ZEC 791). The TABLE cell cut ALL, checkpoint 0, state flat, direction down, horizon 60, coin BTC: n_h1 201, n_h2 0, mean signed 0.3421 cost units in H1, n_batches_h1 142; control 1 for BTC, H1, down, flat, 60 minutes: n_minutes 7,818, mean signed 0.0727, so the excess in H1 is 0.2694; control 2 (BTC P1/P2 stories with direction none at checkpoint 0, put in the state direction down gives, flat): n 341, mean signed 0.3473.
- Worked by: TESTLAB on 9 Dec 2026 05:01-05:05Z with separate code: the EVENTS rows are V1.0's stored EVENTS of the same call (${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_drift_v0_1/v1_0_slices/days_20251011_20251020/EVENTS.parquet) filtered to level_at P1 or P2; the cell mean is the mean of signed_cu_60 over those rows (empty values left out); control 2 recomputed from the same rows (state from prior_bps x -1 against cost 17); control 1 from guard_v9g.prices through V1.0's Prices class on the 12,960 minute ends of the 9 days (prior over 900 s, move over 3,600 s, minutes with either not measurable left out).

### Example 2: edge (a story that becomes P1 only at its last checkpoint)
- Input: ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed ; call: coins BTC,ETH ; days 20260217
- Expected: (the R0 answer, structure only, ruling news_drift_v1_1_2) story 85e724249be0c878 gives no EVENTS row at checkpoints 0 and 15 (its best level known there is P3) and exactly two rows at checkpoint 30 (BTC and ETH, level_at P1), with the V1.0 values of that checkpoint. Its checkpoints 0 and 15 each add 1 to checkpoints_left_out_p3_only: a story checkpoint is counted once, not once per coin. The 24-hour horizon follows V1.0 meaning 7: when t_c + 1440 min reaches a day the guard refuses, move_bps_1440 and the 1440 cost-unit columns are empty, why_not_1440 holds the guard's reason, the row is counted, never 0, never filled.
- Values, checked at T2 and V1 (not an answer fact at R0; ruling news_drift_v1_1_2 point 1): story 85e724249be0c878 (the Strait of Hormuz story, MARKET, POLITICAL, kind 11, direction down) is P3 at checkpoints 0 and 15 and P1 at checkpoint 30. So checkpoints 0 and 15 give no EVENTS row and are counted in checkpoints_left_out_p3_only; checkpoint 30 gives the two rows V1.0 gave there: t_c 1771328700, breadth 3 large, n_items 3, tone_mean -3.462, level_at P1; BTC prior -24.5, state with, move_60 +64.8 (signed -3.81), move_240 -108.5 (signed +6.38); ETH prior -19.1, with, move_60 +39.1 (-2.30), move_240 -63.5 (+3.73); move_1440 not measurable for both (the price range reaches 2026-02-18, a day that is not allowed), counted, never filled.
- Worked by: V1.0's request example 1 (worked by hand by TESTLAB on 8 Dec 2026, checked at T2 and V1 of news_drift), with the P1/P2 rule of this version applied: only its checkpoint 30 is P1.

### Example 3: must refuse
- Input: day 20251013 (in the range of example 1 but not in guard_v9g ALLOWED_CD) ; call: coins BTC,ETH,SOL,HYPE,ZEC ; days 20251013
- Expected: (the R0 answer, ruling news_drift_v1_1_2) exit 2, the refusal names 20251013 as not an allowed day, nothing is read and no output folder is written.
- Values, checked at T2 and V1 (ruling news_drift_v1_1_2 point 2): refused with exit 2 and the message "REFUSED: day 20251013 is not an allowed day (guard_v9g ALLOWED_CD) for BTC,ETH,SOL,HYPE,ZEC"; nothing read, no output folder written.
- Worked by: V1.0's own run of this call on 9 Dec 2026 just before 05:01Z (exit 2, that message, no output folder); rule R12.

## Accepted when
1. The tester's own tests, written from this page before reading the code, give the three examples exactly (counts exact; values to 0.1 bps and 0.0001 cost units).
2. On the call of example 1, EVENTS equals V1.0's stored EVENTS rows with level_at P1 or P2, cell by cell, after sorting both by story_id, coin and checkpoint_min.
3. Three TABLE cells drawn at random on the full run are recounted by the tester's own code to the same n, n_batches, mean, control 1 and control 2 per half.
4. The full run, 116 allowed days and five coins, with the caches present: at most 300 s and at most 4 GB peak memory (the whole process tree), measured on the real run and written in the receipt; not a two-day proxy.
5. BIG_FALLS on the full run holds no P3 story, and every fall row gives n_p3_6h.

# Design: news_drift_v1_1
Written by the LAB OWNER (TESTLAB seat) from the requester's REQUEST.md.

## Request
REQUEST.md of TESTLAB (for the owner), 2026-12-09 05:05Z: news_drift V1.0 with events at P1/P2 only, a control 1 that exists in a feed with news every 15 minutes, a batch count per cell, BIG_FALLS without P3 stories, and a full run that fits 300 s and 4 GB.

## Closest existing tool
news_drift V1.0 (released ${HOME_DIR}/volat_release/TestLab/news_drift/NEWS_DRIFT_V1_0, lab home ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/news_drift): it is this tool, but on the real 116 days its control 1 is empty (no minute is 60 minutes away from a kept story), so no cell can pass, and its full run needs about 23 GB. This version starts from its code and changes only what the request names.

## Reuses
| what | absolute path | used for |
|---|---|---|
| news_drift V1.0 code | ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/news_drift/src/news_drift.py | the starting code: admit, caches, stories, checkpoints, prices, table, falls, receipt (copied into the new home, then changed) |
| news_drift V1.0 caches | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_drift_v0_1/cache | class rows and tone per day for all 116 allowed days, read as they are (same names, same sha16 keys) |
| news_drift V1.0 outputs on two slices | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_drift_v0_1/v1_0_slices | the "before" for acceptance 2 (EVENTS of 20251011..20251020 filtered to P1/P2) |
| guard_v9g | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/story_states_v0_1/picture_v1/cont_model_v1/plan_ab/MODEL1/tool_v4/guard_v9g.py | ALLOWED_CD, COINS, prices (as V1.0) |
| news_class history output | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed | the class rows when a cache is missing (as V1.0) |
| news_class release | ${HOME_DIR}/volat_release/Live/news_class/current/code/adapters_v1.py | tone per item when a cache is missing (as V1.0) |
| news reader | ${HOME_DIR}/volat_release/Live/news_class/current/tree/team/LAYERS/tools/news_reader_v3 | as V1.0 |
| reader roots | ${HOME_DIR}/volat_store/news_class_v1/frozen_root/volat-agent/forensics | as V1.0 |
| GDELT packs | ${HOME_DIR}/volat_store/news_class_v1/packs/news_v4 | as V1.0 |
| cost line | ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/PASS_LINE_20261207T172455Z.txt | 17 bps, HYPE 13 bps (as V1.0) |
| V1.0 request and design | ${HOME_DIR}/dev/AI_Trading_Team/testlab/asks/news_drift_pack | every meaning not changed here |

## Steps inside the tool
1. Admit: as V1.0 step 1 (refusals before any read, R12).
2. Day by day, one day at a time: class rows and tone from the cache (V1.0 steps 2-3), stories and checkpoints (V1.0 steps 4-5); keep only checkpoints whose level_at is P1 or P2, count the P3-only ones; keep per day only the event rows and, for BIG_FALLS, the first-known times of P3 stories per coin (an int64 array). The day's class rows are dropped before the next day is read.
3. Prices: for every coin and allowed day, guard_v9g.prices once (V1.0 step 6), kept as float64 minute arrays (shared by events, control 1 and falls).
4. Moves of the events: as V1.0 step 6.
5. Control 1: per coin, every minute end of the asked allowed days; prior over 900 s and moves over 60, 240 and 1440 min from the step 3 arrays; a minute whose prior or move is not measurable is left out and counted; grouped by half, direction (signed both ways and none), the state that direction gives, and horizon -> MATCHED.parquet (with n_left_out).
6. Table: as V1.0 step 8 on the step 2-4 events, with matched and excess from step 5, plus n_batches per half (distinct t_c among the cell's events with a measurable move); the pass line of meaning 5 below.
7. Biggest falls: as V1.0 step 9, listing only P1/P2 stories, and per fall n_p3_6h from the step 2 arrays.
8. Write EVENTS, MATCHED, TABLE, BIG_FALLS, COUNTS once at the end, plus the receipt with the measured seconds and peak memory of the whole run.

## Generic
- Can vary: any coin of guard_v9g.COINS, any allowed day or range, any class_root made by news_class history_run_v1.py, the cache and out folders; no coin name, day, story id or path inside the code (R7, R13).
- Proven by: the three examples (five coins on 20251011..20251020; BTC and ETH on 20260217; a refused day), a run not in the examples (SOL and HYPE on 20260120, H2) recounted by separate code for three events and its control 1 pool, and the full run of acceptance 4.

## Never recompute
- coin, stream, kind, level, cluster_id, n_sources and known_at_utc: as news_class stored them; P1, P2, P3 as stored, never re-judged.
- GDELT tone: as the reader returns it, or as V1.0's tone cache holds it.
- Prices: the lab's mids through guard_v9g.prices only.
- Cost: 17 and 13 bps from the cost line.

## Rules that apply
R1 R2 R3 R4 R5 R6 R7 R8 R9 R10 R11 R12 R13 R15 R15b R16 and REAL DATA, ALWAYS; lessons L-038 (a heavy run never goes uncapped: the tester's full run is under a memory and time cap) and L-191 (a speed test on a planted world does not prove the full run; and a control that needs quiet moments is checked on the real density first).

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text (rules R15, R15b).
- Reads: the class cache per day with the columns named (V1.0's), the tone cache per day, guard_v9g.prices once per coin-day; each read once, every output made from that read (R15b).
- Kept and reused: V1.0's caches, unchanged; no new cache.
- Shared work computed once: the minute price arrays per coin-day (events, control 1, falls).
- Writes: the five parquet files and the receipt, once at the end.
- One unit (one day, five coins): V1.0 on 20251011..20251020 with caches: 9 days in 10 s and 1.8 GB, 17 days in 15 s and 3.4 GB (TESTLAB, 9 Dec 2026 04:58-04:59Z), so about 0.6 s a day; its memory came from keeping all P3 events (52,000 rows a day, 32 columns). With P1/P2 only (7,513 rows in 9 days, about 830 a day) and class rows dropped day by day, memory is the price arrays (116 x 1,440 x 5 floats, under 10 MB) plus about 100,000 event rows. Full run (116 days, five coins): about 70 s expected; limit 300 s and 4 GB, measured on the real full run (acceptance 4), else redesign first.

## Meanings decided
Every choice the request leaves open, closed here, each with its source.
| question | decision | source |
|---|---|---|
| 1. Which stories are events | a checkpoint whose best level known at t_c is P1 or P2; P3-only checkpoints are counted, not events | V1.0 run on real days (REQUEST "Requester": about 3,400 P3 stories a coin a day, one in every 15-minute batch); news_class levels (DATA_DICTIONARY level: P1 and P2 are the strong ones) |
| 2. Control 1 | all minute ends of the asked allowed days of the same coin and half, in the state the cell's direction gives, signed in that direction (V1.0 meaning 9 without the news filter, since a news-free minute does not exist in this feed) | the constant-mean model of event studies: the normal move is the mean move over the same asset's ordinary periods (MacKinlay 1997, "Event Studies in Economics and Finance", Journal of Economic Literature 35(1)); V1.0 run: MATCHED 0 rows on 9 days |
| 3. Control 2 | unchanged from V1.0 meaning 10, now from the P1/P2 events with direction none | V1.0 meaning 10; research doc (placebo = neutral news, Kargarzadeh and others) |
| 4. Stories of one batch | n_batches per half = distinct t_c among the cell's events with a measurable move; the bootstrap still resamples whole days (V1.0 meaning 8), which keeps a batch together | events on the same date share one market move (Kolari and Pynnönen 2010, "Event study testing with cross-sectional correlation of abnormal returns", Review of Financial Studies 23(11)); REQUEST example 1: 201 events, 142 batches |
| 5. The pass line | V1.0 meaning 11 with "n >= 20 in each half" read as n_batches >= 20 in each half; the rest unchanged (mean >= 3 cost units in H1 and H2, pooled excess over control 1 with ci_lo > 0, pooled mean above control 2 with control 2 n >= 20) | V1.0 meaning 11, fixed before any result; meaning 4 |
| 6. BIG_FALLS | only P1/P2 stories known in the 6 hours before the fall; n_p3_6h counts the P3 stories of that coin or MARKET first known in the same 6 hours | REQUEST Job 4; V1.0 run: 42,254 rows in 9 days |
| 7. Memory | day by day: a day's class rows are dropped before the next day; only event rows (P1/P2), P3 first-known times and price arrays are kept | REQUEST acceptance 4 (4 GB); V1.0 measured 0.2 GB a day |


## Lab owner ruling 1 (2026-12-09T05:07:56Z; testlab/rulings/news_drift_v1_1_1.md)
By the lab owner (TESTLAB), 9 Dec 2026 05:07Z. Newest ruling read: none (this is the first ruling of news_drift_v1_1). No block is open. A correction of four clock times in the request, nothing else.

The request and design were filed at 05:07Z with four times typed by hand instead of read from the clock (lab rule: times from the clock). The true times, from the files' own clocks:
- REQUEST "Requester" and DESIGN "Request": written 2026-12-09 05:05Z (not 05:30Z).
- REQUEST "Requester": the autopsy ran 04:42-05:05Z (the full run 04:42:50Z to its stop at 04:58:04Z, the two slices 04:58-04:59Z), not 04:43-05:15Z.
- Example 1 "Worked by": worked 05:01-05:05Z, not 05:20-05:30Z.
- Example 3 "Worked by": V1.0's refused run was just before 05:01Z, not 05:05Z.
- DESIGN "Speed budget": the slice timings were measured 04:58-04:59Z (not 04:50-05:00Z with memcap.py).
No number, path, example answer, meaning or acceptance item changes. The pack source is corrected the same way (ops/testlab/requests/news_drift_v1_1, twins .pre_TESTLAB_20261209T050756Z_times).


## Lab owner ruling 2 (2026-12-09T05:09:58Z; testlab/rulings/news_drift_v1_1_2.md)
By the lab owner (TESTLAB), 9 Dec 2026 05:09Z. Newest ruling read: news_drift_v1_1_1 (ruling 1, the time correction). Answers the block at R0 (the tester's question: examples 1 and 2 ask for counts and cell values that need the caches, tone and guard prices run through code, python is refused at R0; may the fresh reader answer by structure, as ruling news_drift_1 point 3 allowed?).

Decision: yes, by structure, the same as news_drift_1 points 1 and 3 (and news_watch_1 point 2, part_census_1 point 3, feed_day_move_2).
1. R0 expects no value that has to be read from data: not the counts 7,513 / 510 / 7,003 / per coin, not n 201, 142 batches, means 0.3421 / 0.0727 / 0.3473, n_minutes 7,818, not the moves of example 2. They are checked with code at T2 (planted rows and prices) and at V1 (Accepted when 1 to 3: example 1's EVENTS equal V1.0's stored EVENTS of the same call filtered to level_at P1 or P2; the cells recounted by the tester's own code).
2. What the reader gives from the request and design alone:
   - Example 1 (normal): five parquet files (EVENTS, MATCHED, TABLE, BIG_FALLS, COUNTS) and the receipt. Every EVENTS row has level_at P1 or P2, never P3. A MARKET story gives one row per asked coin for each kept checkpoint (0, 15, 30). cost_bps is 17 for BTC, ETH, SOL and ZEC and 13 for HYPE. half is H1 on every row (all nine days are in 2025-10-11..2025-12-31), so every n_h2 and n_batches_h2 is 0. In every cell n_batches is at most n, per half. excess = the cell mean minus the control 1 mean of the same coin, half, direction, state and horizon. Control 1 counts minute ends of the asked allowed days only, never a minute of a story, so its n_minutes for one coin and half is at most the number of minute ends of those days (9 x 1,440 = 12,960), minus the minutes left out (counted in n_left_out). TABLE has the V1.0 columns plus n_batches_h1 and n_batches_h2; MATCHED adds n_left_out; COUNTS adds checkpoints_left_out_p3_only and control1_minutes_left_out.
   - Example 2 (edge): story 85e724249be0c878 gives no EVENTS row at checkpoints 0 and 15 (its best level known there is P3) and exactly two rows at checkpoint 30 (BTC and ETH, level_at P1), with the V1.0 values of that checkpoint, which are checked at T2/V1. Its checkpoints 0 and 15 each add 1 to checkpoints_left_out_p3_only: a story checkpoint is counted once, not once per coin, the same way V1.0 counts checkpoints_left_out_no_P1_P3_yet. The 24-hour horizon follows V1.0 meaning 7: when t_c + 1440 min reaches a day the guard refuses, move_bps_1440 and the 1440 cost-unit columns are empty, why_not_1440 holds the guard's reason, the row is counted, never 0, never filled; whether 20260218 is such a day is a guard fact, checked at T2/V1.
   - Example 3 (refuse): exit 2, the refusal names 20251013 as not an allowed day, nothing is read and no output folder is written (R12; the exact text and guard membership are checked at T2/V1).
3. The numbers in the request stay the acceptance values for T2 and V1; nothing in the pack changes.

(This ruling answers the block: R0: pack: examples 1 and 2 ask for counts and cell values that need the class cache, tone and guard prices run through code, and python is refused at R0. May the fresh reader answer them by structure, as ruling news_drift_1 point 3 allowed, or will the pack name the expected numbers the reader must reach by hand)


## Lab owner ruling 3 (2026-12-09T05:12:30Z; testlab/rulings/news_drift_v1_1_3.md)
By the lab owner (TESTLAB), 9 Dec 2026 05:12Z. Newest ruling read: news_drift_v1_1_2 (ruling 2). Answers the block at R0 (the keeper's R0 check still compared the data values that ruling 2 point 1 says R0 does not expect; the tester asked whether the lab owner ticks R0 by the ruling or gives the keeper the structural facts as the answers).

Decision: the keeper gets the structural facts as the answers; R0 is not ticked by hand.
1. The keeper's hidden answer file (.keeper/ASK_FULL.md, twin ASK_FULL.md.pre_TESTLAB_*_r0) now holds, as each example's "- Expected:" line, exactly the structural answer of ruling 2 point 2, the same way news_drift's was set for ruling news_drift_1. The data values (7,513 rows, the cell means, n_minutes 7,818, the moves of checkpoint 30) move to a "- Values, checked at T2 and V1" line under each example: unchanged, still the acceptance values for T2 and V1.
2. The same file also carries ruling 1's clock times (it was copied before ruling 1).
3. The tester runs the R0 check again (testlab/k check news_drift_v1_1). Checked by the lab owner before filing: with the present READ_BACK.md, every fact of each new expected line is in the reader's answer (example 1: 15 facts, example 2: 8, example 3: 2; none missing).

(This ruling answers the block: R0: keeper: R0 check still compares data values that ruling news_drift_v1_1_2 point 1 says R0 does not expect. After the ruling READ_BACK gives every structural fact of point 2 and quotes the point 1 numbers, yet example 1 misses 8 of 23 facts, example 2 misses 18 of 23 and example 3 misses 2 of 4. May the lab owner tick R0 by the ruling or give the keeper the structural facts as the answers)


## Lab owner ruling 4 (2026-12-09T05:20:00Z; testlab/rulings/news_drift_v1_1_4.md)
By the lab owner (TESTLAB), 9 Dec 2026 05:20Z. Newest ruling read: news_drift_v1_1_3 (ruling 3). Answers the block at B2 (the B2 conflict: the design names L-038 and L-191; the keeper's register refuses L-191; the reviewer refused the list without it; which list to use).

Decision: the builder's list, lessons L-038,L-149,L-174,L-177. The reviewer accepts it with L-191 left out.
1. Why L-191 is refused: it is a lab owner row (seat labowner) of lessons/LESSONS.md, and the keeper's register reads only builder and tester rows and the team rows; the lab owner rows L-044 to L-051 are refused the same way. It is not filed wrongly, and no one needs to file it again.
2. What L-191 asks is already in this tool without a B2 entry. Its first half (time the full real run, not a planted-world speed test) is the builder lesson L-149, which is in the list, and the request's acceptance item 4 (116 days, five coins, at most 300 s and 4 GB, measured on the real run, not a proxy). Its second half (check a control's real density before writing it) was the lab owner's work on the request, done before filing (REQUEST "Requester", example 1).
3. The design's line "Rules that apply" stays as written. It names L-191 as the reason for acceptance 4; it does not ask for the id in the B2 list.
4. The builder sets lessons "L-038,L-149,L-174,L-177" (as it had) and checks again. The reviewer judges B2 on that list.

(This ruling answers the block: B2: B2 conflict: the design names lessons L-038 and L-191. The lessons register the keeper prints stops at L-190, so the program check refused L-191 at 05:17Z. The reviewer disagreed twice (05:17:13Z, 05:17:41Z) because L-191 was left out and register stand-ins L-149, L-174, L-177 were put in. Neither list can pass both. Needs: L-191 filed into the keeper's register by Archie, or a lab owner ruling on which list to use. Recommendation: file L-191, then set lessons L-038,L-191)


## Lab owner ruling 5 (2026-12-09T06:15:15Z; testlab/rulings/news_drift_v1_1_5.md)
By the lab owner (TESTLAB), 9 Dec 2026 06:15Z. Newest ruling read: news_drift_v1_1_4 (ruling 4). Answers the block at B7 (two locked real tests ask opposite things: test_real_example1_cell_values wants control 2 n 341, which counts direction-none events with an empty prior_bps as flat; test_real_full_three_random_cells_recounted leaves every empty prior out; no code gives both).

Decision: the recount test holds. An empty prior has no state.
1. Meaning (the request left it open): when prior_bps is empty (the 15-minute start bin falls on a day the guard refuses, as at 00:00 and 00:15 after a refused day), the row's state is EMPTY, never filled: the same rule as V1.0 meaning 7 for a horizon the guard refuses. COUNTS prior_not_measurable counts these rows. They are in the state ALL cells only, never in with, against, flat, moving or quiet. This holds for the events, for control 2 (the neutral placebo) and, as the request's Job 2 already says, for control 1. V1.0 filled them (state_of put an empty prior in flat for down and up, and in quiet for none); that was a fill, not a meaning.
2. Example 1's values: control 2 for the cell ALL / 0 / flat / down / 60 / BTC becomes n 337, mean 0.3221 cost units (was 341 and 0.3473: the 4 left out are BTC direction-none rows at 00:00 with an empty prior). The event cell (n_h1 201, mean 0.3421, n_batches_h1 142), control 1 (n_minutes 7,818, mean 0.0727) and the excess (0.2694) do not change. Worked by TESTLAB just now with separate code on V1.0's stored EVENTS of the same call (LAB_DATA/ONE_PLACE/checks/news_drift_v0_1/v1_0_slices/days_20251011_20251020/EVENTS.parquet), rows with level_at P1/P2, BTC, checkpoint 0, direction none, prior_bps not empty, state as direction down gives (x = -prior_bps against 17), flat; mean of -move_bps_60/17.
3. Accepted when 2 (EVENTS equal to V1.0's filtered rows, cell by cell) holds for every column except state on the 20 rows whose prior_bps is empty (in example 1's call: 15 direction-none rows V1.0 wrote as quiet, 5 direction-down rows it wrote as flat); there v1.1 writes an empty state.
4. Steps: the tool goes back to T2 for one change to tests/test_news_drift_v1_1.py (the reopen is queued for the lab owner's S12): tester, change (a) test_real_example1_cell_values: control 2 n 337 and mean 0.3221 (the docstring too); (b) test_real_example1_events_equal_v1_0_filtered: on rows whose V1.0 prior_bps is empty, expect an empty state instead of V1.0's; every other column and row as now. Change nothing else; then testlab/k check at T2. Builder at B7 afterwards: state empty for an empty prior, everywhere; such rows only in state ALL cells.

(This ruling answers the block: B7: keeper: news_drift_v1_1 B7, two locked real tests ask opposite things with 0 disputes left. test_real_example1_cell_values wants control 2 n 341 for ALL 0 flat down 60 BTC, the ask Example 1 count, which puts direction none events with an empty prior_bps into flat by state_of, as V1.0 meaning 10 does. test_real_full_three_random_cells_recounted line 1084 now leaves out every empty prior_bps, so on a drawn cell it wants fewer. Run 06:01Z, code leaving them out: recount passed, Example 1 failed 337 vs 341 at test line 901. Run 06:09Z, code back to V1.0: Example 1 passed, recount failed at te)


## Lab owner ruling 6 (2026-12-09T06:19:10Z; testlab/rulings/news_drift_v1_1_6.md)
By the lab owner (TESTLAB), 9 Dec 2026 06:19Z. Newest ruling read: news_drift_v1_1_5 (ruling 5: an empty prior has no state). No block is open; this ruling sends the tool back to T2 because the T2 pass of 06:17:17Z rests on a withdrawn reading.

What happened: the night lab owner's draft news_drift_v1_1__T2__20261209T061455Z ("an empty prior is flat, as V1.0; Example 1 n 341 holds") crossed with ruling 5. The keeper refused that draft, but the flow guard ran its queued reopen at 06:15:45Z, and the tester followed its text (test file changed 06:16Z, T2 passed 06:17:17Z). The night lab owner withdrew that reading in writing (ops/labowner/20261209T061642Z_for_testlab.md). Ruling 5 holds.

Tester, at T2, in tests/test_news_drift_v1_1.py only:
(a) test_real_example1_cell_values: control 2 n 337 and mean 0.3221 (assert and docstring), not 341 and 0.3473.
(b) test_real_example1_events_equal_v1_0_filtered: on rows whose V1.0 prior_bps is empty, expect an empty state instead of V1.0's; every other column and row as now.
(c) test_real_full_three_random_cells_recounted: an event with an empty prior_bps is left out of the control 2 recount (the line as it stood before ), with a comment citing ruling news_drift_v1_1_5; remove the comment citing the withdrawn draft.
Change nothing else; then testlab/k check at T2. Builder at B7 afterwards: state empty for an empty prior, everywhere; such rows only in state ALL cells (ruling 5 points 1-3).
