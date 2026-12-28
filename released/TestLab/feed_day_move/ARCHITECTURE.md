# ARCHITECTURE: feed_day_move V0.1 (BUILDER8, 8 Dec 2026; status: DRAFT)

## 1. Identity
| field | value |
|---|---|
| tool | feed_day_move (testlab/tools/feed_day_move), V0.1, test lab, owner seat BUILDER8, status DRAFT |
| reviewers | tester4 T1-T3, judge (testlab/keeper/flow_two.toml) |
| asked by | TIDY, ASK.md 8 Dec 07:30Z; the owner's yes (07:10:41Z); design by the lab owner |
| related | runs tools/disk/tidy_drive.py open_paths (open-file view) and the lab receipt tool as commands; readers through the link: Layer 0 run_day_v48.py, the live watch recorder_sealed, feed_avail |

## 2. Purpose and scope
2.1 Question: may this sealed recorder day leave the Mac now; if yes, copy it to WDBLACK, prove the copy byte for byte against the day's own MANIFEST.tsv, free the Mac copy and leave a link at the old path (ASK.md Job).
2.2 Not done: touch feed_v2/live, spill, health, state, marks, logs or any lock file; move today's day or a day with unsealed hours; delete without a verified copy; convert, compress, rename files; start or stop the recorder, sealer or readers; clean any other folder (ASK.md Not its job).
2.3 Users: Tidy, once a day by its duty and by hand for 6 and 7 Dec, reads the FEEDMOVE receipt and the last line; the tester's tests run it on copies in tmp_path.
2.4 Done: the tester's tests pass on copies of the real days 20261123 and 20261126: MOVED, then SKIPPED, then RESTORED; each planted fault gives the ask's result with the Mac day whole (ASK.md Accepted when, design Proven by) (proven at T3, receipt receipts/receipts.parquet).

## 3. Requirements
| id | the tool must (tests: tester4, T2) |
|---|---|
| F1 | refuse a --day that is not 8 digits naming a real folder day=D directly under src: REFUSED "not a day (YYYYMMDD) in src" |
| F2 | WAIT for today UTC, for manifest hours not equal to SEALED .ok hours, for a missing union when need_union, for a file of the day held open |
| F3 | REFUSED for a missing manifest file, an unlisted file, a sha16 mismatch on the Mac, dest free minus the day under min_free_gb_dest, a copy that fails verification |
| F4 | copy to dest/day=D.partial reading each Mac file once (hash and copy from one read), verify with the cache off, rename to dest/day=D |
| F5 | free the Mac: rename to .day=D.moving, symlink src/day=D to dest/day=D, compare MANIFEST.tsv read through the link, then delete .moving; undo on any failure |
| F6 | after a crash finish or undo: never a day with neither copy |
| F7 | SKIPPED when src/day=D is already the link and dest verifies; restore --day puts a real verified folder back |
| F8 | one FEEDMOVE_UTCSTAMP.parquet per run (answers.toml output_row), one lab receipt through the receipt tool, a last printed line, exit 0/1/2 |
| F9 | --dry changes nothing on either drive |
Non-functional: bounded by the drives, at least 100 MB/s end to end (design Speed budget); 1 core; memory one 8 MiB block; same receipt rows in the same order on a re-run except free space and stamp. Availability N/A (not a service).
Constraints: testlab/.venv; imports set at B4: os, sys, hashlib, fcntl, argparse, tomllib, subprocess, datetime, pyarrow (pyarrow.parquet, pyarrow.dataset).
Owner laws: RULES.md R1, R3, R6, R7, R9, R12, R13, R15, R15b, R16; lesson L-028 (set at B2).

## 4. Context
src/day=D (MANIFEST.tsv, SEALED_*.ok, STREAM/hour=HH.parquet) + union_dir/UNION_D_D.tsv + settings -> [feed_day_move] -> dest/day=D (same bytes), src/day=D link, RECEIPTS_DIR/FEEDMOVE_UTCSTAMP.parquet, lab receipt -> Tidy, tester4, readers through the link. Contracts: answers.toml (B5), receipt DRAFT_SCHEMA in the receipt tool.

