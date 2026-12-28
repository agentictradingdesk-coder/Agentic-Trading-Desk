#!/usr/bin/env python3
"""prod_D1_v6.py (LAYERS, 15 Oct 2026, PAPER F258). EDITION 6 OF THE PRODUCER OF D1 ofi_top, for the year home L0_y52f11 only (the 2026 line
untouched) = edition 4 (prod_D1_v4.py e872b4bf0ad5d0d0; edition 5, prod_D1_v5.py, is a memory draft not installed and not used here)
with TWO RULES added, by exact replacements (make_onesided_editions_v1.py):
RULE 17, A ROW WITH NO LEVEL ON ONE SIDE IS NOT A BOOK (EDGE1 15 Oct 00:52:51Z (1), (2)): a book_ticker or quotes row whose best bid
price or best ask price is 0 gives no flow: a window whose rows received by e hold a flow from or to such a row is EMPTY with NO_LEVELS
(BAD_INPUT checked first). RULE 18, THE NO-EVENT VALUE NEEDS A GOOD BOOK IN FORCE (ARCH 15 Oct 01:06:07Z, EDGE1 01:09:02Z): the row in
force at the window's start must be a good two-sided row; when it is BAD the window is EMPTY with BAD_INPUT, when it has a side with no
level, EMPTY with NO_LEVELS, never the 0 of 'no flow in a two-sided book' (10 Oct 2025 FILUSDT: 0 at 21:21, 21:30 and 21:37 only
because no row fell in the 1 s window). Rule 18 can change a day with a BAD row: counted (EDGE1 01:09:02Z). EDITION 4 FOLLOWS.
prod_D1_v4.py (CLK for the JUDGE, 7 Oct 2026 13:1xZ, DRAFT; FOR CLK 12:31:06Z SPEED: cpu 160 s -> at most 100 s, the output byte-identical).
PAPER F258. EDITION 4 = edition 3 (prod_D1_v3.py bdfcf507a1d3bf07) with the same values for less CPU, no rule changed (job 8970, one coin
in one process under cProfile: TRX 4.0 s, BTC 10.0 s, of which 241,920 ev() calls a coin, 5.5 s on BTC): Book.ev_all(points, W, at_e)
gives [ev(P, W, at_e) for P in points] with the checks and sums of all the points at once: the needed files and the seen rule by arrays,
each window's rows found by two searches over all the ends, and their sums, maximum of arrival and the bad and repeated marks by one
reduction each over the windows' row ranges; a window holding a row received after its end (the received-by-e rule cuts it) and a
window ending at the last row are read by ev() itself, as before. The same windows asked by two settings (S01 and S06, S02 and S07, ...:
the same W at the same points) are read once. Every other line is edition 3's.
EDITION 3 = edition 2 (prod_D1_v2.py 646ce6173c7d3a78) with the same values from less memory, no rule changed: Book reads D-1 and lets its
pack go (its tail copied) before it reads D (edition 2 held both packs whole); the flows are made with fewer arrays alive at once (each
input column dropped once used, in-place subtraction, no reordering copy when the stamps are already in order). On BTC of 21 Jul edition
2's one-coin peak was 5.9 GB. And day(..., budget_mb) runs the coins through pool_budget_v2 (heaviest first, at most budget_mb of
expected peaks at once; budget_mb None: Pool.map as edition 2). Every other line is edition 2's.
EDITION 2: prod_D1_v2.py (CLK for the JUDGE, 6 Oct 2026, board p4). PAPER F258. EDITION 2 = edition 1 (prod_D1_v1.py abd31664c1bc520c) + RULE 16 of
CARD_D1_V2.md, the clock (the owner, 5 Oct 2026, ruling 3 B; the one-clock rule, the JUDGE's FOR CLK 14:10:50Z; the list of record
registers/METRIC_CLOCK_FIFTHS_V2.tsv f0d591017d6df718): day(D) gives each setting at every step of its own clock, SETTINGS_D1_V2.tsv
step_s: S01, S02, S06 and S07 every 5 s (the 17,280 moments 00:00:00 to 23:59:55), S03 and S08 every 30 s (the 2,880 moments 00:00:00 to
23:59:30), each with its variants beside (.quotes_off, .seen_at_e_off), every other setting at the 1,440 minute ends as before; a step's
value is the setting's value with the window ending there (rules 3 to 11 unchanged); every minute end is a step of every clock and its
row is edition 1's; every as_of is a mark of the 5 s grid; at(e) is unchanged. Nothing else changes.
EDITION 1, as written: prod_D1_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF D1 ofi_top, written from its card
registers/CARD_D1_V1.md (15 rules) and its settings registers/SETTINGS_D1_V1.tsv (10 settings), nothing else: the order flow at the top
of the book of one coin in a window of W seconds (1, 5, 30, 60, 120) ending at a moment e, as a ratio (net over gross, 6 decimals) or a
gross (whole dollars), from the book_ticker stream (the JUDGE's ruling), with the quotes stream beside, switched off. It reads only
through prod_reader_book_ticker_v2.py and prod_reader_quotes_v2.py and stamps through prod_stamper_v2.py. No clock, no randomness, no
file written: the same inputs give the same rows.
  day(D)            every setting at each of the 1,440 minute ends of D, per roster coin, with the variants beside, switched off:
                    '<setting>.quotes_off' (rules 1 to 14 on the quotes stream) and '<setting>.seen_at_e_off' (seen at e only, O2 B)
  at(e_us, coin)    the read at a moment e for the coin named: every setting is a fire-second setting, its window ends at e (rule 12)
Both return ({name: [row]} or {name: row}, the source manifest); a row is (coin, as_of_us, value or None, known_at_us, stale,
empty_reason, flags): a ratio is a Decimal with 6 decimals, a gross an int. stamp_rows() gives the 8 stamps. Every rule is one line
marked '# M:r<n>_<name>' (n = the card's rule number). Of D-1 only the rows from the last one wholly before 00:00 - 160 s are kept (the
windows reach 120 s back and the seen rule 30 s more): the same values, a BTC day of D-1 is not held."""
import csv, datetime, hashlib, os, sys
from decimal import Decimal
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_book_ticker_v2 as BT
import prod_reader_quotes_v2 as QT
import prod_stamper_v2 as ST
import pool_budget_v2 as PB
US = 1_000_000; MIN = 60 * US; DAY = 86_400 * US; INF = np.iinfo(np.int64).max // 4
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_D1_V2.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
STEP = {s['setting']: int(s['step_s']) for s in SET}                                       # M:r16_step_of_each_setting
assert all(v in (5, 30, 60) for v in STEP.values()), STEP
GRID_US = min(STEP.values()) * US                                                          # M:r16_every_step_is_on_the_finest
GAP = 30 * US                                                                              # M:r6_normal_gap_30s
ORDER = ('NO_FILE', 'BOOK_HOLE', 'BAD_INPUT')                                              # M:r9_reason_order
STALE_S = 30                                                                               # M:r10_max_staleness_30s
TAIL = 160 * US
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
        return None                                                                       # M:r13_no_roster
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return p, ST.sha16(p), [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in rows]   # M:r13_roster_symbols


