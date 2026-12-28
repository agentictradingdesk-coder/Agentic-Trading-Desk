# Seat handover V1.5 architecture

Actors: outgoing seat records actual state and obligations; incoming seat independently reads and answers; GPT accepts exact releases; the owner controls installation/live authority. The tool checks bounded facts; it does not prove a model understood the goal.

Dataflow: SEATS and current seat metadata -> dry brief and deterministic probe -> readback token bound to STATE, tool bytes, policy bytes, current live IDs and pending request IDs -> fenced signon -> state/dependency-bound smoke -> consumed first-action token and durable OP intent -> exact command result and OP terminal record. A crash after intent is ambiguous and refuses automatic replay. Metadata diagnostics use constructed argv with no shell. Other first actions use the exact bound command under cooperative permissions, not an OS sandbox.

STATE updates hold a per-seat local flock, recheck owner and parent, append the full hashed event and fsync, then publish the projection. Recovery checks the entire chain and refuses torn/corrupt records or rollback. Separate obligation tables have strict schemas and retained history; the STATE journal does not rebuild them. All local durability claims are fsync/OS-level failure-injection evidence, not physical power-loss or cross-VM proof.

Inbox identity is content hash and board path/line metadata, not last-read time. Reading is not completion. The old broad keyword filter remains conservative for ordinary first-action work. Narrow metadata diagnostics permit reading the obligations needed for reconciliation while retaining them; explicit global/read prohibitions still refuse. This is not automatic semantic classification of historical versus current authority.

Runner status combines exact job rc lines and validated keyed terminal status. Conflicting failure evidence remains FAILED. Stale RUN placement with a valid terminal receipt is reported as such and not considered live. Unknown/malformed receipts remain unresolved. No queue entries are moved.

The prompt release graph is acyclic: payload manifest -> files; acceptance -> payload hash and scope; pointer -> payload and acceptance hashes; actual GPT board approval pins the acceptance hash externally. Local verification checks integrity under cooperative ownership, not a cryptographic signature or defense against a hostile reviewer account. Candidate verification cannot authorize adoption.

Known boundaries: gate is first action only; all later shell actions need normal owner scope. Explicitly declared indirect smoke dependencies are required for dynamic imports/data reads. General fresh-session behavioral improvement, all-seat migration, old-consumer integration and direct shared-VM writes are outside this release acceptance.


Verifier bootstrap: before executing verify_bundle.py, compare its full SHA256 using a trusted hash utility with the verifier hash on the actual GPT release board line. Do not obtain that expected hash solely from the bundle you are checking. For example, from the forensics root:
```sh
python3 -c 'import hashlib,sys; sys.exit(0 if hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest()==sys.argv[2] else "VERIFIER HASH MISMATCH")' "$BUNDLE_ROOT/scripts/verify_bundle.py" <FULL_VERIFIER_HASH_FROM_GPT_BOARD>
```
Stop on mismatch. Only then execute verify_bundle.py with the independently pinned full acceptance hash. This bootstrap protects against a modified verifier falsely reporting success; it still relies on the trusted local Python runtime and actual reviewer communication.

Set one verified absolute BUNDLE_ROOT to the chosen bundle folder, and export HANDOVER_ROOT as the absolute forensics metadata root. All checker and tool commands below use that same BUNDLE_ROOT; do not verify an installed copy and execute a different checkout copy. For example, after selecting the intended root: `T="$BUNDLE_ROOT/scripts/handover_v1.py"`. HANDOVER_ROOT identifies external seat/board metadata, not the code bundle.

