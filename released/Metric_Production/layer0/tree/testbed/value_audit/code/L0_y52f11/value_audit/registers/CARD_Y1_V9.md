# Y1 fire_outcome: the card (edition 9, DRAFT: no rule changed)

**Edition 9 (DRAFT; A1E for the JUDGE, 7 Oct 2026, PAPER F258; SPEED spE, FOR A1E 11:41:44Z; nothing installed)** = edition 8 (CARD_Y1_V8.md 2a6424413715863b, below unchanged) for code edition 5 (prod_Y1_v5.py 064a00f34a9677cb = prod_Y1_v4.py cefddf0d25996312 with ONE change, of memory only: a coin's book reads its three days (D-1, D, D+1) one at a time and lets each day's pack go once its good stamps and mids are taken, and frees the day parts before the sort; edition 4 held the three full packs of the coin until the end). No rule, setting, case, value, row or manifest changed. Measured (PREP_Y1V2_D, rows_Y1_v3 on 21 Jul and 20 Jul, jobs 8912 and 8937): max RSS 12,518 MB to 9,163 MB (21 Jul) and 11,729 MB to 9,749 MB (20 Jul); the pickles of Y1's day() byte for byte the same (21 Jul Y1.pkl 8b44d2770a101bf3 and FIRES.pkl 1dd8db8304983707, 20 Jul ba99dd45ea032ef4 and b76337bc0e72e7c0, = the 20 Jul r5, r6 and 21 Jul r7 builds'). The 8 GB target is not reached: one day of BTC's book_ticker pack is about 1.1 GB of arrays read whole by the reader, its sha16 check copies them; reading only the fires' windows is a reader change, not made here.


**Edition 8 (WIN, 5 Oct 2026)** = edition 7 (CARD_Y1_V7.md 1b1eb685c1b88182) with the results of edition 7's tests at the end of part 5; no rule, setting, case or answer changed.

**Edition 7 (WIN, the JUDGE lane, 5 Oct 2026)** = edition 6 (CARD_Y1_V6.md 3bca6ef27ae08c05) on THE FIRE ID FORM (the JUDGE, 5 Oct 2026, for every package: a row that belongs to a fire carries the fire's id in its flags column as 'fid=<fid>', joined to any flag already there by the l0b form's comma; a reader keys a fire row by (name, coin, as_of, fid)). New: rule 26 (part 3), case E60 (part 4), the edition 7 tests (part 5); no setting, other rule, case or answer changed. The -1.5 touch the WORDS family DAY needs (DEFINITIONS_OWED row 1, K) is S26 since edition 5 (rule 24), built on 17 Sep and 20 Jul by prod_Y1_v3; Y2 S10 reads it (CARD_Y2_V6). The 3 pairs of 20 Jul (two engine triggers of two windows at one coin and second: LINK, UNI, WLD) were two identical rows in Y1's l0b file; rule 26 tells them apart. Producer code/prod_Y1_v4.py, reading code/oracle_Y1_v5.py (unchanged: the values do not change), prover code/prove_Y1_v8.py, cases registers/EDGES_Y1_V5.tsv (54 cases), settings registers/SETTINGS_Y1_V2.tsv (unchanged, 28), planter code/plant_Y_v4.py (unchanged). The results of edition 7's tests are written by the test step into the next edition (CARD_Y1_V8).

**Edition 6 (P2A, 5 Oct 2026)** = edition 5 (CARD_Y1_V5.md 6dae77fdbf0d759e) with the test results of edition 5 written at the end of part 5; no rule, setting, case, answer or OPEN changed.

**Edition 5 (P2A, the JUDGE lane, 5 Oct 2026)** = edition 4 (CARD_Y1_V4.md, 2a9c332975d11a5b) on the owner's ruling 5 of 5 Oct 2026 08:50Z (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52): of the 17 metrics of edition 4's S24 (rows 9 to 25), OUTCOMES.ref_exit_minute is kept with its recommended definition (row 17, K): S24 is now the UTC minute of the day of the card's resolved_t, positions only, empty NO_CARD on an engine trigger (rule 16); the other 16 are dropped (D: they leave the producer). Y2 keeps six numbers that read Y1 (rows 1 and 26 to 30, K: "needs Y1 edition 2 to add that touch", "to output m_240", "the mirrored path"): four settings are new, S25 the move at 240 minutes (rule 23), S26 the -1.5 touch and S28 the +1.5 reach, the ride stopped at -1.5 (rule 24), and S27 the ride's best move, the largest minus move (rule 25). Changed: the settings table (S24 to S28), part 2 (as_of, empty reasons, the written zero), part 3 (rules 7, 16, 18, 21; 23 to 25 new; OPEN-1 closed), part 4 (E1 to E4, E16, E21, E22, E27, E35; E45, E46, E49 to E59 new: 53 cases), part 5. Producer code/prod_Y1_v3.py, reading code/oracle_Y1_v5.py, prover code/prove_Y1_v6.py, cases registers/EDGES_Y1_V4.tsv, settings registers/SETTINGS_Y1_V2.tsv (28), planter code/plant_Y_v4.py (unchanged). The results in part 5 are edition 4's (on prod_Y1_v2); edition 5's are written by the test step into the next edition.

**Edition 4 (the JUDGE lane FL, 5 Oct 2026)** = edition 3 (CARD_Y1_V3.md 874eb71178966258) with the test results written into part 5 (the step 3 skill) and the prover's edition 5, code/prove_Y1_v5.py: its T1, BREAK and T3 lines name the module that runs and its sha16 (prod_Y1_v2 3f786fafa094e138); the prover's edition 4 (prove_Y1_v4.py 937fef61a59eb5a0) printed prod_Y1_v1 in its T1 and BREAK lines by mistake while it ran prod_Y1_v2 (its runner job 5123 checked the sha16 of prod_Y1_v2 before the run). No rule, case, answer or OPEN changed. Status: defined, built and tested (steps 1 to 3) on the owner's fire list.

