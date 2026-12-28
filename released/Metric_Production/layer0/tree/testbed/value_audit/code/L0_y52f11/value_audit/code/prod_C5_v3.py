#!/usr/bin/env python3
"""prod_C5_v3.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 3 = edition 2 (prod_C5_v2.py f6016a35952b55bd) with ONLY its
producer import through the one loader (code/edition_loader_v1.py: the newest row of registers/PRODUCER_EDITIONS.tsv, sha16 checked; FOR ARC
20:08:44Z (2) and (3), FOR ARC 21:01:05Z): C1 is the edition in force, never prod_C1_v2 by name (registers/EDITION_IMPORTS_AUDIT_V1.tsv
7e465c01420c04a8, C5 rows). Every rule, value, setting and name unchanged. EDITION 2 FOLLOWS.
prod_C5_v2.py (P1A for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 2 = prod_C5_v1.py 6c33aea7bb2206cd with the owner's ruling 5 of 5 Oct 2026 (rows 65 to
68): S10 EF.ef_tide_fix is E:30's tide rule on the roster's 15-minute moves (C1 S12) with BTC out at the fire second (a settings row:
SETTINGS_C5_V3.tsv; rule 2 now leaves BTC out of S04, S08 and S10); S11, S12 and S13 are dropped with their rules 12 and 13 (the kinds
tide_multi and sync, their lines removed); built on C1's edition 2, prod_C1_v2.py (the rules of prod_C1_v1.py). STEP 2 (build): THE PRODUCER
OF C5 market_breadth, written from its card registers/CARD_C5_V4.md (part 3, rules 1 to 11 and 14 to 19) and its settings
registers/SETTINGS_C5_V3.tsv (10 settings; the 4 cluster metrics are not built here, O1), nothing else. Built on C1 price_return (prod_C1_v2.py): it reads only C1's rows, handed in as an argument
(c1=(rows, manifest)) at every point it needs; it runs C1 itself only when none is handed in.
  day(D, c1=None)          every setting at the 1,440 minute ends of D, for the market, with <setting>.quotes_off, <setting>.strict_off
                           and <setting>.coverage beside; c1 = c1_points(points_of_day(D)): C1's rows at the minute ends of D and 30 min
                           before each
  at(e_us, coin, c1=None)  the read at a moment e: a minute-end setting gives the last full minute, with <setting>.fire_second_off
                           beside; a fire-second setting the windows ending at e; c1 = c1_points(points_at(e_us))
A row is (MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags). Every rule is one line marked '# M:r<n>_<name>'.
No clock, no randomness, no file written."""
import csv, datetime, hashlib, math, os, sys
from decimal import Decimal
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import edition_loader_v1 as EL
C1 = EL.load('C1')                                                                        # edition 3: C1 through the loader
import prod_stamper_v2 as ST
US, MIN = C1.US, C1.MIN
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_C5_V3.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
STALE_REASONS = {'BOOK_HOLE'}
STALE_S = 30
BACK = 1800 * US                                                                           # M:r1_thirty_minutes_before
FLOOR = Fraction(3, 5)                                                                     # M:r8_r11_point_six
C1_OF = {'60': 'S10', '300': 'S11', '900': 'S12', '3600': 'S13', '86400': 'S14'}
PRODUCER = [os.path.abspath(__file__)] + C1.PRODUCER + [SETTINGS]


def show(fr, places):
    """rule 14: once, a tie away from 0, never -0"""
    n, d = fr.numerator * 10 ** places, fr.denominator
    q = (2 * abs(n) + d) // (2 * d)                                                         # M:r14_round_once_tie_away
    return Decimal(q if n >= 0 else -q).scaleb(-places)


