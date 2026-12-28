#!/usr/bin/env python3
"""day_complete_v17.py (XDAY for the JUDGE, 6 Oct 2026, board item 6l; the JUDGE's FOR XDAY of 01:47:59Z, J8 YES) = day_complete_v16.py
(441e0773cbfc12e8) with exactly one change: (7) A5 OF A SHAPE NAME KNOWS ITS INPUT'S COINS: in both_forms(), a fire on a coin off the
  day's roster on which the name holds no minute row and no fire row, the name's minute rows on coins (a coin input, which then holds no
  row of that coin, rule 18), is no row expected: a NOTE quoting CARD_SHAPE_SLOPE_V5.md (feafa3d03c3a2144) line 80, 'A coin the input
  gives no row for gets no row.', never a FAULT, and its fire is not asked among the fires without a row; a roster coin and a market
  input (minute rows on MARKET) stay as v16 (FAULT). Job 7051: OP, off ROSTER_20260720, fired 4 times on 21 Jul; A1 holds no OP row.
day_complete_v16.py (XDAY for the JUDGE, 6 Oct 2026, board item 6l; the JUDGE's FOR XDAY of 00:53:53Z, J2 YES) = day_complete_v15.py
(892ec06913f5f3d1) with exactly one change: (6) R10 READS A SHAPE'S BASE FROM ITS NAME: a name <P>.<S>.<shape setting> of the 5 shape
  producers (ONE_NAME_BOTH) takes as its base the input series <P> <S> on the same coin (each shape card computes a shape from one
  input, 'the input is a setting', CARD_SHAPE_<X> line 10); a row of registers/DAY_COMPLETE_BASES_V<newest>.tsv whose producer is
  the shape producer turns it on (its base columns '<P>' and '<S>' name the parts of the name); every other name is matched as in v15
  (its first part in the row's settings, the row's base producer and settings).
day_complete_v15.py (XDAY for the JUDGE, 6 Oct 2026, board item 6l; the JUDGE's FOR XDAY of 00:05:14Z, THE FINAL FOLDERS CHANGE) =
day_complete_v14.py (c05c77b9bd4c1ab6) with its self-test only changed, no check changed: (5) THE FOLDER'S DAY: the self-test plants the
  broken pair's day 2 and the clean pair's day 1 in folders named <day>_r2 and lets run() take the holes itself (named_holes(F[:8])), so
  EXTCHECK's holes (NAMED_FILES), the fill register, the pack path <D>.npz and the EXTCHECK summaries (R9) are read by the folder's
  day (its first 8 characters), never by the folder name. v14 was installed at 00:18Z and is never written over, so this is v15.
day_complete_v14.py (XDAY for the JUDGE, 6 Oct 2026, board item 6l, PLAN_v38 b5bc16ec5099ff2b) = day_complete_v13.py (40c6b328c1cdda04)
with exactly one change: (4) E3 KNOWS THE TRADES FILL (OWNER_RULINGS_20261005_TRADES_V1.md ec55109df5a3734e: the fill lives in the
  trades_v1 packs only, one list of the filled coin-minutes; registers/CARD_TRADES_FILL_V2.md 23a9a2b9ff768af1 rules 13 and 14; the
  JUDGE's ruling of 23:4xZ under the owner's overnight leave, OWNER_RULINGS_20261005_OVERNIGHT_V1.md 5d8b7ef46c127ff0: a coin-minute of
  EXTCHECK's missing trades that the fill closed, on a part built on the filled pack, is no hole of the built day). named_holes(D)
  also reads registers/TRADES_FILLED_MINUTES_V1.tsv (checked by its sha16 2f4be18815275556: another file stops the run) and splits each
  EXTCHECK hole's coin-minutes into FILLED (the register holds day D, the coin and the candle HH:MM) and LEFT. check_named(), for a
  trades reader part P: a FILLED coin-minute of a coin whose pack the part proves filled is closed: the 'links' rows of
  parts/<P>.inputs.tsv whose folder holds trades_v1/<base>/<D>.npz (base: the roster's binance_symbol less USDT, the reader's base,
  prod_reader_trades_v1.py line 113; else the coin) resolve it (realpath) to a real file under a fill root's trades_v1/ (KF,
  ${DATA_DRIVE}/judge_scratch/packs_l0b_fill), one such row at least and every one. A closed coin-minute's values are counted on a
  NOTE row 'FILLED' (the register's sha16, the coin-minutes, the values marked and clean), never a FAULT; LEFT coin-minutes, and every
  coin-minute of a coin whose pack the part does not prove filled, stay holes exactly as v13 checks them; the 19 Jul extremes row
  (C11) is unchanged. The register is named with its sha16 beside the other registers in the header of each day's register.
day_complete_v13.py (XDAY for the JUDGE, 5 Oct 2026, board item 6k; the JUDGE's FOR XDAY of 21:53:32Z) = day_complete_v12.py (fb35acd342ac30a6)
with exactly one change: (3) WORDS'S FORMS FROM ITS CARD: CARD_WORDS_V6.md (e9bafe398a2c51ab) line 204, edition 5's outputs: the market
  families one row per minute end (MINUTE or MINUTE_SHIFTED, as before), a fire family one row per fire of D, its flags holding
  'fid=<fid>' (EVENT); so a fire family's rows are read as fire rows (A5 one row per fire on its coin, the fids the list's; B6 the fid
  on each) and never a FORMS_CARD fault. v12 was installed at 21:35Z and is never written over, so the change is this edition.
day_complete_v12.py (XDAY for the JUDGE, 5 Oct 2026, board item 6k) = day_complete_v11.py (ca9172449dc485dd) with exactly two changes, the
JUDGE's ruling of 21:1xZ on TP3's reading (the owner's overnight leave: OWNER_RULINGS_20261005_OVERNIGHT_V1.md 5d8b7ef46c127ff0;
work_TP3/STEP1_TP3_V1.md 521a503a6970bd1c): its option C, the ruled exception stands, and its option B, the key of a row holds its STEP.
(1) B1 HINDSIGHT_POINT: a TRUTH_PATH path point (a row whose flags hold STEP:M<k>, STEP:H<j> or STEP:L<j>) with known_at_us = e + W
  exactly and e <= as_of_us < e + W is a NOTE named HINDSIGHT_POINT, never a FAULT (the owner's ruling 16, OWNER_RULINGS_20261005_RULED_V1.md
  8efd890e7bcba100; TP1's choices ruled, OWNER_RULINGS_20261005_RULED_V2.md 4e2f678c75f811eb item 2; DRAFT_UI_INTERFACE_V1_50_RIDER4_
  TRUTH_PATH.md 0b93ba1f435ced35 line 13, 'THE ONE EXCEPTION'). e of a fid: its ENTRY row (S01, STEP:ENTRY) at e, one time; W by name:
  S02 and S04 3,600 s, S03 and S05 14,400 s, their .quotes_off the same (registers/CARD_TRUTH_PATH_V2.md 25c91858a93f8cc7 rule 14).
  Every other row with known_at_us after as_of_us stays a FAULT: another producer, name or STEP, another known_at, a point before e.
(2) B5 THE KEY HOLDS THE STEP: a row whose flags hold STEP:<step> is keyed (name, coin, as_of_us, fid, STEP) (CARD_TRUTH_PATH_V2.md
  line 85: M0, H0 and L0 stand at the entry); a row without one (name, coin, as_of_us, fid), as before.
day_complete_v11.py (XDAY for the JUDGE, 5 Oct 2026, board item 6i) = day_complete_v10.py (718deb675444bdd6) with exactly three changes:
(a) THE 5 SHAPES AT EVERY MINUTE END: SHAPE_BURST, SHAPE_PCTL24H, SHAPE_SLOPE, SHAPE_TENURE and SHAPE_TURN have the forms MINUTE and EVENT
  under one name (the owner's RULED 1 of 5 Oct 2026, OWNER_RULINGS_20261005_CLOCK_V1.md 4746a192316f94e1; CARD_SHAPE_<X>_V4 rule 18): a
  row without a fid is a minute row, a row with fid=<fid> a fire row. The scan keeps a shape's fire rows apart (scan_file split=True, the
  group's 'fire'). The minute rows are a MINUTE name: A3 on the coins that hold them (MARKET when seen, the roster when a roster coin is
  seen), MIDNIGHT, DAY TO DAY per coin, STREAMS; a shape name with no minute row on any coin is a COVERAGE fault (A3). The fire rows are
  an EVENT name of the fire form (both_forms()): A5 one row per fire on its coin, the fids the list's; their values pooled over the coins
  in DAY TO DAY, as v10 pooled every row of a shape.
(b) B6 ASKS THE FID ONLY OF THE FIRE ROWS of a name with both forms: a shape's row off the minute ends without a fid is a fire row without
  its fid (a B6 FAULT, and counted on its coin by A5); a minute row is never asked.
(c) FIFTHS IN ABOVE, its form DAY: CARD_FIFTHS_V3.md (84ee344859613501) part 2, line 58 (l0b rows at D 00:00, one per metric field and
  row owner) and OPEN H A (line 116; measured in part 5: the l0b day holds the cuts only).
day_complete_v10.py (XDAY for the JUDGE, 5 Oct 2026) = day_complete_v9.py (db600ed50e3bfe6d) with the registers' first line naming
the tool's own file (v9 wrote day_complete_v1.py there beside its true sha16).
day_complete_v9.py = day_complete_v8.py (2b326ef5a42ff2b1) with R10 in (d): a move of a setting whose
base (registers/DAY_COMPLETE_BASES_V<newest>.tsv: the setting it is a part of, A1 S01 to S07 inside S08 and S09) moved the same way more
than 10 times on the same coin is explained by its base, the two ratios written beside.
day_complete_v8.py = day_complete_v7.py (c26fdee5bb33fedf) with a '.positions_off' name read as position
rows only when its rows number the positions of the day; when they number the engine fires (LEVELS: the fifths at each fire against the
positions baseline) they are fire rows, keyed by the fid, and counted against the fires.
day_complete_v7.py = day_complete_v6.py (726d5dd393856f1f) with the position rows apart in B6 (FID, 14:43Z):
a row of a '.positions_off' name belongs to a booked position, keyed 'pid=<pid>' (Y1's form, the reader's p_pid); its id is checked
against the positions list, and a position row without one is a NOTE (FID's open choice 2 for the owner), never counted as a fire row.
day_complete_v6.py = day_complete_v5.py (a3ee303f4d188541) with the board lines of --board written as
'XDAY FINAL <check> PASS' or 'XDAY FINAL <check> FAIL: <why>', and as 'XDAY FINAL <check> WAIT: ...' while either day lacks a producer it
expects (a check that holds on part of a day is never written as a pass: my error of 14:36Z, the midnight line on the 33 basic).
day_complete_v5.py = day_complete_v4.py (77a782da80f2ca8c) with: the report verdict first (a table, the
faults grouped by producer); --board <heartbeat> appends the board lines ('XDAY COVERAGE PASS' ... or FAIL with why) after a pair run;
E2 takes a reason of class HOLE from the reasons register (a value that names the hole itself, Z2 S05).
day_complete_v4.py = day_complete_v3.py (0afbe146bd49108e) with R9 in (d): a flag of a setting whose
values of both days EXTCHECK checked against outside records with 0 different (its registers EXTERNAL_CHECK_<D>_SUMMARY_V<newest>.tsv)
is explained by the market; and R7 beside, switched off (a median near 0 on both days), counted for the owner, never applied.
day_complete_v3.py = day_complete_v2.py (da20d25fa9fcc23a) with two changes found on 17 Sep: the news
reader is a stream by the call a producer makes (gdelt() reads GDELT, calendar() the macro calendar, no stream); STREAM_HEALTH, which
names the holes, is not one of the values they touch. And the pair names each producer whose edition differs between the two days.
day_complete_v2.py = day_complete_v1.py (fb968feeccc88406)
with three changes found on the real days: a stream whose state is empty (NO_FILE) is a hole like DOWN (17 Sep GDELT); the
'.any_coin_off' names of TRUTH_COPIES count the minutes of every fire (its card line 11); E3 reads the holes EXTCHECK found in the
recording (MISSING_TRADES.tsv of 20 and 21 Jul) and lists every trades reader's value they touch. THE CHECKS THAT SAY A BUILT DAY OF
LAYER 0B (l0b), OR TWO DAYS IN A ROW, IS COMPLETE. Nothing is fixed here: every fault is named with its rows.

USE  python3 day_complete_v1.py <F> [<F2>] [--root R] [--workers N] [--cache DIR] [--reg DIR] [--md PATH] [--full DIR] [--label TXT]
     python3 day_complete_v1.py --selftest --work DIR   (two planted days; every break of every check planted once; each must be caught)
  <F> a day folder of the l0b home: YYYYMMDD or YYYYMMDD_r<n> (21 Jul's full build: 20260721_r2); the day is its first 8 digits.
  With <F2> (the day after <F>) the pair checks run too (MIDNIGHT, DAY TO DAY); with one folder they print NOT_RUN.
READS, read only: every part of the folder (<P>.tsv.gz and the last line of parts/<P>.manifest.tsv); the catalogue
  registers/L0B_METRIC_CATALOGUE_V2.tsv (cc46a73a1ea5a486); the roster knowledge/roster/ROSTER_<Monday of D>.csv; the engine and the
  positions lists of D through code/prod_reader_fire_list_v1.py (the packs of $VOLAT_PACKS); each part's edition code/<edition> (its
  sha16, the settings file it names, the readers it imports); the newest card of each producer (its 'Empty reasons' line, the lines
  naming 00:00).
WRITES, every file opened 'x' (a later run takes the next free _r<n>): <cache>/<F>/<P>_<file sha16>.pkl (the scan of one part file,
  reused while the file is the same); <reg>/DAY_COMPLETE_<D>_V1.tsv per day (one row per finding, SUMMARY rows per check);
  <md> = DAY_COMPLETE_<D1>_<D2>_V1.md (one line per check, every flag); <full>/DAY_TO_DAY_<D1>_<D2>_V1.tsv.gz (both days side by side).
THE RULES (each one requirement; the self-test plants a break of each and sees it caught)
FORMS. F1 MINUTE: a value at each of the 1,440 minute ends of D, as_of = D 00:00 + k minutes, k = 0 to 1439 (V1.50, the cards' part 2).
  F2 DAY: one row per coin for the whole day (HEALTH as_of D 23:59, CARD_HEALTH_V5 line 244; LEVELS' day levels as_of D 00:00).
  F3 EVENT: rows at the fires (one per fire of the engine's CUSUM EXHAUSTION list of D: CARD_Y3_V6 rule 1, ruling 1; '<S>.positions_off':
  one per position), at the minutes holding a fire (TRUTH_COPIES, its card line 68), or per path point (TRUTH_PATH, ruling 16).
  F1b MINUTE_SHIFTED: one row per minute end whose as_of is the end of what the value reads (TRUTH_MINUTE rule 10, the WORDS PATH words):
  1,440 rows per coin, counted (as_of is not read as the minute). A name's form is read from its rows: every row on the minute grid and
  more than one row on a coin: MINUTE; 1,440 rows on every coin, some off the grid: MINUTE_SHIFTED; exactly one row per coin, at 00:00
  or 23:59: DAY; else EVENT. F4 a name whose form is not one its producer's card gives (FORMS_CARD; the 33 basic: MINUTE) is a FAULT.
(a) COVERAGE. A1 every expected producer has a part (the 33 basic producers of the catalogue and ABOVE). A2 every catalogue name of a
  basic producer is in its part unless the settings file its edition reads has no such setting (DROPPED, named with that file); every
  setting of an above producer's settings file is among its names (a shape's names end in it), unless the reasons register states why
  (class MISSING_SETTING: a NOTE with the quote). A3 a MINUTE name has a row at every
  minute end for every coin of its scope (catalogue scope: coin = the roster, btc = BTC, market = MARKET; above the catalogue: MARKET
  when seen, the whole roster when any roster coin is seen; STREAM_HEALTH: the streams its settings name), with a value or empty with
  its reason. A4 a DAY name: one row per coin. A5 an EVENT name of a fire form: one row per fire of the list on its coin (positions
  for .positions_off, a NOTE when it differs: a producer may read its own positions list); with the fire ids on the rows, the fids
  equal the list's. A6 every gap named: producer, name, coin, minutes as
  ranges, or fires. PASS: no gap.
(b) STAMPS (the rules of l0b_minute_check_v3.py aa47584fe1c28dbc, written here again, its code never imported). B1 as_of_us and
  known_at_us whole numbers, known_at_us <= as_of_us (v12 (1): a TRUTH_PATH path point known at e + W, e <= as_of_us < e + W, is a
  NOTE HINDSIGHT_POINT). B2 stale 0 or 1. B3 value empty if and only if empty_reason. B4 the banner's
  producer, day, edition and sha16 equal the part manifest's; the edition file in code/ has that sha16; the file's sha16, its text
  sha16, rows, names and coins equal the manifest's. B5 rows sorted by name, coin, as_of_us; no key twice (name, coin, as_of_us, fid;
  v12 (2): and the STEP when the row holds one).
  B6 THE FIRE ID FORM: every row of an EVENT name (v11 (b): of a shape's name, its fire rows only) carries 'fid=<fid>' among its comma-joined flags (V1.50), the fid one of the day's
  lists. PASS: no fault and the fire id form on every fire row.
(c) MIDNIGHT (a pair). Every MINUTE series (producer, name, coin) of both days: the 15 values of D 23:45 to 23:59, the 16 of D+1
  00:00 to 00:15. M1 CARRIES: the step at midnight no larger than the largest of the 29 steps beside it. M2 SHIFT: one value all 15
  minutes before and another all 16 after: a day value whose window moved by one day. M3 RESTART: present before and empty after, or
  the step larger than every step beside and the value after it 0 (or under a tenth of the value before and rising): a FAULT unless
  its card says so. M4 JUMP: larger than every step beside, neither SHIFT nor RESTART. Every RESTART and JUMP is listed; a name is a
  FAULT when it restarts or jumps on more than half of its coins (5 at least; a restart of a name with fewer than 5 series), unless its
  card says so: registers/DAY_COMPLETE_MIDNIGHT_CARDS_V<newest>.tsv (the line quoted word for word), or a card line naming 00:00 on
  the setting. PASS: no FAULT.
(d) DAY TO DAY (a pair). Per producer, name and coin, both days: present share, empty share, minimum, median, maximum. Flags: D1 EMPTY
  ALL DAY; D2 CONSTANT ALL DAY (two values at least, all equal); D3 the median, or the range (maximum less minimum), more than 10 times
  larger on one day (both non zero; medians of one sign). A flag takes a reason from R0 to R5, else it is a FAULT: R0 a reason a card
  or a settings file states, in registers/DAY_COMPLETE_REASONS_V<newest>.tsv (quoted; '*.coverage' every coverage count); R1 empty with one
  reason the producer's card lists ('Empty reasons'); R2 the name moves on another coin, or on this coin the other day; R3 a word or a
  tag holding one state; R4 one value all day, another the other day (a day value); R5 the same move on more than half of the name's
  coins (5 at least). PASS: no FAULT.
(e) STREAMS (STREAM_HEALTH built). E1 every minute end of each day has every stream's state (S01). E2 a hole (a stream DOWN at a
  minute end, S01; a coin beyond its gap, S04) is named on the values it touches: every value at that minute of every producer whose
  edition imports that stream's reader, for the coins of the hole, is empty with its reason, stale 1, or flagged; each clean value is
  listed (a state empty with a reason, NO_FILE, is a hole too). E3 the holes found outside STREAM_HEALTH: the trades the recording
  lacks (EXTCHECK's MISSING_TRADES.tsv: coin and candle; the touched minute end is the candle's end, read by every window of 60 s or
  more): every value of a trades reader there marked, else a FAULT with the counts (v14 (4): a coin-minute the trades fill closed, on a
  part built on the filled pack, is no hole: a NOTE FILLED, counted); the 19 Jul extremes read by 20 Jul's prior day
  (C11 S06 to S08): listed. PASS: E1, E2 and E3 hold.
"""
import sys, os, re, csv, gzip, zlib, glob, hashlib, pickle, datetime, calendar, collections, time, json
csv.field_size_limit(10 ** 9)
HERE = os.path.dirname(os.path.abspath(__file__))
VA = os.path.abspath(os.path.join(HERE, '..'))
REG = os.path.join(VA, 'registers')
ROOTS = ('${DATA_DRIVE}/volat_l0b', os.path.expanduser('~/mnt/WDBLACK/volat_l0b'))
FORS = ('${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics', os.path.expanduser('~/mnt/dev/TradingPlatform/volat-agent/forensics'))
CATALOGUE = os.path.join(REG, 'L0B_METRIC_CATALOGUE_V2.tsv'); CATALOGUE_SHA16 = 'cc46a73a1ea5a486'
BASES = None
MIDNIGHT_RULES = None; REASONS = None     # None: the newest registers/DAY_COMPLETE_MIDNIGHT_CARDS_V<n>.tsv and DAY_COMPLETE_REASONS_V<n>.tsv
HEADER = [b'name', b'coin', b'as_of_us', b'value', b'known_at_us', b'stale', b'empty_reason', b'flags']
ABOVE = ['BOOKLEAN', 'COIN_C1', 'COIN_C10', 'COIN_C1B', 'COIN_C2', 'COIN_C3', 'COIN_C5', 'HEALTH', 'LEVELS', 'SHAPE_BURST', 'SHAPE_PCTL24H',
         'SHAPE_SLOPE', 'SHAPE_TENURE', 'SHAPE_TURN', 'TRUTH_COPIES', 'TRUTH_GRADE', 'TRUTH_MINUTE', 'TRUTH_NET', 'TRUTH_PATH', 'WORDS',
         'Y1', 'Y2', 'Y3', 'STREAM_HEALTH', 'FIFTHS']     # v11 (c): FIFTHS, CARD_FIFTHS_V3.md part 2
