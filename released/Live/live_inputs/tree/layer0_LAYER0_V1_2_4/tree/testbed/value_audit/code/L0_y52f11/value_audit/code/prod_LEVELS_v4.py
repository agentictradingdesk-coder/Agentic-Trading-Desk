#!/usr/bin/env python3
"""prod_LEVELS_v4.py (the JUDGE lane LV4, 5 Oct 2026 09:3xZ). PAPER F258. EDITION 4 of the producer = edition 3 (prod_LEVELS_v3.py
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
import prod_A1_v1 as A
import prod_A2_v1 as A2
import prod_reader_fire_list_v1 as FL
import prod_stamper_v2 as ST
RD = A.RD; US, MIN = RD.US, RD.MIN; DAY_US = 86400 * US
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_LEVELS_V4.tsv'))                 # edition 4: ruling 9
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
A1SET = {s['setting']: s for s in A.SET}
WIN = 14                                                                                     # M:r1_the_value_14_days
WOFF = (7, 30, 60, 90, 200)                                                                  # M:r1_windows_beside
FIRST_DAY = '20250929'                                                                       # M:r2_record_first_day
STALE_S = A.STALE_S                                                                          # M:r13_max_staleness_as_A1
LISTS = ('engine_exh', 'engine_exh_base', 'positions')                                    # M:r17_the_engine_list (owner 5 Oct 04:40 UTC)
ENGINE_TT = {'CUSUM': 'base', 'CUSUM_W30': 'w30', 'CUSUM_W40': 'w40'}                       # M:r17_every_cusum_window_tagged
FILL_OUT = {'A2': ('S01', 'S02'), 'C5': ('S01', 'S02', 'S04', 'S07', 'S08', 'S09'), 'B1': ('S12', 'S13', 'S14', 'S15', 'S16', 'S17'),
            'E1': ('S07',)}                                                                  # the settings fill_LV3_v2.py computes
FILL_MOD = {'C5': 'prod_C5_v1', 'B1': 'prod_B1_v2', 'E1': 'prod_E1_v1'}
CACHE_FORMAT = 'levels_v2_inputs_2'
PRODUCER = [os.path.abspath(__file__), SETTINGS, os.path.abspath(A2.__file__), FL.THIS] + A.PRODUCER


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


def none_of(s):
    return Decimal(s['none_value']) if s['none_value'] != '' else None                      # M:r6_the_none_value_of_the_setting


def summarize(rows):
    """{who: (sorted sizes of the non-zero values, n_zero, n_empty, the latest known_at of the present points)} of one day's rows"""
    out = {}
    for who, P, v, ka, st, rs, fl in rows:
        o = out.setdefault(who, [[], 0, 0, None])
        if v is None:
            o[2] += 1                                                                         # M:r5_empty_left_out
        else:
            if v == 0:
                o[1] += 1
            else:
                o[0].append(abs(v))                                                           # M:r7_sizes
            o[3] = ka if o[3] is None or ka > o[3] else o[3]
    return {w: (sorted(o[0]), o[1], o[2], o[3]) for w, o in out.items()}


def cuts(sizes, min_count):
    """card rule 9 on the sorted sizes: (q1, q2, q3) or the reason"""
    n = len(sizes)
    if n < min_count or n == 0:
        return 'FEW_VALUES'                                                                   # M:r8_too_few
    out = []
    for k in (1, 2, 3):
        h = Fraction((n - 1) * k, 4); j = h.numerator // h.denominator; f = h - j           # M:r9_h_j_f
        out.append(num(Fraction(sizes[j]) + f * (Fraction(sizes[j + 1]) - Fraction(sizes[j])) if f else Fraction(sizes[j])))   # M:r9_linear_exact
    return tuple(out)


def fifth(v, q, none):
    """card rule 10: (class or None, reason or None) of a value v with cuts q (a tuple) or a reason; none: the setting's none value"""
    if none is not None and v == none:
        return 1, None                                                                        # M:r10_none_value_is_1
    if isinstance(q, str):
        return None, q                                                                        # M:r10_no_scale_empty
    s = abs(v)
    c = 2 if s <= q[0] else 3 if s <= q[1] else 4 if s <= q[2] else 5                         # M:r10_at_a_cut_lower
    return (-c if v < 0 else c), None                                                         # M:r10_sign_kept


