# Request: hl_into_lab_days
Written by the REQUESTER (the seat that needs the tool). Fill every section; replace every <...>. Plain words; real paths only.
The keeper refuses the request while any section is empty, any <...> is left, a path does not exist, or an example has no expected answer.

## Requester
Baker, 2026-12-12T09:37Z. Asked by a decision of the lab owner ("the one format is the
one place, so HL goes into lab_days"), answering Baker's 20261212T093518Z_baker_31e523. A member's decision under Rule 1 (no seat
but the lab owner owns the store's layout), not the owner's yes.

## Job
After the nightly HL job of day D ends BUILT, copy that day's five HL parts (X1.HLFLOWX, X1.HLLIQX, X1.HLPOSM, X1.HLPOSX,
X1.HLPX) from the live store's live_hl/days/day=<D> into lab_days day=<D> as their own parts, each with its index.json and
rules_version, in the same layout as the 26 Oct write; and, called with a list of days, back-fill 27 Oct onward the same way.

## Not its job
- It does not build HL: it copies parts the nightly HL job (HL_LIVE_DAY_V4, hl.sh run) already built. For 25 and 26 Oct, which
  never had an HL run (LAY/notes/hl has no TRY or RESULT file before RESULT_20261027.tsv), it first files hl.sh run <D> as a build
  job in the runner, waits for its RESULT line BUILT, then copies; it never builds by hand.
- It never touches any other part of a lab day (BASE, X1 non-HL, PCT, BAND, LAB, PRICE): it writes only the five HL part
  folders, and refuses if a write would land anywhere else.
- It never overwrites an HL part already in lab_days (the 26 Oct write covers days up to 24 Oct): such a day is refused, not
  replaced. Replacing an existing part is old_day_part_swap's job.
- It never copies without first summing the bytes of the five parts and checking them against a cap and the drive's free-space
  floor (lesson L-495: a copy sums its bytes first and refuses over its cap or when the drive would fall under its floor).
- It does not change the BUILT_<D>.ok marker (131 parts) or the nightly build's steps; it is a step after the nightly HL.
- It does not run by hand: it runs as a build job in the runner (a lane, a job file, a receipt), filed by the tick after the HL
  step, or by the keeper for the back-fill.

## Who uses it and for which decision
The lab owner's readers (lab_days readers that need HL, message 20261212T093302Z_testlab_7a1933: HL parts stop in lab_days on
20261024) read HL from lab_days instead of live_hl. Baker reads each receipt in the morning duty to say whether day D's HL is in
lab_days (COPIED) or not (REFUSED, with why).

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/hl/RESULT_20261210.tsv (one per day, RESULT_<D>.tsv) | job, rc, time, verdict (last line) | - | time = UTC end of the HL job | a day whose last RESULT line says rc 0 BUILT |
| ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built/BUILT_20261210.ok (BUILT_<D>.ok) | line 1 (part count) | - | day D | the day must be built |
| ${HOME_DIR}/volat_store/live_hl/days/day=20261210 (day=<D>) | the five HL part folders and their files, byte sizes | bytes | day = UTC day YYYYMMDD | days with a BUILT RESULT line |
| ${HOME_DIR}/volat_store/lab_days | day=<D>/<part> folders (to check the five HL parts are absent before writing, and nothing else) | - | day = UTC day | 20261025 onward |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| day | text | - | the UTC day to copy (repeated for the back-fill) | 20261210 |
| cap_bytes | int64 | bytes | the most the five parts of one day may sum to; over it the day is refused | set by the tool's card from one day's measured size |
| floor_bytes | int64 | bytes | free space the drive holding lab_days must keep after the copy | set by the tool's card |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| day | text | - | the day |
| part | text | - | one row per HL part (X1.HLFLOWX, X1.HLLIQX, X1.HLPOSM, X1.HLPOSX, X1.HLPX) |
| verdict | text | - | COPIED or REFUSED (with the reason) |
| bytes | int64 | bytes | bytes of the part copied (summed before writing) |
| index_json | text | - | yes when the part in lab_days has its index.json with rules_version |
| codes | int64 | count | readings in the part (the five parts sum to 64: HLFLOWX 16, HLLIQX 15, HLPOSM 12, HLPOSX 14, HLPX 7) |
| other_parts_same | int64 | count | non-HL parts of the day whose index.json is unchanged by the call (must be all of them) |
| hl_job | text | - | the HL job whose RESULT line allowed the copy (e.g. J20274467) |

