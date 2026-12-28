#!/usr/bin/env python3
"""oracle_A7_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test), T3. Edition 2 = edition 1 (oracle_A7_v1.py 713fd2fd272b1b82,
imported whole and unchanged: parse(), answer() and the plant reading, T2) with real_day(D, coins, a4, e2): THE INDEPENDENT READING OF
A7 ON A REAL DAY, written from registers/CARD_A7_V1.md part 3 (rules 1 to 11) and CARD_E2_V1.md part 3 (rules 1 to 6, for the field
mark_price), never from the producer or a reader: it takes the SAME A4 rows (S04, S05 of D) and E2 rows (S02 of D-1 and D) that the
producer is given (the card's inputs), and reads the mark price HERE from the raw Binance derivative_ticker files (opened with gzip and
split here; a row judged by oracle_E2_v2.judge, the independent reading of E2's rule 3; the value at a moment found here); the share, the
dollars and the market's sums and medians computed here with exact fractions.
real_day(D, coins, a4, e2, workers) gives {setting: {coin or MARKET: {P: (value as shown, empty reason or None, known_at us or None when
empty)}}} for S01 to S04 of every coin named and S05 to S10 over every coin of the week's roster (each recomputed here), at the 1,440
minute ends P of D: the form prove_A7_v1.py --real compares with day().
READING NOTES: R1 a mark is needed only at a minute end where some side's wave runs (A4's age has a value); elsewhere every value is A4's
empty and no mark is read; R2 a file's rows with the same arrival keep their file order; a bad row with no arrival of its own is received
when the row before it in the file was (from the start of its day when it is the first); R3 a coin of D's roster with no E2 row at m or at
the start reads NO_VALUE (the producer's note P1); R4 a share's DUPLICATE_ROW flag comes from E2's rows at m and at the start, the
dollars' also from the mark's row (the producer's note P2)."""
import csv, datetime, gzip, os, sys
from bisect import bisect_right
from decimal import Decimal
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from oracle_A7_v1 import *                                    # edition 1 whole (T2); r6(), usd(), canon() of rules 5 to 7
import oracle_E2_v2 as OE                                     # judge() (E2 rule 3), fpath() and the roots, written apart from the reader
import paths_v1 as PT
LVL_B = 61_000_000                                            # E2 rule 5: 61.0 s (F6)
MINUS = 60 * 1_000_000


def dname(t):
    return datetime.datetime.fromtimestamp(t // 1_000_000, datetime.timezone.utc).strftime('%Y%m%d')


def dprev(D):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) - datetime.timedelta(days=1)).strftime('%Y%m%d')