class A1Source:
    """the input producer A1: its day(), at() and, for a window under 60 s or a fire, its values at given seconds through Coin.ev and
    coin_row (the function its day() and at() use); A2's S01 and S02 through A2's count() and count_row() over A1's coin rows; each
    input of a real day kept in the cache (cache=None keeps nothing), keyed by input_key()"""
    name = 'A1'

    def __init__(self, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, cache=None):
        self.kw = dict(store=store, packs=packs, forensics=forensics, workers=workers, expected=expected)
        self.cache, self.mem, self.last = cache, {}, (None, None)
        self.key = input_key(store, forensics)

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
            out, man = A.day(d, **self.kw)
            got = self._keep('A1day_%s' % d, ({k: v for k, v in out.items() if k in A1SET}, man))
        self.last = (d, got)
        return got

    def summary(self, d):
        """({input: summarize(rows)}, manifest) of day d: A1's 13 settings at the minute ends"""
        name = 'A1sum2_%s' % d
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
        """({coin: (sorted sizes, n_zero, n_empty, known_at)}, manifest) of A1 setting sid at every second of d, the coins of d's roster"""
        ro = self.roster(d); out = {}; lines = set()
        for coin, sym in (ro[2] if ro else []):
            rec, src = self.seconds(d, coin, sym, sids=(sid,)); r = rec[sid]
            out[coin] = ([abs(x) for x in r['nz']], r['zero'], sum(r['empty'].values()), r['ka']); lines |= set(src)
        return out, ''.join(l + '\n' for l in sorted(lines | ({'%s@%s' % (os.path.basename(ro[0]), ro[1])} if ro else set())))

    def points(self, d, coin, sym, moments, keep=True):
        """(moments, {sid: [coin row]}, manifest lines): A1's coin rows of PTS_SIDS at the moments of day d"""
        h = hashlib.sha256(','.join(str(x) for x in moments).encode()).hexdigest()[:12]
        name = 'A1pts_%s_%s_%s' % (d, coin, h); got = self._load(name) if keep else None
        if got is None:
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
        m = importlib.import_module(FILL_MOD[P]); fs = list(m.PRODUCER)
        if os.path.abspath(m.__file__) not in [os.path.abspath(x) for x in fs]:
            fs = [m.__file__] + fs
    return hashlib.sha256(';'.join('%s@%s' % (os.path.basename(f), ST.sha16(f)) for f in fs).encode()).hexdigest()[:16]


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
            self.fdir[P] = p if p and os.path.isdir(p) else None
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
        fd, files = self.filled_day(s['producer'], day_of(e_us))
        if fd is not None and fd['secs'] is not None and e_us in fd['rows'].get(s['input'], {}):
            return fd['rows'][s['input']][e_us], files                                         # M:r18_the_fill_at_the_fire_second
        if s['producer'] == 'A2':
            return self.market_at(e_us, s['input'])
        import importlib
        out, man = importlib.import_module(FILL_MOD[s['producer']]).at(e_us)                   # M:r11_the_input_at_e_its_own_at
        return out.get(s['input']), set(man.splitlines())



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
        return None if tg is None else [(s, c, a) for s, c, st, t, a in tg]

    def tags(self, d, kind='engine_exh'):
        """None when the engine file of d is missing (rule 20); else [(fire second us, coin, window, t us, known_at us)] of the engine's
        CUSUM EXHAUSTION rows of d (base, w30, w40; 'engine_exh_base' the base window only), not bad, not repeated, in file order"""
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
            out.append((t - t % US, coins[int(pk['coin'][i])], st, t, int(pk['arr'][i])))     # M:r18_whole_second M:r19_trigger_known_at_t
        return out

    def moments(self, d):
        """the fire seconds of day d in the engine EXHAUSTION list, sorted, once each (the fill reads the inputs at these seconds)"""
        return sorted({x[0] for x in (self.of('engine_exh', d) or [])})

    def lines(self):
        return {'%s@%s' % (os.path.basename(p), h) for p, h in self.R.sources.items()}


def merge(parts, none):
    """the days' summaries of one (setting, who) -> (sorted sizes, n_zero, n_empty, latest known_at); with no none value the zeros are
    sizes (rule 6)"""
    sizes, nz, ne, ka = [], 0, 0, None
    for s in parts:
        sizes += s[0]; nz += s[1]; ne += s[2]
        ka = s[3] if ka is None or (s[3] is not None and s[3] > ka) else ka
    if none is None:
        sizes, nz = [0] * nz + sizes, 0                                                       # M:r6_no_none_class
    return sorted(sizes), nz, ne, ka


