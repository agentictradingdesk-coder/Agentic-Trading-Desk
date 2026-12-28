# ARCH_REPLAYED_FIRES_V1 (REPLAY lane, 8 Oct 2026, PAPER F258): the replayed EXHAUSTION fires as the fire source of layer 0

For the registers, on the JUDGE's order (hb/JUDGE.txt 20:06:49Z (B)). Built from work_REPLAY/docs DESIGN_REPLAYED_FIRES_V1, DESIGN_REPLAYED_SOURCE_DAYBUILD_V1 (7c9741d5728792e4) and SWITCH_INSTALL_PLAN_V2, brought up to 8 Oct 20:25Z. Every number has its file or job. Section 9 is the part for DAY_BUILD_PROCESS_V16 section 1.

## 1. What the replayed fires are, and why
- A replayed fire is a CUSUM trigger the engine's own code gives when the recorded market data is fed through it again (the replay chain), day by day, unbroken from 29 Sep 2025: chains 9698 (21 to 24 Sep 2026), 9789 (25 Sep to 4 Oct), 9933 (5 to 7 Oct).
- Why: the engine's recorded fire files have gaps (25 Sep only part of the day, 26 to 28 Sep none, 29 Sep a part; SWITCH_INSTALL_PLAN_V2 section 5). The owner's goal 7: build 25 Sep to 7 Oct on the replayed fires, one source for the whole range (choice A).
- What the day build uses: the EXHAUSTION rows (trigger types CUSUM, CUSUM_W30, CUSUM_W40, neither bad nor repeated), the same definition as the engine's ruled count.

## 2. How the source files are made
- make_replayed_source_v2.py (cbbe49e8379683be, job 9884) wrote, for every day 25 Sep to 7 Oct, work_REPLAY/root_phase1r/volat-agent/db/data_storage/layer2_fires_<D>.jsonl: one line per chain fire in the engine's line form, with "source": "REPLAYED", "chain", "fires_file", "fires_sha16"; the engine's own file of that day kept beside it as layer2_fires_<D>.jsonl.engine_link.
- Edition 3, make_replayed_source_v3.py 691b45818758f862 (job 10168, 8 Oct 19:40:56Z): the same rows with ONE change, the fid without the 'R:' prefix that v2 added. Every row byte-identical but its fid; the 13 'R:' files moved aside as .with_R_<stamp>; receipt work_REPLAY/strip_R_10168/make/STRIP_RECEIPT.tsv bb57e3cddcaa4e71 (13 days, 55,145 rows, other fields changed 0). The provenance stays in "source".
- Rows per day (receipt): 25 Sep 4,374; 26 Sep 3,682; 27 Sep 4,298; 28 Sep 4,454; 29 Sep 4,130; 30 Sep 3,852; 1 Oct 3,682; 2 Oct 4,044; 3 Oct 2,816; 4 Oct 3,022; 5 Oct 5,135; 6 Oct 5,801; 7 Oct 5,855.

## 3. The root and the switch
- THE ROOT: work_REPLAY/root_phase1r/volat-agent: every entry of work_BLD/root_phase1/volat-agent linked to its same target (forensics, rosters, the 37 coins unchanged), except db/data_storage: a real folder of links to every real file, and for 25 Sep to 7 Oct the replayed file in place. For a day before 25 Sep a member reads exactly what it read before (proof: job 9884 part 3, 8 Sep, SIDE, TRUTH_PATH, TRUTH_GRADE, TRUTH_NET through root_phase1r = the sealed day text for text).
- THE SWITCH: job 9976 (8 Oct 18:40:19Z, rc 0): 81 members' VOLAT_FOR from root_phase1 to root_phase1r, the 9 fire producers on RULED_FIRES_V5.tsv 8d40b4f406046b5e (status RULED, source 'REPLAYED:' with the FIRES file, sha16, chain); PRODUCER_EDITIONS.tsv bbceb17404cbce75. One install, so the members agree. The back-out base: BASE_V1 74ee004c05dcc244.
- No producer, driver or builder was changed by the switch. The fire list reader (prod_reader_fire_list_v1, bd163d9fe632c1b3) reads <parent of VOLAT_FOR>/db/data_storage/layer2_fires_<D>.jsonl as the 'engine' kind, so every producer reads the replayed fires as it read the engine's.
- Replayed EXHAUSTION counts ruled (RULED_FIRES_V5): 25 Sep 446, 26 Sep 369, 27 Sep 483, 28 Sep 444, 29 Sep 403, 30 Sep 318, 1 Oct 256, 2 Oct 398, 3 Oct 229, 4 Oct 338 (5 to 7 Oct in V5 as the JUDGE's maker wrote them).
- 5 to 7 Oct (RULED_FIRES_V5, chain 9933): 5 Oct 493, 6 Oct 548, 7 Oct 852. These counts are over every coin the chain fed; a pool counts its roster's 37 (25 Sep's LEVELS: 446 fires of D, job 10181).