**Edition 3 (the JUDGE lane FL, 5 Oct 2026)** = edition 2 on the owner's fire-list ruling (5 Oct 2026, 04:40 UTC, above any brief or card): the fires are the ENGINE'S RECORDED CUSUM EXHAUSTION TRIGGERS: the rows of VA/db/data_storage/layer2_fires_<D>.jsonl of mode EXHAUSTION and trigger_type CUSUM, CUSUM_W30 or CUSUM_W40, neither bad nor repeated, every window kept and tagged by its fid (213 on 17 Sep, spec F1, F8), keyed E:<fid>; the replay is a separate run later and is never read (edition 2's R:<fid> fires are gone); the positions (the engine's booked cards, P:<pid>) sit beside, switched off ('<setting>.positions_off', rule 22), and the cases on P:<COIN> read them there. Changed: part 1 (Thin), part 2 (inputs, outputs), part 3 (rules 1, 2, 14, 20; rule 22 new), part 4 (E4, E24, E25, E27 on the engine; E42 to E44 new), part 5. Producer code/prod_Y1_v2.py, reading code/oracle_Y1_v4.py, cases registers/EDGES_Y1_V3.tsv, planter code/plant_Y_v4.py, settings registers/SETTINGS_Y1_V1.tsv (unchanged). A silent list (16 Sep, no engine row before 10:50:27, spec F6) gives no fire and so no row: Y1 reads the book after each fire and never reads the list's silence.

Edition 2 = edition 1 (CARD_Y1_V1.md d171324042cffc81) + case E41: a card whose resolved_t is not t + hold_s (the ledger rounds each apart, spec Q-C1: 575 of the 646 cards of 17 Sep differ, by up to 0.5 s), so S16 to S21 are known at resolved_t (rule 18), never at t + hold_s; the planter edition 3 (plant_Y_v3.py) writes it. No rule changed.

Producer Y1: 24 metrics in 28 settings (edition 5; edition 4 had 40 metrics in 24 settings). Streams: the fire list (prod_reader_fire_list_v1.py bd163d9fe632c1b3, spec SOURCE_SPEC_fire_list_V2.md) and the top of the book after the fire, book_ticker (prod_reader_book_ticker_v2.py 188dc357dba91bd1, spec SOURCE_SPEC_book_ticker_V2.md), quotes beside (prod_reader_quotes_v2.py). Status: defined; build and test next. Rulings applied (the JUDGE, 4 Oct 2026; the owner rules in the morning): Y1 on both lists, each fire tagged with its list (spec OPEN-1 A); a position's moment is its card's own t (OPEN-2 A); book_ticker is the top of the book for Y1, quotes beside, switched off (the night log, 22:00). Edition 4's S24 held 17 metrics no record defined (always empty NOT_DEFINED); edition 5: OUTCOMES.ref_exit_minute kept as S24 (rule 16), the other 16 dropped, and S25 to S28 new, the inputs of Y2's six kept numbers (rules 23 to 25), by the owner's ruling 5. No measured number is written here: the scale is T6's.

## 1. Purpose and meaning

