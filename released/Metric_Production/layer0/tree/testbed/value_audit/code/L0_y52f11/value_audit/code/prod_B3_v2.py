#!/usr/bin/env python3
"""prod_B3_v2.py (P1A for the JUDGE, 5 Oct 2026; edition 2 = prod_B3_v1.py f32ca953b62aa6b1 reading the settings of edition 2, SETTINGS_B3_V2.tsv, where CUBE.tick_n is dropped by the owner's ruling 5 of 5 Oct 2026; no rule changed). PAPER F258. STEP 2 (build): THE PRODUCER OF B3 trade_count, written from its card
registers/CARD_B3_V3.md (15 rules) and its settings registers/SETTINGS_B3_V2.tsv (4 settings), nothing else. Per roster coin: the trades
of the 60 s ending at e (S01 at the fire second, S02 at the minute end), the aggregated trades of the 60 s (S03: blocks of consecutive rows
of one stamp, side and price), the dollars a minute over the 1,800 s (S04: the sum / 30, empty unless the coin was seen through the
window, the owner's B for A1's S07 applied by the JUDGE, O-B3-4). It reads the rows only through prod_reader_trades_v1.py (exact dollars
as integer units) and the alive and thin rule through prod_reader_liquidations_v6.py on the same trades files; it stamps through
prod_stamper_v2.py. Each coin's trades of D-1 and D are read once and put in stamp order; every window is cut by binary search, so a day's
1,440 points cost no re-reading. No clock, no randomness, no file written but the readers' packs: same inputs, same bytes.
  day(D)            every setting at each of the 1,440 minute ends of D, per coin, with S03.order_off and S04.seen_at_e_off beside
  at(e_us, coin)    the read at a moment e: S02, S03 and S04 give the last full minute, with the window ending at e beside
                    (<setting>.fire_second_off); S01 gives the window ending at e
Both return ({name: [row]} or {name: row}, the source manifest text); a row is (coin, as_of_us, value or None, known_at_us, stale,
empty_reason, flags); stamp_rows() gives the 8 stamps. Every rule is one line marked '# M:r<n>_<name>' (n = the card's rule number).
Packs: for the archive store, the readers' shared packs (packs/trades_v1, packs/reader_v6); for any other store, <store>/_packs."""
import csv, datetime, hashlib, os, sys
from decimal import Decimal, ROUND_HALF_UP
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_trades_v1 as TR
import prod_reader_liquidations_v6 as RD
import prod_stamper_v2 as ST
US, MIN = TR.US, TR.MIN
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_B3_V2.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
ORDER = ('NO_FILE', 'TRADES_HOLE', 'THIN_FEED', 'BAD_INPUT')                              # M:r5_reason_order
STALE_REASONS = {'TRADES_HOLE', 'THIN_FEED'}                                               # M:r15_stale_reasons
STALE_S = 60                                                                               # M:max_staleness_60s
PRODUCER = [os.path.abspath(__file__), TR.THIS, RD.THIS, os.path.abspath(ST.__file__), SETTINGS]
CHECKSUM = (TR.ChecksumError, RD.ChecksumError)
HIST_US = (max(int(s['window_s']) for s in SET) + 60) * US                                # the rows of D-1 a window of D can hold


def half_up(x):
    return int(x.quantize(Decimal(1), rounding=ROUND_HALF_UP))                               # M:r4_round_once_half_up


def monday(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:]))
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


def roster(D, forensics=PT.FOR):
    p = os.path.join(forensics, 'knowledge', 'roster', 'ROSTER_%s.csv' % monday(D))
    if not os.path.exists(p):
        return None                                                                           # M:r12_no_roster
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return p, ST.sha16(p), [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in rows]   # M:r12_roster_symbols


def packs_of(store, packs):
    if packs:
        return os.path.join(packs, 'trades_v1'), os.path.join(packs, 'reader_v6')
    if os.path.abspath(store) == os.path.abspath(TR.STORE):
        return os.path.join(PT.PACKS, 'trades_v1'), os.path.join(PT.PACKS, 'reader_v6')
    return os.path.join(store, '_packs', 'trades_v1'), os.path.join(store, '_packs', 'reader_v6')


def blank(s):
    W = int(s['window_s']) * US
    return dict(W=W, kind={'trades': 'count', 'aggregated trades': 'blocks', 'dollars': 'mean'}[s['unit']],
                fire=s['window_ends_at'] == 'fire second', span=W > MIN)                    # M:r6_span_over_60s


