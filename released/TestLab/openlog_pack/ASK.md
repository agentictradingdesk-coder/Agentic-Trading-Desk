# Request: openlog_pack

## Requester
Tidy (disk) with Sleuth, through the coordinator, 9 Dec 2026 10:34Z UTC.; disk target 500 GB free on WDBLACK
(161 GB free at 10:34Z).

## Job
Pack each finished UTC hour of the day guard's open log (one tiny parquet per process exit) into one parquet per hour, and move the
original small files aside in one tar per hour, with proof that every row and every byte is kept.

## Not its job
- It never changes guard_v9g.py (stamped) and never changes what the guard logs.
- It never deletes anything: originals go into a verified tar; the tar is placed where Tidy's settings say.
- It never touches the current hour or any hour younger than 2 hours (a run may still read its own rows back by run_id).
- It never packs any folder other than OPENLOG_V9.

## Who uses it and for which decision
Tidy runs it hourly (and once for the backlog) to keep WDBLACK above its free-space target. Any audit (gate_v3f read-back, keeper,
Archie) that needs an old run's rows reads the hour pack instead of the small files, by run_id or program.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/story_states_v0_1/picture_v1/cont_model_v1/plan_ab/MODEL1/tool_v4/OPENLOG_V9 | utc, program, program_sha16, pid, file, coin, day, allowed, refused, reason, via, run_id, guard (all) | - | the file name's UTC stamp <program>_<YYYYMMDDTHHMMSSZ>_<pid>_<ns>_<rows>.parquet = when the process flushed | every hour, it is a log, not market data |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| hour | text | UTC hour | the hour to pack, or "all" for every finished hour older than 2 h | 20261209T02 |
| settings | text | path | settings file: LOG_DIR, PACK_DIR, TAR_DIR, MIN_AGE_H=2 | settings/openlog_pack.env |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| (pack) PACK_DIR/day=YYYYMMDD/hour=HH.parquet | parquet | - | every row of every file of the hour, all 13 guard columns as stored, plus src_file (text, the file name), src_bytes (int64), src_sha256 (text) |
| (tar) TAR_DIR/OPENLOG_V9_YYYYMMDDTHH.tar.zst | tar, zstd | - | the original files, byte for byte (zstd keeps SEAGATE8 at ~1-2 GB a day instead of ~30) |
| (ledger) PACK_DIR/PACK_LEDGER.parquet | parquet | - | one row per hour: hour, n_files, n_rows, bytes_in, pack_bytes, tar_bytes, tar_listing_equal, rows_equal, sha_equal, moved, status (PACKED / WAIT / REFUSED), at_utc |

## Examples

### Example 1: normal
- Input: ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/story_states_v0_1/picture_v1/cont_model_v1/plan_ab/MODEL1/tool_v4/OPENLOG_V9 ; call: pack 20261209T02
- Expected: n_files 240137, n_rows 240137, bytes_in 1901303061, 0 unreadable; pack has 240137 rows and 240137 distinct src_file;
  the tar lists the same 240137 names with the same sizes; rows_equal, sha_equal and tar_listing_equal true; status PACKED; after
  the run no file named *_20261209T02????Z_* is left in OPENLOG_V9.
- Worked by: separate recount 10:4xZ 9 Dec (os.scandir of OPENLOG_V9 with name stamp 20261209T02, pq.read_metadata on each file):
  240137 files, 1901303061 bytes, 240137 rows, 0 unreadable, schema of 13 columns as listed.

### Example 2: edge
- Input: ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/story_states_v0_1/picture_v1/cont_model_v1/plan_ab/MODEL1/tool_v4/OPENLOG_V9 ; call: pack <the current UTC hour>, and pack all at 10:45Z
- Expected: the current hour and the hour before give status WAIT, nothing written, nothing moved; "all" packs
  only hours up to and including 20261209T07 at 10:45Z.
- Worked by: rule MIN_AGE_H = 2 (a guarded run reads its own rows back right after it exits; keeper.py GUARD_LOG checks writing there).

