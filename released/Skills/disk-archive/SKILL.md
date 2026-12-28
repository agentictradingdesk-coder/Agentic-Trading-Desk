---
name: disk-archive
description: The one disk process for the owner's volat-agent Mac mini (Mac SSD, WDBLACK, SEAGATE8, Expansion) - the tree, what grew, what may and may never be deleted, the 4-hourly cleanup run, the delete command the owner runs, archiving (tar vs copy+link), and the learnings log that every run reads and adds to. Use for every cleanup, space alarm, "free X GB", "what can we delete", archive or disk-growth question, by DSK or any seat, even if the request only says "the disk is full", "why is X so big" or "give me the command".
---
# Disk process skill V2 (DSK, 13 Nov 2026)

The owner asked for one page with the process, the scripts and the learnings, and a way to log each new one (13 Nov).
V1 (25 Oct) covered archiving. V2 adds the 4-hour cleanup process, the never-delete list, the learnings log and the delete command.

## 0. First, every time
1. Read `LEARNINGS.tsv` in this folder. It lists every past mistake and the check that stops it.
2. Measure. Never estimate:
   - `df -k / ${DATA_DRIVE} /Volumes/SEAGATE8` (GiB = KB / 1048576)
   - the newest inventory `team/DSK/inventory/INV_*.tsv`
   - the folder register `team/DSK/FOLDER_LEDGER_NOW.md`
3. Talk to the owner with a TL;DR first, plain words and measured numbers. Ask one question at a time.

## 1. Where things belong and the goals
| disk | holds | goal |
|---|---|---|
| Mac SSD | lab_days, research_days, lab grids, today + yesterday of the feed recorder and the live layer, code, tools, seat homes, UI | 250 GiB free (the owner). Lab days alone are 284 GB, so about 205-260 is reachable without moving lab data. |
| WDBLACK | working data and hot scratch (judge_scratch/work_<SEAT>, playground, strategy outputs) | 1 TB free |
| SEAGATE8 | raw feed archive (feed_v2), downloads, history | no copies "to be safe" (the owner 13 Nov) |
| Expansion | old raw pulls | archive deletes stopped until the owner says go |

## 2. The 4-hour process
1. **Tree:** the hourly inventory and disk tree, both on launchd.
2. **Growth:** the hourly space ledger and folder register. They show who wrote what, and why.
3. **Candidates:** apply only the SWITCHED-ON rules in `team/DSK/RETENTION_REGISTRY_V2.tsv`. Each rule names the area, owner, age and what may go, and is ACTIVE only after the owner's yes.
4. **Safety checks:**
   - drop anything on the never list (section 3)
   - drop anything with a file changed in the last 3 days (`find <p> -newermt <date>`, the NEWEST FILE inside, never the folder date)
   - drop anything named in `~/volat_release` configs, settings or `.env` files, `~/Library/LaunchAgents`, runner `Q_*/IN|RUN` job files, or `team/*/scripts`
   - if one path falls outside the allowed areas, refuse the whole list
5. **Dry run, then delete,** with a gzipped file list per folder as the receipt.
6. **Receipt and board line.** the owner gets a daily total, or a failure.

**How deletes actually run:**
- The Claude app's safety check refuses `rm` by an agent (13 Nov), and the owner cannot run scripts.
- Two routes work:
  - **A launchd service the owner installs once.** It is the pattern of `team/DSK/tools/wd_daily_cleanup` (daily at 03:47 Berlin, strategy piles). The 4-hour version extends it to every ACTIVE rule.
  - **One paste-ready `rm -rf` command for the owner.** It uses explicit absolute paths and no wildcards. Read-only folders get `chmod -R u+w <p> &&` first.
- Never route an agent's refused delete through a runner job. That is going around the block.

