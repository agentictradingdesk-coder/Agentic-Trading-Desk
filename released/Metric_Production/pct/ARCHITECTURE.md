# ARCHITECTURE: pct, final edition (V1.2 onward) (LAYERS design agent, 31 Oct 2026; status: DRAFT 2 (items answered))

HOME COPY (LAYERS implementer, 31 Oct 2026): this file is team/LAYERS/notes/final_v1/ARCH_pct.md 0b0510608e1ddc3d, copied in as the home's
ARCHITECTURE.md at the first final-version landing (the V1.1 text is .twins/ARCHITECTURE.md.pre_LAYERS_20261031T103630Z). Each row of
section 17 says LANDED (in this dev home, tested, not yet released: LAYERS releases by RULINGS_V1 17) or PLANNED. P1 as landed: test_pct_day_v3.py
sits beside its subject (tree/team/LAYERS/scripts/pct_v2/, an exact copy: its paths are its own folder), not in tests/ as section 9 says; the
split tests run on v3 through tests/test_pct_split_v3.py, which uses the vendored test_pct_v2_split.py unchanged (no copy patched). After REVIEW_CODE_pct_V1_2 (62cfab3c159f742f): one version
source (item 1: register's release_of copied as it is, RELN=PCT; pct.sh types no version) and run folders _<stamp>_<pid> made by a
plain mkdir (item 2); tests/test_pct_entry_v1.py.

Sources (read 31 Oct 2026 08:1x to 08:5xZ; rule book WORKING_SESSION_V16 bb77a77f): [A] notes/final_v1/ASSESS_pct.md ebff6b553791d939 (its sources:
[J58] receipts/q_20264958, [ST] runner status files, [R] receipts, [IX30] index mtimes of lab_days/day=20261030, [L30] build LOG); [H] team/LAYERS/
homes/pct (pct.sh 9c91915ae7aae450, bin/stage_one.sh f95d3c82c77ad170, pct_day_v3.py 297c5b9be6d6d736, pct_day_v2.py e2816a4a6a503936, pct_maker_v2.py
1b6e4d78ee0f7641, band_maker.py f4baec4be1bf0d18, lab3/tb.py 3de643cd3349defa, settings 770780798e11f9cd, docs, VENDOR.tsv, PATCHES_V1.json);
[DEV] team/LAYERS/scripts/pct_v2/test_pct_day_v3.py 923c12c56363a8c2; [JT] team/LAYERS/jobs/daily_v1/20261030/20261651 (stage), 20261652 (write);
[F] notes/build_day_v1/20261030/jobs/daily_filer.20261650.job.sh; [M] this design's reads (lab_days/day=20261030 PCT/index.json: 1,161 inputs whose
index files hold 17.7 MB); [RB] tools/runner_native.sh 462a559cc67a86e0; [K] home kit V1.2; [PF] PLAN_FINAL_V1.md ec3b06d01e6ea82b; [PSF]
PLAN_SMALL_FILES_V1.md; [T] ARCHITECTURE_TEMPLATE_V1.md 87a291abad6aca53; [BR] the design brief. Skills: engineering:architecture, engineering:system-design.
Draft 2: [RV] REVIEW_pct_A.md, _B.md, REVIEW_CALENDAR_B.md, RULINGS_V1.md 0aac715dca6ada3b; [JW] the write job 20261652 6cdd3ca5ea4aff59 (as [RV B]
cites it); every item answered in ANSWER_pct.md. Memory gauge (31 Oct 10:3xZ): [RV2] REVIEW2_pct_B.md 40c32065dd4c939c and REVIEW2_x1_chains_B.md
c0e561fe54bd18dc; the shared helper of ARCH_x1_chains 6.9; [J47] team/LAYERS/receipts/q_20264947/run.log 07ee771d5e9cf065 line 1696; answered in
ANSWER2_pct.md.

