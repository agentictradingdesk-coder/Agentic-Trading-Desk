#!/usr/bin/env python3
"""prod_D4_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF D4 mlofi, written from its card
registers/CARD_D4_V3.md (16 rules) and its settings registers/SETTINGS_D4_V1.tsv (12 settings), nothing else: the order flow at the
first 10 levels of each side of the book of one coin in a window of W seconds ending at a moment e, as a ratio (S01 to S05), a gross
(S06 to S10) and the acceleration of the gross (S11), and the market's median coin ratio over 30 s (S12), from the book_snapshot_25
stream (the JUDGE's ruling), with the book seen at e only beside, switched off ('.seen_at_e_off'), and the market's coverage
('S12.coverage'). It reads only through prod_reader_book_snapshot_25_v1.py and stamps through prod_stamper_v2.py. No clock, no
randomness, no file written: the same inputs give the same rows.
  day(D)            every setting at each of the 1,440 minute ends of D, per roster coin (S01 to S11) and for the market (S12)
  at(e_us, coin)    the read at a moment e for the coin named and the market (rule 14)
Both return ({name: [row]} or {name: row}, the source manifest); a row is (coin or MARKET, as_of_us, value or None, known_at_us, stale,
empty_reason, flags): a ratio a Decimal of 6 decimals, a gross an int, the acceleration a Decimal of 4 decimals. stamp_rows() gives the 8
stamps. Every rule is one line marked '# M:r<n>_<name>'. The levels are read block by block (the reader's blocks()), never a whole day
of them at once; of D-1 only the rows from the last one wholly before 00:00 - 150 s are kept (the windows reach 120 s back, the seen rule
15 s more)."""
import csv, datetime, hashlib, os, sys
from decimal import Decimal
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_book_snapshot_25_v1 as BK
import prod_stamper_v2 as ST
US = 1_000_000; MIN = 60 * US; DAY = 86_400 * US; INF = np.iinfo(np.int64).max // 4; NOPX = 1 << 62
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_D4_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
GAP = 15 * US                                                                              # M:r6_normal_gap_15s
NLEV = 10                                                                                  # M:r2_ten_levels
STALE_S = 15
TAIL = 150 * US
CHECKSUM = (BK.ChecksumError,)
PRODUCER = [os.path.abspath(__file__), BK.THIS, os.path.abspath(ST.__file__), SETTINGS]
WINDOWS = {'S%02d' % (i + 1 + 5 * k): w * US for k in range(2) for i, w in enumerate((1, 5, 30, 60, 120))}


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


def half_up_int(g, scale):
    return (2 * g + scale) // (2 * scale)                                                 # M:r4_round_once_half_up


def ratio6(n, g):
    if g == 0:
        return Decimal(0).scaleb(-6)                                                       # M:r5_zero_when_no_flow
    k = (2 * abs(n) * 10 ** 6 + g) // (2 * g)                                              # M:r5_round_once_half_up_away
    return Decimal(-k if n < 0 and k else k).scaleb(-6)


def fixed(x, n):
    """an exact Fraction rounded once to n decimals, half up (a tie away from 0), as a Decimal of n decimals, never -0"""
    k = (2 * abs(x.numerator) * 10 ** n + x.denominator) // (2 * x.denominator)
    return Decimal(-k if x < 0 and k else k).scaleb(-n)


def flows(prev, cur):
    """rule 2 at the first 10 levels: (net, gross) per row, int64 dollars at the common scale; prev and cur are (bp, bq, ap, aq) arrays
    (rows x 10); an empty level is a bid at 0 and an ask at an infinite price, of 0 dollars (O3)"""
    bp0, bq0, ap0, aq0 = prev; bp1, bq1, ap1, aq1 = cur
    a0x = np.where(ap0 == 0, NOPX, ap0); a1x = np.where(ap1 == 0, NOPX, ap1)
    b = np.where(bp1 >= bp0, bp1 * bq1, 0) - np.where(bp1 <= bp0, bp0 * bq0, 0)            # M:r2_bid_flow_per_level
    a = np.where(a1x >= a0x, ap0 * aq0, 0) - np.where(a1x <= a0x, ap1 * aq1, 0)            # M:r2_ask_flow_per_level
    return (b + a).sum(axis=1), (np.abs(b) + np.abs(a)).sum(axis=1)                       # M:r2_sum_over_levels