## 3. Never delete (no rule may touch these)
- lab_days, research_days, lab_v3_grid*, lab_serve_cache, lab_days_live and any lab_* or research_* folder ("THE LAB DAYS ARE NEVER TOUCHED")
- Raw and downloaded data: the bought files, feed_union*, `_feed_ssd` (the recorder), the SEAGATE8 feed_v2 archive, Expansion
- The live layer's running state, live_hl, the UI, and the newest 2 days of every live export
- `~/volat_release`, code, git, receipts, scripts in seat homes, and testbed/value_audit (the value-audit tool home)
- judge_scratch/work_LAYERS (STRATEGY reads the HL minute tables and liquidation maps), judge_scratch/work_P1 (X1 producers write it), judge_scratch/work_DB2
- volat_addon_run6, MAC_OFFLOAD (second copy of l0bin_y52), ARCHIVE, the old engine's db/data_storage (named by releases)
- Claude app data, the owner's Documents

## 4. Measured facts (13 Nov 2026)
- **Feed recorder to SEAGATE8:** about 112 GB a day since the new recorder (22-23 Oct). That is unpacked Arrow hours 60-104 GB, plus packed parquet hours 7-14 GB, plus the same packed hours again as one day file. The packed form drops the `raw` message-text column and a few rows (14 of 630,051 aggTrades on 13 Nov 00h). Lossless zstd of the raw is 1.9-2.9x smaller and byte-identical on unpack. the owner leans to "zstd raw + one packed".
- **Live layer on the Mac:** about 8.5 GB a day (export_coin 6.3, export 1.4, inputs 0.9). Keep step `ll_keep_v1.py` (LIVE4) moves days older than 2 to WDBLACK and never deletes them. Only the UI live screen and the live layer itself read it, and only the latest. Proposal: keep today + yesterday.
- **Nightly commit check:** writes about 7.6 GB a day into TradingPlatform_repo/imports. It is gzipped nightly after 2 days (the owner 11 Nov), and only the newest MANIFEST is read.
- **Mac daily cycle:** free space falls 2-4 GiB an hour and is given back at about 00:30Z. The alert line is 105 GiB.

## 5. Archiving (V1 rules, still valid)
1. Read daily by a seat: KEEP.
2. A working copy of an original elsewhere: REMOVE after a sha sample.
3. Read now and then by a tool naming the path: plain copy to SEAGATE8 + link, under about 100,000 files.
4. Not read, or many small files: one tar per folder on SEAGATE8 with a sha receipt (`team/DSK/scripts/archive_path_v1.py`).
5. Unsure: REVIEW, ask the owner seat.

Junk and copies of data that exists elsewhere are DELETED, not archived (the owner 25 Oct).

## 6. Scripts
| what | path |
|---|---|
| hourly space ledger job | team/DSK/jobs/file_space_ledger_v1.sh Q_V21 |
| hourly folder register job | team/DSK/jobs/file_folder_ledger_v1.sh Q_V18 |
| hourly line to the board | team/DSK/scripts/hourly_line_v1.py |
| daily WDBLACK cleanup (launchd) | team/DSK/tools/wd_daily_cleanup/ (README there) |
| nightly imports gzip | team/DSK/jobs/file_gzip_imports_v1.sh + scripts/gzip_imports_v1.py |
| archive a folder | team/DSK/scripts/archive_path_v1.py |
| log a learning | `bash scripts/add_learning.sh "<what went wrong>" "<check that stops it>" "<evidence>"` (this folder) |
| quick read-only disk check | `bash scripts/disk_check.sh` (this folder) |

## 7. Learnings: how we keep improving
- After every cleanup run, slip, owner correction or surprise, add one row with `scripts/add_learning.sh`. It appends to `LEARNINGS.tsv` (date, what went wrong, check, evidence). It is never edited by hand.
- A learning is DONE only when its check exists in step 4 of the process or in a script. Mark it by adding a new row "CHECK LIVE: <id>".
- Read the whole log before every delete list. It is short on purpose.
