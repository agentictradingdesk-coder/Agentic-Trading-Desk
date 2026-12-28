#!/usr/bin/env python3
"""prod_E2_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF E2 open_interest, written from its card
registers/CARD_E2_V1.md (15 rules) and its settings registers/SETTINGS_E2_V1.tsv (7 settings), nothing else: the open interest of a coin's
perpetual on Binance (S01 at the fire second, S02 at the minute end) and on Hyperliquid (S05), whether the Binance value was carried through
the last minute (S03), its percent change over 600 s on each venue (S04, S06) and the market's mean percent change over 60 s (S07, oi_vel).
It reads only through prod_reader_derivative_ticker_v2.py and prod_reader_hl_derivative_ticker_v1.py (the value at a moment is the reader's
at(): the last good row received by then, back into the day before's file) and stamps through prod_stamper_v2.py. No clock, no randomness,
no file written: the same inputs give the same rows.
  day(D)            every setting at each of the 1,440 minute ends of D, per coin (S01 to S06) and for the market (S07), with the variants
                    beside, switched off: <setting>.any_age_off (S01, S02, S04, S05, S06: the value at any age, never STALE_VALUE) and
                    S07.coverage (the coins counted)
  at(e_us, coin)    the read at a moment e for the coin named and the market: a minute-end setting gives the last full minute end, with
                    the value at e beside (<setting>.fire_second_off); a fire-second setting gives the value at e
Both return ({name: [row]} or {name: row}, the source manifest text); a row is (coin or MARKET, as_of_us, value (Decimal) or None,
known_at_us, stale, empty_reason, flags); stamp_rows() gives the 8 stamps. Every rule is one line marked '# M:r<n>_<name>' (the card's
rule numbers). day(D, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None): store and hl_store are the
Binance and Hyperliquid folders (each reader's own store when None), packs a root under which each reader keeps its own folder (each
reader's default when None)."""
import csv, datetime, hashlib, os, sys
from decimal import Decimal
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_derivative_ticker_v2 as RB
import prod_reader_hl_derivative_ticker_v1 as RH
import prod_stamper_v2 as ST
US, MIN, DAYUS = RB.US, RB.MIN, RB.DAY
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_E2_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
COIN_SET = [s for s in SET if s['scope'] == 'coin']
VENUE = {'Binance': 'B', 'Hyperliquid': 'H'}
LEVEL_US = {'B': int(round(RB.SILENCE_S * US)), 'H': int(round(RH.SILENCE_S * US))}      # M:r5_one_silence_level_per_stream
STALE_S = {'B': RB.SILENCE_S, 'H': RH.SILENCE_S}                                         # M:max_staleness_the_stream_level
CARRY_US = 60 * US                                                                       # M:r9_carried_60s
ORDER = ('NO_FILE', 'BAD_INPUT', 'NO_VALUE', 'STALE_VALUE')                              # M:r6_reason_order
PRODUCER = [os.path.abspath(__file__), RB.THIS, RH.THIS, os.path.abspath(ST.__file__), SETTINGS]
CHECKSUM = (RB.ChecksumError, RH.ChecksumError)


def monday(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:]))
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


def roster(D, forensics=PT.FOR):
    p = os.path.join(forensics, 'knowledge', 'roster', 'ROSTER_%s.csv' % monday(D))
    if not os.path.exists(p):
        return None                                                                       # M:r14_no_roster
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return p, ST.sha16(p), [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in rows]   # M:r14_roster_symbols


