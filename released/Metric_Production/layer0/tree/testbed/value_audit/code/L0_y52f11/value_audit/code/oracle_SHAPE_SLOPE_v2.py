#!/usr/bin/env python3
"""oracle_SHAPE_SLOPE_v2.py (A1E for the JUDGE, 6 Oct 2026, board 2f). PAPER F258. = oracle_SHAPE_SLOPE_v1.py (d862a086b7f798d5)
with A1's reading of A1's card edition 4 (CARD_A1_V4.md rule 16; oracle_A1_v2.py 9bb5a25e5da79fe3, whose a1() leaves rule 16 to the
caller): an empty A1 input point is also stale when the whole market's liquidation stream is silent over T at its moment
(oracle_A1_v2.silent; the moment is the minute end e of the point, or the fire x for a fire-second input read at a fire; T the
market_silence_s of registers/SETTINGS_A1_V3.tsv), since the shape cards pass an empty input's stale through (SLOPE rule 4); the
layer for TURN, BURST, TENURE and PCTL24H (their readings take A1 only through point() and fire_point()); nothing else changed.
EDITION 1:
oracle_SHAPE_SLOPE_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF CARD_SHAPE_SLOPE_V1
on a planted input: the answer of a SLOPE setting (2, 5, 15 or 60 minutes) for a coin or the market, at m or at a fire, with its flags,
known_at, stale and the variant V-ENDTOEND. Written from the card only, never from the producer. The input is read through A1's own
independent reading (oracle_A1_v1.a1(), its plant grammar) or from a series given straight to the shape. It also holds THE INPUT READING
LAYER of the other four shape readings (TURN, BURST, TENURE, PCTL24H): parse(), point(), fire_point(), r6().
THE PLANT: A1's grammar (oracle_A1_v1.py docstring), items separated by ';', times in seconds from the minute end m, plus:
 in:<input>                 the input, one of the 8 test inputs of the card's part 2 (default ef_dl_liq_min_usd, A1 S12, the market)
 mins:<COIN>:<sell|buy>:<v..>  one A1 row in each of the minutes ending at m - (n-1) min, ..., m (n values, the last at m): the row of the
                            minute ending at m - k min is stamped at -60k - 2 s, received at its stamp, price 1, amount v (dollars v);
                            a v of 0 plants no row. Expanded into A1 liq: items (ids m<COIN><side><k>)
 series:<v..>               no A1: the input's values at the minute ends m - (n-1) min, ..., m given straight to the shape; a value is a
                            number or E-<REASON> (empty; stale when TRADES_HOLE or THIN_FEED); known_at = its own minute end; no flags;
                            every other minute end has no row. The who is BTC (a coin input) or MARKET (a market input)
 fire:<v>                   with series: the input's read at the fire (a fire-second input), known_at = the fire
 prev:none                  the input's rows of D-1 are not given to the shape
READING NOTES: the A1 reading is asked at a minute end e (a multiple of 60 s from m) with its own setting blanks; a coin input with no
roster file gives no row (A1's day call has no coin rows then); a minute end at or after 24:00 of D, or before 00:00 of D-1, has no row."""
from fractions import Fraction
import csv, os
import oracle_A1_v2 as O1
_A1S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'registers', 'SETTINGS_A1_V3.tsv')
_T = {float(r['market_silence_s']) for r in csv.DictReader((l for l in open(_A1S) if not l.startswith('#')), delimiter='\t')}
assert len(_T) == 1, _T
T16 = _T.pop()          # A1 rule 16: the market's liquidation silence that makes every A1 value stale
INPUTS = {'ef_liq_long_5s': ('long', 5, 'coin', 'fire second'), 'ef_liq_short_5s': ('short', 5, 'coin', 'fire second'),
          'ef_liq_long_30s': ('long', 30, 'coin', 'fire second'), 'ef_liq_short_30s': ('short', 30, 'coin', 'fire second'),
          'ef_liq_long_60s': ('long', 60, 'coin', 'fire second'), 'ef_liq_short_60s': ('short', 60, 'coin', 'fire second'),
          'ef_dl_liq_min_usd': ('long', 60, 'market', 'minute end'), 'ef_dl_liq_min_short_usd': ('short', 60, 'market', 'minute end')}
