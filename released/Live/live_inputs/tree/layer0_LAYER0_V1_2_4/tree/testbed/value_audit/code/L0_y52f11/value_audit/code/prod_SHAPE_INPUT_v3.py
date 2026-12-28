#!/usr/bin/env python3
"""prod_SHAPE_INPUT_v3.py (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z: one SHAPE chain fix, import-only). PAPER F258.
EDITION 3 = edition 2 (prod_SHAPE_INPUT_v2.py 982139790a3cefea) with ONLY: (1) A1 through code/edition_loader_v1.py 175ef84d1e97c41a in
a1_rows() and a1_fire() (A = EL.load('A1'), A1's newest passed edition, never prod_A1_v2 by name); (2) minute_rows(): A1's edition in force,
prod_A1_v3 (CARD_A1_V5.md rule 17), writes S01, S02 every 5 s and S03, S04, S07 every 30 s; the shapes read A1's day rows at the 2,880
minute ends only (Series below refuses a row off the minute grid), so a1_rows() and the build's common part keep the minute-end rows, the
rows edition 2 read. Every rule, value, setting and name unchanged. EDITION 2 FOLLOWS.
prod_SHAPE_INPUT_v2.py (A1E for the JUDGE, 6 Oct 2026, board 2f). PAPER F258. EDITION 2 = edition 1 (prod_SHAPE_INPUT_v1.py
b757dfbe6eb49807) with ONLY A1 computed through A1's edition in force, prod_A1_v2.py c9f813ba60f4ac20 (CARD_A1_V4.md rule 16, the stale
stamp): the two lines 'import prod_A1_v2 as A' in a1_rows() and a1_fire(), the A1 calls of the five shape provers' T1
(prove_SHAPE_<KIND>_v2.py). The shape producers keep importing edition 1 (its other functions are unchanged); the built days take A1
from work_A1E/sh1_common_fid_v3.py. Every rule, value, setting and name unchanged. EDITION 1:
prod_SHAPE_INPUT_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE INPUT LAYER OF THE FIVE SHAPE PRODUCERS
(prod_SHAPE_SLOPE_v1, _TURN_, _BURST_, _TENURE_, _PCTL24H_; cards registers/CARD_SHAPE_<KIND>_V1.md, part 2 and the shared rules of part
3). A shape producer is one function over any producer's values: its input is a setting. This layer reads nothing itself: the caller
hands it the input producer's day rows of D (and of D-1) and, for a fire-value kind, its read at e; it turns them into one series per
coin or market over the 2,880 minute ends of D-1 and D (slot 0 = 00:00 of D-1, slot 1,440 = 00:00 of D). A row is A1's: (coin or MARKET,
as_of_us, value or None, known_at_us, stale, empty_reason, flags). For the 8 test inputs a1_rows() and a1_fire() run prod_A1_v1.day() and
at() (inputs only through the producer they are built on). Values are kept exact: an int as is, a Decimal or str as its exact fraction, a
float as its exact binary fraction; r6() rounds once, half away from 0, to 6 decimals. No clock, no randomness, no file written."""
import csv, datetime, hashlib, os, sys
from decimal import Decimal, ROUND_HALF_UP, localcontext
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_stamper_v2 as ST
US = 1_000_000; MIN = 60 * US; N = 1440
STALE_S = 60                                                                               # M:max_staleness_60s
REG = os.path.abspath(os.path.join(HERE, '..', 'registers'))
THIS = os.path.abspath(__file__)


