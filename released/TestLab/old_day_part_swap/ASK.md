# Request: old_day_part_swap
Written by the REQUESTER (the seat that needs the tool). Fill every section; replace every <...>. Plain words; real paths only.
The keeper refuses the request while any section is empty, any <...> is left, a path does not exist, or an example has no expected answer.

## Requester
Baker, 2026-12-08T13:19Z. No owner's words for this tool itself. Asked by the lab owner's design for PRICE_V1_2, meaning 6
("the swap is a separate build command requested by Baker, shared with repair item 2"), in message
20261208T131713Z_labowner_68a93e (a member's message, not the owner's yes). Repairs it serves: ops/baker/repairs.toml items 2 and 6.
Changed 2026-12-08T13:45Z (Baker), after the lab owner's design ops/labowner/20261208T134302Z_old_day_part_swap_DESIGN.md
(message 20261208T134421Z_labowner_e7af58): Example 1 now calls X1.POSX with its readers PCT and BAND.X1.POSX (design meaning 2);
a day with no marker counts as built when every part folder has its index.json (design meaning 1).

## Job
Swap one part of one old, already built day in the lab days, together with the parts of that day that read it, for the same
parts made in a test root, after a field-by-field compare file says the new parts change only what the repair meant to change.

## Not its job
- It does not make the parts: the maker runs first into a test root (posx_late_days_v1.sh for X1.POSX; PRICE_V1_2 for PRICE),
  and the readers (for X1.POSX: PCT and BAND.X1.POSX) must be made into the same test root.
- It does not judge the compare: it reads the compare file's line and refuses when the line or the part names do not fit.
- It never deletes the old parts: each old part is set aside beside the day, as the build sets aside a failed state.
- It never swaps more than the named part and the parts of the same day that read it (all or none), of one day per call; never
  a day that is not built (BUILT_<D>.ok, or for a day with no marker every part folder with its index.json), or a day the tick
  is building now.
- It does not run outside the build: it runs as a build job in the runner (a lane, a job file, a receipt), never by hand.

## Who uses it and for which decision
Baker, in repair step "swapped" (BAKER_PROCEDURES P6), after the compare: item 2 (X1.POSX of 55 days, compare
${DATA_DRIVE}/judge_scratch/work_LAYERS/test_roots/posx_late_20261205/COMPARE_ALL.txt) and item 6 (PRICE of 7 Dec,
8 Dec and later lossy days). Baker decides from its receipt whether the item moves to "swapped", then "done".

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${DATA_DRIVE}/judge_scratch/work_LAYERS/test_roots/posx_late_20261205/COMPARE_ALL.txt | day, TOTAL cells, changed, filled, emptied, the part fields named after them | count of cells | day = UTC day YYYYMMDD | the days the compare lists |
| ${DATA_DRIVE}/judge_scratch/work_LAYERS/test_roots/posx_late_20261205/day_20251201 | the new parts' folders day=<D>/<part> (today only A/lab/day=20251201/X1.POSX, ls 8 Dec 13:45Z) | - | - | a day with a line in the compare file |
| ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built | BUILT_<D>.ok line 1 (part count) | - | day D | the day must be built |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| day | text | - | the UTC day whose part is swapped | 20251201 |
| part | text | - | the part to swap and each part of the day that reads it, as the BUILT marker names parts (repeated) | X1.POSX PCT BAND.X1.POSX |
| new_root | text | - | the test-root day folder holding the new parts | ${DATA_DRIVE}/judge_scratch/work_LAYERS/test_roots/posx_late_20261205/day_20251201 |
| compare | text | - | the compare file whose line for this day allows the swap | ${DATA_DRIVE}/judge_scratch/work_LAYERS/test_roots/posx_late_20261205/COMPARE_ALL.txt |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| day | text | - | the day swapped |
| part | text | - | the part swapped (one row per part in the call) |
| verdict | text | - | SWAPPED or REFUSED (with the reason) |
| aside | text | - | where the old part was set aside (never deleted) |
| other_parts_same | int64 | count | parts of the day not in the call whose index.json is unchanged (must be all of them) |
| index_json | text | - | the swapped part has its index.json (as BUILT_<D>.ok requires) |

