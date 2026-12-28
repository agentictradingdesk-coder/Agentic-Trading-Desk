#!/usr/bin/env python3
"""oracle_E1_v4.py (E1F, the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 3 (test) of E1 edition 2. Edition 4 = edition 3 (oracle_E1_v3.py
596c295b6dbf4664, imported whole and unchanged: parse(), the plant reading of S01 to S08 and real_day()) with S09 and S10 of
registers/CARD_E1_V2.md (rules 19 to 22: the rate Binance applied at the last settle, the first rate the feed gives after it, and that
settle), written from the card only, never from the producer or a reader:
  T2  answer(P, s, at, coin) of S09 and S10 on a plant (edition 3's answer for every other setting), with the variants V-FIRE (the value at
      the fire second) and V-IN_FORCE (S09.in_force_at_settle_off: edition 1's premise, the rate in force at the settle);
  T3  real_settle(D, syms, workers): S09, S10 and S09.in_force_at_settle_off of each symbol at the 1,440 minute ends of D, from the raw
      Tardis files of D, D-1 (and D-2 when a read at the settle needs it), opened, split and judged by edition 3's load(), never by a reader:
      {name: {symbol: {P: (value as shown, empty reason or None, known_at us or None)}}}; history(D, ext): Binance's fundingRate history files
      (extcheck) as {symbol: {settle us: rate string}}.
READING NOTES: N6 a row's place is (arrival, plant order; a copy right after its row) in a plant and (arrival, line) in a real file; N7 the
step row R0 is the first row carrying a funding_timestamp after the row of T0, in that row's file, else the first such row of the next
day's file; N8 the rate row is searched in R0's file only (rule 20)."""
import bisect, os, sys
from decimal import Decimal
from fractions import Fraction
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from oracle_E1_v3 import *                                    # edition 3 whole
import oracle_E1_v3 as V3
import oracle_E2_v1 as E2
LATE_US = 60 * 1_000_000                                      # rule 20 (OPEN O8): 60.0 s after the settle
_answer3 = V3.answer


def rows2(P, c, d):
    """every row of coin c's Binance file of day d in its places: [dict(key, a, good, fts or None, fr Fraction or None, copy)]"""
    C = P.setdefault('_rows2', {})
    if (c, d) in C:
        return C[(c, d)]
    out = []
    if E2.fstate(P, c, 'B', d) in ('ok', 'changed'):
        rows = []
        if c in (P['roster'] or []):
            ds = E2.dstart(P, d)
            for k in range(86400):
                a = ds + 50_000 + k * US
                if not E2.removed(P, c, 'B', a):
                    rows.append(dict(kind='bg', key=(a, 0), a=a))
        rows += E2.planted(P, c, 'B', d) + E2.dup_copies(P, c, 'B', d)
        rows.sort(key=lambda r: r['key'])
        for r in rows:
            good = r['kind'] != 'bad' and not (r['kind'] == 'copy' and r['orig']['kind'] == 'bad')
            hf = good and E2.present(P, c, 'B', 'fts', r['key']); hr = good and E2.present(P, c, 'B', 'fr', r['key'])
            out.append(dict(key=r['key'], a=r['key'][0], good=good, fts=fts_of(P, c, r) if hf else None,
                            fr=Fraction(Decimal(E2.state(P, c, 'B', 'fr', r['key']))) if hr else None, copy=r['kind'] == 'copy'))
    C[(c, d)] = out
    return out


def settle_plant(P, c, tau):
    """rules 19 and 20 on a plant: dict(reason, stale, T0 (absolute us), rate (Fraction), ka (us from m), dup)"""
    out = dict(reason=None, stale=False, T0=None, rate=None, ka=None, dup=False)
    r1 = read_b(P, c, 'fts', tau)
    if r1['reason']:
        return dict(out, reason=r1['reason'], stale=r1['reason'] == 'STALE_VALUE')
    T1, K1 = r1['value'], r1['row']['key']; d1 = E2.day_of(P, tau)
    days = [r1['day']] + ([E2.prev_day(d1)] if r1['day'] == d1 else [])
    hit = None
    for i, d in enumerate(days):
        if i > 0:
            s = E2.fstate(P, c, 'B', d)
            if s in ('none', 'part'):
                return dict(out, reason='NO_FILE')
            if s == 'broken':
                return dict(out, reason='BAD_INPUT')
        R = rows2(P, c, d)
        for j in range(len(R) - 1, -1, -1):
            if (i > 0 or R[j]['key'] < K1) and R[j]['fts'] is not None and R[j]['fts'] != T1:
                hit = (d, j); break
        if hit:
            break
    if hit is None:
        return dict(out, reason='NO_INTERVAL')
    d, j = hit; T0 = rows2(P, c, d)[j]['fts']
    if T1 <= T0:
        return dict(out, reason='BAD_INPUT')
    R = rows2(P, c, d); k = next((x for x in range(j + 1, len(R)) if R[x]['fts'] is not None), None)
    if k is None:
        d = 'D' if d == 'D-1' else None; R = rows2(P, c, d) if d else []
        k = next((x for x in range(len(R)) if R[x]['fts'] is not None), None)
    R0 = R[k]
    if absu(P, R0['a']) <= T0:
        return dict(out, reason='BAD_INPUT')
    t0 = T0 - absu(P, 0); lim = min(tau, t0 + LATE_US)
    rr = next((x for x in R[k:] if x['fr'] is not None), None)                       # the first rate at or after R0, in R0's file
    if rr is None or rr['a'] > lim:
        return dict(out, reason='NO_VALUE' if tau <= t0 + LATE_US else 'LATE_RATE')
    return dict(out, T0=T0, rate=rr['fr'], ka=max(r1['a'], rr['a']), dup=r1['dup'] or rr['copy'])


