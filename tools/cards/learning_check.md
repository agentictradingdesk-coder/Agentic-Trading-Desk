# Card: learning_check.py

- level: A
- level note: proposed by its builder on 6 Dec 2026; only the owner sets a level. A fault hides, or invents, a gap in the evening learning loop on the owner's board; no data, result or rule depends on it, and the notebooks, the journal and Maestro's recap are files anyone can open.

## Purpose
Make the evening learning loop checkable. Once a day, after Maestro's evening round, a program looks for what the loop should have left (each member's learnings sent to Archie, each member's notebook changed, Archie's journal, Maestro's recap) and writes each gap as a ledger line that the owner's board shows under Needs you. Nothing depends on a member remembering.

## Requirements
- R1: The tool shall run once a day, from the inbox tick, at the first tick at or after team.toml [inbox] learning_check_at (HH:MM UTC; unset turns it off), never twice for one day (its "learning" ledger line), and not under ops/HALT.
- R2: The tool shall, for each member of [inbox] learning_members that worked today (UTC day; a start line in ops/inbox/LEDGER.tsv for other messages than its evening review duty alone, or a record of a run started by hand), find a gap when it sent Archie no message whose subject starts with "learnings:" today, and when its notebook (.claude/agent-memory/MEMBER/MEMORY.md) was not changed today.
- R3: The tool shall find a gap when any learnings were sent today and Archie's journal (lessons/JOURNAL/YYYY-MM-DD.md) is missing, and when Maestro's recap (reports/evening/YYYY-MM-DD.md) is missing.
- R4: The tool shall write each gap as one "learning_gap" ledger line (the member, a plain sentence) and one "learning" line with the day and the count; the owner's board shows each gap under Needs you.
- R5: The tool, run by hand (python3 tools/learning_check.py [--now UTC]), shall print the gaps it would find and write nothing; an error inside it (a learning_check_at that is not HH:MM too) is printed and written as one "learning_error" line of the day, and the tick goes on; when the check cannot even load, the tick writes a learning_error line at most once an hour.

## Design
- inputs: team.toml [inbox] (learning_check_at, learning_members, duty); ops/inbox/LEDGER.tsv; ops/inbox/archie/*.md and work/inbox-archie-*/messages/*.md; .claude/agent-memory/MEMBER/MEMORY.md (modification time); work/*/records/*.jsonl (names); lessons/JOURNAL/; reports/evening/
- outputs: "learning_gap" and "learning" lines in ops/inbox/LEDGER.tsv
- reads: the files above only; writes: through tools/inbox.py log only
- clock: the tick's now, or --now UTC in tests; "today" is the UTC day of now
- reuses: tools/inbox.py (cfg, ledger_rows, read_msg, parse_iso, iso, log, BOX), tools/session_record.py (STAMP)
- called by: tools/inbox.py tick (_work), after the flow check; by hand: python3 tools/learning_check.py [--now UTC]

## Hazards
- H1: gap | not done when it should | a member that worked and sent no learnings, or left its notebook as it was, never seen | guard: R2, R4
- H2: gap | done when it should not be | a member that did not work today, or whose only run was its review, called a gap every day | guard: R2
- H3: check | done when it should not be | the check written twice a day, so the board shows each gap twice | guard: R1
- H4: tick | not done when it should | an error in the check stops the tick | guard: R5
- H5: board | done when it should not be | a broken check writes an error line every minute, so the owner's board drowns in them | guard: R5

## Review
