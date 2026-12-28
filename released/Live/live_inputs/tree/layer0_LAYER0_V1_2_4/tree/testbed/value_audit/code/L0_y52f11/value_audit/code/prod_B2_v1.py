#!/usr/bin/env python3
"""prod_B2_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF B2 vpin, written from its card registers/CARD_B2_V3.md
(15 rules) and its settings registers/SETTINGS_B2_V1.tsv (3 settings), nothing else. Per roster coin: VPIN of the last 1,000 trade rows
stamped at or before e and received by e, cut in order into 20 buckets of 50: sum |B - S| / sum (B + S) in exact dollars, rounded once to 4
decimals, half up (S01 at the fire second, S02 at the minute end), empty unless the coin was seen through the window's span (the owner's B
for A1's S07, applied by the JUDGE, O-B2-4); for the market, the share of the coins with a value whose exact VPIN is 0.60 or more (S03,
one_sided_flow), with the coverage. The rows only through prod_reader_trades_v1.py, alive and thin through prod_reader_liquidations_v6.py,
stamps through prod_stamper_v2.py; the rule lines of the window, the seen rule and the thin state are B3's (prod_B3_v1.py, T1 48 of 48,
T3 0 differences). Each coin's trades of D (and the last 3,000 rows of D-1) are read once, in stamp order. No clock, no randomness.
  day(D)            every setting at the 1,440 minute ends of D, with mean_off and seen_at_e_off beside S01 and S02, and S03.coverage
  at(e_us, coin)    S01 at e; S02 and S03 at the last full minute, the reads at e beside (fire_second_off); for the coin named and the market
A row is (coin or MARKET, as_of_us, value (a Decimal of at most 4 places, trailing zeros dropped) or None, known_at_us, stale, empty_reason,
flags); stamp_rows() gives the 8 stamps. Every rule is one line marked '# M:r<n>_<name>' (n = the card's rule number)."""
import csv, datetime, hashlib, os, sys
from decimal import Decimal
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_trades_v1 as TR
import prod_reader_liquidations_v6 as RD
import prod_stamper_v2 as ST
US, MIN = TR.US, TR.MIN
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_B2_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
N, NB = 1000, 20                                                                           # M:r1_last_1000 M:r2_20_buckets
FLOOR = Fraction(3, 5)                                                                     # M:r9_floor_060
D1_ROWS = 3000                                                                             # the rows of D-1 a window of D can need
STALE_REASONS = {'TRADES_HOLE', 'THIN_FEED'}                                               # M:r15_stale
STALE_S = 60
PRODUCER = [os.path.abspath(__file__), TR.THIS, RD.THIS, os.path.abspath(ST.__file__), SETTINGS]
CHECKSUM = (TR.ChecksumError, RD.ChecksumError)


