# FIRE fire_identity: the card (edition 2)

**Edition 2 (NAU, 6 Oct 2026 17:1xZ)** = edition 1 (registers/CARD_FIRE_V1.md c0a793da16375657, never put to review) with only the words of S01: W30 and W40 are written W_THIRTY and W_FORTY, as the house writes its words without a digit (PRE_FIVE, not PRE5: the checker edges_check_v14 reads an exact word as capitals and underscores only). Nothing else changed.

Producer FIRE: for every fire of a day, three words and a count: its kind (CUSUM, W_THIRTY, W_FORTY: the windows CUSUM, CUSUM_W30, CUSUM_W40), the side its trigger saw (UP, DOWN), the side we trade it (LONG, SHORT: the fade), and how many fires its coin had at that same moment (1, or 2 and more with a twin). Stream: the fire list, the engine's triggers, read through code/prod_reader_fire_list_v1.py (bd163d9fe632c1b3; spec registers/SOURCE_SPEC_fire_list_V2.md 4ed4a72d3c850aaa). Status: step 1, defined for the owner's OK (NAU for the JUDGE, 6 Oct 2026; board 4e; the JUDGE's FOR NAU 14:05:22Z; LYD's addendum of 10:43:55Z, its choice A: no built-day file holds a fire's trade side or its trigger dir as a value, and L1's SIDE OWN setting and L2's cells per side need it). No number in this card is measured except the counts of part 6 (a read-only check of the engine files of 5 days).

Records this card rests on: the owner's fire-list ruling of 5 Oct 2026 04:40 UTC (registers/CARD_Y3_V9.md 5db54644b448e8f1 line 13: the fires are the engine's recorded CUSUM EXHAUSTION triggers, the rows of layer2_fires_<D>.jsonl of mode EXHAUSTION and trigger_type CUSUM, CUSUM_W30 or CUSUM_W40, every window kept and tagged; an IGNITION row and a V2 row are no fires; the replay is never mixed); the spec's sides (SOURCE_SPEC_fire_list_V2.md line 18: "dir and fire_dir are the trigger's side; trade_dir is ours, and for an EXHAUSTION card it is the fade, the opposite of the trigger's dir (Q-L1). The owner's names (LONG = we buy) are the trade_dir"); Y3's reading of the sides (CARD_Y3_V9.md line 17: "up = the CUSUM saw the price rise, the reader's LONG; down = the price fall, its SHORT"; line 24: "his LONG fade (we buy the dip) is a fade of a down fire, his SHORT fade (we sell the rip) a fade of an up fire"); THE FIRE ID FORM (the JUDGE, 5 Oct 2026: a row that belongs to a fire carries fid=<fid> in its flags; CARD_Y3_V9 rule 24).

## 1. Purpose and meaning

**What it is.** A fire is one row of the engine's trigger list: one coin, one moment t, one CUSUM window, mode EXHAUSTION (CARD_Y3_V9 rule 1). FIRE writes, for each fire of D, what the fire is: its kind (the window: CUSUM, W_THIRTY or W_FORTY), the side its trigger saw (UP: the price rose; DOWN: it fell) and the side we trade it (the fade: SHORT after an UP fire, LONG after a DOWN fire).