class Flows:
    """one coin's book rows, the tail of D-1 and D, read block by block (rules 1 and 2); ev() gives a window's value at an end point"""

    def __init__(self, coin, sym, D, store=None, packs=None, expected=None):
        kw = dict(expected=expected, symbol=sym)
        if store:
            kw['store'] = store
        if packs:
            kw['packs'] = os.path.join(packs, 'book_snapshot_25_v1')
        self.rd = rd = BK.BookReader(coin, **kw)
        self.coin, self.D, self.Dp, self.d0 = coin, D, shift(D, -1), BK.d0_us(D)
        pk = {d: rd.pack(d) for d in (self.Dp, D)}                                         # M:r16_checksum (the reader)
        self.has = {d: pk[d]['meta']['state'] != 'NO_FILE' for d in pk}                    # M:r8_missing_or_part_is_no_file
        pp = max(pk[d]['meta']['pp'] for d in pk); qp = max(pk[d]['meta']['qp'] for d in pk); self.scale = 10 ** (pp + qp)   # M:r1_one_scale
        x = pk[self.Dp]; n = len(x['t']); i0 = 0
        if n:
            late = np.flatnonzero(np.maximum(x['t'], x['arr']) >= self.d0 - TAIL); i0 = max((int(late[0]) if len(late) else n) - 1, 0)
            while i0 > 0 and int(x['why'][i0]) & 1:
                i0 -= 1
        cols = {k: [] for k in ('t', 'arr', 'bad', 'dup', 'own', 'net', 'gross')}; prev = None
        for d, lo_d in ((self.Dp, i0), (D, 0)):
            y = pk[d]; ny = len(y['t'])
            if ny - lo_d <= 0:
                continue
            ep, eq = pp - y['meta']['pp'], qp - y['meta']['qp']
            parts = [(lo_d, ny, rd.levels(d, lo=lo_d, hi=ny))] if d == self.Dp else rd.blocks(d)
            for lo, hi, L in parts:
                lo2 = max(lo, lo_d)
                if hi <= lo2:
                    continue
                s = slice(lo2 - lo, hi - lo)
                cur = (L['bid_px'][s, :NLEV] * 10 ** ep, L['bid_qty'][s, :NLEV] * 10 ** eq, L['ask_px'][s, :NLEV] * 10 ** ep, L['ask_qty'][s, :NLEV] * 10 ** eq)
                first = tuple(c[:1] for c in cur) if prev is None else prev
                pv = tuple(np.concatenate([f, c[:-1]]) for f, c in zip(first, cur))
                net, gross = flows(pv, cur)
                if prev is None:
                    net[0] = 0; gross[0] = 0                                               # M:r2_first_row_no_event
                cols['net'].append(net); cols['gross'].append(gross); prev = tuple(c[-1:] for c in cur)
                for k, src in (('t', 't'), ('arr', 'arr'), ('bad', 'bad'), ('dup', 'dup')):
                    cols[k].append(y[src][lo2:hi])
                cols['own'].append((y['why'][lo2:hi] & 1) == 0)
        del pk
        c = {k: np.concatenate(v) if v else np.zeros(0, np.int64) for k, v in cols.items()}; del cols   # M:r1_file_order_dm1_first
        N = len(c['t']); own = c['own'].astype(bool)
        last = np.maximum.accumulate(np.where(own, np.arange(N), -1)) if N else np.zeros(0, np.int64)
        fix = ~own & (last >= 0); t = c['t'].astype(np.int64); arr = c['arr'].astype(np.int64)
        t[fix] = t[last[fix]]; arr[fix] = arr[last[fix]]                                    # M:r1_no_stamp_stands_at_row_before
        self._seen(t[own], arr[own])
        if N >= 2:
            bad = c['bad'][1:].astype(bool) | c['bad'][:-1].astype(bool)                     # M:r7_bad_row_n_or_before
            net = np.where(bad, 0, c['net'][1:]); gross = np.where(bad, 0, c['gross'][1:])
            ts = t[1:]; r = np.maximum(arr[1:], arr[:-1])                                     # M:r2_stamp_of_row_n M:r2_received_later_of_two
            o = np.argsort(ts, kind='stable')
            self.ts, self.r, self.net, self.gross, self.bad, self.dup = ts[o], r[o], net[o], gross[o], bad[o], c['dup'][1:].astype(bool)[o]   # M:r13_repeat_counts_flow_0
        else:
            z = np.zeros(0, np.int64); self.ts = self.r = self.net = self.gross = z; self.bad = self.dup = np.zeros(0, bool)
        self.sources = dict(rd.sources); self.rd = None                                       # the reader's packs freed with it

    def _seen(self, t, arr):
        """the moments the book is not seen (rule 6), as sorted disjoint [start, end]"""
        if len(t) == 0:
            self.us0, self.us1 = np.array([-INF]), np.array([INF]); return
        k = np.maximum(t, arr); o = np.argsort(k, kind='stable'); ks = k[o]; Ms = np.maximum.accumulate(t[o])
        st = np.maximum(ks, Ms + GAP + 1); en = np.append(ks[1:] - 1, INF); keep = st <= en      # M:r6_stamped_in_15s_received_by_u
        self.us0 = np.concatenate([[-INF], st[keep]]); self.us1 = np.concatenate([[ks[0] - 1], en[keep]])

    def hole(self, u0, u1):
        i = int(np.searchsorted(self.us1, u0, 'left'))
        return i < len(self.us1) and self.us0[i] <= u1

    def ev(self, P, W, at_e=False):
        """(reason or None, net, gross, known_at, a repeated row) of a window of W ending at P"""
        if not self.has[self.D] or (P - W - GAP < self.d0 and not self.has[self.Dp]):
            return 'NO_FILE', 0, 0, P, False                                               # M:r8_needed_files
        if (self.hole(P, P) if at_e else self.hole(P - W, P)):
            return 'BOOK_HOLE', 0, 0, P, False                                             # M:r6_seen_every_moment M:r6_seen_at_e_variant
        lo = int(np.searchsorted(self.ts, P - W, 'right')); hi = int(np.searchsorted(self.ts, P, 'right'))   # M:r3_after_start_up_to_end
        m = self.r[lo:hi] <= P                                                              # M:r3_received_by_e
        if self.bad[lo:hi][m].any():
            return 'BAD_INPUT', 0, 0, P, False                                             # M:r7_bad_input
        ka = int(self.r[lo:hi][m].max()) if m.any() else P                                 # M:r12_known_at
        return None, int(self.net[lo:hi][m].sum()), int(self.gross[lo:hi][m].sum()), ka, bool(self.dup[lo:hi][m].any())