DEFAULT_IN = 'ef_dl_liq_min_usd'
STALE = ('TRADES_HOLE', 'THIN_FEED')


def pv(x):
    x = x.strip()
    if x.startswith('E-'):
        assert x[2:].replace('_', '').isalpha() and x[2:].isupper()
        return ('E', x[2:])
    return Fraction(x)


def parse(plant):
    """the plant -> A1's parsed plant with the shape items under 'sh'; items that do not parse go to 'bad'"""
    a1, sh, bad = [], dict(inp=DEFAULT_IN, series=None, fire=None, prev=True), []
    for it in [x.strip() for x in plant.split(';') if x.strip()]:
        f = it.split(':')
        try:
            if f[0] == 'in':
                assert len(f) == 2 and f[1] in INPUTS
                sh['inp'] = f[1]
            elif f[0] == 'mins':
                assert len(f) == 4 and f[2] in ('sell', 'buy')
                vals = f[3].split(',')
                for i, v in enumerate(vals):
                    k = len(vals) - 1 - i
                    assert Fraction(v) >= 0
                    if Fraction(v) > 0:
                        a1.append('liq:m%s%s%d:%s:T:%d:%s:1:%s' % (f[1], f[2], k, f[1], -60 * k - 2, f[2], v))
            elif f[0] == 'series':
                assert len(f) == 2
                sh['series'] = [pv(x) for x in f[1].split(',')]
            elif f[0] == 'fire':
                assert len(f) == 2
                sh['fire'] = pv(f[1])
            elif f[0] == 'prev':
                assert len(f) == 2 and f[1] == 'none'
                sh['prev'] = False
            else:
                a1.append(it)
        except (IndexError, ValueError, AssertionError, ZeroDivisionError):
            bad.append(it)
    P = O1.parse('; '.join(a1))
    P['sh'] = sh; P['bad'] = P['bad'] + bad; P['a1plant'] = '; '.join(a1)
    return P


def scope(P):
    return INPUTS[P['sh']['inp']][2]


def who_of(P, coin=None):
    return (coin or (P['roster'] or ['BTC'])[0]) if scope(P) == 'coin' else 'MARKET'


def point(P, who, e):
    """the input's row at the minute end e (seconds from m): None when there is no row, else
    (value Fraction or None, reason or None, known_at in seconds from m, stale, flags tuple)"""
    sh = P['sh']; s = O1.mclock(P) * 60 + e
    if s >= 86400 or s < -86400 or (s < 0 and not sh['prev']):
        return None
    if sh['series'] is not None:
        k = int(-e) // 60
        if e > 0 or k >= len(sh['series']):
            return None
        v = sh['series'][len(sh['series']) - 1 - k]
        return (None, v[1], float(e), v[1] in STALE, ()) if isinstance(v, tuple) else (v, None, float(e), False, ())
    side, W, sc, end = INPUTS[sh['inp']]
    if sc == 'coin':
        if not P['roster']:
            return None
        r = O1.a1(P, side, W, 'coin', e, coin=who, end=end)
        val, fl, ka, st = r[0], r[2], r[3], r[4]
    else:
        r = O1.a1(P, side, W, 'market', e)
        val, fl, ka, st = r[0], r[1], r[2], r[3]
    if val.startswith('EMPTY:'):
        return (None, val[6:], float(e), bool(st) or O1.silent(P, float(e), T16), ())
    return (Fraction(int(val)), None, float(ka), False, tuple(sorted(fl)))


def fire_point(P, who, x):
    """the input's read at the fire x seconds after m: (point, tau) where tau = its moment (x for a fire-second input, 0 = m for a
    minute-end input, the last full minute)"""
    sh = P['sh']; side, W, sc, end = INPUTS[sh['inp']]
    if end == 'minute end' or x == 0:
        return point(P, who, 0.0), 0.0
    if sh['series'] is not None:
        v = sh['fire']
        if v is None:
            return None, x
        return ((None, v[1], float(x), v[1] in STALE, ()) if isinstance(v, tuple) else (v, None, float(x), False, ())), x
    if not P['roster']:
        return None, x
    r = O1.a1(P, side, W, 'coin', x, coin=who, end=end)
    if r[0].startswith('EMPTY:'):
        return (None, r[0][6:], float(x), bool(r[4]) or O1.silent(P, float(x), T16), ()), x
    return (Fraction(int(r[0])), None, float(r[3]), False, tuple(sorted(r[2]))), x


