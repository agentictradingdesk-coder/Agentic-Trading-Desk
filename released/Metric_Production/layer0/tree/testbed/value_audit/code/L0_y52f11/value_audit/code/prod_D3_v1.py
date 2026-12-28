#!/usr/bin/env python3
"""prod_D3_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF D3 book_depth, written from its card
registers/CARD_D3_V3.md (18 rules) and its settings registers/SETTINGS_D3_V1.tsv (17 settings), nothing else: per coin, from the book
row in force at a moment e, the top-of-book dollars (S01), the imbalances of the 25 levels, the first 5 and the bands of 10, 30, 50 bps
(S02 to S06), the depth mid and its distance (S07, S08), the walls (S09 to S14) and the coin's top over the market's (S15); for the market,
the median coin's top (S16, with cube_market.mkt_depth its twin) and minus its robust z against the 24 h before e (S17). From the
book_snapshot_25 stream (the JUDGE's ruling: the top from the same book row), with the quotes stream beside, switched off, for S01, S15,
S16, S17 ('.quotes_off'), and the market's coverage ('.coverage'). It reads only through prod_reader_book_snapshot_25_v1.py and
prod_reader_quotes_v2.py and stamps through prod_stamper_v2.py. No clock, no randomness, no file written: the same inputs give the same
rows.
  day(D)            every setting at each of the 1,440 minute ends of D, per roster coin (S01 to S15) and for the market (S16, S17)
  at(e_us, coin)    the read at a moment e for the coin named and the market (rule 16)
Both return ({name: [row]} or {name: row}, the source manifest); a row is (coin or MARKET, as_of_us, value or None, known_at_us, stale,
empty_reason, flags); a value is an int (S01, S16) or a string of its fixed decimals. stamp_rows() gives the 8 stamps. Every rule is one
line marked '# M:r<n>_<name>'. The row in force at u is computed here as the readers' rule names it (of the rows with max(stamp,
arrival) <= u, the last in file order); its 25 levels are read from the pack for that row alone (the reader's levels(rows=...))."""
import csv, datetime, hashlib, math, os, sys
from bisect import bisect_left, insort
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_book_snapshot_25_v1 as BK
import prod_reader_quotes_v2 as QT
import prod_stamper_v2 as ST
US = 1_000_000; MIN = 60 * US; DAY = 86_400 * US; INF = np.iinfo(np.int64).max // 4
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_D3_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
GAP = 15 * US; QGAP = 30 * US                                                              # M:r3_normal_gap_15s M:r18_quotes_gap_30s
STALE_S = 15; DEPTH = 25
K = Fraction('1.4826'); NEED = 720                                                         # M:r14_scale_1_4826 M:r14_need_720
TAIL = 60 * US
CHECKSUM = (BK.ChecksumError, QT.ChecksumError)
PRODUCER = [os.path.abspath(__file__), BK.THIS, QT.THIS, os.path.abspath(ST.__file__), SETTINGS]
COIN_SET = [s['setting'] for s in SET if s['scope'] == 'coin']
DEC = {s['setting']: int(s['decimals']) for s in SET}


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def monday(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:]))
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


def roster(D, forensics=PT.FOR):
    p = os.path.join(forensics, 'knowledge', 'roster', 'ROSTER_%s.csv' % monday(D))
    if not os.path.exists(p):
        return None                                                                       # M:r17_no_roster
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return p, ST.sha16(p), [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in rows]   # M:r17_roster_symbols