def fire_summary(src, fires, s, d, lst, D0, cache):
    """the summary of setting s on day d at the fires of list lst known by D 00:00: {'MARKET': summary}, or None when not covered"""
    fl = fires.of(lst, d)
    if fl is None:
        return None, set()
    key = (s['producer'], s['input'], d)
    if key not in cache:
        mo = fires.moments(d)
        cache[key] = src.fire_values_of(s, d, mo) if mo else ({}, set())                      # M:r18_the_input_at_the_fire_second
    vals, files = cache[key]
    if vals is None or any(sec not in vals for sec, coin, kn in fl):
        return None, files                                                                    # M:r20_a_day_not_filled_is_not_covered
    pts = [(sec, kn) for sec, coin, kn in fl if 0 <= kn <= D0 and vals[sec][3] <= D0]         # M:r19_known_by_D_00_00 M:r19b_value_known_by_D_00_00 M:r17_one_point_per_fire
    rows = [vals[sec][:3] + (max(vals[sec][3], kn),) + vals[sec][4:] for sec, kn in pts]       # M:r13_known_at_the_later_of_value_and_fire
    return summarize(rows).get('MARKET', ([], 0, 0, None)), files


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
                sizes, nz, ne, ka = merge([pj[j] for j in range(1, k + 1) if pj.get(j) is not None], none)
                rec = (cuts(sizes, mc), cuts(sizes, 1), cuts(sizes, mco) if mco else None, (len(sizes), nz, ne), ka)   # M:r8_few_off M:r8_min_count_off M:r15_cuts_once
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
    c, why = fifth(v, q, none)
    if c is None:
        return (who, P, None, k2, st, why, '')                                              # M:r12_empty_fifth_no_flag
    return (who, P, c, k2, st, None, fl)                                                    # M:r12_flags_pass M:r13_known_at_later


def cut_rows(name, who, rec, d0, counts=True):
    """the cuts and counts of (setting, who) at D 00:00"""
    cka = rec[4] if rec[4] is not None else d0; out = {}
    for i, q in enumerate(('.q1', '.q2', '.q3')):
        out[name + q] = (who, d0, None, cka, False, rec[0], '') if isinstance(rec[0], str) else (who, d0, rec[0][i], cka, False, None, '')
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


def day(D, source=None, settings=None, windows=None, first_day=FIRST_DAY, fires=None, store=None, packs=None, forensics=PT.FOR,
        workers=1, expected=None, cache=None, for_root=None, flpacks=None, ro_cache=None, fill=None):
    """every setting of D: the cuts and counts, and the fifth at the 1,440 minute ends with the variants beside: ({name: [row]}, manifest)"""
    src = source or Source(store, packs, forensics, workers, expected, cache, ro_cache, fill)
    fires = fires or Fires(for_root=for_root, packs=flpacks)
    srows = _rows(settings); d0 = RD.day_start_us(D); windows = _windows(windows)
    rowsD, manD = src.day(D)                                                                 # M:r14_D_read_first
    lv, filled, lines = levels_of(D, src, fires, srows, first_day, windows)
    out = {}
    for s in srows:
        sid = s['setting']; inp = src.minute_rows(D, s, rowsD)                               # M:r11_value_at_minute_end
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
    ({name: [row]}, [(fire second us, coin, window, t us, known_at us)], manifest); the value at a fire is the fill's (the producer's at(e))"""
    src = source or Source(store, packs, forensics, workers, expected, cache, ro_cache, fill)
    fires = fires or Fires(for_root=for_root, packs=flpacks)
    srows = [s for s in _rows(settings) if s['base'] == 'fires' and src.has_fires(s)]; d0 = RD.day_start_us(D); windows = _windows(windows)
    tags = fires.tags(D, 'engine_exh')                                                       # M:r14_D_read_first
    lv, filled, lines = levels_of(D, src, fires, srows, first_day, windows)
    out = {}; more = set()
    for s in srows:
        sid = s['setting']; got, fl = src.filled_day(s['producer'], D); more |= fl
        vals = got['rows'].get(s['input'], {}) if got is not None and got['secs'] is not None else {}
        for k, v in all_cut_rows(s, 'MARKET', lv, filled, windows, d0).items():
            out.setdefault(k, []).append(v)
        for sec, coin, st, t, kn in (tags or []):
            row = vals.get(sec, ('MARKET', sec, None, sec, False, 'NOT_FILLED', ''))         # M:r18_the_value_at_the_fire_second (none filled: NOT_FILLED)
            for k, v in rows_of(sid, s, 'MARKET', row, lv, filled, windows, d0).items():
                out.setdefault(k, []).append(v)
    return out, tags or [], _manifest([lines, more])


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row through A1's stamper; source = the manifest of the days read, by name and sha16"""
    src = [('SOURCE_LEVELS_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
