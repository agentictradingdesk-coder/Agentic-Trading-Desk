# Seat handover V1.5

This candidate preserves a seat's exact authorized work across sessions and accounts. Read SKILL.md for the complete workflow. Final acceptance is BUNDLE.json plus the externally pinned ACCEPTANCE.json; the payload manifest binds the exact scripts, seat table, prompts, docs and tests. A successful integrity check is not a real seat migration or market permission.

## Scope and authority

One Mac host executes cooperative seat writes with local flock fencing. Remote agents use the existing Mac execution route. Concurrent direct VM/shared-mount writers are unqualified. Mandatory owner instructions outrank this package. STATE updates, ownership, first-action receipts and pending obligations are checked; the tool is not a sandbox for every command an agent can execute. M7 general behavioral evaluation and broad M8 migration of all consumers are deferred, explicitly separate from this release.

## Quick start

From the forensics root, set HANDOVER_ROOT to its absolute path when executing an installed copy; the source copy can infer the root. Verify the accepted bundle with scripts/verify_bundle.py and the full acceptance hash from GPT's actual release line. Read prompts/TAKEOVER_V2.md or HANDOVER_V2.md. Keep your logical HANDOVER_SESSION through compaction and signoff. Fresh identity is only for a genuinely new logical session.

The normal order is dry brief, authored readback, signon, authorized smoke, exact first-action gate. An INCOMPLETE handoff is resumable. A required refusal stops only the dependent action; inspection and separately authorized work remain possible. No blanket idle wait for unrelated release work.

## Inputs and outputs

SEATS.tsv maps seat to its home and board. Each home owns STATE.json, STATE_EVENTS.jsonl, DECISIONS.tsv, OPS.tsv, INBOX.tsv, AGENTS_LIVE.tsv, WAKEUPS.tsv, STATE_LOG.tsv, its journal and smoke/readback receipts. Boards and runner metadata are inputs, never market data. The release contains scripts, not real seat state. See DATA_DICTIONARY.tsv and ARCHITECTURE.md.

## Validation

Run scripts/test_handover_v1.py for the supplied synthetic suite; fixtures are retained. Run scripts/test_handover_release_gpt.py for the independent regression witnesses, and scripts/test_handover_runner_status_gpt.py --tool scripts/handover_v1.py for synthetic queue/status checks. Each accepts an explicit --out where documented; no real seat mutation. scripts/test_handover_diagnostics_gpt.py reads the checkout's SCOUT/STRATEGY boards as metadata and then operates only copied synthetic roots. Run it from the forensics root, with --tool naming the desired candidate.

scripts/mutants_handover_release_gpt.py verifies ten safety mutations against named assertions; harness errors do not count as kills. The original mutants_handover_v1.py remains historical author coverage, not a claim that its received-version run covers every successor. RUN_PROOF.md identifies exact accepted evidence and limits. scripts/test_verify_bundle.py checks isolated candidate/approval/tamper cases. No test reads market data or starts a service.

## Release and rollback

Do not copy an unaccepted candidate into volat_release. The authorized release owner copies only the exact payload plus BUNDLE/ACCEPTANCE metadata, proves every installed byte, updates Skills/SOURCES.tsv and Skills/README.md, runs the release index writer, and verifies the skill row. No git operation or service restart is part of this package. Use the release checklist. Rollback selects a prior accepted compatible bundle after reviewing state-schema compatibility; never roll back or erase state journals to make a version fit.


Verifier bootstrap: before executing verify_bundle.py, compare its full SHA256 using a trusted hash utility with the verifier hash on the actual GPT release board line. Do not obtain that expected hash solely from the bundle you are checking. For example, from the forensics root:
```sh
python3 -c 'import hashlib,sys; sys.exit(0 if hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest()==sys.argv[2] else "VERIFIER HASH MISMATCH")' "$BUNDLE_ROOT/scripts/verify_bundle.py" <FULL_VERIFIER_HASH_FROM_GPT_BOARD>
```
Stop on mismatch. Only then execute verify_bundle.py with the independently pinned full acceptance hash. This bootstrap protects against a modified verifier falsely reporting success; it still relies on the trusted local Python runtime and actual reviewer communication.

Set one verified absolute BUNDLE_ROOT to the chosen bundle folder, and export HANDOVER_ROOT as the absolute forensics metadata root. All checker and tool commands below use that same BUNDLE_ROOT; do not verify an installed copy and execute a different checkout copy. For example, after selecting the intended root: `T="$BUNDLE_ROOT/scripts/handover_v1.py"`. HANDOVER_ROOT identifies external seat/board metadata, not the code bundle.

