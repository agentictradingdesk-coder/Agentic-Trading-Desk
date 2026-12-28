# CHANGELOG: layer0 (Metric_Production)

- LAYER0_V1_2_4 (6 Nov 2026, RELEASE; LAYERS): CODE. raw_roll_year_v6.py edition 6b (45cbbdcfcd0eae40, was d2e58ee15ced7291): a coin's file of a day is named only when the roster of that day's week holds the coin ( dropped OP and BONK; the week of 2 Nov roster has 84 coins, but the 10-day window's union of rosters still asked for their files of 2 to 5 Nov, so 20261105 stopped at RAWCHECK). Units selftest_v6b (failed 3 of 4 before the fix, 40 of 40 after). run_day_v48.py: RAWROLL_PIN moved to it. VENDOR.tsv: those two rows only. Nothing else changed.
- LAYER0_V1_2_3 (2 Nov 2026, RELEASE): pages only, how to change this tool; code byte-identical to LAYER0_V1_2_2.
- LAYER0_V1_2_2 (2 Nov 2026, RELEASE): pages only after a fresh-agent test: edition names and paths; code byte-identical to LAYER0_V1_2_1.
- LAYER0_V1_2_1 (2 Nov 2026, RELEASE): pages only, code byte-identical to LAYER0_V1_2.
## V1.2 (LAYERS, 31 Oct 2026
team/LAYERS/notes/stage2_v1/PLAN_DROP_FIRES_V1.md)
- producers/LIST.txt: 38 producers, Y3 out (its doc subfolder producers/Y3 stays: the dev tree is never moved; not run, not
  expected); run_day's --expect is producers/LIST.txt itself
  (V1.1: FULL_51_EXPECT_NOFIF_V1.txt, the same 39 names in a second list); the kept text KTL without Y3.
- run: the chain plan gets "" as its fire folder (bin/chain_plan_v1.py unchanged: its fire guard runs only when a folder is given);
  no fire folder test; FIRES_DIR out of the settings keys, the settings file and check. NEWS (no whole news for the next day) ends
  rc 8 NOT BUILT (V1.1 ended 0, which the supervisor read as layer 0 OK with nothing built).
- Board lines cut at 570 characters (the rule book: under 578; V1.1 cut at 600).
- units: tests/test_chain_plan_nofires_v1.py (the plan without fires, the news guard, this home's own texts).
- No copy under tree/ changed (VENDOR.tsv, PATCHES_V1.json as V1.1). The year roll's engine fire lists of a day without a fire
  file are empty packs (prod_reader_fire_list_v1: NO_FILE, has False; the READY step rc 0).

## V1.1 (LAYERS, 30 Oct 2026, 17:4xZ; for the nightly's switch to the installs, team/LAYERS/notes/stage1_v1/PLAN_STAGE1_V1.md)
- `run` takes an optional 5th argument GAPS = <file>@<its sha16> (refused before any output when malformed, missing, another sha16,
  inside this home or under FORBID) and passes it to run_day_v48 as --year-raw-gaps: the daily build supervisor's RAWCHECK repair.
- run_day runs in the background with a TERM/INT/HUP trap that stops it, the pool's members (day_build_v58 poolrun <J>) and anything
  naming the run folder, then ends exit 9 'STOPPED by a signal' (the dev l0 job V35 did the same; the supervisor reads it as SIGNAL).
- No copy under tree/ changed (VENDOR.tsv, PATCHES_V1.json as V1.0).

## V1.0 b notes (30 Oct, J20264473/82)
- bin/l0_shim_v1.py maps the pinned copies' dev paths to this home (import, open, open_code, spec_from_file_location; workers via
  bin/l0site); run_day writes EQUAL (the compare counts EQUAL); the lab3 package copied whole; PK_CODE and the boards folder exported.

## V1.0 (LAYERS, 30 Oct 2026)
- First release as one home (H1-H21): the nightly layer-0 job (V35, l0.<J>.job.sh) and the remake (make_remake_l0_v1) as one command,
  layer0.sh; run_day_v48, the layer-0 home L0_y52f11 and every file a traced run opened, copied under tree/; the 39 producers' subfolders.