def half_up_int(g, scale):
    return (2 * g + scale) // (2 * scale)                                                 # M:r4_round_once_half_up


def ratio6(n, g):
    if g == 0:
        return Decimal(0).scaleb(-6)                                                       # M:r5_zero_when_no_flow
    k = (2 * abs(n) * 10 ** 6 + g) // (2 * g)                                              # M:r5_round_once_half_up_away
    return Decimal(-k if n < 0 and k else k).scaleb(-6)                                    # M:r5_never_minus_zero


class Book:
    """one coin's rows of one stream, the tail of D-1 and D, read once (rules 1 and 2); ev() gives a setting's value at an end point"""

    def __init__(self, coin, sym, D, st, store=None, packs=None, expected=None):
        kw = dict(expected=expected, symbol=sym)
        if store:
            kw['store'] = store
        if packs:
            kw['packs'] = os.path.join(packs, {'bt': BT.PACK_DIR, 'qt': QT.PACK_DIR}[st])
        self.rd = rd = READER[st](coin, **kw)
        self.coin, self.D, self.Dp, self.d0 = coin, D, shift(D, -1), BT.d0_us(D)
        cols = {k: [] for k in ('t', 'arr', 'bp', 'bq', 'ap', 'aq', 'bad', 'dup', 'own')}; self.has, meta = {}, {}
        for d in (self.Dp, D):
            x = rd.pack(d)                                                                  # M:r14_checksum (the readers check every file)
            self.has[d] = x['meta']['status'] != 'NO_FILE'                                  # M:r8_missing_or_part_is_no_file
            meta[d] = (x['meta']['pp'], x['meta']['qp']); n = len(x['t']); lo = 0
            if d == self.Dp and n:
                k = np.maximum(x['t'], x['arr']); late = np.flatnonzero(k >= self.d0 - TAIL)
                lo = max((int(late[0]) if len(late) else n) - 1, 0)
                while lo > 0 and int(x['why'][lo]) in (1, 2):
                    lo -= 1
                del k, late
            sl = slice(lo, n); cp = (lambda v: v.copy()) if d == self.Dp else (lambda v: v)  # edition 3: D-1's tail copied, its pack let go
            cols['t'].append(cp(x['t'][sl])); cols['arr'].append(cp(x['arr'][sl]))
            cols['bp'].append(cp(x['bid_px'][sl])); cols['ap'].append(cp(x['ask_px'][sl]))
            cols['bq'].append(cp(x['bid_qty'][sl])); cols['aq'].append(cp(x['ask_qty'][sl]))
            cols['bad'].append(cp(x['bad'][sl])); cols['dup'].append(cp(x['dup'][sl]))
            cols['own'].append(~np.isin(x['why'][sl], (1, 2)))
            rd.forget(d); del x
        pp = max(meta[d][0] for d in meta); qp = max(meta[d][1] for d in meta)
        self.scale = 10 ** (pp + qp)                                                        # M:r1_one_scale
        for i, d in enumerate((self.Dp, D)):
            ep, eq = pp - meta[d][0], qp - meta[d][1]
            for k, e in (('bp', ep), ('ap', ep), ('bq', eq), ('aq', eq)):
                cols[k][i] = cols[k][i] * 10 ** e
        one = np.concatenate([(b == 0) | (a == 0) for b, a in zip(cols['bp'], cols['ap'])]) if cols['bp'] else np.zeros(0, bool)   # M:r17_no_level_on_a_side
        c = {}
        for k in list(cols):
            c[k] = np.concatenate(cols[k]) if cols[k] else np.zeros(0, np.int64); del cols[k]   # M:r1_file_order_dm1_first
        del cols
        N = len(c['t']); own = c['own'].astype(bool)
        last = np.maximum.accumulate(np.where(own, np.arange(N), -1)) if N else np.zeros(0, np.int64)
        fix = ~own & (last >= 0)
        c['t'][fix] = c['t'][last[fix]]; c['arr'][fix] = c['arr'][last[fix]]              # M:r1_no_stamp_stands_at_row_before
        del last, fix
        self._seen(c['t'][own], c['arr'][own])
        del own, c['own']
        if N >= 2:
            bp0, bp1, bq0, bq1 = c['bp'][:-1], c['bp'][1:], c['bq'][:-1], c['bq'][1:]
            b = np.where(bp1 >= bp0, bp1 * bq1, 0); b -= np.where(bp1 <= bp0, bp0 * bq0, 0)  # M:r2_bid_flow
            del bp0, bp1, bq0, bq1, c['bp'], c['bq']
            ap0, ap1, aq0, aq1 = c['ap'][:-1], c['ap'][1:], c['aq'][:-1], c['aq'][1:]
            a = np.where(ap1 >= ap0, ap0 * aq0, 0); a -= np.where(ap1 <= ap0, ap1 * aq1, 0)  # M:r2_ask_flow
            del ap0, ap1, aq0, aq1, c['ap'], c['aq']
            bad = c['bad'][1:] | c['bad'][:-1]                                              # M:r7_bad_row_n_or_before
            nolev, onecur, badcur = one[1:] | one[:-1], one[1:], c['bad'][1:].astype(bool)  # M:r17_flow_from_or_to_a_one_sided_row M:r18_row_in_force
            net = np.where(bad, 0, b + a)                                                   # M:r2_net_and_gross
            np.abs(b, out=b); np.abs(a, out=a); b += a; del a
            gross = np.where(bad, 0, b); del b
            ts = c['t'][1:]; r = np.maximum(c['arr'][1:], c['arr'][:-1])                   # M:r2_stamp_of_row_n M:r2_received_later_of_two
            dup = c['dup'][1:].astype(bool)                                                 # M:r11_repeat_counts_flow_0
            if bool(np.all(ts[1:] >= ts[:-1])):
                self.ts, self.r, self.net, self.gross, self.bad, self.dup = ts, r, net, gross, bad, dup   # edition 3: in order already
                self.nolev, self.onecur, self.badcur = nolev, onecur, badcur
            else:
                o = np.argsort(ts, kind='stable')
                self.ts, self.r, self.net, self.gross, self.bad, self.dup = ts[o], r[o], net[o], gross[o], bad[o], dup[o]
                self.nolev, self.onecur, self.badcur = nolev[o], onecur[o], badcur[o]
        else:
            z = np.zeros(0, np.int64)
            self.ts, self.r, self.net, self.gross = z, z, z, z; self.bad = self.dup = np.zeros(0, bool)
            self.nolev = self.onecur = self.badcur = np.zeros(0, bool)
        self.sources = dict(rd.sources)

    def _seen(self, t, arr):
        """the moments the book is not seen (rule 6), as sorted disjoint [start, end] in microseconds"""
        if len(t) == 0:
            self.us0, self.us1 = np.array([-INF]), np.array([INF]); return
        k = np.maximum(t, arr); o = np.argsort(k, kind='stable'); ks = k[o]; Ms = np.maximum.accumulate(t[o])
        st = np.maximum(ks, Ms + GAP + 1); en = np.append(ks[1:] - 1, INF)                 # M:r6_stamped_in_30s_received_by_u
        keep = st <= en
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
        if self.bad[lo:hi][m].any() or (lo > 0 and self.badcur[lo - 1]):
            return 'BAD_INPUT', 0, 0, P, False                                             # M:r7_bad_input M:r18_row_in_force_bad
        if self.nolev[lo:hi][m].any() or (lo > 0 and self.onecur[lo - 1]):
            return 'NO_LEVELS', 0, 0, P, False                                             # M:r17_not_a_book M:r18_row_in_force_one_sided
        ka = int(self.r[lo:hi][m].max()) if m.any() else P                                 # M:r10_known_at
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
            if lo[k] > 0 and self.badcur[lo[k] - 1]:
                out[k] = ('BAD_INPUT', 0, 0, pts[k], False); continue                     # M:r18_row_in_force_bad
            if lo[k] > 0 and self.onecur[lo[k] - 1]:
                out[k] = ('NO_LEVELS', 0, 0, pts[k], False); continue                     # M:r18_row_in_force_one_sided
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
            prev = np.maximum(lo[q] - 1, 0); has = lo[q] > 0
            bad = bad | (has & self.badcur[prev])                                           # M:r18_row_in_force_bad
            nol = np.logical_or.reduceat(self.nolev, idx)[0::2] | (has & self.onecur[prev])   # M:r17_not_a_book M:r18_row_in_force_one_sided
            ql, lt, bl, nl, gl, dl, rl = q.tolist(), late.tolist(), bad.tolist(), net.tolist(), gross.tolist(), dup.tolist(), rmax.tolist()
            ol = nol.tolist()
            for j, k in enumerate(ql):
                if lt[j]:
                    out[k] = self.ev(pts[k], W, at_e)
                elif bl[j]:
                    out[k] = ('BAD_INPUT', 0, 0, pts[k], False)                             # M:r7_bad_input
                elif ol[j]:
                    out[k] = ('NO_LEVELS', 0, 0, pts[k], False)                             # M:r17_not_a_book
                else:
                    out[k] = (None, nl[j], gl[j], rl[j], dl[j])                             # M:r10_known_at
        if not hasattr(self, '_evs'):
            self._evs = {}
        self._evs[key] = out
        return out


