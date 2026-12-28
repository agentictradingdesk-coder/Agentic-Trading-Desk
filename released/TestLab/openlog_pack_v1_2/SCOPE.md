# Scope: openlog_pack_v1_2 (OPENLOG_PACK_V1_2)

## Job
As the released openlog_pack_jsonl's next edition, for each due UTC hour of the guard's open log OPENLOG_V9 it packs a .parquet file with exactly the 11 old columns as rows of the 13 guard columns with run_id and guard null, and it sets a .parquet file that pyarrow cannot open aside as a member of the hour's tar under its base name (sha256 checked, no rows, named in the ledger row with reason "unreadable parquet" and its tar member), so the rest of the hour packs, all else as OPENLOG_PACK_JSONL_V1_0.

## Not its job
- It never changes how originals are removed: as V1_1, only after the tar and the pack are verified (ASK.md, Not its job).
- It never changes the guard or what the guard logs (ASK.md, Not its job).
- It never repairs an unreadable file: its bytes go into the tar as stored and it adds no rows (ASK.md, Not its job and Job point 2).
- It never guesses run_id or guard for an old row: both stay null, and row values are copied as stored (Design, Never recompute).
- It never packs an hour holding a .parquet file with any other column set (such as 12 columns): that hour fails as in V1_1, nothing is packed, the reason goes in the ledger, and other hours go on (ASK.md, Job point 1 and Example 4).
- It never packs an hour with a bad .jsonl line: that hour still fails (ASK.md, Job point 2, openlog_pack_jsonl ruling 1).
- It never changes the outputs' places: PACK_DIR/day=YYYYMMDD/hour=HH.parquet, TAR_DIR/OPENLOG_V9_YYYYMMDDTHH.tar.zst and PACK_DIR/PACK_LEDGER.parquet stay as V1_1; only the ledger row also names set-aside files (ASK.md, Output).

## Who calls it
Tidy (disk), to pack every finished hour and keep WDBLACK free, first the hours 20261207T12, T13, T14 and T17 that openlog_pack_jsonl failed. The lab owner and Sleuth read the packs to see which days a run read (ASK.md, Requester and Who uses it).
