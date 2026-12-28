# Card: chat_hook.py

- level: C

## Purpose
The chat's lock (book chapter 50): the PreToolUse hook that decides every tool call of a chat turn, outside the
model. A fault lets the chat write, run a job, read the held-back months or the owner's settings: the one guard that
does not depend on the model's good manners. Nothing stands behind it but the lab's own settings.

## Requirements
- R1: The tool shall allow Write and Edit only inside the chat's desk folder.
- R2: The tool shall allow Read, Glob and Grep only inside the desk or a data root, never on a name carrying a month outside the window, never on a name like a secret or a settings file.
- R3: The tool shall refuse a Glob or Grep on a folder, and a read command naming a folder, when any file or folder under it fails a direct read's rules of R2 (its real path inside the desk or a data root, no name like a secret or a settings file, no month outside the window), naming it, and a pattern that leaves the folder; a linked folder's entries are checked too, and a folder that cannot be listed whole is refused.
- R4: The tool shall allow Bash only for one command of [chat] read_cmds, with no shell metacharacter, its options only from that command's short list in the tool (OPTIONS; a command with no list takes none), every other argument checked as a path as in R2 and R3, and a listing with no folder (ls with no path) checked as a listing of the desk it runs in (R3); a month is read only below the allowed folder, never from the folder's own name.
- R5: The tool shall refuse every other tool, and refuse on any error, each refusal with its reason; the chat's settings (tools/chat.py write_policy) run it with onFailure "block", so a lock that gives no decision blocks the call.

## Design
- inputs: the policy JSON (own_dir, data_roots, month_from, month_to, read_cmds); stdin: the hook's JSON (tool_name, tool_input)
- outputs: stdout: the hook decision (permissionDecision allow or deny, permissionDecisionReason)
- reads: the policy, the folders a search would read (names and where links lead, never the contents)
- writes: nothing
- clock: none
- reuses: nothing (it must run alone, fast, with no import from the lab)

## Hazards
- H1: allow a write | done when it should not be | the chat changes the lab, its tools or its own lock | guard: R1, R5
- H2: allow a read | done when it should not be | the chat reads the held-back months, the owner's settings, a file named like a secret or reached by a link inside a searched folder, a file an option names, or a name a listing with no folder shows | guard: R2, R3, R4
- H3: allow a command | done when it should not be | the chat installs, pushes, deletes or starts a job | guard: R4, R5
- H4: refuse a read | done when it should not be | a date in a folder's own name blocks every allowed read | guard: R4
- H5: fail open | done when it should not be | a malformed request is allowed | guard: R5

## Review