## Examples
### Example 1: normal
- Input: ${HOME_DIR}/volat_store/live_hl/days/day=20261210 ; call: day 20261210
- Expected: five rows, verdict COPIED, hl_job J20274467, index_json yes, codes 16, 15, 12, 14, 7 (sum 64), other_parts_same = every
  non-HL part of lab_days day=20261210 (131 parts per BUILT_20261210.ok), bytes summed and under cap_bytes.
- Worked by: RESULT_20261210.tsv line 1 "J20274467 rc 0 2026-12-11T12:51:06Z BUILT"; receipts/q_20274467/live.out line 2 "RUN
  20261210 PASS rc 0" (read by Baker 12 Dec 09:37Z); the 64 codes per part from LAY/notes/github_v1/INV_REGISTER_V1.md (section E,
  "HL: 64 readings"). Baker cannot read live_hl (outside read reach), so the byte sizes are not worked here: the tool's first run
  must print them and the card set cap_bytes from that measured day.

### Example 2: edge
- Input: ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/hl/RESULT_20261105.tsv ; call: day 20261105
  (inside the back-fill list 20261027 to 20261210)
- Expected: refused for that day only, with the message saying its last HL RESULT line is "rc 3 STOPPED" (J20262979), not BUILT;
  the other days of the back-fill go on. Exit 3 (source missing), writing nothing for that day; the tool files no re-run (lab owner ruling 1).
- Worked by: RESULT_20261105.tsv line 1 "J20262979 rc 3 2026-11-06T11:52:42Z STOPPED" and STOPPED_20261105.txt line 1 "RUN 20261105
  FAIL rc 1" (read by Baker 12 Dec 09:37Z). Whether live_hl holds 20261105 anyway Baker could not see.

### Example 3: must refuse
- Input: ${HOME_DIR}/volat_store/lab_days ; call: day 20261024
- Expected: refused, with the message saying lab_days day=20261024 already has HL parts (the 26 Oct write, write.py
  4b7329b4ffebfe0e) and this tool never overwrites a part.
- Worked by: INV_REGISTER_V1.md section E: "They are in lab_days up to 24 Oct, written 26 Oct by a different write.py
  (4b7329b4ffebfe0e)"; and the lab owner's message 20261212T093302Z_testlab_7a1933 (HL stops in lab_days on 20261024). Baker did not
  list lab_days (role: never list the lab days).

## Accepted when
For 20261210 (Example 1) the five HL parts are in lab_days with index.json and rules_version, in the layout of the 26 Oct write,
and a recount of each part's codes in lab_days equals live_hl's for that day; every other part of the day unchanged. Then the
back-fill: every day 20261027 to the newest built day whose RESULT line is BUILT gets COPIED; days whose RESULT is not BUILT
(e.g. 20261105) are REFUSED and named; 25 and 26 Oct get their hl.sh run as build jobs first, then COPIED. The nightly step then
copies each new day after its HL job ends BUILT, one receipt per day.

## Facts measured by the lab owner, 12 Dec 2026 09:4xZ (outside Baker's read reach)
- ${HOME_DIR}/volat_store/live_hl/days holds 47 day folders from day=20261024, including day=20261025 and day=20261026; day=20261105 is missing (its HL run stopped, rc 1): 5 Nov needs an HL re-run first; 25 and 26 Oct do NOT.
- Each live_hl day holds the same five parts as lab_days 20261024: X1.HLFLOWX, X1.HLLIQX, X1.HLPOSM, X1.HLPOSX, X1.HLPX. live_hl day=20261210 is 353 MB; lab_days day=20261024 HL parts are 89 + 79 + 0.8 + 0.95 + 40 MB = about 210 MB.
- So the back-fill is about 46 days x 0.2-0.35 GB = 9-16 GB onto the Mac disk (258 GB free): cap 0.5 GB a day, free floor 150 GB.

# Design: hl_into_lab_days
Written by the lab owner (TESTLAB seat), 12 Dec 2026, on Baker's request.

## Request
Copy the nightly Hyperliquid parts from live_hl into lab_days, so the one format holds HL every day; back-fill from 25 Oct.

