# L4 GRADE: the card (edition 3, the 5-minute marks and the trail)

Edition 3 (8 Oct 2026, LAYERS; FOR LAYERS 08:38:58Z GO) = edition 2 (code/prod_L4_v2.py b3c3b57bf3610031, CARD_L4_V2.md 617a79a45500df55) + two things, nothing of edition 2 changed:
1. THE MARKS (settings G05: 0, 5, ..., 240 min): per fire and entry, `<trade>|hi|M<m>` and `<trade>|lo|M<m>`, the exact highest and lowest of the path from the entry to the mark (TRUTH_PATH's own new highs and lows, the mark inclusive). With edition 2's net at every minute (`net|M<m>`) and first touches of every line (`up_t|<x>`, `down_t|<y>`), every value at every mark is a filter in the bed.
2. THE TRAIL (settings G06): every TRUTH_TRAIL setting (S0001 to S3248: net, secs, exit of every plan, fade and ride, 60 and 240 min) copied with its stamps as `TRAIL|<setting>` (one definition: layer 0's own). The trail's state at a mark m is then a filter, never a recompute: CLOSED (with its net and exit) when secs <= 60 m; else ARMED when the grid's up_t of the plan's arm <= 60 m; else WAITING; the net if closed at the mark = net|M<m>. Word values (TRAIL, STOP, OUT, OUT_ARMED) are kept in the twin as word codes (twin W.npy, index 'words').
Tests: EDGES_L4_V3.tsv 25 cases, 106 answers exact (producer and oracle_L4_v3.py); BREAKS 12 of 12 (a mark exclusive of its moment, a series copy known at its as_of, and edition 2's ten); T3 20 Jul (layer 0B 20260720_r14): 115 fires, 487,600 rows, 0 differ; T5 byte-equal (8 files); 20 and 21 Jul every check PASS (job 9806). Cost: 19 MB and 15 MB a day, 14 to 22 s, 1.3 GB (MEM_MB 1,500).

Edition 2's card, carried forward:

# L4 GRADE: the card (edition 2, on layer 0B's TRUTH_PATH and TRUTH_GRADE)

Edition 2 (8 Oct 2026, LAYERS) = edition 1 (CARD_L4_V1.md b1a8446331168bb2, code/prod_L4_v1.py 0fa554d2b641e4a6) + THE GRID, for the owner's standing rule (8 Oct 09:5x Berlin). Edition 1's names and values are unchanged; the grid adds, per fire and entry, within 240 min (settings rows G01 to G04): `<trade>|up_t|<x>` the seconds to the first touch of +x (x = 0.1 to 3.0 by 0.1; empty NOT_REACHED), `<trade>|up_heat|<x>` the lowest net before that touch (the whole window when none), `<trade>|down_t|<y>` the seconds to the first touch of y (y = -0.1 to -5.0 by 0.1), `<trade>|net|M<k>` the net at minute k (0 to 240). So any line and any horizon is a filter in the bed: = up_t|1.2 <= 2700. 796 names a fire (edition 1: 94). New check in L4.H05: each 120-minute answer equals its grid touch. Code: code/prod_L4_v2.py, code/oracle_L4_v2.py, code/prove_L4_v2.py; registers/SETTINGS_L4_V2.tsv, EDGES_L4_V2.tsv (+ E21 to E23).

Edition 1's card, carried forward:

Edition 1 (8 Oct 2026, lane LAYERS for the JUDGE, goal 2 of the owner's day; PAPER F258) is the card of code/prod_L4_v1.py. It carries forward the old unit (daybuilds/l4_grading/ARCHITECTURE.md 8c862d337fe0c2e4: "for every fire of record, what did it EARN ... and WHEN was each label known") onto the built days (layer 0B), as the JUDGE ruled on the owner's words of 6 Oct 08:3xZ (hb/JUDGE.txt FOR L15 ). Architecture: registers/ARCH_REDESIGN_L4_V1.md.

## I. The input contract (registers/SETTINGS_L4_V1.tsv)
The code finds its settings by --settings, else L4_SETTINGS, else the newest registers/SETTINGS_L4_V<n>.tsv. Every input specific and every line is a row, never a word of the code:
- J01, J02: the producers read (TRUTH_PATH; TRUTH_GRADE for the copies). J03: the entry setting (S01: the fire list and e). J04, J05: the trades and their path settings (FADE S03, RIDE S05, both 240 min). J06 to J08: the step words (M, H, L). J09: the default horizon (120 min). J10, J11: the horizons beside (60, 240; names end '|H<h>_off'). J12: the fee (0.09; used by the mirror check only).
- Q01 to Q05: the five questions of D5 (kind judged): which read-out (high, low, close), the comparison and the line.
- R01 to R08: the recorded measures (never judged).
- C01 to C16: the copies from TRUTH_GRADE (name, trade, setting).
- What needs code: a new kind of read-out, a new part, a new key between units.

## 1. Purpose and meaning
**What it is.** For every fire of day D and each trade (FADE: the fire's side; RIDE: its mirror), five yes/no answers about what the market did within 120 minutes of the entry, with the measures beside them. L4 grades fires, never cells (cells are layer 5's).
**The five questions** (D5, the owner 6 Sep; gradings.py 9f1cc63c7fe7f086), on the path in points net of the fee (TRUTH_PATH: at the entry every path stands at -0.09):
| setting | name | yes when |
|---|---|---|
| Q01 | moved_02 | the highest within 120 min reached +0.2 (it moved for us at all) |
| Q02 | reached_06 | the highest within 120 min reached +0.6 (the arm line) |
| Q03 | never_below_1 | the lowest within 120 min stayed above -1.0 |
| Q04 | touched_3 | the lowest within 120 min went to -3.0 or below (the disaster) |
| Q05 | in_profit_end | the net at minute 120 above 0 |
**Recorded, never judged:** offer (the highest within 120), heat (the lowest), close (the net at minute 120), the seconds to the first touch of +0.2, +0.6, -1.0, -3.0 (empty NOT_REACHED), heat_before_06 (the lowest before the first touch of +0.6; the whole window when none).
**Copied from TRUTH_GRADE, never recomputed** (one definition per quantity): touch_0.5, touch_0.8, touch_1, touch_1.5 (seconds to the first touch within 240 min) and heat_before_0.5 to heat_before_1.5 (the deepest point before that touch), per trade.
**No net.** No booked exit, no money: .
**How to read it.** 1 yes, 0 no. Points are net of the fee. Seconds after the entry. Empty = no answer, with its reason (the path's own: FEED_HOLE stale, NO_FILE; NO_ROW: no path row at all; NO_POINT: no point inside the window; NOT_REACHED: the line was not touched).
**Who reads it.** Layer 5 (the cells' answers), the bed (any fire, any setting), the strategies.
**The five decisions.** Entry and fade or ride are scored by these answers after the fact; nothing here is known at the fire.

## 2. Inputs and outputs
**Inputs** (read only): layer 0B's final of D (the realpath of volat_l0b/<D>), its SEAL_<D>.tsv; TRUTH_PATH.tsv.gz and TRUTH_GRADE.tsv.gz, each read only when its sha16 is the SEAL's. Of TRUTH_PATH: S01 (one ENTRY row per fire: the fid, the coin, e = its AT), S03 (the fade's path, 240 min), S05 (the ride's). Of TRUTH_GRADE: the 16 settings of C01 to C16. Never another unit, never the raw files. The late fires of D read D+1's book inside layer 0B's TRUTH_PATH of D: L4 of D reads only D.
**Output**: one part, L4_GRADE, in layer 0B's row form (banner; name, coin, as_of_us, value, known_at_us, stale, empty_reason, flags; sorted by name, coin, as_of_us, flags; gzip mtime 0):
| name | rows |
|---|---|
| `<trade>`\|`<key>` | the default horizon (120): Q01 to Q05, R01 to R08, per trade |
| `<trade>`\|`<key>`\|H60_off, \|H240_off | the same at the horizons beside, switched off |
| `<trade>`\|`<copy key>` | C01 to C16 |
One row per fire and name: 2 trades x 3 horizons x 13 measures + 16 copies = 94 names a fire.
**The stamps**:
| stamp | computed rows | copied rows |
|---|---|---|
| as_of_us, known_at_us | the latest of the trade's path rows read (TRUTH_PATH: e + 240 min on the 5 s grid) | the TRUTH_GRADE row's own |
| value | 1 or 0; points as the path row's text; seconds (6 decimals) | the row's value |
| stale | 1 when any path row read is stale | the row's |
| empty_reason | the path's own, NO_ROW, NO_POINT, NOT_REACHED | the row's, or NO_ROW |
| flags | src=TRUTH_PATH:<S03 or S05>,fid=<fid> | src=TRUTH_GRADE:<setting>,fid=<fid> |
A reader at T keeps a row only when its as_of and its known_at are at or before T. An answer about 120 minutes is known no earlier than the path it reads (240 min): never earlier than its inputs (LAYERS_DESIGN_V1 2.5).
**The day folder** (LAYERS_DESIGN_V1 2.2): <home>/<D>_<tag>/ L4_GRADE.tsv.gz; twin/L4_GRADE/{V,A,K,R,S}.npy (fires x names: value float64 NaN empty, as_of, known_at, reason code, stale) and index.json (names, fids, reasons, the record's sha16); parts/L4_GRADE.manifest.tsv and .inputs.tsv; MANIFEST_<D>.tsv; HEALTH_<D>.tsv; SEAL_<D>.tsv (last; files read only); then the pointer <home>/<D> moves to it.

## 3. Source and processing (the rules)
1. The day: layer 0B's final of D, its SEAL there; each file read only when its sha16 is the SEAL's; else REFUSED (rc 3, no folder).
2. The fires: every fid with an S01 row, in fid order; e = the AT of its ENTRY row; the coin is its row's.
3. A trade's path: its rows of the trade's setting with that fid. None: every measure empty NO_ROW. One empty row: every measure empty with its reason and stale.
4. The points: M<k> the value in force at e + 60k s; H<i> the path's new highs, L<i> its new lows, each with its moment AT (TRUTH_PATH rule 10).
5. The window of horizon h: the points with AT at or before e + h min (inclusive).
6. The highest within h = the last new high inside; the lowest = the last new low inside; the close = M<h>.
7. A judged question: the read-out against its line with its comparison (Q rows): 1 or 0.
8. A first touch: the earliest new high at or above the line (new low at or below), seconds after e; none: NOT_REACHED.
9. The heat before a line: the lowest of the new lows strictly before its first touch; none touched: the lowest of the window.
10. A copy: the TRUTH_GRADE row of that fid and setting, every stamp unchanged; none or two: NO_ROW.
11. The stamps of a computed row: as rule 3's rows (the latest as_of and known_at among them).
12. The health checks before the seal (section 6); a FAIL leaves the folder unsealed and the pointer unmoved (rc 2).

## 4. Edge cases
registers/EDGES_L4_V1.tsv: 20 planted cases, 75 exact answers (flat; a line touched exactly; just under; the window end inclusive and one second after; -1.0 exactly; -3.0 exactly; close exactly 0; heat before vs after the touch; no touch; empty paths stale and not; the mirror; known_at; no path rows; the copies with as_of apart from known_at; a touch inside the entry second; the first touch, not the highest).

## 6. The health checks (each day, before its seal)
| id | check | PASS when |
|---|---|---|
| L4.H01 | COMPLETE | every fire x every name exactly one row |
| L4.H02 | NO LOOK-AHEAD | every computed value known at or after its window's end, and as_of at or before known_at |
| L4.H03 | STAMPS | stale 0 or 1; empty value exactly when a reason; exactly one fid per row |
| L4.H04 | THE UNIT'S LAW, RECOMPUTED | every row equals code/oracle_L4_v1.py's (its own reader and law) |
| L4.H05 | IDENTITIES | moved >= reached; touched => not never below; offer >= close >= heat; ride offer = -fade heat - 2 fee |
| L4.H06 | COPIES | every copied row equals its TRUTH_GRADE row |
| L4.H08 | DAY TO DAY | NOTE: the fires against the day before |
| L4.H09 | INPUT SEALS | the l0b final sealed, the SEAL sha16 recorded |
| L4.H10 | TWIN EQUALS RECORD | every record row equals its twin cell |
| L4.H11 | SEAL | every file listed with size and sha16, read only |

## 5. The tests of edition 1 (code/prod_L4_v1.py 0fa554d2b641e4a6; settings SETTINGS_L4_V1.tsv 15b19c15486aef2a)
| test | what | result | where |
|---|---|---|---|
| T1/T2 | the 20 planted cases of EDGES_L4_V1.tsv (02e620f1512dc473) through the producer AND the oracle | PASS: 75 of 75 answers exact, producer rows == oracle rows | prove_L4_v1.py 204f3c32d5b6602e edges (work_LAYERS/l4/tests/t1b) |
| BREAKS | 6 planted defects of the producer (a line read as >, the window end exclusive, the heat before read on the whole window, known at the entry, the first high as the highest, a copy's known_at from its as_of) | PASS: 6 of 6 caught | prove_L4_v1.py breaks (tests/brk2) |
| T3 | 20 Jul (layer 0B 20260720_r13, seal 6effe61422a6478f): every row of the producer against oracle_L4_v1.py a8b418a36ca53c87 | PASS: 115 fires, 10,810 rows (2,070 empty: NOT_REACHED 1,577, NO_TOUCH 493), 0 differ | job 9697 |
| T5 | 20 Jul written twice | PASS: record and twin, 7 files byte-equal | job 9697 |
| the days | 20 Jul and 21 Jul in the test home, every health check | PASS: 20260720_r1 SEAL ae159535930d3dc2 (10,810 rows); 20260721_r1 SEAL c32845e4be2805fa (100 fires, 9,400 rows; layer 0B 20260721_r8) | jobs 9697, 9705 |
| cost | one day | 1.6 s, 1 core, 270 MB | job 9697 |
On 20 Jul (115 fires): FADE yes: moved 104, reached 76, never below 80, touched 1, in profit 73; RIDE: 77, 47, 56, 3, 36.

## 5b. The tests of edition 2 (code/prod_L4_v2.py b3c3b57bf3610031; SETTINGS_L4_V2.tsv 6d8c424ae99ada88)
| test | result | where |
|---|---|---|
| T1/T2 | PASS: 23 cases, 94 answers exact, producer rows == oracle rows | prove_L4_v2.py b163a7642237bb91 edges |
| BREAKS | PASS: 10 of 10 caught (edition 1's six, plus an up line touched only above it, the minute net one late, a down line touched only below it, the grid heat on the whole window) | prove_L4_v2.py breaks |
| T3 | PASS: 20 Jul, 115 fires, 91,540 rows, 0 differ from oracle_L4_v2.py cc92ec85e83f0196 | job 9766 |
| T5 | PASS: 7 files byte-equal | job 9766 |
| the days | PASS: 20 Jul (3.1 MB) and 21 Jul (layer 0B 20260721_r9; 100 fires, 79,600 rows, 2.7 MB), every check | job 9766, work_LAYERS/l4v2/home |
| cost | 7 to 10 s a day, 1 core, 340 MB | job 9766 |

INSTALL PASS L4 prod_L4_v3.py dc099e77705b21a2 T1 PASS T2 PASS BREAKS PASS T3 PASS T5 PASS jobs 9806,9811
