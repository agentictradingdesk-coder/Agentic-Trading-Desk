# hl_download (Daily_Build, V1.0)

Edition: HL_DOWNLOAD_V1_0_3 (pages only; code byte-identical to HL_DOWNLOAD_V1_0).

The Hyperliquid download of the nightly build: **the day's Hyperliquid node files** (every fill with both accounts and the start
position, the liquidations, the funding events that give every account's position each hour), copied from Hyperliquid's own bucket
`s3://hl-mainnet-node-data` into the archive, for day D and D+1, exactly as the nightly's HL step does before QUANT's HL tool reads them.

a rule of the owner: every tool runs from the release folder alone; stage 2 of the nightly's switch to the installs
(`team/LAYERS/notes/stage2_v1/PLAN_STAGE2_V1.md`). Owner LAYERS; the sync tool and its aws settings are LIVE4's, copied exactly.

## Commands (from the install: `cd ~/volat_release/Daily_Build/hl_download/current`)

| Command | What it does |
|---|---|
| `bash hl_download.sh check settings/SETTINGS_MAC_MINI.env` | settings, the python, zsh, aws, the archive drive, the owner's HL gate, OUT, fingerprints, path scan |
| `bash hl_download.sh units settings/SETTINGS_MAC_MINI.env` | the home kit's tests, LIVE4's sync tests (6 of 8), this entry's tests T1-T11 (no network) |
| `bash hl_download.sh run settings/SETTINGS_MAC_MINI.env <D>` | sync D and D+1 (YYYYMMDD) into DEST; one line per day; a run folder in OUT |

Exit of `run`: 0 both days synced and complete (or skipped by the sync's own backfill guard); 1 hours missing after the sync (D+1's later
hours, normal before D+1 ends); 5 NOT RUN, the gate does not read RUN; 3 a step or a check failed; 2 refused before any output.

## What runs (every file is in this folder)

- `tree/team/LIVE4/tools/hl_node_sync/hl_node_sync_v1.py` (LIVE4, exact): one day: runs the downloader, then writes `MANIFEST_<D>.tsv`
  (48 hour files: bytes and sha16, or MISSING) whole.
- `tree/team/LAYERS/tools/hl_sync_v1/hl_download_v5.sh` (LAYERS, patched): `aws s3 sync` of the day's two folders, requester pays,
  resumable, with LIVE4's `aws_s3_capped.cfg` (10 MB/s, 2 requests). It waits while the gate reads PAUSE (its own 60 s loop, as in the
  dev tool). The patch (PATCHES_V1.json): the archive, the gate folder and the aws settings come from the settings; unset, it stops.

## Data it reads and writes (never copied here)

- Reads: the owner's gate `STOPS/HL_DOWNLOAD_GATE.txt` (first line RUN or PAUSE); the bucket (the owner's AWS user; no keys are read here).
- Writes: `DEST/misc_events_by_block/<D>/<H>.lz4`, `DEST/node_fills_by_block/<D>/<H>.lz4`, `DEST/MANIFEST_<D>.tsv`, `DEST/DOWNLOAD_LOG.txt`;
  the run folder `OUT/hl_download_<D>_<stamp>_<pid>/` (INPUTS.txt, RESULT.txt, sync logs, ISOLATION.log) and `OUT/HL_DOWNLOAD_LEDGER_V1.tsv`.

## Where it lives

- Built in the dev tree: `team/LAYERS/homes/hl_download/` (copies listed in `VENDOR_PLAN.tsv` -> `VENDOR.tsv`, never edited here).
- Released: `RELEASE_HL_DOWNLOAD_V1_0_3.json` -> GitHub `Trading/Daily_Build/hl_download/` (the owner commits).
- Installed read-only: `~/volat_release/Daily_Build/hl_download/HL_DOWNLOAD_V1_0_3/`, pointer `current`. The nightly calls `current`.

## How to change this tool
1. Change only the dev home `team/LAYERS/homes/hl_download`, twin first. Never edit this install or the copies under `tree/`.
2. A copied script: `VENDOR_PLAN.tsv` names its source. Change the source with its owner, then re-copy with `bin/home_v1.py vendor`. A machine path or local patch: `PATCHES_V1.json`.
3. Write a test that fails before the change. Run `bash hl_download.sh check` and `bash hl_download.sh units` as runner jobs.
4. Update this page, the card and `CHANGELOG.md`, then follow skill volat-release.
