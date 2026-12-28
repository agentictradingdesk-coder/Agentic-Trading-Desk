# 8. The crew: members and abilities

## 8.1 Why a crew

Many agents work every day, most for less than an hour, and none remembers an earlier session. In November each job was a
role held by a fresh agent. It worked for research runs, but
the daily jobs (the build, the disks, the live services) had nobody who owned them from one day to the next. The crew
fixes that: a **member** owns something every day; an **ability** does one job when a member calls it and owns nothing.

A member with no scheduled task becomes an ability of another member. The split is written once, in `team.toml
[crew_split]`, and the board draws the crew from it. Why each member is there, what it may never do, and what keeps each of
these lines, stands in [`crew/WHO.toml`](../../crew/WHO.toml); `python3 tools/who.py check` compares it with the settings.

## 8.2 What every member has

| Piece | Where | What it is |
|---|---|---|
| Role file | `.claude/agents/<member>.md` | what it owns, what it may read and write |
| Duties | `team.toml [inbox]` | its scheduled runs (for example Baker at 05:30, Tidy every hour at :10) |
| Procedures | `docs/procedures/<MEMBER>_PROCEDURES.md`, `tools/proc/procedures/<member>.toml` | each job as numbered steps |
| Keeper | `tools/proc/seats/<member>.py`, run every minute by `tools/proc/proc_keeper.py` | checks each procedure on its clock, applies known fixes, opens a case for the rest |
| Drill | `tools/proc/proc_drill*.py` | planted faults the keeper must catch before it runs on its own |
| Home | one folder per member | its state, decisions, journal and resume page |

## 8.3 How a member's day runs

```mermaid
flowchart TD
  T["Inbox tick, every minute"] --> D{"A duty is due, or mail waits?"}
  D -- yes --> S["Start the member through start_agent.sh (clean environment, guards on)"]
  S --> W["The member does its procedure, writes receipts"]
  W --> K["Its keeper checks the result on the procedure's clock"]
  K -- "known fault" --> F["Known fix applied, logged"]
  K -- "new fault" --> C["A case for the member that can fix it"]
  K -- ok --> E["Evening review: what it learned goes to its notebook"]
  E --> A["Archie sweeps every notebook into the lessons pages"]
```

## 8.4 Abilities

| Ability | Called by | Job |
|---|---|---|
| builder, builder2-9 | Lab owner | writes a tool's code, one keeper step at a time; never writes tests |
| tester, tester2-8 | Lab owner | tests a tool from its pack alone; never writes code |
| Doc | Sleuth | writes up a study |
| Scout | Sleuth | outside search: papers and practice |
| Nitpick | Sleuth | reads each question cold and checks each report |
| Tally | Sleuth | recounts every number in a report from its receipts |
| Pixel | Scribe | builds a screen change, only when one was asked for |

## 8.5 Rules

- A member never checks its own work: a keeper, a tester or a cold reader does.
- An ability keeps its keeper checks, and reviews its day only on a day it ran.
- Every member keeps a resume page current after each finished piece, so the whole crew can restart on a new account in
  one go (chapter 9).
