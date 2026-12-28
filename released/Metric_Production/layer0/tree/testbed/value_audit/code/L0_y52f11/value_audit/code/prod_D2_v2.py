#!/usr/bin/env python3
"""prod_D2_v2.py (CLK for the JUDGE, 7 Oct 2026 13:4xZ, DRAFT; FOR CLK 12:31:06Z and 13:23:53Z SPEED: a peak of 6 GB at most, the output
byte-identical). PAPER F258. EDITION 2 = edition 1 (prod_D2_v1.py, installed) with the same values from less memory and CPU, no rule
changed (pool 8834: 17.3 GB; one coin, ETH of 20 Jul, 6,080 MB in _inforce and while D-1's pack was held through D's reading): (1)
coin_tops keeps of D-1's pack, once D-1's own moments are read, only its tail's columns (from i0, copied) and lets the pack go before D's is
read; (2) _inforce copies the stamps only when a row must take the one before's (some row not its own) and sorts the keys only when they
are not already in order (a stable sort of keys in order is the identity: the same row in force, the same running maxima); (3) day(...,
budget_mb) runs the coins through pool_budget_v2 (heaviest first, at most budget_mb of expected peaks at once, one coin per process;
budget_mb None: Pool.map as edition 1). Every other line is edition 1's.
EDITION 1: prod_D2_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF D2 top_of_book, written from its card
registers/CARD_D2_V1.md (17 rules) and its settings registers/SETTINGS_D2_V1.tsv (5 settings), nothing else: per coin, from the row in
force at a moment e, the microprice (S01), its distance from the mid in bps (S02) and the imbalance of the top's dollars (S03); for the
market, the median coin's spread in bps (S04) and its robust z against the minute ends of the 24 h before e (S05). From the book_ticker
stream (the JUDGE's ruling), with the quotes stream beside, switched off ('.quotes_off'), and the market's coverage ('.coverage'). It reads
only through prod_reader_book_ticker_v2.py and prod_reader_quotes_v2.py and stamps through prod_stamper_v2.py. No clock, no randomness, no
file written: the same inputs give the same rows.
  day(D)            every setting at each of the 1,440 minute ends of D, per roster coin (S01 to S03) and for the market (S04, S05)
  at(e_us, coin)    the read at a moment e for the coin named and the market (every setting reads at e, rule 14)
Both return ({name: [row]} or {name: row}, the source manifest); a row is (coin or MARKET, as_of_us, value or None, known_at_us, stale,
empty_reason, flags); a value is a string of its fixed decimals (10, 4, 6, 4, 4) and the coverage an int. stamp_rows() gives the 8 stamps.
Every rule is one line marked '# M:r<n>_<name>'. The row in force at u is the one the readers' rule names: of the rows with
max(stamp, arrival) <= u, the last in file order (the in_force of prod_reader_book_snapshot_25_v1.py, written here for these two
streams). A moment of D reads the tail of D-1 (from the last row wholly before 00:00 - 60 s) and D; a minute end of D-1 (the 24 h of
S05) reads D-1 alone (G1 of the reading: D-2 is never needed)."""
import csv, datetime, hashlib, math, os, sys
from bisect import bisect_left, insort
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_book_ticker_v2 as BT
import prod_reader_quotes_v2 as QT
import prod_stamper_v2 as ST
import pool_budget_v2 as PB
US = 1_000_000; MIN = 60 * US; DAY = 86_400 * US; INF = np.iinfo(np.int64).max // 4
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_D2_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
GAP = 30 * US                                                                              # M:r3_normal_gap_30s
STALE_S = 30
K = Fraction('1.4826'); NEED = 720                                                         # M:r12_scale_1_4826 M:r12_need_720
TAIL = 60 * US
READER = {'bt': BT.BookTickerReader, 'qt': QT.QuotesReader}
CHECKSUM = (BT.ChecksumError, QT.ChecksumError)
PRODUCER = [os.path.abspath(__file__), BT.THIS, QT.THIS, os.path.abspath(ST.__file__), SETTINGS]


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def monday(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:]))
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


def roster(D, forensics=PT.FOR):
    p = os.path.join(forensics, 'knowledge', 'roster', 'ROSTER_%s.csv' % monday(D))
    if not os.path.exists(p):
        return None                                                                       # M:r15_no_roster
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return p, ST.sha16(p), [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in rows]   # M:r15_roster_symbols


