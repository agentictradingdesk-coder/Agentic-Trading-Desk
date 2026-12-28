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
