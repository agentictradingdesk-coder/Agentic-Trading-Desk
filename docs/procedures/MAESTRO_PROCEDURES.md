# Maestro's procedures (V1.0, 8 Dec 2026)

The lab owner (TESTLAB seat) chose
Maestro: of the members that run every day it failed most, and when it fails nobody else notices.

**Maestro keeps the crew moving.** Every morning each member has a goal, every flow message is answered with a note,
every evening the goals are marked and the crew's rules are changed where the day showed it, and Maestro's own runs
never sit stuck where nobody looks.

**Who does what:**
- Maestro (an AI seat) runs its own duties (team.toml): the morning report (P1), the flow messages (P2), the evening
  recap and changes (P3), and the cases the keeper hands it (P5).
- The procedure keeper (`tools/proc/proc_keeper.py`, a program with no AI, run every minute from the crew's tick) runs the
  checks below on their clocks. It reads the ledger, Maestro's reports and its hand-backs, and writes only its own log.
  It hands Maestro a failure Maestro can put right. A failure of Maestro's own runs, which Maestro cannot see while it is
  stuck, goes to `desk`: the crew's own rule for Maestro (`tools/inbox.py`: a message Maestro fails twice goes to desk).
  A run stopped by the account's credit goes to the owner: only he adds credit.

## What the real days showed (ops/inbox/LEDGER.tsv, 6 Dec 11:50Z to 8 Dec 10:35Z)

- 102 Maestro runs: half under 1.0 min, the longest 5.1 min.
- 213 messages started: half waited under 0.8 min, the longest 46 min (held by the start limit of 4 an hour, in 10 of
  the 24 hours to 8 Dec 10:31Z). None waited an hour.
- 7 Dec 19:03Z and 19:50Z: both runs of the evening recap failed with "Reached max turns (40)" (Maestro has no row in
  `member_max_turns`, so 40; builders, testers and Baker have 120). The recap file was still written, at 19:48Z.
- 7 Dec 15:41Z and 15:47Z: two runs failed with "Credit balance is too low"; their 5 messages went to desk.
- 77 flow messages: 76 got a note in `reports/flow/`; the one of 8 Dec 10:15Z did not (run 10:17-10:18Z answered it
  only in its hand-back).

## Paths

| Name | Path |
|---|---|
| ledger | `ops/inbox/LEDGER.tsv` (time, event, member, task, ids, detail) |
| morning report | `reports/<UTC>_inbox.md` whose first line starts `# Morning report` |
| flow notes | `reports/flow/<YYYYMMDDTHHMMZ>.md` (and `_to_<member>.md`) |
| evening recap | `reports/evening/<YYYY-MM-DD>.md` |
| hand-backs | `work/<task>/HANDBACK.txt` |
| Maestro's waiting mail | `ops/inbox/maestro/*.md` |
| Maestro's run lock | `ops/run_locks/maestro.lock` |
| Maestro's case notes | `reports/cases/<FAILURE>_<UTC>.md` (new; Maestro may write only under `reports/`) |

## The procedures

| | Procedure | Who, when | What |
|---|---|---|---|
| P1 | morning report | Maestro, duty `morning_goals`, 07:30; keeper check at 08:30 | check D1 |
| P2 | flow notes | Maestro, each flow message; keeper every hour at :50 | check F1 |
| P3 | evening recap | Maestro, duty `evening_goals`, 19:00; keeper check at 20:30 | check E1 |
| P4 | Maestro's own runs | keeper, every hour at :55 | checks M1, M2, M3 |
| P5 | investigate a case | Maestro, when a case comes | below |

### P1 check (daily at 08:30)

| Check | Failure | When | Case to |
|---|---|---|---|
| D1 | MORNING_REPORT_MISSING | team.toml has the duty and no morning report was written today since 07:30 | maestro if one of its runs ended well since 07:30, else desk |
| D1 | MORNING_REPORT_INCOMPLETE | a member with a duty in team.toml has no `### ` block naming it, or its block sets no goal (both real reports give every member a goal, also those with no run since the cut-off: "Goals: their evening duties") | maestro |

The evidence says why the report is missing: the duty line, the run that carried it and how it ended (with the cause
from its hand-back), or no duty line today (a halt or a missed slot).

### P2 check (every hour at :50)

| Check | Failure | When | Case to |
|---|---|---|---|
| F1 | FLOW_NOTE_MISSING | a flow message sent 90 to 30 min ago, whose run ended well, and no flow note stamped from its minute to 2 min after that run ended | maestro |

A flow message not yet taken is P4's (M2); one whose run failed is P4's (M1).

### P3 check (daily at 20:30)

| Check | Failure | When | Case to |
|---|---|---|---|
| E1 | EVENING_RECAP_MISSING | team.toml has the duty and `reports/evening/<today>.md` is not there | maestro if one of its runs ended well since 19:00, else desk |
| E1 | EVENING_RECAP_INCOMPLETE | a member with a goal in this morning's report has no line in the recap naming it with met, not met or unknown | maestro |

Why 20:30: the recap of 6 Dec was written at 19:04Z and that of 7 Dec at 19:48Z (after a failed run). The learning
check's line at 19:30 stays as it is (a board line); E1 is the case.

### P4 checks (every hour at :55)

| Check | Failure | When | Case to |
|---|---|---|---|
| M1 | RUN_FAILED | a Maestro run failed in the last 60 min; the evidence names the cause from its hand-back (out of turns, out of credit, or none written: perhaps the 5-dollar spend cap) and where its messages went | maestro; **the owner** when the cause is the account's credit |
| M2 | MAIL_WAITING | a message has waited in `ops/inbox/maestro/` more than 60 min (the longest real wait: 46 min) | desk |
| M3 | RUN_HUNG | a Maestro run open more than 30 min with its lock there (the longest real run: 5.1 min) | desk |

A case is sent at most once per failure and day every 6 hours (the keeper's rule); its evidence lists every failed run
of the window.

### P5 investigate a case (Maestro)

When a case comes:
1. Put it right first, if it is yours: write the missing report, recap or flow note now.
2. Read every file the case names. Write the cause with its file and line.
3. If a duty or a rule of yours should change (for example a duty too long for 40 turns), write the change file and
   apply it with `tools/crew_change.py` (judge first, as always). A limit (turns, starts, spend, credit) is the owner's:
   say it in one message to the owner, never change it.
4. Write `reports/cases/<FAILURE>_<UTC>.md`: what failed, the cause, what you changed or asked, and how the keeper will
   see tomorrow that it held.

## The drill

`python3 -B tools/proc/proc_drill_maestro.py [--mutants]` builds a temp world from the real files of 6-8 Dec
(`tools/proc/drill_data/maestro/`: the ledger, the two morning reports, the 7 Dec recap, the failed hand-backs, the
flow note names), plants one failure or none, runs the real keeper with the clock set, and checks which check failed
and who got the case. Proofs: `testlab/proofs/PROC_DRILL_MAESTRO_<UTC>.txt`.
