# D4 mlofi: the card (edition 7)

**Edition 7 (LAYERS, 15 Oct 2026, PAPER F258; EDGE1 15 Oct 00:52:51Z (1) to (4), FAILURES_V7 152 and 159)** = edition 6 (registers/CARD_D4_V6.md 42114a771c1c166b) with only the producer edition code/prod_D4_v4.py 635940bfc8c9d094 (the home L0_y52f11) and ONE RULE, THE ONE-SIDED BOOK: a window that holds a book row with no level on one side (0 bid levels or 0 ask levels in a row the book reader passes as good: the exchange's own one-sided book, FILUSDT on 10 Oct 2025 21:18:08.500Z to 21:45:10.350Z), or whose row in force before its first event is such a row, gives that coin's value EMPTY NO_LEVELS: never 0, never a number from one side. It is checked after BAD_INPUT: the first failing reason, in this order: NO_FILE, BOOK_HOLE, BAD_INPUT, NO_LEVELS. Empty reasons: NO_ROSTER, NO_FILE, BOOK_HOLE, BAD_INPUT, ALL_COINS_EMPTY, NO_FLOW, NO_LEVELS. S12 as rule 11: a coin with no value at e is not in the median. Every other coin and minute as edition 6, byte for byte. Edition 6's text follows.

# D4 mlofi: the card (edition 5)

**Edition 5 (CLK for the JUDGE, 7 Oct 2026; board spC; FOR CLK 12:31:06Z SPEED: cpu 142 s -> at most 80, the same values)** = edition 4 (registers/CARD_D4_V4.md aa7c3bd962b47565) with only the producer edition and the day driver: code/prod_D4_v3.py ff9defe40f81420c (= prod_D4_v2.py cb02c075075b7490 with (1) Flows.ev_all(points, W, at_e) = [ev(P, W, at_e) for P in points] by arrays: the needed files and the seen rule for all the ends at once, each window's rows by two searches over all the ends, their sums, latest arrival and bad and repeated marks by one reduction each over the windows' row ranges, a window with a row received after its end or ending at the last row read by ev() itself; a window asked by two settings read once; coin_job builds each row from those values exactly as coin_row did; (2) day(..., budget_mb) on code/pool_budget_v2.py 387efcfaa653891e: heaviest first, at most 4,000 MB of expected peaks at once, one coin per process) and the driver work_CLK/drivers/drive_l0b_D4_v3w4_day.py f864daf4d1aef845 (= the driver in force drive_l0b_D4_v2w4_day.py 7cd8f93edd655725 with only the edition and budget_mb=4000; 4 workers as before). No rule, case, setting or value changes: the rows written are edition 4's, byte for byte.


CARD_D4_V4.md (CLK, 6 Oct 2026 22:3xZ) = the ruled draft work_CLK/cards/CARD_D4_V4_d1.md fdbc9fa1c90c2549 with only part 5 (edition 4) holding its results and its INSTALL PASS line.

Edition 4 (6 Oct 2026, CLK for the JUDGE lane, board p4b, PAPER F258) = edition 3 with ONE change, rule 17, THE CLOCK: ) on the one clock (the JUDGE's one-clock rule, FOR CLK 14:10:50Z; the JUDGE's FOR CLK 19:34:53Z: D4's 16 fast names staged to its next edition, board p4b); the list of record registers/METRIC_CLOCK_FIFTHS_V2.tsv (f0d591017d6df718): S01, S02, S06, S07 and S11 every 5 s, S03, S08 and the market's S12 (with its coverage) every 30 s, each coin setting with its .seen_at_e_off, the rest at the minute ends. Settings SETTINGS_D4_V2.tsv (07ce227809480339: V1 with the column step_s); producer prod_D4_v2.py (cb02c075075b7490 = prod_D4_v1.py 9fb5a524582673ee with only rule 17's lines, marked '# M:r17..'). No value at a minute end changes: every minute end is a step of every clock, its row is edition 3's; at(e) is unchanged. Case E31 re-answered (S12 has 2,880 rows a day), cases E51 to E59 added (part 4); the tests in part 5.

Edition 3 (5 Oct 2026, before any use) = edition 2 (CARD_D4_V2.md) with case E16 set right and E16a added: the book reader marks a line of another symbol why 64 and keeps its stamps (only why 1 has no stamp), so that line is a bad row of its own stamp; edition 2 read it as stamp-less, the reading of the book_ticker reader (D1 E19).

Edition 2 (5 Oct 2026, before any use) = edition 1 (CARD_D4_V1.md) with its case E26 split in two, E26 and E26a: a case is read at one moment.

Producer D4: 12 metrics in 12 settings. Stream: book_snapshot_25 (the top 25 levels of each side of the book of Binance USDT-margined futures, as Tardis rebuilds it from the depth stream), read through prod_reader_book_snapshot_25_v1.py (the JUDGE's ruling: D4 is a multi-level order flow imbalance, it reads book levels, not only the top; SOURCE_SPEC_book_snapshot_25_V2 leaves which stream D4 reads to this step). A row stands for a moment when it is stamped by it and received by it (the readers' in_force rule, OPEN B1 a). Status: defined; build and test next. Written from BRIEF_D4_V1.md (its section 6 ignored; its "NO STREAM DOC" is answered by SOURCE_SPEC_book_snapshot_25_V2.md, the stream's step 0) and that spec, nothing else; the example is A1 (CARD_A1_V3.md), the flow rules follow D1 (CARD_D1_V1.md) level by level.

## 1. Purpose and meaning

**What it is.** The order flow at the first 10 levels of each side of the book of one coin in a window ending at a moment e: at every level, the dollars that came to or left it, signed by the side they help (as D1 at the top: bids added or asks taken away help the buyers), summed over the 10 levels and over every change of the book in the window (Xu, Gould and Howison's multi-level order flow imbalance, summed over its levels). Three forms per coin: the ratio (net over gross, -1 to +1), the gross (every dollar that moved at the 10 levels, whole dollars) and the acceleration (the gross per second of the last 5 s over that of the last 60 s). For the market: the median roster coin's 30 s ratio.

**What it is used for.** Is the book, deeper than its top, being bought into or sold into, how busy is it, and is the flow speeding up. Nothing is built on it.

**How to read it.**
- Ratio +1: every dollar that moved at the 10 levels helped the buyers; -1 the sellers; 0 balanced or nothing moved (then the gross is 0). Read it with its gross.
- Gross 0 = the book was seen through the window and none of its first 10 levels changed. Empty = the book was not seen, or a row could not be read; the reason says why. Never read empty as 0.
- Acceleration 1 = the flow of the last 5 s at the pace of the last minute; 3 = three times faster; 0 = no flow in the last 5 s; empty NO_FLOW when nothing moved in the 60 s.
- book_imbalance: the market's median coin, -1 to +1, read by its fifths (the chains).
- The scale is filled by the test run (T6): no measured number is written in step 1.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)









**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five. (The empty lines keep the line numbers.)









**The settings.** Every metric of the brief is in exactly one setting.

| Setting | Form | Window | Scope | Read at | Levels | Metrics |
|---|---|---|---|---|---|---|
| S01 | ratio | 1 s | coin | fire second | 10 | EF.ef_mlofi_1s |
| S02 | ratio | 5 s | coin | fire second | 10 | EF.ef_mlofi_5s |
| S03 | ratio | 30 s | coin | fire second | 10 | EF.ef_mlofi_30s |
| S04 | ratio | 60 s | coin | fire second | 10 | EF.ef_mlofi_60s |
| S05 | ratio | 120 s | coin | fire second | 10 | EF.ef_mlofi_120s |
| S06 | gross | 1 s | coin | fire second | 10 | EF.ef_mlofi_gross_1s |
| S07 | gross | 5 s | coin | fire second | 10 | EF.ef_mlofi_gross_5s |
| S08 | gross | 30 s | coin | fire second | 10 | EF.ef_mlofi_gross_30s |
| S09 | gross | 60 s | coin | fire second | 10 | EF.ef_mlofi_gross_60s |
| S10 | gross | 120 s | coin | fire second | 10 | EF.ef_mlofi_gross_120s |
| S11 | acceleration: the 5 s gross per second over the 60 s gross per second | 5 s and 60 s | coin | fire second | 10 | EF.ef_flow_accel |
| S12 | the median roster coin's ratio | 30 s | market | fire second | 10 | book_imbalance |

**The scale and the limits.** Filled by the test run (T6).

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| book_snapshot_25, USDT perpetual | book_snapshot_25_<SYMBOL>_<YYYY-MM-DD>.csv.gz, through prod_reader_book_snapshot_25_v1.py | D; D-1 (needed when e - W - 15 s is before 00:00 of D, rule 8) |
| roster | knowledge/roster/ROSTER_<monday>.csv | the week of D |
| the moment e | each minute end of D, or a moment the caller names (a fire) | |

Store: Expansion disk, volat_archive/pulled_20260910_eramap/tardis/binance-futures (paths_v1.STORE); packs in packs/book_snapshot_25_v1 (the reader's).

**Outputs**: per coin (S01 to S11) and for the market (S12), a value at each step of the setting's own clock in D (rule 17, edition 4: S01, S02, S06, S07 and S11 every 5 s, 17,280 a day; S03, S08 and S12 every 30 s, 2,880 a day; the others at the 1,440 minute ends of D) and at any moment e the caller names. A ratio has exactly 6 decimals, a gross is a whole number of dollars, the acceleration has 4 decimals; or the value is empty with its reason. With every value, the 8 stamps and the flags:

| Stamp | Content |
|---|---|
| producer | D4, its reader and stamper, each with sha16 |
| source | every file read, each with sha16 |
| as_of | e |
| known_at | the latest arrival of the window's events (an event arrives with the later of its two rows), else e; S11: that of its 60 s window; S12: the latest of the coins counted; e for an empty value |
| age_at_entry | at a fire: the fire moment less as_of |
| max_staleness | 15 s (the stream's normal gap, SOURCE_SPEC_book_snapshot_25_V2 OPEN B2 a) |
| stale | true exactly when the value is empty BOOK_HOLE, or a market value is empty with every coin BOOK_HOLE |
| empty_reason | none, or the reason |

- Beside, switched off: each coin setting with the book seen at e only ('<setting>.seen_at_e_off', O2 B, as D1; V-SEEN_AT_E); the market's coverage ('S12.coverage', V-COV).
- A1's empty reasons that pass through: NO_ROSTER, NO_FILE, BAD_INPUT, ALL_COINS_EMPTY. D1's BOOK_HOLE. New, for a case none of them names: NO_FLOW (S11 when nothing moved at the 10 levels in the 60 s: the rate it divides by is 0).
- Empty reasons: NO_ROSTER, NO_FILE, BOOK_HOLE, BAD_INPUT, ALL_COINS_EMPTY, NO_FLOW.
- Flags: DUPLICATE_ROW, BAD_INPUT (in S12, a coin's reason as a flag: a coin left out by its bad row while others count, as A1).

## 3. Where the information comes from, and how it is processed

**Source.** Tardis CSV files of Binance USDT-margined futures, book_snapshot_25 (SOURCE_SPEC_book_snapshot_25_V2.md, quoted word for word there): a row is the whole top 25 levels of each side of the book as Tardis rebuilt it from the depth stream, written every time one of those 50 levels changed (Q-B1, Q-C1); timestamp = the event time E of the last depth update applied (Q-N5, Q-C2), local_timestamp = the arrival (Q-B2); asks rise from the best ask, bids fall from the best bid, a side with fewer levels leaves its last ones empty (Q-B3); a level's amount is the quantity resting at its price (Q-X2), its dollars price x amount, exact in the reader; the file is in book order (F3: stamps rise strictly, arrivals never fall). The reader marks a bad row (why, bit by bit: 1 a stamp, 2 a half level, 4 a value 0 or below, 8 a filled level after an empty one, 16 out of order, 32 crossed, 64 another exchange or symbol, 128 not a number; a row with why 1 has no stamp) and a repeated row (dup: the 100 level values and the timestamp of the row before), never dropping one. Read only through prod_reader_book_snapshot_25_v1.py.

**Processing.** Each line is a requirement; its ruling is in brackets. [x] is 1 when x holds, else 0. Times are whole microseconds. Level m (m = 0 to 9) of a row: P^b_m, q^b_m the bid price and amount, P^a_m, q^a_m the ask's; an empty level is a bid at price 0 and an ask at an infinite price, each of amount 0 and 0 dollars.
1. Rows: the coin's book_snapshot_25 rows of D-1 (when its file is there) and D, in file order, D-1's file first (the last row of D-1 stands until D's first row, OPEN B3 a); the two days brought to one scale; a row is bad when the reader marks it; a row with no stamp stands at the stamp and arrival of the row before it, the first row read with no stamp in no window [D1 rule 1, O6, O7].
2. Events: an event is a row n of the rows read with the row before it, n-1. Its stamp is row n's; it is received at the later arrival of the two. At each level m from 0 to 9:
   - bid: b_m = [P^b_m,n >= P^b_m,n-1] P^b_m,n q^b_m,n - [P^b_m,n <= P^b_m,n-1] P^b_m,n-1 q^b_m,n-1
   - ask: a_m = [P^a_m,n >= P^a_m,n-1] P^a_m,n-1 q^a_m,n-1 - [P^a_m,n <= P^a_m,n-1] P^a_m,n q^a_m,n
   - net = the sum over the 10 levels of b_m + a_m; gross = the sum of |b_m| + |a_m|. A row that repeats the first 10 levels gives 0; the first row read has no event [Xu, Gould and Howison's multi-level OFI, each level as D1 rule 2, in dollars; O1 A, O2 A, O3 A].
3. The window of W seconds ending at e: the events stamped after e - W and up to e, and received by e [A1 rule 1].
4. Gross form (S06 to S10): the window's gross sum, exact, rounded once to the whole dollar, half up [A1 rule 2].
5. Ratio form (S01 to S05): the window's net sum over its gross sum, exact, rounded once to 6 decimals, half up (a tie away from 0), written with 6 decimals; 0.000000 when the gross sum is 0 or the ratio rounds to 0 [D1 rule 5].
6. Seen: the book is seen at a moment u when a row read (good or bad) is stamped in [u - 15 s, u] and received by u. The value is empty BOOK_HOLE unless the book is seen at every moment of [e - W, e] [D1 rule 6, O2 A; the normal gap 15 s, SOURCE_SPEC_book_snapshot_25_V2 OPEN B2 a]. Beside, switched off: seen at e only ('.seen_at_e_off', O2 B).
7. The value is empty BAD_INPUT when an event of the window has a bad row, as row n or as the row before it [D1 rule 7].
8. Files: D's file is always needed; D-1's when e - W - 15 s is before 00:00:00 of D. A needed file missing, or only a .part file, makes the value empty NO_FILE; a file with only its header or an empty gzip has no rows [D1 rule 8].
9. The first failing reason, in this order: NO_FILE, BOOK_HOLE, BAD_INPUT [A1 O4].
10. S11: (the 5 s gross sum / 5) / (the 60 s gross sum / 60) = 12 x the 5 s gross over the 60 s gross, exact, rounded once to 4 decimals, half up; empty with the 60 s window's reason when it has one, else NO_FLOW when the 60 s gross sum is 0 [O4 A].
11. S12: the median of the exact 30 s ratios (rule 5 before its rounding) of the roster coins with a value at e (the middle one, or the mean of the two middle ones), rounded once to 6 decimals, half up; no coin with a value: the coins' common reason, else ALL_COINS_EMPTY; flags: a coin left out by BAD_INPUT while others count, BAD_INPUT:<coin>, and the DUPLICATE_ROW flags of the coins counted; the coverage beside [A1 rule 8, R4, O1; D2 rule 11].
12. Stamps: known_at = the latest arrival of the window's events, else e (S11: of its 60 s window; S12: the latest of the coins counted); e for an empty value; stale = true exactly when the value is empty BOOK_HOLE, or S12 is empty with every coin BOOK_HOLE; max_staleness 15 s [A1 S4].
13. A repeated row (the reader's dup) is an event of flow 0 and counts; the value is flagged DUPLICATE_ROW:<coin> when such an event is in the window (S11: its 60 s window). An empty value carries no flag [D1 rule 11].
14. day(D) gives the 1,440 minute ends of D, 00:00 to 23:59 (edition 4: each step of the setting's own clock, rule 17); at(e): every setting reads at e [A1 rules 12, 13]. One function gives both.
15. Roster: the coins of the week's roster file, read by their Binance symbols (PEPE is read as 1000PEPEUSDT); a coin off the roster is ignored; without a roster file every value is empty NO_ROSTER [A1 rules 8, 14].
16. Every file is checked against its expected sha16; a changed file stops the run and nothing is returned [A1 rule 15].
17. THE CLOCK (edition 4) [the owner's ruling 3 B, 5 Oct 2026; the one-clock rule, the JUDGE's FOR CLK 14:10:50Z; METRIC_CLOCK_FIFTHS_V2]: one base clock, the 5 s grid aligned to 00:00:00 UTC of D. day(D) gives each setting at every step of its own clock, the step_s of SETTINGS_D4_V2.tsv: S01, S02, S06, S07 and S11 every 5 s (00:00:00, 00:00:05, ..., 23:59:55 of D), S03, S08 and the market's S12 with its coverage every 30 s (00:00:00, 00:00:30, ..., 23:59:30), S04, S05, S09 and S10 every 60 s (the minute ends of rule 14); each '.seen_at_e_off' at the step of its setting. A step's value is the setting's value with its window(s) ending at the step (rules 3 to 13; rule 8's file rule read at the step; S11 its 5 s and 60 s windows ending there; S12 the coins' 30 s windows ending there); an event received after its own step is in no window ending at that step and is counted at the first longer window ending after its arrival (case E55). Every minute end is a step of every clock; its row is edition 3's. at(e) is unchanged (every setting at e, rule 14).

**OPEN choices** (the recommended one first, applied; the JUDGE's lane rules them and the ruling is the A):
- O1 How many levels. A: 10 (the brief's book_imbalance: "10-level"). B: all 25.
- O2 How the levels are summed. A: with equal weight. B: a weight falling with the level.
- O3 An empty level. A: a bid at price 0 and an ask at an infinite price, amount 0 (a level that empties gives the flow of its removal). B: the event bad.
- O4 The acceleration. A: the 5 s rate over the 60 s rate. B: the 1 s rate over the 30 s rate.
- O5 The stream. A: book_snapshot_25 (the JUDGE's ruling). B: book_ticker, the top only (D1).

## 4. Edge cases

Each case is a small planted input and its exact answer; EDGES_D4_V1.tsv holds them as data in the grammar of plant_Q4_v3.py (plant_Q4_v2.py's grammar with the book items bk:, book:, and bk in gap:, stop:, file:, badrow:; its docstring; oracle_D4_v1.py parses the same). The background: every roster coin has a book_snapshot_25 row stamped at every whole second of D-1 and D, received 0.05 s after its stamp, repeating the last good book before it in its file: bids at 100 - 0.1 k and asks at 101 + 0.1 k (k = 0 to 24), each of amount 10, unless a book: item says; a planted row changes the levels it names from the book in force and replaces the row of its second; files in arrival order. Roster BTC and ETH unless said (BTC, ETH and SOL for S12); the answer is BTC's; times are seconds from m (12:00 of D unless said). "bid +200" is level 0's bid amount from 10 to 12 (100 x 12). A ratio is written with 6 decimals.

**The stream cases (D4 reads book_snapshot_25 itself; each mirrors the A1 or D1 stream case named):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E1 | a changed file (A1 E1) | BTC's book file of D changed after its sha16 was taken | every setting refused, nothing returned |
| E2 | arrival after e (A1 E2) | bid +200 stamped -0.5 s, received +5 s | 1 s: 0.000000 and 0, known_at 0; 30 s: 0.000000, known_at -0.95 |
| E3 | arrival exactly at e (A1 E3) | the same row received at 0 | 1 s: 1.000000 and 200, known_at 0 |
| E4 | a silence inside the window (D1 E4) | no row stamped between -35 and -10 s | 5 s: 0.000000; 30 s: empty BOOK_HOLE, stale; seen at e only beside: 0.000000 |
| E5 | silent at e (D1 E5) | no row after -20 s | every setting empty BOOK_HOLE, stale, seen at e only too |
| E6 | midnight (A1 E7) | at 00:00, bid +200 at 23:59:30 of D-1 | 30 s: 0.000000 and 0; 60 s: 1.000000 and 200 |
| E7 | end of day (A1 E8) | at 23:59, bid +200 at -30 s | 60 s: 1.000000 and 200 |
| E8 | known_at (A1 E9, E47) | bid +200 stamped -0.5 s, received -0.2 s | 1 s and 5 s: 1.000000 and 200, known_at -0.2 |
| E9 | no event in the window (A1 E9) | the background only | 1 s: 0.000000 and 0, known_at 0; 5 s: known_at -0.95 |
| E10 | the 5 s window (A1 E10) | bid +200 at -5 s, bid +200 more at -4.999999 s | 5 s: 1.000000 and 200; 30 s gross 400 |
| E11 | the 30 s window (A1 E11) | bid +200 at -30 s, bid +200 more at -29.999999 s | 30 s: 1.000000 and 200; 60 s gross 400 |
| E12 | the 60 s and 120 s windows (A1 E12) | bid +200 at -120 s and -119.999999 s; level 0's ask amount 12 at -60 s and 14 at -59.999999 s | 60 s: -1.000000 and 202; 120 s: -0.337748 and 604 |
| E13 | the level's own price (A1 E13) | level 0's bid up to 100.05 x 4 at -4 s | 60 s: 1.000000 and 400 (100.05 x 4 = 400.2) |
| E14 | a bad row inside the window (A1 E16) | a crossed row (level 0's bid 101 = the ask) at -10 s | 5 s: 0.000000; 30 s: empty BAD_INPUT, not stale |
| E15 | a bad row as the base (A1 E15) | a half level (level 0's bid with a price and no amount) at -5 s | 1 s: 0.000000; 5 s: empty BAD_INPUT |
| E16 | a line of another symbol (the book reader keeps its stamps: why 64) | a line of the symbol XXXUSDT stamped -0.5 s between the rows of -1 s and 0 s | 1 s and 5 s: empty BAD_INPUT (a bad row with its own stamp in both windows) |
| E16a | a line with no timestamp (D1 E19: why 1, no stamp) | a line with an empty timestamp between the rows of -1 s and 0 s | it stands at -1 s: 5 s: empty BAD_INPUT; 1 s: 0.000000 |
| E17 | a 1000-symbol coin and a coin off the roster (A1 E21) | roster PEPE (1000PEPEUSDT) and ETH; PEPE's book bids 0.01 - 0.00001 k, asks 0.0101 + 0.00001 k, amounts 100,000; level 0's bid to 0.01 x 120,000 at -10 s; SOL off the roster with a row | PEPE 60 s: 1.000000 and 200; SOL ignored |
| E18 | D's file missing (A1 E26) | BTC's book file of D not there | every setting empty NO_FILE, not stale |
| E19 | an empty gzip | BTC's book file of D a 20-byte gzip | empty BOOK_HOLE, stale |
| E20 | a file with only its header | the header line | empty BOOK_HOLE |
| E21 | an unfinished download | only a .part file of D | empty NO_FILE |
| E22 | quiet (A1 E28) | the background only | every ratio 0.000000, every gross 0; S11 empty NO_FLOW |
| E23 | no roster (A1 E30) | no roster file | every setting empty NO_ROSTER |
| E24 | a repeated row (A1 E32) | the same row (bid +200) twice at -10 s | 60 s: 1.000000 and 200, flagged DUPLICATE_ROW:BTC |
| E25 | midnight file (A1 E36) | at 00:00, BTC's file of D-1 missing | empty NO_FILE |
| E26 | D-1 needed exactly (D1 E35) | at a fire 45 s after 00:00, BTC's file of D-1 missing | 30 s: 0.000000 and 0 (e - 30 s - 15 s is 00:00:00, not before it); 60 s: empty NO_FILE |
| E26a | D-1 needed, one microsecond earlier | the same at a fire 44.999999 s after 00:00 | 30 s: empty NO_FILE |
| E27 | the order of reasons (A1 E38) | D's file missing and the book stopped at -20 s | empty NO_FILE |
| E28 | BOOK_HOLE before BAD_INPUT (D1 E37) | no row stamped between -35 and -10 s and a crossed row at -8 s | 30 s: empty BOOK_HOLE |
| E29 | flags beside an empty value (A1 E40) | the same row twice at -10 s and a crossed row at -3 s | 60 s: empty BAD_INPUT, no flag |
| E30 | late rows (A1 E49) | bid +200 at -20 s; bid +200 more stamped -10 s, received +30 s | 60 s: 1.000000 and 200 |
| E31 | a full day (A1 E50) | a whole day | 1,440 rows per coin setting and coin, and for the market (edition 4: S04 1,440; S12 2,880, rule 17) |
| E32 | two calls (A1 E46) | bid +200 at -30 s; a fire exactly at m | 60 s: 1.000000 and 200 |
| E33 | a read at a fire (A1 E35) | bid +200 at -10 s; bid +200 more at +20 s received +21 s; a fire 30 s after m | 30 s: 1.000000 and 200, known_at +29.05; 60 s gross 400 |

**D4's own cases (every boundary of part 3):**

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E34 | a deeper level (rule 2) | level 5's bid amount from 10 to 30 at 99.5, at -10 s | 60 s: 1.000000 and 1,990 |
| E35 | the 10th level counts (rule 2, O1) | level 9's bid amount to 30 at 99.1, at -10 s | 60 s: 1.000000 and 1,982 |
| E36 | the 11th level does not (rule 2, O1) | level 10's bid amount to 30 at 99, at -10 s | 60 s: 0.000000 and 0 |
| E37 | an ask level that empties (rule 2, O3) | the asks of levels 9 to 24 emptied at -10 s | 60 s: 1.000000 and 1,019 (the 101.9 x 10 taken away) |
| E38 | a bid level that empties (rule 2, O3) | the bids of levels 9 to 24 emptied at -10 s | 60 s: -1.000000 and 991 |
| E39 | an empty level filled again (rule 2, O3) | the asks of levels 9 to 24 emptied at -20 s, level 9's ask back as 101.9 x 5 at -10 s | 60 s: 0.333333 (509.5 over 1,528.5) and 1,529 |
| E40 | the acceleration, all in the last 5 s (rule 10) | bid +200 at -3 s | S11 12.0000 (12 x 200 / 200) |
| E41 | the acceleration, half (rule 10) | bid +200 at -30 s and +200 more at -3 s | S11 6.0000 |
| E42 | the acceleration, nothing in the last 5 s (rule 10) | bid +200 at -30 s | S11 0.0000 |
| E43 | the acceleration rounded once (rule 10) | level 0's bid amount to 15 at -30 s (+500), to 17 at -3 s (+200) | S11 3.4286 (12 x 200 / 700 = 3.428571) |
| E44 | the acceleration with its 60 s empty (rule 10) | no row stamped between -35 and -10 s | S11 empty BOOK_HOLE (the 5 s is seen), stale |
| E45 | the market median, odd (rule 11) | roster BTC, ETH, SOL: BTC bid +200, ETH level 0's ask amount 12 (-202), SOL bid +200 and ask amount 12 in one row (-2 over 402), all at -10 s | S12 -0.004975 (between -1 and +1), coverage 3 |
| E46 | the market median, even (rule 11) | BTC bid +200, ETH ask amount 12 at -10 s; SOL silent after -20 s | S12 0.000000 (the mean of +1 and -1), coverage 2 |
| E47 | the median of the exact ratios (rule 11) | BTC level 0's bid amount to 25,010.015 at -20 s (+2,500,001.5), to 10.03 at -10 s (-2,499,998.5): 3 over 5,000,000; ETH quiet; SOL silent after -20 s | S12 0.000000 (the mean of 0.0000006 and 0 is 0.0000003; rounded first, 0.000001 and 0, it would be 0.000001) |
| E48 | a coin out by a bad row, and a repeated row counted (rule 11) | BTC a crossed row at -10 s; ETH bid +200 twice at -10 s; SOL quiet | S12 0.500000 (the mean of ETH +1 and SOL 0), flagged BAD_INPUT:BTC and DUPLICATE_ROW:ETH, coverage 2 |
| E49 | every coin out (rule 11) | BTC silent after -20 s, ETH's file of D missing, SOL's book stopped too | S12 empty ALL_COINS_EMPTY, not stale |
| E50 | every coin out for one reason (rule 11) | roster BTC and ETH, both silent after -20 s | S12 empty BOOK_HOLE, stale |

**The clock (rule 17, edition 4):** read at step+<s>: the day row s seconds after m (m a minute end); NO_ROW: the setting has no step there. "bid +200" is level 0's bid from 100 x 10 to 100 x 12.

| Case | Edge | Planted | Expected |
|---|---|---|---|
| E51 | a full day of each clock (rule 17) | a whole day | S01, S02, S06, S07, S11: 17,280 rows per coin; S03, S08: 2,880; S12: 2,880 market rows; S05, S10: 1,440 |
| E52 | a 5 s step that is no minute end | bid +200 at +3 s; read at step+5 | 5 s: 1.000000 and 200, known_at +4.05; 1 s: 0.000000 and 0; S11: 12.0000 (the 5 s gross is the 60 s gross); 30 s, 60 s and S12: NO_ROW; seen at e only 200 |
| E53 | a 30 s step | bid +200 at +20 s; read at step+30 | 30 s: 1.000000 and 200, known_at +29.05; 5 s: 0.000000; S11: 0.0000; S12: 0.500000 (BTC 1, ETH 0), coverage 2, known_at +29.05; 60 s: NO_ROW |
| E54 | a row stamped exactly at a step, received after it | bid +200 stamped +25 s (received +25.05 s); read at step+25 | 5 s: 0.000000 and 0, known_at +24.05; 1 s: 0.000000; S11: empty NO_FLOW (its 60 s window holds no flow received by the step) |
| E55 | the same row at the next steps | the same; read at step+30 | 5 s: 0.000000 and 0 (stamped at e - 5 s); 30 s: 1.000000 and 200, known_at +29.05; S12: 0.500000, coverage 2 |
| E56 | a 5 s step after midnight, D-1 missing | m 00:00, BTC's file of D-1 missing; read at step+20 | 1 s and 5 s: 0.000000 and 0 (e - 5 s - 15 s is 00:00:00, not before it); S11: empty NO_FILE (its 60 s window needs D-1); 30 s: NO_ROW |
| E57 | the 5 s step before it | the same; read at step+15 | 1 s and 5 s: empty NO_FILE |
| E58 | a silence before a 5 s step | no row stamped between -30 s and +3 s; read at step+5 | 5 s: empty BOOK_HOLE, stale; seen at e only: 0.000000 and 0; 1 s: 0.000000 |
| E59 | the market at a 30 s step with a coin silent | roster BTC, ETH and SOL; SOL silent after +10 s; bid +200 on BTC at +20 s; read at step+30 | S12: 0.500000 (BTC 1, ETH 0; SOL out, BOOK_HOLE), coverage 2, known_at +29.05 |

## 5. Test cases (edition 4, CLK, 6 Oct 2026: prod_D4_v2.py cb02c075075b7490, SETTINGS_D4_V2.tsv 07ce227809480339; results)

Edition 4 passed by THE CLOCK FAST PATH (hb/JUDGE.txt FOR CLK 20:04:13Z, the owner's 'yes, I approve': a clock-only edition; no rule of a value changes), through the one shared recompute work_CLK/fastpath/clock_recompute_v1.py 9027abe2f0d4fbd2 (FOR CLK 21:41:50Z (1)), on root_phase1 (37 coins), jobs 8589 (20 Jul) and 8590 (21 Jul), each rc 0:

| Check | 20 Jul (job 8589) | 21 Jul (job 8590) |
|---|---|---|
| F1 alignment: every as_of on the 5 s grid and on its own step; per coin no step missing, extra or twice (24 names) | 0 | 0 |
| F2 minute ends: every row of edition 3 (prod_D4_v1.py 9fb5a524582673ee) day() equal to edition 4's row there | 1,175,040 equal, 0 not | 1,175,040 equal, 0 not |
| F3 the recompute: every row of the 16 fast names at every step equal to edition 3's own coin_row() and market_row() there | 6,825,600 equal, 0 not; the recompute's minute ends 0 not equal | 6,825,600 equal, 0 not; 0 |
| F4 look-ahead: known_at missing or after as_of | 0 of 7,251,840 rows | 0 of 7,251,840 rows |
| F5 T5: day() twice | 70233ba0075b3fdc twice | 41c9d9b74e13e0b0 twice |
| F6 the clock break (every fast value one step late) fails F3 | CAUGHT, 13,650,160 rows | CAUGHT, 13,650,160 rows |

Also run before the fast path was ruled: T1 on the 61 cases of work_CLK/cards/EDGES_D4_V3_d1.tsv 6e8f790e6df4660f, 61 of 61 PASS, and its 8 breaks all caught (job 8580, rc 0).

INSTALL PASS D4 prod_D4_v2.py cb02c075075b7490 CLOCK FAST PATH PASS jobs 8589,8590

## 5. Test cases (editions 1 to 3, run in the test step)

| Test | What runs | Passes when |
|---|---|---|
| T1 Edge cases | each case planted as files (plant_Q4_v3.py), run through the producer (prove_D4_v1.py): a case at m through day(), a case at a fire through at() | every setting the case is about gives its exact answer, flags, stated stamps and stated variants; E1 refused |
| T2 Two readings | each case through the independent reading (oracle_D4_v1.py): edges_check_v14.py --card | it equals the hand answer (EDGES D4 PASS, SELFTEST ALL EXPECTATIONS HOLD) |
| T3 Real days | 17 Sep (then 28 Jul and 19 Aug): every setting and variant, at every minute end, for 3 coins and the market | every value, reason and flag equals the independent reading on the day's raw rows (oracle_D4 real_day), or the difference is explained to the row |
| T4 Stamps and empties | every value of a day() run | the 8 stamps filled; empty never 0; known_at never after as_of; the stamper refuses a value beside a reason and a known_at after as_of |
| T5 Same bytes | day() run twice on 17 Sep | the same hash |
| T6 Levels | from T3 | the per-coin and market scale written into part 1 (not run in this edition) |

## Edition 5: its tests (CLK, 7 Oct 2026)

- T1 (the edition against the one before): job 9069 (d4_t1_v2.py 7f35b4aa97abd96f): ev_all = ev on 300 planted Flows (bad, repeated and late rows, holes, files missing) and on the real flows of TRX (1,063,611) and ETH (2,620,856) of 20 Jul at the 17,280 ends, W 1 to 120 s, both at_e; coin_job of TRX and ETH equal to prod_D4_v2's (the cpu of one coin: TRX 2.2 -> 0.8 s, ETH 3.5 -> 2.1 s).
- T2 (planted breaks caught): job 9069: a row received after the end kept; the bad mark not read; S11's 5 s window read at 60 s: 3 of 3.
- T3 (the values): no value changes: T5 gives the bodies of the final parts byte for byte (19 Jul r6 and 20 Jul r7, built by prod_D4_v2).
- T4 (stamps): job 9104: every row of both T5 files through prod_D4_v3's stamp_rows(): 7,251,840 rows stamped, 0 refused, each day.
- T5 (byte-identical to the final parts): job 9066 (t5_speed_v5.py c7b91b10c75d5159, day(D, workers=8, budget_mb=4000), l0b_write_v2, the banner line apart): 19 Jul a427b92ea9a38969 = volat_l0b/20260719_r6/D4.tsv.gz (7,251,841 lines), cpu 73.5 s, day() 12.9 s, peak 6,136 MB at 8 workers; 20 Jul d3a29293b2d12a74 = volat_l0b/20260720_r7/D4.tsv.gz, cpu 79.5 s, day() 14.5 s, peak 6,602 MB (pool 8834: 142 s cpu, 10.4 GB). The driver runs 4 workers. The T5 files: work_CLK/speed/t5_9066/20260719/D4.tsv.gz and 20260720/D4.tsv.gz.

INSTALL PASS D4 prod_D4_v3.py ff9defe40f81420c T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9069,9066,9104

## Edition 3 returns (card V6, CLK for the JUDGE, 7 Oct 2026 17:0xZ, PAPER F258)

CARD_D4_V6 = CARD_D4_V5 (84f9684cfec74d9e, above, unchanged) with this section only. Edition 3 (code/prod_D4_v3.py ff9defe40f81420c) was put back to edition 2 at 15:20Z (row 159, registers/ARCH_D4_V4.md) when LYD's refill 9176 failed on it in fill_LV5_v10's at_many_D4. The fault was fill_LV5_v10's, not edition 3's (job 9262): its keep_run leaves a _run with no 'mode' in the module, so a second day in the same fill process runs in 'day' mode; edition 2 fails the same way with two days in one process, and a build fills one day per process.

The fill test (FOR ALL 15:12:08Z), job 9278: edition 3's window fills of 6 to 20 Jul under its own key (fill_LV5_v10, check 1, one python per day) against edition 2's fills of work_LV5/fill/D4_2422e34b334faf9d: 15 days, 2,215 engine-second rows, 0 differ: EQUAL. The fills: work_CLK/speed/d4fill/f_9278/fill/D4_5d2b1881eb38e4f1.

The builder test (FOR ALL 15:47:47Z), job 9286: edition 3's row installed into a COPY of the register, then a real 1-member test pool of D4 on day_build_v54 b64514251dbcc923 (pool 9290, 20 Jul, VOLAT_STORE the raw copy): MEMBER D4 END rc 0 in 40.2 s, cpu 89.0 s, peak 5,529 MB (20 Jul r11, edition 2: 181.8 s, cpu 629.1 s, peak 10,497 MB).

INSTALL PASS D4 prod_D4_v3.py ff9defe40f81420c T1 PASS T2 PASS T3 PASS T4 PASS T5 PASS jobs 9069,9066,9104,9262,9278,9286
(T1 to T5: edition 3's own, card V5 above; the fill test 9278 (with 9262) and the builder test 9286.)