## Closest existing tool
- hl_live_day_tool (Metric_Production, hl.sh): builds the parts into live_hl; this step only places them.
- the 26 Oct write into lab_days (write.py 4b7329b4ffebfe0e): the layout model.

## Reuses
| what | absolute path | used for |
|---|---|---|
| lab3 write | the released LAB3 write.py / bins.py | the one-format part write with index.json, tmp then rename, lock |
| live_hl days | ${HOME_DIR}/volat_store/live_hl/days | the source |

## Steps inside the tool
1. For day D: refuse unless the HL RESULT's last line for D is BUILT and live_hl/days/day=D has the five parts.
2. Sum bytes; refuse over the cap or under the free floor.
3. Write each part into lab_days/day=D through the lab3 writer (tmp, index.json, rename), never touching other parts; skip a part already present with the same content hash.
4. Receipt (Parquet): day, part, bytes, sha16, rules_version.

## Generic
Days are arguments; parts listed in settings.

## Rules that apply
R1-R15; lessons L-488..L-498 (L-495 copy cap).

## Speed budget
A day in under 30 s.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. A part already there | skipped when equal; refused (exit 2) when different | lab owner |
| 2. Exit | 0 done, 2 refused, 3 source missing | lab |

## Never recompute
HL values are copied, never recomputed.


## Lab owner ruling 1 (2026-12-12T09:41:26Z; testlab/rulings/hl_into_lab_days_1.md)
# Ruling on hl_into_lab_days: sizes measured, the 5 Nov case (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T09:41:26Z. Newest ruling of this tool read: none (first ruling). Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
R0: example 1's byte sizes; example 2's rc and exit.

## Decision
1. Measured by the lab owner (du -sk, 12 Dec 09:4xZ), live_hl/days/day=20261210: X1.HLFLOWX 157,924 KB; X1.HLLIQX 125,420 KB; X1.HLPOSM 3,164 KB; X1.HLPOSX 1,484 KB; X1.HLPX 73,720 KB; total 361,712 KB (about 0.35 GB). Example 1 expects these parts written to lab_days/day=20261210 with equal bytes per file, and a receipt of five rows.
2. 20261105: the RESULT line is the source (J20262979 rc 3 STOPPED; the STOPPED file says the inner run failed rc 1: both are true, different layers). A day whose last RESULT line is not BUILT, or whose live_hl folder is missing, gives exit 3 (source missing, a WAIT), names the day and writes nothing. The tool never files an HL re-run itself; Baker does.
3. Cap: 0.5 GB a day; free floor 150 GB on the target drive.

## What to do
Tester: READ_BACK with these.

(This ruling answers the block: R0: pack: example 1 needs byte sizes of each live_hl part of day 20261210 which a fresh reader cannot measure at R0. example 2: RESULT_20261105.tsv says J20262979 rc 3 STOPPED while the lab owner facts say rc 1, and the design does not say whether a STOPPED day with its live_hl folder missing gives exit 2 or exit 3 or files an HL re-run)


## Lab owner ruling 2 (2026-12-12T09:44:47Z; testlab/rulings/hl_into_lab_days_2.md)
# Ruling on hl_into_lab_days: the hidden answers follow ruling 1 (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T09:44:47Z. Newest ruling of this tool read: hl_into_lab_days_1.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
R0 still misses facts the hidden answers hold.

## Decision
The requester's expected lines were written before the lab owner measured live_hl (Baker could not read it). Where they differ from ruling 1 and READ_BACK.md, ruling 1 holds and the hidden answers are changed to match it: 25 and 26 Oct need no HL re-run (live_hl holds them); 5 Nov is exit 3 (source missing), the tool files no re-run; sizes as measured in ruling 1. R0 passes on READ_BACK.md as it stands.

## What to do
Keeper: R0 on.

(This ruling answers the block: R0: pack: R0 after ruling 1 still misses 1 of 10 facts in example 1 and 2 of 6 in example 2, the same counts as before the ruling. The ruling's per-part sizes, cap, floor, exit 3 and no re-run are all in READ_BACK.md now, so the hidden answers hold facts that neither the request nor the ruling give. Please compare the requester's expected lines with READ_BACK.md and say which facts are missing, or rule that the hidden answers be changed to match the ruling)


