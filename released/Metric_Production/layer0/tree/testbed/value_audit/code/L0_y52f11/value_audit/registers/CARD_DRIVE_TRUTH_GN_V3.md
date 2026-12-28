# TRUTH_GRADE and TRUTH_NET: the card of their driver's edition 3 (OPT (c), DB2 for the JUDGE, 6 Oct 2026)

The producers do not change: prod_TRUTH_GRADE_v2.py (6d16a69c9ba0fba3, CARD_TRUTH_GRADE_V2) and prod_TRUTH_NET_v2.py (eacf3b9da1c64763,
CARD_TRUTH_NET_V2), on prod_TRUTH_PATH_v1.py (c470cd10d20d1e55). Their driver work_FID/drive_fid_TRUTH_GN_v2.py (b812b5b65aa9950c, FID), run
through work_DB2/drivers_v3/drive_db2_ruled_v1.py (193b740d31eebcd5), gets edition 3: ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_opt/
drive_fid_TRUTH_GN_v3.py (810d1be20711602b), with two changes:
1. The T5 call on the engine list's CUSUM fires (all of them: 1,396 on 20 Jul, 1,321 on 21 Jul) and its selection check run ONLY on a day with
   a recorded T5 (17 Sep). On any other day the EXHAUSTION call alone runs: the rows written always came from it; the manifest's t5_hash is
   the digest of those rows (NO_T5).
2. --workers N (edition 2: the constant 8). Its run files and imports stay FID's (WORK = work_FID).

## Where the time and the memory went (20260720, edition 2, test roots work_DB2/opt2/gn/prof_<job>)

| Member | Wall | The T5 call | The EXHAUSTION call | The process group's peak | The largest worker |
|---|---|---|---|---|---|
| TRUTH_GRADE (job 8549) | 61.4 s | 43.0 s | 17.9 s | 17,465 MB | 8,609 MB |
| TRUTH_NET (job 8550) | 105.7 s | 94.2 s | 10.7 s | 17,371 MB | 8,414 MB |
| TRUTH_GRADE 20260721 (job 8565) | 42 s | 33.2 s | 8.5 s | 13,345 MB | |
| TRUTH_NET 20260721 (job 8566) | 77 s | 71.2 s | 5.8 s | 12,295 MB | |

## Edition 3 (jobs 8559 TRUTH_GRADE, 8560 TRUTH_NET; each day with 8 and with 4 workers)

| Member, day | Wall (8 / 4 workers) | Peak MB (8 / 4) | The part file | Verdict |
|---|---|---|---|---|
| TRUTH_GRADE 20260720 | 15 s / 6 s | 13,672 / 14,981 | 23ea0827f4cff0af both, = the final 20260720_r4's | SAME BYTES |
| TRUTH_GRADE 20260721 | 9 s / 6 s | 14,306 / 10,197 | c82bcd42495375b5 both, = edition 2 run today (job 8565) | SAME BYTES |
| TRUTH_NET 20260720 | 13 s / 11 s | 10,750 / 14,904 | 05567116d5a827d8 both, = the final 20260720_r4's | SAME BYTES |
| TRUTH_NET 20260721 | 9 s / 7 s | 13,284 / 10,932 | 35b81fc30b66e047 both, = edition 2 run today (job 8566) | SAME BYTES |

The final 20260721_r6 holds parts from job 6881 (5 Oct 21:22Z): today's edition 2 and edition 3 both give other rows on 21 Jul (TRUTH_GRADE
e25390fae3799e9f against a8c208c41aa97669; TRUTH_NET b33072b43a14765d against 2d5b245b56be19ea): an input changed since 6881, not the edition.

## Left
The memory floor is TRUTH_PATH's: one worker loads one coin's whole book_ticker and quotes days (8.4 to 8.6 GB for the largest coin), so no
count of workers brings a member under 4 GB. The next cut is a TRUTH_PATH edition that reads only each fire's window (e to e + 240 minutes):
the same Path values, a fraction of the memory. T1 to T5 of the producers stand (their code is unchanged); T5 of the driver: the part files
above, twice equal (8 and 4 workers).