def fmt4(q):
    n = (q * 10000 + Fraction(1, 2)).__floor__()                                          # M:r3_round_once_half_up_4
    return Decimal(('%d.%04d' % (n // 10000, n % 10000)).rstrip('0').rstrip('.'))


def monday(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:]))
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


def roster(D, forensics=PT.FOR):
    p = os.path.join(forensics, 'knowledge', 'roster', 'ROSTER_%s.csv' % monday(D))
    if not os.path.exists(p):
        return None                                                                           # M:r13_no_roster
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return p, ST.sha16(p), [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in rows]   # M:r13_roster_symbols


def packs_of(store, packs):
    if packs:
        return os.path.join(packs, 'trades_v1'), os.path.join(packs, 'reader_v6')
    if os.path.abspath(store) == os.path.abspath(TR.STORE):
        return os.path.join(PT.PACKS, 'trades_v1'), os.path.join(PT.PACKS, 'reader_v6')
    return os.path.join(store, '_packs', 'trades_v1'), os.path.join(store, '_packs', 'reader_v6')


class Tape:
    """one coin's trade rows of D and the last 3,000 of D-1, read once, in stamp order (file order within a stamp)"""

    def __init__(self, coin, sym, D, store=None, packs=None, expected=None):
        store = store or TR.STORE; tp, lp = packs_of(store, packs)
        self.tr = TR.TradesReader(coin, store=store, expected=expected, symbol=sym, packs=tp)   # M:r14_checksum
        self.lr = RD.LiqReader(coin, store=store, expected=expected, symbol=sym, packs=lp)
        self.coin, self.D, self.d0, self.Dp = coin, D, RD.day_start_us(D), RD.shift(D, -1)
        days = (self.Dp, D); pk = {d: self.tr.pack(d) for d in days}
        self.has = {d: bool(pk[d]['meta']['has']) for d in days}
        t1 = pk[self.Dp]['t']; keep1 = np.ones(len(t1), bool)
        if len(t1) > D1_ROWS:
            keep1 = t1 >= np.partition(t1, len(t1) - D1_ROWS)[len(t1) - D1_ROWS]            # M:r1_D1_last_rows
        keep = {self.Dp: keep1, D: slice(None)}
        kk = {d: pk[d]['meta']['pp'] + pk[d]['meta']['qp'] for d in days}; self.K = K = max(kk.values())

        def cat(f, sc=None):
            for d in days:
                assert sc is None or len(pk[d][f]) == 0 or int(np.abs(pk[d][f]).max()) * 10 ** sc[d] < 2 ** 62   # exact int64
            return np.concatenate([pk[d][f][keep[d]] * (10 ** sc[d] if sc else 1) for d in days])
        t, arr, units = cat('t'), cat('arr'), cat('units', {d: K - kk[d] for d in days})
        side, bad, dup = cat('side'), cat('bad'), cat('dup')
        isD = np.concatenate([np.zeros(int(np.count_nonzero(keep1)), bool), np.ones(len(pk[D]['t']), bool)])
        o = np.lexsort((np.arange(len(t)), t))                                                # M:r1_stamp_then_file_order
        self.t, self.arr, self.units, self.side, self.bad, self.dup, self.isD = t[o], arr[o], units[o], side[o], bad[o], dup[o], isD[o]
        self.cD = np.concatenate([[0], np.cumsum(self.isD, dtype=np.int64)])
        self.lag = int((self.arr - self.t).max()) if len(self.t) else 0
        self.tr._pk.clear()
        self.thD, self.thP = self.lr.thin(D)[0], self.lr.thin(self.Dp, 0)[0]               # M:r11_thin_carry

    def thin_k(self, k):
        st = self.thD if k >= 0 else self.thP
        return (bool(st[k if k >= 0 else 1440 + k]) if st is not None else False), st is None   # M:r11_no_rate_base_off

    def window(self, P):
        """(the indexes of the last 1,000 rows stamped at or before P and received by P, the rows of D among the received, all received)"""
        hi = np.searchsorted(self.t, P, 'right'); z = min(hi, np.searchsorted(self.t, P - self.lag, 'right'))
        zone = np.arange(z, hi)[self.arr[z:hi] <= P]                                          # M:r1_received_by_e
        nD = int(self.cD[z]) + int(self.isD[zone].sum()); tot = z + len(zone)
        need = N - len(zone)
        w = zone[-N:] if need <= 0 else np.concatenate([np.arange(max(0, z - need), z), zone])
        return w, nD, tot

    def ev(self, P, span=True):
        """(reason or None, value Decimal, exact VPIN, mean Decimal, known_at, a repeated row, flags) at P"""
        w, nD, tot = self.window(P)
        reach = nD < N or (len(w) and not self.isD[w[0]])                                    # M:r5_reach_D1
        fl = ['NO_RATE_BASE'] if self.thin_k((P - self.d0) // MIN - 1)[1] else []             # M:r11_no_rate_base_flag
        reason = None
        if not self.has[self.D] or (reach and not self.has[self.Dp]):
            reason = 'NO_FILE'                                                                # M:r5_no_file
        elif tot < N:
            reason = 'SHORT_HISTORY'                                                          # M:r6_short_history
        else:
            t1 = int(self.t[w[0]])
            if not (self.lr.alive_all(t1, P) if span else self.lr.alive(P)):
                reason = 'TRADES_HOLE'                                                        # M:r5_trades_hole M:r7_alive_through_span
            elif any(self.thin_k(k)[0] for k in (range((t1 - self.d0) // MIN - 1, (P - self.d0) // MIN) if span else [(P - self.d0) // MIN - 1])):
                reason = 'THIN_FEED'                                                          # M:r5_thin_feed M:r7_no_thin_minute
            elif self.bad[w].any():
                reason = 'BAD_INPUT'                                                          # M:r5_bad_row
        if reason is not None:
            return reason, None, None, None, None, False, fl
        u = self.units[w].reshape(NB, N // NB); s = self.side[w].reshape(NB, N // NB)
        B = (u * (s == 1)).sum(1); S = (u * (s == -1)).sum(1)                                 # M:r2_bucket_dollars
        num = int(np.abs(B - S).sum()); den = int((B + S).sum())
        q = Fraction(num, den)                                                                # M:r3_sum_imbalance_over_sum
        mean = sum((Fraction(abs(int(b) - int(c)), int(b) + int(c)) for b, c in zip(B, S)), Fraction(0)) / NB   # M:r3_mean_variant
        return None, fmt4(q), q, fmt4(mean), int(self.arr[w].max()), bool(self.dup[w].any()), fl   # M:r4_duplicate M:r15_known_at


def coin_job(job):
    coin, sym, D, points, store, packs, expected = job
    c = Tape(coin, sym, D, store, packs, expected)
    return coin, dict(B=[c.ev(P) for P in points], A=[c.ev(P, span=False) for P in points]), dict(list(c.tr.sources.items()) + list(c.lr.sources.items()))


def coin_row(coin, P, r, mean=False):
    reason, v, q, mv, ka, dup, fl = r
    if reason is not None:
        return (coin, P, None, P, reason in STALE_REASONS, reason, '')                       # M:r8_empty_with_reason M:r10_empty_no_flags
    fl = ['%s:%s' % (x, coin) for x in fl] + (['DUPLICATE_ROW:%s' % coin] if dup else [])
    return (coin, P, mv if mean else v, ka, False, None, ','.join(sorted(fl)))              # M:r8_coin_value


def market_rows(P, res):
    """res = [(coin, result)]: the share at P (rule 9) and the coverage"""
    vis = [(c, r) for c, r in res if r[0] is None]; left = {c: r[0] for c, r in res if r[0] is not None}
    if not vis:
        rs = set(left.values()); common = rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'   # M:r9_common_reason
        return ('MARKET', P, None, P, bool(left) and all(v in STALE_REASONS for v in left.values()), common, ''), ('MARKET', P, 0, P, False, None, '')
    k = sum(1 for c, r in vis if r[2] >= FLOOR)                                               # M:r9_exact_vpin_at_floor
    fl = ['%s:%s' % (x, c) for c, r in vis for x in r[6]] + ['DUPLICATE_ROW:%s' % c for c, r in vis if r[5]] + \
         ['BAD_INPUT:%s' % c for c, v in left.items() if v == 'BAD_INPUT']                  # M:r10_flags_counted_only
    return ('MARKET', P, fmt4(Fraction(k, len(vis))), max(r[4] for c, r in vis), False, None, ','.join(sorted(fl))), \
        ('MARKET', P, len(vis), P, False, None, '')                                         # M:r9_share M:r9_coverage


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
    return ''.join(l + '\n' for l in sorted(set(lines)))


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """every setting at the 1,440 minute ends of D: ({name: [row]}, manifest text)"""
    d0 = RD.day_start_us(D); points = [d0 + k * MIN for k in range(1440)]
    ro = roster(D, forensics); got, files = _run(D, points, ro, store, packs, workers, expected); out = {}
    for c, o, f in got:
        for sid in ('S01', 'S02'):
            out.setdefault(sid, []).extend(coin_row(c, P, r) for P, r in zip(points, o['B']))
            out.setdefault(sid + '.mean_off', []).extend(coin_row(c, P, r, mean=True) for P, r in zip(points, o['B']))
            out.setdefault(sid + '.seen_at_e_off', []).extend(coin_row(c, P, r) for P, r in zip(points, o['A']))
    for k, P in enumerate(points):
        if ro is None:
            e = ('MARKET', P, None, P, False, 'NO_ROSTER', ''); v, cov = e, e                  # M:r13_market_no_roster
        else:
            v, cov = market_rows(P, [(c, o['B'][k]) for c, o, f in got])
        out.setdefault('S03', []).append(v); out.setdefault('S03.coverage', []).append(cov)
    return out, manifest(ro, files)


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e for the coin named and the market: ({name: row}, manifest text)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    d0 = RD.day_start_us(D); m_r = e_us - (e_us - d0) % MIN                                 # M:r12_last_full_minute
    ro = roster(D, forensics); got, files = _run(D, [m_r, e_us], ro, store, packs, workers, expected); out = {}
    for c, o, f in got:
        if c != coin:
            continue
        out['S01'] = coin_row(c, e_us, o['B'][1]); out['S01.mean_off'] = coin_row(c, e_us, o['B'][1], mean=True)   # M:r12_fire_second_window
        out['S01.seen_at_e_off'] = coin_row(c, e_us, o['A'][1])
        out['S02'] = coin_row(c, m_r, o['B'][0]); out['S02.fire_second_off'] = coin_row(c, e_us, o['B'][1])        # M:r12_minute_end_record
        out['S02.mean_off'] = coin_row(c, m_r, o['B'][0], mean=True); out['S02.seen_at_e_off'] = coin_row(c, m_r, o['A'][0])
    if ro is None:
        for sid in ('S01', 'S02', 'S03'):
            out[sid] = (coin if sid != 'S03' else 'MARKET', e_us, None, e_us, False, 'NO_ROSTER', '')
        return out, manifest(ro, files)
    v, cov = market_rows(m_r, [(c, o['B'][0]) for c, o, f in got]); vf = market_rows(e_us, [(c, o['B'][1]) for c, o, f in got])[0]
    out.update({'S03': v, 'S03.coverage': cov, 'S03.fire_second_off': vf})
    return out, manifest(ro, files)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_B2_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
