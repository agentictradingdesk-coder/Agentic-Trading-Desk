# ARCHITECTURE: feed_avail_from_archive V0.1 (Builder 5; drafted 2026-12-12, made equal to the code at B8, 2026-12-13)

Sources used throughout: ASK.md (the lab owner's request and design, 12 Dec 2026 19:52Z), SCOPE.md (B1), the B3 look-up rows and the
B5 contract (answers.toml), decisions.toml, and the code of the present edition, release LIVE_FEED_V1_10_6: code/feed_v17_3_avail.py,
code/av_l0_base.py to av_l5_process.py, tree/team/FEED/release_v17_3_2/feed_v16_seal.py ("the twin") and
tree/team/FEED/code/feed_v2_seal.py, feed_v2_read.py, feed_v2_blocks.py. Lab owner ruling 1 (12 Dec 2026 20:08Z,
testlab/rulings/feed_avail_from_archive_1.md, "ruling 1"), ruling 2 (20:18Z, the same folder, _2.md) and ruling 3 (20:27Z, _3.md) stand
over the request where they differ. Opened at B6: the receipts of hours 2026121213 and 2026121214 in PROOF_DIR, the copy.log there (it
ends with DONE), check_avail_exact_v1.py and AVAIL.tsv of 12 Dec. The tars of PROOF_DIR were read at B7, T3 and V1; none on SEAGATE8.
PROOF_DIR is ${DATA_DRIVE}/research/current/feed_avail_tar_proof_20261212.
Names in capitals such as HOUR, DAY, STREAM and ROOT stand for a value.

## 1. Identity
| field | value |
|---|---|
| tool | feed_avail_from_archive (testlab/tools/feed_avail_from_archive) |
| version | V0.1, the next edition of feed_v17_3_avail.py |
| area | Live (feed) |
| owner seat | Builder 5 (build), lab owner TESTLAB (request and design) |
| reviewers | the step keeper's independent reviewer at each step; tester5 (T steps) |
| status | built and tested in the test lab (T3, V1, X1 passed); not released, not installed; part B of ruling 3 (the 272 stream-hours) is still to be counted |
| asked by | testlab, 12 Dec 2026 19:52Z (ASK.md) |
| related | feed_v17_3_avail.py (the edition it follows), the twin feed_v16_seal.py (called, unchanged), avail_for in feed_v17_3_read.py (reads the output), the archive job and the cleaner (not touched) |

## 2. Purpose and scope
### 2.1 The question it answers
When did each row of a recorded hour become known? Today an hour gets no answer when the job reaches it after its live parts have left
the Mac. This edition reads those parts back from the hour's checked tar, and it does not wait when the Mac is busy.
### 2.2 What it does NOT do
| expected thing | who does it instead |
|---|---|
| compute an arrival time in a new way | nobody: the twin computes it, as today |
| change a sealed file, a row with data or its side file | nobody |
| delete live parts or make tars | the cleaner and the archive job |
| guess an hour with no parts | nobody: it stays open and is tried again |
| install itself or switch the live job | the lab owner seat, by the release procedure |
### 2.3 Users and how they use it
| user | how (runner job, page, chain, live service) | what they read |
|---|---|---|
| the live feed's scheduled job | --auto, once per interval | exit code, log lines |
| a person or a seat | --hours for named hours | log lines, RUNS |
| the layer builds, the known-at checks | through avail_for | AVAIL.tsv and the side files |
### 2.4 Done means
All 272 stream-hours marked NO_LIVE_PARTS on 26 Oct, 24 Nov, 5 to 10 Dec and 12 Dec 2026 have rows with data, or the reason the tar
cannot give them; hour 14 of 12 Dec made from its live parts and from its tar is equal in every column but the write time (ruling 1
point 3); an hour is done when its main file has a row with data, a late file's row alone is not done (point 5); a run with the load above 100 neither pauses nor fails (ASK.md
Accepted when). Ruling 3 splits this in two. Part A, exactness of hours 03 and 14 of 12 Dec, is judged at V1 (12.2). Part B, the 272
signed files marked before 19:52:00Z on 12 Dec, is counted by the lab owner seat after release and is NOT done yet.

