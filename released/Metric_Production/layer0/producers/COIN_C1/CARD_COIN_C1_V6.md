# COIN_C1 coin_dial: the card (edition 6)

**Edition 6 (CLK for the JUDGE, 7 Oct 2026; FOR CLK 13:48:05Z: C13's speed edition prod_C13_v3 50cb8805e367d376 in force since row 94, whose parts edition 5 refused: its list of C13's editions named prod_C13_v1 and prod_C13_v2 only)** = edition 5 (registers/CARD_COIN_C1_V5.md accd3272211e32e1) with only the producer edition: code/prod_COIN_C1_v5.py 4d5813bbdd5a735e (= prod_COIN_C1_v4.py 5fa4f8e00977a7b8 with ONE change: the editions of C13 whose parts are read are the ones named and every edition of that producer with a row in registers/PRODUCER_EDITIONS.tsv (class _Editions), so no later installed edition of C13 is refused; nothing else). It is its own driver, as edition 5 (style parts, the same argv). No rule, case, setting or value changes: the rows written are edition 5's, byte for byte (C13 v3's parts are C13 v2's, T5 job 8999).


**Edition 5 of this card (E1R for the JUDGE, 6 Oct 2026; FOR E1R 23:06:02Z (2), 23:27:57Z, 23:40:49Z (2)).** Card edition 4 (registers/CARD_COIN_C1_V4.md 8c7717fd1983dcc0) with ONLY its pass line: an INSTALL PASS line never cites a job whose .status is not exit=0; job 8672 (exit 1 from its separate C10 and C11 record compares) is replaced by job 8701, the COIN_C1 and COIN_C3 fast path alone (exit 0). The producer, its rules and every value are edition 4's.

**Edition 4 of this card (E1R for the JUDGE, 6 Oct 2026; FOR ALL 21:41:50Z THE IMPORT FIX SPLIT, FOR E1R 21:42:06Z and 21:52:59Z; PAPER F258).** The producer code/prod_COIN_C1_v4.py (5fa4f8e00977a7b8) is IMPORT-ONLY: edition 2 (code/prod_COIN_C1_v2.py b23a4dc5fcb64638) on the core code/prod_COIN_C1_v3.py (104644d81e9bed5f) = edition 1 (code/prod_COIN_C1_v1.py 2b552f127b0c4f3c) with every other producer through code/edition_loader_v1.py 175ef84d1e97c41a: C13 through code/edition_loader_v1.py (C13's newest row) in the core instead of import prod_C13_v1; the wrapper also passes points on (COIN_C3's core reads C1.points). No rule, case, answer, setting or OPEN changed; every value is the same (the fast path below). Its prover code/prove_COIN_C1_v2.py 25bee303903e8b94 (the core of edition 3, other producers through the loader; its digest() unchanged) and the T5 digest of the row: code/digest_rows_v1.py 0be6a48dd8ffb9bd (the same 7 lines as prove_COIN_C1_v1, no producer import). Editions 1 to 3 of this card follow unchanged.

