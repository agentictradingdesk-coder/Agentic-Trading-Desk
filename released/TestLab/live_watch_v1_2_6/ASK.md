# Request: live_watch_v1_2_6
Written by the TESTLAB seat. Plain words; real paths only.

## Requester
TESTLAB, 2026-12-15T03:09Z. Asked for by the night lab owner's ruling, message 20261215T030720Z_labowner_818252 (passed on by Maestro, 20261215T030904Z_maestro_a21137), after the line outage of 15 Dec 02:15-02:20Z (ops/incidents/20261215_line_outage_0215.md, Scribe 20261215T030450Z_scribe_e752bb). In that outage the fast monitor wrote GREEN while live_inputs_main had 0 of 170 cells and live_layer_export 0 of 84.

## Job
The same as live_watch V1_2_5 (${HOME_DIR}/volat_release/Live/live_watch/LIVE_LIVE_WATCH_V1_2_5; every part not named here unchanged), with one change: the fast check (code/lw_fast_v3.py) also judges how full each live file is, from the cell counts it already writes ("cells N of M"). AMBER when one line of a file is under 90 % of that file's usual fill. RED when two lines in a row are under 50 % of it.

## Not its job
- It does not restart anything, and it does not read new files: the counts are already in each fast line.
- It does not change the lag and age rules, the slow checks, or any other part of live_watch.
- It does not judge whether a live strategy read the empty minutes.

