# D1 ofi_top: the card (edition 4)

**Edition 4 (LAYERS, 15 Oct 2026, PAPER F258; ARCH 15 Oct 01:06:07Z (rule 18), EDGE1 00:52:51Z, FAILURES_V7 152 and 159)** = edition 3 (registers/CARD_D1_V3.md 4a05b7fcd813aa6a) with only the producer edition code/prod_D1_v6.py 66d634cc8e2c7ecc (the home L0_y52f11) and ONE RULE, rule 18, THE ROW IN FORCE: a value of no event (0) only when the row in force before the window is good and has a level on both sides; else EMPTY with that row's reason: BAD_INPUT for a bad row, NO_LEVELS for a row with no level on one side (bid price 0 or ask price 0). A window that holds a row with no level on one side gives EMPTY NO_LEVELS: never 0, never a number from one side. The first failing reason, in this order: NO_FILE, BOOK_HOLE, BAD_INPUT, NO_LEVELS. Empty reasons: NO_ROSTER, NO_FILE, BOOK_HOLE, BAD_INPUT, NO_LEVELS. Every other coin and minute as edition 3. Edition 3's text follows.

# D1 ofi_top: the card (edition 3)

**Edition 3 (CLK for the JUDGE, 7 Oct 2026; board spC; FOR CLK 11:05:18Z, 12:31:06Z, 12:52:20Z and 13:01:23Z, SPEED: the same values from less memory and less CPU)** = edition 2 (registers/CARD_D1_V2.md 697e9d30bd7e1b77) with only the producer edition and the day driver: code/prod_D1_v4.py e872b4bf0ad5d0d0 (= prod_D1_v2.py 646ce6173c7d3a78 through the draft edition prod_D1_v3.py bdfcf507a1d3bf07, never installed) on code/pool_budget_v2.py 387efcfaa653891e, and the driver work_CLK/drivers/drive_l0b_D1_v4_day.py fb2c734aada3fc22 (= the driver in force drive_l0b_D1_v2_day.py 935beafcf21ffc0d with only the edition and day(..., budget_mb=2500), workers 8 as before). Memory (v3): the Book reads D-1 and lets its pack go (its tail copied) before it reads D; the flows made with fewer arrays alive at once (each input column dropped once used, in-place subtraction, no reordering copy when the stamps are already in order); the coins run through pool_budget_v2 (heaviest first, at most 2,500 MB of expected peaks at once, one coin per process). CPU (v4): Book.ev_all gives the values of all the points of a setting at once (the needed files and the seen rule by arrays; each window's rows by two searches over all the ends; their sums, the latest arrival and the bad and repeated marks by one reduction each over the windows' row ranges; a window holding a row received after its end, or ending at the last row, read by ev() itself as before), and a window asked by two settings (the same W at the same points) is read once. No rule, case, setting or value changes: the rows written are edition 2's, byte for byte (part 5, edition 3's tests).


Producer D1: 10 metrics in 10 settings. Stream: book_ticker (Binance USDT-margined futures, its bookTicker channel, through Tardis), with quotes beside, switched off (the JUDGE's ruling: book_ticker is the top of the book for C1, C3, C4, C6, C12, C13, D1, D2 and Y1, quotes beside; SOURCE_SPEC_book_ticker_V2 O1 A). The brief names the stream quotes: the ruling replaces it. Status: edition 1 defined and built (L0B_EDITIONS_V24); edition 2 built and tested, 6 Oct 2026 (part 5). Written from BRIEF_D1_V1.md (its section 6 ignored), SOURCE_SPEC_book_ticker_V2.md and SOURCE_SPEC_quotes_V2.md, nothing else; the example is A1 (CARD_A1_V3.md). Edition 1 (5 Oct 2026) is the earlier agent's draft of 4 Oct (22:24 to 23:05 UTC, $HOME/work_Q4/D1_c1.md to D1_c4a.md) made exact: the stamp-less row (rule 1, O6), the file order (O7), the seen rule in whole microseconds (rule 6), the ratio's zero and ties (rule 5), and the plant grammar of plant_Q4_v1.py.

Edition 2 (6 Oct 2026, CLK for the JUDGE lane, board p4, PAPER F258) = edition 1 with ONE change, rule 16, THE CLOCK: ) on the one clock (the JUDGE's one-clock rule, FOR CLK 14:10:50Z: one 5-second base grid aligned to 00:00:00 UTC, every step a multiple of it, every as_of on it); the list of record registers/METRIC_CLOCK_FIFTHS_V2.tsv (f0d591017d6df718): S01, S02, S06 and S07 every 5 s, S03 and S08 every 30 s, with their variants, the rest at the minute ends. Settings SETTINGS_D1_V2.tsv (299597cafc3fe2b7: V1 with the column step_s); producer prod_D1_v2.py (646ce6173c7d3a78 = prod_D1_v1.py abd31664c1bc520c with only rule 16's lines, marked '# M:r16..'). No value at a minute end changes: every minute end is a step of every clock, its row is edition 1's; at(e) is unchanged. Cases E48 to E56 (part 4); the tests in part 5.