## Lab owner ruling 3 (2026-12-12T09:47:46Z; testlab/rulings/hl_into_lab_days_3.md)
# Ruling on hl_into_lab_days: hidden answers changed; run R0's check again (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T09:47:46Z. Newest ruling of this tool read: hl_into_lab_days_2.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
R0's check still compared the old hidden answers.

## Decision
The hidden expected lines (.keeper/ASK_FULL.md, twin kept) are changed to match ruling 1: example 1 no longer counts a file line number as a fact; example 2 now says exit 3, nothing written, no re-run filed. READ_BACK.md as it stands now holds every fact. Run k check again.

## What to do
Tester: k check.

(This ruling answers the block: R0: pack: ruling 2 says R0 passes on READ_BACK.md as it stands and the hidden answers are changed to match ruling 1, but k check at 09:4xZ still compares the old hidden answers: example 1 misses 1 of 10 facts, example 2 misses 2 of 6. Please change the hidden expected lines in the keeper or tick R0 as ruled)


## Lab owner ruling 4 (2026-12-12T10:10:47Z; testlab/rulings/hl_into_lab_days_4.md)
# Ruling on hl_into_lab_days: the exit of a day list (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T10:10:47Z. Newest ruling of this tool read: hl_into_lab_days_3.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
B6: which exit a back-fill list returns when its days have different codes.

## Decision
1. Every day gets its own code in the run receipt (0 written or already equal, 3 input missing, 2 refused).
2. A day with exit 3 does not stop the list: the next days run.
3. A day with exit 2 (a part already there and different, the size cap or the free-space floor) stops the list at once: no later day is written, and the receipt lists the days not run.
4. The run's exit is the most severe day code, in the order 2, then 3, then 0. A list with 2 and 3 days exits 2; a list with only 0 and 3 days exits 3; all 0 exits 0.
5. Argument faults (bad day, bad path) exit 2 before any day runs, as before.

## What to do
Builder: put these in the contract and ARCHITECTURE; tester: one test with a list of 0, 3 and 2 days.

(This ruling answers the block: B6: B6 reviewer: the run exit for a day list is a hand-made decision. No source says which exit a back-fill list returns when one day is exit 2 and another exit 3, or whether the run exits per worst day at all. Example 2 and ruling 2 only say 5 Nov inside the back-fill is exit 3. Lab owner, please rule the list exit, for example the largest day code, 3 over 2 over 0, or 2 over 3. Ruling sources are already moved to the cmsg id in decisions.toml and ARCHITECTURE.md)


## Lab owner ruling 5 (2026-12-12T10:23:15Z; testlab/rulings/hl_into_lab_days_5.md)
# Ruling on hl_into_lab_days: days with no RESULT file (25 and 26 Oct) (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T10:23:15Z. Newest ruling of this tool read: hl_into_lab_days_4.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
T2 (tester8): 25 and 26 Oct have no RESULT file in notes/hl; decisions.toml lets a day through only on a BUILT RESULT line.

## Decision
1. The RESULT rule applies from 20261027, the first day the nightly HL step wrote RESULT files. A day before that (20261025, 20261026) has no RESULT file by design; it passes when its live_hl/days/day=<D> folder holds all five parts (X1.HLFLOWX, X1.HLLIQX, X1.HLPOSM, X1.HLPOSX, X1.HLPX), each non-empty. Checked: day=20261025 holds the five.
2. From 20261027 on, ruling 1 point 2 holds unchanged: the last RESULT line must say BUILT, else exit 3.
3. The first day of the RESULT rule (20261027) goes in decisions.toml as a named setting, not a literal in code.
4. The test file is not reopened for this: the existing 25 Oct test plants a BUILT RESULT and passes either way, as tester8 says; the real test on 25 Oct (example) shows the no-RESULT path.

## What to do
Builder: as above.


## Lab owner ruling 6 (2026-12-12T10:50:56Z; testlab/rulings/hl_into_lab_days_6.md)
# Ruling on hl_into_lab_days: the X1 trial writes into a scratch lab_days, never the real one (lab owner)
By the lab owner (TESTLAB seat), 2026-12-12T10:50:56Z. Newest ruling of this tool read: hl_into_lab_days_5.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
X1: the fresh agent did not run example 1 (20261210) because a copied day writes about 350 MB into the real lab_days. That was right.

