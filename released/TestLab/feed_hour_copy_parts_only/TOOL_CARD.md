# feed_hour_copy_parts_only: tool card (FEED_HOUR_COPY_PARTS_ONLY_V1_0)

## What it does
Copy one closed hour of the recorder into its hour tar, feed_v2_hour=(H).tar, with every file of live/hour=(H) and nothing else, read every member back against its source, and write the receipt beside the tar, by a small edition of copy_feed_v2_day_v1.py that no longer puts the sealed files of that hour in this one tar.

## Command
`python3 src/copy_feed_v2_day_v1.py --src FEED_ROOT --dst ARCHIVE_DIR --hour YYYYMMDDHH [--now-hour YYYYMMDDHH]. This is the one copy that changes. The other calls stay as today, with the same arguments: --hour H --sealed-only, --day YYYY-MM-DD, --day YYYY-MM-DD --sealed-day, and --dst ARCHIVE_DIR with --day or --hour (and --sealed-only or --sealed-day) and --verdict, which needs no --src. No argument is new. --now-hour is the UTC hour now when it is not given. Exit codes and printed words as today: 0 GOOD; 3 REFUSED OPEN, REFUSED NO HOURS, REFUSED NOT SEALED or REFUSED CHANGING; 4 REFUSED EXISTS; 5 BAD; 6 REFUSED NO ROOM. One case is added to REFUSED NO HOURS, with its text as it is today: --hour without --sealed-only when live/hour=H holds no file. Every refusal leaves ARCHIVE_DIR as it was, except a late REFUSED EXISTS, which keeps the copy under its .tmp name as today; after BAD the tar is kept aside under its .tmp name`

## Inputs
The bytes of files; no row, column, price or coin is read and no parquet file is opened. FEED_ROOT is the recorder's folder feed_v2. For the hour copy: every file directly in FEED_ROOT/live/hour=H, whatever its stream or part number (today STREAM.r<k>.arrow and STREAM.r<k>.fsync.tsv), read as bytes. H is ten digits, the UTC hour in the folder name; the hour of a file is taken from that name, never from its rows. FEED_ROOT/sealed is not walked for this copy. For the three copies that do not change, as today: FEED_ROOT/sealed/day=YYYYMMDD, and for --day also live, health, marks and state/last_ids.json. For --verdict: a tar in ARCHIVE_DIR and its own receipt, nothing else. Units: bytes; sha256 as hex text. Clock: UTC hours and days. The arguments are --src, --dst, --day or --hour, --now-hour, --sealed-only, --sealed-day, --verdict, all as today

## Outputs
a tar and a tsv receipt, not parquet (ruling 1 point 2). ARCHIVE_DIR/feed_v2_hour=H.tar: one member is one file of live/hour=H, byte for byte, named live/hour=H/FILE; every file of that folder is a member and nothing else is. ARCHIVE_DIR/feed_v2_hour=H.tar.sha256.tsv, same shape as today: a first line that begins with # (program name, hour, source folder, number of live hours, UTC time written), then one line per member with three fields parted by tabs: name (text), size (bytes), sha256 (hex text), then the line # tar_sha256, tab, the sha256 of the tar itself. The tar and receipt names, the members and the receipt shape of the other three copies are as today  Key columns: receipt: the member name (the path under FEED_ROOT), once per tar; a tar: its kind and its hour or day, which are in its file name. Receipt: the tsv receipt beside the tar, as today, in place of the lab's receipt shape (ruling 1 point 2): first line: program, hour or day, source folder, live hours (count), utc of writing; per member: name, bytes, sha256; last line: tar_sha256. The printed line repeats the member count, the hour, the live hours, the bytes in all, the tar's path and the first 16 signs of its sha256.

## Limits
Real days: no: it copies files as bytes and opens no row, price or coin; its real sample is one closed hour of the recorder's live folder. Imports: argparse,datetime,hashlib,io,os,shutil,sys,tarfile,time. Mutation survivors:  

## Tests
tests/ (pytest). Pass lines: {"tests": "every test passes", "coverage": "every line of src/ is run by a test (100%)", "planted_faults": "every planted fault is caught, or named with its reason", "speed": "the tester's speed test passes", "chance": "on shuffled input the judge sits at its chance line (when the tool has one)", "real_days": "the verdict on real days passes in both halves; a FAIL stays a FAIL"}. Judge: tests.

## How to change
A change is a new edition through the test lab's keeper and release_testlab.py; never edit an installed edition.

## Owner
the owner (asked 7 Dec 2026). Built by builder4, tested by tester3,
kept by the TESTLAB seat.
