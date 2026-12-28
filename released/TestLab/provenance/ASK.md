Build the provenance trace for the test lab. When a file turns out bad we must know at once every output built on it.
Part 1, the stamp: a small function any tool calls when it writes an output, which records in one append-only parquet
ledger the output path and fingerprint, the program path and fingerprint, the version, the run id, the time, and the path
and fingerprint of every input it read. Part 2, the trace: given one file, list every output built on it, directly or
through other outputs, to any depth; and given one output, list everything it was built from. It marks an output as stale
when an input's fingerprint today differs from the one recorded. Output, in parquet: one row per edge found (from, to,
depth, stale or not), and one receipt in the lab's receipt shape (testlab/tools/receipt). Generic: any tool, any file
kind. Keep it small.
