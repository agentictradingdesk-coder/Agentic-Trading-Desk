#!/usr/bin/env python3
"""prod_E1_v3.py (BED for the JUDGE, 8 Oct 2026; the owner 16:1xZ 'I take C for the funding'; the JUDGE 16:12:53Z (a), 16:32:56Z). PAPER
F258. STEP 2 (build): E1 funding EDITION 3, written from registers/CARD_E1_V6.md (rules 23 to 28) and registers/SETTINGS_E1_V3.tsv.
Edition 3 = edition 2 (prod_E1_v2.py c308421889b31bb7, imported whole and checked by its sha16: S01 to S04, S09, S10, their variants and
every rule 1 to 22 are its code, unchanged) with THE MARKET ON BINANCE, rule C (job 10029: Hyperliquid's market rate sits at its default
most minutes, so its 504-hour spread is 0 and S07 was empty ZERO_SPREAD on every day):
  S05  the OI-weighted lower median over the roster coins of S01 - 0.0001 (S01: the rate per 8 h, rule 8, exact), the weight Binance's
       open_interest x index_price, a coin counted when its rate, interval, open interest and index price all have a value (rules 1 to 7,
       Binance's level 61.0 s) (rule 23)
  S06  the median over the roster coins of S01 (rule 24)
  S07  rule C: the robust z of S05 at e against S05 at the 504 clock hours e - 504 h < h <= e, VALUED when at least 479 of them hold a
       value (else NO_BASELINE; the missing hours named in the flags), the spread max(1.4826 MAD, 1.2533 MeanAD) (0: ZERO_SPREAD), rounded
       once half away from zero to 4 decimals (rule 25); S07.partial_base_off on the valued hours whatever their count (rule 26)
  S08  the signed run of clock hours with S07 at 2 or more in size (rule 14 on rule 25's z) (rule 27)
  Edition 2's Hyperliquid market beside, switched off (rule 28): S05.hl_off, S05.coverage.hl_off, S06.hl_off, S06.coverage.hl_off,
       S07.hl_off, S07.partial_base_off.hl_off, S08.hl_off: edition 2's own rows under these names, byte for byte.
  day(D, ...)          every setting at the 1,440 minute ends of D (edition 2's call)
  at(e_us, coin, ...)  the read at a moment (edition 2's form: S05, S06, S08 the last full minute end with the value at e beside)
A row is (coin or MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags). Every new rule is one line marked
'# M:r<n>_<name>'. No clock, no randomness, no file written: the same inputs give the same rows."""
import csv, os, sys
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.environ.get('VOLAT_CODE') or next((os.path.expanduser(p) for p in (
    '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code',
    '~/mnt/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code') if os.path.isdir(os.path.expanduser(p))), HERE)
