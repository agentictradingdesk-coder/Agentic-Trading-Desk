#!/usr/bin/env python3
"""prod_C13_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C13 minute_price, written from its card
registers/CARD_C13_V1.md (18 rules, OPEN O1 to O3 as applied) and its settings registers/SETTINGS_C13_V1.tsv (5 settings), nothing else.
Per roster coin, at a moment e: S01 the close (the price of the last trade of the 60 s ending at e, received by e), S02 the high, S03 the
low, S04 no trade (1 when the coin is seen and that window holds no trade: the price carried from the last trade), S05 the mid of the
top of book in force at e (book_ticker, the JUDGE's ruling; quotes beside, switched off). It reads only through the proven readers:
prod_reader_trades_v1.py (the trade rows), prod_reader_liquidations_v7.py (alive and thin on the same trades files, A1's proven rule),
prod_reader_book_ticker_v2.py and prod_reader_quotes_v2.py (the book rows), and stamps through prod_stamper_v2.py. Prices exact
(Decimal from the readers' integers), never rounded. No clock, no randomness, no file written: same inputs, same rows.
  day(D)          every setting at each of the 1,440 minute ends of D, per roster coin, with S05.quotes_off beside, switched off
  at(e_us, coin)  the read at a moment e: every setting at the last full minute, with the window ending at e beside, switched off
                  ('<setting>.fire_second_off'; for S05 the row in force at e), and S05.quotes_off at the last full minute
Both return ({name: [row]} or {name: row}, the source manifest); a row is (coin, as_of_us, value or None, known_at_us, stale,
empty_reason, flags): value a Decimal price (S01, S02, S03, S05), 0 or 1 (S04). stamp_rows() gives the 8 stamps. Every rule is one line
marked '# M:r<n>_<name>' (n = the card's rule number). C8 to C11 take these rows as arguments (STEP2_BUILD_SKILL_V2)."""
import csv, datetime, hashlib, os, sys
from decimal import Decimal
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_trades_v1 as RT
import prod_reader_liquidations_v7 as RL
import prod_reader_book_ticker_v2 as RB
import prod_reader_quotes_v2 as RQ
import prod_stamper_v2 as ST
US = 1_000_000; MIN = 60 * US
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_C13_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
TRADE_SETS = ('S01', 'S02', 'S03', 'S04')
ORDER = ('NO_FILE', 'TRADES_HOLE', 'THIN_FEED', 'BAD_INPUT')                         # M:r6_reason_order
STALE_REASONS = {'TRADES_HOLE', 'THIN_FEED', 'BOOK_HOLE'}                             # M:stale_reasons
STALE_S = {'S01': 60, 'S02': 60, 'S03': 60, 'S04': 60, 'S05': 30}                     # M:max_staleness
BOOK_MAX_US = 30 * US                                                                 # M:r11_book_hole_30s
W_US = 60 * US                                                                        # M:r1_window_60s
REFUSED = (RT.ChecksumError, RL.ChecksumError, RB.ChecksumError, RQ.ChecksumError)    # M:r17_checksum
PRODUCER = [os.path.abspath(__file__), RT.THIS, RL.THIS, RB.THIS, RQ.THIS, os.path.abspath(ST.__file__), SETTINGS]
BIG = np.iinfo(np.int64).max


def day_start_us(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def monday(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:]))
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


def roster(D, forensics=PT.FOR):
    p = os.path.join(forensics, 'knowledge', 'roster', 'ROSTER_%s.csv' % monday(D))
    if not os.path.exists(p):
        return None                                                                   # M:r15_no_roster
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return p, ST.sha16(p), [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in rows]   # M:r15_roster_symbols


def price(units, pp):
    """an exact price from the reader's integer over 10^pp, never rounded"""
    return Decimal(int(units)) / Decimal(10 ** pp)                                    # M:r2_exact_price


def sub(packs, name):
    return os.path.join(packs, name) if packs else None


