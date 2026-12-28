# PREP_TCC1B, PREP_TCC1C3, PREP_TC4: the card of their leaving (edition 1)

**ARC for the JUDGE, 7 Oct 2026, board spA (FOR ARC 11:41:29Z: the three preps leave the register, a row with status OUT each).** These three prep steps rebuilt the whole day of COIN_C1, COIN_C3, COIN_C1B (PREP_TCC1C3, PREP_TCC1B, work_ARC/im_ed/drivers/rows_TCin_v2.py 49faf05cf7c3232c) and saved COIN_C10 and COIN_C5 rows (PREP_TC4, t3_TC_v4.py 78925a00bd85b3c6) only for TRUTH_COPIES (no other row of the register reads their pickles: needs and argv checked in PRODUCER_EDITIONS 6c79163ddb3cdc62). TRUTH_COPIES edition 9 of its card (CARD_TRUTH_COPIES_V9.md 85a72448f9539dc0; driver work_ARC/speed/tc6/drive_db2_TRUTH_COPIES_anyday_v4.py 8bc6d7da7da67ed2) reads those rows from the version's built parts instead; its T5 job 8894 (exit 0) gave the built TRUTH_COPIES text of 20 Jul r7 (5d98950de060d202) and 21 Jul r7 (9769e2a79de7eeff) without them. Each row below is the in-force row with status OUT and this card: the builder plans only rows with status IN, so none of the three is built again. Their code is not changed. The lines are the installer's standard form for these rows (no code of theirs is new).

| prep | in-force row | pool 8834 on 21 Jul |
|---|---|---|
| PREP_TCC1B | 60 (prod_COIN_C1B_v4.py 8abba6c5c6b2de0c) | 198.6 s, cpu 640 s, peak 22,868 MB |
| PREP_TCC1C3 | 59 (prod_COIN_C3_v4.py d5f716f789cc2d54) | 93.3 s, cpu 133 s, peak 24,173 MB |
| PREP_TC4 | 61 (prod_TRUTH_COPIES_v5.py 952cf97439f0673e) | 4.7 s, cpu 4 s, peak 2,414 MB |

INSTALL PASS PREP_TCC1B prod_COIN_C1B_v4.py 8abba6c5c6b2de0c IMPORT FAST PATH PASS jobs 8894
INSTALL PASS PREP_TCC1C3 prod_COIN_C3_v4.py d5f716f789cc2d54 IMPORT FAST PATH PASS jobs 8894
INSTALL PASS PREP_TC4 prod_TRUTH_COPIES_v5.py 952cf97439f0673e IMPORT FAST PATH PASS jobs 8894
