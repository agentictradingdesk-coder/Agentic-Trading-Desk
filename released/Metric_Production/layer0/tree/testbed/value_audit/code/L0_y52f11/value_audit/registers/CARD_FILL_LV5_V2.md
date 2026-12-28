# FILL_LV5 (the fill of LEVELS's fires-base families): the card of edition 2 (member PREP_LVF_E1)

**Edition 2 (DB2 for the JUDGE, 6 Oct 2026, OPT (a), the JUDGE work order 16:41Z: faster, the same bytes).** The fill is work_LV5/fill_LV5_v1.py
(a05ce4b1e6c3fd00, LV5, LEVELS edition 5; its docstring is its card: each input producer's value at every engine CUSUM EXHAUSTION fire second
and booked position second of a day, one pass per producer per day, its own point function; the check: the producer's own plain at(e) on 3 fire
seconds). LEVELS (prod_LEVELS_v8.py) reads its pickle <out>/<P>_<key>/<D>.pkl.gz, key = the sha16 of the producer's files (unchanged here).
Edition 2 is ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_opt/fill_LV5_v2.py (c29ceb3f23a21fec) with two changes and nothing else:
1. The check of E1: its plain E1.at(e) runs with the fill's inner workers (E1's own Pool over the coins, as the fill's _run already does).
2. The pickle is written by gzip with mtime 0 (edition 1 wrote the clock into the gzip header): the same content gives the same file.
Its driver is work_DB2/drivers_opt/prep_db2_lvfill_v2.py (aa329f93a5762cab) = drivers_v3/prep_db2_lvfill_v1.py (b307b1be9bb5fe9e) with
edition 2 of the fill and an 8th argument, the inner workers (edition 1 passed 1). The register row (work_DB2/opt2/ROWS_OPT_V1.tsv) also
links the packs of D-22 to D (edition 1: D-4 to D).

## Where the time went (measured, 20260720, test roots work_DB2/opt2/e1_<job>)

| Run | Wall | Memory | What |
|---|---|---|---|
| job 8447: edition 1 as in force (links D-4 to D, 1 worker), cProfile | 562.4 s | 833 MB (the process) | E1's _run 4 times (the fill 353.6 s, 3 checks 208.7 s); 1,079 Hyperliquid packs of D-22 to D-5 parsed again (264.5 s) though packs_l0b holds them byte for byte (BTC 20260627 0b3bea294440955d both); raw reads 195.3 s |
| job 8448: edition 1, links D-22 to D, 1 worker, cProfile | 120.6 s | 944 MB | 198 packs parsed (those not in packs_l0b), the fill 76.1 s, checks 44.3 s |
| job 8449: edition 1, links D-22 to D, 4 workers | 74.5 s | 805 MB (the process) | the checks still 1 worker |
| job 8537 run c: EDITION 2, links D-22 to D, 4 workers | 19.6 s (run a 49.7 s cold) | 2,084 MB the process group | 3.5 cores |
| job 8471: edition 1 as in force, 20260721 | 340.7 s | 802 MB (the process) | |
| job 8484: EDITION 2, 20260721, twice | 25.5 s and 24.3 s | 687 MB the largest process | 3.2 cores |

The day builds at edition 1: 492.6 s median, 609.6 s max, 1,027 MB median (work_DB2/v33/PRODUCER_TABLE_V1.tsv 704ab62e6885bdd8).

## The same bytes

| Day | Edition 1 | Edition 2 | Verdict |
|---|---|---|---|
| 20260720 (job 8537: edition 2, edition 1, edition 2 back to back, links D-22 to D) | decompressed 2b440130f38f1b07 (93,350 bytes) | 2b440130f38f1b07 both runs; the file effeac56ab7a09bb both runs | SAME |
| 20260721 (jobs 8471 and 8484) | f2f27e0da0865268 (91,858 bytes) | f2f27e0da0865268 both runs; the file ae5668ca726039dd both runs | SAME |
| edition 1 in force against edition 1 with links D-22 to D and 4 workers (jobs 8447, 8448, 8449, run together) | 9be6eaffc1ab10c4 | 9be6eaffc1ab10c4 | SAME: the links and the workers do not change the bytes |

The pickle's manifest names every raw file the reader read: a Hyperliquid file that reaches the store between two runs adds its line (job 8483
against 8447: +26 lines, LDO and OP 27 and 28 Jun, RENDER 29 Jun to 2 Jul, written by the download job 8467; rows, seconds, fires, positions
and the check equal); so two runs are compared only back to back (job 8537). The finals' fills (job 7028 for 20 Jul, job 7030 for 21 Jul) were
made before those files arrived: they differ from today's in the manifest only (7028 against 8448: 150 lines, rows equal).

## T1 to T5
E1's code (prod_E1_v1.py b9d01d805c0a25f0) and the fill's rules are unchanged: E1's T1 to T4 stand. The fill's own check: 3 of 3 seconds EQUAL in
every run above. T5: edition 2 twice gives the same file (effeac56ab7a09bb, ae5668ca726039dd).
