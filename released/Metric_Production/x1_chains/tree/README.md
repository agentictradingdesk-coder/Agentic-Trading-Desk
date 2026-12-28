# tree/ (x1_chains V1.0): exact copies of the dev tree's files, in its layout (VENDOR.tsv names each source and sha16)

| folder | owner | use here |
|---|---|---|
| team/LAYERS/scripts/producers_v6 | LAYERS | chains_v10 (files the jobs), addon_day_v3 (runs a day), its test (both path-patched: PATCHES_V1.json) |
| team/LAYERS/scripts/flowx_v1 | LAYERS | flowx_accept_v1 (FLOWX b loop, LAB1 rule (a)) and its test |
| team/LAYERS/scripts/raw_v1 | LAYERS | raw_roll_year_v5 (addon_raw_v1 runs it: ADDON_RAW_ROLL), its tables |
| team/PRODUCERS/code, readers | LAB2, EDGE2 | the add-on core and the stream readers (pinned by addon_day_v3; .c and .dylib exact) |
| team/BED/seats/EDGE1, PB3, PB5 | EDGE1, PB3, PB5 | the producers' files (BOOKX ed2, COST, BOOKX v1, FLOWX, POSX ed4, VOLX, RETX, LIQX ed2) |
| team/LAB3/code/lab3 | LAB1 | lab3: days, parts, write, law |
| testbed/value_audit/code | JUDGE | paths_v1 (pinned; its roots from the environment) |
| team/BED/seats/TREE/scripts/meaning | TREE | guard_rss_v2 |