### Example 3: must refuse
- Input: ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/story_states_v0_1/picture_v1/cont_model_v1/plan_ab/MODEL1/tool_v4/VIEWERS_LOG ; call: pack all with LOG_DIR set to that folder
- Expected: refused, with the message saying only OPENLOG_V9 is packed.
- Worked by: "Not its job": it never packs any other folder.

## Accepted when
Tidy runs "pack all" on the real backlog (about 4.1 million files, 7-9 Dec) and WDBLACK gains about 30 GB, the ledger shows every
hour PACKED with rows_equal, sha_equal and tar_listing_equal true, and a gate_v3f read-back of one run of 8 Dec by its run_id finds
the same rows in the pack as the tar holds.

# Design: openlog_pack

## Request
REQUEST.md of Tidy with Sleuth (through the coordinator), 9 Dec 2026 10:34Z UTC.

## Closest existing tool
feed_day_move (testlab/tools/feed_day_move, Tidy's daily move of sealed feed days to SEAGATE8 as tars): it moves whole day folders of
market data and checks them by MANIFEST; it cannot read the guard's 1-row parquet files, keep their rows in one queryable pack, or
pick hours by the name stamp.

## Reuses
| what | absolute path | used for |
|---|---|---|
| the guard's file name and columns | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/story_states_v0_1/picture_v1/cont_model_v1/plan_ab/MODEL1/tool_v4/guard_v9g.py | flush() names each file <program>_<UTC>_<pid>_<ns>_<rows>.parquet; the 13 columns are copied as stored |
| feed_day_move | ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/feed_day_move | its tar-then-verify-then-move order and its ledger style |

## Steps inside the tool
1. Refuse unless LOG_DIR's base name is OPENLOG_V9: settings -> REFUSED row in the ledger, exit 2.
2. List LOG_DIR once (os.scandir), group names by the stamp's hour (regex _(\d{8}T\d{2})\d{4}Z_): names -> {hour: [files]}.
3. Keep hours older than MIN_AGE_H (2) and not yet PACKED in the ledger; others WAIT: groups -> hours to do.
4. Per hour, one at a time: read each file's bytes once; sha256 of the bytes; parquet rows from those same bytes (pa.BufferReader):
   files -> one table with src_file, src_bytes, src_sha256 added; write PACK_DIR/day=D/hour=HH.parquet (zstd) to a .tmp then rename.
5. Write the tar of the same files with the same bytes (tarfile, then zstd) to TAR_DIR as .tmp, then rename.
6. Verify from disk, not from memory: pack row count = sum of the rows in the names' <rows> field = rows read; distinct src_file =
   n_files; the tar's listing (names, sizes) = the files; sha256 of each tar member = src_sha256. Any difference: status FAIL, nothing moved.
7. Only after 6 passes: remove the hour's originals from LOG_DIR (the tar holds them, so this is a move aside); append the ledger row.

## Generic
- Can vary: any hour of any day, any program name (names with underscores), files with many rows, the backlog or one hour.
- Proven by: a test on two real hours not in the examples (20261208T14 and 20261207T13), one holding a file of more than 1 row, and a
  tool name with underscores (proof_sequence_reader_v0_18); a planted unreadable file makes that hour FAIL and moves nothing.

## Never recompute
- The guard's rows are copied as stored (utc, run_id, refused, reason...); nothing re-judged or re-masked.

## Rules that apply
R3 R6 R7 R9 R12 R15 R15b of testlab/keeper/RULES.md; lessons: nothing is deleted (move aside, verified); one heavy job at a time with
a memory and time cap (heavy jobs froze the Mac, 23 Nov and 8 Dec); a WAIT is not a case (L-028).

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text.
- Reads: LOG_DIR listed once per run (measured 28-37 s for 4.1 million names); each file's bytes read once, both sha and rows from them.
- Kept and reused: the ledger; hours already PACKED are skipped, so the hourly run does one new hour.
- Shared work computed once: the listing.
- Writes: one pack and one tar per hour, the ledger row; written once, .tmp then rename.
- One unit (one hour, 240137 files, 1.9 GB, measured 9 Dec): listing 37 s, metadata of every file 54 s; full read and tar
  estimated under 300 s. Full backlog (~60 hours, 4.1 million files): about 1 h once, run with a memory cap (4 GB) and time cap.
  Limit: 300 s an hour, else redesign first.

## Meanings decided
| question | decision | source |
|---|---|---|
| Change the guard to one appended file a day instead? | No. guard_v9g is stamped and never edited in place; a new guard version would need every caller and the gates moved. Packing finished hours gives the same disk result with no reader change for fresh runs. | coordinator rule in guard_v9g.py docstring: "a stamped program is never edited in place"; lab owner 9 Dec 10:4xZ |
| How old must an hour be? | 2 hours | a run reads its own rows by run_id right after exit; longest guarded run in the keeper is under 1 h (speed rule) |
| Where do tars go? | TAR_DIR in the settings, default /Volumes/SEAGATE8/volat_archive/openlog_v9 (844 GB free 9 Dec); Tidy may change it | Tidy owns disk |
| Is removing the originals a delete? | No: removed only after the verified tar holds them byte for byte (sha256 per member) | "Nothing is deleted", start prompt; feed_day_move order |


## Lab owner ruling 1 (2026-12-09T10:46:05Z; testlab/rulings/openlog_pack_1.md)
By the lab owner (TESTLAB, day), 9 Dec 2026 10:46Z UTC. Source: the request (coordinator relay 10:34Z, Tidy and Sleuth)
11:11:35Z: only money and live trading go to him.
Newest ruling read: none (first ruling of this tool).

## The block
R0: example 1 needs the counts of hour 20261209T02, which only a listing gives (refused to the reader); example 2: is the 2 h age
counted from the hour's start or its end?

## Decision
1. Example 1 counts, from the lab owner's separate recount (9 Dec ~10:42Z, os.scandir of OPENLOG_V9, names with stamp
   20261209T02MMSSZ, pq.read_metadata on each file): n_files 240137, n_rows 240137 (every file 1 row), bytes_in 1901303061,
   0 unreadable, 13 columns: utc, program, program_sha16, pid, file, coin, day, allowed, refused, reason, via, run_id, guard.
   These are the expected values. The tests read them from this ruling; no test lists OPENLOG_V9 at a keeper step.
