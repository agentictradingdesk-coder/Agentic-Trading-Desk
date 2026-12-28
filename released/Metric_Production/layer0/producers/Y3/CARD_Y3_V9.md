# Y3 other_fires: the card (edition 9)

**Edition 9 (WIN, 5 Oct 2026)** = edition 8 (CARD_Y3_V8.md bcf555d48d2b804f) with the results of edition 7's tests at the end of part 5; no rule, setting, case or answer changed.

**Edition 8 (WIN, the JUDGE lane, 5 Oct 2026)** = edition 7 (CARD_Y3_V7.md 81fbf926e517cb38) with case E1's answers for S22 to S26 (REFUSED: rule 18 stops every setting), which edition 7 left out (the checker, EG2: a case targeting ALL needs every setting's answer); cases registers/EDGES_Y3_V5.tsv. Nothing else changed; edition 7's text follows, its EDGES_Y3_V4 now V5.

**Edition 7 (WIN, the JUDGE lane, 5 Oct 2026)** = edition 6 (CARD_Y3_V6.md 6aba8d8e41bc72af) on the owner's WORDS ruling of 5 Oct 2026 11:56Z (OWNER_RULINGS_20261005_WORDS_V1.md 8f355683a386ff06, step 4 group 1: "I accept"; families 3 REFIRE, 4 CROWD and 6 PACE as PROPOSED in WORD_FAMILIES_TO_RULE_V2.md 2d6f4a3110158b5e rows 3, 4 and 6; open choice O1 A, the window before t, the fire itself never counted, and O1 B, "past and present" (DF L28), beside, switched off) and on THE FIRE ID FORM (the JUDGE, 5 Oct 2026, for every package: a row that belongs to a fire carries the fire's id in its flags column as 'fid=<fid>'). New: five fire settings S22 to S26 (part 1), their output and the variant V-PRESENT beside (part 2), rules 20 to 24 and OPEN-11 (part 3; rule 13 names their span), cases E46 to E58 (part 4), the edition 7 tests (part 5). Nothing else changed. Producer code/prod_Y3_v4.py, reading code/oracle_Y3_v4.py, prover code/prove_Y3_v4.py, cases registers/EDGES_Y3_V5.tsv (56 cases), settings registers/SETTINGS_Y3_V3.tsv (26 settings; 1c72cc165c646adb), planter code/plant_Y_v4.py (unchanged). The 3 pairs of 20 Jul (WLD, LINK, UNI: two rows at one coin and microsecond) were read on the raw engine file: each pair is two engine triggers of two windows at one coin and second, with two fids (LINK w30 and w40, UNI w30 and w40, WLD base and w40); rule 1 makes each a fire of its own; rule 24 tells their rows apart. The results of edition 7's tests are written by the test step into the next edition (CARD_Y3_V9).

**Edition 6 (P2A, 5 Oct 2026)** = edition 5 (CARD_Y3_V5.md 09fe555609cb0402) with the test results of edition 5 written at the end of part 5; no rule, setting, case, answer or OPEN changed.

**Edition 5 (P2A, the JUDGE lane, 5 Oct 2026)** = edition 4 (CARD_Y3_V4.md 799f286ef48ddfa1) on the owner's ruling 5 of 5 Oct 2026 08:50Z (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52 rows 70 and 71, both D: the number leaves its producer): S22 and S23 (EF.ef_mv__hawkes_bins_30m and EF.ef_mv__hawkes_bins_60m) are dropped, with their rule 12, OPEN-7, the cases E37 and E38 and their answers in E1 and E12. Producer code/prod_Y3_v3.py, reading code/oracle_Y3_v3.py, prover code/prove_Y3_v3.py, cases registers/EDGES_Y3_V3.tsv (43 cases), settings registers/SETTINGS_Y3_V2.tsv (21 settings), planter code/plant_Y_v4.py (unchanged). No other rule, case, answer or OPEN changed. Edition 4's text follows, changed only where S22 and S23 stood; the results in part 5 are edition 4's (on prod_Y3_v2): edition 5's are written by the test step into the next edition.

Producer Y3: 19 metrics and n_coins in 21 settings (edition 5; edition 4 had 21 metrics in 23 settings). Stream: the fire list, read through prod_reader_fire_list_v1.py (bd163d9fe632c1b3; spec SOURCE_SPEC_fire_list_V2.md). Status: edition 3 (the JUDGE lane FL, 5 Oct 2026) = edition 2 on the owner's fire-list ruling (5 Oct 2026, 04:40 UTC, above any brief or card): the fires are the ENGINE'S RECORDED CUSUM EXHAUSTION TRIGGERS, the rows of VA/db/data_storage/layer2_fires_<D>.jsonl of mode EXHAUSTION and trigger_type CUSUM, CUSUM_W30 or CUSUM_W40, every window kept and tagged (213 rows on 17 Sep, spec F1, F8); an IGNITION row and a V2 row are no fires; the replay is a separate run later and is never read (it was edition 2's value list; edition 2's V-ENGINE variant is gone, the engine being the value). Positions may sit beside, switched off: not built here (OPEN-10). The owner's order of 05:27 UTC: the replay EXHAUSTION fires of all 50 coins come later as a second list tagged REPLAY, never mixed with these. Changed from edition 2: part 1 (what a fire is, Thin), part 2 (inputs, outputs, staleness, beside), part 3 (source; rules 1, 13, 14, 17, 18; OPEN-10), part 4 (E1 to E14, E21 to E23, E37 to E42), part 5. Producer code/prod_Y3_v2.py, reading code/oracle_Y3_v2.py, cases registers/EDGES_Y3_V2.tsv, settings registers/SETTINGS_Y3_V1.tsv (unchanged: no setting changes; S05's fade filter now keeps every fire, rule 6). No measured number is written here: the scale is T6's.

## 1. Purpose and meaning

**What it is.** The other fires around one fire. A fire is one row of the list: one trigger of one coin at one second, on one side (the trigger's dir: up = the CUSUM saw the price rise, the reader's LONG; down = the price fall, its SHORT), in one CUSUM window (base, W30, W40: trigger_type CUSUM, CUSUM_W30, CUSUM_W40, on the engine's own clock), of mode EXHAUSTION (a fade; the owner's ruling of 5 Oct 2026, 04:40 UTC: an IGNITION row is no fire). Y3 says how many fires came before it (any coin, its side, the other side, other coins, fades of its side, earlier today, its coin's own), its place inside its UTC minute (rank, fires before it, seconds since the minute's first fire, leader or not), how clustered the last 30 and 60 minutes were, and the facts of each UTC minute (fires, coins, span, leader and its second, coins up and coins down, and the share of the week's roster that fired within 60 s and 300 s of the minute's first fire).