def r6(q):
    """a Fraction rounded once, half away from 0, to 6 decimals, shown without trailing zeros"""
    neg = q < 0; n = abs(q) * 10 ** 6; i = n.numerator // n.denominator
    if n - i >= Fraction(1, 2):
        i += 1
    if i == 0:
        return '0'
    s = str(i).rjust(7, '0'); ip, fp = s[:-6], s[-6:].rstrip('0')
    return ('-' if neg else '') + ip + ('.' + fp if fp else '')


def at_seconds(at):
    return 0.0 if at == 'm' else float(at.split('+')[1])


def ls_slope(ys):
    """the least-squares slope of ys against 0, 1, ..., n-1 (textbook form, exact)"""
    n = len(ys); tb = Fraction(n - 1, 2); yb = sum(ys, Fraction(0)) / n
    return sum(((j - tb) * (y - yb) for j, y in enumerate(ys)), Fraction(0)) / sum(((j - tb) ** 2 for j in range(n)), Fraction(0))


def window(P, who, w, m0):
    """the w + 1 points of the window ending at the minute end m0 (oldest first), card rule 2"""
    return [point(P, who, m0 - 60.0 * (w - j)) for j in range(w + 1)]


def slope_value(pts):
    """(value, flags, known_at, stale, end-points value) of card rules 4 to 10 and 14 on the w + 1 points; None when the newest has no row"""
    new = pts[-1]
    if new is None:
        return None
    if new[0] is None:
        e = 'EMPTY:' + new[1]
        return e, [], new[2], new[3], e
    if any(p is None or p[0] is None for p in pts[:-1]):
        return 'EMPTY:FEW_POINTS', [], None, False, 'EMPTY:FEW_POINTS'          # known_at: as_of (the caller's)
    ys = [p[0] for p in pts]; w = len(ys) - 1
    return r6(ls_slope(ys)), list(new[4]), max(p[2] for p in pts), False, r6((ys[-1] - ys[0]) / w)


def answer(P, s, at='m', coin=None):
    """the answer of SLOPE setting s (a SETTINGS_SHAPE_SLOPE row) at 'at' (m or fire+<s>): dict(value, flags, known_at, stale, variants)"""
    if P['bad']:
        return None
    if any(v == 'changed' for v in P['files'].values()):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})
    w = int(s['window_min']); who = who_of(P, coin); m0 = 0.0          # a fire under 60 s after m reads the minute end m (rule 12)
    r = slope_value(window(P, who, w, m0))
    if r is None:
        return dict(value='NO ROW', flags=[], known_at=None, stale=None, variants={})
    v, fl, ka, st, e2e = r
    return dict(value=v, flags=sorted(fl), known_at=m0 if ka is None else ka, stale=st, variants={'V-ENDTOEND': e2e})


def row_point(r):
    """a producer row (A1's form) -> the reading's point, its value exact (for T3 on real rows)"""
    who, P, v, ka, st, rs, fl = r
    if v is None:
        return (None, rs, P, bool(st), ())
    return (Fraction(v) if isinstance(v, int) else Fraction(str(v)), None, ka, False, tuple(sorted(x for x in (fl or '').split(',') if x)))


def index(rows, rows_prev):
    return {(r[0], r[1]): row_point(r) for r in list(rows_prev or []) + list(rows)}


def real_answer(ix, who, w, P):
    """SLOPE_w at the minute end P (microseconds) on real rows: (value, flags, known_at_us, stale, end points value)"""
    v, fl, ka, st, e2e = slope_value([ix.get((who, P - (w - j) * 60000000)) for j in range(w + 1)])
    return v, sorted(fl), P if ka is None else ka, st, e2e
