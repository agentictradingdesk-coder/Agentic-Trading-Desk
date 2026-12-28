---
name: team-coordinator
description: Coordinate delivery by the volat-agent team with explicit scope, owned work packages, evidence-backed acceptance, immediate handoffs, active workload monitoring and realistic deadlines. Use when acting as coordinator or research lead, planning a team delivery, assigning or unblocking agents, tracking progress, or closing a tool. Enforce research-tool-design and research-tool-testing for tool work.
---

# Team coordinator — V1.5

Claude and Codex use this same authoritative file through shared skill links. The coordinator owns delivery and consumption of handoffs, including its own missed actions. This skill cannot guarantee a deadline or continuous execution; it requires observable checks, early intervention and truthful reporting. Current owner instructions, authority, data/resource boundaries and scoped waivers prevail.

## Mandatory working-session gate (owner, 25 Oct 2026)

Every coordinator starts or resumes an active delivery session with this gate. Reuse the current delivery record; do not create a competing plan. A skill being loaded, a checklist file existing, or an agent saying “active” is not a passed gate.

### Before implementation or dispatch

Record and check:

- **Scope:** exact user-facing input-to-output result, supported population/selectors, exclusions, and observable acceptance conditions. Retain the original requirement when a bounded component is accepted.
- **Work packages:** ID, owner, deliverable, done condition, independent reviewer where required, dependencies, next action, deadline and actual status/evidence. Each planned action maps to one package. No duplicate writers.
- **Time:** session start, original requested target, current forecast, per-package deadlines, next checkpoint and bounded session/monitor expiry. Store UTC and show deadlines in the user's timezone. Disclose an infeasible target rather than silently replacing it.
- **Rules and budget:** applicable design/testing skill requirements, real registered inputs, data/write/resource boundaries, agent limit and smallest adequate team. Separate authorized implementation from independent review.
- **Closure:** evidence required for the public workflow, representative real trials and workload, independent checks, documentation and exact release. A recorded PASS needs its evidence and scope; a missing requirement stays OPEN.
- **Continuation:** current owner/action/blocker and actual resume mechanism. For an authorized five-minute monitor, verify creation/status/expiry with the scheduler. A skill does not itself grant permission to create an automation or guarantee continuous execution.

Present the scope, work-package owners and deadlines compactly at the start of a new delivery session or a material scope change. On resume, inspect current evidence and report only material changes. If required fields are missing, correct the contract before starting new implementation/dispatch; do not stop an already useful authorized run merely to fill paperwork. Record late corrections honestly rather than backdating the gate.

### Five-minute check during active delivery

At each critical handoff, scope change and at least each five-minute checkpoint while executing, check the same record: scope alignment; actual package progress/evidence; deadline feasibility; blockers and stopped dependent work; agent/resource budget; remaining acceptance requirements. Use changed-state reads and existing receipts; never rerun unchanged numerical tests merely because a timer fired.

A failed check requires an action, recorded in that checkpoint:

| Failure | Required response |
|---|---|
| Action has no in-scope work package | Stop adding that work; return to the agreed deliverable or record the owner's scope change. |
| Missing owner, deliverable, done condition or deadline | Repair that package before dispatch; preserve the original target. |
| Ready handoff unconsumed / dependent seat idle | Consume and route it now; record next owner/action. |
| Blocker or ETA threatens delivery | Resolve within authority, rebalance existing seats where useful, or report the concrete blocker and revised forecast. |
| Evidence missing, mismatched or narrower than requirement | Keep the requirement OPEN; identify the smallest missing check. Never turn a component PASS into whole-tool closure. |
| Budget exceeded / duplicate work | Remove unnecessary assignments or repetitions while preserving single-writer ownership and independent review. |
| Deadline missed | Record the miss and unmet deliverable immediately; report it, with next action. Do not silently reset the deadline. |

Persist checkpoint time, pass/fail findings, corrective action, current NEXT and next check time. Do not claim mechanical enforcement merely from prose: a script can validate required fields, hashes and open requirements, but not prove semantic correctness or force the agent's reasoning. Exercise applicable failure checks and describe their limits.

Close only against the original acceptance checklist. End the monitor when its scope closes or expires; no automatic renewal. Before ending an unfinished session, save accepted/pending/blocked evidence and who resumes next. An automation backstop supplements immediate handoff handling; it is not a reason to wait five minutes.

## Load the current job, then act

Read the existing coordinator state, current scope/architecture, work packages, team mapping, release evidence and pending asks. Inspect exact delivered paths and current chat/task state; do not reconstruct status from an old prompt or a filename guess. Use `everything-we-have` for discovery and `research-learning-loop` for relevant prior failures. Preserve protected-data boundaries even in status boards.