class Tape:
    """one coin's trade rows of D-1 and D, read once through the trades reader, in stamp order (file order within a stamp)"""

    def __init__(self, coin, sym, D, store=None, packs=None, expected=None):
        store = store or TR.STORE; tp, lp = packs_of(store, packs)
        self.tr = TR.TradesReader(coin, store=store, expected=expected, symbol=sym, packs=tp)   # M:r13_checksum
        self.lr = RD.LiqReader(coin, store=store, expected=expected, symbol=sym, packs=lp)
        self.coin, self.D, self.d0, self.Dp = coin, D, RD.day_start_us(D), RD.shift(D, -1)
        days = (self.Dp, D); pk = {d: self.tr.pack(d) for d in days}
        keep = {self.Dp: pk[self.Dp]['t'] > self.d0 - HIST_US, D: slice(None)}                # M:r11_D1_tail_only
        self.has = {d: bool(pk[d]['meta']['has']) for d in days}
        kk = {d: pk[d]['meta']['pp'] + pk[d]['meta']['qp'] for d in days}; kp = {d: pk[d]['meta']['pp'] for d in days}
        self.K = K = max(kk.values()); KP = max(kp.values())
        def cat(f, sc=None):
            for d in days:
                assert sc is None or len(pk[d][f]) == 0 or int(np.abs(pk[d][f]).max()) * 10 ** sc[d] < 2 ** 62   # exact int64
            return np.concatenate([pk[d][f][keep[d]] * (10 ** sc[d] if sc else 1) for d in days])
        t, arr = cat('t'), cat('arr')
        units = cat('units', {d: K - kk[d] for d in days}); px = cat('px', {d: KP - kp[d] for d in days})
        side, bad, dup = cat('side'), cat('bad'), cat('dup')
        o = np.lexsort((np.arange(len(t)), t))                                                # M:r3_stamp_then_file_order
        self.t, self.arr, self.side, self.bad, self.dup, self.units, px = t[o], arr[o], side[o], bad[o], dup[o], units[o], px[o]
        assert float(np.abs(self.units).astype(np.float64).sum()) < 2.0 ** 62                  # exact int64 sums
        self.tr._pk.clear()
        nb = np.ones(len(self.t), bool); nb[1:] = (self.t[1:] != self.t[:-1]) | (self.side[1:] != self.side[:-1])
        nbo = nb.copy(); nb[1:] |= px[1:] != px[:-1]                                           # M:r3_block_stamp_side_price
        self.block, self.oblock = np.cumsum(nb, dtype=np.int32), np.cumsum(nbo, dtype=np.int32); del nb, nbo, px
        self.cu = np.concatenate([[0], np.cumsum(self.units, dtype=np.int64)])
        self.lag = int((self.arr - self.t).max()) if len(self.t) else 0
        self.thD, self.thP = self.lr.thin(D)[0], self.lr.thin(self.Dp, 0)[0]               # M:r8_thin_carry_D_fresh_D1

    def thin_k(self, k):
        """(thin, state missing) of minute k of D (k < 0: of D-1)"""
        st = self.thD if k >= 0 else self.thP
        return (bool(st[k if k >= 0 else 1440 + k]) if st is not None else False), st is None   # M:r8_no_rate_base_off

    def thin_at(self, P):
        return self.thin_k((P - self.d0) // MIN - 1)                                          # M:r5_thin_last_minute_ended

    def reason(self, P, b, cut, span):
        W = b['W']
        if not self.has[self.D] or (P - W < self.d0 and not self.has[self.Dp]):
            return 'NO_FILE'                                                                  # M:r5_no_file M:r11_midnight_file
        if not (self.lr.alive_all(P - W, P) if span else self.lr.alive(P)):
            return 'TRADES_HOLE'                                                              # M:r5_trades_hole M:r6_alive_through
        ks = range((P - W - self.d0) // MIN - 1, (P - self.d0) // MIN) if span else [(P - self.d0) // MIN - 1]
        if any(self.thin_k(k)[0] for k in ks):
            return 'THIN_FEED'                                                                # M:r5_thin_feed M:r6_no_thin_minute
        if cut['bad']:
            return 'BAD_INPUT'                                                                # M:r5_bad_row
        return None

    def cut(self, P, W):
        """the window (P - W, P] by stamp, received by P: counts, blocks, units, bad, dup and known_at"""
        lo = np.searchsorted(self.t, P - W, 'right'); hi = np.searchsorted(self.t, P, 'right')   # M:r1_after_start_up_to_end
        z = max(lo, np.searchsorted(self.t, P - self.lag, 'right'))
        late = np.flatnonzero(self.arr[z:hi] > P) + z                                         # M:r1_received_by_e M:r9_late_rows
        ok = self.arr[lo:hi] <= P
        zb, zk = self.block[z:hi], self.arr[z:hi] <= P
        dead = lambda bl: len(np.unique(bl)) - len(np.unique(bl[zk]))
        nblk = 0 if hi <= lo else int(self.block[hi - 1] - self.block[lo] + 1) - dead(zb)
        nord = 0 if hi <= lo else int(self.oblock[hi - 1] - self.oblock[lo] + 1) - dead(self.oblock[z:hi])
        return dict(n=int(hi - lo - len(late)), blocks=nblk, order=nord,
                    units=int(self.cu[hi] - self.cu[lo]) - int(self.units[late].sum()),
                    bad=bool(self.bad[lo:hi][ok].any()), dup=bool(self.dup[lo:hi][ok].any()),
                    ka=int(self.arr[lo:hi][ok].max()) if ok.any() else None)

    def ev(self, P, b, span=None, order=False):
        """(reason or None, value, known_at or None, a repeated row, flags) of the setting b at P"""
        span = b['span'] if span is None else span
        c = self.cut(P, b['W']); reason = self.reason(P, b, c, span)
        fl = ['NO_RATE_BASE'] if self.thin_at(P)[1] else []                                   # M:r8_no_rate_base_flag
        if reason is not None:
            return reason, None, None, False, fl
        if b['kind'] == 'count':
            v = c['n']                                                                        # M:r2_count_rows
        elif b['kind'] == 'blocks':
            v = c['order'] if order else c['blocks']                                          # M:r3_count_blocks
        else:
            v = half_up(Decimal(c['units']) / (Decimal(10) ** self.K) / (b['W'] // MIN))      # M:r4_sum_over_30
        return None, v, c['ka'], c['dup'], fl                                                 # M:r2_duplicate


def coin_job(job):
    coin, sym, D, points, store, packs, expected = job
    c = Tape(coin, sym, D, store, packs, expected); out = {}
    for s in SET:
        b = blank(s); sid = s['setting']
        out[sid] = [c.ev(P, b) for P in points]                                               # M:r7_coin_value
        if b['kind'] == 'blocks':
            out[sid + '.order_off'] = [c.ev(P, b, order=True) for P in points]                # M:r3_order_variant
        if b['span']:
            out[sid + '.seen_at_e_off'] = [c.ev(P, b, span=False) for P in points]           # M:r6_A_variant
    return coin, out, dict(list(c.tr.sources.items()) + list(c.lr.sources.items()))


def coin_row(coin, P, r):
    reason, v, ka, dup, fl = r
    if reason is not None:
        return (coin, P, None, P, reason in STALE_REASONS, reason, '')                       # M:r7_empty_with_reason M:r14_empty_no_flags
    fl = ['%s:%s' % (x, coin) for x in fl] + (['DUPLICATE_ROW:%s' % coin] if dup else [])
    return (coin, P, v, ka if ka is not None else P, False, None, ','.join(sorted(fl)))    # M:r15_known_at


def _run(D, points, ro, store, packs, workers, expected, only=None):
    jobs = [(coin, sym, D, points, store, packs, expected) for coin, sym in (ro[2] if ro else []) if only is None or coin == only]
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
    """every setting at the 1,440 minute ends of D: ({name: [row]}, manifest text)"""
    d0 = RD.day_start_us(D); points = [d0 + k * MIN for k in range(1440)]                   # M:day_call_1440
    ro = roster(D, forensics); got, files = _run(D, points, ro, store, packs, workers, expected)
    out = {}
    for c, o, f in got:
        for name, rs in o.items():
            out.setdefault(name, []).extend(coin_row(c, P, r) for P, r in zip(points, rs))
    return out, manifest(ro, files)


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e for the coin named: ({name: row}, manifest text)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    d0 = RD.day_start_us(D); m_r = e_us - (e_us - d0) % MIN                                 # M:r10_last_full_minute
    ro = roster(D, forensics); got, files = _run(D, [m_r, e_us], ro, store, packs, workers, expected, only=coin)
    out = {}
    for c, o, f in got:
        for s in SET:
            sid = s['setting']
            if s['window_ends_at'] == 'fire second':
                out[sid] = coin_row(c, e_us, o[sid][1])                                       # M:r10_fire_second_window
            else:
                out[sid] = coin_row(c, m_r, o[sid][0]); out[sid + '.fire_second_off'] = coin_row(c, e_us, o[sid][1])   # M:r10_minute_end_record
            for x in ('.order_off', '.seen_at_e_off'):
                if sid + x in o:
                    out[sid + x] = coin_row(c, e_us if s['window_ends_at'] == 'fire second' else m_r, o[sid + x][1 if s['window_ends_at'] == 'fire second' else 0])
    if ro is None and coin:
        for s in SET:
            out[s['setting']] = (coin, e_us, None, e_us, False, 'NO_ROSTER', '')               # M:r12_coin_no_roster
    return out, manifest(ro, files)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_B3_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