## 3. Requirements
### 3.1 Functional (numbered; each one tested, section 12)
The tests are the tester's, written at T2 and T3; the last column says what each must show, 12.1 names the tests.
| id | the tool must | test |
|---|---|---|
| F1 | want every sealed hour of the back hours with an asked stream whose main file has no row with data | a NO_LIVE_PARTS row, a late row alone, a full hour, an unsealed hour |
| F2 | take parts per hour from live/, else the held folder, else the tar, for H-1, H and H+1 | all live, all held, all tar, mixed; live and held both there: live is used |
| F3 | leave an hour open when a needed part is in none of the three, naming the part: ARCHIVE_NOT_READY or NO_LIVE_PARTS by 5.4 | drive away, empty archive folder, tar without receipt, no tar but that of the next hour, no tar but one at least two hours later, a tar without the stream, only a neighbour missing |
| F4 | read .tar and .tar.zst, live/ members of the asked streams only, with their fsync logs | one hour in both forms gives the same bytes |
| F5 | check every part (live, held, kept, tar) against the sha256 on its own receipt line before any use; a part that fails is an error, names the file and is never replaced from another place | changed byte in each of the four places, member missing from tar, from receipt, cut tar, sha256 that stands on another member's line, a live part with no receipt yet (parts_unchecked counts it) |
| F6 | give the same side-file bytes and the same row (code_sha16 and written_utc apart) from live and from tar | one hour both ways, and against the present edition |
| F7 | never make a row with data again, nor touch its file | a second run changes nothing |
| F8 | put the side file in place before its row; make again a side file that has no row | a run killed between the two |
| F9 | make one hour a run in the order of decisions.toml; a refused or open hour does not use up the run and is tried again in later runs (an hour whose computing began does use it up, also when every stream then fails) | hours about to leave, oldest, a refused oldest hour, the drive back in the second run |
| F10 | pass over a refused tar in --auto until its size or time changes; --hours reads it again, and a tar read well comes off the list | second run, then a mended tar |
| F11 | work on one hour at a time in its own work folder and empty it at the end, also after a failure, and at the start what a killed run left; only the kept hours of F18 stay | an exception in computing; a killed run |
| F12 | let one run work at a time; the second ends with exit 3 and changes nothing | two runs at once |
| F13 | never read the machine load | src holds no call for it; a run where the load would read 150 neither asks nor waits |
| F14 | in --auto, print BEHIND with the count and the oldest hour when that ended more than 7200 s ago | just under, just over |
| F15 | refuse with exit 2 before any read of a part and any write | the cases of 6.5 |
| F16 | write one RUNS row per stream-hour looked at, or one NOTHING_MISSING row | each result word |
| F17 | print RED for NO_LIVE_PARTS and add at most one such row per signed file; add no row for ARCHIVE_NOT_READY | a NO_LIVE_PARTS hour run three times; the drive away |
| F18 | keep an unpacked hour while the next wanted hour reads it, also between runs, and clear it when none does | two hours in a row read each shared tar once; a kept hour nobody needs; a kept part changed on disk |
### 3.2 Non-functional (each with a number and how it is measured)
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed, one hour from up to three tars, five streams | goal 600 s, limit 1200 s (ruling 1 point 4); measured 510 and 573 s (12.5) | RUNS seconds_parts and seconds_compute |
| N2 | memory peak | under 6 GB (ASK.md); measured 4.84 GB at most (12.5) | RUNS peak_memory_bytes |
| N3 | disk in the work folder | the five streams' parts of at most three hours (1.17 GB for hour 14, summed from its receipt, so about 3.5 GB) plus the twin's spill | NOT measured: no probe was made at B7 |
| N4 | cores | one process; arrow uses its own threads, as today | - |
| N5 | same output every time | side files byte-identical | F6, F7 |
| N6 | availability | a killed run costs only its own hour; the next run goes on | F8, F11 |
### 3.3 Constraints
The lab's Mac, beside the live feed, which comes first. SEAGATE8 is read only. Live parts leave the Mac after 3 hours (ASK.md).
Python testlab/.venv, pyarrow 25.0.0, zstandard 0.25.0 (B3).
### 3.4 Owner laws that apply (quote each with its date)
- a rule of the owner: the lab owner defines, the abilities implement.
- Real data, always (testlab/keeper/RULES.md). Rules R3 R6 R7 R9 R12 R13 R15 (ASK.md). R3 and R12 have the two named exceptions of
  decisions.toml: AVAIL.tsv keeps its text format, and all days are read.
- The rule of 12 Dec 2026 for live jobs: ProcessType Interactive, no Nice, no LowPriorityIO (ASK.md Meanings decided row 2).

## 4. Context
```
 ROOT/live (Mac, 3 hours)  ------\
 HELD_DIR/live (put back before) -+
 TAR_DIR (SEAGATE8) + receipt ----+-->  [ feed_avail_from_archive ]  -->  AVAIL_DIR: side files, AVAIL.tsv  -->  avail_for, layer builds
 ROOT/sealed (MANIFEST, files) ---/            uses the twin              AVAIL_DIR/RUNS, REFUSED.parquet   -->  the lab
```
| neighbour | direction | what passes | contract (file, schema, sha16) | owner seat |
|---|---|---|---|---|
| the recorder | in | live parts and fsync logs, roles A and B | feed_v2_read.live_parts, new_fsync_lines | feed |
| the seal | in | MANIFEST.tsv, SEALED_HOUR.ok, sealed files | feed_v2_seal, 12 columns | feed |
| the archive job | in | one tar per hour and its sha256 receipt | path, bytes, sha256 (ASK.md Data it reads) | archive |
| the twin | called | seal_hour_v16 into a work folder | feed_v16_seal.py of LIVE_FEED_V1_10_6, from --twin | feed |
| readers of AVAIL.tsv (7.2) | out | one row per stream, hour and signed file | 14 columns (av_l0_base.HEAD) | layer builds |
| the held folder | in | live parts put back earlier by avail_rescue/back.py | the layout of live/ | lab owner |

