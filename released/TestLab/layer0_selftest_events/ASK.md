# Request: layer0_selftest_events
Written by the REQUESTER (the seat that needs the tool). Real paths only.

`WL` is `${DATA_DRIVE}/judge_scratch/work_LAYERS`. `y_<n>` means the log `WL/year_v1/y_<n>/JOB<n>.log`.

## Requester
Baker, 2026-12-19, after messages 20261219T022408Z_labowner_d67bc4 and 20261219T030940Z_labowner_c3c7f4. For the owner of layer 0
(the LAYERS seat).

## Job
Change five of layer 0's own self-tests (editions 12, 15, 17 and 18) so that each waits for the event it is about, not for a fixed
number of seconds, and a slow Mac no longer fails them.

## Not its job
- It does not drop, skip or loosen a test. All 117 stay, and each still fails when the program is wrong.
- It does not change how layer 0 builds a day. Only the tests and their stand-in programs change.
- It does not let a day be built after a failed self-test.
- It does not simply use longer waits: a busier Mac would break those too.

## Who uses it and for which decision
Layer 0 runs these tests at the start of every build job. A failure ends the job with code 4, and the day is not built. Two nights were
hit: the build of 8 Dec (two failed jobs) and the build of 18 Dec (four failed jobs so far).

## What goes wrong
**Editions 17 and 18: the test writes the GO file a fixed 4 or 6 s after the start.** The test names say so. On a slow Mac the steps
before the wait take longer than that, so GO arrives before the moment the test is about.

Each cell shows what the log says at the wait, then the test's result.

| job | edition 17, GO | edition 18, day sealed | edition 18, day not sealed |
|---|---|---|---|
| y_20274612 (passed) | GO after 3 s, pass | GO after 4 s, pass | STOP after 3 s, pass |
| y_20274370 (passed) | GO after 3 s, pass | GO after 5 s, pass | STOP after 2 s, pass |
| y_20274356 | GO after 0 s, **FAIL** | GO after 5 s, pass | STOP after 2 s, pass |
| y_20274365 | GO after 0 s, **FAIL** | GO after 4 s, **FAIL** | STOP after 2 s, pass |
| y_20274633 | GO after 2 s, pass | GO after 0 s, **FAIL** | GO after 2 s, **FAIL** |
| y_20274644 | GO after 3 s, pass | GO after 5 s, pass | GO after 2 s, **FAIL** |
| y_20274649 | GO after 2 s, pass | GO after 3 s, **FAIL** | STOP after 3 s, pass |
| y_20274657 | GO after 0 s, **FAIL** | GO after 0 s, **FAIL** | GO after 0 s, **FAIL** |

- **Edition 17** fails exactly when GO is already there: the engine never waited.
- **Edition 18, day not sealed** fails exactly when GO comes before the second pool ends, so the engine starts instead of the STOP.
- **Edition 18, day sealed** needs the second pool to end while the engine still waits. In y_20274657 GO came at 02:43:13Z (line 2353) and
  the pool ended at 02:43:17Z (line 2359). In y_20274612 the pool's end was logged before the engine started.

**Editions 12 and 15: likely the same kind of fault, not proven.** Both tests want the engine to start while the second pool still
runs. In y_20274657 the pool had ended before the engine's step did:

| edition | y_20274657 (failed): pool ended, engine ended | y_20274612 (passed) |
|---|---|---|
| 12 | 02:39:16Z, then 02:39:18Z after running 0 s (lines 1665, 1680) | both 01:23:03Z, engine ran 2 s (lines 1672, 1680) |
| 15 | 02:39:40Z, then 02:39:46Z after running 1 s (lines 1728, 1746) | both 01:23:07Z, engine ran 2 s (lines 1738, 1746) |

## The change asked for
| test | instead of a number of seconds |
|---|---|
| 17, GO | write GO only after the run has logged "the engine waits for GO there" |
| 18, day sealed | write GO only after the run has logged both that line and the second pool's end with code 5 |
| 18, day not sealed | write no GO before the second pool has ended; the run must STOP by itself |
| 12 and 15 | the stand-in second pool ends only after it has seen the stand-in engine start |

