# Y3 other_fires: the card (edition 2)

Producer Y3: 21 metrics and n_coins in 23 settings. Stream: the fire list, read through prod_reader_fire_list_v1.py (bd163d9fe632c1b3; spec SOURCE_SPEC_fire_list_V2.md). Status: defined; build and test next. Rulings applied (the JUDGE, 4 Oct 2026; the owner rules in the morning): Y3 reads the replayed triggers; the engine's CUSUM, CUSUM_W30 and CUSUM_W40 rows beside, switched off; n_coins has settings of its own (S20, S21). No measured number is written here: the scale is T6's.

## 1. Purpose and meaning

**What it is.** The other fires around one fire. A fire is one row of the list: one trigger of one coin at one second, on one side (the trigger's dir: up = the CUSUM saw the price rise, the reader's LONG; down = the price fall, its SHORT), in one stream (base on a 20 s grid, w30 on 30 s, w40 on 40 s), of one mode (IGNITION, or EXHAUSTION = a fade). Y3 says how many fires came before it (any coin, its side, the other side, other coins, fades of its side, earlier today, its coin's own), its place inside its UTC minute (rank, fires before it, seconds since the minute's first fire, leader or not), how clustered the last 30 and 60 minutes were, and the facts of each UTC minute (fires, coins, span, leader and its second, coins up and coins down, and the share of the week's roster that fired within 60 s and 300 s of the minute's first fire).

**What it is used for.** Is this fire alone or part of a wave: one coin moving alone, the whole market at once (a block), or coins following each other (a rotation); and is the engine crowding its own alarms (fades of one side, any coin, just before).

**How to read it.**
- 0 = the list was seen and nothing of that kind fired in the window. Empty = the list was not seen (no file, or silent longer than its normal gap of 900 s), or the value does not exist (a minute with no fire has no span, leader or leader second); the reason says why. Never read empty as 0.
- A fire is a trigger: one move of one coin can fire the three streams. A count of fires counts triggers; a count of coins counts coins.
- Sides are the trigger's, named up and down here. The owner's LONG and SHORT are our side: a fade trades against its trigger (spec Q-L1), so his LONG fade (we buy the dip) is a fade of a down fire, his SHORT fade (we sell the rip) a fade of an up fire.
- Every window looks back from the fire and leaves its own second out: [e - W, e). Fires at the fire's second are in its minute, never before it.
- A minute is the UTC minute (t rounded down to the minute). Its facts are known at its end, never at a fire inside it: at a fire, the minute settings give the last full minute; the fire's own minute so far is beside, switched off.
- The roster shares of a minute are known W seconds after its first fire: the row at minute end m holds the minute that started at m - 60 s - W (S18: m - 120 s; S19: m - 360 s).
- Thin: BTC never fires (the replay is not fed BTC, spec F7), so the shares are over the roster less BTC; the replay holds 43 to 47 coins a day; the engine list (beside) 18 to 32 coins, silent until 10:50:27 on 16 Sep (spec F6, F7).

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)









**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The scale and the limits.** Filled by the test run (T6).