**What it is.** What the market did after a fire, in our side's favor: the move of the mid price of the fire's coin from the fire's moment, minute by minute for 240 minutes, read as gradings (in profit at 30, 60, 120 and 240 minutes, the peak, the worst move, the drawdown after the peak, the share of minutes in profit, the first minute in profit, four thresholds: +0.2, +0.6, -1 and -3 percent), the entry price and minute, and for a position the engine's own exit (its card: net, peak, worst move, hold, reason). A fire is a position of the record (a card of the SL3_2h family, collapsed by the record's identity rule) or a replayed EXHAUSTION trigger; each fire's row is tagged P or R.

**What it is used for.** The truth a fire is graded by: did fading (or riding) it pay, how fast, how far against us first. It is the future of the fire: never a reading at the fire. Y2 track_record reads it back, only what was known by a later fire.

**How to read it.**
- A move is in percent of the entry mid, our side's way: + is for us, - against us; a LONG gains when the mid rises, a SHORT when it falls. Gross: no fee, no spread (OPEN-2).
- 0 for a flag = it did not happen while the top was known; empty = the top was not known at a minute the value reads (NO_TOP, the feed silent over 30 s), a file is missing (NO_FILE), the fire has no card (NO_CARD: a replayed trigger has no engine exit), or the event never came (NOT_REACHED). Never read empty as 0.
- Every value is known only when its horizon has passed: as_of and known_at are the end of the minutes it reads (the fire's t + its horizon), never the fire's t.
- Thin: the engine's CUSUM EXHAUSTION triggers exist on the engine's days (from 4 Jul 2026, 5 Jul missing): 155 to 301 a day on the 6 days measured (spec F1), on 18 to 32 coins (F7), never BTC; the positions (beside) 64 to 123 a day.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)






**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The scale and the limits.** Filled by the test run (T6).

**The settings.** Every setting is per fire (scope fire: one fire of one list, its coin and our side, at its moment t0). Blanks: the horizon (30, 60, 120 or 240 minutes after t0, from the metrics' names), the threshold (+0.2, +0.6, -1, -3 percent, from the names), what is given, and for the exit, the rule (the engine's own exit of a position's card; the exit rule of a replayed trigger is not ruled: S24).

| Setting | Given | Horizon | Metrics |
|---|---|---|---|
| S01 | 1 when the move at t0 + 30 min is above 0, else 0 | 30 min | FIRE_GRADINGS.in_profit_30 |
| S02 | the same at t0 + 60 min | 60 min | FIRE_GRADINGS.in_profit_60 |
| S03 | the same at t0 + 120 min | 120 min | FIRE_GRADINGS.in_profit_120 |
| S04 | the same at t0 + 240 min | 240 min | FIRE_GRADINGS.in_profit_240 |
| S05 | the largest move of the 240 minutes | 240 min | FIRE_GRADINGS.peak_240 |
| S06 | the worst move against us of the 120 minutes, as a size (0 when never against) | 120 min | FIRE_GRADINGS.mae_120_pp |
| S07 | the drop from the peak of the 120 minutes to the lowest move after it | 120 min | FIRE_GRADINGS.drawdown_after_peak_120 |
| S08 | the share of the 120 minutes whose move is above 0, 4 decimals | 120 min | FIRE_GRADINGS.share_minutes_in_profit_120 |
| S09 | the minutes of the 120 with a known top | 120 min | FIRE_GRADINGS.n_fin120 |
| S10 | the first minute whose move is above 0 | 240 min | FIRE_GRADINGS.minutes_to_first_profit |
| S11 | 1 when the move reaches +0.2 | 240 min | FIRE_GRADINGS.moved_for_us_02 |
| S12 | 1 when the move reaches +0.6 | 240 min | FIRE_GRADINGS.reached_06 |
| S13 | 1 when the move never goes below -1 | 240 min | FIRE_GRADINGS.never_below_1 |
| S14 | 1 when the move touches -3 | 240 min | FIRE_GRADINGS.stop_touched_3pct |
| S15 | the UTC minute of the day of t0, 0 to 1,439 | | FIRE_GRADINGS.entry_min |
| S16 | the card's net_pct (the engine's exit, net of its fee) | the card | FIRE_GRADINGS.ref_net_pp |
| S17 | 1 when the card's outcome is TRAIL_EXIT, else 0 | the card | FIRE_GRADINGS.ref_is_trail |
| S18 | the card's hold_s in minutes, 2 decimals | the card | FIRE_GRADINGS.ref_hold_min |
| S19 | the card's outcome word | the card | OUTCOMES.ref_exit_reason |
| S20 | the card's mae_pct | the card | OUTCOMES.ref_mae_pp |
| S21 | the card's peak_pct | the card | OUTCOMES.ref_peak_pp |
| S22 | the entry mid p0, exact | | OUTCOMES.ref_tick_entry_px |
| S23 | the stamp of the book row that gives p0, in seconds after 00:00 UTC of t0's day | | OUTCOMES.ref_tick_entry_t |
| S24 | the UTC minute of the day of the card's resolved_t, 0 to 1,439 (positions only; NO_CARD on an engine trigger) | the card | OUTCOMES.ref_exit_minute |
| S25 | the move at t0 + 240 min, m_240, 4 decimals | 240 min | none: Y2 S11, S12, S14 read it |
| S26 | 1 when the move touches -1.5 (the fade stopped at -1.5) | 240 min | none: Y2 S10 reads it |
| S27 | the largest minus move of the 240 minutes (the ride's best move), 4 decimals | 240 min | none: Y2 S13 reads it |
| S28 | 1 when the move reaches +1.5 (the ride stopped at -1.5) | 240 min | none: Y2 S15 reads it |

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| the positions | FOR/struct1_20260902/work/rows_<day>.jsonl, through pack('positions', D) (the cards of fd D from rows_D and rows_D+1) | D |
| the engine's triggers | VA/db/data_storage/layer2_fires_<D>.jsonl, else .jsonl.gz, through pack('engine', D) | D |
| the top of the book | book_ticker_<SYMBOL>_<day>.csv.gz of the fire's coin (Tardis, binance-futures), through BookTickerReader(coin, symbol).pack(day); quotes_<SYMBOL>_<day>.csv.gz beside | D-1 (the entry top of a fire in the first 30 s), D, D+1 (the 240 minutes after a late fire) |
| roster | knowledge/roster/ROSTER_<monday>.csv: the coin's Binance symbol (1000PEPE for PEPE) | the week of D |

**Outputs**, per setting: one value per fire of D (every engine CUSUM EXHAUSTION trigger of D, rule 1), keyed E:<the trigger's fid>; beside, switched off, the positions of D (P:<pid>, '<setting>.positions_off', rule 22); and the value for a fire the caller names at a moment e (at(), rule 21).

With every value, the 8 stamps:

| Stamp | Content |
|---|---|
| producer | Y1, its readers and stamper, each with sha16 |
| source | every file read, each with sha16 |
| as_of | the end of what the value reads: t0 + its horizon (S01 to S14, S25 to S28), t0 (S15, S22, S23), the card's resolved_t (S16 to S21, S24) |
| known_at | as_of: an outcome is known when its last minute has passed (a card when it was written) |
| age_at_entry | none: an outcome is never read at its own fire |
| max_staleness | 30 s: the book's normal gap |
| stale | true when the value is empty because the top was not known (NO_TOP) |
| empty_reason | none, or the reason |

Beside, switched off: V-QUOTES (named <setting>.quotes_off): every setting with the quotes stream as the top of the book.

Empty reasons: NO_FILE, NO_TOP, NO_CARD, NOT_REACHED. A rounded move is written with its 4 decimals; one that rounds to 0 is 0.0000, never -0.0000 (edition 5).
Flags: none (a bad book row is never a top; a bad or repeated list row is never a fire).
A changed file: REFUSED, nothing written (A1 rule 15).

## 3. Where the information comes from, and how it is processed

**Source.** The fire list (SOURCE_SPEC_fire_list_V2.md): the positions, cards of the SL3_2h family copied from the engine's ledger (Q-C1, Q-C2), collapsed to (coin, int second of t, trade_dir), the SL3_2h card representing (Q-C3); a card is written when its position resolves (resolved_t); its net_pct = gross less 0.1, peak_pct, mae_pct (percent, 3 decimals), hold_s (whole seconds), outcome (TRAIL_EXIT, LOSS_STOP ...). The replayed triggers: FIRES_<D>.tsv, mode EXHAUSTION or IGNITION, dir the trigger's side (Q-R1); a fade trades against its trigger (Q-L1). The top of the book (SOURCE_SPEC_book_ticker_V2.md): one row a change of Binance's best bid or ask (Q-B1), timestamp = the event time E (Q-N1); the top at a moment is the last good row stamped at or before it; a silence over 30 s is a feed hole, never a quiet market (F7, O2). Quotes (SOURCE_SPEC_quotes_V2.md): the same columns, the top Tardis rebuilds from the depth stream.

The files are read only through prod_reader_fire_list_v1.py, prod_reader_book_ticker_v2.py and prod_reader_quotes_v2.py; the roster as A1 (rule 14).

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The fires: every row of the engine list of D of trigger_type CUSUM, CUSUM_W30 or CUSUM_W40 and mode EXHAUSTION, neither bad nor repeated (E:<fid>; the window tagged by the fid). An IGNITION row, a V2 row and every replay row are no fire. [the owner, 5 Oct 2026, 04:40 UTC]
2. A fire's moment t0: the trigger's t. Our side s: the opposite of the trigger's dir (the fade, Q-L1). LONG = +1, SHORT = -1. A position (beside, rule 22): its representing card's t and trade_dir. [the owner's ruling; spec Q-L1, OPEN-2 A]
3. The coin's symbol: its binance_symbol in the week's roster, else <coin>USDT. [A1 rule 14; OPEN-6]
4. The top at a moment u: the last good row of the coin's book_ticker, in file order, among the rows stamped at or before u; its mid = (bid_price + ask_price) / 2, exact. The top is known at u when that row is stamped at or after u - 30 s. [spec O2, O5; OPEN-3]
5. The entry: p0 = the mid of the top at t0. When it is not known, every setting that reads the top is empty NO_TOP.
6. The samples: u_k = t0 + k minutes, k = 1 to 240; the move m_k = s x (mid(u_k) - p0) / p0 x 100, exact; a sample whose top is not known has no move. [OPEN-2]
7. A setting reads the samples k = 1 to its horizon H (S01 to S04 and S25 only k = H); it is empty NO_TOP, stale, when a sample it reads has no move. S09 counts the known samples instead. [A1 rule 9 with the owner's B; OPEN-5]
8. S01 to S04: 1 when m_H > 0, else 0.
9. S05: the largest m_k, k = 1 to 240. S06: the largest of 0 and -m_k, k = 1 to 120. S07: with k* the first k of 1 to 120 where m_k is largest, m_k* less the smallest m_k with k* <= k <= 120.
10. S08: the number of k of 1 to 120 with m_k > 0, over 120, rounded once to 4 decimals, half up. S09: the number of k of 1 to 120 whose top is known.
11. S10: the first k of 1 to 240 with m_k > 0; none: empty NOT_REACHED, not stale; a sample with no move before that k: empty NO_TOP.
12. S11: 1 when some m_k >= 0.2 (k = 1 to 240), else 0; S12 the same with 0.6; S13: 1 when every m_k >= -1, else 0; S14: 1 when some m_k <= -3, else 0. [the names; OPEN-4]
13. S15: t0 less 00:00 UTC of t0's day, in whole minutes, rounded down.
14. S16 to S21, a position (beside, rule 22): its representing card's net_pct; 1 when its outcome is TRAIL_EXIT, else 0; hold_s / 60 rounded once to 2 decimals, half up; its outcome; its mae_pct; its peak_pct. An engine trigger: empty NO_CARD (the join of a trigger to its card is OPEN-2 B, not built). [spec Q-C1]
15. S22 = p0, exact. S23 = the stamp of the row that gives p0, in seconds after 00:00 UTC of t0's day, exact.
16. S24, a position (beside, rule 22): the UTC minute of the day of its representing card's resolved_t: resolved_t less 00:00 UTC of resolved_t's own day, in whole minutes, rounded down, 0 to 1,439 (a card resolved after 00:00 of D+1 gives the minute of D+1). An engine trigger, and a fire of at(): empty NO_CARD (as rule 14). S24 reads no book. [the owner's ruling 5 of 5 Oct 2026 08:50Z (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52) row 17, K: 'The UTC minute of the day of the card's resolved_t, 0 to 1,439 (Y1 S15's rule at the exit); positions only, empty NO_CARD on a trigger'; rows 9 to 16 and 18 to 25, D: the 16 other metrics of edition 4's S24 left the producer]
17. A value is empty NO_FILE when the coin's book file is missing for a day its span, t0 - 30 s to t0 + H, touches (S15 to S21 and S24 read no book). A list with no file has no fire. [A1 rule 13]
18. as_of = known_at = t0 + H for S01 to S14 and S25 to S28 (S09 too), t0 for S15, S22, S23, the card's resolved_t for S16 to S21 and S24; stale only with NO_TOP; max_staleness 30 s.
19. Beside every setting, switched off: V-QUOTES (<setting>.quotes_off): rules 3 to 18 with the quotes stream as the top. [the JUDGE: book_ticker for Y1, quotes beside]
20. Every file read is checked against its expected sha16 (the engine list, the positions, the books); a changed file stops the run and nothing is written. The replay is never read. [A1 rule 15]
21. at(e, coin, side): the settings for a fire of the coin on the side at the moment e, the same rules with t0 = e and no card (S16 to S21 and S24 empty NO_CARD).
22. Beside, switched off: the positions (V-POSITIONS, '<setting>.positions_off'): every setting on every position of D whose representing card is good (P:<pid>), rules 2 to 18 with its card (the engine's booked fires; the owner: positions may sit beside, switched off).
23. S25: m_240, the move of rule 6 at k = 240, rounded once to 4 decimals, half up (a tie away from 0; a move that rounds to 0 is 0.0000); it reads the sample k = 240 only (rule 7), so it has a value when an earlier sample has none. [ruling 5, rows 26, 27 and 29, K: Y2's ff_done_mean_close_240, ff_done_sum_close_240 and m12_ride_done_mean_close_240 read the move at 240 minutes; 240 is the names']
24. S26: 1 when some m_k <= -1.5 (k = 1 to 240), else 0: the fade stopped at -1.5. S28: 1 when some m_k >= 1.5 (k = 1 to 240), else 0: the ride, whose move is -m_k, stopped at -1.5. Both by rule 12's touch and reach with the settings' levels. [ruling 5, rows 1 and 30, K: the level is the names' (stopped15) and E1_LABELS_V2 L:47's 'stopped at -1.5'; the horizon 240 as rule 12 (OPEN-4 A)]
25. S27: the largest -m_k, k = 1 to 240, rounded once to 4 decimals, half up (a tie away from 0; 0.0000, never -0.0000): the ride's best move, the fade's path mirrored; below 0 when every move is for the fade. [ruling 5, row 28, K]
26. THE FIRE ID FORM (edition 7). Every row of day() carries its fire's id in its flags: the rows of an engine fire (who E:<fid>: every setting and its V-QUOTES row) the word fid=<fid>, the fid as the reader writes it (the engine row's fid field: base <COIN>_<int t>, W30 and W40 suffixed _w30, _w40); the rows of a position beside (who P:<pid>, '<setting>.positions_off') the word pid=<pid>, the pid as the reader writes it (<COIN>|<int t>|<trade_dir>: a position is a booked card, not an engine trigger, and has no fid; OPEN-7); joined to the row's other flags by a comma, the words sorted (Y1 has no other flag); an empty row carries it too (it is the row's key). day()'s rows stay keyed by who (E:<fid>, P:<pid>) as edition 5; the rows of at() carry no id (a read at a moment names no fire). [the JUDGE, 5 Oct 2026: THE FIRE ID FORM; the l0b form, UI_NUMBERS_INTERFACE_V1 V1.50: flags comma joined]

**Choices no record decides** (OPEN, the recommended option first; the JUDGE applies A until the owner rules):
- OPEN-1 Closed in edition 5 by the owner (ruling 5): OUTCOMES.ref_exit_minute kept as S24 (rule 16); FIRE_GRADINGS.Kd, arm_min, giveback_after_arm, heat_pp, offer_pp, paid_share, speed_min, ref_win_share and OUTCOMES.ref_minutes_available, ref_settle_s, ref_tick_exit_reason, ref_tick_hold_min, ref_tick_mae_pp, ref_tick_net_pp, ref_tick_peak_pp, ref_tick_quotes dropped.
- OPEN-2 The move: A gross, mid to mid (no level needed); B executable (a LONG buys at the ask and sells at the bid) and net of the cards' 0.1 percent fee (Q-C1).
- OPEN-3 The top's time: A the exchange stamp (the market's own path: an outcome is read after the fact); B received by u.
- OPEN-4 The horizon of S11 to S14: A 240 minutes (the longest the brief names); B 120 (the SL3_2h card's 2 hours).
- OPEN-5 A sample with no move: A the value empty NO_TOP; B the value over the known samples, S09 beside.
- OPEN-6 A coin off the roster: A <coin>USDT; B empty.
- OPEN-7 (edition 7) The id of a position's rows beside: A pid=<pid> (the position's own id, as the reader writes it); B fid=P:<pid> (one word name for every list). A keeps fid= for the engine's fires only, so a join on fid never mixes a booked card with a trigger.

## 4. Edge cases

Each case is a small planted input and its exact answer. Day D = 2026-08-21 (a Friday), m = 12:00 unless said; times are seconds after (+) or before (-) m. The fire is at m unless said: P, a position of ETH (a card of SL3_2h, net 0.25, peak 0.5, mae 0.3, hold 3,600 s, TRAIL_EXIT unless said); R, a replayed EXHAUSTION trigger of ETH (our side the fade). The book of every coin named holds a row every 10 s on the UTC grid from 00:00 of D-1 to the end of D+1 (bid = mid - 0.01, ask = mid + 0.01, received 5 ms after its stamp), at mid 100 until a level item moves it, a row at the moment of each move; quotes the same unless said. So a mid of 100.6 is a move of +0.6 for a LONG.

**The stream cases (Y1 reads the fire list and the book itself; A1's stream cases are of the liquidation stream and do not apply):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | P; ETH's book file of D changed after its sha16 was taken | every setting refused |
| E2 | no book file | P; no ETH book file for D | S01 to S14, S22, S23 empty NO_FILE; S15 720; S16 0.25; S17 1; S18 60.00; S19 TRAIL_EXIT; S20 0.3; S21 0.5; S24 780 (resolved_t 13:00:00); S25 to S28 empty NO_FILE |
| E3 | a flat path | P | S01 to S04 0; S05 to S08 0.0000; S09 120; S10 empty NOT_REACHED; S11, S12, S14 0; S13 1; S15 720; S22 100; S23 43200; S24 780, known at m + 3,600 s; S25 0.0000, known at m + 14,400 s; S26 0; S27 0.0000; S28 0; S01 known at m + 1,800 s, not stale |
| E7 | the top 30 s old | P; no book row in (+1,770, +1,830) | S01 0; S09 120 (the row at +1,770 is 30 s old at +1,800) |
| E8 | 31 s old | P; a row at +1,769, none in (+1,769, +1,830) | S01 and S05 empty NO_TOP, stale; S09 119 |
| E9 | the entry top 30 s old | P; no row in (-30, +1) | S22 100; S23 43170 |
| E40 | the entry top 40 s old | P; no row in (-31, +1) | S01 and S22 empty NO_TOP; S15 720; S16 0.25 |
| E21 | a late fire | m 23:50; P; mid 100.1 from +1,200 (00:10 of D+1) | S01 1; S10 20; S24 50 (resolved_t 00:50 of D+1) |
| E22 | no book file for D+1 | m 23:50; P; no ETH book file for D+1 | S01 empty NO_FILE; S15 1430; S25 empty NO_FILE |
| E23 | no book file for D-1 | m 00:00; P at +20; no ETH book file for D-1 | S01 empty NO_FILE (the span starts at 23:59:50 of D-1); S15 0 |
| E24 | an IGNITION trigger of the engine | an engine row of mode IGNITION at m | no row |
| E25 | a bad engine row | an engine row of ETH at m with no mode | no row |
| E26 | two positions | P at m (LONG) and at +600 (SHORT) | two rows |
| E33 | one position, two cards | P (SL3_2h, net 0.25) and a SL3_2H_V2 card of the same second and side, net 0.9 | one row; S16 0.25 |
| E36 | a full day | P | one row |

**Y1's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E4 | a fade of an up fire | E: the engine EXHAUSTION trigger up at m; mid 99.4 from +600 | S01 to S04 1; S05 0.6000; S10 10; S11 1; S12 1; S16, S19 and S24 empty NO_CARD; S25 0.6000; S26 0; S27 0.0000; S28 0 |
| E5 | a move at the sample | P; mid 100.1 from +1,800 | S01 1; S10 30 (the row stamped at +1,800 counts, received 5 ms later) |
| E6 | one second after it | P; mid 100.1 from +1,801 | S01 0; S02 1; S10 31 |
| E10 | +0.6 exactly | P; mid 100.6 from +600 | S11 1; S12 1 |
| E11 | just under +0.6 | P; mid 100.5999 from +600 | S11 1; S12 0 |
| E12 | -1 exactly | P; mid 99 from +600 | S13 1; S06 1.0000 |
| E13 | just below -1 | P; mid 98.9999 from +600 | S13 0 |
| E14 | -3 exactly | P; mid 97 from +600 | S14 1; S13 0 |
| E15 | just above -3 | P; mid 97.0001 from +600 | S14 0 |
| E16 | a peak and a drawdown | P; mid 100.5 from +600, 99.8 from +3,000, 100.3 from +6,000 | S05 0.5000; S06 0.2000; S07 0.7000; S08 0.5083 (61 of 120); S10 10; S25 0.3000; S26 0; S27 0.2000; S28 0 |
| E17 | against us after 120 minutes | P; mid 98 from +7,260 (k = 121) | S06 0.0000; S13 0; S05 0.0000 |
| E18 | the share in profit | P; mid 100.1 from +5,400 | S08 0.2583 (31 of 120); S10 90 |
| E19 | a hole before the first profit | P; no row in (+1,000, +1,100); mid 100.1 from +3,000 | S10 empty NO_TOP; S09 119 |
| E27 | quotes beside | E: an engine EXHAUSTION trigger down at m (LONG); the quotes mid 100.6 from +600, the book flat | S12 0, V-QUOTES 1; S05 0.0000, V-QUOTES 0.6000; S25 0.0000, V-QUOTES 0.6000 |
| E28 | the roster's symbol | PEPE on the roster as 1000PEPEUSDT; P of PEPE; PEPE's mid 100.6 from +600 | S12 1 |
| E30 | a card | P SHORT, net -1.1, peak 0.2, mae 1, hold 4,351 s, LOSS_STOP | S16 -1.1; S17 0; S18 72.52; S19 LOSS_STOP; S20 1; S21 0.2; S16 known at m + 4,351 s |
| E31 | the hold rounded | P, hold 4,350 s | S18 72.50 |
| E32 | no SL3_2h card | P of a single SL3_2H_V2 card, net 0.1 | S16 0.1 |
| E35 | a fire the lists do not hold | at(): ETH LONG at +30; mid 100.1 from +1,830 | S01 1; S15 720; S16 and S24 empty NO_CARD |
| E37 | a SHORT against the move | P SHORT; mid 100.6 from +600 | S05 0.0000; S06 0.6000; S12 0; S13 1 |
| E38 | a peak that only rises | P; mid 100.2 from +600, 100.4 from +1,200 | S07 0.0000; S05 0.4000 |
| E41 | resolved_t is not t + hold_s | P SHORT, net -1.1, peak 0.2, mae 1, hold 4,350 s, LOSS_STOP, resolved_t at +4,350.4 | S16 -1.1 and S19 LOSS_STOP, known at m + 4,350.4 s; S18 72.50 (from hold_s, not from resolved_t) |
| E42 | an EXHAUSTION row of each window | engine EXHAUSTION rows of ETH: base at m, W30 at +20, W40 at +40 | three rows |
| E43 | a replayed EXHAUSTION trigger | a replay row of ETH, mode EXHAUSTION, at m | no row (the replay is never read) |
| E44 | a V2 row of the engine | an engine WHALE row of ETH at m | no row |
| E45 | S24 known at resolved_t | P SHORT, net -1.1, peak 0.2, mae 1, hold 4,350 s, LOSS_STOP, resolved_t at +4,350.4 | S24 792 (13:12:30.4), known at m + 4,350.4 s |
| E46 | S24 just before a minute | P, resolved_t at +3,599.9 | S24 779 (12:59:59.9, rounded down; E3: 13:00:00 is 780), known at m + 3,599.9 s |
| E49 | the move at the 240th sample | P; mid 100.1 from +14,400 | S25 0.1000, known at m + 14,400 s, not stale; S04 1 |
| E50 | one second after it | P; mid 100.1 from +14,401 | S25 0.0000; S04 0 |
| E51 | S25 reads the 240th sample only | P; no row in (+1,000, +1,100); mid 100.1 from +3,000 | S25 0.1000; S27 and S05 empty NO_TOP (S27 stale) |
| E52 | a tie at the 4th decimal | P SHORT; mid 100.00005 from +600 | S25 -0.0001; S27 0.0001; S05 0.0000 |
| E53 | -1.5 exactly | P; mid 98.5 from +600 | S26 1; S14 0; S13 0 |
| E54 | just above -1.5 | P; mid 98.5001 from +600 | S26 0 |
| E55 | +1.5 exactly | P; mid 101.5 from +600 | S28 1; S12 1 |
| E56 | just under +1.5 | P; mid 101.4999 from +600 | S28 0 |
| E57 | every move for us | P; mid 100.2 from +30 | S27 -0.2000; S25 0.2000; S05 0.2000; S06 0.0000 |
| E58 | a SHORT, the mid at 98.5 | P SHORT; mid 98.5 from +600 | S26 0; S28 1; S27 0.0000 |
| E59 | no top at the 240th sample | P; no row in (+14,369, +14,430) | S25, S04 and S05 empty NO_TOP (S25 stale); S09 120 |
| E60 | two engine fires at one coin and second (base and W40) | engine EXHAUSTION rows of ETH, base and W40, both at m | two rows of each setting, keyed E:ETH_<t> and E:ETH_<t>_w40, each with its fid in the flags (rule 26; the prover checks the fid of every row of every case) |

E16 by hand: the moves are 0 for k = 1 to 9, 0.5 for k = 10 to 49, -0.2 for k = 50 to 99, 0.3 for k = 100 to 240; the peak of 120 is 0.5 at k = 10, the lowest after it -0.2: 0.7; in profit k = 10 to 49 and 100 to 120: 40 + 21 = 61 of 120 = 0.50833, so 0.5083.

Edition 5 by hand: E52, a SHORT with the mid 100.00005 from k = 10: m_k = -0.00005 for k >= 10, 0 before; S25 = m_240 = -0.00005, half up with a tie away from 0: -0.0001; S27 = the largest -m_k = 0.00005: 0.0001; S05 = the largest m_k = 0: 0.0000. E16: S25 = m_240 = 0.3 (k = 100 to 240); S27 = the largest -m_k = 0.2 (k = 50 to 99). E57: the mid 100.2 from +30, before the first sample at +60: m_k = 0.2 for k = 1 to 240, so S27 = -0.2000. E45: 43,200 + 4,350.4 = 47,550.4 s, minute 792 (47,520 s is 13:12). E59: the rows at +14,370 to +14,420 are gone; the top at +14,400 is the row of +14,360, 40 s old: no move at k = 240.

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as files (code/plant_Y_v4.py: the positions rows, the replay index and FIRES files, the book_ticker and quotes files, the roster), run through the producer: day() at D (the row of the case's fire), at() for E35 | every setting the case is about gives its exact answer, flags, stated stamps and stated variants |
| T2 Two readings | each case through the independent reading (code/oracle_Y1_v5.py), before building: edges_check_v14.py --card | it equals the hand answer |
| T3 Real day | 17 Sep (20260917): every setting at every engine CUSUM EXHAUSTION trigger of the day (and every position beside), against the independent reading on the raw rows (the lists and the book files read apart from the readers) | every value equal, every difference explained |
| T4 Stamps and empties | every value of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | the day built twice | the same hash |
| T6 Levels | from T3 | the scale written (part 1) |

**Edition 7's tests** (the table above, on the new files): T1 through code/prod_Y1_v4.py with code/prove_Y1_v8.py (54 cases of registers/EDGES_Y1_V5.tsv); on every case read through day(), THE FIRE ID CHECK (rule 26): every engine fire row of every setting and of its V-QUOTES row carries exactly one word fid=<its key less E:>, the keys those of the plant's engine EXHAUSTION fires of D (the planter's form), and every position row carries exactly one word pid=<its key less P:>; T2 edges_check_v14.py --producer Y1 --tag Y1 --card ../registers/CARD_Y1_V7.md --selftest against oracle_Y1_v5.py; the breaks of edition 5 and FIDDROP (rule 26: no fid), PIDDROP (rule 26: no pid) and FIDEMPTY (rule 26: no id on an empty row); T3 on 20260917 and 20260720 (runner jobs): as edition 5, and the fids of every setting against the raw engine file's CUSUM EXHAUSTION rows of D (213 and 115); T4 and T5 as edition 5.

**Results of edition 4** (prod_Y1_v2, 24 settings; the JUDGE lane FL, 5 Oct 2026; T2, T1 and the breaks in the workspace; T3 to T5 in runner job 5123, 06:30:09Z to 06:46:22Z, 973 s, rc 0, log ${DATA_DRIVE}/judge_scratch/work_FL/JOB5123.log, run by prove_Y1_v4.py after the sha16 checks of prod_Y1_v2, oracle_Y1_v4, plant_Y_v4, the readers, the stamper and paths_v1):

| Test | Result |
|---|---|
| T2 | edges_check_v14.py --producer Y1 --tag Y1 --card ../registers/CARD_Y1_V4.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES Y1: 40 cases, 24 settings: PASS (0.3 s) |
| T1 | prove_Y1_v5.py --root $HOME/mnt/WDBLACK/judge_scratch/plants_Y1_r5 --workers 3: T1 Y1: 40 cases planted (7.7 s) and run through prod_Y1_v2 (3f786fafa094e138) from EDGES_Y1_V3.tsv: PASS (10.7 s). The same 40 cases passed at 06:09Z under prove_Y1_v4 (plants_Y1_r4, 36.6 s), whose line named prod_Y1_v1 by mistake |
| Breaks | one process, the break compiled into the module that runs, over all 40 cases. MODE (rule 1: IGNITION rows counted as fires): CAUGHT, 1 failure (E24 S01: rows=0, the producer wrote 1 row; plants_Y1_r5_b_MODE). REPLAY (rule 1: the replay read as the list): CAUGHT, 16 failures (E4: 10 settings with no row; E27: 2 settings and their 2 V-QUOTES twins with no row; E42: 0 rows of 3; E43: 1 row of 0; plants_Y1_r5_b_REPLAY and plants_Y1_r6_b_REPLAY, the same 16). The 06:11Z runs under edition 4 planted only E4, E24, E42 and E43: MODE 1, REPLAY 12 (E4 10, E42 1, E43 1) |
| T3 | day(20260917): 72 names, 12,840 rows = 24 settings x (213 engine CUSUM EXHAUSTION fires + their 213 V-QUOTES twins + 109 positions beside), 175 sources. The coins: FIL and HYPE (the most positions, 7 each; UNI's 7 comes third by name), then ETH and UNI (the most engine fires of the others, 12 each, ETH first by name; HYPE 16 and FIL 14 already taken): 80 fires of the reading and 80 of the producer (26 positions, 54 engine fires); 3,216 values (26 x 24 + 54 x 24 x 2) against oracle_Y1_v4 on the raw files (53.0 s): ALL EQUAL, 0 differences. Empty by reason over the 12,840 rows: NO_FILE 768 = the 16 book settings (S01 to S14, S22, S23) x (30 engine fires + 18 positions) of ALGO, FET, OP, STX and TIA, the engine's 5 coins off the roster with no book_ticker file on the drive (their quotes files exist, so the 30 V-QUOTES twins hold values); NO_CARD 2,556 = S16 to S21 x 213 engine fires x 2 (value and quotes twin; the join of a trigger to its card is OPEN-2 B, not built); NOT_DEFINED 535 = S24 on every row (213 + 213 + 109); NOT_REACHED 16 (S10, rule 11: no k of 1 to 240 with m_k > 0). Counts recomputed from the job's engine pack (packs_Y1v2_5123/fire_list_v1/engine/20260917_8d111466a806d15a.npz): 213 rows = CUSUM 99, CUSUM_W30 65, CUSUM_W40 49 on 31 coins |
| T4 | 12,840 values stamped, 0 stamps wrong; the stamper refused 2 of 2 planted faults (0.1 s): PASS |
| T5 | day() twice: 5bc401543930e9a3 and 5bc401543930e9a3: SAME |
| day() timed | 883.93 s the first run (the readers built the packs of 16 to 18 Sep, 26 book_ticker coins and 31 quotes coins, in the new folder packs_Y1v2_5123), 35.78 s the second, from the packs |
| T6 | not run in this edition |


**Results of edition 5** (prod_Y1_v3 e2fe1e85adf05f39, 28 settings; P2A, the JUDGE lane, 5 Oct 2026; CARD_Y1_V6 = CARD_Y1_V5 6dae77fdbf0d759e with these lines, nothing else changed; logs in ${DATA_DRIVE}/judge_scratch/work_P2A):

| Test | Result |
|---|---|
| T2 | edges_check_v14.py --producer Y1 --tag Y1 --card ../registers/CARD_Y1_V5.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES Y1: 53 cases, 28 settings: PASS (0.5 s), against oracle_Y1_v5.py 89e178206908d559, EDGES_Y1_V4.tsv 18e8f36a4c12a8d0, SETTINGS_Y1_V2.tsv dc0df70d1250356f |
| T1 | prove_Y1_v6.py (ca035b09118cc3b2) --root plants_Y1_r7 --workers 3 in the workspace: 53 cases planted (16.4 s) and run through prod_Y1_v3 (e2fe1e85adf05f39) from EDGES_Y1_V4.tsv: PASS (21.6 s); again under prove_Y1_v7 (d77e34561650ed0e) in runner job 6014 (plants_Y1_r9, one process): PASS (40.7 s) |
| Breaks | runner job 5988 (17 s), 11 at once, each in one process, the break compiled into the module that runs, over all 53 cases (plants_Y1_r7_b_<name>): FRESH (rule 4, a top 31 s old known) 4 failures; SIDE (rule 2, the trigger traded with its dir) 13; PROFIT (rule 8, a move of 0 in profit) 7; HOLD (rule 14, the hold rounded down) 1; MODE (rule 1, IGNITION rows counted) 1; REPLAY (rule 1, the replay read as the list) 23; FIRST (rule 6, the samples from k = 0) 4; EXITMIN (rule 16, the minute rounded up) 2; MOVEAT (rule 23, S25 reads every sample) 1; RIDE (rule 25, the largest move in place of the largest minus move) 5; LEVEL (rules 12 and 24, every level moved by 0.01 percent of itself) 9: each CAUGHT |
| T3 | 20260917 (runner job 6014, rc 0; prove_Y1_v7 --t3, packs: links to work_FL/packs_Y2v2_5130): day() 84 names, 14,980 rows = 28 settings x (213 engine CUSUM EXHAUSTION fires + their 213 V-QUOTES twins + 109 positions beside), 175 sources; the coins FIL, HYPE (the most positions), ETH, UNI (the most engine fires of the others): 80 fires of the reading, 80 of the producer, 3,752 values against oracle_Y1_v5 on the raw files: ALL EQUAL, 0 differences. 20260720 (runner job 6015, rc 0; packs: links to packs_l0b and the 21 Jul packs the reader built in work_P2A/packs_Y1v3_jul_t3): 84 names, 7,784 rows = 28 x (115 + 115 + 48); DOGE, AAVE, LINK, FIL: 50 fires of each, 2,324 values: ALL EQUAL. Empty by reason, 17 Sep: NO_FILE 960 = the 20 book settings (S01 to S14, S22, S23, S25 to S28) x 48 rows (30 engine fires and 18 positions of ALGO, FET, OP, STX and TIA, no book_ticker file on the drive); NOT_REACHED 16 (S10); NO_CARD 2,982 = the 7 card settings (S16 to S21, S24) x 426 engine rows (value and quotes twin). 20 Jul: NO_CARD 1,610 = 7 x 230 only. The first runs (jobs 5989, 5990 under prove_Y1_v6) made every comparison, then raised TypeError at the T3 line (a prover fault from prove_Y1_v5: the loop name who hid the function who()): fixed in prove_Y1_v7 and the runs repeated |
| T4 | 17 Sep 14,980 values stamped, 0 stamps wrong; 20 Jul 7,784 stamped, 0 wrong; the stamper refused 2 of 2 planted faults on each day: PASS |
| T5 | day(20260917) twice: 3581d4bb7e232dab and 3581d4bb7e232dab: SAME (247.3 s and 80.7 s); day(20260720) twice: 8d2fb7980601f153 and 8d2fb7980601f153: SAME (221.3 s and 94.0 s) |
| Memory | /usr/bin/time -l, maximum resident set size: job 5989 13,695,139,840 bytes, job 5990 10,364,010,496 bytes (one Y1 day with its T3 reading) |
| T6 | not run in this edition |

**Results of edition 7 (prod_Y1_v4 cefddf0d25996312, 28 settings; WIN, the JUDGE lane, 5 Oct 2026; CARD_Y1_V8 = CARD_Y1_V7 1b1eb685c1b88182 with these lines, nothing else changed):**
- T2: edges_check_v14.py --producer Y1 --tag Y1 --card ../registers/CARD_Y1_V7.md --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES Y1: 54 cases, 28 settings: PASS (0.5 s), against oracle_Y1_v5.py 89e178206908d559 (unchanged), EDGES_Y1_V5.tsv 17ead2ff885ae456 and SETTINGS_Y1_V2.tsv dc0df70d1250356f.
- T1: prove_Y1_v8.py (d7f0b4f5f7078657) --root plants_Y1_WIN_r1 --workers 3: 54 cases planted (10.5 s, plant_Y_v4.py d715849629dc40cb) and run through prod_Y1_v4: PASS (14.4 s), THE FIRE ID CHECK on every case read through day() included.
- Breaks (prove_Y1_v8.py --break, every case, one process; plants_Y1_WIN_r1_b_<name>): FIDDROP (rule 26) 392 failures; PIDDROP (rule 26) 1,260; FIDEMPTY (rule 26) 448; FRESH 4; SIDE 13; PROFIT 7; HOLD 1; MODE 57; REPLAY 305; FIRST 4; EXITMIN 2; MOVEAT 1; RIDE 5; LEVEL 9: 14 of 14 caught.
- T3 20260917 (runner job 6638, 14:14:15Z to 14:27:44Z, rc 0, peak 16.2 GB, log ${DATA_DRIVE}/judge_scratch/work_WIN/JOB6638.log): the coins FIL, HYPE, ETH, UNI: 80 fires of the reading, 80 of the producer; 3,752 values (28 settings, V-QUOTES beside each engine fire) against oracle_Y1_v5 on the raw files: ALL EQUAL; FID: the 213 engine fires of the raw file of D key every engine row of the 28 settings and their V-QUOTES, each with one fid=, every position row with one pid=: PASS. 20260720 (runner job 6639, 14:23:07Z to 14:27:39Z, rc 0, peak 12.7 GB): DOGE, AAVE, LINK, FIL: 50 fires, 2,324 values: ALL EQUAL; FID: 115 fires: PASS.
- T4: 20260917 14,980 values stamped, 0 stamps wrong; 20260720 7,784, 0 wrong; the stamper refused 2 of 2 planted faults on each day: PASS.
- T5: day(20260917) twice: d7cee1dc0c4c7aac and d7cee1dc0c4c7aac: SAME (666.05 s, the readers building packs in the job's link folder, and 37.65 s); day(20260720) twice: 6cb951b6519b2232 and 6cb951b6519b2232: SAME (240.64 s and 19.44 s).
- Built: l0b 20260917 by job 6702 (84 s): 14,980 rows, 84 names, 31 coins, file 613fa9c9bb0cbd92, verdict EQUAL; l0b 20260720 by job 6703 (200 s): 7,784 rows, 84 names, 21 coins, file 041448ce76260e0b, verdict EQUAL (driver work_WIN/drive_l0b_Y1_v4.py c7c7c5378930d4cf; the prod_Y1_v3 files moved to _superseded as Y1.tsv.gz.prod_Y1_v3_<file sha16>). The WLD pair of 20 Jul: two rows of every setting at 1784558101260000, fid=WLD_1784558101_w40 and fid=WLD_1784558101.
- OPEN-7 (a position's id) is put to the JUDGE: FID's shared helper (code/l0b_fire_form_v1.py ddabd763d8519738, by_who) leaves a position's flags as they are (no id), where edition 7 writes pid=<pid>.
- T6: not run in this edition.

INSTALL PASS Y1 prod_Y1_v5.py 064a00f34a9677cb T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9006,8937,8941
(Code edition 5, r2 of this card, A1E 13:1xZ: job 9006 ran code/prove_Y1_v8.py unchanged on prod_Y1_v5.py: T1 54 cases of EDGES_Y1_V5 PASS; the 14 breaks FRESH, SIDE, PROFIT, HOLD, MODE, REPLAY, FIRST, EXITMIN, MOVEAT, RIDE, LEVEL, FIDDROP, PIDDROP, FIDEMPTY all CAUGHT; T3 on 20 Jul 2,324 values of 4 coins against oracle_Y1_v5 on the raw files ALL EQUAL, the FID line PASS; T4 7,784 values stamped, 0 wrong, 2 of 2 planted faults refused; T5 day() twice SAME 9ee10abaecd4d705. Job 8937: the pickles of day() of 20 and 21 Jul byte for byte the built ones; job 8941: the day files bodies EQUAL to 20 Jul r7 and 21 Jul r7.)
