#!/usr/bin/env python3
"""prod_E3_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF E3 basis, written from its card
registers/CARD_E3_V1.md (14 rules) and its settings registers/SETTINGS_E3_V1.tsv (3 settings), nothing else: the basis of a coin's Binance
perpetual in bp, mark less index over index on one row (S01), and the market's median speed of the basis over 60 s and 300 s in bp per
minute (S02, S03). It reads only through prod_reader_derivative_ticker_v2.py (its packs: the rows carrying both mark and index, by arrival)
and stamps through prod_stamper_v2.py. No clock, no randomness, no file written: the same inputs give the same rows.
  day(D)            every setting at each of the 1,440 minute ends of D, per coin (S01) and for the market (S02, S03), with the variants
                    beside, switched off: S01.any_age_off, S02.coverage, S03.coverage
  at(e_us, coin)    the read at a moment e for the coin named and the market: S01 at the last full minute end with the value at e beside
                    (S01.fire_second_off); S02 and S03 over the windows ending at e
Both return ({name: [row]} or {name: row}, the source manifest text); a row is (coin or MARKET, as_of_us, value (Decimal, 4 decimals) or
None, known_at_us, stale, empty_reason, flags); stamp_rows() gives the 8 stamps. Every rule is one line marked '# M:r<n>_<name>' (the
card's rule numbers). day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None)."""
import csv, datetime, hashlib, os, sys
from decimal import Decimal
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_derivative_ticker_v2 as RB
import prod_stamper_v2 as ST
US, MIN, DAYUS = RB.US, RB.MIN, RB.DAY
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_E3_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
LEVEL_US = int(round(RB.SILENCE_S * US)); STALE_S = RB.SILENCE_S                          # M:r5_one_silence_level
ORDER = ('NO_FILE', 'BAD_INPUT', 'NO_VALUE', 'STALE_VALUE')                              # M:r6_reason_order
WIN = {s['setting']: int(s['window_s']) * US for s in SET if s['scope'] == 'market'}      # M:r8_windows_60_and_300
PRODUCER = [os.path.abspath(__file__), RB.THIS, os.path.abspath(ST.__file__), SETTINGS]
CHECKSUM = (RB.ChecksumError,)


def monday(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:]))
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


def roster(D, forensics=PT.FOR):
    p = os.path.join(forensics, 'knowledge', 'roster', 'ROSTER_%s.csv' % monday(D))
    if not os.path.exists(p):
        return None                                                                       # M:r13_no_roster
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return p, ST.sha16(p), [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in rows]   # M:r13_roster_symbols