def fixed(x, n):
    """an exact Fraction rounded once to n decimals, half up (a tie away from 0), written with n decimals (an int for n = 0), never -0"""
    k = (2 * abs(x.numerator) * 10 ** n + x.denominator) // (2 * x.denominator)            # M:r7_r8_r9_round_once_half_up
    if n == 0:
        return -k if x < 0 else k
    return ('-' if x < 0 and k else '') + '%d.%0*d' % (k // 10 ** n, n, k % 10 ** n)       # M:r8_never_minus_zero


def median(xs):
    xs = sorted(xs); n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2                     # M:r10_r12_median_mean_of_two_middle


def _inforce(t, arr, own, us_, gap):
    """rules 1 to 3 at the moments us_: for each, the index of the row in force and its arrival, or (-1, 0) when not seen"""
    N = len(t)
    if N == 0:
        return [(-1, 0)] * len(us_)
    last = np.maximum.accumulate(np.where(own, np.arange(N), -1)); fix = ~own & (last >= 0)
    t[fix] = t[last[fix]]; arr[fix] = arr[last[fix]]                                       # M:r1_no_stamp_stands_at_row_before
    key = np.maximum(t, arr); key[~own & (last < 0)] = INF; del last, fix
    order = np.argsort(key, kind='stable'); ks = key[order]; del key
    pm = np.maximum.accumulate(order)                                                      # M:r2_in_force_last_in_file_order
    Mt = np.maximum.accumulate(np.where(ks >= INF, -INF, t[order])); del order
    j = np.searchsorted(ks, np.asarray(us_, dtype=np.int64), 'right') - 1                  # M:r2_stamped_and_received_by_u
    return [(-1, 0) if jj < 0 or Mt[jj] < u - gap else (int(pm[jj]), int(arr[int(pm[jj])])) for u, jj in zip(us_, j)]   # M:r3_seen_at_u


def states(rd, D, moments, own_of, fetch, gap):
    """the state of one coin and stream at every moment of D-1 or D: {u: (reason or None, payload, arrival)} (rules 1 to 6); fetch(d, pk,
    rows) gives the payloads of the rows in force, read in one batch per day"""
    Dp = shift(D, -1); d0 = BK.d0_us(D); x = rd.pack(Dp); y = rd.pack(D); n, ny = len(x['t']), len(y['t'])   # M:r17_checksum (the readers)
    st = lambda z: z['meta'].get('state', z['meta'].get('status'))
    hasP, hasD = st(x) != 'NO_FILE', st(y) != 'NO_FILE'
    mp_ = [u for u in moments if u < d0]; md_ = [u for u in moments if u >= d0]; where = {}
    if mp_:
        got = _inforce(x['t'].copy(), x['arr'].copy(), own_of(x, 0, n), mp_, gap) if hasP else None
        for k, u in enumerate(mp_):
            where[u] = ('NO_FILE', None) if not hasP else (('BOOK_HOLE', None) if got[k][0] < 0 else (Dp, got[k][0], got[k][1]))   # M:r5_day_of_the_moment
    if md_:
        i0 = 0
        if n:
            late = np.flatnonzero(np.maximum(x['t'], x['arr']) >= d0 - TAIL); i0 = max((int(late[0]) if len(late) else n) - 1, 0)
            while i0 > 0 and not own_of(x, i0, i0 + 1)[0]:
                i0 -= 1
        m = n - i0
        got = _inforce(np.concatenate([x['t'][i0:], y['t']]), np.concatenate([x['arr'][i0:], y['arr']]),
                       np.concatenate([own_of(x, i0, n), own_of(y, 0, ny)]), md_, gap)
        for k, u in enumerate(md_):
            i, a = got[k]
            if not hasD or (u - gap < d0 and not hasP):
                where[u] = ('NO_FILE', None)                                               # M:r5_needed_files M:r6_reason_order
            elif i < 0:
                where[u] = ('BOOK_HOLE', None)
            else:
                where[u] = (Dp, i0 + i, a) if i < m else (D, i - m, a)
    pay = {}
    for d, pk in ((Dp, x), (D, y)):
        rows = sorted({w[1] for w in where.values() if len(w) == 3 and w[0] == d})
        if rows:
            pay.update({(d, r): p for r, p in zip(rows, fetch(d, pk, rows))})
    return {u: ((w[0], None, u) if len(w) == 2 else pay[(w[0], w[1])] + (w[2],)) for u, w in where.items()}


def book_fetch(rd):
    def f(d, pk, rows):
        L = rd.levels(d, rows=rows); pp, qp = pk['meta']['pp'], pk['meta']['qp']; out = []
        for j, i in enumerate(rows):
            if pk['bad'][i]:
                out.append(('BAD_INPUT', None)); continue                                  # M:r4_bad_row_in_force
            out.append((None, ([int(v) for v in L['bid_px'][j]], [int(v) for v in L['bid_qty'][j]], [int(v) for v in L['ask_px'][j]], [int(v) for v in L['ask_qty'][j]], pp, qp)))
        return out
    return f


def quote_fetch(d, pk, rows):
    return [('BAD_INPUT', None) if pk['bad'][i] else (None, (int(pk['bid_px'][i]), int(pk['bid_qty'][i]), int(pk['ask_px'][i]), int(pk['ask_qty'][i]), pk['meta']['pp'], pk['meta']['qp'])) for i in rows]



def coin_vals(p):
    """rules 7 to 10 from a good book row (bp, bq, ap, aq, pp, qp): exact values and the walls' dollars"""
    bp, bq, ap, aq, pp, qp = p; S = 10 ** (pp + qp)
    db = [bp[k] * bq[k] for k in range(DEPTH)]; da = [ap[k] * aq[k] for k in range(DEPTH)]
    imb = lambda B, A: None if B + A == 0 else Fraction(B - A, B + A)
    v = {'S01': Fraction(db[0] + da[0], S), 'S02': imb(sum(db), sum(da)), 'S03': imb(sum(db[:5]), sum(da[:5]))}   # M:r7_top_dollars M:r8_imbalance_25_and_5
    m2 = ap[0] + bp[0]                                                                     # twice the mid, at the price scale
    for sid, x in (('S04', 10), ('S05', 30), ('S06', 50)):
        B = sum(db[k] for k in range(DEPTH) if bp[k] > 0 and 2 * 10 ** 4 * bp[k] >= m2 * (10 ** 4 - x))   # M:r8_band_bids_inclusive
        A = sum(da[k] for k in range(DEPTH) if ap[k] > 0 and 2 * 10 ** 4 * ap[k] <= m2 * (10 ** 4 + x))   # M:r8_band_asks_inclusive
        v[sid] = imb(B, A)                                                                 # M:r8_no_levels_when_empty_band
    B5, A5 = sum(db[:5]), sum(da[:5])
    v['S07'] = Fraction(ap[0] * B5 + bp[0] * A5, (B5 + A5) * 10 ** pp)                     # M:r9_depth_mid
    mid = Fraction(m2, 2 * 10 ** pp); v['S08'] = (v['S07'] - mid) / mid * 10 ** 4           # M:r9_depth_mid_bps
    kb = max(range(DEPTH), key=lambda k: (db[k], -k)); ka = max(range(DEPTH), key=lambda k: (da[k], -k))   # M:r10_wall_most_dollars_nearest
    v['S09'] = (mid - Fraction(bp[kb], 10 ** pp)) / mid * 10 ** 4; v['S10'] = (Fraction(ap[ka], 10 ** pp) - mid) / mid * 10 ** 4   # M:r10_wall_distance
    v['S11'] = Fraction(db[kb]) / median([Fraction(db[k]) for k in range(DEPTH) if bp[k] > 0])   # M:r10_wall_over_median_level
    v['S12'] = Fraction(da[ka]) / median([Fraction(da[k]) for k in range(DEPTH) if ap[k] > 0])
    v['_wb'], v['_wa'] = Fraction(db[kb], S), Fraction(da[ka], S)
    return v


def coin_job(job):
    coin, sym, D, moments, store, packs, expected = job
    kw = dict(expected=expected, symbol=sym)
    if store:
        kw['store'] = store
    rb = BK.BookReader(coin, **dict(kw, **({'packs': os.path.join(packs, 'book_snapshot_25_v1')} if packs else {})))
    sb = states(rb, D, moments, lambda z, a, b: (z['why'][a:b] & 1) == 0, book_fetch(rb), GAP)
    book = {u: (r[0], None if r[0] else coin_vals(r[1]), r[-1]) for u, r in sb.items()}
    rq = QT.QuotesReader(coin, **dict(kw, **({'packs': os.path.join(packs, QT.PACK_DIR)} if packs else {})))
    sq = states(rq, D, moments, lambda z, a, b: ~np.isin(z['why'][a:b], (1, 2)), quote_fetch, QGAP)   # M:r18_quotes_beside
    quote = {u: (r[0], None if r[0] else Fraction(r[1][0] * r[1][1] + r[1][2] * r[1][3], 10 ** (r[1][4] + r[1][5])), r[-1]) for u, r in sq.items()}
    src = dict(rb.sources); src.update(rq.sources)
    return coin, book, quote, src


def market_at(st):
    """rule 12 at one moment: st = [(coin, (reason, exact S01, arrival))] -> (reason, exact median, flags, known_at, stale, coverage)"""
    vis = [(c, r) for c, r in st if r[0] is None]
    if not vis:
        rs = {r[0] for c, r in st}
        return (rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY', None, '', None, all(r[0] == 'BOOK_HOLE' for c, r in st), 0)   # M:r12_common_reason
    return (None, median([r[1] for c, r in vis]), ','.join(sorted('BAD_INPUT:%s' % c for c, r in st if r[0] == 'BAD_INPUT')),
            max(r[2] for c, r in vis), False, len(vis))                                    # M:r12_median_of_coins M:r12_flag_bad_input M:r12_coverage


def mad_of(win, med):
    """the median of the distances of the sorted win to med: a merge from med outwards (rule 14)"""
    n = len(win); s = bisect_left(win, med); i, j = s - 1, s; want = {n // 2} if n % 2 else {n // 2 - 1, n // 2}; got = []
    for k in range(max(want) + 1):
        if j >= n or (i >= 0 and med - win[i] <= win[j] - med):
            d = med - win[i]; i -= 1
        else:
            d = win[j] - med; j += 1
        if k in want:
            got.append(d)
    return got[0] if len(got) == 1 else (got[0] + got[1]) / 2


def z_rows(minute_ends, targets, series):
    """S17 at the targets (rule 14): minus the robust z of the exact S16 against the minute ends after e - 24 h and before e"""
    out = []; hist = sorted(u for u in minute_ends if series[u][0] is None); win = []; lo = hi = 0
    for e in targets:
        x = series[e]
        while hi < len(hist) and hist[hi] < e:
            insort(win, series[hist[hi]][1]); hi += 1                                      # M:r14_history_before_e
        while lo < hi and hist[lo] <= e - DAY:
            win.pop(bisect_left(win, series[hist[lo]][1])); lo += 1                       # M:r14_history_after_e_minus_24h
        if x[0] is not None:
            out.append(('MARKET', e, None, e, x[4], x[0], '')); continue                   # M:r14_x_reason_first
        if len(win) < NEED:
            out.append(('MARKET', e, None, e, False, 'THIN_HISTORY', '')); continue        # M:r14_thin_history
        med = median(win); mad = mad_of(win, med)
        if mad == 0:
            out.append(('MARKET', e, None, e, False, 'FLAT_HISTORY', '')); continue        # M:r14_flat_history
        out.append(('MARKET', e, fixed(-(x[1] - med) / (K * mad), 4), x[3], False, None, ''))   # M:r14_minus_robust_z
    return out


def coin_row(coin, e, sid, book, cut_market):
    """the row of a coin setting at e (rules 7 to 13, 15)"""
    rs, v, a = book[e]
    if rs is not None:
        return (coin, e, None, e, rs == 'BOOK_HOLE', rs, '')                               # M:r15_stale_book_hole
    if sid in ('S13', 'S14'):
        rs0, v0, a0 = book[e - 60 * US]
        if rs0 is not None:
            return (coin, e, None, e, rs0 == 'BOOK_HOLE', rs0, '')                         # M:r11_reason_of_e_minus_60s
        w, w0 = (v['_wb'], v0['_wb']) if sid == 'S13' else (v['_wa'], v0['_wa'])
        return (coin, e, fixed((w - w0) / w0, 4), a, False, None, '')                      # M:r11_wall_change_60s
    if sid == 'S15':
        m = cut_market
        if m[0] is not None:
            return (coin, e, None, e, m[4], m[0], '')                                      # M:r13_market_reason
        return (coin, e, fixed(v['S01'] / m[1], 4), max(a, m[3]), False, None, '')         # M:r13_coin_over_market
    x = v[sid]
    if x is None:
        return (coin, e, None, e, False, 'NO_LEVELS', '')                                  # M:r8_no_levels
    return (coin, e, fixed(x, DEC[sid]), a, False, None, '')


def _run(D, moments, ro, store, packs, workers, expected):
    jobs = [(c, s, D, moments, store, packs, expected) for c, s in (ro[2] if ro else [])]   # M:r17_coins_of_roster
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = p.map(coin_job, jobs, chunksize=1)
    else:
        got = [coin_job(j) for j in jobs]
    files = {}
    for g in got:
        files.update(g[3])
    return got, files


def manifest(ro, files):
    lines = ['%s@%s' % (os.path.basename(p), h) for p, h in files.items()] + (['%s@%s' % (os.path.basename(ro[0]), ro[1])] if ro else [])
    return ''.join(l + '\n' for l in sorted(set(lines)))


def _assemble(got, ro, minute_ends, targets, coin=None):
    out = {}
    if ro is None:
        for e in targets:
            for n in ('S16', 'S17', 'S16.quotes_off', 'S17.quotes_off'):
                out.setdefault(n, []).append(('MARKET', e, None, e, False, 'NO_ROSTER', ''))   # M:r17_no_roster_every_value
        return out
    mk = {}
    for st in ('book', 'quote'):
        idx = 1 if st == 'book' else 2
        top = (lambda r: (r[0], r[1]['S01'] if r[0] is None else None, r[2])) if st == 'book' else (lambda r: r)
        series = {u: market_at([(g[0], top(g[idx][u])) for g in got]) for u in set(minute_ends) | set(targets)}
        mk[st] = series; suf = '' if st == 'book' else '.quotes_off'
        out['S16' + suf] = [('MARKET', e, None, e, series[e][4], series[e][0], '') if series[e][0] else ('MARKET', e, fixed(series[e][1], 0), series[e][3], False, None, series[e][2]) for e in targets]   # M:r12_round_once_whole_dollar
        out['S17' + suf] = z_rows(minute_ends, targets, series)
        if st == 'book':
            out['S16.coverage'] = [('MARKET', e, series[e][5], e, False, None, '') for e in targets]; out['S17.coverage'] = out['S16.coverage']
    for c, book, quote, src in got:
        if coin is not None and c != coin:
            continue
        for e in targets:
            for sid in COIN_SET:
                out.setdefault(sid, []).append(coin_row(c, e, sid, book, mk['book'][e]))
            q = quote[e]
            out.setdefault('S01.quotes_off', []).append((c, e, None, e, q[0] == 'BOOK_HOLE', q[0], '') if q[0] else (c, e, fixed(q[1], 0), q[2], False, None, ''))
            m = mk['quote'][e]
            out.setdefault('S15.quotes_off', []).append((c, e, None, e, q[0] == 'BOOK_HOLE', q[0], '') if q[0] else ((c, e, None, e, m[4], m[0], '') if m[0] else (c, e, fixed(q[1] / m[1], 4), max(q[2], m[3]), False, None, '')))
    return out


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """every setting at the 1,440 minute ends of D (rule 16): ({name: [row]}, manifest text)"""
    d0 = BK.d0_us(D); pts = [d0 + k * MIN for k in range(1440)]                           # M:r16_day_call
    ends = [d0 - DAY + k * MIN for k in range(1440)] + pts                                # M:r14_the_24h_before M:r11_the_minute_before
    ro = roster(D, forensics); got, files = _run(D, ends, ro, store, packs, workers, expected)
    return _assemble(got, ro, ends, pts), manifest(ro, files)


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e for the coin named and the market (rule 16): ({name: row}, manifest text)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d'); d0 = BK.d0_us(D)
    ro = roster(D, forensics)
    if ro is None:
        return {s['setting']: ((coin if s['scope'] == 'coin' else 'MARKET'), e_us, None, e_us, False, 'NO_ROSTER', '') for s in SET}, manifest(None, {})
    n0 = math.floor((e_us - DAY - d0) / MIN) + 1; n1 = math.ceil((e_us - d0) / MIN) - 1
    ends = [d0 + n * MIN for n in range(n0, n1 + 1)]
    got, files = _run(D, sorted(set(ends) | {e_us, e_us - 60 * US}), ro, store, packs, workers, expected)   # M:r16_fire_reads_at_e
    full = _assemble(got, ro, ends, [e_us], coin=coin if coin in [c for c, s in ro[2]] else '__none__')
    return {n: rs[0] for n, rs in full.items()}, manifest(ro, files)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_D3_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