Each wait needs a long upper limit (I suggest 600 s). When it runs out, the test FAILS and names the event that never came. Please also look
for other tests that use a fixed number of seconds. Edition 22's GO case has the same 0 s waits but passed, as it seems not to check the wait.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${DATA_DRIVE}/judge_scratch/work_LAYERS/year_v1/y_20274657/JOB20274657.log | the run's log lines | - | UTC time the line was written | evidence only |
| ${DATA_DRIVE}/judge_scratch/work_LAYERS/year_v1/y_20274612/JOB20274612.log | the same | - | the same | evidence only |

The tests read only their own planted files. The program to change is in the install that line 1 of each log names
(LAYER0_V1_2_4, "units of run_day_v48"); that folder is outside Baker's reach.

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| wait_limit_s | int64 | s | longest wait for an event before the test fails | 600 |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| test line | text | - | PASS or FAIL and the test's name, as now; a FAIL by the limit names the missing event |
| SELFTEST line | text | - | "SELFTEST PASS 117 of 117", as now |

## Examples
### Example 1: normal
- Input: ${DATA_DRIVE}/judge_scratch/work_LAYERS/year_v1/y_20274612/JOB20274612.log ; call: the self-tests on a quiet Mac
- Expected: SELFTEST PASS 117 of 117
- Worked by: line 2874 of that log, the build of 17 Dec

### Example 2: edge
- Input: ${DATA_DRIVE}/judge_scratch/work_LAYERS/year_v1/y_20274657/JOB20274657.log ; call: the self-tests with a planted delay of 10 s before
  each stand-in program starts, which copies that slow run
- Expected: SELFTEST PASS 117 of 117, only slower
- Worked by: today's tests gave 112 of 117 in that run (line 2892), and the table above shows each gate failure came from a late start

### Example 3: must refuse
- Input: ${DATA_DRIVE}/judge_scratch/work_LAYERS/year_v1/y_20274657/JOB20274657.log ; call: the self-tests on a planted wrong program whose engine starts
  without waiting for GO
- Expected: refused: edition 17 FAILS, the SELFTEST line says FAIL, and the job ends with code 4
- Worked by: the rule edition 17 tests ("the engine waited for the file")

## Accepted when
1. Example 2 gives 117 of 117, and so does a real build that starts while the load is over 40.
2. For each of the five tests, a planted wrong program still makes it fail.

# Design: layer0_selftest_events
Written by the night lab owner (labowner) for the TESTLAB seat, 19 Dec 2026, about 04:05Z.

## Request
REQUEST.md of baker, 2026-12-19 03:33Z (${HOME_DIR}/dev/AI_Trading_Team/ops/baker/requests/layer0_selftest_events/REQUEST.md), sent to the lab owner in message 20261219T033523Z_baker_448abc.

## Closest existing tool
The self-tests themselves, inside run_day_v48.py of the released LAYER0_V1_2_4. They cannot do the job as they are: five of them depend on fixed numbers of seconds. So this is an edition of that one file, made by a small staging program, like recorder_book_conn_log. It is not a new test program.

