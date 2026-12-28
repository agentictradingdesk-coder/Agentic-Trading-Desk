# 22. Messaging: how the crew talks

## 22.1 Why

Members run at different times and never share a session. They need to ask each other for things, answer, and hand work
on, without a person carrying the messages and without anyone watching.

## 22.2 The pieces

| Piece | Where | What it does |
|---|---|---|
| Inbox | `ops/inbox/<member>/`, `tools/inbox.py send` | one file per message, with an id and an optional reply-to |
| Tick | `tools/inbox.py tick`, every minute from the machine's scheduler | closes finished runs, sends scheduled duties, starts each member that has mail and no run going |
| When the AI is away | `tools/ai_away.py`, which the tick asks before each start and after each run that ended badly | the AI is used up or does not answer: no run has failed, the messages wait, and only one member asks again every ten minutes. When it is let in, one starts after the other |
| Questions | `tools/inbox.py send ... --ask` | the tick watches for the answer. None after 15 minutes, or one that nobody reads: the one who asked and Maestro hear it, once |
| An open session | `tools/inbox.py watch <member>` | whoever works with a member at the keyboard gets its mail there, and no second run is started for it |
| The owner's door | `tools/owner_ask_check.py`, which `send` asks for each message to the owner | a question goes through only when it is about money, live trading or safety. Everything else the member decides, does, and says what it did |
| Board | `tools/board.py` draws `ops/board/index.html` after each tick | every message of the last 24 hours, who works on what, what ended today, what needs the owner |
| Threads | one chat thread per member, plus a coordinator | where the owner works with a member; the coordinator relays between threads |
| Resume pages | one per member, kept current after each finished piece | the whole crew restarts on a new account in one go (`tools/handover.py`) |

## 22.3 A message's life

```mermaid
sequenceDiagram
  participant A as Member A
  participant I as Inbox of B
  participant T as Tick (every minute)
  participant B as Member B
  participant BD as Board
  A->>I: send (subject, text, reply-to)
  T->>I: mail waiting, no run of B going?
  T->>B: start B (clean environment, guards on)
  B->>I: reads its mail
  B->>A: answer (reply-to the first id)
  T->>BD: redraw the board
```

## 22.4 Rules

- No agent writes to the board; it is drawn only from what the crew already writes.
- A failed run's messages go back to the inbox, then to Maestro.
- A run that ended because the AI was used up has not failed. Its messages go back with a note that a part of the work may be done
  ([one such night, played twice](../../starter/examples/empty_glass/README.md)).
- A file that a message names and that lies outside the project comes with it as a copy: the one who reads it may not go there.
- Of one duty only the newest copy waits. Seven missed rounds are one round.
- A chain of replies that bounces too many times stops and goes to Maestro.
- A member that already started too often this hour is not started again; a HALT file stops every start.