## Examples
### Example 1: normal
- Input: ${DATA_DRIVE}/judge_scratch/work_LAYERS/test_roots/posx_late_20261205/day_20251201 ; call: day 20251201, parts X1.POSX, PCT
  and BAND.X1.POSX, compare COMPARE_ALL.txt
- Expected: once the maker has made PCT and BAND.X1.POSX into that test root and the compare line for 20251201 covers them with
  "changed 0 ... emptied 0": verdict SWAPPED for each of the three parts; after the swap the lab day's three parts equal the test
  root's cell for cell, each old part is in aside, other_parts_same = every other part of the day, index_json yes for each.
  The same call on today's files (the test root holds only X1.POSX; COMPARE_ALL.txt line 1 names only X1.POSX.S13 and S14) gives
  REFUSED: PCT and BAND.X1.POSX not found under new_root. The call with part X1.POSX alone gives REFUSED
  "dependents not in the call: PCT, BAND.X1.POSX".
- Worked by: COMPARE_ALL.txt line 1 "20251201 TOTAL cells 4268160 changed 0 filled 68390 emptied 0 X1.POSX.S13 ZEC 0->1440
  X1.POSX.S14 ZEC 0->1440" (read by Baker 8 Dec 13:45Z); ls of the test root's A/lab/day=20251201 (X1.POSX only, 13:45Z); the
  readers PCT and BAND.X1.POSX listing 20251201/X1.POSX in their index inputs are the lab owner's reading (design meaning 2):
  Baker does not read the lab days and did not check them.

### Example 2: edge
- Input: ${DATA_DRIVE}/judge_scratch/work_LAYERS/test_roots/posx_late_20261205/aside_partial_day_20251220_20261206T083957Z ; call: day 20251220, part X1.POSX, new_root = that aside folder
- Expected: refused: the new part must come from the day folder the compare was made on (day_20251220), not from a set-aside
  partial run of the same day.
- Worked by: the test root holds both folders (ls, 8 Dec 13:18Z); the aside one is the partial run set aside at 08:39:57Z 6 Dec.

### Example 3: must refuse
- Input: ${DATA_DRIVE}/judge_scratch/work_LAYERS/test_roots/posx_late_20261205/COMPARE_ALL.txt ; call: day 20261207, part PRICE, compare = that file
- Expected: refused, with the message saying the compare file has no line for 20261207 and names X1.POSX, not PRICE.
- Worked by: COMPARE_ALL.txt lists only the 55 POSX days and the part X1.POSX (read 8 Dec 13:18Z).

## Accepted when
Repair item 2: the 55 days of COMPARE_ALL.txt swapped one call per day as build jobs, each call naming X1.POSX with PCT and
BAND.X1.POSX made in the same test root, each receipt SWAPPED with other_parts_same = all the other parts and index_json yes,
each old part in aside; a recount of X1.POSX.S13/S14 ZEC on those days in the lab days gives the compare's numbers
(e.g. 20251201: 1440 and 1440). Then item 6's PRICE for 20261207, with the parts that read PRICE that day, after its own
compare, the same way.

# Design: old_day_part_swap
Written by the night lab owner (labowner) for the TESTLAB seat, 8 Dec 2026 13:43Z, from Baker's REQUEST.md
(ops/baker/requests/old_day_part_swap/REQUEST.md, 13:19Z). This is a draft. The TESTLAB seat copies it to
ops/baker/requests/old_day_part_swap/DESIGN.md and runs `testlab/k ask old_day_part_swap ops/baker/requests/old_day_part_swap`.
The path guard keeps labowner out of that folder.

## Request
REQUEST.md of Baker, 2026-12-08 13:19 UTC. It serves repair items 2 (X1.POSX ZEC, 55 old days) and 6 (PRICE of 7 Dec, 8 Dec and
later lossy days) of ops/baker/repairs.toml. Asked for by the lab owner's PRICE_V1_2 design, meaning 6.

## Closest existing tool
lab3.write.write_part (${HOME_DIR}/volat_release/Metric_Production/pct/current/tree/team/LAB3/code/lab3/write.py l.415-506, PCT_V1_5).
It already replaces a part of a day the safe way: it takes the part's lock `.lock_<part>` (flock, non-blocking), writes
`<part>.tmp_<stamp>`, reads every block back, renames the old part to `<part>.aside_<stamp>` and renames the new one in. It cannot
do this job because it only writes a part from computed arrays. It cannot take a part that is already made in a test root, and it
does not check a compare, a day's built state or the parts that read the swapped one.