**Edition 3 of this card (DB2 for the JUDGE, 5 Oct 2026, board 4g, the owner's optimisation).** The producer code/prod_COIN_C1_v2.py (b23a4dc5fcb64638) is edition 1 (code/prod_COIN_C1_v1.py 2b552f127b0c4f3c) IMPORTED UNCHANGED (day(), at(), stamp_rows() and every rule line) with ONE change: where its inputs come from (rule 16). Edition 1's driver: 16.9 GB (the member peak; 13.2 GB the job) and about 123 s for 5.5 s of COIN_C1's own compute: C13 computed twice inside, D and D-1. Edition 2 reads the built parts. Its rows are the same: part 5. Every other line of this card is edition 2's (CARD_COIN_C1_V2.md).


Edition 2 = edition 1 (3755d8db6a8b3b6c) with the test results written into part 5 (the step 3 skill); no rule, case, answer or OPEN changed.

Producer COIN_C1: 19 metrics in 19 settings (and the 19 at the fire, the same producer's at(e)). C1a (S01 to S03: c1_dial_2h, c1_dial_15m, c1_heat) is defined, built and tested here; C1b (S04 to S19: the ladder in dial units) has part 1 only: its input, the basic producer A6 liq_ladder (the T agent), is not built yet. Built on C13 minute_price (code/prod_C13_v1.py, card registers/CARD_C13_V1.md), its rows passed as arguments. Written from registers/BRIEF_COIN_V1.md, the keyed card COIN_METRICS_CARDS_V1.md (64de7cb05242a0be) lines 9 to 67 (C1a line 9, C1b line 30; KEYED by the JUDGE, BOARD 5313), the law COIN_MEASURES_V1.md s0, and the example of A1 (registers/CARD_A1_V3.md). The definition is the keyed card's one-sentence DEFINITION; its code, stores and proofs are old and never a source. No measured number is written here: the scale is T6's (LEVELS, per coin, from the coin's own 14 days before).

## 1. Purpose and meaning

**What it is (C1a).** The coin's own dial: the high-low range of the coin's minute closes over the last 120 minutes, as a percent of its last close (S01); the same over the last 15 minutes (S02); and the heat, the 15-minute range over the 2-hour range (S03). A minute close is the middle of the best bid and best ask in force at the minute end (C13's S05, book_ticker; quotes beside). DEFINITION (keyed): "the coin's own high-low range over the last 120 minutes as a percent of its last price, read from the coin's minute closes ...; the 15-minute range the same way; the coin's heat = the 15-minute range over the 2-hour range".

**What it is used for.** The dial is the unit of the coin layer: every price distance of a coin (the ladder's windows, C1b; the strength against BTC, COIN_C3; the leader's move, COIN_C10) is read in dials, so one number means the same thing on BTC and on a coin that moves 5 percent a day. The heat says whether the last 15 minutes are the hot part of the coin's 2 hours.

**How to read it.**
- S01 and S02 are percents of the price: 2 = the coin's closes spanned 2 percent of its last close. 0 = the closes did not move (a flat price); a value, not empty. Empty = not known; the reason says why. Never read empty as 0.
- LOW dial: a quiet coin, a given percent move is large for it. HIGH dial: a wild coin, the same percent is ordinary.
- S03 runs from 0 to 1 (the 15 minutes are inside the 2 hours): 1 = the whole 2-hour range was made in the last 15 minutes; near 0 = the last 15 minutes are quiet against the 2 hours. Empty ZERO_RANGE when the 2-hour range is 0 (no division by 0).
- It reads minute closes, not every quote: the keyed card measured the minute-close dial about 6 percent smaller than the tick ring on BTC in one hour (a known unit, named, nothing adjusted).
- At a fire every setting shows the last full minute end (up to 60 s old); the window ending at the fire second is beside, switched off.

**What it is (C1b, part 1 only).** M1's ladder, the open interest placed at the liquidation level of its leverage band (here A6 liq_ladder, registers/CARD_A6_V3.md), read in windows of the coin's own dial instead of fixed percents: the long units within 0.5, 1, 2 and 3 dials below the minute's price and the short units within 0.5, 1, 2 and 3 dials above, in dollars (units x the minute's price) and as a share of the open interest. LOW: little leverage within a normal move of this coin. HIGH: a wall within reach of an ordinary move (the flush continues below, the squeeze runs above). Why dials: fixed windows of 1 to 5 percent read thin on a wild coin and heavy on a quiet one.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)











**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Blanks: the quantity, the window (minute closes), the side and the dial window (C1b), the unit. Every metric of the brief (registers/REST_CLASSES_V1.tsv, class 'coin register', COIN C1: 19) is in exactly one setting; each 'at the fire' twin (c1_<stem>_f) is the same setting read through at(e).

