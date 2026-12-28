# PREP_SHAPE: the card of the prep member (edition 2)

A1E for the JUDGE, 7 Oct 2026, PAPER F258; SPEED, FOR A1E 13:23:53Z (1): LEVELS 122 s to 60 s at most. Edition 2 = edition 1 (CARD_PREP_SHAPE_V1 8447b0daa394a7a1, code/shape_speed_v1.py 7fc1a35ce5205f55) with ONE addition to prep(): A1's day() of each day it computes (D, and D-1 when its shape cache is not there) is also kept as LEVELS's own A1 cache entry A1day_<day>_<LEVELS input key>.pkl.gz in LEVELS's cache folder (work_LV4/cache_a1, the one the installed LEVELS driver drive_db2_LEVELS_anyday_v6.py e17d1780018a3a75 reads), through LEVELS's own code (prod_LEVELS_v13 A1Source._keep: its name, key, format and filter A1SET; an entry already there is kept as it is, never written over). LEVELS then reads A1's day of D instead of computing it (89.4 s of its 122 s on 21 Jul r7, MIN8). The shape cache itself is unchanged (same rows, same pickle). LEVELS's row gets needs + PREP_SHAPE (its edition 13, driver and card CARD_LEVELS_V15 unchanged).

Code: code/shape_speed_v2.py 4706cac5ab38e5a4; driver work_A1E/speed/shape/drive_shape_prep_v2.py 3ad532348d423d7d (through drive_db2_ruled_v1.py, as edition 1).

Tests:
- job 9079 (PREP_SHAPE v2 on 21 Jul into test folders, making 20 and 21 Jul): the LEVELS entries it wrote against the ones the LEVELS build made (work_LV4/cache_a1): 20 Jul and 21 Jul settings same, rows equal (1,920,960 each), manifest equal: EQUAL; P1 0 differ; the shape pickle of 21 Jul edb5d9e8a467a243 = edition 1's (job 8898); 41.5 s wall, peak 1,260 MB.
- job 9092 (T5): the installed LEVELS driver, unchanged, reading A1's day of D ONLY from PREP_SHAPE v2's entry: 20 Jul r7 body EQUAL b600794d15addd7a (41.5 s wall), 21 Jul r7 body EQUAL 099de35cc9015bb9 (30.4 s wall); MIN8 1.6 s on both (89.4 s before); peak 5,618 MB. 19 Jul r6 has no LEVELS file (LEVELS was first built at r7).

INSTALL PASS PREP_SHAPE shape_speed_v2.py 4706cac5ab38e5a4 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9079,9092
