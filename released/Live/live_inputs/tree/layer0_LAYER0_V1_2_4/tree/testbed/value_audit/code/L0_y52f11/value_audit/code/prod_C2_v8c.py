#!/usr/bin/env python3
# prod_C2_v8c.py: C2 EDITION 8's CORE (ARCH, 11 Oct 2026, PAPER F258) = prod_C2_v5.py 63cd8350ba5cef9c with the lines marked C2V8_LINEAR  # C2V8_LINEAR
# added (the module's end, before __main__): compute() gives edition 5's answers with the basket once per (setting, variant, point) and  # C2V8_LINEAR
# rule 5's share from one count over the roster per (input, variant, point). Without the marked lines it is prod_C2_v5.py byte for byte.  # C2V8_LINEAR
"""prod_C2_v5.py (LYD for the JUDGE, 6 Oct 2026, board gL, FOR LYD 21:42:06Z: IMPORT-ONLY EDITION 5 = prod_C2_v3.py da1607c49d784855 with ONLY its producer import through code/edition_loader_v1.py, C1 = EL.load('C1') for prod_C1_v2; no rule, line or name changed; what it uses of C1 (roster, day_start, day_of, shift, MIN, US, manifest) is the same code in prod_C1_v2 and prod_C1_v4, and C1 v4 keeps the 1,440 minute-end rows of S10, S12, S13, S15, S18 as edition 3 gives them, CARD_C1_V10 rule 18). Edition 3: prod_C2_v3.py (P1A for the JUDGE, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (ca4e8fdef4b8e4d8) for CARD_C2_V4.md (the owner's ruling 5 of
5 Oct 2026 keeps EF.ef_ll_catchup as S01, BTC's 60 s return less the coin's at the fire second) on C1's edition 2, prod_C1_v2.py (the rules of
prod_C1_v1.py); no rule changed. EDITION 2 = edition 1 (prod_C2_v1.py) with an empty market value
stale only when some coin was left out and every one is BOOK_HOLE (CARD_C2_V2 rule 11; edition 1 was stale with no coin at all). STEP 2 (build): THE PRODUCER OF C2 relative_return, written from its
card registers/CARD_C2_V4.md (part 3, rules 1 to 15, the rules of CARD_C2_V2.md) and its settings registers/SETTINGS_C2_V1.tsv (10 settings), nothing else. Built on
C1 price_return (prod_C1_v2.py): it reads no stream, only C1's rows, handed in as an argument (c1=(rows, manifest)); it runs C1 itself
only when none is handed in.
  day(D, c1=None)          every setting at the 1,440 minute ends of D, per roster coin (S01, S04 to S07) and for the market (S02, S03,
                           S08 to S10), with <setting>.quotes_off beside and, for the market, <setting>.strict_off and <setting>.coverage;
                           c1 = prod_C1_v2.day(D)
  at(e_us, coin, c1=None)  the read at a moment e: a minute-end setting gives the last full minute, with the same rules on C1's values
                           at e beside (<setting>.fire_second_off); S01 gives the window ending at e; c1 = c1_points(e_us): C1's rows of
                           every roster coin at the last full minute and at e
A row is (coin or MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags); a value is a Decimal of 6 decimals at most.
Every rule is one line marked '# M:r<n>_<name>' (n = the card's rule number). No clock, no randomness, no file written."""
import csv, datetime, hashlib, os, sys
from decimal import Decimal
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import edition_loader_v1 as EL; C1 = EL.load('C1')  # edition 5: C1 through the loader (code/edition_loader_v1.py)
import prod_stamper_v2 as ST
US, MIN = C1.US, C1.MIN
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_C2_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
STALE_REASONS = {'BOOK_HOLE'}
STALE_S = 30
HALF = Fraction(1, 2)
BASKET_OF = {'S02': 'S12', 'S03': 'S13'}                                                   # M:r3_basket_inputs
RESID = {'S04': ('S12', 'S02'), 'S05': ('S13', 'S03')}                                    # M:r4_residual_inputs
SAME = {'S06': 'S12', 'S07': 'S13'}                                                        # M:r5_share_inputs
PRODUCER = [os.path.abspath(__file__)] + C1.PRODUCER + [SETTINGS]


def q6(fr):
    """rule 10: once, to 6 decimals, a tie away from 0; never -0"""
    n, d = fr.numerator * 10 ** 6, fr.denominator
    q = (2 * abs(n) + d) // (2 * d)                                                         # M:r10_round_once_tie_away
    return Decimal(q if n >= 0 else -q).scaleb(-6)