class Coin:
    """one coin: its trade rows of D - 1 and D in one order (the stamp, then D - 1's file before D's, then the line: rule 3), the
    alive and thin rules of the liquidation reader on the same trades files, and its two book files"""

    def __init__(self, coin, sym, D, store=None, packs=None, expected=None):
        self.coin, self.sym, self.D, self.Dp, self.d0 = coin, sym, D, shift(D, -1), day_start_us(D)
        self.store, self.packs, self.expected = store, packs, expected
        self.rt = RT.TradesReader(coin, store=store or RT.STORE, expected=expected, symbol=sym, packs=sub(packs, 'trades_v1'))
        self.rl = RL.LiqReader(coin, store=store or RL.STORE, expected=expected, symbol=sym, packs=sub(packs, 'reader_v7'))
        pk = {d: self.rt.pack(d) for d in (self.Dp, D)}
        self.has = {d: bool(pk[d]['meta']['has']) for d in pk}
        self.pp = max(pk[d]['meta']['pp'] for d in pk)
        cat = lambda f: np.concatenate([pk[self.Dp][f], pk[D][f]])
        T, A, BAD, DUP, LINE = cat('t'), cat('arr'), cat('bad'), cat('dup'), cat('line')
        PX = np.concatenate([pk[d]['px'].astype(np.int64) * (10 ** (self.pp - pk[d]['meta']['pp'])) for d in (self.Dp, D)])
        RANK = np.concatenate([np.zeros(len(pk[self.Dp]['t']), np.int8), np.ones(len(pk[D]['t']), np.int8)])
        keep = (T >= 0) & (A >= 0)                                                    # M:g4_no_stamp_no_window
        o = np.lexsort((LINE[keep], RANK[keep], T[keep]))                            # M:r3_order_stamp_file_line
        self.T, self.A, self.BAD, self.DUP, self.PX = T[keep][o], A[keep][o], BAD[keep][o], DUP[keep][o], PX[keep][o]
        self.thD, self.thP = self.rl.thin(D)[0], self.rl.thin(self.Dp, 0)[0]

    def thin_at(self, P):
        """(thin state of the last full minute before P, its state is missing): A1's rule line"""
        k = (P - (P - self.d0) % MIN - self.d0) // MIN - 1
        st = self.thD if k >= 0 else self.thP
        return (bool(st[k if k >= 0 else 1440 + k]) if st is not None else False), st is None   # M:r6_thin_last_full_minute

    def trades_at(self, P):
        """(reason or None, close, high, low, no trade, known_at, flags) of the trades settings at P (rules 1 to 8)"""
        lo = int(np.searchsorted(self.T, P - W_US, 'right')); hi = int(np.searchsorted(self.T, P, 'right'))   # M:r1_after_start_up_to_end
        idx = np.arange(lo, hi)[self.A[lo:hi] <= P]                                  # M:r1_received_by_e
        gidx = idx[~self.BAD[idx]]
        alive = self.rl.alive(P)
        car = None
        if alive and len(gidx) == 0:
            j = lo - 1
            while j >= 0 and (self.A[j] > P or self.BAD[j]):
                j -= 1
            car = j if j >= 0 else None                                               # M:r5_carried_last_good_row
        thin, nobase = self.thin_at(P)
        cond = {'NO_FILE': not self.has[self.D] or (P - W_US < self.d0 and not self.has[self.Dp]),   # M:r6_no_file
                'TRADES_HOLE': not alive or (len(gidx) == 0 and car is None),       # M:r6_trades_hole M:g1_no_good_row
                'THIN_FEED': thin,                                                    # M:r6_thin_feed
                'BAD_INPUT': bool(self.BAD[idx].any())}                               # M:r6_bad_input
        reason = next((r for r in ORDER if cond[r]), None)
        if reason is not None:
            return reason, None, None, None, None, P, []                             # M:r7_empty_no_flags
        fl = ['NO_RATE_BASE'] if nobase else []                                       # M:r7_no_rate_base
        if len(gidx):
            if self.DUP[gidx].any():
                fl.append('DUPLICATE_ROW')                                            # M:r7_duplicate
            px = self.PX[gidx]
            return None, price(self.PX[gidx[-1]], self.pp), price(px.max(), self.pp), price(px.min(), self.pp), 0, int(self.A[gidx].max()), fl   # M:r3_close M:r4_high_low M:r8_known_at
        c = price(self.PX[car], self.pp)
        return None, c, c, c, 1, int(self.A[car]), fl                               # M:r5_no_trade_1_price_carried

    def stand(self, pk, points):
        """per point: the file index of the last good row standing (stamped and received by it), and of the last bad row with both
        stamps standing; -1 for none (the in_force rule of prod_reader_book_snapshot_25_v1.py, on good rows)"""
        t, a, bad = pk['t'], pk['arr'], pk['bad']; whole = (t >= 0) & (a >= 0); key = np.maximum(t, a); res = []
        for sel in (whole & ~bad, whole & bad):
            if not sel.any():
                res.append(np.full(len(points), -1, np.int64)); continue
            k = np.where(sel, key, BIG); order = np.argsort(k, kind='stable'); ks = k[order]
            pm = np.maximum.accumulate(np.where(ks < BIG, order, -1))
            j = np.searchsorted(ks, np.asarray(points, np.int64), 'right') - 1      # M:r9_stamped_and_received_by_e
            res.append(np.where(j >= 0, pm[np.maximum(j, 0)], -1))                  # M:r9_last_good_row_in_file_order
            del k, order, ks, pm
        return res

    def book_at(self, R, name, points):
        """per point (reason or None, mid, known_at, skipped a bad row) of the top in force (rules 9 to 13) in the reader R's files"""
        rd = R(self.coin, store=self.store or PT.STORE, expected=self.expected, symbol=self.sym, packs=sub(self.packs, name))
        pD = rd.pack(self.D); out = [None] * len(points)
        if pD['meta']['status'] == 'NO_FILE':
            rd.forget(self.D)
            return [('NO_FILE', None, P, False) for P in points], rd.sources            # M:r11_no_file_D
        gD, bD = self.stand(pD, points); pP = gP = bP = None
        if (gD < 0).any():
            pP = rd.pack(self.Dp)                                                      # M:r9_D_minus_1_when_no_row_of_D_stands
            if pP['meta']['status'] != 'NO_FILE':
                gP, bP = self.stand(pP, points)
        for k, P in enumerate(points):
            if gD[k] >= 0:
                pk, i, skipped = pD, int(gD[k]), bool(bD[k] > gD[k])                 # M:r12_bad_row_after_in_force
            elif pP is None or pP['meta']['status'] == 'NO_FILE':
                out[k] = ('NO_FILE', None, P, False); continue                        # M:r11_no_file_D_minus_1
            elif gP[k] >= 0:
                pk, i, skipped = pP, int(gP[k]), bool(bP[k] > gP[k] or bD[k] >= 0)   # M:g3_D_bad_rows_after_D_minus_1
            else:
                out[k] = ('BOOK_HOLE', None, P, False); continue                      # M:r11_no_row_stands
            if P - int(pk['t'][i]) > BOOK_MAX_US:
                out[k] = ('BOOK_HOLE', None, P, False); continue                      # M:r11_stamped_over_30s_before
            mid = Decimal(int(pk['bid_px'][i]) + int(pk['ask_px'][i])) / Decimal(2 * 10 ** pk['meta']['pp'])   # M:r10_mid_exact
            out[k] = (None, mid, int(pk['arr'][i]), skipped)                         # M:r13_known_at_arrival
        rd.forget(self.D); rd.forget(self.Dp)
        return out, rd.sources


