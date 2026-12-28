# receipt — scope

## Job
Write exactly one receipt per lab check, always in the same fixed shape, as a parquet file: tool name and version fingerprint, check name, input fingerprint, the pass line and when it was written, the result with its counts, and the run duration.

## Not its job
- Running checks or deciding whether a check passed — the check supplies its own result and counts.
- Defining or editing pass lines — it only records which pass line applied and when that line was written.
- Gating, aggregating, or reporting across receipts — the gate does that later, reading only receipts.
- Computing fingerprints of tools or inputs beyond what the caller hands it.
- Storing logs, raw outputs, or anything beyond the fixed receipt fields.

## Who calls it
- Every check in the test lab, once at the end of each run, to write its receipt.
- The gate (later) reads the receipts it produces; the gate never calls the writer.
