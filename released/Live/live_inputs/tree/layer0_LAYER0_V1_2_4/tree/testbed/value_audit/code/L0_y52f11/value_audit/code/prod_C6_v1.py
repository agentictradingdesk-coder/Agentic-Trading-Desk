#!/usr/bin/env python3
"""prod_C6_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C6 market_motion, written from its card
registers/CARD_C6_V1.md (18 rules, part 3) and its settings registers/SETTINGS_C6_V1.tsv (8 settings). Its rule 1 is C4's rules 1 to 5
(the top in force, the mid, the 30 s known rule, the samples, the files): those lines are taken from the proven prod_C4_v1.py (its top(),
CARD_C4_V2 part 5: T1 53 cases, T3 0 differences), as STEP2_BUILD_SKILL_V2 says (build from proven pieces). It reads only through
prod_reader_book_ticker_v2.py (quotes beside through prod_reader_quotes_v2.py), stamps through prod_stamper_v2.py; no clock, no
randomness, no file written by itself.
  day(D)          every setting at the 1,440 minute ends of D: S01 to S07 for BTC and the market, S08 over the roster, with the variants
                  beside, switched off: <S>.quotes_off (S01 to S06, S08), <S>.mad_off (S03, S04), S06.first_off, S08.ceil_off
  at(e_us, coin)  the read at a moment e: S01 to S06's windows end at e; S07 and S08 give the last full minute with the read at e
                  beside (<S>.fire_second_off)
Both return ({name: [row]} or {name: row}, the source manifest); a row is (BTC or MARKET, as_of_us, value or None, known_at_us, stale,
empty_reason, flags), the value a str rounded once to 6 decimals and written without trailing zeros. S07 heat is built on C7 (not yet
built): every S07 value is empty NO_INPUT (rule 10). Every rule is one line marked '# M:r<n>_<name>'."""
import csv, datetime, hashlib, math, os, sys
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_C4_v1 as C4
BT, ST, PT = C4.BT, C4.ST, C4.PT
US, MIN, DAY, DS = C4.US, C4.MIN, C4.DAY, C4.DS
STALE_S = 30
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_C6_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
SP = {s['setting']: s for s in SET}
BTC_SET = ('S01', 'S02', 'S03', 'S04', 'S05', 'S06')
PRODUCER = [os.path.abspath(__file__), os.path.abspath(C4.__file__), BT.THIS, C4.QT.THIS, os.path.abspath(ST.__file__), SETTINGS]
ZK = 1.4826                                                                                # M:r5_r6_robust_scale


class G6:
    """BTC's whole-second samples on one stream (the arrays of C4.top) and what C6's windows read, aligned to the end E"""

    def __init__(self, T, taus, d0, E):
        self.T, self.taus, self.E = T, taus, E; num = T['num']; n = len(num)
        self.dd = (taus - d0) // DAY
        self.unk = np.concatenate([[0], np.cumsum(~T['known'])])                           # M:r1_every_sample_known
        a, b = num[:-1], num[1:]; ch = (a != b) & (a > 0) & (b > 0)
        r2 = np.zeros(n); q = (b[ch].astype(np.float64) / a[ch].astype(np.float64)).tolist()
        r2[np.flatnonzero(ch) + 1] = [x * x for x in map(math.log, q)]                    # M:r2_returns
        J = E // 60; self.lo0 = lo0 = E - 60 * J + 1; self.J = J
        self.bsum = [math.fsum(x) for x in r2[lo0:E + 1].reshape(J, 60).tolist()]         # M:r2_fsum_blocks
        self.bmax = T['arr'][lo0:E + 1].reshape(J, 60).max(axis=1).tolist()
        self.vc = {}
        self.bad = np.array(T['bads'], dtype=np.int64).reshape(-1, 2)

    def blk(self, i):
        return (i - self.lo0 - 59) // 60                                                  # the block that ends at sample i

    def win(self, i, W):
        lo = i - W; d1, d2 = int(self.dd[lo]), int(self.dd[i]); need = list(range(d1, d2 + 1))
        if int(self.T['fday'][lo]) != d1:
            need = [d1 - 1] + need                                                         # M:r1_c4_rule5_day_before
        if any(not self.T['there'].get(d, False) for d in need):
            return 'NO_FILE'                                                               # M:r1_no_file_first
        if self.unk[i + 1] - self.unk[lo] > 0:
            return 'TOP_HOLE'                                                              # M:r1_top_hole
        return None

    def vel(self, i):
        """vel at the minute-aligned sample i (rules 2 and 3); None when Q is 0"""
        if i not in self.vc:
            u = self.blk(i); q = math.fsum(self.bsum[u - 359:u + 1])                      # M:r2_q_21600
            num = self.T['num']
            self.vc[i] = None if q == 0 else math.log(float(num[i]) / float(num[i - 1800])) / math.sqrt(q * 1800 / 21600)   # M:r3_vel
        return self.vc[i]

    def accel(self, i):
        a, b = self.vel(i), self.vel(i - 1800)
        return None if a is None or b is None else a - b                                   # M:r4_accel

    def ka(self, i, W):
        u = self.blk(i); n = W // 60
        return max(int(self.T['arr'][i - W]), max(self.bmax[u - n + 1:u + 1]))           # M:r14_latest_arrival

    def flagged(self, i, W):
        b = self.bad
        if not len(b):
            return False
        e, s = int(self.taus[i]), int(self.taus[i - W])
        return bool(((b[:, 0] >= s) & (b[:, 0] <= e) & (b[:, 1] <= e)).any())              # M:r15_bad_row


