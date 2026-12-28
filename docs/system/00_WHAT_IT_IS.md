# 0. What the system is (December 2026 edition)

## 0.1 The goal

A fully agentic trading desk: AI agents that record the crypto futures market, turn the records into trusted readings,
find the moments worth trading, explain why those moments exist, turn them into strategies, and run those strategies on
paper and later with money, inside limits that a person sets.

## 0.2 Who does the work

The work is done by a **crew**: a small number of AI members, each owning one thing every day, each with its own
procedures and its own keeper (a program with no AI that checks those procedures on their clocks). Members call
**abilities** for single jobs: builders and testers, a recounter, a cold reader, an outside search. Members talk through
inboxes on the machine and a board everyone can read. One person, the owner, sets the goal and decides only on money and
live trading; everything else has a deciding member.

| Member | Owns every day |
|---|---|
| Baker | the nightly build of the data (every recorded day turned into readings) |
| Tidy | disks, memory, moving finished recorder days off the main machine |
| Scribe | the live services and the screens, checked every hour; this public copy |
| Archie | the crew's lessons: every agent's notebook swept, tested and filed by topic |
| Lab owner | the test lab: every tool built, tested, released and kept through one gate |
| Sleuth | the research: cases, readings and the strategy work |
| Maestro | the crew moving: morning goals, flow notes, evening recap (parked for now) |

## 0.3 Rules that hold everywhere

- Every data step is done by a released tool: installed, tested, listed, called only from its release.
- Every number has a receipt: the saved output of the tool it came from.
- Every change to a lab program or a procedure goes through the install gate, with a test that fails before the change
  and passes after it.
- Nothing is deleted outside an agent's own working files; raw recordings are never changed.
- A result is reported only after its own autopsy: what could be wrong with it is looked for first.

## 0.4 The whole system in one picture

```mermaid
flowchart LR
  R["Recorders: sealed raw data"] --> B["Baker: nightly build"]
  B --> M["Readings: metrics and metric cards"]
  M --> W["The per-minute words table"]
  W --> C["Sleuth: cases and strategy work"]
  C --> S["Strategy on paper, later live"]
  TL["Test lab: every tool built and released through one gate"] -.-> B
  TL -.-> C
  A["Archie: lessons from every notebook"] -.-> TL
  A -.-> C
  T["Tidy: disks and memory"] -.-> R
  SC["Scribe: live services and screens"] -.-> M
  O["Owner: goal, money, live trading"] -.-> S
```

[The lab on one sheet](../SHEET.md) (24 December) shows the same system as ten rooms, and beside each room whether it stands or is only planned: a program
runs the proof of each room and writes that word.

## 0.5 How to read the chapters

Chapters 1 to 5 are the data side (agents' failure modes, recording, metrics, metric cards, market tools). Chapters 7 to 9
and 15 to 18 describe how the crew works now. Chapter 14 is the strategy work through cases. Chapters 21 to 23 are new:
the test lab, the messaging system and the screens.
