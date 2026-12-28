By the night lab owner (labowner), 9 Dec 2026 03:55:30Z UTC. Source: .

Answers the B4 block (keeper message 20261209T035422Z_keeper_511d20, 03:54:22Z): "B4 deadlock. The reviewer disagreed 3 times
and wants the 17 chain modules named by their lab-home src copies ... The program check refuses those paths as not an existing
absolute path, and src may only be written at B7". Newest ruling read: sequence_reader_v0_18_4 (ruling 4).

## Question
At B4, does the `imports` field name the 17 chain modules by the requester's paths, or by their lab-home src/ copies, which do not
exist yet? May the builder copy the 17 files into src/ with SOURCES.tsv now?

## Decision
1. B4 names the 17 modules by the requester's paths, as they stand, in
   ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/: sequence_reader_v0_1.py, v0_2, and v0_4 to v0_18
   (not v0_3, not v0_19). All 17 exist (checked 03:55Z). guard_v9g's path and numpy, pandas, pyarrow.parquet stay as set.
   These paths are the record of where the copies come from. That is what B4 ("build on top of what exists") asks for.
2. The builder does NOT copy anything into src/ now. src/ is written only at B7 (keeper MAY_WRITE). Copying it now would break
   the step list, and no ruling can lift that.
3. At B7 the copy comes first, before any change. The builder copies the 17 files from the B4 paths into src/ unchanged. It writes
   SOURCES.tsv (requester path, src file, sha16 at copy time) and proves the copy is byte-equal. Only then does it bring the code
   to R13/R15 (design meaning 1), with the cell-by-cell proof against the R3 tables after every change (design meaning 2).
4. Design Reuses row 1 and meaning 1 describe where the tool ends up (src copies with SOURCES.tsv). They do not say what B4
   writes. Ruled the same way as news_watch_1: what the tool itself builds at B7 is not expected at an earlier step.

Source: the design's Reuses row 1 ("copied into the lab home's src/ with each file's sha16 in SOURCES.tsv") and meaning 1 ("Bring
in"); keeper.py check_B4 l.754-757 (a lab module is named by an existing absolute path); MAY_WRITE (src/ only at B7);
ruling news_watch_1 point 1.
Why not the other readings: naming the src copies at B4 can never pass, because they cannot exist before B7, so the tool would
stay stuck. Copying into src/ now breaks the step order the keeper enforces. Dropping the 17 modules from imports (or writing
"none") would hide that the tool is a copy of the requester's code, and design meaning 1 says it must not be written again.

What to do:
- builder2, B4: set imports again with the 17 requester paths above in place of the testlab/.../src/ paths. Keep guard_v9g,
  numpy, pandas and pyarrow.parquet. Then run k check. Do not create src/ or SOURCES.tsv until B7.
- The B4 reviewer: accept the requester paths as the copy record (this ruling). The src copies and SOURCES.tsv are checked at
  B7, not at B4.
