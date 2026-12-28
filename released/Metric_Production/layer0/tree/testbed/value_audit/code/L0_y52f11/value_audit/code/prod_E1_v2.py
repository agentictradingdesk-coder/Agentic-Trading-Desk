#!/usr/bin/env python3
"""prod_E1_v2.py (E1F, the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): E1 funding EDITION 2, written from registers/CARD_E1_V2.md
(rules 19 to 22) and registers/SETTINGS_E1_V2.tsv (10 settings). Edition 2 = edition 1 (prod_E1_v1.py b9d01d805c0a25f0, imported whole and
checked by its sha16 at import: S01 to S08, their variants, every rule 1 to 18 and every row of edition 1 are its code, unchanged) with
FAULT E1's fix (the JUDGE's ruling, 5 Oct 2026: the applied rate at a settle = the first rate the feed gives after the settle; the old rule
beside, switched off): per coin on Binance
  S09  the rate Binance applied at the last settle: the funding_rate on the first good row carrying one at or after the step row R0 (the
       first row of the period in force), in R0's file, received by e and at most 60.0 s after the settle (else NO_VALUE, or LATE_RATE
       past 60.0 s), for the coin's own interval, as the file gives it (rules 19, 20; OPEN O8, O9)
  S10  that settle, T0 of rule 7's step into the period in force, microseconds (rule 19; a step received at or before T0 is no settle:
       BAD_INPUT)
  S09.in_force_at_settle_off  edition 1's premise beside: the rate in force at the moment T0 by rules 1 to 6 (rule 21)
S09 and S10 are minute-end settings: at() gives the last full minute end with the value at e beside (.fire_second_off) (rule 22).
  day(D, ...)      edition 1's call and rows, with S09, S09.in_force_at_settle_off and S10 per coin at the 1,440 minute ends
  at(e_us, coin, ...)  edition 1's read at a moment, with S09, S10 (minute end), their .fire_second_off and S09.in_force_at_settle_off
A row is (coin or MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags). Every new rule is one line marked
'# M:r<n>_<name>'. No clock, no randomness, no file written: the same inputs give the same rows."""
import csv, os, sys
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_E1_v1 as V1
import prod_stamper_v2 as ST
WRAPS = ('prod_E1_v1.py', 'b9d01d805c0a25f0')
if ST.sha16(V1.__file__) != WRAPS[1]:
    raise ImportError('%s is %s, not the proven %s' % (WRAPS[0], ST.sha16(V1.__file__), WRAPS[1]))
RB, RH, PT = V1.RB, V1.RH, V1.PT
US, MIN, HOUR = V1.US, V1.MIN, V1.HOUR
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_E1_V2.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
PRODUCER = [os.path.abspath(__file__)] + list(V1.PRODUCER) + [SETTINGS]
CHECKSUM = V1.CHECKSUM
LATE_US = 60 * US                                                                        # M:r20_limit_60s_after_the_settle
NEW = ('S09', 'S09.in_force_at_settle_off', 'S10')