def show_root(sq, places):
    """rule 14: the square root of the exact square sq, rounded to places (a tie up)"""
    num, den = sq.numerator * 10 ** (2 * places), sq.denominator
    q = math.isqrt(num // den)
    if (2 * q + 1) ** 2 * den <= 4 * num:
        q += 1                                                                              # M:r14_root_from_its_square
    return Decimal(q).scaleb(-places)


def common(rs):
    s = set(rs)
    return s.pop() if len(s) == 1 else 'ALL_COINS_EMPTY'                                   # M:r15_common_reason


class C1Rows:
    """C1's rows indexed by (name, coin, as_of): get() -> (Fraction or None, reason, known_at, stale)"""

    def __init__(self, rows):
        self.ix = {(name, r[0], r[1]): r for name, rs in rows.items() if name.split('.')[0] in C1_OF.values() for r in rs}

    def get(self, sid, who, S, P):
        r = self.ix.get((sid if S == 'B' else sid + '.quotes_off', who, P))
        if r is None:
            return (None, 'NO_ROSTER', P, False)
        if r[2] is None:
            return (None, r[5], P, bool(r[4]))                                              # M:r1_c1_as_given
        return (Fraction(r[2]), None, r[3], False)


def coins_of(s, ro):
    return [c for c in ro if c != 'BTC'] if s['coins'] == 'roster but BTC' else list(ro)   # M:r2_btc_out_s04_s08_s10


def gather(X, coins, sid, S, P):
    got = [(c, X.get(sid, c, S, P)) for c in coins]
    return [(c, g) for c, g in got if g[1] is None], [(c, g) for c, g in got if g[1] is not None]   # M:r2_left_out_without_value


def empty(left):
    rs = common(g[1] for c, g in left)
    return dict(v=None, rs=rs, st=bool(left) and all(g[1] in STALE_REASONS for c, g in left), cov=0, strict=rs)   # M:r15_stale_some_left_out_all_holes


def done(v, cnt, left, kas=()):
    return dict(v=v, rs=None, st=False, ka=max([g[2] for c, g in cnt] + list(kas)), cov=len(cnt),
                strict=common(g[1] for c, g in left) if left else None)                   # M:r18_strict_and_coverage


def tide(cnt):
    n = len(cnt); up = sum(1 for c, g in cnt if g[0] > 0); dn = sum(1 for c, g in cnt if g[0] < 0)
    if Fraction(up, n) >= FLOOR:
        return Fraction(up, n)                                                              # M:r11_up_side_at_sixty
    if Fraction(dn, n) >= FLOOR:
        return -Fraction(dn, n)                                                             # M:r11_down_side_at_sixty
    return Fraction(0)


def avg_ranks(vals):
    """rank of each value: 1 + (values smaller) + (equal values other than itself) / 2"""
    return [1 + sum(1 for w in vals if w < v) + Fraction(sum(1 for w in vals if w == v) - 1, 2) for v in vals]   # M:r9_average_rank


def compute(s, ro, X, S, P):
    """one setting at the point P on C1's values X: dict(v Decimal or None, rs, st, ka, cov, strict)"""
    if not ro:
        return dict(v=None, rs='NO_ROSTER', st=False, cov=0, strict='NO_ROSTER')            # M:r15_no_roster
    kind, places = s['value'], int(s['places']); coins = coins_of(s, ro)
    if kind == 'rotation':
        a, la = gather(X, coins, 'S12', S, P); b, lb = gather(X, coins, 'S12', S, P - BACK)   # M:r9_now_and_thirty_minutes_before
        bb = dict(b); both = [(c, g, bb[c]) for c, g in a if c in bb]
        left = [(c, g) for c, g in la] + [(c, g) for c, g in lb if c not in dict(la)]
        if not both:
            return empty(left)
        strict = common(g[1] for c, g in left) if left else None
        x = avg_ranks([g[0] for c, g, h in both]); y = avg_ranks([h[0] for c, g, h in both])
        n = len(both); sx, sy = sum(x), sum(y)
        cxy = n * sum(p * q for p, q in zip(x, y)) - sx * sy                                # M:r9_pearson_of_ranks
        vx = n * sum(p * p for p in x) - sx * sx; vy = n * sum(q * q for q in y) - sy * sy
        if n < 2 or vx == 0 or vy == 0:
            return dict(v=None, rs='NO_SPREAD', st=False, cov=n, strict=strict or 'NO_SPREAD')   # M:r9_no_spread
        r = show_root(cxy * cxy / (vx * vy), places)
        return dict(v=-r if cxy < 0 else r, rs=None, st=False, ka=max(max(g[2], h[2]) for c, g, h in both), cov=n, strict=strict)
    if kind == 'd_up_share':
        u = dict(s, value='up_share'); now, then = compute(u, ro, X, S, P), compute(u, ro, X, S, P - BACK)   # M:r10_now_less_before
        for o in (now, then):
            if o['rs'] is not None:
                return dict(v=None, rs=o['rs'], st=o['st'], cov=now['cov'], strict=o['rs'])  # M:r10_later_reason_first
        return dict(v=show(Fraction(now['v']) - Fraction(then['v']), places), rs=None, st=False, ka=max(now['ka'], then['ka']),
                    cov=now['cov'], strict=now['strict'] or then['strict'])
    cnt, left = gather(X, coins, s['input'], S, P)
    if not cnt:
        return empty(left)
    vals = [g[0] for c, g in cnt]; n = len(vals)
    up = sum(1 for v in vals if v > 0); dn = sum(1 for v in vals if v < 0)                 # M:r3_up_down_flat
    if kind == 'breadth':
        return done(show(Fraction(max(up, dn), n), places), cnt, left)                     # M:r4_larger_share
    if kind in ('sd_fraction', 'sd_points'):
        var = (n * sum(v * v for v in vals) - sum(vals) ** 2) / (n * n)                    # M:r5_population_variance
        return done(show_root(var / (10_000 if kind == 'sd_fraction' else 1), places), cnt, left)   # M:r5_as_a_fraction M:r6_in_points
    if kind == 'up_share':
        return done(show(Fraction(up, n), places), cnt, left)                              # M:r7_share_up
    if kind == 'part_up':
        return done(show(Fraction(sum(1 for v in vals if v >= FLOOR), n), places), cnt, left)   # M:r8_at_or_over
    if kind == 'part_dn':
        return done(show(Fraction(sum(1 for v in vals if v <= -FLOOR), n), places), cnt, left)  # M:r8_at_or_under
    if kind == 'tide':
        return done(show(tide(cnt), places), cnt, left)
    raise ValueError(kind)


def roster_coins(D, forensics=PT.FOR):
    ro = C1.roster(D, forensics)                                                            # M:r2_roster_through_c1
    return [c for c, s in ro[2]] if ro else []


def points_of_day(D):
    d0 = C1.day_start(D); ends = [d0 + k * MIN for k in range(1440)]
    return ends, sorted(set(ends) | {x - BACK for x in ends})


def points_at(e_us):
    D = C1.day_of(e_us); d0 = C1.day_start(D); m_r = e_us - (e_us - d0) % MIN               # M:r17_last_full_minute
    return [m_r, e_us], sorted({m_r, e_us, m_r - BACK, e_us - BACK})


def c1_points(points, D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """C1's rows of every roster coin at the points (C1's own rows; a changed file stops C1, rule 19)"""
    ro = C1.roster(D, forensics); got, files, rcoins = C1._run(points, ro, store, packs, workers, expected)
    return C1._rows(points, ro, got, rcoins), C1.manifest(ro, files)[0]


def row(P, o):
    if o['rs'] is not None:
        return ('MARKET', P, None, P, bool(o['st']), o['rs'], '')
    return ('MARKET', P, o['v'], o['ka'], False, None, '')                                 # M:r16_known_at_latest


def side_rows(P, o):
    strict = ('MARKET', P, None, P, False, o['strict'], '') if o['strict'] else row(P, o)
    return strict, ('MARKET', P, o['cov'], P, False, None, '')


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, c1=None):
    """every setting at the 1,440 minute ends of D: ({name: [row]}, manifest text)"""
    ends, pts = points_of_day(D)
    rows, man = c1 or c1_points(pts, D, store, packs, forensics, workers, expected)
    X = C1Rows(rows); ro = roster_coins(D, forensics); out = {}
    for s in SET:
        sid = s['setting']
        for S, name in (('B', sid), ('Q', sid + '.quotes_off')):                            # M:r18_quotes_variant
            for P in ends:
                o = compute(s, ro, X, S, P)
                out.setdefault(name, []).append(row(P, o))
                if S == 'B':
                    st, cv = side_rows(P, o)
                    out.setdefault(sid + '.strict_off', []).append(st); out.setdefault(sid + '.coverage', []).append(cv)
    return out, man


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, c1=None):
    """the read at the moment e: ({name: row}, manifest text); the market's rows whatever coin is named"""
    D = C1.day_of(e_us); (m_r, e), pts = points_at(e_us)
    rows, man = c1 or c1_points(pts, D, store, packs, forensics, workers, expected)
    X = C1Rows(rows); ro = roster_coins(D, forensics); out = {}
    for s in SET:
        sid = s['setting']; fire = s['window_ends_at'] == 'fire second'
        for S, name in (('B', sid), ('Q', sid + '.quotes_off')):
            P = e if fire else m_r                                                          # M:r17_fire_second_or_last_minute
            o = compute(s, ro, X, S, P); out[name] = row(P, o)
            if S == 'B':
                out[sid + '.strict_off'], out[sid + '.coverage'] = side_rows(P, o)
            if not fire:
                out[name + '.fire_second_off' if S == 'Q' else sid + '.fire_second_off'] = row(e, compute(s, ro, X, S, e))   # M:r17_fire_second_variant
    return out, man


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row through the stamper; source = C1's manifest, by name and sha16"""
    src = [('SOURCE_C5_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), None if v is None else str(v), PRODUCER, src, P, ka, entry_us, STALE_S, st, rs,
                     [x for x in fl.split(',') if x]) for who, P, v, ka, st, rs, fl in rows]


if __name__ == '__main__':
    import time
    t0 = time.time(); D = sys.argv[1]; ends, pts = points_of_day(D)
    c1 = c1_points(pts, D, workers=int(sys.argv[2]) if len(sys.argv) > 2 else 1); t1 = time.time()
    out, man = day(D, c1=c1)
    print('C5', D, sum(len(v) for v in out.values()), 'rows; C1 %.1f s, C5 %.1f s' % (t1 - t0, time.time() - t1))