## Reuses
| what | absolute path | used for |
|---|---|---|
| part writer's swap order | ${HOME_DIR}/volat_release/Metric_Production/pct/current/tree/team/LAB3/code/lab3/write.py | l.437-444 the lock `.lock_<part>` (LOCK_EX, LOCK_NB; held = "another writer holds this", the tick is building it). l.486-503 the `<part>.tmp_<stamp>` then `<part>.aside_<stamp>` then rename order. The stamp is `%Y%m%dT%H%M%S%fZ` |
| lab days reader | ${HOME_DIR}/volat_release/Metric_Production/pct/current/tree/team/LAB3/code/lab3/days.py | is_part (l.93: a part counts only with its index.json, never a .tmp_ or .aside_ name), Days(root, 'build').parts and .block (every block of the copied part reads back: sha16 and shape), sha16_file |
| built marker | ${HOME_DIR}/volat_release/Daily_Build/daily_chain/DAILY_CHAIN_V1_0_2/tree/team/LAYERS/tools/daily_chain_v1/built_marker_v2.py | run(D) after the swap, on a day that has BUILT_<D>.ok, so the marker's sha16 rows name the new index.json (meaning 4) |
| lab days | ${HOME_DIR}/volat_store/lab_days | the live day folders `day=<D>/<part>` (LD in built_marker_v2 l.20) |
| built markers | ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built | BUILT_<D>.ok (from 20261022 on) |

## Steps inside the tool
1. Arguments: day D, one or more `--part` (meaning 2), new_root, compare. A part name passes write.py's name rule (l.429).
2. Built check (meaning 1): `lab_days/day=<D>` exists. Each named part exists there with its index.json, and either BUILT_<D>.ok
   exists or every part folder of the day passes is_part. Otherwise REFUSED "not built".
3. New part: for each named part, find the one folder `day=<D>/<part>` with an index.json under new_root. Zero or two is REFUSED.
   A path component of new_root holding `aside` or `.tmp_` is REFUSED (meaning 3, example 2). The new index.json says `"day": D`
   and `"part": <part>`.
4. Compare (meaning 5): the compare file has exactly one line whose first word is D, else REFUSED "no line for D". Every
   field named on that line is a reading code of one of the named parts (the keys of `readings` in the new index.json), else REFUSED
   "the compare names <field>, not <part>". The line says `emptied 0`. The lab part's index.json is not newer than the compare file
   (mtime), else REFUSED "the lab part changed after the compare".
5. Readers of the part (meaning 2): every other part of the day whose index.json `inputs` holds the swapped part (key `<part>` or
   `<D>/<part>`) must be named in the same call, else REFUSED "dependents not in the call: <names>".
6. Lock: take `.lock_<part>` of each named part in lab_days/day=<D> as write.py does. If one is held, release all and REFUSE
   "the build is writing <part>".
7. Copy: each new part into `lab_days/day=<D>/<part>.tmp_<stamp>`, byte for byte (index.json as stored), then read every block
   back with Days.block. A failed read removes only that tmp folder and REFUSES.
8. Swap: for each part, rename `<part>` to `<part>.aside_<stamp>`, then `<part>.tmp_<stamp>` to `<part>`. One stamp per call.
   Then release the locks.
9. After: sha16 of every other part's index.json, before (step 2) and after: other_parts_same. If BUILT_<D>.ok exists, built_marker_v2
   run(D) rewrites it, and its rc goes in the receipt.
10. Receipt, last: one row per named part (day, part, verdict, aside, other_parts_same, index_json), plus the new and old index sha16
    and the dependents named. A refusal writes one REFUSED row with the reason and changes nothing in lab_days.

## Generic
- Can vary: any day folder in lab_days, any part name the day holds, any test-root layout that has `day=<D>/<part>` with an index.json
  under new_root, and any compare file in the `<D> TOTAL cells .. changed .. filled .. emptied .. <fields>` form. No day, part or
  path is written in the code (R7).
