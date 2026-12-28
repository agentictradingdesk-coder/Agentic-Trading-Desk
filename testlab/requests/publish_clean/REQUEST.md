# Procedure change request: publish_clean (owner text out of procedure files)

from: TESTLAB (lab owner), 09 Dec 2026 13:11Z, for Scribe's public copy of the crew folder
file: docs/procedures/BAKER_PROCEDURES.md docs/procedures/CREW_PROCEDURES.md tools/archie/drill_pages.py tools/archie/drill_where.py tools/archie/pages.py tools/proc/proc_drill.py tools/proc/proc_drill_maestro.py tools/proc/proc_drill_tidy.py tools/proc/proc_keeper.py tools/proc/seats/baker.py tools/proc/seats/crew_common.py tools/proc/seats/maestro.py tools/proc/seats/tidy.py
why: these files hold the owner's name, dated quotes of his words or message ids, which the standing rule forbids in code, comments and docs; they block the public copy of the crew folder.
evidence: ${DATA_DRIVE}/LAB_DATA/SEATS/SCRIBE/github/PUBLISH_SCAN_crew_20261209.tsv testlab/requests/publish_clean/publish_clean.py
what changes: comments, docstrings and page text only: quotes, names, message ids and who-said-when markers removed; each rule kept as a plain statement; no code, key, value or format changes (proof: a diff of comments and strings only).
how we will know it works: SEATS/SCRIBE/github/find_owner.py on the staged file finds 0 hits (it finds hits on the live file, so it fails before), the staged file compiles, and the file's drill passes.
