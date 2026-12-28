#!/usr/bin/env python3
"""prod_C9_v3.py (LYD for the JUDGE, 6 Oct 2026, board gL, FOR LYD 21:42:06Z: IMPORT-ONLY EDITION 3 = prod_C9_v1.py 5b29eefa9b6b374b with ONLY its producer import through code/edition_loader_v1.py, C13 = EL.load('C13'); no rule, line or name changed). Edition 1: prod_C9_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C9 range_register, written from its card
registers/CARD_C9_V1.md (16 rules, OPEN O1 and O2 as applied) and its settings registers/SETTINGS_C9_V1.tsv (30 settings for 51
metrics), nothing else. Built on C13 minute_price (prod_C13_v1.py): it takes C13's rows of D and D-1 as arguments and reads no file of its
own. Per roster coin at a minute end e and a window of W = 60, 120 or 240 minutes (C13's rows at e - (W - 1) x 60 s, ..., e): the width
pct, the width in dials (the dial: the median 120-minute width pct of the roster at e), the pos, the touches of the top and bottom tenth
(runs), the minutes since the high and the low; the market: the median pos, the median width dials, the tight share. Exact (integers),
each quotient and median rounded once to 12 decimal places, half up, a tie away from zero. No clock, no randomness, no file written.
  day(D, inputs=None)          every setting at the 1,440 minute ends of D, the coverage of S22 to S30 beside; inputs = {'C13': {D:
                               C13 day rows, D-1: C13 day rows}}; when None C9 calls prod_C13_v1.day for D and D-1 itself
  at(e_us, coin, inputs=None)  the read at a moment e: every setting at the last full minute, the windows ending at e, e - 60 s, ...
                               beside ('<setting>.fire_second_off'); C13's trades rows at those moments from C13's own Coin.trades_at
A row is (coin or MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags); value a Decimal or an int. stamp_rows()
gives the 8 stamps. Every rule is one line marked '# M:r<n>_<name>' (n = the card's rule number)."""
import csv, datetime, functools, hashlib, math, os, sys
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import edition_loader_v1 as EL; C13 = EL.load('C13')  # edition 3: C13 through the loader (code/edition_loader_v1.py)
import prod_stamper_v2 as ST
US = 1_000_000; MIN = 60 * US
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_C9_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
SPEC = {s['setting']: (s['quantity'], int(s['window_min']), s['scope']) for s in SET}
COIN_SETS = [s for s in SPEC if SPEC[s][2] == 'coin']; MKT_SETS = [s for s in SPEC if SPEC[s][2] == 'market']
WS = (60, 120, 240); DIAL_W = 120                                                     # M:r1_windows M:r6_dial_120
BAND = (1, 10)                                                                        # M:r7_edge_band_tenth
STALE_REASONS = {'TRADES_HOLE', 'THIN_FEED'}; STALE_S = 60; DEC = 12                  # M:r9_twelve_decimals
REFUSED = C13.REFUSED                                                                 # M:r15_checksum
PRODUCER = [os.path.abspath(__file__)] + C13.PRODUCER + [SETTINGS]


def ints(*xs):
    """Decimals -> integers on one scale (their ratios unchanged)"""
    e = min(min(x.as_tuple().exponent for x in xs), 0)
    return [int(x.scaleb(-e)) for x in xs]


def frac(n, d):
    """an exact quotient as (n, d), d > 0, reduced"""
    if d < 0:
        n, d = -n, -d
    g = math.gcd(n, d) or 1
    return n // g, d // g


def q12(x):
    """(n, d) rounded once to 12 decimal places, half up, a tie away from zero"""
    n, d = x; q, r = divmod(abs(n) * 10 ** DEC, d)
    if 2 * r >= d:
        q += 1                                                                        # M:r9_half_up_away_from_zero
    return Decimal(-q if n < 0 else q).scaleb(-DEC)


def cmp(a, b):
    return (a[0] * b[1] > b[0] * a[1]) - (a[0] * b[1] < b[0] * a[1])


