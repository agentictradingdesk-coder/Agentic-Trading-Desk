# TOOL CARD: add_row ADD_ROW_V2 (V2)
append one LESSONS, RESULTS, TRIED, GAPS, CHANGES, PROMPTS or KNOWLEDGE row of the learning loop safely (twin first, clock stamp, column check, unique id), and check a KNOWLEDGE table (rules, REVIEW view, the page of one mechanism).

## Commands
- `add_row.py <file.tsv> key=value [key=value ...]`: one row; for KNOWLEDGE_<SEAT>_V1.tsv give the 13 columns kid mechanism layer claim metric_codes evidence_ref evidence_kind waves tries status depends_on supersedes topic (utc, seat, curator_ref are filled).
- `loop_check.py <KNOWLEDGE_<SEAT>_V1.tsv> --knowledge`: every row against the rules, the REVIEW view.
- `loop_check.py <KNOWLEDGE_<SEAT>_V1.tsv> --knowledge --mechanism EXAMPLE_A`: the page of one mechanism.
- loop_check.py <loop root> [--accept | --try | --edition ...]: as in ADD_ROW_V1.

Full path: `python3 -B ${HOME_DIR}/volat_release/Learning_Loop/add_row/current/tree/team/RESEARCH/PLAYGROUND/tools/PG20261105_add_row_vm_fix/code/add_row.py ...`, `python3 -B ${HOME_DIR}/volat_release/Learning_Loop/add_row/current/tree/team/RESEARCH/PLAYGROUND/tools/PG20261105_add_row_vm_fix/code/loop_check.py ...`

## Reads and writes
- Reads: one loop table (.tsv) and key=value fields; for KNOWLEDGE also team/LAB3/METRICS_V1.tsv and the receipt files a SUPPORTED or REFUTED row names.
- Writes: add_row one new row and a twin <table>.pre_<stamp>; loop_check nothing.
- Never: never rewrites a row.

## The KNOWLEDGE rules
- layer OBSERVE MECHANISM ARCHETYPE GOOD BAD BACKGROUND; evidence_kind OUR_GRADE OUR_CARD PAPER NOTE; status HYPOTHESIS SUPPORTED REFUTED REVIEW RETIRED; waves and tries a whole number or none; no field blank.
- SUPPORTED or REFUTED only with evidence_kind OUR_GRADE, waves a whole number and an evidence_ref naming a receipt file that exists (path from the forensics root, absolute or ~); a PAPER row only HYPOTHESIS; every row names its evidence (not none or unknown).
- metric_codes none or comma codes that exist in team/LAB3/METRICS_V1.tsv (found up from the table, at most 8 levels; no tree walk). depends_on and supersedes none or kids already in the table.
- utc from the clock (a hand stamp later than the clock refused), seat from the file name (another seat refused), curator_ref none unless given (the curator gives it). A used kid is refused. A correction or status change is a new row whose supersedes names the old kid.

## Refusals
a column not in the table, a missing column, a bad word, a blank field, a used id, a hand stamp, and every KNOWLEDGE rule: refused, nothing written. loop_check: REFUSED for a file not named KNOWLEDGE_<SEAT>_V<n>.tsv or with no METRICS_V1 above it.

## How to read the output
add_row: rc 0 is done; a refusal prints the reasons and writes nothing. loop_check --knowledge: REVIEW <kid> <tab> depends on <kid>, shown <status> means a row it rests on is REFUTED, RETIRED or itself under review: a claim may not lean on it until a curator row settles it. PAGE <layer> <kid> <shown status> <claim> <metric codes> <evidence kind:ref> <waves> <depends_on>. VERDICT PASS or FAIL; REVIEW rows are not problems of the table.

## Status
ADD_ROW_V2, built by SCO-A166R 2026-11-06; one reviewer asked (see the SCOUT board). Settings: none.

## How to change it
See README.md (a new edition through the volat-release skill).
