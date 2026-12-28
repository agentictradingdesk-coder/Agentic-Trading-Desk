# The crew's procedures (V1.1, 8 Dec 2026)

Goal of 8 Dec 2026: each crew member has defined procedures and keepers, and the lab runs fully on its own for Tidy, Baker and Maestro.

This page is the one list: every member of the crew, its procedures, and the program (the keeper) that checks them.
A keeper is a program with no AI. It checks the procedures on their clocks, applies the known fixes, and turns anything
else into a case for the member that can put it right. The member's own work stays in its role file
(`.claude/agents/<member>.md`) and its duties (`team.toml [inbox]`).

## 0. Members and abilities (V1.1, 15:19Z 8 Dec 2026)

Team members and abilities are split; the researcher (the former STRATEGY seat) is a member with abilities, named Sleuth. A member owns something every day. An ability does one job when its member
calls it, and owns no daily work of its own. The source is team.toml [crew_split]; the board draws the crew from it.

Rule of 8 Dec 2026: a member works actively and has scheduled tasks; a member with no scheduled task becomes an ability of
another member, called only when needed, and each item of Baker's and Tidy's lists is an ability. So an ability is any one job a member can do: its own procedures,
and the former members it calls. Written 15:25Z.

| Member | Its scheduled tasks | Its own abilities | The abilities it calls |
|---|---|---|---|
| Baker | 05:30 morning check of the nightly build; keeper watch every hour; 17:25 evening review | hourly build watch, check the day is built, check it is built right, fix known faults, investigate a new fault, repair old days, change a build tool, restart a waiting build, clean up | |
| Tidy | hourly disk round (:10); 03:30 feed day move; 17:30 evening review | hourly disk round, machine and drives watch, memory alarm, rounds and yeses on time, move feed days off the Mac, investigate | |
| Scribe | hourly live check (:02), the UI among the services; 17:20 evening review | hourly live check, investigate an alert, write incidents and pastes | Pixel (screen builder), only for a change the owner asked for |
| Archie | 18:30 evening lessons | evening lessons, file each finished study's lessons, write a trial for a lesson | |
| Lab owner | none fixed: works all day as TESTLAB; at night the flow guard wakes it when a case waits 20 min | run the batch of 5 tools, rule on blocks, release finished tools | builders, testers |
| Sleuth | none: works with the owner on analysing the market (15:29:24Z) | research, its skills (the-round, model-build-and-test, find-what-is-wrong, ...) | Doc (study), Scout (outside search), Nitpick (checker), Tally (recounter) |
| Maestro | 07:30 morning goals, with the owner's morning check-in; 19:00 evening recap | morning goals, flow notes, evening recap, crew changes | |

