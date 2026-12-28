# Card: board.py

- level: A
- level note: proposed by its builder on 6 Dec 2026; only the owner sets a level. A fault hides or misplaces an item on the owner's page; no decision rests on the page alone: the ledger (ops/inbox/LEDGER.tsv), the messages, the hand-backs and Maestro's reports stay the record, and the morning and evening reports read them directly.

## Purpose
The owner's one page to see the team work (the owner, 6 Dec 2026, 12:51-). It is drawn by a program from what the team
already writes: no agent writes to it or updates it. Each tick of tools/inbox.py draws it again, so it is at most a
minute old. The worst a fault could do: a message, a failed run or a missed duty the owner never sees on the page.

## Requirements
- R1: The tool shall show every message sent today (the owner's day: team.toml [inbox] time_zone, UTC when unset) that is in any inbox folder (ops/inbox/NAME/) or inbox task folder (work/inbox-*/messages/), newest first, each with its time (the owner's zone), sender, receiver and subject, and its whole body behind a click.
- R2: The tool shall show, in Waiting, each message in a member's inbox folder (not a reader's), with sender, subject and the time it was sent.
- R3: The tool shall show, in Working, each member whose run lock (ops/run_locks/MEMBER.lock) holds a live pid, with its task and since when; for an inbox task, the subjects of its messages. A lock whose pid is gone is not working.
- R4: The tool shall show, in Done today, each run that ended today: an inbox run from its ledger line (done or failed, with its rc), its hand-back's "Result:" line (or "no Result line"), and its refused steps counted from its record by tools/session_record.py; and every other run whose record (work/*/records/*.jsonl) started today, with its member, task and refused steps.
- R5: The tool shall show, in Needs you, every ledger line of today that is failed, held, missed, undelivered or halt, each gap of the evening learning check (learning_gap, card learning_check.md) and each error of the flow or learning check (flow_error, learning_error); each message waiting in the owner's inbox; each incident file of today (ops/incidents/<YYYY-MM-DD>_*.md) by its title line; and ops/HALT when it exists.
- R6: The tool shall show each member of team.toml [inbox] members with its state (working or idle), its last run and how it ended, and its next duty time (the owner's zone) from [[inbox.duty]], or "messages only".
- R7: The tool shall write the page whole or not at all (a temporary file in the same folder, then a rename); when it cannot draw the page, it leaves the last page and says why on stderr, and the tick goes on.
- R8: The tool shall print stored text only, escaped as HTML, so a message body never runs as code in the browser; its only numbers of its own are counts of the items it lists.
- R9: The tool shall write, in the page, the time it was drawn; the open page reloads every 30 s and, when the drawn time is more than 3 minutes old by the browser's clock, says "STALE" with the drawn time at the top.
- R10: The tool shall write each card in the owner's words, never in codes: what the member was asked, as the duty's title (team.toml [inbox.duty] title; its name with spaces when it has none) or "<Sender> asked: SUBJECT" for a message, and for a run started by hand its task's title (the first line of work/TASK/TASK.md without its code and date); member and sender names capitalized, the clock as "the clock" and the owner as "you"; the refused steps only when there are any, as "N steps blocked by the rules"; a missing Result line as "no summary written"; each Needs you line as a sentence; and today's incident notes about the same thing (the same file name but for its date and a last _LETTER) folded into one card that says how many notes there are and shows the newest one's title. Task folders, message ids and file paths stay on the page only inside a card the owner opens (or in its hover text), never on its face.

- R11: The tool shall show, in Changed today, each line of today in ops/changes/LEDGER.tsv (tools/crew_change.py: applied, back, kept, worse) in words: what changed and for whom, why (from the change's file), and inside it the files changed, the evidence and the git commit; a change that was worse the day after and could not be taken back is also in Needs you. When there is none, it says Maestro changed nothing today.
- R12: The tool shall show, in Needs you, each question Tidy asked a seat about its files (ops/tidy/asks/ASK_SEAT_STAMP.tsv) that is over a day old and still has folders there that no YES or KEEP file of that seat (approved/tidy/) names: the seat, how many folders, their GB, since when (card test_done.md: a seat marks each finished test, and what it leaves off its list is Tidy's question).
## Design
- inputs: team.toml [inbox]; ops/inbox/LEDGER.tsv; ops/inbox/NAME/*.md; work/inbox-*/ (TASK.md, messages/*.md,
  HANDBACK.txt); ops/run_locks/MEMBER.lock/ (pid, task, since); work/*/records/*.jsonl (file name: start, member);
  ops/incidents/DAY_*.md (first line); ops/HALT; ops/changes/LEDGER.tsv and ops/changes/{applied,back}/ID.toml; ops/tidy/asks/ASK_*.tsv and
  approved/tidy/{YES,KEEP}_*.tsv
- outputs: ops/board/index.html (one self-contained page: its style inside, light and dark by the browser's setting)
- reads: the files above only; writes: ops/board/ only
- clock: the clock, or --now <UTC> in tests; "today" is the day of now in team.toml [inbox] time_zone (UTC when unset);
  times shown in that zone
- reuses: tools/inbox.py (read_msg, ledger_rows, cfg, running), tools/session_record.py (refusals), tools/run_lock.py
  (_read, _alive). Not the screen (screen/): its number tracer judges market numbers and rejects free text with digits,
  and it needs a server; this page is a file the browser opens.
- called by: python3 tools/inbox.py tick, after its work (a failure is printed and the tick ends as it would have);
  by hand: python3 tools/board.py [--now <UTC>]

## Hazards
- H1: message | not done when it should | a message sent today missing from the page | guard: R1
- H2: working | done when it should not be | a dead run shown as working, the owner waits for nothing | guard: R3
- H3: needs you | not done when it should | a failed run, a missed duty or an incident not shown | guard: R5
- H4: page | done when it should not be | a half-written page shown | guard: R7
- H5: page | done when it should not be | a message body runs as code in the owner's browser | guard: R8
- H6: page | done when it should not be | an old page looks current after the clock stopped | guard: R9
- H7: tick | not done when it should | a board fault stops the tick, so nobody is woken | guard: R7
- H9: changed today | not done when it should | Maestro changes a member's role and the owner never sees what, why or how to find it | guard: R11
- H10: needs you | not done when it should | a seat's test files sit on the disk for days because nobody answered Tidy, and the owner never hears of it | guard: R12
- H8: page | too long or too short | the owner cannot tell what a card means: folder names, ids and codes on its face, the same incident ten times | guard: R10

## Review