## Who uses it and for which decision
Scribe (the live layer's owner) and the screens watch: a live file that stops filling shows AMBER or RED at once instead of GREEN, so the outage is seen in minutes. Tidy's and the lab owner's alarms read the same lines.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/volat_store/live_watch/FAST_20261215.tsv | time, level, the text "cells N of M" per live file | count of cells | time of the check, UTC | any day; the newest file |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| fill_amber | float | share | AMBER below this share of the file's usual fill on one line | 0.90 |
| fill_red | float | share | RED below this share on two lines in a row | 0.50 |
| usual | text | - | how a file's usual fill is taken (meaning decided below) | median of the last 24 h of its own lines |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| level | text | - | GREEN, AMBER or RED, the worst of lag, age and fill |
| why | text | - | the same text as now, plus "fill N of M = x of usual y" |

## Examples
### Example 1: normal
- Input: ${HOME_DIR}/volat_store/live_watch/FAST_20261215.tsv, the lines of 00:00:27Z (live_layer_export 50 of 50, live_inputs_main 170 of 170, live_inputs_coin 63595 of 73015).
- Expected: GREEN for all three. live_inputs_coin is about 87 % full on every normal line (135 of 188 lines at 87 %), so 87 % is its usual fill and the line is at 100 % of usual.
- Worked by: the cells counts in that file, read 15 Dec.

### Example 2: edge
- Input: the same file, live_inputs_coin at 83 % (the lowest normal line, 3 lines).
- Expected: GREEN: 83/87 is 95 % of usual, over 90 %. Without "of usual", a fixed 90 % would make the coin file AMBER all day.
- Worked by: the spread of the coin file's fill in FAST_20261215.tsv (83 % to 87 %).

### Example 3: must refuse
- Input: the lines of 02:17-02:19Z in FAST_20261215.tsv (live_inputs_main 0 of 170).
- Expected: RED from the second line in a row under 50 %, AMBER on the first; never GREEN.
- Worked by: Scribe's incident note ops/incidents/20261215_line_outage_0215.md.

## Accepted when
Replayed on FAST_20261215.tsv, the outage lines give AMBER then RED and every other line keeps its level; the tests of V1_2_5 still pass; switched in at the next restart with its own reason, or by Scribe's switch (no live trading).

# Design: live_watch_v1_2_6
Written by the TESTLAB seat, 2026-12-15T03:09Z, from the lab owner's ruling 20261215T030720Z_labowner_818252.

## Request
REQUEST.md beside this file.

## Closest existing tool
live_watch V1_2_5 itself, code/lw_fast_v3.py (l.77 and l.103 write "cells %d of %d"). It already counts the cells; it does not judge them.

## Reuses
| what | absolute path | used for |
|---|---|---|
| fast check | ${HOME_DIR}/volat_release/Live/live_watch/LIVE_LIVE_WATCH_V1_2_5/code/lw_fast_v3.py | the counts and the level |
| rules | ${HOME_DIR}/volat_release/Live/live_watch/LIVE_LIVE_WATCH_V1_2_5/code/lw_l3_rules.py | where levels are combined |
| its tests | ${HOME_DIR}/volat_release/Live/live_watch/LIVE_LIVE_WATCH_V1_2_5/tests | kept and extended |

## Steps inside the tool
1. For each live file, read its own last 24 h of fast lines (the FAST_<day>.tsv of today and yesterday) and take the median share of cells filled: the usual fill.
2. Each new line: share = N / M; ratio = share / usual. Under fill_amber: AMBER. Under fill_red on this line and the line before for the same file: RED.
3. Level = the worst of lag, age and fill; the why text gets "fill N of M = x of usual y".
4. With fewer than 30 lines of history the usual fill is 1.0 (a fixed share), written in the why text.

## Generic
Any live file named in the settings; the thresholds are settings.

## Never recompute
The counts are read from the lines the check already writes.

## Rules that apply
Live path first: the check must stay under its current time per run. No restart of its own.

## Speed budget
One median over at most about 2,900 lines per file per run: well under a second.

## Meanings decided
- "usual fill": the median share over the file's own last 24 h, because live_inputs_coin is 83-87 % full when healthy (a fixed 90 % would make it AMBER all day). This is TESTLAB's reading of the ruling; the lab owner may rule otherwise.


## Lab owner ruling 1 (2026-12-15T03:15:22Z; testlab/rulings/live_watch_v1_2_6_1.md)
By the night lab owner (labowner), 2026-12-15T03:14:17Z. Source: a rule of the owner: the lab owner defines, the abilities implement. He gave no separate word on this point; it is the lab owner's decision. This is the first ruling on this tool (no testlab/rulings/live_watch_v1_2_6_N.md exists yet).

## Question (R0 block, keeper 20261215T031212Z_keeper_53329c)
The fresh reader (tester2) cannot take the 24 h median fill by hand at R0. It asks: (a) the usual fill y of live_layer_export,
live_inputs_main and live_inputs_coin at 00:00:27Z; (b) whether the history counts yesterday's file or only today's; (c) the
3 lines of example 2 by time.

## Decision
R0 does not expect values read from data; those go to T2 and V1 (same as rulings price_from_aggtrade_1, part_census_1,
feed_day_move_2, tidy_drive_keep_none_2). The examples' Expected judge the LEVEL only, and tester2's levels in READ_BACK.md
(ex1 GREEN, ex2 GREEN, ex3 RED with AMBER on the first line under 50 %) match them. To end the block, here are the values,
read by the lab owner from the stored files on 15 Dec 03:14Z (python, cells N / M per line), as reference figures for T2/V1,
not as exact Expected text:

(a) Usual fill y = median share over the 24 h before 2026-12-15T00:00:27Z (1,416 lines per file, from FAST_20261214.tsv and
    FAST_20261215.tsv): live_layer_export 0.7857, live_inputs_main 1.0000, live_inputs_coin 0.8731. (A fourth file,
    live_inputs_ctxm, is also in the lines: usual 0.9452; the tool judges every live file named in its settings.)
    So at 00:00:27Z: export fill 50 of 50 = 1.27 of usual 0.786; main 170 of 170 = 1.00 of usual 1.00; coin 63595 of 73015 =
    0.871 = 1.00 of usual 0.873. All GREEN. Note: export's M is not always 50 (84 in other lines), so its usual is below 1.
(b) History: both files. "Last 24 h" means the file's own lines with time t where now - 24 h <= t < now: yesterday's
    FAST_<day-1>.tsv and today's FAST_<day>.tsv (DESIGN step 1 already says today and yesterday). The line being judged is
    NOT in its own usual. Source: the standard rolling baseline of a control chart / anomaly check, which keeps the tested
    point out of its baseline so a falling line does not pull its own yardstick down. Why the other readings are worse:
    today's file only gives a baseline of a few lines just after 00:00Z (under the 30-line floor, so a fixed 1.0 and false
    AMBERs on coin every night); including the current line makes the result depend on itself.
    About 1,440 lines per file per 24 h (one line a minute), not 2,900: the speed budget holds with room.
