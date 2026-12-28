# ARCH_LAYER0_V3: layer 0, the day's basic numbers: inputs, outputs, implementation, resources, tests (edition 3)

Edition 3 (JUDGE4, 9 Oct 2026 04:2xZ) = ARCH_LAYER0_V2.md (3c8d13394f4e05d2, kept) with ONLY: C6's point on the day check (v32 reads the members' fires; the 12 replayed days checked); C10's R12 (the night measured and the owner's rule: layer 0 first); E1's gaps of the night; E2 written again: THE OWNER'S YEAR DESIGN (layer 0 builds the day only; every fire computation moves to layer 0.5, right after it, on what layer 0 loaded) and the levers' state (the lean editions' A/B results); F's files of edition 3.

JUDGE4 for the owner, 8 Oct 2026, PAPER F258. Edition 2 (20:5xZ) = ARCH_LAYER0_V1.md (8c02643f7d20d234, kept) with: C8 the second cache lesson (day-keyed caches without their data), C9 pointing to ARCH_REPLAYED_FIRES_V1 (placed), C10 = the resources part edition 3 (the live driver's memory and the swap, Spotlight, the APFS clone measured, 25 Sep's third lost start, the levers L0d to L0f), E1 and F updated. Edition 1 (20:2xZ).

Why this document exists. Until now layer 0 had no single architecture document: each producer has its own (81 of them, listed in C1), and the build lived in DAY_BUILD_PROCESS. Every other built layer has one: ARCH_LAYER05 for 0.5, ARCH_REDESIGN_L1, L2, L4 and L5, and ARCH_LIVE_LAYER. This document is layer 0 as one layer. It has the same form as ARCH_LAYER05: 0 one page, A inputs, B outputs, C implementation, D tests, E gaps and choices, F files.

The owner, 8 Oct 2026:
- 19:5xZ: "both layer 0 and 05 should have a section on the document of how the architecture is implemented to utilize resources"
- 19:5xZ: "in that document you have to describe how to utilize ram efficiently and fast, how to utilize the disk fast, how to keep disk space healthy, how to schedule all the jobs, how to utilize the cores properly to be fast. Every part of utilization of resources and speed has to be described"
- 20:0xZ: "Do not just update the day build process, but also the architecture documents. Of course the day build process needs to include everything layer 05 needs and also the layer 0 with the replay fires part"
- 20:1xZ: "are you serious? ther eis not layer 0 architecture document? each layer should ahve an architecture document."
- 20:1xZ: "we do it once we finish building october 6 and before we start building the year from september 29 2025. Everything should run and build as fast as possible once we start building the year from the start. That is the idea. Now we are learning and we need to get to build entire days all layers in just a few minutes"