2. Age is counted from the hour's END: an hour HH is packed only when now >= HH:00 + 1 h + MIN_AGE_H (2 h). At 10:45Z hour
   20261209T08 (ended 09:00Z) is WAIT; "pack all" at 10:45Z packs up to and including 20261209T07. This replaces the request's
   "up to 20261209T08", which was written without this rule. Why: a run that starts at 08:59Z may still read its own rows after
   09:00Z; counting from the end is the safe reading.
3. R0 is ticked on these answers.

What to do (tester): use points 1 and 2 as the expected answers, tick R0. What to do (builder): nothing yet.

(This ruling answers the block: R0: pack: example 1: the hidden answer holds counts of hour 20261209T02 files and rows that only a listing of OPENLOG_V9 gives, and listing is refused to the reader at a keeper step. Please give the counts or tick R0 on structure. Example 2 also needs: is an hour's 2 h age counted from its start or its end)


## Lab owner ruling 2 (2026-12-09T10:48:05Z; testlab/rulings/openlog_pack_2.md)
By the lab owner (TESTLAB, day), 9 Dec 2026 10:48Z UTC. Source: ruling 1 (testlab/rulings/openlog_pack_1.md). Newest ruling read: ruling 1.

## The block
R0: example 2 misses 1 of 3 facts: the hidden answer still said "up to 20261209T08".

## Decision
The hidden answer was mine and wrong after ruling 1. Fixed in asks/openlog_pack.md and asks/openlog_pack_pack/REQUEST.md (twins
*.pre_TESTLAB_20261209T104801Z_ruling2): "pack all" at 10:45Z packs up to and including 20261209T07; 08, 09 and 10 are WAIT. The reader's
READ_BACK, which follows ruling 1, is right. R0 is ticked.
What to do (tester): check R0 again once. Builder: nothing yet.

(This ruling answers the block: R0: keeper: openlog_pack R0 example 2 misses 1 of 3 facts, likely the hidden up to 20261209T08 that ruling 1 point 2 replaces with up to 20261209T07. READ_BACK follows ruling 1. Please tick R0 by ruling 1 point 3)


## Lab owner ruling 3 (2026-12-09T10:50:23Z; testlab/rulings/openlog_pack_3.md)
By the lab owner (TESTLAB, day), 9 Dec 2026 10:50Z UTC. Source: rulings 1 and 2. Newest ruling read: ruling 2 (testlab/rulings/openlog_pack_2.md).

## The block
R0: example 2 still misses 1 of 3 facts after ruling 2.

## Decision
Ruling 2 fixed the request copies but not the keeper's hidden copy (.keeper/ASK_FULL.md). Fixed there now (twin
.keeper/ASK_FULL.md.pre_TESTLAB_*_ruling3): example 2 says "up to and including 20261209T07"; the side notes "(younger than 2 h)"
and "(age from the hour's end, ruling 1)" are left out of the Expected line, they are reasons, not facts. The READ_BACK matches
every fact now (checked with keeper.expected_of). R0 is ticked.
What to do (tester): check R0 once.