def ev(G, i, sid, mad_only=False, first=False):
    """(value or None, reason or None, known_at, flagged) of S01 to S06 at the sample i of G"""
    W = int(SP[sid]['window_s']); rs = G.win(i, W)
    if rs:
        return None, rs, None, False
    num = G.T['num']
    if sid == 'S01':
        v = G.vel(i)
        if v is None:
            return None, 'NO_MOVE', None, False                                            # M:r3_no_move
        out = C4.r6(v)
    elif sid == 'S02':
        a = G.accel(i)
        if a is None:
            return None, 'NO_MOVE', None, False                                            # M:r4_no_move
        out = C4.r6(a)
    elif sid == 'S03':
        A = [G.accel(i - 60 * k) for k in range(361)]                                      # M:r5_361_samples
        if any(a is None for a in A):
            return None, 'NO_MOVE', None, False
        med = sorted(A)[180]; mad = sorted(abs(a - med) for a in A)[180]                   # M:r5_median_mad
        if mad == 0:
            return None, 'NO_MOVE', None, False
        out = C4.r6((A[0] - med) / (mad if mad_only else ZK * mad))                       # M:r5_robust_z M:r17_mad_beside
    elif sid == 'S04':
        X = [int(num[i - 60 * k]) for k in range(361)]                                     # M:r6_361_samples
        med = sorted(X)[180]; mad = sorted(abs(x - med) for x in X)[180]
        if mad == 0:
            return None, 'NO_MOVE', None, False                                            # M:r6_no_move
        q = float(Fraction(X[0] - med, mad))
        out = C4.r6(q if mad_only else q / ZK)                                             # M:r6_robust_z
    else:
        w = num[i - W:i + 1]; hi, lo = int(w.max()), int(w.min())                          # M:r7_high_low
        if sid == 'S05':
            if hi == lo:
                return None, 'NO_MOVE', None, False                                        # M:r7_no_move
            out = C4.r6q(int(num[i]) - lo, hi - lo)                                        # M:r7_position
        else:
            at = np.flatnonzero(w == lo); j = int(at[0] if first else at[-1])            # M:r8_last_at_low M:r17_first_beside
            out = C4.r6q(W - j, 60)                                                        # M:r8_minutes
    return out, None, G.ka(i, W), G.flagged(i, W)


def row(who, P, r):
    v, rs, ka, fl = r
    if rs is not None:
        return (who, P, None, P, rs == 'TOP_HOLE', rs, '')                                 # M:r14_empty_at_e M:r15_no_flag_empty
    return (who, P, v, ka, False, None, 'BAD_ROW:%s' % who if fl else '')


