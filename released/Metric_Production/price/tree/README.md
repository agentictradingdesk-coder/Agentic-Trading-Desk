# tree/ (Metric_Production / price V1.1): the copied folders, in the dev tree's layout

Every file here is an exact copy (VENDOR.tsv: dev sha16 = home sha16), never edited; changed only at its source, then vendored again.

| folder | owner | use here |
|---|---|---|
| team/LAYERS/scripts/price_v1/ | LAYERS | make_price_past_v1 (the PRICE maker of the nightly) and its tests |
| team/PRICES/code/e_px2/ | BED | the 3 s bins from Tardis trades (px3s_tardis_day_v4, px3s_tardis_v1, _v3, px3s_v2) |
| team/LAB3/code/lab3/ | LAB2, LAB1 | lab3: bins.write_bins, the writer, the reader, the lab law |
| team/LAB3/code/lab/ | TREE | the lab's guard (guard, guard_v5, guard_v6, periods_v5), paths, prices (read_px3s2 rules) |
| team/LAB3/METRICS_V1.tsv | LAB1 (register) | the writer's catalog |
| team/BED/scripts/bench/config/ | BED | ALLOWED_PERIODS_V5.tsv: the owner's periods the guard reads (pinned) |
| team/BED/seats/TREE/scripts/meaning/ | TREE | guard_rss_v2: the RSS cap of the run |
| team/BED/seats/EDGE2/scripts/ | EDGE2 | relief_run_v1: macOS memory relief and the 3.6 GiB watchdog |
