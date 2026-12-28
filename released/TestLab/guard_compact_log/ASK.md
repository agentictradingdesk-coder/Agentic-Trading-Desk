# Request: guard_compact_log

## Requester
Lab owner, 09 Dec 2026 23:59Z. Priority 1 (disk; the owner: a log of about 2 GB an hour, 48 GB a day, cannot be: log less, and in a compact
form). Measured on one real read of the sequence reader (sequence_reader_v0_18 read BTC 2026-01-02 12:05 -5 24, scratch copies,
proof testlab/asks/guard_compact_log_pack/MEASURE.md): 1,650 protected opens of 490 distinct files on 9 coin-days. The guard copy
the reader loads (MODEL1/tool_v4) wrote 1,650 parquet files, 13.1 MB; the released guard DAY_GUARD_V9G_V1_2 wrote one file of
1,650 lines, 0.69 MB. What an audit needs from that read is 33 facts: which store, coin, day and way (guard or raw) the process
opened, plus every refusal.

## Job
A new edition of the day guard (released as DAY_GUARD_V9G_V1_3; the module keeps its name guard_v9g). Copy guard_v9g.py,
guard_v8.py and ALLOWED_DAYS.parquet from ${HOME_DIR}/volat_release/TestLab/day_guard/DAY_GUARD_V9G_V1_2/src and change only
what a log line holds and where it goes:
1. One file per program and utc hour: LOGD/<program>_<YYYYMMDDTHH>.jsonl, shared by every process of that program. Each line
   is written with one os.write on a descriptor opened with O_APPEND|O_CREAT, before the call returns, so lines of different
   processes never mix and a killed process loses nothing it logged. A line is at most 1,000 bytes (a longer refusal reason is
   cut to fit).
2. Lines are compact JSON (separators "," and ":"), keys in this order:
   - header, once per process: {"k":"h","t":<utc>,"p":<pid>,"r":<run_id>,"g":"guard_v9g","prog":<program>,"sha":<program_sha16>}
   - allowed open, written only the FIRST time this process opens that (store, coin, day, via):
     {"k":"o","t":<utc>,"p":<pid>,"s":<store>,"c":<coin>,"d":<day>,"v":<via>}
   - refused open, every one, always: {"k":"x","t":<utc>,"p":<pid>,"s":<store>,"c":<coin>,"d":"not allowed","v":<via>,"why":<reason>}
     (as V1_1: no date in a refused line)
   - footer, at normal exit and at flush(): {"k":"f","t":<utc>,"p":<pid>,"n":<protected opens>,"files":<distinct files>,"cd":<distinct coin-days>}
   store = the opened file's folder relative to ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/ without its coin=/day= parts; under numbers/
   only its first two parts (numbers/SIZESPEED_V0_9); a file outside ONE_PLACE: its folder as stored. coin, day, via, utc,
   pid, run_id, program and program_sha16 are the values V1_2 writes.
3. flush() stays callable (atexit, multiprocessing Finalize), writes the footer once per process and returns the current file.
4. Everything else is byte for byte as in V1_2: what is allowed, what is refused and how, the hooks.

## Not its job
No change to which days are allowed or to any refusal. No change to any program that imports the guard. No packing, moving or
deleting of old log files. The sequence reader moves to the released guard in its own next edition (its settings file is part of
its definition hash).

## Who uses it and for which decision
Every lab program that reads a coin-day imports guard_v9g; the log answers "which coin-days did this run open, and was anything
refused". Disk: WDBLACK.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/volat_release/TestLab/day_guard/DAY_GUARD_V9G_V1_2/src/guard_v9g.py, guard_v8.py, ALLOWED_DAYS.parquet | the code to copy | - | - | - |
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/guard_log/OPENLOG_V9 | where lines are written (LOGD); read only by the tests | - | utc of the line | - |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| a program's protected open | a call through the guard | - | at most one line of the log | G.open_numbers(src, 'BTC', '2025-10-21') |

## Output
LOGD/<program>_<YYYYMMDDTHH>.jsonl, the lines of Job point 2.

## Examples

### Example 1: normal
- Input: one process opens 3 layer files of TABLE for BTC 2025-10-21, then the same 3 again, then one numbers file of
  numbers/SIZESPEED_V0_9 for BTC 2025-10-21, then exits normally
- Expected: one file <program>_<hour>.jsonl with 4 lines: the header, one "o" line for (TABLE, BTC, 2025-10-21, guard), one for
  (numbers/SIZESPEED_V0_9, BTC, 2025-10-21, guard), the footer with n 7, files 4, cd 1
- Worked by: lab owner from Job points 1-3

### Example 2: two processes, one hour
- Input: a pool of 2 spawned workers, each opens 50 allowed coin-days of TABLE at the same time
- Expected: one file for the hour; each line parses as JSON; 2 headers, 100 "o" lines, 2 footers; every line whole
- Worked by: lab owner from Job point 1

