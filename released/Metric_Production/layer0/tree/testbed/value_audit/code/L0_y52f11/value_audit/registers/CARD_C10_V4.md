# C10 price_legs: the card (edition 4)

**Edition 4 (CLK for the JUDGE, 7 Oct 2026; FOR CLK 13:48:05Z: C13's speed edition prod_C13_v3 50cb8805e367d376 in force since row 94, whose parts edition 3 refused: its list of C13's editions named prod_C13_v1 and prod_C13_v2 only)** = edition 3 (registers/CARD_C10_V3.md 90a072d46902c433) with only the producer edition: code/prod_C10_v5.py fbf38a2bed1ee9c1 (= prod_C10_v4.py ace19a10e3946800 with ONE change: the editions of C13 whose parts are read are the ones named and every edition of that producer with a row in registers/PRODUCER_EDITIONS.tsv (class _Editions), so no later installed edition of C13 is refused; nothing else). It is its own driver, as edition 3 (style parts, the same argv). No rule, case, setting or value changes: the rows written are edition 3's, byte for byte (C13 v3's parts are C13 v2's, T5 job 8999).


**Edition 3 of the card (LYD for the JUDGE, 6 Oct 2026, board gL; FOR LYD 21:42:06Z, FOR ALL 21:41:50Z and 21:53:22Z): AN IMPORT-ONLY EDITION, no rule changed.** The producer code/prod_C10_v4.py (ace19a10e3946800) is the in-force code/prod_C10_v2.py (e6faa060e5a51ad0, card edition 2) with only its imports changed: it wraps the core code/prod_C10_v3.py (80c3fba8cbb3ea7c), which is code/prod_C10_v1.py (f7b5e8edc14510ed) with ONE line changed, 'import prod_C13_v1 as C13' becomes 'C13 = EL.load("C13")' through code/edition_loader_v1.py (175ef84d1e97c41a), so C13 is the edition in force (prod_C13_v2.py, whose code is prod_C13_v1.py's), never prod_C13_v1.py. Its prover code/prove_C10_v2.py (d62870b6a54a8eeb) is code/prove_C10_v1.py (84ec4fe59d5bd1e1) with only its two imports changed the same way. Why: DB2's import guard (day_build_v36 and v37) stops a member that imports another producer's file that is not its newest row (work_DB2/v36/t1/guard_pairs_1.txt). Proof, THE FAST PATH for an import-only edition (part 5): on 20 and 21 Jul the new wrapper's rows digest equals the in-force edition's on the same inputs, and itself run again (T5). Every other line of this card is card edition 2's.

**Edition 2 (DB2 for the JUDGE, 5 Oct 2026, board 4g, the owner's optimisation: as many producers and days in parallel as the Mac allows).** The producer code/prod_C10_v2.py (e6faa060e5a51ad0) is edition 1 (code/prod_C10_v1.py f7b5e8edc14510ed) IMPORTED UNCHANGED (day(), at(), stamp_rows() and every rule line) with ONE change: where C13's rows come from (rule 20). Edition 1's driver computed C13 again inside the C10 job (C13.day(D, workers=8), then C13's trade rows of D-1 through prove_C10_v1.c13_prev): 24.4 GB and about 74 s for 15.7 s of C10's own compute. Edition 2 reads C13's built parts of D and D-1 (layer 0B). Its rows are the same: the rows text of 20 Jul and 17 Sep equals the built part's (part 5). Every other line of this card is edition 1's.


Producer C10: 99 metrics in 57 settings. Built on C13 minute_price (CARD_C13_V1.md, proven 5 Oct 2026) and on C9's dial rule (CARD_C9_V1.md rule 6): it reads C13's rows of D-1 and D, never a stream. Status: defined, built and tested in one pass (steps 1 to 3, the JUDGE lane, 5 Oct 2026). Built on it: none. No number in this card is measured: the swing sizes 0.25, 0.5 and 1 dial, the 2-hour dial, the four swing points and the last 8 swings are the brief's.

## 1. Purpose and meaning

**What it is.** Each coin's price cut into legs by its swings: a leg ends when price gives back X dials (X = 0.25, 0.5 or 1; the dial is the market's 2-hour width, C9 rule 6) from the leg's extreme. At a minute end e, for the leg still running: its direction, its age, its size in percent, how much of it the close has given back (the pullback share), the shape of the last four swing points (higher highs and higher lows, or lower ones), the swings confirmed today and in all, and (the record's M11) the running leg against the legs completed today: their count and median size, the leg's size against that median, the typical recovered pullback of today's legs and the pullback against it, and the minutes since the last higher low and the last lower high among the last 8 swings. For the market: the share of coins in an up leg and in a big leg, and the medians of the pullback share, of the leg's relative size and of the pullback against the typical. The record's other market metrics are BTC's own values.

