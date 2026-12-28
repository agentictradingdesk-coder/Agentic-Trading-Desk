# live_inputs V0_14 (LIVE4 lane KIT2, 7 Nov 2026): WARM restarts in seconds

V0_14_15 (8 Dec 2026, Scribe, live layer owner): C4 S01-S10 and C7 S01-S07 were empty (TOP_HOLE) on every minute from 7 Dec 12:43Z: the COLD start of 7 Dec 12:10Z sampled C4 to 12:42, then its SELF-FILL ticked 11:40 to 12:42 and c4_lines set C4's clock back to each of those minutes, so 63 minutes were sampled twice and every coin's samples ran 3,180 s ahead of their clock (each top 53 min old at its sample, none within the 30 s rule); every WARM start since carried it in the slot (proven on main's warm hour parts and slot). Now (1) a minute ticked after C4's samples passed it reads LATE_TICK and never moves the clock back; (2) before each minute every coin's samples are checked against their clock (code/ll_c4_live_v3.py cut/pad, said in the log as C4 CLOCK); (3) a slot whose C4 samples are off their clock is refused and the start runs COLD (WARM SLOT REFUSED main). tests/test_c4_align_v1.py in units.

V0_14_14 (4 Dec 2026): this tool's own past days of the context (up to 45 days, ~36 MB a day, ~1 GB in each of main, coin and ctxm) are read-only memory maps of their own bytes in MM_DIR, shared by the three processes, not held in each process's memory (ll_ctx_live_v4.map_day).
V0_14_13 (4 Dec 2026): every runner starts with ARROW_DEFAULT_MEMORY_POOL=system: pyarrow uses the system malloc, not its own mimalloc pool (main held 654 MB there, shown as IOAccelerator).
V0_14_12 (4 Dec 2026): every runner starts with MallocMediumZone=0: freed memory goes back to macOS (V0_14_11's relief call does not reach the medium zone, where main held 2.4 GB).
V0_14_11 (4 Dec 2026): once a minute each process hands memory it has freed back to macOS (malloc_zone_pressure_relief); 9.4 GB of freed-but-held memory in the four services and the live layer showed as used.
V0_14_10 (4 Dec 2026): the memory cap reads the physical footprint (macOS footprint), not ps RSS; caps main 8, coin 4, ctxm 4, flush 2 GB.
V0_14_9 (3 Dec 2026): a memory cap per process (settings RSS_CAP_*_GB: main 8, coin 3, ctxm 3, flush 1): over it the process writes a planned-downtime note and restarts itself WARM after its next slot (at most once in 6 h).
V0_14_8 (3 Dec 2026): at midnight the day before's hour 23 is now sealed to parquet (it never was: its writer stayed open; test S11).
V0_14_7 (3 Dec 2026): the restart-state parts have a retention: once an hour each process removes the parts no start can read (dead lineages after 24 h; current lineage: day parts older than yesterday, hour parts older than 60 h).
V0_14_6 (27 Nov 2026): text back on beside the binary (this tool's own runners still read the exports as text).

V0_14_5 (27 Nov 2026): a restart never ticks a minute it already published (no duplicate minute).

V0_14_4 (27 Nov 2026): only ended hours are sealed (a restart inside an hour no longer splits it), the self-fill reads the binary TICKS too.

V0_14_3 (27 Nov 2026): V0_14_2 with a test fix (the mutants run from a read-only install).

V0_14_2 (27 Nov 2026): no text storage: exports and TICKS as typed binary only (TEXT=0), a newest-minute sidecar per part for the monitors, GAPS.parquet.

V0_14_1 (27 Nov 2026): every restart fills its own missed minutes (ll_selffill_v1), and every export is also written as typed binary: Arrow hour parts sealed to parquet (ll_store_v1); text off after the one-hour comparison (LL_TEXT=0).

Every process (main, coin, ctxm, flush) keeps its own state folder STATE_DIR/<proc>/: the shared kit's two slots (every SLOT_S, 60 s, by a
forked child; the loop never waits) and its SEALED parts (main: one per sealed hour; coin, ctxm: one per day), each written once. A restart
within MAX_GAP_S (120 s) of the newest slot, or PLANNED_GAP_S (7,200 s) after `--downtime`-style note (kit lk_l4_slots.downtime_begin on
STATE_DIR/<proc>), is WARM: it loads the parts and the slot and reads only the rows published since; otherwise COLD (V0_13's start) and named.
Where to look: STATE_DIR/<proc>/warm_up/*.json (every start and why), downtime/DOWNTIME_V1.tsv, the 'START', 'FIRST TICK' and 'SLOT' log lines.
Optional settings keys: SLOT_S (60), MAX_GAP_S (120), PLANNED_GAP_S (7200), DEPTH_S (main's depth books in their own slots; the services use 900) (settings/SETTINGS_TEMPLATE.env). Never raise SLOT_S above MAX_GAP_S - 120: an older slot is refused and the start is COLD. Design: ARCHITECTURE.md "V0_14 in one page".
Kit: tree/live_kit_LIVE_LIVE_KIT_V1_0_1 (vendored, pin 9172617d4da857be; VENDOR.tsv). Tests: tests/test_warm_v0_14.py (in `units`).

# Live/live_inputs, edition LIVE_LIVE_INPUTS_V0_13 (LIVE4, 2 Nov 2026; V0_13 6 Nov 2026; TEST)
Computes the market and coin classification inputs and the context readings live on the 85 coins of this week's list, every coin of the roster, one step at a time, each with the released producer's own code.

**Run:** `bash live_inputs.sh run settings/SETTINGS_service.env` (and `coin`, `ctxm`, `flush`). V0_13: it runs 24/7: RUN_MIN 0 = forever, no exit at 00:00Z, the day rolls in place; RUN_MIN > 0 stops after that many minutes (smokes).
**Output:** `<OUT>/day=<D>/export_<HH>.tsv` and `TICKS_<HH>.tsv`, see DATA_DICTIONARY.tsv.

**What is proven:** on past data C1 72,164 values (J20267039), D3 S01 to S14 83,300 (J20267049), RETX 7,800 (J20267059), nine context families 1,150 cells (J20267092), 163 context market names 16,300 cells (J20267143), and C4 about 21,000 (J20267216), all equal. **What is not:** the live values against the next day's tables; market medians use the 52 coins, research about 50 other coins, so they are not expected to be equal until the lists match.
**`keep` (RELEASE check, 2 Nov):** every file is read back and its bytes compared before the Mac copy goes, and a failure keeps it. Open: it archives to WDBLACK, while the team data law names SEAGATE8. Nothing is old enough to move before 5 Nov.

**Not compared yet (V0_6):** after midnight, until the night build, last night is read from this tool's own export (J20267271: no crash, 263,034 cells loaded). Those values have not been compared with research, so treat RETX and look-backs in that window as unproven. FDAOIV and FLUSH14 run as a third process and place no orders.

**Still owed, not done in V0_10_1 (RELEASE, 3 Nov; also no test runs a start and its first tick):** the producers are imported from other tools' `current` installs, named in the settings, not copied here, so a restart can pick up their newer code. The next edition copies them in with a VENDOR list, or pins exact editions. No isolation proof yet.

**Limits:** D3.S15, S16 differ from research (open). Coin readings run as a second process (`live_inputs.sh coin`, <COIN_OUT>): about 1.6 s a minute, OVER the 1 s ceiling, until CTXPROD's faster call; first-known read from CTXPROD's store, not rebuilt, so a first value after the store's last day is only as far back as the 30 day references. B1.S09 stays in live_layer, up to 60 s late. Costs about 450 ms a minute on 85 coins (J20267183), under the 1 s ceiling, over the 100 ms target; 5 s tick about 60 ms. Memory about 16 GB after the start.

**Disk:** `live_inputs.sh keep` moves day folders older than 2 days to ARCHIVE. Coin rows about 5 GB a day on 85 coins.

**FDAOIV and FLUSH14 readings:** `live_inputs.sh flush`, a third process; on past tables 5,196 of 5,196 fires and 160 of 160 trades to May (J20267251), 2 extra LIT rows open with Strategy. Readings only: nothing trades.

**Against research, 2 Nov (J20267295, receipts q_20267295_cmp.tsv):** 1,060,313 of 1,128,464 cells equal or both empty, 39 of 99 codes fully equal. Market medians and cross-coin values differ because the coin lists differ (52 and 85 live, about 50 in the tables). C1 holes near restarts. 237 codes have no table to compare with (context, COST).

## Start test (V0_10_1)
After every start or restart: `bash live_inputs.sh startcheck <settings> <receipt of the run>`. START OK: the first 3 ticks printed, no error, each tick under 1 s. START FAILED: move `current` back to the previous release and restart. START NOT YET: ask again after the next minute.

## Past days as memory maps (V0_11)
The coin and market context processes keep each past day's input arrays as read-only memory maps of files in MM_DIR (settings), `day=<D>/<code>.<field>.<part sha16>.npy`, written once by whichever process reads the day first. Same bytes as the tables, so the same answers. Memory: measure with `footprint -p <pid>` (Activity Monitor's number), never rss. The folder grows by about 35 MB a day; days older than 40 can be moved aside.

## Runs as services (V0_12)
The four processes run as user launchd services, not runner chains: `launchd/com.volat.live_inputs_<main|coin|ctxm|flush>.plist` into `~/Library/LaunchAgents`, `launchctl bootstrap gui/$(id -u) <plist>`. KeepAlive restarts a process 10 s after it ends (V0_13: only after a crash; V0_12_7 also at each UTC day end, RUN_MIN 1440). V0_13 plists run the exact release folder; a release is switched by its job. Way back: `launchctl bootout` the service and file the runner chain job again. A gap in an export (a process not running) is written to `day=<D>/GAPS.tsv`.

## 24/7 and independent (V0_13)
 (D202611060548_live); "FULLY INDEPENDENT FROM ANY BACKTEST" (D202611061410_b4e8). Reads only: the recorder, the live layer's export and sealed days, this tool's own folders and its install (settings/SETTINGS_service.env). Past days: SEED_DAYS (a one-time copy of the lab_days parts it reads, 42 days to 20261105, history/SEED_MANIFEST.tsv), then OWN_DAYS (its own rows, sealed at 00:02Z by a child of main; `live_inputs.sh seal <settings> <D>` by hand). The coins: settings/data/ROSTER_LIVE.tsv (ROSTER_20261102; a new week = a new release). Every start writes STATE_DIR/warm_up/warm_up_<proc>_<ns>.json (WARM within 120 s of its own last minute tick, else COLD). The services run this exact folder (launchd/), the way back is launchd/wayback/ (V0_12_7). The export files and their columns are unchanged (fdaoi reads them).