def settle(VB, r, tau):
    """rules 19 and 20 on the staled read r of funding_timestamp at tau: dict(reason, stale, T0, q, ka, dup)"""
    E = lambda rs, st=False: dict(reason=rs, stale=st, T0=None, q=None, ka=None, dup=False)
    if r['reason']:
        return E(r['reason'], r['reason'] == 'STALE_VALUE')                              # M:r19_reason_of_the_T1_read
    fd = r['fd']; ix, a, vals, rs = VB.lookup(fd, 'fts'); j = r['pos']; T1 = int(vals[j]); s0 = int(rs[j])
    if s0 > 0:
        T0, sd, si = int(vals[s0 - 1]), fd, s0                                            # M:r19_step_in_the_file_of_R1
    elif fd == V1.day_of_us(tau):
        dp = RB.day_before(fd); stt = VB.rd.status(dp)
        if stt == 'NO_FILE':
            return E('NO_FILE')                                                           # M:r19_day_before_missing
        if stt == 'BROKEN':
            return E('BAD_INPUT')
        ix2, a2, v2, rs2 = VB.lookup(dp, 'fts'); n = len(v2)
        if n and int(v2[n - 1]) != T1:
            T0, sd, si = int(v2[n - 1]), fd, 0                                            # M:r19_step_is_the_first_row_of_the_day
        elif n and int(rs2[n - 1]) > 0:
            T0, sd, si = int(v2[int(rs2[n - 1]) - 1]), dp, int(rs2[n - 1])               # M:r19_step_in_the_day_before
        else:
            return E('NO_INTERVAL')                                                       # M:r19_no_interval
    else:
        return E('NO_INTERVAL')
    if T1 - T0 <= 0:
        return E('BAD_INPUT')                                                             # M:r19_step_back_not_a_settle
    sx, sa, _, _ = VB.lookup(sd, 'fts'); a0, row0 = int(sa[si]), int(sx[si])
    if a0 <= T0:
        return E('BAD_INPUT')                                                             # M:r19_received_at_or_before_the_settle
    fx, fa, fv, _ = VB.lookup(sd, 'fr'); k = int(np.searchsorted(fa, a0, 'left'))
    while k < len(fa) and int(fa[k]) == a0 and int(fx[k]) < row0:
        k += 1                                                                            # M:r20_first_rate_at_or_after_R0
    lim = min(tau, T0 + LATE_US)
    if k >= len(fa) or int(fa[k]) > lim:
        return E('NO_VALUE' if tau <= T0 + LATE_US else 'LATE_RATE')                      # M:r20_no_value_or_late_rate
    q = Fraction(int(fv[k]), VB.rd.scale(sd, 'fr'))                                       # M:r20_rate_as_given_own_interval
    dup = bool(r['dup']) or bool(VB.rd.pack(sd)['dup'][int(fx[k])])
    return dict(reason=None, stale=False, T0=T0, q=q, ka=max(int(r['a']), int(fa[k])), dup=dup)   # M:r20_known_at_the_later


def settle_rows(coin, VB, pts):
    """S09, S09.in_force_at_settle_off and S10 of one coin at the moments pts (rules 19 to 22)"""
    out = {k: [] for k in NEW}; ft = VB.read('fts', pts); force = {}
    for k, P in enumerate(int(p) for p in pts):
        s = settle(VB, VB.stale(ft[k], P), P)
        if s['reason']:
            for n in NEW:
                out[n].append(V1.crow(coin, P, s['reason'], None, None, [], stale=s['stale']))   # M:r20_one_reading_empty_together
            continue
        fl = ['DUPLICATE_ROW:%s' % coin] if s['dup'] else []                              # M:r22_duplicate_row
        out['S09'].append(V1.crow(coin, P, None, V1.dec(s['q']), s['ka'], fl))
        out['S10'].append(V1.crow(coin, P, None, s['T0'], s['ka'], fl))                   # M:r19_last_settle_as_given
        if s['T0'] not in force:
            force[s['T0']] = VB.stale(VB.read('fr', [s['T0']])[0], s['T0'])               # M:r21_rate_in_force_at_the_settle
        x = force[s['T0']]
        out['S09.in_force_at_settle_off'].append(V1.crow(coin, P, x['reason'], None if x['reason'] else V1.dec(x['q']), x['a'],
                                                         ['DUPLICATE_ROW:%s' % coin] if (not x['reason'] and x['dup']) else []))
    return out