COIN_SET = [s['setting'] for s in SET if s['scope'] == 'coin']


def coin_row(coin, P, sid, f, at_e=False):
    """the row of a coin setting at P from its Flows f"""
    if sid == 'S11':
        r60 = f.ev(P, 60 * US, at_e)
        if r60[0] is not None:
            return (coin, P, None, P, r60[0] == 'BOOK_HOLE', r60[0], '')                   # M:r10_reason_of_60s
        if r60[2] == 0:
            return (coin, P, None, P, False, 'NO_FLOW', '')                                # M:r10_no_flow
        g5 = f.ev(P, 5 * US, at_e)[2]
        return (coin, P, fixed(Fraction(12 * g5, r60[2]), 4), r60[3], False, None, 'DUPLICATE_ROW:%s' % coin if r60[4] else '')   # M:r10_rate_5s_over_60s
    reason, net, gross, ka, dup = f.ev(P, WINDOWS[sid], at_e)
    if reason is not None:
        return (coin, P, None, P, reason == 'BOOK_HOLE', reason, '')                       # M:r12_stale_book_hole M:r13_empty_no_flag
    v = half_up_int(gross, f.scale) if int(sid[1:]) > 5 else ratio6(net, gross)           # M:r4_gross_form M:r5_ratio_form
    return (coin, P, v, ka, False, None, 'DUPLICATE_ROW:%s' % coin if dup else '')        # M:r13_flag_duplicate