for _p in (CODE, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import prod_E1_v2 as V2
import prod_stamper_v2 as ST
WRAPS = ('prod_E1_v2.py', 'c308421889b31bb7')
if ST.sha16(V2.__file__) != WRAPS[1]:
    raise ImportError('%s is %s, not the proven %s' % (WRAPS[0], ST.sha16(V2.__file__), WRAPS[1]))
V1 = V2.V1
RB, RH, PT = V1.RB, V1.RH, V1.PT
US, MIN, HOUR = V1.US, V1.MIN, V1.HOUR
SETTINGS = next(p for p in (os.path.join(HERE, 'SETTINGS_E1_V3.tsv'), os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_E1_V3.tsv')))
                if os.path.isfile(p))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
PRODUCER = [os.path.abspath(__file__)] + list(V2.PRODUCER) + [SETTINGS]
CHECKSUM = V1.CHECKSUM
DEFAULT_B = Fraction(1, 10 ** 4)                                                         # M:r23_binance_default_0.0001_per_8h
ROBUST, MEANK = V1.ROBUST, Fraction('1.2533')                                            # M:r25_spread_1.4826_MAD_or_1.2533_MeanAD
BASE_H, VALUED_H = V1.BASE_H, 479                                                        # M:r25_valued_479_of_504
HL_NAMES = {'S05': 'S05.hl_off', 'S05.coverage': 'S05.coverage.hl_off', 'S06': 'S06.hl_off', 'S06.coverage': 'S06.coverage.hl_off',
            'S07': 'S07.hl_off', 'S07.partial_base_off': 'S07.partial_base_off.hl_off', 'S08': 'S08.hl_off'}   # M:r28_hyperliquid_beside_off


def b_reads(coin, sym, taus, store, packs, expected):
    """one coin's Binance reads at the moments taus: per tau dict(rate8, oi, index) of raw reads with rule 5 (level 61.0 s) applied"""
    pk = os.path.join(packs, RB.PACKDIR) if packs else None
    rb = RB.DerivativeTickerReader(coin, store=store or RB.STORE, symbol=sym, packs=pk, expected=expected)
    VB = V1.Venue(rb, 'B'); ts = np.asarray(taus, dtype=np.int64)
    fr, ft, oi, ix = VB.read('fr', ts), VB.read('fts', ts), VB.read('oi', ts), VB.read('index', ts)
    out = []
    for k, P in enumerate(int(t) for t in ts):
        r1, r2 = VB.stale(fr[k], P), VB.stale(ft[k], P)
        if r1['reason']:
            s01 = dict(reason=r1['reason'], q=None, a=None, dup=False)                    # M:r23_rule8_reason_of_the_rate_first
        else:
            rs, h = VB.interval(r2, P)
            s01 = dict(reason=rs, q=None, a=None, dup=False) if rs else dict(reason=None, q=r1['q'] * 8 / h, a=max(r1['a'], r2['a']),
                                                                                  dup=bool(r1['dup'] or r2['dup']))   # M:r23_S01_exact_per_8h
        out.append(dict(rate8=s01, oi=VB.stale(oi[k], P), index=VB.stale(ix[k], P)))
    return out, dict(rb.sources)


def market_b(which, tau, reads):
    """rules 23 and 24 at tau; reads = [(coin, dict(rate8, oi, index))] of tau's roster: dict(reason, q, ka, stale, cov, flags)"""
    fields = ('rate8', 'oi', 'index') if which == 'S05' else ('rate8',)
    res = {}
    for c, rd in reads:
        rr = [rd[f] for f in fields]; bad = [r['reason'] for r in rr if r['reason']]
        res[c] = (min(bad, key=lambda x: V1.ORDER.index(x) if x in V1.ORDER else len(V1.ORDER)),) if bad else (
            'ok', {f: r['q'] for f, r in zip(fields, rr)}, max(r['a'] for r in rr), any(r['dup'] for r in rr))   # M:r23_counted_when_all_valued
    vis = [c for c in res if res[c][0] == 'ok']; left = {c: res[c][0] for c in res if res[c][0] != 'ok'}
    if not vis:
        rs = set(left.values()); common = rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'   # M:r23_common_reason
        return dict(reason=common, q=None, ka=tau, stale=bool(left) and all(x == 'STALE_VALUE' for x in left.values()), cov=0, flags=[])
    fl = sorted(['DUPLICATE_ROW:%s' % c for c in vis if res[c][3]] + ['BAD_INPUT:%s' % c for c, x in left.items() if x == 'BAD_INPUT'])
    ka = max(res[c][2] for c in vis)                                                      # M:r23_known_at_latest_counted
    if which == 'S06':
        return dict(reason=None, q=V1.median([res[c][1]['rate8'] for c in vis]), ka=ka, stale=False, cov=len(vis), flags=fl)   # M:r24_median_rate8
    pts = sorted((res[c][1]['rate8'] - DEFAULT_B, res[c][1]['oi'] * res[c][1]['index']) for c in vis)   # M:r23_deviation_and_weight
    W = sum(w for d, w in pts)
    if W == 0:
        return dict(reason='ZERO_WEIGHT', q=None, ka=tau, stale=False, cov=len(vis), flags=[])
    run = 0
    for d, w in pts:
        run += w
        if 2 * run >= W:
            return dict(reason=None, q=d, ka=ka, stale=False, cov=len(vis), flags=fl)      # M:r23_lower_weighted_median


def hour_name(h):
    return V1.datetime.datetime.fromtimestamp(h // US, V1.datetime.timezone.utc).strftime('%Y%m%d%H')


class HoursC(V1.Hours):
    """rule 25: S05 (Binance) at every clock hour of D-22 to D; the base valued at 479 of 504 hours; the spread floored by MeanAD"""

    def base(self, h0, partial=False):
        key = (h0, partial)
        if key not in self._b:
            i0 = (h0 - self.H0) // HOUR
            hs = [i0 - j for j in range(BASE_H)]
            vals = [self.s05[i]['q'] for i in hs if self.s05[i]['reason'] is None]           # M:r25_base_504_clock_hours
            miss = [self.H0 + i * HOUR for i in hs if self.s05[i]['reason'] is not None]
            if (len(vals) < VALUED_H and not partial) or not vals:
                self._b[key] = ('NO_BASELINE', None, None, miss)                          # M:r25_no_baseline_under_479
            else:
                med = V1.median(vals); dev = [abs(b - med) for b in vals]
                mad, meanad = V1.median(dev), sum(dev) / len(dev)                          # M:r25_mad_and_meanad
                sp = max(ROBUST * mad, MEANK * meanad)                                     # M:r25_spread_floored_by_its_own_base
                self._b[key] = ('ZERO_SPREAD', None, None, miss) if sp == 0 else (None, med, sp, miss)   # M:r25_zero_spread
        return self._b[key]

    def z(self, x, h0, partial=False):
        if x['reason']:
            return dict(reason=x['reason'], z=None, ka=None, stale=x['stale'], flags=[])
        rs, med, sp, miss = self.base(h0, partial)
        if rs:
            return dict(reason=rs, z=None, ka=None, stale=False, flags=[])
        mf = (['MISSING_HOURS=%d' % len(miss), 'MISSING=' + '|'.join(hour_name(h) for h in sorted(miss))] if miss else [])   # M:r25_missing_hours_named
        return dict(reason=None, z=V1.rnd((x['q'] - med) / sp, 4), ka=x['ka'], stale=False, flags=sorted(x['flags'] + mf))   # M:r25_z_round4


def coin_job(job):
    """edition 2's coin job, and the coin's Binance reads at the points and the clock hours (the market on Binance)"""
    coin, sym, D, points, hours, store, hl_store, packs, expected, on_d = job
    c, rows, hl, src = V2.coin_job(job)                                                  # M:r28_edition2_unchanged
    br, s2 = b_reads(coin, sym, list(points) + list(hours), store, packs, expected)
    src.update(s2)
    n = len(points)
    return coin, rows, hl, (br[:n], br[n:]), src


def _run(D, points, store, hl_store, packs, forensics, workers, expected):
    days = [V1.shift(D, -k) for k in range(V1.HIST_DAYS, -1, -1)]; ros = {d: V1.roster(d, forensics) for d in days}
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
    for c, rows, hl, br, f in got:
        files.update(f)
    G = {c: (rows, hl) for c, rows, hl, br, f in got}
    B = {c: br for c, rows, hl, br, f in got}
    s05h, s05b = [], []
    for k, h in enumerate(hours):
        r = ros[V1.day_of_us(h)]
        s05h.append(V1.market_at('S05', h, [(c, {f: G[c][1][f][1][k] for f in G[c][1]}) for c, s in r[2]]) if r else
                    dict(reason='NO_ROSTER', q=None, ka=h, stale=False, cov=0, flags=[]))
        s05b.append(market_b('S05', h, [(c, B[c][1][k]) for c, s in r[2]]) if r else
                    dict(reason='NO_ROSTER', q=None, ka=h, stale=False, cov=0, flags=[]))   # M:r25_each_hour_its_roster
    for d in days:
        if ros[d]:
            files[ros[d][0]] = ros[d][1]
    return rd, G, B, V1.Hours(H0, s05h), HoursC(H0, s05b), files


def market_rows_b(rd, B, Hc, k, P, partial=False):
    """{name: row} of the Binance market settings at the k-th point P (rules 23 to 27)"""
    reads = [(c, B[c][0][k]) for c, s in rd[2]]
    x5, x6 = market_b('S05', P, reads), market_b('S06', P, reads)
    z = Hc.z(x5, V1.last_hour(P)); zp = Hc.z(x5, V1.last_hour(P), partial=True); rn = Hc.run(V1.last_hour(P))   # M:r27_run_on_rule_C
    return {'S05': V1.mrow(P, x5, V1.dec(x5['q']) if x5['q'] is not None else None), 'S05.coverage': ('MARKET', P, x5['cov'], P, False, None, ''),
            'S06': V1.mrow(P, x6, V1.dec(x6['q']) if x6['q'] is not None else None), 'S06.coverage': ('MARKET', P, x6['cov'], P, False, None, ''),
            'S07': V1.mrow(P, z, z['z']), 'S07.partial_base_off': V1.mrow(P, zp, zp['z']),
            'S08': V1.mrow(P, dict(rn, flags=[]), rn['n'])}


MKT = ('S05', 'S05.coverage', 'S06', 'S06.coverage', 'S07', 'S07.partial_base_off', 'S08')


def day(D, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """every setting at the 1,440 minute ends of D: ({name: [row]}, manifest text)"""
    d0 = RB.d0_us(D); points = [d0 + k * MIN for k in range(1440)]
    rd, G, B, Hs, Hc, files = _run(D, points, store, hl_store, packs, forensics, workers, expected)
    out = {}
    for c, s in (rd[2] if rd else []):
        for name, rows in G[c][0].items():
            out.setdefault(name, []).extend(rows)
    for k, P in enumerate(points):
        if rd:
            mh = V1.market_rows(rd, G, Hs, k, P)
            mb = market_rows_b(rd, B, Hc, k, P)
        else:
            mh = mb = {n: ('MARKET', P, None, P, False, 'NO_ROSTER', '') for n in MKT}
        for n in MKT:
            out.setdefault(n, []).append(mb[n])                                           # M:r23_r27_binance_under_the_names
            out.setdefault(HL_NAMES[n], []).append(mh[n])                                 # M:r28_hyperliquid_beside
    return out, V1.manifest(files)[0]


def at(e_us, coin=None, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e for the coin named and the market: ({name: row}, manifest text)"""
    D = V1.day_of_us(e_us); d0 = RB.d0_us(D); m_r = e_us - (e_us - d0) % MIN
    rd, G, B, Hs, Hc, files = _run(D, [m_r, e_us], store, hl_store, packs, forensics, workers, expected)
    out = {}
    if rd is None:
        for s in SET:
            out[s['setting']] = (coin if s['scope'] == 'coin' else 'MARKET', e_us, None, e_us, False, 'NO_ROSTER', '')
        return out, V1.manifest(files)[0]
    if coin in G and G[coin][0]:
        R = G[coin][0]
        for name in ('S01', 'S01.any_age_off', 'S01.own_interval_off', 'S02'):
            out[name] = R[name][1]
        for name in ('S03', 'S04', 'S09', 'S10'):
            out[name] = R[name][0]; out[name + '.fire_second_off'] = R[name][1]
        out['S09.in_force_at_settle_off'] = R['S09.in_force_at_settle_off'][0]
    for which, rows in (('B', (market_rows_b(rd, B, Hc, 0, m_r), market_rows_b(rd, B, Hc, 1, e_us))),
                        ('H', (V1.market_rows(rd, G, Hs, 0, m_r), V1.market_rows(rd, G, Hs, 1, e_us)))):
        m0, m1 = rows
        nm = (lambda n: n) if which == 'B' else (lambda n: HL_NAMES[n])
        for name in ('S05', 'S06', 'S08'):
            out[nm(name)] = m0[name]; out[nm(name) + '.fire_second_off'] = m1[name]       # M:r16_minute_end_with_e_beside
        out[nm('S05.coverage')], out[nm('S06.coverage')] = m0['S05.coverage'], m0['S06.coverage']
        out[nm('S07')], out[nm('S07.partial_base_off')] = m1['S07'], m1['S07.partial_base_off']   # M:r16_z_at_the_fire_second
    return out, V1.manifest(files)[0]


def venue_of(name):
    if '.hl_off' in name:
        return 'H'
    sid = name.split('.')[0]
    return 'B' if next(s['venue'] for s in SET if s['setting'] == sid) == 'Binance' else 'H'


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row (edition 1's form): the producer stamp names this edition's files"""
    src = [('SOURCE_E1_%s.txt' % D, V1.hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    ms = V1.STALE_S[venue_of(name)]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, ms, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