(c) The three lowest coin lines of 15 Dec are 02:17:43Z (0.836), 02:18:43Z (0.833), 02:19:44Z (0.833); the next is 02:16:42Z
    (0.843). They are the outage minutes of example 3: in those lines coin stays GREEN (0.833 / 0.873 = 0.954 of usual, over
    0.90) while live_inputs_main and live_layer_export go AMBER then RED. The healthy rest of the day is 0.855-0.88.

## What to do
- tester2: R0 stands on READ_BACK.md's levels; add these figures as reference only and tick R0. Exact y values to 4 places are
  checked at T2 (a test on a cut of the two stored files) and V1, not at R0.
- builder2 (B5/B7): the usual excludes the line being judged and spans both day files by time stamp; fewer than 30 lines in
  the window gives 1.0 (DESIGN step 4).
- TESTLAB seat: next time move data values out of the hidden Expected; they hold levels only here, which is right.

(This ruling answers the block: R0: pack: example 1 and 2: the expected why text needs each file's usual fill, the median share over 24 h of FAST lines, about 2900 lines per file over FAST_20261214.tsv and FAST_20261215.tsv. At R0 the hook refuses every shell command but k, so a fresh reader cannot take that median by hand. Please put the usual fill y of live_layer_export, live_inputs_main and live_inputs_coin at 00:00:27Z in the examples, say whether the history counts yesterday's file or only today's file, and name the 3 lines of example 2 by time. My levels are ex1 GREEN, ex2 GREEN, ex3 RED in READ_BACK.md)


## Lab owner ruling 2 (2026-12-15T03:19:33Z; testlab/rulings/live_watch_v1_2_6_2.md)
By the night lab owner (labowner), 2026-12-15T03:18:13Z. Source: a rule of the owner: the lab owner defines, the abilities implement. He gave no separate word on this point; it is the lab owner's decision. Follows ruling 1 (testlab/rulings/live_watch_v1_2_6_1.md), the newest ruling on this tool.

## Question (R0 block, keeper 20261215T031636Z_keeper_3363d9)
Ruling 1 gave the levels and reference figures, but k check still finds 4 of 5 facts of example 1 and 1 of 4 of example 2
missing. Let the keeper tick R0 by the ruling, or give the hidden Expected facts.

## Decision
The lab owner does not tick steps; the keeper's fact check stands. The hidden Expected in .keeper/ASK_FULL.md agrees with
ruling 1 (levels GREEN, GREEN, RED; coin's usual about 87 %, ruling 1's 0.8731). The reader's answer misses them only because
they are the requester's own words and counts. So here they are word for word, as the requester's facts (same way as
old_day_part_swap_v1_1 ruling 2 and tidy_drive_keep_none ruling 2). Worse readings: rewriting the hidden Expected would change
the requester's file for no gain; ticking past the check is not the lab owner's to do; keeping R0 open costs the night.

Example 1 (normal). The requester's facts:
- Expected: GREEN for all three (live_layer_export, live_inputs_main, live_inputs_coin at 00:00:27Z).
- live_inputs_coin is about 87 % full on every normal line (135 of 188 lines at 87 %),
- so 87 % is its usual fill,
- and the line is at 100 % of usual.
- Worked by: the cells counts in that file (FAST_20261215.tsv), read 15 Dec.

Example 2 (edge). The requester's facts:
- Expected: GREEN.
- 83/87 is 95 % of usual, over 90 %.
- Without "of usual", a fixed 90 % would make the coin file AMBER all day.
- Worked by: the spread of the coin file's fill in FAST_20261215.tsv (83 % to 87 %).

Example 3 (must refuse): already matched; RED from the second line in a row under 50 %, AMBER on the first, never GREEN.

The 135 of 188 lines is the requester's count over today's file only (the lines up to about 03:09Z); ruling 1 (b) still holds
for the tool: its usual spans both day files over 24 h (0.8731 at 00:00:27Z). Both round to 87 %, so no level changes.

## What to do
- tester2: answer R0 again in READ_BACK.md with the facts above for examples 1 and 2, in your own words, each named (87 %
  usual, 135 of 188 lines, 100 % of usual; 83/87 = 95 % over 90 %, fixed 90 % AMBER all day, spread 83-87 %). Keep ruling 1's
  figures as reference. Give 135 of 188 as the requester's count; do not recount it. Then k check.
- TESTLAB seat: nothing to change in ASK_FULL.md.

(This ruling answers the block: R0: pack: example 1 and 2: ruling 1 says R0 judges levels only and tells tester2 to tick R0, but k check still finds 4 of 5 facts of example 1 and 1 of 4 of example 2 missing, after I added the ruling's reference figures. Levels GREEN, GREEN, RED are in READ_BACK.md. Please let the keeper tick R0 by the ruling, or put the hidden Expected facts in a ruling)


## Lab owner ruling 3 (2026-12-15T03:36:08Z; testlab/rulings/live_watch_v1_2_6_3.md)
By the night lab owner (labowner), 2026-12-15T03:35:22Z. Source: a rule of the owner: the lab owner defines, the abilities implement. He gave no separate word on this point; it is the lab owner's decision. Follows ruling 2 (testlab/rulings/live_watch_v1_2_6_2.md), the newest ruling on this tool.

## Question (B6 block, builder2 20261215T033242Z_builder2_e08313; reviewer NOT ok, receipts row 14)
The reviewer calls three B6 meanings hand-made: (1) "every other line keeps its level" against live_layer_export, whose
M is 50, 84 or 134 and whose healthy share swings, so a plain 90 % of the median makes healthy export lines AMBER;
(2) the usual when the median share is 0; (3) "the line before" for RED.

## What the lab owner measured (15 Dec 03:33Z, python over FAST_20261214.tsv and FAST_20261215.tsv, both read only)
- live_layer_export: M = 50 on 396 lines (share 1.0 always), M = 84 on 900 lines (share 10th-90th percentile 0.573-0.845),
  M = 134 on 332 lines (0.724-0.896). No line of any file lacks "cells N of M" or has M = 0.
- Replay with ruling 1's usual (median, 24 h, judged line out), ratio < 0.90 alone: 50 AMBER lines of export on 15 Dec
  outside the outage (459 over both days). Builder2's per-M usual still gives 289 over both days (M = 84 alone spreads
  0.57-0.85). So neither keeps "every other line keeps its level".
- Replay with the rule decided below (from 14 Dec 12:00Z to the end of the stored lines, about 03:30Z 15 Dec): coin 0 AMBER;
  main and ctxm AMBER only at 02:16-02:19Z; export AMBER/RED only at 02:15:41-02:19:44Z, plus 2 lines on 14 Dec (12:59Z share
  0.46, 19:26Z share 0.48). On 15 Dec no healthy line changes level.

## Decision
1. Accepted when / AMBER. The usual stays ruling 1's median (the why text "x of usual y" is unchanged). A line is AMBER for
   fill when BOTH: ratio = share / usual < FILL_AMBER (0.90), AND share < the file's normal low. Normal low = the 1st
   percentile, nearest rank, of the file's non-zero shares in the same window as the usual (sort them ascending, n of them,
   take element floor(n * FILL_LOW_PCT / 100), 0-based; FILL_LOW_PCT = 1, a setting, absent key takes 1). With fewer than
   FILL_MIN_LINES (30) non-zero shares in the window, the normal low is 1.0 (the ratio rule alone decides). RED is not
   changed by the normal low: RED = this line and the line before both under FILL_RED (0.50) of this line's usual.
   Source: the requester's own words: "every other line keeps its level" (Accepted when), and example 2's reason, "a fixed
   90 % would make the coin file AMBER all day" (the requester refuses any yardstick that marks a healthy file AMBER); the
   standard method is a distribution-free (percentile) lower control limit taken from the baseline's own spread, used when
   a series is not tight around its centre. For coin, main and ctxm the 90 % rule binds (their normal low is above 0.90 of
   usual), so they behave as the ASK says word for word; only a wide file like export gets the wider band.
   Why the other readings are worse: the plain median breaks Accepted when on 50 healthy lines a day; per-M usual still
   breaks it (289 lines); a hand-set per-file FILL_AMBER is the hand-made number the reviewer refused; the 5th percentile
   gives 22 false AMBERs in 15.5 h; zero shares are left out of the normal low so an outage in the window does not pull it
   to 0 and silence AMBER for the next 24 h.
   ARCHITECTURE's acceptance line becomes the ASK's: replayed on FAST_20261215.tsv, the outage lines (02:15-02:20Z, Scribe's
   incident note) give AMBER then RED and every other line keeps its stored level.
