# ARCHITECTURE: price (Metric_Production V1.1)

```
price.sh run <D>          (settings: PYTHON, LAB_DAYS, TARDIS_ROOT, ROSTER_DIR, LAB_WD, STATE, OUT, FORBID, QUIET, RSS_MB, RELIEF_GIB)
  inputs first: TARDIS_ROOT/binance-futures has trades of D; ROSTER_DIR/ROSTER_<Monday of D>.csv exists     -> else REFUSED (exit 2)
  env: LAB_WD (lab/paths.py's drive), LAB_TEAM = the guard's book folder (STATE/LAB or the run folder)
  ulimit -n 4096; guard_rss_v2 RSS_MB -- python -W ignore relief_run_v1.py --lim RELIEF_GIB make_price_past_v1.py
        TARDIS_ROOT <days root> <run>/receipts <roster> tree/team/PRICES/code/e_px2 tree/team/LAB3/code tree/team/LAB3/code D
     the lab guard (guard_v6, purpose build) -> px3s_tardis_day_v4 per roster coin (D-1 and D files, never D+1) -> lab3/bins.write_bins:
     part PRICE written only when the day is COMPLETE; receipt PRICE_DAY_<D>.tsv last
  every Python process loads bin/isolation/sitecustomize.py: ISOLATION OK or FAILED
price.sh same <run>       compare_parts_v1 -> BASELINE.tsv
```

The arguments are exactly the nightly price step's (team/LAYERS/notes/build_day_v1/20261029/jobs/price.20261636.job.sh), with every path
inside this home. The nightly copied lab3/*.py into its receipt folder and passed that copy; here the lab3 copy of this home is passed.
