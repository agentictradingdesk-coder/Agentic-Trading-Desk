# V1.5 release checklist

1. Final exact payload review, independent acceptance of GPT repairs, and externally anchored GPT RELEASE_OK acceptance hash. Candidate or scoped retry approval is not full acceptance.
2. Full payload manifest includes core, SEATS, skills/prompts, tests and documentation. Verify_bundle candidate integrity first; acceptance verification only after the actual verdict.
3. Preserve old installed/repo copies before any overwrite. Release owner copies only manifest files plus BUNDLE.json, BUNDLE_PAYLOAD.json and ACCEPTANCE.json. Do not copy real STATE files, scratch, historical twins or candidate receipts into discovery folders.
4. Source/repo/install compare every listed byte; installed verify_bundle with externally pinned acceptance hash must pass. Keep HANDOVER_ROOT explicit when using an installed tool. Verify name/description in SKILL, update SOURCES and Skills README, generate release index and confirm skill row. the owner controls the release paste. No commit, scheduler or service change.
5. Record installation evidence and exact scope. Learning-loop deployment, multi-VM writers, M7 behavioral evaluation and broad M8 migration remain separate. A failed install leaves prior accepted installation selected; do not invent approval or erase state.


Verifier bootstrap: before executing verify_bundle.py, compare its full SHA256 using a trusted hash utility with the verifier hash on the actual GPT release board line. Do not obtain that expected hash solely from the bundle you are checking. For example, from the forensics root:
```sh
python3 -c 'import hashlib,sys; sys.exit(0 if hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest()==sys.argv[2] else "VERIFIER HASH MISMATCH")' "$BUNDLE_ROOT/scripts/verify_bundle.py" <FULL_VERIFIER_HASH_FROM_GPT_BOARD>
```
Stop on mismatch. Only then execute verify_bundle.py with the independently pinned full acceptance hash. This bootstrap protects against a modified verifier falsely reporting success; it still relies on the trusted local Python runtime and actual reviewer communication.

Set one verified absolute BUNDLE_ROOT to the chosen bundle folder, and export HANDOVER_ROOT as the absolute forensics metadata root. All checker and tool commands below use that same BUNDLE_ROOT; do not verify an installed copy and execute a different checkout copy. For example, after selecting the intended root: `T="$BUNDLE_ROOT/scripts/handover_v1.py"`. HANDOVER_ROOT identifies external seat/board metadata, not the code bundle.

