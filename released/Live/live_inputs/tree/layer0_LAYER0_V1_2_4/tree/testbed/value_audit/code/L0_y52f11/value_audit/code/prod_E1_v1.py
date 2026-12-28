#!/usr/bin/env python3
"""prod_E1_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF E1 funding, written from its card
registers/CARD_E1_V1.md (18 rules) and its settings registers/SETTINGS_E1_V1.tsv (8 settings), nothing else: on Binance per coin the rate
in force put on 8 h (S01), the side that pays (S02), the next settle (S03) and the coin's interval (S04); on Hyperliquid for the market the
OI-weighted lower median of the rates above 0.0000125 (S05), the median rate (S06), the robust z of S05 against its 504 clock hours (S07) and
the signed run of clock hours with that z at 2 or more in size (S08). It reads only through prod_reader_derivative_ticker_v2.py and
prod_reader_hl_derivative_ticker_v1.py (the value at a moment is the reader's at(): the last good row received by then, back into the day
before's file) and stamps through prod_stamper_v2.py. No clock, no randomness, no file written: the same inputs give the same rows.
  day(D)            every setting at each of the 1,440 minute ends of D, per coin (S01 to S04) and for the market (S05 to S08), with the
                    variants beside, switched off: S01.any_age_off, S01.own_interval_off, S05.coverage, S06.coverage, S07.partial_base_off
  at(e_us, coin)    the read at a moment e for the coin named and the market: a minute-end setting gives the last full minute end, with
                    the value at e beside (<setting>.fire_second_off); a fire-second setting (S01, S02, S07) gives the value at e
Both return ({name: [row]} or {name: row}, the source manifest text); a row is (coin or MARKET, as_of_us, value or None, known_at_us,
stale, empty_reason, flags); stamp_rows() gives the 8 stamps. Values: S01, S04 to S07 Decimal, S02 a word, S03 and S08 int. Every rule is
one line marked '# M:r<n>_<name>' (the card's rule numbers). day(D, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1,
expected=None): store and hl_store are the Binance and Hyperliquid folders (each reader's own when None), packs a root under which each
reader keeps its own folder. S07 and S08 read the Hyperliquid files of D-22 to D (rules 13, 14, 16)."""
import csv, datetime, hashlib, os, sys
from decimal import Decimal
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_derivative_ticker_v2 as RB
import prod_reader_hl_derivative_ticker_v1 as RH
import prod_stamper_v2 as ST
US, MIN, DAYUS = RB.US, RB.MIN, RB.DAY; HOUR = 3600 * US
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_E1_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
LEVEL_US = {'B': int(round(RB.SILENCE_S * US)), 'H': int(round(RH.SILENCE_S * US))}      # M:r5_one_silence_level_per_stream
STALE_S = {'B': RB.SILENCE_S, 'H': RH.SILENCE_S}                                         # M:max_staleness_the_stream_level
ORDER = ('NO_FILE', 'BAD_INPUT', 'NO_VALUE', 'STALE_VALUE')                              # M:r6_reason_order
DEFAULT = Fraction(125, 10 ** 7)                                                         # M:r11_default_0.0000125
ROBUST = Fraction('1.4826')                                                              # M:r13_robust_scale_1.4826
BASE_H, RUN_H, EXTREME = 504, 24, 2                                                      # M:r13_504_hours M:r14_24_hours_2
HIST_DAYS = 22                                                                           # M:r16_files_D_22_to_D
PRODUCER = [os.path.abspath(__file__), RB.THIS, RH.THIS, os.path.abspath(ST.__file__), SETTINGS]
CHECKSUM = (RB.ChecksumError, RH.ChecksumError)
FIRE_SET = {s['setting'] for s in SET if s['window_ends_at'] == 'fire second'}


def monday(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:]))
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


def roster(D, forensics=PT.FOR):
    p = os.path.join(forensics, 'knowledge', 'roster', 'ROSTER_%s.csv' % monday(D))
    if not os.path.exists(p):
        return None                                                                       # M:r17_no_roster
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return p, ST.sha16(p), [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in rows]   # M:r17_roster_of_the_week


