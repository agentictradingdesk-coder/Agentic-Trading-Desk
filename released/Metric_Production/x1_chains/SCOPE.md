# SCOPE: x1_chains (Metric_Production V1.0)

**Answers:** the add-on readings of a built day (BOOKX, COST, VOLX, POSX, FLOWX, LIQX, RETX: part X1.<G> each), as the nightly writes
them, each chain carrying its state from the day before.

**In scope:** the five chains (COMBO3, POSX1, FLOWX, LIQX, RETX) of one day: run here (`run`) or filed as the nightly's runner jobs
(`file`); the exact-rebuild compare (`same`).

**Not in scope:** the layer-0 readings they read (layer0); PCT and BAND (pct); seeding a chain from RUN6 or COMBO4 beyond what the plan
job does (cp -n); repairing a chain's state (x1_redo_aside, LAYERS' redo).

**Success:** from the install, 28 Oct 2026 rebuilt in a test root (links to the real days and the chains' state through 27 Oct) equals
the nightly's X1 parts file by file (BASELINE.tsv), ISOLATION OK (the dev trees and the GitHub folder forbidden).
