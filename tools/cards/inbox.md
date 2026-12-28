# Card: inbox.py

- level: B
- level note: proposed by its builder on 6 Dec 2026; only the owner sets a level. A fault starts runs nobody asked for (cost, two members waking each other without end), starts a member while it already runs (records mix), or loses a message (a check never done, a duty never run). It changes no data, no result and no live service.

## Purpose
How the members talk to each other and get woken without anyone watching (the owner, 6 Dec 2026, 11:30-; Scribe every hour, Tidy
every hour after each tree snapshot, Nitpick waits for messages from STRATEGY or Tally). Each member and each reader
(STRATEGY, the desk, the owner) has an inbox folder; a message is one file dropped there by python3 tools/inbox.py send.
Every minute the Mac's scheduler runs python3 tools/inbox.py tick: it posts the scheduled duties as messages, and for
each member with mail and no run going, it starts that member once, through tools/start_agent.sh (the one door), with
the messages as its task. A member never starts another member: it only sends a message (guard_bash refuses tick to
every member, as it refuses start_agent.sh). The worst a fault could do: wake members in a loop, run one member twice
at once, or lose a message so a check is never done.

## Requirements
- R1: The tool shall write a sent message as one file in ops/inbox/TO/, whole or not at all (written under a hidden temporary name in the same folder, then renamed), named ID.md with id = SENT_UTC_FROM_<6 hex>, holding the lines From, To, Sent (UTC, from the clock), Subject, Id, Hops, Reply-to, Tries, then a blank line and the body; it prints the id.
- R2: The tool shall refuse a send (exit 2, nothing written) whose sender or receiver is not a member or reader in team.toml [inbox] or not letters, digits, - or _, whose sender is the owner (he speaks in the thread, never through a file) or the tick's own names (schedule, inbox), whose subject or body is empty, or whose body is over 64 KB.
- R3: The tool shall refuse a reply (exit 3, nothing written) whose hops (the replied message's hops plus one) would pass [inbox] max_hops, and say to write to maestro instead, so two members cannot wake each other without end.
- R4: The tool shall, at each tick, for each member in [inbox] members with messages waiting and no live run (its ops/run_locks/MEMBER.lock pid alive), move the waiting messages into a new task folder work/inbox-MEMBER-TICK_UTC/ (TASK.md naming each message, the files in its messages/), then start tools/start_agent.sh MEMBER TASK --night --prompt-file prompts/start_inbox.md in the background with its output and a last "rc=N" line in the task's HANDBACK.txt, and write a start line to ops/inbox/LEDGER.tsv; a member already running keeps its messages for a later tick; a reader's inbox is never started.
- R5: The tool shall start no run while ops/HALT exists, and no run of a member that already has [inbox] max_starts_per_hour start lines in the last 60 minutes of the ledger (a run that ended because the AI was away did no work and is not counted, R17); the messages wait, and a held line is written at most once an hour per member. A member named in [inbox] no_start_limit has no hourly cap (the owner, 7 Dec 2026, 13:58Z: builder and tester); it still runs once at a time.
- R6: The tool shall send each [[inbox.duty]] (a member, a text, and either every_hour_at = minute or daily_at = "HH:MM", UTC) once per slot, at the first tick at or after the slot's time and within [inbox] grace_minutes; a slot found later than that is never sent late: it is written as missed to the ledger and told to maestro in one message per tick. A duty's first tick writes an "on" line; slots before it are not missed (the inbox was not running then).
- R7: The tool shall, at each tick, close every started run whose HANDBACK.txt ends with rc=N: rc 0 is done; any other rc, or a run with no rc line, no live lock and started over [inbox] dead_minutes ago, is failed, and its messages go back to the inbox with Tries + 1, or, once Tries reaches [inbox] max_tries, to maestro's inbox as "not delivered" (to the desk's when maestro's own run failed), so no message is lost unseen. A member whose run failed is not started again in the same tick.
- R8: The tool shall run one tick at a time (a second tick while one runs exits 3 and changes nothing).
- R9: The tool shall, with list, print each inbox's waiting messages (id, from, subject) and each member's state (running, held, last start and how it ended).
- R10: guard_bash shall refuse python3 tools/inbox.py tick to every member, as it refuses tools/start_agent.sh (KG4); a send whose sender is not the member itself; and any shell write into ops/inbox (a redirection, or a write verb naming it), while send in its own name, list and reading its inbox stay open. (The file tools already write only where team.toml [crew.writes] lets a member, and no member's list holds ops/inbox.)
- R11: The tool shall start a member named in [inbox] rounds_only (it reads its mail at its rounds: the owner, 6 Dec 2026, 13:37Z, the members' learnings go to Archie through the evening and Archie curates them at once at its round) only when a duty from the schedule waits in its inbox; its other messages wait for that run and are moved into it with the duty.
- R12: The tool shall, at each tick after closing ended runs and while no run of the member is live, send each file in the folder [inbox] outbox names for a member with no shell (the owner, 6 Dec 2026, 15:30Z: Doc, Scout and Pixel get inboxes; Scout runs without a shell, so it cannot run send): a file whose first lines are To, Subject and optionally Reply-to, then a blank line and the body, is sent in that member's name with every check of send (R2, R3), then moved into the folder's sent/ (a ledger line outbox_sent); a file send refuses is moved into refused/ with a ledger line undelivered naming why, so no answer is lost unseen. Only files directly in the folder are read, never sent/ or refused/.
- R13: The tool shall refuse to run (tick, send, list: exit 2, nothing written) when a name is both in [inbox] members and readers, or an outbox is named for a name that is not a member, so a seat's mail never wakes a member of the same name.
- R14: The tool shall, for a member whose live session runs `python3 tools/inbox.py watch <member>` (as a monitor), print one line per new message (id, sender, subject, the id it answers), move it to ops/inbox/<member>/live_read/ and keep ops/live/<member>.alive fresh; the tick shall start no inbox run for a member whose .alive is under 3 minutes old, and starts it as before once it is older (9 Dec 2026: answers went to short inbox runs of the asker and never reached its live session).
- R15: The tool shall record a message sent with --ask (ops/inbox/ASKS.tsv) and every reply (ops/inbox/ANSWERS.tsv); at each tick, an ask with no answer after 15 minutes, or whose answer waits unread in the asker's inbox after 10 minutes, gives one alarm message to the asker and to [inbox] flow_to, written once in the ledger as ask_alarm; asks older than 2 days are not followed; a fault here never stops the tick.
- R16: The tool shall copy each file a message body names by an absolute path outside the crew folder (at most 5, each at most 2 MB) into ops/inbox/attachments/<stamp>_<sender>_<hex>/ and list the copies at the end of the body; a folder, a missing or larger file is listed as not copied (9 Dec 2026: a question named a file on the data drive, which the receiver could not open).
- R17: The tool shall, when tools/ai_away.py is there and says that a run ended because the AI was away (used up, or not answering; start_agent.sh ends with 75 when it did not even start), write the run as away and not as failed, put its messages back with Tries unchanged and one note that a part of the work may be done, start nobody but one member that asks again every look_again_minutes (the sentence often names a time, and that time is not always true: 20 Dec 2026), then, when that one is let in, start the others one after the other in the order of team.toml [ai_away] first, and send one round of a duty for all its slots that fell into that time. An error in tools/ai_away.py never stops the tick.
- R18: The tool shall refuse (exit 3) a message to the owner that asks for a decision, unless it is marked with a word of team.toml [inbox] owner_is_asked_about, as in "MONEY: may I buy it?" (tools/owner_ask_check.py; an empty list or no such program: everything may be asked), and write each question into ops/owner_asks/OWNER_ASKS.tsv; a plain notice always goes through.
- R19: The tool shall keep only the newest waiting copy of one duty in a member's inbox; the older ones go to ops/inbox/<member>/superseded/, one ledger line each, and are never deleted (12 Dec 2026).

## Design
- inputs: team.toml [inbox] (members, readers, max_hops, max_starts_per_hour, max_tries, grace_minutes, dead_minutes,
  claude_config_dir, outbox, [[inbox.duty]]); ops/inbox/NAME/*.md; each outbox folder's *.md; ops/run_locks/MEMBER.lock/pid; ops/HALT;
  ops/inbox/LEDGER.tsv; work/inbox-*/HANDBACK.txt
- outputs: ops/inbox/NAME/ID.md; ops/inbox/LEDGER.tsv (time, event, member, task, ids, detail);
  work/inbox-MEMBER-STAMP/ (TASK.md, messages/, HANDBACK.txt); started runs
- reads: the inbox folders, the run locks, the ledger, the hand-backs
- writes: ops/inbox/, work/inbox-*/ and the outbox folders' sent/ and refused/ only; what a started run writes is the member's
- clock: the clock, or --now <UTC> in tests; Sent and every ledger time are UTC; duty slots are UTC
- reuses: tools/run_lock.py (reads a member's lock; the tick's own lock is run_lock's take/release under the name
  inbox_tick), tools/start_agent.sh (every start, so the role's limits, its lock and its record hold), tools/team.py
  (team.toml). Not the conductor: it starts one fixed agent per job at the scheduled slots of its own launchd file, and
  holds every agent job until the owner sets a nightly dollar budget; the inbox wakes whichever member a message names,
  within a minute, on the subscription's runs, each capped by start_agent.sh ([usage] max_budget_usd).
- tests: --starter PROGRAM stands in for tools/start_agent.sh (tests only)
- also in the tick: after the duties and before the starts, the 15-minute flow check (tools/flow_check.py, its own card
  flow_check.md; off unless team.toml [inbox] flow_every_minutes is set); after the work, the owner's board (board.md)

## Hazards
- H1: start | done when it should not be | a member started while its run goes on: records and notes mix | guard: R4
- H2: start | done when it should not be | two members answer each other without end, runs pile up | guard: R3, R5
- H3: start | done when it should not be | a run started while the owner halted the lab, or past the hourly cap | guard: R5
- H4: start | done when it should not be | one message started in two runs (the move comes before the start) | guard: R4, R8
- H5: message | not done when it should | a message lost when its run died | guard: R7
- H6: send | done when it should not be | a half-written message read by a tick | guard: R1
- H7: send | done when it should not be | a crafted name writes outside ops/inbox | guard: R2
- H8: duty | done when it should not be | a duty sent twice in one slot, or a sleep's missed slots replayed in a burst | guard: R6
- H9: duty | not done when it should | a missed duty nobody hears of | guard: R6
- H10: start | done when it should not be | a member wakes another directly from its shell | guard: R10
- H11: send | done when it should not be | a member sends in another's name, or drops a forged message ("From: owner") into an inbox by hand, and the receiver acts on it | guard: R2, R10
- H12: start | done when it should not be | a member that should read its mail once a day woken by every message, one paid run each | guard: R11

- H13: send | not done when it should | a member with no shell answers nobody, so its sender waits for ever | guard: R12
- H14: send | done when it should not be | an outbox file is sent twice, or sent while the member is still writing it | guard: R12
- H15: start | done when it should not be | a seat's question wakes the member of the same name (Tidy's ask to the SCOUT seat starts Scout) | guard: R13
- H16: message | done when it should not be | the AI is used up, so every run fails at once: each message is given up after two tries and handed to the next member, who cannot run either (9 Dec 2026, six members in four minutes) | guard: R17

## Review