EVENT_FORM = {'TRUTH_COPIES': 'FIRE_MINUTE', 'TRUTH_PATH': 'PATH'}     # every other EVENT name: FIRE (CARD_TRUTH_COPIES_V6 l68; ruling 16)
FORMS_CARD = {'HEALTH': {'DAY'}, 'COIN_C1': {'MINUTE'}, 'COIN_C1B': {'MINUTE'}, 'COIN_C2': {'MINUTE'}, 'COIN_C3': {'MINUTE'},
              'TRUTH_MINUTE': {'MINUTE', 'MINUTE_SHIFTED'}, 'WORDS': {'MINUTE', 'MINUTE_SHIFTED', 'EVENT'}, 'STREAM_HEALTH': {'MINUTE'}, 'Y3': {'MINUTE', 'EVENT'}, 'LEVELS': {'MINUTE', 'DAY', 'EVENT'}, 'BOOKLEAN': {'EVENT'},
              'COIN_C10': {'EVENT'}, 'COIN_C5': {'EVENT'}, 'TRUTH_COPIES': {'EVENT'}, 'TRUTH_GRADE': {'EVENT'}, 'TRUTH_NET': {'EVENT'},
              'TRUTH_PATH': {'EVENT'}, 'Y1': {'EVENT'}, 'Y2': {'EVENT'}, 'SHAPE_BURST': {'MINUTE', 'EVENT'}, 'SHAPE_PCTL24H': {'MINUTE', 'EVENT'},
              'SHAPE_SLOPE': {'MINUTE', 'EVENT'}, 'SHAPE_TENURE': {'MINUTE', 'EVENT'}, 'SHAPE_TURN': {'MINUTE', 'EVENT'},     # v11 (a): rule 18
              'FIFTHS': {'DAY'}}   # each card's part 2 (outputs); the 33 basic: MINUTE (V1.50); v11 (c): CARD_FIFTHS_V3.md part 2 line 58
# v13 (3): WORDS {'MINUTE', 'MINUTE_SHIFTED', 'EVENT'}: CARD_WORDS_V6.md line 204, its fire families one row per fire with its fid
ONE_NAME_BOTH = ('SHAPE_BURST', 'SHAPE_PCTL24H', 'SHAPE_SLOPE', 'SHAPE_TENURE', 'SHAPE_TURN')   # v11 (a): minute and fire rows under one name
NOIN_WHY = 'CARD_SHAPE_SLOPE_V5.md feafa3d03c3a2144 line 80: "%s"' % '- For each coin the input has rows for (a coin input), or the market (a market input): a value at each of the 1,440 minute ends of D (00:00 to 23:59), and at a moment the caller names (the value of the last full minute). A value is a decimal number with at most 6 decimals, or empty with its reason. A coin the input gives no row for gets no row.'     # v17 (7)
TP_W = {b'S02': 3600, b'S04': 3600, b'S03': 14400, b'S05': 14400, b'S02.quotes_off': 3600, b'S04.quotes_off': 3600,
        b'S03.quotes_off': 14400, b'S05.quotes_off': 14400}     # v12 (1): a TRUTH_PATH path's W in seconds by name (CARD_TRUTH_PATH_V2 rule 14)
PATH_STEP = re.compile(rb'[MHL][0-9]+')     # v12 (1): the STEP of a path point, M<k>, H<j> or L<j> (fullmatch)
CUSUM = ('CUSUM', 'CUSUM_W30', 'CUSUM_W40'); MIN_US = 60 * 10 ** 6; DAY_US = 86400 * 10 ** 6
STREAM_OF_READER = {'trades': 'trades', 'book_ticker': 'book_ticker', 'quotes': 'quotes', 'book_snapshot_25': 'book_snapshot_25',
                    'derivative_ticker': 'derivative_ticker', 'liquidations': 'liquidations', 'hl_derivative_ticker': 'hl_derivative_ticker',
                    'gdelt': 'gdelt', 'news': 'gdelt', 'fire_list': 'fires'}


def sha16_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''):
            h.update(b)
    return h.hexdigest()[:16]


ME = sha16(os.path.abspath(__file__))


def d0_us(D):
    return calendar.timegm(datetime.date(int(D[:4]), int(D[4:6]), int(D[6:8])).timetuple()) * 10 ** 6


def next_day(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:8])) + datetime.timedelta(days=1)
    return d.strftime('%Y%m%d')