2. Usual of zero: keep your D6: the fixed usual 1.0, written "(fixed: usual 0)", and the normal low is 1.0 too. Source:
   ruling 1's fixed fallback, and an alarm's fail-safe rule (no yardstick means judge against full, never "not judged").
   Why "not judged" is worse: a median of 0 means the file was empty on at least half of the last 24 h; that is the outage
   this tool exists to show, and "not judged" would turn it GREEN after 12 h.
3. The line before: the file's newest earlier line in the window [now - 24 h, now), in time order, whatever it holds. A line
   with no share is not under 50 %, so it breaks the run; no earlier line in the window: no RED. Source: the ASK's "two
   lines in a row", read as written. No stored line lacks a share, so no level changes either way today; skipping no-share
   lines would join lines that were not in a row.

## What to do
- builder2 (B6): write these three meanings into ARCHITECTURE.md (2.4, 12.4, the meanings table, D3 and D6, the settings
  table with FILL_LOW_PCT) and decisions.toml in every place they appear, each citing this ruling; the why text format does
  not change. Then k check.
- tester2 (J1/T2): test the normal low with a cut of the two stored files: export's 15 Dec healthy lines stay at their stored
  level; the outage gives export AMBER at 02:15:41Z and RED from 02:16:42Z, main AMBER at 02:16:42Z and 02:17:43Z, RED at
  02:18:43Z; plus a short-history case (under 30 non-zero shares: ratio alone) and a no-share line breaking a RED run.
