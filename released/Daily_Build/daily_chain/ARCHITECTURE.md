# ARCHITECTURE: daily_chain V1.0

1. **Entry** `daily_chain.sh`: reads one settings file (KEY=VALUE only, unknown keys refused), then puts in every Python process
   `bin/dcsite/sitecustomize.py`, which loads the shim `bin/dc_shim_v1.py` and then the kit's isolation hook `bin/isolation`.
2. **The copies** `tree/` (VENDOR.tsv, 166 files, exact: the pins between them hold). The shim maps every dev path of a copy
   (`${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/<rel>` or the old root's) to `tree/<rel>` when that copy is here, for
   open, io.open, open_code, imports (sys.path hooks, spec_from_file_location), isfile and exists. Any other dev path is data.
3. **The job maker** `code/daily_day_r1.py`: daily_day_v12's build (pinned 096356364dbbc3f3), then for each text (a) a step with its own
   install keeps v12's head to its first `J=` line and gets this home's body (`templates/<STEP>_R1_BODY.sh`, pinned): dlinv, pull_g_m,
   pull_f (downloads), feedday (feed_day); (b) `rewrite_r1.map_text`: every dev path of a copy -> this install's tree; (c)
   `rewrite_r1.left`: a text that would still run dev code STOPS the build by name.
4. **The supervisor** `code/build_day_r1.py`: build_day_v3's (pinned eca1287c5f64ef38, with two parts dropped) with its job maker
   and its marker, HL and intel filers from the tree (HL from `templates/HL_LIVE_DAY_R1.job.sh`: the hl_download install, then the HL tool).
5. **The tick** `daily_chain.sh tick` = dev tick v14: the roster filer (`--tpl` the tree's ROSTER_WEEK_V4), the go file_build_day_v4
   (`--tpl BUILD_DAY_R1`, `--g5 code/g5_retired`), the marker, the HL and intel filers, the 12 UTC alarm; one isolation line per tick.
6. **Contracts kept**: the pulls wait for their list's log line `END rc 0` (team/LAYERS/notes/dl_v1/JOB<J>.log) and its run folder's last
   line `RUN <D> OK`; layer 0 waits for the swap's `== END rc=0`; every state, note, receipt and board line where the dev chain writes it.
7. **Isolation**: FORBID = the dev trees and the GitHub folder; ALLOW = this home, the settings and ALLOW_DATA. Units, dry and tick runs
   end with `ISOLATION OK` or name the files opened.
