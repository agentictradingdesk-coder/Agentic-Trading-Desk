# Card: crew_change.py

- level: B
- level note: proposed by its builder on 6 Dec 2026; only the owner sets a level. A fault could let a change loosen a member's rule or break a duty; the hooks, the settings, the programs, the data, the never lists and every limit are outside its reach whatever it is asked, each change is one git commit the owner can see on the board and take back, and the morning checks still run.

## Purpose
Let Maestro make the crew's changes itself. What a day showed (a rule a member broke, a duty that came too late, a step a role leaves out) becomes a change to a member's role, a duty, the start message or a skill: applied by this program from Maestro's change file, kept as a version with its reason and the file that proves it, shown on the owner's board, and taken back by the program when the day after it is worse than the day before. What stays the owner's (he was told on 6 Dec 2026, 14:15Z): the never-delete list, the safety guards, the held-back months, live trading and pushes.

## Requirements
- R1: The tool shall, with apply ID, read ops/changes/proposed/ID.toml (the guard lets only Maestro write there): id (letters, digits and -, the same as the file name), what, why, member (a member of team.toml [inbox] members, or "crew"), evidence (one or more lab paths, each existing), and one or more [[edit]] blocks, each with file and either replace and with (the old text, found exactly once in the file) or add (text appended at the file's end).
- R2: The tool shall refuse (exit 2, nothing written) an edit to any file but a member's role file (.claude/agents/MEMBER.md, below its front matter), prompts/start_inbox.md, a skill (.claude/skills/NAME/SKILL.md) or team.toml inside one [[inbox.duty]] block (its title, text, every_hour_at or daily_at); and an edit whose replaced text holds a limit (never, refuse, only the owner, BLOCKED, may not, must not, do not), so that a change can add or sharpen a rule and never take one away.
- R3: The tool shall check before writing that a changed team.toml still loads and differs only in duties' titles, texts (words, never empty) and times (a minute 0-59, or HH:MM), and that every touched role file keeps its front matter; refuse a change while any of its files has changes not committed in git; and write every file of a change whole or none (each to a temporary file, then renamed; on any failure, the git commit too, every file put back).
- R4: The tool shall commit an applied change in git (its files only), with "crew change ID (Maestro): what. Why: why. Evidence: paths" as the message, write one line in ops/changes/LEDGER.tsv (time, id, member, event applied, the commit, what) and move the change file to ops/changes/applied/.
- R5: The tool shall, with back ID --why TEXT, revert the change's commit (git revert) when none of its files changed since, write a "back" ledger line with the why, and refuse (exit 2) a change whose files changed since (taking it back would undo a later change too).
- R6: The tool shall, with judge, for each applied change not yet judged whose commit is at least 24 hours old, count for its member (every member for "crew") the failed runs, held lines and runs with no Result line in ops/inbox/LEDGER.tsv and the refused steps in the members' records (tools/session_record.py) in the 24 hours before the change and the 24 hours after it; take back (R5) a change whose after count is greater, with the two counts as its why; and write "kept" with the two counts for the others. Each change is judged once.
- R7: The tool shall, with list, print each change with its state (applied, kept, back) and time, what and member.

## Design
- inputs: ops/changes/proposed/ID.toml; the files it edits; team.toml [inbox] members; ops/inbox/LEDGER.tsv; work/*/records/*.jsonl (refusals); git
- outputs: the edited files, one git commit per change (and one per take-back); ops/changes/LEDGER.tsv; ops/changes/applied/ID.toml
- reads: the files above only; writes: the allowed files of R2, ops/changes/ and the git history
- clock: the clock, or --now UTC in tests; a change's time is its ledger line's
- reuses: tools/inbox.py (cfg, ledger_rows, parse_iso, iso), tools/session_record.py (STAMP, refusals), git
- called by: Maestro, in its evening round (judge first, then apply for each change it wrote); the owner by hand (back, list)
- shown by: tools/board.py, "Changed today", from ops/changes/LEDGER.tsv

## Hazards
- H1: apply | done when it should not be | a change takes a limit out of a role, or reaches a hook, a setting, a program, the data or a never list | guard: R2
- H2: apply | done when it should not be | a half-applied change leaves one file new and another old, or a broken team.toml stops every duty | guard: R3
- H3: apply | done when it should not be | a change mixed with someone's uncommitted work, so its commit or its take-back carries what was not the change | guard: R3, R5
- H4: judge | not done when it should | a change that made the next day worse stays in force | guard: R6
- H5: judge | done when it should not be | a change taken back twice, or a later change undone with it | guard: R5, R6
- H6: apply | not done when it should | a change made with no reason or no evidence, which nobody can check later | guard: R1, R4

## Review