**What it is used for.** Is the coin (or BTC, the market's price) in an up or a down leg, how far along, is the leg intact (pullback near 0) or undone (near 1), does the trend's shape hold (structure +1 in a rise, -1 in a fall), and is this leg big or its pullback deep against today's own legs.

**How to read it.**
- leg dir +1: an up leg (its extreme is a high), -1 a down leg. leg age: the minutes since the minute that began the leg (0 at the minute that confirmed the swing before it). leg size pct = 100 x |extreme - start| / start.
- pullback share: 0 = the close at the leg's extreme, 1 = the leg all given back (clipped to 0 and 1); empty NO_RANGE when the leg has no size yet (its extreme is its start).
- swing structure +1: the last two swing highs and the last two swing lows both rise; -1: both fall; 0: otherwise or fewer than two of each.
- The chain starts cold at the first minute of D-1 (an up leg from that minute's close, no swing): swings total counts the swings confirmed since, the record's own way to name an immature leg; a value is never read across a skipped minute as a price.
- m11 values are empty NO_PRIOR_LEG before the first leg completed today, NO_PULLBACK when no completed leg of today had a recovered pullback, NO_SWING when the last 8 swings hold no higher low (or lower high).
- At a fire, every setting shows the last full minute; the chain stepped once more with the 60 s ending at the fire is beside, switched off.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)










**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** The registry's blanks are the swing size X (0.25, 0.5, 1 dial) and the scope (coin or market); the quantity is the leg part. The record's market metrics of the fourteen coin quantities (m6x<X>_mkt_<q>, m6x<X>_m6x<X>_m11_mkt_<q>) are BTC's coin values: they sit with their coin setting, read for BTC.

| Settings (X 0.25, 0.5, 1) | Quantity | Scope | Aggregate | Metrics (<X> 025, 050, 100) |
|---|---|---|---|---|
| S01, S15, S29 | leg dir | coin | +1 up leg, -1 down leg | coin.m6x<X>_leg_dir; m6x<X>_mkt_leg_dir (BTC) |
| S02, S16, S30 | leg age | coin | minutes since the leg began | coin.m6x<X>_leg_age_min; m6x<X>_mkt_leg_age_min (BTC) |
| S03, S17, S31 | leg size pct | coin | 100 x \|extreme - start\| / start | coin.m6x<X>_leg_size_pct; m6x<X>_mkt_leg_size_pct (BTC) |
| S04, S18, S32 | pullback share | coin | the leg given back by the close, 0 to 1 | coin.m6x<X>_pullback_share; m6x<X>_mkt_pullback_share (BTC) |
| S05, S19, S33 | swing structure | coin | +1, -1 or 0 from the last two swing highs and lows | coin.m6x<X>_swing_structure; m6x<X>_mkt_swing_structure (BTC) |
| S06, S20, S34 | swing n today | coin | swings confirmed at the minute ends of D | coin.m6x<X>_swing_n_today; m6x<X>_mkt_swing_n_today (BTC) |
| S07, S21, S35 | swings total | coin | swings confirmed since the chain began | coin.m6x<X>_swings_total; m6x<X>_mkt_swings_total (BTC) |
| S08, S22, S36 | prior legs n | coin | legs completed today | coin.m6x<X>_m11_prior_legs_n; m6x<X>_m6x<X>_m11_mkt_prior_legs_n (BTC) |
| S09, S23, S37 | prior legs median size pct | coin | the median size of today's completed legs | coin.m6x<X>_m11_prior_legs_median_size_pct; m6x<X>_m6x<X>_m11_mkt_prior_legs_median_size_pct (BTC) |
| S10, S24, S38 | leg rel size | coin | leg size / the median of today's | coin.m6x<X>_m11_leg_rel_size; m6x<X>_m6x<X>_m11_mkt_leg_rel_size (BTC) |
| S11, S25, S39 | typical pullback share | coin | the median recovered pullback of today's legs | coin.m6x<X>_m11_typical_pullback_share; m6x<X>_m6x<X>_m11_mkt_typical_pullback_share (BTC) |
| S12, S26, S40 | pullback rel | coin | pullback share / the typical | coin.m6x<X>_m11_pullback_rel; m6x<X>_m6x<X>_m11_mkt_pullback_rel (BTC) |
| S13, S27, S41 | min since higher low | coin | minutes since the last higher low of the last 8 swings | coin.m6x<X>_m11_min_since_higher_low; m6x<X>_m6x<X>_m11_mkt_min_since_higher_low (BTC) |
| S14, S28, S42 | min since lower high | coin | minutes since the last lower high of the last 8 swings | coin.m6x<X>_m11_min_since_lower_high; m6x<X>_m6x<X>_m11_mkt_min_since_lower_high (BTC) |
| S43, S48, S53 | pullback share median | market | the median of the coins' pullback share | m6x<X>_mkt_pullback_share_median |
| S44, S49, S54 | up leg share | market | the share of coins in an up leg | m6x<X>_mkt_up_leg_share |
| S45, S50, S55 | big leg share | market | the share of coins whose leg rel size is over 1 | m6x<X>_m6x<X>_m11_mkt_big_leg_share |
| S46, S51, S56 | leg rel size median | market | the median of the coins' leg rel size | m6x<X>_m6x<X>_m11_mkt_leg_rel_size_median |
| S47, S52, S57 | pullback rel median | market | the median of the coins' pullback rel | m6x<X>_m6x<X>_m11_mkt_pullback_rel_median |

(The settings file names each of the 99 metrics in its row.)

**The scale and the limits.** Filled by the test run (T6): no measured number is written in step 1.

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | From | Days read |
|---|---|---|
| C13 S01 close, S02 high, S03 low, S04 no trade of every roster coin | prod_C13_v1.day() rows, passed as arguments (inputs={'C13': {D-1: rows, D: rows}}) | D-1 (the chain's first day) and D |
| at a fire e: C13's trades rows of every roster coin at e - k x 60 s, k = 0 to 119 (the fire's dial), and at e | prod_C13_v1's Coin (trades_at), called by C10 when no inputs are given | the day of each moment |
| roster | knowledge/roster/ROSTER_<monday>.csv (through C13) | the week of D |

**Outputs**, per setting: for each roster coin (S01 to S42) or the market (S43 to S57), a value at each of the 1,440 minute ends of D and at any moment the caller names: a sign (+1, -1, 0), a count or minutes, or a share or percent rounded once to 12 decimal places; or empty with its reason. With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | C10, C13, their readers and the stamper, each with sha16 |
| source | every file C13 read, each with sha16 |
| as_of | e |
| known_at | the latest known_at of the C13 rows at e of the coin and of the dial's coins; the market: the latest of the coins counted; empty: e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 60 s |
| stale | true when the value is empty because a feed went quiet or thin (C13's TRADES_HOLE or THIN_FEED at e; the market when every coin's reason is one of them) |
| empty_reason | none, or the reason |

- Beside, switched off: at a fire, every setting from the chain stepped once more with C13's 60 s ending at the fire (<setting>.fire_second_off); the market's coverage (<setting>.coverage).
- Empty reasons: NO_ROSTER, NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT, ALL_COINS_EMPTY, NO_RANGE, NO_DIAL, NO_PRIOR_LEG, NO_PULLBACK, NO_SWING.
- Flags: DUPLICATE_ROW, NO_RATE_BASE, BAD_INPUT.

C13's reasons and flags pass through; NO_RANGE as C8's and C9's (a leg with no size); NO_DIAL as C9's (here: before any dial of the chain); BAD_INPUT is also a market flag naming a coin taken out while others count (A1 rule 10). NO_PRIOR_LEG, NO_PULLBACK and NO_SWING are new: the record's M11 NaNs.

## 3. Where the information comes from, and how it is processed

**Source.** C13's rows (CARD_C13_V1.md): close, high and low of the 60 s ending at each minute end, received by it; no trade 1 when the coin is seen with no trade in that window (the price carried, high = low = close); each row with C13's known_at, stale, reason and flags. C10 takes them as arguments (STEP2_BUILD_SKILL_V2) and calls C13 itself only when none are given. The dial is C9's rule 6 computed here on the same rows.

**Processing.** Each line is a requirement; its ruling is in brackets. Every rule runs per coin and per swing size X; the mirror of an up leg is a down leg.
1. The minutes: C13's rows of the coin at the minute ends of D-1 and D, oldest first; a minute C13 has empty is skipped (the chain does not step there); a minute with no trade counts at its carried price [C13 rule 5].
2. The dial at a minute end t: C9 rule 6 at t on the rows given (the median, over the roster coins with one at t, of the 120-minute width pct, a coin's window reading its valued minutes among the 120 minute ends ending at t, within D-1 and D); when it is empty (no coin, or 0) the last dial of the chain is carried; before the chain's first dial no minute is stepped and every value is empty NO_DIAL [the brief: the market's 2-hour dial, carried when absent (DIAL-CARRIED), the step waiting with none (NO-DIAL); C9 O2 A].
3. The cold start: the chain begins at the first minute of D-1 at which the coin has a value and a dial is known: an up leg, its start and its extreme that minute's close, begun and set at that minute; no swing confirmed [the brief: the cold start; OPEN O1].
4. The step at each later minute t, for an up leg with start S and extreme E set at minute tE: (a) when low_t <= E x (1 - X x dial_t / 100), E is confirmed a swing high (its price E, its minute tE) and the leg ends; a down leg begins at t: its start E, its extreme the lowest low of the minutes after tE up to t, set at the first of them with that low; (b) else, when high_t > E, the extreme becomes high_t, set at t. For a down leg: (a) high_t >= E x (1 + X x dial_t / 100) confirms E a swing low and an up leg begins at t from E, its extreme the highest high of the minutes after tE up to t; (b) else a low_t < E becomes its extreme [the brief's swing rule; OPEN O3].
5. leg dir = +1 for an up leg, -1 for a down leg; leg age = (e - the minute the leg began) / 60 s; leg size pct = 100 x |E - S| / S [the brief's UNIT line].
6. pullback share = (E - close) / (E - S) for an up leg, (close - E) / (S - E) for a down leg, clipped to [0, 1]; empty NO_RANGE when E = S [the brief].
7. swing structure, from the last two confirmed swing highs H1 then H2 and the last two confirmed swing lows L1 then L2: +1 when H2 > H1 and L2 > L1, -1 when H2 < H1 and L2 < L1, 0 otherwise or with fewer than two of either [the brief].
8. swing n today = the swings confirmed at the minute ends of D up to e (00:00 included); swings total = the swings confirmed since the chain began [the brief: m6_swing_n_today, m6_swings_total].
9. The recovered pullback: after each minute's step the running leg's pullback p (rule 6; 0 when E = S); the leg's run is the deepest p since its extreme was last set (or since it began); when a new extreme is set at t, a run above 0 is recovered (the leg's recovered pullback is the largest recovered) and the run restarts with p at t; a leg that begins at t starts its run with its p at t; a leg that ends keeps its recovered pullback, never its last run (the pullback that ends a leg is the reversal) [the brief: m6_leg_v3, pb_run and pb_recovered].
10. Today's completed legs: the legs that ended at minute ends of D up to e, each with its size pct at its end and its recovered pullback or none. prior legs n = their count; prior legs median size pct = the median of their sizes; empty NO_PRIOR_LEG when there are none [the brief: m11].
11. leg rel size = leg size pct / prior legs median size pct; empty NO_PRIOR_LEG when there are none or their median is 0 [the brief].
12. typical pullback share = the median of the recovered pullbacks of today's completed legs that have one; empty NO_PULLBACK when none has; pullback rel = pullback share / typical pullback share, empty with the pullback share's reason when that is empty, else NO_PULLBACK when the typical is empty or 0 [the brief].
13. min since higher low: among the last 8 confirmed swings (highs and lows, in the order confirmed), the latest swing low higher than the swing low before it among the 8: (e - its minute) / 60 s; empty NO_SWING when none; min since lower high the mirror (a swing high lower than the swing high before it) [the brief: the last 8 swings].
14. Every quotient exact (the dial too), rounded once to 12 decimal places, half up, a tie away from zero; a median from the exact values [C8 O1].
15. A coin's value at e is empty with C13's reason when C13 is empty at e (stale as C13's), NO_DIAL before the chain began; its flags are those of C13's row at e (DUPLICATE_ROW, NO_RATE_BASE); its known_at the latest known_at of C13's rows at e of the coin and of the coins the dial reads [A1 rule 10, S4].
16. The market (per X): S43, S48, S53 the median of the coins' pullback shares; S44, S49, S54 the share of the coins with a leg (a leg dir) in an up leg; S45, S50, S55 the share of the coins with a leg rel size whose leg rel size is over 1 [OPEN O4]; S46, S51, S56 the median of the leg rel sizes; S47, S52, S57 the median of the pullback rels; over the coins with a value, the median as C8's; the coverage beside; empty with the coins' common reason, else ALL_COINS_EMPTY, stale when every reason is stale, flags of the coins counted and BAD_INPUT:<coin> for a coin out on a bad row [the brief: the market's shares and medians; A1 rules 8, 10].
17. At a fire e, every setting gives the last full minute; beside, switched off, the chain through the last minute end strictly before e, stepped once more with C13's 60 s ending at e under the dial of the windows ending at e (C9 rule 14): at a fire exactly at a minute end the two are the same [A1 rule 12].
18. The coins are the roster of D's week, read for D-1's minutes too, by their Binance symbols; a coin off the roster is ignored; a changed file stops the run (C13 rule 17) [A1 rules 14, 15].
19. The day call: every setting at each of the 1,440 minute ends of D; the inputs are C13's day rows of D-1 and D [A1].
20. C13's rows from its built parts (edition 2, board 4g): (a) a part is used only when its banner names producer C13 and prod_C13_v1.py or prod_C13_v2.py (no code line differs) and the sha256 of its whole text equals the text_sha16 of the manifest part beside it (parts/C13.manifest.tsv), else REFUSED; (b) the rows of the names index() reads (S01, S02, S03) are restored exactly as C13 gave them: as_of and known_at int, value Decimal (the writer wrote str of the Decimal), stale True for 1, the empty reason or None, the flags string; (c) D: every such row of D's part; D-1: the rows of D-1's part at the 1,440 minute ends of D-1 of every coin of D's roster; (d) a coin of D's roster with not exactly 1,440 such rows in D-1's part (a roster change), another symbol in D-1's roster, or no D-1 part: its D-1 rows computed as edition 1 did (prove_C10_v1.c13_prev on the packs of D-1); (e) the manifest names each part read (file and text sha16, C13's edition) and the files (d) read; the rows of day() do not depend on it [the owner 5 Oct 19:0xZ, the JUDGE DB2_V4 ruling 3: never change a producer's output].

**OPEN choices** (the recommended one first, applied; the JUDGE rules in this lane):
- O1 Where the chain begins. A (applied): cold at the first minute of D-1 with a value and a dial: every day is built from D-1 and D alone, the same inputs giving the same rows, swings total naming how mature the chain is. B: the record's way, one chain carried day to day from a fixed first day (20 Jul in the record), the state at D-1's end an input of D: a day's values then depend on every day before it.
- O2 The dial: C9 O2 (A at e, applied; B at e - 60 s).
- O3 A minute that both passes the extreme and reverses. A (applied): the reversal is tested first, against the extreme as it stood before the minute (inside one minute the order of the high and the low is unknown: a swing is never confirmed by its own minute's range). B: the extreme first extends with the minute's high, the reversal then tested against it.
- O4 big leg share. A (applied): a leg rel size over 1, the running leg bigger than the median leg completed today (1 is the ratio's own unit: no number is added); B: not produced until the owner names its bar (the brief names the metric, not its rule).

## 4. Edge cases

Each case is a small planted input and its exact answer, in the grammar of code/plant_Q1_v2.py (plant_Q1_v1 with the items px, a coin's background trades at a level over a span, and band, a high and a low inside each minute of a span), read through C13 (D-1 and D) and then C10. Roster BTC, ETH and SOL, m = 12:00 of 21 Aug 2026, the answer for BTC, unless said otherwise. "The minute m - k at p": BTC's trades of the minute ending k minutes before m all at p (px over its seconds 1 to 59). THE DIAL of every case unless said otherwise: ETH and SOL have one band minute (high 101, low 99, close 100) every 100 minutes from the first minute of D-1, flat at 100 otherwise, so every 120-minute window of theirs has width 2 and the dial (the median of three coins, two at 2) is 2 at every minute: a swing needs 0.5 percent at X 0.25, 1 percent at X 0.5, 2 percent at X 1. BTC is flat at 100 unless planted, its chain beginning at 00:00 of D-1 (2,160 minutes before m) as an up leg from 100. ETH and SOL at m (X 0.25 and 0.5): an up leg from 99 begun at 11:01, extreme 100, age 59, pullback 0, 14 legs completed today (7 of 1.0101 percent, 7 of 1 percent: median 1.005050505051), leg rel size 1.005025125628, no recovered pullback.

THE PATH P of BTC (the record's fixture, dial 2): the minutes m - 10 to m at 101, 103, 102.5, 101.9, 101, 100.5, 101.6, 102, 104, 102.9 and 103.95. At X 0.5 (and X 0.25, the same swings): the swing high 103 (m - 9) confirmed at m - 7, the low 100.5 (m - 5) at m - 4, the high 104 (m - 2) at m - 1, the low 102.9 (m - 1) at m; at m an up leg from 102.9 begun at m, extreme 103.95; four legs completed today, of 3, 2.4272, 3.4826 and 1.0577 percent (median 559/206). At X 1: the high 103 confirmed at m - 5, the low 100.5 at m - 2; at m an up leg from 100.5 begun at m - 2, extreme 104.

**Shared: the input cases of a producer built on another (C13 is the input), with C10's answers:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| N1a | input empty at e: NO_FILE | BTC's trades file of D missing | S01 empty NO_FILE, not stale; S43 0, S44 1, coverage 2 (ETH and SOL) |
| N1b | input empty: TRADES_HOLE | BTC's trades stop at -61 | S01 empty TRADES_HOLE, stale; S43 0 |
| N1c | input empty: THIN_FEED | BTC thin | S01 empty THIN_FEED, stale |
| N1d | input empty: BAD_INPUT | a BTC trade of unknown side at -30 | S01 empty BAD_INPUT; S43 0 flagged BAD_INPUT:BTC |
| N1e | input empty: ALL_COINS_EMPTY | BTC and SOL's trades stop at -61, ETH thin | S43 and S44 empty ALL_COINS_EMPTY, stale |
| N1f | input empty: NO_ROSTER | no roster file | every setting empty NO_ROSTER |
| N2 | the input with no range | BTC flat | X 0.25: S01 1, S02 2160, S03 0, S04 empty NO_RANGE, S05 0, S06 0, S07 0, S08 0, S09 and S10 empty NO_PRIOR_LEG, S11 empty NO_PULLBACK, S12 empty NO_RANGE, S13 and S14 empty NO_SWING |
| N3a | the floor: exactly at the swing | the minute m - 3 at 102, m - 2 to m at 100.98 (102 x 0.99) | X 0.5: S15 -1, S16 2, S17 1, S18 0, S20 1, S22 1, S23 2, S24 0.5; X 1: S29 1, S32 0.51 |
| N3b | the floor: just short of it | m - 3 at 102, m - 2 to m at 100.99 | X 0.5: S15 1, S16 2160, S18 0.505, S20 0 |
| N4 | a chain across 00:00 | m = 00:30; the minutes 23:30 to 23:44 of D-1 at 102, 23:45 to 00:09 at 100.9, 00:10 to 00:30 at 102.1 | X 0.5: S15 1, S16 20, S17 1.189296333003, S18 0, S20 1 (the swing of 23:45 is D-1's), S21 2, S22 1, S23 1.078431372549, S24 1.102802054239, S27 and S28 empty NO_SWING |
| N5 | the read at a fire | P; a trade at +20 s at 106; a fire at +30 | the last full minute: S15 1, S16 0, S18 0; beside, the chain stepped with the 60 s ending at the fire (high 106, low 100, close 100): S15 -1, S16 0, S17 3.799903799904, S18 0 |
| N5b | a fire exactly at m | P; a fire at +0 | S15 1; beside 1 |
| N6 | too little history | BTC's trades file of D-1 missing | the chain begins at 00:01 of D: S01 1, S02 719, S07 0, each flagged NO_RATE_BASE:BTC |
| N7 | a coin unseen | P; SOL's trades stop at -61 | at m the dial is the median of BTC's 3.848 and ETH's 2, 2.924: no swing at m (X 0.5): S15 -1, S18 0.954545454545, S20 3; S49 0.5 (BTC down, ETH up) |
| N8 | an input after e | P; a trade at -0.5 s at 90 received at +5 s | S15 1, S17 1.020408163265: unchanged |

**C10's own cases:**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file | BTC's trades file of D changed after the expected list | every setting REFUSED, nothing written |
| E301 | the path, every coin setting | P | X 0.25 and X 0.5: leg dir 1, age 0, size 1.020408163265, pullback 0, structure 1, swing n today 4, swings total 4, prior legs 4, their median size 2.71359223301, rel size 0.376035924209, typical and pullback rel empty NO_PULLBACK, min since higher low 1, min since lower high empty NO_SWING; X 1: 1, 2, 3.482587064677, 0.014285714286, 0, 2, 2, 2, 2.71359223301, 1.283386288593, NO_PULLBACK, NO_PULLBACK, NO_SWING, NO_SWING; S15 known_at -0.95 |
| E302 | a falling structure | the minutes m - 10 to m at 99, 97, 97.5, 98.1, 98.5, 97.5, 96, 97, 97, 97, 97 | X 0.5: S15 1, S16 3, S17 1.041666666667, S18 0, S19 -1 (highs 100, 98.5; lows 97, 96), S20 4, S22 4 (one of size 0: the flat leg begun on D-1), S23 2.042231409284, S24 0.510062993807, S27 empty NO_SWING, S28 6 |
| E303 | the pullback clipped | m - 5 to m - 1 at 100.5, m at 99.6 | S18 1 and S32 1 (1.8 clipped); S01 -1 (at X 0.25 the swing comes) |
| E304 | the order inside one minute | m - 1 at 102; the minute m with high 103, low 100.9, close 101.5 | X 0.5: the swing is the extreme before the minute, 102: S15 -1, S16 0, S17 1.078431372549, S18 0.545454545455 |
| E305 | a skipped minute | m - 5 to m - 3 at 100.5, m - 2 at 99 with a trade of unknown side (C13 empty there), m - 1 at 100.5, m at 99.6 | X 0.5: S18 1, S20 0 (the 99 of m - 2 is never read) |
| E306 | a recovered pullback | m - 10 at 102, m - 9 at 101.5, m - 8 at 103, m - 7 at 101.9, m - 6 at 101.5, m - 5 to m at 101.8 | X 0.5: S15 -1, S16 7, S17 1.456310679612, S18 0.2, S20 1, S22 1, S23 3, S24 0.485436893204, S25 0.25 (the dip to 101.5, recovered at 103), S26 0.8, S27 and S28 empty NO_SWING; S48 0, S49 0.666666666667, S50 0.666666666667, S51 1.005025125628, S52 0.8 (BTC alone has a pullback rel) |
| E307 | the last 8 swings | m - 11 to m at 101, 97, 100, 98, 100, 97.8, 100, 97.6, 100, 97.4, 100, 100 | X 0.5: ten swings; the one higher low (98 over 97) is outside the last 8: S27 empty NO_SWING, S28 empty NO_SWING, S19 0, S20 10, S21 10, S15 1, S16 1 |
| E309 | the dial carried | ETH and SOL's band minutes end 6 hours before m; m - 3 at 102, m - 2 to m at 100.99 | the dial empty since 4 hours before m, 2 carried: X 0.5: S15 1, S18 0.505 (no swing) |
| E310 | no dial | roster BTC alone, flat | S01 empty NO_DIAL, not stale |
| E312 | a leg rel size exactly 1 | m - 6 at 103, m - 5 at 101.9, m - 4 to m at 99.91 | X 0.5: S24 1 (3 over the median 3); S50 0.666666666667 (1 is not over 1) |
| E313 | a flag counted | P with its trade of -30 s written twice (one id) | S15 1 and S48 0, flagged DUPLICATE_ROW:BTC |
| E315 | off the roster | an XRP trade at -0.5 s | no XRP row |
| E316 | a full day | a whole day | 1,440 rows of S01 per coin and of S43 |

## 5. Test cases (run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as real files (code/plant_Q1_v2.py, a new folder per run on the SSD), read through prod_C13_v1.py (D-1 and D) and then prod_C10_v1.py: day() for a case read at m, at() for a case read at a fire | every setting the case is about gives its exact answer, flags, stated stamps and stated variants; a changed file stops the run |
| T2 Two readings | each case through the independent reading code/oracle_C10_v1.py (C13's reading oracle_C13_v3.py, then C10's rules; edges_check_v14.py --card, before building) | it equals the hand answer |
| T3 Real day | 17 Sep 2026: every setting at every minute end, the coin settings of the 48 coins and the market | every value equals the independent reading on the day's rows (oracle_C10_v1.py on C13's trades reading of every roster coin, 16 and 17 Sep, from packs of its own, on the runner); every difference explained to the row |
| T4 Stamps and empties | every value of T3's day() | the 8 stamps filled; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of |
| T5 Same bytes | day() of 17 Sep run twice | the same hash |
| T6 Levels | from T3 | the scale written into part 1 (a later edition) |

**Edition 2 results (5 Oct 2026, runner jobs 6842 and 6843, test roots work_DB2/opt/c10v2_<D>_<job>).**

| Test | Result |
|---|---|
| T3 rows text against the built part | 20 Jul: edition 2 62694f558135a228, the built part (edition 1) 62694f558135a228: SAME (C13 parts of 20 and 19 Jul read, text 093f4ce6c9d922ef and 4b6fbe8e7aa9e41e as their manifests; 4 coins of 20 Jul's roster not in 19 Jul's part computed by rule 20d). 17 Sep: 065724bdb106a8fb SAME (no 16 Sep part: the 48 coins' D-1 rows computed by rule 20d) |
| T4 stamps | 20 Jul: 3,067,200 rows stamped, 0 faults, the stamper refused 2 of 2 planted faults: PASS |
| T5 same bytes | day() twice: 20 Jul 2be98b9664fb2569 twice, 17 Sep e72bc4a2c55f8a98 twice: SAME. The rows digest (manifest left out) 20 Jul c99fefa4441a490b, 17 Sep 159a2dfc37b2722e; the full digest differs from edition 1's (17 Sep recorded b5a327b79e6b5eb8) only by the manifest text, which names the parts read (rule 20e): FOR JUDGE 5 Oct 19:5xZ |
| Breaks of rule 20 (20 Jul) | value read as float: CAUGHT; stale inverted: CAUGHT; D-1 window 1,439 minute ends: CAUGHT |
| Measure | 20 Jul: 11.6 s (read 0.9 s, day() 10.7 s), peak 1,308 MB in the run, 2,170 MB with the write (edition 1: 24.4 GB, about 74 s). 17 Sep: 82.9 s, of which 73.6 s computing the 48 coins' D-1 rows (no 16 Sep part), largest worker 4,640 MB |
| T1 and T2 | edition 1's day() is imported unchanged: its T1 cases run the same code; T1 again through edition 2 and T2 (edges_check_v14 --card on this card) filed as runner jobs, results in hb/DB2.txt and work_DB2/OPT_REPORT_V1.md |

**Card edition 3 results: THE FAST PATH for an import-only edition (6 Oct 2026; runner jobs 8667 (20 Jul) and 8651 (21 Jul), both exit 0; first runs 8623, 8649, 8657).** Recipe, each run in its own process, workers 1, on the finals' inputs (volat_l0b/<D>/C13.tsv.gz and the day before's, and the packs of the final's own job: work_DB2/20260720/links_C10_7028, work_DB2/20260721/links_C10_7030_r2; on 20 Jul 4 coins' D-1 rows are computed from packs, rule 17d): run_day of the in-force edition, of the new wrapper, and of the new wrapper again; the rows digest is the build's T5 (the digest of run_day's rows, the manifest left out, day_build_v35 line 1719).

| Day | in-force | new | new again | rows | the final's recorded t5_hash | record |
|---|---|---|---|---|---|---|
| 20 Jul (job 8667) | 0bdae80b292a6220 | 0bdae80b292a6220 | 0bdae80b292a6220 | 3,067,200 | df2c03ff59282bde | DIFFERENT |
| 21 Jul (job 8651) | bcdbfeca306e56a4 | bcdbfeca306e56a4 | bcdbfeca306e56a4 | 3,067,200 | bcdbfeca306e56a4 | EQUAL |

The final's recorded t5_hash of 20260720 differs from the in-force edition's own digest today, in-force and new alike, on the final's C13 parts and packs (also with the 19 Jul C13 part of 00:03Z, job 8657): the in-force code no longer reproduces that record; the import-only change is equal to the in-force edition, which is what this proof asks; the cause of the old record is open (FOR JUDGE in LYD's heartbeat). Modules loaded by the new wrapper: prod_C10_v4, prod_C10_v3, prove_C10_v2 (when rule 17d computes) and prod_C13_v2 only. Measure (job 8667, 20 Jul): 25.3 s, peak 1,346 MB, as the in-force edition.
T1, T2, T3 and T4 are card edition 2's: every rule line is the same code.

INSTALL PASS C10 prod_C10_v4.py ace19a10e3946800 IMPORT FAST PATH PASS jobs 8667,8651

## Edition 4: its tests (CLK, 7 Oct 2026; job 9102, parts13_t_v1.py 3b38e160fa699f14, 20 Jul, workers 1)

- T1 (the edition against the one before): run_day on the final parts (C13 of 20 Jul r7 and 19 Jul r6, made by prod_C13_v2): the same rows as prod_C10_v4's.
- T2 (the reason and a planted break): on C13 v3's parts (job 8999's T5 files of 20 and 19 Jul) prod_C10_v4 refuses them (PartError), prod_C10_v5 reads them and gives the same rows; the planted break (the editions with a row not consulted) refuses them again: caught.
- T3 (the values): no value changes: T5 gives the body of the final part byte for byte.
- T4 (stamps): job 9102 (t4_speed_v2.py e640348e326d69be): every row of the T5 file through prod_C10_v5's stamp_rows(): 2,280,960 rows stamped, 0 refused.
- T5 (byte-identical to the final part, on C13 v3's parts): prod_C10_v5 written by l0b_write_v2, the banner line apart: 20 Jul b5e6ced63ab8d944 = volat_l0b/20260720_r7/C10.tsv.gz (2,280,961 lines). The T5 file: work_CLK/speed/t5_9102/20260720/C10.tsv.gz.

INSTALL PASS C10 prod_C10_v5.py fbf38a2bed1ee9c1 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9102