## 5. Data (research-tool-design 0c)
### 5.1 Inputs (every one; data is never copied into the home, H8)
| input | setting key | path (relative to its root) | format, edition | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| live parts | --root | live/hour=HOUR/STREAM.rK.arrow, STREAM.b.rK.arrow, each with its log STREAM.rK.fsync.tsv or STREAM.b.rK.fsync.tsv (no .arrow in the log's name) | arrow stream with every column of the stream's live schema (feed_v2_segment.schema_of, recv_wall_ns, recv_mono_ns and arrival_seq among them), text log | role A of hour 2026121200, from its MANIFEST: bookTicker 826 MB, trade 188 MB, markPrice 58 MB, openInterest 17 MB, forceOrder 2 MB | complete against MANIFEST source_parts and the tar receipt; each part's sha256 against its receipt line, or its bytes against source_parts while no receipt is there | held folder, then the hour's tar |
| held parts | --held | live/hour=HOUR/ as in ROOT | as live parts | as live parts | each part's sha256 against its receipt line | the hour's tar |
| signed list | --root | sealed/day=DAY/MANIFEST.tsv, SEALED_HOUR.ok | text, 12 columns; its file column is relative to sealed/ | one line per signed file, main or late | a listed file must match its sha16 | none: --auto wants no hour without its SEALED mark; --hours reads the MANIFEST only, not the mark |
| signed files | --root | sealed/day=DAY/STREAM/hour=HH.parquet | parquet, key columns only | - | sha16 against the MANIFEST, as today | none |
| hour tar | --archive | feed_v2_hour=HOUR.tar or .tar.zst; the plain one is taken when both are there | tar | not measured | each member used, by its sha256; the sha256 of the whole tar is not counted | none: the hour stays open |
| tar receipt | --archive | the tar's name + .sha256.tsv | text: a first line starting with #, then path, bytes, sha256 per member (live/ and sealed/), a last line "# tar_sha256" | 54 lines for hour 2026121214 | every member used has its line; without the last line it counts as not there yet | none: ARCHIVE_NOT_READY |
| done list | --out | day=DAY/AVAIL.tsv | text, 14 columns | one line per signed file | - | missing means nothing done |
### 5.2 Outputs
| output | where (OUT, never inside the home or volat_release) | format | fields (DATA_DICTIONARY.tsv) | who reads it |
|---|---|---|---|---|
| side file | day=DAY/STREAM/hour=HH.avail.parquet, and .late_by_HOUR.parquet | parquet, the seal's writer settings | key columns and the six clock columns | avail_for |
| AVAIL.tsv row | day=DAY/AVAIL.tsv | text, unchanged | 14 columns | avail_for, this tool |
| run record | RUNS/day=DAY.parquet (UTC day of the run) | parquet | answers.toml receipt_fields, as changed by 7.4 (RUN_SCHEMA in src/faa_store.py). tar_bytes_read is the receipt's bytes of the stream's parts unpacked in this run, not the size of the tar; hours_behind is empty with --hours | the lab |
| refused tars | REFUSED.parquet | parquet | tar, bytes, modified_s, member, refused_utc_s | this tool |
### 5.3 Time
Hours are UTC hours by exchange time; an hour belongs to the day in its name. Clock columns are int64 ns UTC. The twin keeps a row
of hour H only when it was received by the end of H plus 60 s, so the result does not depend on when the job runs; that is also why
live and tar can be equal. The clock of the run (one reading at the start) decides only the back hours, the order, BEHIND and stamps.
No later information can enter: arrival times come only from the fsync lines written when the batch was made durable.
### 5.4 Empty values and refusals
| case | word shown / written | never |
|---|---|---|
| a needed part is in none of the places, and the archive folder cannot be read or holds no tar at all, or the tar has no receipt yet, or there is neither this tar nor one of an hour at least two later (ruling 2 point 3) | ARCHIVE_NOT_READY in RUNS and on a log line, with the part's name; the hour stays open | any line in AVAIL.tsv |
| a needed part is in none of the places, the archive is readable, and the tar does not exist although an hour at least two later has one, or its receipt lists no part of the stream | NO_LIVE_PARTS in RUNS, a log line that starts with RED, one NO_LIVE_PARTS row in AVAIL.tsv if the signed file has no row yet; the hour stays open | a row with data |
| a tar that fails its check | REFUSED_TAR with the member's name | use of any member of that tar for the hour |
| a live, held or kept part that fails its check | FAILED with the part's name and place | the same part taken from another place |
| a live part with no receipt to check it against | used after the check on bytes; parts_unchecked in RUNS counts it | a claim that its sha256 was checked |
| a row no copy of which was declared | null clock columns, as today | a filled time |
| nothing missing | NOTHING_MISSING | an empty record |
| of the three hours some lack parts for different reasons | one word for the stream-hour: NO_LIVE_PARTS is told before the others | two words |
| no list (MANIFEST, receipt, live/) knows a part of the stream in one of the three hours | that hour is not waited for | an open hour for a part that never was |
| an hour named with --hours that the MANIFEST does not list | no line of its own; NOTHING_MISSING when no named hour has anything to make | a claim that the hour was made |

## 6. Design
### 6.1 Layers (calls go down only; each layer one job)
| layer | holds | input | output | contract (each a test, section 12.3) |
|---|---|---|---|---|
| L5 entry (src/feed_avail_from_archive.py) | arguments, refusals, lock, which hours are wanted (Run.missing, Run.queue), the run over hours, lines and run rows, exit codes | command line | lines, exit code | reads the clock once; a failed hour never ends the run |
| L4 one stream-hour (src/faa_process.py) | calls the twin, checks the keys, makes the rows (av_l5 avail_hour) | parts folder, signed rows | side files and rows | computing copied from av_l5 |
| L4 store (src/faa_store.py) | side files, AVAIL.tsv rows, RUNS, REFUSED (av_l4) | tables, rows | files | temporary name, then rename; the row last |
| L3 parts (src/faa_parts.py) | brings the parts of one hour into the work folder from live/, held, kept or tar, checks sha256, keeps and clears unpacked hours | hour, streams, expected parts, receipt | a checked folder or the word and reason | nothing outside the work folder is written |
| L3 rules (src/faa_rules.py) | hour names, the three hours, the back hours, order, BEHIND, the word of an open hour | lists, the run's clock | lists, words | no file, no clock of its own |
| L2 inputs (src/faa_inputs.py) | MANIFEST rows, done rows (Lists), the archive folder and its receipts (Archive), key counts (av_l2) | paths | values as stored | read only |
| L1 base (src/faa_base.py) | loads the twin from --twin, the batch reader, header and column names (av_l0) | twin folder | modules, names | the only place that imports the released code |
### 6.2 Components
```
main --> parse, refusal, faa_base.load_twin --> both locks --> Run: faa_inputs.Lists and Archive, faa_store.Store (REFUSED), faa_parts.Parts
Run.go --> print the twin's sha16 --> clear old run folders --> Run.queue: Run.missing, faa_rules.behind (BEHIND), faa_rules.order
 --> Run.keep_for: clear kept hours the first hour does not read
 for each hour in order (Run.hour); --auto stops once --max-hours hours had their computing begin:
   Parts.bring for H-1, H, H+1, all asked streams at once: live/, then held, then kept or tar, each part's sha256 checked
       --> ARCHIVE_NOT_READY, NO_LIVE_PARTS (RED), REFUSED_TAR or FAILED: Run.tell, the other streams go on
   for each stream whose parts are there (Run.stream); --auto starts no new one after --max-seconds (a BUDGET line):
     faa_process.make --> twin seal_hour_v16 --> faa_inputs.key_counts --> Store.side_file --> Store.add_row --> Run.tell
   Store.write_runs; empty the run folder (always); Run.keep_for: clear every kept hour that the next wanted hour does not read
 Store.write_runs --> exit
```
WORK_DIR holds two folders. run_STAMP_PID is the run's own, for one hour at a time, with view/live/hour=HOUR (what the twin sees as its
root), twin (its output) and spill; it is emptied after each hour and, after a crash, at the next start. kept/hour=HOUR holds the
checked parts of an unpacked tar hour and a copy of its receipt; it stays from one hour to the next and from one run to the next only
while the next wanted hour reads it. Sealed files are read from ROOT, never through the view.
Parts from live/ and the held folder: each part and its fsync log is hard linked into the view, or copied when WORK_DIR is on another
disk, and completeness and sha256 are checked on the view afterwards. So the cleaner can remove a live part during the run without the
twin reading half an hour; a fsync log that vanished would otherwise turn arrival times into nulls without any error.
Parts from a tar: one pass in order, asked live/ members written under their base name into a temporary folder while their sha256 is
counted, then one rename to kept/hour=HOUR when all are right, then hard links into the view. A crash while unpacking leaves only the
temporary folder, which the next start clears. A kept hour used again is counted against its receipt again; one that fails is cleared,
and the next run unpacks it again. Nothing is unpacked with extractall: only members whose full name is asked for are read, so a member
whose name leaves its folder is never written.
### 6.3 The quantity register (one definition each)
| quantity | defined in (function) | unit | inputs | card / catalog name |
|---|---|---|---|---|
| first_declared_ns, feed_known_ns and the audit clocks | the twin's _merge, unchanged | ns UTC | declared batches of both roles | same names |
| keys_signed, keys_avail, keys_missing, keys_extra | faa_inputs.key_counts (copy of av_l2) | keys | signed file, twin file | same names |
| wanted | Run.missing and Run.queue (src/feed_avail_from_archive.py) | hours | sealed hours, signed main files, rows with a file | - |
| complete | Parts.pick (src/faa_parts.py) | the place of a stream's parts in one hour, or the open word | source_parts, receipt lines, what is in each place | - |
| leaves the Mac at | faa_rules.leaves_at | unix s | end of the hour + --live-keep-hours | - |
| hours behind | faa_rules.behind | hours | wanted, the run's clock | BEHIND, hours_behind |
| open word | faa_rules.open_word; NO_LIVE_PARTS of a receipt without the stream in Parts.pick | ARCHIVE_NOT_READY or NO_LIVE_PARTS | the hours that have a tar, receipt lines; an archive that cannot be read has no tars | result |
| kept hours needed | Run.keep_for with faa_rules.trio | hours | the next wanted hour | - |
### 6.4 Processes, threads and limits
One process. Two locks by fcntl.flock on the file .lock_feed_avail_from_archive, held for the whole run: one in AVAIL_DIR and one in
WORK_DIR, so neither two runs on one output nor two runs on one work folder can meet. The system frees them when a run dies, so a run folder found while holding the lock belongs
to a dead run and is cleared. --max-seconds (1200 s, the limit of ruling 1 point 4) stops new streams, not a running one,
so a run can end later than the limit; RUNS shows it. A run longer than the 900 s between starts meets no second one: the lock ends it
with exit 3. The present edition holds no lock, so it must be off before this one is switched on.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit code / word | logged where |
|---|---|---|---|
| --out or --work inside ROOT, HELD_DIR or TAR_DIR, both or neither of --auto and --hours, an unknown stream, a malformed hour, a --twin folder without feed_v16_seal.py | refuses before any read of a part and any write | 2 REFUSED | the line printed |
| an argument missing or unknown | argparse names it and stops | 2 | its own message |
| another run holds a lock | does nothing | 3 | the line printed |
| a part is missing and the drive is not mounted, the tar is not there yet, or it has no receipt yet (5.4) | next hour; tried again in later runs | 0, ARCHIVE_NOT_READY | RUNS, the line printed |
| a part is missing, the drive is readable, and the tar does not exist or lacks the stream (5.4) | next hour; tried again in later runs | 0, NO_LIVE_PARTS | RUNS, a RED line, AVAIL.tsv once |
| a tar member differs, is missing, or the tar is cut | next hour; the tar is passed over until it changes | 0, REFUSED_TAR | RUNS, REFUSED.parquet |
| a live, held or kept part differs from its sha256, or has fewer bytes than the MANIFEST lists | an error: no other place is tried, next hour | 0, FAILED | RUNS |
| too little free space in WORK_DIR for the parts of a tar, or any other fault while getting the parts | every asked stream of the hour fails, next hour; the hour's run folder is emptied | 0, FAILED | RUNS |
| the twin fails, a signed file differs from its sha16, or the twin makes no file for a signed one | no row with data for that stream, next stream | 0, FAILED | RUNS |
| done, or nothing missing | | 0 | RUNS |
### 6.6 Speed and memory design
Each tar is read once for all streams together. The twin needs three hours, so an hour from the archive can need three tars. An
unpacked hour is kept while the next wanted hour reads it (F18), so in a row of missing hours each further hour needs one new tar.
The measured seconds and memory are in 12.5. The twin's computing is nearly all of the time, bookTicker most of it. Reading a tar stops
as soon as its last asked member is written. Other members of a plain tar are skipped by seeking; a .tar.zst has to be unpacked up to there. The batch reader of V1.10.6 (one declared batch in memory) and its arrow
key counts are copied, because they brought the memory down from 12 to 16 GB (their own notes in av_l0 and av_l2). MANIFEST files of the
back hours are read once a run.
### 6.7 Same output every time
Writer settings, sort and merge are the seal's. Parts are given in run order, role A then B. Side files carry no stamp. Streams in the
order asked.
### 6.8 Extension
A new stream: --streams, once the twin knows its block. A new archive form: the opener in read_members (src/faa_parts.py) and the name
in TAR_NAME (src/faa_inputs.py).

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments (each with its rule) | writes | exit codes |
|---|---|---|---|---|
| --auto | finds and makes the missing hours of the back hours | those below | 5.2 | 0 / 2 / 3 |
| --hours | makes the named hours in the given order, those streams that have no row with data | same; --max-hours and --max-seconds do not apply | 5.2 | 0 / 2 / 3 |
```
testlab/.venv/bin/python -B testlab/tools/feed_avail_from_archive/src/feed_avail_from_archive.py --root RECORD_ROOT --out AVAIL_DIR --archive TAR_DIR --work WORK_DIR --twin RELEASE_DIR --streams NAME,NAME (--auto | --hours YYYYMMDDHH,YYYYMMDDHH) [--held HELD_DIR] [--back-hours 240] [--live-keep-hours 3] [--max-hours 1] [--max-seconds 1200] [--code-sha16 TEXT]
```
### 7.2 Files and APIs other tools read
AVAIL.tsv and the side files, unchanged, so no reader has to change. RUNS and REFUSED are new (answers.toml). How each reader of
AVAIL.tsv treats two lines for one stream-hour (a NO_LIVE_PARTS line, then a line with data):
| reader | two lines | found by |
|---|---|---|
| feed_v17_3_read.py (avail_for) | takes the last line that has a file, so the line with data | ruling 1 point 1; its code read at B3 |
| check_avail_exact_v1.py | never opens AVAIL.tsv: it opens day=DAY/STREAM/hour=HH.avail.parquet by name, so the lines change nothing for it. It reads live parts of H-1, H, H+1 of both roles and checks the main side file only, not late ones | its code, lines 15 to 43, read at B6 |
| the present job (av_l2_inputs.done_pairs) | either line counts as done; must be off before this edition runs (6.4) | its code |
| this tool | done when any line of the main file has a file | F1 |
The lab owner searched forensics/team/FEED, team/LAYERS, team/DSK/scripts, volat_release/Live, UI2/current/code and this team's tools;
other folders of TradingPlatform_repo and the seats' folders were not searched (ruling 1 point 1).
### 7.3 TOOL.json
N/A: the test lab registers the tool at B8; the command is in 7.1 and the exit codes in 6.5.
### 7.4 Where ruling 1 changes the contract of B5
answers.toml was ticked at 20:07:27Z, ruling 1 came at 20:08:26Z. The code follows the ruling, and ruling 2 point 4 says this section
stands above answers.toml wherever they differ; B5 is not opened again. Everything else in answers.toml holds.
| answers.toml says | now |
|---|---|
| command without a held folder, --max-seconds 780 | [--held HELD_DIR], the folder that holds live/hour=HOUR; --max-seconds 1200; --out and --work also not inside HELD_DIR |
| source: live, tar, mixed or none | live, held, tar, mixed or none (a kept hour counts as tar) |
| result: DONE, UNKNOWN, REFUSED_TAR, FAILED or NOTHING_MISSING | DONE, ARCHIVE_NOT_READY, NO_LIVE_PARTS, REFUSED_TAR, FAILED or NOTHING_MISSING; UNKNOWN is gone |
| RUNS has no column for unchecked parts | parts_unchecked (int64): live parts used with no receipt to check their sha256 against |
| the receipt's layout taken from back.py | read from two real receipts (5.1) |

