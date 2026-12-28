# Test lab rules (trial 1, 7 Dec 2026; from the owner's words of 6 and 7 Dec; a page for people and agents)
R1. Check what exists first. Never make a second copy of something that exists.
R2. One shared base (testlab/base). No tool keeps a private copy of a base function.
R3. Parquet in, parquet out. Nothing a program or an agent reads or writes is text (.txt .csv .tsv .json). Text is only for a person, made at the end from the parquet.
R4. Every check writes the same receipt. A gate reads only receipts.
R5. Every step is timed, and the time is in the receipt.
R6. A tool runs on one coin and one day alone, and on a copy of its input. Faults are planted in copies only.
R7. One command per tool. The card says how to run it. Generic: no coin name, no date and no test name inside the code.
R8. Pass lines are written before the run and never move without the owner.
R9. Proven before used: equal to a separate recount by different code; a planted wrong value must be caught; nothing from later minutes is used.
R10. Smallest test first: one case, then one day, then many.
R11. Seconds. Over 5 minutes means redesign.
R12. Never read data from 1 June 2026 on. Raw data is never deleted or changed.
R13. Code: every open() inside a with-statement, no bare except, one job per function, no machine path typed in the code (paths come in as arguments).
R14. SCOPE.md and ARCHITECTURE.md are two files. The architecture follows the template, every section filled or "N/A: why".

## REAL DATA, ALWAYS (-; the keeper enforces it, the REAL GATE)
Every tool is generic and made for the real data. Made-up data alone never passes.
- Before you write a line, open one real input file as the lab stores it (read through guard_v9g for market data) and copy its real columns, types and clock: int64 unix seconds stay int64 seconds, side stays int8 1/-1, flags stay 0/1. Never assume a type.
- The tool reads the lab's stores exactly as they are, for any coin and any allowed day, with the guard's day edges ((d0, d0+86400]: a minute ending at 00:00 belongs to the day before). No hand-made input folder, no DAYMAP someone has to make.
- B5 (builder): `testlab/k set real_sample "<absolute path of the real store>; <another>"`. The keeper reads it and keeps the real schema and 5 real rows in receipts/real_sample_schema.parquet and real_sample_rows.parquet. Made-up test tables copy that schema exactly.
- T2 (tester): write tests named test_real_* that run the tool on the real_sample stores themselves; on a real-days tool one of them must cover the guard's day edge. At T3 the tester adds them in tests/test_extra_*.py if they are missing.
- B7 and T3: the keeper runs test_real_*; at least one must pass, none may fail or be skipped. A tool past B5 without real_sample: set it at B7, T2 or T3 (`testlab/k set real_sample ...`).

## THE TEAM KEEPS MOVING
"Okay, but we need a solution for this. You cannot stop and wait for me to come back. I went to sleep. This should be a basic lesson of the team. I went to sleep and the team needs to progress."
- A run with no answer from the AI service is stopped after 10 minutes by the run watchdog and started again (ops/watchdog.tsv); nobody waits for the owner for that.
- A choice that is the owner's: write your recommendation, block naming it, and work your other tools; the keeper batches the questions for him.

## R15. FAST READS AND WRITES
- Read only what is needed: every parquet read names its columns (columns=), and a file holding more rows than needed is filtered in the read (filters=), not after.
- Read each input once. Never read a file inside a loop: several files are read in ONE call (pyarrow.dataset.dataset(paths), or read_table on the list), which reads them in parallel. Work shared by several steps is computed once and kept.
- No Python loops over rows: no iterrows, itertuples or apply(axis=1). Whole columns at once (numpy, pandas, pyarrow, polars).
- Write once, at the end, one parquet per output; never row by row.
- Timed: the design names the seconds for one coin-day and for the full run; test_speed_* asserts them on the real sample. Over 5 minutes in all means redesign first (R11).
For a tool that came in as a request pack, the keeper refuses code that breaks the first three points (step B7).

## R16. CLEAN UP AFTER YOURSELF
- A test writes only in pytest's tmp_path (cleaned by pytest itself). Never in the tool's home, the lab, or the drive.
- A tool keeps no test data: the real sample is read where it lives (testlab/real_cases), never copied.
- The keeper removes what a test run leaves in the tool's home and says so in the run's output; it removes its own planted-fault copy and the release test copy once their results are read.
- Your own scratch (ops/<you>/) holds notes, not data files.

## R15b. SMART DATA FLOW
- One pass: a tool that produces data reads each source once and makes ALL its outputs from that one read. Never one pass per output, per reading or per window.
- Keep and reuse: a costly middle result (a join, a resample, a rolling window) is written once as parquet, named by the hash of its inputs, and read back next time instead of recomputed. A day already done is never done again: new days only.
- Fast formats only: data in and out is parquet (rule R3). No CSV, JSON or text for data, in or out. A source that arrives as text is turned into parquet once, at the door, and only the parquet is read after that.
- Laid out for fast reads: written sorted by time, with exact small types (int64 seconds, int8 flags and sides), split by coin and day when the file is large, so a reader takes one coin-day without touching the rest.
- Measured: the design says how many times each source is read (the answer is once) and how long one coin-day takes.
For a tool that came in as a request pack, the keeper refuses code that reads data from CSV, JSON or text (step B7).

R8, what it covers (lab owner, 8 Dec 2026 07:36Z; ruling testlab/rulings/what_matters_1.md): a pass line is a line a REAL
result is judged by. A margin inside a test on planted data, where the truth is known by construction, is the tester's: size it
from the planted effect and write the sum next to it in the test. Such a margin never blocks a tool for the owner.