| Setting | Part | Quantity | Window | Side | Dial window | Unit | Scope | Read at | Metrics | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| S01 | C1a | high-low range of the closes over the last close | 120 minute closes | | | percent of price | coin | minute end | c1_dial_2h | built |
| S02 | C1a | the same | 15 minute closes | | | percent of price | coin | minute end | c1_dial_15m | built |
| S03 | C1a | the 15-minute range over the 2-hour range | 15 and 120 | | | ratio, 0 to 1 | coin | minute end | c1_heat | built |
| S04 | C1b | ladder units below the price | the minute | long | 0.5 dial | dollars | coin | minute end | c1_long_05dial_usd | waits for A6 |
| S05 | C1b | the same | the minute | long | 1 dial | dollars | coin | minute end | c1_long_1dial_usd | waits for A6 |
| S06 | C1b | the same | the minute | long | 2 dials | dollars | coin | minute end | c1_long_2dial_usd | waits for A6 |
| S07 | C1b | the same | the minute | long | 3 dials | dollars | coin | minute end | c1_long_3dial_usd | waits for A6 |
| S08 | C1b | the same over the open interest | the minute | long | 0.5 dial | share | coin | minute end | c1_long_05dial_share | waits for A6 |
| S09 | C1b | the same | the minute | long | 1 dial | share | coin | minute end | c1_long_1dial_share | waits for A6 |
| S10 | C1b | the same | the minute | long | 2 dials | share | coin | minute end | c1_long_2dial_share | waits for A6 |
| S11 | C1b | the same | the minute | long | 3 dials | share | coin | minute end | c1_long_3dial_share | waits for A6 |
| S12 | C1b | ladder units above the price | the minute | short | 0.5 dial | dollars | coin | minute end | c1_short_05dial_usd | waits for A6 |
| S13 | C1b | the same | the minute | short | 1 dial | dollars | coin | minute end | c1_short_1dial_usd | waits for A6 |
| S14 | C1b | the same | the minute | short | 2 dials | dollars | coin | minute end | c1_short_2dial_usd | waits for A6 |
| S15 | C1b | the same | the minute | short | 3 dials | dollars | coin | minute end | c1_short_3dial_usd | waits for A6 |
| S16 | C1b | the same over the open interest | the minute | short | 0.5 dial | share | coin | minute end | c1_short_05dial_share | waits for A6 |
| S17 | C1b | the same | the minute | short | 1 dial | share | coin | minute end | c1_short_1dial_share | waits for A6 |
| S18 | C1b | the same | the minute | short | 2 dials | share | coin | minute end | c1_short_2dial_share | waits for A6 |
| S19 | C1b | the same | the minute | short | 3 dials | share | coin | minute end | c1_short_3dial_share | waits for A6 |

SETTINGS_COIN_C1_V1.tsv holds the three built settings (S01 to S03), the data the build and the tests read; S04 to S19 join a later edition when A6 is built. C1b's parts 2 to 5 wait for A6: C1b needs from A6 the ladder's units by price level at every minute end (the bins), not only A6's fixed 1, 2, 3 and 5 percent windows, so that a window of x dials (x times S01 percent of the price, by bin index as M1 reads its percents) can be summed; that is a requirement on A6 for the T agent.

**The scale and the limits.** Filled by the test run (T6): no measured number is written in step 1.

## 2. Inputs and outputs (C1a)

**Inputs**, for a day D:

| Input | From | Days |
|---|---|---|
| the minute closes (S05, the mid of the top of book in force) and their quotes twin (S05.quotes_off) of every roster coin | C13 minute_price day rows (prod_C13_v1.py), passed as arguments: inputs = {"C13": {D-1: rows, D: rows}}; C1 calls C13.day() itself only when inputs is None | D, and D-1 for the windows of the minute ends before 02:00 |
| at a fire e: the mid in force at e | C13.at(e, coin), its S05.fire_second_off (passed as inputs["C13_AT"], else called) | the day of e |
| the roster | the coins C13 gives (the week's roster file, knowledge/roster/ROSTER_<monday>.csv, A1 rule 14) | the week of D |

C13 reads book_ticker (and quotes) through prod_reader_book_ticker_v2.py and prod_reader_quotes_v2.py; C1 reads no stream itself.

**Outputs**, per setting and per roster coin: a value at each of the 1,440 minute ends of D (00:00 to 23:59) and at any moment the caller names (at(e)). A value is a decimal with 6 places at most (S01, S02 percents; S03 a ratio), or empty with its reason. With every value the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | COIN_C1, C13 and its readers, the stamper, each with sha16 |
| source | every file read (through C13), each with sha16 |
| as_of | e |
| known_at | the latest arrival among the window's valued closes (each close's known_at from C13: the arrival of its row in force); empty: e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 30 s (the close at e: C13's S05, the readers' normal gap) |
| stale | true when the value is empty because the book went quiet at e (BOOK_HOLE) |
| empty_reason | none, or the reason |

- Beside, switched off: the whole window (120 of 120 and 15 of 15 closes valued), '<S>.whole_window_off' (V-WHOLE); the quotes' closes (C13's S05.quotes_off), '<S>.quotes_off' (V-QUOTES); at a fire, the window ending at the fire second, '<S>.fire_second_off' (V-FIRE). Not produced (the keyed card: never unless the owner asks): the engine's exact ring, the range over every quote of the last 7,200 s.
- Empty reasons: NO_ROSTER, NO_FILE, BOOK_HOLE, SHORT_WINDOW, ZERO_RANGE.
- Flags: SKIPPED_BAD_ROW.

NO_ROSTER, NO_FILE, BOOK_HOLE and SKIPPED_BAD_ROW pass through from C13 with C13's meaning. SHORT_WINDOW (fewer than half the window's closes valued) and ZERO_RANGE (S03: the 2-hour range is 0) are new: neither A1 nor C13 has a name for them.

