#!/usr/bin/env python3
"""prod_D4_v4.py (LAYERS, 15 Oct 2026, PAPER F258). EDITION 4 OF THE PRODUCER OF D4 mlofi, for the year home L0_y52f11 only (the 2026 line
untouched) = edition 3 (prod_D4_v3.py ff9defe40f81420c) with ONE RULE added, by exact replacements (make_onesided_editions_v1.py):
RULE 18, A ROW WITH NO LEVEL ON ONE SIDE IS NOT A BOOK (EDGE1's ruling 15 Oct 00:52:51Z (1) and (2), FAILURES_V7 152): a book_snapshot_25
row whose pack counts no filled bid level (nb 0) or no filled ask level (na 0) gives no flow: a window whose rows received by e hold a
flow from or to such a row, or whose row in force at the window's start is such a row, is EMPTY with NO_LEVELS (BAD_INPUT is checked
first and keeps its place). Edition 3 read an empty side as a bid at 0 and an ask at an infinite price (O3), so on 10 Oct 2025 FILUSDT
21:18:08.500Z to 21:45:10.350Z (no bid level, 12,636 rows, bad 0) it gave a number made from one side at all 27 minute ends. The coin
with NO_LEVELS is left out of S12 and its coverage (market_row() keeps only coins with no reason). On a day with no such row every value
is edition 3's, byte for byte. EDITION 3 FOLLOWS.
prod_D4_v3.py (CLK for the JUDGE, 7 Oct 2026 13:3xZ, DRAFT; FOR CLK 12:31:06Z and 13:13:14Z SPEED: cpu 142 s -> at most 80, a peak of 6 GB
at most, the output byte-identical). PAPER F258. EDITION 3 = edition 2 (prod_D4_v2.py, installed) with the same values for less CPU and
memory, no rule changed (job 9049, ETH of 20 Jul, one coin under cProfile: 4.8 s, of which 233,280 ev() calls 2.8 s; one coin's peak
1,160 MB): (1) Flows.ev_all(points, W, at_e) gives [ev(P, W, at_e) for P in points] with the checks and sums of all the points at once (the
same method as prod_D1_v4's: the needed files and the seen rule by arrays, each window's rows by two searches over all the ends, their sums,
latest arrival and bad and repeated marks by one reduction each over the windows' row ranges; a window holding a row received after its
end, or ending at the last row, read by ev() itself); a window asked by two settings (S01 and S06, ...; S11's 5 s and 60 s) read once;
coin_job builds each row from those values exactly as coin_row did; (2) day(..., budget_mb) runs the coins through pool_budget_v2 (heaviest
first, at most budget_mb of expected peaks at once, one coin per process; budget_mb None: Pool.map as edition 2). Every other line is
edition 2's.
EDITION 2: prod_D4_v2.py (CLK for the JUDGE, 6 Oct 2026, board p4). PAPER F258. EDITION 2 = edition 1 (prod_D4_v1.py 9fb5a524582673ee) + RULE 17 of
CARD_D4_V4.md, the clock (the owner, 5 Oct 2026, ruling 3 B; the one-clock rule, the JUDGE's FOR CLK 14:10:50Z; the list of record
registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718): day(D) gives each setting at every step of its own clock, SETTINGS_D4_V2.tsv
step_s: S01, S02, S06, S07 and S11 every 5 s (the 17,280 moments 00:00:00 to 23:59:55), S03 and S08 every 30 s, and the market's S12
(and its coverage) every 30 s (the 2,880 moments 00:00:00 to 23:59:30), each coin setting with its .seen_at_e_off beside; every other
setting at the 1,440 minute ends as before; a step's value is the setting's value with its window(s) ending there (rules 3 to 13); every
minute end is a step of every clock and its row is edition 1's; every as_of is a mark of the 5 s grid; at(e) is unchanged. Nothing else.
EDITION 1, as written: prod_D4_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF D4 mlofi, written from its card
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
import pool_budget_v2 as PB
US = 1_000_000; MIN = 60 * US; DAY = 86_400 * US; INF = np.iinfo(np.int64).max // 4; NOPX = 1 << 62
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_D4_V2.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
STEP = {s['setting']: int(s['step_s']) for s in SET}                                       # M:r17_step_of_each_setting
assert all(v in (5, 30, 60) for v in STEP.values()), STEP
GRID_US = min(STEP.values()) * US                                                          # M:r17_every_step_is_on_the_finest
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
        cols = {k: [] for k in ('t', 'arr', 'bad', 'dup', 'own', 'net', 'gross', 'one')}; prev = None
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
                cols['one'].append((y['nb'][lo2:hi] == 0) | (y['na'][lo2:hi] == 0))              # M:r18_no_level_on_a_side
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
            one = c['one'].astype(bool)
            self.nolev, self.onecur = (one[1:] | one[:-1])[o], one[1:][o]                  # M:r18_flow_from_or_to_a_one_sided_row M:r18_row_in_force
        else:
            z = np.zeros(0, np.int64); self.ts = self.r = self.net = self.gross = z; self.bad = self.dup = np.zeros(0, bool)
            self.nolev = self.onecur = np.zeros(0, bool)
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
        if self.nolev[lo:hi][m].any() or (lo > 0 and self.onecur[lo - 1]):
            return 'NO_LEVELS', 0, 0, P, False                                             # M:r18_not_a_book
        ka = int(self.r[lo:hi][m].max()) if m.any() else P                                 # M:r12_known_at
        return None, int(self.net[lo:hi][m].sum()), int(self.gross[lo:hi][m].sum()), ka, bool(self.dup[lo:hi][m].any())


    def ev_all(self, pts, W, at_e=False):
        """edition 4: [ev(P, W, at_e) for P in pts], the points at once; a window read before (the same W, at_e and points) given again"""
        key = (W, at_e, tuple(pts))
        got = self._evs.get(key) if hasattr(self, '_evs') else None
        if got is not None:
            return got
        n = len(pts); P = np.asarray(pts, np.int64); out = [None] * n
        nf = np.full(n, not self.has[self.D]) | ((P - W - GAP < self.d0) & (not self.has[self.Dp]))   # M:r8_needed_files
        u0 = P if at_e else P - W
        i = np.searchsorted(self.us1, u0, 'left'); m1 = len(self.us1)
        hole = (i < m1) & (self.us0[np.minimum(i, m1 - 1)] <= P)                            # M:r6_seen_every_moment M:r6_seen_at_e_variant
        lo = np.searchsorted(self.ts, P - W, 'right'); hi = np.searchsorted(self.ts, P, 'right')   # M:r3_after_start_up_to_end
        N = len(self.ts)
        for k in np.flatnonzero(nf).tolist():
            out[k] = ('NO_FILE', 0, 0, pts[k], False)
        for k in np.flatnonzero(~nf & hole).tolist():
            out[k] = ('BOOK_HOLE', 0, 0, pts[k], False)
        live = ~nf & ~hole
        for k in np.flatnonzero(live & (lo >= hi)).tolist():
            if lo[k] > 0 and self.onecur[lo[k] - 1]:
                out[k] = ('NO_LEVELS', 0, 0, pts[k], False); continue                     # M:r18_row_in_force
            out[k] = (None, 0, 0, pts[k], False)                                            # an empty window: no row, known at P
        for k in np.flatnonzero(live & (lo < hi) & (hi >= N)).tolist():
            out[k] = self.ev(pts[k], W, at_e)                                               # a window ending at the last row: ev() itself
        q = np.flatnonzero(live & (lo < hi) & (hi < N))
        if len(q):
            idx = np.empty(2 * len(q), np.int64); idx[0::2] = lo[q]; idx[1::2] = hi[q]
            rmax = np.maximum.reduceat(self.r, idx)[0::2]
            Pq = P[q]; late = rmax > Pq                                                     # M:r3_received_by_e (a row received after e: ev() itself)
            bad = np.logical_or.reduceat(self.bad, idx)[0::2]
            net = np.add.reduceat(self.net, idx)[0::2]; gross = np.add.reduceat(self.gross, idx)[0::2]
            dup = np.logical_or.reduceat(self.dup, idx)[0::2]
            nol = np.logical_or.reduceat(self.nolev, idx)[0::2] | ((lo[q] > 0) & self.onecur[np.maximum(lo[q] - 1, 0)])   # M:r18_not_a_book
            ql, lt, bl, nl, gl, dl, rl = q.tolist(), late.tolist(), bad.tolist(), net.tolist(), gross.tolist(), dup.tolist(), rmax.tolist()
            ol = nol.tolist()
            for j, k in enumerate(ql):
                if lt[j]:
                    out[k] = self.ev(pts[k], W, at_e)
                elif bl[j]:
                    out[k] = ('BAD_INPUT', 0, 0, pts[k], False)                             # M:r7_bad_input
                elif ol[j]:
                    out[k] = ('NO_LEVELS', 0, 0, pts[k], False)                             # M:r18_not_a_book
                else:
                    out[k] = (None, nl[j], gl[j], rl[j], dl[j])                             # M:r12_known_at
        if not hasattr(self, '_evs'):
            self._evs = {}
        self._evs[key] = out
        return out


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


def coin_row_ev(coin, P, sid, f, e, e5=None):
    """edition 3: coin_row's row from the window's values already read (e: the setting's window, or S11's 60 s; e5: S11's 5 s)"""
    if sid == 'S11':
        r60 = e
        if r60[0] is not None:
            return (coin, P, None, P, r60[0] == 'BOOK_HOLE', r60[0], '')                   # M:r10_reason_of_60s
        if r60[2] == 0:
            return (coin, P, None, P, False, 'NO_FLOW', '')                                # M:r10_no_flow
        g5 = e5[2]
        return (coin, P, fixed(Fraction(12 * g5, r60[2]), 4), r60[3], False, None, 'DUPLICATE_ROW:%s' % coin if r60[4] else '')   # M:r10_rate_5s_over_60s
    reason, net, gross, ka, dup = e
    if reason is not None:
        return (coin, P, None, P, reason == 'BOOK_HOLE', reason, '')                       # M:r12_stale_book_hole M:r13_empty_no_flag
    v = half_up_int(gross, f.scale) if int(sid[1:]) > 5 else ratio6(net, gross)           # M:r4_gross_form M:r5_ratio_form
    return (coin, P, v, ka, False, None, 'DUPLICATE_ROW:%s' % coin if dup else '')        # M:r13_flag_duplicate


def coin_job(job):
    coin, sym, D, points, store, packs, expected, mode = job
    f = Flows(coin, sym, D, store, packs, expected); out = {}
    pts = (lambda sid: own(points, sid, f.d0)) if mode == 'day' else (lambda sid: points)   # M:r17_value_at_the_step M:r14_fire_reads_at_e
    for sid in COIN_SET:
        ps = pts(sid)
        for name, at_e in ((sid, False), (sid + '.seen_at_e_off', True)):                   # M:r6_seen_at_e_variant
            if sid == 'S11':
                e60, e5 = f.ev_all(ps, 60 * US, at_e), f.ev_all(ps, 5 * US, at_e)
                out[name] = [coin_row_ev(coin, P, sid, f, a, b) for P, a, b in zip(ps, e60, e5)]
            else:
                out[name] = [coin_row_ev(coin, P, sid, f, a) for P, a in zip(ps, f.ev_all(ps, WINDOWS[sid], at_e))]   # edition 3
    out['_s30'] = list(f.ev_all(pts('S12'), 30 * US))                                      # M:r11_the_30s_window M:r17_S12_at_its_step
    return coin, out, f.sources


def own(points, sid, d0):
    """rule 17: the points of setting sid's own clock among the day call's points (d0 the day's 00:00:00)"""
    return [P for P in points if (P - d0) % (STEP[sid] * US) == 0]                           # M:r17_own_step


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


EST_K, EST_B = 6, 200                                                                      # edition 3: MB of peak per MB of book_snapshot_25 pack read, plus a base


def _run(D, points, ro, store, packs, workers, expected, mode='day', budget_mb=None):
    jobs = [(c, s, D, points, store, packs, expected, mode) for c, s in (ro[2] if ro else [])]   # M:r15_coins_of_roster
    if budget_mb and workers > 1 and len(jobs) > 1:
        est = [PB.est_mb(packs or PT.PACKS, j[0], (shift(D, -1), D), EST_K, EST_B, family='book_snapshot_25_v1') for j in jobs]
        got = PB.run(coin_job, jobs, workers, budget_mb, est)                               # edition 3: the memory budget
    elif workers > 1 and len(jobs) > 1:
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


def _assemble(got, ro, points, coin=None, mpoints=None):
    out = {}
    for c, o, fs in got:
        if coin is not None and c != coin:
            continue
        for name, rs in o.items():
            if not name.startswith('_'):
                out.setdefault(name, []).extend(rs)
    for k, P in enumerate(points if mpoints is None else mpoints):                         # M:r17_S12_at_its_step
        if ro is None:
            v = ('MARKET', P, None, P, False, 'NO_ROSTER', ''); cv = v                      # M:r15_no_roster_every_value
        else:
            v, cv = market_row(P, [(c, o['_s30'][k]) for c, o, fs in got])
        out.setdefault('S12', []).append(v); out.setdefault('S12.coverage', []).append(cv)
    return out


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, budget_mb=None):
    """every setting at each step of its own clock in D (rule 17; 60 s: the 1,440 minute ends): ({name: [row]}, manifest text)"""
    d0 = BK.d0_us(D); points = [d0 + k * GRID_US for k in range(DAY // GRID_US)]          # M:r17_steps_of_D
    ro = roster(D, forensics); got, files = _run(D, points, ro, store, packs, workers, expected, budget_mb=budget_mb)
    return _assemble(got, ro, points, mpoints=own(points, 'S12', d0)), manifest(ro, files)


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e for the coin named and the market (rule 14): ({name: row}, manifest text)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    ro = roster(D, forensics)
    if ro is None:
        return {s['setting']: ((coin if s['scope'] == 'coin' else 'MARKET'), e_us, None, e_us, False, 'NO_ROSTER', '') for s in SET}, manifest(None, {})
    got, files = _run(D, [e_us], ro, store, packs, workers, expected, mode='at')           # M:r14_fire_reads_at_e
    full = _assemble(got, ro, [e_us], coin=coin if coin in [c for c, s in ro[2]] else '__none__')
    return {n: rs[0] for n, rs in full.items()}, manifest(ro, files)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_D4_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