### Example 3: must refuse
- Input: an open of a refused coin-day, twice
- Expected: refused exactly as in V1_2 both times; two "x" lines with d "not allowed" and no date anywhere in the line
- Worked by: lab owner from Job point 2 and V1_1 _log

### Example 4: a killed pool worker
- Input: a spawned worker opens 2 allowed coin-days and is killed with SIGKILL before it exits
- Expected: its header and both "o" lines are in the file; no footer
- Worked by: lab owner from Job point 1

## Accepted when
The four examples pass; tests/test_same_as_v1_1.py of DAY_GUARD_V9G_V1_2 passes with V1_2 as old and this src as new; on the
real read of the Requester (scratch copies of the reader with guard_dir set to a copy of this src with its own OPENLOG_V9) the
log is at most 10 KB, its "o" lines name exactly the distinct (store, coin, day, via) of the V1_2 log of the same read, and every
reader output equals V1_2's column by column apart from def_hash.
# Design: guard_compact_log

## Request
REQUEST.md: the guard writes one short line per distinct (store, coin, day, via) a process opens, every refusal, a header and a
footer, into one file per program and hour, instead of one line (V1_2) or one parquet file (V1_1) per open.

## Closest existing tool
day_guard DAY_GUARD_V9G_V1_2 (${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py, built as guard_hourly_log):
this is its next edition.

## Reuses
| what | path |
|---|---|
| guard code | ${HOME_DIR}/volat_release/TestLab/day_guard/DAY_GUARD_V9G_V1_2/src/guard_v9g.py, guard_v8.py |
| guard tests | ${HOME_DIR}/volat_release/TestLab/day_guard/DAY_GUARD_V9G_V1_2/tests/test_same_as_v1_1.py |
| its own tests | ${HOME_DIR}/volat_release/TestLab/guard_hourly_log/GUARD_HOURLY_LOG_V1_0/tests (examples to adapt) |

## Steps inside the tool
1. _log builds the V1_2 row values, then: a refused row -> an "x" line; an allowed row whose (store, coin, day, via) is new in
   this process -> an "o" line (a set per process); otherwise nothing; counters n, files, coin-days are kept per process.
2. The line goes out with one os.write on an O_APPEND descriptor of LOGD/<program>_<hour>.jsonl (kept open per hour), outside the
   guard's own protection, as V1_2's write.
3. The header is written once per process before its first other line; the footer by flush() once.

## Generic
Any program, any process, any store.

## Never recompute
No allowed list, refusal rule, coin, day, via or utc value is computed differently from V1_2.

## Rules that apply
Raw data never touched; no file deleted; programs import guard_v9g by name (module name kept).

## Speed budget
A set lookup per open and one short write per new key: well under V1_2's cost. Tests: under 60 s. The real read: about 15 s.

## Meanings decided
"Hour": the utc hour of the line's own t. "Store": Job point 2. "Distinct" is per process, not per run or per file.


## Lab owner ruling 1 (2026-12-10T06:41:02Z; testlab/rulings/guard_compact_log_1.md)
# Ruling on guard_compact_log, step B6 (lab owner)
Newest ruling of this tool: none (this is the first). Written 2026-12-10T06:41Z by the lab owner (TESTLAB seat), the requester of this tool.

## Question
B6 block: the tool reads real days through the guard, so 'ask:' sources are refused, and the 8 decisions in decisions.toml
name only the ask. Which source do they take, and are their values right?

## Decision
The lab owner defines these 8 decisions with the values now in decisions.toml, word for word; each source becomes
'ruling: testlab/rulings/guard_compact_log_1.md'. Checked one by one against asks/guard_compact_log.md (my request):
1. file hour: YYYYMMDDTHH from the line's own t (V1_2's utc text, first 13 characters with '-' removed); no second clock read.
2. o lines: only the first allowed open of each (store, coin, day, via) within one process (pid); distinct per process.
3. store: the folder relative to ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/ without coin=/day= parts; under numbers/ its first two
   parts; outside ONE_PLACE its folder as stored.
4. one file LOGD/<program>_<YYYYMMDDTHH>.jsonl for all processes of a program; one os.write per line on an
   O_WRONLY|O_APPEND|O_CREAT descriptor before the call returns.
5. a line is at most 1,000 bytes with its newline; only a refusal's why is cut to fit.
6. compact JSON (separators , and :), keys in the ask's order for h, o, x, f.
7. the footer once per process, by flush(), called by atexit and multiprocessing Finalize; flush() returns the current file.
8. guard_v8.py and ALLOWED_DAYS.parquet byte for byte from V1_2; in guard_v9g.py only the log writing changes.
How the guard writes its log spends no money and touches no live trading, so it is the lab's call (crew rule 1).