## 4. Every key the switch changed, every cache, every reader's whole window
A cache key that includes the root's label (input_key(store, forensics) = sha256(files, label(store), label(forensics), format)[:16]) changes with VOLAT_FOR, so every cache under such a key is EMPTY for the new root until linked or rebuilt. The rule (DAY_BUILD_PROCESS_V15 1.9 R7): list every cache the change empties and every reader's WHOLE window, back to its first day, not D-14.
| cache | old key (root_phase1) | new key (root_phase1r) | reader in force | its window | state 8 Oct 20:25Z |
|---|---|---|---|---|---|
| work_LV4/cache_a1 (A1day, A1sum3, A1sec) | d8ea5279624ed04e (store build/raw) | 14439eabd6137e4d | LEVELS (drive_db2_LEVELS_anyday_v8: MIN8 windows to 200 days) | first_day 20260706 to D-1 | linked 6 Jul to 24 Sep (10149: 11..24 Sep, 560; 10179: 6 Jul..10 Sep, 2,613); 25 Sep on computed by the store |
| the same | | | PREP_SHAPE (shape_speed_v4 lines 48, 68) | D-1 and D | 24 and 25 Sep present |
| keep20 (A1mkt) | d8ea / bdbd00df7dae7e9d | 14439eabd6137e4d (chain); 2fb3ef0702b362f0 is the makers' A1mkt key (Expansion store + root_phase1r) | the WORDS keeps (wrd_table_chain_v2 with WRD_TABLE_KEY, the JUDGE 19:07:21Z) | D-15 to D+1 | 10..24 Sep linked (10149, 15); 25 Sep on made under 2fb3 and linked to 14439 by the range makers |
| cache_l0b/levels_v4_inputs (A1day, A1sum2) | f8f4704f58ab1c52 | d0b2b4d15056952a | COIN_C2 (drive_l0b_COIN_C2_v12_anyday, its pinned LEVELS v4) | D-1 and D, each over D-14: from 10 Sep for 25 Sep | 10169: 6 links (10, 11, 24 Sep), 24 present under the new key, all EQUAL decompressed |
| packs_l0b/fire_list_v1/engine and work_LV5/fl_packs | keyed by the source file's sha16 | a new key per new source (the replayed file) | every fire producer through the reader; LEVELS builds its own in work_LV5/fl_packs | D-1 and D | built by the readers themselves from the new files |
The makers' drive_WORDS_KEEPS v6/v8 read no cache (keep_a1: prod_A1_v3 day() from the packs; the key only names the A1mkt file).

## 5. The links (new links only, never over a file; each with plan, make, dry check, receipt)
- make_key_links_v2 6419c226799f5e38 / job 10062: STOPPED rc 3, nothing linked (A1sum3_20260924 is made by 25 Sep's build, never by 24 Sep's).
- make_key_links_v3 8ae9d1e707896fb7 (an A1sum3 absent while its A1day stands is 'derived', never linked): job 10149, 560 links, receipt 1f7e7f179942e1be; job 10179, 2,613 links, receipt 2c45b4bfc98509cd.
- make_key_links_v4 922638be8b3541d3 (any cache, both keys and the prefixes on the command; a name already under the new key is kept and compared decompressed, a difference STOPs): job 10169, receipt 02d1f59524183894.

## 6. The checks and probes
- Before the switch: job 9752 (planted engine fires: SIDE v2, TRUTH_PATH v5, TRUTH_GRADE v3, TRUTH_NET v3 = the sealed day text for text, 4 of 4), job 9796 (20 Jul in a test root: the engine kind on the replayed file = the replay kind, 4 of 4), job 9884 (the root, the counts twice AGREE, 8 Sep engine day unchanged), the A1 key proofs 10034 and 10061 (A1day, A1sum3, A1sec, A1mkt EQUAL under root_phase1r).
- After the switch: 25 Sep's first pool (10163, chain 10158) broke Y2, BOOKLEAN (the 'R:' fid), LEVELS (A1 cache window) and COIN_C2 (LEVELS v4 cache key). Fixed by 10168, 10169, 10179. The LEVELS probe 10181 (the pool's env, the day file stubbed): rc 0 in 22 s, MIN8, SEC5 and the 12 FIRE calls, 446 fires of 25 Sep, FIRES_LEVELS_20260925.tsv (work_REPLAY/probe_levels_10181).

