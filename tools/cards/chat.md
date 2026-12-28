# Card: chat.py

- level: B

## Purpose
The chat tab's runner (book chapter 50): one question, one read-only turn behind the lock (chat_hook.py), every
number of the answer traced, an untraced number marked on the screen. A fault shows the owner a number no table holds as
if it did, or lets a turn run without the lock; the tracer and the lock stand behind it.

## Requirements
- R1: The tool shall write the lock's policy from team.toml (the desk, the data root, the window working_first to working_last, [chat] read_cmds) and run the turn with that hook on every tool, no other settings, no MCP server and a spending cap.
- R2: The tool shall remove every ANTHROPIC_* and *_API_KEY variable and CLAUDECODE from the turn's environment.
- R3: The tool shall trace every number of the answer and, when one is not traced, ask once more in the same session with the tracer's reasons, trace the new answer and keep both.
- R4: The tool shall draw the answer with each traced number in a span naming its cell, a number whose cell holds another value marked WRONG and any other untraced number marked UNTRACED, each with the tracer's reason.
- R5: The tool shall append the question, the answer, the trace, the tool calls and the cost to HOME/chat/THREAD.jsonl and exit 0 only when every number is traced.

## Design
- inputs: the question; --data (the tables), --home; team.toml [chat] model, max_budget_usd, read_cmds and [data] working_first, working_last; docs/DATA_DICTIONARY.tsv
- outputs: HOME/chat/THREAD.jsonl, HOME/chat/policy.json, HOME/chat/claude_settings.json; the answer and its trace printed
- reads: team.toml, the dictionary; the turn reads only what the lock allows
- writes: HOME/chat/ only
- clock: the turn's start time on each record
- reuses: trace_numbers.trace_answer, chat_hook.py (as the hook)

## Hazards
- H1: run a turn | done when it should not be | a turn without the lock, or on an API key, reads or bills what it must not | guard: R1, R2
- H2: show a number | done when it should not be | an untraced number reaches the owner unmarked | guard: R3, R4
- H3: rewrite an answer | done when it should not be | the second turn changes a number and the first is lost | guard: R3, R5

## Review
