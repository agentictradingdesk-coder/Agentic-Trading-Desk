# CARD_DAY_COMPLETE_V8: V7 plus EDITION (every part made by the newest passed edition of its producer, registers/PRODUCER_EDITIONS.tsv; blocks a seal) and HEALTH on the register V2 (the 71 copies at the fire under their metric) (HCK2 for the JUDGE, 6 Oct 2026, PAPER F258; board item ec)

The tool: code/day_complete_v21.py 0381db136adbf5d1 = code/day_complete_v20.py cb6c7853d3476c69 imported whole (its sha16 checked: another file stops the run) with (ec) EDITION and (b2) the HEALTH fold. Every check of V7 (registers/CARD_DAY_COMPLETE_V7.md 21858177208a3cb7) runs as v20 runs it and gives the same rows (part 4). Nothing is fixed by the tool: every fault is named with its rows. The full rules are the tool's docstring.

    python3 day_complete_v21.py <D> --root <l0b root> --for <roster root> --workers 2 [v20's options]   (after each seal, called by code/day_build_v36.py; exit 0 SEAL PASS, 5 FAIL, 6 WAIT)
    python3 day_complete_v21.py <D-1> <D> --history <dirs> --workers 2 --for <roster root> --fifths-types <types register> --registry <list of record>   (the pair: v20's pair checks too; a runner job)
    python3 day_complete_v21.py --editions <day folder> [--editions-register FILE] [--reg DIR]   (EDITION alone, in a second; exit 0 PASS, 7 FAIL)
    python3 day_complete_v21.py --selftest

## 0. In short (for the owner)

- The owner, about 20:1xZ: 'whenever we build a day each producer should be the last version and that has to be done via the day build script'. v21 is the check after the seal: a part made by any edition other than its producer's newest row in registers/PRODUCER_EDITIONS.tsv is a FAULT EDITION_STALE, and the seal fails.
- On today's finals (20260720_r4, 20260721_r6) against the rebuild's editions (E1R DRAFT_V6 and V7): 16 stale parts each day (A1 A2 A4 A5 A7 B1 C1 C3 C12 COIN_C2 D1 FIFTHS LEVELS NAUTILUS TRUTH_PATH WORDS), 43 current. Only the rebuild can pass.
- HEALTH now counts 1,048 metrics (the register V2); each of the 71 copies at the fire is checked and hangs under the metric it copies.

## 1. What changed from V7, each with its source

- (ec) EDITION per day, a blocking check: FOR HCK2 20:11:59Z, 20:12:18Z, 20:14:17Z (4); FOR ALL 20:19:40Z (one list of the newest editions, rows only added, written only by the install step of the day build script); FOR HCK2 21:36:16Z (the columns of E1R's draft header; a day built by day_build_v36 without its record is a FAULT).
- E6 (a load of another producer's edition that is not its newest row): DB2's record (work_DB2/v36/blk5.py, roles LOADER and the import closure) and the JUDGE 21:01:05Z (3): a producer may import its own lower editions, any other producer's file only at its newest row.
- (b2) HEALTH on METRIC_REGISTRY_V2 611ed8f21d683d3a (MRG 20:50:56Z 'MRG REGISTER V2 DONE 1048'; FOR HCK2 19:07:09Z: 71 copies at the fire under their metric, count 1,048).
- --workers defaults to 2 (v20: 8); the exit code carries the seal (0, 5, 6).

## 2. What it reads (each checked by its sha16 in the job)

- code/day_complete_v20.py cb6c7853d3476c69 (which checks v19, v17, lah_lookahead_v2, d2d_rows_v1 by sha16); the day folder: parts/<P>.manifest.tsv (producer, edition, edition_sha16), BUILD_PLAN.tsv (its first line names the builder).
- registers/PRODUCER_EDITIONS.tsv (or --editions-register): '#' lines skipped; header with producer and edition_sha16 (or code_sha16); optional edition, settings_sha16, driver_sha16, card_sha16 (the columns of E1R's draft header, DB2 blk1.py PE_REG_COLS). The newest row of a producer is its last row in the file.
- The build's record L0B_EDITIONS_BUILT_<the folder's real name>.tsv: the day folder, then $DB2_BUILT_DIR, --built-dir, registers/. DB2's long form (day, version, producer, role, file, sha16, of_producer, row, note) or one row a producer (edition_sha16, settings_sha16, driver_sha16, card_sha16).
- registers/METRIC_REGISTRY_V<newest>.tsv (V2 611ed8f21d683d3a: 1,048 kind metric, 71 kind copy_at_fire); the rest as V7.

## 3. The new checks, each rule exact

### (ec) EDITION, per day, from the day folder alone

- E0: no register, or no producer or code sha16 column: one FAULT EDITION_NO_REGISTER; E1 to E6 not run.
- E1: a part whose manifest names no edition sha16: FAULT EDITION_NO_STAMP <P>.
- E2: a part whose producer has no row in the register: FAULT EDITION_NO_ROW <P>.
- E3: a part whose edition sha16 is not its producer's newest row: FAULT EDITION_STALE <P> <built sha16> <in force sha16> (both file names beside). The same sha16 under another file name: a NOTE. A part made by its newest edition (and passing E4, E6): a NOTE CURRENT.
- E4: the build's record: the manifest's sha16 is one of its CODE or REUSED rows of <P> (else FAULT EDITION_RECORD_DIFFERS <P>); its SETTINGS, DRIVER and CARD rows equal the newest row's sha16 where both name one (else FAULT EDITION_STALE <P> settings|driver|card <built> <in force>); a part the record lacks: FAULT EDITION_RECORD_DIFFERS. No record: a FAULT EDITION_NO_RECORD when BUILD_PLAN.tsv names day_build_v36 or newer (FOR HCK2 21:36:16Z (4)); else a NOTE (settings and driver not compared; E3 still runs).
- E5: a producer of the register with no part on the day: a NOTE (COVERAGE judges an absent producer).
- E6: a record row loading another producer's code (of_producer X, not <P>, a producer of the register; not SETTINGS, DRIVER or CARD) whose sha16 is not X's newest row: FAULT EDITION_STALE <P> loads <X> <built> <in force>. <P>'s own lower editions are allowed.
- The verdict: FAIL with any FAULT; EDITION is in the seal (v20's eight and EDITION: nine blocking checks).

### (b2) HEALTH on the register V2

- Each register row is checked as v20 checks a metric (V7 part 3 (b)). A row of kind copy_at_fire then hangs under the metric its definition names ('copies <P>.<S> at the fire'): its row becomes rule HC, a NOTE, and its FAULT, if any, is a FAULT of that metric (the metric's words: 'FAULT: COPY n (...)'). A copy of no metric of the register (V2: TRUTH_COPIES S71, EF.ef_rs_coin_state, made by no producer) keeps its own verdict on its HC row. One rule-H row a metric of kind metric (1,048 on V2); the H0 row counts both. A register without a kind column: as v20.

## 4. The proof (every file in work_HCK2)

- Selftest (the installed file, job 8598, work_HCK2/v21_inst/SELFTEST.txt): v20 FIFTHS 26 of 26 and HEALTH 19 of 19; EDITION 18 cases: 5 clean quiet (with and without a record, both record forms, the same sha16 under another name, a day built by day_build_v33 with no record), 13 plants each caught by its rule alone (a stale part, a newer row after the build, a producer with no row, no register, no sha16 column, no stamp, a record naming another edition, a stale settings file, a record without a part, a load of another producer's old edition, a stale driver, a record without the part's code, a day built by day_build_v36 with no record); FOLD 4 cases and on METRIC_REGISTRY_V2 (1,048 H, 71 HC).
- Real days (job 8588, draft 1 602eddbb279bacf6, the same E0 to E3 and fold code; work_HCK2/v21_proof/PROOF_V21_D1_V1.txt b0ba6a074fff7b45): a register made from the finals' own manifests: 0 FAULT, 59 of 59 CURRENT each day; a real copy of 20 Jul's manifests with the FIFTHS sha16 planted: 1 FAULT, E3 FIFTHS alone; a newer A1 row: 1 FAULT, E3 A1 alone; no register: E0. The pair against v20's run on the same folders and root (job 8547): every row kept but LOOKAHEAD NOTE rows differing only by the census seconds; every HEALTH verdict equal; the table 4d43db26e7355654 equal.
- One day as day_build_v36 calls it (job 8593, draft 2 459b510e15a8e17b): 20260721 alone in 84 s, 2 workers, peak 5,232 MB, exit 5 (SEAL FAIL).

## 5. The finals 20 and 21 Jul (volat_l0b/20260720 -> 20260720_r4, 20260721 -> 20260721_r6, built by day_build_v32)

- Against E1R's DRAFT_V7 66b7d66af0e83c34 (job 8598): EDITION FAIL 16 each day (v21_inst/ed/d20/EDITION_CHECK_20260720_V1.tsv a153637b38bb4dd4, d21 119e369d998d79e4). Against the default registers/PRODUCER_EDITIONS.tsv: E0 (not seeded at 21:39Z).
- The pair (job 8588, --for root_phase1): SEAL FAIL: MIDNIGHT 1 (NAUTILUS S55), FIFTHS 1 a day (F0, edition 6), HEALTH 404 of 1,048 a day (all FIFTHS F0), EDITION 16 a day; DAY TO DAY 187,174 to the review (FIFTHS 186,540: edition 6's NO_NONE_CLASS empties).

## 6. The command after every seal (DB2's close step in day_build_v36, work_DB2/v36/blk5.py close_steps36)

    python3 code/day_complete_v21.py <D> --root <l0b root> --for <the build's VOLAT_FOR> --workers 2 [--reg/--md/--full <the build's folder> for a test build]

One day: 84 s with 2 workers, peak 5,232 MB (job 8593); the pair: 240 s, peak 5,498 MB (job 8588). MEM_MB of the job that runs it: 7,930 (the largest peak on these days, 7,204 MB, job 8355, plus 10 percent).

## 7. Limits, gaps and the open points (the recommended choice first; v21 applies A until ruled)

- O12 A: EDITION blocks a seal at any FAULT (the JUDGE's rulings above). B: E4 and E6 to the review.
- O13 A: a register row is in force when it is the producer's last row; the register has no 'withdrawn' state (rows only added). B: a status column read when DB2 adds one.
- Gap: no record of day_build_v36 exists yet; E4 and E6 are proven on synthetic records in DB2's form (blk5.py BUILT_COLS) only, and are measured again on the rebuilt 20 and 21 Jul (board 1l).