def settle_value(P, sid, c, tau):
    """(value string, flags, known_at us, stale) of S09 or S10 at tau (rules 19, 20 and 22)"""
    r = settle_plant(P, c, tau)
    if r['reason']:
        return 'EMPTY:' + r['reason'], [], tau, r['stale']
    v = canon(r['rate']) if sid == 'S09' else str(r['T0'])
    return v, (['DUPLICATE_ROW:' + c] if r['dup'] else []), r['ka'], False


def in_force(P, c, tau):
    """rule 21: S09.in_force_at_settle_off at tau, as shown"""
    r = settle_plant(P, c, tau)
    if r['reason']:
        return 'EMPTY:' + r['reason']
    x = read_b(P, c, 'fr', r['T0'] - absu(P, 0))
    return ('EMPTY:' + x['reason']) if x['reason'] else canon(Fraction(x['value']))


def answer(P, s, at='m', coin=None):
    """edition 3's answer for S01 to S08; S09 and S10 by rules 19 to 22 (minute-end settings: at a fire the last full minute end, the
    fire second beside)"""
    sid = SID(s)
    if sid not in ('S09', 'S10'):
        return _answer3(P, s, at, coin)
    if P['bad']:
        return None
    if any(x == 'changed' for x in P['tfile'].values()):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})
    x = at_us(at); e = 0
    if not P['roster']:
        return dict(value='EMPTY:NO_ROSTER', flags=[], known_at=0.0, stale=False, variants={})
    c = coin or P['roster'][0]
    v, fl, ka, st = settle_value(P, sid, c, e); var = {}
    if sid == 'S09':
        var['V-IN_FORCE'] = in_force(P, c, e)
    if at != 'm':
        var['V-FIRE'] = settle_value(P, sid, c, x)[0]
    return dict(value=v, flags=sorted(fl), known_at=ka / US, stale=st, variants=var)


# ------------------------------------------------------------------ T3: the raw files of a real day
def _rows_joint(F):
    """the good rows of a loaded file carrying fts, and those carrying fr, each sorted by (arrival, line)"""
    return F['rows']['fts'], F['rows']['fr']


def _tail_fr(sym, D):
    G = load('B', sym, D, ('fr', 'fts'))
    return tail_of(G, ('fr', 'fts'))


def settle_real(sym, D, F, G, tg, P, cache):
    """rules 19 and 20 at minute end P from the loaded files F (D) and G (D-1): (reason, stale, T0, rate Fraction, ka, dup, T0 file)"""
    raw = read_one(F, 'fts', P); rt = stalecut(resolve(raw, tg, 'fts'), P, LV['B'])
    if rt[0] != 'VAL':
        return (rt[0], rt[0] == 'STALE_VALUE', None, None, None, False)
    T1 = rt[1]; ff = F['rows']['fts']; gf = G['rows']['fts']
    if raw[0] == 'VAL':
        j = bisect.bisect_right(F['arrs']['fts'], P) - 1; i = j
        while i >= 0 and int(ff[i][2]) == T1:
            i -= 1
        if i >= 0:
            T0, r0 = int(ff[i][2]), ('D', i + 1)
        elif G['status'] == 'NO_FILE':
            return ('NO_FILE', False, None, None, None, False)
        elif G['status'] == 'BROKEN':
            return ('BAD_INPUT', False, None, None, None, False)
        else:
            i = len(gf) - 1
            while i >= 0 and int(gf[i][2]) == T1:
                i -= 1
            if i < 0:
                return ('NO_INTERVAL', False, None, None, None, False)
            T0 = int(gf[i][2]); r0 = ('D-1', i + 1) if i + 1 < len(gf) else ('D', 0)
    else:
        i = len(gf) - 1
        while i >= 0 and int(gf[i][2]) == T1:
            i -= 1
        if i < 0:
            return ('NO_INTERVAL', False, None, None, None, False)
        T0, r0 = int(gf[i][2]), ('D-1', i + 1)
    if T1 <= T0:
        return ('BAD_INPUT', False, None, None, None, False)
    FF = F if r0[0] == 'D' else G; a0, l0 = FF['rows']['fts'][r0[1]][0], FF['rows']['fts'][r0[1]][1]
    if a0 <= T0:
        return ('BAD_INPUT', False, None, None, None, False)
    fr = FF['rows']['fr']; keys = cache.setdefault(r0[0], [(x[0], x[1]) for x in fr])
    k = bisect.bisect_left(keys, (a0, l0)); lim = min(P, T0 + LATE_US)
    if k >= len(fr) or fr[k][0] > lim:
        return ('NO_VALUE' if P <= T0 + LATE_US else 'LATE_RATE', False, None, None, None, False)
    return (None, False, T0, Fraction(Decimal(fr[k][2])), max(rt[2], fr[k][0]), bool(rt[3]) or bool(fr[k][3]))