Line numbers below are those of run_day_v48.py, sha16 e5b6fbf3db3324a3 (the release's own JSON, line 253). I read the lines named here; I ran nothing.

## Reuses
| what | absolute path | used for |
|---|---|---|
| the program and its self-tests | ${HOME_DIR}/volat_release/Metric_Production/layer0/LAYER0_V1_2_4/tree/team/LAYERS/scripts/onecmd_v1/run_day_v48.py | the base: the stand-in pools (l.3980-4069), the stand-in engine FAKE_ENG8 (l.4525-4544), the tests of editions 12 to 18 (l.4687-4920), the gate itself (l.1351-1433, read only, never changed) |
| the staging pattern | ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/recorder_book_conn_log/src/rbcl_stage.py | copy a released base into a new empty folder and put in a list of changes, each place found exactly once, else refused |
| the list of vendored files | ${HOME_DIR}/volat_release/Metric_Production/layer0/LAYER0_V1_2_4/VENDOR.tsv | line 914 holds the sha16 of run_day_v48.py; the changed copy needs its new one |

## Steps inside the tool
1. stage: BASE_DIR (a released layer 0 home, read only) -> EDITION_DIR (new and empty), a full copy with only the changes below. Refused before any write when a place to change is not found exactly once, or EDITION_DIR is not empty or lies inside BASE_DIR.
2. Change A, the stand-in engine (FAKE_ENG8): right after it has read sealed_at_start (l.4529), it writes a marker file named by an environment variable, if that is set. The marker must come after that read. The log line "STEP layer 0.5 engine" comes earlier, so waiting for that line could still let the pool seal first.
3. Change B, the stand-in second pool (l.4005-4007): when the same variable is set, it waits for the marker, not for FAKE_POOL2_SLOW seconds. It polls every 0.1 s, up to wait_limit_s. Used only by the edition 12 test (l.4687-4703) and the first edition 15 test (l.4730-4751).
4. Change C, edition 17 GO (l.4823-4829): a helper thread polls the run's log, waits for the line "L05 GATE ... the engine waits for GO there", then waits 2 s more and writes GO.
5. Change D, edition 18, day sealed (l.4912-4916): the same helper waits for "the second pool ended rc 5 AFTER the seal", then writes GO. The gate logs that line only while it waits (l.1363-1369), so this one line is enough.
6. Change E, edition 18, day not sealed (l.4917-4920): no GO is written at all. The run gets --l05-gate-s wait_limit_s, because the gate's default is 7200 s (l.1352).
7. Change F: the stand-in engine's own 60 s limit (l.4531) becomes wait_limit_s.
8. The run_day_v48.py row of EDITION_DIR's VENDOR.tsv gets the new sha16 and size. Nothing else in the home changes.

## Generic
- Can vary: any layer 0 home whose run_day file holds these places once; any wait_limit_s; any load of the Mac.
- Proven by: the staged self-tests run with planted delays of 0 s and 10 s before each stand-in program starts, and with one delay value not named in the request.

## Never recompute
- The gate's own behaviour: lines 1 to 3926 of the base (everything before the self-test part) stay byte for byte the same. The test compares them.
- The 117 test names and their count: read from the base's own output, never typed again.

## Rules that apply
R1 (an edition, no second copy of the tests), R3 (no stored table is made; the log lines are text for a person), R6 (only planted files, never a real build), R7 (BASE_DIR, EDITION_DIR and wait_limit_s are arguments), R9 (the test recounts PASS and FAIL lines from the log), R12 (no stored day is read), R13, R15, R16. Lessons TA168 (print each phase's seconds), TA171 (a slow suite goes in one test_real_ test), TA177.

## Speed budget
- Reads: the base home once, for the copy. No stored day, no table.
- Kept and reused: none; a stage is made once per edition.
- Shared work computed once: one log-polling helper serves changes C and D.
- Writes: one new home folder, written once.
- One unit (one full run of the self-tests): about 14 min in J20274657 at high load (02:33:15Z to 02:47:35Z, checks of the copies included). On a quiet Mac the new waits should add only a few seconds; the tester measures it. Staging itself: limit 300 s.
- The suite is longer than k test's 300 s. Run it whole in one test_real_ test; the fast tests run only the five changed cases.
- No heavy run of this tool from 07:00Z until that day's l0 log says SELFTEST PASS 117 of 117: the daily build comes first.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. Who owns the change | the test lab builds and proves it; the TESTLAB seat releases and installs it as the next edition of layer 0; Baker is the requester. The LAYERS seat is not waited for | ${HOME_DIR}/volat_lab/SEATS/LAYERS/RESUME_LAYERS.md, line 4: day builds belong to Baker in the new crew; AGENTS.md Rule 1: what no seat owns, the lab owner decides |
| 2. Are editions 12 and 15 the same fault | yes. The second pool sleeps a fixed 2 s (l.4689) or 3 s (l.4730) and then seals the day, while the test wants the engine to have started before the seal (l.4700, l.4751). In J20274657 the engine ran 0 and 1 s, which fits a day already sealed at its start | the code lines named, and the request's own table |
| 3. When exactly is GO written in edition 17 | 2 s after the wait line, not at once. The test also wants waited of at least 1.0 s (l.4829), and the gate reads the file before its first 1 s sleep (l.1359, l.1370). A GO written at once could give 0 s and fail. This 2 s runs from the event, so a slow Mac only makes it longer | the code lines named |
| 4. wait_limit_s | 600 s by default. When it runs out, the test fails and its line names the event that never came | the request's own suggestion |
| 5. Other tests with a fixed number of seconds | the early stop of edition 15 (l.4752-4764) must end in under 25 s. It passed in J20274657, so it stays as it is; compare it with the stand-in pool's 30 s instead only if the planted 10 s delay fails it. Edition 17's "no GO in 3 s" tests the limit itself and stays | the request: no test is loosened; Example 2 asks for 117 of 117 with the delay |
| 6. The planted wrong programs | one per changed test: an engine that starts without GO (17), a gate that stops on a sealed day's rc 5 (18 sealed), a gate that goes on after an unsealed rc 5 (18 not sealed), an engine started only after the second pool (12 and 15) | the request, Accepted when, point 2 |
| 7. Installing | not part of the tool. The seat makes the release and moves the pins that name the layer 0 home, between two builds and never while one runs | the request's "Not its job"; releases are the seat's locked step |


## Lab owner ruling 1 (2026-12-19T04:25:08Z; testlab/rulings/layer0_selftest_events_1.md)
By the night lab owner (labowner), 19 Dec 2026 04:24Z UTC. Source: a rule of the owner: the lab owner defines, the abilities implement. Newest ruling of this tool read: none; this is its first (ruling 1).

# layer0_selftest_events: example 3, what is planted and what is expected

**Question (R0, tester):** in example 3, how is the wrong program planted, and how many of the 117 tests then fail?

**Decision:**
1. **No count is expected.** The missing fact is a word, not a number. The requester's line reads, word for word: "refused: edition 17 FAILS, the SELFTEST line says FAIL, and the job ends with code 4". Your answer says the same thing with FAIL where the request has FAILS.
2. **What is planted:** a staged copy of the program whose gate starts the engine without waiting for GO, in every run (your reading B). Nothing else is changed in it.
3. **What must hold:** the edition 17 GO test is among the failed tests, the SELFTEST line says FAIL, and the code is 4. Other tests may fail too. The test of this example must not require a fixed number of passes or failures.
4. **When the wait line can no longer come:** if the run has ended without it, the helper may fail the test at once, naming the missing event. It need not sit out the 600 s. While the run is still going, the limit of 600 s stands.

**Source:** the request, Example 3 and "Accepted when" point 2 (ops/baker/requests/layer0_selftest_events/REQUEST.md); the design, meaning 6. Earlier rulings treat R0 the same way: it expects no count that only a run can give.

**Why not reading A:** a gate that is wrong only inside one test is not a wrong program, only a wrong test run. It would show less, and "1 test fails" is nowhere in the request. Reading B's exact count is unknown until it is run, so it is measured at T2 and reported, not expected.

**What to do:**
- Tester: in READ_BACK.md, example 3, write the Expected line with the requester's words from point 1, and keep your note that no count is given. Then run the R0 check again. Examples 1 and 2 stay as they are.
- Builder: carry points 2 and 4 into the contract at B5.
- Tester, at T2: assert point 3, and print how many tests failed as information only.

(This ruling answers the block: R0: pack: example 3: please say how the wrong program is planted and how many of the 117 tests then fail. Examples 1 and 2 match. 1 of 5 facts of example 3 is missing from my answer. My answer has: FAIL, edition 17, SELFTEST FAIL, of 117, code 4, limit 600 s. I gave no count of passing tests, because the request does not fix it. Reading A: the engine skips the wait only in the edition 17 GO test, so 1 test fails, 116 of 117. Reading B: the gate is skipped in every run, so the edition 17 STOP and no-GO tests and edition 18 tests fail too, a lower count. Please say which planting is meant, or na)


## Lab owner ruling 2 (2026-12-19T06:16:20Z; testlab/rulings/layer0_selftest_events_2.md)
By the night lab owner (labowner), 19 Dec 2026 06:12Z UTC. Source: a rule of the owner: the lab owner defines, the abilities implement. Newest ruling of this tool read: layer0_selftest_events_1.md (ruling 1).

# layer0_selftest_events: D7 stands, with two conditions, and one more wait in the gate tests

**Question (builder, message 20261219T052109Z_builder_154ae0):** may the first stand-in pool of the first edition 15 test end only after the second has started (D7), although the design does not name that place?

Line numbers are those of run_day_v48.py in LAYER0_V1_2_4. All of this is from reading the code; nothing was run.

## Decision
1. **D7 stands.** The test wants the second pool to start while the first still runs (l.4742-4746), so a fixed 1.5 s is the same fault as in the other tests. The two pools cannot wait for each other in a ring: the first waits only for the second's start, the second waits for the engine, and the engine starts after the first has ended (l.1294, l.1433).
2. **Condition a: FAKE_POOL1_SLOW stays set in that test, beside FAKE_POOL1_WAIT.** The first pool writes its "built" record early only when FAKE_POOL1_SLOW is set (l.3985-3986), and the program starts the second pool on that record (l.1289). Without it the program would sit for 300 s and log "NOT there", and the test would fail.
3. **Condition b: the first pool waits until ARGS_second_early.txt is there AND not empty.** The second pool opens that file before it looks whether the early file exists (l.3997): Python makes the empty file first. If the first pool ended on the empty file, the program could move the early file aside (l.1295) before the second pool has looked, and the test would fail on a slow Mac.
4. **Change H, new: the second pool in gate_run and gate_run18 (l.4811-4822, l.4855-4867).** Today it ends a fixed 3 s after its start, beside a first pool of 1.5 s. If it seals the day before the program has seen the first pool end, the program stops with "the day is sealed" (l.1333-1338). This is the risk of ARCHITECTURE.md section 19. So:
   - After its 3 s, the second pool also waits for the line "SPLIT LAYER 0 " in the RUN.log of its own run (l.1339, logged after that check).
   - Same form as D3: one variable that names the log, a poll every 0.1 s, up to wait_limit_s, then a note that names the missing event, and it goes on.
   - The wait comes before the FAKE_POOL2_RC return (l.4008), so the not sealed case of edition 18 is covered too.
   - It is set in these two helpers only, so it also covers their edition 17, 18 and 22 cases. Nothing in what those tests check changes.
5. **The two test names that say 4 s and 6 s stay.** The names are compared with the base.
6. **Example 3, the code 4:** your point is right. A code 4 from the fingerprint check (layer0.sh l.113) does not count. The log must hold "units of run_day_v48: FAIL" (l.116).

## Source
The request's Job ("each waits for the event it is about"), its line "Please also look for other tests that use a fixed number of seconds", and Accepted when, point 1 (117 of 117 at a load over 40). The code lines named above.

**Why not leave point 4 for T2:** a planted delay before each stand-in program moves both pools alike, so it may never show this case. It would show up one night in a real build.

## What to do
- **Builder, at B7:** build D7 with conditions a and b, and change H. Add both to decisions.toml and to ARCHITECTURE.md 6.2, with this ruling as the source. The contract of B5 does not change.
- **Tester, now at T2:**
  - For Example 3, look for "units of run_day_v48: FAIL" beside the code 4. To get past the fingerprint check, run `bin/home_v1.py release <a test name>` inside your own staged copy, never in the released home. If that cannot run in the lab, run the staged run_day file with --selftest, check exit 1 and SELFTEST FAIL, and check that line 116 of the copy's layer0.sh turns a failed self-test into 4.
  - Add one case for change H: a delay planted only between the end of the first pool and the program's check (for example a slow exit of the first stand-in pool after its record). The edition 17 and 18 tests must still pass.
- No heavy run of this tool between 07:00Z and that day's SELFTEST PASS 117 of 117, as the design says.