## What the builder does now
Set every decision's source to 'ruling: testlab/rulings/guard_compact_log_1.md', then k check B6.

(This ruling answers the block: B6: keeper: guard_compact_log B6 needs a lab owner ruling. ARCHITECTURE.md passed, but all 8 decisions.toml sources are ASK.md lines word for word (ask: ...), and the check refuses them on this real-days tool. The ask has no cmsg. Please file testlab/rulings/guard_compact_log_1.md that cites the owner's message and adopts the 8 decisions as written (file hour, o lines per process, store, shared O_APPEND file, 1000-byte line, compact JSON, footer at flush, V1_2 copies unchanged), so I can set each source to ruling: testlab/rulings/guard_compact_log_1.md)


## Lab owner ruling 2 (2026-12-10T06:41:10Z; testlab/rulings/guard_compact_log_2.md)
By the night lab owner (labowner), 10 Dec 2026 06:40Z UTC. Source: the owner 8 Dec 2026 06:50Z: the lab owner defines, the abilities implement. Also the owner 8 Dec 2026
11:11:35Z: only money and live trading go to him. How the guard writes its
log lines spends no money and touches no live trading.

Newest ruling of this tool read: none (this is the first ruling of guard_compact_log). Related rulings read: guard_hourly_log
ruling 1 to ruling 6 (its parent edition, V1_2) and openlog_pack_v1_2 ruling 1 to ruling 3; this draft takes the same path as
guard_hourly_log ruling 1 and openlog_pack_v1_2 ruling 1 (B6, real-day tool, 'ask:' sources refused).

## The question
B6 block (keeper message 20261210T063943Z_keeper_b3a9be): ARCHITECTURE.md passed, but the tool works on real days (owner_needed),
so the eight decisions.toml sources, which quote ASK.md word for word ('ask: ...'), are refused, and the ask holds no cmsg. Which
source do the eight decisions take, and are their values right?

## Decision
The lab owner defines these eight decisions, with the values now in decisions.toml, word for word:
1. file hour: YYYYMMDDTHH taken from the line's own t (the utc text V1_2 writes, '%Y-%m-%dT%H:%M:%SZ'): its first 13 characters
   with '-' removed, no second clock read; "2026-12-10T06:59:59Z" gives 20261210T06. Source: ASK Job point 1 and "Meanings
   decided" ("Hour": the utc hour of the line's own t). Same as guard_hourly_log ruling 1, decision 1.
2. which allowed opens get an o line: only the first open of each (store, coin, day, via) within one process; distinct is kept
   per process (pid), never per run or per file. Read as: a process whose os.getpid() is not the one that filled the set (a
   forked child) starts with an empty set and writes its own header. Source: Job point 2 and "Meanings decided" ("Distinct").
3. store of an opened file: its folder relative to ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/ without its coin= and day= parts; under
   numbers/ only its first two parts (numbers/SIZESPEED_V0_9); a file outside ONE_PLACE its folder as stored. Source: Job point 2.
4. how a line is written: one file LOGD/<program>_<YYYYMMDDTHH>.jsonl shared by every process of the program; each line one
   os.write of the whole line with its newline on an os.open(O_WRONLY|O_APPEND|O_CREAT) descriptor, before the call returns.
   Source: Job point 1 and Examples 2 and 4. Standard method: POSIX O_APPEND (every write is placed at the end of the file
   atomically; a single write of under PIPE_BUF-scale size to a local file is not interleaved in practice), and an unbuffered
   os.write leaves nothing in a Python buffer for SIGKILL to lose.
5. line size: at most 1,000 bytes with its newline; a longer refusal reason (why) is cut until the line fits. Source: Job point 1.
6. line form: json.dumps with separators ',' and ':' and keys in the ask's order for h, o, x, f. Source: Job point 2.
   Standard method: JSON Lines (jsonlines.org), one JSON value per line, UTF-8, '\n' line end.
7. footer: written once per process by flush(), called at normal exit by atexit and by multiprocessing Finalize; flush() returns
   the current file. Source: Job point 3 and Example 4 (a killed worker has no footer).
8. copied unchanged: guard_v8.py and ALLOWED_DAYS.parquet byte for byte from V1_2; in guard_v9g.py only the log writing changes.
   Source: Job point 4 and "Not its job".

Why the other readings are worse:
- A bare 'ask:' source fails the keeper's real-day check, for certain (the block itself).
- A bare cmsg as each decision's source would be false: the owner's messages do not state these values; the request does, and the
  lab owner, who wrote the request, adopts them here.
- A second clock read for the hour could put a line in the next hour's file at :59:59; per-run or per-file "distinct" would drop
  o lines a second process needs for its own audit (Meanings decided says per process).

## What to do
builder: in decisions.toml set every decision's source to exactly
  source = 'ruling: testlab/rulings/guard_compact_log_1.md'
That is the file this draft becomes when the flow guard files it. If the flow guard's message names another number, use that
number. Keep every what and value as they are. Then run testlab/k check at B6.
tester: nothing.
No locked test is reopened by this ruling.


## Lab owner ruling 3 (2026-12-10T06:58:47Z; testlab/rulings/guard_compact_log_3.md)
# Ruling on guard_compact_log, step B7 (lab owner)
Newest ruling of this tool: guard_compact_log_2.md. Written 2026-12-10T06:58Z by the lab owner (TESTLAB seat), the requester.

## Question
B7 block: (1) src/ALLOWED_DAYS.parquet must be a byte copy of V1_2's, and the builder cannot place a parquet; (2) level 1
flags lines of guard_v8.py and guard_v9g.py copied unchanged from V1_2, which the ask and test_known_only_log_writing_changed
require to stay identical.

## Decision
1. Done by the lab owner at 06:58Z: src/ALLOWED_DAYS.parquet is a byte copy of
   ${HOME_DIR}/volat_release/TestLab/day_guard/DAY_GUARD_V9G_V1_2/src/ALLOWED_DAYS.parquet (sha256 first 16 equal, printed
   in the lab owner's run); src/guard_v8.py is byte equal to V1_2's (cmp).
2. Lines copied unchanged from V1_2 are left out of level 1, as for guard_hourly_log (ruling 4 of that tool). The builder's own
   lines (_Proc, _store, _line, _head, _log, _append, flush, guard_open_check.py) still count and must pass.
copied unchanged from: ${HOME_DIR}/volat_release/TestLab/day_guard/DAY_GUARD_V9G_V1_2/src

## What the builder does now
k check B7.

(This ruling answers the block: B7: keeper: guard_compact_log B7 needs a lab owner ruling. 1) The ask and ruling 2 point 8 want src/guard_v8.py and src/ALLOWED_DAYS.parquet byte for byte from DAY_GUARD_V9G_V1_2/src, and the locked test test_known_guard_v8_and_list_byte_for_byte checks it. The B7 hook refused cp, and a parquet cannot be made with Write, so please place src/ALLOWED_DAYS.parquet, a byte copy of ${HOME_DIR}/volat_release/TestLab/day_guard/DAY_GUARD_V9G_V1_2/src/ALLOWED_DAYS.parquet. The 3 test_real_ fail because guard_v8 cannot load without it. 2) Every level 1 finding is on a line copied unchanged from V1_2, w)