The card's command, word for word as B5 left it. It is NOT the one to run: it lacks --held and names 780 s. Run the line of 7.1.
```
testlab/.venv/bin/python -B testlab/tools/feed_avail_from_archive/src/feed_avail_from_archive.py --root RECORD_ROOT --out AVAIL_DIR --archive TAR_DIR --work WORK_DIR --twin RELEASE_DIR --streams NAME,NAME (--auto | --hours YYYYMMDDHH,YYYYMMDDHH) [--back-hours 240] [--live-keep-hours 3] [--max-hours 1] [--max-seconds 780] [--code-sha16 TEXT]. RECORD_ROOT holds live/ and sealed/; TWIN is the folder of the released feed_v16_seal.py, imported and never changed. --auto picks the hours itself, --hours takes the named ones in the order given; --max-hours and --max-seconds (int64, hours and s) bound one --auto run. No path, stream, coin or date is in src (R7, R13): all come in as arguments. There is no load option and the machine load is never read. Exit 0: run ended, also when nothing was missing or an hour was refused or stays unknown (the lines and RUNS say which). Exit 2: REFUSED before any read of a part and any write: --out or --work inside RECORD_ROOT or inside TAR_DIR, neither or both of --auto and --hours, a stream the twin does not know, a malformed hour. Exit 3: another run holds the lock, nothing done
```

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Python | testlab/.venv/bin/python | testlab/.venv | PSF |
| pyarrow | 25.0.0 | testlab/.venv | Apache 2.0 |
| zstandard | 0.25.0 | testlab/.venv | BSD |
| tarfile, hashlib, fcntl, os, shutil, argparse, time | with Python | - | PSF |
The present job's own Python was not looked up; the installer has to give one with these packages.
### 8.2 Code rules
docs/CODING.md, checked at each edit. No path, stream, coin or date in src. Every open inside a with. Parquet read with ParquetFile and
named columns; only the twin's file is read with ParquetDataset, because that gives the present edition's chunks and so its bytes
(Store.side_file). ARROW_DEFAULT_MEMORY_POOL is set to system before pyarrow is imported, as in V1.10.6. The copied functions are tidied
only as far as the code check asks; F6 proves they still give the same bytes.
### 8.3 Shared code and copies (H1-H3, H17, 0d)
The sources are in LIVE_FEED_V1_10_6. The sha16 is that of the file here, as the keeper's state.json holds it since B7; the sha16 of the
source files was not taken.
| copy in the home | source | role | sha16 here | what differs |
|---|---|---|---|---|
| src/faa_base.py | code/av_l0_base.py | batch reader, names | e518b6538bdd9ad4 | the twin's folder comes from --twin |
| src/faa_inputs.py | code/av_l2_inputs.py | MANIFEST rows, key counts | 1e9aba66841fb764 | done rows count data only; the archive and its receipts are new |
| src/faa_process.py | code/av_l5_process.py | one stream-hour | d9eb32399faa7a5c | the parts' root apart from the sealed root; nothing written before every signed file has its twin |
| src/faa_store.py | code/av_l4_store.py | files and rows | 9591f1a5f11f1f6c | temporary name and rename; RUNS and REFUSED are new |
Written new, no copy: src/feed_avail_from_archive.py (0d3aa25e8b011d7c), src/faa_parts.py (6a2c79d4b8577154), src/faa_rules.py (1ab06013e2a0eb5a).
The twin is imported, not copied: ASK.md lists the job and its parts for copying, and the released twin must stay the one definition of
an arrival time. The run prints the twin file's sha16 so that a changed twin is seen.

