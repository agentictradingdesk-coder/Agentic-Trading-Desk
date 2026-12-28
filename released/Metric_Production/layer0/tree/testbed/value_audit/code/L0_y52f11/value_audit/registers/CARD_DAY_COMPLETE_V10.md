# CARD_DAY_COMPLETE_V10: V9 plus EDITION's rule E6 on the two kinds of record row the builder allows since day_build_v38 and v39 (a producer's own lower edition anywhere in the closure; a ruled pin) (HCK2 for the JUDGE, 7 Oct 2026, PAPER F258)

The tool: code/day_complete_v23.py 37ec97a0080f19cd = code/day_complete_v22.py 662e1a084d6995ff imported whole (its sha16 checked: another file stops the run) with one change in EDITION's rule E6 and the record's note column read. Every other check of V9 (registers/CARD_DAY_COMPLETE_V9.md ae25cfc2dc16ba26) runs as v22 runs it and gives the same rows (part 4). Its calls are v22's.

## 0. In short (for the owner)

- The day builder now allows two kinds of load of another producer's older edition: that producer's own lower edition under its in-force edition (day_build_v38 (b)), and a ruled pin listed in registers/GUARD_PINS_RULED_V1.tsv (day_build_v39 (P): COIN_C2 v5 and WORDS v12 reading old LEVELS editions on purpose). v22 called both a stale load and would have failed the seal on COIN_C2 and WORDS. v23 notes the first, checks the second against the pins register, and fails any pin not in it.

## 1. What changed from V9, each with its source

- E6a: a record row of role OWN_CHAIN (another producer X's lower edition under X's in-force edition) is a NOTE (the JUDGE 21:01:05Z (3); code/day_build_v38.py 7f18f2b052b1cb8a (b)).
- E6b: a record row of role PINNED_RULED is a NOTE when its pinned file (basename) and sha16 with its importer (the row's note 'from <file>'; the importer's sha16 from the record when the record names that file) are a row of the newest registers/GUARD_PINS_RULED_V<n>.tsv (V1 da19d97825450f33, ARC; --pins FILE or DB2_PINS for a test); else FAULT EDITION_PIN_UNRULED <P> loads <X> <file> <sha16> (FOR HCK2 23:51:42Z, code/day_build_v39.py ea3518b03065a68e (P)).
- Any other stale load of another producer (an import, a loader target, PINNED_OLD of a test guard): FAULT EDITION_STALE, as V8.

## 2. The proof (every file in work_HCK2)

- Selftest of the installed file (code/day_complete_v23.py --selftest): v20 FIFTHS 26 and HEALTH 19, v21 EDITION 18 and FOLD, v22 CLOCK 10, and E6 7 cases on records in day_build_v39's form: a record with no pin quiet; OWN_CHAIN of another producer quiet (a NOTE); a ruled pin quiet (a NOTE); a pin with no row, a pin of another sha16 and a pin from another importer each caught (EDITION_PIN_UNRULED); a stale import caught (EDITION_STALE).
- Job 8705 (draft 1, the same bytes; work_HCK2/v23_r1): the pair 20260720_r4 20260721_r6 as job 8643 ran v22: the day registers equal row for row (12,345 and 12,560 rows; the LOOKAHEAD census NOTE seconds aside); the pair register equal but 982 NOTE rows that quote a card edition installed between the two runs (CARD_C10_V2 -> V3 and the like: same verdicts); SEAL FAIL as v22's (the finals are of the old editions and clock), exit 5. The finals hold no build record: E6 is reached first on the rebuilt days (board 1l).

## 3. The hook

- code/day_build_v39.py calls DC_TOOLS = (day_complete_v22.py, day_complete_v21.py): with ruled pins in a member's record, v22 fails the seal. The builder's next edition names day_complete_v23.py first (FOR JUDGE, HCK2 23:5xZ).

## 4. Open points (the recommended choice first; v23 applies A until ruled)

- O15 A: a ruled pin is checked by name and sha16 of the pinned file and its importer, both as in the pins register (the builder's own test). B: the pinned file alone.