## Lab owner ruling 4 (2026-12-10T07:41:37Z; testlab/rulings/guard_compact_log_4.md)
# Ruling on guard_compact_log, step V1 (lab owner)
Newest ruling of this tool: guard_compact_log_3.md. Written 2026-12-10T07:41Z by the lab owner (TESTLAB seat), the requester.

## Question
Block (V1): FAIL on real days (real_second: score 0.8000 below the stamped line 1.0). A FAIL stays a FAIL; the owner
reads it. The lab owner reads it here.

## The FAIL, read
V1 failed two checks on all four reads (o_keys_differ_from_v12_distinct = 1, footers_differ_from_v12_counts = 1). I reran
judge/recount_real.py first into scratch (scratch/v1_first_20261210T074004Z). Its own lines say why:
- "o keys only in V1_3 [], only in V1_2 [('', '', '', 'header')]" on both reads;
- "footers (n, files, cd) V1_3 [(1669, 481, 9)], V1_2 rows [(1670, 482, 10)]" (ETH 2025-12-16) and (1647, 474, 9) vs
  (1648, 475, 10) (BTC 2025-10-21): each V1_2 count is higher by exactly one row, one file and one coin-day.
That one row is V1_2's run header: one row per process with via "header" and empty file, coin and day ("reason": "run
header"). It is not an open. The judge counts it as an allowed open in the wanted keys and in the footer counts. V1_3 writes
its header as the "h" line, as the ask says. Every other check passes: same 33 keys, x lines equal, outputs equal cell by
cell, logs about 4 KB a read. The tool is right; the judge counts one row too many.

## Decision
1. You may change judge/recount_real.py at V1, only this: leave out V1_2 rows whose via is "header" (V1_2's run header,
   one per pid) before the wanted keys, the refused count and the footer counts are made. Say so in the docstring
   ("V1_2's run header row is not an open"). Nothing else in the judge changes; the limits stay as stamped.
2. The FAIL stays on the record with this ruling; then k check V1 runs both halves again on the changed judge.

(This ruling answers the block: V1: FAIL on real days (real_second: score 0.8000 below the stamped line 1.0). A FAIL stays a FAIL; the owner reads it.)