Its sources, each pinned by sha16 where it is a file:
- DAY_BUILD_PROCESS_V15.md da9ad97efd5e2792 (section 1: layer 0's needs, command and handling), V12 (the history and the detail of layer 0, sections 3 to 19).
- The producers' own architecture documents (C1).
- Layer 0's resources and speed: work_JUDGE/docs/v15/V15_L0_RESOURCES_V2.md (C10 holds it whole).
- REPLAY's designs (work_REPLAY/docs): DESIGN_REPLAYED_FIRES_V1, DESIGN_REPLAYED_SOURCE_DAYBUILD_V1, SWITCH_INSTALL_PLAN_V2. REPLAY's own ARCH_REPLAYED_FIRES_V1 is ordered (hb/JUDGE.txt 20:06:49Z); C9 points to it.

## 0. One page for the owner
- WHAT: for each day D, every producer in force computed over the whole day by its own code, one part per producer, sealed in one folder.
  - 81 producers are in force (registers/PRODUCER_EDITIONS.tsv, the newest row of each): 34 basic, 27 above them, 20 prep. 78 run in a day's pool, and 61 write a part.
  - Everything above reads layer 0. Layer 0.5 recomputes the same producers at each fire; layers 1 to 5 read the minutes and the grades.
- HOW: one command per range of days (the range job). It makes the inputs ahead (the makers), checks them (the preflight), then the chain builds the days one after another.
  - A day: the raw step, prepare, the WORDS table, the guard, the pool (78 members, each in its own process), the close, the pass, the hand-off and the purge.
- FIRES: up to 24 Sep a day's fires are the engine's recorded fires. From 25 Sep they are the REPLAYED fires: the CUSUM chain's fires, made by REPLAY and switched in by job 9976 (SWITCH IN FORCE 8 Oct 18:40:19Z).
  - The year build from 29 Sep 2025 will be built on the replayed fires too, where there is no engine record (C9).
- NOTHING IS WRITTEN OVER:
  - Every build is a new version <D>_r<n>, and a sealed folder never changes.
  - Removals are made only by the purge tool after a day's PASS, or by the owner's own command.
  - A value finding never stops a range; it is listed and fixed once at its cause. A build fault stops the day.
- SPEED NOW (20 to 24 Sep, measured; C10): 30.8 minutes a day.
  - Half of each pool's wall is its six biggest members run one at a time. Each is counted at 12 to 27 GB of memory and admitted only when nothing else runs; on 20 to 24 Sep they used 5 to 19 GB.
  - 3.9 to 4.4 of 11 cores are used on average.
  - The levers go in after 6 Oct is sealed and before the year build, on the owner's yes (C10, R11).
- THE YEAR BUILD (the owner, 20:1xZ): from 29 Sep 2025, a whole day through all layers in a few minutes. Layer 0 is the largest part of that today. Its plan to get there is in E.

## A. Inputs (made ahead; checked by the preflight R1 to R8 before a range starts)
| input | where | days a day D reads | made by | checked by |
|---|---|---|---|---|
| the Tardis raw of every stream | /Volumes/Expansion/volat_archive/pulled_20260910_eramap/tardis (read only), copied into build/raw by the raw step | market streams D-2 to D+1; trades and liquidations D-15 to D; derivative tickers D-23 to D | the owner's Tardis pulls (the JUDGE files the daily tail) | the raw step (inplace, then check) |
| the raw packs | judge_scratch/packs_l0b and packs_l0b_fill (DONE markers) | each producer's window to D+1 | the makers (range_make_v4: 'day_build_v58.py pack'); the trades fill (build_trades_packs_v2) | prepare_day_v3 |
| the fire lists | packs_l0b/fire_list_v1/{engine,positions}/<D>_<key> | D-1 to D (positions read D+1's rows) | the makers (prod_reader_fire_list_v1, VOLAT_FOR of the members' rows) | prepare_day_v3 |
| the day's fires | the engine's recorded layer2_fires (to 24 Sep); from 25 Sep the replayed layer2_fires_<D>.jsonl under work_REPLAY/root_phase1r (C9) | D | the engine; REPLAY (make_replayed_source_v3) | the fire-list packs (keyed by their source file's sha16) |
| the ruled fire count | registers/RULED_FIRES_V<n>.tsv (V5 8d40b4f406046b5e in force), named in the 9 fire producers' argv | D | the makers (ruled_counts_v1, ruled_make_v2), installed between segments; from 25 Sep the REPLAYED rows | the fire producers stop on a day not ruled |
| the WORDS keeps | work_WRD7/keeps_chain | C1btc D-28 to D+1, A1mkt D-15 to D+1, C4btc and Y3 D-14 to D-1, FS and TP D-21 to D-1 | the makers (drive_WORDS_KEEPS) | the WORDS table step |
| the finals before D | volat_l0b/<d>, sealed | D-15 to D-1 | the chain | prepare_day_v3, WORDS |
| LEVELS' fills and A1 caches | work_LV5/fill, work_LV4/cache_a1, levels_v2/cache | the fills D-14 to D-1; LEVELS' A1 reads back to its first day, 6 Jul (C8) | the chain (promoted at each hand-off; a1sec_ahead_v2 beside each pool) | prepare_day_v3; a probe after any key change |
| the editions in force | registers/PRODUCER_EDITIONS.tsv (bbceb17404cbce75 since the switch) and code/ | the range | the JUDGE's installs, only between segments | the guard before every pool |
| the day check and its reasons | day_complete_v31 aeac66f9bb742be4, the newest DAY_COMPLETE_REASONS_V<n>.tsv | the day | the JUDGE | every close |
| disk | WDBLACK free | - | the purge, DSK | a day does not start under 200 GB free |

## B. Outputs
- THE SEALED DAY: volat_l0b/<D>_<tag> (r6 for 20 to 24 Sep; r7 from 25 Sep).
  - One part per producer that writes one (61), the SEAL_<D>.tsv and the day's records. 1.48 to 1.52 GB a day (20 to 24 Sep, DSK job 10178).
  - It never changes once sealed.
- THE POINTER: volat_l0b/<D>, pointing to the version in force. Every reader reads through it.
- THE DAY'S RECORDS:
  - registers/DAY_COMPLETE_<D>_V1_r<n>.tsv (the day check).
  - The chain's PASS file and the day ledger work_JUDGE/patch/CHAIN_DAYS_LEDGER.tsv; a listed fault also goes to FAULT_DAYS.tsv.
  - The editions built (registers/L0B_EDITIONS_BUILT_<D>_r<n>.tsv).
- WHAT THE NEXT DAYS NEED, left by this day's build:
  - LEVELS' fills (promoted into work_LV5/fill).
  - The A1 seconds of D (levels_v2/cache).
  - A1sum3 of D-1 (D-1's is written by D's build).
  - The WORDS keeps for the keeps chain.
- READERS: layer 0.5 (its gate: D and its window days sealed), layers 1 to 5 (the minutes and grades), the bed, and the live layer's comparisons.

## C. Implementation

### C1. The members: 81 producers in force, by family
Each member has its own architecture document: what it computes, its inputs, its code, its tests and its editions. This table is the index. The last column is measured in 24 Sep's pool (10141): the member's wall, its peak and the memory the pool counted for it (R2 in C10). Made by l0_pool_resources_v2 from the pool log, and from the newest ARCH_<P>_V<n>.md of each member (work_JUDGE/docs/v15/L0_MEMBERS_TABLE_V1.md fbd87b45a00187d7).

| family | member | measure | its architecture document (newest, sha16) | 24 Sep: wall s, peak MB, counted MB |
|---|---|---|---|---|
| A liquidations | A1 | liq_dollars | ARCH_A1_V3.md dc0a5c3e729efa8e | 34, 1325, 2000 |
| A liquidations | A2 | liq_breadth | ARCH_A2_V3.md 2b2ad94e7bdb38cd | 59, 1530, 2300 |
| A liquidations | A4 | liq_wave | ARCH_A4_V4.md 14053061899a5779 | 65, 1192, 1800 |
| A liquidations | A5 | liq_vs_flow | ARCH_A5_V4.md 447423c8702e867d | 34, 3135, 11200 |
| A liquidations | A6 | liq_ladder | ARCH_A6_V3.md 19a33dfcf7e7f416 | 74, 18819, 27100 |
| A liquidations | A7 | oi_since_wave | ARCH_A7_V4.md 54df9f2d81b6f2db | 44, 2021, 2800 |
| B taker trade flow | B1 | taker_flow | ARCH_B1_V3.md f23f733803bfdb90 | 59, 4506, 10300 |
| B taker trade flow | B2 | vpin | ARCH_B2_V2.md d81fe336d7a9f355 | 14, 2990, 9500 |
| B taker trade flow | B3 | trade_count | ARCH_B3_V2.md 5dbbfc21b8c2f264 | 22, 3857, 10000 |
| B taker trade flow | BOOKLEAN | book_lean | ARCH_BOOKLEAN_V3.md ecf1b878cd32ef11 | 48, 3257, 9300 |
| C price and market | C1 | price_return | ARCH_C1_V4.md 128760d72e0b3c83 | 180, 3758, 7100 |
| C price and market | C10 | price_legs | ARCH_C10_V4.md f211c0a61a283a79 | 30, 1579, 2000 |
| C price and market | C11 | level_distance | ARCH_C11_V4.md f3afb18df4b66f4a | 7, 388, 600 |
| C price and market | C12 | impulse_pullback | ARCH_C12_V4.md 7d0552895187c87d | 99, 5573, 12700 |
| C price and market | C13 | minute_price | ARCH_C13_V3.md f2a92942c557bbbe | 60, 3647, 7800 |
| C price and market | C2 | relative_return | ARCH_C2_V5.md 2109562724424bb2 | 48, 1311, 1600 |
| C price and market | C3 | price_range | ARCH_C3_V4.md a41232ca31a026df | 99, 4007, 11200 |
| C price and market | C4 | volatility | ARCH_C4_V2.md bd8c9a3bd713298e | 204, 3379, 8300 |
| C price and market | C5 | market_breadth | ARCH_C5_V3.md 5f6c2df18dd58694 | 204, 4853, 9000 |
| C price and market | C6 | market_motion | ARCH_C6_V3.md fd80100bf1211aaf | 37, 7853, 26000 |
| C price and market | C7 | market_dial | ARCH_C7_V2.md 5e22befc997c334a | 129, 2625, 7000 |
| C price and market | C8 | candle_anatomy | ARCH_C8_V4.md 07e466409993507f | 4, 299, 600 |
| C price and market | C9 | range_register | ARCH_C9_V4.md 7a4bcac70bda00ac | 15, 1247, 1600 |
| D order book | D1 | ofi_top | ARCH_D1_V4.md 65a80b8850f0e519 | 172, 5260, 10800 |
| D order book | D2 | top_of_book | ARCH_D2_V4.md e0290fe78f728702 | 80, 2306, 7900 |
| D order book | D3 | book_depth | ARCH_D3_V2.md f141c92408d427b6 | 37, 6816, 10000 |
| D order book | D4 | mlofi | ARCH_D4_V6.md dac006abcb752605 | 87, 3375, 6300 |
| D order book | D5 | liquidity_latch | ARCH_D5_V5.md 5e674866c9ac03af | 3, 187, 600 |
| E derivatives (funding, open interest, basis) | E1 | funding | ARCH_E1_V2.md 681ce3f151fd08b0 | 9, 2757, 4100 |
| E derivatives (funding, open interest, basis) | E2 | open_interest | ARCH_E2_V2.md c915900cd5500cd1 | 6, 1215, 1800 |
| E derivatives (funding, open interest, basis) | E3 | basis | ARCH_E3_V2.md d218975c896178cd | 3, 877, 1300 |
| Y fires (outcomes, record, other fires) | Y1 | fire_outcome | ARCH_Y1_V3.md 8dd8614d1281f2e5 | 1, 97, 600 |
| Y fires (outcomes, record, other fires) | Y2 | track_record | ARCH_Y2_V3.md 94a70ef324a258ea | 1, 132, 600 |
| Y fires (outcomes, record, other fires) | Y3 | other_fires | ARCH_Y3_V2.md 1ea12b54803598a0 | 2, 192, 600 |
| Z calendar, news, funding clock | Z1 | macro_calendar | ARCH_Z1_V2.md cc9f12073c1b6573 | 1, 0, 600 |
| Z calendar, news, funding clock | Z2 | news_flow | ARCH_Z2_V2.md 85ed4189ab5af65b | 1, 0, 600 |
| Z calendar, news, funding clock | Z3 | funding_clock | ARCH_Z3_V3.md 03291976c377095d | 11, 3169, 4300 |
| checks and cross-producer parts | FIFTHS |  | ARCH_FIFTHS_V4.md 8fb2e73945da1565 | 235, 5936, 12200 |
| checks and cross-producer parts | HEALTH |  | ARCH_HEALTH_V5.md 9b12710f57623329 | 38, 1180, 1400 |
| checks and cross-producer parts | LEVELS |  | ARCH_LEVELS_V6.md db045c3371e1eb25 | 83, 2878, 6300 |
| checks and cross-producer parts | NAUTILUS |  | ARCH_NAUTILUS_V3.md ac348b887363eaf7 | 92, 4571, 10500 |
| checks and cross-producer parts | SIDE |  | ARCH_SIDE_V2.md 0bb9ce256cebf9ae | 1, 0, 600 |
| checks and cross-producer parts | STREAM_HEALTH |  | ARCH_STREAM_HEALTH_V4.md 091fb8164a63a596 | 3, 205, 600 |
| checks and cross-producer parts | WORDS |  | ARCH_WORDS_V3.md 318b4c8e532c975e | 96, 1393, 2400 |
| coin layer (per coin) | COIN_C1 | coin_dial | ARCH_COIN_C1_V4.md 9757f04498273e0e | 11, 1391, 1700 |
| coin layer (per coin) | COIN_C10 | leader_grade | ARCH_COIN_C10_V4.md 30cccbb053046864 | 57, 5699, 12600 |
| coin layer (per coin) | COIN_C1B | m1_dial | ARCH_COIN_C1B_V5.md 939b079760ca5d4c | 75, 15536, 27500 |
| coin layer (per coin) | COIN_C2 | coin_wave | ARCH_COIN_C2_V3.md 709dbb54682134ee | 25, 1582, 3000 |
| coin layer (per coin) | COIN_C3 | coin_strength | ARCH_COIN_C3_V4.md 9f96be281cee2a5e | 24, 3478, 4500 |
| coin layer (per coin) | COIN_C5 | coin_history | ARCH_COIN_C5_V3.md 80e247dc7a1df082 | 1, 135, 600 |
| prep (fills and inputs for other members) | PREP_LVF_A2 |  | ARCH_PREP_LVF_A2_V1.md 8974da3e418bd9bf | 17, 1104, 1200 |
| prep (fills and inputs for other members) | PREP_LVF_A4 |  | ARCH_PREP_LVF_A4_V1.md 1300ddf7baae2e5c | 107, 1020, 1300 |
| prep (fills and inputs for other members) | PREP_LVF_B1 |  | ARCH_PREP_LVF_B1_V1.md 319fa8505efa7f1c | 281, 2344, 6000 |
| prep (fills and inputs for other members) | PREP_LVF_C4C6 |  | ARCH_PREP_LVF_C4C6_V1.md 877be4bf433b98e0 | 283, 5828, 9300 |
| prep (fills and inputs for other members) | PREP_LVF_C5 |  | ARCH_PREP_LVF_C5_V1.md 25fcd977b646c69c | 90, 4672, 10800 |
| prep (fills and inputs for other members) | PREP_LVF_D2 |  | ARCH_PREP_LVF_D2_V1.md b83d3661b82d2b1c | 104, 3235, 8900 |
| prep (fills and inputs for other members) | PREP_LVF_D3 |  | ARCH_PREP_LVF_D3_V1.md c8b1e930e13c9145 | 162, 1386, 2300 |
| prep (fills and inputs for other members) | PREP_LVF_D4 |  | ARCH_PREP_LVF_D4_V1.md 532a322a2ad32ebe | 111, 1582, 2900 |
| prep (fills and inputs for other members) | PREP_LVF_E1 |  | ARCH_PREP_LVF_E1_V1.md a415b025cff1fedb | 77, 674, 1000 |
| prep (fills and inputs for other members) | PREP_LVF_E3 |  | ARCH_PREP_LVF_E3_V1.md a58b0d742b60cd5c | 8, 337, 600 |
| prep (fills and inputs for other members) | PREP_LVF_Y3 |  | ARCH_PREP_LVF_Y3_V1.md cab31d6293d006bc | 4, 199, 600 |
| prep (fills and inputs for other members) | PREP_SHAPE |  | ARCH_PREP_SHAPE_V1.md 1ca9caeb34452817 | 43, 1423, 1900 |
| prep (fills and inputs for other members) | PREP_SH_DIGEST |  | ARCH_PREP_SH_DIGEST_V1.md ce6c35bc7c5de5f6 | 108, 3068, 7100 |
| prep (fills and inputs for other members) | PREP_TC4 |  | ARCH_PREP_TC4_V1.md 5e4133697923b83c | not in the day pool |
| prep (fills and inputs for other members) | PREP_TCC1B |  | ARCH_PREP_TCC1B_V1.md a3bce55684f71db6 | not in the day pool |
| prep (fills and inputs for other members) | PREP_TCC1C3 |  | ARCH_PREP_TCC1C3_V1.md 9d728b35ea3f8536 | not in the day pool |
| prep (fills and inputs for other members) | PREP_WORDS_KEEPS |  | ARCH_PREP_WORDS_KEEPS_V1.md ebb5df63984f3a05 | 76, 5642, 14200 |
| prep (fills and inputs for other members) | PREP_Y1V2_D |  | ARCH_PREP_Y1V2_D_V1.md e743deac50cdc173 | 180, 5713, 13900 |
| prep (fills and inputs for other members) | PREP_Y1V2_DM1 |  | ARCH_PREP_Y1V2_DM1_V1.md 5f306001fa9bc87f | 3, 51, 600 |
| shape | SHAPE_BURST |  | ARCH_SHAPE_BURST_V3.md cf1076d9231443da | 93, 2713, 3600 |
| shape | SHAPE_PCTL24H |  | ARCH_SHAPE_PCTL24H_V3.md 91bfa5bc4ebcca56 | 19, 781, 1200 |
| shape | SHAPE_SLOPE |  | ARCH_SHAPE_SLOPE_V3.md f0f4dd6f31251082 | 35, 1524, 2600 |
| shape | SHAPE_TENURE |  | ARCH_SHAPE_TENURE_V3.md 5235a41289d0ae01 | 30, 1282, 1700 |
| shape | SHAPE_TURN |  | ARCH_SHAPE_TURN_V3.md 772cb533e7b1605d | 25, 1125, 1500 |
| truth (the outcome references) | TRUTH_COPIES |  | ARCH_TRUTH_COPIES_V3.md 4527ebc24a5cd941 | 5, 222, 600 |
| truth (the outcome references) | TRUTH_GRADE |  | ARCH_TRUTH_GRADE_V3.md 67a5f5c1e1f23c7a | 16, 491, 600 |
| truth (the outcome references) | TRUTH_MINUTE |  | ARCH_TRUTH_MINUTE_V5.md fc2dcba34591e76a | 36, 4314, 7300 |
| truth (the outcome references) | TRUTH_NET |  | ARCH_TRUTH_NET_V3.md 77d203cf8ceda4a0 | 251, 493, 600 |
| truth (the outcome references) | TRUTH_PATH |  | ARCH_TRUTH_PATH_V4.md 5b7859b3f528b921 | 256, 3550, 6700 |
| truth (the outcome references) | TRUTH_TRAIL |  | ARCH_TRUTH_TRAIL_V3.md 52937b44a934e5da | 139, 7814, 20700 |
| truth (the outcome references) | TRUTH_TRAIL_T3 |  | ARCH_TRUTH_TRAIL_T3_V1.md 164231ff17b4cffa | 332, 8855, 20500 |

### C2. Editions in force, and the modular rule
- A producer's code is an edition: code/prod_<P>_v<n>.py and its driver.
  - The newest row of registers/PRODUCER_EDITIONS.tsv (bbceb17404cbce75 since the switch) names the edition in force, its driver, its VOLAT_FOR and its argv.
  - Its card and its architecture document go with it.
- A new edition goes in only by an install, and only between two segments of the chain, with no chain, pool or patch running. The install is ONE job: it lands the card, runs the install, runs 'guard all', and first runs any seed on a copy of the registers with the guard.
- The guard runs before every pool. It stops the pool on a pinned file, a dynamic import, or a passed edition with no row (day_build_v58.py guard).
- The modular rule (. A change to one producer rebuilds that producer only, on the days it changes:
  - per day, `day_build_v58.py pool <D> --tag r<next> --from first --only <P>`, then chain_pass_v6, then `day_build_v58.py final <D>`;
  - every other part is copied byte for byte from the final (the form of jobs 9469 and 9668).
  - Never a whole day again for one producer.
- One computation per quantity (the owner): a member never recomputes another member's quantity inside itself; it reads that member's day output.
  - The same rule is C10 R2 and R3: a part never recomputes an upstream.
  - Example ruled 8 Oct 20:11:48Z: Z3 ran E1's whole day inside its own member; its next driver edition reads E1's day file instead.

### C3. The makers (a range ahead of the chain)
- What they make for each day D, so the chain never waits:
  - the raw packs (packs_l0b/<stream>/<coin>/<day>.npz: 9 to 48 reader-days a day);
  - the fire-list packs (engine and positions);
  - the WORDS keeps (the drivers A1mkt, C1btc, C4btc, FS, TP and Y3, each over its own days back);
  - the ruled fire counts.
- The tools: range_make_v4.py c175b4db7ab32f8b ('day_build_v58.py pack', prod_reader_fire_list_v1, drive_WORDS_KEEPS, ruled_counts_v1 7bd20e067dc55413, ruled_make_v2 b0cd319f3048f219), with VOLAT_FOR from the members' rows in force.
- The form: one day at a time (that day's preflight, then its make), as jobs 9981 to 9985 did for 25 Sep to 6 Oct, in Q_V2, at background priority.
- Measured: 14 to 34 minutes a day, median 23, beside the chain; 3.6 to 7.3 GB of packs a day (C10 R1 and R5).

### C4. The range job and the chain
- THE ONE COMMAND for days A to B: work_DAYS/tools/range_job_v6.py writes and files the range job (work_DAYS/range/range_<J>/). At most 10 days a job, because the runner's watchdog kills a job at 14,400 s; a longer range is cut into segments.
- THE RANGE JOB:
  1. PREFLIGHT (preflight_range_v2.py 21e1e70f966d6666), rows R1 to R8: R1 rulings, R2 raw, R3 packs and fire lists, R4 the first day's window, R5 keeps, R6 the guard, R7 disk, R8 the pass and check files.
  2. MAKE what is missing (range_make_v4).
  3. BETWEEN: wait until no pool and no chain runs, install the rulings, then the preflight again. A row still missing stops the job, named.
  4. THE CHAIN: chain_job_v5.py 809e557487641815 (CHAIN v14) writes the chain's text for A to B and runs it inside the job.
- THE CHAIN, for each day D (the job text is the source):
  0. Gates: the stop file work_E1R/chain/STOP_CHAIN_<J>, read at each day's start; WDBLACK free 200 GB or more; the version <D>_<tag> must not exist.
  1. Raw: prep_raw_copy_v5.py 136ff772a8edd54f 'inplace <D>' copies D+1's streams in from the Expansion and moves the files that leave D's window to build/raw_out/<D>, never over a file of the same name. Then 'check <D>'.
  2. Prepare: prepare_day_v3.py 17467945c545a8a7 <D> --stage. Every input of D must be present. Staging writes an index, not copies.
  3. WORDS: the table (wrd_table_chain_v2.py 70c2317022f6a675 with the build's key, from DAYS2's r7 texts on; v1 ccd1691fa7c8185f before) and the links (wrd_links_day_v3.py 56101cf270b33095).
  4. Guard: day_build_v58.py bcaa5140609f6de2 guard, for the members in force.
  5. Pool: day_build_v58.py pool <D> --here (C5). Beside it, a1sec_ahead_v2.py b55bb0acdd99cf11 'day D 3' makes D's A1 seconds, so D+1's LEVELS finds them.
  6. Beside D's pool, D-1's close, then its pass (chain_pass_v6.py ee1306e5d3787ea2, R1 to R7), the check again by day_complete_v31 when the day is listed, the final, and the removal (purge_day_v1.py b996daa432889fe0: pool:<D-1>_<tag> and raw_out:<D>).
  7. The hand-off, when D's members end: the pointer volat_l0b/<D>, then promote_day_v1.py 5766d409459070ce (D's LEVELS fills), then the next day. An unsealed real folder is moved to volat_l0b_old/<D>.unsealed first; a sealed real folder stops the hand-off.
- SEGMENTS: each chain job takes over from the one before (--after <J0> STOP_CHAIN_<J0>). It passes and purges the old chain's last day, whose purge needs the new chain's first raw_out. A chain with no take-over starts at its first day (CHAIN v10), as 10171 does from 25 Sep: 24 Sep was passed and purged by chain 10158.

### C5. The pool (day_build_v58.py)
- 78 members, each in its own process (its process group sampled every second). The build record of 1,624 rows names each member's edition, its inputs and its outputs.
- THE COUNT (edition 47 (M)): a member's memory is counted at its highest one-day peak since DB2_PEAKS_SINCE (8 Oct 04:00Z), plus 10%.
- THE ADMISSION (edition 8): the running members' real memory, plus 40% of the peaks they have not reached yet, plus the new member's count, must fit the budget, with DB2_SPARE_MB (5,000 MB) kept available. A member with nothing else running always starts.
- THE LIMITS:
  - at most 14 members at once, and at most 3 over 8,000 MB;
  - cores counted at each member's measured cpu over wall;
  - the cap is the newest work_JUDGE/chain/POOL_CAP_V<n>.txt: V5 is 42,000 MB and 12 cores, or 36,000 MB and 11 cores beside a close; 28,000 MB from 23:55Z until LIVE4's waiter starts;
  - the pool holds new starts while load1 is over 14 (POOL LAG HOLD and GO lines).
- THE ORDER (edition 47 (O)): the member with the longest chain of needs to the day's end goes first: its own measured wall plus the longest chain of the members that need it.
- THE WARM-UPS: the values many members share are computed once (the WARM lines: 388 to 518 s a day, summed) and served to their readers.
- THE CLOSE: at the end, day_complete (the day check) runs over the day's parts. It takes 76 to 123 s and peaks at 4.1 to 4.9 GB.

### C6. The pass, the day check, the ledger
- The day check (day_complete) reads every part: COVERAGE, STAMPS, STREAMS, LOOKAHEAD, IDENTITY, FIFTHS, HEALTH, EDITION, CLOCK.
- The chain's pass (chain_pass_v6, R1 to R7) stops a day for:
  - R1 not sealed; R2 the day check did not run; R4 a setting with no name; R5 T5 not equal where it is recorded;
  - R6 or R7: a part of the replaced final, or of the day before, missing from the new version.
- STOPS, a build fault (no valid product): a member that fails, an input missing at a gate, a pool or close that does not end, the guard, a pointer over a sealed real folder.
- ONLY LISTED, and the chain goes on: a value finding of the day check on a sealed day.
  - The day is written PASS WITH FAULTS LISTED, in the ledger work_JUDGE/patch/CHAIN_DAYS_LEDGER.tsv and in FAULT_DAYS.tsv.
  - Each finding is ruled once at its cause: a reasons row, a check edition, or a producer's new edition with that producer's part of the listed days rebuilt.
- THE DAY CHECK READS THE MEMBERS' FIRES (from 9 Oct): day_complete_v32 (d65f28b11b151e14) takes the fire lists from the members' root (--for); v31, still run by the pool's close and the chain's recheck, reads the engine's fires and lists false COVERAGE A5 rows on every replayed day. REPLAY's job 10229 checked the 12 replayed days 25 Sep to 6 Oct on r8 with v32: each PASS WITH FAULTS LISTED, COVERAGE 0, STREAMS 0, LOOKAHEAD 0, IDENTITY 0, FIFTHS 0, EDITION 0, CLOCK 0, only the 52 known '_off' rows (STAMPS B4 x6, HEALTH H x46). chain_job_v7 (work_JUDGE/tools 38a24b2e980cd058) calls v32 from 7 Oct.

### C7. The fill, the keeps, the removal, the old versions
- THE TRADES FILL: lat_TRF_v4.py 88f8b2efa377d7c4 (the census) and build_trades_packs_v2.py b52354cc083c2da8 (the fill packs in packs_l0b_fill), per day.
  - It runs beside the chain in Q_V3, nice 10, one worker.
  - A day is ready when its trades pack marker and its download are there (jobs 10021, and 10180 for 6 Oct).
  - It takes 70 to 407 s a day and keeps 5.0 to 7.4 GB of packs a day.
- THE KEEPS WATCHER (Q_V7, 200 MB): it copies each chain day's own WORDS keeps and FIRES_LEVELS the moment its members end, before the purge takes the pool's pickles. Then a later one-producer patch of that day needs no raw (10175 for r7).
- THE REMOVAL: purge_day_v1, by the chain itself, after the day's PASS only.
  - It writes a plan, takes the plan's sha16, deletes, and writes a receipt.
  - It frees 5.4 to 8.5 GB a day: the pool's work folder and the raw that left the window.
- OLD VERSIONS go to volat_l0b_old. They are removed only after DSK's reader check, by name and by links, and the owner's own command, run by hand.

### C8. Keys and caches
- The A1 producers' caches are keyed by input_key(store, VOLAT_FOR) (prod_LEVELS_v15 and prod_A1_v3), so the same day computed from another store or root gets another name:
  - d8ea5279624ed04e: build/raw and root_phase1. The engine-fire builds, to 24 Sep.
  - 14439eabd6137e4d: build/raw and root_phase1r. The switch, from 25 Sep.
  - 2fb3ef0702b362f0: the Expansion's store and root_phase1r. The name of the makers' A1mkt keeps.
- The caches:
  - work_LV4/cache_a1: A1day, A1sum2, A1sum3 and the A1 seconds per day.
  - levels_v2/cache: LEVELS' A1 seconds of D, made beside D's pool. With it LEVELS takes 40 s, without it 274 to 332 s.
  - cache_l0b/levels_v4_inputs: COIN_C2's LEVELS v4 inputs (keys f8f4704f58ab1c52 and d0b2b4d15056952a).
  - E1's fill cache, key folder E1_546f0639d0bcc39b: read by LEVELS over 6 Jul to D, made whole by jobs 10126 and 10150.
  - The fire-list packs (keyed by their source file's sha16), the packs' DONE markers, and the WORDS keeps chain.
- THE RULE (since 8 Oct): a key change empties every cache under the old key.
  - Before a switch, every cache it empties is listed, with every reader's whole window back to the reader's first day (never D-14).
  - A reader runs only once its cache rows exist under the new key: by links where the content is proven equal, or computed from a store that holds the days.
  - One probe per changed reader runs, with the pool's own environment, before the chain.
- WHAT HAPPENED (the lesson):
  - The switch's new key left the A1 cache empty. REPLAY's links filled 11 to 24 Sep (job 10149), and 10 to 24 Sep of COIN_C2's (job 10169).
  - LEVELS reads back to 6 Jul, while the store starts 10 Sep. 25 Sep's LEVELS stopped in 1.6 s: 'A1day_20260910 is not in the cache (key 14439eabd6137e4d)', proven by probe 10176.
  - The fix: the links for 6 Jul to 10 Sep (job 10179, 2,613 links); probe 10181 then passed.
- THE SECOND LESSON (25 Sep's r7 build, void): caches keyed by the day, the code and the roster, but not by the data they read.
  - cache/y1v2 handed r7 the Y1 rows of r6's run, made on the 'R:' fires, and Y2 stopped on them.
  - cache/shape_cache_v1 refused PREP_SHAPE's new rows, because the old ones were there.
  - cache/sh_digest_v1 and the makers' WORDS keeps (Y3, FS, TP, C1F) have the same flaw.
  - The stale entries were moved aside and remade (REPLAY's receipts in work_REPLAY/stale_R_caches_0925). 25 Sep was built again on r8.
  - THE RULE: a cache is keyed by the data it reads (the fire source's sha16), not only by its code. rows_Y1_v4, shape_speed_v5 and the digest's key go in after 6 Oct's SEAL (C10 R11 L0e).

### C9. The replayed fires (25 Sep to 7 Oct, and the year build)
- WHAT: the replayed fires are the CUSUM chain's own EXHAUSTION fires, on all three streams (base, w30, w40): the engine's ruled definition, recomputed over the recorded data. The chain's FIRES_<D>.tsv exist for every day from 29 Sep 2025 (REPLAY's DESIGN_REPLAYED_FIRES_V1 section 1).
- WHY: the engine has no fires for 25 to 29 Sep, and its record past that was not built. From 25 Sep the replayed fires are the day's fire source (goal 7). For the year build they are the fire source wherever there is no engine record (goal 9).
- HOW THEY GO IN:
  - REPLAY's make_replayed_source_v3.py 691b45818758f862 writes layer2_fires_<D>.jsonl under work_REPLAY/root_phase1r/volat-agent/db/data_storage for 25 Sep to 7 Oct: 13 real files, 55,145 rows. Each row's provenance is in "source": "REPLAYED", with the fires file, its sha16 and the chain job.
  - THE SWITCH (job 9976, IN FORCE 8 Oct 18:40:19Z):
    - the 81 members run with VOLAT_FOR work_REPLAY/root_phase1r;
    - the 9 fire producers read the ruled counts of RULED_FIRES_V5 8d40b4f406046b5e;
    - PRODUCER_EDITIONS bbceb17404cbce75.
  - No producer's code changed. Every fire producer reads its fires only through the fire-list reader, and the fire-list packs follow their source file's sha16.
- THE FID: the replayed fire's id is the chain's own fid.
  - The first source wrote 'R:' before it, so that a replayed fid could never equal an engine fid.
  - Nothing in force read 'R:', but two members split the fid by position. Y2 and BOOKLEAN stopped, and prod_Y2_v5 line 59 would have taken 'R:XLM' as the coin.
  - The owner chose to remove it (option A). Job 10168 rewrote the 13 files without it, with the old files kept aside.
  - The lesson: a change of an id's form is checked against every reader of that id before it goes in.
- THE YEAR: 10 Oct 2025 runs 127.6 fires a coin, against the engine's 47.2 to 87.2: a crash day. The fire members' work grows with the fires: TRUTH_TRAIL and TRUTH_TRAIL_T3 most, which are already two of the six big members (C10 R2). The year's days need their own measured range before the year build.
- THE WHOLE DESIGN is REPLAY's registers/ARCH_REPLAYED_FIRES_V1.md (3422ab0bc4abf374, placed 20:44:37Z): what and why, how the files are made, the root and the switch, every key and cache it changed with every reader's window, the links, the checks and probes, the lessons, its resources, and its part for the day build process.

### C10. Resources and speed: how layer 0 uses the machine (the same text as DAY_BUILD_PROCESS section 1.9; its part work_JUDGE/docs/v15/V15_L0_RESOURCES_V3.md 8682ed1455377cb4)

JUDGE4 for the owner, 8 Oct 2026, PAPER F258. Edition 3 (20:5xZ) = edition 2 (bbaeeb354095715c) with the night's measurements added: the live driver's memory and the swap (R0), Spotlight and the one-producer pass's disk (R5), the second cache lesson (R7), 25 Sep's third lost start (R9). Edition 2 (20:2xZ) = edition 1 (d3ffe0a19c4fb5f7) with R1, R2, R3 and R11 corrected: the pool's second half is its six big members admitted one at a time by the memory count, not chains of members (edition 1 said memory was not the limit; that was wrong), and the owner's timing of the levers (20:1xZ). The owner's words, 19:5xZ and 20:0xZ:
- "both layer 0 and 05 should have a section on the document of how the architecture is implemented to utilize resources"
- "in that document you have to describe how to utilize ram efficiently and fast, how to utilize the disk fast, how to keep disk space healthy, how to schedule all the jobs, how to utilize the cores properly to be fast. Every part of utilization of resources and speed has to be described"
- "anything else we should include about computer resource utilization?"

Each part below gives the RULES (how layer 0 does it, and must keep doing it) and the MEASURED numbers (job, file). The numbers are for the five days 20 to 24 Sep (tag r6, chain 10019, pools 10031, 10063, 10115, 10134, 10141), the first five days after the switch. They are measured again on every range, starting with the r7 days, and written here. Layer 0.5 has the same parts, R0 to R11, in ARCH_LAYER05_V6.

#### R0 The machine and who shares it
- The Mac mini: 15 cores and 65,536 MB of memory. Three disks:
  - WDBLACK: 2 TB NVMe (SN850X). The build disk; every build reads and writes here.
  - Expansion: 6 TB HDD over USB. The only copy of the downloaded Tardis data, plus old copies.
  - The internal disk: the repo, the registers, the runner and the live system.
- Who shares it, in order of priority:
  1. The live day keeps 32 GB and 3 cores. Its waiter and driver run in the runner's root RUN folder, not in a Q_ queue.
  2. Layer 0's pool comes next. It gets at most the newest POOL_CAP: now V5, 42,000 MB counted and 12 cores; beside a close, 36,000 MB and 11 cores.
  3. From 23:55Z until LIVE4's waiter starts, the pool's cap is 28,000 MB (the night rule).
  4. Every other job runs beside the pool with nice -n 10 and at most 4 cores, unless the JUDGE says otherwise.
- The live day's latency is the guard on the pool's size. At 48,000 MB and 13 cores (POOL_CAP_V4), the live minute took over 10 s for 4 minutes in a row: 24.8 to 38.0 s (LIVE4 13:56:41Z). The cap came down to V5 (work_JUDGE/chain/POOL_CAP_V5.txt).
- MEASURED 8 Oct 20:3xZ (JUDGE jobs 10183 and 10193, read only: work_JUDGE/mem/MEM_10183.tsv, PS_10193.txt):
  - The live driver of 8 Oct (live_driver_v70.py 'live 20261008') held 35.5 GB resident after 18 h 51 min; top counted 56 GB with its compressed pages. That is above the live day's 32 GB, and it grows through the day.
  - The Mac had about 21 GB free plus inactive, 14 to 20 GB compressed, and 6.96 GB of its 8.19 GB swap used.
  - The driver's memory is freed when its day ends; the next day's driver starts small, at about 00:05Z.
  - So late in the day the machine is at its tightest: before 00:05Z only light jobs run beside layer 0's pool (the JUDGE, 20:39:09Z).

#### R1 The timeline of a day and where the time goes
| day | members end of the day before to this pool's start | pool (members) | close | WDBLACK free at the day's start, at its PASS |
|---|---|---|---|---|
| 20 Sep | (first day; raw already in place) | 1,413 s (23.6 min) | 76 s | 541 GB, 525 GB |
| 21 Sep | 123 s | 1,765 s (29.4 min) | 123 s | 534 GB, 510 GB |
| 22 Sep | 134 s | 1,720 s (28.7 min) | 81 s | 519 GB, 494 GB |
| 23 Sep | 248 s | 1,574 s (26.2 min) | 84 s | 504 GB, 479 GB |
| 24 Sep | 204 s | 1,761 s (29.4 min) | 80 s | 489 GB, 477 GB |
- Five days took 2 h 34 min (16:05:59Z to 18:40:13Z): 30.8 minutes a day.
- Between two pools, 2 to 4 minutes go to these steps:
  - The raw step: 434 to 437 files, 7.7 to 8.3 GB a day, copied in from the Expansion, and 450 to 456 files moved out to raw_out.
  - The raw check: 6,095 to 6,168 files, 35 to 41 GB listed.
  - Prepare: 125 rows, under 1 s. Staging writes an index only: 4,496 to 4,645 files, 23.5 to 29.6 GB named, nothing copied.
  - The WORDS table and links: 122 rows, 139 links.
  - The guard, and the pool's own start: its sha16 checks and the build record of 1,624 rows.
- D-1's close (76 to 123 s), its pass and its purge run right after D-1's members end, beside D's raw step and pool start.
- Inside the pool, 78 members run:
  - Members' walls summed: 4,486 to 6,163 s. Cpu summed: 6,153 to 6,921 s.
  - On average 3.0 to 3.6 members run at once (the pool allows 14), and 3.9 to 4.4 cores are used (it allows 11).
  - For 55 to 72% of the pool's wall, 3 or fewer members are running. For 40 to 52% of it, exactly ONE member runs.
- WHERE THE TIME GOES (corrected in V2: V1 said the day waits on chains of members, not on memory; that was wrong):
  - The pool's second half is its six biggest members, run one after another, each admitted ALONE: PREP_WORDS_KEEPS and WORDS, then A6, TRUTH_TRAIL_T3, COIN_C1B, C6, FIFTHS (with HEALTH), TRUTH_TRAIL.
  - On 24 Sep that tail took from 772 s to 1,761 s of the pool's wall: 16.5 minutes. Their walls: A6 74 s, TRUTH_TRAIL_T3 332 s, COIN_C1B 75 s, C6 37 s, FIFTHS 235 s, TRUTH_TRAIL 139 s.
  - They run alone because of how the pool counts their memory, not because they need each other's outputs: see R2.
- The longest single members (each at about 1 core, its cpu over its wall):
  - TRUTH_TRAIL_T3 256 to 332 s
  - PREP_LVF_B1 263 to 349 s
  - PREP_LVF_C4C6 189 to 361 s
  - FIFTHS 201 to 288 s
  - TRUTH_PATH 203 to 284 s
  - TRUTH_NET 204 to 252 s
  - C4 and C5 148 to 252 s
- Beside the chain, two kinds of work run ahead of it or with it:
  - The makers, a range ahead (Q_V2): 14 to 34 minutes a day, median 23, measured on 25 Sep to 4 Oct while the chain ran (jobs 9981 to 9984).
  - The trades fill (Q_V3, one worker, nice 10): 70 to 407 s a day for census and fill, median 161 (job 10021).

#### R2 RAM: used efficiently and fast
How the pool uses memory now (day_build_v58.py):
- THE COUNT (edition 47 (M)): each member is counted at its HIGHEST one-day peak in the pools since DB2_PEAKS_SINCE (8 Oct 04:00Z), plus 10%, at least 600 MB. A member with no such run keeps the larger of its register's mem_mb and edition 25's estimate.
- THE ADMISSION (edition 8): a member starts when the running members' real memory (each member's process group, sampled every second), plus 40% of the peaks they have not reached yet, plus the new member's own count, fits the budget, and the Mac keeps DB2_SPARE_MB (5,000 MB) available. A member with nothing else running always starts.
- At most 14 members run at once, and at most 3 of them over 8,000 MB.
- The counted cap is 42,000 MB, or 36,000 MB beside a close.

What that does to the big members (the pool logs' START lines: their count, 'n running', 'available'):
| member | counted | used on 20 to 24 Sep | its highest one-day peak (the count's source) |
|---|---|---|---|
| A6 | 27,100 MB | 12.4 to 18.8 GB | 24,600 MB, 27 Aug (pool 9663) |
| COIN_C1B | 27,500 MB | 12.8 to 17.0 GB | 25,024 MB, 29 Aug (pool 9665) |
| C6 | 26,000 MB | 6.9 to 11.9 GB | 23,658 MB, 27 Aug (pool 9663) |
| TRUTH_TRAIL | 20,700 MB | 7.8 to 13.8 GB | 18,848 MB, pool 9548 |
| TRUTH_TRAIL_T3 | 20,500 MB | 8.9 to 13.2 GB | 18,641 MB, pool 9548 |
| FIFTHS | 12,200 MB | 4.9 to 8.2 GB | 11,112 MB, pool 9828 |
- The machine's available memory at their admissions was 17.4 to 25.9 GB, with the other lanes' jobs running beside.
- So each one's count plus the spare was more than what was free: each waited until the pool had emptied, then ran alone. The cap of 42,000 MB holds no two of them in any case.
- The count is safe (it never under-counts a heavy day), but on a lighter day it keeps the big members from overlapping anything. That is half of every pool's wall.

Measured (the pool logs' START and END lines; tables POOL_<PJ>_v2.tsv):
- The running members' real memory at any admission: at most 9.5 to 11.8 GB.
- The machine's available memory at any admission: at least 15.7 to 17.8 GB. The live day, the makers, the fill and the other lanes held the rest.
- The declarations sum to 466,000 MB for 78 members, about twice their measured peaks (summed 219 to 247 GB).
- The largest peaks:
  - A6 12.4 to 18.8 GB
  - COIN_C1B 12.8 to 17.0 GB
  - TRUTH_TRAIL and TRUTH_TRAIL_T3 7.8 to 13.8 GB
  - C6 6.9 to 11.9 GB
  - The close 4.1 to 4.9 GB
- A Python process holds 3 to 4 GB before any part runs (LAYERS 19:51:14Z: C3, B2 and A5 on 4 packs at 3.2 to 4.1 GB). A peak does not follow the number of packs: C3 on 4 packs used 4.1 GB, C12 on 4 packs used 9.8 GB.

The rules:
1. Never swap. The limit is the machine's real free memory, never the counted MB. The pool stops admitting at the spare 5,000 MB. A side job beside the pool declares its MEM_MB honestly; over 4,096 MB it takes one of the runner's 6 HEAVY slots.
2. Count from measured peaks, and keep the count honest for the day. The count comes from measured one-day peaks (edition 47 (M)), never from a guess. A count far above what the day will use serializes the pool (the table above); a count below it risks swap. The per-second sampler of real memory and the spare are what keep a tighter count safe.
3. Load once, keep only what is needed, let go. A member reads each pack once, keeps the coin's slice or the window's rows it needs, and frees the rest before its next stage. It never holds a whole day unpacked when a coin or a window is enough (coin by coin, as layer 0.5's PLAN V3).
4. The big members are the pool's real limit. A6, COIN_C1B, C6, TRUTH_TRAIL, TRUTH_TRAIL_T3 and FIFTHS each need 12 to 27 GB counted. Making them lean (coin by coin inside each, as layer 0.5's PLAN V3) is what lets them overlap the light members instead of running alone at the end (R11, L0a).
5. Use fewer, longer processes. Each process costs 3 to 4 GB before any work, so a job runs its parts in a few long processes, and forks after loading what they share.

#### R3 Cores: fully used, to be fast
- The pool counts each member at its measured cpu over wall (1.0 to 2.1) against at most 12 cores, or 11 beside a close. Measured use is 3.9 to 4.4 cores on average: about 7 of the 11 cores sit idle (R1). They are idle mostly in the pool's second half, while one big member runs alone (R2): the cores wait on memory accounting.
- The rules:
  1. The longest chain first. The pool already admits the member with the longest chain of needs to the day's end first (edition 47 (O): its own measured wall plus the longest chain of the members that need it). Keep that order, and fix the memory count (R2) so the order can work.
  2. A member on the critical path that runs at about 1 core is split, per coin or per window, so its wall drops. The candidates are the 7 long members in R1.
  3. The values many members share (the warm-ups: 388 to 518 s a day, summed) are computed once and served to their readers.
  4. Side jobs never sit on the pool's critical path: nice -n 10, at most 4 cores, light memory.
  5. D-1's close, pass and purge run beside D's raw step and pool start. The close uses about 4 cores for 80 to 120 s.

#### R4 Disk speed
- What reads which disk:
  - Members read only the WDBLACK: the packs (packs_l0b and the fill), D's raw window (build/raw), the keeps and the caches.
  - The Expansion (USB HDD) is read only by the raw step (7.7 to 8.3 GB a day), by the makers and by the census. A member never reads it.
- The rules:
  1. Move and link on the same disk; never copy. The raw step moves the files that leave D's window into build/raw_out/<D> and copies in only D+1's new streams. Staging is an index (INPUTS_<D>.tsv), with no copy. The window's LEVELS fills are promoted by a move (PROMOTE: 12 fills MOVED).
  2. One read per file per process. A pack's content check runs once. A loaded file is never read or hashed again in the same process.
  3. No walks of the big trees in a job's hot path. Read the index files instead. A recursive find over the build or the packs is a heavy read: it runs only in a job, never in a lane's shell.
  4. The makers run a range ahead of the chain, so the chain never waits on the HDD.

#### R5 Disk health: keeping free space healthy
- The floors:
  - The chain's gate: a day does not start under 200 GB free on the WDBLACK.
  - The JUDGE's watch: DSK acts before 320 GB free.
  - The internal disk's floor: DSK's part 5.
- Measured:
  - The WDBLACK's free space went from 541 GB at 20 Sep's start to 477 GB at 24 Sep's PASS, with the makers of 25 Sep to 4 Oct running beside the chain.
  - From a day's start to its PASS, free space fell 12 to 25 GB, the makers' writes beside the chain included. The purge then freed 5.41 to 8.54 GB a day (937 to 987 paths: the pool's work folder and the raw that left the window).
  - Free space fell from 559 GB (15:30Z) to 462 GB (19:40Z) while the makers made 10 days and the chain built 5.
- What each sealed day keeps (DSK's part, work_DSK/v13/L0_RES_DISK_V2.md 1929a0183e084681; sizes by runner job 10178, du -sk):

  | day | free at PASS (GiB) | purge freed (GB) | final sealed (GB) | pool folder left | fill packs kept (GB) | kept in all (GB) |
  |---|---|---|---|---|---|---|
  | 20 Sep | 525 | 6.61 | 1.51 | 0 | 4.99 | 6.50 |
  | 21 Sep | 510 | 5.71 | 1.51 | 0 | 7.44 | 8.95 |
  | 22 Sep | 494 | 6.69 | 1.50 | 0 | 6.82 | 8.31 |
  | 23 Sep | 479 | 8.54 | 1.48 | 0 | 6.63 | 8.11 |
  | 24 Sep | 477 | 8.06 | 1.52 | 0 | 6.74 | 8.26 |
- The makers' packs, made ahead: 3.60 to 7.32 GB a day; 53.18 GB for 25 Sep to 4 Oct.
- The keeps: work_WRD7/keeps_chain 0.11 GB in all; each keeps_snap folder about 2 MB.
- The year build cannot keep this. About 1.5 GB of final, 5 to 7.4 GB of fill packs and 3.6 to 7.3 GB of makers' packs a day is 10 to 16 GB a day. Kept for every day of a year, that is several TB on a 2 TB disk. So for the year build, the packs of a day leave the WDBLACK once every window that reads them is built and sealed: by windows, never by days. They move to the Expansion or are removed by the purge tool after the owner's yes. The rule and its numbers go into the YEAR PLAN.
- Kept for every day: the sealed final, the keeps and the rulings.
- The rules:
  1. Every job writes new files only, under its own folders, and declares WRITES_MB.
  2. The chain removes its own day's work only after the day's PASS. It writes a plan, takes the plan's sha16, deletes, and writes a receipt (purge_day_v1). Nothing else is removed without the owner's yes.
  3. An old version moves to volat_l0b_old. It is removed only after the reader check by name and by links, and the owner's own command, run by hand.
  4. DSK checks every few minutes and writes the free space at each day's PASS.
  5. The build disk must not be indexed by Spotlight or kept by Time Machine: both cost reads and can hold freed space.
     - Checked 8 Oct 20:38Z (job 10193): Time Machine excludes the WDBLACK, but Spotlight IS indexing it ('Indexing enabled'; mds_stores at 1.9 GB).
     - Turning it off is the owner's own command: `sudo mdutil -i off /Volumes/WDBLACK`, then `mdutil -s /Volumes/WDBLACK` to check.
  6. A one-producer pass makes a new version of every day it touches, and day_build_v58 COPIES every reused part byte for byte: about 1.5 GB a day. A pass over 79 days is about 118 GB, while the old versions wait in volat_l0b_old.
     - MEASURED (DSK job 10199, work_DSK/g3/FSCLONE_10199.txt): the WDBLACK is APFS (/dev/disk7s1, SSD over PCI-Express). A 100 MB file cloned with 'cp -c' took 0 KB of free space, a plain copy took 100 MB, and all three had sha16 f45d3a2721020661.
     - THE RULE (ruled 20:48:54Z): every reused part of a version is made by a clone, its sha16 checked equal, with a plain copy only where a clone fails. This is day_build_v59, installed after 6 Oct's SEAL and before the WORDS pass. A one-producer pass then costs about 0 GB a version instead of about 1.5 GB.

#### R6 Scheduling every job
- The runner:
  - Each queue runs one job at a time, taken in NAME order. A 5-digit id sorts before a 4-digit one.
  - A job's header declares QUEUE, MEM_MB, CORES, WRITES_MB and its minutes.
  - MEM_MB over 4,096 is HEAVY. At most 6 HEAVY jobs run at once; past that they wait (HEAVY-LOCK HOLD).
  - The watchdog kills a job at 14,400 s, so a chain job holds at most 10 days. A range is cut into segments, and each segment takes over from the one before.
  - WAIT folders are never read. A job is stopped by its stop file.
- Layer 0's order of work for a range:
  1. The makers, a range ahead (Q_V2).
  2. The range job (Q_V5): the preflight R1 to R8, make what is missing, wait until no other chain or pool runs, install the rulings (only between segments), the preflight again, then the chain.
  3. Beside the chain:
     - the trades fill (Q_V3, nice 10, one worker)
     - the keeps watcher (Q_V7, 200 MB)
     - DSK's checks
     - the live day, on its own reserve
  4. Then layer 0.5, then layers 1 to 5. Each starts behind its gate on the sealed days.
- The rules:
  1. The critical path first: nothing beside the chain may slow its pool. That means nice 10, at most 4 cores, light memory, and no heavy reads of the WDBLACK during a pool.
  2. Installs only between segments, with no chain, pool or patch running.
  3. Headers tell the truth: MB from measured peaks, minutes from measured walls.
  4. One producer at a time: no whole-day rebuild for one producer (the owner's rule). Only the part that changed is built again.
  5. A lane never waits in its shell. A job waits, inside the runner.

#### R7 Caches
- Layer 0's caches, each keyed:
  - The A1 cache (work_LV4/cache_a1): A1day and A1sum2/3 per day, under the A1 key (d8ea5279624ed04e before the switch, 14439eabd6137e4d after).
  - LEVELS' A1 seconds (levels_v2/cache). Made for day D beside D's pool (a1sec_ahead_v2), so D+1's LEVELS finds them: 40 s instead of 274 to 332 s.
  - COIN_C2's LEVELS v4 inputs (cache_l0b/levels_v4_inputs, keys f8f4704f58ab1c52 and d0b2b4d15056952a).
  - The packs' DONE markers.
  - The WORDS keeps chain.
  - The fire-list packs (work_LV5/fl_packs, keyed by their source file's sha).
- The rule: a key change empties every cache under the old key. Before a switch, the preflight lists every cache it empties and every reader's whole window, back to the reader's first day, not D-14. A reader is not passed until its cache rows exist under the new key, by links where the content is proven equal.
- Tonight's example:
  - The switch's new A1 key left these caches empty under the new key. REPLAY's links filled them: job 10149 for the A1 cache, 11 to 24 Sep; job 10169 for COIN_C2's inputs, 10 to 24 Sep (6 links made; the 24 already there compared EQUAL).
  - LEVELS reaches back to 6 Jul, while the store starts 10 Sep. Probe 10176 proved the stop; the links of 6 Jul to 10 Sep (job 10179, 2,613 links) fixed it, and probe 10181 passed.
- THE SECOND LESSON (25 Sep's third build, r7, void): a cache keyed by the day, the code and the roster, but NOT by the data it reads, hands an earlier build's results to a later build of the same day on other inputs.
  - cache/y1v2/rows_Y1v2_<D>_<key> (the Y1 rows) is keyed by the code shas and the roster only. It gave r7 the Y1 rows of r6's run, made on the 'R:' fires, and Y2 stopped on them.
  - cache/shape_cache_v1/SHAPEA1_<D> (PREP_SHAPE) refused the new rows, because the old ones were there.
  - The same class: cache/sh_digest_v1 and the WORDS keeps in work_WRD7/keeps_chain (Y3, FS, TP and C1F read the day's fires).
  - THE RULE: every day-keyed cache is keyed by the data it reads (here the fire source's sha16) as well as by its code. Until each cache is fixed, a day built again on other inputs has its old entries moved aside first, by a listed check (REPLAY's list, 20:36:37Z).

#### R8 The slow disk and the downloads
- The Expansion is one USB HDD: its reads do not add up, they queue. Only one heavy reader at a time: the raw step, a maker, or a download's write.
- The Tardis downloads are scheduled away from a pool's raw step and from the makers. A day's raw step copies about 8 GB from the Expansion and must not wait behind a download.
- Measured (DSK's part; the chain's RAWINPLACE lines): the raw step copied 0, 8.32, 7.91, 8.15 and 7.72 GB on 20 to 24 Sep (20 Sep's files were already in build/raw).
- GAP: the makers' and the census' reads from the Expansion are not logged per day. R10's receipt closes it.

#### R9 Idle cores and the cost of a failure
- The cost of a failure:
  - 25 Sep was started three times, and each start was lost:
    - 10040 stopped at the WORDS table (the old key).
    - 10158's pool parts (r6) were void (the 'R:' fids before REPLAY's 10168).
    - 10171's pool (r7) read r6's stale caches (R7's second lesson).
  - Each cost about 20 to 30 minutes of the chain and of the machine.
- The rules:
  1. Every input is checked before heavy work: the preflight R1 to R8. After a switch or a new edition, one probe per changed reader runs on the first day before the chain, with the pool's own environment.
     - Tonight's example: probe 10170 ran without the pool's VOLAT_STORE and proved nothing. Probe 10176, with every env line of the pool's job, proved LEVELS' cause in under a second: 'A1day_20260910 is not in the cache (key 14439eabd6137e4d)'.
  2. Resume from the failed part, not the day: a patch of one producer (R6 rule 4).
  3. An alert when cores sit idle or a job waits (to be added to the JUDGE's tick; not there yet): a pool whose running members stay at 3 or fewer for more than 5 minutes, and any job waiting on a gate for more than 15 minutes.

#### R10 The resource receipt of every job
- Logged now:
  - The pool logs, per member: wall, cpu, peak MB, real and available MB.
  - The chain logs: free space per day, raw bytes copied, purge bytes freed.
  - The runner: each job's exit and seconds.
- Missing: the bytes read and written per job and per member.
- The rule: every job ends with one RECEIPT line: wall, cpu, peak MB, bytes read and written (macOS /usr/bin/time -l gives the maximum resident set size and the block input and output counts). This section's tables are made from those lines by l0_pool_resources_v2.py and its next editions, not by hand.

#### R11 The levers left, and when
.
- Until 6 Oct is sealed, the days are built as they are, and every run is measured into this section.
- Between 6 Oct's SEAL and the year build's first day (29 Sep 2025), the levers below go in. Each needs the owner's yes, its units, one proof day, and this section's numbers measured again.
- The target for the year build: a whole day through all layers (0, 0.5, 1, 2, 4, 5) in a few minutes.

The levers:
- L0a, lean big members: coin by coin inside A6, COIN_C1B, C6, TRUTH_TRAIL, TRUTH_TRAIL_T3 and FIFTHS. Their peaks drop, so they overlap the light members instead of running alone (R2). This is half of every pool's wall today.
- L0b, the honest count: count a member by the day's own conditions (its roster, the last days' peaks), with the per-second sampler and the spare kept.
- L0c, a quiet machine while the big members run: no heavy side job beside layer 0's pool.
- L0d, clones for reused parts (day_build_v59; R5 rule 6): a one-producer pass at about 0 GB a version. Ruled 20:48:54Z, installed after 6 Oct's SEAL.
- L0e, caches keyed by their data: rows_Y1_v4, shape_speed_v5 and the digest, with their sources' sha16 in the key (R7's second lesson). Ruled 20:48:04Z, installed after 6 Oct's SEAL.
- L0f, a failed member keeps its stderr in the pool's log. Today a member's last error is in no file, so each stop needs a probe to be read.
- L1, the longest-chain order, kept (it is in force as edition 47 (O)), measured again once L0a and L0b are in.
- L2, split the long single members per coin: TRUTH_TRAIL_T3, PREP_LVF_B1, PREP_LVF_C4C6, FIFTHS, TRUTH_PATH, TRUTH_NET. Each runs at about 1 core.
- L3, two days in flight. Start D+1's members that do not read D's outputs in D's tail, while about 7 cores are idle. Blocked today by three things:
  - The raw folder is in place: D+1's raw step moves D's files out.
  - The WORDS keeps chain.
  - A1sum3: D's is written by D+1's build.

  L3 first needs per-day raw views (links), not moves. The gain is not measured.
- For the year build, the raw of a whole year comes from the Expansion. The raw step and the makers must stay ahead of several days in flight (R8).

#### R12 The night of 8 to 9 Oct, measured (the pool logs), and the owner's rule
- 7 OCT (20 Jul to 17 Aug, the engine's fires, about 100 a day): 8.2 to 11.9 minutes a pool at 48,000 MB and 13 cores, 6.0 to 8.3 cores used; the big members overlapped (21 Jul, pool 9392: A6 counted 19,800 MB, its peak 15.3 GB, 43 s; COIN_C1B 21,200 counted, 16.9 GB, 49 s; FIFTHS 5.6 GB, 60 s; TRUTH_TRAIL_T3 71 s).
- 8 OCT, LATER DAYS: 18 Aug to 26 Aug 12.7 to 22.4 minutes; 9 to 17 Sep 13.9 to 23.8; 18 to 24 Sep 25.1 to 31.9 (from 18 Sep layer 0.5's and LAYERS' measuring jobs and the makers ran beside, and the cap fell to 42,000 MB and 12 cores at 14:0xZ).
- THE NIGHT (25 Sep to 6 Oct on r8, the replayed fires, 229 to 548 a day): 19.9 to 31.8 minutes a pool at 24,000 to 36,000 MB and 9 to 11 cores, 4.0 to 4.5 cores used; the six big members admitted one at a time (1 Oct: A6's peak 28.1 GB, COIN_C1B's 28.0 GB, FIFTHS 210 s and 15.8 GB, TRUTH_TRAIL_T3 146 to 277 s).
- WHY THREE TIMES SLOWER THAN ON 7 OCT: (a) the JUDGE lowered the cap three times for the live layer (V5 42,000/12 at 8 Oct 14:0xZ for late minutes; V6 36,000/11 at 20:5xZ for late minutes; V7 30,000/10 at 22:07Z after 44 and 118 missed rows; V8 36,000/11 again from 4 Oct) and ran layer 0.5's proof beside the pool from 00:54Z (20,000 MB, 6 cores): against the owner's rules (8 Oct 06:36 Berlin: 'build days as fast as possible; the live computations may take longer'; 17:4xZ: nothing taken from layer 0); (b) the big members are larger on the late-September days than on the July days, so no two fit at once; (c) the replayed fires multiply layer 0's fire work: 15 percent of the day's cpu on 21 Jul (637 of 4,196 cpu-seconds) and about 40 percent on 6 Oct (3,257 of 7,956; the truth families TRUTH_PATH, TRUTH_TRAIL_T3, TRUTH_TRAIL, TRUTH_NET, TRUTH_MINUTE about 2,000 of it).
- THE RULE SINCE 9 OCT 02:5xZ (the owner): layer 0 first; nothing runs beside a layer 0 pool but the live layer and light board jobs; the live layer may be late; a missed row is reported to the owner, never answered by slowing layer 0.

#### The measurements (files and sha16)
- Pools, per member, made by work_JUDGE/tools/l0_pool_resources_v2.py (eb38aeb0d4ebc342):

  | pool | day | pool log sha16 | table work_JUDGE/docs/v15/measured/POOL_<PJ>_v2.tsv |
  |---|---|---|---|
  | 10031 | 20 Sep | 96b3c2dd54e9cebf | 69be687f0610a50c |
  | 10063 | 21 Sep | e4fa0c3f4b52d6e5 | de0f506e3260cceb |
  | 10115 | 22 Sep | b76ef61854a9b928 | 09dddbbb65a9c15d |
  | 10134 | 23 Sep | 9afbe8d67e2667d2 | 0e1881cf8b3e2ce0 |
  | 10141 | 24 Sep | b2bea5aff3142590 | 9fac08d294d90471 |

  The pool logs are work_DB2/pool_r6_<PJ>/JOB<PJ>.log.
- The counts' sources (R2): the highest one-day peaks since 8 Oct 04:00Z, from the END lines of work_DB2/pool_r5_9663 (27 Aug), pool_r5_9665 (29 Aug), pool_r5_9548 and pool_r5_9828; the count rule is day_build_v58.py's mem33() and peaks47().
- The chain: work_E1R/chain/run_r6_10019/CHAIN10019.log (73aa9674be0c5b55), with RAWINPLACE, RAWCHECK, STAGED, PURGE PLAN and RECEIPT; hb/E1R.txt lines 851 to 876.
- The makers: hb/DAYS.txt, the MAKERS lines of 9981 to 9985.
- The fill: work_JUDGE/fill/job_10021/JOB10021.log (fbfa83651faa316c).

## D. Tests (the smallest first; each a runner job)
- A TOOL OR A WRAPPER: its planted unit test first, then a copy test (a seed on a copy of the registers, with the guard), then the real run.
- AFTER A SWITCH, A NEW EDITION OR A KEY CHANGE: one probe per changed reader, on the first day, with the pool's own environment (every env line of the pool's job), before the chain (C8).
- BEFORE A RANGE: the preflight, PASS on every row R1 to R8.
- EVERY DAY:
  - the guard before the pool;
  - the day check at the close;
  - the chain's pass R1 to R7;
  - a listed day checked again with the newest check edition (day_complete_v31).
- A ONE-PRODUCER PATCH: the patch's day check, plus every other part byte for byte equal to the final it replaces (R6 and R7).
- THE MEASUREMENTS (C10, R10): every pool's per-member wall, cpu and peak, every day's free space, purge and raw bytes, written into C10's tables on every range.

## E. Gaps and open choices

### E1. Gaps, said plainly
- The six big members are counted at 12 to 27 GB and run one at a time: half of each pool's wall (C10 R1 and R2).
- 7 of 11 cores are idle on average (C10 R3).
- The makers' and the census' reads from the Expansion, and every job's bytes read and written, are not logged (C10 R8 and R10).
- A year of days cannot keep its packs on the 2 TB WDBLACK: 10 to 16 GB a day (C10 R5).
- The idle-core alert is not in the JUDGE's tick yet (C10 R9).
- A failed member's stderr is kept nowhere. Each stop needs a probe with the pool's environment to be read (C10 R11 L0f).
- The live driver's memory grows through the day: 35.5 GB resident at 20:3xZ on 8 Oct, with swap nearly full (C10 R0).
- Spotlight indexes the WDBLACK. Turning it off is the owner's command (C10 R5).
- Caches keyed without their data (C8's second lesson).
- The end-of-day build at 00:00Z for the live days (the owner, 8 Oct 16:2xZ) is a design item for after tonight.
- THE '_off' ROWS (21 Sep to 6 Oct): STAMPS B4 (SIDE replay_off) and HEALTH H (COIN_C5 and Y1 positions_off) on every day, 52 rows: BED's EMPTY_EXPECTED ticket; the days' final step waits for it.
- THE FIRE WORK GROWS WITH THE FIRES: 15 percent of a day's cpu on 21 Jul (100 engine fires), about 40 percent on 6 Oct (548 replayed fires; the truth families about 2,000 of 7,956 cpu-seconds). The year design (E2) moves it to layer 0.5.
- THE LEAN EDITIONS' EQUALITY AGAINST A SEALED PART cannot be shown by a harness whose inputs are not the build's (links15, root_phase1, E2's parts as @L0B resolves them today): the equality is an A/B of the edition in force and the lean one on the same inputs, and the whole-day test rebuild is the check against the finals.
- FIFTHS' SUMMARY CACHE KEY holds its own file's sha16 (prod_FIFTHS_v9 line 425), so a lean or new FIFTHS file starts cold (the lean FIFTHS: 482 s against 54 s on 21 Jul at 2 workers); a key on the rules, not the file, is the edit to make before FIFTHS' lean edition is used.
- 3,031 of the 17,174 fires of 20 Jul to 6 Oct (17.6 percent) are on coins off the 37-coin roster: layer 0 gives them only the market's rows and the fire's own rows.

### E2. The year build from 29 Sep 2025 (edition 3: the owner's design of 9 Oct 03:3xZ)
THE DESIGN (. So for the year:
1. LAYER 0 builds the day only: every producer's rows at the minute ends, from the day's data read once; no member keyed by fires (today the truth families TRUTH_PATH, TRUTH_TRAIL, TRUTH_TRAIL_T3, TRUTH_NET, TRUTH_MINUTE, TRUTH_GRADE, TRUTH_COPIES, the shapes PREP_SHAPE and SHAPE_*, Y1 to Y3, SIDE, PREP_Y1V2, LEVELS' and COIN_C5's and COIN_C10's fire rows, BOOKLEAN's fire rows: about 40 percent of 6 Oct's cpu) stays in layer 0.
2. LAYER 0.5 runs right after layer 0 on the same day and does every computation about the fires: the values of every producer at each fire moment (the one-pass engine, ARCH_LAYER05_V6 and DAY_BUILD_PROCESS_V18 section 2 (9)) and the fire work that leaves layer 0 (the truth families as one pass over the day with all fires, never fire by fire).
3. NOTHING READ TWICE: layer 0.5 takes layer 0's loaded data (each coin's packs and day objects) while they are in memory, by the memory rule of the one-pass engine (a fixed budget, coins streamed, memory never growing with the coin count): layer 0's pass over a coin's day hands that coin to layer 0.5 before it is released.
4. THE LEVERS STILL STAND for layer 0's day members: the lean editions (L0a) with their A/B: A6 PASS (10265), FIFTHS PASS (10274; its cache key to edit first), COIN_C1B PASS (10291), C6 measured next; TRUTH_TRAIL and TRUTH_TRAIL_T3 move to layer 0.5 by point 1; the honest count (L0b, day_build_v60), clones (L0d, v59), caches keyed by their data (L0e), a failed member's reason kept (L0f). The whole-day speed test of 21 to 23 Sep runs after the WORDS wave with the day members' lean editions (prod_A6_lean_v1 and lean_pool_v1 are in code/).
5. MEASURED BEFORE BUILT: each change is measured against layer 0's own day (C10's tables) before anything is built on it; a day's minutes, cores used, memory peak and disk written are in every receipt.

### E3. Open choices (through the JUDGE, one at a time, with the owner)
- When each lever of E2 goes in (after 6 Oct's SEAL, before the year build): its order, and its proof day.
- DECIDED by the JUDGE for the night (the owner's goals at 20:2xZ, he asleep): layer 0.5's one pass runs beside layer 0's chain with layer 0 first. Until the 9 Oct live driver starts (about 00:05Z), only light jobs and L05's proof run beside it; from then 20,000 MB and 6 cores; from 6 Oct's SEAL 42,000 MB and 12 cores (hb/JUDGE.txt 20:39:09Z, from the memory watch 10183).

## F. Files (edition 2)
- This document: registers/ARCH_LAYER0_V1.md.
- Its parts:
  - work_JUDGE/docs/v15/V15_L0_RESOURCES_V3.md (C10; edition 2 bbaeeb354095715c and edition 1 d3ffe0a19c4fb5f7 kept)
  - work_JUDGE/docs/v15/L0_MEMBERS_TABLE_V1.md fbd87b45a00187d7 (C1)
  - work_JUDGE/docs/v15/measured/POOL_<PJ>_v2.tsv (C10's tables)
  - work_JUDGE/tools/l0_pool_resources_v2.py eb38aeb0d4ebc342
- The tools in force, by sha16:
  - range_job_v6
  - preflight_range_v2 21e1e70f966d6666
  - range_make_v4 c175b4db7ab32f8b
  - ruled_counts_v1 7bd20e067dc55413
  - ruled_make_v2 b0cd319f3048f219
  - chain_job_v5 809e557487641815 (CHAIN v14)
  - prep_raw_copy_v5 136ff772a8edd54f
  - prepare_day_v3 17467945c545a8a7
  - wrd_table_chain_v2 70c2317022f6a675
  - wrd_links_day_v3 56101cf270b33095
  - day_build_v58 bcaa5140609f6de2
  - a1sec_ahead_v2 b55bb0acdd99cf11
  - chain_pass_v6 ee1306e5d3787ea2
  - day_complete_v31 aeac66f9bb742be4
  - purge_day_v1 b996daa432889fe0
  - promote_day_v1 5766d409459070ce
  - lat_TRF_v4 88f8b2efa377d7c4
  - build_trades_packs_v2 b52354cc083c2da8
  - make_replayed_source_v3 691b45818758f862
- The registers in force: PRODUCER_EDITIONS bbceb17404cbce75, RULED_FIRES_V5 8d40b4f406046b5e, POOL_CAP_V5 (work_JUDGE/chain), the newest DAY_COMPLETE_REASONS_V<n>.
- The day build process: DAY_BUILD_PROCESS_V16 1f764b544d226087 (V17 next: layer 0.5's needs from L05, and REPLAY's part 'layer 0 with the replayed fires').
- The replayed fires: ARCH_REPLAYED_FIRES_V1 3422ab0bc4abf374.

EDITION 3's FILES: this document registers/ARCH_LAYER0_V3.md (its parts in work_JUDGE/docs/arch_l0_v3: A3_HEAD_V1, A3_C6_ADD_V1, A3_E1_ADD_V1, A3_E2_V1, A3_F_ADD_V1, and R12 = work_JUDGE/docs/v18/V18_1_9_R12_V1.md b4c12a2903ee5829; assembled by work_JUDGE/tools/assemble_arch_l0_v3_v1.py). The tools and registers new in force: day_complete_v32 d65f28b11b151e14 (the final check); chain_job_v7 38a24b2e980cd058 with chain_job_v6 ec8a23932209a90a, range_make_v5 6a179458c8c78714, a1sec_ahead_v3 fc59352f11c8615a (work_JUDGE/tools; range_make_v5 also in work_DAYS/tools); POOL_CAP_V8 8152e649c76f67b5; PRODUCER_EDITIONS 04deadc212bef5e0 (E1 edition 3, PREP_LVF_E1 fill_LV5_v16, FIFTHS v11, Z3 v2, WORDS 18, since 9 Oct 03:42Z); in code/ for the lean test only: prod_A6_lean_v1 b1b203ded0c0e5bd, lean_pool_v1 0c22822121e2b5fc. The day build process in force: DAY_BUILD_PROCESS_V18 29b583e573fd8a4b.