def d0_of(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def day_of(us):
    return datetime.datetime.fromtimestamp(us // US, datetime.timezone.utc).strftime('%Y%m%d')


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def exact(v):
    """an input value as an exact number (int or Fraction); None stays None"""
    if v is None:
        return None
    if isinstance(v, bool):
        raise ValueError('a bool is not a value')
    if isinstance(v, (int, Fraction)):
        return v
    if isinstance(v, float):
        return Fraction(v)
    return Fraction(Decimal(str(v)))                                                       # M:r8_exact_input


def r6(q):
    """an exact number rounded once, half away from 0, to 6 decimals: a Decimal shown without trailing zeros (0 as 0)"""
    q = Fraction(q)
    with localcontext() as c:
        c.prec = 90
        d = (Decimal(q.numerator) / Decimal(q.denominator)).quantize(Decimal('0.000001'), rounding=ROUND_HALF_UP)   # M:r7_round_6_half_up
        if d == 0:
            return Decimal(0)
        s = format(d.normalize(), 'f')
    return Decimal(s)


class Series:
    """one coin's or the market's input rows over the 2,880 minute ends of D-1 and D, read once"""

    def __init__(self, who, D, rows, rows_prev=None):
        self.who, self.D, self.d0 = who, D, d0_of(D)
        self.val = [None] * (2 * N); self.rs = [None] * (2 * N); self.st = [False] * (2 * N)
        self.ka = [None] * (2 * N); self.fl = [''] * (2 * N); self.has = [False] * (2 * N)
        for src in ([rows_prev] if rows_prev is not None else []) + [rows]:                # M:r3_rows_of_D_minus_1
            for r in src:
                if r[0] != who:
                    continue                                                                # M:r1_per_who
                k = (r[1] - self.d0) // MIN + N
                if (r[1] - self.d0) % MIN or not 0 <= k < 2 * N:
                    raise ValueError('a row off the minute grid of D-1 and D: %r' % (r,))
                self.has[k] = True; self.val[k] = exact(r[2]); self.rs[k] = r[5]; self.st[k] = bool(r[4])
                self.ka[k] = r[3]; self.fl[k] = r[6] or ''
        self.ok = [self.has[k] and self.val[k] is not None for k in range(2 * N)]

    def slot(self, P):
        return (P - self.d0) // MIN + N

    def as_of(self, k):
        return self.d0 + (k - N) * MIN


def whos(rows):
    seen = []
    for r in rows:
        if r[0] not in seen:
            seen.append(r[0])
    return seen


def row(who, P, value, ka, stale, reason, flags):
    if value is None:
        return (who, P, None, P, bool(stale), reason, '')                                   # M:empty_no_flag
    return (who, P, value, ka, False, None, flags)


def manifest(name, *texts):
    return 'INPUT=%s\n' % name + ''.join(t for t in texts if t)


def stamp_rows(producer_files, name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row through prod_stamper_v2: source = the manifest (the input name and the input producer's files)"""
    src = [('SOURCE_SHAPE_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, producer_files, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]


_MAP = {}


def a1_setting(name):
    """the A1 setting of a test input: REST_CLASSES_V1 input -> input_resolved, then SETTINGS_A1_V2 old_names"""
    if not _MAP:
        res = {}
        for l in open(os.path.join(REG, 'REST_CLASSES_V1.tsv')):
            f = l.rstrip('\n').split('\t')
            if len(f) > 8 and f[2] == 'shape':
                res[f[6]] = f[7]
        a1 = [r for r in csv.DictReader((l for l in open(os.path.join(REG, 'SETTINGS_A1_V2.tsv')) if not l.startswith('#')), delimiter='\t')]
        for inp, rv in res.items():
            for s in a1:
                if rv in s['old_names'].split(';'):
                    _MAP[inp] = (s['setting'], s['scope'], s['window_ends_at'])
    return _MAP[name]


def minute_rows(rows):
    """edition 3: the rows on the minute ends (as_of a whole minute); A1 edition 5's 5 s and 30 s rows (CARD_A1_V5.md rule 17) left out,
    as the shapes read A1's day rows at the minute ends only (Series refuses a row off the minute grid)"""
    return [r for r in rows if r[1] % MIN == 0]


def a1_rows(name, D, prev=True, **kw):
    """the day rows of a test input (A1's day() of D, and of D-1 when prev): (rows, rows_prev, manifest text)"""
    import edition_loader_v1 as EL
    A = EL.load('A1')                                                                       # edition 3: A1 through the one loader
    sid = a1_setting(name)[0]
    out, man = A.day(D, **kw)
    rp, manp = (A.day(shift(D, -1), **kw) if prev else (None, ''))
    return minute_rows(out[sid]), (minute_rows(rp[sid]) if prev else None), manifest(name, man, manp)   # edition 3: the minute ends


def a1_fire(name, e_us, coin, **kw):
    """the read of a test input at the moment e (A1's at()): the row of the coin (a coin input) or the market"""
    import edition_loader_v1 as EL
    A = EL.load('A1')                                                                       # edition 3: A1 through the one loader
    sid = a1_setting(name)[0]
    got, man = A.at(e_us, coin=coin, **kw)
    return got.get(sid), man