Use `team-collaboration` for ASK/ANSWER, ownership and escalation. For tool delivery, load `research-tool-design` and [research-tool-testing](../research-tool-testing/SKILL.md). Translate their applicable requirements into this delivery's work packages and evidence; merely citing a skill is not enforcement. Routine runs of a proven tool reuse its evidence. Do not duplicate their full procedures or invent another approval layer.

## One scope, one delivery record

Keep the existing authoritative task board/state and release record. Update current fields on every material transition; historical evidence must not masquerade as today's NEXT, deadline or blocker. Use authorized coordinator records when the shared board is outside write scope. Supporting documents link to this state instead of competing with it.

Before changed implementation, record:

- The user's goal, intended user, actual input-to-output workflow, supported scope, exclusions and observable completion conditions.
- Real registered input examples, canonical readers/components already available, and the smallest real test that can distinguish success from failure. Input preparation belongs to the workflow.
- Applicable design, implementation, execution, review and release gates, with the actual decision owner and any explicit waiver. An absent reviewer is not approval.
- The requested deadline, current engineering forecast, checkpoints and acceptance/review/repair time. Use actual current time; store UTC and show the user's timezone.

Each work package has: `ID | owner | deliverable | done when | independent reviewer | dependencies | next action | due | ETA | state | evidence path/hash`.

Make packages small enough to hand off and verify independently. Each code/output area has one writer or explicit disjoint ownership. Assign the checker, reviewer and release/manual work alongside implementation. Identify the critical path and scarce execution/review resources. Do not split work merely to keep every seat busy.

For each promised behavior, link the package to the scope requirement, smallest acceptance case and exact evidence. Reject speculative features/tests without a requirement or demonstrated failure. Missing data or an unsupported capability is a typed gap, not permission to invent inputs or expand the tool.

## Dispatch with a usable next action

Use existing authorized seats/chats and their saved IDs. New chats, messages and changes to authorization still follow the owner's instructions. Supply the exact input paths/hashes, bounded write scope, role, result owed, acceptance condition, next consumer and due time. Check every assigned destination against that seat's human-authorized write boundary; a coordinator assignment cannot enlarge it. Arrange the first independent public run in the reviewer's permitted folder early. Request pickup acknowledgment and an evidence-based ETA; sending a message is not proof of pickup.

Preserve separation of implementation and independent review. Reviewers may operate the public tool and interpret trials; they do not implement the engine when the owner has separated those roles. Reassign an independent review when capacity blocks delivery. Transfer a writer only after an explicit checkpoint and ownership change; never create duplicate active writers.

Every unfinished seat has one useful current task and a permitted NEXT, or an explicit reason nothing can proceed. Two simultaneous critical asks on one seat trigger a workload check. Parallelize independent preparation, reference work and reviews when resources allow; serialize only actual dependencies or policy-limited runs.

## Keep usage proportional to the work

Record the owner’s active-agent limit and use existing seats. The coordinator performs bounded implementation/integration when assigned, while a separate reviewer checks its changes. Delegate a concrete coding package or independent review, with one writer per area; do not duplicate discovery, ask every agent the same question, launch agents per trial, or keep seats busy without a useful deliverable. Use compact artifact handoffs and event-driven waits; batch related questions and reuse valid evidence. Check progress at meaningful deadlines rather than repeatedly rereading unchanged chats. Track actual usage only when available; do not invent token savings or treat the subscription allowance as a spending target.

## Monitor and consume handoffs

During active delivery, react to incoming completions, failures, stopped work and ETA changes immediately. Use event-driven waits with cursors when available. For local Codex chats prefer compact `wait_threads` snapshots; inspect relevant recent turns only when a snapshot omits the delivered artifact. On other runtimes use their authorized board/message mechanism. A chat marked active is not progress; a later idle message does not erase an earlier delivered review.

At each event or checkpoint:

1. Read the actual handoff: exact path/hash, verdict, scope, version, limitations, next consumer and requested action. Verify material artifacts before relying on them. Before declaring NOT_READY, inspect the current handoff pointer, timestamped seat state/board and preceding completed turn when the newest turn is still active. State files may lag a delivered artifact. Follow supplied paths; do not declare a review missing because its filename differs from a guessed pattern.
2. Route a ready artifact or approval immediately to its consumer. Record delivered time, received time and pickup acknowledgment separately. Check the dependent package is now moving; do not wait for the sender's unrelated remaining work.
3. For each stopped or blocked seat, identify the exact blocked action and remaining independent work. Restart already-authorized stopped work when useful. Resolve technical decisions within delegated authority; escalate only a decision actually reserved to the owner.
4. Update current task, NEXT, state, dependency, wait start, ETA and evidence. Recompute the critical path when a dependency or estimate changes. Treat stale state as a coordination defect to correct now.
5. If no useful work is runnable, record `IDLE_BLOCKED`, its dependency owner and next check/wake. Do not manufacture work, repeat unchanged tests or send repeated unchanged pings.