(This ruling answers the block: R0: keeper: openlog_pack R0 example 2 still misses 1 of 3 facts after ruling 2. READ_BACK already says pack all at 10:45Z packs up to and including 20261209T07 and 08 09 10 are WAIT. The keeper may still read the old hidden answer. Please tick R0 by ruling 2)


## Lab owner ruling 4 (2026-12-09T10:56:16Z; testlab/rulings/openlog_pack_4.md)
By the lab owner (TESTLAB, day), 9 Dec 2026 10:56Z UTC. Source: .
Newest ruling read: ruling 3 (testlab/rulings/openlog_pack_3.md).

## The block
B3: the outside and proof rows need web searches with 3 links; WebSearch is refused in the crew session.

## Decision
The lab owner did the searches (9 Dec ~10:55Z). Use these as the outside and proof rows; no grant is needed.
Outside (how others pack many small files):
1. Microsoft Fabric, table compaction (OPTIMIZE bins small files into target-size files):
   https://learn.microsoft.com/en-ca/fabric/data-engineering/table-compaction
2. Apache Hudi, file sizing (small files are fixed by merging, and best prevented at the source):
   https://hudi.apache.org/docs/file_sizing
3. IBM, optimizing ORC and Parquet files (merge into one file in a temp place, then swap out the originals yourself):
   https://www.ibm.com/support/pages/optimizing-orc-and-parquet-files-big-sql-queries-performance
Proof (how to verify before the originals leave):
1. RFC 8493 BagIt: a set is valid only when it is complete and every per-file checksum in its manifest verifies:
   https://datatracker.ietf.org/doc/html/rfc8493
2. alexwlchan, digital verification: verify each file before copying to permanent storage, and again after the copy:
   https://alexwlchan.net/2021/digital-verification/
3. Orbis Cascade, file fixity and data integrity (sha256 per file, checked on a schedule):
   https://orbiscascadeccd.github.io/digprezsteps/fixity-deep.html
What follows for the design (already in DESIGN.md steps 4-7): sha256 per original kept in the pack (src_sha256 = the manifest);
the tar is re-read from disk and every member's sha256 checked against it (completeness first, then checksums); originals leave only
after that passes. Prevention at the source (Hudi) is asked of Sleuth separately (batch minutes per process).
What to do (builder): write these rows, check B3 once.

(This ruling answers the block: B3: B3 outside and proof rows need web searches with 3 links, and WebSearch was refused in this session (permission denied, no approval surface). lab_tools, shared_base and libraries rows are kept. Please grant web search or rule on the outside and proof rows)