def coin_job(job):
    """every setting and variant of one coin at the points: {name: [row]}, its sources"""
    coin, sym, D, points, store, packs, expected, mode = job
    out = {}; src = {}
    for st in ('bt', 'qt'):
        b = Book(coin, sym, D, st, store, packs, expected); src.update(b.sources)
        for s in SET:
            W = int(s['window_s']) * US; gross_form = s['form'] == 'gross'
            names = [(s['setting'] if st == 'bt' else s['setting'] + '.quotes_off', False)] + ([(s['setting'] + '.seen_at_e_off', True)] if st == 'bt' else [])   # M:r15_quotes_beside M:r6_seen_at_e_variant
            for name, at_e in names:
                pts = own(points, s['setting'], b.d0) if mode == 'day' else points                # M:r16_value_at_the_step M:r12_fire_second_unchanged
                out[name] = [row(coin, P, e, b.scale, gross_form) for P, e in zip(pts, b.ev_all(pts, W, at_e))]   # edition 4
        del b
    return coin, out, src


def own(points, sid, d0):
    """rule 16: the points of setting sid's own clock among the day call's points (d0 the day's 00:00:00)"""
    return [P for P in points if (P - d0) % (STEP[sid] * US) == 0]                           # M:r16_own_step


def row(coin, P, r, scale, gross_form):
    reason, net, gross, ka, dup = r
    if reason is not None:
        return (coin, P, None, P, reason == 'BOOK_HOLE', reason, '')                       # M:r10_stale_exactly_book_hole M:r11_empty_no_flag
    v = half_up_int(gross, scale) if gross_form else ratio6(net, gross)                    # M:r4_gross_form M:r5_ratio_form
    return (coin, P, v, ka, False, None, 'DUPLICATE_ROW:%s' % coin if dup else '')        # M:r11_flag_duplicate


