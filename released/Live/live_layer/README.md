# Live/live_layer: the live layer's home (V1.4 DRAFT, TEST, NOT REVIEWED; V1.2 31 Oct: the live layer's own code in code/ by layer)

V1.6.4 (4 Dec 2026): the LATE rows are kept in columns (LateStore, about 45 bytes a row instead of about 384 as a dict), so the shadow no longer grows by about 2 GB a day until the seal; the checkpoint holds them as plain arrays; pyarrow uses the system malloc (ARROW_DEFAULT_MEMORY_POOL=system).
V1.6.3 (4 Dec 2026): the shadow re-executes itself once with MallocMediumZone=0, so memory it frees goes back to macOS (V1.6.2's relief call does not reach the medium zone).
V1.6.2 (4 Dec 2026): once a minute the live layer hands memory it has freed back to macOS (malloc_zone_pressure_relief); 1.7 GB of freed-but-held memory showed as used.
V1.6.1 (3 Dec 2026): the day before's last hour (export_23) is sealed to parquet at midnight; V1.6 left it an Arrow part (no data lost).
V1.6 (27 Nov 2026): the export is also written as typed binary (Arrow hour parts sealed to parquet, ll_l4_store_v2); LL_TEXT=0 then turns the text off.

V1.5 (LIVE4, 26 Nov 2026): the A02N alarm setting a02n_G1_Q30 (alarms_v5, engine_v17, entry shadow_v21); see CHANGELOG.md V1.5.

V1.5.1 (LIVE4, 26 Nov 2026): the export adds PRICE.tl (the 3 s bin's last trade time), which the research P3, A02P and P6 rules read; see CHANGELOG.md V1.5.1.

Edition: LIVE_LIVE_LAYER_V1_5_1 (V1.5 built from LIVE_LIVE_LAYER_V1_4_2, the running edition on 26 Nov 2026; earlier history in CHANGELOG.md).

V1.4.2 (7 Nov 2026, data only, LIVE4 judge 03:55Z): the V1.4.1 code with the seed DAYS 20261006-20261106 in a new OWN store
(settings SEED_DAYS .../livelayer_shadow/seed_days_v142, new history/SEED_DAYS_MANIFEST.tsv) and its own band cache (BANDS_CACHE
.../livelayer_shadow/pct_cache_v142): day 20261106 was sealed by V1_3_6 without FLOW_LIVE, so B1-B3 now take it from the seed days.

V1.4.1 (6 Nov 2026, on V1.4): the band table rolls from the first night on the release seed DAYS (history/days/, copied once by
bin/seed_days_v1.py, SEED_DAYS_MANIFEST.tsv); only the codes the live layer bands are in the table. After REVIEW_V1_4_R1: a hole in
the own days carries the newest own rows (never the old seed table); STATUS ends 'band_newest_day=N; band_table_day=O' (O = the oldest
data day any band uses; ALARM BANDS once an hour when O is older than yesterday after 03:00Z); the start is strict on the live kit's rule
with two new settings keys, LIVE_ROOTS (the recorder) and OWN_ROOTS (this tool's stores): a path in neither is refused.
V1.4.1 STORES (LIVE4 judge 23:4xZ, 7 Nov: release and GitHub stay small): the seed DAYS are NOT in the release: an OWN store (settings SEED_DAYS, ${HOME_DIR}/volat_store/livelayer_shadow/seed_days; 31 days 6 Oct-5 Nov, 3,845 files, 319.0 MB), copied ONCE by bin/seed_days_v1.py in the release job (deterministic: it must equal the release's history/SEED_DAYS_MANIFEST.tsv row for row); a strict start refuses NO_SEED_DAYS (bands on, no store named) or SEED_DAYS <store> does not match (MISSING/CHANGED/EXTRA, ll_l0_base.check_store, 0.3 s); the table child gets the store by argument (OwnBands seed_days, engine cfg bands_seed_days). The G1 fixture is a TEST store (settings TEST_FIXTURES/g1, 1,427 files, 41.7 MB; bin/g1_fixture_v1.py), its manifest tests/ll/G1_FIXTURE_MANIFEST.tsv in the release; units refuses before any suite when the store is missing or not its manifest. With 31 days the 30-day window of the first table is whole: B1-B3 own = research on 5 Nov for windows 14 and 30, 2,283 of 2,283 each (J20270405).

V1.4 (6 Nov 2026, SCOPE.md, ARCHITECTURE.md V1.4 sections, CHANGELOG.md): fully independent of research and backtest. The service reads
only the recorder (FEED_ROOT), this release (code/, tree/, settings/data/ rosters, history/ band seed) and its own stores (OUT_ROOT,
STATE_DIR, SPILL_DIR, BANDS_CACHE, EXPORT_DIR, LOG_DIR); an OUTSIDE input refuses the start (code/ll_l1_inputs.py). The settings keys
ROSTER_CSV, A1_ROSTER_DIR, LAB_DAYS, PCT_ROOT, PCTX_ROOT, LAB3_ROOT are gone (the tables below that name them are V1.0's); OUTSIDE_ROOTS
is new. The flow rows and the bands are sealed (FLOW_LIVE, BAND_LIVE); the band table is the live layer's own (code/ll_l4_bandtable.py).
Copied once into this home: settings/data/ (DATA_MANIFEST.tsv), history/ (HISTORY_MANIFEST.tsv), the pct rule code in tree/ (VENDOR.tsv
V1.4 rows, from the released pct tool).

V1.2 (ARCHITECTURE.md, CHANGELOG.md): the service runs `code/livelayer_v1_shadow_v18.py` (code/ holds the live layer's own code by layer and
the V1.2 copies of the rest of its chain); tree/ keeps the other teams' copies and V1.1's LIVELAYER files (the older tests and kits read
them). New: `bash live_layer.sh equal <settings> <old edition folder>` (the change gate) and REGISTER.tsv (where to work). The text below
is V1.0's.

LIVE4, 30 Oct 2026. Built to the team's tool protocol V4.13.
Run and update rules: PROTOCOL_LIVE_V1.md (Live/ in GitHub; team/LIVE4/homes/ in the dev tree).

## What it holds
The live layer as it runs on 30 Oct (com.volat.livelayer_shadow, J20264055): `tree/team/LIVELAYER/code/livelayer_v1_shadow_v18.py`
with engine v16, alarms v4, seal v9, catalog v3, out v3, A1 v3, PRICE, feed follower v5, the indicators (NAUTILUS), flow and bands,
plus everything they load from six other teams, copied exactly (VENDOR.tsv; 14 copies patched, PATCHES_V1.json):

| from | what | why the live layer needs it |
|---|---|---|
| team/FEED/code | feed_v2_read, blocks, segment ... | the follower reads the recorder's live and sealed files |
| team/LAB3/code/lab3, lab | LAB1's lab3 writer and reader, lab paths | the seal writes lab days only through lab3; the bands read through it |
| team/BED/scripts/cusum/frozen_c22_... (cusum/ only) | BED's c22 CUSUM package | the C0 alarm (trigger, signed) |
| team/RESEARCH/tools/alarms + team/RESEARCH/alarms | SCOUT's a01_onset_v2, a02_climax_v3; the three alarm cards | A01/A02 live; the cards' sha16s are checked at start |
| team/PRICES/code/e_px2 | px3s rules | the PRICE rule |
| team/LAYERS/scripts/price_v1 | make_price_past_v1 | the price maker |
| team/PCTMAKER/code | band_maker | the flow bands |
| testbed/value_audit/code/L0_y52f11/value_audit | the producers NAUTILUS v4, C13 v3 (by the edition register), B1-B3, A1 v3, their readers, the register | indicators and flow load them by file, sha16-checked |

The service still runs from the dev tree today; moving it to an installed release follows PROTOCOL_LIVE_V1 section 9.

## The one command
```
bash live_layer.sh check  settings/SETTINGS_<machine>.env
bash live_layer.sh units  settings/SETTINGS_<machine>.env     # every suite from this home, ISOLATION OK/FAILED at the end
bash live_layer.sh render settings/SETTINGS_<machine>.env     # settings_shadow.json + the plist + START.txt -> OUT (nothing installed)
bash live_layer.sh read   settings/SETTINGS_<machine>.env <run folder>
bash live_layer.sh submit settings/SETTINGS_<machine>.env units
```
Exit 0 done, 2 refused, 3 a check or suite failed. Outputs only in OUT; one ledger line per run.

## Data and settings (inputs checked first; data never copied)
| key | what | read/write | rebuild |
|---|---|---|---|
| FEED_ROOT | the recorder's root, followed live | read | it is the recording (see Live/feed) |
| ROSTER_CSV | the feed's coin list | read | knowledge/roster |
| A1_ROSTER_DIR | the A1 producer's weekly rosters | read | ARCH's year root; **on the Mac it sits in a WDBLACK scratch folder (work_ARCH/roots/root_year52r): a clean-up there would stop A1** |
| OUT_ROOT | the live lab days (lab_days_live) the seal writes | write | from the recording, by the live layer's replay |
| STATE_DIR, SPILL_DIR, BANDS_CACHE, LOG_DIR | checkpoints, spill, percentile cache, logs | write | yes (a COLD start rebuilds them) |
| LAB_DAYS | the BUILT lab days the bands read | read | LAB1's build |
| PCT_ROOT, PCTX_ROOT, LAB3_ROOT | lab3's own stores when the bands need them (empty = lab3's default) | read | LAB1 |

## Files
- `live_layer.sh`, `bin/render_v1.py`, `tests/test_live_layer_home_v1.py` (this home's own code and tests);
- `bin/home_v1.py`, `bin/path_scan_v1.py`, `bin/isolation/sitecustomize.py` (the home kit team/RESEARCH/tools/home_kit, exact copies; its tests run in units as tests/test_home_kit_v1.py);
- `VENDOR_PLAN.tsv`, `VENDOR.tsv`, `PATCHES_V1.json` (14 files), `PATH_ALLOW.tsv` (70 lines, each with its reason; three marked
  "to verify in review");
- `SCOPE.md`, `ARCHITECTURE.md`, `REQUIREMENTS.md`, `CHANGELOG.md`, `TOOL_CHECKLIST.md`, `tree/README.md`.

## Status
In the release folder, so released. What has been proven: `RUN_PROOF.md`, `CHANGELOG.md`.
