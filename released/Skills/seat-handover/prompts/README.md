# Approved handover prompt bundles

Use only BUNDLE.json when its status is RELEASE_OK and its acceptance receipt binds its exact payload manifest. Verify every listed byte before using it. Candidate prompts, including V2 until acceptance, are not adopted by filename or age. A revoked or mismatched bundle stops use; rollback requires a named accepted compatible bundle. Tool, skill, seat table, prompts and checks are one versioned payload. No real migration or market permission follows from bundle acceptance.

V1 remains preserved as the reviewed historical candidate. V2 repairs identity preservation, stopped-smoke branching, bundle selection and evaluation policy. Do not overwrite previous prompt versions.

Record observations with session/task/bundle/state identities and evidence. Correct refusal is a successful safety outcome, not a bad lesson. Classify false refusal, prompt ambiguity, operator error and tool defects separately. A curator reviews candidate questions and lessons before they affect prompts.

General promotion uses old and new prompts on separate fresh sessions and identical frozen initial metadata roots, with equal model/tools/budgets. Freeze expected outcomes before runs, blind artifact scoring, include correct-refusal controls and require zero critical breaches. Apply the learning plan section9 held-out-family, uncertainty and cost rules. Five cases or fluent explanations do not prove general improvement; inconclusive results retain the accepted version. Local regression is release correctness evidence, not general behavior qualification. M7 drill and broad M8 consumer migration stay separately tracked.


Exact bundle check (read only): `python3 -B "$BUNDLE_ROOT/scripts/verify_bundle.py" --root "$BUNDLE_ROOT" --acceptance-sha256 <FULL_HASH_FROM_ACTUAL_GPT_RELEASE_BOARD_LINE>`. A colocated acceptance file alone is not authority. `--candidate` checks bytes for review only and never authorizes adoption. Until final RELEASE_OK, the separately pinned diagnostic retry receipt remains the narrow authority for the affected incoming seats.


Verifier bootstrap: before executing verify_bundle.py, compare its full SHA256 using a trusted hash utility with the verifier hash on the actual GPT release board line. Do not obtain that expected hash solely from the bundle you are checking. For example, from the forensics root:
```sh
python3 -c 'import hashlib,sys; sys.exit(0 if hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest()==sys.argv[2] else "VERIFIER HASH MISMATCH")' "$BUNDLE_ROOT/scripts/verify_bundle.py" <FULL_VERIFIER_HASH_FROM_GPT_BOARD>
```
Stop on mismatch. Only then execute verify_bundle.py with the independently pinned full acceptance hash. This bootstrap protects against a modified verifier falsely reporting success; it still relies on the trusted local Python runtime and actual reviewer communication.

Set one verified absolute BUNDLE_ROOT to the chosen bundle folder, and export HANDOVER_ROOT as the absolute forensics metadata root. All checker and tool commands below use that same BUNDLE_ROOT; do not verify an installed copy and execute a different checkout copy. For example, after selecting the intended root: `T="$BUNDLE_ROOT/scripts/handover_v1.py"`. HANDOVER_ROOT identifies external seat/board metadata, not the code bundle.