def coin_job(job):
    coin, sym, D, points, store, packs, expected = job
    f = Flows(coin, sym, D, store, packs, expected); out = {}
    for sid in COIN_SET:
        out[sid] = [coin_row(coin, P, sid, f) for P in points]
        out[sid + '.seen_at_e_off'] = [coin_row(coin, P, sid, f, True) for P in points]    # M:r6_seen_at_e_variant
    out['_s30'] = [f.ev(P, 30 * US) for P in points]                                       # M:r11_the_30s_window
    return coin, out, f.sources


def market_row(P, res):
    """rule 11: res = [(coin, the 30 s window's (reason, net, gross, known_at, dup))]: the S12 row and its coverage"""
    vis = [(c, r) for c, r in res if r[0] is None]
    if not vis:
        rs = {r[0] for c, r in res}
        e = ('MARKET', P, None, P, all(r[0] == 'BOOK_HOLE' for c, r in res), rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY', '')   # M:r11_common_reason
        return e, ('MARKET', P, 0, P, False, None, '')
    xs = sorted(Fraction(r[1], r[2]) if r[2] else Fraction(0) for c, r in vis)              # M:r11_exact_ratios
    n = len(xs); med = xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2         # M:r11_median_mean_of_two_middle
    fl = sorted(['BAD_INPUT:%s' % c for c, r in res if r[0] == 'BAD_INPUT'] + ['DUPLICATE_ROW:%s' % c for c, r in vis if r[4]])   # M:r11_flags
    return ('MARKET', P, fixed(med, 6), max(r[3] for c, r in vis), False, None, ','.join(fl)), ('MARKET', P, len(vis), P, False, None, '')   # M:r11_coverage


def _run(D, points, ro, store, packs, workers, expected):
    jobs = [(c, s, D, points, store, packs, expected) for c, s in (ro[2] if ro else [])]   # M:r15_coins_of_roster
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = p.map(coin_job, jobs, chunksize=1)
    else:
        got = [coin_job(j) for j in jobs]
    files = {}
    for c, o, fs in got:
        files.update(fs)
    return got, files


def manifest(ro, files):
    lines = ['%s@%s' % (os.path.basename(p), h) for p, h in files.items()] + (['%s@%s' % (os.path.basename(ro[0]), ro[1])] if ro else [])
    return ''.join(l + '\n' for l in sorted(set(lines)))


def _assemble(got, ro, points, coin=None):
    out = {}
    for c, o, fs in got:
        if coin is not None and c != coin:
            continue
        for name, rs in o.items():
            if not name.startswith('_'):
                out.setdefault(name, []).extend(rs)
    for k, P in enumerate(points):
        if ro is None:
            v = ('MARKET', P, None, P, False, 'NO_ROSTER', ''); cv = v                      # M:r15_no_roster_every_value
        else:
            v, cv = market_row(P, [(c, o['_s30'][k]) for c, o, fs in got])
        out.setdefault('S12', []).append(v); out.setdefault('S12.coverage', []).append(cv)
    return out


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """every setting at the 1,440 minute ends of D (rule 14): ({name: [row]}, manifest text)"""
    d0 = BK.d0_us(D); points = [d0 + k * MIN for k in range(1440)]                        # M:r14_day_call
    ro = roster(D, forensics); got, files = _run(D, points, ro, store, packs, workers, expected)
    return _assemble(got, ro, points), manifest(ro, files)


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e for the coin named and the market (rule 14): ({name: row}, manifest text)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    ro = roster(D, forensics)
    if ro is None:
        return {s['setting']: ((coin if s['scope'] == 'coin' else 'MARKET'), e_us, None, e_us, False, 'NO_ROSTER', '') for s in SET}, manifest(None, {})
    got, files = _run(D, [e_us], ro, store, packs, workers, expected)                      # M:r14_fire_reads_at_e
    full = _assemble(got, ro, [e_us], coin=coin if coin in [c for c, s in ro[2]] else '__none__')
    return {n: rs[0] for n, rs in full.items()}, manifest(ro, files)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_D4_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