def middle(vals):
    v = sorted(vals); n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2                         # M:r3_median_mean_of_two_middle


def common(rs):
    s = set(rs)
    return s.pop() if len(s) == 1 else 'ALL_COINS_EMPTY'                                   # M:r11_common_reason


class C1Rows:
    """C1's rows indexed by (name, who, as_of): get() -> (Fraction or None, reason, known_at, stale)"""

    def __init__(self, rows):
        self.ix = {(name, r[0], r[1]): r for name, rs in rows.items() for r in rs}

    def get(self, sid, who, S, P):
        r = self.ix.get((sid if S == 'B' else sid + '.quotes_off', who, P))
        if r is None:
            return (None, 'NO_ROSTER', P, False)
        if r[2] is None:
            return (None, r[5], P, bool(r[4]))                                              # M:r1_c1_as_given
        return (Fraction(r[2]), None, r[3], False)


def others_of(ro, coin):
    return [c for c in ro if c != coin]                                                    # M:r5_the_coin_out


def alts_of(ro):
    return [c for c in ro if c != 'BTC']                                                   # M:r6_btc_never_one_of_the_coins


def _market(vals, value):
    """rules 3, 7 to 9, 11, 14: vals = {coin: get()}; (value, known_at, reason, stale, coverage, strict reason)"""
    cnt = {c: g for c, g in vals.items() if g[1] is None}; left = [g for g in vals.values() if g[1] is not None]
    if not cnt:
        rs = common(g[1] for g in left)
        return None, None, rs, bool(left) and all(g[1] in STALE_REASONS for g in left), 0, rs   # M:r11_market_empty
    return value(cnt), max(g[2] for g in cnt.values()), None, False, len(cnt), (common(g[1] for g in left) if left else None)   # M:r14_strict_coverage


def compute(sid, coin, ro, X, S, P):
    """one setting at the point P on C1's values X (C1Rows): (value Decimal or None, known_at, reason, stale, coverage, strict)"""
    if not ro:
        return None, P, 'NO_ROSTER', False, 0, 'NO_ROSTER'                                    # M:r11_no_roster
    if sid == 'S01':
        a, b = X.get('S10', coin, S, P), X.get('S15', 'BTC', S, P)                          # M:r2_inputs_coin_and_btc
        bad = next((g for g in (a, b) if g[1] is not None), None)                          # M:r11_coin_first_then_btc
        if bad:
            return None, P, bad[1], bad[1] in STALE_REASONS, None, None
        return q6(b[0] - a[0]), max(a[2], b[2]), None, False, None, None                   # M:r2_btc_less_coin
    if sid in BASKET_OF:
        v, ka, rs, st, cov, strict = _market({c: X.get(BASKET_OF[sid], c, S, P) for c in ro}, lambda c: q6(middle([g[0] for g in c.values()])))   # M:r3_basket_median
        return v, ka if v is not None else P, rs, st, cov, strict
    if sid in RESID:
        own, bsid = RESID[sid]; a = X.get(own, coin, S, P)
        if a[1] is not None:
            return None, P, a[1], a[1] in STALE_REASONS, None, None                        # M:r11_coin_input_first
        bv, bka, brs, bst, _, _ = compute(bsid, coin, ro, X, S, P)
        if brs is not None:
            return None, P, brs, bst, None, None                                            # M:r11_then_basket
        return q6(a[0] - Fraction(bv)), max(a[2], bka), None, False, None, None            # M:r4_coin_less_basket
    if sid in SAME:
        a = X.get(SAME[sid], coin, S, P)
        if a[1] is not None:
            return None, P, a[1], a[1] in STALE_REASONS, None, None
        if a[0] == 0:
            return None, P, 'NO_DIRECTION', False, None, None                               # M:r5_no_direction
        oth = {c: X.get(SAME[sid], c, S, P) for c in others_of(ro, coin)}
        cnt = {c: g for c, g in oth.items() if g[1] is None}; left = [g for g in oth.values() if g[1] is not None]
        if not cnt:
            return None, P, common(g[1] for g in left), bool(left) and all(g[1] in STALE_REASONS for g in left), None, None
        n = sum(1 for g in cnt.values() if (g[0] > 0 and a[0] > 0) or (g[0] < 0 and a[0] < 0))   # M:r5_same_sign_zero_never
        return q6(Fraction(n, len(cnt))), max([a[2]] + [g[2] for g in cnt.values()]), None, False, None, None
    b = X.get('S18', 'BTC', S, P)                                                           # M:r6_btc_reference
    if b[1] is not None:
        return None, P, b[1], b[1] in STALE_REASONS, 0, b[1]                                # M:r11_btc_reason
    alts = {c: X.get('S13', c, S, P) for c in alts_of(ro)}
    diff = lambda cnt: [g[0] - b[0] for g in cnt.values()]
    fn = {'S08': lambda cnt: q6(middle(diff(cnt))),                                          # M:r7_median_of_differences
          'S09': lambda cnt: q6(Fraction(sum(1 for d in diff(cnt) if abs(d) < HALF), len(cnt))),   # M:r8_under_half_a_point
          'S10': lambda cnt: q6(Fraction(sum(1 for d in diff(cnt) if d < 0), len(cnt)))}[sid]       # M:r9_under_btc
    v, ka, rs, st, cov, strict = _market(alts, fn)
    return v, (max(ka, b[2]) if v is not None else P), rs, st, cov, strict                 # M:r12_known_at_latest