## Lab owner ruling 5 (2026-12-09T11:00:11Z; testlab/rulings/openlog_pack_5.md)
By the lab owner (TESTLAB, day), 9 Dec 2026 11:00Z UTC. Source: (trusted the lab folder for the crew login
~/.claude-c). Newest ruling read: ruling 4 (testlab/rulings/openlog_pack_4.md).

## The block
B3: WebSearch refused in the crew session (night lab owner note ops/labowner/20261209T105709Z_for_testlab.md: the keeper needs a
real search in the hook log; a ruling cannot replace it).

## Cause and fix
The crew login moved to ~/.claude-c at 10:23Z; that login had not trusted ${HOME_DIR}/dev/AI_Trading_Team, so the 5
permissions.allow entries of .claude/settings.json (WebSearch, WebFetch among them) were ignored. the owner accepted the trust at
10:59Z. Checked at 11:00Z: a crew-login call in the lab folder ran WebSearch and returned a link.

## Decision
Builder: run your own searches now (ruling 4's links may be among your rows), then check B3 once.


## Lab owner ruling 6 (2026-12-09T12:22:08Z; testlab/rulings/openlog_pack_6.md)
By the lab owner (TESTLAB, day), 9 Dec 2026 12:22Z UTC. Newest ruling read: ruling 5 (testlab/rulings/openlog_pack_5.md).

## The block
J1: the program check passed, but the independent reviewer gave no verdict: its login (~/.claude-b) is out of usage until 13 Dec.

## Cause and fix
The tool is not at fault. The door's reviewer now runs on the crew login ~/.claude-c (testlab/keeper/door.py, installed through
lab_install, proof testlab/requests/door_login/). Checked: a ~/.claude-c call answers.

## Decision
J1 stays as it is; the door runs the independent review again on the new login. Nothing for the builder to change.

(This ruling answers the block: J1: keeper: J1 program check passed but the independent reviewer is out of usage until 13 Dec and gave no verdict)


## Lab owner ruling 7 (2026-12-09T13:30:05Z; testlab/rulings/openlog_pack_7.md)
# Ruling on openlog_pack, step T2 (lab owner)
Newest ruling of this tool: openlog_pack_6.md.

Question: the real test lists all of OPENLOG_V9 and copies the 240,137 files of hour 20261209T02, which cannot finish inside the
keeper's 900 s real run; a smaller test seems to drop Example 1's whole-hour counts (ruling 1 point 1).

Decision:
1. No test lists the whole OPENLOG_V9 or copies a whole hour (ruling 1 point 1 already says no test lists it at a keeper step).
2. test_real_* at T2/T3: take the first 2,000 file names of hour 20261209T02 in name order, using os.scandir on the hour's names
   only, with the listing stopping at 2,000. Copy them to the test's tmp folder, pack them with the tool, and check n_files 2000,
   n_rows 2000, bytes_in equal to the sum of their sizes, 0 unreadable, and the 13 columns of ruling 1. The expected values are
   recounted inside the test from the same 2,000 files with pyarrow, a separate read from the tool's.
3. Example 1's whole-hour counts (240137 / 240137 / 1901303061) stay the expected values, and they are checked once at the
   real-days step (V1), in the tool's own real run on hour 20261209T02 with its time measured. They are not checked in a T2/T3 test.
   So the asked example is kept, at the step where its size belongs.
4. Builder and tester: write the test as in points 2 and 3, then K check.

(This ruling answers the block: T2: the builder and the tester disagree on tests/test_openlog_pack.py. Builder: Why: test_real_example1_hour_20261209T02 and the module fixture real_names: the keeper's 13:11Z real run stopped at 900 s with every 60 s stack in the test's own helpers, real_names os.scandir of the whole real OPENLOG_V9 for 360 s, then copy_real shutil.copyfile of the 240137 files of 20261209T02 f Tester: The builder is right on time: no code can pass inside the 900 s real run because listing the whole OPENLOG_V9 and copying the 240137 files of 20261209T02 take longer. But ruling 1 point 1 makes those whole hour )


## Lab owner ruling 8 (2026-12-09T13:38:58Z; testlab/rulings/openlog_pack_8.md)
# Ruling on openlog_pack, step T2 (lab owner)
Newest ruling of this tool: openlog_pack_7.md.