## 1. Purpose and meaning

**What it is.** The order flow at the top of the book of one coin in a window ending at a moment e: the dollars that came to or left the best bid and the best ask, each signed by the side it helps (bids added or asks taken away help the buyers; bids taken away or asks added help the sellers), summed over every change of the top in the window. Two forms: the ratio (the net flow over the gross flow, from -1 to +1) and the gross (every dollar that moved at the top, whatever its sign, in whole dollars).

**What it is used for.** Is the top of the coin's book being bought into or sold into now, and how busy is it. Nobody reads it today: the brief finds no reader for any of the 10 metrics. Nothing is built on it.

**How to read it.**
- Ratio +1: every dollar that moved at the top helped the buyers; -1: every dollar helped the sellers; 0: the two sides balanced, or nothing moved (then the gross is 0 too). A ratio is read with its gross: 0.9 on 300 dollars is not 0.9 on 3,000,000 dollars.
- Gross 0 = the book was seen through the window and its top did not change. Empty = the book was not seen, or a row could not be read; the reason says why. Never read empty as 0.
- The 1 s and 5 s windows are thin: on a slow coin many of them hold no change (ratio 0, gross 0); a 1 s window at a minute end holds only the rows received by the minute end.
- At a fire every setting reads the window ending at the fire moment.
- The scale (what a big gross is per coin) is filled by the test run (T6): no measured number is written in step 1.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)






**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Every metric of the brief is in exactly one setting.

| Setting | Form | Window | Scope | Read at | Stream | Metrics |
|---|---|---|---|---|---|---|
| S01 | ratio | 1 s | coin | fire second | book_ticker | EF.ef_ofi_1s |
| S02 | ratio | 5 s | coin | fire second | book_ticker | EF.ef_ofi_5s |
| S03 | ratio | 30 s | coin | fire second | book_ticker | EF.ef_ofi_30s |
| S04 | ratio | 60 s | coin | fire second | book_ticker | EF.ef_ofi_60s |
| S05 | ratio | 120 s | coin | fire second | book_ticker | EF.ef_ofi_120s |
| S06 | gross | 1 s | coin | fire second | book_ticker | EF.ef_ofi_gross_1s |
| S07 | gross | 5 s | coin | fire second | book_ticker | EF.ef_ofi_gross_5s |
| S08 | gross | 30 s | coin | fire second | book_ticker | EF.ef_ofi_gross_30s |
| S09 | gross | 60 s | coin | fire second | book_ticker | EF.ef_ofi_gross_60s |
| S10 | gross | 120 s | coin | fire second | book_ticker | EF.ef_ofi_gross_120s |

**The scale and the limits.** Filled by the test run (T6).

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| book_ticker, USDT perpetual | book_ticker_<SYMBOL>_<YYYY-MM-DD>.csv.gz, through prod_reader_book_ticker_v2.py | D; D-1 (needed when e - W - 30 s is before 00:00 of D, rule 8) |
| quotes, USDT perpetual (beside, switched off) | quotes_<SYMBOL>_<YYYY-MM-DD>.csv.gz, through prod_reader_quotes_v2.py | the same |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of D |
| the moment e | each minute end of D, or a moment the caller names (a fire) | |

