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