## 5. Data
5.1 Inputs: settings file [feed_day_move] src, dest, min_free_gb_dest, need_union, union_dir; MANIFEST.tsv columns file, hour, sha16 (tab text, read once, never rewritten); SEALED_YYYYMMDDHH.ok existence and bytes; parquet files as bytes only, never opened as tables; UNION_D_D.tsv existence only; os.statvfs free space.
5.2 Outputs: dest/day=D, the link, the FEEDMOVE parquet (day, result, reason, files, bytes, sha_checked, freed_bytes, mac_free_gb_after, dest_free_gb_after), the lab receipt; the last line on stdout.
5.3 Time: UTC; today = the UTC date of the run clock; a day is the sealer's own day= folder; hour is YYYYMMDDHH from the manifest. No market row is read, so the guard's day edges do not apply (answers.toml real_days).
5.4 Empty and refused: reason empty for MOVED, SKIPPED, RESTORED; files, bytes, sha_checked, freed_bytes 0 unless the day moved or was restored; --dry writes the would-be result with zeros.

## 6. Design
6.1 Layers (every def of src/feed_day_move.py; classes Stop, BadSettings): L1 settings load_settings (only place a path comes from); L2 readers read_manifest, list_day, free_gb, find_lsof, held_open (the open-file view: lsof on the day's own files, found on PATH or CS_PATH), union_waits; L3 checks is_day, expected_files, day_state (rules 1-6, raises Stop with a result and reason, no writes); L4 movers remove_tree, copy_file, hash_nocache, copy_hash, verify_copy, read_bytes, free_mac, link_ok, recover, skipped_ok, move_day, restore_day; L4 writers row, write_feedmove, sha16_of, find_receipt_tool, run_receipt; L5 parse_args, auto_days, one_day, main (argparse, exit codes).
6.2 Flow per run: settings -> per day oldest first: is_day -> recover a crashed move -> SKIPPED if the link verifies -> day_state (open-file view per day) -> if MOVED path: copy_hash to .partial -> verify_copy (F_NOCACHE) -> rename -> free_mac -> row -> next day goes on after WAIT or REFUSED (L-028) -> FEEDMOVE parquet -> receipt -> one line per day and a last line -> exit.
6.3 Quantity register:
| quantity | defined in | source |
|---|---|---|
| finished day | day_state | decisions.toml when a day may move |
| result word | day_state, main | decisions.toml WAIT / REFUSED |
| sha_checked | verify_copy | answers.toml output_row |
| files, bytes, freed_bytes | copy_hash, free_mac | answers.toml output_row |
| free GB | free_gb (statvfs, 10^9) | answers.toml input |
6.4 One process; children: tidy_drive open view and the receipt tool through subprocess; no threads.
6.5 Exit: 2 bad call or settings (before any write); 1 any REFUSED; 0 otherwise. A failure inside a move stops that day, leaves the Mac day whole and goes on.
6.6 Each Mac file read once in 8 MiB blocks, hashed and written together; each dest file read once with F_NOCACHE; MANIFEST.tsv read once; SKIPPED without re-hash unless --verify.
6.7 Rows in day order; fixed columns and types.
6.8 Extension N/A: one source, one destination.

## 7. Interfaces
The command, word for word (answers.toml command, the card):
testlab/.venv/bin/python -B testlab/tools/feed_day_move/src/feed_day_move.py move --settings SETTINGS.toml --receipts RECEIPTS_DIR (--day YYYYMMDD, repeatable, or --auto) [--dry] [--verify], and testlab/.venv/bin/python -B testlab/tools/feed_day_move/src/feed_day_move.py restore --settings SETTINGS.toml --receipts RECEIPTS_DIR --day YYYYMMDD. SETTINGS.toml holds a [feed_day_move] table with src, dest, min_free_gb_dest, need_union, union_dir: on the real feed it is team.toml (src ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed, dest ${DATA_DRIVE}/live_archive/feed_v2_sealed, union_dir ${DATA_DRIVE}/feed_union_y26, min_free_gb_dest 100, need_union true) and RECEIPTS_DIR is ops/tidy/receipts, run by Tidy only. Every other run, tests and the tester, writes its own settings file and receipts folder in tmp_path (the ask: Input, Settings, Meanings decided "Who may run it on the real feed"). The open-file view is tidy_drive open_paths (tools/disk/tidy_drive.py), taken once per run, and the lab receipt tool is run as its own command through subprocess, never imported (the ask: Reuses)
As built, the open-file view is lsof on each day's own files (held_open), the same view tidy_drive open_paths gives, without its whole-drive scan. TOOL.json N/A: the lab card holds the command.

## 8. Implementation
Python 3.11 (tomllib), pyarrow 25.0.0 for the receipt parquet only; hashlib sha256, first 16 hex compared to sha16; os.replace, os.symlink, os.statvfs, fcntl F_NOCACHE (B3 rows). R13: with for every open, no bare except, no machine path in code, lab tools found by searching folders above the code and the working folder, -B, ruff and pyright clean. Shared code N/A (shared base empty).

## 9. Where everything is placed
Home testlab/tools/feed_day_move: ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, src/feed_day_move.py, tests/. Outside: src, dest, union_dir from the settings; RECEIPTS_DIR from the argument; no caches.

## 10. Settings
| key | meaning | required |
|---|---|---|
| src | the sealed folder | yes |
| dest | the WDBLACK archive | yes |
| union_dir | Layer 0 union folder | yes |
| min_free_gb_dest | GB to keep free on dest | yes |
| need_union | wait for UNION_D_D.tsv | yes |
Unknown or missing keys: exit 2.

## 11. Running it on the Mac
N/A for the lab: Tidy's duty runs it on the real feed (ASK.md Who uses it); tests only in tmp_path.

## 12. Tests
Tester4's tests at T2 on byte copies of day=20261123 and day=20261126 in tmp_path: MOVED, SKIPPED, RESTORED; planted faults (one byte changed, file missing, unlisted file, held-open file, union missing, dest too full, crash between each step by a raising os.replace) each give the ask's result with the Mac day whole (B3 proof row). Speed: at least 100 MB/s. Guards: paths at B7 level 1, mutants at T3.

## 13. Release and install
N/A: test lab tool; B8 registers it.

## 14. Operations
Watch the exit code, the last line and the FEEDMOVE receipt. Failure: REFUSED keeps the Mac day whole; a crash is finished or undone by the next run.

## 15. Safety
Never deletes a Mac day before a verified copy and a working link; never names anything outside src/day=D and dest/day=D; refuses a src or dest that is not the settings'.

## 16. Documents of the tool
ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml.

## 17. Decisions (each in decisions.toml)
| id | decision | source |
|---|---|---|
| D1 | a day may move when before today UTC, a real folder, manifest hours = .ok hours, any count | |
| D2 | which results are WAIT, REFUSED, SKIPPED | |
| D3 | the Mac copy is freed only after verify and the link read-back, no hold | |
| D4 | the link is a symbolic link to the absolute dest/day=D | |
| D5 | the receipt is parquet, not TSV | ruling: testlab/rulings/feed_day_move_4.md |
| D6 | a missing union is WAIT, the next day goes on, after 3 runs the reason says so | |

## 18. Words used
day: a folder day=YYYYMMDD directly under src. finished: every manifest hour has its SEALED .ok file and the day is before today UTC. verified copy: same file list, sizes, every manifest sha16 recomputed with the cache off, .ok and MANIFEST.tsv bytes equal. the link: src/day=D symbolic link to dest/day=D. Mac: src's drive. WDBLACK: dest's drive.

## 19. Risks, open questions, what to revisit
| item | kind | who |
|---|---|---|
| the lab receipt pass_line: answers.toml names it "as the receipt tool requires", with no owner text | question | judge at B7 |
| how 3 runs of WAIT are counted: from earlier FEEDMOVE receipts in RECEIPTS_DIR is a reading | question | judge at B7 |
| tidy_drive open_paths may not see every program from the sandbox; the openfiles snapshot is its own rule | risk | owner |

## 20. Release checklist
N/A: not released; the keeper's steps stand in for it.
