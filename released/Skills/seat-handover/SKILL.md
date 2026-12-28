---
name: seat-handover
description: The one handover and takeover protocol for every volat-agent seat and sub-agent. Use at the start of every session, after any context compaction or "continue", after an account switch, when blocked, after every step (update STATE), and before stopping. Replaces the reading lists of START_HERE, seat-takeover sections 1-3 and the volat-team-start handover parts.
---

# Seat handover and takeover (V1.5 candidate, 5 Nov 2026; exact release verdict and bundle manifest required)
why: team/RESEARCH/plans/PLAN_HANDOVER_IMPL_20261105.md (started on the owner's word of 5 Nov; GPT approves releases of this skill).
Set one verified absolute BUNDLE_ROOT to the chosen bundle folder, and export HANDOVER_ROOT as the absolute forensics metadata root. All checker and tool commands below use that same BUNDLE_ROOT; do not verify an installed copy and execute a different checkout copy. For example, after selecting the intended root: `T="$BUNDLE_ROOT/scripts/handover_v1.py"`. HANDOVER_ROOT identifies external seat/board metadata, not the code bundle.

Tool: `T="$BUNDLE_ROOT/scripts/handover_v1.py"` with exported HANDOVER_ROOT (run from the forensics folder). Tests: `python3 -B team/SKILLS/seat-handover/scripts/test_handover_v1.py` prints `RESULT ALL PASS`.

STATE_EVENTS.jsonl is the full state-change journal, written before its STATE projection. DECISIONS.tsv, OPS.tsv, INBOX.tsv, AGENTS_LIVE.tsv and WAKEUPS.tsv retain their own obligations; STATE_EVENTS alone does not reconstruct those tables. Event chains and payload hashes are checked; corrupt or torn records require reconciliation and never justify silent rollback. STATE.json is its current projection (at most 3,072 bytes) and agent.json is kept in step for old readers (those readers are not yet re-validated). Change them only with the tool. Everything that changes by itself (runner jobs, running agents, wake-ups, board requests) is read live by takeover, never typed into STATE. Agents and wake-ups are what the seat recorded, not observed: check one before trusting it.

Use the exact accepted bundle named by BUNDLE.json, not the highest version filename. This candidate is not approved merely because its files exist. Run all state writes on the Mac through the established host execution route; cross-VM shared-filesystem locking is not qualified. Remote agents may read a connected folder, but must not run competing state writers directly on VM mounts.

For a genuinely new logical session allocate a unique identity once: `export HANDOVER_SESSION="<SEAT>-<model>-$(date -u +%Y%m%dT%H%M%SZ)-$(python3 -c 'import uuid; print(uuid.uuid4().hex)')"`. Preserve it through compaction and outgoing handover. Never replace your current identity on sign-off or copy another session's identity from ACTIVE_AGENT. If your identity is lost, stop writes and reconcile ownership. Every write is fenced once the seat is signed on.

## 1. Every step
- A result or a change of plan: `python3 $T state set <SEAT> <field> '<value>'` (JSON or text; the tool stamps the time and logs the change).
- An owner decision: `python3 $T state decide <SEAT> "<his exact words>" <utc>`. No longer in force: `state supersede <SEAT> <id> "<by>"`. The brief lists every decision IN_FORCE; consult the full DECISIONS.tsv row when its displayed text is shortened.
- A sub-agent: `agents register <SEAT> <SEAT3>-A<n> "<brief path sha16>"`, then `agents report|done|lost <SEAT> <id> "<text>"`.
- A wake-up: `wakeup add <SEAT> <id> <fire_utc> "<purpose>"`; `wakeup done <SEAT> <id>` when it fired. A promise needs a wake-up.
- Before a runner submit: `op intent <SEAT> <SEAT3>-OP<n> "<what>"` and put `# OP: <SEAT3>-OP<n>` alone on a line of the job text; after: `op done <SEAT> <id> <job>`. The brief shows each operation as its job, IN_DOUBT (no job: check the runner, never resubmit blindly) or CONFLICT (two jobs: ask the lead).
- A board request answered: `inbox done <SEAT> <id> "<receipt>"`. Every line naming your seat or ALL in any FOR list stays pending, whatever its age, until marked done. `inbox list <SEAT>` shows them all in full.

## 2. Takeover (new agent, new account, resume) and after ANY compaction or "continue"
1. `python3 $T takeover <SEAT>`: read the brief. It writes nothing. Mandatory parts are never cut; if it is over 12 KB it says so at the top. Do not read whole folders or old handovers.
2. Live checks first: a finished job, an agent report or a fired wake-up decides the next step, not the plan.
3. Write this read-back file (7 lines), then `python3 $T readback <SEAT> <file>`:
   ```
   state: <the STATE sha16 printed in the brief header>
   goal: <the goal id from the brief> <the owner words, short>
   task: <task id>
   next: <STATE.next.command, exactly>
   live: <every live job and agent id, comma separated, or none>
   closed: <every closed item exactly as in STATE, separated by " | ">
   probe: <letter>
   ```
   MISMATCH: stop dependent actions and read the brief again; metadata diagnosis and separately authorized independent work need not wait. A missing or changed link blocks the read-back (keys starting `hist` are history and do not). If STATE itself is wrong, ask the lead or the owner.
4. `python3 $T takeover <SEAT> --signon` (refused if another session owns the seat, or if STATE or the live jobs and agents changed since your read-back; `--force-gone "<reason>"` only when the owner is truly gone). Post `<UTC> <SEAT> RESUMED from STATE <sha16>: first step <command>`.
5. Smoke: inspect the scope before executing the shell line printed by `python3 $T state receipt <SEAT>`. The line uses bash pipefail so a failed pipeline stage remains a failure. Direct file paths and local Python -m entry points are hashed. Declare every indirect code/input dependency as exact file paths in smoke.dependencies; this is not automatic transitive-import proof. If the owner stopped runs, or the smoke is forbidden, failed or unavailable, do not execute the dependent first action. Reuse only a matching valid receipt whose dependency scope is complete, otherwise hand over INCOMPLETE/BLOCKED/FAILED with the reason. A synthetic PASS echo is never evidence of a real result.
6. The first action only through the gate: `python3 $T gate <SEAT> "<STATE.next.command>"`. It requires your sign-on and a matching successful smoke receipt. It refuses another command, an expired token, unrecovered journal changes, a changed STATE or rule pack, UNKNOWN runner, unresolved stop/hold, new board requests, blocking links and uncertain operations. --read-only is not a capability. The tool permits only its explicitly constructed metadata argv (same-seat inbox list, dry takeover, state check, or literal grep on one board) under an ordinary work hold or UNKNOWN runner. Explicit global/read prohibitions still refuse. These diagnostic actions retain all pending requests and grant no task execution authority. The executable hash is bound at readback; a tool change requires a new readback. An exact keyed runner status can show a terminal job despite a stale RUN placement; the queue is never modified. It durably records an operation intent before execution. The same state/next identity cannot execute twice, even after another readback; reconcile an interrupted action, then record the next state transition. This gate is cooperative first-action enforcement, not a sandbox for all shell commands or a replacement for runner authorization.
Redo the checks after every compaction while retaining the logical session identity. An already consumed first action is not replayed: review its operation/result, update STATE to the actual next step, then read back again. A summary keeps words, not current verification. Any mandatory refusal stops dependent steps.

## 3. Blocked
`state block <SEAT> "<reason>"`; ask within 30 minutes (STATE.if_blocked) with a board line containing ASK; only repair the blocker meanwhile. Switch work only with the owner's or the lead's quote: `state set <SEAT> task.aim '<new aim>'` with that quote, then `state unblock <SEAT>`.

## 4. Stopping (end of session, account switch, near the context limit)
`state close <SEAT> --status READY --smoke-receipt <the receipt from step 5>` (the receipt must name this seat, task, revision and smoke command plus its dependency hashes, end `rc 0`, show the expected text, and be under an hour old). Failed or blocked work hands over too: `--status FAILED|BLOCKED|INCOMPLETE --reason "<why>"`. Close needs today's journal entry and no live agent silent for 30 minutes; it never runs shell text from STATE. It logs the sign-off and frees the seat.

## 5. Seats (team/SKILLS/seat-handover/SEATS.tsv; core = the owner's 8)
| kind | seats | smoke (reproduce) | extra live checks |
|---|---|---|---|
| lead | STRATEGY | the last score or the handover tests | agents, wake-ups, owner question |
| desk | SCOUT | the desk test suite | trial status, GPT HOLD lines |
| builder | LIVE4, LAYERS, UI, DSK | the tool selftest | runner jobs, installs |
| checker | LAB4 | the metric check selftest | open meaning checks |
| reviewer | GPT (approves seat-handover releases) | rerun the last check | asks on every board |
| docs (not core) | DOCS | `python3 $T index check` | dead links |
| sub-agent | <SEAT3>-A<n> | its prereg and last TRIED row | none: it reports to its lead |

## 6. A seat with no STATE.json yet, and seats that sleep
- `takeover <SEAT>` on a seat without STATE.json prints a MIGRATION BRIEF: a draft STATE filled from its agent.json and newest handover, with `FILL:` where only the seat knows. Replace every `FILL:`, then `state init <SEAT> <file>` (refused while any `FILL:` is left; never overwrites). Then `state decide` each dated owner instruction and post `<UTC> <SEAT> MIGRATED STATE <sha16>`.
- Migration-only read marking: `inbox baseline <SEAT> <utc of your last full board read> "<receipt>"` marks older non-stop requests SEEN, never DONE. Stops and holds stay unresolved. Normal handovers use explicit per-ID completion or supersession evidence through inbox done; reading a request does not answer it.
- A sleeping seat loses nothing: its requests wait with no age limit. `drift --post` (owner cadence every two hours, only changed flags posted to hb/DRIFT.txt; the command does not install a scheduler) flags `WAKE <SEAT>` when a request has waited over 60 minutes and the seat has not posted since, and `MIGRATION PENDING` while it has no STATE.json. The lead or the owner wakes that seat.

## 7. Rules packs (learning loop)
The brief loads only packs listed in team/RESEARCH/PROCESS/RULES_APPROVED.tsv (stage, seats, path, sha256, approved_by, utc) whose exact verified bytes are displayed and bound to readback/gate; approvers are STRATEGY and GPT (the owner 5 Nov 09:34). Candidate RULES files are never instructions.

## Never
Keep state anywhere but the tool's files; type a time; treat UNKNOWN (runner unreachable, no rc line) as success; work on a seat another session owns; read folder trees (use team/INDEX.md and where_v2); edit STATE.json by hand. `state check` diagnoses drift. `state recover` replays a verified full journal head and refuses corruption or rollback; it is not permission to erase contradictory evidence.


Exact bundle check (read only): `python3 -B "$BUNDLE_ROOT/scripts/verify_bundle.py" --root "$BUNDLE_ROOT" --acceptance-sha256 <FULL_HASH_FROM_ACTUAL_GPT_RELEASE_BOARD_LINE>`. A colocated acceptance file alone is not authority. `--candidate` checks bytes for review only and never authorizes adoption. Until final RELEASE_OK, the separately pinned diagnostic retry receipt remains the narrow authority for the affected incoming seats.


Verifier bootstrap: before executing verify_bundle.py, compare its full SHA256 using a trusted hash utility with the verifier hash on the actual GPT release board line. Do not obtain that expected hash solely from the bundle you are checking. For example, from the forensics root:
```sh
python3 -c 'import hashlib,sys; sys.exit(0 if hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest()==sys.argv[2] else "VERIFIER HASH MISMATCH")' "$BUNDLE_ROOT/scripts/verify_bundle.py" <FULL_VERIFIER_HASH_FROM_GPT_BOARD>
```
Stop on mismatch. Only then execute verify_bundle.py with the independently pinned full acceptance hash. This bootstrap protects against a modified verifier falsely reporting success; it still relies on the trusted local Python runtime and actual reviewer communication.