def rows_at(X, ro, points):
    """{name: [row]} of every setting at every point, quotes beside, the market's strict and coverage"""
    out = {}
    for s in SET:
        sid = s['setting']; who_list = ro if s['scope'] == 'coin' else ['MARKET']
        for S, name in (('B', sid), ('Q', sid + '.quotes_off')):                            # M:r14_quotes_variant
            for who in who_list:
                for P in points:
                    v, ka, rs, st, cov, strict = compute(sid, who, ro, X, S, P)
                    out.setdefault(name, []).append((who, P, v, ka, st, rs, ''))
                    if s['scope'] == 'market' and S == 'B':
                        out.setdefault(sid + '.strict_off', []).append((who, P, None if strict else v, P if strict else ka, False, strict, ''))
                        out.setdefault(sid + '.coverage', []).append((who, P, cov, P, False, None, ''))
    return out


def roster_coins(D, forensics=PT.FOR):
    ro = C1.roster(D, forensics)                                                            # M:r1_roster_through_c1
    return [c for c, s in ro[2]] if ro else []


def c1_points(e_us, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """C1's rows of every roster coin, BTC and the market at the last full minute and at e (C1's own rows at two points)"""
    D = C1.day_of(e_us); d0 = C1.day_start(D); m_r = e_us - (e_us - d0) % MIN
    ro = C1.roster(D, forensics); pts = [m_r, e_us]
    got, files, rcoins = C1._run(pts, ro, store, packs, workers, expected)                  # M:r15_changed_file_stops
    return C1._rows(pts, ro, got, rcoins), C1.manifest(ro, files)[0]


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, c1=None):
    """every setting at the 1,440 minute ends of D: ({name: [row]}, manifest text); c1 = prod_C1_v2.day(D) when handed in"""
    rows, man = c1 or C1.day(D, store=store, packs=packs, forensics=forensics, workers=workers, expected=expected)
    d0 = C1.day_start(D); points = [d0 + k * MIN for k in range(1440)]
    return rows_at(C1Rows(rows), roster_coins(D, forensics), points), man


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, c1=None):
    """the read at the moment e for the coin named and the market: ({name: row}, manifest text)"""
    D = C1.day_of(e_us); d0 = C1.day_start(D); m_r = e_us - (e_us - d0) % MIN               # M:r13_last_full_minute
    rows, man = c1 or c1_points(e_us, store, packs, forensics, workers, expected)
    X = C1Rows(rows); ro = roster_coins(D, forensics); out = {}
    for s in SET:
        sid = s['setting']; who = coin if s['scope'] == 'coin' else 'MARKET'
        for S, name in (('B', sid), ('Q', sid + '.quotes_off')):
            if s['window_ends_at'] == 'fire second':
                v, ka, rs, st, cov, strict = compute(sid, who, ro, X, S, e_us)              # M:r13_fire_second_window
                out[name] = (who, e_us, v, ka, st, rs, '')
                continue
            v, ka, rs, st, cov, strict = compute(sid, who, ro, X, S, m_r)                   # M:r13_minute_end_record
            out[name] = (who, m_r, v, ka, st, rs, '')
            if s['scope'] == 'market' and S == 'B':
                out[sid + '.strict_off'] = (who, m_r, None if strict else v, m_r if strict else ka, False, strict, '')
                out[sid + '.coverage'] = (who, m_r, cov, m_r, False, None, '')
            f = compute(sid, who, ro, X, S, e_us)
            out[name + '.fire_second_off' if S == 'Q' else sid + '.fire_second_off'] = (who, e_us, f[0], f[1], f[3], f[2], '')   # M:r13_fire_second_variant
    return out, man


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row through the stamper; source = C1's manifest of the day, by name and sha16"""
    src = [('SOURCE_C2_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), None if v is None else str(v), PRODUCER, src, P, ka, entry_us, STALE_S, st, rs,
                     [x for x in fl.split(',') if x]) for who, P, v, ka, st, rs, fl in rows]