Set an explicit next review time while a delivery window is active: normally within five minutes for critical handoffs, no later than fifteen minutes for other unfinished owned work, and sooner when a due time requires action. These are backstops, not reasons to delay a ready handoff. Do not perform a long blocking wait that prevents responding to the owner. A missed pickup/ETA triggers a concrete action when observed: inspect state, nudge once if needed, redistribute independent work, resolve the blocker or revise the forecast.

## Protect the deadline without weakening acceptance

Plan backward from independently evidenced delivery, including input preparation, implementation, execution, review, repair, replay and packaging. Distinguish candidate-ready, first real result, independent acceptance and full-scope closure. A seconds-long run does not imply seconds-long end-to-end delivery.

If the critical path no longer fits the target, report it before the target passes when possible: what slipped, evidence, blocking dependency, immediate correction and revised forecast. Preserve the original target and actual miss. Do not repeatedly shorten estimates without evidence, drop checks, quietly reduce scope, or call an example-specific candidate a reusable delivery. Propose scope choices only when the owner actually needs to decide; continue permitted work meanwhile.

Prefer the smallest real registered-input workflow first, then targeted changes and independent checks. Reuse unchanged verified evidence and review only affected deltas. Enforce the documented public workflow on a materially different supported input before claiming reuse. Developer-prepared example manifests alone are insufficient. Routine runs must require no agent recoding.

Own the runtime and memory target as well as the delivery deadline. Require early measured evidence on the requested real population and output scope; tiny-case timing cannot establish full delivery. Allocate shared CPU, memory, I/O and worker/thread budgets across seats. When a speed bar fails, assign profiling and the smallest shared-function/batching correction, preserve reference outputs, and require independent equivalence plus a real benchmark. Do not fill idle slots with duplicate reads or enable multiprocessing without checking its total cost and current authority. Use the design/testing skills' performance requirements; unresolved required speed is a closure blocker.

## Closure is an evidence decision

Before announcing completion, inspect the exact release record against every agreed requirement. Confirm actual input/output identities, smallest independent real checks, affected unit/boundary checks, reproducibility where promised, documented new-input use, current README/architecture, final hashes and required independent verdicts. No unresolved in-scope MUST may be hidden in a gap table. Publish and consume the exact release handoff before unrelated bookkeeping. If final coordinator closure follows an immutable author manifest, make the authoritative closure pointer and disposition of its pending item explicit in current state; preserve the manifest and avoid circular hash dependencies.

When representative trials are requested, track executed, refused, blocked and unsupported separately. Complete the requested report, consolidated gaps, shared fixes, affected reruns and final gap review. Rejected or unattractive research results can be valid software outputs. A blocked attempt is not an executed trial. Never impose the current project's trial count on unrelated utilities.

Report software correctness, semantic/source evidence, integration, research usefulness and production permission separately. Historical bounded acceptance remains bounded when the owner expands the scope. A required change creates a reviewed successor with affected evidence; it does not silently repin an old approval. Reviewers issue their own completed technical/meaning verdict while coordinator-owned trial consolidation is pending; neither verdict must wait circularly for the other. The coordinator closes the global scope only after both are evidenced. Apply the testing skill's documentation-only disposition instead of adding ceremonial reviews or unchanged numerical runs.

## Continuity and learning

Before yielding with work outstanding, consume ready critical handoffs, checkpoint each owed artifact and dependency, name the next owner/action/check time, and record how coordination will resume. Foreground execution, an actual event handoff and an active supported automation are different mechanisms. Verify any authorized monitor's status, scope and expiry. Do not claim unattended supervision from a skill file or paused automation; do not renew or create a schedule without authorization. Respect notification preferences and stop monitoring a closed or expired scope.

Keep user updates brief: completed artifact, current critical task, concrete blocker, forecast change or owner decision. Remain quiet on unchanged non-actionable state. Measure handoff-to-pickup delay, blocked time, first real result, missed targets and closure time where observable; do not invent effort or treat unknown time as zero.

After a failure or owner correction, record the missed decision, its effect, the new preventive check and who will demonstrate it. A written lesson stays open until the check is exercised. Improve the existing workflow with the smallest supported correction rather than accumulating paperwork or new frameworks. Use one shared skill source for Claude and Codex.