## 9. Where everything is placed
### 9.1 The home (testlab/tools/feed_avail_from_archive)
```
feed_avail_from_archive/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml   the step files
  src/feed_avail_from_archive.py   L5 the command
  src/faa_process.py  src/faa_store.py                          L4
  src/faa_parts.py    src/faa_rules.py                          L3
  src/faa_inputs.py                                             L2
  src/faa_base.py                                               L1
  proof/both_ways_five_streams.py                               the builder's two comparisons of ruling 3 (12.2)
  tests/ judge/recount_real.py                                  the tester's
  receipts/                                                     the keeper's
```
### 9.2 Outside the home
| what | where |
|---|---|
| side files, AVAIL.tsv, RUNS, REFUSED | --out |
| work folder | --work, the run's own folder emptied after each hour; best on the same disk as live/, then parts are linked and not copied |
| kept hours | --work, folder kept: unpacked tar hours the next wanted hour reads, at most three between runs |
| the scheduled job | installed by the lab owner seat |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| --root, --out, --archive, --work, --twin | the five folders | RECORD_ROOT, AVAIL_DIR, TAR_DIR, WORK_DIR, RELEASE_DIR | yes |
| --streams | the streams, comma separated | trade,bookTicker,forceOrder,markPrice,openInterest | yes |
| --auto or --hours | which hours | 2026121209 | one of them |
| --back-hours | how far --auto looks back | 240 | no |
| --live-keep-hours | how long live parts stay after their hour ended | 3 | no |
| --held | folder with parts put back earlier; left out, the step is skipped | HELD_DIR | no |
| --max-hours, --max-seconds | what one --auto run does | 1, 1200 | no |
| --code-sha16 | the edition's mark in AVAIL.tsv and RUNS | text | no |
Fixed in src/faa_rules.py: 7200 s for BEHIND and 3600 s for "within the hour" (ASK.md), 2 hours for "the tar does not exist" (ruling 2
point 3). Unknown arguments are refused, and an argument cannot be shortened.