_compute_v5 = compute  # C2V8_LINEAR
  # C2V8_LINEAR
  # C2V8_LINEAR
def _memo(X, ro):  # C2V8_LINEAR
    """the memo of one C1Rows X and one roster list ro (a new roster object starts a new memo); its set when the coins are unique"""  # C2V8_LINEAR
    m = X.__dict__.get('_c2v8')  # C2V8_LINEAR
    if m is None or m[0] is not ro:  # C2V8_LINEAR
        s = set(ro)  # C2V8_LINEAR
        m = (ro, s if len(s) == len(ro) else None, {}); X.__dict__['_c2v8'] = m  # C2V8_LINEAR
    return m  # C2V8_LINEAR
  # C2V8_LINEAR
  # C2V8_LINEAR
def compute(sid, coin, ro, X, S, P):  # C2V8_LINEAR
    """edition 8: edition 5's compute() answers. The basket of S02 and S03 (rule 3) once per (setting, variant, point), as rule 4 reads it  # C2V8_LINEAR
    for every coin; rule 5's share (S06, S07) from one count over the roster per (input, variant, point): the coin is one of the counted,  # C2V8_LINEAR
    so the others counted are all the counted but it, and those of its sign all of its sign but it. Any other case: edition 5's compute()"""  # C2V8_LINEAR
    if not ro or (sid not in BASKET_OF and sid not in SAME):  # C2V8_LINEAR
        return _compute_v5(sid, coin, ro, X, S, P)  # C2V8_LINEAR
    ro_, rset, memo = _memo(X, ro)  # C2V8_LINEAR
    if sid in BASKET_OF:  # C2V8_LINEAR
        k = ('B', sid, S, P)  # C2V8_LINEAR
        if k not in memo:  # C2V8_LINEAR
            memo[k] = _compute_v5(sid, coin, ro, X, S, P)  # C2V8_LINEAR
        return memo[k]  # C2V8_LINEAR
    if rset is None or coin not in rset:  # C2V8_LINEAR
        return _compute_v5(sid, coin, ro, X, S, P)  # C2V8_LINEAR
    a = X.get(SAME[sid], coin, S, P)  # C2V8_LINEAR
    if a[1] is not None or a[0] == 0:  # C2V8_LINEAR
        return _compute_v5(sid, coin, ro, X, S, P)  # C2V8_LINEAR
    k = ('S', SAME[sid], S, P)  # C2V8_LINEAR
    if k not in memo:  # C2V8_LINEAR
        g = [X.get(SAME[sid], c, S, P) for c in ro]  # C2V8_LINEAR
        cnt = [x for x in g if x[1] is None]  # C2V8_LINEAR
        memo[k] = (len(cnt), sum(1 for x in cnt if x[0] > 0), sum(1 for x in cnt if x[0] < 0), max(x[2] for x in cnt),  # C2V8_LINEAR
                   tuple(x for x in g if x[1] is not None))  # C2V8_LINEAR
    n_all, pos, neg, kmax, left = memo[k]  # C2V8_LINEAR
    if n_all == 1:  # C2V8_LINEAR
        return None, P, common(x[1] for x in left), bool(left) and all(x[1] in STALE_REASONS for x in left), None, None  # C2V8_LINEAR
    return q6(Fraction((pos if a[0] > 0 else neg) - 1, n_all - 1)), kmax, None, False, None, None  # C2V8_LINEAR
  # C2V8_LINEAR
if __name__ == '__main__':
    import time
    t0 = time.time(); c1 = C1.day(sys.argv[1], workers=int(sys.argv[2]) if len(sys.argv) > 2 else 1); t1 = time.time()
    out, man = day(sys.argv[1], c1=c1)
    print('C2', sys.argv[1], sum(len(v) for v in out.values()), 'rows; C1 %.1f s, C2 %.1f s' % (t1 - t0, time.time() - t1))