EST_K, EST_B = 13, 300                                                                     # edition 3: MB of peak per MB of book_ticker pack read, plus a base


def _run(D, points, ro, store, packs, workers, expected, only=None, mode='day', budget_mb=None):
    jobs = [(c, s, D, points, store, packs, expected, mode) for c, s in (ro[2] if ro else []) if only is None or c == only]   # M:r13_coins_of_roster
    if budget_mb and workers > 1 and len(jobs) > 1:
        est = [PB.est_mb(packs or PT.PACKS, j[1], (shift(D, -1), D), EST_K, EST_B) for j in jobs]
        got = PB.run(coin_job, jobs, workers, budget_mb, est)                               # edition 3: the memory budget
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


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, budget_mb=None):
    """every setting at each step of its own clock in D (rule 16; 60 s: the 1,440 minute ends): ({name: [row]}, manifest text)"""
    d0 = BT.d0_us(D); points = [d0 + k * GRID_US for k in range(DAY // GRID_US)]          # M:r16_steps_of_D
    ro = roster(D, forensics); got, files = _run(D, points, ro, store, packs, workers, expected, budget_mb=budget_mb)
    out = {}
    for c, o, f in got:
        for name, rs in o.items():
            out.setdefault(name, []).extend(rs)
    return out, manifest(ro, files)


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e for the coin named (rule 12): ({name: row}, manifest text)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    ro = roster(D, forensics)
    if ro is None:
        return {s['setting']: (coin, e_us, None, e_us, False, 'NO_ROSTER', '') for s in SET}, manifest(None, {})   # M:r13_no_roster_every_value
    got, files = _run(D, [e_us], ro, store, packs, 1, expected, only=coin, mode='at')      # M:r12_fire_window_ends_at_e
    out = {}
    for c, o, f in got:
        out.update({name: rs[0] for name, rs in o.items()})
    return out, manifest(ro, files)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_D1_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