## 11. Running it on the Mac
### 11.1 Runner job
N/A: a scheduled live job, not a runner job.
### 11.2 Live services (if any)
Once installed by the lab owner seat: one scheduled job, ProcessType Interactive, no Nice, no LowPriorityIO, in place of the present
one (which must be off first, 6.4). Way back: switch the present edition on again; rows written by this one stay valid for it, because
the format is the same.

## 12. Tests (written first; small, planted, seconds; run by `units`)
### 12.1 Unit tests per layer
| layer | test file | planted data | checks | runs in |
|---|---|---|---|---|
| L1 to L5 | tests/ (tester5, T2) | small record roots in the real layout, parts of both roles, fsync logs, MANIFEST, tars plain and zst with receipts | F1 to F18; the .tar.zst form on a small archive the test makes itself (ruling 1 point 2) | testlab/k test |

T3 ran 117 tests, all passed; every line of src/ was run (608 of 608); 60 planted faults, none survived (receipts/receipts.parquet).
| requirement | tests (tests/test_known.py and test_planted.py, the names cut before test_) |
|---|---|
| F1 | known_auto_wants_hours_without_data_for_the_main_file_f1 |
| F2 | known_live_held_tar_and_zst_give_the_same_f2_f4_f6, known_live_goes_before_held_f2, planted_part_of_the_second_recorder_missing_in_live_sends_the_hour_on |
| F3, F17 | planted_drive_away, _empty_archive_folder, _tar_without_receipt (each _is_archive_not_ready), _tar_of_the_next_hour_alone_is_not_enough, _missing_tar_with_one_two_hours_later_is_red (run three times), _receipt_without_the_stream_is_red, _missing_neighbour_hour_keeps_the_hour_open |
| F4, F6 | known_live_held_tar_and_zst_give_the_same_f2_f4_f6, known_live_hour_equals_the_present_edition_f6 |
| F5 | planted_broken_tar_is_refused_and_the_next_hour_goes_on (six faults), _changed_part_is_an_error_and_not_replaced, _live_part_shorter_than_the_manifest_fails_without_a_receipt, _live_parts_without_receipt_are_used_and_counted, _changed_kept_part_fails_f18 |
| F7, F8 | known_second_run_touches_nothing_f7, planted_killed_run_is_finished_by_the_next_f8_f11, planted_side_file_without_a_row_is_made_again_f8 |
| F9 | known_auto_makes_one_hour_the_oldest_first_f9, known_hour_about_to_leave_the_mac_goes_first_f9, known_live_keep_hours_moves_the_line_f9, planted_open_hour_does_not_use_up_the_run; x_failed_hour_goes_last_until_one_of_its_tars_changes (test_extra files) |
| F10 | planted_refused_tar_is_passed_over_until_it_changes_f10 |
| F11, F12 | planted_fault_in_computing_leaves_the_other_streams_and_no_folder_f11, planted_killed_run_is_finished_by_the_next_f8_f11, planted_second_run_at_once_ends_with_3_f12 |
| F13, F14 | known_load_is_never_read_f13, known_behind_line_f14, known_behind_counts_open_hours_too_f14 |
| F15, F16 | planted_output_inside_a_source_is_refused, _both_or_neither_of_auto_and_hours_is_refused, _malformed_hour_is_refused, _unknown_stream_is_refused; known_run_record_f16 |
| F18 | known_unpacked_hours_are_kept_for_the_next_wanted_hour_f18, known_kept_hour_nobody_needs_is_cleared_at_the_start_f18, planted_changed_kept_part_fails_f18 |
### 12.2 Proof of meaning
The target is part A of ruling 3: no difference allowed, five streams, PROOF_DIR as --archive, each run with its own empty --out and --work.
| hour | runs | must be equal | result |
|---|---|---|---|
| 2026121203 | once from its tar | the sha16 of the five side files, with those AVAIL.tsv holds since the present edition made them | proven at V1 (real_first), receipt receipts/receipts.parquet |
| 2026121214 | once with --held avail_rescue_20261212, once from its tar | every byte of the five side files, every column of the AVAIL.tsv rows but written_utc | proven at V1 (real_second), receipt receipts/receipts.parquet |

