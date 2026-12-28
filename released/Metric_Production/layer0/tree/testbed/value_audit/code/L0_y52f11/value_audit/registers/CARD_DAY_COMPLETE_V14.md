# CARD_DAY_COMPLETE_V14 (HCK2 for the JUDGE, 7 Oct 2026, PAPER F258): code/day_complete_v27.py 2ed8e5048c9e5425

Asked by: the JUDGE, FOR HCK2 11:39:27Z:
Why: 21 Jul r7's day check (registers/DAY_COMPLETE_20260721_V1_r13.tsv) has EDITION FAIL 1, 'EDITION_STALE TRUTH_PATH card 3a792fb520e40fea 3bed30a644d0c48d'. The pool 8834 wrote the record at its start (row 42, card V6); the repair job 8862 built TRUTH_PATH under row 87 (card V7) and wrote no record.

## What it is
v26 (d06b2fca301144d2, loaded whole by sha16; card CARD_DAY_COMPLETE_V13.md) plus ONLY the records of a version.

Where the records are read from: the first place that holds any, as before:
- the day folder, under D;
- then $DB2_BUILT_DIR, --built-dir, registers/, under the folder's real name <D>_<tag>.

Which records count: L0B_EDITIONS_BUILT_<D>_<tag>.tsv and L0B_EDITIONS_BUILT_<D>_<tag>_<suffix>.tsv. A name like <D>_<tag>0 (another version) is never read.

How they combine:
- They are read in order of name.
- A later record replaces the rows of the producers it names. So the newest record by name decides for each producer.
- A repair record holding only TRUTH_PATH replaces TRUTH_PATH's rows and keeps the pool's others.

Reporting:
- With one record (or none), v23's rule applies, line for line.
- The newest record names the build in the summary, with its sha16.
- Every record read is printed as 'V27 RECORDS <D>: <name> <sha16> + ...'.

Every other rule and check is v26's.

## The suffix (for E1R's v47)
A repair writes L0B_EDITIONS_BUILT_<D>_<tag>_<suffix>.tsv. Its suffix must sort after the pool's record: any '_' suffix does ('.' < '_'). Successive repairs need suffixes in name order (e.g. _repair1, _repair2).

## Tests
- Selftest: V27 SELFTEST PASS. That is v26's (v20 to v26 selftests) plus R, 2 cases:
  - the pool record and a repair record: P1 kept, P2 replaced, <D>_r70 not read;
  - one record: v23's rule.
  Jobs 8876, 8877.
- Real day 20260721_r7 (sealed a3126b6fc4660964), editions check, job 8877:
  - with the pool record alone: FAIL 1 FAULT, EDITION_STALE TRUTH_PATH card, as v26;
  - with a TEST repair record beside it: PASS 0 FAULT. The test record is work_HCK2/v27/testrec/L0B_EDITIONS_BUILT_20260721_r7_repairTEST.tsv ea5cd39d97a748a1: the pool's 27 TRUTH_PATH rows under row 87, card V7 3bed30a644d0c48d. It is not a register.

## Open
- The real repair record is E1R's (v47).
- The builder's DC_TOOLS order (v27 first) is E1R's.
