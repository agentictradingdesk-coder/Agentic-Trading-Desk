# daily_chain (Daily_Build V1.0): the nightly build's own machinery, from the release folder

Edition: DAILY_CHAIN_V1_0_2 (pages only; code byte-identical to DAILY_CHAIN_V1_0).

**What it is.** The machinery that builds each finished day: the hourly tick (the week's rosters, the go, the BUILT marker, the HL and intel
steps, the 12 UTC alarm), the supervisor of day D and its job maker. a rule of the owner: every tool runs from the release folder alone; the GBs of data stay outside. Every script it runs is an exact copy in `tree/` (VENDOR.tsv) or this home's own
(`daily_chain.sh`, `code/`, `templates/`, `bin/`). The steps call their tools' installs, each read once from its `current`: Daily_Build
roster, hl_download, downloads, feed_day; Metric_Production layer0, price, pct, x1_chains, lab, hl_live_day_tool, intel_day_tool
(TOOLS_R1.tsv). The data seller fallback is retired (the owner 31 Oct): a day the recorder has not sealed by D+1 06:00Z waits for it.

**Commands** (settings: one file per machine, `settings/SETTINGS_MAC_MINI.env`; keys in `settings/SETTINGS_EXAMPLE.env`)

| Command | Does |
|---|---|
| `bash daily_chain.sh check <settings>` | the python, the data folders, the board, OUT, every pin, the 12 installs, the kit's check, the path scan |
| `bash daily_chain.sh units <settings> [<D>]` | every copy's tests (the ones the dev supervisor job runs) and this home's, the shim and the isolation hook on |
| `bash daily_chain.sh tick <settings>` | what the LaunchAgent runs at :12 every hour (= dev tick v14 with this home's copies) |
| `bash daily_chain.sh supervise <settings> <D> <J>` | what the BUILD_DAY_R1 job runs: units, installs, the 24 seals (420 s), build_day_r1 |
| `bash daily_chain.sh dry <settings> <D>` | day D's job texts from this home into OUT/dry_<D>_<stamp>/texts; nothing claimed, nothing filed |

Exit: 0 done; 3 a check failed; 4 units red; 7 a pin or an install missing; 2 refused before any output.

**How the night runs from here.** The LaunchAgent com.volat.layers_daily runs
`/bin/bash ${HOME_DIR}/volat_release/Daily_Build/daily_chain/current/daily_chain.sh tick ${HOME_DIR}/volat_release/Daily_Build/daily_chain/current/settings/SETTINGS_MAC_MINI.env`
(the owner switches the plist; launchd is his). The go files one BUILD_DAY_R1 job per day; that job resolves `current` at its start.

**Data, outside the release** (the settings name them; allowed by name in the isolation): the board `hb/`, `team/LAYERS/notes/`,
`team/LAYERS/receipts/`, the day texts `team/LAYERS/jobs/daily_v1/<D>/`, the runner, the recorder `_feed_ssd/`, the gates
`team/FEED/stops/`, the week rosters `knowledge/roster`, the stores on WDBLACK, SEAGATE8, Expansion and `${HOME_DIR}/volat_store`.
Run folders: OUT (`${HOME_DIR}/volat_store/daily_chain_runs`).

**Way back.** Point the plist back at the dev tick (`team/LAYERS/tools/daily_chain_v1/daily_chain_tick_v2.sh`); the dev chain is untouched.
A day half built by one chain is resumed by the other (both read and write the same STATE.json under notes/build_day_v1/<D>/).

**Proof.** The shakedown in this home J20264785 (all checks, 15 of 15 unit sets, isolation OK, the A/B of day 20261031's 12 texts SAME);
the release's own proof from the install: RUN_PROOF.md and BASELINE.tsv.

## How to change this tool
1. Change only the dev home `team/LAYERS/homes/daily_chain`, twin first. Never edit this install or the copies under `tree/`.
2. A copied script: `VENDOR_PLAN.tsv` names its source. Change the source with its owner, then re-copy with `bin/home_v1.py vendor`. A machine path or local patch: `PATCHES_V1.json`.
3. Write a test that fails before the change. Run `bash daily_chain.sh check` and `bash daily_chain.sh units` as runner jobs.
4. Update this page, the card and `CHANGELOG.md`, then follow skill volat-release.
