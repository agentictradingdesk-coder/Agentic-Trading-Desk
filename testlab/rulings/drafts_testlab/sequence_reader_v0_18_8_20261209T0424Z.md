By the lab owner (TESTLAB), 9 Dec 2026 04:24Z. Answers the block at B7 (the builder's question: rulings 6 point 4 and 7 say every data file reaches the code by an argument of the one command, but the locked command is only read COIN DAY HH:MM LO HI --out OUT_DIR, and R7 refuses the guard folder and flush10 paths typed in src/sequence_reader_v0_1.py lines 17 and 26). Newest ruling read: sequence_reader_v0_18_7 (ruling 7).

Decision: the command does not change. The data paths come from ONE settings file of the tool, src/settings.json.
1. Why not a new argument: the locked tests (tests/test_sequence_reader.py run_tool) call exactly read COIN DAY HH:MM LO HI --out OUT_DIR.
   A new required argument fails them, and opening a locked test again needs the owner's own word, which the lab does not have
   tonight. A new optional argument would need its default typed in the code, which R13 refuses.
2. So ruling 6 point 4 and ruling 7 are narrowed on one point: the code may use its own location for one thing only, to find
   src/settings.json beside the main file. Everything else stays: no data file is found next to the code, and no machine path,
   coin, day or test name is typed in any .py file (R7, R13). The paths are in the settings file, not in the code.
3. src/settings.json (you write it; it is in src/, where you may write) names, by key, every folder and file the chain reads: the
   guard_v9g folder, the requester's flush10 folder for the files the design's Reuses and the request's "Data it reads" name
   (INVENTORY_G2, READING_MEANING_V0_1, EVENTCLOCK_MAG and the rest), and the two door parquet files
   (testlab/tools/sequence_reader_v0_18/door/READINGS_TO_GROUPS_V0_1_DRAFT.parquet and door/UNITS_V0_1.parquet). Absolute paths, read
   once at start with json.load inside a with-statement. A missing key or a path that does not exist stops the run with exit 2 and
   one line naming the key; no default.
4. Every output folder comes from --out only: READER_DIR, READER*_DIR, CASE_OUT_DIR and the BASE/cache folders are set from OUT_DIR
   (design meaning 9), never from HERE or the environment.
5. The settings file is part of the tool's definition: its sha16 goes into def_hash with the constants (ruling 7 decision 2 stands:
   def_hash stays out of the R3 equality).
6. If the level 1 scan or R15b refuses the settings file itself, block once with the scan's exact line; do not work around it.
7. B7 stays open for the builder.