def btc_rows(Gb, Gq, i, P):
    out = {}
    for sid in BTC_SET:
        out[sid] = row('BTC', P, ev(Gb, i, sid))
        out[sid + '.quotes_off'] = row('BTC', P, ev(Gq, i, sid))                           # M:r17_quotes
        if sid in ('S03', 'S04'):
            out[sid + '.mad_off'] = row('BTC', P, ev(Gb, i, sid, mad_only=True))
        if sid == 'S06':
            out[sid + '.first_off'] = row('BTC', P, ev(Gb, i, sid, first=True))
    return out


def moments(coin, sym, D, taus, store, packs, packs_new, expected):
    """a coin's top at each moment of taus on both streams: {stream: (known with the files, num, arr)} (rule 11 = C4 rules 1, 3, 5)"""
    d0 = BT.d0_us(D); dd = (taus - d0) // DAY; out, src = {}, {}
    for key in ('bt', 'q'):
        T = C4.top(key, coin, sym, D, taus, store, packs, packs_new, expected); src.update(T['sources'])
        th = lambda d: T['there'].get(int(d), False)
        own = np.array([th(d) for d in dd]); prev = np.array([th(d - 1) for d in dd])
        ok = T['known'] & own & np.where(T['fday'] != dd, prev, True)                     # M:r11_known_at_both_moments
        out[key] = (ok, T['num'], T['arr'])
    return out, src


def persist(cols, ks_e, ceil=False):
    """S08 at each minute column of ks_e (ascending, contiguous; the same function for day() and at()): cols = [(order, ok, num,
    arr)] over minute moments 60 s apart, the moment tau - 1 day 1,440 columns before; each coin's stay counted from ks_e[0] - 1,439
    (rules 11 and 12): {k: (value or None, reason or None, known_at)}"""
    k0 = ks_e[0] - 1439; rt, rb, out = {}, {}, {}
    for k in range(k0, ks_e[-1] + 1):
        rk = []
        for o, ok, num, arr in cols:
            if ok[k] and ok[k - 1440]:
                rk.append((-Fraction(int(num[k]), int(num[k - 1440])), o, int(arr[k])))     # M:r11_24h_return
        rk.sort(); n = len(rk); t = (n + 9) // 10 if ceil else n // 10                      # M:r11_tenth_order M:r17_ceil
        top = {o for _, o, _ in rk[:t]}; bot = {o for _, o, _ in rk[n - t:]} if t else set()
        rt = {o: rt.get(o, 0) + 1 for o in top}; rb = {o: rb.get(o, 0) + 1 for o in bot}  # M:r12_consecutive_minute_ends
        if k >= ks_e[0]:
            if n // 10 == 0:
                out[k] = (None, 'FEW_COINS', None)                                         # M:r12_few_coins
            else:
                out[k] = (C4.r6q(min(max(list(rt.values()) + list(rb.values())), 1440), 60), None,
                          max(a for _, _, a in rk))                                        # M:r12_hours_cap_24 M:r14_known_at_e
    return out


def _job(job):
    if job[0] == 'btc':
        _, D, taus, E_list, store, packs, packs_new, expected = job
        d0 = BT.d0_us(D); G, src = {}, {}
        for key in ('bt', 'q'):
            T = C4.top(key, 'BTC', 'BTCUSDT', D, taus, store, packs, packs_new, expected); src.update(T['sources'])
            G[key] = G6(T, taus, d0, len(taus) - 1)
        out = {}
        for i in E_list:
            for name, r in btc_rows(G['bt'], G['q'], i, int(taus[i])).items():
                out.setdefault(name, []).append(r)
        return 'BTC', out, src
    _, coin, sym, o, D, taus, store, packs, packs_new, expected = job
    mm, src = moments(coin, sym, D, taus, store, packs, packs_new, expected)
    return o, mm, src


def _pool(jobs, workers):
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(min(workers, len(jobs))) as p:
            return p.map(_job, jobs, chunksize=1)
    return [_job(j) for j in jobs]