**The settings.** Blanks: the scope (fire: one fire of a coin on a side at the moment e; minute: the UTC minute that ends at a minute end m), the window, the side (any; the fire's own; the other; up; down), what is counted, and over whom.

| Setting | Scope | Read at | Window | Side | Counted | Over | Metrics |
|---|---|---|---|---|---|---|---|
| S01 | fire | fire second | [e - 60 s, e) | any | fires | every coin | BURST.n_fires_60s |
| S02 | fire | fire second | [e - 60 s, e) | the fire's | fires | every coin | BURST.n_fires_60s_same_side |
| S03 | fire | fire second | [e - 60 s, e) | the other | fires | every coin | BURST.n_fires_60s_other_side |
| S04 | fire | fire second | [e - 300 s, e) | any | coins | the other coins | F.cofire_300s |
| S05 | fire | fire second | [e - 300 s, e) | the fire's | fades (EXHAUSTION) | every coin, its own too | cofire_5m |
| S06 | fire | fire second | [00:00 of e's day, e) | any | fires | every coin | W.n_earlier_fires_today |
| S07 | fire | fire second | [00:00 of e's day, e) | any | 1 + fires | the fire's coin | W.ordinal_coin_today |
| S08 | fire | fire second | [start of e's minute, e) | any | 1 + fires | every coin | m4_rank |
| S09 | fire | fire second | [start of e's minute, e) | any | fires | every coin | m4_fires_before_me |
| S10 | fire | fire second | [start of e's minute, e) | any | e less the first fire's t (0 when none) | every coin | m4_secs_since_first |
| S11 | fire | fire second | [start of e's minute, e) | any | 1 when no fire, else 0 | every coin | m4_is_leader |
| S12 | minute | minute end | [m - 60 s, m) | any | fires | every coin | m4_minute_fires_n |
| S13 | minute | minute end | [m - 60 s, m) | any | coins | every coin | m4_minute_coins_n |
| S14 | minute | minute end | [m - 60 s, m) | any | last t less first t | every coin | m4_span_s |
| S15 | minute | minute end | [m - 60 s, m) | any | the first fire's coin | every coin | m4_leader |
| S16 | minute | minute end | [m - 60 s, m) | any | the first fire's t less m - 60 s | every coin | m4_leader_t |
| S17 | minute | minute end | the week of m | | coins | the roster less BTC | m4_roster_n |
| S18 | minute | minute end | the minute [m - 120 s, m - 60 s), then [t_first, t_first + 60 s) | any | coins over S17 | the roster less BTC | m4_roster_share_60s |
| S19 | minute | minute end | the minute [m - 360 s, m - 300 s), then [t_first, t_first + 300 s) | any | coins over S17 | the roster less BTC | m4_roster_share_300s |
| S20 | minute | minute end | [m - 60 s, m) | up | coins | every coin | n_coins (COINS-IN-MINUTE), up |
| S21 | minute | minute end | [m - 60 s, m) | down | coins | every coin | n_coins (COINS-IN-MINUTE), down |
| S22 | fire | fire second | 30 bins of 60 s before e | any | bins holding a fire | every coin | EF.ef_mv__hawkes_bins_30m |
| S23 | fire | fire second | 60 bins of 60 s before e | any | bins holding a fire | every coin | EF.ef_mv__hawkes_bins_60m |

Every metric of the brief is in exactly one setting; n_coins is not in the census (the night log, 20:51) and has two settings, one a side. m4_fires_before_me (S09) is m4_rank (S08) less 1: two settings, since the values differ.

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| the replayed triggers | FIRES_<D>.tsv as the chain's index RECEIPTS.tsv names it (judge1_20260906/work/_replayprep_lane/vm_tests/finish_chain_20250929_20260920), checked against its fires_sha16 | D; D-1 when the span read crosses 00:00 (rule 14) |
| the engine's triggers (beside) | VA/db/data_storage/layer2_fires_<D>.jsonl, else .jsonl.gz | the same |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of m (S17 to S19) |
| the fire | the caller: the moment e, the coin, the side (up or down) | |

**Outputs**, per setting:
- Fire settings (S01 to S11, S22, S23): one value per fire of D (every row of the replay list of D with a valid t, not bad, not repeated), keyed by the fire's fid, as_of its t; and the value at any moment e for a coin and a side the caller names (at()).
- Minute settings (S12 to S21): one value for the market at each of the 1,440 minute ends of D (00:00 to 23:59), the minute just ended; at a fire, the last full minute.
- A value is a whole number (counts, ranks, bins, 0 or 1), seconds (S10, S14, S16, exact as the list writes t), a word (S15: a coin; coins tied at the first second in alphabetical order joined by _AND_), a share (S18, S19: 4 decimals, rounded once, half up), or empty with its reason.
- With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | Y3, its reader and stamper, each with sha16 |
| source | every file read, each with sha16 |
| as_of | e (a fire) or m (a minute end) |
| known_at | the latest t of the fires counted (a trigger is known at its t: the list has no write stamp, spec A1), else as_of |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 900 s (the replay list's normal gap; the engine's 739 s) |
| stale | true when the value is empty because the list went silent |
| empty_reason | none, or the reason |

- Beside, switched off: the engine (V-ENGINE, named <setting>.engine_off): every setting from the engine's CUSUM, CUSUM_W30 and CUSUM_W40 rows; at a fire, the fire's minute so far (V-FIRE, named <setting>.fire_second_off) for S12 to S16, S20 and S21.
- Empty reasons: NO_FILE, LIST_SILENT, NO_FIRE, NO_ROSTER.
- Flags: BAD_INPUT, DUPLICATE_ROW.
- A changed file: REFUSED, nothing written (A1 rule 15).

## 3. Where the information comes from, and how it is processed

**Source.** The fire list (spec SOURCE_SPEC_fire_list_V2.md, quoted there word for word):
- the replayed triggers, FIRES_<D>.tsv (replay_fires_v3.py:262): stream (base, w30, w40), trigger_type (CUSUM, CUSUM_W30, CUSUM_W40), coin, t_full (UTC seconds, on its stream's fixed UTC grid of 20, 30 or 40 s, Q-R2), dir (LONG, SHORT), mode (IGNITION, EXHAUSTION), fid (coin_second, suffixed _w30 or _w40); 43 to 47 coins a day, never BTC (F7);
- the engine's triggers, layer2_fires_<D>.jsonl (beside): coin, t (up to 2 decimals), dir, mode, trigger_type (the three CUSUM types and 9 V2 types in one file, Q-E1 to Q-E3), fid;
- neither file has a write stamp: a trigger is known at its t (spec A1);
- the trigger's dir is its side; a fade (EXHAUSTION) trades against it (Q-L1).

The files are read only through prod_reader_fire_list_v1.py (pack('replay', D), pack('engine', D)); the roster as A1 (rule 14).

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The fires: the rows of the list with a valid t that are neither bad nor repeated; of the engine (beside), only the rows of trigger_type CUSUM, CUSUM_W30 or CUSUM_W40. A fire's side is its dir: up (LONG) or down (SHORT). A fade is a fire of mode EXHAUSTION. [the JUDGE: Y3 on the replayed triggers, the engine's three CUSUM types beside; spec OPEN-1 A, OPEN-3 A]
2. A fire counts at a moment u when stamped at or before u (it is known at its t: spec A1).
3. The window of a fire setting holds the fires stamped in [e - W, e): e is left out, so the fire itself and every fire at its second are never counted. [the owner, 29 Sep, cofire_5m: strictly [t - 300, t); applied to every window: OPEN-2]
4. S01 counts every fire of the window; S02 the fires of the fire's side; S03 those of the other side.
5. S04 counts the coins, other than the fire's coin, with at least one fire in [e - 300 s, e). [OPEN-5]
6. S05 counts the fades of the fire's side, of any coin (the fire's own coin too), in [e - 300 s, e). [the owner, 29 Sep: our engine's fades of the same archetype, any coin, in the 300 s before; the archetype is the trigger's side: on the 6 days every BLOWOFF card (2,347) has fire_dir LONG and every CAPITULATION card (991) fire_dir SHORT, read here through the reader]
7. S06 counts every fire in [00:00 of e's UTC day, e); S07 is 1 plus the fires of the fire's coin in that span. [OPEN-6]
8. The minute of a moment u is [u rounded down to the minute, + 60 s). S08 is 1 plus the fires in [the start of e's minute, e); S09 their count; S10 is e less the first of them, 0 when there is none; S11 is 1 when there is none, else 0. Fires at one second share the rank. [OPEN-1]
9. A minute setting at minute end m describes the minute [m - 60 s, m): S12 its fires; S13 its distinct coins; S14 its last t less its first t; S15 the coin of its first fire (coins tied at the first second: their names in alphabetical order joined by _AND_); S16 its first t less m - 60 s; S20 the distinct coins with an up fire; S21 the distinct coins with a down fire. A minute with no fire: S12, S13, S20 and S21 are 0; S14, S15 and S16 are empty NO_FIRE. [OPEN-9 for S20, S21]
10. S17: the coins of the week's roster file less BTC. No roster file: S17, S18 and S19 are empty NO_ROSTER. [A1 rule 14 for the file]
11. S18 (W = 60 s) and S19 (W = 300 s) at minute end m: the minute [m - 60 s - W, m - W); its first fire at t_first; the roster coins less BTC with a fire in [t_first, t_first + W), over S17, rounded once to 4 decimals, half up. No fire in that minute: empty NO_FIRE. A coin off the roster, and BTC, are not counted. [OPEN-4]
12. S22 (n = 30) and S23 (n = 60): the bins [e - 60 s x (k + 1), e - 60 s x k), k = 0 to n - 1, that hold at least one fire. [OPEN-7]
13. Seen: the list is seen at a moment u when it has a row (any row with a valid t, bad or not; the engine: every type) stamped in [u - G, u], G its normal gap: 900 s for the replay, 739 s for the engine (spec F6, the reader's NORMAL_GAP_S). A value is empty LIST_SILENT, stale, unless the list was seen at every moment of the span it reads: [e - W, e] for S01 to S05; [00:00, e] for S06, S07; [the minute's start, e] for S08 to S11; [e - 60 s x n, e] for S22, S23; [m - 60 s, m] for S12 to S16, S20, S21; [m - 60 s - W, m] for S18, S19. S17 reads no fire. [A1 rule 9 with the owner's B, applied to the list: OPEN-3]
14. Days: the span read starts G before the span (rule 13); when it starts before 00:00 of D, D-1 is read. A day it needs with no file (no index row, or no FIRES file; the engine: no layer2_fires file) gives empty NO_FILE, not stale. A file with a header and no row is read: the list is silent.
15. A bad row (any bit of the reader's why) is never counted; a repeated fid counts once. A value whose span holds the t of a bad row carries the flag BAD_INPUT:<its coin> (? when the coin is unreadable); of a repeated row, DUPLICATE_ROW:<its coin>. A bad row with no valid t flags every value whose span touches its file's day. An empty value carries no flag. [A1 rule 10 and A1 O8 for the empty value; OPEN-8 for the repeat]
16. At a fire: a fire setting reads the window ending at e; a minute setting gives the last full minute (the minute end at or before e) and, beside, switched off, the fire's minute so far: S12 to S16, S20, S21 over [the start of e's minute, e], the fires at e included (V-FIRE). [A1 rule 12]
17. Beside every setting, switched off: the same rules 1 to 16 on the engine's three CUSUM types (V-ENGINE). [the JUDGE]
18. Every file is checked against its expected sha16, the replay file against the index's fires_sha16: a changed file stops the run, and nothing is written. [A1 rule 15]
19. known_at: the latest t of the fires counted, else as_of; stale is true only with LIST_SILENT.

**Choices no record decides** (OPEN, the recommended option first; the JUDGE applies A until the owner rules):
- OPEN-1 Fires at one second (the grids put many at :00, :20, :30, :40): A they share the rank; B ranked by fid (the record's pid order).
- OPEN-2 The edge of a window: A [e - W, e), as the owner ruled for cofire_5m; B (e - W, e] (A1 rule 1), which would count the fires at the fire's own second.
- OPEN-3 A silence inside a long span (S06, S07, S22, S23 read up to a day): A empty LIST_SILENT, as the owner's B for A1's S07; B the count with a flag (a floor).
- OPEN-4 The roster shares: A forward from the minute's first fire, keyed 60 s + W later (the record's description: the share within 60 s and 300 s of the minute's first fire; known only then); B backward from the fire, [e - W, e), a reading at the fire over another population.
- OPEN-5 S04 F.cofire_300s: A the other coins (a basket of coins); B the fires of the other coins.
- OPEN-6 S06 and S07: A S06 every coin's fires earlier today, S07 the fire's own ordinal among its coin's fires today; B both the coin's own (S07 would be S06 + 1, a twin).
- OPEN-7 S22, S23 (the record names a Hawkes measure, with no definition and no level): A the 60 s bins holding a fire, which needs no level; B a Hawkes intensity, which needs a decay level no record gives (not built).
- OPEN-8 A repeated fid (the same trigger twice): A counted once, flagged DUPLICATE_ROW; B counted each time (A1 rule 10). 0 repeats on the 6 days (spec F2): no value changes today.
- OPEN-9 n_coins' side: A both sides, one setting each (S20 up, S21 down); B one value of the fire's own side, read only at a fire (its minute is not whole at the fire).

## 4. Edge cases

Each case is a small planted input and its exact answer. Day D = 2026-08-21 (a Friday, roster week 2026-08-17), m = 12:00 unless said; times are seconds before or after m; a fire is (coin, t, side), IGNITION in the base stream of the replay unless said. The fire a fire setting is read for is named in the case (ETH up unless said); it is not itself a planted row unless said. Every plant also holds the filler: coin ZZZ fires up at m + 450 s + k x 900 s on D-1 and D (so the replay list is seen everywhere: its gap is 900 s exactly), and the engine list writes a V2 row (COIL) at m + 369.5 s + k x 739 s (seen, never counted). So before m on D: 48 filler fires; in the 30 bins before m: 2 (-450, -1,350), in the 60 bins: 4.

**The stream cases (Y3 reads the fire list itself; A1's stream cases are of the liquidation stream and do not apply):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | the replay file of D differs from the index's sha16 | every setting refused, nothing written |
| E2 | no file | no replay file for D | every setting empty NO_FILE, not stale |
| E3 | no file for D-1 | at 00:20, D-1 missing | S01 0 (it reads from 00:04); S06 empty NO_FILE (it reads from 23:45 of D-1); S12 0 |
| E4 | an empty file | the replay file of D holds the header and no row | the list is silent: S01 and S12 empty LIST_SILENT, stale |
| E5 | silent | no row from -2,250 to +450 | S01, S12 empty LIST_SILENT, stale |
| E6 | seen at the normal gap | the fillers at -450, -1,350 out, a fire at -900 | S01 0 (the row at -900 is exactly 900 s before m) |
| E7 | silent just past it | the same with the fire at -901 | S01 empty LIST_SILENT |
| E8 | a bad row | BBB at -10 with no side, CCC at -20 | S01 1, flagged BAD_INPUT:BBB |
| E9 | a bad row with no time | BBB with a t that is not a number, CCC at -20 | S01 1 and S12 1, both flagged BAD_INPUT:BBB |
| E10 | a repeated row | BBB at -10 written twice | S01 1, flagged DUPLICATE_ROW:BBB |
| E11 | the flag of an empty value | silent as E5, a bad row at -30 | S01 empty LIST_SILENT, no flag |
| E12 | midnight | at 00:00, fires at -30 (BBB) and -300 (CCC) of D-1 | S01 1; S04 2; S06 0; S07 1; S08 1; S12 1 (the minute 23:59 of D-1); S22 4 (-30, -300, the fillers -450, -1,350) |
| E13 | the day's start | at 00:00:30, fires at 00:00:00 (BBB) and 23:59:59 of D-1 (CCC) | S06 1; S01 2 |
| E14 | a full day | the fillers alone | S12 1,440 rows; S01 96 rows (one a fire of D) |
| E15 | stamps | fires at -40 and -10 | S01 2, known_at -10; nothing: known_at 0 |

**Y3's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E16 | the 60 s window | BBB at -60, -59.5, -0.5 and 0 | S01 3: -60 is in, 0 (the fire's second) is out; S02 3; S03 0 |
| E17 | the fire's own second | ETH (w30) and BBB at 0 | S01 0; S08 1; S11 1 |
| E18 | sides | up at -10 (BBB), -20 (CCC), down at -30 (DDD); read for ETH up | S01 3; S02 2; S03 1 |
| E19 | sides, the other way | the same, read for ETH down | S02 1; S03 2 |
| E20 | other coins | ETH at -100; BBB at -100 and -200; CCC down at -299; DDD at -300; EEE at -301 | S04 3 (BBB, CCC, DDD); S01 0 |
| E21 | fades of its side | fades up: ETH at -10, BBB at -100 and -300, CCC at -301; a fade down (DDD) at -50; an ignition up (EEE) at -20; read for ETH up | S05 3 |
| E22 | fades, the other way | the same, read for ETH down | S05 1 |
| E23 | earlier today | ETH at -3,600 and -1,800, BBB at -100, ETH at 23:00 of D-1 | S06 51 (48 fillers and 3); S07 3 |
| E24 | rank | at 30 s after m: BBB at +5, CCC and DDD at +12, ETH (w30) at +30, FFF at +45 | S08 4; S09 3; S10 25; S11 0 (+30 and the later +45 move nothing) |
| E25 | a tie | the same, read at +12 for CCC | S08 2; S09 1; S10 7; S11 0 |
| E26 | the leader | at +5, the only earlier fire at -1 (the minute before) | S08 1; S09 0; S10 0; S11 1 |
| E27 | a fraction of a second | at +20.5, BBB at +7.25 | S10 13.25 |
| E28 | the minute's facts | AAA and BBB up at -57, CCC down at -50, DDD up at -15, EEE up at -1, FFF up at +20 | S12 5; S13 5; S14 56; S15 AAA_AND_BBB; S16 3; S20 4; S21 1 |
| E29 | the minute's edges | BBB at -60, CCC at 0 | S12 1; S14 0; S15 BBB; S16 0 |
| E30 | a minute with no fire | nothing in [m - 60 s, m) | S12 0; S13 0; S20 0; S21 0; S14, S15, S16 empty NO_FIRE |
| E31 | one coin, three fires | AAA up (base) and up (w30) at -40, AAA down (w40) at -20 | S12 3; S13 1; S14 20; S20 1; S21 1 |
| E32 | the roster | BTC, ETH, SOL | S17 2 |
| E33 | no roster | no roster file | S17, S18, S19 empty NO_ROSTER |
| E34 | the 60 s share | a roster of BTC and 20 coins; AAA and BBB at -117, CCC at -110, DDD at -75, EEE at -61, FFF at -58, GGG at -57, BTC at -100 | S18 0.3000 (6 of 20: GGG sits at t_first + 60 s, BTC is left out) |
| E35 | the 300 s share | the same roster; AAA and BBB at -357, CCC at -350, DDD at -315, EEE at -301, FFF at -298, GGG at -60, HHH at -57, BTC at -200 | S19 0.3500 (7 of 20); S18 empty NO_FIRE (no fire in [m - 120 s, m - 60 s)) |
| E36 | rounding | a roster of BTC, AAA, BBB, CCC; AAA at -100, BBB at -90 | S18 0.6667 (2 of 3); S17 3 |
| E37 | the bins | fires at -30, -45, -61, -1,799, -1,801 | S22 5 (bins 0, 1, 7, 22, 29); S23 8 (also 30, 37, 52) |
| E38 | the bins' edges | fires at -60, -1,800 and 0 | S22 4 (bins 0, 7, 22, 29) |
| E39 | the engine beside | replay BBB at -10; engine CUSUM CCC at -20, CUSUM_W30 DDD at -30, a WHALE row at -15 | S01 1; beside, V-ENGINE 2 |
| E40 | the engine's gap | engine fillers out in [-1,500, 0], an engine V2 row at -739 | S01 0; V-ENGINE 0 (seen) |
| E41 | the engine silent | the same with the V2 row at -740 | S01 0; V-ENGINE empty LIST_SILENT |
| E42 | no engine file | no engine file for D | S01 0; V-ENGINE empty NO_FILE |
| E43 | the fire's minute so far | at +30: BBB up at -30, CCC up at +10, DDD up at +30 | S12 1, V-FIRE 2; S15 BBB, V-FIRE CCC; S20 1, V-FIRE 2 |
| E44 | two calls agree | a fire exactly at m: BBB at -30, CCC at 0, read at +0 | S12 1 (the day's row at m), V-FIRE 1 (CCC at m) |
| E45 | a midnight minute | at 00:00, the D-1 file missing | S12 empty NO_FILE; S01 empty NO_FILE |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as files (code/plant_Y_v1.py: the replay index and FIRES files, the engine's layer2_fires, the roster), run through the producer: a minute setting through day() at m, a fire setting through at() for the case's coin and side | every setting the case is about gives its exact answer, flags, stated stamps and stated variants |
| T2 Two readings | each case through the independent reading (code/oracle_Y3_v1.py), before building: edges_check_v14.py --card | it equals the hand answer |
| T3 Real day | 17 Sep (20260917): every setting at every fire of the day and every minute end, against the independent reading run on the day's raw rows | every value equal, every difference explained |
| T4 Stamps and empties | every value of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | the day built twice | the same hash |
| T6 Levels | from T3 | the scale written (part 1) |

**Results (the JUDGE lane F, 4 and 5 Oct 2026; edition 2 = edition 1 with these lines, nothing else changed):**
- T2: edges_check_v14.py --card CARD_Y3_V1.md --selftest: SELFTEST ALL EXPECTATIONS HOLD; EDGES Y3: 45 cases, 23 settings: PASS (0.8 s), against oracle_Y3_v1.py 4fec8cdbc30c4035.
- T1: prove_Y3_v1.py --root plants_Y3_r2: 45 cases planted (1.9 s) and run through prod_Y3_v1 d1e270383a43160d: PASS (5.9 s).
- Breaks, each caught: EDGE (rule 3, (e - W, e]) 17 failures; GAP (rule 13, G + 1 s) 3; HALF (rule 11, the share rounded down) 1; DUP (rule 15, a repeat counted twice) 1; TYPES (rule 1, COIL and WHALE counted) 1.
- T3 (runner job 5007): 17 Sep, 118,760 values (3,460 replayed fires x 13 fire settings and 1,440 minute ends x 10, each with the engine beside) against oracle_Y3_v1.real() on the raw FIRES and layer2_fires files: ALL EQUAL, no difference to explain.
- T4: 118,760 values stamped, 4,761 empty with a reason and no value, 0 ages at entry not 0; the stamper refused 2 of 2 planted faults: PASS.
- T5: day(20260917) twice: 6cd5f190ac49c37d and 6cd5f190ac49c37d: SAME; one day() run 1.60 s on the Mac (118,760 rows, 46 names).