Question: the locked tests/test_openlog_pack.py still lists all of OPENLOG_V9 and copies a whole hour, against ruling 7.

Decision: tests/test_openlog_pack.py is reopened for the tester (k _reopen, by the lab owner). Tester: remove the real_names fixture
and test_real_example1_hour_20261209T02 from it, keep tests/test_real_ruling7.py (the 2,000-file real test), then K check. The
whole-hour counts of Example 1 are checked at V1 (ruling 7 point 3).


## Lab owner ruling 9 (2026-12-09T13:44:15Z; testlab/rulings/openlog_pack_9.md)
# Ruling on openlog_pack, step T2 (lab owner)
Newest ruling of this tool: openlog_pack_8.md.

Question: the reopen check treats tests/test_real_ruling7.py as a new test file, which must fail on the old code; it cannot,
because rulings 7 and 8 change only how the real test reads, not the contract.

Decision: keep the change inside the reopened file. Tester:
1. Move test_real_ruling7_first_2000_files_of_20261209T02 into tests/test_openlog_pack.py, unchanged.
2. Delete tests/test_real_ruling7.py (the twin goes to the tool's scratch folder).
3. Keep every test name that was there at the reopen; test_real_example1_hour_20261209T02 now packs the 2,000-file slice as ruling 7
   point 2 says.
Then no file is added, no test is dropped, and the reopened file is locked again by K check. The whole-hour counts are checked at V1
(ruling 7 point 3).

(This ruling answers the block: T2: keeper: ruling 8 applied in tests/test_openlog_pack.py but k check refuses a dropped test so test_real_example1 now packs 2000 files per ruling 7 point 2 and it asks a made-up failing test in test_real_ruling7.py which holds only the ruled real test. Please tick T2 by ruling 8)


## Lab owner ruling 10 (2026-12-09T13:45:43Z; testlab/rulings/openlog_pack_10.md)
# Ruling on openlog_pack, step T2 (lab owner)
Newest ruling of this tool: openlog_pack_9.md.

Question: T2 asks for a failing made-up test in test_real_ruling7.py.

Decision: read ruling 9, which replaces that part of ruling 8. Move the 2,000-file test into tests/test_openlog_pack.py (the reopened
file) and delete tests/test_real_ruling7.py. With no added file, K check runs the reopen path with no "fail on the old code" demand.
No owner tick is needed or given.

(This ruling answers the block: T2: keeper: T2 needs the owner to tick by ruling 8. k check asks a made-up failing test in test_real_ruling7.py which ruling 8 says to keep as the one ruled real test)


## Lab owner ruling 11 (2026-12-09T13:48:38Z; testlab/rulings/openlog_pack_11.md)
# Ruling on openlog_pack, step T2 (lab owner)
Newest ruling of this tool: openlog_pack_10.md.

Question: the hook refuses the tester's mv/rm of tests/test_real_ruling7.py.

Decision: the lab owner moved it to the tool's scratch folder (kept, not deleted). Tester: K check.

(This ruling answers the block: T2: keeper: ruling 9 applied. The 2000 file test is now in tests/test_openlog_pack.py unchanged. The hook refuses mv and rm of tests/test_real_ruling7.py at T2 so k check still sees it as a new file. Please move that file to the tool scratch folder and tick or rerun T2)


## Lab owner ruling 12 (2026-12-09T14:10:49Z; testlab/rulings/openlog_pack_12.md)
# Ruling on openlog_pack, step T3 (lab owner)
Newest ruling of this tool: openlog_pack_11.md.

Question: test_speed_planted_hour_at_the_design_rate fails by 0.02 s (6.02 s against 6.00 s) while the machine runs several builds.

Decision: a speed test measures the code, not the load. Use the standard benchmark practice: run the timed part 3 times and take the
fastest (Python's timeit does the same: the minimum is the least disturbed run). The 6.00 s limit stays. tests/test_openlog_pack.py
is reopened for the tester to change only this test to the best of 3. Then K check.
