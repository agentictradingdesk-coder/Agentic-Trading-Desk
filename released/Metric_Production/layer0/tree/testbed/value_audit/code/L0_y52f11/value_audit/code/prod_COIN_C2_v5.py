#!/usr/bin/env python3
"""prod_COIN_C2_v5.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 5 = edition 4 (prod_COIN_C2_v4.py 5916d414aa18d27f) with ONLY
LEVELS loaded by its fixed edition again, prod_LEVELS_v4.py a0ffb5c1a6cfcc45 (the RULED pin, FOR ARC hb/JUDGE.txt Tue Oct  6 23:06:02 UTC 2026 (A), registers/GUARD_PINS_RULED_V1.tsv):
rule 3 reads LEVELS edition 4's cut 3 (quartiles, 'A1.S08.q3'), which LEVELS edition 9 replaced with the fifths (.c1 to .c4), so the edition
in force cannot serve it (job 8642). A1, E2 and C13 stay through the loader. Every rule, value, setting and name unchanged. EDITION 4 FOLLOWS.
prod_COIN_C2_v4.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 4 = edition 3 (prod_COIN_C2_v3.py f9b571f802d1c08d) with ONLY
its producer imports through the one loader (code/edition_loader_v1.py: the newest row of registers/PRODUCER_EDITIONS.tsv, sha16 checked;
FOR ARC 20:08:44Z (2) and (3), FOR ARC 21:01:05Z): A1, E2, C13 and LEVELS are the editions in force, never prod_A1_v2, prod_E2_v1,
prod_C13_v1 or prod_LEVELS_v4 by name (registers/EDITION_IMPORTS_AUDIT_V1.tsv 7e465c01420c04a8, COIN_C2 rows). Every rule, value, setting
and name unchanged. EDITION 3 FOLLOWS.
prod_COIN_C2_v3.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 3 = edition 2 (prod_COIN_C2_v2.py 8ddfb95274f4afee) with ONLY its A1
computed through A1's edition in force, prod_A1_v2.py c9f813ba60f4ac20 (CARD_A1_V4.md rule 16, the stale stamp; registers/A1_EDITION_USE_V1.md
8cb0638a01931ed5, board PLAN_v54 item 2f): the one line 'import prod_A1_v2 as A1'; every rule, value, setting and name unchanged. EDITION 2:
(At a fire, fire_rows still stamps A1's S05 and S06 through A1's Coin.ev and coin_row, as edition 2: coin_row's rule 16 needs the market's
silence, which only A1's day() and at() compute, so those rows, read by the '.fire_second_off' variants of at(), keep stale 0 at a silent
fire; the A1 rows of day() and of at()'s minute ends are A1's own, rule 16 included.)
prod_COIN_C2_v2.py (the JUDGE lane, agent CC2, 5 Oct 2026 11:1xZ). PAPER F258. EDITION 2 of the producer = edition 1
(prod_COIN_C2_v1.py 7496f5933282f149, every rule and line kept) with rule 3 read from LEVELS EDITION 4 (prod_LEVELS_v4.py
a0ffb5c1a6cfcc45, registers/SETTINGS_LEVELS_V4.tsv f77bcf36f3ada744): the owner's ruling 9 of 5 Oct 2026 08:50Z, min_count 100 for the
coins (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; edition 1 read prod_LEVELS_v1 at min_count 2,016). The floors are
levels_day(): prod_LEVELS_v4's Source, levels_of, lv_for and cut_rows (the functions LEVELS v4's day() uses), window 14, the value's cut
3 'A1.S08.q3' and 'A1.S09.q3' and the cut 3 at min_count 1 beside ('.q3.few_off'); LEVELS's cache of A1's values by levels_cache=
(written where missing) and levels_ro= (read only). The card is registers/CARD_COIN_C2_V3.md, the settings SETTINGS_COIN_C2_V1.tsv.
EDITION 1'S DOCSTRING:
prod_COIN_C2_v1.py (the JUDGE lane, agent CO2b, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF COIN_C2 coin_wave, written
from its card registers/CARD_COIN_C2_V1.md (23 rules, O1 to O6 as applied) and its settings registers/SETTINGS_COIN_C2_V1.tsv (14
settings), nothing else. Per coin of D's roster and per side: the coin's own liquidation wave clock (a wave minute = A1's dollars of the
minute at or over the coin's floor of that minute's day, LEVELS's cut 3 of A1.S08 (long) or A1.S09 (short); the wave remembered 14
minutes) and the coin's open interest change since the minute before its wave began, as a share and in dollars. Built on A1
(prod_A1_v1: S08 and S09 at the minute ends; S05 and S06 at a fire through Coin.ev and coin_row, the function its day() and at() use), E2
(prod_E2_v1: S02), C13 (prod_C13_v1's trades rule: Coin.trades_at and trade_row, S01; its book rows are never read) and LEVELS
(prod_LEVELS_v1: levels_of, lv_for and cut_rows, the cut 3 and the cut 3 at min_count 1). It reads no file itself and stamps through
prod_stamper_v2.py. Exact (Fraction), rounded once. No clock, no randomness, no file written: the same inputs give the same rows.
  day(D, inputs=None, ...)      every setting at the 1,440 minute ends of D, per coin of D's roster, with '<S>.few_off' and
                                '<S>.oi_share_off' (S02 to S07, S09 to S14) and '<S>.coverage' (S03 to S05, S10 to S12) beside, switched off
  at(e_us, coin, inputs=None)   the read at a moment e: every setting at the last full minute (the minute end at or before e), the same
                                beside, and '<S>.fire_second_off' (S01 to S04, S08 to S11: the 60 s windows ending at e, e - 60 s, ...,
                                e - 840 s, each judged with the floor of its own UTC day)
inputs = {'A1': {d: (rows, manifest)}, 'E2': {d: (rows, manifest)}, 'C13': {d: (rows, manifest)}, 'LEVELS': {d: (rows, manifest)}} for d =
D-1 and D, each as its producer's day() gives it (C13: {'S01': rows}, by c13_day() here; LEVELS: {'A1.S08.q3': rows, 'A1.S08.q3.few_off':
rows, 'A1.S09.q3': rows, 'A1.S09.q3.few_off': rows}, by levels_day() here); a bare rows dict is taken with an empty manifest; an input not
given is computed by calling its producer. packs is a root: A1 reads under packs/reader_v6, E2 and C13 under their own sub-folders.
Both return ({name: [row]} or {name: row}, the source manifest); a row is (coin, as_of_us, value or None, known_at_us, stale,
empty_reason, flags). stamp_rows() gives the 8 stamps. Every rule is one line marked '# M:r<n>_<name>' (n = the card's rule number).
  python3 -c "import prod_COIN_C2_v1 as P; out, man = P.day('20260917', workers=8); print(sum(len(v) for v in out.values()))" (code/)"""
