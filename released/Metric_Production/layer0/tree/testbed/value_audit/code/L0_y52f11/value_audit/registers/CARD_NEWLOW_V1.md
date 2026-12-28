# NEWLOW: the card (edition 1)

Edition 1 (5 Oct 2026, the JUDGE lane WI, PAPER F258): producer NEWLOW gives own_newlow(c, n) of E1_WHY_LABELS_V1's dialect, which no producer gives (registers/WORD_INPUTS_MAP_V1.tsv: HOW-FRESH of E1_WHY_LABELS_V1, rules PRICE-RUNNING and DONE). Sources: E1_WHY_LABELS_V1.tsv line 2 ("own_newlow(c, n) the coin's own close at minute c at or beyond every earlier close within the last n minutes, the alarm's way (c = 0 reads True for a BURST alarm); side the fire's side; c the minute"), line 1 (the minute families are re-read at every minute after the fire from the market row m0 + c) and its HOW-FRESH rows (PRICE-RUNNING: own_newlow(c, d('fresh_newlow_min')); DONE: ... and not own_newlow(c, 5)); E1_WHY_DIALS_V1.json fresh_newlow_min (3 minutes: "a new extreme the alarm's way inside the last 3 minutes = the price move still running"); CARD_SIDE_V1.md (up); CARD_C1 (the price: the mid of the top of book, book_ticker). Old values and old code are never a source.

## 1. Purpose and meaning

**What it is.** After a fire, at each minute c, is the coin's own price still making new extremes the alarm's way: for a down alarm (side LONG) is the close at minute c at or below every close of the n minutes before; for an up alarm (side SHORT) at or above. 1 (True) or 0 (False).

