# feed: tool card
V1.10.6 (4 Dec 2026): the availability lane reads live parts one batch at a time and runs on the system memory pool (a bookTicker hour peaked at 8-11 GB on V1.10.5).
V1.10.5 (4 Dec 2026; V1.10.4 held): the V1.10.4 code; the equal gate runs the old lane unbounded too (V1.10.3 has the budget).
V1.10.4 (4 Dec 2026): the availability lane counts the keys of a signed file and its twin on arrow columns instead of two Python sets (a bookTicker hour: 2.1 GB at peak instead of 12-16 GB, 4 s), the same numbers.
V1.10.3 (3 Dec 2026; V1.10.2 held): the availability lane is bounded per run (1 hour, 780 s, load pause included); the old lane agent removed.

Edition: LIVE_FEED_V1_10 (26 Nov 2026: FEED-HL adds a minute-end info l2Book poll for BTC ETH SOL HYPE ZEC, rows in hl_book with src rest). Before: LIVE_FEED_V1_9 (6 Nov 2026, TEST, held until review: every input of the five services LIVE, RELEASE or OWN; ARCHITECTURE.md 5.5). Before: LIVE_FEED_V1_8_3 (pages only; code byte-identical to LIVE_FEED_V1_8_2).

> The market-data feed of the owner's live side (paper research: nothing trades). It records Binance USD-M futures (FEED-A, with Deribit
> DVOL) and Hyperliquid (FEED-HL), judges both recorders, tells batch jobs RUN or PAUSE, and writes availability side files for
> research. Owner seat: LIVE4. Every command and output, exact: `TOOL.json`. Every file and field it writes: `DATA_DICTIONARY.tsv`.
> How to add a stream, an exchange, a rule or a disk: the Live area's `PLAYBOOK.md`, then `REGISTER.tsv`.

## In one line
Five launchd services write into four data folders (settings keys FEED_ROOT, HEALTH_OUT, GATE_DIR, AVAIL_OUT); one command,
`feed.sh`, checks, tests, proves and renders them from this folder.

## The five services
| service | does | runs | switch |
|---|---|---|---|
| FEED-A recorder | Binance futures + DVOL into FEED_ROOT; its child seals every hour | KeepAlive, LaunchDaemon (root) | the owner installs, in the window |
| FEED-HL recorder | Hyperliquid into FEED_ROOT (sealed by FEED-A's child) | KeepAlive | release job |
| health | judges both recorders every 5 s: HEALTH_NOW.json, alerts | KeepAlive | release job |
| gatekeeper | RUN or PAUSE for batch jobs, once a minute | every 60 s | release job |
| availability lane | side files (the clock of each row) for sealed hours | every 15 min | release job |

## Use it when
- You need to know if recording is healthy, or why the gate says PAUSE (`REGISTER.tsv` F13, F14).
- You read recorded data: sealed hours and their availability clock (F12).
- You add a stream (F01-F05), an exchange (F06), a health rule (F07), a disk (F08), a gate rule (F09).

## Do not use it for
- refilling holes from Binance's daily files (feed_refill), the live minute values (live_layer), archive copies (DSK);
- stopping a job (jobs wait on the gate themselves), or installing a service by hand (`PROTOCOL_LIVE_V1.md`).

## Run it
From the release folder (`${HOME_DIR}/volat_release/Live/feed/current`), as a runner job, settings
`settings/SETTINGS_MAC_MINI.env` (every key documented in `settings/SETTINGS_EXAMPLE.env`):

| command | does |
|---|---|
| `bash feed.sh check <settings>` | python, data folders, disks, fingerprints, machine-path scan |
| `bash feed.sh units <settings>` | every suite on planted data, guards S01-S08, mutants, scenarios twice equal; ISOLATION |
| `bash feed.sh equal <settings> <old edition>` | the change gates: old code against this code, byte for byte |
| `bash feed.sh render <settings>` | the recorders' settings json and the 5 plists for this machine (nothing installed) |
| `bash feed.sh release <settings> <NAME>` | units, then RELEASE_<NAME>.json (dev home only) |
| `bash feed.sh read <settings> <run folder>` / `submit <settings> units <claim>` | print a result / queue units as a job |

Exit 0 done, 2 refused before any output, 3 a check or a suite failed (RESULT.txt says which).

## What you get
| file | is |
|---|---|
| `<GATE_DIR>/BACKFILL_GATE.txt` | line 1 RUN or PAUSE; line 2 the time and the reason |
| `<GATE_DIR>/RECORDER_HEALTH.txt` (V1.10.1), `gate_log.tsv` | the real reading OK / WARN; one line per change |
| `<GATE_DIR>/RECORDER_STATE.txt` | always RUN for job gates (V1.10.1: the recorder never holds a job; only RAM guards do) |
| `<HEALTH_OUT>/HEALTH_NOW.json`, `alerts_<D>.tsv` | health now; START and END lines |
| `<HEALTH_OUT>/RECV_P99_<H>.tsv` + `.ok` | receive delay p99 per stream and hour (BUILD reads it) |
| `<FEED_ROOT>/live/`, `sealed/day=<D>/` | live parts; sealed hours, MANIFEST.tsv, SEALED_<H>.ok |
| `<AVAIL_OUT>/day=<D>/AVAIL.tsv` + side files | the availability clock of sealed rows |

## Know before you use it
- **Two kinds of code.** `code/` is this home's own (gatekeeper gk_, health hc_, lane av_, formats fd_): edit it in the dev home.
  `tree/` holds exact copies of the dev tree (the recorders and their signed library): change the dev tree first, then vendor.
- **Adding a stream touches many tables today** (blocks, two EXCH_TIME tables, two SUFFIX tables, the health table, the lane's plist):
  `PLAYBOOK.md` section 1 lists each one.
- **A behaviour change is its own edition**, on the owner's word; a refactor keeps `feed.sh equal` EQUAL.
- **Machine paths only in `settings/`** (the path scan fails the check otherwise).
- **Live inputs only** (V1.9): every service reads LIVE (the recorder's folders, the exchanges), RELEASE (this release, its settings
  tables) or OWN (its own out folder) inputs, never OUTSIDE (ARCHITECTURE.md 5.5; REGISTER F28). The coin list is the release table
  `settings/data/roster` (a missing week keeps last week's list; a new week is a new release: REGISTER F27).
- **The agent files are guarded**: `tests/test_register_v1.py` fails when a name in REGISTER.tsv, TOOL.json, DATA_DICTIONARY.tsv or
  the area pages is not in the code.

## Check it worked
`check` prints CHECK OK; RESULT.txt ends `UNITS PASS | <run folder>` (or `EQUAL PASS`) and says `ISOLATION OK`. After a switch:
the new pid runs the release's file, HEALTH_NOW.json moves, RECORDER_STATE RUN (PROTOCOL_LIVE_V1 section 7).

## Where everything is
| what | where |
|---|---|
| release (run) | `${HOME_DIR}/volat_release/Live/feed/current` -> `<RELEASE>` |
| GitHub (read) | `${HOME_DIR}/Documents/GitHub/Trading/Live/feed` |
| dev home (change here, then release) | `${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LIVE4/homes/feed` |
| why it is built so | `ARCHITECTURE.md`, `CHANGELOG.md` |
| runner jobs | `team/LIVE4/jobs/<claim>_judge_LIVE4_<name>.job.sh` (dev tree) |
