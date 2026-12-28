# Card: flow_check.py

- level: A
- level note: proposed by its builder on 6 Dec 2026; only the owner sets a level. A fault lets Maestro miss, or hear twice, that something in the crew's flow is off; no decision rests on it alone: every failed, held, missed and undelivered line is still in the ledger and on the owner's board (tools/board.py, Needs you), and Maestro's evening marks read the ledger directly.

## Purpose
Keep the crew's work flowing between the owner's looks (approved 13:39:07Z). Every
15 minutes a program, not an agent, looks at what the crew already writes; only when something is off does it send
Maestro one message listing it, so Maestro is woken (and paid for) only when there is something to chase. The worst a
fault could do: a stuck message, a failed run or a missed round that waits until the owner or the evening marks see it.

## Requirements
- R1: The tool shall run once per slot of team.toml [inbox] flow_every_minutes (slots at whole multiples of it in the hour, UTC; 0, the default, turns it off, so a lab that never set it sees no change), from the inbox tick, after the tick's duties are sent and before members are started, and write one ledger line per slot it checked ("flow", the slot, how many things it found). A slot already checked is never checked again; after a gap (the tick stopped), only the newest slot is checked, over the whole gap. Under ops/HALT it does not run.
- R2: The tool shall find, in the window from the previous check (its ledger line; on the first check, one slot back; at most 24 hours back) to now, each of: a message in a member's inbox (ops/inbox/MEMBER/, team.toml [inbox] members) whose waiting passed flow_waiting_minutes (default 30) inside the window; a ledger line that is failed or held; an inbox run that ended done in the window with no "Result:" line in its hand-back (work/TASK/HANDBACK.txt); and an incident note (ops/incidents/*.md) written or changed in the window. Each thing is told in exactly one window, so it is told once. A missed duty and a message not delivered are not told again: the tick sends them to Maestro the moment it writes them (card inbox.md R6, R7).
- R3: The tool shall send, when it found anything that is not about Maestro itself, one message from "inbox" to team.toml [inbox] flow_to (default "maestro"), subject "flow: N things off since the window's start, HH:MMZ", its body one line per thing: what is off, whose, since when, and the file or ledger line that shows it. When it found nothing, it sends nothing, and Maestro is not woken.
- R4: The tool shall never wake Maestro about Maestro (H1): a thing whose member is flow_to (its failed run, a waiting message to it, its run with no Result line, its held line) is written in the ledger line's count only, not sent; the board's Needs you and the desk see it.
- R5: The tool shall read only and write only the one message (through tools/inbox.py post) and its ledger line; an error inside it is printed and written as a "flow_error" ledger line, and the tick goes on; when the check cannot even load, the tick writes a flow_error line at most once an hour (so a broken check never floods the ledger and the owner's board).
- R6: The tool, run by hand (python3 tools/flow_check.py [--now <UTC>]), shall print what it would find for the window ending now and send nothing, write nothing.
- R7: The tool shall, while the AI is away and while one member starts after the other when it is back (tools/ai_away.py), write its ledger line with nothing found and send nothing: what waits then is not stuck. The next window starts there.

## Design
- inputs: team.toml [inbox] (members, flow_every_minutes, flow_waiting_minutes, flow_to); ops/inbox/LEDGER.tsv;
  ops/inbox/MEMBER/*.md (Sent); work/TASK/HANDBACK.txt; ops/incidents/*.md (modification time, first line)
- outputs: one message in ops/inbox/FLOW_TO/ (only when something is off); one "flow" ledger line per checked slot
- reads: the files above only; writes: through tools/inbox.py (post, log) only
- clock: the tick's now, or --now <UTC> in tests; a window is (previous check, now]: an event exactly at the previous
  check's time belongs to the previous window
- reuses: tools/inbox.py (cfg, ledger_rows, read_msg, parse_iso, iso, post, log, BOX)
- called by: tools/inbox.py tick (_work), after send_duties and before the starts, inside the tick's lock; by hand: python3
  tools/flow_check.py [--now <UTC>] (prints, sends nothing)
- Maestro's side (its role file, .claude/agents/maestro.md): for each line of a flow message, chase the member with one
  message (what is off, what to do), or send labowner (the lab owner) one message when no member can, and the owner only for money, live trading, data at risk or a paste only he can run (8 Dec 2026); never the same chase twice in
  a day; its hand-back's Result line says what it chased.

## Hazards
- H1: wake Maestro | done when it should not be | a check about Maestro's own run (failed, or ended with no Result line) wakes it every 15 minutes for ever, a loop on the owner's account | guard: R4
- H2: tell a thing | done when it should not be | a waiting message or a ledger line on the edge of two windows told at every check, or twice | guard: R2
- H3: tell a thing | not done when it should | a thing on the edge of two windows told in neither | guard: R2
- H4: check | done when it should not be | after the tick stopped for hours, one check per missed slot floods Maestro | guard: R1, R2
- H5: tick | not done when it should | an error in the check stops the tick, so no member is woken | guard: R5
- H6: wake Maestro | done when it should not be | the first check after it is switched on tells all of today, or a check with nothing off wakes Maestro and costs a run | guard: R2, R3
- H7: wake Maestro | done when it should not be | the AI was away for hours, and every message that waited is told as stuck | guard: R7

## Review