**What it is used for.** Every layer that splits fires by kind or by side: L1's SIDE OWN setting and L2's LONG and SHORT cells (LYD 10:43:55Z), the grading of a fire by our side, any count of fades by side. Today the side lives only in the reader (the cards' trade_dir, and only for booked positions); FIRE puts it in the built day, stamped and sealed, so every layer reads one sealed source.

**How to read it.**
- A row is a fire, keyed by its fid (flags fid=<fid>): join FIRE to Y1 and Y3 by fid. The fid is the engine's own (base <COIN>_<int t>, W30 and W40 suffixed _w30 and _w40), never rebuilt from t: on 19 Aug, 8 W30 fids name the second before their t (part 6).
- S02 is the trigger's side, S03 ours: they are always opposite (rule 5). LONG means we buy.
- A day with no engine file has no row (no fire was seen; its source stamp names the file missing: rule 8). An empty value appears only at a moment the caller names (at()): no fire of the coin there (NO_FIRE) or no file (NO_FILE).
- Thin: the engine feeds 18 to 32 coins a day and never BTC (spec F7); 100 to 301 fires a day on the 5 days measured (part 6).

**Who reads it.** Nobody yet. Planned: L1 (SIDE OWN: the fire's own side) and L2 (cells per side), drafted by LYD (registers/ARCH_REDESIGN_L1_V1.md 17c80fb8686455bd, waiting for its ruling).

**The five decisions.** Side: S03 (ours) and S02 (the trigger's); S04 says when one move fired more than one window. Entry, fade or ride, exit, why: none (FIRE says what a fire is, not whether to trade it).

**The settings.**

| Setting | Name | Value | Rule |
|---|---|---|---|
| S01 | kind | CUSUM, W_THIRTY or W_FORTY: the fire's window, from its trigger_type CUSUM, CUSUM_W30, CUSUM_W40 | 3 |
| S02 | trigger_dir | UP or DOWN: the trigger's side (the file's dir LONG: the CUSUM saw the price rise, UP; SHORT: it fell, DOWN) | 4 |
| S03 | trade_side | LONG or SHORT: our side, the fade: SHORT for an UP fire, LONG for a DOWN fire | 5 |
| S04 | co_fires | 1, 2 or 3: the fires of the coin at this fire's t, this one included (2 or 3: another window fired at the same moment, a twin; O5) | 13 |

Unit: S01 to S03 a word, S04 a count. Clock: AT_FIRE (one row per fire, at its t). Fifths: NO (words and a count of 1 to 3; AT_FIRE information, the owner's rule). The 4 proposed rows of the list of record (registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718): judge_scratch/work_NAU/fire/CLOCK_FIFTHS_ROWS_FIRE_V1.tsv.

**The scale and the limits**: filled by the test run (T6).

## 2. Inputs and outputs

**Inputs**, for a day D:

| Input | File | Days read |
|---|---|---|
| the engine's triggers | VA/db/data_storage/layer2_fires_<D>.jsonl, else .jsonl.gz (links to the drive), through the reader's engine pack, checked against the expected sha16 the caller names | D only |
| the moment e and the coin (at()) | the caller | |

No roster is read: every fire of the list is written, whatever its coin (the engine's own coins, spec F7). No producer is read.

**Outputs**, per setting:
- day(D): one row per fire of D (rule 1), as_of its t (integer microseconds, exact), the coin as the file writes it (PEPE and SHIB without 1000), the value a word (S04 a count), flags fid=<fid> (rule 7). Rows: 4 per fire (part 6: 100 to 301 fires a day).
- at(e, coin): the fires of that coin stamped exactly at e: one row per setting, S01 to S03 the words of the fires joined by _AND_ in the order of their fids (one fire: its word), S04 their count; no fire of the coin at e: empty NO_FIRE (rule 9). As Y3's at(), its rows carry no fid flag (the caller names the moment and the coin).
- The 8 stamps:

| Stamp | Content |
|---|---|
| producer | FIRE, the reader and the stamper, each with sha16 |
| source | the engine file of D, with its sha16 (a missing file named as missing) |
| as_of | the fire's t (at(): e) |
| known_at | the fire's t: a trigger row is written at its fire and the list has no write stamp (spec A1); empty: e |
| age_at_entry | at a fire: the fire second less as_of |
| max_staleness | 739 s, the engine list's normal gap (spec F6), as Y3 |
| stale | false: a fire's identity does not age |
| empty_reason | none, or the reason |

- Variants beside: none.
- Empty reasons: NO_FILE, NO_FIRE.
- Flags: DUPLICATE_ROW.
- A changed file: REFUSED, nothing written (A1 rule 15).

## 3. Where the information comes from, and how it is processed

**Source.** The engine's trigger log layer2_fires_<D>.jsonl (spec Q-E1 to Q-E3: appended at the fire; one JSON object a line: coin, t, dir, mode, trigger_type, fid, k, px ...), read once into the reader's engine pack (prod_reader_fire_list_v1.py parse_engine: t in integer microseconds, dir +1 for LONG and -1 for SHORT, a bad row marked by its why bits, a repeated fid marked dup).

**Processing.** Each line is a requirement; its ruling is in brackets.
1. The fires of D: the rows of the engine file of D with a valid t, neither bad (no bit of the reader's why) nor repeated (the reader's dup: a fid seen earlier in the file), of trigger_type CUSUM, CUSUM_W30 or CUSUM_W40 and of mode EXHAUSTION. An IGNITION row, a V2 row, a bad row and a repeat are no fires and give no row. [the owner's fire-list ruling, 5 Oct 2026 04:40 UTC; CARD_Y3_V9 rule 1]
2. One row per fire and setting, as_of the fire's t, in the order of the file; the coin as written. [THE FIRE ID FORM]
3. S01: CUSUM for trigger_type CUSUM, W_THIRTY for CUSUM_W30, W_FORTY for CUSUM_W40 (a word without a digit, as the house writes PRE_FIVE). [CARD_Y3_V9 rule 1: every window a fire of its own, tagged by its trigger_type; O1]
4. S02: UP when the row's dir is LONG (the reader's +1), DOWN when it is SHORT (-1). [CARD_Y3_V9 line 17; O2]
5. S03: the fade, against the trigger: SHORT when S02 is UP, LONG when S02 is DOWN. [spec Q-L1 and line 18; CARD_Y3_V9 line 24]
6. known_at: the fire's t (spec A1); stale false.
7. Every row of day() carries the word fid=<fid> in its flags, the engine row's fid as the reader gives it (never rebuilt from t), with its other flags, comma joined, the words in sorted order. [THE FIRE ID FORM; CARD_Y3_V9 rule 24]
8. A day with no engine file (no .jsonl and no .jsonl.gz) gives no row, its source stamp naming the file missing; a file of 0 bytes is read: no fire, no row. [the reader: no file of the day is NO_FILE; O3]
9. at(e, coin): the fires of the coin (rule 1) whose t is e exactly: one row per setting, S01 to S03 their words joined by _AND_ in the order of their fids, S04 their count, known_at e; no such fire: empty NO_FIRE; no engine file of e's UTC day: empty NO_FILE. A fire after e, even by a fraction of a second, is not read. [the step 2 form; CARD_Y3_V9 S15's _AND_ for ties; O4]
10. A repeated fid: the first row in the file is the fire; its rows carry the flag DUPLICATE_ROW:<coin>, at() included. [A1 rule 10; CARD_Y3_V9 rule 15 and its OPEN-8 A: counted once]
11. Every engine file read is checked against its expected sha16: a changed file stops the run and nothing is written. [A1 rule 15; CARD_Y3_V9 rule 18]
12. The replay is never read; neither are the positions (the cards' trade_dir is a check of T3, never a source). [the owner, 5 Oct 2026 04:40 and 05:27 UTC]
13. S04: the number of fires (rule 1) of the fire's coin whose t equals the fire's t, the fire itself included. [O5]

**OPEN choices**: O1 to O4 in part 6, each applied at the recommendation until the owner rules.

## 4. Edge cases

Each case is a small planted input and its exact answer, in the grammar of code/plant_Y_v4.py (d715849629dc40cb, read only: its docstring): the engine list (items ending :E), times in seconds from the minute end m (12:00 of 21 Aug 2026, D; m = 1787313600 s), the filler always planted (a V2 row of ZZZ, mode V2, at m + 369.5 + 739 k on D-1 and D: no fire). Read at m: at(m, ETH), unless said; a structure case (rows=n) counts ETH's rows of day(D) per setting. EDGES_FIRE_V1.tsv holds the same rows as data (an answer "empty X" there is EMPTY:X). The stream's own cases are the reader's (registers/EDGES_READER_fire_list_V1.tsv 9a41f095c02c745b: a bad row, a repeated fid, a row of another day, a missing or changed file); here each with FIRE's answer.

| Case | Edge | Planted | Answer |
|---|---|---|---|
| N1a | input empty: no engine file of D | file:E:D:none; fire:f1:ETH:0:up:EXH:base:E | S01 to S04 empty NO_FILE; stamps S01 known_at 0, stale false |
| N1b | the engine file of D is 0 bytes (no row, the filler neither) | file:E:D:empty | S01 to S04 empty NO_FIRE |
| N1c | the engine file of D changed after its sha16 was taken | fire:f1:ETH:0:up:EXH:base:E; file:E:D:changed | REFUSED (every setting; nothing written) |
| N2 | no fire at e: only the filler | (the filler only) | S01 to S04 empty NO_FIRE |
| N5 | the read at a fire at a non-whole second: e = m + 0.45 s | fire:f1:ETH:0.45:up:EXH:base:E; read at fire+0.45 | S01 CUSUM; S02 UP; S03 SHORT; S04 1; stamps S01 known_at 0.45, stale false |
| N8 | a fire 0.01 s after e is not read | fire:f1:ETH:0.01:up:EXH:base:E | S01 to S04 empty NO_FIRE |
| N8a | a fire 0.01 s before e is not the fire at e | fire:f1:ETH:-0.01:up:EXH:base:E | S01 to S04 empty NO_FIRE |
| E1 | a base fire, UP | fire:f1:ETH:0:up:EXH:base:E | S01 CUSUM; S02 UP; S03 SHORT; S04 1; stamps S01 known_at 0, stale false |
| E2 | a base fire, DOWN | fire:f1:ETH:0:down:EXH:base:E | S01 CUSUM; S02 DOWN; S03 LONG; S04 1 |
| E3 | a W30 fire, UP | fire:f1:ETH:0:up:EXH:w30:E | S01 W_THIRTY; S02 UP; S03 SHORT; S04 1 |
| E4 | a W40 fire, DOWN | fire:f1:ETH:0:down:EXH:w40:E | S01 W_FORTY; S02 DOWN; S03 LONG; S04 1 |
| E5 | an IGNITION row of the coin at e is no fire | fire:f1:ETH:0:up:IGN:base:E | S01 to S04 empty NO_FIRE |
| E6 | a V2 row of the coin at e is no fire | v2:ETH:0 | S01 to S04 empty NO_FIRE |
| E7 | a bad row of the coin at e (its dir empty) is no fire | bad:b1:ETH:0:nodir:E | S01 to S04 empty NO_FIRE |
| E8 | a repeated fire is one fire, flagged | fire:f1:ETH:0:up:EXH:base:E; dup:f1 | S01 CUSUM; S02 UP; S03 SHORT; S04 1; flags DUPLICATE_ROW:ETH on each |
| E9 | two fires of the coin at one moment (twins), the sides opposite | fire:f1:ETH:0:up:EXH:base:E; fire:f2:ETH:0:down:EXH:w30:E | S01 CUSUM_AND_W_THIRTY; S02 UP_AND_DOWN; S03 SHORT_AND_LONG; S04 2 |
| E10 | three fires of the coin at one moment, written W40, base, W30: joined in fid order, not file order | fire:f1:ETH:0:down:EXH:w40:E; fire:f2:ETH:0:down:EXH:base:E; fire:f3:ETH:0:down:EXH:w30:E | S01 CUSUM_AND_W_THIRTY_AND_W_FORTY; S02 DOWN_AND_DOWN_AND_DOWN; S03 LONG_AND_LONG_AND_LONG; S04 3 |
| E11 | another coin's fire at e is not ETH's | fire:f1:BBB:0:up:EXH:base:E | S01 to S04 empty NO_FIRE |
| E12 | a bad row with no time is no fire and stops nothing | bad:b1:ETH:0:notime:E; fire:f2:ETH:0:up:EXH:base:E | S01 CUSUM; S02 UP; S03 SHORT; S04 1 |
| E13 | the day's rows: one row per fire and setting; an IGNITION, a V2 and a bad row give none (structure) | fire:f1:ETH:-100:up:EXH:base:E; fire:f2:ETH:-50:down:EXH:w40:E; fire:f3:BBB:-20:up:EXH:w30:E; fire:f4:ETH:-10:up:IGN:base:E; v2:ETH:-5; bad:b1:ETH:-3:nodir:E | S01 to S04 rows 2 (f1 and f2) |
| E14 | a repeated fire gives one row of the day (structure) | fire:f1:ETH:-100:up:EXH:base:E; dup:f1 | S01 to S04 rows 1 |
| E15 | a fire of D-1 is no row of D (structure) | fire:f1:ETH:-86400:up:EXH:base:E | S01 to S04 rows 0 |
| E16 | a fire at 00:00:00 of D is a row of D (structure) | fire:f1:ETH:-43200:up:EXH:base:E | S01 to S04 rows 1 |
| E17 | twins in the day: each fire its own row (structure) | fire:f1:ETH:-100:up:EXH:base:E; fire:f2:ETH:-100:up:EXH:w30:E | S01 to S04 rows 2 |

## 5. Test cases

| Test | For FIRE |
|---|---|
| T1 Edge cases | each case of part 4 planted as real files (plant_Y_v4.py, a new folder per run on the SSD: judge_scratch/work_NAU/fire/plants_FIRE_r<n>) and read through code/prod_FIRE_v1.py: at(e, ETH) for the word and count answers, day(D) for the structure cases; and on every case read at m, every row of day() equal to the reading's, with exactly one word fid=<fid> in its flags, equal to its fire's fid (THE FIRE ID FORM). Breaks, one rule at a time in every worker: rule 1 (an IGNITION row taken as a fire), rule 3 (W30 and W40 swapped), rule 5 (S03 the trigger's side, not the fade), rule 9 (at() reading a fire up to 1 s after e), rule 10 (a repeat a fire of its own), rule 13 (S04 counting other coins too), rule 7 (the fid rebuilt from t): each must fail the cases it touches |
| T2 The independent reading | code/oracle_FIRE_v1.py, written from this card only (the engine rows read from the planted file with json, not through the reader's pack; rules 1 to 13): python3 edges_check_v14.py --producer FIRE --tag FIRE --card ../registers/CARD_FIRE_V1.md --selftest gives SELFTEST: ALL EXPECTATIONS HOLD and EDGES FIRE: ... PASS |
| T3 The real days | 17 Sep (the T3 day), 28 Jul, 19 Aug, 20 Jul and 21 Jul: every fire's 4 values against a recompute written apart (the raw layer2_fires file read with json, rules 1 to 13, no reader); and two checks against other records: the fids of FIRE's rows equal the fids of Y3's fire rows of the same day (Y3's built part); S03 equals the trade_dir of every position at the fire's second on the fire's coin (spec F9: 58 to 95 a day). Every difference explained to the row |
| T4 Stamps and empties | every row stamped through prod_stamper_v2.py (stamp_rows): 0 faults; known_at the fire's t; a value beside a reason and a known_at after as_of refused |
| T5 Same bytes | day() twice on each real day: the same hash, written here |
| T6 The scale | part 1 filled: per day the fires, by kind, by side, the twins |

## 6. For the owner: the measure and the choices

**The measure** (a read-only check in the shell, NAU, 6 Oct 2026 17:0xZ: the engine files layer2_fires_<D> of 5 days read with Python's json, not the reader; they are links to the Expansion drive under VA/db/data_storage):

| Day | Fires (CUSUM / W30 / W40) | Trigger UP / DOWN (our SHORT / LONG) | Twins (2 fires of one coin at one t) | Rows that are no fire: IGNITION, V2 |
|---|---|---|---|---|
| 20 Jul | 115 (52 / 36 / 27) | 81 / 34 | 3 | 1,281; 891 |
| 21 Jul | 100 (50 / 28 / 22) | 65 / 35 | 8 | 1,221; 1,016 |
| 28 Jul | 164 (59 / 57 / 48) | 74 / 90 | 0 | 1,356; 982 |
| 19 Aug | 301 (120 / 103 / 78) | 260 / 41 | 10 | 1,035; 1,036 |
| 17 Sep | 213 (99 / 65 / 49) | 176 / 37 | 1 | 2,172; 1,207 |

On all 893 fires the fid's suffix agrees with the trigger_type (none for CUSUM, _w30, _w40), and no fid repeats. 8 W30 fids of 19 Aug (SOL, ETH, SUI, FIL, XRP, ONDO and AVAX at t 1787153261.0, TAO at 1787173333.0) name the second before their t: the fid is the engine's own name, never rebuilt from t (rule 7). Three fires of one coin at one t: never seen. The 17 Sep, 28 Jul and 19 Aug counts equal the spec's F1 (213, 164, 301).

**Your choices** (each: the options, my recommendation first, applied in this edition):

| # | Choice | Options | Recommend |
|---|---|---|---|
| O1 | Where the kind comes from | A: the trigger_type (the field that names the window; Y3 tags by it; the fid's suffix agreed on 893 of 893 fires), written CUSUM, W_THIRTY, W_FORTY. B: the fid's suffix | A |
| O2 | The words for the trigger's side | A: UP and DOWN, so LONG and SHORT only ever mean our side. B: the file's LONG and SHORT (the same two words for the trigger's side and ours) | A |
| O3 | A day with no engine file | A: no row (a FIRE row is a fire; the source stamp names the file missing). B: one row per setting at 23:59, empty NO_FILE (a row that is no fire and has no fid) | A |
| O4 | at() when two fires of the coin share the moment | A: S01 to S03 joined by _AND_ in fid order, S04 their count (the house form for ties, Y3 S15). B: at(e, coin, fid): one fire, the caller names it | A |
| O5 | S04, the twin count | A: keep it: a twin (one move firing two windows at once) is part of what a fire is, and at() needs it. B: leave it out | A |
| O6 | A producer of its own or a Y3 edition | A: this producer FIRE: small, independent, joined to Y1 and Y3 by fid. B: these 4 as fire settings of a Y3 edition 5: its 56 cases tested again and Y3 rebuilt on every day | A |

**Clock and fifths**: AT_FIRE for all 4 (one row per fire, at its t); fifths NO (words and a count of 1 to 3). The 4 proposed rows of the list of record: judge_scratch/work_NAU/fire/CLOCK_FIFTHS_ROWS_FIRE_V1.tsv.

**Not in this card** (not asked): the fire's k, px and CUSUM state (they are in the file: another producer if wanted); the IGNITION rows; the replay list (a separate list later, tagged REPLAY: the owner, 5 Oct 2026 05:27 UTC).