## 1. Identity
| field | value |
|---|---|
| tool | pct (volat_release/Metric_Production/pct) |
| version | V1.1 now (PCT_V1_1, current since 31 Oct 03:18Z [BR]); final = the edition after rows P1 to P11 of section 17 |
| area, owner seat | Metric_Production; LAYERS |
| reviewers | 2 agents named by LAYERS (REVIEW_pct_<reviewer>.md, PF step 4) |
| status | DRAFT 2 (items answered: ANSWER_pct.md); in force RELEASE_PCT_V1_1.json bd7ae7c0a3f671e4 (RUN_PROOF.md) |
| asked by | (architecture, Serena refactor, every tool as fast as possible) [PF], [BR] |
| related | filed by daily_chain's filer into Q_V4: the stage after BASE of D, the write after the six ruled X1 parts, then the lab tool [F lines 23, 31-33] |

## 2. Purpose and scope
### 2.1 The question it answers / 2.2 What it does NOT do
For every reading of a built day, where its value sits among the same reading's values of the last 14 and 30 days (tables PCT24 and PCTX of
part PCT), and the band of every value (parts BAND.BASE.<G>, BAND.X1.<G>) [H SCOPE.md]. Not: the readings (layer0, x1_chains), the % rules
(copied tables), the LAB sweep (lab), filing the night's jobs (daily_chain).
### 2.3 Users and how they use it
The night (two jobs: `check` then `run D stage`, `check` then `run D write` [JT]); the lab tool reads PCT of D; seats read BAND through lab3.
### 2.4 Done means
From the install, a proof day rebuilt into a test root equals the version in force file by file (same_parts: every data file SAME) with
ISOLATION OK [H SCOPE.md]; the write under 170 s (251 s on 30 Oct [A 3]).

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | stage PCT24 rows of the named B groups (BGROUPS, 32, Y3 out) of D into PCT_STAGE/<D>, one file a group, tmp then rename | split S1 to S4, P5 [DEV] |
| F2 | write PCT and every BAND of D only when the six ruled X1 parts and 32 stage files are there (else NOT READY, rc 4) | pct.sh lines 133-135 |
| F3 | a built part is never written again; a stale stage input is refused (sha16 of each input index) | S5, stage_read |
| F4 | BAND parts made by workers equal the serial ones byte for byte | B1 (new) |
| F5 | every path and knob from the settings | path scan, check |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | stage 285 s, write 251 s (30 Oct [A 3]); write about 165 s with P2, PCT part after P5 and P6 | the job logs ("DAY D x s"), [ST] |
| N2 | memory | stage MEM_MB 24000 declared (6 group peaks 16,793 MB [RV B 4]), each group under MEM_MB 16000; write 2,502 MB in one process [A 4.1]; with P2 BAND_PAR is the measured largest of 1, 3, 6 whose tree PEAK stays under 70 percent of MEM_MB (11,200 MB) and leaves SPARE_MB 12,000 of the Mac's available (vm_stat through the shared helper bin/mem_avail_v1.py, 6.6) | PEAK_MB, least available (the helper's watch) |
| N3 | disk | 120 MB declared each job [JT]; PCT 32.3 MB, 45 BAND parts (44 with Y3 out) | index sizes |
| N4 | cores | stage PAR 6 (CORES 6 declared); write 1 now, BAND_PAR 6 with P2 (the runner reads MEM_MB, not CORES [RB]) | time -l |
| N5 | same output | same_parts SAME on the proof day | 12.2 |
### 3.3 Constraints
As ARCH_price 3.3 (64 GB, heavy above 4,096 MB, 14 heavy slots [RB]); the analyst venv python 3.11 with numpy, polars, pyarrow (pct.sh line 84;
polars is imported by lab3/asof.py and levels_bin_v1, v2); days 20260720 to the day before today (pct.sh day_ok).
### 3.4 Owner laws that apply
As ARCH_price 3.4 (the rule book by section, else the owner's words as relayed: RULINGS_V1 10), and "no saved copy of values" (pct_maker_v2 line
144, LAB1 11:00:49Z citing the owner).

## 4. Context
```
 LAB_DAYS BASE.<G>, X1.<G> of D-30..D --> [ pct stage ] --> PCT_STAGE/<D>/PCT24.<G>.arrow --+
 six ruled X1 parts of D (x1_chains) ------------------------------------------------------+--> [ pct write ] --> PCT, BAND.* of D --> lab, readers
```
| neighbour | direction | contract | owner |
|---|---|---|---|
| layer0, x1_chains | in | parts with index.json; the write checks every input index sha16 (stale refused) | LAYERS |
| daily_chain filer | in | the stage job after BASE, the write job after the six ruled parts (wait_path_v1) [F] | LAYERS |
| lab | out | PCT of D (index.json) | LAYERS |

