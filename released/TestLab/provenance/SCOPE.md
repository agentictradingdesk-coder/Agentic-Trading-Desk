# provenance: scope

## Job
Stamp every output a tool writes into one append-only parquet ledger (the output path and fingerprint, the program path and fingerprint, the version, the run id, the time, and the path and fingerprint of every input it read), and trace that ledger: given one file, list every output built on it, directly or through other outputs, to any depth, and given one output, list everything it was built from, marking an output as stale when an input's fingerprint today differs from the one recorded, writing in parquet one row per edge found (from, to, depth, stale or not) and one receipt in the lab's receipt shape (testlab/tools/receipt) (the ask).

## Not its job
- Its own receipt shape: it writes "one receipt in the lab's receipt shape (testlab/tools/receipt)" (the ask).
- Writing a text document as output: "Output, in parquet" (the ask).
- Changing or deleting a ledger row once written: the ledger is "one append-only parquet ledger" (the ask).
- Fixing, rebuilding or deleting a bad file or a stale output: it must let us "know at once every output built on it" and it "marks an output as stale" (the ask); it only lists and marks.
- Tying itself to one tool or one file kind: it is "Generic: any tool, any file kind" (the ask).
- Anything beyond the stamp and the trace: "Keep it small" (the ask).

## Who calls it
- Any tool, when it writes an output: the stamp is "a small function any tool calls when it writes an output" (the ask).
- Whoever finds a bad file, to trace it: "When a file turns out bad we must know at once every output built on it" (the ask), and to list "everything it was built from" for one output (the ask).