Store: Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures (paths_v1.STORE); packs in packs/book_ticker_v2 and packs/quotes_v2 (the readers').

**Outputs**, per setting, for each roster coin: a value at each step of the setting's own clock in D (rule 16, edition 2: S01, S02, S06 and S07 every 5 s, 17,280 a day, 00:00:00 to 23:59:55; S03 and S08 every 30 s, 2,880 a day; the others at the 1,440 minute ends of D, 00:00 to 23:59) and at any moment e the caller names. A ratio is a decimal from -1 to +1 written with exactly 6 decimals (1.000000, -0.004975, 0.000000); a gross is a whole number of dollars; or the value is empty with its reason. With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | D1, its readers and stamper, each with sha16 |
| source | every file read, each with sha16 |
| as_of | e |
| known_at | the latest arrival of the window's events (an event arrives with the later of its two rows), else e; e for an empty value |
| age_at_entry | at a fire: the fire moment less as_of |
| max_staleness | 30 s (the stream's normal gap, SOURCE_SPEC_book_ticker_V2 O2) |
| stale | true exactly when the value is empty BOOK_HOLE (the book went silent) |
| empty_reason | none, or the reason |

- Beside, switched off: each setting on the quotes stream ('<setting>.quotes_off', the JUDGE's ruling: book_ticker is the top for D1, quotes beside; V-QUOTES in the edge cases); each setting with the book seen at e only ('<setting>.seen_at_e_off', OPEN O2 B; V-SEEN_AT_E).
- No market setting: D1 is per coin only.
- A1's empty reasons that pass through: NO_ROSTER, NO_FILE, BAD_INPUT. A1's TRADES_HOLE and THIN_FEED do not apply (D1 reads no trades), nor ALL_COINS_EMPTY (no market). One new reason, for a case A1 has no name for: BOOK_HOLE, the book stream silent longer than its normal gap at some moment the value needs.
- Empty reasons: NO_ROSTER, NO_FILE, BOOK_HOLE, BAD_INPUT.
- Flags: DUPLICATE_ROW.
- A flag of a coin-only producer has two states, counted (E33) and beside an empty value (E38, no flag); "left out while others count" is a market's state and does not arise.

## 3. Where the information comes from, and how it is processed

**Source.** Tardis CSV files of Binance USDT-margined futures, book_ticker (SOURCE_SPEC_book_ticker_V2.md, quoted word for word there):
- a row is one message of Binance's bookTicker channel, pushed on any change of the best bid or ask price or quantity (Q-B1, Q-T2);
- timestamp = the message's event time E (Q-N1), local_timestamp = the arrival at Tardis (Q-T2); the file of a day is cut by arrival, its rows in arrival order (F4: no stamp goes back in file order on the 6 days);
- bid_price, bid_amount, ask_price, ask_amount: the best bid and ask, each a price in USDT and the amount resting at it in the coin (Q-T2); its dollars are price x amount, exact in the reader;
- the reader keeps every value as an exact integer at the file's scale and marks a bad row (why 1 FIELDS, 2 STAMP, 3 NOT_NUMBER, 4 NOT_POSITIVE, 5 EMPTY_SIDE, 6 CROSSED; a row of why 1 or 2 has no stamp, -1) and a repeated row (dup: the row and the row before it in the same file good and equal in all six numbers), never dropping one.

The files are read only through prod_reader_book_ticker_v2.py; the quotes beside only through prod_reader_quotes_v2.py (the same eight columns).

**Processing.** Each line is a requirement; its ruling is in brackets. [x] is 1 when x holds, else 0. Times are whole microseconds.
1. Rows: the coin's book_ticker rows of D-1 (when its file is there) and D, in file order, D-1's file first [O7 A]. A row has a stamp t, an arrival a and a top P^b, q^b, P^a, q^a, exact; the two days are brought to one scale. A row is bad when the reader marks it [SOURCE_SPEC_book_ticker_V2 O4 A]. A row with no stamp (why 1 or 2) takes the stamp and the arrival of the row before it in file order; the first row read, with no stamp, is in no window [O6 A].
2. Events: an event is a row n of the rows read with the row before it in file order, n-1 (D-1's last row before D's first). Its stamp is row n's; it is received at the later arrival of the two rows. Its flows in dollars, each level at its own price:
   - bid: b = [P^b_n >= P^b_n-1] P^b_n q^b_n - [P^b_n <= P^b_n-1] P^b_n-1 q^b_n-1
   - ask: a = [P^a_n >= P^a_n-1] P^a_n-1 q^a_n-1 - [P^a_n <= P^a_n-1] P^a_n q^a_n
   - net = b + a; gross = |b| + |a| [O3 A]. A row that repeats the top gives 0. The first row read has no event. [Cont, Kukanov and Stoikov's order flow imbalance of the best bid and ask, in dollars (O4 A); SOURCE_SPEC_book_ticker_V2: a producer summing flow reads every row]
3. The window of W seconds ending at e: the events stamped after e - W and up to e, and received by e [A1 rule 1].
4. Gross form: the window's gross sum, exact, rounded once to the whole dollar, half up [A1 rule 2].
5. Ratio form: the window's net sum over its gross sum, exact, rounded once to 6 decimals, half up (a tie goes away from 0), written with 6 decimals; 0.000000 when the gross sum is 0 [O1 A] and when the ratio rounds to 0 (never -0.000000).
6. Seen: the book is seen at a moment u when a row of the rows read (good or bad) is stamped in [u - 30 s, u] and received by u. The value is empty BOOK_HOLE unless the book is seen at every moment of [e - W, e] [O2 A; the normal gap 30 s, SOURCE_SPEC_book_ticker_V2 O2 A]. Beside, switched off: seen at e only ('.seen_at_e_off', O2 B).
7. The value is empty BAD_INPUT when an event of the window has a bad row, as row n or as the row before it [as A1 rule 4; O6 A].
8. Files: D's file is always needed; D-1's when e - W - 30 s is before 00:00:00 of D. A needed file missing, or only a .part file, makes the value empty NO_FILE. A file with only its header, or an empty gzip, is there and has no rows [as A1 rules 5 and 13].
9. The first failing reason, in this order: NO_FILE, BOOK_HOLE, BAD_INPUT [as A1 O4].
10. Stamps: known_at = the latest arrival of the window's events, else e; e for an empty value; stale = true exactly when the value is empty BOOK_HOLE; max_staleness 30 s [A1 S4, O5 A].
11. A repeated row (the reader's dup) is an event of flow 0 and counts; the value is flagged DUPLICATE_ROW:<coin> when such an event is in the window. An empty value carries no flag [as A1 R3, O8].
12. day(D) gives the 1,440 minute ends of D, 00:00 to 23:59 (edition 2: each step of the setting's own clock, rule 16); the value at 00:00 is the window ending at 00:00:00 of D, read from D-1. at(e): every setting is a fire-second setting, its window ends at e [A1 rules 12, 13]. One function gives both.
13. Roster: the coins of the week's roster file, read by their Binance symbols (PEPE is read as 1000PEPEUSDT); a coin off the roster is ignored; without a roster file every value is empty NO_ROSTER [A1 rules 8, 14].
14. Every file is checked against its expected sha16; a changed file stops the run and nothing is returned [A1 rule 15].
15. Quotes beside, switched off: rules 1 to 14 on the quotes stream, '<setting>.quotes_off' [the JUDGE's ruling, SOURCE_SPEC_book_ticker_V2 O1 A].
16. THE CLOCK (edition 2) [the owner's ruling 3 B, 5 Oct 2026; the one-clock rule, the JUDGE's FOR CLK 14:10:50Z; METRIC_CLOCK_FIFTHS_V2]: one base clock, the 5 s grid aligned to 00:00:00 UTC of D. day(D) gives each setting at every step of its own clock, the step_s of SETTINGS_D1_V2.tsv: S01, S02, S06 and S07 every 5 s (00:00:00, 00:00:05, ..., 23:59:55 of D), S03 and S08 every 30 s (00:00:00, 00:00:30, ..., 23:59:30), S04, S05, S09 and S10 every 60 s (the minute ends of rule 12); each variant at the step of its setting. A step's value is the setting's value with its window ending at the step (rules 3 to 11, rule 8's file rule read at the step); the window of W ending at a step holds the events stamped after it less W and up to it, and received by it, so an event received after its own step is in no window ending at that step and is counted at the first longer window ending after its arrival (case E52). Every minute end is a step of every clock; its row is edition 1's. at(e) is unchanged (every setting at e, rule 12).

**OPEN choices** (the recommended one first, applied; the JUDGE's lane rules them and the ruling is the A):
- O1 The ratio when nothing moved (gross 0). A: 0.000000 (no flow is no imbalance; the gross 0 beside tells it from a balance). B: empty.
- O2 How much of the window must be seen. A: every moment of [e - W, e] (a silence inside the window hides flow). B: the moment e only, beside, switched off ('.seen_at_e_off').
- O3 The gross. A: |b| + |a| per event (a bid added and an ask added in one row are two flows, E16). B: |b + a| per event.
- O4 The unit of flow. A: dollars, each level at its own price (comparable across coins, A1's unit). B: coin amounts (the paper's shares).
- O5 known_at. A: the latest arrival of the window's events, else e (A1). B: always e.
- O6 A bad row. A: every event that has it, as row n or as the row before, is bad, and a row with no stamp stands at the moment of the row before it (its top is not known, so the flow across it is not known; E17 to E20). B: skip a bad row and take the flow from the good row before it.
- O7 The order of the rows. A: the file order, the arrival order (what Tardis wrote; E44). B: the stamp order. The same on the 6 days of the spec (F4).

## 4. Edge cases

Each case is a small planted input and its exact answer; EDGES_D1_V1.tsv holds them as data in the grammar of plant_Q4_v1.py (its docstring; the reading oracle_D1_v1.py parses the same). Roster BTC and ETH unless said; the answer is BTC's; times are seconds before or after the minute end m (12:00 of the planted day unless said). The background: every roster coin has a book_ticker row and a quotes row stamped at every whole second of D-1 and D, received 0.05 s after its stamp, each repeating the last good top before it in its file (bid 100 x 10 and ask 101 x 10, 1,000 and 1,010 dollars, unless a top: item says), except at a second where a row of its stream is planted, inside a planted gap and after a planted stop. A planted row is received 0.05 s after its stamp unless its arrival is given; every file is written in arrival order. "bid +200" is the row bid 100 x 12, ask 101 x 10. A ratio is written with 6 decimals.

**The stream cases (D1 reads book_ticker itself; each mirrors the A1 stream case named):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file (A1 E1) | BTC's book_ticker file of D changed after its sha16 was taken | every setting refused, nothing returned |
| E2 | arrival after e (A1 E2) | bid +200 stamped -0.5 s, received +5 s | 1 s: 0.000000 and 0, known_at 0; 30 s: 0.000000 and 0, known_at -0.95 |
| E3 | arrival exactly at e (A1 E3) | the same row received at 0 | 1 s: 1.000000 and 200; 30 s gross 200; known_at 0 |
| E4 | a silence inside the window (A1 E4, E52) | no row stamped between -50 and -10 s | 5 s: 0.000000 and 0; 30 s and 60 s: empty BOOK_HOLE, stale; seen at e only beside: 0.000000 and 0; quotes beside: 0.000000 |
| E5 | silent at e (A1 E48) | no row after -40 s | every setting empty BOOK_HOLE, stale, seen at e only too; quotes beside: 0.000000 and 0 |
| E6 | midnight (A1 E7) | at 00:00, bid +200 at 23:59:30 of D-1 | 30 s: 0.000000 and 0 (the row sits exactly at e - 30 s); 60 s: 1.000000 and 200 |
| E7 | end of day (A1 E8) | at 23:59, bid +200 at -30 s | 60 s: 1.000000 and 200 |
| E8 | known_at (A1 E9, E47) | bid +200 stamped -0.5 s, received -0.2 s | 1 s, 5 s and 60 s: 1.000000 and 200, known_at -0.2 |
| E9 | no event in the window (A1 E9) | the background only | 1 s: 0.000000 and 0, known_at 0 (e); 5 s: 0.000000, known_at -0.95 |
| E10 | the 5 s window (A1 E10) | bid +200 at -5 s, bid +200 more at -4.999999 s | 5 s: 1.000000 and 200; 30 s gross 400 |
| E11 | the 1 s window (A1 E10) | bid +200 at -1 s received -0.9 s, bid +200 more at -0.999999 s received -0.8 s | 1 s: 1.000000 and 200; 5 s gross 400 |
| E12 | the 30 s window (A1 E11) | bid +200 at -30 s, bid +200 more at -29.999999 s | 30 s: 1.000000 and 200; 60 s gross 400; 5 s: 0.000000 |
| E13 | 60 s and 120 s edges (A1 E12) | bid +200 at -120 s and -119.999999 s; ask amount 12 at -60 s and 14 at -59.999999 s (202 dollars added each) | 60 s: -1.000000 and 202; 120 s: -0.337748 (-204 over 604) and 604 |
| E14 | dollars at the level's own price (A1 E13) | the bid moves up to 100.5 x 4 at -4 s | 60 s and 5 s: 1.000000 and 402 |
| E17 | a bad row inside the window (A1 E16) | a crossed row (bid 101 = ask 101) at -10 s | 5 s: 0.000000 and 0; 30 s: empty BAD_INPUT, not stale |
| E18 | a bad row as the base of the window's first event (A1 E15) | a row with a bid amount and no bid price at -5 s | 1 s: 0.000000 and 0; 5 s ratio and gross: empty BAD_INPUT |
| E21 | a 1000-symbol coin and a coin off the roster (A1 E21) | roster PEPE (read as 1000PEPEUSDT) and ETH; PEPE's top bid 0.01 x 100,000, ask 0.0101 x 100,000; its bid to 0.01 x 120,000 at -10 s; SOL off the roster with a row | PEPE 60 s: 1.000000 and 200; SOL ignored |
| E22 | D's file missing (A1 E26) | BTC's book_ticker file of D not there | every setting empty NO_FILE, not stale; quotes beside: 0.000000 |
| E23 | an empty gzip (A1 E26) | BTC's book_ticker file of D a 20-byte gzip with nothing in it | empty BOOK_HOLE, stale (the file is there, the book was not seen) |
| E24 | a file with only its header | BTC's book_ticker file of D: the header line | empty BOOK_HOLE |
| E25 | an unfinished download | only a .part file of D | empty NO_FILE |
| E26 | rounding once (A1 E27) | bid amount 10.014 at -20 s and 10.028 at -10 s (+1.4 dollars each) | 60 s and 30 s gross 3 (2.8 rounded once), ratio 1.000000; 5 s gross 0 |
| E31 | quiet (A1 E28) | the background only | every ratio 0.000000, every gross 0 |
| E32 | no roster (A1 E30) | no roster file | every setting empty NO_ROSTER |
| E33 | a repeated row (A1 E32) | the same row (bid +200) twice at -10 s | 60 s: 1.000000 and 200, flagged DUPLICATE_ROW:BTC; 1 s: 0.000000, no flag |
| E34 | midnight file (A1 E36) | at 00:00, BTC's file of D-1 missing | every setting empty NO_FILE |
| E36 | order of reasons (A1 E38) | D's file missing and the book stopped at -40 s | empty NO_FILE |
| E38 | flags beside an empty value (A1 E40) | the same row twice at -10 s and a crossed row at -3 s | 60 s and 5 s: empty BAD_INPUT, no flag; 1 s: 0.000000 |
| E39 | late rows (A1 E49) | bid +200 at -20 s; bid +200 more stamped -10 s, received +30 s | 60 s: 1.000000 and 200 (the late row not counted at m) |
| E40 | a full day (A1 E50) | a whole day | 1,440 rows per setting and coin |
| E41 | two calls (A1 E46) | bid +200 at -30 s; a fire exactly at m | the fire read equals the minute-end read: 60 s 1.000000 and 200 |
| E42 | a read at a fire (A1 E35) | bid +200 at -10 s; bid +200 more at +20 s received +21 s; a fire 30 s after m | 30 s: 1.000000 and 200, known_at +29.05; 60 s gross 400; 1 s: 0.000000, known_at +30 |

**D1's own cases (every boundary of part 3):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E15 | the four moves (rule 2) | the bid down to 99.9 x 10 at -20 s (-1,000), the ask up to 101.1 x 10 at -15 s (+1,010), the ask down to 100.9 x 5 at -10 s (-504.5), the bid up to 100.2 x 3 at -4 s (+300.6) | 60 s and 30 s: -0.068879 (-193.9 over 2,815.1) and 2,815; 5 s: 1.000000 and 301 |
| E16 | a bid and an ask added in one row (rule 2, O3) | bid 100 x 12 and ask 101 x 12 in one row at -10 s | 60 s: -0.004975 (-2 over 402) and 402 |
| E19 | a line of another symbol (rule 1, O6) | a line of the symbol XXXUSDT between the rows of -1 s and 0 s | it stands at -1 s: 5 s: empty BAD_INPUT; 1 s: 0.000000 (the event of the row at 0 s is not received by e) |
| E20 | a line with no timestamp at the window's start (rule 1, O6) | a line with an empty timestamp between the rows of -31 s and -30 s | it stands at -31 s: 30 s: 0.000000 and 0 (its events are stamped -31 s and -30 s); 60 s: empty BAD_INPUT |
| E27 | gross half up (rule 4) | bid amount 10.005 at -10 s (+0.5 dollars) | 60 s: 1.000000 and 1 |
| E28 | ratio half up (rule 5) | bid amount 10010.005 at -20 s (+1,000,000.5), 10.01 at -10 s (-999,999.5) | 60 s: 0.000001 (1 over 2,000,000) and 2,000,000 |
| E29 | ratio tie below 0 (rule 5) | bid amount 10009.995 at -20 s (+999,999.5), 9.99 at -10 s (-1,000,000.5) | 60 s: -0.000001 and 2,000,000 |
| E30 | a ratio that rounds to 0 from below (rule 5) | bid amount 10010.005 at -20 s (+1,000,000.5), 9.99 at -10 s (-1,000,001.5) | 60 s: 0.000000 (-1 over 2,000,002), never -0.000000, and 2,000,002 |
| E35 | D-1 needed exactly (rule 8) | at 00:01, BTC's file of D-1 missing | 30 s: 0.000000 and 0 (e - 30 s - 30 s is 00:00:00, not before it); 5 s: 0.000000; 60 s: empty NO_FILE |
| E37 | order of reasons (rule 9) | no row stamped between -50 and -10 s and a crossed row at -8 s | 30 s: empty BOOK_HOLE (not BAD_INPUT); 5 s: 0.000000 |
| E43 | quotes beside (rule 15) | bid +200 on book_ticker and bid 100 x 15 (+500) on quotes at -10 s | 60 s: 1.000000 and 200; quotes beside: 1.000000 and 500 |
| E44 | the file order is the arrival order (rule 1, O7) | bid +200 stamped -10 s, received -2 s (after the rows of -9 s to -3 s) | 30 s: 1.000000 and 200 (in stamp order, B, it would be 0.333333 and 600); 5 s: 0.000000 and 0 |
| E45 | seen to the microsecond (rule 6) | no row stamped between -40 and -10 s; the row of -10 s received at -9.999999 s | 30 s: 0.000000 and 0 (at -10 s the row of -40 s is exactly 30 s old) |
| E46 | a hole of one microsecond (rule 6) | the same, the row of -10 s received at -9.999998 s | 30 s: empty BOOK_HOLE, stale (at -9.999999 s no row is 30 s old or less and received); 5 s: 0.000000 |
| E47 | the event across midnight (rules 1, 2) | at 00:01, bid +200 at 00:00:00 of D (the first row of D's file) | 120 s: 1.000000 and 200 (its base is D-1's last row); 60 s: 0.000000 (stamped exactly at e - 60 s) |

**The clock (rule 16, edition 2):** read at step+<s>: the day row s seconds after m (m a minute end); NO_ROW: the setting has no step there.

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E48 | a full day of each clock (rule 16) | a whole day | S01, S02, S06, S07: 17,280 rows per coin; S03, S08: 2,880; S05, S10: 1,440 (E40: S04, S09 1,440) |
| E49 | a 5 s step that is no minute end | bid +200 at +3 s; read at step+5 | 5 s: 1.000000 and 200, known_at +4.05; 1 s: 0.000000 and 0, known_at +5; 30 s and 60 s: NO_ROW; quotes beside 0.000000; seen at e only 200 |
| E50 | a 30 s step | bid +200 at +20 s; read at step+30 | 30 s: 1.000000 and 200, known_at +29.05; 5 s: 0.000000 and 0, known_at +29.05; 60 s: NO_ROW |
| E51 | a row stamped exactly at a step, received after it | bid +200 stamped +25 s (received +25.05 s); read at step+25 | 5 s: 0.000000 and 0, known_at +24.05 (not received by the step); 1 s: 0.000000 |
| E52 | the same row at the next steps | the same; read at step+30 | 5 s: 0.000000 and 0 (stamped at e - 5 s, not after it); 30 s: 1.000000 and 200, known_at +29.05: the row is in no 5 s window and in the 30 s one |
| E53 | a 5 s step after midnight, D-1 missing | m 00:00, BTC's file of D-1 missing; read at step+35 | 1 s and 5 s: 0.000000 and 0 (e - 5 s - 30 s is 00:00:00, not before it); 30 s: NO_ROW |
| E54 | the step before it | the same; read at step+30 | 1 s, 5 s and 30 s: empty NO_FILE; quotes beside 0.000000 |
| E55 | a silence before a 5 s step | no row stamped between -50 s and +3 s; read at step+5 | 5 s: empty BOOK_HOLE, stale; seen at e only: 0.000000 and 0; 1 s: 0.000000 |
| E56 | quotes beside at a 5 s step | bid +200 on book_ticker and bid 100 x 15 (+500) on quotes at +3 s; read at step+5 | 5 s: 1.000000 and 200; quotes beside: 1.000000 and 500 |

## 5. Test cases (edition 2, CLK, 6 Oct 2026: prod_D1_v2.py, SETTINGS_D1_V2.tsv, EDGES_D1_V2.tsv; the results, logs work_CLK/JOB<id>.log)

| Test | What runs | Passes when | Result |
|---|---|---|---|
| T1 Edge cases | the 56 cases planted as files (plant_Q4_v1.py), through prod_D1_v2.py by prove_D1_v3.py (a step+s case: the day row s seconds after m) | every answer, flag, stamp and variant exact | PASS: 56 of 56 cases (job 8544, 108.1 s, 2 workers; prove_D1_v3.py ee10b673944ff105 on EDGES_D1_V2.tsv 0eebb8caffb35d64) |
| T2 Two readings | edges_check_v14.py --card with oracle_D1_v3.py | SELFTEST ALL EXPECTATIONS HOLD; EDGES D1 PASS | PASS: SELFTEST: ALL EXPECTATIONS HOLD; EDGES D1: 56 cases, 10 settings: PASS (oracle_D1_v3.py 73c2687ec77ff297; on this card's draft a63272606e885250, 6 Oct 18:3xZ, and again on the installed files) |
| Breaks | prove_D1_v3.py --break: (1) every setting at the minute ends only; (2) a step's value read at the minute end before it; (3) each value written one step after its moment; and edition 1's five | every break fails a case | 8 of 8 CAUGHT (job 8544): every setting at the minute ends only 41 failures; a step's value read at the minute end before it 29; each value one step after its moment 142; edition 1's: round 4, window_start 26, received 36, seen_at_e 13, ratio_minus_zero 3 |
| T3 Real days | 17 Sep and 20 Jul: every row at a minute end against the final l0b file (edition 1), field for field, and against edition 1 run on the same packs; every row of the fast settings at every step against edition 1's own value function there for every coin, and against oracle_D1_v3 (the raw rows) for BTC, ETH and PENGU; the one-clock checks: every as_of on the 5 s grid, the gross of 12 five-second steps against the minute's 60 s gross and of 6 against the 30 s step (each difference explained by the half-up rounding of each value and the rows received after their own step), no value known after its as_of | 0 differences not explained | PASS, 0 differences (jobs 8561 and 8562; test work_CLK/tests/clk1_D1_v1.py f1e970c22b9340d1). 17 Sep: day() 11,612,160 rows, 30 names, 48 coins; 0 rows off the 5 s grid, 0 off their own steps, 0 steps missing, extra or twice; the minute-end rows of every name, 2,073,600, 0 not equal to the final file and 0 to edition 1 run on the same packs; the 18 fast names at every step for every coin (10,782,720 rows) equal to edition 1's value function there; BTC, ETH and PENGU against oracle_D1_v3.real_day_steps on the raw files, 241,920 rows each, 0 not equal; the gross identities (book and quotes), every group explained to the dollar by the rounding of each value and the events received after their own step, 0 not explained: S09 against 12 S07: 69,120 groups, equal 16,754, by rounding only 27,337 (at most 4 dollars), with late events 24,981; S08 against 6 S07: 138,240, 55,710, 53,368, 29,114; S09 against 2 S08: 69,120, 48,943, 16,663, 3,466; 0 rows known after their as_of; the row in force by the time law at 2,000 random seconds at its own step 1,728,000 of 1,728,000; lah_lookahead_v2 on the test root: 11,612,160 rows, k_after_asof 0. 20 Jul: 12,096,000 rows, 50 coins; 2,160,000 minute-end rows (final file volat_l0b/20260720_r4); 11,232,000 fast rows; 3 x 241,920; identities 72,000 / 144,000 / 72,000 groups, 0 not explained; time law 1,800,000; lah k_after_asof 0 of 12,096,000 |
| T4 Stamps and empties | every row of T3 through stamp_rows | the 8 stamps filled; empty never 0; known_at never after as_of | PASS: every row stamped, 0 faults: 11,612,160 (17 Sep), 12,096,000 (20 Jul) |
| T5 Same bytes | day() twice | identical | PASS: day() twice: 17 Sep ed58c13182a7ddb3 both times; 20 Jul b5113ee1bf8d2db0 both times (the drivers' form); manifests equal |

## 5. Test cases (edition 1, run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as files (plant_Q4_v1.py), run through the producer (prove_D1_v1.py): a case at m through day(), a case at a fire through at() | every setting the case is about gives its exact answer, flags, stated stamps and stated variants; E1 refused |
| T2 Two readings | each case through the independent reading (oracle_D1_v1.py), before building: edges_check_v14.py --card | it equals the hand answer (EDGES D1 PASS, SELFTEST ALL EXPECTATIONS HOLD) |
| T3 Real days | 17 Sep (then 28 Jul and 19 Aug): every setting and both variants, at every minute end, for 3 coins (BTC, PEPE and a thin coin) | every value, reason and flag equals the independent reading on the day's raw rows (oracle_D1_v1.real_day, written from this card), or the difference is explained to the row |
| T4 Stamps and empties | every value of a day() run | the 8 stamps filled through the stamper; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of |
| T5 Same bytes | day() run twice on 17 Sep | the same hash |
| T6 Levels | from T3 | the per-coin scale written into part 1 (not run in this edition) |

## Edition 3: its tests (CLK, 7 Oct 2026)

- T1 (the edition against the one before, the same rows): job 8926 (d1_t1_v2.py c79b01f98cf46030 on prod_D1_v3 bdfcf507a1d3bf07 against prod_D1_v2): Book on 4 planted pairs of days and on the real packs of 21 Jul (BTC, SOL, TRX; book_ticker and quotes: every array and the scale equal), coin_job of SOL and TRX: equal; job 8991 (d1_t1_v3.py 00f359bb2a5c65b2 on prod_D1_v4 e872b4bf0ad5d0d0 against v3): ev_all = ev on 5 planted pairs of days (with rows received long after their stamps) at every second of the first 3 minutes and on the real books of TRX, SOL, BTC (both streams, 17,280 ends, W 1 to 120 s, both at_e), coin_job of TRX, SOL, BTC: equal (the cpu of one coin: TRX 2.1 -> 0.4 s, SOL 4.5 -> 2.3 s, BTC 7.9 -> 4.7 s).
- T2 (planted breaks caught): job 8926: gross from the flows after abs taken twice; the quantities at the price scale: 2 of 2; job 8991: a row received after the end kept; the bad mark not read; the kept windows keyed without W: 3 of 3.
- T3 (the values): no value changes: T5 below gives the bodies of the final parts byte for byte (19 Jul r6 and 20 Jul r7, built by prod_D1_v2, whose T3 passed: jobs 8561 and 8562, 22 of 22 each).
- T4 (stamps): job 9015: every row of both T5 files through prod_D1_v4's stamp_rows(): 8,951,040 rows stamped, 0 refused, each day.
- T5 (byte-identical to the final parts): job 8992 (t5_speed_v3.py f2dd6fea63685414: day(D, workers=8, budget_mb=2500), written by l0b_write_v2, the banner line apart): 19 Jul 7bd3ef58c3486a1a = volat_l0b/20260719_r6/D1.tsv.gz (8,951,041 lines), cpu 53.1 s, day() 39.4 s, peak of the process and its children 4,102 MB; 20 Jul 907726d47457615f = volat_l0b/20260720_r7/D1.tsv.gz, cpu 73.7 s, day() 53.3 s, peak 8,650 MB (ETH of 20 Jul alone, one coin 7.9 GB: probe job 9002; pool 8834 on 21 Jul: 160 s cpu, 25.1 GB). The T5 files: work_CLK/speed/t5_8992/20260719/D1.tsv.gz and 20260720/D1.tsv.gz.

INSTALL PASS D1 prod_D1_v4.py e872b4bf0ad5d0d0 T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 8926,8991,8992,9015