def hm(k):
    return '%02d:%02d' % (k // 60, k % 60)


def ranges(ks):
    """minute indexes as 'HH:MM-HH:MM' ranges"""
    out = []; ks = sorted(ks); i = 0
    while i < len(ks):
        j = i
        while j + 1 < len(ks) and ks[j + 1] == ks[j] + 1:
            j += 1
        out.append(hm(ks[i]) if i == j else '%s-%s' % (hm(ks[i]), hm(ks[j])))
        i = j + 1
    return ','.join(out)


def first_dir(cands):
    for c in cands:
        if os.path.isdir(c):
            return c
    return cands[0]


def opt(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


def xopen(path, mode='x'):
    """the next free name: path, then path with _r2, _r3 ... before the extension (never over a file)"""
    base, ext = path, ''
    for e in ('.tsv.gz', '.tsv', '.md', '.pkl'):
        if path.endswith(e):
            base, ext = path[:-len(e)], e
            break
    n = 1
    while True:
        p = path if n == 1 else '%s_r%d%s' % (base, n, ext)
        try:
            return p, open(p, mode)
        except FileExistsError:
            n += 1


# ---------------------------------------------------------------- the scan of one part file (one pass, every check reads it)
BM = 180    # a bit map of the 1,440 minute ends


def bm_set(b, k):
    b[k >> 3] |= 1 << (k & 7)


def bm_list(b):
    return [k for k in range(1440) if (b[k >> 3] >> (k & 7)) & 1] if b else []


def bm_count(b):
    return sum(bin(x).count('1') for x in b) if b else 0


def lines_of(raw, th):
    dz = zlib.decompressobj(16 + zlib.MAX_WBITS); rest = b''
    for i in range(0, len(raw), 1 << 22):
        b = dz.decompress(raw[i:i + (1 << 22)])
        if b:
            th.update(b); ls = (rest + b).split(b'\n'); rest = ls.pop()
            yield ls
    b = dz.flush()
    th.update(b); ls = (rest + b).split(b'\n'); rest = ls.pop()
    yield ls + ([rest] if rest else [])


def _num(v):
    try:
        f = float(v)
    except ValueError:
        return None
    return f


class G:
    __slots__ = ('n', 'ng', 'p', 'e', 's', 'f', 'dup', 'off', 'vals', 'words', 'reasons', 'fids', 'mid', 'kseen', 'nonfinite', 'fire')

    def __init__(self):
        self.n = self.ng = self.dup = self.nonfinite = 0
        self.p = bytearray(BM); self.e = bytearray(BM); self.s = bytearray(BM); self.f = bytearray(BM)
        self.off = []; self.vals = []; self.words = collections.Counter(); self.reasons = collections.Counter()
        self.fids = []; self.mid = []; self.kseen = set(); self.fire = None      # v11 (a): a shape's fire rows (split)

    def done(self):
        v = sorted(self.vals); n = len(v)
        med = None if not n else (v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0)
        return {'n': self.n, 'ng': self.ng, 'noff': len(self.off), 'dup': self.dup, 'nonfinite': self.nonfinite,
                'p': bytes(self.p) if self.ng else b'', 'e': bytes(self.e) if any(self.e) else b'', 's': bytes(self.s) if any(self.s) else b'',
                'f': bytes(self.f) if any(self.f) else b'', 'off': self.off, 'nnum': n, 'min': v[0] if n else None, 'med': med,
                'max': v[-1] if n else None, 'const': bool(n) and v[0] == v[-1], 'words': dict(self.words.most_common(8)),
                'nwords': sum(self.words.values()), 'reasons': dict(self.reasons), 'fids': self.fids, 'mid': self.mid,
                'gridk': sorted(self.kseen) if 0 < self.ng <= 4 else None, 'v': v if (self.off or self.ng < 2) and n <= 5000 else None,
                'fire': self.fire.done() if self.fire is not None else None}


def _or(bs):
    o = bytearray(BM)
    for b in bs:
        for i in range(BM):
            o[i] |= b[i]
    return o


def scan_file(path, D, split=False, tp=False):
    """{meta, faults, examples, groups{(name, coin): stats}} of one l0b part file; split (v11 (a), the shapes): a row with a fid goes to
    its group's fire group; tp (v12 (1), TRUTH_PATH): a path point known after its as_of is held until e of its fid is read (notes)"""
    raw = open(path, 'rb').read(); th = hashlib.sha256(); d0 = d0_us(D)
    M = {'file_sha16': sha16_bytes(raw), 'bytes': len(raw), 'rows': 0, 'banner': '', 'header_ok': False, 'unsorted': 0, 'bad_fields': 0}
    F = collections.Counter(); EX = collections.defaultdict(list); groups = {}
    cur = None; g = None; last = None; first = True; hdr = True; run = set()
    pend = {}; entry = collections.defaultdict(set)        # v12 (1): the held path points by (fid, known_at - W); e of each fid

    def fault(kind, t):
        F[kind] += 1
        if len(EX[kind]) < 5:
            EX[kind].append('\t'.join(x.decode('utf-8', 'replace') for x in t))

    for ls in lines_of(raw, th):
        for line in ls:
            if first:
                M['banner'] = line.decode('utf-8', 'replace'); first = False; continue
            if hdr:
                M['header_ok'] = line.split(b'\t') == HEADER; hdr = False; continue
            t = line.split(b'\t')
            if len(t) != 8:
                M['bad_fields'] += 1; fault('B5_fields_not_8', t[:8]); continue
            name, coin, a, v, k, s, r, fl = t
            M['rows'] += 1
            key = (name, coin)
            if key != cur:
                if cur is not None:
                    groups.setdefault(cur, []).append(g.done())
                cur = key; g = G()
            try:
                ai = int(a)
            except ValueError:
                fault('B1_as_of_not_whole', t); ai = None
            sk = (name, coin, ai if ai is not None else -1)
            if last is not None and sk < last[:3]:
                M['unsorted'] += 1; fault('B5_not_sorted', t)
            fid = None
            if b'fid=' in fl:
                for tok in fl.split(b','):
                    if tok.startswith(b'fid='):
                        fid = tok[4:]
            if fid is None and b'pid=' in fl:                      # v7: a position row's id
                for tok in fl.split(b','):
                    if tok.startswith(b'pid='):
                        fid = b'P:' + tok[4:]
            gg = g
            if split and fid is not None:                               # v11 (a): a shape's fire row, apart from its minute rows
                if g.fire is None:
                    g.fire = G()
                gg = g.fire
            step = None                                                 # v12 (2): the row's STEP, when its flags hold one
            if b'STEP:' in fl:
                for tok in fl.split(b','):
                    if tok.startswith(b'STEP:'):
                        step = tok[5:]
            if tp and name == b'S01' and step == b'ENTRY' and ai is not None:     # v12 (1): e of the fid, its ENTRY row
                entry[fid].add(ai)
            kid = (fid, step)                                           # v12 (2): the key holds the STEP when the row has one
            if last is not None and sk == last[:3]:
                if kid in run:
                    gg.dup += 1; fault('B5_key_twice', t)
                run.add(kid)
            else:
                run = {kid}
            last = (name, coin, sk[2], fid)
            gg.n += 1
            try:
                ki = int(k)
                if ai is not None and ki > ai:
                    w = TP_W.get(name) if tp and step is not None and PATH_STEP.fullmatch(step) else None
                    if w is not None and ki - w * 10 ** 6 <= ai:        # v12 (1): a path point, e <= as_of < known_at: held until e is read
                        pk = (fid, ki - w * 10 ** 6)
                        if pk in pend:
                            pend[pk][0] += 1
                        else:
                            pend[pk] = [1, '\t'.join(x.decode('utf-8', 'replace') for x in t)]
                    else:
                        fault('B1_known_after_as_of', t)
            except ValueError:
                fault('B1_known_not_whole', t)
            if s not in (b'0', b'1'):
                fault('B2_stale_not_0_1', t)
            if (v == b'') != (r != b''):
                fault('B3_value_reason_disagree', t)
            q = None
            if ai is not None:
                q, rem = divmod(ai - d0, MIN_US)
                if rem or not 0 <= q < 1440:
                    q = None
            if q is None:
                if len(gg.off) < 200000:
                    gg.off.append(ai)
            else:
                gg.ng += 1; bm_set(gg.p, q)
                if len(gg.kseen) < 5:
                    gg.kseen.add(q)
                if v == b'':
                    bm_set(gg.e, q)
                if s == b'1':
                    bm_set(gg.s, q)
                if fl and fl != b'':
                    bm_set(gg.f, q)
                if q >= 1425 or q <= 15:
                    gg.mid.append((q, v, r, s))
            if fid is not None:
                gg.fids.append((ai, fid))
            if v == b'':
                gg.reasons[r] += 1
            else:
                x = _num(v)
                if x is None:
                    gg.words[v] += 1
                elif x != x or x in (float('inf'), float('-inf')):
                    gg.nonfinite += 1; fault('B3_value_not_finite', t)
                else:
                    gg.vals.append(x)
    if cur is not None:
        groups.setdefault(cur, []).append(g.done())
    merged = {}
    for key, gs in groups.items():
        if len(gs) == 1:
            merged[key] = gs[0]
        else:                                     # an unsorted file: the group's rows came in pieces (B5 named them)
            m = dict(gs[0]); m['n'] = sum(x['n'] for x in gs); m['ng'] = sum(x['ng'] for x in gs); m['med'] = None; m['pieces'] = len(gs)
            for c in 'pesf':
                bs = [x[c] for x in gs if x[c]]
                m[c] = bytes(_or(bs)) if bs else b''
            merged[key] = m
    M['text_sha16'] = th.hexdigest()[:16]
    N = collections.Counter(); NX = collections.defaultdict(list)    # v12 (1): each held path point against e of its fid (S01, STEP:ENTRY)
    for (fd, e_), (n, ex) in pend.items():
        if entry.get(fd) == {e_}:
            N['B1_HINDSIGHT_POINT'] += n
            if len(NX['B1_HINDSIGHT_POINT']) < 5:
                NX['B1_HINDSIGHT_POINT'].append(ex)
        else:
            F['B1_known_after_as_of'] += n
            if len(EX['B1_known_after_as_of']) < 5:
                EX['B1_known_after_as_of'].append(ex)
    return {'meta': M, 'faults': dict(F), 'examples': {k: v for k, v in EX.items()}, 'groups': merged, 'notes': dict(N), 'note_examples': dict(NX)}


# ---------------------------------------------------------------- the day's context: catalogue, roster, fires, editions, settings, cards
def read_catalogue(path):
    cat = collections.defaultdict(dict)
    with open(path) as f:
        for r in csv.DictReader((l for l in f if not l.startswith('#')), delimiter='\t'):
            cat[r['producer']][r['name']] = r
    return cat


def read_roster(D, fr):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:8]))
    p = os.path.join(fr, 'knowledge', 'roster', 'ROSTER_%s.csv' % (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d'))
    if not os.path.isfile(p):
        return p, '', []
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return p, sha16(p), sorted({r['coin'] for r in rows if r.get('coin')})


def read_fires(D, code_dir):
    """the engine's CUSUM EXHAUSTION fires of D (CARD_Y3_V6 rule 1, ruling 1) and the positions of D: [(coin, t_us, fid)]"""
    if code_dir not in sys.path:
        sys.path.insert(0, code_dir)
    import prod_reader_fire_list_v1 as RD
    rd = RD.FireListReader(); d0 = d0_us(D); E = []; P = []; info = {}
    try:
        a = rd.pack('engine', D); m = a['meta']; co, mo, tt = m['coins'], m['modes'], m['trigger_types']
        for i in range(len(a['t'])):
            t = int(a['t'][i])
            if t < 0 or a['bad'][i] or a['dup'][i] or tt[a['trigger_type'][i]] not in CUSUM or mo[a['mode'][i]] != 'EXHAUSTION':
                continue
            if d0 <= t < d0 + DAY_US:
                E.append((co[a['coin'][i]], t, str(a['fid'][i])))
        info['engine'] = '%s rows %d, sources %s' % (m.get('kind'), m.get('rows'), m.get('sources'))
    except Exception as e:
        info['engine'] = 'ERROR %r' % (e,)
    try:
        p = rd.pack('positions', D); pm = p['meta']; pc = pm['coins']
        for i in range(len(p['p_t'])):
            if p['p_bad'][i] or p['p_dup'][i]:
                continue
            t = int(p['p_t'][i])
            if d0 <= t < d0 + DAY_US:
                P.append((pc[p['p_coin'][i]], t, str(p['p_pid'][i])))
        info['positions'] = 'positions %s, sources %s' % (pm.get('positions'), pm.get('sources'))
    except Exception as e:
        info['positions'] = 'ERROR %r' % (e,)
    return E, P, info


def edition_facts(code_dir, P, edition):
    p = os.path.join(code_dir, edition)
    if not edition or not os.path.isfile(p):
        return {'path': p, 'sha16': '', 'settings': '', 'readers': []}
    src = open(p, encoding='utf-8', errors='replace').read()
    m = re.search(r"SETTINGS\w*\s*=.*?(SETTINGS_%s_V\d+\.tsv)" % re.escape(P), src)
    alls = sorted(set(re.findall(r"SETTINGS_%s_V(\d+)\.tsv" % re.escape(P), src)), key=int)
    st = m.group(1) if m else ('SETTINGS_%s_V%s.tsv' % (P, alls[-1]) if alls else '')
    mods = set(re.findall(r"^\s*(?:import|from)\s+prod_reader_([a-z0-9_]+?)_v\d+", src, re.M))
    rd = set(STREAM_OF_READER.get(x, x) for x in mods if x != 'news')
    if 'news' in mods:                                         # v3: the news reader is a stream by the call made (gdelt() reads GDELT)
        if '.gdelt(' in src:
            rd.add('gdelt')
        if '.calendar(' in src:
            rd.add('calendar')
    rd = sorted(rd)
    return {'path': p, 'sha16': sha16(p), 'settings': st, 'readers': rd}


def read_settings(name):
    p = os.path.join(REG, name)
    if not name or not os.path.isfile(p):
        return p, '', []
    rows = list(csv.DictReader((l for l in open(p) if not l.startswith('#')), delimiter='\t'))
    return p, sha16(p), [r for r in rows if r.get('setting')]


def newest(pattern):
    fs = glob.glob(os.path.join(REG, pattern))
    def ver(f):
        m = re.search(r'_V(\d+)\.(md|tsv)$', f)
        return int(m.group(1)) if m else -1
    fs = [f for f in fs if ver(f) >= 0]
    return max(fs, key=ver) if fs else ''


def read_card(P):
    c = newest('CARD_%s_V*.md' % P)
    if not c:
        return {'path': '', 'sha16': '', 'reasons': [], 'midnight': []}
    reasons = set(); mid = []
    for i, l in enumerate(open(c, encoding='utf-8', errors='replace'), 1):
        if re.match(r'^\s*(?:-\s*)?(?:\*\*)?Empty reasons(?:\*\*)?\s*:', l):
            for w in re.findall(r'\b([A-Z][A-Z0-9_]{2,})\b', l.split(':', 1)[1]):
                reasons.add(w)
        if '00:00' in l or 'midnight' in l.lower():
            mid.append((i, l.strip()[:400]))
    return {'path': c, 'sha16': sha16(c), 'reasons': sorted(reasons), 'midnight': mid}


def day_parts(ddir):
    pd = os.path.join(ddir, 'parts')
    if not os.path.isdir(pd):
        return {}
    man = {}
    for fn in sorted(os.listdir(pd)):
        if fn.endswith('.manifest.tsv'):
            rows = list(csv.DictReader(open(os.path.join(pd, fn)), delimiter='\t'))
            man[fn[:-len('.manifest.tsv')]] = rows[-1] if rows else {}
    return man


def context(F, root, code_dir, fr, cat):
    D = F[:8]; ddir = os.path.join(root, F); man = day_parts(ddir)
    rp, rs, ro = read_roster(D, fr); E, Pz, finfo = read_fires(D, code_dir)
    ed = {P: edition_facts(code_dir, P, man[P].get('edition', '')) for P in man}
    st = {P: read_settings(ed[P]['settings']) for P in man}
    cards = {P: read_card(P) for P in set(man) | set(cat) | set(ABOVE)}
    return {'F': F, 'D': D, 'dir': ddir, 'man': man, 'roster': ro, 'roster_file': (rp, rs), 'fires': E, 'positions': Pz,
            'fires_info': finfo, 'editions': ed, 'settings': st, 'cards': cards}


# ---------------------------------------------------------------- the checks of one part (run in the pool, beside its scan)
BANNER = re.compile(r'^# era TARDIS; l0b builder (\w+); producer (\S+) (\S+) (\w+); day (\d{8})$')


def name_form(gs):
    if all(g['noff'] == 0 for g in gs.values()) and max(g['n'] for g in gs.values()) > 1:
        return 'MINUTE'
    if all(g['n'] == 1440 for g in gs.values()) and any(g['noff'] for g in gs.values()):
        return 'MINUTE_SHIFTED'
    if all(g['n'] == 1 and g['ng'] == 1 and g.get('gridk') in ([0], [1439]) for g in gs.values()):
        return 'DAY'
    return 'EVENT'


def setting_seen(s, names):
    return any(n == s or n.startswith(s + '.') or n.startswith(s + ':') or ('.' + s + '.') in n or n.endswith('.' + s) for n in names)


def minute_scope(P, name, seen, ctx, cat):
    ro = ctx['roster']
    if P in cat and name in cat[P]:
        sc = (cat[P][name].get('scope') or '').strip().lower()
        if sc in ('coin', 'btc', 'market'):
            return {'coin': set(ro), 'btc': {'BTC'}, 'market': {'MARKET'}}[sc], 'catalogue'
    if P == 'STREAM_HEALTH' and '.' in name:
        return set(seen), 'the streams the variant is written for'
    if P == 'STREAM_HEALTH':
        for r in ctx['settings'][P][2]:
            if r['setting'] == name.split('.')[0]:
                return (set(x for x in r.get('streams', '').split(';') if x) if r.get('scope') != 'MARKET' else {'MARKET'}), 'settings streams'
    exp = set()
    if 'MARKET' in seen:
        exp.add('MARKET')
    if seen & (set(ro) - {'BTC'}):
        exp |= set(ro)
    elif 'BTC' in seen:
        exp.add('BTC')
    return exp, 'seen (MARKET when seen, the roster when a roster coin is seen)'


def check_part(P, S, ctx, cat):
    D = ctx['D']; man = ctx['man'].get(P, {}); ed = ctx['editions'].get(P, {}); M = S['meta']
    find = []; out = {'P': P, 'find': find, 'stats': {}, 'mid': {}, 'forms': collections.Counter(), 'rows': M['rows'], 'fid_rows': 0,
                      'event_rows': 0, 'fid_bad': 0, 'marks': {}, 'meta': M, 'names': set(), 'gaps': 0, 'stamp_faults': 0}

    def f(check, rule, name, coin, what, detail, fault=True):
        find.append((check, rule, P, name, coin, what, detail, 'FAULT' if fault else 'NOTE'))
        if fault and check == 'COVERAGE':
            out['gaps'] += 1
        if fault and check == 'STAMPS':
            out['stamp_faults'] += 1
    # B4 the banner, the manifest, the edition, the file
    m = BANNER.match(M['banner'])
    if not m:
        f('STAMPS', 'B4', '', '', 'banner unreadable', M['banner'][:200])
    else:
        bsha, bp, bed, bes, bd = m.groups()
        for what, a, b in (('producer', bp, P), ('day', bd, D), ('edition', bed, man.get('edition')), ('edition sha16', bes, man.get('edition_sha16')),
                           ('edition file sha16', bes, ed.get('sha16'))):
            if a != b:
                f('STAMPS', 'B4', '', '', 'banner %s %s, the %s says %s' % (what, a, 'edition file' if what == 'edition file sha16' else 'manifest', b), ed.get('path', ''))
        out['edition'] = (bed, bes)
    for what, a, b in (('file_sha16', M['file_sha16'], man.get('file_sha16')), ('text_sha16', M['text_sha16'], man.get('text_sha16')),
                       ('rows', str(M['rows']), man.get('rows'))):
        if a != b:
            f('STAMPS', 'B4', '', '', '%s %s, the manifest says %s' % (what, a, b), '')
    if not M['header_ok']:
        f('STAMPS', 'B4', '', '', 'header not the 8 columns', '')
    for kind, n in sorted(S['faults'].items()):
        f('STAMPS', kind.split('_')[0], '', '', '%s: %d rows' % (kind, n), ' | '.join(S['examples'].get(kind, [])[:3]))
    for kind, n in sorted(S.get('notes', {}).items()):         # v12 (1): HINDSIGHT_POINT, a NOTE, never a FAULT
        f('STAMPS', kind.split('_')[0], '', '', '%s: %d rows (a TRUTH_PATH path point, STEP M, H or L, known at e + W with e <= as_of < e + W: the '
          'ruled exception, CARD_TRUTH_PATH_V2 rule 14, rider 4 line 13; the JUDGE 21:1xZ)' % (kind.split('_', 1)[1], n),
          ' | '.join(S.get('note_examples', {}).get(kind, [])[:3]), fault=False)
    by = collections.defaultdict(dict)
    for (name, coin), g in S['groups'].items():
        by[name.decode()][coin.decode()] = g
    names = set(by); out['names'] = names
    ml = set(x for x in (man.get('name_list') or '').split(';') if x)
    if ml and ml != names:
        f('STAMPS', 'B4', '', '', 'names %d, the manifest name_list %d (%d not in the file, %d not in the list)' % (len(names), len(ml), len(ml - names), len(names - ml)), ' '.join(sorted(ml ^ names)[:10]))
    coins = set(c for gs in by.values() for c in gs)
    if man.get('names') and str(len(names)) != man.get('names'):
        f('STAMPS', 'B4', '', '', 'names %d, the manifest says %s' % (len(names), man.get('names')), '')
    if man.get('coins') and str(len(coins)) != man.get('coins'):
        f('STAMPS', 'B4', '', '', 'coins %d, the manifest says %s' % (len(coins), man.get('coins')), '')
    # A2 the names against the catalogue or the settings of the edition
    sp, ss, srows = ctx['settings'].get(P, ('', '', []))
    sset = set(r['setting'] for r in srows)
    if P in cat and not P.startswith('SHAPE_'):
        for name in sorted(set(cat[P]) - names):
            s = name.split('.')[0]
            if sset and s not in sset:
                f('COVERAGE', 'A2', name, '', 'DROPPED: catalogue name, its setting %s not in %s (%s), the settings the edition reads' % (s, os.path.basename(sp), ss), '', fault=False)
            else:
                f('COVERAGE', 'A2', name, '', 'MISSING: catalogue name not in the part', 'settings %s' % os.path.basename(sp))
        for name in sorted(names - set(cat[P])):
            f('COVERAGE', 'A2', name, '', 'NEW: a name of %s not in the catalogue%s' % (man.get('edition'), '' if name.split('.')[0] in sset else ' nor in its settings %s' % os.path.basename(sp)), '', fault=name.split('.')[0] not in sset and bool(sset))
    else:
        if not srows:
            f('COVERAGE', 'A2', '', '', 'no settings file found in the edition %s' % man.get('edition'), '', fault=False)
        for s in sorted(sset):
            if not setting_seen(s, names):
                rr = rule_for(ctx.get('reasons', []), P, s, 'MISSING_SETTING')
                f('COVERAGE', 'A2', s, '', 'MISSING: setting of %s (%s) with no name in the part%s' % (os.path.basename(sp), ss, ' BY_CARD' if rr else ''), rr, fault=not rr)
    return out, by


def _bit(b, k):
    return bool(b) and (b[k >> 3] >> (k & 7)) & 1


def _val(v):
    if v == b'':
        return None
    x = _num(v)
    return v.decode('utf-8', 'replace') if x is None else x


def both_forms(out, f, name, gs, E, ecount, known, ro=None):
    """v11 (a), (b): a name of the 5 shapes holds two forms (CARD_SHAPE_<X>_V4 rule 18; the owner's RULED 1 of 5 Oct 2026). gs: the scan's
    groups of the name by coin (split=True): a group holds the rows without a fid, its 'fire' group the rows with fid=<fid>. The fire rows
    are an EVENT name of the fire form: A5 one row per fire on its coin, the fids the list's; B6 the fid on every fire row, a row off the
    minute ends without a fid counted as a fire row without its fid (a minute row is never asked); their values pooled over the coins in
    DAY TO DAY (keys (name, (coin, 'fire'))). Returns the minute rows' groups (the coins holding a row at a minute end), which the caller
    checks as a MINUTE name (A3, MIDNIGHT, DAY TO DAY per coin, STREAMS); no minute row on any coin is a COVERAGE fault (A3)."""
    fire = {c: g['fire'] for c, g in gs.items() if g.get('fire')}
    nx = {c: g['noff'] for c, g in gs.items() if g['noff']}                  # rows off the minute ends without a fid: fire rows without it
    mins = {c: g for c, g in gs.items() if g['ng']}
    out['forms']['MINUTE+EVENT' if mins and (fire or nx) else ('MINUTE' if mins else 'EVENT')] += 1
    nrow = sum(g['n'] for g in fire.values()) + sum(nx.values()); nf = sum(len(g['fids']) for g in fire.values())
    if not mins:
        f('COVERAGE', 'A3', name, '', 'no row at the minute ends on any coin (the card: the 1,440 minute ends of day() beside the fire rows, rule 18)', '%d fire rows' % nrow)
    out['event_rows'] += nrow; out['fid_rows'] += nf
    bad = [(c, a, x.decode()) for c, g in fire.items() for a, x in g['fids'] if x.decode() not in known]
    out['fid_bad'] += len(bad)
    if bad:
        f('STAMPS', 'B6', name, '', '%d fire ids not in the day\'s lists' % len(bad), ' '.join('%s@%s:%s' % b for b in bad[:5]))
    if nf < nrow:
        f('STAMPS', 'B6', name, '', 'the fire id on %d of %d fire rows (a row off the minute ends without a fid is a fire row)' % (nf, nrow), ' '.join('%s %d' % kv for kv in sorted(nx.items())[:8]))
    noin = set(c for c in ecount if c not in ro and c not in mins and c not in fire and c not in nx) if (ro is not None and mins and 'MARKET' not in mins) else set()     # v17 (7)
    for coin in sorted(set(ecount) | set(fire) | set(nx)):
        n = (fire[coin]['n'] if coin in fire else 0) + nx.get(coin, 0)
        if coin in noin:     # v17 (7): a fire on a coin off the day's roster that the name's coin input holds no row of: no row expected
            f('COVERAGE', 'A5', name, coin, 'fire rows 0, fires of the coin %d: the coin is off the day\'s roster and the name holds no minute row on it (its coin input holds no row of the coin): no row expected' % ecount[coin], NOIN_WHY, fault=False)
        elif n != ecount.get(coin, 0):
            f('COVERAGE', 'A5', name, coin, 'fire rows %d, fires of the coin %d' % (n, ecount.get(coin, 0)), '')
    if nf:
        want = set(x for c, t, x in E if c not in noin); have = set(x.decode() for g in fire.values() for a, x in g['fids'])
        if want - have:
            f('COVERAGE', 'A5', name, '', '%d fires without a row' % len(want - have), ' '.join(sorted(want - have)[:8]))
    for coin, g in fire.items():
        out['stats'][(name, (coin, 'fire'))] = {'f': 'EVENT', 'x': g['n'], 'n': g['n'], 'ne': sum(g['reasons'].values()), 'nn': g['nnum'], 'lo': g['min'],
                                                'md': g['med'], 'hi': g['max'], 'c': g['const'], 'nw': g['nwords'], 'dw': len(g['words']),
                                                'r': tuple((k.decode(), n) for k, n in sorted(g['reasons'].items(), key=lambda x: -x[1])[:3]),
                                                'w': tuple((k.decode(), n) for k, n in list(g['words'].items())[:3]), 'v': tuple(g['v']) if g.get('v') is not None else None}
    return mins


def check_grid(out, by, P, ctx, cat):
    D = ctx['D']; d0 = d0_us(D); ro = set(ctx['roster']); E = ctx['fires']; Pz = ctx['positions']
    ecount = collections.Counter(c for c, t, x in E); pcount = collections.Counter(c for c, t, x in Pz)
    known = set(x for _, _, x in E) | set('P:' + x for _, _, x in Pz)
    fmin = set((t - d0) // MIN_US for c, t, x in E if c in ro); fmin_any = set((t - d0) // MIN_US for c, t, x in E)
    holes = [h for h in ctx.get('holes', []) if h[0] in ctx['editions'].get(P, {}).get('readers', [])] if P != 'STREAM_HEALTH' else []
    find = out['find']

    def f(check, rule, name, coin, what, detail, fault=True):
        find.append((check, rule, P, name, coin, what, detail, 'FAULT' if fault else 'NOTE'))
        if fault and check == 'COVERAGE':
            out['gaps'] += 1
        if fault and check == 'STAMPS':
            out['stamp_faults'] += 1
    allowed = FORMS_CARD.get(P, {'MINUTE'} if P in cat and not P.startswith('SHAPE_') else None)
    for name, gs in sorted(by.items()):
        if P in ONE_NAME_BOTH:                     # v11 (a), (b): the fire rows checked in both_forms, the minute rows below as a MINUTE name
            gs = both_forms(out, f, name, gs, E, ecount, known, ro); form = 'MINUTE'     # v17 (7): the day's roster
            if not gs:
                continue
        else:
            form = name_form(gs); out['forms'][form] += 1
        if allowed is not None and form not in allowed:
            f('COVERAGE', 'F', name, '', 'rows laid out as %s; the card gives %s' % (form, '/'.join(sorted(allowed))), '%d rows on %d coins' % (sum(g['n'] for g in gs.values()), len(gs)))
        elif form == 'MINUTE':
            exp, src = minute_scope(P, name, set(gs), ctx, cat)
            for coin in sorted(exp):
                g = gs.get(coin)
                if g is None:
                    f('COVERAGE', 'A3', name, coin, 'no row on the coin all day (1,440 minutes)', 'scope from the %s' % src)
                    continue
                n = bm_count(g['p'])
                if n < 1440:
                    have = set(bm_list(g['p']))
                    f('COVERAGE', 'A3', name, coin, '%d minutes without a row' % (1440 - n), ranges([k for k in range(1440) if k not in have])[:600])
            for coin in sorted(set(gs) - exp):
                f('COVERAGE', 'A3', name, coin, 'a coin outside the scope (%s)' % src, '%d rows' % gs[coin]['n'], fault=False)
        elif form == 'MINUTE_SHIFTED':
            exp, src = minute_scope(P, name, set(gs), ctx, cat)
            for coin in sorted(exp):
                g = gs.get(coin)
                if g is None or g['n'] != 1440 or g['dup']:
                    f('COVERAGE', 'A3', name, coin, 'rows %d (as_of the end of the hindsight, by the card), 1,440 wanted' % (g['n'] if g else 0), 'scope from the %s' % src)
            f('COVERAGE', 'A3', name, '', 'as_of after the minute end on %d rows (the card: as_of the end of what the value reads)' % sum(g['noff'] for g in gs.values()), '', fault=False)
        elif form == 'DAY':
            for coin, g in sorted(gs.items()):
                if g['n'] != 1:
                    f('COVERAGE', 'A4', name, coin, 'DAY name with %d rows' % g['n'], '')
        else:
            ef = EVENT_FORM.get(P, 'FIRE'); nrow = sum(g['n'] for g in gs.values())
            posn = name.endswith('.positions_off') and not (nrow == len(E) and nrow != len(Pz))      # v8: rows at the fires are fire rows
            nf = sum(len(g['fids']) for g in gs.values())
            if posn:
                out['pos_rows'] = out.get('pos_rows', 0) + nrow; out['pid_rows'] = out.get('pid_rows', 0) + nf
            else:
                out['event_rows'] += nrow; out['fid_rows'] += nf
            bad = [(c, a, x.decode()) for c, g in gs.items() for a, x in g['fids'] if x.decode() not in known]
            out['fid_bad'] += len(bad)
            if bad:
                f('STAMPS', 'B6', name, '', '%d fire ids not in the day\'s lists' % len(bad), ' '.join('%s@%s:%s' % b for b in bad[:5]))
            if posn and nf < nrow:
                f('STAMPS', 'B6', name, '', 'the position id (pid=) on %d of %d position rows' % (nf, nrow), 'FID open choice 2 for the owner', fault=False)
            elif nf and nf < nrow:
                f('STAMPS', 'B6', name, '', 'the fire id on %d of %d rows' % (nf, nrow), '')
            if ef == 'FIRE':
                cnt = pcount if posn else ecount
                for coin in sorted(set(cnt) | set(gs)):
                    n = gs[coin]['n'] if coin in gs else 0
                    if n != cnt.get(coin, 0):
                        if cnt is pcount:
                            f('COVERAGE', 'A5', name, coin, 'rows %d, positions of the coin %d (this list: p_t in D, not bad, not repeated; a producer may read its own)' % (n, cnt.get(coin, 0)), '', fault=False)
                        else:
                            f('COVERAGE', 'A5', name, coin, 'rows %d, fires of the coin %d' % (n, cnt.get(coin, 0)), '')
                if nf:
                    want = set(('P:' + x) if cnt is pcount else x for c, t, x in (Pz if cnt is pcount else E)); have = set(x.decode() for g in gs.values() for a, x in g['fids'])
                    if want - have:
                        f('COVERAGE', 'A5', name, '', '%d fires without a row' % len(want - have), ' '.join(sorted(want - have)[:8]))
            elif ef == 'FIRE_MINUTE':
                want = fmin_any if name.endswith('.any_coin_off') else fmin
                if nrow != len(want):
                    f('COVERAGE', 'A5', name, '', 'rows %d, minutes holding a %sfire %d' % (nrow, '' if want is fmin_any else 'roster ', len(want)), '')
            elif ef == 'PATH':
                fc = set(c for c, t, x in E)
                if set(gs) != fc:
                    f('COVERAGE', 'A5', name, '', 'coins %d, fire coins %d' % (len(gs), len(fc)), ' '.join(sorted(set(gs) ^ fc)[:8]))
        for coin, g in gs.items():
            expn = 1440 if form == 'MINUTE' else (1 if form == 'DAY' else g['n'])
            ne = sum(g['reasons'].values())
            out['stats'][(name, coin)] = {'f': form, 'x': expn, 'n': g['n'], 'ne': ne, 'nn': g['nnum'], 'lo': g['min'], 'md': g['med'],
                                          'hi': g['max'], 'c': g['const'], 'nw': g['nwords'], 'dw': len(g['words']),
                                          'r': tuple((k.decode(), c) for k, c in sorted(g['reasons'].items(), key=lambda x: -x[1])[:3]),
                                          'w': tuple((k.decode(), c) for k, c in g['words'].most_common(3)) if hasattr(g['words'], 'most_common') else tuple((k.decode(), c) for k, c in list(g['words'].items())[:3]),
                                          'v': tuple(g['v']) if g.get('v') is not None and form == 'EVENT' else None}
            if form == 'MINUTE' and g['mid']:
                b = [None] * 15; a = [None] * 16; rb = ra = ''
                for q, v, r, s in g['mid']:
                    if q >= 1425:
                        b[q - 1425] = _val(v); rb = rb or r.decode()
                    else:
                        a[q] = _val(v); ra = ra or r.decode()
                out['mid'][(name, coin)] = (tuple(b), tuple(a), rb, ra)
            if form == 'MINUTE' and holes:
                for st, hcoins, ks in holes:
                    if hcoins is not None and coin not in hcoins:
                        continue
                    clean = [k for k in ks if _bit(g['p'], k) and not _bit(g['e'], k) and not _bit(g['s'], k) and not _bit(g['f'], k)]
                    if clean:
                        out['marks'].setdefault((st, name), []).append((coin, len(clean), ranges(clean)[:120]))
    return out


# ---------------------------------------------------------------- the streams of a day (STREAM_HEALTH's part) and the pool
def stream_states(path, D, ro):
    """S01 state of every stream at every minute end; the holes: (stream, coins or None for all, minute set)"""
    d0 = d0_us(D); st = collections.defaultdict(dict); gaps = collections.defaultdict(set); s05 = collections.Counter(); streams = set()
    with gzip.open(path, 'rt') as f:
        f.readline(); f.readline()
        for line in f:
            name, coin, a, v, k, s, r, fl = line.rstrip('\n').split('\t')
            q, rem = divmod(int(a) - d0, MIN_US)
            if rem or not 0 <= q < 1440:
                continue
            if name == 'S01':
                st[coin][q] = v or ('EMPTY:' + r); streams.add(coin)                     # a state empty with its reason is a hole too (v2)
            elif name == 'S04' and v and v != 'NONE':
                for c in v.split(','):
                    gaps[(coin, c)].add(q)
            elif name == 'S05':
                s05[v or ('EMPTY:' + r)] += 1
    holes = []; down = {}
    for s in sorted(st):
        ks = sorted(q for q, x in st[s].items() if x == 'DOWN' or x.startswith('EMPTY:'))
        if ks:
            holes.append((s, None, ks)); down[s] = ranges(ks)
    for (s, c), ks in sorted(gaps.items()):
        holes.append((s, {c}, sorted(ks)))
    states = {s: dict(collections.Counter(st[s].values())) for s in sorted(st)}
    missing = {s: 1440 - len(st[s]) for s in sorted(st)}
    return {'states': states, 'missing': missing, 'holes': holes, 'down': down,
            'coin_gaps': {'%s %s' % k: ranges(sorted(v)) for k, v in sorted(gaps.items())}, 'S05': dict(s05), 'streams': sorted(streams)}


_CTX = {}


def _ctx(p):
    if p not in _CTX:
        with open(p, 'rb') as fh:
            _CTX[p] = pickle.load(fh)
    return _CTX[p]


def work(job):
    F, P, ctx_path, cache = job
    ctx, cat = _ctx(ctx_path); path = os.path.join(ctx['dir'], P + '.tsv.gz'); t0 = time.time()
    fs = sha16(path); cp = os.path.join(cache, F, '%s_%s_%s.pkl' % (P, fs, ME)); S = None; how = 'scanned'
    if os.path.exists(cp):
        try:
            with open(cp, 'rb') as fh:
                S = pickle.load(fh); how = 'cache'
        except Exception:
            S = None; cp = cp[:-4] + '_r%d.pkl' % os.getpid()
    if S is None:
        S = scan_file(path, ctx['D'], split=P in ONE_NAME_BOTH, tp=P == 'TRUTH_PATH')        # v11 (a); v12 (1)
        os.makedirs(os.path.dirname(cp), exist_ok=True)
        try:
            with open(cp, 'xb') as fh:
                pickle.dump(S, fh, protocol=4)
        except FileExistsError:
            pass
    out, by = check_part(P, S, ctx, cat)
    out = check_grid(out, by, P, ctx, cat)
    out = check_named(out, by, P, ctx)
    out['scan'] = how; out['seconds'] = round(time.time() - t0, 1); out['cache'] = cp
    return out


def run_day(F, root, cache, workers, code_dir, fr, cat, named=()):
    ctx = context(F, root, code_dir, fr, cat); ctx['holes'] = []; sh = None; ctx['reasons'] = read_rules(REASONS)
    shp = os.path.join(ctx['dir'], 'STREAM_HEALTH.tsv.gz')
    if 'STREAM_HEALTH' in ctx['man'] and os.path.exists(shp):
        sh = stream_states(shp, ctx['D'], ctx['roster']); ctx['holes'] = sh['holes']
    ctx['named'] = [n for n in named if n['day'] == F[:8]]
    os.makedirs(os.path.join(cache, F), exist_ok=True)
    cpath, fh = xopen(os.path.join(cache, F, 'ctx_%s.pkl' % datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%S')), 'xb')
    with fh:
        pickle.dump((ctx, cat), fh, protocol=4)
    jobs = [(F, P, cpath, cache) for P in ctx['man'] if os.path.exists(os.path.join(ctx['dir'], P + '.tsv.gz'))]
    jobs.sort(key=lambda j: -os.path.getsize(os.path.join(ctx['dir'], j[1] + '.tsv.gz')))
    res = {}
    if workers > 1 and len(jobs) > 1:
        import multiprocessing as mp
        with mp.get_context('spawn').Pool(min(workers, len(jobs))) as pool:
            for r in pool.imap_unordered(work, jobs):
                res[r['P']] = r
    else:
        for j in jobs:
            r = work(j); res[r['P']] = r
    return ctx, sh, res


def check_named(out, by, P, ctx):
    """E3: a hole found outside STREAM_HEALTH (EXTCHECK's missing trades; the JUDGE's 19 Jul extremes): marked and clean values there.
    v14 (4): on a trades reader part, a FILLED coin-minute of a coin whose pack the part proves filled (pack_filled) is closed: out of the
    hole, its values counted apart (out['filled'], the NOTE FILLED row); the rest of the hole is checked as v13 checks it"""
    rd = ctx['editions'].get(P, {}).get('readers', []) if P != 'STREAM_HEALTH' else []
    for e in ctx.get('named', []):
        if not ((e['stream'] and e['stream'] in rd) or (e['producers'] and P in e['producers'])):
            continue
        cm = e['cm']; shut = {}; why = {}; fnames = []; seen = set()
        fill_on = e.get('filled') is not None and e['stream'] == 'trades' and 'trades' in rd     # v14 (4)
        if fill_on:
            for coin, ks in sorted(e['filled'].items()):
                ok, w = pack_filled(ctx, P, coin)
                if ok:
                    shut[coin] = set(ks)
                else:
                    why[coin] = w
            cm = {c: [k for k in v if k not in shut.get(c, ())] for c, v in e['cm'].items()}
        for name, gs in sorted(by.items()):
            if (e['names'] and name.split('.')[0] not in e['names']) or name_form(gs) != 'MINUTE':
                continue
            mk = cl = 0; cn = 0
            for coin, g in gs.items():
                ks = range(1440) if cm is None else cm.get(coin, ())
                if not ks:
                    continue
                cn += 1
                for k in ks:
                    if _bit(g['p'], k):
                        if _bit(g['e'], k) or _bit(g['s'], k) or _bit(g['f'], k):
                            mk += 1
                        else:
                            cl += 1
            if cn:
                out.setdefault('named', {}).setdefault(e['label'], []).append((name, cn, mk, cl, e['fault']))
            if fill_on:                                   # v14 (4): the closed coin-minutes of this name, counted apart
                seen |= set(c for c in gs if c in e['cm'])
                fm = fc = 0; fn = 0
                for coin, g in gs.items():
                    ks = sorted(shut.get(coin, ()))
                    if not ks:
                        continue
                    fn += 1
                    for k in ks:
                        if _bit(g['p'], k):
                            if _bit(g['e'], k) or _bit(g['s'], k) or _bit(g['f'], k):
                                fm += 1
                            else:
                                fc += 1
                if fn:
                    fnames.append((name, fn, fm, fc))
        if fill_on and any(c in e['filled'] for c in seen):
            out.setdefault('filled', {})[e['label']] = {
                'fill': e['fill'], 'names': fnames, 'filled': sum(len(e['filled'][c]) for c in seen if c in e['filled']),
                'closed': sum(len(shut[c]) for c in seen if c in shut), 'ncoins': sum(1 for c in seen if c in shut),
                'left': sum(len(set(e['cm'][c]) - set(e['filled'].get(c, ()))) for c in seen),
                'why': {c: why[c] for c in seen if c in why}}
    return out


# ---------------------------------------------------------------- the pair: MIDNIGHT (c) and DAY TO DAY (d)
def _isnum(x):
    return isinstance(x, float)


def classify_mid(b, a):
    x, y = b[-1], a[0]
    if x is not None and y is None:
        return 'RESTART_EMPTY'
    if x is None:
        return 'START' if y is not None else 'EMPTY_BOTH'
    if not (_isnum(x) and _isnum(y)):
        return 'CARRIES' if x == y else 'WORD_CHANGE'
    d = abs(y - x)
    steps = [abs(q - p) for seq in (b, a) for p, q in zip(seq, seq[1:]) if _isnum(p) and _isnum(q)]
    if d == 0 or (steps and d <= max(steps)):
        return 'CARRIES'
    if x != 0 and y == 0:
        return 'RESTART'
    nb = [v for v in b if _isnum(v)]; na = [v for v in a if _isnum(v)]
    if len(nb) == 15 and len(na) == 16 and len(set(nb)) == 1 and len(set(na)) == 1:
        return 'SHIFT'
    if x != 0 and abs(y) < abs(x) / 10.0 and all(abs(q) >= abs(p) for p, q in zip(na, na[1:])):
        return 'RESTART'
    return 'JUMP'


def card_line(card, name):
    cands = [name.split('.')[0]]
    if name.count('.') >= 1:
        cands.append('.'.join(name.split('.')[:2]))
    for i, l in card.get('midnight', []):
        for s in cands:
            if re.search(r'(?<![A-Za-z0-9_.])%s(?![0-9])' % re.escape(s), l):
                return '%s line %d: %s' % (os.path.basename(card['path']), i, l[:200])
    return ''


def midnight(r1, r2, cards, mrules=()):
    find = []; cls = collections.Counter(); per = collections.defaultdict(lambda: {'n': 0, 'RESTART': [], 'JUMP': []})
    for P in sorted(set(r1) & set(r2)):
        m1, m2 = r1[P]['mid'], r2[P]['mid']
        for key in sorted(set(m1) & set(m2)):
            name, coin = key; b = m1[key][0]; a = m2[key][1]; c = classify_mid(b, a); cls[c] += 1; d = per[(P, name)]; d['n'] += 1
            rows = 'D 23:45..23:59 %s | D+1 00:00..00:15 %s' % (list(b), list(a))
            if c in ('RESTART', 'RESTART_EMPTY', 'JUMP'):
                k = 'JUMP' if c == 'JUMP' else 'RESTART'
                d[k].append((coin, b[-1], a[0], m2[key][3]))
                find.append(('MIDNIGHT', 'M4s' if k == 'JUMP' else 'M3s', P, name, coin, '%s %r to %r%s' % (c, b[-1], a[0], ' (%s)' % m2[key][3] if m2[key][3] else ''), rows[:700], 'NOTE'))
        for key in sorted(set(m1) ^ set(m2)):
            find.append(('MIDNIGHT', 'M0', P, key[0], key[1], 'a MINUTE series on one day only', 'D' if key in m1 else 'D+1', 'NOTE'))
    for (P, name), d in sorted(per.items()):
        n = d['n']
        for k in ('RESTART', 'JUMP'):
            lst = d[k]
            if not lst:
                continue
            why = rule_for(mrules, P, name, k) or (card_line(cards.get(P, {}), name) if k == 'RESTART' else '')
            systematic = (n >= 5 and len(lst) * 2 > n) or (n < 5 and k == 'RESTART')
            ex = ' '.join('%s %r>%r%s' % (c, x, y, ':' + r if r else '') for c, x, y, r in lst[:6])
            find.append(('MIDNIGHT', 'M3' if k == 'RESTART' else 'M4', P, name, lst[0][0] if n == 1 else '', '%s on %d of %d series%s' % (k, len(lst), n, ' BY_CARD' if why else ''),
                         ((why + ' || ') if why else '') + ex, 'FAULT' if systematic and not why else 'NOTE'))
    return find, cls


def _pool(stats_by_coin):
    v = [x for st in stats_by_coin for x in (st['v'] or ())]
    v.sort(); n = len(v)
    med = None if not n else (v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0)
    return {'f': 'EVENT', 'x': sum(st['n'] for st in stats_by_coin), 'n': sum(st['n'] for st in stats_by_coin),
            'ne': sum(st['ne'] for st in stats_by_coin), 'nn': n, 'lo': v[0] if n else None, 'md': med, 'hi': v[-1] if n else None,
            'c': bool(n) and v[0] == v[-1], 'nw': sum(st['nw'] for st in stats_by_coin), 'dw': max([st['dw'] for st in stats_by_coin] or [0]),
            'r': tuple(sorted(set(r for st in stats_by_coin for r in st['r']))), 'w': (), 'v': None}


def series(res):
    """{(P, name, coin): stats}; EVENT names pooled over their coins under coin '*'"""
    out = {}; ev = collections.defaultdict(list)
    for P, r in res.items():
        for (name, coin), st in r['stats'].items():
            if st['f'] == 'EVENT':
                ev[(P, name)].append(st)
            else:
                out[(P, name, coin)] = st
    for (P, name), sts in ev.items():
        out[(P, name, '*')] = _pool(sts)
    return out


def _flags_of(st):
    fl = []
    if st['n'] - st['ne'] == 0:
        fl.append('EMPTY_ALL_DAY')
    elif (st['nn'] >= 2 and st['c'] and st['nw'] == 0) or (st['nn'] == 0 and st['nw'] >= 2 and st['dw'] == 1):
        fl.append('CONSTANT_ALL_DAY')
    return fl


def _ratio(a, b):
    if a is None or b is None or a == 0 or b == 0 or (a > 0) != (b > 0):
        return None
    a, b = abs(a), abs(b)
    return max(a, b) / min(a, b)


def read_rules(path):
    """a reasons register: producer, settings (';' joined, '*' every one), classes (',' joined), card, line, quote, why"""
    if not path or not os.path.isfile(path):
        return []
    return [r for r in csv.DictReader((l for l in open(path) if not l.startswith('#')), delimiter='\t') if r.get('producer')]


def rule_for(rules, P, name, cls):
    s = name.split('.')[0]
    for r in rules:
        sets = (r.get('settings') or '').split(';')
        hit = '*' in sets or s in sets or name in sets or any(x.startswith('*.') and name.endswith(x[1:]) for x in sets)
        if r['producer'] in (P, '*') and hit and cls in (r.get('classes') or '').split(','):
            return '%s line %s: "%s" (%s)' % (r.get('card'), r.get('line'), r.get('quote'), r.get('why'))
    return ''


def read_ext(D):
    """EXTCHECK's summary of day D (the newest registers/EXTERNAL_CHECK_<D>_SUMMARY_V<n>.tsv): {(producer, setting): (checked, explained, different)}"""
    p = newest('EXTERNAL_CHECK_%s_SUMMARY_V*.tsv' % D); out = {}
    if p:
        for r in csv.DictReader((l for l in open(p) if not l.startswith('#')), delimiter='\t'):
            try:
                out[(r['producer'], r['setting'])] = (int(r['rows_checked'] or 0), int(r['explained'] or 0), int(r['different'] or 0))
            except (KeyError, ValueError):
                continue
    return p, out


def daytoday(res1, res2, cat, cards, D1, D2, reasons=(), ext=None, bases=()):
    s1, s2 = series(res1), series(res2); find = []; table = []; moved = collections.defaultdict(lambda: collections.Counter())
    moving = collections.defaultdict(set)
    for d, s in ((1, s1), (2, s2)):
        for (P, name, coin), st in s.items():
            if (st['nn'] >= 2 and not st['c']) or st['dw'] > 1:
                moving[(P, name, d)].add(coin)
    pair = {}
    for key in sorted(set(s1) | set(s2)):
        P, name, coin = key; a, b = s1.get(key), s2.get(key); fl = []
        for d, st in ((1, a), (2, b)):
            if st is not None:
                fl += [(f, d) for f in _flags_of(st)]
        if a and b:
            rm = _ratio(a['md'], b['md'])
            ra = _ratio((a['hi'] - a['lo']) if a['nn'] else None, (b['hi'] - b['lo']) if b['nn'] else None)
            if rm and rm > 10:
                fl.append(('MOVE_MEDIAN_%s' % ('UP' if abs(b['md']) > abs(a['md']) else 'DOWN'), 0))
            if ra and ra > 10:
                fl.append(('MOVE_RANGE_%s' % ('UP' if (b['hi'] - b['lo']) > (a['hi'] - a['lo']) else 'DOWN'), 0))
            for f, d in fl:
                if f.startswith('MOVE'):
                    moved[(P, name, f)][coin] += 1
        pair[key] = fl
        row = [P, name, coin, (a or b)['f']]
        for st in (a, b):
            if st is None:
                row += ['', '', '', '', '', '', 'NOT_BUILT']
            else:
                x = float(st['x']) or 1.0
                row += ['%.4f' % ((st['n'] - st['ne']) / x), '%.4f' % (st['ne'] / x), repr(st['lo']), repr(st['md']), repr(st['hi']),
                        ';'.join('%s:%s' % r for r in st['r'][:3]) if st['r'] and isinstance(st['r'][0], tuple) else '', '']
        row.append(','.join('%s@%s' % (f, ('D1' if d == 1 else 'D2') if d else 'pair') for f, d in fl))
        table.append(row)
    ncoin = collections.Counter((P, name) for (P, name, coin) in set(s1) | set(s2))
    for key, fl in sorted(pair.items()):
        P, name, coin = key; ckind = (cat.get(P, {}).get(name, {}) or {}).get('kind', '')
        if not ckind and P.startswith('SHAPE_') and name.count('.') >= 2:
            ckind = (cat.get(P, {}).get(name.split('.')[2], {}) or {}).get('kind', '')
        for f, d in fl:
            st = (s1 if d == 1 else s2).get(key) if d else None; other = (s2 if d == 1 else s1).get(key) if d else None; rule = why = ''
            rr = rule_for(reasons, P, name, 'MOVE' if f.startswith('MOVE') else f)
            x1 = x2 = None
            if ext and f != 'EMPTY_ALL_DAY' and '.' not in name:
                x1, x2 = ext[0][1].get((P, name)), ext[1][1].get((P, name))
            nm = name.split('.'); shape = P in ONE_NAME_BOTH and len(nm) >= 3      # v16 (6): a shape name <P>.<S>.<shape setting>: its base <P> <S>
            bb = [r for r in (bases or ()) if r['producer'] == P and (shape or name.split('.')[0] in r['settings'].split(';'))] if f.startswith('MOVE') else []
            r10 = ''
            for r in bb:
                for bp, bs in ([(nm[0], nm[1])] if shape else [(r['base_producer'], x) for x in r['base_settings'].split(';')]):     # v16 (6)
                    b1, b2 = s1.get((bp, bs, coin)), s2.get((bp, bs, coin))
                    if not (b1 and b2 and b1['nn'] and b2['nn']):
                        continue
                    if f.startswith('MOVE_MEDIAN'):
                        q1, q2 = b1['md'], b2['md']; rq = _ratio(q1, q2)
                    else:
                        q1, q2 = b1['hi'] - b1['lo'], b2['hi'] - b2['lo']; rq = _ratio(q1, q2)
                    if rq and rq > 10 and ((abs(q2) > abs(q1)) == f.endswith('_UP')):
                        r10 = 'its base %s %s on the coin moved the same way %.1f times (%r to %r): %s' % (bp, bs, rq, q1, q2, r['why'])
                        break
                if r10:
                    break
            if rr:
                rule, why = 'RR', rr
            elif r10:
                rule, why = 'R10', r10
            elif x1 and x2 and x1[0] and x2[0] and not x1[2] and not x2[2]:
                rule, why = 'R9', 'checked against outside records on both days, 0 different: EXTCHECK %s %d values (%d explained), %s %d (%d explained) (%s, %s)' % (
                    D1, x1[0], x1[1], D2, x2[0], x2[1], os.path.basename(ext[0][0]), os.path.basename(ext[1][0]))
            elif f == 'EMPTY_ALL_DAY':
                rs = sorted(set(r[0].split(':')[0] for r in st['r'])) if st['r'] and isinstance(st['r'][0], tuple) else []
                allowed = set(cards.get(P, {}).get('reasons', []))
                if rs and allowed and set(rs) <= allowed:
                    rule, why = 'R1', 'empty all day with %s (%s Empty reasons)' % ('+'.join(rs), os.path.basename(cards[P]['path']))
                elif not st['n']:
                    why = 'no row at all'
                else:
                    why = 'reasons %s; the card lists %s' % ('+'.join(rs) or '-', ','.join(sorted(allowed)) or 'none')
            elif f == 'CONSTANT_ALL_DAY':
                v = st['lo'] if st['nn'] else (st['w'][0][0] if st['w'] else '')
                if ckind in ('word', 'tag') or st['nn'] == 0:
                    rule, why = 'R3', 'a %s holding one state all day: %r' % (ckind or 'word', v)
                elif other is not None and other['nn'] >= 2 and other['c'] and other['lo'] != st['lo']:
                    rule, why = 'R4', 'a day value: %r on %s, %r on %s' % (st['lo'] if d == 1 else other['lo'], D1, other['lo'] if d == 1 else st['lo'], D2)
                elif (moving[(P, name, d)] - {coin}) or (other is not None and ((other['nn'] >= 2 and not other['c']) or other['dw'] > 1)):
                    n_other = len(moving[(P, name, d)] - {coin})
                    rule, why = 'R2', '%r all day on this coin; the name moves on %d other coins that day%s' % (v, n_other, ', and on this coin the other day' if other is not None and other['nn'] >= 2 and not other['c'] else '')
                else:
                    why = '%r all day, and on every coin, and on the other day' % (v,)
            else:
                n = ncoin[(P, name)]; m = sum(moved[(P, name, f)].values())
                a, b = s1[key], s2[key]
                txt = 'median %r to %r, range %r to %r' % (a['md'], b['md'], (a['hi'] - a['lo']), (b['hi'] - b['lo']))
                if n >= 5 and m * 2 > n:
                    rule, why = 'R5', 'the same move on %d of %d coins (%s)' % (m, n, txt)
                else:
                    why = '%s; the same move on %d of %d coins' % (txt, m, n)
            find.append(('DAY_TO_DAY', rule or 'D', P, name, coin, '%s%s' % (f, ' on %s' % (D1 if d == 1 else D2) if d else ''), why,
                         'NOTE' if rule else 'FAULT'))
            if not rule and f.startswith('MOVE_MEDIAN'):
                a, b = s1[key], s2[key]
                if a['nn'] and b['nn'] and abs(a['md']) * 10 < (a['hi'] - a['lo']) and abs(b['md']) * 10 < (b['hi'] - b['lo']):
                    find.append(('DAY_TO_DAY', 'R7_off', P, name, coin, 'the variant beside, switched off: the medians %r and %r sit within a tenth of their ranges from 0 on both days' % (a['md'], b['md']),
                                 'not applied: the 10 times rule is the owner\'s; put to him', 'NOTE'))
    return find, table


# ---------------------------------------------------------------- the verdicts, the registers, the report
COLS = ['check', 'rule', 'producer', 'name', 'coin', 'what', 'detail', 'verdict']


def day_verdicts(ctx, sh, res, cat, only):
    find = []; D = ctx['D']
    exp = sorted((set(cat) - {p for p in cat if p.startswith('SHAPE_')}) | set(ABOVE))
    for P in exp:
        if P not in ctx['man'] and not only:
            find.append(('COVERAGE', 'A1', P, '', '', 'producer absent: no part on the day', '', 'FAULT'))
    for P in sorted(ctx['man']):
        if not os.path.exists(os.path.join(ctx['dir'], P + '.tsv.gz')):
            find.append(('COVERAGE', 'A1', P, '', '', 'a manifest without its file', '', 'FAULT'))
    for P in sorted(res):
        find += res[P]['find']
    ev = sum(r['event_rows'] for r in res.values()); fr = sum(r['fid_rows'] for r in res.values())
    if ev and fr < ev:
        find.append(('STAMPS', 'B6', '*', '', '', 'THE FIRE ID FORM on %d of %d fire rows' % (fr, ev),
                     ' '.join('%s %d/%d' % (P, r['fid_rows'], r['event_rows']) for P, r in sorted(res.items()) if r['event_rows'])[:900], 'FAULT'))
    st = []
    if sh is None:
        st.append(('STREAMS', 'E1', 'STREAM_HEALTH', '', '', 'STREAM_HEALTH not built on the day', '', 'FAULT'))
    else:
        for s in sh['streams']:
            if sh['missing'][s]:
                st.append(('STREAMS', 'E1', 'STREAM_HEALTH', 'S01', s, '%d minute ends without a state' % sh['missing'][s], '', 'FAULT'))
            st.append(('STREAMS', 'E1', 'STREAM_HEALTH', 'S01', s, 'states %s' % sh['states'][s], 'DOWN at %s' % sh['down'].get(s, 'no minute'), 'NOTE'))
        for k, v in sh['coin_gaps'].items():
            st.append(('STREAMS', 'E2', 'STREAM_HEALTH', 'S04', k, 'a coin beyond its gap', v[:600], 'NOTE'))
        for P, r in sorted(res.items()):
            for (s, name), lst in sorted(r['marks'].items()):
                rr = rule_for(ctx.get('reasons', []), P, name, 'HOLE')
                st.append(('STREAMS', 'E2', P, name, ','.join(c for c, n, x in lst[:8]), 'clean values at the %s hole: %d%s' % (s, sum(n for c, n, x in lst), ' BY_CARD' if rr else ''),
                           ((rr + ' || ') if rr else '') + ' '.join('%s %s' % (c, x) for c, n, x in lst[:6])[:600], 'NOTE' if rr else 'FAULT'))
    for P, r in sorted(res.items()):
        for label, lst in sorted(r.get('named', {}).items()):
            mk = sum(x[2] for x in lst); cl = sum(x[3] for x in lst); nn = sum(1 for x in lst if x[2]); flt = any(x[4] for x in lst)
            st.append(('STREAMS', 'E3', P, '', '', '%s: %d names, %d with a mark there; values touched %d, marked %d, clean %d' % (label, len(lst), nn, mk + cl, mk, cl),
                       ' '.join('%s %d/%d' % (x[0], x[2], x[2] + x[3]) for x in sorted(lst, key=lambda x: -x[3])[:12])[:600], 'FAULT' if flt and cl else 'NOTE'))
    for P, r in sorted(res.items()):                  # v14 (4): the coin-minutes the trades fill closed: a NOTE FILLED, never a FAULT
        for label, fi in sorted(r.get('filled', {}).items()):
            lst = fi['names']; mk = sum(x[2] for x in lst); cl = sum(x[3] for x in lst)
            st.append(('STREAMS', 'E3', P, '', '', 'FILLED: %s; by the fill register %s %s, %d of the hole\'s coin-minutes FILLED; on this part %d FILLED, '
                       '%d closed on %d coins (the trades pack a real file of the fill root), %d not proven, %d LEFT; %d names; values there %d, marked %d, '
                       'clean %d' % (label, fi['fill'][0], fi['fill'][1], fi['fill'][2], fi['filled'], fi['closed'], fi['ncoins'], fi['filled'] - fi['closed'],
                                     fi['left'], len(lst), mk + cl, mk, cl),
                       ((('not proven: ' + '; '.join('%s %s' % kv for kv in sorted(fi['why'].items())[:4]) + ' || ') if fi['why'] else '') +
                        ' '.join('%s %d/%d' % (x[0], x[2], x[2] + x[3]) for x in sorted(lst, key=lambda x: -x[3])[:12]))[:900], 'NOTE'))
    find += st
    v = {}
    for c in ('COVERAGE', 'STAMPS', 'STREAMS'):
        nf = sum(1 for x in find if x[0] == c and x[7] == 'FAULT')
        v[c] = ('PASS' if not nf else 'FAIL', nf)
    return find, v


def write_tsv(path, head, rows):
    p, fh = xopen(path)
    with fh:
        for h in head:
            fh.write('# ' + h.replace('\n', ' ') + '\n')
        fh.write('\t'.join(COLS) + '\n')
        for r in rows:
            fh.write('\t'.join(str(x).replace('\t', ' ').replace('\n', ' ') for x in r) + '\n')
    return p


def write_table(path, D1, D2, table):
    hdr = ['producer', 'name', 'coin', 'form'] + ['%s_%s' % (D, c) for D in (D1, D2) for c in ('present_share', 'empty_share', 'min', 'median', 'max', 'reasons', 'note')] + ['flags']
    p, fh = xopen(path, 'xb')
    with fh:
        with gzip.GzipFile(filename='', mode='wb', fileobj=fh, mtime=0) as gz:
            gz.write(('\t'.join(hdr) + '\n').encode())
            for r in table:
                gz.write(('\t'.join(str(x) for x in r) + '\n').encode())
    return p


OPTS = ('--board', '--midnight-cards', '--reasons', '--code', '--root', '--workers', '--cache', '--reg', '--md', '--full', '--label', '--parts', '--for', '--cat', '--work')
EXTS = ('${DATA_DRIVE}/judge_scratch/extcheck', os.path.expanduser('~/mnt/WDBLACK/judge_scratch/extcheck'))
NAMED_FILES = {'20260720': ('G1_RUN3', "EXTCHECK (11:23Z): the recording lacks 19,625 of Binance's trades of 20 Jul in 4 outages"),
               '20260721': ('G1_V3', "EXTCHECK (13:13Z): the recording lacks 19,063 of Binance's trades of 21 Jul in 7 outages")}


FILL_NAME = 'TRADES_FILLED_MINUTES_V1.tsv'; FILL_REG = None; FILL_REG_SHA16 = '2f4be18815275556'   # v14 (4): the fill register (None: REG/FILL_NAME)
FILL_ROOTS = ('${DATA_DRIVE}/judge_scratch/packs_l0b_fill', os.path.expanduser('~/mnt/WDBLACK/judge_scratch/packs_l0b_fill'))   # v14 (4): KF, rule 13
_BASES = {}


def fill_path():
    return FILL_REG or os.path.join(REG, FILL_NAME)


def read_fill(D):
    """v14 (4): the trades fill register (CARD_TRADES_FILL_V2 rule 14: day, coin, minute HH:MM of Binance's trade time, filled_trades,
    source), checked by its sha16 (another file stops the run): (path, sha16, {(coin, 'HH:MM')} of day D)"""
    p = fill_path(); s = sha16(p) if os.path.isfile(p) else ''
    if s != FILL_REG_SHA16:
        raise SystemExit('STOP the trades fill register %s: sha16 %s, %s expected' % (p, s or 'NO FILE', FILL_REG_SHA16))
    out = set()
    for r in csv.DictReader(open(p), delimiter='\t'):
        if r.get('day') == D:
            hh, mm = r['minute'].split(':'); out.add((r['coin'], '%02d:%02d' % (int(hh), int(mm))))
    return p, s, out


def coin_base(ctx, coin):
    """v14 (4): the trades pack folder of a coin: its roster binance_symbol less USDT (the reader's base, prod_reader_trades_v1.py line
    113: 1000PEPE for PEPE), else the coin"""
    p = ctx['roster_file'][0]
    if p not in _BASES:
        b = {}
        if os.path.isfile(p):
            for r in csv.DictReader(l for l in open(p) if not l.startswith('#')):
                sy = (r.get('binance_symbol') or '').strip()
                if r.get('coin') and sy.endswith('USDT'):
                    b[r['coin']] = sy[:-4]
        _BASES[p] = b
    return _BASES[p].get(coin, coin)


def pack_filled(ctx, P, coin):
    """v14 (4): (True, the real path) when the 'links' rows of parts/<P>.inputs.tsv whose folder holds trades_v1/<base>/<D>.npz resolve
    it (realpath) to a real file under a fill root's trades_v1/, one such row at least and every one; else (False, why)"""
    ip = os.path.join(ctx['dir'], 'parts', P + '.inputs.tsv')
    if not os.path.isfile(ip):
        return False, 'no parts/%s.inputs.tsv' % P
    links = [r.get('path') or '' for r in csv.DictReader(open(ip), delimiter='\t') if r.get('kind') == 'links']
    if not links:
        return False, 'no links row in parts/%s.inputs.tsv' % P
    tops = [os.path.join(os.path.realpath(x), 'trades_v1') + os.sep for x in FILL_ROOTS if os.path.isdir(x)]
    rel = os.path.join('trades_v1', coin_base(ctx, coin), ctx['D'] + '.npz'); got = []
    for L in links:
        q = os.path.join(L, rel)
        if not os.path.lexists(q):
            continue
        rp = os.path.realpath(q)
        if not (os.path.isfile(rp) and not os.path.islink(rp) and any(rp.startswith(t) for t in tops)):
            return False, '%s resolves to %s' % (q, rp)
        got.append(rp)
    if not got:
        return False, 'no %s in the links folders %s' % (rel, ' '.join(links)[:200])
    return True, got[0]


def named_holes(D):
    """E3: the holes found outside STREAM_HEALTH for day D: EXTCHECK's MISSING_TRADES.tsv (coin, candle HH:MM; the touched minute end
    is the candle's end) and, for 20 Jul, the 19 Jul extremes read by its prior day high and low (C11 S06 to S08)"""
    out = []; f = NAMED_FILES.get(D)
    if f:
        p = os.path.join(first_dir(EXTS), D, f[0], 'MISSING_TRADES.tsv')
        if os.path.isfile(p):
            cm = collections.defaultdict(set); fl = collections.defaultdict(set); fp, fs, fd = read_fill(D)     # v14 (4): FILLED and LEFT
            for r in csv.DictReader(open(p), delimiter='\t'):
                hh, mm = r['candle'].split(':'); k = int(hh) * 60 + int(mm) + 1
                if k < 1440:
                    cm[r['coin']].add(k)
                    if (r['coin'], '%02d:%02d' % (int(hh), int(mm))) in fd:
                        fl[r['coin']].add(k)
            out.append({'day': D, 'label': '%s (%s %s; %d coins, %d coin-minutes)' % (f[1], p, sha16(p), len(cm), sum(len(v) for v in cm.values())),
                        'stream': 'trades', 'producers': None, 'names': None, 'cm': {c: sorted(v) for c, v in cm.items()}, 'fault': True,
                        'filled': {c: sorted(v) for c, v in fl.items()}, 'fill': (fp, fs, sum(len(v) for v in fl.values()))})
    if D == '20260720':
        out.append({'day': D, 'label': "19 Jul's recording lacks trades at the day's extremes (EXTCHECK 12:27Z: ETH 15,061 trades in candles 17:01, 17:02, 18:08, 19:08; the JUDGE: ETH 6,071 at 18:09), read all day by 20 Jul's prior day high and low",
                    'stream': None, 'producers': ['C11'], 'names': ['S06', 'S07', 'S08'], 'cm': None, 'fault': False})
    return out


def summ(find, check):
    c = collections.Counter((x[1], x[2], x[7]) for x in find if x[0] == check)
    return c


def md_lines(title, find, cap=60):
    out = []; flt = [x for x in find if x[7] == 'FAULT']; nts = [x for x in find if x[7] != 'FAULT']
    out.append('- **%s**: %d FAULT, %d NOTE' % (title, len(flt), len(nts)))
    g = collections.OrderedDict()
    for x in flt:
        g.setdefault((x[1], x[2]), []).append(x)
    for (r, P), xs in list(g.items())[:cap]:
        ex = '; '.join(('%s %s: %s' % (x[3], x[4], x[5]))[:160] for x in xs[:2])
        out.append('  - FAULT %s %s (%d): %s' % (r, P, len(xs), ex))
    if len(g) > cap:
        out.append('  - ... %d groups more: every row in the register' % (len(g) - cap))
    c = collections.Counter(x[1] for x in nts)
    if c:
        out.append('  - NOTE by rule: ' + ', '.join('%s %d' % kv for kv in sorted(c.items())))
    return out


def why_of(find, check, n=4):
    c = collections.Counter(x[2] for x in find if x[0] == check and x[7] == 'FAULT')
    return ', '.join('%s %d' % kv for kv in c.most_common(n)) or '-'


def main():
    if '--selftest' in sys.argv:
        return selftest()
    args = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith('--') and sys.argv[i - 1] not in OPTS]
    F1 = args[0]; F2 = args[1] if len(args) > 1 else None
    root = opt('--root') or first_dir(ROOTS); fr = opt('--for') or first_dir(FORS); ssd = os.path.dirname(root)
    global REG, CATALOGUE, MIDNIGHT_RULES, REASONS
    code_dir = os.path.abspath(opt('--code') or HERE)
    if opt('--code'):
        REG = os.path.abspath(os.path.join(code_dir, '..', 'registers')); CATALOGUE = os.path.join(REG, 'L0B_METRIC_CATALOGUE_V2.tsv')
        MIDNIGHT_RULES = None; REASONS = None     # None: the newest registers/DAY_COMPLETE_MIDNIGHT_CARDS_V<n>.tsv and DAY_COMPLETE_REASONS_V<n>.tsv
    MIDNIGHT_RULES = opt('--midnight-cards') or MIDNIGHT_RULES; REASONS = opt('--reasons') or REASONS
    run(F1, F2, root, fr, opt('--cache') or os.path.join(ssd, 'judge_scratch', 'work_XDAY', 'cache'), opt('--reg') or REG,
        opt('--md') or os.path.join(fr, 'judge1_20260906', 'work', '_judge_scratch'), opt('--full') or os.path.join(ssd, 'judge_scratch', 'work_XDAY'),
        int(opt('--workers', '8')), opt('--cat') or CATALOGUE, opt('--label', ''), [p for p in (opt('--parts') or '').split(',') if p], code_dir, None)


def run(F1, F2, root, fr, cache, reg, mdd, full, workers, catp, label, only, code_dir, named):
    global MIDNIGHT_RULES, REASONS, BASES
    t0 = time.time()
    if MIDNIGHT_RULES is None:
        MIDNIGHT_RULES = newest('DAY_COMPLETE_MIDNIGHT_CARDS_V*.tsv')
    if REASONS is None:
        REASONS = newest('DAY_COMPLETE_REASONS_V*.tsv')
    if named is None:
        named = [e for F in [F1] + ([F2] if F2 else []) for e in named_holes(F[:8])]
    if BASES is None:
        BASES = newest('DAY_COMPLETE_BASES_V*.tsv')
    cat = read_catalogue(catp); csha = sha16(catp); me = sha16(os.path.abspath(__file__))
    if F2 and next_day(F1[:8]) != F2[:8]:
        raise SystemExit('the second folder %s is not the day after %s' % (F2, F1))
    days = []
    for F in [F1] + ([F2] if F2 else []):
        ctx, sh, res = run_day(F, root, cache, workers, code_dir, fr, cat, named) if not only else run_day_only(F, root, cache, workers, code_dir, fr, cat, only, named)
        find, v = day_verdicts(ctx, sh, res, cat, only)
        days.append((F, ctx, sh, res, find, v))
        print('DAY %s: parts %d, rows %d, scanned %d, cached %d; COVERAGE %s (%d) STAMPS %s (%d) STREAMS %s (%d)' % (
            F, len(res), sum(r['rows'] for r in res.values()), sum(r['scan'] == 'scanned' for r in res.values()),
            sum(r['scan'] == 'cache' for r in res.values()), v['COVERAGE'][0], v['COVERAGE'][1], v['STAMPS'][0], v['STAMPS'][1], v['STREAMS'][0], v['STREAMS'][1]))
        sys.stdout.flush()
    pv = {}; pfind = []; table = []
    if F2:
        (Fa, ca, sa, ra, fa, va), (Fb, cb, sb, rb, fb, vb) = days
        cards = dict(ca['cards']); cards.update(cb['cards'])
        mf, mcls = midnight(ra, rb, cards, read_rules(MIDNIGHT_RULES)); df, table = daytoday(ra, rb, cat, cards, Fa[:8], Fb[:8], read_rules(REASONS), (read_ext(Fa[:8]), read_ext(Fb[:8])), read_rules(BASES))
        pfind = mf + df
        for c in ('MIDNIGHT', 'DAY_TO_DAY'):
            nf = sum(1 for x in pfind if x[0] == c and x[7] == 'FAULT'); pv[c] = ('PASS' if not nf else 'FAIL', nf)
        for P in sorted(set(ra) & set(rb)):
            ea, eb = ra[P].get('edition', ('', '')), rb[P].get('edition', ('', ''))
            if ea != eb:
                pfind.append(('MIDNIGHT', 'M0', P, '', '', 'the editions differ between the days: %s %s on %s, %s %s on %s' % (ea[0], ea[1], Fa, eb[0], eb[1], Fb), '', 'NOTE'))
        print('PAIR %s %s: MIDNIGHT %s (%d FAULT; classes %s) DAY TO DAY %s (%d FAULT; %d series)' % (Fa, Fb, pv['MIDNIGHT'][0], pv['MIDNIGHT'][1], dict(mcls), pv['DAY_TO_DAY'][0], pv['DAY_TO_DAY'][1], len(table)))
    utc = datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'); written = []
    for F, ctx, sh, res, find, v in days:
        head = ['DAY_COMPLETE_%s_V1 (XDAY for the JUDGE, PAPER F258) written %s by %s %s; day folder %s/%s%s' % (F[:8], utc, os.path.basename(os.path.abspath(__file__)), me, root, F, ' PARTS ONLY ' + ','.join(only) if only else ''),
                'catalogue %s %s; roster %s %s (%d coins); fires %d engine CUSUM EXHAUSTION, %d positions (%s)' % (catp, csha, ctx['roster_file'][0], ctx['roster_file'][1], len(ctx['roster']), len(ctx['fires']), len(ctx['positions']), ctx['fires_info']),
                'verdicts: ' + ' '.join('%s %s (%d FAULT)' % (c, v[c][0], v[c][1]) for c in v) + ('; pair with %s: ' % (F2 if F == F1 else F1) + ' '.join('%s %s (%d FAULT)' % (c, pv[c][0], pv[c][1]) for c in pv) if pv else ''),
                'label: %s; midnight card rules %s %s; reasons %s %s; trades fill %s %s' % (label, MIDNIGHT_RULES, sha16(MIDNIGHT_RULES) if MIDNIGHT_RULES and os.path.isfile(MIDNIGHT_RULES) else '-', REASONS, sha16(REASONS) if REASONS and os.path.isfile(REASONS) else '-', fill_path(), sha16(fill_path()) if os.path.isfile(fill_path()) else '-')]
        rows = [('SUMMARY', c, '-', '', '', v[c][0], '%d FAULT' % v[c][1], v[c][0]) for c in v]
        for P, r in sorted(res.items()):
            rows.append(('PART', '-', P, '', '', 'edition %s %s; rows %d; names %d; forms %s' % (r.get('edition', ('', ''))[0], r.get('edition', ('', ''))[1], r['rows'], len(r['names']), dict(r['forms'])),
                         'gaps %d; stamp faults %d; fire rows %d with the fire id %d; %s in %.1f s' % (r['gaps'], r['stamp_faults'], r['event_rows'], r['fid_rows'], r['scan'], r['seconds']), 'PART'))
        rows += find
        written.append(write_tsv(os.path.join(reg, 'DAY_COMPLETE_%s_V1.tsv' % F[:8]), head, rows))
    if F2:
        D1, D2 = F1[:8], F2[:8]
        written.append(write_tsv(os.path.join(reg, 'DAY_COMPLETE_%s_%s_V1.tsv' % (D1, D2)),
                                 ['DAY_COMPLETE_%s_%s_V1 (XDAY for the JUDGE, PAPER F258) written %s by %s %s; folders %s %s; MIDNIGHT and DAY TO DAY' % (D1, D2, utc, os.path.basename(os.path.abspath(__file__)), me, F1, F2)],
                                 [('SUMMARY', c, '-', '', '', pv[c][0], '%d FAULT' % pv[c][1], pv[c][0]) for c in pv] + pfind))
        written.append(write_table(os.path.join(full, 'DAY_TO_DAY_%s_%s_V1.tsv.gz' % (D1, D2)), D1, D2, table))
        (Fa, ca, sa, ra, fa, va), (Fb, cb, sb, rb, fb, vb) = days
        L = ['# Are %s and %s complete? (XDAY for the JUDGE, PAPER F258; board goal 6, items 6a to 6e)' % (D1, D2), '',
             'Written %s by code/%s %s on %s/%s and %s/%s%s. %s' % (utc, os.path.basename(os.path.abspath(__file__)), me, root, F1, root, F2, ' PARTS ONLY' if only else '', label), '',
             '## Verdict', '', '| Check | %s | %s | Faults by producer |' % (D1, D2), '|---|---|---|---|']
        for c in ('COVERAGE', 'STAMPS', 'STREAMS'):
            L.append('| %s | %s %d | %s %d | %s / %s |' % (c, va[c][0], va[c][1], vb[c][0], vb[c][1], why_of(fa, c), why_of(fb, c)))
        for c in ('MIDNIGHT', 'DAY_TO_DAY'):
            L.append('| %s (the pair) | %s %d | | %s |' % (c.replace('_', ' '), pv[c][0], pv[c][1], why_of(pfind, c)))
        L += ['', 'Parts: %s %d (rows %d), %s %d (rows %d). A NOTE is listed, never a fault; a FAULT is a row of the registers below.' % (
            Fa, len(ra), sum(r['rows'] for r in ra.values()), Fb, len(rb), sum(r['rows'] for r in rb.values())), '', '## Every check, every fault (grouped; every row in the registers)']
        for F, ctx, sh, res, find, v in days:
            for c in ('COVERAGE', 'STAMPS', 'STREAMS'):
                L += md_lines('%s %s' % (F, c), [x for x in find if x[0] == c])
        for c in ('MIDNIGHT', 'DAY_TO_DAY'):
            L += md_lines('the pair %s' % c, [x for x in pfind if x[0] == c])
        L += ['', '## Files'] + ['- %s %s' % (p, sha16(p)) for p in written]
        p, fh = xopen(os.path.join(mdd, 'DAY_COMPLETE_%s_%s_V1.md' % (D1, D2)))
        with fh:
            fh.write('\n'.join(L) + '\n')
        written.append(p)
    for p in written:
        print('WROTE %s %s' % (p, sha16(p)))
    hb = opt('--board')
    if hb and F2 and not only:
        (Fa, ca, sa, ra, fa, va), (Fb, cb, sb, rb, fb, vb) = days
        lines = []; absent = {F: sorted(x[2] for x in fx if x[0] == 'COVERAGE' and x[1] == 'A1' and x[7] == 'FAULT') for F, fx in ((Fa, fa), (Fb, fb))}
        wait = '; '.join('%s lacks %d producers (%s)' % (F, len(v), ' '.join(v[:12])) for F, v in absent.items() if v)
        for c, name in (('COVERAGE', 'COVERAGE'), ('STAMPS', 'STAMPS'), ('MIDNIGHT', 'MIDNIGHT'), ('DAY_TO_DAY', 'DAY TO DAY'), ('STREAMS', 'STREAMS')):
            if c in pv:
                ok, why = pv[c][0] == 'PASS', '%d FAULT on the pair (%s)' % (pv[c][1], why_of(pfind, c))
            else:
                ok = va[c][0] == 'PASS' and vb[c][0] == 'PASS'
                why = '%s %d FAULT (%s), %s %d FAULT (%s)' % (Fa, va[c][1], why_of(fa, c), Fb, vb[c][1], why_of(fb, c))
            word = ('WAIT: ' + wait) if wait else ('PASS' if ok else 'FAIL: ' + why + '; rows in ' + ', '.join(os.path.basename(p) for p in written[:3]))
            lines.append('%s XDAY FINAL %s %s' % (datetime.datetime.utcnow().strftime('%a %b %d %H:%M:%S UTC %Y'), name, word))
        with open(hb, 'a') as fh:
            fh.write(''.join(l + '\n' for l in lines))
        print('BOARD %d lines appended to %s' % (len(lines), hb))
    print('DONE in %.1f s' % (time.time() - t0))
    return days, pfind, pv, written


def run_day_only(F, root, cache, workers, code_dir, fr, cat, only, named):
    sh = None
    ctx = context(F, root, code_dir, fr, cat); ctx['reasons'] = read_rules(REASONS)
    ctx['man'] = {P: m for P, m in ctx['man'].items() if P in only}
    ctx['holes'] = []
    shp = os.path.join(ctx['dir'], 'STREAM_HEALTH.tsv.gz')
    if os.path.exists(shp):
        sh = stream_states(shp, ctx['D'], ctx['roster']); ctx['holes'] = sh['holes']
    ctx['named'] = [n for n in named if n['day'] == F[:8]]
    os.makedirs(os.path.join(cache, F), exist_ok=True)
    cpath, fh = xopen(os.path.join(cache, F, 'ctx_%s.pkl' % datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%S')), 'xb')
    with fh:
        pickle.dump((ctx, cat), fh, protocol=4)
    res = {}
    for P in sorted(ctx['man']):
        r = work((F, P, cpath, cache)); res[r['P']] = r
    return ctx, sh, res


# ---------------------------------------------------------------- the self-test: two planted pairs of days, one broken, one clean
def _plant_part(root, F, P, edition, rows, bad_text=False, banner_sha=None):
    d = os.path.join(root, F); os.makedirs(os.path.join(d, 'parts'), exist_ok=True)
    rows = sorted(rows, key=lambda t: (t[0], t[1], int(t[2])))
    es = banner_sha or sha16(edition)
    lines = ['# era TARDIS; l0b builder selftest; producer %s %s %s; day %s' % (P, os.path.basename(edition), es, F[:8]), '\t'.join(h.decode() for h in HEADER)]
    lines += ['\t'.join(str(x) for x in t) for t in rows]
    text = ''.join(l + '\n' for l in lines).encode(); path = os.path.join(d, P + '.tsv.gz')
    with open(path, 'xb') as fh:
        with gzip.GzipFile(filename='', mode='wb', fileobj=fh, mtime=0) as gz:
            gz.write(text)
    names = sorted(set(t[0] for t in rows)); coins = sorted(set(t[1] for t in rows))
    man = {'producer': P, 'edition': os.path.basename(edition), 'edition_sha16': es, 'rows': str(len(rows)), 'names': str(len(names)),
           'coins': str(len(coins)), 'file': path, 'file_sha16': sha16(path), 'text_sha16': '0' * 16 if bad_text else sha16_bytes(text),
           'seconds': '', 't5_hash': '', 't5_recorded': '', 'verdict': 'NO_T5', 'written_utc': '', 'name_list': ';'.join(names)}
    cols = list(man)
    with open(os.path.join(d, 'parts', P + '.manifest.tsv'), 'x') as fh:
        fh.write('\t'.join(cols) + '\n' + '\t'.join(man[c] for c in cols) + '\n')


def _plant_day(W, F, i, broken, fires):
    root = os.path.join(W, 'l0b'); code = os.path.join(W, 'code'); D = F[:8]; d0 = d0_us(D); coins = ['AAA', 'BBB', 'CCC', 'DDD', 'EEE', 'FFF']
    X1 = []; second = i % 2 == 1
    for k in range(1440):
        a = d0 + k * MIN_US; kn = a - 1000; g = i * 1440 + k
        for j, c in enumerate(coins):
            v1 = repr(100.0 + j + 0.01 * g)
            X1 += [('S01', c, a, v1, kn, 0, '', ''), ('S01.strict_off', c, a, v1, kn, 0, '', ''), ('S03', c, a, '0' if broken else str(g % 7), kn, 0, '', ''),
                   ('S04', c, a, 'CALM', kn, 0, '', ''), ('S08', c, a, '7.0' if second else '5.0', kn, 0, '', '')]
            X1.append(('S07', c, a, repr((30.0 if (second and broken) else 1.0) + 0.001 * g), kn, 0, '', ''))
            X1.append(('S11', c, a + (30000000 if (broken and not second and c == 'AAA' and 100 <= k < 110) else 0), repr(4.0 + 0.001 * g), kn, 0, '', ''))
            X1.append(('S12', c, a, '4.0', kn, 0, '', ''))
            X1.append(('S14', c, a, repr((300.0 if (second and broken and c == 'FFF') else 2.0) + 0.001 * g), kn, 0, '', ''))
            X1.append(('S16', c, a, repr((50.0 if (second and broken and c == 'FFF' and k == 700) else 0.0) + 0.001 * (k % 3)), kn, 0, '', ''))
            X1.append(('S17', c, a, repr((90.0 if (second and broken and c == 'FFF' and k == 700) else 0.0) + 0.002 * (k % 3)), kn, 0, '', ''))
            X1.append(('S15', c, a, repr(((k % 2) * 2 - 1) * 1.0 + (0.02 if (second and broken and c == 'FFF') else 0.001)), kn, 0, '', ''))
            X1.append(('S09', c, a, repr((300.0 if (second and broken and c == 'FFF') else 2.0) + 0.001 * g), kn, 0, '', ''))
            if not broken:
                X1.append(('S06', c, a, repr(5.0 + 0.001 * g), kn, 0, '', ''))
            if c == 'AAA':
                X1.append(('S10', c, a, '', kn, 0, 'NO_FILE', ''))
            elif c == 'BBB' and broken:
                X1.append(('S10', c, a, '', kn, 0, 'WEIRD', ''))
            else:
                X1.append(('S10', c, a, repr(3.0 + 0.001 * g), kn, 0, '', ''))
        X1.append(('S13', 'MARKET', a, repr(float(k) if second else 5.0 + k), kn, 0, '', ''))
        X1.append(('S02', 'MARKET', a, repr(float(k) if (second and broken) else 10.0 + k + (1440.0 * i if not broken else 0.0)), kn, 0, '', ''))
    if broken and not second:
        a = lambda k: d0 + k * MIN_US
        X1 = [t for t in X1 if not (t[0] == 'S01' and t[1] == 'AAA' and t[2] == a(600))]
        X1 = [(n, c, x, v, (x + 5 if (n, c, x) == ('S01', 'BBB', a(601)) else kn), ('2' if (n, c, x) == ('S01', 'CCC', a(602)) else s),
               ('NO_FILE' if (n, c, x) == ('S01', 'DDD', a(603)) else r), fl) for n, c, x, v, kn, s, r, fl in X1]
        X1.append(('S01', 'EEE', a(700), '1.0', a(700) - 1000, 0, '', ''))
    if not broken and not second:            # v14 (4): a LEFT coin-minute with every value marked (DDD, the candle 13:19, minute end 13:20)
        X1 = [(n, c, x, v, kn, s, r, 'PLANTED_MARK' if (c == 'DDD' and x == d0 + 800 * MIN_US) else fl) for n, c, x, v, kn, s, r, fl in X1]
    _plant_part(root, F, 'X1', os.path.join(code, 'prod_X1_v1.py'), X1, bad_text=broken and second)
    if not (broken and second):
        _plant_part(root, F, 'X2', os.path.join(code, 'prod_X2_v1.py'), [('S01', 'MARKET', d0 + k * MIN_US, repr(1.0 + 0.01 * (i * 1440 + k)), d0 + k * MIN_US, 0, '', '') for k in range(1440)],
                    banner_sha='deadbeefdeadbeef' if broken else None)
    XE = []
    for c, t, fid in fires:
        if broken and not second and c == 'CCC':
            continue
        XE.append(('S01', c, t, repr(1.0 + coins.index(c)), t, 0, '', 'fid=%s' % ('ZZZ_1' if (broken and not second and c == 'BBB') else fid)))
    for c, t, fid in fires:
        XE.append(('S02.positions_off', c, t, repr(2.0 + coins.index(c)), t, 0, '', '' if (broken and not second and c == 'CCC') else 'fid=%s' % fid))
    for c, t, pid in [(c, t, '%s|%d|SHORT' % (c, t // 10 ** 6)) for c, t, fid in fires[:2]]:
        XE.append(('S01.positions_off', c, t, repr(1.0 + coins.index(c)), t, 0, '', 'pid=%s' % pid if (c == 'AAA' or not broken) else ''))
    if broken and not second:                # v12 (1): XE is not TRUTH_PATH: its S01 at e with STEP:ENTRY, its S02 laid out as path points
        XE = [(n, c, x, v, k, s, r, 'FIRE:%s,STEP:ENTRY,%s' % (fl[4:], fl) if (n, c) == ('S01', 'AAA') else fl) for n, c, x, v, k, s, r, fl in XE]
        XE += [('S02', c, t + 60 * 10 ** 6, '0.05', t + 3600 * 10 ** 6, 0, '', 'FIRE:%s,STEP:M1,fid=%s' % (fid, fid)) for c, t, fid in fires]
    _plant_part(root, F, 'XE', os.path.join(code, 'prod_XE_v1.py'), XE)
    SH = []
    for k in range(1440):
        a = d0 + k * MIN_US
        if broken and second and k == 905:
            SH.append(('S01', 'trades', a, '', a, 0, 'NO_FILE', ''))
        else:
            SH.append(('S01', 'trades', a, 'DOWN' if (broken and not second and k == 900) else 'ALIVE', a, 0, '', ''))
        if not (broken and second and k == 10):
            SH.append(('S01', 'liquidations', a, 'ALIVE', a, 0, '', ''))
        if broken and not second:
            SH.append(('S01', 'gdelt', a, '', a, 0, 'NO_FILE', ''))
    if broken and not second:
        SH += [('S09', 'trades', d0 + k * MIN_US + 1500000, '1', d0 + k * MIN_US, 0, '', '') for k in (5, 6, 7)]
    _plant_part(root, F, 'STREAM_HEALTH', os.path.join(code, 'prod_STREAM_HEALTH_v1.py'), SH)
    TM = []
    for k in range(1440):
        a = d0 + k * MIN_US + (4 * 3600 * 10 ** 6 + 500000 if 200 <= k < 220 else 0)
        TM.append(('S01', 'MARKET', a, repr(1.0 + 0.01 * (i * 1440 + k)), a, 0, '', ''))
    _plant_part(root, F, 'TRUTH_MINUTE', os.path.join(code, 'prod_TRUTH_MINUTE_v1.py'), TM)
    ST = []                                  # v11 (a), (b): a shape, its minute rows (no fid) and its fire rows (fid=) under one name
    for k in range(1440):
        a = d0 + k * MIN_US; g = i * 1440 + k
        for j, c in enumerate(coins):
            if not (broken and not second and c == 'BBB' and k == 300):
                ST.append(('A1.S01.S01', c, a, repr(0.5 + j + 0.0001 * g), a, 0, '', ''))
            ST.append(('X1.S09.S01', c, a, repr(0.25 * ((300.0 if (second and broken and c == 'FFF') else 2.0) + 0.001 * g)), a, 0, '', ''))     # v16 (6): a shape of X1 S09
            if broken and second and c != 'CCC':     # v17 (7): a coin input that holds no row of the roster coin CCC (nor of GGG, off the roster)
                ST.append(('A1.S03.S01', c, a, repr(0.5 + j + 0.0001 * g), a, 0, '', ''))
        ST.append(('A1.S12.S01', 'MARKET', a, repr(0.25 + 0.0001 * g), a, 0, '', ''))
    for c, t, fid in fires:
        ST.append(('A1.S01.S01', c, t, repr(0.75 + coins.index(c)), t, 0, '', '' if (broken and not second and c == 'AAA') else 'fid=%s' % fid))
        ST.append(('X1.S09.S01', c, t, repr(0.6 + coins.index(c)), t, 0, '', 'fid=%s' % fid))     # v16 (6): its fire rows
        if broken and second and c != 'CCC':     # v17 (7): its fire rows, none for CCC
            ST.append(('A1.S03.S01', c, t, repr(0.75 + coins.index(c)), t, 0, '', 'fid=%s' % fid))
        if not (broken and not second and c == 'CCC'):
            ST.append(('A1.S12.S01', c, t, repr(0.5 + coins.index(c)), t, 0, '', 'fid=%s' % ('ZZZ_9' if (broken and not second and c == 'BBB') else fid)))
        if broken and not second:
            ST.append(('A1.S02.S01', c, t, repr(1.0 + coins.index(c)), t, 0, '', 'fid=%s' % fid))
    _plant_part(root, F, 'SHAPE_TURN', os.path.join(code, 'prod_SHAPE_TURN_v1.py'), ST)
    TP = []                                  # v12: TRUTH_PATH, one row per path point (ruling 16): S01 the entry at e, S02 (W 3,600 s), S03 (W 14,400 s)
    for c, t, fid in fires:
        fl = lambda s, fid=fid: 'FIRE:%s,STEP:%s,fid=%s' % (fid, s, fid)
        TP.append(('S01', c, t, repr(1.5 + coins.index(c)), t, 0, '', fl('ENTRY')))
        for name, w in (('S02', 3600), ('S03', 14400)):
            kw = t + w * 10 ** 6
            TP += [(name, c, t, '-0.09', kw, 0, '', fl(s)) for s in ('M0', 'H0', 'L0')]          # (2): M0, H0 and L0 at e: no B5 fault
            TP += [(name, c, t + 20 * 10 ** 6, '0.11', kw, 0, '', fl('H1')), (name, c, t + 60 * 10 ** 6, '0.05', kw, 0, '', fl('M1')),
                   (name, c, t + 90 * 10 ** 6, '-0.2', kw, 0, '', fl('L1')), (name, c, kw - 1, '0.3', kw, 0, '', fl('H2')),
                   (name, c, kw, '0.25', kw, 0, '', fl('M%d' % (w // 60)))]   # (1): 7 points known at e + W (the last 1 us before it); the close at e + W
        if broken and not second and c == 'AAA':
            TP += [('S02', c, t + 120 * 10 ** 6, '0.07', t + 3601 * 10 ** 6, 0, '', fl('H3')),     # (1): known at e + W + 1 s: FAULT
                   ('S02', c, t - 1, '-0.09', t + 3600 * 10 ** 6, 0, '', fl('L2')),                # (1): 1 us before e: FAULT
                   ('S02', c, t + 60 * 10 ** 6, '0.05', t + 3600 * 10 ** 6, 0, '', fl('M1'))]    # (2): M1 twice at one key: a B5 FAULT
    _plant_part(root, F, 'TRUTH_PATH', os.path.join(code, 'prod_TRUTH_PATH_v1.py'), TP)
    WO = [('MKT-W', 'MARKET', d0 + k * MIN_US, repr(1.0 + 0.01 * (i * 1440 + k)), d0 + k * MIN_US, 0, '', '') for k in range(1440)]   # v13: a market family
    WO += [('FIRE-W', c, t, repr(2.0 + coins.index(c)), t, 0, '', '' if (broken and not second and c == 'BBB') else 'fid=%s' % fid) for c, t, fid in fires]  # a fire family
    _plant_part(root, F, 'WORDS', os.path.join(code, 'prod_WORDS_v1.py'), WO)
    FI = []                                  # v11 (c): FIFTHS, one row per name and row owner at D 00:00 (DAY); none on the broken pair's day 2
    for c in coins + ['MARKET']:
        FI += [('X1.S01|q1', c, d0, repr(1.5 + 0.01 * i), d0, 0, '', ''), ('X1.S01|n', c, d0, str(1400 + i), d0, 0, '', '')]
        if broken and not second:
            FI += [('X1.S02|q1', c, d0, '2.5', d0, 0, '', ''), ('X1.S02|q1', c, d0 + 720 * MIN_US, '2.5', d0, 0, '', '')]
    if not (broken and second):
        _plant_part(root, F, 'FIFTHS', os.path.join(code, 'prod_FIFTHS_v1.py'), FI)


def _plant_world(W):
    for sub in ('l0b', 'code', 'registers', 'out', 'cache', os.path.join('for', 'knowledge', 'roster')):
        os.makedirs(os.path.join(W, sub))
    R = os.path.join(W, 'registers'); C = os.path.join(W, 'code')
    with open(os.path.join(R, 'CAT.tsv'), 'x') as fh:
        fh.write('# planted catalogue\nproducer\tname\tkind\tscope\n')
        for n, k, s in (('S01', 'number', 'coin'), ('S01.strict_off', 'number', 'coin'), ('S02', 'number', 'market'), ('S03', 'count', 'coin'),
                        ('S04', 'word', 'coin'), ('S05', 'number', 'coin'), ('S06', 'number', 'coin'), ('S07', 'number', 'coin'), ('S08', 'number', 'coin'),
                        ('S09', 'number', 'coin'), ('S10', 'number', 'coin'), ('S11', 'number', 'coin'), ('S12', 'number', 'coin'), ('S13', 'number', 'market'), ('S14', 'number', 'coin'), ('S15', 'number', 'coin'), ('S16', 'number', 'coin'), ('S17', 'number', 'coin')):
            fh.write('X1\t%s\t%s\t%s\n' % (n, k, s))
        fh.write('X2\tS01\tnumber\tmarket\n')
    with open(os.path.join(R, 'DAY_COMPLETE_MIDNIGHT_CARDS_V1.tsv'), 'x') as fh:
        fh.write('# planted\nproducer\tsettings\tclasses\tcard\tline\tquote\twhy\nX1\tS13\tRESTART,JUMP\tCARD_X1_V1.md\t2\tthe count of D\tplanted: starts again at 00:00\n')
    with open(os.path.join(R, 'DAY_COMPLETE_REASONS_V1.tsv'), 'x') as fh:
        fh.write('# planted\nproducer\tsettings\tclasses\tcard\tline\tquote\twhy\nX1\tS12\tCONSTANT_ALL_DAY\tCARD_X1_V1.md\t2\ta fixed level\tplanted: constant by its card\nFIFTHS\t*\tMISSING_SETTING\tCARD_FIFTHS_V1.md\t2\tthe 5 classes of a name\tplanted (v11 (c)): its settings are classes, never names\n')
    for P, sets, reader in (('X1', 'S01 S02 S03 S04 S06 S07 S08 S09 S10 S11 S12 S13 S14 S15 S16 S17', 'trades'), ('X2', 'S01', 'trades'), ('XE', 'S01', 'fire_list'), ('STREAM_HEALTH', 'S01', ''), ('TRUTH_MINUTE', 'S01', ''),
                              ('SHAPE_TURN', 'S01', ''), ('FIFTHS', 'F01 F02 F03 F04 F05', ''),
                              ('TRUTH_PATH', 'S01 S02 S03', ''), ('WORDS', 'MKT-W FIRE-W', '')):     # v11: a shape and FIFTHS; v12: TRUTH_PATH; v13: WORDS
        with open(os.path.join(R, 'SETTINGS_%s_V1.tsv' % P), 'x') as fh:
            fh.write('setting\tscope\tstreams\n' + ''.join('%s\t%s\t%s\n' % (s, 'stream' if P == 'STREAM_HEALTH' else 'coin', 'trades;liquidations' if P == 'STREAM_HEALTH' else '') for s in sets.split()))
        with open(os.path.join(R, 'CARD_%s_V1.md' % P), 'x') as fh:
            fh.write('# planted card of %s\n- Empty reasons: NO_FILE, NO_ROSTER.\n- Flags: none.\n' % P)
        with open(os.path.join(C, 'prod_%s_v1.py' % P), 'x') as fh:
            fh.write("SETTINGS = 'SETTINGS_%s_V1.tsv'\n%s%s" % (P, 'import prod_reader_%s_v1\n' % reader if reader else '',
                     {'X1': 'import prod_reader_news_v1 as RN\nRN.NewsReader(calendar=2).calendar()\n', 'X2': 'import prod_reader_news_v1 as RN\nRN.NewsReader().gdelt(day)\n'}.get(P, '')))
    return R, C


def _plant_fill(W, Ds, Fs):
    """v14 (4): EXTCHECK's planted holes, the planted fill register, the planted packs (K, the fill root) and X1's inputs and links.
    Broken day 1: AAA 08:19 FILLED, X1's pack a link of the fill root into K (not proven: a hole, the FAULT of v13). Broken day 2: CCC
    08:19 LEFT, X1's pack a real file of the fill root (a hole all the same: FAULT). Clean day 1: AAA and EEE 08:19 FILLED, X1's packs
    real files of the fill root (EEE's in 1000EEE, the roster's binance_symbol): closed, a NOTE FILLED; DDD 13:19 LEFT, every value
    marked: a NOTE. Returns (the register, the fill roots, NAMED_FILES)"""
    K = os.path.join(W, 'packs_k'); KF = os.path.join(W, 'packs_fill'); reg = os.path.join(W, 'registers', 'TRADES_FILLED_MINUTES_V1.tsv')
    plan = {Ds[0]: ('planted missing trades (broken day 1)', [('AAA', '08:19', True, False)]),
            Ds[1]: ('planted LEFT missing trades (broken day 2)', [('CCC', '08:19', False, True)]),
            Ds[2]: ('planted clean missing trades (clean day 1)', [('AAA', '08:19', True, True), ('EEE', '08:19', True, True), ('DDD', '13:19', False, True)])}
    base = {'EEE': '1000EEE'}; named = {}; rows = []
    for D, (label, cms) in sorted(plan.items()):
        named[D] = ('G1_PLANT', label); d = os.path.join(W, 'extcheck', D, 'G1_PLANT'); os.makedirs(d)
        with open(os.path.join(d, 'MISSING_TRADES.tsv'), 'x') as fh:
            fh.write('coin\tid\ttime_ms\tcandle\tprice\tqty\ttaker_side\n' + ''.join('%s\t%d\t0\t%s\t1.0\t1.0\tbuy\n' % (c, j + 1, hh) for j, (c, hh, fi, pk) in enumerate(cms)))
        rows += [(D, c, hh) for c, hh, fi, pk in cms if fi]
        L = os.path.join(W, 'links', '%s_X1' % D)
        for c, hh, fi, pk in cms:
            b = base.get(c, c)
            for sub in (os.path.join(K, 'trades_v1', b), os.path.join(KF, 'trades_v1', b), os.path.join(L, 'trades_v1', b)):
                os.makedirs(sub, exist_ok=True)
            with open(os.path.join(K, 'trades_v1', b, D + '.npz'), 'xb') as fh:
                fh.write(b'planted recording pack')
            if pk:
                with open(os.path.join(KF, 'trades_v1', b, D + '.npz'), 'xb') as fh:
                    fh.write(b'planted filled pack')
            else:
                os.symlink(os.path.join(K, 'trades_v1', b, D + '.npz'), os.path.join(KF, 'trades_v1', b, D + '.npz'))
            os.symlink(os.path.join(KF, 'trades_v1', b, D + '.npz'), os.path.join(L, 'trades_v1', b, D + '.npz'))
        with open(os.path.join(W, 'l0b', Fs[Ds.index(D)], 'parts', 'X1.inputs.tsv'), 'x') as fh:     # v15 (5): the day's folder
            fh.write('kind\tname\tpath\tsize\tmtime_utc\tsha16\tnote\nlinks\t%s_X1\t%s\t\t\t\tplanted\n' % (D, L))
    with open(reg, 'x') as fh:
        fh.write('day\tcoin\tminute\tfilled_trades\tsource\n' + ''.join('%s\t%s\t%s\t1\tplanted.zip@0000000000000000\n' % t for t in sorted(rows)))
    return reg, (KF,), named


EXPECT = [('D1', 'COVERAGE', 'A2', 'X1', 'S06', '', 'FAULT', 'MISSING'), ('D1', 'COVERAGE', 'A2', 'X1', 'S05', '', 'NOTE', 'DROPPED'),
          ('D1', 'COVERAGE', 'A3', 'X1', 'S01', 'AAA', 'FAULT', '1 minutes without a row'), ('D1', 'COVERAGE', 'A5', 'XE', 'S01', 'CCC', 'FAULT', 'rows 0'),
          ('D1', 'STAMPS', 'B1', 'X1', '', '', 'FAULT', 'B1_known_after_as_of'), ('D1', 'STAMPS', 'B2', 'X1', '', '', 'FAULT', 'B2_stale_not_0_1'),
          ('D1', 'STAMPS', 'B3', 'X1', '', '', 'FAULT', 'B3_value_reason_disagree'), ('D1', 'STAMPS', 'B5', 'X1', '', '', 'FAULT', 'B5_key_twice'),
          ('D1', 'STAMPS', 'B6', 'XE', 'S01', '', 'FAULT', 'not in the day'), ('D1', 'STAMPS', 'B4', 'X2', '', '', 'FAULT', 'edition file sha16'),
          ('D1', 'STREAMS', 'E2', 'X1', 'S01', None, 'FAULT', 'trades hole'), ('D1', 'COVERAGE', 'F', 'STREAM_HEALTH', 'S09', '', 'FAULT', 'rows laid out as EVENT'), ('D2', 'COVERAGE', 'A1', 'X2', '', '', 'FAULT', 'absent'),
          ('D2', 'STAMPS', 'B4', 'X1', '', '', 'FAULT', 'text_sha16'), ('D2', 'STREAMS', 'E1', 'STREAM_HEALTH', 'S01', 'liquidations', 'FAULT', 'without a state'),
          ('D2', 'COVERAGE', 'A3', 'STREAM_HEALTH', 'S01', 'liquidations', 'FAULT', 'minutes without a row'),
          ('PAIR', 'MIDNIGHT', 'M3', 'X1', 'S02', 'MARKET', 'FAULT', 'RESTART'), ('PAIR', 'MIDNIGHT', 'M4', 'X1', 'S07', '', 'FAULT', 'JUMP on 6 of 6'),
          ('PAIR', 'DAY_TO_DAY', 'D', 'X1', 'S03', 'AAA', 'FAULT', 'CONSTANT_ALL_DAY'), ('PAIR', 'DAY_TO_DAY', 'R3', 'X1', 'S04', 'AAA', 'NOTE', 'CONSTANT_ALL_DAY'),
          ('PAIR', 'DAY_TO_DAY', 'R5', 'X1', 'S07', 'AAA', 'NOTE', 'MOVE_MEDIAN_UP'), ('PAIR', 'DAY_TO_DAY', 'R4', 'X1', 'S08', 'AAA', 'NOTE', 'CONSTANT_ALL_DAY'),
          ('PAIR', 'DAY_TO_DAY', 'D', 'X1', 'S09', 'FFF', 'FAULT', 'MOVE_MEDIAN_UP'), ('PAIR', 'DAY_TO_DAY', 'R1', 'X1', 'S10', 'AAA', 'NOTE', 'EMPTY_ALL_DAY'),
          ('PAIR', 'DAY_TO_DAY', 'D', 'X1', 'S10', 'BBB', 'FAULT', 'EMPTY_ALL_DAY'),
          ('D1', 'COVERAGE', 'F', 'X1', 'S11', '', 'FAULT', 'rows laid out as MINUTE_SHIFTED'),
          ('D1', 'COVERAGE', 'A3', 'TRUTH_MINUTE', 'S01', '', 'NOTE', 'as_of after the minute end on 20 rows'),
          ('PAIR', 'DAY_TO_DAY', 'RR', 'X1', 'S12', 'AAA', 'NOTE', 'CONSTANT_ALL_DAY'), ('PAIR', 'MIDNIGHT', 'M3', 'X1', 'S13', 'MARKET', 'NOTE', 'BY_CARD'),
          ('D1', 'STREAMS', 'E3', 'X1', '', None, 'FAULT', 'planted missing trades'), ('D2', 'STREAMS', 'E2', 'X1', 'S01', None, 'FAULT', 'trades hole'),
          ('D1', 'STREAMS', 'E2', 'X2', 'S01', None, 'FAULT', 'gdelt hole'), ('PAIR', 'DAY_TO_DAY', 'R9', 'X1', 'S14', 'FFF', 'NOTE', 'MOVE_MEDIAN_UP'),
          ('PAIR', 'DAY_TO_DAY', 'R7_off', 'X1', 'S15', 'FFF', 'NOTE', 'switched off'), ('D1', 'STAMPS', 'B6', 'XE', 'S01.positions_off', '', 'NOTE', 'the position id (pid=) on 1 of 2'), ('D1', 'STAMPS', 'B6', 'XE', 'S02.positions_off', '', 'FAULT', 'the fire id on 2 of 3 rows'), ('PAIR', 'DAY_TO_DAY', 'D', 'X1', 'S15', 'FFF', 'FAULT', 'MOVE_MEDIAN_UP'),
          ('PAIR', 'DAY_TO_DAY', 'R10', 'X1', 'S16', 'FFF', 'NOTE', 'MOVE_RANGE_UP'), ('PAIR', 'DAY_TO_DAY', 'R10', 'SHAPE_TURN', 'X1.S09.S01', 'FFF', 'NOTE', 'MOVE_MEDIAN_UP'), ('PAIR', 'DAY_TO_DAY', 'D', 'X1', 'S17', 'FFF', 'FAULT', 'MOVE_RANGE_UP'),
          ('D1', 'COVERAGE', 'A3', 'SHAPE_TURN', 'A1.S01.S01', 'BBB', 'FAULT', '1 minutes without a row'),
          ('D1', 'COVERAGE', 'A5', 'SHAPE_TURN', 'A1.S12.S01', 'CCC', 'FAULT', 'fire rows 0, fires of the coin 1'),
          ('D1', 'COVERAGE', 'A3', 'SHAPE_TURN', 'A1.S02.S01', '', 'FAULT', 'no row at the minute ends on any coin'),
          ('D1', 'STAMPS', 'B6', 'SHAPE_TURN', 'A1.S01.S01', '', 'FAULT', 'the fire id on 2 of 3 fire rows'),
          ('D1', 'STAMPS', 'B6', 'SHAPE_TURN', 'A1.S12.S01', '', 'FAULT', 'fire ids not in the day'),
          ('D2', 'COVERAGE', 'A1', 'FIFTHS', '', '', 'FAULT', 'absent'),
          ('D1', 'COVERAGE', 'F', 'FIFTHS', 'X1.S02|q1', '', 'FAULT', 'rows laid out as MINUTE; the card gives DAY'),
          ('D1', 'COVERAGE', 'A2', 'FIFTHS', 'F01', '', 'NOTE', 'BY_CARD'),     # v11: (a) the first three, (b) the next two, (c) the last three
          ('D1', 'STAMPS', 'B1', 'TRUTH_PATH', '', '', 'NOTE', 'HINDSIGHT_POINT: 43 rows'), ('D2', 'STAMPS', 'B1', 'TRUTH_PATH', '', '', 'NOTE', 'HINDSIGHT_POINT: 42 rows'),
          ('D1', 'STAMPS', 'B1', 'TRUTH_PATH', '', '', 'FAULT', 'B1_known_after_as_of: 2 rows'),
          ('D1', 'STAMPS', 'B1', 'XE', '', '', 'FAULT', 'B1_known_after_as_of: 3 rows'),
          ('D1', 'STAMPS', 'B5', 'TRUTH_PATH', '', '', 'FAULT', 'B5_key_twice: 1 rows'),     # v12: (1) the first four, (2) the last one and CONTROL v12
          ('D1', 'STAMPS', 'B6', 'WORDS', 'FIRE-W', '', 'FAULT', 'the fire id on 2 of 3 rows'),     # v13 (3): a WORDS fire family read as fire rows; and CONTROL v13
          ('D1', 'STREAMS', 'E3', 'X1', '', None, 'NOTE', 'on this part 1 FILLED, 0 closed on 0 coins'),     # v14 (4): AAA 08:19 FILLED, X1's pack a link into K
          ('D2', 'STREAMS', 'E3', 'X1', '', None, 'FAULT', 'planted LEFT missing trades'),     # v14 (4): CCC 08:19 LEFT, X1's pack filled; and CONTROL v14
          ('D2', 'COVERAGE', 'A5', 'SHAPE_TURN', 'A1.S01.S01', 'GGG', 'NOTE', "fires of the coin 1: the coin is off the day's roster"),     # v17 (7): GGG off the roster, no row of it in the coin input
          ('D2', 'COVERAGE', 'A5', 'SHAPE_TURN', 'A1.S03.S01', 'GGG', 'NOTE', "fires of the coin 1: the coin is off the day's roster"),
          ('D2', 'COVERAGE', 'A5', 'SHAPE_TURN', 'A1.S03.S01', 'CCC', 'FAULT', 'fire rows 0, fires of the coin 1'),     # v17 (7): a roster coin stays a FAULT
          ('D2', 'COVERAGE', 'A5', 'SHAPE_TURN', 'A1.S03.S01', '', 'FAULT', '1 fires without a row'),     # v17 (7): CCC's fire only, GGG's not asked
          ('D2', 'COVERAGE', 'A5', 'SHAPE_TURN', 'A1.S12.S01', 'GGG', 'FAULT', 'fire rows 0, fires of the coin 1')]     # v17 (7): a market input stays a FAULT; and CONTROL v17


def selftest():
    global REG, ABOVE, read_fires, MIDNIGHT_RULES, REASONS
    base = opt('--work') or os.path.join(os.path.dirname(first_dir(ROOTS)), 'judge_scratch', 'work_XDAY', 'selftest')
    W = os.path.join(base, 'st_' + datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%S')); os.makedirs(W)
    R, C = _plant_world(W); d = datetime.date(2099, 1, 1)
    while d.weekday():
        d += datetime.timedelta(days=1)
    Ds = [(d + datetime.timedelta(days=x)).strftime('%Y%m%d') for x in (0, 1, 7, 8)]; fr = os.path.join(W, 'for'); E = {}
    for mon in (Ds[0], Ds[2]):
        with open(os.path.join(fr, 'knowledge', 'roster', 'ROSTER_%s.csv' % mon), 'x') as fh:
            fh.write('# planted\nrank,coin,binance_symbol\n' + ''.join('%d,%s,%sUSDT\n' % (i + 1, c, '1000' + c if c == 'EEE' else c) for i, c in enumerate(['AAA', 'BBB', 'CCC', 'DDD', 'EEE', 'FFF'])))     # v14 (4): EEE's symbol 1000EEEUSDT
    for F in Ds[:2]:
        with open(os.path.join(R, 'EXTERNAL_CHECK_%s_SUMMARY_V1.tsv' % F), 'x') as fh:
            fh.write('# planted\nproducer\tgroup\tsetting\trows_checked\tequal\tboundary\texplained\tdifferent\tno_outside\tcheck_used\tfingerprint_review\nX1\t1\tS14\t8640\t8640\t0\t0\t0\t0\tplanted\t\n')
    for F in Ds:
        d0 = d0_us(F); E[F] = [(c, d0 + s, '%s_%d' % (c, (d0 + s) // 10 ** 6)) for c, s in (('AAA', 3600500000), ('BBB', 7200250000), ('CCC', 10800750000))]
    tg = d0_us(Ds[1]) + 14400250000; E[Ds[1]].append(('GGG', tg, 'GGG_%d' % (tg // 10 ** 6)))     # v17 (7): a fire on GGG, off the roster, on the broken pair's day 2
    Fs = [Ds[0], Ds[1] + '_r2', Ds[2] + '_r2', Ds[3]]     # v15 (5): two folders named <day>_r2 (the JUDGE 00:05:14Z)
    for i, F in enumerate(Fs):
        _plant_day(W, F, i, i < 2, [x for x in E[F[:8]] if x[0] != 'GGG'])     # v17 (7): no producer writes a row of GGG
    global EXTS, NAMED_FILES, FILL_REG, FILL_REG_SHA16, FILL_ROOTS     # v14 (4): the planted holes, fill register, packs and links
    FILL_REG, FILL_ROOTS, NAMED_FILES = _plant_fill(W, Ds, Fs); FILL_REG_SHA16 = sha16(FILL_REG); EXTS = (os.path.join(W, 'extcheck'),)
    REG = R; ABOVE = ['XE', 'STREAM_HEALTH', 'TRUTH_MINUTE'] + [p for p in ABOVE if p in ('SHAPE_TURN', 'FIFTHS', 'TRUTH_PATH', 'WORDS')]     # v11: from the real list; v12: TRUTH_PATH; v13: WORDS
    MIDNIGHT_RULES = os.path.join(R, 'DAY_COMPLETE_MIDNIGHT_CARDS_V1.tsv'); REASONS = os.path.join(R, 'DAY_COMPLETE_REASONS_V1.tsv')
    global BASES
    BASES = os.path.join(R, 'DAY_COMPLETE_BASES_V1.tsv')
    with open(BASES, 'x') as fh:
        fh.write('# planted\nproducer\tsettings\tbase_producer\tbase_settings\twhy\nX1\tS16\tX1\tS17\tplanted: S16 is a part of S17\nSHAPE_TURN\t*\t<P>\t<S>\tplanted (v16 (6)): a shape is computed from its input series <P>.<S>\n')
    read_fires = lambda D_, code_dir: (E.get(D_, []), [(c, t, '%s|%d|SHORT' % (c, t // 10 ** 6)) for c, t, x in E.get(D_, [])[:2]], {'engine': 'planted', 'positions': 'planted'})
    out = os.path.join(W, 'out'); res = {}
    for tag, (F1, F2) in (('broken', (Fs[0], Fs[1])), ('clean', (Fs[2], Fs[3]))):
        named = None     # v15 (5): run() takes the holes by each folder's day, named_holes(F[:8]), as a real run does
        res[tag] = run(F1, F2, os.path.join(W, 'l0b'), fr, os.path.join(W, 'cache'), out, out, out, 1, os.path.join(R, 'CAT.tsv'), 'selftest ' + tag, [], C, named)
    days, pfind, pv, written = res['broken']; where = {'D1': days[0][4], 'D2': days[1][4], 'PAIR': pfind}; bad = 0
    for w, check, rule, P, name, coin, verdict, txt in EXPECT:
        hit = [x for x in where[w] if x[0] == check and x[1] == rule and x[2] == P and x[3] == name and (coin is None or x[4] == coin) and x[7] == verdict and txt in x[5]]
        bad += not hit
        print('%s %s %s %s %s %s %s %s: %s' % ('HOLDS' if hit else 'FAILS', w, check, rule, P, name, coin, verdict, txt))
    ctrl = [x for w in ('D1', 'D2', 'PAIR') for x in where[w] if (x[3] == 'S01.strict_off' and x[0] != 'STREAMS') or (x[2] == 'X1' and x[3] in ('S01', 'S08') and x[0] in ('MIDNIGHT',))
            or (x[0] == 'STREAMS' and x[1] == 'E2' and (x[2] == 'STREAM_HEALTH' or (x[2] == 'X1' and 'gdelt' in x[5])))
            or (x[0] == 'COVERAGE' and x[2] == 'X1' and x[3] == 'S01' and x[4] == 'FFF')]
    print('%s CONTROL no finding on S01.strict_off but the hole (E2), none at midnight on S01 and S08, none on S01 FFF: %d found %s' % ('HOLDS' if not ctrl else 'FAILS', len(ctrl), ctrl[:2]))
    bad += bool(ctrl)
    v = {c: x[0] for c, x in list(days[0][5].items()) + list(days[1][5].items()) + list(pv.items()) if True}
    vb = [x[0] for dd in days for x in dd[5].values()] + [x[0] for x in pv.values()]
    print('%s BROKEN every verdict FAIL: %s' % ('HOLDS' if set(vb) == {'FAIL'} else 'FAILS', vb)); bad += set(vb) != {'FAIL'}
    days, pfind, pv, written = res['clean']
    vc = [x[0] for dd in days for x in dd[5].values()] + [x[0] for x in pv.values()]
    flt = [x for dd in days for x in dd[4] if x[7] == 'FAULT'] + [x for x in pfind if x[7] == 'FAULT']
    print('%s CLEAN every verdict PASS and no FAULT row: %s, %d FAULT rows %s' % ('HOLDS' if set(vc) == {'PASS'} and not flt else 'FAILS', vc, len(flt), flt[:3]))
    bad += not (set(vc) == {'PASS'} and not flt)
    c2 = [x for x in where['D2'] if x[2] == 'TRUTH_PATH' and x[1] == 'B5']     # v12 (2): M0, H0 and L0 at e on every path of day 2
    print('%s CONTROL v12 no B5 finding on TRUTH_PATH on day 2 (M0, H0 and L0 at e on its 6 paths): %d found %s' % ('HOLDS' if not c2 else 'FAILS', len(c2), c2[:2]))
    bad += bool(c2)
    c3 = [x for w in ('D1', 'D2') for x in where[w] if x[2] == 'WORDS' and x[1] == 'F']     # v13 (3): WORDS's fire family laid out as EVENT, by its card
    print('%s CONTROL v13 no form fault (F) on WORDS on day 1 and day 2 (MKT-W MINUTE, FIRE-W EVENT): %d found %s' % ('HOLDS' if not c3 else 'FAILS', len(c3), c3[:2]))
    bad += bool(c3)
    d1c = res['clean'][0][0][4]      # v14 (4): the clean pair's day 1: AAA and EEE 08:19 FILLED and closed, DDD 13:19 LEFT and marked
    c4 = [x for x in d1c if x[0] == 'STREAMS' and x[1] == 'E3' and x[2] == 'X1' and x[7] == 'NOTE' and x[5].startswith('FILLED: ')
          and 'on this part 2 FILLED, 2 closed on 2 coins' in x[5] and ', 0 not proven, 1 LEFT;' in x[5]]
    print('%s CONTROL v14 (4) one NOTE FILLED on X1 on the clean day 1 (AAA and EEE 08:19 FILLED, their packs real files of the fill root, EEE in 1000EEE): %d found %s' % ('HOLDS' if len(c4) == 1 else 'FAILS', len(c4), [x[5][-90:] for x in c4]))
    bad += len(c4) != 1
    c5 = [x for x in d1c if x[0] == 'STREAMS' and x[1] == 'E3' and x[2] == 'X1' and not x[5].startswith('FILLED: ')]
    ok5 = len(c5) == 1 and c5[0][7] == 'NOTE' and c5[0][5].endswith(', clean 0')
    print('%s CONTROL v14 (4) the LEFT coin-minute marked on every value (DDD 13:19) a NOTE with clean 0: %s' % ('HOLDS' if ok5 else 'FAILS', [x[5][-70:] + ' ' + x[7] for x in c5]))
    bad += not ok5
    keep = FILL_REG_SHA16; FILL_REG_SHA16 = '0' * 16
    try:
        read_fill(Ds[0]); ok6 = False
    except SystemExit as ex:
        ok6 = 'STOP the trades fill register' in str(ex)
    FILL_REG_SHA16 = keep
    print('%s CONTROL v14 (4) a fill register of another sha16 stops the run' % ('HOLDS' if ok6 else 'FAILS'))
    bad += not ok6
    c7 = (res['broken'][0][1][0], res['clean'][0][0][0])     # v15 (5): the folders read as the broken day 2 and the clean day 1
    ok7 = c7 == (Ds[1] + '_r2', Ds[2] + '_r2')
    print('%s CONTROL v15 (5) the broken day 2 and the clean day 1 read from folders named <day>_r2 %s: their holes (NAMED_FILES), the fill register, the pack path and the EXTCHECK summaries (R9) by the day, every expectation above on them' % ('HOLDS' if ok7 else 'FAILS', c7))
    bad += not ok7
    c8 = [x for x in where['D2'] if x[0] == 'COVERAGE' and x[2] == 'SHAPE_TURN' and x[3] == 'A1.S01.S01' and x[7] == 'FAULT']     # v17 (7)
    print('%s CONTROL v17 (7) no FAULT on SHAPE_TURN A1.S01.S01 on day 2 (GGG off the roster fired, its coin input holds no row of GGG): %d found %s' % ('HOLDS' if not c8 else 'FAILS', len(c8), c8[:2]))
    bad += bool(c8)
    print('SELFTEST %s: %d expectations, %d fail (work %s)' % ('ALL EXPECTATIONS HOLD' if not bad else 'FAILED', len(EXPECT) + 10, bad, W))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main() or 0)
