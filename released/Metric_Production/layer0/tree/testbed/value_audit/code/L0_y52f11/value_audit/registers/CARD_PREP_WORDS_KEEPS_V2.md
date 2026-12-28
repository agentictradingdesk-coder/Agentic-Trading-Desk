# PREP_WORDS_KEEPS: the card (edition 2)

**Edition 2 (ARC, 7 Oct 2026)** = edition 1 (CARD_PREP_WORDS_KEEPS_V1.md 47d4bc20a29cd951, its install refused: job 8949 ended exit 1, its 21 Jul half stopped by its own guard on the r6 pointer) with only the INSTALL PASS line: jobs 8961 and 9012 (both exit 0; 8949's 20 Jul half, the keeps EQUAL, is the keep job 9012 read for 20 Jul). Edition 1 follows.

**Edition 1 (ARC for the JUDGE, 7 Oct 2026, board spA; FOR ARC 11:05:18Z SPEED: PREP_WORDS_KEEPS 171 s, 10.5 GB)**: the keeps WORDS reads outside its l0b root, made by work_WRD7/keeps37/drive_WORDS_KEEPS_v6.py 719b626b3d1f7a4d (WRD7; its docstring is its rules: what each keep holds, where it is written, the checks against the parts), now through its edition 8, code/drive_WORDS_KEEPS_v8.py 92cef7abdd5153f8 (= edition 6 imported whole by its sha16, every mode, keep, check, place and byte rule) with two keeps made with less work, their rows the same: a1, the rows of A1's S12 and S13 read from A1's BUILT PART of D under the root the day builder forces (each value read back as inputs_WORDS_v8.num reads an l0b value), in place of A1.day(D) whole; c1f, C1's own coin_job (unchanged) run only for the roster coins that have a fire on D, each on its own fires' points, in place of C1._run on every fire point for every roster coin and BTC. The manifests of these two keeps change (the part's line; the files of the coins run): WORDS writes no manifest in its rows.

| test | job | result |
|---|---|---|
| the keeps | jobs 8949 (20 Jul r7) and 8961 (21 Jul r7, the root forced to the r7 version as the builder forces it): days mode a1,c1f with the part checks (a1 EQUAL 2,880 rows to the A1 part), then edition 6's own compare mode against the keeps the pool made: a1 S12, S13 and c1f S25, S25.engine_off EQUAL by content both days; the manifests DIFF (as said above) | PASS |
| T5 of the reader | job 9012: WORDS (drive_l0b_WORDS_v13.py 83829f18a902f1a6, build mode, the pool's banner) on E1R's WRD_SD tree with D's A1mkt and C1F from edition 8: 20 Jul r7 e33a57ff036e6a77 = built e33a57ff036e6a77, 21 Jul r7 4e42ee5a4b4abc14 = built 4e42ee5a4b4abc14 | PASS |
| cost | a1: 0.5 s and 0.7 s (pool 8834 on 21 Jul: 32.6 s); c1f on 21 Jul, edition 6 and 8 one after the other in job 9012: wall 272.7 -> 156.1 s, cpu 97.2 -> 88.4 s, max RSS 3,943 -> 5,386 MB (the machine busy; pool 8834: 118.7 s) | a1 gone, c1f faster |

INSTALL PASS PREP_WORDS_KEEPS drive_WORDS_KEEPS_v8.py 92cef7abdd5153f8 IMPORT FAST PATH PASS jobs 8961,9012