## 7. The lessons (each one cost a rebuild)
1. 'R:' was added to every replayed fid with no scan of the fid's readers: three readers take the coin from the fid by position (drive_day_Y2_v7:50 and drive_db2_BOOKLEAN_anyday_v3:64 STOP; prod_Y2_v5:59 a wrong coin). Rule: before changing the form of a value, list every reader of it in force and what each does with the new form.
2. The links were planned on D-14; LEVELS reads back to its first day (6 Jul). Rule: R7 above, the whole window of every reader.
3. A1sum3 of D is written by D+1's build: a key move leaves the newest day's A1sum3 absent by design (v3's 'derived').
4. A probe ran without the pool's environment (no VOLAT_STORE): it computed under another key (2fb3ef0702b362f0, the makers' key) and proved nothing; 25 files moved aside (work_REPLAY/probe_levels_10170/stray_cache_a1, receipt 4097de0bfc4f97ed). Rule: a probe copies every env line of the run it stands for.
5. A guard that greps a phrase (DAYS2's 'SWITCH IN FORCE') passed on a line quoting the phrase; the JUDGE now writes such phrases only in quotes.

## 8. Resources (R0 to R11; the runner's own START and END lines, nohup_runner.log of each queue; peaks are not in those logs)
| job | what | queue | declared MEM_MB | declared write | wall | rc |
|---|---|---|---|---|---|---|
| 9752 | planted engine fires, 4 producers, 20 Jul | Q_V6 | 4,000 | 400 MB | 101 s | 0 |
| 9796 | switch on a test root, 20 Jul | Q_V6 | 4,700 | 50 MB | 87 s | 0 |
| 9884 | the root, the counts, the engine-day check | Q_V6 | 4,700 | 200 MB | 73 s | 0 |
| 10034 | A1 key proof | Q_V4 | 12,000 | 400 MB | 117 s | 3 (its part (c) on a day with no A1 part; redone in 10061) |
| 10061 | A1mkt proof | Q_V4 | 2,000 | 1 MB | 2 s | 0 |
| 10062, 10149 | key links | Q_V5 | 500 | 2 MB | 2 s each | 3, 0 |
| 10168 | fids without 'R:', 13 days | Q_V6 | 600 | 60 MB | 2 s | 0 |
| 10169 | COIN_C2 cache links | Q_V6 | 500 | 1 MB | 2 s | 0 |
| 10170 | LEVELS probe, wrong env | Q_V6 | 7,000 | 300 MB | 642 s (stopped) | 143 |
| 10176 | LEVELS probe, the pool's env | Q_V6 | 7,000 | 300 MB | 2 s | 0 (the probe inside rc 1: the cause) |
| 10179 | LEVELS window links | Q_V6 | 600 | 4 MB | 2 s | 0 |
| 10181 | LEVELS probe, PASS | Q_V6 | 7,000 | 300 MB | 22 s | 0 |
Disk: the root is links except 13 replayed day files (about 27 MB) and their 13 'R:' editions aside (about 27 MB); the links themselves are bytes. Cores: every REPLAY job one core.

## 9. FOR DAY_BUILD_PROCESS_V16 SECTION 1: LAYER 0 WITH THE REPLAYED FIRES
1. FIRE SOURCE: from 25 Sep 2026 every member reads the REPLAYED EXHAUSTION fires: VOLAT_FOR=work_REPLAY/root_phase1r/volat-agent/forensics (PRODUCER_EDITIONS bbceb17404cbce75, job 9976); before 25 Sep the root links the same files as root_phase1, so nothing changes. The engine's own fire file of a day after 24 Sep stays beside as .engine_link and is read by no member.
2. THE FILE: layer2_fires_<D>.jsonl in root_phase1r's db/data_storage, made by make_replayed_source_v3 (fid as the engine writes it, '<COIN>_<t>[_w30|_w40]'; "source": "REPLAYED", "fires_file", "fires_sha16", "chain"). A new day (8 Oct on): the chain's FIRES_<D>.tsv, then make_replayed_source_v3 for that day, then its RULED_FIRES row (status RULED, source 'REPLAYED: ...', counted twice and AGREE), before the day's makers.
3. THE KEYS: the A1 caches are keyed by the root: work_LV4/cache_a1 under 14439eabd6137e4d (the chain store build/raw), keep20 A1mkt under 14439eabd6137e4d (linked from the makers' 2fb3ef0702b362f0), COIN_C2's cache_l0b/levels_v4_inputs under d0b2b4d15056952a. Any later change of the root or the store: R7 (every cache it empties, every reader's whole window to its first day), then links by make_key_links_v3 or v4 (plan, make, dry check, receipt) before the first pool.
4. THE GATES: the range maker's preflight R1 (RULED_FIRES has the day), R3 (packs and fire lists), R4 (the A1 window), R5 (keeps); the WORDS table with WRD_TABLE_KEY=$KEY (wrd_table_chain_v2); a pool member that STOPs keeps its stderr (the lesson of 25 Sep: stderr was in no log).
5. A PROBE stands for a run only with every env line of that run (VOLAT_STORE, VOLAT_PACKS, DB2_*, PYTHONPATH) and its outputs in its own folder; the day file writer stubbed.