def _s08(got, ks, Ps, out, prefix='S08', fire=None):
    cols = {key: [(o, mm[key][0], mm[key][1], mm[key][2]) for o, mm, s in got] for key in ('bt', 'q')}
    for name, key, ceil in ((prefix, 'bt', False), (prefix + '.quotes_off', 'q', False), (prefix + '.ceil_off', 'bt', True)):
        res = persist(sorted(cols[key]), ks, ceil)
        out.setdefault(name, []).extend(('MARKET', P, v, ka if rs is None else P, False, rs, '') for k, P in zip(ks, Ps) for v, rs, ka in [res[k]])


def day(D, store=None, packs=None, packs_new=None, forensics=PT.FOR, workers=1, expected=None):
    """every setting at the 1,440 minute ends of D: ({name: [row]}, manifest text)"""
    store = store or PT.STORE; packs = packs or PT.PACKS
    d0 = BT.d0_us(D); ro = C4.roster(D, forensics)
    taus = d0 - DAY + US * np.arange(DS + 86_340 + 1, dtype=np.int64)                      # M:r18_minute_ends_of_D
    tm = d0 - 2 * DAY + MIN * np.arange(1, 3 * 1440, dtype=np.int64)                      # minute moments D-2 00:01 to D 23:59
    jobs = [('btc', D, taus, [DS + 60 * k for k in range(1440)], store, packs, packs_new, expected)]
    jobs += [('coin', c, s, o, D, tm, store, packs, packs_new, expected) for o, (c, s) in enumerate(ro[2])] if ro else []
    got = _pool(jobs, workers)
    out, files = dict(got[0][1]), dict(got[0][2])
    Ps = [d0 + MIN * k for k in range(1440)]
    out['S07'] = [('MARKET', P, None, P, False, 'NO_INPUT', '') for P in Ps]              # M:r10_no_input
    if ro is None:
        for n in ('S08', 'S08.quotes_off', 'S08.ceil_off'):
            out[n] = [('MARKET', P, None, P, False, 'NO_ROSTER', '') for P in Ps]          # M:r12_no_roster
    else:
        for o, mm, s in got[1:]:
            files.update(s)
        _s08(got[1:], [2879 + k for k in range(1440)], Ps, out)
    return out, C4.manifest(ro, files)[0]


def at(e_us, coin=None, store=None, packs=None, packs_new=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e: ({name: row}, manifest text)"""
    store = store or PT.STORE; packs = packs or PT.PACKS
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    d0 = BT.d0_us(D); m_r = e_us - (e_us - d0) % MIN                                       # M:r13_last_full_minute
    ro = C4.roster(D, forensics)
    taus = e_us - DAY + US * np.arange(DS + 1, dtype=np.int64)
    back = MIN * np.arange(2879, -1, -1, dtype=np.int64)
    tl = np.concatenate([m_r - back, e_us - back])                                         # the minute moments of m_r and of e
    jobs = [('btc', D, taus, [DS], store, packs, packs_new, expected)]
    jobs += [('coin', c, s, o, D, tl, store, packs, packs_new, expected) for o, (c, s) in enumerate(ro[2])] if ro else []
    got = _pool(jobs, workers)
    out = {k: v[0] for k, v in got[0][1].items()}; files = dict(got[0][2])
    out['S07'] = ('MARKET', m_r, None, m_r, False, 'NO_INPUT', '')                        # M:r10_no_input
    out['S07.fire_second_off'] = ('MARKET', e_us, None, e_us, False, 'NO_INPUT', '')
    if ro is None:
        for n, P in (('S08', m_r), ('S08.quotes_off', m_r), ('S08.ceil_off', m_r), ('S08.fire_second_off', e_us)):
            out[n] = ('MARKET', P, None, P, False, 'NO_ROSTER', '')
    else:
        for o, mm, s in got[1:]:
            files.update(s)
        split = lambda half: [(o, {k: tuple(a[:2880] if half == 0 else a[2880:] for a in mm[k]) for k in mm}, s) for o, mm, s in got[1:]]
        tmp = {}
        _s08(split(0), [2879], [m_r], tmp)
        _s08(split(1), [2879], [e_us], tmp, prefix='F')
        out.update({k: v[0] for k, v in tmp.items() if not k.startswith('F')})
        out['S08.fire_second_off'] = tmp['F'][0]                                           # M:r13_fire_second_beside
    return out, C4.manifest(ro, files)[0]


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row through the stamper; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_C6_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