**What it is used for.** HOW-FRESH: PRICE-RUNNING (no flow of note, but the price still makes a new extreme the alarm's way within 3 minutes) and DONE (the forced flow is over only when the price no longer makes a new 5-minute extreme).

**How to read it.** 1 = the price move is still running the alarm's way; 0 = it is not. At or beyond: a close equal to the lowest (highest) earlier close counts as new. Empty with its reason when a close is missing (a book hole, no file), when the fire's side is empty, and at c = 0 until ALARM-KIND has a producer.

**Who reads it.** Left out of this copy: which of our strategies and labels read these settings, and how. (The empty lines keep the line numbers that other documents name.)







**The five decisions.** Left out of this copy: which setting helps with the entry, the side, fade or ride, the exit and the why. Every card has to say it for all five.

**The settings** (registers/SETTINGS_NEWLOW_V1.tsv).

| Setting | scope | n (minutes) | c | Metrics |
|---|---|---|---|---|
| S01 | fire and minute c | 5 (the table's number) | 0 to 240 | own_newlow(c, 5) |
| S02 | fire and minute c | fresh_newlow_min (E1_WHY_DIALS_V1.json, read by the producer: 3 today) | 0 to 240 | own_newlow(c, d('fresh_newlow_min')) |

The scale and the limits: filled by the test run (T6).

## 2. Inputs and outputs

**Inputs.** SIDE S02 (up) of the fire (prod_SIDE_v1.py: the fire's coin, t, fid); the coin's USDT book_ticker rows of the UTC days of m0 - 5 min to m0 + 240 min, read through the book_ticker reader as C1 reads them (the mid of the top of book in force at a minute end, C1's rules); ALARM-KIND's word of the fire for c = 0 (no producer yet).

**Outputs.** One row per fire of D and minute c = 0 to 240, keyed by (fid, c), as_of m0 + c min: 1, 0 or empty with its reason. day(D): every fire of D (SIDE's rows) at every c; at(e, coin, fid): the c of the last full minute end at or before e.

The 8 stamps (A1's table): producer (NEWLOW, SIDE, the book reader and the stamper, each with sha16); source (every file read, with sha16); as_of m0 + c min; known_at the latest arrival of the book rows read and SIDE's known_at, never after as_of; age_at_entry (at a fire: the fire second less as_of); max_staleness 30 s (C1's: a top older than 30 s at a minute end is a hole); stale true when a close is empty because the book went quiet (BOOK_HOLE); empty_reason none or the reason.

- Beside, switched off: V-STRICT ('<setting>.strict_off': beyond, not at: a tie is 0).
- Empty reasons: BOOK_HOLE (C1's: no top standing within 30 s at a minute end of the window), NO_FILE (A1's: no book file of a needed day), the SIDE reasons passed on (NO_FIRE, BAD_INPUT, TWO_SIDES, NO_FILE), UNDEFINED (WORDS's: c = 0 while ALARM-KIND has no producer).
- Flags: none of its own; C1's book flags passed on.

## 3. Where the information comes from, and how it is processed

**Source.** SIDE's row of the fire; the book_ticker reader's rows of the coin (bid, ask, stamp, arrival), as C1 reads them; the dials file E1_WHY_DIALS_V1.json (fresh_newlow_min, read at load, its sha16 in the manifest).

**The rules.**
1. m0 is the fire's last full minute end (A1 rule 12; m0 = e for a fire exactly at a minute end); minute c is the minute end m0 + c min, c = 0 to 240 (OPEN-2) [E1_WHY_LABELS_V1 line 1: re-read at every minute after the fire from the row m0 + c].
2. close(u): the mid ((bid + ask) / 2, exact decimal) of the coin's top of book in force at the minute end u, by C1's rules (the last good row stamped and received by u; no top standing within 30 s of u: empty BOOK_HOLE) [CARD_C1: the price is the mid of the top of book].
3. For c >= 1, with x = close(m0 + c min) and the earlier closes close(m0 + (c - j) min) for j = 1 to n (the n minute ends before minute c; they reach before m0 when c < n): when up is 0 (side LONG, a down alarm) the value is 1 when x is at or below every earlier close, else 0; when up is 1 (side SHORT) 1 when x is at or above every earlier close, else 0 [E1_WHY_LABELS_V1 line 2: "at or beyond every earlier close within the last n minutes, the alarm's way"].
4. At or beyond: a close equal to the extreme of the earlier closes gives 1. Beside, switched off, V-STRICT: strictly beyond (a tie gives 0).
5. c = 0: 1 when the fire's ALARM-KIND word is BURST [E1_WHY_LABELS_V1 line 2: "c = 0 reads True for a BURST alarm"]; for a DRIFT alarm the rule of 3 at u = m0 (OPEN-1); while ALARM-KIND has no producer (its inputs g_ret_60s and g_r60_sig: WORD_INPUTS_MAP_V1), empty UNDEFINED.
6. The empty law: SIDE's up empty gives its reason; any close of rule 3 empty gives its reason (the first by time); the value is never 0 for an empty input [WORDS rule 5].
7. n of S02 is the dial fresh_newlow_min as the dials file holds it (3 today), never written into the code or the settings; n of S01 is 5, the table's own number.
8. known_at: the latest arrival of the book rows read and SIDE's known_at; a row received after the minute end it serves is never read [WORDS rule 4].
9. day(D) and at() call one function [STEP2 skill 4].

**OPEN.**
- OPEN-1 c = 0 for a DRIFT alarm: A (recommended) the rule of 3 at m0; B 0 (the table names only the BURST case).
- OPEN-2 the last minute: A (recommended) c up to 240, the clocks of the hindsight families (E1_LABELS_V2 PATH-FUEL: 15 to 240); B no end (every minute of D and D+1).

## 4. Edge cases

Day D = 2026-08-21, m = 12:00; the fire is ETH at +10 s (m0 = m) of the engine's EXHAUSTION list, down (side LONG, up 0) unless said; the plant: Y3's fire grammar and 'close:<COIN>:<k>:<mid>' = the coin's close at the minute end m + k min only (a book_ticker row at that minute end less 1 s, bid = mid - 0.01, ask = mid + 0.01, received at its stamp; the background close is 100 at every other minute end; 'hole:<COIN>:<k>' = no book row of the coin within 30 s before the minute end m + k min); read S01 at c = 1 unless said. Every case is a row of registers/EDGES_NEWLOW_V1.tsv.

| Case | Edge | Planted | Answer |
|---|---|---|---|
| E1 | a new low | close(1) 99 | S01 1; S02 1 |
| E2 | a tie at the low | every close 100 | S01 1; S02 1; V-STRICT 0 |
| E3 | an earlier close lower | close(-2) 99, close(1) 99.5 | S01 0; S02 0 |
| E4 | the first close of the n = 5 window (c - n = -4) | close(-4) 99, close(1) 99.5 | S01 0; S02 1 (outside its 3) |
| E4b | just before the window | close(-5) 99, close(1) 99.5 | S01 1; S02 1 |
| E5 | the last close of the window (c - 1 = 0) | close(0) 99, close(1) 99.5 | S01 0; S02 0 |
| E6 | n = 3 edge (c - 3 = -2) against n = 5 | close(-3) 99, close(1) 99.5 | S01 0; S02 1 |
| E7 | an up alarm, a new high | ETH up at +10 (side SHORT); close(1) 101 | S01 1; S02 1 |
| E7b | an up alarm, a lower close | ETH up; close(1) 99 | S01 0; S02 0 |
| E8 | a book hole at minute c | no book row of ETH within 30 s of m + 1 min | S01 EMPTY BOOK_HOLE, stale true |
| E9 | the fire's side empty | a bad ETH row at +10 (no dir) | S01 EMPTY BAD_INPUT |
| E10 | c = 0 | read at c = 0 | S01 EMPTY UNDEFINED (no ALARM-KIND) |
| E11 | c = 2 | close(1) 98, close(2) 99 | S01 0 at c = 2 |
| E12 | a fire exactly at the minute end | ETH down at +0 (m0 = m); close(1) 99 | as E1: S01 1 |

N1 to N8 for the inputs built on: N1 SIDE empty (E9), the book empty (E8); N4 a window crossing 00:00 (a fire at 00:02, c = 1: closes of D-1 at 23:57 to 23:59 read from D-1's file): planted in step 3; N5 the read at a fire (rule 1: the last full minute end); N8 a book row received after its minute end is not read (rule 8).

## 5. Test cases

| Test | For NEWLOW |
|---|---|
| T1 Edge cases | the 14 cases of EDGES_NEWLOW_V1.tsv through prod_NEWLOW_v1.py |
| T2 The independent reading | code/oracle_NEWLOW_v1.py from this card only: the same answers; edges_check_v14.py --producer NEWLOW --tag NEWLOW |
| T3 The real days | 17 Sep 2026: every engine EXHAUSTION fire, c = 1 to 240, the closes recomputed apart from the raw book_ticker files: 0 differ |
| T4 Stamps and empties | the 8 stamps filled; empty never 0; known_at never after as_of |
| T5 Same bytes | day(D) twice: the same sha16 |
| T6 Scale and limits | the share of 1 per c and side, written into part 1 |

