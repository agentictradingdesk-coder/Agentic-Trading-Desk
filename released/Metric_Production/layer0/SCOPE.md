# SCOPE: layer0 (Metric_Production V1.0)

**Answers:** the layer-0 readings of a day: every producer's `BASE.<G>` (and `TAIL.<G>`, the carry into the next day) in the lab days.

**In scope:** the nightly chain pass (the days after the year's last PASS up to a cap, with the nightly job's gates), re-making a
published day (test into a test root, or real: set aside, build, publish), one producer alone in a test, the units the nightly runs.

**Not in scope:** the feed and its fills (Daily_Build: feedday, feedfill), the packs' raw (the year root's build_raw), the X1 chains,
PCT, BAND, LAB and PRICE (their own tools), the register (Metric_Register), deciding when to run (the Daily_Build chain).

**Success:** the same inputs give the same parts as the nightly built them (a remake test compares every member with the version in
force: SAME), run from the install with the dev tree and GitHub forbidden (ISOLATION OK).
