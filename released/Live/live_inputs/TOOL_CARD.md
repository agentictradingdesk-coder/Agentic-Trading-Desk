# Tool card: live_inputs, edition LIVE_LIVE_INPUTS_V0_14_15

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
Commands: `check`, `units`, `run`, `coin`, `ctxm`, `flush`, `keep`, `seal`, `startcheck` of `live_inputs.sh`, each with `<settings>`. Refuses: a missing settings file or key (exit 2); a settings or sys.path entry under an outside root (lab_days, research, dev repo, playground, feed union, another release; exit 2). A folder missing in check, or a failed test: exit 3.
Read the output by DATA_DICTIONARY.tsv: NaN with a reason is empty, never zero. 24/7: no exit at 00:00Z, the day rolls in place; a restart within 120 s of the last slot (7,200 s after a planned-stop note) is WARM: it loads STATE_DIR/<proc>/ (the kit's slots and the sealed parts) and ticks within a minute (measured: REVIEW_PACKAGE_V0_14.md); else COLD and named (STATE_DIR/<proc>/warm_up), main's COLD start about 25 minutes; minutes never written are in GAPS.tsv. Nothing here sends an order.