def _settle_job(job):
    """one symbol of a real day: S09, S10 and S09.in_force_at_settle_off at the 1,440 minute ends"""
    sym, D = job; Dp = dshift(D, -1); F = load('B', sym, D, ('fr', 'fts')); G = load('B', sym, Dp, ('fr', 'fts'))
    tg = tail_of(G, ('fr', 'fts')); d0 = d0us(D); cache = {}; tails = {}
    o = {'S09': {}, 'S10': {}, 'S09.in_force_at_settle_off': {}}
    for k in range(1440):
        P = d0 + k * MIN_US
        rs, st, T0, rate, ka, dup = settle_real(sym, D, F, G, tg, P, cache)
        if rs:
            for n in o:
                o[n][P] = ('EMPTY:' + rs, rs, None)
            continue
        o['S09'][P] = (canon(rate), None, ka); o['S10'][P] = (str(T0), None, ka)
        dT = dname(T0)
        if dT == D:
            x = stalecut(resolve(read_one(F, 'fr', T0), tg, 'fr'), T0, LV['B'])
        elif dT == Dp:
            if Dp not in tails:
                tails[Dp] = tail_of(load('B', sym, dshift(Dp, -1), ('fr', 'fts')), ('fr', 'fts'))
            x = stalecut(resolve(read_one(G, 'fr', T0), tails[Dp], 'fr'), T0, LV['B'])
        else:
            raise RuntimeError('a settle %d before D-1 at %d' % (T0, P))
        o['S09.in_force_at_settle_off'][P] = (canon(x[1]), None, x[2]) if x[0] == 'VAL' else ('EMPTY:' + x[0], x[0], None)
    return sym, o, dict(D=F['status'], Dp=G['status'])


def real_settle(D, syms, workers=1):
    """{name: {symbol: {P: (value as shown, reason or None, known_at or None)}}} and the file states, for the symbols named"""
    jobs = [(s, D) for s in syms]
    if workers > 1:
        with Pool(workers) as p:
            got = p.map(_settle_job, jobs, chunksize=1)
    else:
        got = [_settle_job(j) for j in jobs]
    out = {'S09': {}, 'S10': {}, 'S09.in_force_at_settle_off': {}}; st = {}
    for sym, o, s in got:
        for n in out:
            out[n][sym] = o[n]
        st[sym] = s
    return out, st


def history(ext, syms):
    """Binance's fundingRate history (the extcheck JSON files under ext/<day>/funding/<SYM>_<day>.json): {symbol: {settle us: rate}}"""
    import glob, json
    out = {}
    for s in syms:
        for f in sorted(glob.glob(os.path.join(ext, '*', 'funding', '%s_*.json' % s))):
            for r in json.load(open(f)):
                k = (int(r['fundingTime']) // 1000) * 1000000; v = r['fundingRate']
                if k in out.setdefault(s, {}) and Decimal(out[s][k]) != Decimal(v):
                    raise ValueError('two rates for %s at %d' % (s, k))
                out[s][k] = v
    return out


if __name__ == '__main__':
    D = sys.argv[1]; syms = sys.argv[2].split(','); w = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    o, st = real_settle(D, syms, w)
    for n in o:
        for s in syms:
            vals = o[n][s]; print(n, s, 'values', sum(1 for v in vals.values() if v[1] is None), 'empty', sum(1 for v in vals.values() if v[1]),
                                  sorted(set(v[0] for v in vals.values()))[:6])