## 5. Data
### 5.1 Inputs
| input | key | path | format | size (30 Oct) | checked before start | rebuild if missing |
|---|---|---|---|---|---|---|
| BASE.<G>, X1.<G> of D-30..D | LAB_DAYS | day=<D>/<part>/ | lab3 | PCT names 1,161 inputs (1,023 BASE, 138 X1) [A 1] | day folder exists; each input index sha16 | layer0, x1_chains |
| the stage of D | PCT_STAGE | <D>/PCT24.<G>.arrow | Arrow IPC | 32 files | all 32 present (line 134) | `run D stage` |
| % rules, B rules | (in tree/) | team/LAB/code/lab, testbed/value_audit | tsv, py | copies | sha16 (VENDOR.tsv) | vendor again |
### 5.2 Outputs
| output | where | format | who reads |
|---|---|---|---|
| PCT24.<G>.arrow (stage) | PCT_STAGE/<D> | Arrow IPC (a named exception: a stage file, read only by the write) | the write |
| part PCT (PCT24 129,324 rows x 30 columns, PCTX 7,830 rows) | LAB_DAYS/day=<D> | lab3 TABLE (tb) | lab, readers |
| BAND.X1.<G> (6), BAND.BASE.<G> (38 with Y3 out) | LAB_DAYS/day=<D> | lab3 BAND (int8 p, NO_BAND -128) | readers (lab3.tb.read_band) |
| run folder (INPUTS, RESULT, stage_<G>.log, write.log, ISOLATION.log), PCT_LEDGER_V1.tsv | OUT | text | monitoring |
### 5.3 Time / 5.4 Empty values
PCT24 reads BASE.<G> of D-30..D in date order (pct24_range); PCTX takes values from D-W..D-1 and only the keys of D (pct_maker T4); nothing
after D is read. Empty: a part with no % rule is NOT_BUILT (named); a cell with no band is NO_BAND (-128); a missing input is PARTIAL (rc 3).

