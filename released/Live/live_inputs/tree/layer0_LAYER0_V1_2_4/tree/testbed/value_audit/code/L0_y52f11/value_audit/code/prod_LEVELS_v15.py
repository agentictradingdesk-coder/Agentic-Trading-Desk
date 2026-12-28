#!/usr/bin/env python3
"""prod_LEVELS_v15.py (A1E for the JUDGE, 7 Oct 2026 17:3xZ, DRAFT; FOR ALL 17:06:39Z (d) and 17:07:37Z: THE A1 CACHE MISS GUARD). PAPER F258. EDITION 15 = edition 14 (prod_LEVELS_v14.py fa7aa8b455ebc645) with ONLY A1Source._need(): a miss of an A1 cache entry of day d (A1day, A1sum3 through A1day, A1sec, A1pts) and every write of an entry (_keep, also the one PREP_SHAPE makes) first checks that the store holds the days A1 of d reads (A1_DAYS_BACK: d-2, d-1 and d; the rate base of d-1 reads d-2: job 9302, 19 Jul on a copy without 17 Jul gave 1,312 NO_RATE_BASE rows): a day with no trades file of any roster coin in the store STOPS (SystemExit naming the entry, the store and the day): nothing computed, no empty entry written (r9 and r10 wrote 546 such entries under 4806be1a9f292d51). A hit reads the entry as before, so every row of a day whose entries are there is edition 14's. EDITION 14, as written: prod_LEVELS_v14.py (A1E for the JUDGE, 7 Oct 2026 17:2xZ; FOR A1E 17:02:21Z). PAPER F258. EDITION 14 = edition 13 (prod_LEVELS_v13.py fc4bd636bd8301ff) with ONLY two changes, in fill_key() and Source.fill_dir(): (1) THE FILL KEY IS THE ONE THE FILL PREP MAKES IN THE SAME POOL: fill_LV5 key_of(P, farm) = the producer files (name@sha16, as edition 13) PLUS, for each of them that reads packs with a root of its own (fill_LV5 PACK_DIRS: prod_reader_trades_v1.py -> trades_v1), the line packs:<sub>@<root> when the root is not packs_l0b; the root is the folder name of the pool's packs root (DB2_PACKS_ROOT, the folder the fill prep's farm links into, e.g. packs_l0b_fill), else of VOLAT_PACKS. So B1 (prod_reader_trades_v1) reads B1_689bcd8551b8db6a (the fill made on the outage-filled trades, row 95), not c853f4a4403a6480 (edition 13: the files only, a folder no pool makes now: 20 Jul r11 FIRE_B1 0 rows, 246 names lost); every family that reads no trades keeps its key. (2) A FIRES-BASE SETTING WHOSE FILL FOLDER IS MISSING STOPS THE MEMBER (SystemExit naming the family, the key and the folder), never an empty block. EDITION 13, as written: prod_LEVELS_v13.py (CLK for the JUDGE, 7 Oct 2026 07:2xZ, DRAFT; FOR CLK 06:46:57Z (6)). PAPER F258. EDITION 13 = edition 12
(prod_LEVELS_v12.py 430f21f1d0a3e408) with ONLY its import fifths_rule_v1 -> fifths_rule_v2 (one rule for both producers; v2 holds every
function of v1 unchanged, so every LEVELS row is edition 12's: the T3 of this edition is that equality). EDITION 12, as written:
prod_LEVELS_v12.py (CLK for the JUDGE, 6 Oct 2026 22:3xZ, board p4b). PAPER F258. = prod_LEVELS_v11.py de771fc09ac228da with ONLY RULE 30
(FOR CLK 22:14:23Z, the 1k blocker): a fire row whose input row already carries a fid in its flags (the fire form of a newer family
edition, Y3 v4's fill) keeps its flags when that fid is the fire's own, STOPS with both when it is another fire's, and gets 'fid=<fid>' joined
after its flags when it has none (rule 25, as before): the written flags are 'fid=<fid>' either way (value-neutral).
prod_LEVELS_v11.py, as written: (CLK for the JUDGE, 6 Oct 2026 22:3xZ, board p4b). PAPER F258. LEVELS EDITION 10 WITH ITS IMPORTS = prod_LEVELS_v10.py
157a9ddffd791869 (the clock, rule 29) with ONLY every other producer through code/edition_loader_v1.py 175ef84d1e97c41a (FOR CLK 21:01:05Z
and 21:41:50Z (3), FOR ALL 21:41:50Z): A1 = EL.load('A1'), A2 = EL.load('A2'), each fill family's module (FILL_MOD) by EL.load(P) in fill_key()
and at a moment, so the fill folders are found under the keys of the newest editions (INV2 21:35:16Z); and rule 29's steps taken from A1's
own day rows where A1 writes them (A1 edition 5 writes S01, S02 every 5 s and S03, S04, S07 every 30 s), A1Source.points() only at a step
A1's day has no row for. prod_LEVELS_v10.py as written: EDITION 10 = edition 9 (prod_LEVELS_v9.py
500c61fcdb79aae6, every line kept but the ones named here) + RULE 29 of CARD_LEVELS_V14.md, THE CLOCK ONLY (the one 5 s clock; THE CLOCK FAST
PATH, FOR CLK 20:04:13Z and 20:22:31Z): day(D) gives the fifth of A1.S01 and A1.S02 at every 5 s step of D and of A1.S03, A1.S04 and A1.S07 at
every 30 s step (SETTINGS_LEVELS_V6.tsv step_s, the A1 clock of SETTINGS_A1_V4.tsv), each with its variants beside; the input row at a
minute end is A1's day row as before, at a step between two minute ends A1's own coin row at that step (A1Source.points, the function A1's
day() and at() use); cuts, counts, scales, windows, grades, known_at, stale and flags are edition 9's; every minute-end row is edition 9's;
fires_day() and at() unchanged. The imports are edition 9's (A1 and A2 move to their newest editions in the edition that loads them
through code/edition_loader_v1.py, FOR CLK 21:01:05Z). EDITION 9, as written:
prod_LEVELS_v9.py (the JUDGE lane LV11, 6 Oct 2026 17:1xZ). PAPER F258. EDITION 9 = edition 8 (prod_LEVELS_v8.py 77af5d261ecd6322, every
rule and line kept but the ones named here) ON THE SHARED FIFTHS RULE (board l2; the owner's ruling of 6 Oct 2026 16:41Z, 'All 6 as
recommended', of registers/CARD_FIFTHS_V8.md part 0; its rule 22: the rule once, code/fifths_rule_v1.py: FIFTHS and LEVELS call it and hold
no copy), from registers/CARD_LEVELS_V13.md rules 6, 8, 9, 10, 27 and 28. Edition 8's own cuts() and fifth() (its lines 148 to 169: three
quartile cuts, the none value fifth 1, the sizes fifths 2 to 5) are gone: LEVELS calls fifths_rule_v1.cuts() and grade() on its own bases
(each setting's scale of its window: the minute ends or seconds of its days, or its past engine fires; the lists, windows and floors
beside), so a scale has four cuts c1 to c4, each the biggest size of its grade or None when no size has that grade (EMPTY_GRADE), or none
at all (FEW_VALUES under the floor, ONE_VALUE for one size of one sign with no none value), and a value's grade is 0 when it is the none
value (with or without cuts), else 1 to 5 by its size, the minus kept. THE CHANGES: (1) the cut rows are '.c1' to '.c4' (an empty cut:
EMPTY_GRADE), never '.q1' to '.q3'; the counts '.n', '.n_zero', '.n_empty' keep their names (HEALTH reads them); (2) summarize(), merge()
and sec_summary() carry n_neg, the base's values below 0 (the shared rule's sign count for ONE_VALUE), and the day summary of A1's rows is
kept in the cache as 'A1sum3_<d>' (edition 8's 'A1sum2_<d>' holds no n_neg; every other cache name and the cache key are edition 8's);
(3) PRODUCER names fifths_rule_v1.py. Nothing else changed: every input, window, list, floor, none value (SETTINGS_LEVELS_V5), known_at,
stale, flag, fid and passed-on empty reason is edition 8's. EDITION 8'S DOCSTRING:
prod_LEVELS_v8.py (the JUDGE lane LV8, 5 Oct 2026 21:1xZ). PAPER F258. EDITION 8 = edition 7 (prod_LEVELS_v7.py 7d22b7f57a7f6d89, every
rule and line kept) plus RULE 25, THE FIRE ID FORM (the JUDGE's form for every package, board item 1g; registers/CARD_LEVELS_V9.md rule 25,
worded as CARD_TRUTH_PATH_V2.md rule 17): every row fires_day(D) gives at an engine fire, the value and each variant beside, an empty row
too, carries 'fid=<fid>' of its fire after any flag already there, comma joined by code/l0b_fire_form_v1.py join() (ddabd763d8519738),
exactly one per row, the fid as the fire list reader writes it (Fires.tags' sixth field); a reader keys a fire row by (name, coin,
as_of_us, fid), so the two rows of two fires of one coin at one microsecond (20 Jul: LINK, UNI, WLD) are two keys. The cut and count rows
(MARKET at D 00:00) belong to no fire and carry none; day() and at() are edition 7's. PRODUCER names l0b_fire_form_v1.py (the stamps).
Nothing else changed: every value, reason, known_at and stale is edition 7's. EDITION 7'S DOCSTRING:
prod_LEVELS_v7.py (the JUDGE lane LV5, 5 Oct 2026 12:5xZ). PAPER F258. EDITION 7 = edition 6 (prod_LEVELS_v6.py 4bd7f003498fa699) with
RULE 24: an input value written as text is read as its exact decimal number (C4, C6, D2 and D3 S17 write their values as decimal strings;
edition 6 took abs() of the text and crashed in T3 on 20 Jul, job 6434). Rules 22 and 24 live in one function, exact(row), read in the scale
(fire_summary), at a fire (fires_day) and at a moment (at). EDITION 6'S DOCSTRING:
prod_LEVELS_v6.py (the JUDGE lane LV5, 5 Oct 2026 12:4xZ). PAPER F258. EDITION 6 of the producer = edition 5 made again on edition 4
(prod_LEVELS_v5.py fa7a46ed0299a119 lost the end of A1Source, fill_key and Source to a replacement anchored on the first moment_row of the
file: its T1 crashed at import, job 6419; it is never run). Edition 6 = edition 4 (prod_LEVELS_v4.py
a0ffb5c1a6cfcc45, every rule and line kept but the ones named here) reading registers/SETTINGS_LEVELS_V5.tsv, from registers/CARD_LEVELS_V6.md:
the owner's ruling of 5 Oct 2026 10:5xZ (OPEN P A: every fires-base family filled by at_many; OPEN N A: the booked positions' seconds filled
the same way, '.positions_off' beside, switched off) and the JUDGE's rulings (a) to (d) of LV5's open choices. THE CHANGES:
  rule 18 (edition 6 of the card): the value of a fires-base input at a fire is the fill's, written by code/fill_LV5_v1.py (one pass per
     producer per day, each family's own point function at every engine CUSUM EXHAUSTION fire second AND every booked position's identity
     second) for the 12 families A2, A4, B1, C4, C5, C6, D2, D3, D4, E1, E3, Y3 (FILL_OUT, FILL_MOD: the editions built on the l0b days);
  rule 22: each fire's one row is the market's value at that fire whatever its who (ruling (b): C4's and C6's rows are BTC's), in the
     scale (fire_summary), at a fire (fires_day) and at a moment (at);
  rule 23: a per-fire producer (Y3) is matched by the fire's fid (ruling (a): Y3's own row of each engine fire) and has no row at a booked
     position: its '.positions_off' is NOT_FILLED (ruling (d));
  rule 17 (edition 6): the lists beside a fires base are 'engine_exh_base' and 'positions' (SETTINGS_LEVELS_V5 fire_list_off);
  Fires.tags gives each engine fire's fid as its sixth field; fires_day(D) as edition 4 per family (the l0b day: one FIRE call per family).
EDITION 4'S DOCSTRING:
prod_LEVELS_v4.py (the JUDGE lane LV4, 5 Oct 2026 09:3xZ). PAPER F258. EDITION 4 of the producer = edition 3 (prod_LEVELS_v3.py
c7024e0cf9da13c5, every rule and line kept) reading registers/SETTINGS_LEVELS_V4.tsv: the owner's ruling 9 of 5 Oct 2026 08:50Z, min_count
100 for the coins (2,016 beside, switched off, as min_count_off); ruling 11 (the 16 Sep engine outage: the day counts, its fires used)
is edition 3's rule 20 as it stands. The card is registers/CARD_LEVELS_V5.md. EDITION 3'S DOCSTRING:
prod_LEVELS_v3.py (the JUDGE lane, 5 Oct 2026 05:5xZ). PAPER F258. EDITION 3 of the producer, from registers/CARD_LEVELS_V4.md and
SETTINGS_LEVELS_V3.tsv: edition 2 (prod_LEVELS_v2.py f881596d6423fce3, every rule kept) with the owner's ruling of 5 Oct 2026 04:40 UTC:
the fires of a fires base are the ENGINE'S RECORDED CUSUM EXHAUSTION TRIGGERS (the engine list of prod_reader_fire_list_v1.py, mode
EXHAUSTION, trigger_type CUSUM, CUSUM_W30, CUSUM_W40, the window tagged; 'engine_exh_base', the base-stream fires, beside, switched off);
the replay is never read. The input's value at a fire comes from the fill (fill_LV3_v2.py on the runner: the producer's own at(e) at
every engine fire second, one file per producer and day keyed by the sha16 of the producer's files); a point is in D's scale only when
the fire and its value are both known by D 00:00 (rule 19b). fires_day(D): the fifth at every engine fire of D (one row per fire).
EDITION 2'S DOCSTRING: STEP 2 (build): THE LEVELS PRODUCER (SHARED-LEVELS), edition 2, written
from its card registers/CARD_LEVELS_V3.md (21 rules, the open choices A to L) and its settings registers/SETTINGS_LEVELS_V2.tsv (57 settings:
A1's 13 and E1's 44 fires measures), nothing else. Edition 2 = prod_LEVELS_v1.py (c75831b5989c5694, from the card's edition 2) with the owner's
changes of 4 Oct evening: the window a setting (14 the value; 7, 30, 60, 90, 200 beside, switched off), the fires baseline (the market
value at the fires of the ruled fire list), min_count_off beside for the coins, a setting's none value. One function over any producer's
setting: the input is a source with day(d), summary(d), at(e, coin) and, for a window under 60 s, sec_summary(d, sid); for a fires base
fire_values(d, input, moments) and market_day/market_at for its minute-end and moment values. A1Source reads A1 (prod_A1_v1.py) only
through its day(), its at() and the function both use (Coin.ev with coin_row); A2's counts (S01, S02) through A2's own count() and
count_row() over A1's coin rows (prod_A2_v1.py). The fire lists only through prod_reader_fire_list_v1.py (Fires). A real day's inputs are
kept on the scratch disk (cache=...), keyed by A1's files and the cache format, never by a machine's path. Stamps through prod_stamper_v2.py.
No clock, no randomness; the cache never changes a value: the same inputs give the same rows.
  day(D, windows=...)  per setting, per coin of D's roster (coin scope) or the market: the cuts of D ('.q1', '.q2', '.q3') and the counts
                       ('.n', '.n_zero', '.n_empty') at D 00:00, the same for each window beside ('.w<k>_off.q1' ...), each list beside
                       ('.positions_off.q1' ...) and min_count_off ('.min_count_off.q1' ...); the fifth at each of the 1,440 minute ends
                       of D with the variants beside, switched off: '.w<k>_off', '.few_off', '.min_count_off', '.positions_off',
                       '.replay_all_off'. windows: the windows computed (default all six; the caller may name fewer, 14 always)
  at(e_us, coin)       the fifth at the moment e for the coin named and the market, the same names, and '.fire_second_off' beside for
                       a minute-end setting
Both return ({name: [row]} or {name: row}, the manifest); a row is (coin or MARKET, as_of_us, value or None, known_at_us, stale,
empty_reason, flags); stamp_rows() gives the 8 stamps. Every rule is one line marked '# M:r<n>_<name>' (the card's rule numbers)."""
import csv, datetime, gzip, hashlib, os, pickle, sys
from decimal import Decimal
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import edition_loader_v1 as EL
A = EL.load('A1')                                                                            # the newest passed A1 (the one loader)
A2 = EL.load('A2')                                                                           # the newest passed A2 (the one loader)
import prod_reader_fire_list_v1 as FL
import prod_stamper_v2 as ST
import l0b_fire_form_v1 as FF                                                               # rule 25: the fire id form
import fifths_rule_v2 as FR                                                                 # M:r27_the_rule_once (CARD_FIFTHS_V9 rule 22: v2 holds v1 unchanged, edition 13)
RD = A.RD; US, MIN = RD.US, RD.MIN; DAY_US = 86400 * US
A1_DAYS_BACK = 2                                                                             # edition 15: A1 of d reads d-2 (the rate base of d-1), d-1 and d
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_LEVELS_V6.tsv'))                 # edition 6: OPEN N A (positions beside); edition 10: + step_s
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
A1SET = {s['setting']: s for s in A.SET}
STEP = {s['setting']: int(s['step_s']) for s in SET}                                        # M:r29_step_of_each_setting
WIN = 14                                                                                     # M:r1_the_value_14_days
WOFF = (7, 30, 60, 90, 200)                                                                  # M:r1_windows_beside
FIRST_DAY = '20250929'                                                                       # M:r2_record_first_day
STALE_S = A.STALE_S                                                                          # M:r13_max_staleness_as_A1
LISTS = ('engine_exh', 'engine_exh_base', 'positions')                                    # M:r17_the_engine_list (owner 5 Oct 04:40 UTC)
ENGINE_TT = {'CUSUM': 'base', 'CUSUM_W30': 'w30', 'CUSUM_W40': 'w40'}                       # M:r17_every_cusum_window_tagged
FILL_OUT = {'A2': ('S01', 'S02'), 'A4': ('S06',), 'B1': ('S12', 'S13', 'S14', 'S15', 'S16', 'S17'), 'C4': ('S06', 'S07', 'S10', 'S11'),
            'C5': ('S01', 'S02', 'S04', 'S07', 'S08', 'S09'), 'C6': ('S01', 'S02', 'S03', 'S04', 'S05', 'S06'), 'D2': ('S04', 'S05'),
            'D3': ('S16', 'S17'), 'D4': ('S12',), 'E1': ('S07',), 'E3': ('S02', 'S03'), 'Y3': ('S05',)}   # M:r18_the_settings_fill_LV5_v1_computes
