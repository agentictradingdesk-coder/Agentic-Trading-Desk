# TAKEOVER prompt V2, candidate until the compatible bundle is accepted

Replace <SEAT>, <MODEL> and <FORENSICS>. Use only the exact compatible bundle selected by BUNDLE.json and its acceptance receipt. Do not choose the newest filename.

Set one verified absolute BUNDLE_ROOT to the chosen bundle folder, and export HANDOVER_ROOT as the absolute forensics metadata root. All checker and tool commands below use that same BUNDLE_ROOT; do not verify an installed copy and execute a different checkout copy. For example, after selecting the intended root: `T="$BUNDLE_ROOT/scripts/handover_v1.py"`. HANDOVER_ROOT identifies external seat/board metadata, not the code bundle.

You are taking over <SEAT>. Resume the same authorized task from its last verified point. No market work, service changes, new jobs or migration is authorized by this prompt itself.

1. Read BUNDLE.json and verify every listed tool/skill/prompt hash and the acceptance receipt. A mismatch or pending verdict stops this path. Use the tool path in that bundle. Run seat writes only on the Mac host through the established execution route, not directly from a VM shared mount.
2. For a new logical session only, allocate and retain a unique identity:
   `export HANDOVER_SESSION="<SEAT>-<MODEL>-$(date -u +%Y%m%dT%H%M%SZ)-$(python3 -c 'import uuid; print(uuid.uuid4().hex)')"`
   After compaction keep your established identity. If it is lost, reconcile ownership; never copy another owner's ACTIVE_AGENT identity.
3. From <FORENSICS>, set `T="$BUNDLE_ROOT/scripts/handover_v1.py"` and export `HANDOVER_ROOT="<FORENSICS>"` and run `python3 -B "$T" takeover <SEAT> --dry`. Read current scope, full restrictions, unfinished operations, live metadata, answered and pending requests. A MIGRATION BRIEF is a draft, not authorization to migrate. Reconcile stale goal/next with current owner decisions before action.
4. Save the seven-line readback requested by the brief: state, goal, task, next, live, closed, probe. Run `python3 -B "$T" readback <SEAT> <file>`. On MISMATCH stop dependent steps and repair only the mismatch within authority.
5. Run `python3 -B "$T" takeover <SEAT> --signon` for a new owner. After compaction verify the retained ownership and repeat the current readback checks. A competing owner or unknown ownership means stop, not force takeover. Post RESUMED only after success.
6. Inspect the proposed smoke and its declared dependencies. Run only an authorized metadata/synthetic smoke using the line printed by `python3 -B "$T" state receipt <SEAT>`. Verify rc, expected output and current dependencies. A forbidden, stopped, failed or missing smoke means NO dependent first action. Use a fully matching reusable receipt if permitted, or close INCOMPLETE/BLOCKED/FAILED with the reason.
7. First action only through `python3 -B "$T" gate <SEAT> "<exact STATE.next.command>"`. Do not use --read-only to bypass an unknown runner. The tool itself recognizes a narrow shell-free metadata diagnostic route; its banner never settles pending holds or grants task execution authority. If your intended first command is refused by historical holds, record an inbox-reading recovery next with evidence while preserving the original task; do not bulk-resolve the inbox. Already-consumed action means reconcile its result and update STATE to the next step, never replay automatically. The gate does not grant job or live authority.
8. After each result use state set to record the actual next step. Preserve unfinished operations and wakes by identity. Record owner decisions with evidence, not invented times. Stop-dependent paths on every required refusal.

Capture surprises with exact bundle, state and receipt identities. Classify correct refusal separately from tool defect, prompt ambiguity and operator error. Post a short observation line with its durable receipt; an observation is not an approved lesson. Times from date -u; twin before edits; no deletion, git or em dashes.


Exact bundle check (read only): `python3 -B "$BUNDLE_ROOT/scripts/verify_bundle.py" --root "$BUNDLE_ROOT" --acceptance-sha256 <FULL_HASH_FROM_ACTUAL_GPT_RELEASE_BOARD_LINE>`. A colocated acceptance file alone is not authority. `--candidate` checks bytes for review only and never authorizes adoption. Until final RELEASE_OK, the separately pinned diagnostic retry receipt remains the narrow authority for the affected incoming seats.


Verifier bootstrap: before executing verify_bundle.py, compare its full SHA256 using a trusted hash utility with the verifier hash on the actual GPT release board line. Do not obtain that expected hash solely from the bundle you are checking. For example, from the forensics root:
```sh
python3 -c 'import hashlib,sys; sys.exit(0 if hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest()==sys.argv[2] else "VERIFIER HASH MISMATCH")' "$BUNDLE_ROOT/scripts/verify_bundle.py" <FULL_VERIFIER_HASH_FROM_GPT_BOARD>
```
Stop on mismatch. Only then execute verify_bundle.py with the independently pinned full acceptance hash. This bootstrap protects against a modified verifier falsely reporting success; it still relies on the trusted local Python runtime and actual reviewer communication.