def fixed(num, den, n):
    """num / den rounded once to n decimals, half up (a tie away from 0), written with n decimals, never -0"""
    k = (2 * abs(num) * 10 ** n + abs(den)) // (2 * abs(den)); neg = (num < 0) != (den < 0)   # M:r7_r8_r9_round_once_half_up
    return ('-' if neg and k else '') + '%d.%0*d' % (k // 10 ** n, n, k % 10 ** n)      # M:r8_never_minus_zero


def median(xs):
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2                   # M:r11_median_mean_of_two_middle


def _inforce(t, arr, own, us_):
    """rules 1 to 3 at the moments us_: for each, (the index of the row in force, its arrival), or (-1, 0) when the book is not seen"""
    N = len(t)
    if N == 0:
        return [(-1, 0)] * len(us_)
    if bool(own.all()):                                                                     # edition 2: every row its own, nothing to carry
        key = np.maximum(t, arr)
    else:
        t = t.copy(); arr = arr.copy()                                                     # edition 2: the caller's columns are not changed
        last = np.maximum.accumulate(np.where(own, np.arange(N), -1))
        fix = ~own & (last >= 0)
        t[fix] = t[last[fix]]; arr[fix] = arr[last[fix]]                                   # M:r1_no_stamp_stands_at_row_before
        key = np.maximum(t, arr); key[~own & (last < 0)] = INF; del last, fix
    if N > 1 and not bool(np.all(key[1:] >= key[:-1])):
        order = np.argsort(key, kind='stable'); ks = key[order]; del key
        pm = np.maximum.accumulate(order)                                                  # M:r2_in_force_last_in_file_order
        Mt = np.maximum.accumulate(np.where(ks >= INF, -INF, t[order])); del order
    else:
        ks = key; pm = np.arange(N)                                                        # edition 2: in order already (the identity)
        Mt = np.maximum.accumulate(np.where(ks >= INF, -INF, t))
    j = np.searchsorted(ks, np.asarray(us_, dtype=np.int64), 'right') - 1                  # M:r2_stamped_and_received_by_u
    out = []
    for u, jj in zip(us_, j):
        if jj < 0 or Mt[jj] < u - GAP:
            out.append((-1, 0))                                                            # M:r3_seen_at_u
        else:
            i = int(pm[jj]); out.append((i, int(arr[i])))
    return out


def _fetch(x, i, ep, eq):
    if x['bad'][i]:
        return ('BAD_INPUT', 0, 0, 0, 0, 0)                                                # M:r4_bad_row_in_force
    return (None, int(x['bid_px'][i]) * 10 ** ep, int(x['bid_qty'][i]) * 10 ** eq, int(x['ask_px'][i]) * 10 ** ep, int(x['ask_qty'][i]) * 10 ** eq)


def coin_tops(coin, sym, D, st, moments, store=None, packs=None, expected=None):
    """the state of one coin and stream at every moment (of D-1 or D): ([(reason, bp, bq, ap, aq, arrival, pp)], sources)"""
    kw = dict(expected=expected, symbol=sym)
    if store:
        kw['store'] = store
    if packs:
        kw['packs'] = os.path.join(packs, {'bt': BT.PACK_DIR, 'qt': QT.PACK_DIR}[st])
    rd = READER[st](coin, **kw); Dp = shift(D, -1); d0 = BT.d0_us(D)
    mp_ = [u for u in moments if u < d0]; md_ = [u for u in moments if u >= d0]
    x = rd.pack(Dp); hasP = x['meta']['status'] != 'NO_FILE'; ppP, qpP = x['meta']['pp'], x['meta']['qp']   # M:r14_checksum (the readers)
    own = lambda z, sl: ~np.isin(z['why'][sl], (1, 2))
    res = {}; n = len(x['t'])
    if mp_:
        got = _inforce(x['t'], x['arr'], own(x, slice(0, n)), mp_) if hasP else None       # edition 2: _inforce copies only when it must
        for k, u in enumerate(mp_):
            if not hasP:
                res[u] = ('NO_FILE', 0, 0, 0, 0, 0, ppP)                                   # M:r5_day_of_the_moment
            else:
                i, a = got[k]
                res[u] = (('BOOK_HOLE', 0, 0, 0, 0, 0) if i < 0 else _fetch(x, i, 0, 0)[:5] + (a,)) + (ppP,)
    i0 = 0
    if n:
        late = np.flatnonzero(np.maximum(x['t'], x['arr']) >= d0 - TAIL); i0 = max((int(late[0]) if len(late) else n) - 1, 0)
        while i0 > 0 and int(x['why'][i0]) in (1, 2):
            i0 -= 1
    if md_:
        xt = {k: x[k][i0:].copy() for k in ('t', 'arr', 'bad', 'bid_px', 'bid_qty', 'ask_px', 'ask_qty')}   # edition 2: D-1's tail kept, its pack let go
        xt['own'] = own(x, slice(i0, n)); rd.forget(Dp); del x; x = xt; i0, n = 0, len(xt['t'])
        y = rd.pack(D); hasD = y['meta']['status'] != 'NO_FILE'; pp, qp = max(ppP, y['meta']['pp']), max(qpP, y['meta']['qp'])
        m = n - i0; ny = len(y['t'])
        got = _inforce(np.concatenate([x['t'][i0:], y['t']]), np.concatenate([x['arr'][i0:], y['arr']]),
                       np.concatenate([x['own'], own(y, slice(0, ny))]), md_)
        for k, u in enumerate(md_):
            i, a = got[k]
            if not hasD or (u - GAP < d0 and not hasP):
                g = ('NO_FILE', 0, 0, 0, 0, 0)                                             # M:r5_needed_files M:r6_reason_order
            elif i < 0:
                g = ('BOOK_HOLE', 0, 0, 0, 0, 0)
            elif i < m:
                g = _fetch(x, i0 + i, pp - ppP, qp - qpP)[:5] + (a,)
            else:
                g = _fetch(y, i - m, pp - y['meta']['pp'], qp - y['meta']['qp'])[:5] + (a,)
            res[u] = g + (pp,)
    rd.forget(Dp); rd.forget(D)
    return [res[u] for u in moments], dict(rd.sources)


def coin_values(r):
    """rules 7 to 10 from a state (reason None): the shown S01, S02, S03 and the exact spread"""
    _, bp, bq, ap, aq, a, pp = r
    return (fixed(ap * bq + bp * aq, (bq + aq) * 10 ** pp, 10),                           # M:r7_microprice
            fixed((ap - bp) * (bq - aq) * 10 ** 4, (bq + aq) * (ap + bp), 4),              # M:r8_micro_dev_bps
            fixed(bp * bq - ap * aq, bp * bq + ap * aq, 6),                               # M:r9_ob_imb_dollars
            Fraction(2 * 10 ** 4 * (ap - bp), ap + bp))                                    # M:r10_spread_bps


COIN_SET = [s['setting'] for s in SET if s['scope'] == 'coin']


def coin_job(job):
    coin, sym, D, moments, store, packs, expected = job
    out, src = {}, {}
    for st in ('bt', 'qt'):
        out[st], s = coin_tops(coin, sym, D, st, moments, store, packs, expected); src.update(s)   # M:r17_quotes_beside
    return coin, out, src


def coin_row(coin, u, r, sid):
    if r[0] is not None:
        return (coin, u, None, u, r[0] == 'BOOK_HOLE', r[0], '')                           # M:r13_stale_book_hole M:r13_known_at_e_when_empty
    return (coin, u, coin_values(r)[int(sid[1:]) - 1], r[5], False, None, '')              # M:r13_known_at_arrival_in_force


def market_at(states):
    """rule 11 at one moment: (reason, exact median, flags, known_at, stale, coverage)"""
    vis = [(c, r) for c, r in states if r[0] is None]
    if not vis:
        rs = {r[0] for c, r in states}
        return (rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY', None, '', None, all(r[0] == 'BOOK_HOLE' for c, r in states), 0)   # M:r11_common_reason M:r13_market_stale
    sp = sorted(coin_values(r)[3] for c, r in vis)                                         # M:r11_median_of_coins_with_value
    return (None, median(sp), ','.join(sorted('BAD_INPUT:%s' % c for c, r in states if r[0] == 'BAD_INPUT')), max(r[5] for c, r in vis), False, len(vis))   # M:r11_flag_bad_input M:r11_coverage


def mad_of(win, med):
    """the median of the distances of the sorted win to med: a merge from med outwards (rule 12)"""
    n = len(win); s = bisect_left(win, med); i, j = s - 1, s; want = {n // 2} if n % 2 else {n // 2 - 1, n // 2}; got = []
    for k in range(max(want) + 1):
        if j >= n or (i >= 0 and med - win[i] <= win[j] - med):
            d = med - win[i]; i -= 1
        else:
            d = win[j] - med; j += 1
        if k in want:
            got.append(d)
    return got[0] if len(got) == 1 else (got[0] + got[1]) / 2


def market_rows(moments, targets, series):
    """S04, S05 and the coverage at the targets from the market at every moment (rules 11 to 13); series[u] = market_at(...)"""
    rows = {'S04': [], 'S05': [], 'S04.coverage': [], 'S05.coverage': []}
    hist = sorted(u for u in moments if series[u][0] is None)
    win = []; lo = hi = 0
    for e in targets:
        x = series[e]
        while hi < len(hist) and hist[hi] < e:
            insort(win, series[hist[hi]][1]); hi += 1                                      # M:r12_history_before_e
        while lo < hi and hist[lo] <= e - DAY:
            win.pop(bisect_left(win, series[hist[lo]][1])); lo += 1                       # M:r12_history_after_e_minus_24h
        cov = ('MARKET', e, x[5], e, False, None, '')
        rows['S04.coverage'].append(cov); rows['S05.coverage'].append(cov)
        if x[0] is not None:
            rows['S04'].append(('MARKET', e, None, e, x[4], x[0], '')); rows['S05'].append(('MARKET', e, None, e, x[4], x[0], ''))   # M:r12_x_reason_first
            continue
        rows['S04'].append(('MARKET', e, fixed(x[1].numerator, x[1].denominator, 4), x[3], False, None, x[2]))   # M:r11_round_once_4
        if len(win) < NEED:
            rows['S05'].append(('MARKET', e, None, e, False, 'THIN_HISTORY', '')); continue      # M:r12_thin_history
        med = median(win); mad = mad_of(win, med)
        if mad == 0:
            rows['S05'].append(('MARKET', e, None, e, False, 'FLAT_HISTORY', '')); continue      # M:r12_flat_history
        z = (x[1] - med) / (K * mad)                                                        # M:r12_robust_z
        rows['S05'].append(('MARKET', e, fixed(z.numerator, z.denominator, 4), x[3], False, None, ''))
    return rows


EST_K, EST_B = 13, 300                                                                     # edition 2: MB of peak per MB of book_ticker pack read, plus a base


def _run(D, moments, ro, store, packs, workers, expected, budget_mb=None):
    jobs = [(c, s, D, moments, store, packs, expected) for c, s in (ro[2] if ro else [])]   # M:r15_coins_of_roster
    if budget_mb and workers > 1 and len(jobs) > 1:
        est = [PB.est_mb(packs or PT.PACKS, j[1], (shift(D, -1), D), EST_K, EST_B) for j in jobs]
        got = PB.run(coin_job, jobs, workers, budget_mb, est)                               # edition 2: the memory budget
    elif workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = p.map(coin_job, jobs, chunksize=1)
    else:
        got = [coin_job(j) for j in jobs]
    files = {}
    for c, o, f in got:
        files.update(f)
    return got, files


def manifest(ro, files):
    lines = ['%s@%s' % (os.path.basename(p), h) for p, h in files.items()] + (['%s@%s' % (os.path.basename(ro[0]), ro[1])] if ro else [])
    return ''.join(l + '\n' for l in sorted(set(lines)))


def _assemble(got, ro, moments, targets, coin=None):
    out = {}
    for c, o, f in got:
        if coin is not None and c != coin:
            continue
        for st, suf in (('bt', ''), ('qt', '.quotes_off')):
            for e in targets:
                r = o[st][moments.index(e)] if coin is not None else o[st][IDX[e]]
                for sid in COIN_SET:
                    out.setdefault(sid + suf, []).append(coin_row(c, e, r, sid))
    for st, suf in (('bt', ''), ('qt', '.quotes_off')):
        if ro is None:
            for e in targets:
                for n in ('S04', 'S05'):
                    out.setdefault(n + suf, []).append(('MARKET', e, None, e, False, 'NO_ROSTER', ''))   # M:r15_no_roster_every_value
            continue
        series = {u: market_at([(c, o[st][k]) for c, o, f in got]) for k, u in enumerate(moments)}
        rows = market_rows(moments, targets, series)
        for n, rs in rows.items():
            if st == 'bt' or not n.endswith('coverage'):
                out.setdefault(n if st == 'bt' else n + suf, []).extend(rs)
    return out


IDX = {}


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, budget_mb=None):
    """every setting at the 1,440 minute ends of D (rule 14): ({name: [row]}, manifest text)"""
    d0 = BT.d0_us(D); pts = [d0 + k * MIN for k in range(1440)]                           # M:r14_day_call
    moments = [d0 - DAY + k * MIN for k in range(1440)] + pts                             # M:r12_the_24h_before
    IDX.clear(); IDX.update({u: k for k, u in enumerate(moments)})
    ro = roster(D, forensics); got, files = _run(D, moments, ro, store, packs, workers, expected, budget_mb)
    return _assemble(got, ro, moments, pts), manifest(ro, files)


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e for the coin named and the market (rule 14): ({name: row}, manifest text)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d'); d0 = BT.d0_us(D)
    ro = roster(D, forensics)
    if ro is None:
        out = {s['setting']: ((coin if s['scope'] == 'coin' else 'MARKET'), e_us, None, e_us, False, 'NO_ROSTER', '') for s in SET}   # M:r15_no_roster_every_value
        return out, manifest(None, {})
    n0 = math.floor((e_us - DAY - d0) / MIN) + 1; n1 = math.ceil((e_us - d0) / MIN) - 1
    moments = sorted({d0 + n * MIN for n in range(n0, n1 + 1)} | {e_us})                 # M:r14_fire_reads_at_e
    got, files = _run(D, moments, ro, store, packs, workers, expected)
    full = _assemble(got, ro, moments, [e_us], coin=coin if coin in [c for c, s in ro[2]] else '__none__')
    return {n: rs[0] for n, rs in full.items()}, manifest(ro, files)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_D2_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