def median(xs):
    s = sorted(xs, key=functools.cmp_to_key(cmp)); k = len(s)
    if k % 2:
        return s[k // 2]
    (a, b), (c, d) = s[k // 2 - 1], s[k // 2]
    return frac(a * d + c * b, 2 * b * d)                                             # M:r12_median_mean_of_two



def window(ser, coin):
    """rules 2 to 5, 7, 8, 10, 11 over a coin's window ser (oldest first, the last at e): a dict, or the reason C13 gives at e"""
    e, cur, rs, st = ser[-1]
    if cur is None:
        return dict(reason=rs, stale=st)                                              # M:r2_empty_at_e
    read = [(t, d) for t, d, r, s in ser if d is not None]
    hi = max(d[1] for t, d in read); lo = min(d[2] for t, d in read); cl = cur[0]    # M:r3_high_low
    fl = set().union(*(d[4] for t, d in read)) | ({'SHORT_WINDOW:' + coin} if len(read) < len(ser) else set())   # M:r2_short_window M:r10_flags
    a, b = ints(hi - lo, cl); width = frac(100 * a, b)                                # M:r4_width_pct
    pos = None if hi == lo else frac(*ints(cl - lo, hi - lo))                         # M:r5_pos
    tenth = (hi - lo).scaleb(-1) * BAND[0]; bh, bl = hi - tenth, lo + tenth
    th = tl = 0; inh = inl = False
    for t, d, r, s in ser:
        h = d is not None and d[1] >= bh; l_ = d is not None and d[2] <= bl          # M:r7_touch_band M:r7_skipped_ends_run
        th += 1 if h and not inh else 0; tl += 1 if l_ and not inl else 0            # M:r7_one_per_run
        inh, inl = h, l_
    msh = (e - max(t for t, d in read if d[1] == hi)) // MIN                          # M:r8_min_since_high
    msl = (e - max(t for t, d in read if d[2] == lo)) // MIN                          # M:r8_min_since_low
    return dict(reason=None, stale=False, width=width, pos=pos, th=th, tl=tl, msh=msh, msl=msl, flags=sorted(fl), ka=max(d[3] for t, d in read))   # M:r11_known_at


def dial(w120):
    """rule 6: the median 120-minute width pct of the roster coins with one: ((n, d) or None, known_at)"""
    v = [w for w in w120.values() if w['reason'] is None]
    if not v:
        return None, None                                                             # M:r6_no_coin_no_dial
    d = median([w['width'] for w in v])
    return (None if d[0] == 0 else d), max(w['ka'] for w in v)                       # M:r6_dial_zero


def coin_value(q, w, dl, P):
    """(reason or None, exact (n, d), value, known_at, stale, flags) of quantity q from the coin's window w and the dial dl"""
    if w['reason'] is not None:
        return w['reason'], None, None, P, w['stale'], []                            # M:r2_c13_reason_passes
    ka = w['ka']
    if q == 'width pct':
        x = w['width']
    elif q == 'pos':
        if w['pos'] is None:
            return 'NO_RANGE', None, None, P, False, []                               # M:r5_no_range
        x = w['pos']
    elif q == 'width dials':
        if dl[0] is None:
            return 'NO_DIAL', None, None, P, False, []                                # M:r6_no_dial
        x = frac(w['width'][0] * dl[0][1], w['width'][1] * dl[0][0]); ka = max(ka, dl[1])   # M:r6_width_dials
    else:
        n = {'touches high': w['th'], 'touches low': w['tl'], 'min since high': w['msh'], 'min since low': w['msl']}[q]
        return None, (n, 1), n, ka, False, w['flags']
    return None, x, q12(x), ka, False, w['flags']


def coin_row(c, P, v):
    if v[0] is not None:
        return (c, P, None, P, v[4], v[0], '')                                        # M:r10_empty_no_flags
    return (c, P, v[2], v[3], False, None, ','.join(v[5]))


def market(q, vals, P):
    """rules 12, 13: vals = [(coin, coin_value of pos or width dials)] -> (the market row, its coverage row)"""
    vis = [(c, v) for c, v in vals if v[0] is None]; left = {c: v[0] for c, v in vals if v[0] is not None}
    if not vis:
        rs = set(left.values()); common = (rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY') if left else 'NO_ROSTER'   # M:r13_common_reason
        return ('MARKET', P, None, P, bool(left) and all(r in STALE_REASONS for r in left.values()), common, ''), ('MARKET', P, 0, P, False, None, '')
    xs = [v[1] for c, v in vis]
    x = frac(sum(1 for y in xs if y[0] < y[1]), len(xs)) if q == 'tight share' else median(xs)   # M:r12_tight_under_1 M:r12_median
    fl = sorted({f for c, v in vis for f in v[5]} | {'BAD_INPUT:%s' % c for c, r in left.items() if r == 'BAD_INPUT'})   # M:r13_flags
    return ('MARKET', P, q12(x), max(v[3] for c, v in vis), False, None, ','.join(fl)), ('MARKET', P, len(vis), P, False, None, '')


def index(*outs):
    """C13 rows (one or more days) -> {(coin, as_of): (close, high, low, no trade rows)}"""
    ix = {}
    for out in outs:
        rows = {s: {(r[0], r[1]): r for r in out.get(s, [])} for s in ('S01', 'S02', 'S03', 'S04')}
        for k, r1 in rows['S01'].items():
            ix[k] = (r1, rows['S02'][k], rows['S03'][k], rows['S04'][k])
    return ix


def coin_windows(job):
    """a coin's windows at 60, 120 and 240 at each point (one coin per worker)"""
    c, ser, n0, points = job
    return c, [{W: window(ser[n0 + j - W + 1:n0 + j + 1], c) for W in WS} for j in range(len(points))]


def rows_of(points, wins, coins, out, sfx='', coin=None):
    """the coin and market rows at each point from every coin's windows (rules 6, 12, 13)"""
    for j, P in enumerate(points):
        dl = dial({c: wins[c][j][DIAL_W] for c in coins})                             # M:r6_dial_at_e
        for s in COIN_SETS:
            q, W, _ = SPEC[s]
            for c in coins:
                if coin is None or c == coin:
                    out.setdefault(s + sfx, []).append(coin_row(c, P, coin_value(q, wins[c][j][W], dl, P)))
        for s in MKT_SETS:
            q, W, _ = SPEC[s]; sub = 'pos' if q == 'pos median' else 'width dials'
            row, cov = market(q, [(c, coin_value(sub, wins[c][j][W], dl, P)) for c in coins], P)
            out.setdefault(s + sfx, []).append(row)
            if not sfx:
                out.setdefault(s + '.coverage', []).append(cov)


def series(c, ix, ends):
    """a coin's C13 minutes at the minute ends 'ends' (oldest first): (end, None or (close, high, low, known_at, flags), reason, stale)"""
    out = []
    for t in ends:
        r = ix.get((c, t))
        if r is None:
            out.append((t, None, 'NO_ROW', False)); continue                         # M:r1_minute_without_row_skipped
        r1, r2, r3 = r[0], r[1], r[2]
        if r1[5] is not None:
            out.append((t, None, r1[5], bool(r1[4])))                                 # M:r2_empty_minute_skipped
        else:
            out.append((t, (r1[2], r2[2], r3[2], r1[3], {x for x in (r1[6] or '').split(',') if x}), None, False))   # M:r2_no_trade_at_carried_price
    return out


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, inputs=None):
    """every setting at the 1,440 minute ends of D (rule 16): ({name: [row]}, manifest text)"""
    d0 = C13.day_start_us(D); points = [d0 + k * MIN for k in range(1440)]           # M:r16_day_call
    ro = C13.roster(D, forensics); coins = [c for c, s in ro[2]] if ro else []      # M:r15_roster_coins
    if inputs is None:
        a, m1 = C13.day(D, store, packs, forensics, workers, expected)
        b, m2 = C13.day(C13.shift(D, -1), store, packs, forensics, workers, expected)
        inputs = {'C13': {D: a, C13.shift(D, -1): b}, 'manifest': m1 + m2}
    ix = index(*inputs['C13'].values()); n0 = max(WS) - 1
    ends = [d0 - k * MIN for k in range(n0, 0, -1)] + points                        # M:r1_window_reaches_D_minus_1
    jobs = [(c, series(c, ix, ends), n0, points) for c in coins]
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = dict(p.map(coin_windows, jobs, chunksize=1))
    else:
        got = dict(coin_windows(j) for j in jobs)
    out = {s: [] for s in COIN_SETS + MKT_SETS + [s + '.coverage' for s in MKT_SETS]}
    rows_of(points, got, coins, out)
    return out, inputs.get('manifest', '')


def c13_points(coin, sym, pts, store=None, packs=None, expected=None):
    """C13's trades rows (S01 to S04) of a coin at moments, each read by C13's own Coin on the moment's day (H1 of the reading)"""
    rows, src, by = {}, {}, {}
    for P in pts:
        by.setdefault(datetime.datetime.fromtimestamp(P // US, datetime.timezone.utc).strftime('%Y%m%d'), []).append(P)
    for d, ps in sorted(by.items()):
        c = C13.Coin(coin, sym, d, store, packs, expected); src.update(c.rt.sources); src.update(c.rl.sources)
        for P in ps:
            r = c.trades_at(P); rows[(coin, P)] = tuple(C13.trade_row(coin, P, r, s) for s in ('S01', 'S02', 'S03', 'S04'))
    return rows, src


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, inputs=None):
    """the read at the moment e (rule 14): the coin named and the market at the last full minute, the windows ending at e beside"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    d0 = C13.day_start_us(D); m_r = e_us - (e_us - d0) % MIN                         # M:r14_last_full_minute
    ro = C13.roster(D, forensics); coins = [c for c, s in ro[2]] if ro else []; n0 = max(WS) - 1
    if ro is None:
        e = (coin, m_r, None, m_r, False, 'NO_ROSTER', '')
        return dict({s: e for s in COIN_SETS}, **{s: ('MARKET',) + e[1:] for s in MKT_SETS}), ''
    pts = sorted({m_r - k * MIN for k in range(n0 + 1)} | {e_us - k * MIN for k in range(n0 + 1)})
    if inputs is None:
        ix, files = {}, {}
        for c, sym in ro[2]:
            r, f = c13_points(c, sym, pts, store, packs, expected); ix.update(r); files.update(f)
        man = ''.join('%s@%s\n' % (os.path.basename(p), h) for p, h in sorted(files.items())) + '%s@%s\n' % (os.path.basename(ro[0]), ro[1])
    else:
        ix, man = inputs['C13pts'], inputs.get('manifest', '')
    out = {}
    for P0, sfx in ((m_r, ''), (e_us, '.fire_second_off')):                          # M:r14_fire_windows_beside
        ends = [P0 - k * MIN for k in range(n0, -1, -1)]
        wins = {c: coin_windows((c, series(c, ix, ends), n0, [P0]))[1] for c in coins}
        rows_of([P0], wins, coins, out, sfx, coin)
    return {k: v[0] for k, v in out.items()}, man


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest (C13's files), by name and sha16"""
    src = [('SOURCE_C9_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
