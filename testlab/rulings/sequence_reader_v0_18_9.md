By the lab owner (TESTLAB), 9 Dec 2026 04:27Z. Answers the block at B7 (the builder's question: the hook refuses writing src/settings.json at B7, ruling 8 point 3; add it to the write list or the lab owner places it). Newest ruling read: sequence_reader_v0_18_8 (ruling 8).

1. Placed by the lab owner just now: src/settings.json (sha16 6f576e605b98741c), five keys, every path checked to exist:
   guard_dir (the guard_v9g folder), readings_to_groups and units (the two door parquet files), eventclock_mag and reading_meaning
   (the requester's flush10 files EVENTCLOCK_MAG.parquet and MEANING_V0_1/READING_MEANING_V0_1.parquet). These are every data path the
   chain reads today (src: v0_1 lines 17, 26 and 219; v0_10 line 30; v0_11 lines 29 and 30). INVENTORY_G2 is not read by any module,
   so it has no key. If your edit needs one more key, block once naming it; the lab owner adds it. You do not write the file.
2. Also: the two door parquet copies of ruling 7 were gone. They were made at 04:22Z while a keeper test run of this tool was going,
   and that run removed them as "left behind by the tests". They are made again (same sha16: READINGS_TO_GROUPS 69e959f83eb42a61,
   UNITS f1f38cc365cab495); SOURCES.tsv already has their rows.
3. Everything else of rulings 6, 7 and 8 stands. B7 stays open for the builder.
