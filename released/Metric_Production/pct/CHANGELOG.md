# CHANGELOG: pct (Metric_Production)

- PCT_V1_5 (27 Nov 2026, LAYERS; the owner via LIVE4 (continuous live day, PLAN_CONTINUOUS_LIVE_DAY_V1): the nightly becomes gap fill only; coordinator brief 27 Nov 2026 16:06Z): the opt-in part-day mode (`partday`, see README); the default path and every nightly command unchanged (byte proof in team/LAYERS/notes/partday_v1).
- PCT_V1_4 (2 Nov 2026, RELEASE): pages only, how to change this tool; code byte-identical to PCT_V1_3.
- PCT_V1_3 (2 Nov 2026, RELEASE): pages only, code byte-identical to PCT_V1_2.
## Unreleased (landed in the dev home by the LAYERS implementer, 31 Oct 2026; LAYERS releases: RULINGS_V1 17)
- P1: units test the code the night runs: the split-day tests on pct_day_v3 (tests/test_pct_split_v3.py) and test_pct_day_v3.py vendored (923c12c5); pct_day_v2 kept as their reference.
- Code review (REVIEW_CODE_pct_V1_2): one version source (register's release_of copied; VERSION=V1.1 gone); run folders _<stamp>_<pid>, a plain mkdir.

## V1.1 (LAYERS, 31 Oct 2026: the engine's fires and Y3 dropped; team/LAYERS/notes/stage2_v1/PLAN_DROP_FIRES_V1.md)
- BGROUPS: 32 B groups, Y3 out (layer 0 V1.2 builds no BASE.Y3). The B groups of PCT24 came from prod_FIFTHS_v11's B rules (every
  producer with a YES name, Y3 in), so the write asked for Y3's stage: the step is now pct_day_v3 (= pct_day_v2 e2816a4a with ONE change,
  --prods=G1,..; tests team/LAYERS/scripts/pct_v2/test_pct_day_v3.py), called with the 32 BGROUPS by the stage (bin/stage_one.sh) and the write.
- VENDOR_PLAN: + tree/team/LAYERS/scripts/pct_v2/pct_day_v3.py (pct_day_v2 kept: v3 is made on its text). No other copy changed.

## V1.0 (LAYERS, 30 Oct 2026)
- First release as one home (H1-H21): the nightly PCT stage and write (file_pct_v6's jobs) run from this home with one settings file.
  The code is unchanged (copies); four store paths come from the settings (PATCHES_V1.json).
- `same` (bin/same_parts_v1.py): data files by sha16; index.json by key, built_utc and the code map as INFO; an input entry naming a
  part of the same day rebuilt in the run follows that part's new index (the BAND indexes name D's PCT index sha16).
- `units` runs the same_parts selftest too.
