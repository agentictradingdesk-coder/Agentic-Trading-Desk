# PREP_Y1V2_D and PREP_Y1V2_DM1: the card of the prep members (edition 1 under A1E)

A1E for the JUDGE, 7 Oct 2026, PAPER F258; SPEED spE. Y1's day rows of one day and its fires, computed once and pickled (Y1.pkl, FIRES.pkl) for Y1, Y2, COIN_C5 and TRUTH_COPIES (work_CLK/drivers/rows_Y1_v2.py's form), now with THE Y1 CACHE (driver work_A1E/speed/y/rows_Y1_v3.py c5a712ef9fef45b5): the pickles of a day kept in {CACHE}/y1v2/rows_Y1v2_<D>_<key> (key: the in-force Y1, the fire list, book_ticker and quotes readers and the week's roster by sha16; KEY.json with the pickles' sha16); PREP_Y1V2_DM1 copies D-1's from there (byte for byte) instead of computing. The values are Y1's (registers/CARD_Y1_V9.md; code edition 5 prod_Y1_v5.py 064a00f34a9677cb).

Tests: job 8912 (computed 19, 20, 21 Jul; 20 Jul FROM THE CACHE for 21 Jul's DM1; pickles = the 20 Jul r5, r6 and 21 Jul r7 builds' bytes), job 8937 (edition 5: the same pickles), job 9006 (prove_Y1_v8 on edition 5: T1, 14 breaks, T3 to T5 PASS).

INSTALL PASS PREP_Y1V2_D prod_Y1_v5.py 064a00f34a9677cb T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9006,8912,8937
INSTALL PASS PREP_Y1V2_DM1 prod_Y1_v5.py 064a00f34a9677cb T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9006,8912,8937