In all three runs keys_missing and keys_extra are 0, as the tool wrote them and as judge/recount_real.py counted them with other code.
The two sources of hour 14 are independent: the held parts were saved from the live folder at 17:21Z, before their tars were made at
18:31Z to 18:35Z (ruling 2 point 2). The builder made the same comparisons at B7 (proof/both_ways_five_streams.py), with the same result.
The clocks themselves are recounted from the raw parts by plain Python on planted hours: test_recount_two_recorders_first_declared_copy_wins,
test_recount_every_stream_by_other_code and test_property_live_and_tar_agree_with_the_recount, passed at T3.
What this does not show: the 272 stream-hours (part B, after release), a tar on SEAGATE8 itself, a real .tar.zst (none exists yet), a
real hour with parts of role B, and an --auto run on the real record. The fresh agent's trial (X1) used a small made-up record only.
### 12.3 Guards (each contract of section 6 as a test)
| guard | proves | how |
|---|---|---|
| paths | no machine path, stream or date in src | a scan of src |
| direction | calls go down the layers only | imports of each module against 6.1 |
| nothing unused | every function is used | coverage by the tests |
| one definition | each quantity defined once | 6.3 against the code |
| type check | zero errors | pyright through the coding hook |
| schemas | every output has its columns and types | against receipts/real_sample_schema.parquet and answers.toml |
| same output | a re-run is byte-identical | F6, F7 |
| read only | live, held, sealed and the archive unchanged by a run | names, sizes and times before and after |
| mutants | the tests catch planted faults | the keeper's fault run at T3 |
### 12.4 Change and refactor gate
The present edition and this one side by side on the same planted live hour: every side file and row EQUAL
(test_known_live_hour_equals_the_present_edition_f6), and hour 03 of 12 Dec against the files the present edition left (12.2).
### 12.5 Performance
One real hour, five streams, on the Mac. Measured at B7 by proof/both_ways_five_streams.py; the numbers stand in
ops/builder5/20261213T000644Z_inbox.md, the script prints them again. Other work of the same session ran beside them.
| hour | read from | seconds | peak memory, bytes |
|---|---|---|---|
| 2026121203 | tar | 510 | 4,447,633,408 |
| 2026121214 | held parts | 440 | 4,586,553,344 |
| 2026121214 | tar | 573 | 4,836,294,656 |

All three are inside the goal of 600 s, the limit of 1200 s and 6 GB. Getting and checking the parts took 3 to 4 s of it, bookTicker 226
to 331 s. These runs were made before the last B7 edit (types only). At V1 the judge took 392 s for hour 03 (one run and its recount)
and 1103 s for hour 14 (two runs and their recount), from the keeper's state.json. The size of the work folder was not measured.

## 13. Release and install (H20-H22, the seven steps of H21)
The test lab's own steps: T3, V1, the fresh agent's trial X1, then B8. The lab owner seat then releases it as the next edition of the
feed's arrival-time job and installs it, under the standing rule on live switches. The template's seven steps are that seat's. After the
release the same seat runs the 272 signed files with --hours and files the count (ruling 3, part B).

## 14. Operations
### 14.1 Watching it
The RED line of NO_LIVE_PARTS; the BEHIND line and hours_behind in RUNS; the results ARCHIVE_NOT_READY, REFUSED_TAR and FAILED in RUNS.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| the archive disk is away, or the tar is not there yet | ARCHIVE_NOT_READY, reason names the tar; BEHIND grows | live hours go on, their parts counted as unchecked; the hour is tried again each run | connect the disk; the hours come by themselves |
| the tar does not exist, or lacks the stream | RED line, NO_LIVE_PARTS | tried again each run | the archive owner looks for the tar; if it is lost, the hour has no arrival times |
| a live, held or kept part fails its sha256 | FAILED with the part's name | the hour goes to the back | look at the part; a kept hour that failed is cleared by the run itself and unpacked again by the next |
| a broken tar | REFUSED_TAR with the member | passed over until it changes | the archive owner mends the tar |
| more than one hour falls due each hour | BEHIND grows | live hours about to leave go first | raise --max-hours for a while, or name hours by hand |
| the run is killed | a run folder is left | the next run clears it; finished streams keep their rows | nothing |
| the output disk is full | FAILED with the reason, or the run ends with an error when RUNS itself cannot be written | no row without its file | free the disk |
### 14.3 Runbook
- a normal run: 7.1 with --auto; named hours: 7.1 with --hours and the lock free
- a trial: the same with a scratch --out and --work, so the real index is not touched
- why an hour is missing: its last row in RUNS

## 15. Safety
Opens ROOT, HELD_DIR and TAR_DIR for reading only; hard links add a name in the work folder and change no byte. Deletes only what it
made itself under WORK_DIR: folders with the run_ name and hours in the kept folder. A row with data and its file are never written over. No shell, no secrets, no network.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | request and design |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml, decisions.toml | the contract; the decisions with their sources |
README.md, REQUIREMENTS.md, CHANGELOG.md, TOOL_CARD.md: N/A in the test lab; the keeper's step files hold them.

