# doc_check — scope

## Job
Given one tool folder, check that its documents (SCOPE.md, ARCHITECTURE.md against every heading of the architecture template read from the template file, the README or tool card when present, and the tool's row in the lab's tools index) are present, filled and true today: every written fingerprint matches its file, every named path exists, and every command in a fenced block runs its --help without error; write one parquet row per finding and one receipt in the lab's receipt shape with the counts.

## Not its job
- Fixing, writing or editing any document, fingerprint, path or index row — it only reports what is missing or wrong.
- Judging whether the text is good, clear or correct in meaning — it checks presence, non-empty sections, fingerprints, paths and that commands start.
- Running a tool's real job or its tests — a named command is only run with --help (or the tool's own usage).
- Keeping its own copy of the template's headings — they are read from the template file on every run.
- Writing a text report — output is parquet only (findings and the receipt); text for a person is made elsewhere from the parquet.
- Gating or deciding whether a tool may be used — the gate reads its receipt.
- Writing the receipt's shape itself — it calls the lab's receipt tool (testlab/tools/receipt).
- Checking more than one tool folder per run, or any data from 1 Jun 2026 on.

## Who calls it
- The step keeper or the tester, on one tool folder, before a tool is called finished.
- Builder, on its own tool's folder, to see its documents' faults before the registration step.
- The gate (later) reads its receipt; it never calls doc_check itself.
