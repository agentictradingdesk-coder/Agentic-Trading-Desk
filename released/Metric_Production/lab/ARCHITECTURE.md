# ARCHITECTURE: lab (Metric_Production V1.0)

```
lab.sh run <D>            (settings: PYTHON, LAB_DAYS, OUT, FORBID, QUIET, RSS_MB)
  base_ready (tree/team/LAYERS/jobs/lab_v1/base_ready_v1.sh): BASE of D-1 and D whole; PCT of D has index.json   -> else REFUSED (exit 2)
  run folder OUT/lab_<D>_<stamp>/ : days/ = links to every part of D-1 and D (asides, LAB, LABTOP left out), FORMAT.json linked
  guard_rss_v2 RSS_MB -- python labmaker_day_v6.py --in-root days --out-root days --same-root --day D
        --tv2 tree/team/LAB3/LAB3/receipts/proof618_tv2s --lab3 tree/team/LAB3/code --lab tree/team/LAB3/code/lab
        --reg tree/testbed/value_audit/registers --roster tree/team/BED/seats/EDGE1/receipts/q_13302/root_year52__ROSTER_20260112.csv
        --pct part --epath tree/testbed/value_audit/code:tree/team/BED/seats/EDGE1/proposals/fifths_census:tree/team/BED/seats/EDGE1/proposals/pct
     reads D through lab3.days (purpose build) -> TREE's derived_v2.build_derived -> labmaker_write_v1 -> lab3.write: LAB, LABTOP
  every Python process loads bin/isolation/sitecustomize.py: ISOLATION OK or FAILED
lab.sh same <run>         compare_parts_v1 (files) + cmp_lab_parts_v1 (cells) -> BASELINE.tsv
```

The arguments are exactly the nightly sweep's (team/LAYERS/jobs/daily_v1/20261029/20261637_judge_LAYERS_lab_sweep_v2_20261029.job.sh),
with every path inside this home. The sweep's waiting loop is not here: the chain that calls this tool waits.