## 17. Decisions (one row per decision; the reasoning kept)
D1 to D14 are those of decisions.toml, in its order and with its sources. E1 to E4 are engineering choices.
| id | decision | options considered | why this one (trade-off) | consequence | owner ruling / date |
|---|---|---|---|---|---|
| D1 | wanted = the main file has no row with data | any row, as today | a NO_LIVE_PARTS or late row hid a missing hour | old gaps come back by themselves | ASK.md design step 1; ruling 1 point 5 |
| D2 | parts per hour from live/, then the held folder, then the tar | the whole trio from one place | neighbours leave the Mac at different times | mixed hours happen | ruling 1 point 6 |
| D3 | an hour with a missing part, its neighbours' included, stays open: ARCHIVE_NOT_READY, or NO_LIVE_PARTS in RED | go on, as today; one word for both | a changed time would not be seen in the key counts; a drive that is away is no loss, a tar that does not exist is | not there yet and does not exist are told apart by a tar of an hour at least two later; if the archive job falls further out of hour order, a late tar shows RED until it comes | ruling 1 point 7; ruling 2 point 3 |
| D4 | sha256 on the member's own line | anywhere in the receipt | two swapped members would pass | - | ASK.md Example 3 |
| D5 | hours about to leave first, newest first, else oldest | always oldest | an hour read live needs no tar | - | ASK.md design step 3 |
| D6 | a failed hour goes to the back | stays first | the oldest bad hour would block all | it is tried again when nothing else is left | ASK.md Example 3 |
| D7 | no new stream after 1200 s | 780 s, as today | the limit is 20 minutes an hour, the goal 10 | a long hour is finished by the next run | ruling 1 point 4 |
| D8 | BEHIND over 7200 s | - | the request | - | ASK.md design step 6 |
| D9 | the load is never read | pause, as today | the pauses cost the hours of 12 Dec | it competes with other work | ASK.md design step 5 |
| D10 | add the row, keep the old line | replace it | of the two outside readers one takes the last line with a file, the other does not read AVAIL.tsv (7.2) | - | ruling 1 point 1 |
| D11 | every part's sha256 checked before it is read; a part that fails is an error | check tar members only, live parts by size | a changed live part would give wrong times without a word | a live part with no receipt yet is used after the check on bytes and counted as unchecked | ruling 1 point 6; ruling 2 point 1 |
| D12 | an unpacked hour is kept while the next wanted hour reads it | unpack again each time | two of the three hours are read again by the next hour | about 1.2 GB for each kept hour | ruling 1 points 4 and 8 |
| D13 | the proof is hour 14 of 12 Dec, live against tar, and hour 03 against the stored sha16 | - | the rulings | see 12.2 for what it does not show | ruling 1 points 2 and 3; ruling 2 point 2; ruling 3 |
| D14 | all days; AVAIL.tsv stays text | - | the request | - | ASK.md Data it reads, Output |
| E1 | hard links, checked after linking | read live/ directly | the cleaner may remove a part during the run | --work on another disk means copies | - |
| E2 | the twin is imported | copied | one definition | --twin must point at the release | - |
| E3 | rename, then the row | open with xb, as today | xb fails for ever on a file left by a killed run | - | - |
| E4 | REFUSED.parquet | check the tar every run | reading a bad tar each time would use up the runs | a tar that failed because of a bad cable needs a new file time, or its row removed | - |

## 18. Words used (one definition each)
| word | means |
|---|---|
| hour, H | a UTC hour by exchange time, named YYYYMMDDHH |
| stream-hour | one stream in one hour |
| part | one live arrow file with its fsync log |
| role A, role B | the two recorder processes that write the same streams |
| declared | covered by a line of the fsync log, so known to readers from that moment |
| twin | the released feed_v16_seal.py, which seals an hour again with its arrival clocks |
| signed file | a sealed file listed in the MANIFEST |
| side file | the .avail.parquet beside a signed file |
| row with data | an AVAIL.tsv row whose file column is not - |
| held folder | a folder with the layout of live/ where parts were put back from the archive earlier (--held) |
| kept hour | an unpacked and checked tar hour that stays in the work folder for the next wanted hour |
| open hour | an hour without arrival times that is tried again: ARCHIVE_NOT_READY or NO_LIVE_PARTS |
| view | the folder in the work folder that the twin reads as its record root |

## 19. Risks, open questions, what to revisit
| item | kind (risk / question / revisit) | when it is decided | who |
|---|---|---|---|
| readers of AVAIL.tsv in folders the lab owner did not search (7.2) | risk: one that takes the first line would miss the new row | when one is found | lab owner |
| a live part whose hour has no readable receipt has no recorded sha256: D11 uses it after the check on bytes | answered | ruling 2 point 1: right as built | - |
| where the held parts of hour 14 came from | answered | ruling 2 point 2: from the live folder, not from the tars (12.2) | - |
| answers.toml is older than ruling 1 (7.4) | answered | ruling 2 point 4: 7.4 stands above it, B5 stays closed. The fresh agent at X1 still stumbled on the old command line | - |
| the 272 stream-hours (ruling 3, part B) | open: not counted | after release | lab owner |
| no tar was read from SEAGATE8 itself, only its copies in PROOF_DIR | risk | the first run after release | lab owner |
| the receipt's name beside a .tar.zst is taken to be the tar's name + .sha256.tsv; no real .tar.zst exists yet | risk: another name shows as ARCHIVE_NOT_READY | the first real .tar.zst | lab owner |
| the archive job is taken to work in hour order, one pair apart (D3) | risk: a RED line too early, never a wrong time | first live days | lab owner |
| hour 14 took 573 s from its tars, close to the goal of 600 s | risk for a fuller hour or a busy Mac; the limit is 1200 s | first live days, RUNS | lab owner |
| a named hour that the MANIFEST does not list gets no line of its own (5.4) | revisit | with the next edition | lab owner |
| role B parts: the receipt of hour 14 lists every asked stream's part with its fsync log, role A only, no role B part | risk for hours that had a role B live, if the archive left it out | the first hour whose MANIFEST or live folder shows role B | Builder 5, tester5 |
| hours before the recorder wrote two roles | question | V1 on the hours of 26 Oct | tester5 |
| an hour that always fails is tried again each run when nothing else is wanted | revisit | after the first live days | lab owner |

## 20. Release checklist (ticked with evidence before step 5 of section 13)
The lab owner seat ticks these at the release. Where each stands at B8: proof of meaning 12.2; tests and planted faults 12.1; speed and
memory 12.5 (the work folder's size is missing); the 272 stream-hours not counted; open rows in section 19.
- [ ] Every section filled or N/A with its reason; every fact with its source
- [ ] Every functional and non-functional requirement has a test that passed
- [ ] Guards of 12.3 all pass; mutants all caught
- [ ] Proof of meaning: hour 14 of 12 Dec from its live parts and from its tar EQUAL but for the write time; the independent hour EQUAL; the separate recount EQUAL
- [ ] Performance measured on a real hour from the tar within section 3.2
- [ ] The 272 stream-hours have rows with data, or their reason
- [ ] The open questions of section 19 answered
- [ ] Docs of section 16 up to date
- [ ] Reviews answered point by point