def day_of_us(t):
    return datetime.datetime.fromtimestamp(t // US, datetime.timezone.utc).strftime('%Y%m%d')


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def rnd(q, nd):
    """an exact Fraction rounded once, half away from zero, to nd decimals"""
    k = int(abs(q) * 10 ** nd + Fraction(1, 2))
    return Decimal(k if q >= 0 else -k).scaleb(-nd)


def dec(q):
    """an exact finite decimal Fraction as a Decimal, trailing zeros dropped"""
    for k in range(40):
        if (q * 10 ** k).denominator == 1:
            return Decimal(int(q * 10 ** k)).scaleb(-k).normalize()
    raise ValueError('not a finite decimal: %r' % q)


def median(xs):
    s = sorted(xs); n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2                          # M:r12_median_mean_of_the_two_middle


class Venue:
    """one coin's ticker on one venue: read(f, taus) gives, for each moment, the raw read of rules 1 to 4 of field f (rule 5 apart)"""

    def __init__(self, rd, v):
        self.rd, self.v, self.level = rd, v, LEVEL_US[v]; self._ix, self._bad = {}, {}

    def lookup(self, d, f):
        """the rows of day d carrying f, in arrival order (the reader's), their arrivals, values and the start of each run of equal values"""
        if (d, f) not in self._ix:
            pk = self.rd.pack(d); ix = np.where(pk['has_' + f])[0]; a = pk['arr'][ix]; o = np.argsort(a, kind='stable')
            ix, a = ix[o], a[o]; vals = pk[f][ix]; n = len(vals)
            chg = np.r_[True, vals[1:] != vals[:-1]] if n else np.zeros(0, bool)
            rs = np.maximum.accumulate(np.where(chg, np.arange(n), 0)) if n else np.zeros(0, np.int64)
            self._ix[(d, f)] = (ix, a, vals, rs)
        return self._ix[(d, f)]

    def bads(self, d):
        """(file indices, arrivals) of day d's bad rows; a bad row with no arrival is received with the row before it"""
        if d not in self._bad:
            pk = self.rd.pack(d); b = np.where(pk['bad'])[0]; arr = pk['arr']
            if len(b):
                run = np.maximum.accumulate(np.where(arr > 0, arr, -1)); prev = np.r_[-1, run[:-1]]
                eff = np.where(arr > 0, arr, prev)                                        # M:r3_no_arrival_with_the_row_before
                self._bad[d] = (b, eff[b])
            else:
                self._bad[d] = (b, b)
        return self._bad[d]

    def read(self, f, taus):
        """[dict(reason, q (Fraction; int us for fts), a, dup, fd, pos)] at each tau, without the stale rule"""
        taus = np.asarray(taus, dtype=np.int64); out = [None] * len(taus); days = [day_of_us(int(t)) for t in taus]
        for d in sorted(set(days)):
            sel = [i for i in range(len(taus)) if days[i] == d]
            x = self.rd.at(d, f, taus[sel])                                               # M:r1_last_row_received_by_tau
            dp = RB.day_before(d)
            for k, i in enumerate(sel):
                tau = int(taus[i]); found = bool(x['found'][k]); fd = str(x['day'][k]) if found else ''
                touched = [d] if fd == d else [d, dp]                                     # M:r2_files_touched
                sts = [self.rd.status(dd) for dd in touched]
                r = dict(reason=None, q=None, a=None, dup=False, fd=fd, pos=None)
                if 'NO_FILE' in sts:
                    r['reason'] = 'NO_FILE'                                               # M:r2_no_file
                elif 'BROKEN' in sts:
                    r['reason'] = 'BAD_INPUT'                                             # M:r2_broken_file_bad_input
                else:
                    row = None
                    if found:
                        ix, a, vals, rs = self.lookup(fd, f); j = int(np.searchsorted(a, tau, 'right')) - 1; row = int(ix[j]); r['pos'] = j
                        if int(a[j]) != int(x['arr'][k]):
                            raise RuntimeError('the reader and the lookup disagree at %d' % tau)
                    for dd in touched:
                        bi, be = self.bads(dd)
                        after = (bi > row) if (row is not None and dd == fd) else np.ones(len(bi), bool)
                        if len(bi) and bool(np.any(after & (be <= tau))):
                            r['reason'] = 'BAD_INPUT'                                     # M:r3_bad_row_after_the_value_row
                            break
                    if r['reason'] is None and not found:
                        r['reason'] = 'NO_VALUE'                                          # M:r4_no_value
                    elif r['reason'] is None:
                        v = int(x['value'][k])
                        r.update(q=v if f == 'fts' else Fraction(v, 10 ** int(x['scale'])), a=int(x['arr'][k]),
                                 dup=bool(self.rd.pack(fd)['dup'][row]))
                out[i] = r
        return out

    def stale(self, r, tau):
        """rule 5 on a raw read: STALE_VALUE when the row is older than the stream's level (exactly the level is not over it)"""
        if r['reason'] is None and tau - r['a'] > self.level:
            return dict(r, reason='STALE_VALUE')                                          # M:r5_stale_value
        return r

    def interval(self, r, tau):
        """rule 7 on a read of funding_timestamp: (reason, hours Fraction)"""
        if r['reason']:
            return r['reason'], None                                                      # M:r7_reason_of_T1
        ix, a, vals, rs = self.lookup(r['fd'], 'fts'); j = r['pos']; T1 = int(vals[j]); s0 = int(rs[j]); T0 = None
        if s0 > 0:
            T0 = int(vals[s0 - 1])                                                        # M:r7_step_in_the_file_of_R1
        elif r['fd'] == day_of_us(tau):
            dp = RB.day_before(r['fd']); stt = self.rd.status(dp)
            if stt == 'NO_FILE':
                return 'NO_FILE', None                                                    # M:r7_day_before_missing
            if stt == 'BROKEN':
                return 'BAD_INPUT', None
            ix2, a2, v2, rs2 = self.lookup(dp, 'fts'); n = len(v2)
            if n and int(v2[n - 1]) != T1:
                T0 = int(v2[n - 1])                                                       # M:r7_step_in_the_day_before
            elif n and int(rs2[n - 1]) > 0:
                T0 = int(v2[int(rs2[n - 1]) - 1])
        if T0 is None:
            return 'NO_INTERVAL', None                                                    # M:r7_no_interval
        if T1 - T0 <= 0:
            return 'BAD_INPUT', None                                                      # M:r7_step_back_bad_input
        return None, Fraction(T1 - T0, HOUR)                                              # M:r7_interval_hours


def crow(coin, P, reason, value, ka, flags, stale=None):
    if reason is not None:
        return (coin, P, None, P, reason == 'STALE_VALUE' if stale is None else stale, reason, '')   # M:r15_empty_no_flag
    return (coin, P, value, ka, False, None, ','.join(sorted(flags)))


def coin_rows(coin, VB, pts):
    """S01 to S04 of one coin at the moments pts (rules 7 to 10), with S01's variants"""
    out = {k: [] for k in ('S01', 'S01.any_age_off', 'S01.own_interval_off', 'S02', 'S03', 'S04')}
    fr, ft = VB.read('fr', pts), VB.read('fts', pts); dupf = lambda d: ['DUPLICATE_ROW:%s' % coin] if d else []
    for k, P in enumerate(int(p) for p in pts):
        for strict in (True, False):
            r1 = VB.stale(fr[k], P) if strict else fr[k]; r2 = VB.stale(ft[k], P) if strict else ft[k]
            name = 'S01' if strict else 'S01.any_age_off'
            if r1['reason']:
                out[name].append(crow(coin, P, r1['reason'], None, None, []))             # M:r8_reason_of_the_rate_first
                continue
            rs, h = VB.interval(r2, P)
            if rs:
                out[name].append(crow(coin, P, rs, None, None, []))                       # M:r8_then_that_of_the_interval
                continue
            out[name].append(crow(coin, P, None, rnd(r1['q'] * 8 / h, 10), max(r1['a'], r2['a']), dupf(r1['dup'] or r2['dup'])))   # M:r8_rate_x_8h_over_interval
        r1 = VB.stale(fr[k], P); r2 = VB.stale(ft[k], P)
        out['S01.own_interval_off'].append(crow(coin, P, r1['reason'], dec(r1['q']) if not r1['reason'] else None, r1['a'], dupf(r1['dup'])))   # M:r8_own_interval_variant
        side = None if r1['reason'] else ('LONGS_PAY' if r1['q'] > 0 else 'SHORTS_PAY' if r1['q'] < 0 else 'NONE')   # M:r9_side_paid
        out['S02'].append(crow(coin, P, r1['reason'], side, r1['a'], dupf(r1['dup'])))
        out['S03'].append(crow(coin, P, r2['reason'], r2['q'] if not r2['reason'] else None, r2['a'], dupf(r2['dup'])))   # M:r10_next_settle_as_given
        rs, h = VB.interval(r2, P)
        out['S04'].append(crow(coin, P, rs, dec(h) if not rs else None, r2['a'], dupf(r2['dup'])))
    return out


def coin_job(job):
    """one coin: its Binance rows at the points (when on D's roster) and its raw Hyperliquid reads at the points and the clock hours"""
    coin, sym, D, points, hours, store, hl_store, packs, expected, on_d = job
    pk = lambda sub: os.path.join(packs, sub) if packs else None
    rh = RH.HlDerivativeTickerReader(coin, store=hl_store or RH.STORE, symbol=sym, packs=pk(RH.PACKDIR), expected=expected)   # M:r18_checksum
    VH = Venue(rh, 'H'); pts = np.asarray(points, dtype=np.int64); hrs = np.asarray(hours, dtype=np.int64)
    hl = {f: (VH.read(f, pts), VH.read(f, hrs)) for f in ('fr', 'oi', 'index')}
    rows, src = {}, dict(rh.sources)
    if on_d:
        rb = RB.DerivativeTickerReader(coin, store=store or RB.STORE, symbol=sym, packs=pk(RB.PACKDIR), expected=expected)
        rows = coin_rows(coin, Venue(rb, 'B'), pts); src.update(rb.sources)
    return coin, rows, hl, src


def hstale(r, tau):
    if r['reason'] is None and tau - r['a'] > LEVEL_US['H']:
        return dict(r, reason='STALE_VALUE')                                              # M:r5_stale_value_hyperliquid
    return r


def market_at(which, tau, reads):
    """rules 11 and 12 at tau; reads = [(coin, {field: raw read})] of tau's roster: dict(reason, q, ka, stale, cov, flags)"""
    fields = ('fr', 'oi', 'index') if which == 'S05' else ('fr',)
    res = {}
    for c, rd in reads:
        rr = [hstale(rd[f], tau) for f in fields]; bad = [r['reason'] for r in rr if r['reason']]
        res[c] = (min(bad, key=ORDER.index),) if bad else ('ok', {f: r['q'] for f, r in zip(fields, rr)}, max(r['a'] for r in rr),
                                                            any(r['dup'] for r in rr))   # M:r11_counted_when_all_three_valued
    vis = [c for c in res if res[c][0] == 'ok']; left = {c: res[c][0] for c in res if res[c][0] != 'ok'}
    if not vis:
        rs = set(left.values()); common = rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'   # M:r11_common_reason
        return dict(reason=common, q=None, ka=tau, stale=bool(left) and all(x == 'STALE_VALUE' for x in left.values()), cov=0, flags=[])
    fl = sorted(['DUPLICATE_ROW:%s' % c for c in vis if res[c][3]] + ['BAD_INPUT:%s' % c for c, x in left.items() if x == 'BAD_INPUT'])   # M:r15_market_flags
    ka = max(res[c][2] for c in vis)                                                      # M:r11_known_at_latest_counted
    if which == 'S06':
        return dict(reason=None, q=median([res[c][1]['fr'] for c in vis]), ka=ka, stale=False, cov=len(vis), flags=fl)   # M:r12_median_rate
    pts = sorted((res[c][1]['fr'] - DEFAULT, res[c][1]['oi'] * res[c][1]['index']) for c in vis)   # M:r11_deviation_and_weight
    W = sum(w for d, w in pts)
    if W == 0:
        return dict(reason='ZERO_WEIGHT', q=None, ka=tau, stale=False, cov=len(vis), flags=[])     # M:r11_zero_weight
    run = 0
    for d, w in pts:
        run += w
        if 2 * run >= W:
            return dict(reason=None, q=d, ka=ka, stale=False, cov=len(vis), flags=fl)      # M:r11_lower_weighted_median


class Hours:
    """S05 at every clock hour of D-22 to D (rule 13), and the z and run built on them"""

    def __init__(self, H0, s05):
        self.H0, self.s05, self._b = H0, s05, {}

    def base(self, h0, partial=False):
        """(reason, med, mad) of the baseline of the 504 clock hours ending at h0"""
        key = (h0, partial)
        if key not in self._b:
            i0 = (h0 - self.H0) // HOUR; vals = [self.s05[i0 - j]['q'] for j in range(BASE_H) if self.s05[i0 - j]['reason'] is None]   # M:r13_baseline_504_clock_hours
            if (len(vals) < BASE_H and not partial) or not vals:
                self._b[key] = ('NO_BASELINE', None, None)                               # M:r13_no_baseline
            else:
                med = median(vals); mad = median([abs(b - med) for b in vals])              # M:r13_median_and_mad
                self._b[key] = ('ZERO_SPREAD', None, None) if mad == 0 else (None, med, mad)   # M:r13_zero_spread
        return self._b[key]

    def z(self, x, h0, partial=False):
        """S07 from x = S05 at e and the baseline ending at h0: dict(reason, z (Decimal, 4 decimals), ka, stale, flags)"""
        if x['reason']:
            return dict(reason=x['reason'], z=None, ka=None, stale=x['stale'], flags=[])  # M:r13_x_empty_its_reason
        rs, med, mad = self.base(h0, partial)
        if rs:
            return dict(reason=rs, z=None, ka=None, stale=False, flags=[])
        return dict(reason=None, z=rnd((x['q'] - med) / (ROBUST * mad), 4), ka=x['ka'], stale=False, flags=x['flags'])   # M:r13_robust_z_round4

    def zh(self, h):
        return self.z(self.s05[(h - self.H0) // HOUR], h)

    def run(self, h0):
        """S08 at a moment whose last clock hour is h0 (rule 14): dict(reason, n, ka, stale), once per hour"""
        if ('run', h0) not in self._b:
            self._b[('run', h0)] = self._run(h0)
        return self._b[('run', h0)]

    def _run(self, h0):
        z0 = self.zh(h0)
        if z0['reason']:
            return dict(reason=z0['reason'], n=None, ka=None, stale=z0['stale'])          # M:r14_z_empty_its_reason
        if abs(z0['z']) < EXTREME:
            return dict(reason=None, n=0, ka=z0['ka'], stale=False)                       # M:r14_under_2_is_0
        s = 1 if z0['z'] > 0 else -1; n = 0
        for j in range(RUN_H):                                                            # M:r14_at_most_24_hours
            z = self.zh(h0 - j * HOUR)
            if z['reason'] or s * z['z'] < EXTREME:
                break
            n += 1
        return dict(reason=None, n=s * n, ka=z0['ka'], stale=False)                       # M:r14_signed_count


def mrow(P, x, value):
    if x['reason']:
        return ('MARKET', P, None, P, bool(x['stale']), x['reason'], '')                  # M:r15_empty_no_flag
    return ('MARKET', P, value, x['ka'], False, None, ','.join(x['flags']))


def _run(D, points, store, hl_store, packs, forensics, workers, expected):
    """the rosters of D-22 to D, every coin's job, the hours table: (rosters by day, D's roster, got by coin, hours, files)"""
    days = [shift(D, -k) for k in range(HIST_DAYS, -1, -1)]; ros = {d: roster(d, forensics) for d in days}   # M:r17_roster_per_week
    H0 = RB.d0_us(days[0]); hours = [H0 + k * HOUR for k in range(24 * len(days))]
    coins = {}
    for d in days:
        for c, s in (ros[d][2] if ros[d] else []):
            coins.setdefault(c, s)
    rd = ros[D]; on = {c for c, s in (rd[2] if rd else [])}
    jobs = [(c, s, D, points, hours, store, hl_store, packs, expected, c in on) for c, s in sorted(coins.items())]
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = p.map(coin_job, jobs, chunksize=1)
    else:
        got = [coin_job(j) for j in jobs]
    files = {}
    for c, rows, hl, f in got:
        files.update(f)
    G = {c: (rows, hl) for c, rows, hl, f in got}
    s05 = []
    for k, h in enumerate(hours):
        r = ros[day_of_us(h)]
        s05.append(market_at('S05', h, [(c, {f: G[c][1][f][1][k] for f in G[c][1]}) for c, s in r[2]]) if r else
                   dict(reason='NO_ROSTER', q=None, ka=h, stale=False, cov=0, flags=[]))  # M:r13_each_hour_its_roster
    for d in days:
        if ros[d]:
            files[ros[d][0]] = ros[d][1]
    return rd, G, Hours(H0, s05), files


def manifest(files):
    text = ''.join(l + '\n' for l in sorted(set('%s@%s' % (os.path.basename(p), h) for p, h in files.items())))
    return text, hashlib.sha256(text.encode()).hexdigest()[:16]


def last_hour(P):
    return P - P % HOUR


def market_rows(rd, G, Hs, k, P, partial=False):
    """{name: row} of the market settings at the k-th point P"""
    reads = lambda: [(c, {f: G[c][1][f][0][k] for f in G[c][1]}) for c, s in rd[2]]
    x5, x6 = market_at('S05', P, reads()), market_at('S06', P, reads())
    z = Hs.z(x5, last_hour(P)); zp = Hs.z(x5, last_hour(P), partial=True); rn = Hs.run(last_hour(P))
    return {'S05': mrow(P, x5, dec(x5['q']) if x5['q'] is not None else None), 'S05.coverage': ('MARKET', P, x5['cov'], P, False, None, ''),
            'S06': mrow(P, x6, dec(x6['q']) if x6['q'] is not None else None), 'S06.coverage': ('MARKET', P, x6['cov'], P, False, None, ''),
            'S07': mrow(P, z, z['z']), 'S07.partial_base_off': mrow(P, zp, zp['z']),
            'S08': mrow(P, dict(rn, flags=[]), rn['n'])}


def day(D, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """every setting at the 1,440 minute ends of D: ({name: [row]}, manifest text)"""
    d0 = RB.d0_us(D); points = [d0 + k * MIN for k in range(1440)]                       # M:day_call_1440_minute_ends
    rd, G, Hs, files = _run(D, points, store, hl_store, packs, forensics, workers, expected)
    out = {}
    for c, s in (rd[2] if rd else []):
        for name, rows in G[c][0].items():
            out.setdefault(name, []).extend(rows)
    for k, P in enumerate(points):
        mk = market_rows(rd, G, Hs, k, P) if rd else {n: ('MARKET', P, None, P, False, 'NO_ROSTER', '') for n in
                                                     ('S05', 'S05.coverage', 'S06', 'S06.coverage', 'S07', 'S07.partial_base_off', 'S08')}   # M:r17_no_roster_market
        for n, r in mk.items():
            out.setdefault(n, []).append(r)
    return out, manifest(files)[0]


def at(e_us, coin=None, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e for the coin named and the market: ({name: row}, manifest text)"""
    D = day_of_us(e_us); d0 = RB.d0_us(D); m_r = e_us - (e_us - d0) % MIN                 # M:r16_last_full_minute
    rd, G, Hs, files = _run(D, [m_r, e_us], store, hl_store, packs, forensics, workers, expected)
    out = {}
    if rd is None:
        for s in SET:
            out[s['setting']] = (coin if s['scope'] == 'coin' else 'MARKET', e_us, None, e_us, False, 'NO_ROSTER', '')   # M:r17_no_roster
        return out, manifest(files)[0]
    if coin in G and G[coin][0]:
        R = G[coin][0]
        for name in ('S01', 'S01.any_age_off', 'S01.own_interval_off', 'S02'):
            out[name] = R[name][1]                                                        # M:r16_fire_second_value_at_e
        for name in ('S03', 'S04'):
            out[name] = R[name][0]; out[name + '.fire_second_off'] = R[name][1]           # M:r16_minute_end_with_e_beside
    m0, m1 = market_rows(rd, G, Hs, 0, m_r), market_rows(rd, G, Hs, 1, e_us)
    for name in ('S05', 'S06', 'S08'):
        out[name] = m0[name]; out[name + '.fire_second_off'] = m1[name]
    out['S05.coverage'], out['S06.coverage'] = m0['S05.coverage'], m0['S06.coverage']
    out['S07'], out['S07.partial_base_off'] = m1['S07'], m1['S07.partial_base_off']        # M:r16_z_at_the_fire_second
    return out, manifest(files)[0]


def venue_of(name):
    sid = name.split('.')[0]
    return 'B' if next(s['venue'] for s in SET if s['setting'] == sid) == 'Binance' else 'H'


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest, by name and sha16; max_staleness = the stream's level"""
    src = [('SOURCE_E1_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    ms = STALE_S[venue_of(name)]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, ms, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