def day_of_us(t):
    return datetime.datetime.fromtimestamp(t // US, datetime.timezone.utc).strftime('%Y%m%d')


def round4(q):
    """an exact Fraction rounded once, half away from zero, to 4 decimals"""
    k = int(abs(q) * 10000 + Fraction(1, 2))                                              # M:r8_round_once_half_away_4dp
    return Decimal(k if q >= 0 else -k).scaleb(-4)


class Venue:
    """one coin's ticker on one venue: read(taus) gives, for each moment, the raw read of rules 1 to 4 (the stale rule apart)"""

    def __init__(self, rd, v):
        self.rd, self.v, self.level = rd, v, LEVEL_US[v]; self._ix, self._bad = {}, {}

    def lookup(self, d):
        """the rows of day d's file carrying the open interest, by arrival (the reader's order), and their arrivals"""
        if d not in self._ix:
            pk = self.rd.pack(d); ix = np.where(pk['has_oi'])[0]; a = pk['arr'][ix]; o = np.argsort(a, kind='stable')
            self._ix[d] = (ix[o], a[o])
        return self._ix[d]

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

    def read(self, taus):
        """[dict(reason, val (int x 10^-sc), sc, a, dup)] at each tau, without the stale rule (rule 5 is applied by stale())"""
        taus = np.asarray(taus, dtype=np.int64); out = [None] * len(taus); days = [day_of_us(int(t)) for t in taus]
        for d in sorted(set(days)):
            sel = [i for i in range(len(taus)) if days[i] == d]
            x = self.rd.at(d, 'oi', taus[sel])                                            # M:r1_last_row_received_by_tau
            dp = RB.day_before(d)
            for k, i in enumerate(sel):
                tau = int(taus[i]); found = bool(x['found'][k]); fd = str(x['day'][k]) if found else ''
                touched = [d] if fd == d else [d, dp]                                     # M:r2_files_touched
                sts = [self.rd.status(dd) for dd in touched]
                r = dict(reason=None, val=None, sc=int(x['scale']), a=None, dup=False)
                if 'NO_FILE' in sts:
                    r['reason'] = 'NO_FILE'                                               # M:r2_no_file
                elif 'BROKEN' in sts:
                    r['reason'] = 'BAD_INPUT'                                             # M:r2_broken_file_bad_input
                else:
                    row = None
                    if found:
                        ix, a = self.lookup(fd); j = int(np.searchsorted(a, tau, 'right')) - 1; row = int(ix[j])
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
                        r.update(val=int(x['value'][k]), a=int(x['arr'][k]), dup=bool(self.rd.pack(fd)['dup'][row]))
                out[i] = r
        return out

    def stale(self, r, tau):
        """rule 5 on a raw read: STALE_VALUE when the row is older than the stream's level"""
        if r['reason'] is None and tau - r['a'] > self.level:
            return dict(r, reason='STALE_VALUE')                                          # M:r5_stale_value
        return r


def dec(val, sc):
    return Decimal(val).scaleb(-sc).normalize()                                           # M:r7_exact_as_the_file


def change(r1, r0):
    """rule 8 on two reads (after the stale rule): (reason, Fraction q or None, known_at, dup)"""
    for r in (r1, r0):
        if r['reason']:
            return r['reason'], None, None, False                                         # M:r8_reason_of_e_first
    if r0['val'] == 0:
        return 'ZERO_BASE', None, None, False                                             # M:r8_zero_base
    v1, v0 = Fraction(r1['val'], 10 ** r1['sc']), Fraction(r0['val'], 10 ** r0['sc'])
    return None, 100 * (v1 - v0) / v0, r1['a'], r1['dup'] or r0['dup']                   # M:r8_percent_change


def crow(coin, P, reason, value, ka, flags):
    if reason is not None:
        return (coin, P, None, P, reason == 'STALE_VALUE', reason, '')                    # M:r11_empty_no_flag
    return (coin, P, value, ka, False, None, ','.join(sorted(flags)))


def coin_job(job):
    coin, sym, D, points, store, hl_store, packs, expected = job
    pk = lambda sub: os.path.join(packs, sub) if packs else None
    rb = RB.DerivativeTickerReader(coin, store=store or RB.STORE, symbol=sym, packs=pk(RB.PACKDIR), expected=expected)   # M:r15_checksum
    rh = RH.HlDerivativeTickerReader(coin, store=hl_store or RH.STORE, symbol=sym, packs=pk(RH.PACKDIR), expected=expected)
    V = {'B': Venue(rb, 'B'), 'H': Venue(rh, 'H')}; pts = np.asarray(points, dtype=np.int64); n = len(points)
    reads = {}
    def rd(v, back):
        if (v, back) not in reads:
            reads[(v, back)] = V[v].read(pts - back)
        return reads[(v, back)]
    out = {}; dupf = lambda d: ['DUPLICATE_ROW:%s' % coin] if d else []
    for s in COIN_SET:
        sid, v, q, W = s['setting'], VENUE[s['venue']], s['quantity'], int(s['window_s']) * US
        rows, anyr = [], []
        for k in range(n):
            P = int(pts[k]); raw = rd(v, 0)[k]
            if q == 'level':
                for strict, lst in ((True, rows), (False, anyr)):
                    r = V[v].stale(raw, P) if strict else raw
                    lst.append(crow(coin, P, r['reason'], dec(r['val'], r['sc']) if r['reason'] is None else None, r['a'], dupf(r['dup'])))
            elif q == 'carried':
                rows.append(crow(coin, P, raw['reason'], 1 if raw['reason'] is None and raw['a'] <= P - CARRY_US else 0, raw['a'], dupf(raw['dup'])))   # M:r9_carried
            else:
                r0raw = rd(v, W)[k]
                for strict, lst in ((True, rows), (False, anyr)):
                    r1, r0 = (V[v].stale(raw, P), V[v].stale(r0raw, P - W)) if strict else (raw, r0raw)
                    rs, qq, ka, dp = change(r1, r0)
                    lst.append(crow(coin, P, rs, round4(qq) if rs is None else None, ka, dupf(dp)))
        out[sid] = rows
        if q != 'carried':
            out[sid + '.any_age_off'] = anyr                                              # M:o1_any_age_variant
    mk = []
    for k in range(n):
        P = int(pts[k])
        mk.append(change(V['B'].stale(rd('B', 0)[k], P), V['B'].stale(rd('B', 60 * US)[k], P - 60 * US)))   # M:r10_coin_change_60s
    return coin, out, mk, dict(list(rb.sources.items()) + list(rh.sources.items()))


def market_row(P, res):
    """res = [(coin, (reason, q, ka, dup))]: (value row, coverage row) of S07 at P (rule 10)"""
    vis = [(c, x) for c, x in res if x[0] is None]; left = {c: x[0] for c, x in res if x[0] is not None}
    if not vis:
        rs = set(left.values()); common = rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'     # M:r10_common_reason
        st = bool(left) and all(x == 'STALE_VALUE' for x in left.values())                # M:r10_stale_when_every_reason_stale
        return ('MARKET', P, None, P, st, common, ''), ('MARKET', P, 0, P, False, None, '')
    mean = sum((x[1] for c, x in vis), Fraction(0)) / len(vis)                            # M:r10_mean_of_the_exact_changes
    fl = ['DUPLICATE_ROW:%s' % c for c, x in vis if x[3]] + ['BAD_INPUT:%s' % c for c, x in left.items() if x == 'BAD_INPUT']   # M:r11_market_flags
    return ('MARKET', P, round4(mean), max(x[2] for c, x in vis), False, None, ','.join(sorted(fl))), ('MARKET', P, len(vis), P, False, None, '')   # M:r10_coverage


def _run(D, points, ro, store, hl_store, packs, workers, expected):
    jobs = [(coin, sym, D, points, store, hl_store, packs, expected) for coin, sym in (ro[2] if ro else [])]
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = p.map(coin_job, jobs, chunksize=1)
    else:
        got = [coin_job(j) for j in jobs]
    files = {}
    for c, o, mk, f in got:
        files.update(f)
    return got, files


def manifest(ro, files):
    lines = ['%s@%s' % (os.path.basename(p), h) for p, h in files.items()] + (['%s@%s' % (os.path.basename(ro[0]), ro[1])] if ro else [])
    text = ''.join(l + '\n' for l in sorted(set(lines)))
    return text, hashlib.sha256(text.encode()).hexdigest()[:16]


def day(D, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """every setting at the 1,440 minute ends of D: ({name: [row]}, manifest text)"""
    d0 = RB.d0_us(D); points = [d0 + k * MIN for k in range(1440)]                       # M:r16_day_call
    ro = roster(D, forensics); got, files = _run(D, points, ro, store, hl_store, packs, workers, expected)
    out = {}
    for c, o, mk, f in got:
        for name, rs in o.items():
            out.setdefault(name, []).extend(rs)
    for k, P in enumerate(points):
        if ro is None:
            v = cov = ('MARKET', P, None, P, False, 'NO_ROSTER', '')                      # M:r14_no_roster_market
        else:
            v, cov = market_row(P, [(c, mk[k]) for c, o, mk, f in got])
        out.setdefault('S07', []).append(v); out.setdefault('S07.coverage', []).append(cov)
    return out, manifest(ro, files)[0]


def at(e_us, coin=None, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e for the coin named and the market: ({name: row}, manifest text)"""
    D = day_of_us(e_us); d0 = RB.d0_us(D); m_r = e_us - (e_us - d0) % MIN                  # M:r12_last_full_minute
    ro = roster(D, forensics); got, files = _run(D, [m_r, e_us], ro, store, hl_store, packs, workers, expected)
    out = {}
    for c, o, mk, f in got:
        if c != coin:
            continue
        for s in COIN_SET:
            sid = s['setting']
            if s['window_ends_at'] == 'fire second':
                out[sid] = o[sid][1]                                                      # M:r12_fire_second_value_at_e
                if sid + '.any_age_off' in o:
                    out[sid + '.any_age_off'] = o[sid + '.any_age_off'][1]
            else:
                out[sid] = o[sid][0]; out[sid + '.fire_second_off'] = o[sid][1]           # M:r12_minute_end_with_e_beside
                if sid + '.any_age_off' in o:
                    out[sid + '.any_age_off'] = o[sid + '.any_age_off'][0]
    if ro is None and coin:
        for s in COIN_SET:
            out[s['setting']] = (coin, e_us, None, e_us, False, 'NO_ROSTER', '')             # M:r14_coin_no_roster
    if ro is None:
        v = cov = vf = ('MARKET', m_r, None, m_r, False, 'NO_ROSTER', '')
    else:
        v, cov = market_row(m_r, [(c, mk[0]) for c, o, mk, f in got]); vf = market_row(e_us, [(c, mk[1]) for c, o, mk, f in got])[0]
    out.update({'S07': v, 'S07.coverage': cov, 'S07.fire_second_off': vf})
    return out, manifest(ro, files)[0]


def venue_of(name):
    sid = name.split('.')[0]
    return VENUE[next(s['venue'] for s in SET if s['setting'] == sid)]


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest, by name and sha16; max_staleness = the stream's level"""
    src = [('SOURCE_E2_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    ms = STALE_S[venue_of(name)]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, ms, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