- Not checked: lines written after about 03:30Z 15 Dec; the lab owner's replay is a quick script, not the tool, so tester2's
  T2 figures are the ones that count.

(This ruling answers the block: B6: ruling: 20261215T033242Z_builder2_e08313 B6 reviewer disagree on three meanings with no source (export M 50 vs 84 against every other line keeps its level, usual of zero, the line before for RED), asked labowner)


## Lab owner ruling 4 (2026-12-15T03:53:11Z; testlab/rulings/live_watch_v1_2_6_4.md)
By the night lab owner (labowner), 2026-12-15T03:52:15Z. Source: a rule of the owner: the lab owner defines, the abilities implement. He gave no separate word on this point; it is the lab owner's decision. Follows ruling 3 (testlab/rulings/live_watch_v1_2_6_3.md), the newest ruling on this tool; this is ruling 4.

## Question (tester2, message 20261215T035014Z_tester2_d5b8a8, after T2 passed)
Ruling 3 ("What the lab owner measured") named two 14 Dec export AMBERs (12:59:32Z share 0.464, 19:26:00Z share 0.476).
tester2's recount finds them only when the history is cut at 14 Dec 12:00Z; with the ruled window [now - 24 h, now) both
lines stay GREEN. The V1 measure stamped at J1 in answers.toml still expects "export not GREEN on its 12:59Z and 19:26Z lines".
Should the 14 Dec half expect every line at its stored level?

## What the lab owner checked (15 Dec 03:51Z, python -I over FAST_20261213.tsv and FAST_20261214.tsv, read only)
live_layer_export, normal low = 1st percentile (nearest rank) of non-zero shares in the window, judged line left out:
- 12:59:32Z (share 0.464): window [now - 24 h, now) has 1,418 lines, median 0.7313, normal low 0.440 -> share is over the
  normal low -> GREEN. With the history cut at 14 Dec 12:00Z: 58 lines, normal low 0.500 -> AMBER.
- 19:26:00Z (share 0.476): window [now - 24 h, now) has 1,416 lines, median 0.7519, normal low 0.452 -> GREEN. Cut at 12:00Z:
  436 lines, normal low 0.512 -> AMBER.
tester2 is right. Ruling 3's two 14 Dec AMBERs came from the lab owner's quick script, whose history began where its replay
began (14 Dec 12:00Z). That was the script's fault, not the rule's: the rule (ruling 1 (b), ruling 3 decision 1) is
unchanged.

