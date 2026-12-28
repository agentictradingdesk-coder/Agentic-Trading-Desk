# How the test lab keeps moving (8 Dec 2026)

Why: no seat or tool may get stuck; every case has a way forward, and this is proven to work.

Two programs do this with no AI and nobody awake: the **watchdog** wraps every crew run, and the **flow guard**
(`testlab/keeper/flow_guard.py`) runs every minute from the crew's own tick. A case the programs cannot answer goes to the lab
owner (the TESTLAB seat); if nobody takes it within 20 minutes, the **night lab owner** (crew member `labowner`) is started on it.
the owner is asked only for a choice that changes his goal, once, with a recommendation, and every other tool keeps going.

| # | Stuck | How it is seen | The answer | Who | How fast |
|---|---|---|---|---|---|
| S1 | a run hangs (the AI service never answers) | under 3 s of work after 10 min | the run is stopped and started again (3 times at most); a line in `ops/watchdog.tsv` | watchdog | 10 min |
| S2 | a builder or tester's run ended with its step still open | an open step, no run, no mail, 8 min quiet | the member is told again what to do | guard | every 20 min |
| S3 | a member's runs fail at start | 2 failed starts in 30 min with a start error | a case with the reason (for example a missing settings file) | guard, then lab owner | 1 min, then 20 |
| S4 | a tool is blocked on a question or a keeper fault | the keeper's block | a case; the lab owner rules (`k _rule`), which adds the ruling to the ask, clears the block and tells the member | guard, then lab owner | 1 min, then 20 |
| S5 | a loop: the same step checked 8 times without a tick, or a member told 3 times with nothing moving | the step's check count; the guard's own count | a case; the lab owner rules what must change or sends the step back | guard, then lab owner | 1 min, then 20 |
| S6 | a tool waits for the owner's yes before real days (Y1) | the step | if the ask already holds his yes ("Owner's yes for this tool (thread message cmsg_..."), the guard applies it itself; otherwise a case, and the lab owner asks him once | guard | 1 min |
| S7 | a helper of the lab is not running (reviews, real-data tests, release of a finished tool) | the process list; waiting requests; "All steps passed" | the helper is started again; a finished tool is released | guard | 1 min |
| S8 | a real-data test waits for the runner outside the sandbox | the keeper's WAIT answer | it is a wait, not a failed round: it never blocks a tool | keeper | 10 min |
| S9 | the night lab owner's answer | a draft in `testlab/rulings/drafts/<tool>__<STEP or NONE>__*.md` starting "By the night lab owner" with the owner's id | applied with `k _rule` and moved to `drafts/applied`; any other draft is refused into `drafts/refused` | guard | 1 min |
| S10 | a seat needs a new tool (docs/procedures/EVERY_SEAT.md G2) | `ops/<seat>/requests/<tool>/REQUEST.md` with no `FILED.txt` or `REFUSED.txt` beside it | a lab owner case: the design, `k ask`, then `FILED.txt` (or `REFUSED.txt` with why) | guard | 1 min |
| S11 | a seat proposes a playbook fix (Baker's P5) | `ops/<seat>/proposals/<FAILURE>.toml` with no `.ADOPTED.txt` or `.REFUSED.txt` | a lab owner case: the drill case, then `tools/proc/proc_keeper.py adopt` (adopted only when the whole drill passes) | guard | 1 min |

Rules that stop the same stuck from coming back:
- A case whose cause is gone closes by itself. A ruling resets the step's check count.
- A margin inside a test on planted data is the tester's, never a pass line for the owner (rule R8, 8 Dec 07:36Z).
- A tool HELD by the owner is left alone.
- A helper that cannot start never stops the guard.
- Every ruling is kept in `testlab/rulings/`, and the lab owner rules the same way on the same question.

Where to look: open cases in `testlab/LABOWNER_CASES.md`; every action of the guard in `ops/flow_guard/guard.tsv`; the TESTLAB
seat takes a case with `python3 -B testlab/keeper/flow_guard.py take <words>` (no night lab owner on it for 60 min).

Proof: `python3 -B testlab/keeper/flow_drill.py` builds a throw-away copy of the lab, plants S2-S7 and S9-S11, runs the real
guard and keeper on it, checks 36 answers, and removes the copy. Kept results: `testlab/proofs/FLOW_DRILL_<UTC>.txt` (8 Dec 07:42Z:
ALL PASS; four planted faults in the guard were each caught; the watchdog stopped a silent run after 60 s and left a busy one;
8 Dec 08:07Z with S10: 34 of 34, FLOW_DRILL_20261208T080704Z.txt; 08:10Z with S11: 36 of 36, FLOW_DRILL_20261208T081055Z.txt).
