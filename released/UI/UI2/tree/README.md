# tree/ and tree_old/: the copies UI2 runs (VENDOR_PLAN.tsv -> VENDOR.tsv; exact unless PATCHES_V1.json says)
| folder | owner | use here |
|---|---|---|
| tree/team/LAB3/code/lab3/ (+ METRICS_V1.tsv, NAMES/) | LAB1 | the one reader of lab days: the Day tab's values, bands, PCT tables, names |
| tree/team/LIVELAYER/code/ (feed_v5, a1_v3, out_v3) + CATALOG_V1.tsv, CATALOG_SEAL_V1.tsv | LIVE4 | the classes the live checkpoint names (u2_livesnap unpickles it); the Live tab's codes and names |
| tree/team/BED/scripts/cusum/frozen_c22_7e2a11d33f0ed7f4/ | BED | the CUSUM classes inside the live checkpoint |
| tree/team/FEED/code/ (feed_v2_read, blocks, segment) | LIVE4 (FEED) | the Live fast lane reads the feed through it |
| tree/team/RESEARCH/tools/news_class/news_class.py | LIVE5 | the News tab reads its KINDS list as text (never run) |
| tree_old/tools/ (notyet, store_address, period_resolve, plant_aim, week_universe, canon_v13_edition) | old tree | era and not-yet words in u2_read; read the old tree's DATA root (settings U2_FORENSICS_ROOT) |
When an owner changes a source, `bin/home_v1.py check <dev root>` says DEV_DRIFT; a new edition vendors again (`vendor --update`).
If the live layer moves to another engine version (other class modules), add its modules here and vendor again.
