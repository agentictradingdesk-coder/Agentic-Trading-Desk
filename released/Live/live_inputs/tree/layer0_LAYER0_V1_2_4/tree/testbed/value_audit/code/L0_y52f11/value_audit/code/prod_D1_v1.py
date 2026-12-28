#!/usr/bin/env python3
"""prod_D1_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF D1 ofi_top, written from its card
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
US = 1_000_000; MIN = 60 * US; DAY = 86_400 * US; INF = np.iinfo(np.int64).max // 4
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_D1_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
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
        pk = {d: rd.pack(d) for d in (self.Dp, D)}                                         # M:r14_checksum (the readers check every file)
        self.has = {d: pk[d]['meta']['status'] != 'NO_FILE' for d in pk}                    # M:r8_missing_or_part_is_no_file
        pp = max(pk[d]['meta']['pp'] for d in pk); qp = max(pk[d]['meta']['qp'] for d in pk)
        self.scale = 10 ** (pp + qp)                                                        # M:r1_one_scale
        cols = {k: [] for k in ('t', 'arr', 'bp', 'bq', 'ap', 'aq', 'bad', 'dup', 'own')}
        for d in (self.Dp, D):
            x = pk[d]; n = len(x['t']); lo = 0
            if d == self.Dp and n:
                k = np.maximum(x['t'], x['arr']); late = np.flatnonzero(k >= self.d0 - TAIL)
                lo = max((int(late[0]) if len(late) else n) - 1, 0)
                while lo > 0 and int(x['why'][lo]) in (1, 2):
                    lo -= 1
            ep, eq = pp - x['meta']['pp'], qp - x['meta']['qp']
            sl = slice(lo, n)
            cols['t'].append(x['t'][sl]); cols['arr'].append(x['arr'][sl])
            cols['bp'].append(x['bid_px'][sl] * 10 ** ep); cols['ap'].append(x['ask_px'][sl] * 10 ** ep)
            cols['bq'].append(x['bid_qty'][sl] * 10 ** eq); cols['aq'].append(x['ask_qty'][sl] * 10 ** eq)
            cols['bad'].append(x['bad'][sl]); cols['dup'].append(x['dup'][sl])
            cols['own'].append(~np.isin(x['why'][sl], (1, 2)))
        for d in (self.Dp, D):
            rd.forget(d)
        del pk
        c = {k: np.concatenate(v) if v else np.zeros(0, np.int64) for k, v in cols.items()}; del cols   # M:r1_file_order_dm1_first
        N = len(c['t']); own = c['own'].astype(bool)
        last = np.maximum.accumulate(np.where(own, np.arange(N), -1)) if N else np.zeros(0, np.int64)
        fix = ~own & (last >= 0)
        c['t'][fix] = c['t'][last[fix]]; c['arr'][fix] = c['arr'][last[fix]]              # M:r1_no_stamp_stands_at_row_before
        self._seen(c['t'][own], c['arr'][own])
        if N >= 2:
            bp0, bp1, bq0, bq1 = c['bp'][:-1], c['bp'][1:], c['bq'][:-1], c['bq'][1:]
            ap0, ap1, aq0, aq1 = c['ap'][:-1], c['ap'][1:], c['aq'][:-1], c['aq'][1:]
            b = np.where(bp1 >= bp0, bp1 * bq1, 0) - np.where(bp1 <= bp0, bp0 * bq0, 0)    # M:r2_bid_flow
            a = np.where(ap1 >= ap0, ap0 * aq0, 0) - np.where(ap1 <= ap0, ap1 * aq1, 0)    # M:r2_ask_flow
            bad = c['bad'][1:] | c['bad'][:-1]                                              # M:r7_bad_row_n_or_before
            net = np.where(bad, 0, b + a); gross = np.where(bad, 0, np.abs(b) + np.abs(a))  # M:r2_net_and_gross
            ts = c['t'][1:]; r = np.maximum(c['arr'][1:], c['arr'][:-1])                   # M:r2_stamp_of_row_n M:r2_received_later_of_two
            dup = c['dup'][1:].astype(bool)                                                 # M:r11_repeat_counts_flow_0
            o = np.argsort(ts, kind='stable')
            self.ts, self.r, self.net, self.gross, self.bad, self.dup = ts[o], r[o], net[o], gross[o], bad[o], dup[o]
        else:
            z = np.zeros(0, np.int64)
            self.ts, self.r, self.net, self.gross = z, z, z, z; self.bad = self.dup = np.zeros(0, bool)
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
        if self.bad[lo:hi][m].any():
            return 'BAD_INPUT', 0, 0, P, False                                             # M:r7_bad_input
        ka = int(self.r[lo:hi][m].max()) if m.any() else P                                 # M:r10_known_at
        return None, int(self.net[lo:hi][m].sum()), int(self.gross[lo:hi][m].sum()), ka, bool(self.dup[lo:hi][m].any())


def coin_job(job):
    """every setting and variant of one coin at the points: {name: [row]}, its sources"""
    coin, sym, D, points, store, packs, expected = job
    out = {}; src = {}
    for st in ('bt', 'qt'):
        b = Book(coin, sym, D, st, store, packs, expected); src.update(b.sources)
        for s in SET:
            W = int(s['window_s']) * US; gross_form = s['form'] == 'gross'
            names = [(s['setting'] if st == 'bt' else s['setting'] + '.quotes_off', False)] + ([(s['setting'] + '.seen_at_e_off', True)] if st == 'bt' else [])   # M:r15_quotes_beside M:r6_seen_at_e_variant
            for name, at_e in names:
                out[name] = [row(coin, P, b.ev(P, W, at_e), b.scale, gross_form) for P in points]
        del b
    return coin, out, src


def row(coin, P, r, scale, gross_form):
    reason, net, gross, ka, dup = r
    if reason is not None:
        return (coin, P, None, P, reason == 'BOOK_HOLE', reason, '')                       # M:r10_stale_exactly_book_hole M:r11_empty_no_flag
    v = half_up_int(gross, scale) if gross_form else ratio6(net, gross)                    # M:r4_gross_form M:r5_ratio_form
    return (coin, P, v, ka, False, None, 'DUPLICATE_ROW:%s' % coin if dup else '')        # M:r11_flag_duplicate


def _run(D, points, ro, store, packs, workers, expected, only=None):
    jobs = [(c, s, D, points, store, packs, expected) for c, s in (ro[2] if ro else []) if only is None or c == only]   # M:r13_coins_of_roster
    if workers > 1 and len(jobs) > 1:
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


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """every setting at the 1,440 minute ends of D (rule 12): ({name: [row]}, manifest text)"""
    d0 = BT.d0_us(D); points = [d0 + k * MIN for k in range(1440)]                        # M:r12_day_call
    ro = roster(D, forensics); got, files = _run(D, points, ro, store, packs, workers, expected)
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
    got, files = _run(D, [e_us], ro, store, packs, 1, expected, only=coin)                 # M:r12_fire_window_ends_at_e
    out = {}
    for c, o, f in got:
        out.update({name: rs[0] for name, rs in o.items()})
    return out, manifest(ro, files)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_D1_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
