# tree/: the copied folders of Live/live_layer (dev tree layout; exact or patched copies listed in ../VENDOR.tsv)

| folder | owner | use here |
|---|---|---|
| team/LIVELAYER/code | LIVE4 (built by BUILD1/BUILD2) | shadow v18 and its import chain (engine v16, alarms v4, seal v9, catalog v3, out v3, a1 v3, price, feed v5, older editions it imports), code tests |
| team/LIVELAYER/indicators, flow, book | LIVE4 (BUILD1/BUILD2) | NAUTILUS indicators, flow and bands, the live book; their tests |
| team/LIVELAYER/tests | TEST2 | the live layer's acceptance suite (oracle, L-T1..L-T19), run on engine v16 |
| team/LIVELAYER/launchd | LIVE4 | settings_shadow_v8.json (render's template) and installed_20261030/ (the plist as installed: a document) |
| team/FEED/code, tests | FEED (LIVE4) | the recorder's readers the follower uses; three FEED test helpers the L-T tests import |
| team/LAB3/code/lab3, lab; team/LAB3/METRICS_V1.tsv | LAB1 | lab3 (write, read, bands, law), lab paths; the metric catalogue the indicator tests read |
| team/BED/scripts/cusum/frozen_c22_7e2a11d33f0ed7f4/cusum | BED | the c22 CUSUM package (C0) |
| team/RESEARCH/tools/alarms; team/RESEARCH/alarms | SCOUT | a01_onset_v2, a02_climax_v3; the C0, A01, A02 cards (sha16 checked at start) |
| team/PRICES/code/e_px2 | PRICES | the PRICE rule (px3s) |
| team/LAYERS/scripts/price_v1 | LAYERS | make_price_past_v1 (the price maker) |
| team/PCTMAKER/code | PCTMAKER | band_maker (the bands) |
| testbed/value_audit/code/L0_y52f11/value_audit/code, registers | DB2 (the producers' frozen home) | NAUTILUS v4, C13 v3, B1-B3, A1 v3, their readers, edition_loader_v1 and PRODUCER_EDITIONS.tsv |