def day_of_us(t):
    return datetime.datetime.fromtimestamp(t // US, datetime.timezone.utc).strftime('%Y%m%d')


def rnd4(q):
    k = int(abs(q) * 10000 + Fraction(1, 2))                                              # M:r7_round_once_half_away_4dp
    return Decimal(k if q >= 0 else -k).scaleb(-4)


def median(xs):
    s = sorted(xs); n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2                          # M:r9_median_mean_of_the_two_middle


class Pair:
    """one coin's Binance ticker read for the pair (mark, index) of one row: read(taus) gives the raw read of rules 1 to 4"""

    def __init__(self, rd):
        self.rd = rd; self._ix, self._bad = {}, {}

    def lookup(self, d):
        if d not in self._ix:
            pk = self.rd.pack(d); ix = np.where(pk['has_mark'] & pk['has_index'])[0]                # M:r1_rows_carrying_both
            a = pk['arr'][ix]; o = np.argsort(a, kind='stable'); self._ix[d] = (ix[o], a[o])
        return self._ix[d]

    def bads(self, d):
        if d not in self._bad:
            pk = self.rd.pack(d); b = np.where(pk['bad'])[0]; arr = pk['arr']
            if len(b):
                run = np.maximum.accumulate(np.where(arr > 0, arr, -1)); prev = np.r_[-1, run[:-1]]
                self._bad[d] = (b, np.where(arr > 0, arr, prev)[b])                       # M:r3_no_arrival_with_the_row_before
            else:
                self._bad[d] = (b, b)
        return self._bad[d]

    def read(self, taus):
        """[dict(reason, b (exact Fraction bp), a, dup)] at each tau, without the stale rule"""
        out = []
        for tau in (int(t) for t in taus):
            d = day_of_us(tau); found = None
            for dd in (d, RB.day_before(d)):
                if self.rd.status(dd) in ('NO_FILE', 'BROKEN'):
                    break
                ix, a = self.lookup(dd); j = int(np.searchsorted(a, tau, 'right')) - 1
                if j >= 0:
                    found = (dd, int(ix[j])); break                                       # M:r1_last_row_received_by_tau
            fd = found[0] if found else ''
            touched = [d] if fd == d else [d, RB.day_before(d)]                           # M:r2_files_touched
            sts = [self.rd.status(dd) for dd in touched]; r = dict(reason=None, b=None, a=None, dup=False)
            if 'NO_FILE' in sts:
                r['reason'] = 'NO_FILE'                                                   # M:r2_no_file
            elif 'BROKEN' in sts:
                r['reason'] = 'BAD_INPUT'                                                 # M:r2_broken_file_bad_input
            else:
                row = found[1] if found else None
                for dd in touched:
                    bi, be = self.bads(dd)
                    after = (bi > row) if (row is not None and dd == fd) else np.ones(len(bi), bool)
                    if len(bi) and bool(np.any(after & (be <= tau))):
                        r['reason'] = 'BAD_INPUT'; break                                  # M:r3_bad_row_after_the_value_row
                if r['reason'] is None and found is None:
                    r['reason'] = 'NO_VALUE'                                              # M:r4_no_value
                elif r['reason'] is None:
                    pk = self.rd.pack(fd); sc = pk['meta']['scales']
                    mk = Fraction(int(pk['mark'][row]), 10 ** sc['mark']); ixv = Fraction(int(pk['index'][row]), 10 ** sc['index'])
                    r.update(b=10000 * (mk - ixv) / ixv, a=int(pk['arr'][row]), dup=bool(pk['dup'][row]))   # M:r7_basis_bp_exact
            out.append(r)
        return out


def stale(r, tau):
    if r['reason'] is None and tau - r['a'] > LEVEL_US:
        return dict(r, reason='STALE_VALUE')                                              # M:r5_stale_value
    return r


def coin_job(job):
    """one coin: S01 (and any age) at the points, and its speed over each window (rule 8) at the points, as (reason, q, ka, dup)"""
    coin, sym, points, store, packs, expected = job
    rd = RB.DerivativeTickerReader(coin, store=store or RB.STORE, symbol=sym, packs=packs, expected=expected)   # M:r14_checksum
    V = Pair(rd); pts = np.asarray(points, dtype=np.int64); r0 = V.read(pts); dupf = lambda d: 'DUPLICATE_ROW:%s' % coin if d else ''
    rows = {'S01': [], 'S01.any_age_off': []}
    for k, P in enumerate(int(p) for p in pts):
        for name, r in (('S01', stale(r0[k], P)), ('S01.any_age_off', r0[k])):
            if r['reason']:
                rows[name].append((coin, P, None, P, r['reason'] == 'STALE_VALUE', r['reason'], ''))   # M:r10_empty_no_flag
            else:
                rows[name].append((coin, P, rnd4(r['b']), r['a'], False, None, dupf(r['dup'])))       # M:r7_basis_rounded_once
    sp = {}
    for sid, W in WIN.items():
        rw = V.read(pts - W); L = []
        for k, P in enumerate(int(p) for p in pts):
            a, b = stale(r0[k], P), stale(rw[k], P - W)
            if a['reason'] or b['reason']:
                L.append(((a['reason'] or b['reason']), None, None, False))               # M:r8_reason_of_e_first
            else:
                L.append((None, (a['b'] - b['b']) * 60 * US / W, a['a'], a['dup'] or b['dup']))   # M:r8_speed_per_minute
        sp[sid] = L
    return coin, rows, sp, dict(rd.sources)


def market_row(P, res):
    """res = [(coin, (reason, q, ka, dup))]: (value row, coverage row) at P (rule 9)"""
    vis = [(c, x) for c, x in res if x[0] is None]; left = {c: x[0] for c, x in res if x[0] is not None}
    if not vis:
        rs = set(left.values()); common = rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'     # M:r9_common_reason
        st = bool(left) and all(x == 'STALE_VALUE' for x in left.values())                # M:r9_stale_when_every_reason_stale
        return ('MARKET', P, None, P, st, common, ''), ('MARKET', P, 0, P, False, None, '')
    fl = ['DUPLICATE_ROW:%s' % c for c, x in vis if x[3]] + ['BAD_INPUT:%s' % c for c, x in left.items() if x == 'BAD_INPUT']   # M:r10_market_flags
    return (('MARKET', P, rnd4(median([x[1] for c, x in vis])), max(x[2] for c, x in vis), False, None, ','.join(sorted(fl))),   # M:r9_median_rounded_once
            ('MARKET', P, len(vis), P, False, None, ''))                                  # M:r9_coverage


def _run(D, points, store, packs, forensics, workers, expected):
    ro = roster(D, forensics); pk = os.path.join(packs, RB.PACKDIR) if packs else None
    jobs = [(c, s, points, store, pk, expected) for c, s in (ro[2] if ro else [])]
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = p.map(coin_job, jobs, chunksize=1)
    else:
        got = [coin_job(j) for j in jobs]
    files = {}
    for c, rows, sp, f in got:
        files.update(f)
    if ro:
        files[ro[0]] = ro[1]
    return ro, got, files


def manifest(files):
    text = ''.join(l + '\n' for l in sorted(set('%s@%s' % (os.path.basename(p), h) for p, h in files.items())))
    return text, hashlib.sha256(text.encode()).hexdigest()[:16]


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """every setting at the 1,440 minute ends of D: ({name: [row]}, manifest text)"""
    d0 = RB.d0_us(D); points = [d0 + k * MIN for k in range(1440)]
    ro, got, files = _run(D, points, store, packs, forensics, workers, expected); out = {}
    for c, rows, sp, f in got:
        for name, rs in rows.items():
            out.setdefault(name, []).extend(rs)
    for sid in WIN:
        for k, P in enumerate(points):
            v, cov = market_row(P, [(c, sp[sid][k]) for c, rows, sp, f in got]) if ro else (('MARKET', P, None, P, False, 'NO_ROSTER', ''),) * 2   # M:r13_no_roster_market
            out.setdefault(sid, []).append(v); out.setdefault(sid + '.coverage', []).append(cov)
    return out, manifest(files)[0]


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e for the coin named and the market: ({name: row}, manifest text)"""
    D = day_of_us(e_us); d0 = RB.d0_us(D); m_r = e_us - (e_us - d0) % MIN                 # M:r11_last_full_minute
    ro, got, files = _run(D, [m_r, e_us], store, packs, forensics, workers, expected); out = {}
    if ro is None:
        out['S01'] = (coin, e_us, None, e_us, False, 'NO_ROSTER', '')
        for sid in WIN:
            out[sid] = out[sid + '.coverage'] = ('MARKET', e_us, None, e_us, False, 'NO_ROSTER', '')
        return out, manifest(files)[0]
    for c, rows, sp, f in got:
        if c == coin:
            out['S01'], out['S01.fire_second_off'] = rows['S01'][0], rows['S01'][1]          # M:r11_minute_end_with_e_beside
            out['S01.any_age_off'] = rows['S01.any_age_off'][0]
    for sid in WIN:
        out[sid], out[sid + '.coverage'] = market_row(e_us, [(c, sp[sid][1]) for c, rows, sp, f in got])   # M:r11_speeds_at_the_fire_second
    return out, manifest(files)[0]


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest, by name and sha16; max_staleness 61.0 s"""
    src = [('SOURCE_E3_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