FILL_MOD = {'A4': 'prod_A4_v1', 'B1': 'prod_B1_v2', 'C4': 'prod_C4_v1', 'C5': 'prod_C5_v2', 'C6': 'prod_C6_v3', 'D2': 'prod_D2_v1',
            'D3': 'prod_D3_v3', 'D4': 'prod_D4_v1', 'E1': 'prod_E1_v1', 'E3': 'prod_E3_v1', 'Y3': 'prod_Y3_v3'}
PER_FIRE = ('Y3',)                                                                           # M:r23_per_fire_by_fid
CACHE_FORMAT = 'levels_v2_inputs_2'
PRODUCER = [os.path.abspath(__file__), SETTINGS, os.path.abspath(A2.__file__), FL.THIS, FF.THIS, os.path.abspath(FR.__file__)] + A.PRODUCER


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def day_of(us):
    return datetime.datetime.fromtimestamp(us // US, datetime.timezone.utc).strftime('%Y%m%d')


def label(p):
    """a root named the same on the Mac and in the VM: the part after /mnt/, /Volumes/ or ${HOME_DIR}/"""
    p = os.path.abspath(os.path.expanduser(str(p)))
    for mark in ('/mnt/', '/Volumes/', '${HOME_DIR}/'):
        i = p.find(mark)
        if i >= 0:
            return p[i + len(mark):]
    return p


def input_key(store, forensics):
    """the cache key of A1's values: A1's files (name and sha16), the store and the forensics folder by label, the cache format"""
    parts = ['%s@%s' % (os.path.basename(p), ST.sha16(p)) for p in A.PRODUCER]
    parts += ['store=' + label(store or RD.STORE), 'forensics=' + label(forensics), 'format=' + CACHE_FORMAT]
    return hashlib.sha256(';'.join(parts).encode()).hexdigest()[:16]


def num(x):
    """an exact cut as a plain number: int when whole, else a Decimal without exponent"""
    d = Decimal(x.numerator) / Decimal(x.denominator) if isinstance(x, Fraction) else Decimal(x)
    return int(d) if d == d.to_integral_value() else d.normalize()


def exact(r):
    """rules 22 and 24: an input row read as the market's (whatever its who) with a value written as text read as its exact decimal"""
    v = r[2]
    return ('MARKET', r[1], Decimal(v) if isinstance(v, str) else v) + tuple(r[3:])        # M:r22_the_market_value_whatever_its_who M:r24_text_as_exact_decimal


def none_of(s):
    return Decimal(s['none_value']) if s['none_value'] != '' else None                      # M:r6_the_none_value_of_the_setting


def summarize(rows):
    """{who: (sorted sizes of the non-zero values, n_zero, n_empty, the latest known_at of the present points, n_neg)} of one day's rows;
    edition 9: n_neg, the values below 0 (the shared rule's sign count, rule 9)"""
    out = {}
    for who, P, v, ka, st, rs, fl in rows:
        o = out.setdefault(who, [[], 0, 0, None, 0])
        if v is None:
            o[2] += 1                                                                         # M:r5_empty_left_out
        else:
            if v == 0:
                o[1] += 1
            else:
                o[0].append(abs(v))                                                           # M:r7_sizes
                o[4] += 1 if v < 0 else 0                                                     # M:r9_the_signs_of_the_base
            o[3] = ka if o[3] is None or ka > o[3] else o[3]
    return {w: (sorted(o[0]), o[1], o[2], o[3], o[4]) for w, o in out.items()}


# edition 9: edition 8's cuts() and fifth() (its lines 148 to 169) are gone: fifths_rule_v1.cuts() and grade() (rule 27)


class A1Source:
    """the input producer A1: its day(), at() and, for a window under 60 s or a fire, its values at given seconds through Coin.ev and
    coin_row (the function its day() and at() use); A2's S01 and S02 through A2's count() and count_row() over A1's coin rows; each
    input of a real day kept in the cache (cache=None keeps nothing), keyed by input_key()"""
    name = 'A1'

    def __init__(self, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, cache=None):
        self.kw = dict(store=store, packs=packs, forensics=forensics, workers=workers, expected=expected)
        self.cache, self.mem, self.last = cache, {}, (None, None)
        self.key = input_key(store, forensics)
        self.held = set()                                                                     # edition 15: the days checked in the store

    def _need(self, name):
        """edition 15, THE MISS GUARD: the store must hold the days A1 of the entry's day reads, else STOP (nothing computed or written)"""
        d = name.split('_')[1]
        if d in self.held:
            return
        st = self.kw['store'] or RD.STORE; ro = self.roster(d); syms = [sym for coin, sym in (ro[2] if ro else [])] or ['BTCUSDT']
        for k in range(A1_DAYS_BACK + 1):
            x = RD.shift(d, -k)
            if not any(os.path.exists('%s/trades_%s_%s.csv.gz' % (st, s, RD.ymd(x))) for s in syms):
                raise SystemExit('STOP LEVELS A1 CACHE: %s is not in the cache (key %s) and the store %s holds no trades file of %s, which A1 of %s reads: nothing computed, no entry written' % (name, self.key, label(st), x, d))
        self.held.add(d)

    def _path(self, name):
        return os.path.join(self.cache, '%s_%s.pkl.gz' % (name, self.key)) if self.cache else None

    def _load(self, name):
        p = self._path(name)
        if p and os.path.exists(p):
            with gzip.open(p, 'rb') as f:
                return pickle.load(f)
        return None

    def _keep(self, name, got):
        p = self._path(name)
        if p and not os.path.exists(p):
            self._need(name)                                                                  # edition 15: never an entry of a day the store lacks
            os.makedirs(self.cache, exist_ok=True); tmp = p + '.part%d' % os.getpid()
            with gzip.open(tmp, 'xb', compresslevel=1) as f:
                pickle.dump(got, f, protocol=4)
            if not os.path.exists(p):
                os.rename(tmp, p)
        return got

    def roster(self, d):
        return A.roster(d, self.kw['forensics'])

    def day(self, d):
        """A1's rows of its 13 settings at the minute ends of d (no variants) and the manifest; the last day read stays in memory"""
        if self.last[0] == d:
            return self.last[1]
        got = self._load('A1day_%s' % d)
        if got is None:
            self._need('A1day_%s' % d)                                                        # edition 15
            out, man = A.day(d, **self.kw)
            got = self._keep('A1day_%s' % d, ({k: v for k, v in out.items() if k in A1SET}, man))
        self.last = (d, got)
        return got

    def summary(self, d):
        """({input: summarize(rows)}, manifest) of day d: A1's 13 settings at the minute ends"""
        name = 'A1sum3_%s' % d                                                         # edition 9: the summary holds n_neg
        if name not in self.mem:
            got = self._load(name)
            if got is None:
                rows, man = self.day(d)
                got = self._keep(name, ({k: summarize(v) for k, v in rows.items()}, man))
            self.mem = {name: got}
        return self.mem[name]

    def at(self, e_us, coin):
        return A.at(e_us, coin, **self.kw)

    def _coin(self, coin, sym, d):
        return A.Coin(coin, sym, d, self.kw['store'], self.kw['packs'], self.kw['expected'])

    def seconds(self, d, coin, sym, sids=None):
        """({sid: record}, manifest lines) of the coin's values at every second of d: per setting under 60 s (SEC_SIDS; with no cache
        only the sids asked) the sorted non-zero values, the count of zeros, the empty points per reason, the latest known_at of the
        present points"""
        name = 'A1sec_%s_%s' % (d, coin); got = self._load(name)
        if got is None:
            self._need(name)                                                                  # edition 15
            c = self._coin(coin, sym, d); P0 = RD.day_start_us(d); rec = {}
            want = SEC_SIDS if self.cache or sids is None else tuple(sids)
            for sid in want:
                b = A.blank(A1SET[sid]); nz, zero, emp, ka, runs, prev = [], 0, {}, None, 0, False
                for P in range(P0, P0 + DAY_US, US):
                    r = A.coin_row(coin, P, c.ev(P, b))                                       # M:r3_every_second
                    on = r[2] is not None and r[2] != 0
                    runs += 1 if on and not prev else 0; prev = on
                    if r[2] is None:
                        emp[r[5]] = emp.get(r[5], 0) + 1
                    else:
                        if r[2] == 0:
                            zero += 1
                        else:
                            nz.append(r[2])
                        ka = r[3] if ka is None or r[3] > ka else ka
                rec[sid] = dict(nz=sorted(nz), zero=zero, empty=emp, ka=ka, runs=runs)
            got = (rec, sorted('%s@%s' % (os.path.basename(p), h) for p, h in c.rd.sources.items()))
            got = self._keep(name, got) if want == SEC_SIDS else got
        return got

    def sec_summary(self, d, sid):
        """({coin: (sorted sizes, n_zero, n_empty, known_at, n_neg)}, manifest) of A1 setting sid at every second of d, the coins of d's roster"""
        ro = self.roster(d); out = {}; lines = set()
        for coin, sym in (ro[2] if ro else []):
            rec, src = self.seconds(d, coin, sym, sids=(sid,)); r = rec[sid]
            out[coin] = ([abs(x) for x in r['nz']], r['zero'], sum(r['empty'].values()), r['ka'], sum(1 for x in r['nz'] if x < 0)); lines |= set(src)   # M:r9_the_signs_of_the_base
        return out, ''.join(l + '\n' for l in sorted(lines | ({'%s@%s' % (os.path.basename(ro[0]), ro[1])} if ro else set())))

    def points(self, d, coin, sym, moments, keep=True):
        """(moments, {sid: [coin row]}, manifest lines): A1's coin rows of PTS_SIDS at the moments of day d"""
        h = hashlib.sha256(','.join(str(x) for x in moments).encode()).hexdigest()[:12]
        name = 'A1pts_%s_%s_%s' % (d, coin, h); got = self._load(name) if keep else None
        if got is None:
            self._need(name)                                                                  # edition 15
            c = self._coin(coin, sym, d)
            rows = {sid: [A.coin_row(coin, P, c.ev(P, A.blank(A1SET[sid]))) for P in moments] for sid in PTS_SIDS}
            got = (list(moments), rows, sorted('%s@%s' % (os.path.basename(p), h2) for p, h2 in c.rd.sources.items()))
            got = self._keep(name, got) if keep else got
        return got

    def _a2(self, sid, per, ro, moments):
        return [A2.count_row(e, A2.count([per[c][k] for c, s in ro[2]])) for k, e in enumerate(moments)]   # A2 rules 3 to 9 (its own functions)

    def fire_values(self, d, inp, moments):
        """({moment: MARKET row}, manifest lines) of A2's S01 or S02 at the moments of day d: A2's count over A1's coin rows of A1 S03,
        S04 at each second, the roster of d in its order (the function A2's at() uses)"""
        ro = self.roster(d)
        if ro is None:
            return {e: ('MARKET', e, None, e, False, 'NO_ROSTER', '') for e in moments}, set()            # A2 rule 8
        a = A2.A1_READ[inp]; per = {}; files = {'%s@%s' % (os.path.basename(ro[0]), ro[1])}
        for coin, sym in ro[2]:
            mo, rows, src = self.points(d, coin, sym, moments); per[coin] = rows[a]; files |= set(src)
        return dict(zip(moments, self._a2(inp, per, ro, moments))), files

    def market_day(self, d, inp, rows=None):
        """A2's S01 or S02 at the 1,440 minute ends of d from A1's day rows of A1 S03, S04 (A2's count over the roster coins)"""
        ro = self.roster(d); d0 = RD.day_start_us(d); ends = list(range(d0, d0 + 1440 * MIN, MIN))
        if ro is None:
            return [('MARKET', P, None, P, False, 'NO_ROSTER', '') for P in ends]
        rows = rows if rows is not None else self.day(d)[0]
        by = {}
        for r in rows[A2.A1_READ[inp]]:
            by[(r[0], r[1])] = r
        per = {c: [by.get((c, P), (c, P, None, P, False, 'NO_ROSTER', '')) for P in ends] for c, s in ro[2]}
        return self._a2(inp, per, ro, ends)

    def market_at(self, e_us, inp):
        """A2's S01 or S02 at the moment e: A2's count over A1's coin rows at e (no cache)"""
        d = day_of(e_us); ro = self.roster(d)
        if ro is None:
            return ('MARKET', e_us, None, e_us, False, 'NO_ROSTER', ''), set()
        a = A2.A1_READ[inp]; per = {}; files = {'%s@%s' % (os.path.basename(ro[0]), ro[1])}
        for coin, sym in ro[2]:
            mo, rows, src = self.points(d, coin, sym, [e_us], keep=False); per[coin] = rows[a]; files |= set(src)
        return self._a2(inp, per, ro, [e_us])[0], files

    def has_fires(self, s):
        """A2's S01 and S02 are read at the fires; the z (S03, S04) waits for an A2 edition that takes A1's rows (no value yet)"""
        return s['producer'] == 'A2' and s['input'] in ('S01', 'S02')

    def minute_rows(self, D, s, rowsD):
        if s['producer'] == 'A1':
            return rowsD.get(s['input'], [])
        return self.market_day(D, s['input'], rowsD) if self.has_fires(s) else []

    def moment_row(self, e_us, s, got):
        if s['producer'] == 'A1':
            return got.get(s['input']), set()
        return self.market_at(e_us, s['input']) if self.has_fires(s) else (None, set())


def fill_key(P):
    """the sha16 of the producer's files (name@sha16, the fill's KEY.txt): the fill folder <fill>/<P>_<key>"""
    import importlib
    if P == 'A2':
        fs = [A2.__file__] + list(A.PRODUCER)
    else:
        m = EL.load(P); fs = list(m.PRODUCER)                                               # the newest passed edition of the family
        if os.path.abspath(m.__file__) not in [os.path.abspath(x) for x in fs]:
            fs = [m.__file__] + fs
    lines = ['%s@%s' % (os.path.basename(f), ST.sha16(f)) for f in fs]
    root = os.path.basename(os.path.normpath(os.environ.get('DB2_PACKS_ROOT') or PT.PACKS))      # edition 14 (1): the pool's packs root
    for f in fs:
        sub = PACK_DIRS.get(os.path.basename(f))
        if sub and root != 'packs_l0b':
            lines.append('packs:%s@%s' % (sub, root))                                       # fill_LV5 packs_lines: the KEY's packs line
    return hashlib.sha256(';'.join(lines).encode()).hexdigest()[:16]


PACK_DIRS = {'prod_reader_trades_v1.py': 'trades_v1'}                                       # edition 14 (1): fill_LV5's PACK_DIRS


class Source(A1Source):
    """A1Source (A1's settings; A2's counts at the minute ends) and, for a fires base, the fill's values at the engine fire seconds:
    <fill>/<P>_<fill_key(P)>/<D>.pkl.gz, written by fill_LV3_v2.py through the producer's own at(e); ro_cache: edition 2's cache of A1's
    values (keyed the same, read only)"""

    def __init__(self, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, cache=None, ro_cache=None, fill=None):
        A1Source.__init__(self, store, packs, forensics, workers, expected, cache)
        self.ro, self.fill, self.fmem, self.fdir = ro_cache, fill, {}, {}

    def _load(self, name):
        got = A1Source._load(self, name)
        if got is None and self.ro:
            p = os.path.join(self.ro, '%s_%s.pkl.gz' % (name, self.key))
            if os.path.exists(p):
                with gzip.open(p, 'rb') as f:
                    return pickle.load(f)
        return got

    def fill_dir(self, P):
        if P not in self.fdir:
            p = os.path.join(self.fill, '%s_%s' % (P, fill_key(P))) if self.fill and P in FILL_OUT else None
            if p and not os.path.isdir(p):                                                  # edition 14 (2): a missing fill stops
                raise SystemExit('STOP LEVELS: the fill of %s is not there: %s (the folders there: %s)' % (
                    P, p, ' '.join(sorted(x for x in os.listdir(self.fill) if x.startswith(P + '_'))) or 'none'))
            self.fdir[P] = p
        return self.fdir[P]

    def has_fires(self, s):
        return s['base'] == 'fires' and s['input'] in FILL_OUT.get(s['producer'], ()) and self.fill_dir(s['producer']) is not None

    def filled_day(self, P, d):
        """(the fill's record of producer P on day d or None, its manifest line)"""
        if (P, d) not in self.fmem:
            p = os.path.join(self.fill_dir(P), '%s.pkl.gz' % d); got = None
            if os.path.exists(p):
                with gzip.open(p, 'rb') as f:
                    got = pickle.load(f)
            self.fmem[(P, d)] = (got, {'%s_%s@%s' % (P, os.path.basename(p), ST.sha16(p))} if got is not None else set())
        return self.fmem[(P, d)]

    def fire_values_of(self, s, d, moments):
        """({second: the input's row at it}, files) of setting s on day d from the fill, or (None, files): the day not filled"""
        got, files = self.filled_day(s['producer'], d)
        if got is None or got['secs'] is None:
            return None, files
        v = got['rows'].get(s['input'], {})
        return {e: v[e] for e in moments if e in v}, files

    def minute_rows(self, D, s, rowsD):
        if s['producer'] == 'A1':
            return rowsD.get(s['input'], [])
        return self.market_day(D, s['input'], rowsD) if s['producer'] == 'A2' and self.has_fires(s) else []

    def moment_row(self, e_us, s, got):
        if s['producer'] == 'A1':
            return got.get(s['input']), set()
        if not self.has_fires(s):
            return None, set()
        P = s['producer']; fd, files = self.filled_day(P, day_of(e_us))
        if fd is not None and fd['secs'] is not None:
            v = fd['rows'].get(s['input'], {})
            if P in PER_FIRE:
                r = v.get(next((f[4] for f in (fd['fires'] or []) if e_us in (f[0], f[3])), None))   # M:r23_the_fire_at_e_by_its_fid
            else:
                r = v.get(e_us)
            if r is not None:
                return r, files                                                               # M:r18_the_fill_at_the_fire_second
        if P == 'A2':
            return self.market_at(e_us, s['input'])
        if P in PER_FIRE:
            return None, set()                                                                # M:r23_a_per_fire_value_only_at_its_fires
        import importlib
        out, man = EL.load(P).at(e_us)                                                                                    # M:r11_the_input_at_e_its_own_at
        r = out.get(s['input'])
        return r, set(man.splitlines())



SEC_SIDS = ('S01', 'S02', 'S03', 'S04', 'S07')                  # A1's settings whose window is under 60 s (owner O11)
PTS_SIDS = ('S01', 'S02', 'S03', 'S04', 'S05', 'S06', 'S07')    # A1's fire-second coin settings, read at a fire


class Fires:
    """the fire lists of a day, read only through the fire list reader (prod_reader_fire_list_v1.py), its packs where the caller says"""

    def __init__(self, for_root=None, packs=None, index=None, expected=None):
        self.R = FL.FireListReader(for_root=for_root, packs=packs, index=index, expected=expected)      # M:r16_fire_lists_only_through_the_reader

    def of(self, kind, d):
        """None when the list does not cover day d (rule 20); else [(the fire second in us, coin, known_at in us)] (rules 16 to 19)"""
        if kind == 'positions':
            pk = self.R.pack('positions', d)
            if not pk['meta']['complete']:
                return None                                                                   # M:r20_positions_need_both_files
            coins = pk['meta']['coins']; pos = pk['pos']; arr = pk['arr']; first = {}
            for i in range(len(pos)):
                j = int(pos[i])
                if j >= 0 and arr[i] >= 0:
                    first[j] = min(first.get(j, int(arr[i])), int(arr[i]))                   # M:r19_position_known_at_its_first_card
            return [(int(pk['p_sec'][j]) * US, coins[int(pk['p_coin'][j])], first.get(j, -1)) for j in range(len(pk['p_sec']))
                    if not pk['p_bad'][j]]                                                    # M:r17_positions_not_bad M:r18_identity_second
        if kind not in ('engine_exh', 'engine_exh_base'):
            raise ValueError('the replay is never read (the owner, 5 Oct 2026 04:40 UTC): %s' % kind)
        tg = self.tags(d, kind)
        return None if tg is None else [(s, c, a) for s, c, st, t, a, fid in tg]

    def tags(self, d, kind='engine_exh'):
        """None when the engine file of d is missing (rule 20); else [(fire second us, coin, window, t us, known_at us)] of the engine's
        CUSUM EXHAUSTION rows of d (base, w30, w40; 'engine_exh_base' the base window only), not bad, not repeated, in file order;
        edition 6: [(fire second us, coin, window, t us, known_at us, fid)]"""
        pk = self.R.pack('engine', d)
        if not pk['meta']['has']:
            return None                                                                       # M:r20_engine_covers_the_days_of_its_files
        coins, modes, tts = pk['meta']['coins'], pk['meta']['modes'], pk['meta']['trigger_types']; out = []
        for i in range(len(pk['t'])):
            st = ENGINE_TT.get(tts[int(pk['trigger_type'][i])])
            if pk['bad'][i] or pk['dup'][i] or st is None or modes[int(pk['mode'][i])] != 'EXHAUSTION':
                continue                                                                      # M:r17_engine_exhaustion_not_bad_not_repeated
            if kind == 'engine_exh_base' and st != 'base':
                continue                                                                      # M:r17_base_window_beside
            t = int(pk['t'][i])
            out.append((t - t % US, coins[int(pk['coin'][i])], st, t, int(pk['arr'][i]), str(pk['fid'][i])))   # M:r18_whole_second M:r19_trigger_known_at_t M:r23_the_fid
        return out

    def moments(self, d):
        """the fire seconds of day d in the engine EXHAUSTION list, sorted, once each (the fill reads the inputs at these seconds)"""
        return sorted({x[0] for x in (self.of('engine_exh', d) or [])})

    def lines(self):
        return {'%s@%s' % (os.path.basename(p), h) for p, h in self.R.sources.items()}


def merge(parts, none):
    """the days' summaries of one (setting, who) -> (sorted sizes, n_zero, n_empty, latest known_at, n_neg); with no none value the zeros
    are sizes (rule 6)"""
    sizes, nz, ne, ka, ng = [], 0, 0, None, 0
    for s in parts:
        sizes += s[0]; nz += s[1]; ne += s[2]; ng += s[4]
        ka = s[3] if ka is None or (s[3] is not None and s[3] > ka) else ka
    if none is None:
        sizes, nz = [0] * nz + sizes, 0                                                       # M:r6_no_none_class
    return sorted(sizes), nz, ne, ka, ng


def fire_summary(src, fires, s, d, lst, D0, cache):
    """the summary of setting s on day d at the fires of list lst known by D 00:00: {'MARKET': summary}, or None when not covered.
    Edition 5: the moments are the engine fire seconds and the booked positions' identity seconds (the fill holds both, rule 18); each
    fire's one row is the market's value at that fire whatever its who (rule 22, ruling (b)); a per-fire producer (Y3) is matched by the
    fire's fid and has no row at a booked position: not covered (rule 23, rulings (a) and (d))"""
    per = s['producer'] in PER_FIRE
    if per and lst == 'positions':
        return None, set()                                                                    # M:r23_per_fire_no_position_row
    if per:
        tg = fires.tags(d, lst)
        fl = None if tg is None else [(fid, kn) for sec, coin, st, t, kn, fid in tg]          # M:r23_matched_by_fid
    else:
        f0 = fires.of(lst, d)
        fl = None if f0 is None else [(sec, kn) for sec, coin, kn in f0]
    if fl is None:
        return None, set()
    key = (s['producer'], s['input'], d)
    if key not in cache:
        if per:
            mo = [x[5] for x in (fires.tags(d, 'engine_exh') or [])]
        else:
            mo = sorted(set(fires.moments(d)) | {x[0] for x in (fires.of('positions', d) or [])})   # M:r18_engine_and_position_seconds
        cache[key] = src.fire_values_of(s, d, mo) if mo else ({}, set())                      # M:r18_the_input_at_the_fire_second
    vals, files = cache[key]
    if vals is None or any(k not in vals for k, kn in fl):
        return None, files                                                                    # M:r20_a_day_not_filled_is_not_covered
    pts = [(k, kn) for k, kn in fl if 0 <= kn <= D0 and vals[k][3] <= D0]                     # M:r19_known_by_D_00_00 M:r19b_value_known_by_D_00_00 M:r17_one_point_per_fire
    rows = [exact(vals[k])[:3] + (max(vals[k][3], kn),) + tuple(vals[k][4:]) for k, kn in pts]   # M:r13_known_at_the_later_of_value_and_fire M:r22_the_market_value_whatever_its_who
    return summarize(rows).get('MARKET', ([], 0, 0, None, 0)), files


def lists_of(s):
    return [s['fire_list']] + [x for x in s['fire_list_off'].split(';') if x] if s['base'] == 'fires' else [None]


def levels_of(D, src, fires, srows, first_day, windows):
    """the scale of D for every (setting, who) of srows: {(setting, who): {('w', k) or ('l', list): (cuts, few_off cuts, min_count_off
    cuts or None, (n, n_zero, n_empty) or None, known_at)}}, the windows filled, and the manifest lines of the days read"""
    D0 = RD.day_start_us(D); S = {s['setting']: s for s in srows}
    filled = {k: shift(D, -k) >= first_day for k in windows}                                 # M:r2_each_window_filled_by_itself
    kread = max([k for k in windows if filled[k]], default=0)                                # M:r2_nothing_read_for_a_window_not_filled
    mins = [s for s in srows if s['base'] == 'minute end']; secs = [s for s in srows if s['base'] == 'every second']   # M:r3_the_base_points
    fbs = [s for s in srows if s['base'] == 'fires' and src.has_fires(s)]
    parts, lines, fcache = {}, set(), {}
    for j in range(1, kread + 1):
        d = shift(D, -j)                                                                     # M:r1_D-k_to_D-1
        if mins:
            sm, man = src.summary(d); lines |= set(man.splitlines())
            for s in mins:
                for who, x in sm.get(s['input'], {}).items():
                    parts.setdefault((s['setting'], who, None), {})[j] = x                  # M:r4_coin_or_MARKET_rows
        for sid in sorted({s['input'] for s in secs}):
            sm, man = src.sec_summary(d, sid); lines |= set(man.splitlines())
            for s in secs:
                if s['input'] == sid:
                    for who, x in sm.items():
                        parts.setdefault((s['setting'], who, None), {})[j] = x
        for s in fbs:
            for lst in lists_of(s):
                if j > WIN and lst != s['fire_list']:
                    continue
                x, fl = fire_summary(src, fires, s, d, lst, D0, fcache); lines |= fl
                parts.setdefault((s['setting'], 'MARKET', lst), {})[j] = x                   # M:r4_one_market_value_per_fire
    lines |= fires.lines() if fbs else set()
    out = {}
    for (sid, who, lst), pj in parts.items():
        s = S[sid]; none = none_of(s); mc = int(s['min_count']); mco = int(s['min_count_off']) if s['min_count_off'] else None
        main = lst is None or lst == s['fire_list']; o = out.setdefault((sid, who), {})
        for k in (windows if main else (WIN,)):
            if not filled[k] or (lst is not None and any(pj.get(j) is None for j in range(1, k + 1))):
                rec = ('NOT_FILLED', 'NOT_FILLED', 'NOT_FILLED' if mco else None, None, None)     # M:r2_not_filled M:r20_a_day_not_covered
            else:
                sizes, nz, ne, ka, ng = merge([pj[j] for j in range(1, k + 1) if pj.get(j) is not None], none)
                sg = 2 if 0 < ng < len(sizes) else 1                                         # M:r9_one_sign_or_two
                rec = (FR.cuts(sizes, mc, nz, sg), FR.cuts(sizes, 1, nz, sg), FR.cuts(sizes, mco, nz, sg) if mco else None, (len(sizes), nz, ne), ka)   # M:r8_too_few M:r9_the_cuts M:r8_few_off M:r8_min_count_off M:r15_cuts_once M:r27_the_rule_once
            o[('w', k) if main else ('l', lst)] = rec
    return out, filled, lines


def lv_for(lv, filled, s, who, key):
    k = key[1] if key[0] == 'w' else WIN
    if not filled.get(k, False):
        return ('NOT_FILLED', 'NOT_FILLED', 'NOT_FILLED' if s['min_count_off'] else None, None, None)
    return lv.get((s['setting'], who), {}).get(key, ('FEW_VALUES', 'FEW_VALUES', 'FEW_VALUES' if s['min_count_off'] else None, (0, 0, 0), None))


def class_row(row, q, cka, none):
    """the fifth of one input row with cuts q (rules 10, 12, 13); cka the cuts' known_at"""
    who, P, v, ka, st, rs, fl = row
    k2 = max(ka, cka)
    if v is None:
        return (who, P, None, k2, st, rs, '')                                               # M:r10_empty_value_its_reason
    c, why = FR.grade(v, q, none)                                                            # M:r10_the_grade M:r27_the_rule_once
    if c is None:
        return (who, P, None, k2, st, why, '')                                              # M:r12_empty_fifth_no_flag
    return (who, P, c, k2, st, None, fl)                                                    # M:r12_flags_pass M:r13_known_at_later


def cut_rows(name, who, rec, d0, counts=True):
    """the cuts and counts of (setting, who) at D 00:00"""
    cka = rec[4] if rec[4] is not None else d0; out = {}
    for i, q in enumerate(('.c1', '.c2', '.c3', '.c4')):                                         # M:r28_four_cut_rows
        if isinstance(rec[0], str):
            out[name + q] = (who, d0, None, cka, False, rec[0], '')
        elif rec[0][i] is None:
            out[name + q] = (who, d0, None, cka, False, FR.EMPTY, '')                            # M:r28_an_empty_grade_has_no_cut (EMPTY_GRADE)
        else:
            out[name + q] = (who, d0, rec[0][i], cka, False, None, '')
    for i, q in enumerate(('.n', '.n_zero', '.n_empty') if counts else ()):
        out[name + q] = (who, d0, None, cka, False, 'NOT_FILLED', '') if rec[3] is None else (who, d0, rec[3][i], cka, False, None, '')
    return out


def variants(s, windows):
    """[(name suffix, key, which cuts of the record)] of setting s: the value first, then each variant beside, switched off"""
    sid = s['setting']; out = [('', ('w', WIN), 0)]                                         # M:r21_a_variant_changes_one_thing
    out += [('.w%d_off' % k, ('w', k), 0) for k in windows if k != WIN]                       # M:r1_w_k_off
    out += [('.%s_off' % l, ('l', l), 0) for l in lists_of(s)[1:]]                           # M:r17_lists_beside
    out += [('.few_off', ('w', WIN), 1)]                                                     # M:r8_few_off
    out += [('.min_count_off', ('w', WIN), 2)] if s['min_count_off'] else []                  # M:r8_min_count_off_beside
    return out


def _rows(settings):
    return [s for s in SET if settings is None or s['setting'] in settings]


def _manifest(texts):
    lines = sorted({l for t in texts for l in (t.splitlines() if isinstance(t, str) else t) if l.strip()})
    return ''.join(l + '\n' for l in lines)


def _windows(windows):
    return sorted(set(windows or (WIN,) + WOFF) | {WIN})


def rows_of(name, s, who, row, lv, filled, windows, d0):
    """the fifth rows of one input row for the value and every variant: {name: row}"""
    none = none_of(s); out = {}
    for suf, key, which in variants(s, windows):
        rec = lv_for(lv, filled, s, who, key); cka = rec[4] if rec[4] is not None else d0
        out[name + suf] = class_row(row, rec[which], cka, none)
    return out


def all_cut_rows(s, who, lv, filled, windows, d0):
    sid = s['setting']; out = {}
    for suf, key, which in variants(s, windows):
        rec = lv_for(lv, filled, s, who, key)
        if suf == '.few_off':
            continue
        if suf == '.min_count_off':
            out.update(cut_rows(sid + suf, who, (rec[2],) + rec[1:], d0, counts=False))
        else:
            out.update(cut_rows(sid + suf, who, rec, d0))
    return out


def step_rows(D, src, s, inp, d0, memo):
    """rule 29: A1's coin rows of setting s at every step of its own clock in D, coin by coin in the roster's order, each in time order: at a
    minute end A1's day row (inp), between two minute ends A1's own coin row at the step (A1Source.points; memo keeps one call per coin and step)"""
    st = STEP[s['setting']] * US; marks = [P for P in range(d0, d0 + DAY_US, st) if (P - d0) % MIN]
    ro = src.roster(D); by = {}
    for r in inp:
        by.setdefault(r[0], []).append(r)
    out = []
    for coin, sym in (ro[2] if ro else []):
        have = {r[1] for r in by.get(coin, [])}; miss = [P for P in marks if P not in have]       # A1's own row at a step where its day writes one
        if miss and (coin, st, len(miss)) not in memo:
            memo[(coin, st, len(miss))] = src.points(D, coin, sym, miss, keep=False)[1]          # M:r29_A1_coin_row_at_the_step
        out += sorted(by.pop(coin, []) + (memo[(coin, st, len(miss))][s['input']] if miss else []), key=lambda r: r[1])
    for coin in by:
        out += by[coin]                                                                           # a coin of A1's rows not on the roster: as before
    return out


def day(D, source=None, settings=None, windows=None, first_day=FIRST_DAY, fires=None, store=None, packs=None, forensics=PT.FOR,
        workers=1, expected=None, cache=None, for_root=None, flpacks=None, ro_cache=None, fill=None):
    """every setting of D: the cuts and counts, and the fifth at the 1,440 minute ends with the variants beside: ({name: [row]}, manifest)"""
    src = source or Source(store, packs, forensics, workers, expected, cache, ro_cache, fill)
    fires = fires or Fires(for_root=for_root, packs=flpacks)
    srows = _rows(settings); d0 = RD.day_start_us(D); windows = _windows(windows)
    rowsD, manD = src.day(D)                                                                 # M:r14_D_read_first
    lv, filled, lines = levels_of(D, src, fires, srows, first_day, windows)
    out = {}; memo = {}
    for s in srows:
        sid = s['setting']; inp = src.minute_rows(D, s, rowsD)                               # M:r11_value_at_minute_end
        if STEP[sid] < 60 and s['producer'] == 'A1':
            inp = step_rows(D, src, s, inp, d0, memo)                                          # M:r29_value_at_each_step
        whos = []
        for r in inp:
            if r[0] not in whos:
                whos.append(r[0])
        for who in whos:
            for k, v in all_cut_rows(s, who, lv, filled, windows, d0).items():
                out.setdefault(k, []).append(v)
        for r in inp:
            for k, v in rows_of(sid, s, r[0], r, lv, filled, windows, d0).items():
                out.setdefault(k, []).append(v)
    return out, _manifest([manD, lines])


def at(e_us, coin=None, source=None, settings=None, windows=None, first_day=FIRST_DAY, fires=None, store=None, packs=None,
       forensics=PT.FOR, workers=1, expected=None, cache=None, for_root=None, flpacks=None, ro_cache=None, fill=None):
    """the fifth at the moment e for the coin named and the market: ({name: row}, manifest)"""
    D = day_of(e_us)                                                                         # M:r11_cuts_of_the_day_of_e
    src = source or Source(store, packs, forensics, workers, expected, cache, ro_cache, fill)
    fires = fires or Fires(for_root=for_root, packs=flpacks)
    srows = _rows(settings); d0 = RD.day_start_us(D); windows = _windows(windows)
    got, manE = src.at(e_us, coin)                                                           # M:r14_moment_read_first
    lv, filled, lines = levels_of(D, src, fires, srows, first_day, windows)
    out = {}; more = set()
    for s in srows:
        sid, inp = s['setting'], s['input']
        row, fl = src.moment_row(e_us, s, got); more |= fl                                   # M:r11_value_at_a_fire M:r18_fires_base_at_the_second
        if row is None:
            continue
        if s['base'] == 'fires':
            row = exact(row)                                                                 # M:r22_the_market_value_whatever_its_who M:r24_text_as_exact_decimal
        out.update(all_cut_rows(s, row[0], lv, filled, windows, d0))
        out.update(rows_of(sid, s, row[0], row, lv, filled, windows, d0))
        if s['base'] != 'fires' and inp + '.fire_second_off' in got:
            rec = lv_for(lv, filled, s, row[0], ('w', WIN)); cka = rec[4] if rec[4] is not None else d0
            out[sid + '.fire_second_off'] = class_row(got[inp + '.fire_second_off'], rec[0], cka, none_of(s))   # M:r11_fire_second_beside
    return out, _manifest([manE, lines, more])



def fires_day(D, source=None, settings=None, windows=None, first_day=FIRST_DAY, fires=None, store=None, packs=None, forensics=PT.FOR,
              workers=1, expected=None, cache=None, for_root=None, flpacks=None, ro_cache=None, fill=None):
    """every fires-base setting with a value: the cuts and counts of D (one row each, MARKET, as_of D 00:00) and the fifth at every engine
    CUSUM EXHAUSTION fire of D (one row per fire, in the list's order; two fires in one second are two rows) with the variants beside:
    ({name: [row]}, [(fire second us, coin, window, t us, known_at us, fid)], manifest); the value at a fire is the fill's (rule 18), the
    market's whatever its who (rule 22), a per-fire producer's by the fire's fid (rule 23); edition 8: every row of a fire, an empty one
    too, carries 'fid=<fid>' of its fire after its flags (rule 25, l0b_fire_form_v1.join); the cut and count rows carry none"""
    src = source or Source(store, packs, forensics, workers, expected, cache, ro_cache, fill)
    fires = fires or Fires(for_root=for_root, packs=flpacks)
    srows = [s for s in _rows(settings) if s['base'] == 'fires' and src.has_fires(s)]; d0 = RD.day_start_us(D); windows = _windows(windows)
    tags = fires.tags(D, 'engine_exh')                                                       # M:r14_D_read_first
    lv, filled, lines = levels_of(D, src, fires, srows, first_day, windows)
    out = {}; more = set()
    for s in srows:
        sid = s['setting']; got, fl = src.filled_day(s['producer'], D); more |= fl; per = s['producer'] in PER_FIRE
        vals = got['rows'].get(s['input'], {}) if got is not None and got['secs'] is not None else {}
        for k, v in all_cut_rows(s, 'MARKET', lv, filled, windows, d0).items():
            out.setdefault(k, []).append(v)
        for sec, coin, st, t, kn, fid in (tags or []):
            r = vals.get(fid if per else sec)                                                 # M:r23_matched_by_fid
            row = ('MARKET', sec, None, sec, False, 'NOT_FILLED', '') if r is None else exact(r)   # M:r18_the_value_at_the_fire_second (none filled: NOT_FILLED) M:r22_the_market_value_whatever_its_who
            for k, v in rows_of(sid, s, 'MARKET', row, lv, filled, windows, d0).items():
                out.setdefault(k, []).append(v[:6] + (fire_flags(v[6], fid),))              # M:r25_the_fire_id_form_on_every_row_of_the_fire M:r30_a_fid_already_there
    return out, tags or [], _manifest([lines, more])



def fire_flags(fl, fid):
    """rule 30: the flags of a fire row: kept when they carry this fire's fid already, a STOP when they carry another fire's, else rule 25's join"""
    have = FF.fid_of(fl)
    if have is None:
        return FF.join(fl, fid)                                                                  # M:r25_join_when_none
    if have == str(fid):
        return fl                                                                                # M:r30_the_same_fid_kept
    raise ValueError('rule 30: the input row carries the fid %s, the fire is %s: stop' % (have, fid))   # M:r30_another_fid_stops


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row through A1's stamper; source = the manifest of the days read, by name and sha16"""
    src = [('SOURCE_LEVELS_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