def coin_job(job):
    coin, sym, D, points, store, packs, expected = job
    c = Coin(coin, sym, D, store, packs, expected)
    tr = [c.trades_at(P) for P in points]
    bt, sb = c.book_at(RB.BookTickerReader, 'book_ticker_v2', points)
    qu, sq = c.book_at(RQ.QuotesReader, 'quotes_v2', points)                          # M:r14_quotes_beside
    src = {}
    for s in (c.rt.sources, c.rl.sources, sb, sq):
        src.update(s)
    return coin, dict(tr=tr, bt=bt, qu=qu), src


def trade_row(coin, P, r, sid):
    reason, close, high, low, nt, ka, fl = r
    if reason is not None:
        return (coin, P, None, P, reason in STALE_REASONS, reason, '')
    v = {'S01': close, 'S02': high, 'S03': low, 'S04': nt}[sid]
    return (coin, P, v, ka, False, None, ','.join(sorted('%s:%s' % (x, coin) for x in fl)))


def book_row(coin, P, r):
    reason, mid, ka, skipped = r
    if reason is not None:
        return (coin, P, None, P, reason in STALE_REASONS, reason, '')
    return (coin, P, mid, ka, False, None, 'SKIPPED_BAD_ROW:%s' % coin if skipped else '')


def _run(D, points, ro, store, packs, workers, expected):
    jobs = [(coin, sym, D, points, store, packs, expected) for coin, sym in (ro[2] if ro else [])]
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
    text = ''.join(l + '\n' for l in sorted(set(lines)))
    return text, hashlib.sha256(text.encode()).hexdigest()[:16]


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """every setting at the 1,440 minute ends of D (rule 18): ({name: [row]}, manifest text)"""
    d0 = day_start_us(D); points = [d0 + k * MIN for k in range(1440)]               # M:r18_day_call
    ro = roster(D, forensics); got, files = _run(D, points, ro, store, packs, workers, expected)
    out = {n: [] for n in TRADE_SETS + ('S05', 'S05.quotes_off')}
    for c, o, f in got:
        for sid in TRADE_SETS:
            out[sid].extend(trade_row(c, P, r, sid) for P, r in zip(points, o['tr']))
        out['S05'].extend(book_row(c, P, r) for P, r in zip(points, o['bt']))
        out['S05.quotes_off'].extend(book_row(c, P, r) for P, r in zip(points, o['qu']))
    return out, manifest(ro, files)[0]


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e for the coin named (rule 16): ({name: row}, manifest text)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    d0 = day_start_us(D); m_r = e_us - (e_us - d0) % MIN                             # M:r16_last_full_minute
    ro = roster(D, forensics)
    if ro is None:
        e = (coin, e_us, None, e_us, False, 'NO_ROSTER', '')                         # M:r15_coin_no_roster
        return {n: e for n in TRADE_SETS + ('S05', 'S05.quotes_off')}, manifest(ro, {})[0]
    ro = (ro[0], ro[1], [x for x in ro[2] if x[0] == coin])
    got, files = _run(D, [m_r, e_us], ro, store, packs, 1, expected); out = {}
    for c, o, f in got:
        for sid in TRADE_SETS:
            out[sid] = trade_row(c, m_r, o['tr'][0], sid); out[sid + '.fire_second_off'] = trade_row(c, e_us, o['tr'][1], sid)   # M:r16_fire_second_beside
        out['S05'] = book_row(c, m_r, o['bt'][0]); out['S05.fire_second_off'] = book_row(c, e_us, o['bt'][1])
        out['S05.quotes_off'] = book_row(c, m_r, o['qu'][0])
    return out, manifest(ro, files)[0]


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_C13_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    mx = STALE_S[name.split('.')[0]]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, mx, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