Sleuth and Maestro work with the owner. Each member has
its own thread and its own home in ${DATA_DRIVE}/LAB_DATA/SEATS (Baker BAKER, Tidy TIDY, Scribe SCRIBE, Archie
ARCHIE, Lab owner TESTLAB, Sleuth STRATEGY, Maestro MAESTRO): MEMBER_<NAME>.md (its tasks, abilities, keepers,
settings, links), START_PROMPT_<NAME>.md (its thread's start), NOW, DECISIONS, JOURNAL, ROUNDS. One program builds them
from team.toml [crew_split] and the procedures: python3 tools/member_home.py build | check (15:35Z).

The first table, kept from 15:25Z for the record:

| Member | What it owns every day | Its abilities |
|---|---|---|
| Baker | the daily build | |
| Tidy | disks, memory, the feed day move | |
| Scribe | the live services, checked every hour, the UI among them since 15:24Z (the released UI2 was the UI seat's) | screen builder (Pixel), only for a change the owner asked for |
| Archie | the crew's lessons | |
| Lab owner | the test lab: TESTLAB by day, the labowner run at night | builder (builder, builder2-9), tester (tester, tester2-8) |
| Sleuth | the research (the STRATEGY seat; its inbox name stays strategy) | study (Doc), outside search (Scout), checker (Nitpick), recounter (Tally) |
| Maestro | parked: the owner will come back to it | |

The ids in team.toml [inbox] did not change, so mail, runs and
keepers work as before; an ability keeps its keeper checks and reviews its day only on a day it ran. The table in
section 1 lists every one of them with its procedures.

## 1. Every member

| Member | What it owns | Its procedures | Its keeper | Page |
|---|---|---|---|---|
| baker | the daily build | P1 hourly watch, P2 day built (a late day: a case every hour), P3 day built right, P4 known fixes, P5 investigate, P6 repair old data, P7 change a build tool, P8 learn, P9 resume a build waiting for the tick, G1 clean up | procedure keeper (`tools/proc/seats/baker.py`) | `docs/procedures/BAKER_PROCEDURES.md` |
| tidy | disks, memory, the feed day move | P1 hourly round, P2 machine and drives watch, P3 memory alarm, P4 rounds on time, P5 yeses and holds on time, P6 feed day move, P7 investigate, P8 evening review | procedure keeper (`seats/tidy.py`) | `docs/procedures/TIDY_PROCEDURES.md` |
| maestro | the crew moving: goals, flow, recap, crew rules | P1 morning report, P2 flow notes, P3 evening recap, P4 its own runs, P5 investigate | procedure keeper (`seats/maestro.py`) | `docs/procedures/MAESTRO_PROCEDURES.md` |
| scribe | the live services | C1 its runs, C2 evening review, C3 learnings, C4 the hourly live check (S1), C5 investigate | procedure keeper (`seats/scribe.py`) | this page, section 2 |
| tally | recounts every study report | C1, C2, C3, C4 every report recounted (T1), C5 | procedure keeper (`seats/tally.py`) | this page |
| nitpick | reads each question cold, checks each report | C1, C2, C3, C4 every question read cold (N1), every report checked (N2), C5 | procedure keeper (`seats/nitpick.py`) | this page |
| archie | the crew's lessons | C1, C2 evening lessons, C3, C4 every closed study's lessons filed (A1), C5 | procedure keeper (`seats/archie.py`) | this page |
| doc | one study at a time | C1, C2, C3, C5 | procedure keeper (`seats/doc.py`) | this page |
| scout | outside practice, with links | C1, C2, C3, C5 | procedure keeper (`seats/scout.py`) | this page |
| pixel | the screen's test copy | C1, C2, C3, C5 | procedure keeper (`seats/pixel.py`) | this page |
| builder, builder2-9 | build test-lab tools | the tool steps B1-B8 (and J1, T2, Y1, B7, T3, V1, X1 with the testers) | the test-lab keeper (`testlab/keeper/keeper.py`, `testlab/k`) and the flow guard S1-S16 | `testlab/PROCEDURE_TOOL_V1.md`, `testlab/FLOW.md` |
| tester, tester2-8 | test test-lab tools | the tool steps J1, T2, T3, V1, X1 | the test-lab keeper and the flow guard | same |
| TESTLAB (the lab owner by day) | the test lab: the batch of 5, rulings, the lab's programs, releases | run the batch, rule on blocks (k _rule), park a waiting tool (k _waituntil, S15), queue a reopen (S12), change a lab program only through the install gate, release finished tools | its own keeper (8 Dec 2026 19:17-19:19Z): `testlab/keeper/lab_install.py` (install only with a passing test and a proof; INSTALLS.tsv), the flow guard S16 (a lab program changed without it: LIVE_EDITS.tsv and a case), `k _rule` refuses a ruling that does not name a newer ruling on its tool | `${DATA_DRIVE}/LAB_DATA/SEATS/TESTLAB/MEMBER_LABOWNER.md` |
| labowner | the night lab owner: rules on cases nobody took in 20 min | the cases of the flow guard (S3-S6, S10-S12); only money and live trading go to the owner | the flow guard (`testlab/keeper/flow_guard.py`) | `.claude/agents/labowner.md` |
| every member | | G1 clean up after itself, G2 ask for a new tool | the flow guard S10 (G2); Tidy's rounds (G1) | `docs/procedures/EVERY_SEAT.md` |

How the keepers run: the crew's one-minute tick (`tools/inbox.py tick`) runs the procedure keeper
(`tools/proc/proc_keeper.py`) and the test lab's flow guard, whether or not any Claude session is awake. Every check's
line is in `ops/proc/log.tsv` and `ops/flow_guard/guard.tsv`.

## 2. The shared procedures of scribe, tally, nitpick, archie, doc, scout and pixel

The checks are in `tools/proc/seats/crew_common.py`; each member's file in `tools/proc/seats/` adds its own C4 check;
the clocks are in `tools/proc/procedures/<member>.toml`.

**What the real days showed (ops/inbox/LEDGER.tsv, 6 Dec 11:50Z to 8 Dec 12:00Z, 271 lines of these seven members):**
- 7 Dec 18:45:15Z: the evening reviews of doc, pixel and scout were missed (the crew was halted at their slots). The inbox
  told maestro; nobody sent them again; the three never reviewed 7 Dec.
- 7 Dec : logged, never acted on.
- None of the seven had a failed run (66 failed runs were all builders, testers, Maestro and Baker).

| | Procedure | When | Checks |
|---|---|---|---|
| C1 | its own runs | keeper, every hour (minute 52-59, one each) | R1, R2, R3 |
| C2 | the day's review done | keeper, every hour from 65 min after the member's evening duty, until it passes that day | R4 |
| C3 | learnings sent to Archie when it worked | keeper, daily at 19:45 (the inbox finds the gaps at 19:30) | R5 |
| C4 | the member's own work (scribe, tally, nitpick, archie) | keeper, every hour | S1, T1, N1 N2, A1 |
| C5 | investigate a case | the member, when a case comes | below |
| C6 | a case about a member that cannot take it | maestro, when a case comes | below |

| Check | Failure | When | Case to |
|---|---|---|---|
| R1 | RUN_FAILED | a run of the member failed in the last 60 min; the cause from its hand-back (out of turns, credit) | the owner when the account's credit stopped it (only he adds credit); the member when a later run ended well; else maestro |
| R2 | MAIL_WAITING | a message has waited in `ops/inbox/<member>/` more than 60 min | maestro |
| R3 | RUN_HUNG | a run open more than 30 min with its lock in `ops/run_locks/` | maestro |
| R4 | DUTY_NOT_DONE | the evening duty's slot (Archie: `evening_lessons`) was missed, or no run that took it ended well, 60 min after the slot | fix first: the keeper sends the duty again (1 a day; scribe's hourly check 3 a day) and writes `resent` in the ledger; still not done an hour later: maestro |
| R5 | LEARNINGS_NOT_SENT | the inbox logged a learning gap for the member today ("worked today and sent Archie no learnings") | the member |
| S1 | DUTY_NOT_DONE, LIVE_NOTE_MISSING | scribe: the hourly live check (duty `hourly_live`, :02) not done by :32, or its newest note in `ops/scribe/` older than 75 min | the fix sends the duty again; the note: scribe |
| T1 | RECOUNT_MISSING | tally: a study's `REPORT.md` (a study is a `work/<study>/` with its `QUESTION.md`, changed in the last 7 days, at least 2 h old) has no `checks/tally_*.md` written after it | tally |
| N1 | QUESTION_NOT_READ | nitpick: a study's `QUESTION.md` has no `checks/nitpick_question_*.md` written after it | nitpick |
| N2 | REPORT_NOT_CHECKED | nitpick: a study's `REPORT.md` has no `checks/nitpick_<date>.md` written after it (the question sheet does not count) | nitpick |
| A1 | CLOSE_NOT_FILED | archie: a study's `CLOSE.md` and no lesson in `lessons/LESSONS.md` names `work/<study>/` | archie |

A case goes once per failure and day, again after 6 hours if it still fails. A case is an inbox message from `keeper`;
it starts the member's run.

### C5 Investigate a case (the member)

1. Put it right first: the case names the fix (redo the failed run's messages, write the missing review, send the
   learnings, recount the report, read the question, file the lessons).
2. Read every file the case names; write the cause with its file and line.
3. A duty or a rule of yours that should change: one message to maestro (`python3 tools/inbox.py send <you> maestro ...`).
4. Write `ops/<member>/cases/<FAILURE>_<UTC>.md` (scout: `notes/scout/cases/`; a member that may not write there puts it
   in its answer).

### C6 A case about a member that cannot take it (maestro)

1. Read the ledger lines and `ops/proc/log.tsv` lines named.
2. Start what was lost: send the member its message again (`python3 tools/inbox.py send maestro <member> ...`).
3. A crew setting that should change: `tools/crew_change.py`. A limit (turns, starts an hour, spend, credit) is the
   owner's: one message to the owner.
4. Write `reports/cases/<FAILURE>_<UTC>.md`.

A member's fix that works can become a playbook row: a proposal `ops/<member>/proposals/<FAILURE>.toml` (failure,
action, max_per_day, evidence, drill), adopted by `python3 -B tools/proc/proc_keeper.py adopt <member> <proposal>` only
when the action is one of the member's fixes and the drill passes with the row added (flow guard S11 hands it to the lab
owner).

## 3. The drill

`python3 -B tools/proc/proc_drill_crew.py [--mutants]`: 15 cases on temp worlds seeded from the real ledger of these
seven members (6-8 Dec), their duties, Scribe's 64 notes and real hand-backs (out of turns, out of credit). The real
7 Dec evening of scribe, tally, nitpick and archie: every check ok and nothing sent. Doc's missed review of 7 Dec: sent
again, once; done, it counts; not done, one case to maestro. Doc's real learning gap: a case for Doc. 14 planted faults,
each must make the drill fail. Proof: `testlab/proofs/PROC_DRILL_CREW_<UTC>.txt`.