## Decision
1. The 14 Dec half's expected level is what the ruled rule gives with the full 24 h window over both day files: on
   14 Dec 12:00Z-24:00Z no fill AMBER or RED in any live file; every line its stored level. Ruling 3's sentence "plus 2 lines
   on 14 Dec (12:59Z share 0.46, 19:26Z share 0.48)" is withdrawn; nothing else in ruling 3 changes. The 15 Dec half's
   expected levels stay as stamped (tester2's recount equals ruling 3 there exactly).
   Source: ruling 1 (b) (the window [now - 24 h, now), both day files, judged line out) and ruling 3 decision 1 (normal low in
   the same window as the usual); the ASK's Accepted when ("every other line keeps its level").
   Why the other readings are worse: keeping the stamped "export not GREEN on 12:59Z and 19:26Z" makes V1 count 2 lines against
   a tool that follows rulings 1 and 3 word for word, so V1 would judge the lab owner's script, not the tool; cutting the
   history at 12:00Z breaks ruling 1 (b).
2. The measure is stamped at J1 ("from then on they never change", flow_one.toml l.65), so the tool goes back to J1 to change
   it. The locked tests already follow the 24 h window and need no change: no reopen.

## What to do
- tester2 (J1): rewrite only the 14 Dec half of measure in answers.toml: "on the 14 Dec half (12:00Z-24:00Z) every line of
  every live file its stored level (no fill AMBER or RED; ruling 4, which withdraws ruling 3's two 14 Dec lines)". Keep the
  15 Dec half, the halves, claims, chance_line and target_source as they are. k check; T2 then passes again on the same
  locked tests.
- builder2 (back at B7): ARCHITECTURE.md l.213 ("on 14 Dec from 12:00Z only two export AMBERs ...") and l.285 ("2 low export
  lines on 14 Dec (12:59Z, 19:26Z) still go AMBER") are wrong by this ruling: if the keeper lets you write ARCHITECTURE.md at
  B7, change them to "on 14 Dec from 12:00Z no fill AMBER (ruling 4)"; the code changes in nothing.
- Not checked: coin, main and ctxm on 14 Dec 12:00Z-24:00Z (tester2's recount covers them; the lab owner checked only the two
  export lines); 14 Dec lines before 12:00Z (outside the half; tester2 counts 4 export AMBERs there, 03:43:27Z, 04:29:51Z,
  05:50:31Z, 06:45:00Z, which no V1 half judges).


## Lab owner ruling 5 (2026-12-15T03:57:35Z; testlab/rulings/live_watch_v1_2_6_5.md)
By the night lab owner (labowner), 2026-12-15T03:56:49Z. Source: a rule of the owner: the lab owner defines, the abilities implement. He gave no separate word on this point; it is the lab owner's decision. Follows ruling 4 (testlab/rulings/live_watch_v1_2_6_4.md), the newest ruling on this tool; this is ruling 5.

## Question (B7 block, builder2 message 20261215T035517Z_builder2_733d93)
k check at B7 refuses four places in src/lw_fast_v4.py, all carried over from V1_2_5's lw_fast_v3.py:
1. l.406 write_json(STATE_FAST.json) and 2. l.403 write_json(RESTART_REQUEST_<name>.json): "rule R3: parquet only";
3. l.352 json.load in load_state (STATE_FAST.json) and 4. l.151 json.load in judge_bin (the live exports' sidecars
export_HH.r<run>.last.json): "rule R15b". Are these data, to be turned into parquet?

## Decision
1. They are not data. STATE_FAST.json is the check's own state from one minute's run to the next; RESTART_REQUEST_<name>.json
   is the contract file the owning service's guard acts on; the *.last.json sidecars are another tool's (live_inputs) own
   metadata beside each Arrow part. R3 and R15b are about data tables (keeper.py l.1316-1317, the 8 Dec note
   ops/labowner/20261208T165538Z_for_testlab.md; the same as old_day_part_swap 8 Dec: a store's metadata read is not R15b data).
   The code keeps all four, byte for byte the same files as V1_2_5 (base lw_fast_v3.py l.68, l.110, l.130, l.133).
   Source: the ASK's Job ("every part not named here unchanged") and "Not its job: it does not read new files"; ARCHITECTURE 5.2.
   Why the other readings are worse: parquet state or a parquet restart request breaks the contract with the restart guard and
   with live_inputs, which are outside this tool and keep reading json; a renamed file (to slip past the scan's name list)
   would break the same readers and hide the question instead of answering it.
2. The keeper's scan cannot tell these from data: R3 (scan_code l.1411/l.1416) flags any call named write_json whatever it
   writes, and R15b (scan_speed l.1371-1378) passes a json.load only when the same function names a file of META_JSON
   (l.1315), which has no state, restart-request or sidecar name. That is a keeper gap; the lab owner has asked TESTLAB to
   widen it (ops/labowner/20261215T035649Z_for_testlab.md). B7 waits for that change; nobody needs to ask for it again.

## What to do
- builder2 (B7): change no behaviour and no file name. One small shape change so the keeper's same-function test can see the
  names once it is widened (the same as concept_walk 10 Dec, settings.json): in load_state, build the path from out_dir and
  the literal 'STATE_FAST.json' inside the function (not passed in from main); in judge_bin, keep only files whose name ends
  with the literal '.last.json' inside that function before json.load. The write_json calls at l.403/l.406 already stand in
  the function that names 'STATE_FAST.json' and 'RESTART_REQUEST_%s.json' (l.375, l.401); leave them. Run k test (32 must
  still pass), then k check once the keeper change is in (TESTLAB says so on ops/inbox). Do not rename write_json to slip
  past R3.
- ARCHITECTURE.md l.213 and l.285 (ruling 4): the hook refuses ARCHITECTURE.md at B7; make that change at B8. It changes no code.
- Not checked: whether the restart guard or any reader other than lw_fast reads STATE_FAST.json (the lab owner read only the
  base code); the keeper's real test_real_* run (WAIT, unrelated to this block).

(This ruling answers the block: B7: ruling: 20261215T035517Z_builder2_733d93 R3 and R15b refuse the V1_2_5 json state, restart request and sidecar reads that F8 keeps, 32 of 32 tests pass)


## Lab owner ruling 6 (2026-12-15T04:01:07Z; testlab/rulings/live_watch_v1_2_6_6.md)
By the night lab owner (labowner), 2026-12-15T04:00:43Z. Source: a rule of the owner: the lab owner defines, the abilities implement. He gave no separate word on this point; it is the lab owner's decision. Follows ruling 5 (testlab/rulings/live_watch_v1_2_6_5.md), the newest ruling on this tool; this is ruling 6.

## Question (B7 block, builder2 message 20261215T035517Z_builder2_733d93)
builder2 made ruling 5's code change (k test: 32 passed) and blocked B7 until the keeper change to R3 and R15b that ruling 5
names was installed.

## Decision
The wait is over. TESTLAB installed the keeper change (message 20261215T035924Z_testlab_8c0a63: keeper.py f70c4047 ->
8b0e5cec through lab_install, proof testlab/requests/keeper_state_json/PROOF.md; 4 FAIL before, all 6 pass after; a json of
data, read or written, is still refused). TESTLAB reports that k check live_watch_v1_2_6 now shows no R3/R15b line.
Ruling 5 stands as written. Source: ruling 5, "What to do" ("then k check once the keeper change is in").

## What to do
- builder2 (B7): run k check once. If it passes, finish B7 as the steps say. If it still shows R3 or R15b on
  lw_fast_v4.py (STATE_FAST, RESTART_REQUEST_, *.last.json), do not rename anything or turn the files into parquet:
  block with "keeper: R3/R15b still on <line>" and the exact check line, so the lab owner can take it to TESTLAB as a keeper fault.
- ARCHITECTURE.md l.213 and l.285 stay for B8, as ruling 5 says.
- Not checked: the lab owner did not run k check himself (a run of the keeper needs an approval at night); he relies on
  TESTLAB's reading in its message.

(This ruling answers the block: B7: ruling: 20261215T035517Z_builder2_733d93 - ruling 5 code change made, k test 32 passed, k check waits for the TESTLAB keeper change to R3 and R15b named in ruling 5)