## 6. Design
### 6.1 Layers (final edition)
| layer | holds | input | output | contract (test) |
|---|---|---|---|---|
| L1 settings | home_lib.sh (P11), keys of 10 | settings | values | unknown key refused |
| L2 readers | lab3.days (purpose build), parts.part_of, stage_read (sha16 of each staged input) | LAB_DAYS, PCT_STAGE | values as stored | read only; StageStale refused |
| L3 compute | pct24_range (EDGE1's summarize_fast, rows_for), pct_rows (rows_for_x1), Bands.p_window (lab3 bands) | readers' values | rows, bands | imported rules, never re-made (band_maker docstring) |
| L4 writers | stage files (tmp + rename); lab3.tb PCT; band_maker.make_band_day per part, one lock a (day, part) [tb.py _commit] | L3 | parts | written once; aside on rebuild |
| L5 entry | pct.sh check, units, run, same, submit; bin/stage_one.sh | arguments | runs, exit 0, 2, 3, 4 | refuses before output |
### 6.2 Components
```
pct.sh run D stage : xargs -P PAR stage_one.sh <G> -> guard_rss_v2 MEM_MB -> pct_day_v3 --stage --group=G -> PCT_STAGE/D/PCT24.G.arrow
pct.sh run D write : guard_rss_v2 MEM_MB -> code/pct_day_v4 --stage --expect=... --band-par=BAND_PAR
                       stage_read -> make_pct_day -> lab3.tb part PCT
                       BAND_PAR spawned workers: band_maker.make_band_day(D, part) -> BAND.X1.<G>, BAND.BASE.<G>   (P2)
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs |
|---|---|---|---|
| PCT24 row: the 24-band cuts of a B name, owner, window (14, 30), side | EDGE1 levels_bin_v4.rows_for via pct_maker_v2.pct24_rows | value cuts | BASE.<G> of D-30..D |
| PCTX row: the same for an X1 name | levels_x1_v1.rows_for_x1 via pct_maker_v2.pct_rows | value cuts | X1.<G> of the window |
| band p of a cell | lab3/bands.py Bands.p_window via band_maker | -24..24, NO_BAND -128 | the cell, PCT of D |
### 6.4 Processes, threads and limits
Stage: PAR group processes, each under a guard (kill at MEM_MB, rc 137); write: one process, with P2 BAND_PAR spawned workers under the same
guard (the guard walks the whole tree [guard_rss_v2 lines 9-22]), started after v4 frees the staged rows; OMP and POLARS threads 1 (pct.sh line
47); hangs end by the job watchdog. The write is idempotent: a PCT that holds every wanted group and each built BAND part SKIP, the missing parts
are written (pct_day_v3 make_day lines 98-118), so a refile repairs a half-written night.
### 6.5 Errors, refusals and exit codes
| situation | does | exit | logged |
|---|---|---|---|
| bad day, no day folder, unknown mode | refuses before output | 2 | stderr |
| a stage group fails; the write fails; a BAND worker fails (after the others end) | stops, keeps what was written, names it | 3 | RESULT.txt, ledger |
| X1 parts or stage files missing at the write | NOT READY, names them | 4 | RESULT.txt |
### 6.6 Speed and memory design
Today the write makes 45 BAND parts one after another (118 s); each part reads PCT again: tb.read_table hashes the 1,161 input index files
(17.7 MB [M]), decompresses the table and turns 129,324 rows into Python dicts (band_maker TableRows) [A 2.2]. P2 runs the parts in
BAND_PAR workers (118 to about 30 s [A 4.1]); P4 makes each worker read the table once. The stage is bound by group D1 (282 of 283 s; the
32 groups sum to 1,492 s, so PAR 6 gives at best 249 s [A 3]): P7 splits D1 and D4 by names. P5 profiles the PCT part (131 s) before any change.
Memory (RULINGS_V1 9): spawned workers share no pages, so a parent and 6 workers at today's 2,502 MB would be 17,514 MB, over the guard's 16,000
kill [RV B 1]: P2's measure job writes the proof day at BAND_PAR 1, 3 and 6 and the edition takes the largest that fits N2. One night budget with
x1_chains: its a admission leaves SPARE_MB of the Mac's available memory, which counts the stage's use only because that gauge falls as memory is
used [RV2]: vm_stat's free + inactive + speculative + purgeable pages x the page size, read by the one shared helper bin/mem_avail_v1.py
(team/LAYERS/tools/home_tools_v1, vendored here and into x1_chains; ARCH_x1_chains 6.9), never the runner's memory_pressure figure, which stayed
at 51,773 MB while the Mac's available fell to 23,950 MB on 31 Oct [J47 line 1696]. pct's own readings use the same helper: the write job and
P2's measure job run `bin/mem_avail_v1.py watch 1 <the write's pid>` beside the write (one vm_stat a second); its MEM_LEAST_MB line is the
receipt's least available (N2, 12, 14.1); a NONE reading is named, never filled.
### 6.7 Same output every time / 6.8 Extension
Each part's bytes come from the same function on the same inputs whatever the worker; the log lists parts in v3's order; built_utc is the
only index field a re-run changes. A new B group is a row of the groups table (P9) and of the B rules; nothing else changes.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments | writes | exit |
|---|---|---|---|---|
| check | settings, fingerprints, path scan, python | settings | nothing | 0 / 3 |
| units | kit, split, v3 and v4 tests, same_parts selftest | settings | OUT/pct_units_<stamp> | 0 / 3 |
| run | stage, write or both of D (the write idempotent: built parts SKIP, missing ones written) | settings, D, [stage, write, both] | PCT_STAGE, LAB_DAYS, run folder | 0 / 2 / 3 / 4 |
| same | PCT and BAND.* of D against a reference root | settings, D, reference | BASELINE.tsv | 0 / 3 |
| submit | the run as a runner job | settings, claim, D | QUEUE/IN job | 0 / 2 |
### 7.2 Files other tools read / 7.3 TOOL.json
PCT and BAND through lab3 (tb.read_table, read_band); the stage files only by the write. TOOL.json: none yet (P11 adds the H23 set).

## 8. Implementation
### 8.1 Runtime / 8.2 Code rules
The analyst venv's python 3.11 (versions in each run's INPUTS.txt, pct.sh line 84); -B; spawn start method for workers (the macOS default);
new code in code/ (pct_day_v4, its tests): ours to refactor [PF]; copies exact but the four path patches of PATCHES_V1.json.
### 8.3 Shared code and copies (VENDOR.tsv 66 rows: 63 exact, 3 patched [A 1])
| copy | source (owner) | role | patched |
|---|---|---|---|
| team/LAYERS/scripts/pct_v2: pct_day_v2, v3, pct_maker_v2, test_pct_v2_split | LAYERS | stage and write; v2 kept as v3's test input | no |
| team/PCTMAKER/code: band_maker, pct_inputs (+ v1 makers and tests for the split tests) | EDGE2 | BAND maker, inputs | no |
| team/LAB3/code/lab3 (bands, reader patched; tb, write, days) | LAB1 | reader, writer, bands | 2 path lines |
| testbed/value_audit/code/prod_FIFTHS_v11.py | layer-0 home (LAYERS) | B rules | ROOTS from the settings |
| team/BED/seats/EDGE1/proposals/pct, pctx (levels_bin_v1 to v4, levels_x1_v1, pct_read_v2) | EDGE1 | % rules | no |
| team/BED/seats/TREE/.../guard_rss_v2.py | TREE | RSS guard | no |
| team/LAYERS/tools/home_tools_v1: mem_avail_v1.py, test_mem_avail_v1.py | LAYERS (one source, shared with x1_chains) | the Mac's available memory (6.6) | no |

