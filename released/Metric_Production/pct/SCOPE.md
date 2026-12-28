# SCOPE: pct (Metric_Production; its version is the name of the one RELEASE_PCT_V<x>_<y>.json beside it)

**Answers:** for every reading of a built day, where its value sits among the same reading's values of the last 14 and 30 days (PCT24,
PCTX), and the band of every value (BAND parts), as the nightly build writes them.

**In scope:** the PCT stage (PCT24 rows of the 32 B groups; V1.1: Y3 out) and the PCT write (part PCT and every BAND part of the day), exactly as the
nightly runs them (file_pct_v6's jobs), from this home.

**Not in scope:** the readings themselves (layer0, x1_chains); the % rules (LAB1, EDGE2, BED: copied tables); the LAB sweep (the lab tool);
filing nightly jobs (Daily_Build).

**Success:** from the install, day 28 Oct 2026 rebuilt into a test root equals the nightly's PCT and BAND parts file by file
(BASELINE.tsv), with ISOLATION OK (the dev trees and the GitHub folder forbidden).
