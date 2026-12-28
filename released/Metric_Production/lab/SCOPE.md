# SCOPE: lab (Metric_Production V1.0)

**Answers:** the 47 lab readings of every coin at every minute end of one day (part LAB) and the 4 split top-coin codes (part LABTOP),
computed by TREE's one computation (tv2/derived_v2) from that day's stored readings, never by a second computation.

**In scope:** one day a run; the readiness of its inputs (BASE of D and D-1, PCT of D); writing LAB and LABTOP into a run folder (test) or
into lab days (publish); the exact rebuild check against lab days.

**Not in scope:** BASE (layer0 tool), PCT and BAND (pct tool), PRICE (price tool); judging what a reading means (Metric_Register); waiting
for inputs across hours (the daily build's chain does that; this tool refuses a day whose inputs are not there).

**Success:** a run from the install rebuilds a known day's LAB and LABTOP file for file and cell for cell as lab days holds them, with
ISOLATION OK.