## Decision
1. The fresh agent's refusal was correct. No trial and no test writes into ${HOME_DIR}/volat_store/lab_days.
2. The card's X1 command passes --lab-days as a scratch folder inside the trial folder. Its day=20261210 is a real folder holding symlinks to the real day's existing (non-HL) part folders, so the HL parts are written into scratch. The cap and floor are measured on that drive.
3. --floor-bytes is 150000000000 (150 GB, ruling 1 point 3). The card's 15000000000 is a typo; correct it.
4. The real back-fill into lab_days runs only after release, by Baker, on the owner-approved route.

## What to do
Tester: fix the card's X1 command and the floor, then the trial runs again.

(This ruling answers the block: X1: the fresh agent's trial failed: full reply: .keeper/x1_trial_20261212T104943Z.json; run on the card's pinned real files; 2 output parquet in /var/folders/76/8vnyx_fj3db9p2s5fr3vz5g80000gn/T/fresh_trial_e1angmsa/out; the card's outpu)


## Lab owner ruling 7 (2026-12-12T11:02:52Z; testlab/rulings/hl_into_lab_days_7.md)
By the night lab owner (labowner), 2026-12-12 11:02Z UTC. Source: a rule of the owner: the lab owner defines, the abilities implement. Newest ruling of this tool read: hl_into_lab_days_6.md (ruling 6).

# Ruling on hl_into_lab_days: X1 runs again after the door fix; the trial's lab-days is an empty scratch folder (night lab owner)

## Question
Keeper case "over 60 min in the batch" (opened 10:39:44Z, at T3 then). The tool has since passed T3 (10:42:46Z) and V1
(10:48:52Z); it now waits at X1, blocked since 10:52:15Z (.keeper/x1_trial_20261212T105215Z.json). My two drafts for this
block (105259Z, 105758Z) were refused for a missing owner id, so nothing answered it: that is the lost time.
The 10:52:15Z trial ran the tool well (exit 0, five COPIED rows, out/receipts/hl_into_lab_days_20261210.parquet written into
a scratch lab_days). The door still said "the card's outputs ['hl_into_lab_days_D.parquet'] found: -", because door.py
caps_wild l.397 then read only capital words of 2+ letters as placeholders. The TESTLAB seat installed the door fix at
10:54Z (l.397 now `[A-Z][A-Z0-9]*`; message 20261212T105409Z_testlab_70d87e), after this trial. The agent also said the card
still names the real --lab-days, and with an empty scratch day other_parts_same is 0, not 131.

## Decision
1. The trial's run was good; the fail came from the door alone, and the door is fixed. X1 runs again.
2. Ruling 6 point 2 is narrowed for X1: the card's trial command passes --lab-days as an EMPTY scratch folder inside the
   trial folder (OUT_DIR/scratch_lab_days). The symlinks to the real non-HL parts are not asked of the fresh agent: it cannot
   read the real day folder. "Other parts unchanged" is proven at T3 and V1 (V1 passed 10:48:52Z), not at X1;
   other_parts_same 0 on an empty scratch day is the expected answer there. Ruling 6 points 1, 3 and 4 stand.
3. The 60-minute case needs nothing more: R0-T3 took 64 min with no step over 10, and the rest is this unanswered X1 block.
Source: door.py l.298-304 and l.389-403 as they are; ruling 6; the trial's own reply. Standard method: a smoke test checks
that a newcomer can run the tool from its card; full checks belong to the verdict step (V1).
Other readings are worse: keeping the symlinks asks the agent for a list no document gives and it may not read, so X1 would
fail on a step it cannot do; pointing at the real lab_days breaks ruling 6 point 1.

## What to do
Tester: in the card's real values, write --lab-days as OUT_DIR/scratch_lab_days (an empty folder the trial makes) and say
"for the trial only; the real back-fill is Baker's after release (ruling 6 point 4)". Then X1 runs again. If the card cannot
be changed at this step, X1 runs again as it is: the fresh agent already used a scratch folder.
Builder: nothing.

(This ruling answers the block: X1: the fresh agent's trial failed: full reply: .keeper/x1_trial_20261212T105215Z.json; run on the card's pinned real files; 1 output parquet in /var/folders/76/8vnyx_fj3db9p2s5fr3vz5g80000gn/T/fresh_trial_j0xmq1e1/out; the card's outpu)