## 9. Where everything is placed
As now [H] plus code/pct_day_v4.py, tests/test_pct_day_v4.py, tree/team/LAYERS/scripts/pct_v2/test_pct_day_v3.py (vendored from [DEV], beside its subject), tests/test_pct_split_v3.py, tests/test_pct_entry_v1.py, tables/PCT_GROUPS_V1.tsv (P9),
bin/home_lib.sh and the one compare tool (P11), bin/mem_avail_v1.py and tests/test_mem_avail_v1.py (P2, 6.6). Outside: PCT_STAGE, LAB_DAYS (writes), OUT, TMP (section 10); the night's jobs in Q_V4 [JT].

## 10. Settings (KEY=VALUE as text; unknown keys refused)
| key | meaning | Mac value | status |
|---|---|---|---|
| PYTHON | python with numpy, polars, pyarrow | ${HOME_DIR}/dev/venvs/analyst/bin/python3 (the venv: the owner's exception [PSF]) | kept |
| LAB_DAYS, PCT_STAGE | lab days; the stage | ${HOME_DIR}/volat_store/lab_days; ${HOME_DIR}/volat_store/pct_stage_LAYERS_y26 | kept |
| OUT, TMP | run folders; TMPDIR | ${DATA_DRIVE}/judge_scratch/work_LAYERS/pct_runs; .../tmp_pct | kept |
| FORBID, READ_ROOTS | isolation roots; extra read roots | the two dev trees and GitHub; empty | kept |
| PAR, MEM_MB | stage groups at once; guard cap a process | 6; 16000 | kept |
| BAND_PAR | BAND workers in the write, 1 to 9 (1 = v3's loop) | the measured value (P2: the largest of 1, 3, 6 that fits N2) | NEW (P2) |
| FIRST_DAY | the first day `run` takes (pct.sh day_ok, now a constant) | 20260720 | NEW (P11) |
| PCT24_ROOT, PCTX_ROOT, LAB3_ROOT | stores the copied lab3 names (patched defaults) | ${HOME_DIR}/volat_store/pct24_y52v3, pctx_v1, lab_v3 | kept |
| QUEUE, MAX_JOB_MIN | `submit` lane; longest declared job | runner Q_V4; 60 | kept |
| QUIET | the quiet window | 2330-0015 | REMOVED (P3) |
| L0B_ROOT | volat_l0b for prod_FIFTHS_v11's ROOTS | ${DATA_DRIVE}/volat_l0b | REMOVED (P3): read by nothing on the night's path [BR] |

## 11. Running it on the Mac
The night's jobs [JT]: stage `# MEM_MB: 24000`, `# CORES: 6`; write `# MEM_MB: 16000` (P2's measured peak + 20 percent if higher, V16 0.7),
`# CORES: 1` (BAND_PAR with P2, in daily_chain's job template); both declared 10 minutes, Q_V4, check first. With P2 the write job's skip test
("PCT of D is there" [JW line 11]) goes: it always runs `pct.sh run D write` (idempotent), and a half-written step is refiled once by the
supervisor (RULINGS_V1 7, a row in ARCH_daily_chain), in P2's landing. Live services: N/A.

## 12. Tests (units: planted roots under TMPDIR, seconds)
| layer | test | planted data | checks | planted bug it must catch |
|---|---|---|---|---|
| L2 to L4 | test_pct_v2_split.py, run on v3 and v4 (P1) | a split and a plain root (C13, Z9) | S1 to S7 [H] | the split read undone (its own plants) |
| L5 | test_pct_day_v3.py [DEV] | a planted prod_FIFTHS_v11 (A1, Y3, Z1) | P1 to P7 | a group not named staged |
| L4 | test_pct_day_v4.py (new) | the split root with 3 BASE.<G> and 2 X1 parts | B1 BAND_PAR 1, 2, 3 byte-equal to v3; B2 a failing part and a worker killed at a planted cap: the others written, rc 3, named; B3 BAND_PAR 0, 10, x refused; B4 v4 = v3's lines in order plus only the new ones; B5 a day holding PCT and some BAND parts: a second write writes only the missing ones | a worker writing another part; a failure ignored; workers not started; a refile that writes nothing |
| guard | same_parts --selftest | planted parts | its checks | an index input not followed |
| guard | test_mem_avail_v1.py (vendored; ARCH_x1_chains 12) | planted vm_stat texts (layer 0's own; 4 KiB pages; no page size; no inactive, no purgeable; 1,000 MB taken) | M1 to M5: 5,625 MB; 1,406; None; None, 5,468; falls by 1,000 | purgeable left out; a page size assumed; a flat gauge (M5 FAILS) |

Proof of meaning: S1 (PCT24 rows = the year builder's oracle). Real proof: a shadow root of the proof day (V1.1's method, J20264652: 423 days
linked; the newest BUILT day with its inputs, RULINGS_V1 5), `run D write` from the new install and from the version in force, then a compare
between them, SAME as RULINGS_V1 4 (every byte of every part but built_utc; same_parts_v1 counts only with zero code_sha16 INFO rows until the
one compare tool lands). P2's measure job records the tree's PEAK_MB at BAND_PAR 1, 3 and 6 and the least available (the helper's watch, 6.6). Guards: path scan, isolation in every worker (the kit tests a spawned child [K]), Serena references (one call
[PF]), home_v1.py check. Performance: the write log's per-step seconds and time -l.

## 13. Release and install
The seven steps as ARCH_price 13 (release PCT_V1_<n>; a runner job from the install: check, units, the proof; current; records; the owner commits).
Nights from REVIEW_CALENDAR_B (RULINGS_V1 8; N0 is Sun 1 Nov):
| night | edition = rows | receipt of the night (step S5) |
|---|---|---|
| any day | V1.1.1 = P1 (units only: the night's jobs run check and run, not units [JT]); P5 (a profile job) | units from the install |
| N4 Thu 5 Nov | V1.2 = P3 (QUIET and L0B_ROOT out) | stage and write outputs SAME |
| N9 Tue 10 Nov | V1.3 = P2 (memory fitted first), with daily_chain V1.4's refile rules and the write job's CORES and skip lines | write s, BAND_PAR, PEAK_MB, least available, the live line |
| N11 Thu 12 Nov | V1.4 = P7 (after x1_chains X1 on N6 and P2) | stage under 250 s, least available |
| from N14 | P4 (after EDGE2's release), P6 (after P5), P8 (after TREE's), P9, P10, P11, one a night as SAME-proof rows | each row's receipt |

Rollback: current back to the previous edition (V1.3 back to V1.2 is the serial write), then refile.

## 14. Operations
### 14.1 Watching it
Board lines "LAYERS DAILY PCT STAGE" and "WRITE" with rc [JT]; PCT_LEDGER_V1.tsv; each night read: stage seconds per group (stage_<G>.log
"STAGED G ... s"), the write's "DAY D x s", PCT built, BAND.X1 and BAND.BASE counts (pct.sh line 139), BAND_PAR, the tree's PEAK_MB, the least
available (the helper's MEM_LEAST_MB line, 6.6); the live line (REVIEW_layer0_B 2; LIVE HEALTH NOT MEASURED until LIVE4 names its file). A write over 200 s with P2 in force, a
PEAK_MB over 70 percent of MEM_MB, or a group over 300 s, is a line to LAYERS.
### 14.2 Failure modes
| failure | seen as | what happens | what to do |
|---|---|---|---|
| X1 parts or stage missing | NOT READY, rc 4 | nothing written | the filer waits; run again |
| a stale input | StageStale or STALE_INPUT, rc 3 | earlier days kept | rebuild the input, stage again |
| a worker over memory; a half-written night | KILLED_AT_CAP rc 137 or rc 3; PCT and some BAND parts there | built parts kept | rollback (current back), then the supervisor's refile: `run D write` writes the missing parts; a lower BAND_PAR is a new edition |
### 14.3 Runbook
`pct.sh run <S> <D> stage`, `run <S> <D> write`; a test root rebuild then `same <S> <D> <ref>`; rollback first (current back, current.prev kept), then refile.

## 15. Safety / 16. Documents
Nothing deleted; a rebuilt PCT moves the old aside (writer); volat_release by release steps only. Docs: README, SCOPE, ARCHITECTURE, CHANGELOG,
REQUIREMENTS, TOOL_CHECKLIST, producers/PCT, producers/BAND exist [H]; the H23 set (TOOL_CARD.md, TOOL.json, DATA_DICTIONARY.tsv) is missing.

## 17. Decisions (one row per change, biggest safe gain first)
| id | change (what; options) | why (ASSESS, review) | source, owner | gain s | risk | unit test | real proof | night |
|---|---|---|---|---|---|---|---|---|
| P1 | Units test the code the night runs: vendor test_pct_day_v3.py; the split tests run on pct_day_v3 (v4 later); pct_day_v2 kept as their reference | A 2.1 | LAYERS ([DEV] 923c12c56363a8c2) | 0 | none (units only) | P1 to P7, S1 to S7 on v3 | units from the install | LANDED (dev home, 31 Oct; unreleased; design night: any day) |
| P2 | BAND parts in a pool, memory fitted, refile-safe: code/pct_day_v4 = v3 + --band-par=N (the BAND parts in N spawned workers after the staged rows are freed; each part through band_maker unchanged; a failed part fails the run after the others end; N=1 is v3); BAND_PAR = the measured largest of 1, 3, 6 that fits N2; with it the write job always runs the idempotent write and declares CORES = BAND_PAR (daily_chain's template). Rejected: threads (the GIL); a second job | A 3, 4.1; [RV B 1, B 2, A 4]; [RV2] (the gauge) | LAYERS (pct; daily_chain's template) | about 88 on the critical path while the write is last (BAND 118 to about 30 [A 4.1]; write 251 to about 165) | low to medium: measured before N9 (6.6) | B1 to B5, test_mem_avail_v1 | the proof day: new and in-force write SAME (13 rules); the N9 receipt | PLANNED (design night: N9) |
| P3 | Dead keys out: QUIET (KEYS, quiet()) and L0B_ROOT (PCTT_L0B_ROOTS no longer exported: prod_FIFTHS_v11's patched ROOTS empty, so a read of the old root fails by name, "no l0b root") | A 2.9; [BR] verdict | LAYERS | 0 | low | check refuses both keys | the stage and the write of the proof day without them (both import the B rules [RV A 3]), SAME | PLANNED (design night: N4) |
| P4 | band_maker takes the table rows once (rows= argument) and writes the NO_BAND block at once for a metric with no row | A 2.2, 2.3, 4.2 | EDGE2 (band_maker.py f4baec4be1bf0d18), with LAB1 | part of P2's 30 (about 10 to 20, measure); less memory a worker | low | EDGE2's test_band_maker_v1 + B1 | SAME | PLANNED (design night: from N14, after EDGE2's release) |
| P5 | Profile the PCT part (131 s) with cProfile on the proof day's shadow root, one job | A 3, 4.3 | LAYERS | 0 (a measure) | none | none | the profile file | PLANNED (design night: any day) |
| P6 | Fix P5's top cost: Arrow end to end in pct_maker_v2 (stage_read, lean, _table) or PCTX by name | A 2.4, 4.3 | LAYERS | up to its share of 131 | medium (table bytes) | split S1 to S7 + a byte test of PCT24 | SAME | PLANNED (design night: from N14, after P5) |
| P7 | Stage: D1 and D4 split by names over 2 workers each | A 3, 4.5; [RV B 5] | LAYERS | about 33 on the stage (283 to about 250), on the critical path once X1 ends first | medium (3.4 to 3.8 GB a process: least available in the receipt) | stage rows of a split group = whole | stage files byte-equal on the proof day | PLANNED (design night: N11) |
| P8 | TREE's guard without a ps fork (ARCH_x1_chains 19) | A 3, 4.4 | TREE | about 1.7 cores in the stage | low to medium | TREE's | units, proof | PLANNED (design night: from N14, after TREE's release) |
| P9 | One definition of the groups: one small reader derives BGROUPS from prod_FIFTHS_v11 Rules().prods and the ruled groups from OFFICIAL_RULES_V1.tsv; tables/PCT_GROUPS_V1.tsv keeps only what the rules lack (heaviest-first order; the owner's drops: Y3, 30 Oct 21:16 Berlin); pct.sh first, the filer on a later night | A 2.6; [RV A 1] | LAYERS (daily_chain for the filer) | 0 | low | a unit fails when the table and the rules disagree | stage and write SAME | PLANNED (design night: from N14) |
| P10 | One copy each of fifths_rule_v2, pct_read_v2, OFFICIAL_RULES_V1.tsv, the lab README; PCTMAKER v1 files marked test input | A 2.7 | LAYERS (VENDOR_PLAN) | 0 | low to medium (import order) | all units | SAME | PLANNED (design night: from N14) |
| P11 | Scaffolding: home_lib.sh; one compare tool (same_parts, LAYERS, RULINGS_V1 4's rule, plants: a changed byte, a changed code_sha16, a part only in the rebuilt root); VERSION from the RELEASE json; FIRST_DAY a key; main() with argparse in v4; the H23 docs; kit V1.2 only once STRATEGY allows the runner root (QUEUE) by name in its settings scan (kit V1.1 until then) | A 2.5, 2.8; [RV A 6] | LAYERS; STRATEGY (kit) | 0 | low to medium | home_lib and compare selftests | units, SAME | PLANNED (design night: from N14) |

## 18. Words used
| word | means |
|---|---|
| B group; ruled group | a BASE.<G> group with B rules (32, Y3 out); an X1 group with a % rule (BOOKX, COST, LIQX, POSX, RETX, VOLX) |
| stage; write | PCT24 rows of one group into PCT_STAGE; PCT and every BAND of D into lab days |
| proof day | 20261029 in a shadow root (V1.1's RUN_PROOF method) |

## 19. Risks, open questions, what to revisit
| item | kind | when | who |
|---|---|---|---|
| Q1 May the stage keep one summary per (B name, day) so each night summarizes only D (about 30 times less stage work [A 4.6]), given "no saved copy of values"? | question | before P7 | the owner |
| Q2 Are BAND parts of groups with no B rule (constant NO_BAND blocks) wanted, or may the write skip them (BUILT counts them: 134 parts [L30])? | question | with P4 | the owner |
| Q3 May the stage keep its Arrow IPC files (intermediate, read only by the write, each input sha-checked), or must it be written as lab3 TABLE parts in a stage root (V16 0.3: no second format) [RV A 2]? Default: as now | question | before P6 | LAB1 |
| The owner of prod_FIFTHS_v11 and the registers (8.3 says the layer-0 home) | revisit: one answer from ARCH_layer0's question 1, used in every design [RV A 3] | with layer0 | LAB1 |
| The write's cores at about 01:05Z beside the X1 b jobs and the live feed | risk: the N9 receipt (time -l, least available, the live line); rollback then a new edition with a lower BAND_PAR | after N9 | LAYERS |
| The kit's python check (python_env_v1) pins no polars, which pct imports | revisit with STRATEGY before P11 | P11 | STRATEGY |

## 20. Release checklist (each edition)
- [ ] sections filled, sources named; F1 to F5, N1 to N5 tested (jobs); plants of 12 caught; the proof day SAME from the dev home and the install
- [ ] seconds and PEAK_MB recorded; ISOLATION OK from the install; docs of 16; 2 reviews answered; RUN_PROOF, BASELINE, one RELEASE sha16