import bisect, csv, datetime, hashlib, os, sys
from fractions import Fraction
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import edition_loader_v1 as EL
A1 = EL.load('A1')                                                                        # edition 4: A1 through the loader
E2 = EL.load('E2')                                                                        # edition 4: E2 through the loader
C13 = EL.load('C13')                                                                      # edition 4: C13 through the loader
import prod_LEVELS_v4 as LV                                                              # edition 5: the RULED pin (GUARD_PINS_RULED_V1); edition 2: LEVELS edition 4, ruling 9
ST = A1.ST
US = 1_000_000; MIN = 60 * US; DAYUS = 86_400 * US
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_COIN_C2_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
NAMES = tuple(s['setting'] for s in SET)
INPUT = {'long': 'S08', 'short': 'S09'}                                                  # M:r2_a1_S08_long_S09_short M:r19_short_side_mirrored
AT_FIRE = {'long': 'S05', 'short': 'S06'}                                                # M:r20_a1_S05_S06_the_60s_ending_at_e
FLOOR_OF = {'long': 'A1.S08', 'short': 'A1.S09'}                                         # M:r3_levels_cut_3_of_the_side M:r19_own_short_floor
MEM = 14                                                                                 # M:r7_window_m_less_14_to_m M:r11_none_in_the_14_before
WAVE_USD = 100000                                                                        # M:r23_owners_market_floor_100000
STALE = {'TRADES_HOLE', 'THIN_FEED', 'STALE_VALUE'}                                      # M:r16_stale_reasons
STALE_S = 60                                                                             # M:max_staleness_60s_A1
VAR = {'few': '.few_off', 'oishare': '.oi_share_off'}                                    # M:r23_floors_beside
COV = ('since', 'count', 'age')                                                          # M:r18_coverage_beside_S03_S04_S05
FIRE_ME = ('dollars', 'now', 'since', 'count')                                           # M:r20_fire_second_S01_to_S04
REFUSED = (A1.RD.ChecksumError,) + tuple(E2.CHECKSUM) + tuple(C13.REFUSED)              # M:r22_changed_file_refused
PRODUCER = list(dict.fromkeys([os.path.abspath(__file__), SETTINGS] + list(A1.PRODUCER) + list(E2.PRODUCER) + list(C13.PRODUCER) + list(LV.PRODUCER)))
NOROW = (None, 'NO_ROSTER', None, [])


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def day_start_us(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def day_of(u):
    return datetime.datetime.fromtimestamp(u // US, datetime.timezone.utc).strftime('%Y%m%d')


def sub(packs, name):
    return os.path.join(packs, name) if packs else None


def round6(q):
    """rule 14: an exact Fraction rounded once, half away from zero, to 6 decimals -> Decimal"""
    k = int(abs(q) * 10 ** 6 + Fraction(1, 2))
    return Decimal(k if q >= 0 else -k) / Decimal(10 ** 6)                                 # M:r14_round_6_half_away_from_zero


def usd(x):
    """rule 15: exact dollars rounded once to the whole dollar, half up, a tie away from zero"""
    k = int(abs(x) + Fraction(1, 2))
    return k if x >= 0 else -k                                                           # M:r15_whole_dollar_tie_away_from_zero


def unpack(x):
    return x if isinstance(x, tuple) else (x, '')


def manifest(*texts):
    lines = sorted({l for t in texts for l in (t or '').splitlines() if l.strip()})
    return ''.join(l + '\n' for l in lines)


class Clock:
    """one coin's side on one floor kind over its points in time order (the 2,880 minute ends of D-1 and D, or the 15 windows ending at
    e - 840 s, ..., e): A1's row (or None: no row of the coin that day), the floor of the point's own day (value Fraction or None,
    reason, known_at); value() gives a setting at an index (rules 4 to 18)"""

    def __init__(self, coin, pts, a1, fl, oi=None, px=None):
        self.coin, self.P, self.a, self.f, self.oi, self.px = coin, pts, a1, fl, oi or {}, px or {}
        n = len(pts)
        self.judged = [r is not None and r[2] is not None and f[0] is not None for r, f in zip(a1, fl)]   # M:r5_judged_dollars_and_floor_values
        self.wave = [j and Fraction(r[2]) >= f[0] for j, r, f in zip(self.judged, a1, fl)]   # M:r4_wave_minute_at_or_over_the_floor M:r5_unjudged_no_wave
        self.cw, self.cj, self.last, lw = [0], [0], [], None
        for i in range(n):
            self.cw.append(self.cw[-1] + self.wave[i]); self.cj.append(self.cj[-1] + self.judged[i])
            lw = i if self.wave[i] else lw; self.last.append(lw)
        self.w0 = [None] * n
        for j in range(n):
            if self.wave[j]:
                p = self.last[j - 1] if j > 0 else None
                if p is not None and p >= j - MEM:
                    self.w0[j] = self.w0[p]                                              # M:r11_the_wave_goes_on
                elif j - MEM < 0:
                    self.w0[j] = 'NO_HISTORY'                                            # M:r11_no_history_first_14_minutes_read
                else:
                    self.w0[j] = j                                                       # M:r11_a_beginning_none_in_the_14_before
        kj = [max(r[3], f[2]) if j else -1 for j, r, f in zip(self.judged, a1, fl)]       # M:r16_known_at_A1_and_the_floor
        self.tab, k = [kj], 1
        while (1 << k) <= n:
            pr, h = self.tab[-1], 1 << (k - 1)
            self.tab.append([max(pr[i], pr[i + h]) for i in range(n - (1 << k) + 1)]); k += 1
        self.fpos = {}
        for i, (j, r) in enumerate(zip(self.judged, a1)):
            for x in ((r[6] or '').split(',') if j else []):
                if x:
                    self.fpos.setdefault(x, []).append(i)                                # M:r17_flags_of_the_judged_minutes

    def ka_max(self, lo, hi):
        j = (hi - lo + 1).bit_length() - 1
        return max(self.tab[j][lo], self.tab[j][hi - (1 << j) + 1])

    def flags(self, lo, hi):
        out = set()
        for x, pos in self.fpos.items():
            k = bisect.bisect_left(pos, lo)
            if k < len(pos) and pos[k] <= hi:
                out.add(x)
        return out

    def value(self, s, i, fire=False):
        """(value row, coverage row or None) of setting s at index i (rules 6 to 18); fire: the windows of rule 20 (no age)"""
        me, P, c = s['measure'], self.P[i], self.coin
        a, f = self.a[i], self.f[i]
        if me == 'dollars':
            return (a if a is not None else (c, P, None, P, False, 'NO_ROSTER', '')), None   # M:r2_A1_value_passed_through
        lo = i - MEM                                                                     # M:r7_the_15_minutes
        n = self.cw[i + 1] - self.cw[lo]
        L = self.last[i] if self.last[i] is not None and self.last[i] >= lo else None
        span_lo, w0, nohist = lo, None, False
        if me in ('age', 'share', 'usd') and L is not None and not fire:
            b = self.w0[L]
            if b == 'NO_HISTORY':
                nohist = True                                                            # M:r11_no_history
            else:
                w0, span_lo = b, b - MEM                                                 # M:r16_span_w0_less_14_to_m
        cov = None
        if me in COV:
            cov = (c, P, None, P, False, 'NO_HISTORY', '') if nohist else (c, P, self.cj[i + 1] - self.cj[span_lo], P, False, None, '')   # M:r18_coverage_judged_minutes_of_the_span
        empty = lambda rs: ((c, P, None, P, rs in STALE, rs, ''), cov)                   # M:r16_empty_known_at_m M:r17_empty_no_flags
        if a is None or a[2] is None:
            return empty(a[5] if a is not None else 'NO_ROSTER')                         # M:r6_A1_reason_first
        if f[0] is None:
            return empty(f[1])                                                           # M:r6_then_the_floor_reason
        reads = []
        if me == 'now':
            v, span_lo = (1 if self.wave[i] else 0), i                                   # M:r8_wave_now
        elif me == 'since':
            if L is None:
                return empty('NO_WAVE')                                                  # M:r9_no_wave
            v = i - L                                                                    # M:r9_minutes_since_the_last
        elif me == 'count':
            v = n                                                                        # M:r10_wave_minutes_in_the_window
        else:
            if L is None:
                return empty('NO_WAVE')                                                  # M:r12_no_wave_runs
            if nohist:
                return empty('NO_HISTORY')                                               # M:r12_no_history
            if me == 'age':
                v = i - w0                                                               # M:r12_age_m_less_w0
            else:
                o1, o0 = self.oi.get(P, NOROW), self.oi.get(self.P[w0] - MIN, NOROW)     # M:r13_oi_at_m_and_at_w0_less_1 M:r13_no_row_no_roster
                reads = [o1, o0]
                if o1[0] is None:
                    return empty(o1[1])                                                  # M:r14_reason_of_oi_m
                if o0[0] is None:
                    return empty(o0[1])                                                  # M:r14_reason_of_oi_before_the_wave
                if me == 'share':
                    if o0[0] == 0:
                        return empty('ZERO_BASE')                                        # M:r14_zero_base
                    v = round6((o1[0] - o0[0]) / o0[0])                                  # M:r14_share_of_the_open_interest
                else:
                    p = self.px.get(P, NOROW); reads.append(p)
                    if p[0] is None:
                        return empty(p[1])                                               # M:r15_reason_of_the_close
                    v = usd((o1[0] - o0[0]) * p[0])                                      # M:r15_change_times_the_close
        ka = max([self.ka_max(span_lo, i)] + [r[2] for r in reads])                       # M:r16_latest_known_at_of_the_reads
        fl = self.flags(span_lo, i) | {x for r in reads for x in r[3]}                   # M:r17_flags_each_once_sorted
        return (c, P, v, ka, False, None, ','.join(sorted(fl))), cov


def c13_job(job):
    coin, sym, d, points, store, packs, expected = job
    c = C13.Coin(coin, sym, d, store, packs, expected)
    rows = [C13.trade_row(coin, P, c.trades_at(P), 'S01') for P in points]                # M:r15_C13_close_its_trades_rule
    src = dict(c.rt.sources); src.update(c.rl.sources)
    return coin, rows, src


def c13_day(d, points=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """C13's S01 (the close) of every coin of d's roster at the points (the 1,440 minute ends of d when None), through C13's trades rule
    (Coin.trades_at and trade_row, the function its day() and at() use; its book rows are not read): ({'S01': rows}, manifest)"""
    d0 = day_start_us(d); points = points or [d0 + k * MIN for k in range(1440)]
    ro = C13.roster(d, forensics)
    jobs = [(coin, sym, d, points, store, packs, expected) for coin, sym in (ro[2] if ro else [])]
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = p.map(c13_job, jobs, chunksize=1)
    else:
        got = [c13_job(j) for j in jobs]
    rows, files = [], {}
    for coin, rs, src in got:
        rows.extend(rs); files.update(src)
    return {'S01': rows}, C13.manifest(ro, files)[0]


def levels_day(d, a1rows, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, cache=None, ro_cache=None):
    """LEVELS EDITION 4's cut 3 of A1.S08 and A1.S09 of every coin of A1's rows of d (min_count 100 for a coin, the owner's ruling 9), and
    the cut 3 at min_count 1 beside: prod_LEVELS_v4's Source (A1's values of the 14 days before d through A1's day(); cache: LEVELS's
    cache of them, written where missing; ro_cache: a second cache read only), levels_of, lv_for and cut_rows, the functions LEVELS v4's
    day() uses, on window 14, the value's key ('w', 14): ({'A1.S08.q3': rows, 'A1.S08.q3.few_off': rows, ...}, manifest)"""
    src = LV.Source(store, sub(packs, 'reader_v6'), forensics, workers, expected, cache, ro_cache, None)
    srows = [s for s in LV.SET if s['setting'] in FLOOR_OF.values()]
    lv, filled, lines = LV.levels_of(d, src, None, srows, LV.FIRST_DAY, (LV.WIN,))          # M:r3_the_14_days_before_d M:r3_levels_v4_min_count_100
    d0 = day_start_us(d); out = {}
    for s in srows:
        sid = s['setting']
        for who in dict.fromkeys(r[0] for r in a1rows.get(s['input'], [])):
            x = LV.lv_for(lv, filled, s, who, ('w', LV.WIN))
            out.setdefault(sid + '.q3', []).append(LV.cut_rows(sid, who, x, d0)[sid + '.q3'])   # M:r3_cut_3_as_ruled
            out.setdefault(sid + '.q3.few_off', []).append(LV.cut_rows(sid, who, (x[1],) + tuple(x[1:]), d0)[sid + '.q3'])   # M:r23_cut_3_min_count_1
    return out, LV._manifest([lines])


def gather(D, inputs, kw):
    """the inputs of D-1 and D (rule 1): {producer: {d: (rows, manifest)}}, each computed by its producer when not given"""
    Dp = shift(D, -1); days = (Dp, D); inputs = dict(inputs or {}); I = {}
    a1kw = dict(store=kw['store'], packs=sub(kw['packs'], 'reader_v6'), forensics=kw['forensics'], workers=kw['workers'], expected=kw['expected'])
    I['A1'] = {d: unpack(inputs['A1'][d]) if 'A1' in inputs else A1.day(d, **a1kw) for d in days}   # M:r1_D_1_and_D M:r2_A1_day_rows M:r22_A1_checks_its_files
    I['E2'] = {d: unpack(inputs['E2'][d]) if 'E2' in inputs else E2.day(d, store=kw['store'], hl_store=kw['hl_store'], packs=kw['packs'],
                                                                         forensics=kw['forensics'], workers=kw['workers'], expected=kw['expected']) for d in days}   # M:r13_E2_day_rows
    I['C13'] = {d: unpack(inputs['C13'][d]) if 'C13' in inputs else c13_day(d, None if d == D else [day_start_us(d)], kw['store'], kw['packs'],
                                                                            kw['forensics'], kw['workers'], kw['expected']) for d in days}   # M:r15_C13_of_D_and_00_00_of_D_1
    I['LEVELS'] = {d: unpack(inputs['LEVELS'][d]) if 'LEVELS' in inputs else levels_day(d, I['A1'][d][0], kw['store'], kw['packs'], kw['forensics'],
                                                                                        kw['workers'], kw['expected'], kw['levels_cache'], kw.get('levels_ro')) for d in days}   # M:r3_LEVELS_rows
    return I, manifest(*[m for p in I.values() for rows, m in p.values()])


def frac_row(r):
    return (None, r[5], r[3], []) if r[2] is None else (Fraction(r[2]), None, r[3], [x for x in (r[6] or '').split(',') if x])


def index(I, D):
    """the inputs by coin: A1 rows per side {coin: {P: row}}, OI and close {coin: {P: (Fraction or None, reason, known_at, flags)}}, the
    floors {kind: {side: {d: {coin: (Fraction or None, reason, known_at)}}}} and the coins of D (rule 21)"""
    Dp = shift(D, -1); days = (Dp, D)
    X = dict(A1={sd: {} for sd in INPUT}, OI={}, PX={}, F={k: {sd: {} for sd in INPUT} for k in ('value', 'few', 'oishare')})
    for d in days:
        for sd, sid in INPUT.items():
            for r in I['A1'][d][0].get(sid, []):
                X['A1'][sd].setdefault(r[0], {})[r[1]] = r
        for r in I['E2'][d][0].get('S02', []):
            X['OI'].setdefault(r[0], {})[r[1]] = frac_row(r)
        for r in I['C13'][d][0].get('S01', []):
            X['PX'].setdefault(r[0], {})[r[1]] = frac_row(r)
        L = I['LEVELS'][d][0]
        for sd, nm in FLOOR_OF.items():
            for kind, suf in (('value', '.q3'), ('few', '.q3.few_off')):
                X['F'][kind][sd][d] = {r[0]: (None if r[2] is None else Fraction(r[2]), r[5], r[3]) for r in L.get(nm + suf, [])}
        t0 = day_start_us(d); res = {}
        for x in dict.fromkeys(r[0] for r in I['E2'][d][0].get('S02', [])):           # M:r23_the_roster_coins_of_d
            o, p = X['OI'].get(x, {}).get(t0, NOROW), X['PX'].get(x, {}).get(t0, NOROW)
            res[x] = (o[0] * p[0], None) if o[0] is not None and p[0] is not None else (None, o[1] or p[1])   # M:r23_oiusd_at_00_00 M:r23_the_open_interest_reason_first
        tot = sum((v for v, r in res.values() if v is not None), Fraction(0))            # M:r23_sum_of_the_coins_counted
        ois = {x: ((Fraction(WAVE_USD) * v / tot, None, t0) if v is not None and tot > 0 else (None, r or 'ZERO_BASE', t0)) for x, (v, r) in res.items()}   # M:r23_oi_share_floor
        for sd in INPUT:
            X['F']['oishare'][sd][d] = ois                                               # M:r23_one_floor_both_sides
    X['coins'] = list(dict.fromkeys(r[0] for r in I['A1'][D][0].get('S08', [])))         # M:r21_coins_of_D_roster
    return X


def coin_data(coin, D, X):
    """one coin's inputs over the 2,880 minute ends of D-1 and D: A1's rows per side, the floor of each minute's own day per kind and
    side (rule 3, O2 A), its open interest and close"""
    days = (shift(D, -1), D); pts = [day_start_us(d) + k * MIN for d in days for k in range(1440)]
    a1 = {sd: [X['A1'][sd].get(coin, {}).get(P) for P in pts] for sd in INPUT}             # M:r5_no_row_of_the_coin_not_judged
    fl = {k: {sd: [X['F'][k][sd][d].get(coin, (None, 'NO_ROSTER', day_start_us(d))) for d in days for j in range(1440)] for sd in INPUT}
          for k in X['F']}                                                               # M:r3_the_floor_of_the_minutes_own_day
    return dict(coin=coin, pts=pts, a1=a1, fl=fl, oi=X['OI'].get(coin, {}), px=X['PX'].get(coin, {}))


def clocks_of(cd):
    return {(sd, k): Clock(cd['coin'], cd['pts'], cd['a1'][sd], cd['fl'][k][sd], cd['oi'], cd['px']) for sd in INPUT for k in cd['fl']}


def put(out, clocks, s, i, one=False):
    """setting s at index i on the value floor, its coverage and the two floors beside (rules 18, 23)"""
    sid, sd, me = s['setting'], s['side'], s['measure']
    add = (lambda n, r: out.__setitem__(n, r)) if one else (lambda n, r: out.setdefault(n, []).append(r))
    v, cov = clocks[(sd, 'value')].value(s, i)
    add(sid, v)
    if cov is not None:
        add(sid + '.coverage', cov)                                                      # M:r18_coverage_beside
    if me != 'dollars':
        for k, suf in VAR.items():
            add(sid + suf, clocks[(sd, k)].value(s, i)[0])                               # M:r23_few_off_and_oi_share_off_beside


def coin_job(cd):
    clocks = clocks_of(cd); out = {}
    for s in SET:
        for i in range(1440, 2880):
            put(out, clocks, s, i)
    return out


def _kw(store, hl_store, packs, forensics, workers, expected, levels_cache, levels_ro=None):
    return dict(store=store, hl_store=hl_store, packs=packs, forensics=forensics, workers=workers, expected=expected, levels_cache=levels_cache,
                levels_ro=levels_ro)


def day(D, inputs=None, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, levels_cache=None, levels_ro=None):
    """every setting at the 1,440 minute ends of D, per coin of D's roster: ({name: [row]}, manifest text)"""
    I, man = gather(D, inputs, _kw(store, hl_store, packs, forensics, workers, expected, levels_cache, levels_ro))
    X = index(I, D); jobs = [coin_data(c, D, X) for c in X['coins']]
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = p.map(coin_job, jobs, chunksize=1)
    else:
        got = [coin_job(j) for j in jobs]
    out = {}
    for o in got:
        for name, rows in o.items():
            out.setdefault(name, []).extend(rows)
    return out, man


def fire_rows(coin, ends, kw):
    """A1's S05 (long) and S06 (short) of the coin for the 60 s ending at each end, through A1's Coin.ev and coin_row on the end's own
    day and roster, as A1's at() reads them: ({side: [row or None]}, {file: sha16})"""
    rows = {sd: [None] * len(ends) for sd in INPUT}; files = {}
    blank = {sd: A1.blank(next(s for s in A1.SET if s['setting'] == AT_FIRE[sd])) for sd in INPUT}
    for dx in dict.fromkeys(day_of(x) for x in ends):
        ro = A1.roster(dx, kw['forensics']); sym = dict(ro[2]).get(coin) if ro else None
        if ro:
            files[ro[0]] = ro[1]
        if sym is None:
            continue                                                                     # M:r20_no_row_off_that_days_roster
        c = A1.Coin(coin, sym, dx, kw['store'], sub(kw['packs'], 'reader_v6'), kw['expected'])
        files.update(c.rd.sources)
        for j, x in enumerate(ends):
            if day_of(x) == dx:
                for sd in INPUT:
                    rows[sd][j] = A1.coin_row(coin, x, c.ev(x, blank[sd]))                # M:r20_A1_S05_S06_at_each_end
    return rows, files


def at(e_us, coin, inputs=None, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, levels_cache=None, levels_ro=None):
    """the read at the moment e for the coin (rule 20): ({name: row}, manifest text)"""
    D = day_of(e_us); d0 = day_start_us(D); m_r = e_us - (e_us - d0) % MIN               # M:r20_the_last_full_minute
    kw = _kw(store, hl_store, packs, forensics, workers, expected, levels_cache, levels_ro)
    I, man = gather(D, inputs, kw); X = index(I, D); out = {}
    if coin not in X['coins']:
        for s in SET:
            out[s['setting']] = (coin, e_us, None, e_us, False, 'NO_ROSTER', '')         # M:r21_no_roster_every_value_empty
        return out, man
    clocks = clocks_of(coin_data(coin, D, X)); i = 1440 + (m_r - d0) // MIN
    for s in SET:
        put(out, clocks, s, i, one=True)
    ends = [e_us - k * MIN for k in range(MEM, -1, -1)]                                   # M:r20_windows_e_e_less_60_to_e_less_840
    fr, files = fire_rows(coin, ends, kw)
    for sd in INPUT:
        ff = [X['F']['value'][sd][day_of(x)].get(coin, (None, 'NO_ROSTER', day_start_us(day_of(x)))) for x in ends]   # M:r20_floor_of_the_ends_own_day
        fc = Clock(coin, ends, fr[sd], ff)
        for s in SET:
            if s['side'] == sd and s['measure'] in FIRE_ME:
                out[s['setting'] + '.fire_second_off'] = fc.value(s, MEM, fire=True)[0]  # M:r20_fire_second_variant
    man = manifest(man, ''.join('%s@%s\n' % (os.path.basename(p), h) for p, h in files.items()))
    return out, man


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row (CARD_COIN_C2 part 2) through the stamper; source = the inputs' manifests, by name and sha16"""
    src = [('SOURCE_COIN_C2_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