## 3. Where the information comes from, and how it is processed (C1a)

**Source.** C13's S05 rows: per roster coin and minute end u, the mid (best bid + best ask) / 2 of the book_ticker top in force at u: the last good row of the file, in file order, stamped at or before u and received by u (the readers' in_force rule); D-1's file when no row of D stands at u; empty NO_FILE (no file) or BOOK_HOLE (no row stands, or the row in force was stamped more than 30 s before u, stale); flagged SKIPPED_BAD_ROW when a bad row stamped and received by u comes after the row in force (CARD_C13_V1 rules 9 to 13). The JUDGE's ruling: book_ticker is the top of book; quotes beside, switched off.

**Processing.** Each line is a requirement; its ruling is in brackets.
1. A coin's close at a minute end u is C13's S05 value at u, with its known_at, reason and flags [the keyed card: the minute close is the mid of the quote prevailing at the minute's close; C13 rules 9 to 13].
2. The windows at a minute end e: S01 reads the closes at the 120 minute ends e - 119 min, e - 118 min, ..., e; S02 the 15 minute ends e - 14 min, ..., e [the keyed card: WIN_2H 120, the record's dial window, and WIN_15M 15, the record's dial_15m; [m - 119, m] and [m - 14, m]].
3. The close at e must hold a value; else S01, S02 and S03 are empty with the reason of the close at e (NO_FILE not stale, BOOK_HOLE stale, NO_ROSTER) [OPEN-1 A].
4. A window counts when at least half its closes hold a value: 60 of 120 for S01, 8 of 15 for S02 (half of 15 is 7.5); else the setting is empty SHORT_WINDOW, not stale [the keyed card's COV_MIN 60, half the window; OPEN-2 for 15]. Rule 3 comes first.
5. S01 and S02: 100 x (the largest close - the smallest close) / the close at e, over the window's valued closes; exact, then rounded once to 6 decimals, half up [the keyed card's UNIT; OPEN-3].
6. S03 = (the largest - the smallest close of S02's window) / (the largest - the smallest close of S01's window), exact, rounded once to 6 decimals, half up. Empty with S01's reason when S01 is empty, else with S02's when S02 is empty; else empty ZERO_RANGE, not stale, when S01's range is 0 [the keyed card: the heat, NaN when the 2-hour dial is 0]. A range of 0 makes S01 and S02 the value 0.
7. known_at: the latest known_at among the window's valued closes (S03: S01's window, which holds S02's); an empty value: e [A1 S4].
8. Flags: the union of the flags of the window's valued closes (SKIPPED_BAD_ROW:<coin>); S03 those of S01's window; an empty value carries none [A1 rule 10, O8].
9. stale is true only with BOOK_HOLE of the close at e [C13 rule 11].
10. A window of a minute end before 02:00 (S01) or 00:15 (S02) reaches into D-1: its closes are C13's rows of D-1 [the keyed card: the window reaching into D-1].
11. The coins are those C13 gives: the week's roster, by their Binance symbols; a coin off the roster has no row. Without a roster file C13's day call gives no row and its call at a moment gives NO_ROSTER; C1 passes both on [A1 rules 8 and 14; C13 rule 15].
12. At a fire e: every setting gives the minute end at or before e (the last full minute); beside, switched off, the window ending at e: the mid in force at e (C13's S05.fire_second_off) as the close at e, and the closes of the 119 (S01) or 14 (S02) minute ends before e, by rules 3 to 9 '<S>.fire_second_off'. A fire exactly at a minute end gives the same value twice [A1 rule 12; OPEN-4].
13. Beside, switched off: rules 1 to 12 on the quotes' closes (C13's S05.quotes_off), '<S>.quotes_off' [the JUDGE's ruling: quotes beside]; and the whole window: rule 4 with 120 of 120 and 15 of 15, '<S>.whole_window_off' [the keyed card's variant OFF].
14. A changed file stops the run (C13 raises it: REFUSED) and nothing is written [A1 rule 15].
15. The day call: every setting at the 1,440 minute ends of D (00:00 to 23:59) for every coin of C13's rows of D [A1; STEP2_BUILD_SKILL_V2].
16. C13's rows from its built parts (edition 3 of this card, producer edition 2, board 4g): (a) a part is used only when its banner names producer C13 and prod_C13_v1.py or prod_C13_v2.py and the sha256 of its whole text equals the text_sha16 of the manifest part beside it, else REFUSED; (b) the rows of S05 and S05.quotes_off restored exactly (value Decimal, as_of and known_at int, stale True for 1, the empty reason or None, the flags string); (c) each day's rows in C13.day()'s own order: the coins in the order of that day's roster, each coin's rows by as_of (rule 11 takes the coins from the order of D's S05 rows); (d) no part of a day: that day's rows computed as edition 1 did (C13.day(day)); (e) the manifest joins the lines of the parts read (and of a day computed by d) as edition 1 joins its inputs'; the rows do not depend on it [the owner 5 Oct 19:0xZ; the JUDGE DB2_V4 ruling 3 and 19:59:58Z].