**What it is used for.** Is this fire alone or part of a wave: one coin moving alone, the whole market at once (a block), or coins following each other (a rotation); and is the engine crowding its own alarms (fades of one side, any coin, just before).

**How to read it.**
- 0 = the list was seen and nothing of that kind fired in the window. Empty = the list was not seen (no file, or silent longer than its normal gap of 739 s, the engine's), or the value does not exist (a minute with no fire has no span, leader or leader second); the reason says why. Never read empty as 0.
- A fire is a trigger: one move of one coin can fire the three streams. A count of fires counts triggers; a count of coins counts coins.
- Sides are the trigger's, named up and down here. The owner's LONG and SHORT are our side: a fade trades against its trigger (spec Q-L1), so his LONG fade (we buy the dip) is a fade of a down fire, his SHORT fade (we sell the rip) a fade of an up fire.
- Every window looks back from the fire and leaves its own second out: [e - W, e). Fires at the fire's second are in its minute, never before it.
- A minute is the UTC minute (t rounded down to the minute). Its facts are known at its end, never at a fire inside it: at a fire, the minute settings give the last full minute; the fire's own minute so far is beside, switched off.
- The roster shares of a minute are known W seconds after its first fire: the row at minute end m holds the minute that started at m - 60 s - W (S18: m - 120 s; S19: m - 360 s).
- Thin: the engine list holds 18 to 32 coins a day (spec F7) and never BTC (the engine is never fed BTC), so the shares are over the roster less BTC and a coin with no fire may not have been fed; 155 to 301 CUSUM EXHAUSTION rows a day on the 6 days measured (spec F1); the engine list is silent until 10:50:27 on 16 Sep (spec F6): an outage, read as LIST_SILENT, never as a quiet market.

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
| S22 | fire | fire second | [e - 3,600 s, e) | any | fires | the fire's coin | ff_same_coin_60m (REFIRE) |
| S23 | fire | fire second | [e - 2,700 s, e) | any | fires | the fire's coin | g_refire_n45 (REFIRE) |
| S24 | fire | fire second | [e - 1,800 s, e) | any | coins | every coin, the fire's own too | crowd_30m_n (CROWD) |
| S25 | fire | fire second | [e - 1,800 s, e) | any | fires | every coin | ff_fires_30m (PACE) |
| S26 | fire | fire second | [e - 3,600 s, e) | any | fires | every coin | ff_fires_60m (PACE) |

Every metric of the brief is in exactly one setting; n_coins is not in the census (the night log, 20:51) and has two settings, one a side. m4_fires_before_me (S09) is m4_rank (S08) less 1: two settings, since the values differ.

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| the engine's triggers | VA/db/data_storage/layer2_fires_<D>.jsonl, else .jsonl.gz, checked against the expected sha16 the caller names | D; D-1 when the span read crosses 00:00 (rule 14) |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of m (S17 to S19) |
| the fire | the caller: the moment e, the coin, the side (up or down) | |

**Outputs**, per setting:
- Fire settings (S01 to S11): one value per fire of D (every engine CUSUM EXHAUSTION row of D with a valid t, not bad, not repeated: rule 1), keyed by the fire's fid, as_of its t; and the value at any moment e for a coin and a side the caller names (at()).
- Minute settings (S12 to S21): one value for the market at each of the 1,440 minute ends of D (00:00 to 23:59), the minute just ended; at a fire, the last full minute.
- A value is a whole number (counts, ranks, 0 or 1), seconds (S10, S14, S16, exact as the list writes t), a word (S15: a coin; coins tied at the first second in alphabetical order joined by _AND_), a share (S18, S19: 4 decimals, rounded once, half up), or empty with its reason.
- With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | Y3, its reader and stamper, each with sha16 |
| source | every file read, each with sha16 |
| as_of | e (a fire) or m (a minute end) |
| known_at | the latest t of the fires counted (a trigger is known at its t: the list has no write stamp, spec A1), else as_of |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 739 s (the engine list's normal gap, spec F6) |
| stale | true when the value is empty because the list went silent |
| empty_reason | none, or the reason |

- Beside, switched off: at a fire, the fire's minute so far (V-FIRE, named <setting>.fire_second_off) for S12 to S16, S20 and S21. Edition 2's V-ENGINE is gone (the engine is the value); the replay is never read; the positions are not built beside (OPEN-10).
- Edition 7: S22 to S26 are fire settings like S01 to S11: one value per fire of D and the value at any moment e (at()). Beside, switched off: V-PRESENT, named <setting>.present_off, for S22 to S26: the same count over [e - W, e], the fires at e counted, the fire itself among them (O1 B; rule 23), at every fire of D (day()) and at at().
- The fire id (rule 24): every row of a fire setting from day() (S01 to S11, S22 to S26, and the V-PRESENT rows) carries in its flags the word fid=<fid>, the fid as the reader gives it from the engine row (base <COIN>_<int t>; W30 and W40 suffixed _w30, _w40), joined to the row's other flags by a comma (the l0b form: flags comma joined), the words in sorted order; an empty row carries it too, the fid being the row's key. The minute rows (MARKET) and the rows of at() carry none (at() reads a moment, not a fire). A reader keys a fire row by (name, coin, as_of, fid).
- Empty reasons: NO_FILE, LIST_SILENT, NO_FIRE, NO_ROSTER.
- Flags: BAD_INPUT, DUPLICATE_ROW.
- A changed file: REFUSED, nothing written (A1 rule 15).

## 3. Where the information comes from, and how it is processed

**Source.** The fire list (spec SOURCE_SPEC_fire_list_V2.md, quoted there word for word):
- the engine's triggers, layer2_fires_<D>.jsonl, else .jsonl.gz (the value: the owner's ruling of 5 Oct 2026, 04:40 UTC): coin, t (up to 2 decimals), dir, mode (IGNITION, EXHAUSTION; V2 for the other types), trigger_type (the three CUSUM types and 9 V2 types in one file, Q-E1 to Q-E3), fid (coin_<int t> for CUSUM; suffixed _w30 or _w40 for the windows: the window's tag); 155 to 301 CUSUM EXHAUSTION rows a day (F1); never BTC (F7);
- neither file has a write stamp: a trigger is known at its t (spec A1);
- the trigger's dir is its side; a fade (EXHAUSTION) trades against it (Q-L1).

The file is read only through prod_reader_fire_list_v1.py (pack('engine', D)); the replay is never read; the roster as A1 (rule 14).

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The fires: the rows of the engine list with a valid t that are neither bad nor repeated, of trigger_type CUSUM, CUSUM_W30 or CUSUM_W40 and of mode EXHAUSTION; an IGNITION row and a V2 row are no fires (they keep the list seen, rule 13). Every window is a fire of its own, tagged by its trigger_type and its fid (base coin_<int t>; W30 and W40 suffixed _w30, _w40), so the base stream's fires are a filter of the same list. A fire's side is its dir: up (LONG) or down (SHORT). Every fire is a fade (EXHAUSTION). [the owner, 5 Oct 2026, 04:40 UTC: the fires are the engine's recorded CUSUM EXHAUSTION triggers, every CUSUM window, the window tagged]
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
12. Dropped in edition 5: S22 and S23 left the producer (the owner's ruling 5 of 5 Oct 2026 08:50Z (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52 rows 70 and 71, both D: the number leaves its producer)).
13. Seen: the list is seen at a moment u when it has a row (any row of the engine file with a valid t, bad or not, of every type and mode: the IGNITION and V2 rows keep the list seen) stamped in [u - G, u], G its normal gap: 739 s, the engine's (spec F6, the reader's NORMAL_GAP_S). A value is empty LIST_SILENT, stale, unless the list was seen at every moment of the span it reads: [e - W, e] for S01 to S05; [00:00, e] for S06, S07; [the minute's start, e] for S08 to S11; [m - 60 s, m] for S12 to S16, S20, S21; [m - 60 s - W, m] for S18, S19; [e - W, e] for S22 to S26 (edition 7). S17 reads no fire. [A1 rule 9 with the owner's B, applied to the list: OPEN-3]
14. Days: the span read starts G before the span (rule 13); when it starts before 00:00 of D, D-1 is read. A day it needs with no file (no layer2_fires file, .jsonl or .jsonl.gz) gives empty NO_FILE, not stale. A file of 0 bytes is read: the list is silent.
15. A bad row (any bit of the reader's why) is never counted; a repeated fid counts once. A value whose span holds the t of a bad row carries the flag BAD_INPUT:<its coin> (? when the coin is unreadable); of a repeated row, DUPLICATE_ROW:<its coin>. A bad row with no valid t flags every value whose span touches its file's day. An empty value carries no flag. [A1 rule 10 and A1 O8 for the empty value; OPEN-8 for the repeat]
16. At a fire: a fire setting reads the window ending at e; a minute setting gives the last full minute (the minute end at or before e) and, beside, switched off, the fire's minute so far: S12 to S16, S20, S21 over [the start of e's minute, e], the fires at e included (V-FIRE). [A1 rule 12]
17. The replay is never read, not even beside (the owner, 5 Oct 2026, 04:40 UTC: a separate run later; 05:27 UTC: later a second list tagged REPLAY, never mixed); edition 2's V-ENGINE is gone, the engine being the value. [the owner]
18. Every engine file read is checked against its expected sha16: a changed file stops the run, and nothing is written. [A1 rule 15]
19. known_at: the latest t of the fires counted, else as_of; stale is true only with LIST_SILENT.
20. S22 and S23 (REFIRE) count the fires of the fire's own coin, of any side and any window (base, W30, W40), stamped in [e - W, e): W = 3,600 s (S22) and 2,700 s (S23). The fire itself and every fire at its second are never counted (rule 3), its twin of another window at the same second neither. [the owner, 5 Oct 2026 11:56Z: family 3 REFIRE as PROPOSED, WORD_FAMILIES_TO_RULE_V2 row 3 ("the count of the fire's coin's earlier FIRES in the 3,600 s (L) or 2,700 s (W) before its t, the fire itself not counted"); O1 A]
21. S24 (CROWD) counts the distinct coins with at least one fire stamped in [e - 1,800 s, e); the fire's own coin is one of them when it fired earlier in the window (OPEN-11 A). [the owner: family 4 CROWD, row 4 ; O1 A]
22. S25 and S26 (PACE) count every fire of every coin stamped in [e - W, e): W = 1,800 s (S25) and 3,600 s (S26). An IGNITION row and a V2 row are no fires (rule 1). [the owner 11:56Z: family 6 PACE, row 6; O1 A]
23. Beside, switched off (V-PRESENT, <setting>.present_off), for S22 to S26: the same count over [e - W, e], the fires at e counted (the fire itself among them, and its twin of another window at the same second); its known_at, seen, flags and empties as the value's (rules 13 to 15, 19). [the owner: O1 B (DF L28), beside, switched off]
24. THE FIRE ID FORM. Every row of a fire setting from day() (S01 to S11, S22 to S26 and their V-PRESENT rows) carries the word fid=<fid> in its flags: the fire's fid as the reader writes it (the engine row's fid field), joined to the row's other flags by a comma, the words in sorted order; an empty row carries it too (it is the row's key; rule 15's "an empty value carries no flag" is about BAD_INPUT and DUPLICATE_ROW). day() keeps each fire row keyed by its fid (as edition 3), one row per fire of D per setting. The minute rows and the rows of at() carry no fid. [the JUDGE, 5 Oct 2026: THE FIRE ID FORM, for every package; the l0b form (UI_NUMBERS_INTERFACE_V1 V1.50): flags comma joined]

**Choices no record decides** (OPEN, the recommended option first; the JUDGE applies A until the owner rules):
- OPEN-1 Fires at one second (the grids put many at :00, :20, :30, :40): A they share the rank; B ranked by fid (the record's pid order).
- OPEN-2 The edge of a window: A [e - W, e), as the owner ruled for cofire_5m; B (e - W, e] (A1 rule 1), which would count the fires at the fire's own second.
- OPEN-3 A silence inside a long span (S06, S07 read up to a day): A empty LIST_SILENT, as the owner's B for A1's S07; B the count with a flag (a floor).
- OPEN-4 The roster shares: A forward from the minute's first fire, keyed 60 s + W later (the record's description: the share within 60 s and 300 s of the minute's first fire; known only then); B backward from the fire, [e - W, e), a reading at the fire over another population.
- OPEN-5 S04 F.cofire_300s: A the other coins (a basket of coins); B the fires of the other coins.
- OPEN-6 S06 and S07: A S06 every coin's fires earlier today, S07 the fire's own ordinal among its coin's fires today; B both the coin's own (S07 would be S06 + 1, a twin).
- OPEN-7 Closed in edition 5: S22 and S23 dropped by the owner (ruling 5 of 5 Oct 2026, DEFINITIONS_OWED rows 70 and 71).
- OPEN-8 A repeated fid (the same trigger twice): A counted once, flagged DUPLICATE_ROW; B counted each time (A1 rule 10). 0 repeats on the 6 days (spec F2): no value changes today.
- OPEN-9 n_coins' side: A both sides, one setting each (S20 up, S21 down); B one value of the fire's own side, read only at a fire (its minute is not whole at the fire).
- OPEN-10 The positions beside (the owner: they may sit beside, switched off): A not built in this edition (a card is known only at its resolved_t, up to 7,259 s after its t, spec F4: a fire setting from them needs a known_at rule no record gives); B every setting on the positions, beside, switched off. The engine's booked fires against its recorded triggers: the record separates them (the positions are the cards the engine booked; the triggers are every fire it recorded): 17 Sep 109 positions against 213 CUSUM EXHAUSTION triggers; 16 Sep 117 against 271 (spec F1). 20 Jul: not measured here (I do not have that number).
- OPEN-11 CROWD and the fire's own coin (rule 21): A the fire's coin is counted when it fired earlier in the window (the ruled words: "the number of distinct coins with a fire in the 1,800 s up to the fire's t, the fire itself not counted": its earlier fires are other fires); B the other coins only (as S04, OPEN-5 A). Not built beside: B differs from A only when the fire's coin fired in the window, and then by exactly 1 (E50: A 1, B 0).

## 4. Edge cases

Each case is a small planted input and its exact answer, as data in registers/EDGES_Y3_V3.tsv (the plant grammar of code/oracle_Y3_v3.py: times in seconds from the minute end m; D = 2026-08-21, m = 12:00 unless m:HH:MM; a fire item fire:<id>:<COIN>:<t>:<side>:<EXH|IGN>:<base|w30|w40>:<E|R>; the engine always holds a V2 filler row (COIL, coin ZZZ) at m + 369.5 + 739 k, seen and never a fire). The stream cases: Y3 reads the fire list itself.

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | an engine file of D changed after the expected list was taken | fire:f1:BBB:-10:up:EXH:base:E; file:E:D:changed | S01=REFUSED; S02=REFUSED; S03=REFUSED; S04=REFUSED; S05=REFUSED; S06=REFUSED; S07=REFUSED; S08=REFUSED; S09=REFUSED; S10=REFUSED; S11=REFUSED; S12=REFUSED; S13=REFUSED; S14=REFUSED; S15=REFUSED; S16=REFUSED; S17=REFUSED; S18=REFUSED; S19=REFUSED; S20=REFUSED; S21=REFUSED; S22=REFUSED; S23=REFUSED; S24=REFUSED; S25=REFUSED; S26=REFUSED |
| E2 | no engine file for D | fire:f1:BBB:-10:up:EXH:base:E; file:E:D:none | S01=EMPTY:NO_FILE; S08=EMPTY:NO_FILE; S12=EMPTY:NO_FILE; S20=EMPTY:NO_FILE; stamps S01:stale=false |
| E3 | no engine file for D-1 at 00:20 | m:00:20; file:E:D-1:none | S01=0; S06=EMPTY:NO_FILE; S12=0 |
| E4 | an engine file of 0 bytes | file:E:D:empty | S01=EMPTY:LIST_SILENT; S12=EMPTY:LIST_SILENT; stamps S01:stale=true |
| E5 | the list silent from -1,847.5 to +369.5 | nofill:E:-2000:300 | S01=EMPTY:LIST_SILENT; S05=EMPTY:LIST_SILENT; S12=EMPTY:LIST_SILENT; stamps S01:stale=true; S12:stale=true |
| E6 | seen at the normal gap exactly | nofill:E:-2000:-1; fire:f1:BBB:-739:up:EXH:base:E | S01=0; stamps S01:stale=false |
| E7 | silent just past the normal gap | nofill:E:-2000:-1; fire:f1:BBB:-740:up:EXH:base:E | S01=EMPTY:LIST_SILENT; stamps S01:stale=true |
| E8 | a bad row in the window | bad:b1:BBB:-10:nodir:E; fire:f1:CCC:-20:up:EXH:base:E | S01=1; flags S01=BAD_INPUT:BBB |
| E9 | a bad row with no time | bad:b1:BBB:0:notime:E; fire:f1:CCC:-20:up:EXH:base:E | S01=1; S12=1; flags S01=BAD_INPUT:BBB; S12=BAD_INPUT:BBB |
| E10 | a repeated row | fire:f1:BBB:-10:up:EXH:base:E; dup:f1 | S01=1; flags S01=DUPLICATE_ROW:BBB |
| E11 | the flag of an empty value | nofill:E:-2000:300; bad:b1:BBB:-30:nodir:E | S01=EMPTY:LIST_SILENT |
| E12 | midnight | m:00:00; fire:f1:BBB:-30:up:EXH:base:E; fire:f2:CCC:-300:up:EXH:base:E | S01=1; S04=2; S06=0; S07=1; S08=1; S12=1 |
| E13 | the start of the day | m:00:00; fire:f1:BBB:0:up:EXH:base:E; fire:f2:CCC:-1:up:EXH:base:E | S01=2; S06=1 |
| E14 | a full day | day:full; fire:f1:BBB:-10:up:EXH:base:E; fire:f2:CCC:-20:up:EXH:w30:E; fire:f3:DDD:-30:up:IGN:base:E | S12=rows=1440; S01=rows=2 |
| E15 | stamps | fire:f1:BBB:-40:up:EXH:base:E; fire:f2:BBB:-10:up:EXH:base:E | S01=2; S02=2; S03=0; stamps S01:known_at=-10,stale=false; S03:known_at=0 |
| E16 | the 60 s window | fire:f1:BBB:-60:up:EXH:base:E; fire:f2:CCC:-59.5:up:EXH:base:E; fire:f3:DDD:-0.5:up:EXH:base:E; fire:f4:EEE:0:up:EXH:base:E | S01=3; S02=3; S03=0 |
| E17 | the fire's own second | fire:f1:ETH:0:up:EXH:w30:E; fire:f2:BBB:0:up:EXH:base:E | S01=0; S08=1; S11=1 |
| E18 | sides | fire:f1:BBB:-10:up:EXH:base:E; fire:f2:CCC:-20:up:EXH:base:E; fire:f3:DDD:-30:down:EXH:base:E | S01=3; S02=2; S03=1 |
| E19 | sides, read for a down fire | fire:f1:BBB:-10:up:EXH:base:E; fire:f2:CCC:-20:up:EXH:base:E; fire:f3:DDD:-30:down:EXH:base:E | S02=1; S03=2 |
| E20 | other coins in 300 s | fire:f1:ETH:-100:up:EXH:base:E; fire:f2:BBB:-100:up:EXH:base:E; fire:f3:BBB:-200:up:EXH:base:E; fire:f4:CCC:-299:down:EXH:base:E; fire:f5:DDD:-300:up:EXH:base:E; fire:f6:EEE:-301:up:EXH:base:E | S04=3; S01=0 |
| E21 | fades of its side | fire:f1:ETH:-10:up:EXH:base:E; fire:f2:BBB:-100:up:EXH:base:E; fire:f3:BBB:-300:up:EXH:base:E; fire:f4:CCC:-301:up:EXH:base:E; fire:f5:DDD:-50:down:EXH:base:E; fire:f6:EEE:-20:up:IGN:base:E | S05=3 |
| E22 | fades, read for a down fire | fire:f1:ETH:-10:up:EXH:base:E; fire:f2:BBB:-100:up:EXH:base:E; fire:f3:BBB:-300:up:EXH:base:E; fire:f4:CCC:-301:up:EXH:base:E; fire:f5:DDD:-50:down:EXH:base:E; fire:f6:EEE:-20:up:IGN:base:E | S05=1 |
| E23 | earlier today | fire:f1:ETH:-3600:up:EXH:base:E; fire:f2:ETH:-1800:up:EXH:base:E; fire:f3:BBB:-100:up:EXH:base:E; fire:f4:ETH:-46800:up:EXH:base:E | S06=3; S07=3 |
| E24 | rank at a fire | fire:f1:BBB:5:up:EXH:base:E; fire:f2:CCC:12:up:EXH:base:E; fire:f3:DDD:12:up:EXH:base:E; fire:f4:ETH:30:up:EXH:w30:E; fire:f5:FFF:45:up:EXH:base:E | S08=4; S09=3; S10=25; S11=0 |
| E25 | a tie at one second | fire:f1:BBB:5:up:EXH:base:E; fire:f2:CCC:12:up:EXH:base:E; fire:f3:DDD:12:up:EXH:base:E; fire:f4:ETH:30:up:EXH:w30:E; fire:f5:FFF:45:up:EXH:base:E | S08=2; S09=1; S10=7; S11=0 |
| E26 | the leader | fire:f1:BBB:-1:up:EXH:base:E | S08=1; S09=0; S10=0; S11=1 |
| E27 | a fraction of a second | fire:f1:BBB:7.25:up:EXH:base:E | S10=13.25 |
| E28 | the minute's facts | fire:f1:AAA:-57:up:EXH:base:E; fire:f2:BBB:-57:up:EXH:base:E; fire:f3:CCC:-50:down:EXH:base:E; fire:f4:DDD:-15:up:EXH:base:E; fire:f5:EEE:-1:up:EXH:base:E; fire:f6:FFF:20:up:EXH:base:E | S12=5; S13=5; S14=56; S15=AAA_AND_BBB; S16=3; S20=4; S21=1 |
| E29 | the minute's edges | fire:f1:BBB:-60:up:EXH:base:E; fire:f2:CCC:0:up:EXH:base:E | S12=1; S14=0; S15=BBB; S16=0 |
| E30 | a minute with no fire | m:12:00 | S12=0; S13=0; S14=EMPTY:NO_FIRE; S15=EMPTY:NO_FIRE; S16=EMPTY:NO_FIRE; S20=0; S21=0; stamps S14:stale=false |
| E31 | one coin, three fires, both sides | fire:f1:AAA:-40:up:EXH:base:E; fire:f2:AAA:-40:up:EXH:w30:E; fire:f3:AAA:-20:down:EXH:w40:E | S12=3; S13=1; S14=20; S20=1; S21=1 |
| E32 | the roster | roster:BTC,ETH,SOL | S17=2 |
| E33 | no roster | roster:none | S17=EMPTY:NO_ROSTER; S18=EMPTY:NO_ROSTER; S19=EMPTY:NO_ROSTER |
| E34 | the 60 s share | roster:BTC,AAA,BBB,CCC,DDD,EEE,FFF,GGG,HHH,III,JJJ,KKK,LLL,MMM,NNN,OOO,PPP,QQQ,RRR,SSS,TTT; fire:f1:AAA:-117:up:EXH:base:E; fire:f2:BBB:-117:up:EXH:base:E; fire:f3:CCC:-110:up:EXH:base:E; fire:f4:DDD:-75:up:EXH:base:E; fire:f5:EEE:-61:up:EXH:base:E; fire:f6:FFF:-58:up:EXH:base:E; fire:f7:GGG:-57:up:EXH:base:E; fire:f8:BTC:-100:up:EXH:base:E | S18=0.3000 |
| E35 | the 300 s share | roster:BTC,AAA,BBB,CCC,DDD,EEE,FFF,GGG,HHH,III,JJJ,KKK,LLL,MMM,NNN,OOO,PPP,QQQ,RRR,SSS,TTT; fire:f1:AAA:-357:up:EXH:base:E; fire:f2:BBB:-357:up:EXH:base:E; fire:f3:CCC:-350:up:EXH:base:E; fire:f4:DDD:-315:up:EXH:base:E; fire:f5:EEE:-301:up:EXH:base:E; fire:f6:FFF:-298:up:EXH:base:E; fire:f7:GGG:-60:up:EXH:base:E; fire:f8:HHH:-57:up:EXH:base:E; fire:f9:BTC:-200:up:EXH:base:E | S19=0.3500; S18=EMPTY:NO_FIRE |
| E36 | the share's rounding | roster:BTC,AAA,BBB,CCC; fire:f1:AAA:-100:up:EXH:base:E; fire:f2:BBB:-90:up:EXH:base:E | S18=0.6667; S17=3 |
| E39 | an IGNITION row and a V2 row left out | fire:f1:BBB:-10:up:EXH:base:E; fire:f2:CCC:-20:up:IGN:base:E; fire:f3:DDD:-30:up:IGN:w30:E; v2:EEE:-15:WHALE | S01=1; S12=1; S13=1 |
| E40 | an EXHAUSTION row of each window | fire:f1:BBB:-10:up:EXH:base:E; fire:f2:BBB:-10:up:EXH:w30:E; fire:f3:CCC:-20:down:EXH:w40:E | S01=3; S12=3; S13=2; S20=1; S21=1 |
| E41 | the replay is never read | fire:f1:BBB:-10:up:EXH:base:R; fire:f2:CCC:-20:up:EXH:base:E; file:R:D:changed | S01=1; S12=1 |
| E42 | the 16 Sep morning: silent until 10:50:27 | m:10:50; nofill:E:-39000:26; fire:f1:BBB:27:up:EXH:base:E | S01=EMPTY:LIST_SILENT; S06=EMPTY:LIST_SILENT; S12=EMPTY:LIST_SILENT; stamps S01:stale=true; beside S12:V-FIRE=EMPTY:LIST_SILENT |
| E43 | the fire's minute so far | fire:f1:BBB:-30:up:EXH:base:E; fire:f2:CCC:10:up:EXH:base:E; fire:f3:DDD:30:up:EXH:base:E | S12=1; S15=BBB; S20=1; beside S12:V-FIRE=2; S15:V-FIRE=CCC; S20:V-FIRE=2 |
| E44 | two calls agree at a minute end | fire:f1:BBB:-30:up:EXH:base:E; fire:f2:CCC:0:up:EXH:base:E | S12=1; beside S12:V-FIRE=1 |
| E45 | a midnight minute with D-1 missing | m:00:00; file:E:D-1:none | S12=EMPTY:NO_FILE; S01=EMPTY:NO_FILE |
| E46 | REFIRE's two windows | fire:f1:ETH:-3601:up:EXH:base:E; fire:f2:ETH:-3600:up:EXH:base:E; fire:f3:ETH:-3599.5:down:EXH:w30:E; fire:f4:ETH:-2701:up:EXH:base:E; fire:f5:ETH:-2700:up:EXH:w40:E; fire:f6:ETH:-100:down:EXH:base:E; fire:f7:BBB:-50:up:EXH:base:E; fire:f8:ETH:0:up:EXH:base:E | S22=5; S23=2; stamps S22:known_at=-100,stale=false; beside S22:V-PRESENT=6; S23:V-PRESENT=3 |
| E47 | REFIRE, PACE and CROWD across 00:00 | m:00:30; fire:f1:ETH:-3000:up:EXH:base:E; fire:f2:ETH:-2000:up:EXH:base:E; fire:f3:ETH:-1000:up:EXH:w30:E | S22=3; S23=2; S24=1; S25=1; S26=3; stamps S22:known_at=-1000 |
| E48 | D-1 missing at 00:45: the long windows need it, the 30 min ones do not | m:00:45; file:E:D-1:none; fire:f1:BBB:-600:up:EXH:base:E | S22=EMPTY:NO_FILE; S23=EMPTY:NO_FILE; S24=1; S25=1; S26=EMPTY:NO_FILE; stamps S22:stale=false |
| E49 | CROWD's window and coins | fire:f1:ETH:-100:up:EXH:base:E; fire:f2:BBB:-1800:down:EXH:base:E; fire:f3:CCC:-1799:up:EXH:w30:E; fire:f4:DDD:-1801:up:EXH:base:E; fire:f5:BBB:-50:up:EXH:base:E; fire:f6:EEE:0:up:EXH:base:E; fire:f7:ETH:0:up:EXH:base:E | S24=3; S25=4; stamps S24:known_at=-50; beside S24:V-PRESENT=4; S25:V-PRESENT=6 |
| E50 | CROWD of the fire's own coin alone (OPEN-11 A) | fire:f1:ETH:-100:up:EXH:base:E; fire:f2:ETH:0:up:EXH:base:E | S24=1; S22=1 |
| E51 | PACE's two windows | fire:f1:AAA:-3601:up:EXH:base:E; fire:f2:BBB:-3600:up:EXH:base:E; fire:f3:CCC:-1801:down:EXH:base:E; fire:f4:DDD:-1800:up:EXH:w30:E; fire:f5:DDD:-1800:up:EXH:w40:E; fire:f6:EEE:-1799.5:up:EXH:base:E; fire:f7:FFF:-200:up:IGN:base:E; v2:GGG:-300:WHALE; fire:f8:HHH:-0.5:up:EXH:base:E; fire:f9:ETH:0:up:EXH:base:E; fire:f10:BBB:0:down:EXH:base:E | S25=4; S26=6; stamps S25:known_at=-0.5; beside S25:V-PRESENT=6; S26:V-PRESENT=8 |
| E52 | two fires at one coin and second (base and W40): two rows, told apart by the fid | fire:f1:ETH:-100:up:EXH:base:E; fire:f2:ETH:-20:up:EXH:base:E; fire:f3:ETH:-20:up:EXH:w40:E | S22=3; S25=3; S11=rows=3 |
| E53 | the read at a pair (a non-whole second) | fire:f1:ETH:-100:up:EXH:base:E; fire:f2:ETH:20.5:up:EXH:base:E; fire:f3:ETH:20.5:up:EXH:w40:E | S22=1; S25=1; S08=1; stamps S22:known_at=-100; beside S22:V-PRESENT=3; S25:V-PRESENT=3 |
| E54 | the list silent: the fire rows empty, their fid kept | nofill:E:-2000:300; fire:f1:BBB:-10:up:EXH:base:E | S22=EMPTY:LIST_SILENT; S25=EMPTY:LIST_SILENT; S01=EMPTY:LIST_SILENT; stamps S22:stale=true |
| E55 | a D-1 file of 0 bytes at 00:45 | m:00:45; file:E:D-1:empty; fire:f1:BBB:-600:up:EXH:base:E | S26=EMPTY:LIST_SILENT; S23=EMPTY:LIST_SILENT; S25=1; stamps S26:stale=true |
| E56 | a fire alone: every count 0 | fire:f1:ETH:0:up:EXH:base:E | S22=0; S23=0; S24=0; S25=0; S26=0; stamps S22:known_at=0; beside S22:V-PRESENT=1; S24:V-PRESENT=1; S26:V-PRESENT=1 |
| E57 | a bad row inside the 60 and 45 min windows, outside the 30 min ones | bad:b1:BBB:-2000:nodir:E; fire:f1:CCC:-20:up:EXH:base:E | S22=0; S23=0; S24=1; S25=1; S26=1; flags S22=BAD_INPUT:BBB; S23=BAD_INPUT:BBB; S26=BAD_INPUT:BBB |
| E58 | a repeated row in the windows | fire:f1:ETH:-100:up:EXH:base:E; dup:f1 | S22=1; S25=1; flags S22=DUPLICATE_ROW:ETH; S25=DUPLICATE_ROW:ETH |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as files (code/plant_Y_v4.py: the engine layer2_fires files with bad rows, the replay files, the roster) and run through prod_Y3_v3.py: a minute setting through day() at m, a fire setting through at() for the case coin and side (code/prove_Y3_v3.py) | every setting the case is about gives its exact answer, flags, stated stamps and stated variants |
| T2 Two readings | each case through the independent reading code/oracle_Y3_v3.py: edges_check_v14.py --card | it equals the hand answer |
| T3 Real day | 17 Sep (20260917): every setting at every engine CUSUM EXHAUSTION fire of the day and every minute end, against oracle_Y3_v3.real() run on the raw layer2_fires files (a runner job) | every value equal, every difference explained |
| T4 Stamps and empties | every value of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | the day built twice | the same hash |
| T6 Levels | from T3 | the scale written (part 1) |

**Edition 7's tests** (the table above, on the new files): T1 through code/prod_Y3_v4.py with code/prove_Y3_v4.py (56 cases of registers/EDGES_Y3_V5.tsv; the variants V-FIRE and V-PRESENT); and on every case read at m, THE FIRE ID FORM (rule 24): every fire setting of day() and its V-PRESENT rows hold one row per fire of D, each with exactly one word fid=<fid> in its flags equal to its key, the fids those of the plant's engine EXHAUSTION fires of D (the planter's form <COIN>_<int t>[_w30|_w40]), an empty row too; T2 edges_check_v14.py --producer Y3 --tag Y3 --card ../registers/CARD_Y3_V8.md --selftest against code/oracle_Y3_v4.py; the breaks of edition 5 and SAMECOIN (rule 20: every coin counted), CROWDOTHER (rule 21: the fire's own coin left out, OPEN-11 B), PRESENT (rules 3, 20 to 22: the fires at e counted in the value), FIDEMPTY (rule 24: no fid on an empty row) and FIDDROP (rule 24: no fid at all); T3 on 20260917 and 20260720 (a runner job): every setting (16 fire settings at every fire, 10 minute settings at every minute end) and the 5 V-PRESENT rows at every fire against oracle_Y3_v4.real() on the raw layer2_fires files, the flags compared without the fid, and the fids of each fire setting equal to the fids of the raw file's CUSUM EXHAUSTION rows of D (115 on 20 Jul, 213 on 17 Sep: ruling 1's counts); T4 and T5 as edition 5.

**Results of edition 4 (prod_Y3_v2, 23 settings; the JUDGE lane FL, 5 Oct 2026; edition 4 = edition 3 (8e240277015274e8) with these lines, nothing else changed):**
- T2: edges_check_v14.py --producer Y3 --tag Y3 --card ../registers/CARD_Y3_V3.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES Y3: 45 cases, 23 settings: PASS (0.9 s), against oracle_Y3_v2.py 6d96f134b37cb02c and EDGES_Y3_V2.tsv 4e67fe361153e3fb.
- T1: prove_Y3_v2.py --root plants_Y3_r4 --workers 3 (r1 to r3 existed): 45 cases planted (5.6 s, plant_Y_v4.py d715849629dc40cb) and run through prod_Y3_v2 82787e0d8a5d16d7: PASS (8.9 s).
- Breaks (prove_Y3_v2.py --break, every case, one process: the break is in the module that runs): MODE (rule 1, the IGNITION rows counted) 4 failures; REPLAY (rule 17, the replay read as the list) 125; GAP (rule 13, G + 1 s) 2; EDGE (rule 3, (e - W, e]) 17: each caught.
- T3 (runner job 5109, lane Q_V2, 9 s): 20260917, 17,169 values (213 engine CUSUM EXHAUSTION fires x 13 fire settings, 1,440 minute ends x 10) against oracle_Y3_v2.real() on the raw layer2_fires files of 16 and 17 Sep: ALL EQUAL, no difference to explain; 213 fires = the spec's F1 count for 17 Sep.
- T4: 17,169 values stamped, 6,495 empty with a reason and no value, 0 ages at entry not 0; the stamper refused 2 of 2 planted faults: PASS.
- T5: day(20260917) twice: 1cc2c9c8efd89f9e and 1cc2c9c8efd89f9e: SAME; one day() run 8.17 s on the Mac with the packs built, 0.07 s with them built (17,169 rows, 23 names).


**Results of edition 5 (prod_Y3_v3 54eabd0b7ae2d4eb, 21 settings; P2A, the JUDGE lane, 5 Oct 2026; CARD_Y3_V6 = CARD_Y3_V5 09fe555609cb0402 with these lines, nothing else changed):**
- T2: edges_check_v14.py --producer Y3 --tag Y3 --card ../registers/CARD_Y3_V5.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES Y3: 43 cases, 21 settings: PASS (0.6 s), against oracle_Y3_v3.py b178f7d78bab5b43, EDGES_Y3_V3.tsv 795553aba77df141 and SETTINGS_Y3_V2.tsv 2a82f4c1b496f6c1.
- T1: prove_Y3_v3.py (89f8a55616ecaac7) --root plants_Y3_r5 --workers 3 (r1 to r4 existed): 43 cases planted (1.4 s, plant_Y_v4.py d715849629dc40cb) and run through prod_Y3_v3 54eabd0b7ae2d4eb: PASS (2.2 s).
- Breaks (prove_Y3_v3.py --break, every case, one process: the break compiled into the module that runs; plants_Y3_r5_b_<name>): MODE (rule 1, the IGNITION rows counted) 4 failures; REPLAY (rule 17, the replay read as the list) 119; GAP (rule 13, G + 1 s) 2; EDGE (rule 3, (e - W, e]) 17; HALF (rule 11, the share rounded down) 1; DUP (rule 15, a repeated row counted each time) 1: each caught. TYPES (rule 1's type line: the engine's COIL and WHALE rows taken as CUSUM types): NOT CAUGHT (0 failures), explained: rule 1 is written in two lines, the type line and the mode line, and every V2 row of the spec has mode V2, so the mode line alone keeps the V2 rows out; only an engine row of a V2 type with mode EXHAUSTION would separate the two lines, a row the spec does not have and the plant grammar cannot write (edition 4 ran MODE, REPLAY, GAP and EDGE only).
- T3 (runner job 5962, Q_JUDGE, 09:13:50Z to 09:13:52Z, rc 0, log ${DATA_DRIVE}/judge_scratch/work_P2A/JOB5962.log, after the sha16 checks of prove_Y3_v3, prod_Y3_v3, oracle_Y3_v3, SETTINGS_Y3_V2, plant_Y_v4, the reader, the stamper and paths_v1): 20260917: 16,743 values (213 engine CUSUM EXHAUSTION fires x 11 fire settings, 1,440 minute ends x 10) against oracle_Y3_v3.real() on the raw layer2_fires files of 16 and 17 Sep: ALL EQUAL. 20260720: 15,665 values (115 fires x 11, 1,440 x 10) on the raw files of 19 and 20 Jul (layer2_fires_20260719.jsonl.gz 2342b70c2713fcc3, layer2_fires_20260720.jsonl.gz abfdd86a29329b7d): ALL EQUAL. No difference to explain; 213 and 115 are the counts of the owner's ruling 1.
- T4: 20260917 16,743 values stamped, 6,495 empty with a reason and no value; 20260720 15,665 stamped, 6,905 empty; 0 ages at entry not 0; the stamper refused 2 of 2 planted faults on each day: PASS.
- T5: day(20260917) twice: 80416d831408085a and 80416d831408085a: SAME (0.94 s and 0.04 s); day(20260720) twice: 5438201898dcd1c5 and 5438201898dcd1c5: SAME (0.44 s and 0.04 s).
- T6: not run in this edition.

**Results of edition 7 (prod_Y3_v4 452c4814f13533da, 26 settings; WIN, the JUDGE lane, 5 Oct 2026; CARD_Y3_V9 = CARD_Y3_V8 bcf555d48d2b804f with these lines, nothing else changed):**
- T2: edges_check_v14.py --producer Y3 --tag Y3 --card ../registers/CARD_Y3_V8.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES Y3: 56 cases, 26 settings: PASS (1.2 s), against oracle_Y3_v4.py da815f1c561b1fbd, EDGES_Y3_V5.tsv 04499bcd06396bf1 and SETTINGS_Y3_V3.tsv 1c72cc165c646adb (the draft oracle checked first in a scratch copy, work_WIN/scr1). EDGES_Y3_V4 (f7fb669ba35f7383) and CARD_Y3_V7 (81fbf926e517cb38) lacked E1's five REFUSED answers (EG2): fixed in V5 and V8.
- T1: prove_Y3_v4.py (7337f917fab3afa5) --root plants_Y3_r6 --workers 2 (r1 to r5 existed): 56 cases planted (7.6 s, plant_Y_v4.py d715849629dc40cb) and run through prod_Y3_v4: PASS (13.0 s), the fire id check on every case read at m included (one row per fire of D, keyed by its fid, one flag fid=<key>, an empty row too).
- Breaks (prove_Y3_v4.py --break, every case, one process: the break compiled into the module that runs; plants_Y3_r6_b_<name>, FIDEMPTY and FIDDROP in plants_Y3_r6_bFIDEMPTY2 and plants_Y3_r6_bFIDDROP2, the first roots' output cut by the shell): SAMECOIN (rule 20) 7 failures; CROWDOTHER (rule 21, OPEN-11 B) 5; PRESENT (rules 3, 20 to 22) 28; FIDEMPTY (rule 24) 83; FIDDROP (rule 24) 2,331; EDGE 38; GAP 2; HALF 1; DUP 45; MODE 113; REPLAY 937: each caught. TYPES: NOT CAUGHT (0), as in edition 5: rule 1's type line and mode line; every V2 row has mode V2, so the mode line alone keeps them out.
- T3 (runner job 6518, Q_JUDGE, 13:17:38Z to 13:17:47Z, rc 0, log ${DATA_DRIVE}/judge_scratch/work_WIN/JOB6518.log, after the sha16 checks of prove_Y3_v4, prod_Y3_v4, oracle_Y3_v4, SETTINGS_Y3_V3, plant_Y_v4, the reader, the stamper and paths_v1): 20260917: 18,873 values (213 fires x (16 fire settings + 5 V-PRESENT), 1,440 minute ends x 10) against oracle_Y3_v4.real() on the raw layer2_fires files of 16 and 17 Sep: ALL EQUAL; FID: 4,473 fire rows, each keyed by its fid with one flag fid=<key>, the keys of every fire setting the 213 fids of the raw file: PASS. 20260720: 16,815 values (115 fires) on layer2_fires_20260719.jsonl.gz 2342b70c2713fcc3 and layer2_fires_20260720.jsonl.gz abfdd86a29329b7d: ALL EQUAL; FID: 2,415 fire rows, 115 fids: PASS. No difference to explain.
- T4: 20260917 18,873 values stamped, 6,495 empty with a reason and no value; 20260720 16,815 stamped, 6,905 empty; 0 ages at entry not 0; the stamper refused 2 of 2 planted faults on each day: PASS.
- T5: day(20260917) twice: f80e73cad5c59eeb and f80e73cad5c59eeb: SAME (2.82 s and 0.24 s); day(20260720) twice: ff9d80fe15e38a0c and ff9d80fe15e38a0c: SAME (2.19 s and 0.24 s).
- Built: l0b 20260917 by job 6554 (13:19:44Z, 13 s): 18,873 rows, 31 names, file 2f0f946d29590d0c, verdict EQUAL; l0b 20260720 by job 6555 (13:20:02Z, 4 s): 16,815 rows, 31 names, file 9aa3c84a880c705a, verdict EQUAL (driver work_WIN/drive_l0b_Y3_v4.py 608ab407a6315aed; the prod_Y3_v3 files moved to _superseded as Y3.tsv.gz.prod_Y3_v3_<file sha16>).
- T6: not run in this edition.