def d0us(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * 1_000_000


def load_mark(sym, D):
    """the Binance file of day D: dict(status, marks = [(arrival, line, mark Fraction, dup)] in arrival order, arrs, bad = [(line, eff
    arrival)])"""
    p, name = OE.fpath('B', sym, D); out = dict(status='NO_FILE', marks=[], arrs=[], bad=[])
    if not os.path.exists(p):
        return out                                                                        # E2 rule 2: missing (a .part is never read)
    try:
        lines = gzip.decompress(open(p, 'rb').read()).decode('utf-8').split('\n')
    except Exception:
        out['status'] = 'BROKEN'; return out
    if lines and lines[-1] == '':
        lines.pop()
    if not lines:
        out['status'] = 'EMPTY'; return out
    if lines[0] != OE.HDR:
        out['status'] = 'BROKEN'; return out
    seen, last_arr, marks, bad = set(), None, [], []
    d0 = d0us(D)
    for i, l in enumerate(lines[1:]):
        dup = l in seen; seen.add(l); f = l.split(',')
        good, arr, _ = OE.judge(f, 'binance-futures', name)
        if not good:
            bad.append((i, arr if arr is not None else (last_arr if last_arr is not None else d0)))   # R2
        elif f[10] != '':
            marks.append((arr, i, Fraction(Decimal(f[10])), dup))
        if arr is not None:
            last_arr = arr if last_arr is None else max(last_arr, arr)
    marks.sort(key=lambda x: (x[0], x[1]))
    out.update(status='OK' if len(lines) > 1 else 'EMPTY', marks=marks, arrs=[x[0] for x in marks], bad=bad)
    return out


def mark_at(F, D, tau):
    """E2's rules 1 to 6 on mark_price at tau (a moment of day D): dict(reason) or dict(reason None, q, a, dup); F = {day: load_mark}"""
    Dp = dprev(D); fd, row = None, None
    for d in (D, Dp):                                                                     # rule 1: D's file, else the day before's
        x = F[d]
        if x['status'] in ('OK', 'EMPTY') and x['marks']:
            j = bisect_right(x['arrs'], tau) - 1
            if j >= 0:
                fd, row = d, x['marks'][j]; break
        if d == D and x['status'] not in ('OK', 'EMPTY'):
            break                                                                         # rule 2 decides below
    touched = [D] if fd == D else [D, Dp]                                                 # rule 2: the files touched
    sts = [F[d]['status'] for d in touched]
    if 'NO_FILE' in sts:
        return dict(reason='NO_FILE')
    if 'BROKEN' in sts:
        return dict(reason='BAD_INPUT')
    for d in touched:                                                                     # rule 3: a bad row after the value row
        for line, ea in F[d]['bad']:
            if ea <= tau and (d != fd or line > row[1]):
                return dict(reason='BAD_INPUT')
    if fd is None:
        return dict(reason='NO_VALUE')                                                    # rule 4
    if tau - row[0] > LVL_B:
        return dict(reason='STALE_VALUE')                                                 # rule 5
    return dict(reason=None, q=row[2], a=row[0], dup=row[3])


def coin_real(job):
    """the mark of one coin at the minute ends P that need it (note R1): (coin, {P: mark read})"""
    coin, sym, D, pts = job
    F = {d: load_mark(sym, d) for d in (D, dprev(D))}
    return coin, {P: mark_at(F, D, P) for P in pts}


def read_coin(c, P, a4r, s02c, mk):
    """A7's rules 1 to 6 for coin c at P on one side"""
    if a4r[2] is None:
        return dict(reason=a4r[5], stale=bool(a4r[4]))                                    # rule 1
    t0 = P - (int(a4r[2]) + 1) * MINUS                                                    # rule 2
    rm, rs = s02c.get(P), s02c.get(t0)
    for r in (rm, rs):                                                                    # rule 3: m first, then the start
        if r is None:
            return dict(reason='NO_VALUE', stale=False)                                   # note R3
        if r[2] is None:
            return dict(reason=r[5], stale=r[5] == 'STALE_VALUE')
    o1, o0 = Fraction(Decimal(str(rm[2]))), Fraction(Decimal(str(rs[2])))
    dup = any(('DUPLICATE_ROW:' + c) in (r[6] or '').split(',') for r in (rm, rs))
    out = dict(reason=None, ka=max(a4r[3], rm[3], rs[3]), dup=dup, share=None, sr=None, usd=None, ur=None, ust=False)
    if o0 == 0:
        out['sr'] = 'ZERO_BASE'                                                           # rule 4
    else:
        out['share'] = (o1 - o0) / o0                                                     # rule 5
    if mk['reason']:
        out['ur'] = mk['reason']; out['ust'] = mk['reason'] == 'STALE_VALUE'              # rule 6
    else:
        out.update(usd=(o1 - o0) * mk['q'], su=o0 * mk['q'], kau=max(out['ka'], mk['a']), dupu=dup or mk['dup'])
    return out


def show_coin(r, measure):
    if r['reason']:
        return 'EMPTY:' + r['reason'], r['reason'], None
    if measure == 'share':
        return (canon(r6(r['share'])), None, r['ka']) if r['share'] is not None else ('EMPTY:' + r['sr'], r['sr'], None)
    return (str(usd(r['usd'])), None, r['kau']) if r['usd'] is not None else ('EMPTY:' + r['ur'], r['ur'], None)


def show_market(reads, measure):
    """rule 7 over every roster coin's read: (shown, reason, known_at)"""
    vals, left = [], []
    for c, r in reads:
        if r['reason']:
            left.append(r['reason']); continue
        if measure in ('share', 'median') and r['share'] is None:
            left.append(r['sr']); continue
        if measure in ('share', 'usd_sum') and r['usd'] is None:
            left.append(r['ur']); continue
        vals.append(r)
    if not vals:
        rs = set(left); why = rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'
        return 'EMPTY:' + why, why, None
    if measure == 'usd_sum':
        return str(usd(sum((r['usd'] for r in vals), Fraction(0)))), None, max(r['kau'] for r in vals)
    if measure == 'share':
        den = sum((r['su'] for r in vals), Fraction(0))
        if den == 0:
            return 'EMPTY:ZERO_BASE', 'ZERO_BASE', None
        return canon(r6(sum((r['usd'] for r in vals), Fraction(0)) / den)), None, max(r['kau'] for r in vals)
    xs = sorted(r['share'] for r in vals); n = len(xs)
    return canon(r6(xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2)), None, max(r['ka'] for r in vals)


_SA = os.path.join(HERE, '..', 'registers', 'SETTINGS_A7_V1.tsv')
A7SET = [r for r in csv.DictReader((l for l in open(_SA) if not l.startswith('#')), delimiter='\t')]


def real_day(D, coins, a4, e2, workers=8):
    """the independent reading of every A7 setting on day D (see the docstring)"""
    o4 = a4[0]; age = {'long': {r[1]: r for r in o4['S04']}, 'short': {r[1]: r for r in o4['S05']}}   # rule 1: A4's S04 and S05
    s02 = {}
    for d in (dprev(D), D):                                                               # rules 2 and 3: E2's S02 of D-1 and D
        for r in e2[d][0].get('S02', []):
            s02.setdefault(r[0], {})[r[1]] = r
    ro = OE.roster_of(D); d0 = d0us(D); pts = [d0 + k * MINUS for k in range(1440)]       # rule 11: the week's roster
    need = [P for P in pts if age['long'][P][2] is not None or age['short'][P][2] is not None]   # note R1
    from multiprocessing import Pool
    jobs = [(c, s, D, need) for c, s in ro]
    if workers > 1:
        with Pool(workers) as pool:
            got = pool.map(coin_real, jobs, chunksize=1)
    else:
        got = [coin_real(j) for j in jobs]
    marks = dict(got); ref = {}
    for P in pts:
        reads = {sd: [(c, read_coin(c, P, age[sd][P], s02.get(c, {}), marks[c].get(P))) for c, s in ro] for sd in age}
        for st in A7SET:
            sid, sd, me = st['setting'], st['side'], st['measure']
            if st['scope'] == 'coin':
                for c, r in reads[sd]:
                    if c in coins:
                        ref.setdefault(sid, {}).setdefault(c, {})[P] = show_coin(r, me)
            else:
                ref.setdefault(sid, {}).setdefault('MARKET', {})[P] = show_market(reads[sd], me)
    return ref


if __name__ == '__main__':
    print('oracle_A7_v2: real_day(D, coins, a4, e2) is called by prove_A7_v1.py --real')