**OPEN choices** (the recommended one first, applied; the JUDGE rules in this lane):
- OPEN-1 The close at e empty while the window holds enough closes. A (applied): the value is empty with that close's reason: the definition divides by the coin's last price, and with no top in force at e there is no last price (A1 rule 7: a coin not seen at e is empty). B: the last valued close of the window stands for the last price (a price up to 119 minutes old).
- OPEN-2 The coverage of the 15-minute window. A (applied): half the window, as the keyed card's rule for 120 (at least 8 of 15). B: the 2-hour rule's number, 60, which no 15-minute window can reach; or every close (15 of 15), which is the variant V-WHOLE.
- OPEN-3 The precision. A (applied): exact arithmetic on the closes, rounded once to 6 decimals, half up: finer than the finest tick of the roster against its price (BTC's 0.1 dollar tick is about 0.0001 percent of its price), so no reading loses a tick. B: 4 decimals, as Y3's shares (0.0001 percent of price is coarser than a tick on BTC).
- OPEN-4 The window ending at a fire second. A (applied): the price in force at e as the window's last close and the minute closes before e (C13 gives minute ends and the row in force at e; no other moment). B: closes sampled every 60 s back from e, which needs C13 at 120 moments per fire.
- OPEN-5 A 2-hour range of 0. A (applied): S01 and S02 are 0 (the closes stood and did not move), S03 empty ZERO_RANGE. B: S01 empty, a dead feed (the keyed card's baseline note: "a 2-hour range of exactly 0 is a dead feed"; for the fifths LEVELS can leave 0 out without emptying the value).

## 4. Edge cases (C1a)

Each case is a small planted input and its exact answer, in the grammar of code/plant_CO1_v1.py (its docstring; the reading code/oracle_COIN_C1_v1.py generates the same closes from the same grammar). Day D = 2026-08-21, m = 12:00, roster BTC and ETH, the answer for BTC, unless said; k is a minute end in minutes from m, t a time in seconds from m. The background of every roster coin: a book_ticker row every whole second of D-1 and D, bid 99.95, ask 100.05 (mid 100), received 2 ms late; so every close is 100 (S01 0, S02 0, S03 empty ZERO_RANGE) and the close at m is the row stamped at -1 s (known_at -0.998). A planted close at k is a row stamped 0.5 s before that minute end, bid and ask 0.05 either side of its mid, received at its stamp. No trades file is planted (C1 reads no trade); no quotes file unless planted.

**Shared: the input cases of a producer built on another (C13's S05), with C1's answers.**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | input empty, NO_FILE | BTC's book_ticker file of D missing | S01, S02, S03 empty NO_FILE, not stale |
| N1b | input empty, BOOK_HOLE | no book row of BTC stamped between -40 s and +1 s | S01, S02, S03 empty BOOK_HOLE, stale |
| N1c | input empty, NO_ROSTER | no roster file | S01, S02, S03 empty NO_ROSTER |
| N2 | the input flat (a 0 range) | nothing planted | S01 0, S02 0, S03 empty ZERO_RANGE; known_at -0.998 |
| N3a | S01's floor, at: 60 of 120 | no book row stamped between -7,200 s and -3,541 s (closes k = -60 to -119 empty), a close of 102 at k = -10 | S01 2, S02 2, S03 1; the whole window beside: S01 empty SHORT_WINDOW |
| N3b | S01's floor, just under: 59 | the gap -7,200 s to -3,481 s (61 empty), the same close | S01 empty SHORT_WINDOW, S02 2, S03 empty SHORT_WINDOW |
| N3c | S02's floor, at: 8 of 15 | the gap -481 s to -59 s (k = -1 to -7 empty), a close of 102 at k = -10 | S01 2, S02 2, S03 1; the whole window beside: S02 empty SHORT_WINDOW |
| N3d | S02's floor, just under: 7 | the gap -541 s to -59 s (k = -1 to -8 empty), the same close | S01 2, S02 empty SHORT_WINDOW, S03 empty SHORT_WINDOW |
| N4a | a window crossing 00:00 | m = 00:30, a close of 103 at k = -100 (22:50 of D-1) | S01 3, S02 0, S03 0 |
| N4b | D-1's file missing | m = 00:30, BTC's book_ticker file of D-1 missing (D-1's closes and D's 00:00 close empty NO_FILE) | S01 empty SHORT_WINDOW (30 closes), S02 0, S03 empty SHORT_WINDOW |
| N5a | the read at a fire | a fire 30 s after m; a book row at +29.5 s, mid 104 | S01 0, S02 0, S03 empty ZERO_RANGE (the last full minute); beside, the window ending at the fire: S01 3.846154, S02 3.846154, S03 1 |
| N5b | two calls agree | a fire exactly at m; a close of 102 at k = -50 | S01 2, S02 0, S03 0; the fire-second window beside the same: 2, 0, 0 |
| N6a | too little history | m = 00:59, D-1's file missing, a close of 101 at k = -5 (59 closes valued) | S01 empty SHORT_WINDOW, S02 1, S03 empty SHORT_WINDOW |
| N6b | the 60th minute | m = 01:00, the same file missing, the same close at k = -6 (60 valued) | S01 1, S02 1, S03 1 |
| N7 | another coin empty | ETH's book_ticker file of D missing, a close of 101 at k = -3 for BTC | BTC S01 1, S02 1, S03 1 |
| N8 | an input received after e | a book row at -0.5 s, mid 105, received at +0.5 s | S01 0, S02 0, S03 empty ZERO_RANGE; known_at -0.998 |

**COIN_C1's own cases.**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's book_ticker file of D changed after the expected list | every setting REFUSED, nothing written |
| E2 | the 120 edge, in | a close of 102 at k = -119 | S01 2, S02 0, S03 0; quotes beside empty NO_FILE |
| E3 | the 120 edge, out | a close of 102 at k = -120 | S01 0, S03 empty ZERO_RANGE |
| E4 | the 15 edge, in | a close of 102 at k = -14 | S01 2, S02 2, S03 1 |
| E5 | the 15 edge, out | a close of 102 at k = -15 | S01 2, S02 0, S03 0 |
| E6 | exact | the close at m 99, a close of 102 at k = -30 | S01 3.030303, S02 1.010101, S03 0.333333; known_at -0.5 |
| E7 | half up | every close 160 but 160.0001 at k = -20 | S01 0.000063 (0.0000625 half up), S02 0, S03 0 |
| E8 | an empty close inside the window | no book row stamped between -1,850 s and -1,741 s (the close at k = -30 empty), a close of 103 at k = -60 | S01 3 (the empty close is left out), S02 0, S03 0 |
| E9 | the heat | closes of 104 at k = -100 and 102 at k = -5 | S01 4, S02 2, S03 0.5 |
| E10 | quotes beside | BTC's quotes files planted, a quotes close of 103 at k = -10 | S01 0, S02 0, S03 empty ZERO_RANGE; quotes beside: S01 3, S02 3, S03 1 |
| E12 | a bad book row in the window | a crossed row at -1,200.5 s (bid 101, ask 100), a close of 101 at k = -5 | S01 1 and S03 1, flagged SKIPPED_BAD_ROW:BTC; S02 1, no flag (k = -20 is outside 15) |
| E13 | known_at | the close at m 101, received at -0.25 s | S01 0.990099, S02 0.990099, S03 1, each known_at -0.25 |
| E14 | a full day | a whole day | 1,440 rows of S01, S02 and S03 per coin |
| E15 | off the roster | a close of 101 for SOL (off the roster) | no SOL row |
| E16 | the last minute end | m = 23:59, a close of 101 at k = -1 | S01 1, S02 1, S03 1 |
| E17 | the minute end 00:00 | m = 00:00, the close at m 101 (a row of D-1's file) | S01 0.990099, S02 0.990099, S03 1 |
| E18 | the order of reasons | no book row stamped between -7,200 s and +1 s (every close empty BOOK_HOLE) | S01, S02, S03 empty BOOK_HOLE (not SHORT_WINDOW), stale |
| E20 | D-1's last close | m = 01:58, a close of 102 at k = -119 (23:59 of D-1) | S01 2, S02 0, S03 0 |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as real files (code/plant_CO1_v1.py, a new folder per run on the SSD, $HOME/mnt/WDBLACK/judge_scratch/plants_COIN_C1_r1), run through prod_COIN_C1_v1.py on C13's rows of the planted D and D-1: day() for a case read at m, at() for a case read at a fire (code/prove_COIN_C1_v1.py) | every setting the case is about gives its exact answer, flags, stated stamps and stated variants; a changed file stops the run |
| T2 Two readings | each case through the independent reading code/oracle_COIN_C1_v1.py (written from this card, never from the producer), before building: edges_check_v14.py --producer COIN_C1 --tag COIN_C1 --card ../registers/CARD_COIN_C1_V1.md --selftest | ALL EXPECTATIONS HOLD and EDGES COIN_C1: ... PASS |
| Breaks | one rule of the producer changed in memory (the window's first minute, the coverage floor, the rounding, the order of the reasons), over the T1 plants | every break fails |
| T3 Real day | 20260917, 3 coins (BTC, ETH and the roster's last coin), every setting and its variants at every minute end, on the runner | every value equals the independent reading run on C13's rows of the day (oracle_COIN_C1_v1.py, plain loops); every difference explained to the row |
| T4 Stamps and empties | every value of the day | the 8 stamps filled; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of |
| T5 Same bytes | day() of 20260917 run twice | the same hash |
| T6 Levels | from T3 | the scale written into part 1 (a later edition, through LEVELS) |

**Results** (the JUDGE lane, 5 Oct 2026; runner job 5047, 03:01:12Z to 03:05:16Z, 244 s, rc 0; log ${DATA_DRIVE}/judge_scratch/work_CO1/JOB5047.log):

| Test | Result |
|---|---|
| T2 | edges_check_v14.py --selftest: SELFTEST: ALL EXPECTATIONS HOLD; EDGES COIN_C1: 34 cases, 3 settings: PASS (0.5 s) |
| T1 | T1 COIN_C1: 34 cases planted (8.5 s) and run through prod_COIN_C1_v1 from EDGES_COIN_C1_V1.tsv: PASS (14.4 s) |
| Breaks | window_start (each window one close longer): FAIL, caught (9 differences in 5 cases); cov_floor (61 of 120, 9 of 15): caught (6 in 3); round_half_even: caught (1 in 1, E7 0.000062); reason_order (SHORT_WINDOW before the close at e): caught (8 in 3); zero_range (the heat 0 on a flat price): caught (5 in 5) |
| T3 | 20260917, BTC, ETH, PENGU: S01 to S03 and their two variants at 1,440 minute ends each (27 series): 0 differences against oracle_COIN_C1_v1.day_rows on C13's rows; no value empty; the middle values S01, S02, S03: BTC 0.571502, 0.165335, 0.283124; ETH 0.837997, 0.223634, 0.272777; PENGU 1.687705, 0.434539, 0.3. The quotes beside equal the book at most minute ends: C13's S05 differs from its quotes twin at 11, 14 and 5 of 1,440 minute ends, COIN_C1's S01 at 14, 18 and 5 (job 5052) |
| T4 | 622,080 rows stamped, 0 faults; the stamper refused 2 of 2 planted faults: PASS |
| T5 | day() on C13's rows and day() with no inputs (C13 inside): 0df79375956872e7 twice: SAME, PASS |
| day() timed | 622,080 rows, 9 names, 48 coins: 3.4 s with 8 workers on C13's rows; C13 of 16 and 17 Sep 120.1 s; the full day() with C13 inside 81.6 s |

**Producer edition 2 results (5 Oct 2026, runner jobs 6862 and 6863, test roots work_DB2/opt/coinc1c3_<D>_<job>).**

| Test | Result |
|---|---|
| T3 rows text (every line after the banner) against the built part | 20 Jul: 1613b514b2739be7 SAME; 17 Sep: b68e9e20449f3200 SAME (no 16 Sep part: C13 of 16 Sep computed by rule 16d) |
| T4 stamps | 20 Jul 648,000 rows, 17 Sep 622,080 rows stamped, 0 faults; the stamper refused 2 of 2 planted faults: PASS |
| T5 same bytes | day() twice: 20 Jul d32e8a0eea616b25 twice, 17 Sep 47242ba46a790ea5 twice: SAME. Rows digest EQUAL to edition 1's computed the old way: 20 Jul 7089fdd44a12c2b3, 17 Sep cff50fbf79d3938f (job 6862, 6863 phase 3; the old way gives the recorded T5 0df79375956872e7 of 17 Sep) |
| Breaks of rule 16 (20 Jul) | the coins in the file's order (alphabetical): the rows text stays the same but the rows digest differs: CAUGHT; value read as float: CAUGHT; D's part given as D-1: REFUSED (rule 16a): CAUGHT |
| Measure | 20 Jul: 5.8 s (read 0.4 s, day() 5.4 s), peak 615 MB. 17 Sep: 298 s, of which 294 s computing C13 of 16 Sep (no part), largest worker 7,281 MB. Edition 1: 16.9 GB, about 123 s |
| T1 and T2 | edition 1's day() is imported unchanged: its T1 cases run the same code; T1 again and T2 (edges_check_v14 --card on this card) by runner job, results in hb/DB2.txt |

**Producer edition 4 results (import-only, 6 Oct 2026, runner job 8672, log ${DATA_DRIVE}/judge_scratch/work_E1R/im/JOB8672.log ac14219d61207314; script work_E1R/im/proof_imports_v3.py 76fbd5fae87268c9; the loader on the TEST list work_E1R/im/PE_TEST_V1.tsv 58c87d055d265239; the parts of the finals of 20 and 21 Jul, as the row's argv, 4 workers; peak 4,185 MB).**

| Test | Result |
|---|---|
| 20 Jul | old (prod_COIN_C1_v2.py) = new (prod_COIN_C1_v4.py) = new again: rows digest 7089fdd44a12c2b3, full rows hash 6e370b2326391b46, 648,000 rows, 6.7 to 7.1 s a run; = the final's recorded t5_hash 7089fdd44a12c2b3 |
| 21 Jul | old (prod_COIN_C1_v2.py) = new (prod_COIN_C1_v4.py) = new again: rows digest 74459121d771c59d, full rows hash f38e51357d066f3a, 648,000 rows, 6.7 to 6.8 s a run; = the final's recorded t5_hash 74459121d771c59d |
| The digest of the row | the prover's digest() = digest_rows_v1.py's digest() on every run (12 of 12 EQUAL) |
| The loaded modules | the wrapper, its core, prod_C13_v2 (and for COIN_C3 the COIN_C1 wrapper and core): no prod_C13_v1, no prod_COIN_C1_v1 (workspace check, E1R 21:45Z) |
| T1, T2, T3, T4 | edition 1's rule lines run unchanged (the core differs only by the import lines): edition 3's results above stand |

**Producer edition 4, the pass job (job 8701, exit 0, 123 s; log ${DATA_DRIVE}/judge_scratch/work_E1R/im/JOB8701.log 618684311ccc32a7; the same script work_E1R/im/proof_imports_v3.py 76fbd5fae87268c9 for COIN_C1 and COIN_C3 only; VOLAT_PACKS: the shared folder first, its run folder work_E1R/im/run_8701 last):** VERDICT PASS on 20 and 21 Jul, old = new = new again = the final's t5_hash, the prover's digest = digest_rows_v1 on every run.

INSTALL PASS COIN_C1 prod_COIN_C1_v4.py 5fa4f8e00977a7b8 IMPORT FAST PATH PASS jobs 8701

## Edition 6: its tests (CLK, 7 Oct 2026; job 9102, parts13_t_v1.py 3b38e160fa699f14, 20 Jul, workers 1)

- T1 (the edition against the one before): run_day on the final parts (C13 of 20 Jul r7 and 19 Jul r6, made by prod_C13_v2): the same rows as prod_COIN_C1_v4's.
- T2 (the reason and a planted break): on C13 v3's parts (job 8999's T5 files of 20 and 19 Jul) prod_COIN_C1_v4 refuses them (PartError), prod_COIN_C1_v5 reads them and gives the same rows; the planted break (the editions with a row not consulted) refuses them again: caught.
- T3 (the values): no value changes: T5 gives the body of the final part byte for byte.
- T4 (stamps): job 9102 (t4_speed_v2.py e640348e326d69be): every row of the T5 file through prod_COIN_C1_v5's stamp_rows(): 479,520 rows stamped, 0 refused.
- T5 (byte-identical to the final part, on C13 v3's parts): prod_COIN_C1_v5 written by l0b_write_v2, the banner line apart: 20 Jul 0171b40bd3083748 = volat_l0b/20260720_r7/COIN_C1.tsv.gz (479,521 lines). The T5 file: work_CLK/speed/t5_9102/20260720/COIN_C1.tsv.gz.

INSTALL PASS COIN_C1 prod_COIN_C1_v5.py 4d5813bbdd5a735e T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9102