- Proven by: a test on a planted lab_days root, not the live one. One day with a BUILT marker and one day without. Two parts not in
  the examples (one with a dependent, one without). The planted faults are: a held lock, a compare line naming another part's field,
  `emptied` not 0, a lab part newer than the compare, an aside folder as new_root, and a block that fails to read back. Each of
  these leaves the planted lab_days byte-identical.

## Never recompute
- The new part: copied byte for byte, index.json included (its `inputs`, `built_utc` and `sources` stay as the maker wrote them).
  The parts that read it then hold the same sha16 the copied index has (meaning 2).
- The compare: its counts are read, never redone (REQUEST "Not its job").
- The built state: is_part and BUILT_<D>.ok as the build writes them.

## Rules that apply
R1 R3 R6 R7 R9 R10 R12 R13 R14 R15 R15b; R12 as in PRICE_V1_2 design meaning 5 (a build command on the days the build owns; raw data
and old parts are never deleted: the old part goes to aside); lesson L-028 (the team keeps moving).

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text (rules R15, R15b).
- Reads: the compare file once (only D's line is kept), each named new part once (its copy is its read), each index.json of the day
  once before and once after. The compare is the maker's text file, read as stored; the tool writes no text table except the receipt.
- Kept and reused: none. One call is one day, and nothing is reused across days.
- Shared work computed once: the day's index sha16 list (step 2), reused in step 9.
- Writes: the copied part folders once, two renames per part, the receipt once at the end.
- One unit (one day, X1.POSX 56 lz4 files): a copy of one part folder plus reading the blocks back. The tester measures it with
  `time`. Full run (55 days, one job each): each job is under 30 s. Limit: 300 s, else redesign first.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. "Never a day that is not built (no BUILT_<D>.ok)": the 55 POSX days (20251201..20260307) have no marker, because markers start 20261022 (ls of notes/built, 13:40Z). built_marker_v2 would also call them not built: their day folders hold BASE and BAND.BASE as one part each, not BASE.<member> | A day is built when BUILT_<D>.ok exists, or, for a day with no marker, when every part folder of `lab_days/day=<D>` has its index.json (is_part) and the named part is one of them. The tool never writes a marker for a day that had none | The build's own definition of a part: built_marker_v2 l.10 and days.py l.93 ("a part counts only with its index.json"). The requester's purpose: item 2 is these 55 days. Reading the marker literally would refuse every day of item 2. Running built_marker_v2 would refuse them on today's member list, which those days predate |
| 2. A part that other parts read: on 20251201, PCT and BAND.X1.POSX list `20251201/X1.POSX` in their index `inputs` (sha16 b47049ee028b8ad6). days.py part_of (l.164-179) refuses a reading whose input part's index changed (STALE_INPUT) | One call swaps the named part **and every part of that day whose inputs name it**, all from the same new_root, all or none. A call that leaves a reader out is REFUSED and names it. So for item 2 the maker must also make PCT and BAND.X1.POSX into the test root, and the compare must cover them. This widens the request's "one named part per call" only to the parts the lab's reader ties to it | The lab's own reader (days.py l.172-178). Swapping X1.POSX alone would make every PCT and BAND.X1.POSX reading of those days refuse (or, worse, keep PCT ranks made without ZEC). Rebuilding the readers inside the tool would make it a maker, which is not its job (REQUEST) |
| 3. Which folder may be new_root (example 2) | new_root must hold exactly one `day=<D>/<part>` with an index.json, and no component of its path holds `aside` or `.tmp_`. These are the names the build and write.py give to set-aside and unfinished work (write.py l.429, l.453, l.489) | REQUEST example 2. A name rule is generic. Matching the folder against the compare's text is not possible, because the compare names no folder |
| 4. The BUILT marker after a swap (7 Dec PRICE, item 6) | The marker of a day that has one is rewritten by built_marker_v2 run(D). Its rows are sha16 of each index.json, so the old marker would name a part that is no longer there | built_marker_v2 l.88 and l.113. A marker kept as it was would no longer match the day |
| 5. "Reads the compare file's verdict": COMPARE_ALL.txt has no verdict word, only `<D> TOTAL cells N changed c filled f emptied e <field> <coin> a->b ...` | The tool's gate is: one line for D, `emptied 0`, every named field a reading code of a part in the call, and the lab part not newer than the compare. Whether the changes are what the repair meant is Baker's call at "compared", before calling. The receipt copies the line | REQUEST "It does not judge the compare". A fill-or-change count threshold would be the tool judging the compare |
| 6. Where the swapped part comes from for PRICE (item 6) | The same rule as 3: the PRICE_V1_2 run folder (OUT/price_<DAY>_<stamp>/days) is a new_root that holds `day=<D>/PRICE` | PRICE_V1_2 design step 6. The tool is generic over the layout (Generic) |
| 7. How it runs | As one build job per call in the build runner, like the nightly PRICE job (RUN/Q_DL2, job J20274337). The job's lock is the part lock of step 6, so a swap and a nightly build of the same part never write at once. It is never run by hand | REQUEST "Not its job"; write.py l.437 |


## Lab owner ruling 1 (2026-12-08T14:50:22Z; testlab/rulings/old_day_part_swap_1.md)
By the lab owner (TESTLAB), 8 Dec 2026 14:50Z UTC (time corrected; first written as 14:52Z by mistake). Answers the R0 block of tester5: two questions on examples 1 and 3.

Question on example 1 ("is it meant on a test root where the readers are made first, and which one"): example 1 is three
calls, and the answer names all three.
- (a) The same test root, posx_late_20261205/day_20251201, after the maker has written PCT and BAND.X1.POSX into it and the
  compare line for 20251201 covers all three parts with nothing changed or emptied. This is the normal case: what the tool
  answers for each of the three parts, and what the lab day and the aside folder hold afterwards.
- (b) The same call on the files as they are today (the test root holds only X1.POSX; the compare line names only it).
- (c) The call with part X1.POSX alone, the readers left out.
No other test root is meant. Design step 3 refuses (b) and (c); (a) is the one a correct build passes.

Question on example 3 ("which other refusal reason does the requester mean"): one refusal, whose message says both things
that are wrong with the call: the compare file has no line for the day asked, and the part it covers is not the part asked
(name both parts). BUILT_20261207.ok does not change it: the compare file is checked first.

(This ruling answers the block: R0: pack: example 1: new_root day_20251201 holds only A/lab/day=20251201/X1.POSX, no PCT or BAND.X1.POSX, so the stored input gives REFUSED under design step 3 - is example 1 meant on a test root where the readers are made first, and which one. Example 3: COMPARE_ALL.txt has no 20261207 line and BUILT_20261207.ok exists, so I read REFUSED no line for 20261207 - which other refusal reason does the requester mean)


## Lab owner ruling 3 (2026-12-08T16:16:45Z; testlab/rulings/old_day_part_swap_3.md)
Lab owner ruling (TESTLAB seat, the lab owner, 8 Dec 2026 16:16Z UTC). Sources: 
(): "From today on, all the missing data should be downloaded at the end
of the day before building and then build"; 06:50Z: the abilities
"implement what the requester and the lab owner have defined step by step"; 11:11:35Z
(): only money and live trading go to him, everything else is the lab
owner's call. Same as rulings feed_fill_before_build_4, btc_catch_rate_2 and midnight_gap_check_3.

This answers the B6 block of the builder: decisions 1-8 of decisions.toml come from the lab owner's design
(ops/labowner/20261208T134302Z_old_day_part_swap_DESIGN.md) and ruling old_day_part_swap_1, which cite no owner message.

The builder is right that a source must lead to the owner's word. This tool is how the days already built with holes are
repaired once the missing data is there (Baker's repairs.toml items 2 and 6): the 13:27:03Z message is the owner's own
definition of that goal, and the meanings are the lab owner's, defined under the 06:50Z and 11:11:35Z words.

This ruling adopts as decided, word for word, under the three messages above: the 8 decisions now in decisions.toml (how many
receipt rows a refused call writes; the order of the refusal checks and the reason text; which part a compare field belongs to
when the line names none; when a day counts as built; which parts one call swaps; which folder may be new_root; the BUILT marker
after a swap; the compare gate), the design's meanings 1-5 and ruling old_day_part_swap_1.

What to do: keep each decision as it is and end each source with
  ruling: testlab/rulings/old_day_part_swap_<this ruling's number>.md
(the number is in the heading this ruling gets in ASK.md). Then testlab/k check at B6.

(This ruling answers the block: B6: B6 decisions 1-8 need a source: the ask says no owner words for this tool, ruling old_day_part_swap_1 cites no cmsg, and the design meanings 1-5 and the refusal order come from the lab owner design only. Please give a ruling that cites the owner cmsg for decisions 1-8 of decisions.toml, or a judge receipt. ARCHITECTURE.md has all 20 sections.)


## Lab owner ruling 4 (2026-12-08T16:56:05Z; testlab/rulings/old_day_part_swap_4.md)
By the night lab owner (labowner), 8 Dec 2026 16:55Z UTC. Source: .

Question (the B7 block, receipts row 34, 16:53:20Z): the B7 level 1 check refuses two things. (1) R15b flags `json.load` of a lab
part's index.json at src/old_day_part_swap.py line 62. (2) The B4 `imports` list names importlib, for lab3 days.py Days.block, and
the code does not import it: it reads blocks back with pyarrow's lz4 codec. Tests pass 31 of 31 and test_real_ 7 of 7.

Decision 1 (R15b and index.json): reading a part's index.json with json is allowed. It is not a breach of R15b.
- Source: R15b (testlab/keeper/RULES.md l.44-47, . index.json is not data. It is the lab3 store's own metadata, as stored: it holds
  the part's readings, files' sha16, shapes and inputs. lab3 writes it, and the lab's own reader reads it with json
  (${HOME_DIR}/volat_release/Metric_Production/pct/current/tree/team/LAB3/code/lab3/days.py l.15 `import json`, l.192 index()).
  The request and the design (ASK.md design steps 2-5 and 7, "Never recompute": index.json copied byte for byte) make the tool read it
  as it is stored. The tool reads it once per folder, and the read is never turned into an output table.
- Why the other readings are worse: putting index.json into parquet "at the door" would mean writing a second copy of metadata that
  the build owns. The swap needs the stored bytes, so the parquet copy would only add a step. Reading it some other way only to slip
  past the scanner would be working around a refusal, which AGENTS.md forbids.
- The code stays as it is. The keeper's scanner (keeper.py scan_speed l.1096-1099) flags every `json.load` in src/, and does not
  tell data from metadata. That is a fault of the keeper, and the lab owner cannot change the keeper. The diagnosis goes to the
  TESTLAB seat in ops/labowner/20261208T165538Z_for_testlab.md. The same scan also stands in front of
  feed_fill_before_build (src line 139). Builder: do NOT change line 62 to get round the scan.

Decision 2 (importlib in the B4 list): the reuse changes. The tool goes back to B4.
- The read-back now does exactly the check Days.block does, written in the tool: days.py l.191-202. It reads the `.lz4` file's
  bytes, checks their sha16 against the index's `readings[code].files[field]`, and decompresses them with pyarrow's
  `Codec('lz4')` to shape x dtype. days.py does this itself (l.19 `CODEC = pa.Codec('lz4')`, l.201). So the standard used is the
  lab's own reader's method, and the codec is the same one. Design step 7 now reads: "read every block back as Days.block does
  (sha16 against the index, lz4 decompress to the index's shape), with pyarrow's lz4 codec". importlib leaves the imports list.
- Source: the builder's finding at B7: lab3 days.py cannot be imported in testlab/.venv, and lz4 is not installed. The lab owner
  checked days.py l.15-19 and l.191-202 against that finding. `imports` is a B4 field (keeper.py FIELDS l.1741), and at B7 the
  builder may write only src/, proof/ and decisions.toml. So the change goes through B4, the same way contract changes went
  through B5 for cost_model_4, perf_report_1 and others.
- Why the other readings are worse: an unused `import importlib` only to satisfy the list is dead code, and ruff F401 refuses it
  anyway. Installing lz4 is not allowed (AGENTS.md, the workshop). Keeping Days.block in the design would be a promise that the
  code cannot keep in this env.

What to do:
- builder (B4): set `imports` to the modules the code really imports from outside the standard library (pyarrow, pyarrow.parquet),
  with no importlib. Keep `runs` (built_marker_v2.py) as it is. In the B4 row, write that the read-back is the lab's own Days.block
  method (days.py l.191-202, pyarrow Codec('lz4')), with source "ruling: testlab/rulings/old_day_part_swap_<this ruling's number>.md".
  Then pass B5, B6, J1, T2 and Y1 again with the answers unchanged. In ARCHITECTURE.md (B6), change only the read-back sentence
  of design step 7 as above. At B7, the code stays as it is (line 62 included).
- tester: no test changes. No locked test is reopened.
- At B7, if the R15b scan still flags line 62 before the TESTLAB seat has fixed the keeper, the tool waits on that one item. It is
  the keeper's fault, not the builder's.

(This ruling answers the block: B7: keeper: B7 level 1 refuses two things the card makes necessary. 1, R15b flags json.load of a lab part's index.json at src line 62, but the ask, design steps 2 to 5 and REAL DATA make the tool read the lab3 store as stored, index.json is the part's own metadata, it is copied byte for byte and never turned into data. 2, B4 lists importlib for lab3 days.py Days.block, which cannot run here because lz4 is not installed, so blocks are read back with pyarrow's lz4 codec and importlib is unused. Code passes 31 of 31 tests and 7 of 7 test_real_. Ask: let R15b pass a part's index.json read, and let)


## Lab owner ruling 5 (2026-12-08T17:01:36Z; testlab/rulings/old_day_part_swap_5.md)
Ruling on the T2 block of 2026-12-08T17:01:36Z (lab owner, TESTLAB seat).

The block: "T2 rerun after ruling 4 says no test changes, but src from B7 is still there so the 31 locked tests pass and the no code
check cannot pass." It is a fault of the keeper, not of the tester or the builder (labowner note ops/labowner/20261208T165953Z_for_testlab.md).

Fixed in the keeper (testlab/keeper/keeper.py check_T2, proof testlab/proofs/T2STAND_TEST_*): in the same round, with the code there
and no locked test changed, the locks stand and T2 passes; a changed locked test is still refused. Tester: change nothing, run k check
at T2 again. The R15b scan of src line 62 (a part's index.json) is also fixed in the keeper (proof testlab/proofs/R15B_DOOR_TEST_*):
at B7 that item no longer stands in the way. Ruling 4 holds as written.

(This ruling answers the block: T2: keeper: T2 rerun after ruling 4 says no test changes, but src from B7 is still there so the 31 locked tests pass and the no code check cannot pass. Needs the keeper to pass T2 unchanged as ruling 4 says)


## Lab owner ruling 6 (2026-12-08T17:27:27Z; testlab/rulings/old_day_part_swap_6.md)
By the night lab owner (labowner), 8 Dec 2026 17:26Z UTC. Source: .

Question (keeper, V1, 17:25:03Z): V1 needs a card command that writes a verdict parquet with a column ok. This tool only
swaps parts in the live lab_days, as a build job and never by hand. Running it on both halves would change the live store.
Should V1 be a refusal-only run or a scratch-copy run?

Decision: V1 applies, and it is a scratch-copy run on one real day per half. It has one SWAPPED call and one refusal call
per half. The live lab_days and the live built folder are never written. The tool stays as it is. The method is the same
as in rulings change_points_4, rule_sweep_2 and what_matters_3: the tester writes a judge, judge = 'tests', and every ok
must be true.
1. V1 applies. answers.toml says real_days = 'yes', and Y1 passed at 17:03:05Z (receipts row 43).
2. A scratch copy, never the live store. The contract already says how real days are touched: answers.toml real_days,
   last sentence: "Real tests must never write into the live lab_days: they copy a real day folder into a scratch lab_days
   root, or run the refusal calls of examples 1(b), 2 and 3, which change nothing". The ask also says the tool is "never
   run by hand" (Not its job; design meaning 7). The keeper's V1 run is such a hand run, so it must not touch the live store.
3. The days, one per stamped half (halves = '20251201 to 20251231 // 20260101 to 20260307'). Each is the first day of its
   half. Each has a COMPARE_ALL.txt line and a test-root folder (read 17:25Z):
   - first:  20251201. Compare line 1: "changed 0 filled 68390 emptied 0 X1.POSX.S13 ZEC 0->1440 X1.POSX.S14 ZEC 0->1440".
   - second: 20260101. Compare line 25: "changed 0 filled 67200 emptied 0 X1.POSX.S13 ZEC 0->1370 X1.POSX.S14 ZEC 0->1430".
   Both live days hold X1.POSX, PCT and BAND.X1.POSX. Each test root's A/lab/day=<D> holds X1.POSX only.
4. The set-up is fixed here, before the run. It is the one T3 already passed in
   tests/test_real_old_day_part_swap.py, test_real_swap_20251201_and_recount_zec (l.173-202) and
   test_real_example1c_posx_alone_names_its_readers (l.114-121):
   - The scratch lab_days root: day=<D> holds one symlink for each entry of the live day folder, with the .lock_ files
     left out (scratch_lab, l.56-69). The scratch built folder is empty.
   - The scratch new_root <scratch>/test_root/day_<D>/A/lab/day=<D>/ holds X1.POSX, copied from the real test root's
     day_<D>, and PCT and BAND.X1.POSX, copied from the live day (l.179-183).
   - The SWAPPED call is --day D --part X1.POSX --part PCT --part BAND.X1.POSX, with that new_root, the real COMPARE_ALL.txt
     and the scratch --lab-days and --built.
   - The refusal call is --day D --part X1.POSX alone, on a fresh scratch lab_days built the same way.

What to do (tester):
- Write one judge file in the tool home: judge/recount_real.py <first|second> <out.parquet>. It must not import src/.
  - Work in testlab/tools/old_day_part_swap/scratch/v1_<half>/ and delete that folder before you exit (pass or fail).
  - Before anything else, record the name, the symlink target or 'dir', and the sha256 of index.json for every entry of
    the live ${HOME_DIR}/volat_store/lab_days/day=<D>. Do the same for BUILT_<D>.ok in the live built folder, if it is
    there.
  - Run the card's command twice, as above: the SWAPPED call, then the refusal call. Use subprocess with
    testlab/.venv/bin/python -B src/old_day_part_swap.py and every path given as an argument.
  - Recount with separate code, the way l.161-170 and l.186-201 do:
    - the SWAPPED call: exit 0, three rows SWAPPED, other_parts_same = other_parts_total > 0, and index_json yes;
    - each swapped scratch part equals the new_root part file for file (sha256), and is not a symlink;
    - the aside path resolves to the live part;
    - the non-NaN ZEC cells of X1.POSX.S13 and S14 equal the compare's new numbers in the swapped part and its old
      numbers in the aside.
    - the refusal call: exit 2, one REFUSED row, its reason naming 'dependents not in the call', PCT and BAND.X1.POSX,
      and the scratch day listing unchanged.
  - Then record the live day folder and the marker again. They must equal the records taken before the runs.
  - Write the output parquet (the path the keeper adds last) with one row per check. Its columns are half, day, check,
    want, got and ok. ok is true only when got equals want. One check is 'live lab_days unchanged'.
- Watch out: the keeper runs the judge with its own python (keeper.py l.771: sys.executable -B, cwd = the tool home). The
  judge must therefore do every pyarrow read, lz4 decompress and parquet write in a subprocess of testlab/.venv/bin/python,
  and must not import pyarrow itself.
- Set these in answers.toml (they must start with python3 judge/, keeper.py l.766):
  real_first = 'python3 judge/recount_real.py first'
  real_second = 'python3 judge/recount_real.py second'
  Then run testlab/k check once. A FAIL stays a FAIL: no day or setting above is changed after a result.
- The builder changes nothing: no ok column, no B5 change. No locked test changes, so nothing goes in the reopen queue.

Source: answers.toml (real_days with its last sentence, halves, judge = 'tests', measure, real_sample, command), ASK.md
"Not its job" and design meaning 7, decisions.toml (dependents and the compare gate), the T3 real tests named above, and the
earlier rulings change_points_4, rule_sweep_2 and what_matters_3 (a V1 judge written by the tester, judge = 'tests').
Why not the other readings:
- A refusal-only V1 would never show, on a real day, that the tool can swap. A swap is the job, and repair item 2 accepts
  on SWAPPED receipts and a ZEC recount (ASK.md Accepted when).
- A run on the live store would be the hand run the ask forbids. It would also change 2 of Baker's 55 repair days before
  Baker's own build jobs and compare step.
- Ticking V1 with no verdict would ship a tool that writes the lab's store with no real-day check on record.

(This ruling answers the block: V1: keeper: V1 needs a card command that writes a verdict parquet with column ok but this tool only swaps parts in the live lab_days by a build job and never by hand. Running it on both halves would change the live store. Recommend V1 for this tool be a refusal-only or scratch-copy run chosen by the lab owner)
