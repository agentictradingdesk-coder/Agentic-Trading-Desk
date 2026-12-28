# ARCHITECTURE: roster (Daily_Build V1.0)

```
roster.sh run <M> [publish]          (settings: PYTHON, BUILD_DIR, YEAR_DIR, LIVE_DIR, OUT, FORBID, QUIET)
  inputs first: M a Monday; BUILD_DIR, YEAR_DIR, LIVE_DIR exist                          -> else REFUSED (exit 2)
  test: OUT/roster_<M>_<stamp>_<pid>/{build,year} with the week before copied in;  publish: BUILD_DIR, YEAR_DIR themselves
  python tree/team/LAYERS/scripts/roster_v3/roster_week_v3.py --monday M --build-dir <b> --live-dir LIVE_DIR --year-dir <y>
         --owner-drops tree/.../OWNER_DROPS_V1.tsv@<its sha16>
     (1) build roster: roster_rule_v3 (= roster_rule_v2 loaded by its pin 13630a74, + the owner's drops) from <b>/ROSTER_<M-7>.csv and
         LIVE_DIR's weekly lists -> <b>/ROSTER_<M>.csv (O_EXCL; there: BUILD ALREADY; the live list of M missing: BUILD NOT READY, rc 3)
     (2) year roster: <y>/ROSTER_<M-7>.csv's rows less the drops in force on M -> <y>/ROSTER_<M>.csv (O_EXCL; there: YEAR ALREADY)
  every Python process loads bin/isolation/sitecustomize.py: ISOLATION OK or FAILED
  RUN <M> PASS (rc 0) | WAIT (rc 3: exit 4) | FAIL (exit 3)
roster.sh same <run>                 cmp of <run>/build/ROSTER_<M>.csv with BUILD_DIR's, <run>/year/ROSTER_<M>.csv with YEAR_DIR's
```

The arguments are exactly the nightly weekly job's (ROSTER_WEEK_V3: --monday, --owner-drops <file>@<sha16>) plus the three folders the dev
tool otherwise takes from its defaults; every script is this home's copy. The output names the week before, the live lists and the drops
file by basename and sha16 only, so a run from any folder gives the same bytes.