def coin_job(job):
    """edition 1's coin job, with S09, S10 and the variant read on the same Binance reader"""
    coin, sym, D, points, hours, store, hl_store, packs, expected, on_d = job
    pk = lambda sub: os.path.join(packs, sub) if packs else None
    rh = RH.HlDerivativeTickerReader(coin, store=hl_store or RH.STORE, symbol=sym, packs=pk(RH.PACKDIR), expected=expected)
    VH = V1.Venue(rh, 'H'); pts = np.asarray(points, dtype=np.int64); hrs = np.asarray(hours, dtype=np.int64)
    hl = {f: (VH.read(f, pts), VH.read(f, hrs)) for f in ('fr', 'oi', 'index')}
    rows, src = {}, dict(rh.sources)
    if on_d:
        rb = RB.DerivativeTickerReader(coin, store=store or RB.STORE, symbol=sym, packs=pk(RB.PACKDIR), expected=expected)
        VB = V1.Venue(rb, 'B'); rows = V1.coin_rows(coin, VB, pts); rows.update(settle_rows(coin, VB, pts)); src.update(rb.sources)
    return coin, rows, hl, src


def _run(D, points, store, hl_store, packs, forensics, workers, expected):
    """edition 1's _run with this edition's coin job"""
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
    for c, rows, hl, f in got:
        files.update(f)
    G = {c: (rows, hl) for c, rows, hl, f in got}
    s05 = []
    for k, h in enumerate(hours):
        r = ros[V1.day_of_us(h)]
        s05.append(V1.market_at('S05', h, [(c, {f: G[c][1][f][1][k] for f in G[c][1]}) for c, s in r[2]]) if r else
                   dict(reason='NO_ROSTER', q=None, ka=h, stale=False, cov=0, flags=[]))
    for d in days:
        if ros[d]:
            files[ros[d][0]] = ros[d][1]
    return rd, G, V1.Hours(H0, s05), files


def day(D, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """every setting at the 1,440 minute ends of D: ({name: [row]}, manifest text)"""
    d0 = RB.d0_us(D); points = [d0 + k * MIN for k in range(1440)]
    rd, G, Hs, files = _run(D, points, store, hl_store, packs, forensics, workers, expected)
    out = {}
    for c, s in (rd[2] if rd else []):
        for name, rows in G[c][0].items():
            out.setdefault(name, []).extend(rows)
    for k, P in enumerate(points):
        mk = V1.market_rows(rd, G, Hs, k, P) if rd else {n: ('MARKET', P, None, P, False, 'NO_ROSTER', '') for n in
                                                        ('S05', 'S05.coverage', 'S06', 'S06.coverage', 'S07', 'S07.partial_base_off', 'S08')}
        for n, r in mk.items():
            out.setdefault(n, []).append(r)
    return out, V1.manifest(files)[0]


def at(e_us, coin=None, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e for the coin named and the market: ({name: row}, manifest text)"""
    D = V1.day_of_us(e_us); d0 = RB.d0_us(D); m_r = e_us - (e_us - d0) % MIN
    rd, G, Hs, files = _run(D, [m_r, e_us], store, hl_store, packs, forensics, workers, expected)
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
            out[name] = R[name][0]; out[name + '.fire_second_off'] = R[name][1]           # M:r22_minute_end_with_e_beside
        out['S09.in_force_at_settle_off'] = R['S09.in_force_at_settle_off'][0]           # M:r22_variant_of_the_minute_end
    m0, m1 = V1.market_rows(rd, G, Hs, 0, m_r), V1.market_rows(rd, G, Hs, 1, e_us)
    for name in ('S05', 'S06', 'S08'):
        out[name] = m0[name]; out[name + '.fire_second_off'] = m1[name]
    out['S05.coverage'], out['S06.coverage'] = m0['S05.coverage'], m0['S06.coverage']
    out['S07'], out['S07.partial_base_off'] = m1['S07'], m1['S07.partial_base_off']
    return out, V1.manifest(files)[0]


def venue_of(name):
    sid = name.split('.')[0]
    return 'B' if next(s['venue'] for s in SET if s['setting'] == sid) == 'Binance' else 'H'


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row (edition 1's form): the producer stamp names this edition's files"""
    src = [('SOURCE_E1_%s.txt' % D, V1.hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    ms = V1.STALE_S[venue_of(name)]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, ms, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
