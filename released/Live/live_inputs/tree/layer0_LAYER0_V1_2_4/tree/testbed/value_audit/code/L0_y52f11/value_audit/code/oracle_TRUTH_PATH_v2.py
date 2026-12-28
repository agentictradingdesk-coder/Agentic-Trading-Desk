#!/usr/bin/env python3
"""oracle_TRUTH_PATH_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. Edition 2 = edition 1 (08ffade3c1f0870f) whose cache of a coin's
book (book()) was keyed by its planted rows without their kind: a book row and a quotes row of the same fields, in two cases of one
run, shared one key (found by TRUTH_GRADE's E29 against E1). The key now names each row's kind. No reading rule changed.
STEP 3 (test), T2: THE INDEPENDENT READING OF TRUTH_PATH, written from
its card registers/CARD_TRUTH_PATH_V1.md (16 rules) and nothing else: never from the producer. It reads a plant in the grammar of
code/plant_TR_v1.py (its docstring), makes the same book rows from it with its own code, and answers any setting of
SETTINGS_TRUTH_PATH_V1.tsv for the case's fire: value, flags, known_at (seconds after e), stale and the quotes variant (V-QUOTES).
edges_check_v14.py calls parse() and answer(); the readings of TRUTH_GRADE and TRUTH_NET call reading() (the path of one fire, entry and
window, from the plant) and, for T3 on a real day, reading_rows() (the same from the readers' rows, numpy, written apart from the producer).
THE READ-OUT (the EDGES at column): m, a path's close (the value at e + W); p+<s>, the value at e + s; max, min, the highest and the lowest
value of the window; tmax, tmin, the seconds after e when each is first reached (0 when it is the entry's); read+<s>, the call at() at
e + s (empty NOT_YET before the setting's known_at). S01 and S06 have no read-out. The case's fire: the coin column (f1 when empty).
READING NOTES (choices the card does not spell out): the standing moments the silence rule reads are the moments of the good rows, in time
order, from the entry's row on; a fire's days are read when the card says (D; D+1 when e + 240 min is at or after 24:00; D-1 when e is within
30 s after 00:00); a changed file refuses the run when it is a book file of a day read or a file of the list read."""
import bisect, math
from decimal import Decimal
from fractions import Fraction
US = 1_000_000; MIN = 60 * US; DAYUS = 86400 * US
FEE = Fraction(9, 100)                                                      # E1_DIALS_V1.json fee_pp, the owner's 0.09 (card rule 8)
GAP = 30 * US                                                               # the book's normal gap (card rules 7 and 9)
D0 = 1787270400 * US                                                        # 2026-08-21 00:00 UTC, the plants' day D
SET_W = {'S01': 0, 'S02': 60, 'S03': 240, 'S04': 60, 'S05': 240, 'S06': 0}
SET_E = {'S02': 'fade', 'S03': 'fade', 'S04': 'ride', 'S05': 'ride'}


def us(s):
    return int((Decimal(s) * US).to_integral_value())


def parse(plant):
    """the plant -> its items (an independent reading of plant_TR_v1's grammar); bad lists the items that do not parse"""
    P = dict(roster=None, sym={}, m=(12, 0), fires=[], list='positions', lists={}, book=[], quote=[], level=[], stop={}, gap={},
             badbook=[], files={}, bad=[], _c={})
    for it in [x.strip() for x in plant.split(';') if x.strip()]:
        f = it.split(':')
        try:
            k = f[0]
            if k == 'roster':
                P['roster'] = []
                for x in ([] if f[1] == 'none' else f[1].split(',')):
                    c, _, b = x.partition('='); P['roster'].append(c); P['sym'][c] = (b or c) + 'USDT'
            elif k == 'm':
                P['m'] = (int(f[1]), int(f[2])); assert 0 <= P['m'][0] < 24 and 0 <= P['m'][1] < 60
            elif k == 'card':
                assert f[4] in ('LONG', 'SHORT')
                P['fires'].append(dict(id=f[1], coin=f[2], t=us(f[3]), side=1 if f[4] == 'LONG' else -1, list='positions',
                                       res=us(f[5]) if len(f) > 5 else 7200 * US))
            elif k == 'fire':
                assert f[4] in ('up', 'down') and (len(f) < 6 or f[5] in ('EXH', 'IGN')) and (len(f) < 7 or f[6] in ('base', 'w30', 'w40'))
                L = f[7] if len(f) > 7 else 'R'; assert L in ('R', 'E')
                P['fires'].append(dict(id=f[1], coin=f[2], t=us(f[3]), side=-1 if f[4] == 'up' else 1, list='engine' if L == 'E' else 'replay', res=None))
            elif k == 'list':
                assert f[1] in ('positions', 'engine', 'replay'); P['list'] = f[1]
            elif k == 'file' and len(f) == 4:
                assert f[1] in ('P', 'R', 'E') and f[2] in ('D-1', 'D', 'D+1') and f[3] in ('none', 'empty', 'changed'); P['lists'][(f[1], f[2])] = f[3]
            elif k == 'file' and len(f) == 5:
                assert f[2] in ('BT', 'QU') and f[3] in ('D-1', 'D', 'D+1') and f[4] in ('none', 'empty20', 'changed'); P['files'][(f[1], f[2], f[3])] = f[4]
            elif k in ('book', 'quote'):
                P[k].append(dict(coin=f[2], t=us(f[3]), arr=us(f[6]) if len(f) > 6 and f[6] != '' else us(f[3]), bid=Decimal(f[4]), ask=Decimal(f[5])))
            elif k == 'level':
                P['level'].append(dict(coin=f[1], a=us(f[2]), b=us(f[3]), bid=Decimal(f[4]), ask=Decimal(f[5])))
            elif k == 'bookfeed':
                assert f[2] in ('stop', 'gap')
                if f[2] == 'stop':
                    P['stop'][f[1]] = us(f[3])
                else:
                    P['gap'].setdefault(f[1], []).append((us(f[3]), us(f[4])))
            elif k == 'badbook':
                assert f[4] in ('noask', 'nobid', 'crossed'); P['badbook'].append(dict(coin=f[2], t=us(f[3])))
            else:
                P['bad'].append(it)
        except (IndexError, ValueError, AssertionError, ArithmeticError):
            P['bad'].append(it)
    return P


def mmoment(P):
    return D0 + (P['m'][0] * 60 + P['m'][1]) * MIN


_BG = {}                                                                    # the background rows, made once per signature


def background(kind, rel, m, lv, stop, gaps):
    key = (kind, rel, m, tuple((L['a'], L['b'], L['bid'], L['ask']) for L in lv), stop, tuple(gaps))
    if key not in _BG:
        a0 = D0 + rel * DAYUS; out = []
        for x in range(a0, a0 + DAYUS, US):                                # one row a second, received 2 ms late
            if stop is not None and x > m + stop:
                continue
            if any(m + g0 < x < m + g1 for g0, g1 in gaps):
                continue
            bid, ask = Decimal('99.95'), Decimal('100.05')
            for L in lv:
                if m + L['a'] <= x <= m + L['b']:
                    bid, ask = L['bid'], L['ask']
            out.append((x + 2000, x, 0, 0, bid + ask, True))
        _BG[key] = out
    return _BG[key]


def day_rows(P, c, kind, rel):
    """the rows of coin c's file of day D+rel (rel -1, 0, 1) in file order: (arr, t, prio, i, q or None, good); None when no file"""
    how = P['files'].get((c, kind, {-1: 'D-1', 0: 'D', 1: 'D+1'}[rel]))
    if how == 'none':
        return None
    if how == 'empty20':
        return []
    a0 = D0 + rel * DAYUS; m = mmoment(P)
    lv = [L for L in P['level'] if L['coin'] == c]
    stop = P['stop'].get(c) if kind == 'BT' else None; gaps = P['gap'].get(c, []) if kind == 'BT' else []
    out = list(background(kind, rel, m, lv, stop, gaps)); pl = []
    for i, r in enumerate(P['book' if kind == 'BT' else 'quote']):
        if r['coin'] == c and a0 <= m + r['arr'] < a0 + DAYUS:
            ok = r['bid'] > 0 and r['ask'] > 0 and r['bid'] < r['ask']
            pl.append((m + r['arr'], m + r['t'], 1, i, r['bid'] + r['ask'] if ok else None, ok))
    if kind == 'BT':
        for i, r in enumerate(P['badbook']):
            if r['coin'] == c and a0 <= m + r['t'] < a0 + DAYUS:
                pl.append((m + r['t'], m + r['t'], 1, 1000 + i, None, False))
    if pl:
        out = sorted(out + pl, key=lambda r: r[:4])
    return out


_BK = {}


def book(P, c, kind):
    """coin c's three files read as one, in file order, and the in-force steps: (rows, present by rel, steps, step moments, the good
    rows' moments sorted, the bad rows' stamps sorted)"""
    sig = (c, kind, mmoment(P), repr([L for L in P['level'] if L['coin'] == c]), P['stop'].get(c), repr(P['gap'].get(c)),
           repr([(k, r) for k in ('book', 'quote', 'badbook') for r in P[k] if r['coin'] == c]), repr(sorted((k, v) for k, v in P['files'].items() if k[0] == c)))
    if sig not in _BK:
        pres = {}; rows = []
        for rel in (-1, 0, 1):
            dr = day_rows(P, c, kind, rel); pres[rel] = dr is not None
            rows += dr or []
        good = sorted((max(r[0], r[1]), i) for i, r in enumerate(rows) if r[5])
        steps = []; best = -1
        for j, (k, i) in enumerate(good):
            best = max(best, i)
            if j + 1 == len(good) or good[j + 1][0] != k:
                steps.append((k, best))                                    # card rule 5: the last row in file order stands
        _BK[sig] = (rows, pres, steps, [s[0] for s in steps], [k for k, i in good], sorted(r[1] for r in rows if not r[5]))
    return _BK[sig]


def in_force(B, u):
    """the index of the row in force at u, or None"""
    j = bisect.bisect_right(B[3], u) - 1
    return B[2][j][1] if j >= 0 else None


def fire_of(P, coin):
    fs = [f for f in P['fires'] if f['id'] == (coin or (P['fires'][0]['id'] if P['fires'] else None))]
    return fs[0] if fs else None


def needed(e, W):
    """the days (rel to D) a value of window W minutes at e reads (card rule 4)"""
    dd = (e - D0) // DAYUS; a = D0 + dd * DAYUS
    return sorted({dd} | ({dd - 1} if e - a <= GAP else set()) | ({dd + 1} if W and e + W * MIN >= a + DAYUS else set()))


def reading(P, fid, W, kind='BT', sign=None):
    """the path of fire fid over W minutes (W 0: the entry alone) on stream kind: dict(reason, stale, e, q0, states [(moment, q)], flags,
    sign); sign +1 for the fade of a LONG fire, the fire's side unless given"""
    F = fire_of(P, fid); e = mmoment(P) + F['t']; c = F['coin']
    sign = F['side'] if sign is None else sign
    out = dict(reason=None, stale=False, e=e, q0=None, states=[], flags=[], sign=sign, coin=c)
    B = book(P, c, kind); rows, pres, steps, sk, gk, bk = B
    if not all(pres[r] for r in needed(e, W)):
        out['reason'] = 'NO_FILE'; return out                               # card rule 9: NO_FILE first, not stale
    j = in_force(B, e)
    if j is None or e - max(rows[j][0], rows[j][1]) > GAP:
        out.update(reason='FEED_HOLE', stale=True); return out              # card rule 7
    kj = max(rows[j][0], rows[j][1]); end = e + W * MIN
    ks = gk[bisect.bisect_left(gk, kj):bisect.bisect_right(gk, end)]
    if any(b - a > GAP for a, b in zip(ks, ks[1:])) or end - ks[-1] > GAP:
        out.update(reason='FEED_HOLE', stale=True); return out              # card rule 9
    out['q0'] = rows[j][4]
    out['states'] = [(e, rows[j][4])] + [(k, rows[in_force(B, k)][4]) for k in sorted(set(ks)) if e < k <= end]
    if bisect.bisect_right(bk, end) > bisect.bisect_left(bk, e - GAP):
        out['flags'].append('BAD_INPUT:' + c)                              # card rule 12
    if P['roster'] == [] or (P['roster'] is not None and c not in P['roster']):
        out['flags'].append('OFF_ROSTER:' + c)                              # card rule 4 (no roster item: the roster holds the fires' coins)
    return out


def value(R, q):
    """the path's value in points at a state of mid sum q: sign x (q - q0) / q0 x 100 - fee, an exact fraction (card rule 8)"""
    return R['sign'] * Fraction(q - R['q0']) / Fraction(R['q0']) * 100 - FEE


def round6(x):
    """an exact fraction rounded once to 6 decimals, a half away from zero, written without trailing zeros (card rule 11)"""
    n = abs(x.numerator) * 10 ** 6; d = x.denominator
    k, r = divmod(n, d)
    if 2 * r >= d:
        k += 1
    s = Decimal(k) / Decimal(10 ** 6)
    s = -s if x < 0 and k else s
    return dec(s)


def dec(d):
    t = format(d.normalize(), 'f')
    return '0' if t in ('-0', '0') else t


def readout(R, at, W):
    """the read-out of a path reading at 'at' (the EDGES at column)"""
    e = R['e']; st = R['states']
    if at.startswith('p+'):
        u = e + us(at[2:]); vs = [q for k, q in st if k <= u]
        return round6(value(R, vs[-1]))
    if at in ('max', 'min', 'tmax', 'tmin'):
        vals = [(value(R, q), k) for k, q in st]
        best = max(v for v, k in vals) if at in ('max', 'tmax') else min(v for v, k in vals)
        if at in ('max', 'min'):
            return round6(best)
        k = min(k for v, k in vals if v == best)
        return dec(Decimal(k - e) / Decimal(US))
    return round6(value(R, st[-1][1]))                                     # the close: the state in force at e + W


def entry_sign(F, s):
    return F['side'] if SET_E.get(s) != 'ride' else -F['side']             # card rule 3: the ride is the mirror


def one(P, s, at, coin, kind):
    """(value, flags, known_at in seconds after e, stale) of setting s for the case's fire on stream kind"""
    F = fire_of(P, coin); W = SET_W[s]
    e = mmoment(P) + F['t']
    if s == 'S06':
        if F['list'] != 'positions':
            known, v, rs = e, None, 'NO_CARD'                               # card rule 13
        else:
            known, v, rs = e + F['res'], '1', None
    else:
        R = reading(P, F['id'], W, kind, entry_sign(F, s))
        known = e + W * MIN
        if R['reason']:
            v, rs = None, R['reason']
        else:
            v, rs = (dec(R['q0'] / 2) if s == 'S01' else readout(R, at, W)), None
    if at.startswith('read+'):
        ep = e + us(at[5:])
        if ep < known:
            return 'EMPTY:NOT_YET', [], (ep - e) / US, False                 # card rule 14
    if rs:
        return 'EMPTY:' + rs, [], (known - e) / US, rs == 'FEED_HOLE'
    fl = [] if s == 'S06' else sorted(R['flags'])
    return v, fl, (known - e) / US, False


def refused(P):
    """a changed file the run reads (READING NOTES)"""
    cs = {f['coin'] for f in P['fires']}
    rd = set()
    for f in P['fires']:
        rd |= {{-1: 'D-1', 0: 'D', 1: 'D+1'}[r] for r in needed(mmoment(P) + f['t'], 240)}
    book_ch = any(h == 'changed' and c in cs and d in rd for (c, k, d), h in P['files'].items())
    L = {'positions': 'P', 'engine': 'E', 'replay': 'R'}[P['list']]
    list_ch = any(h == 'changed' and l == L and (d == 'D' or (L == 'P' and d == 'D+1')) for (l, d), h in P['lists'].items())
    return book_ch or list_ch


def answer(P, s, at='m', coin=None):
    """the answer of setting s (a SETTINGS_TRUTH_PATH row) at 'at' for the case's fire: dict(value, flags, known_at, stale, variants)"""
    if P['bad']:
        return None
    if refused(P):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})
    sid = s['setting']; at = at or 'm'
    v, fl, ka, stl = one(P, sid, at, coin, 'BT')
    var = {}
    if sid != 'S06':
        var['V-QUOTES'] = one(P, sid, at, coin, 'QU')[0]                     # card rule 15
    return dict(value=v, flags=fl, known_at=ka, stale=stl, variants=var)


# ---------------- T3: the same reading on a real day, from the readers' rows (numpy, written apart from the producer) ----------------
def rows_of(reader, days):
    """the coin's rows of the days (in order) read as one through a reader (prod_reader_book_ticker_v2 or prod_reader_quotes_v2):
    (t, arr, q, good, present: day -> bool); q = bid_px + ask_px, the mid sum in the file's price units"""
    import numpy as np
    T, A, Q, G, pres, pp = [], [], [], [], {}, set()
    for d in days:
        pk = reader.pack(d); pres[d] = pk['meta']['status'] != 'NO_FILE'
        if pk['meta']['status'] == 'OK':
            pp.add(pk['meta']['pp'])
        T.append(pk['t']); A.append(pk['arr']); Q.append(pk['bid_px'] + pk['ask_px']); G.append(~pk['bad'])
        reader.forget(d)
    if len(pp) > 1:
        raise ValueError('two price scales in one read: %s' % sorted(pp))
    cat = lambda xs, dt: np.concatenate(xs).astype(dt) if xs else np.zeros(0, dt)
    return cat(T, np.int64), cat(A, np.int64), cat(Q, np.int64), cat(G, bool), pres


def reading_rows(t, arr, q, good, pres, e, W, sign, coin, off_roster=False):
    """the path of a fire at e over W minutes from real rows: dict(reason, stale, e, q0, sign, K, Q, flags): K the moments of the states
    (e first), Q their mid sums; the in-force row of a moment is the last good row of the file with stamp and arrival at or before it"""
    import numpy as np
    out = dict(reason=None, stale=False, e=e, q0=None, sign=sign, K=None, Q=None, flags=[], coin=coin)
    if not all(pres.values()):
        out['reason'] = 'NO_FILE'; return out
    gi = np.flatnonzero(good); key = np.maximum(t[gi], arr[gi]); qq = q[gi]
    if len(key) and not np.all(key[1:] >= key[:-1]):                       # the general rule: the last row in file order stands
        o = np.argsort(key, kind='stable'); key = key[o]; last = np.maximum.accumulate(o); qq = q[gi][last]
    else:
        last = None
    j = int(np.searchsorted(key, e, side='right')) - 1
    if j < 0 or e - key[j] > GAP:
        out.update(reason='FEED_HOLE', stale=True); return out
    end = e + W * MIN; h = int(np.searchsorted(key, end, side='right'))
    seg = key[j:h]
    if (len(seg) > 1 and int(np.max(np.diff(seg))) > GAP) or end - int(seg[-1]) > GAP:
        out.update(reason='FEED_HOLE', stale=True); return out
    k = key[j + 1:h]; v = qq[j + 1:h]
    keep = np.ones(len(k), bool); keep[:-1] = k[1:] != k[:-1]               # at one moment the last row stands
    K = np.concatenate([[e], k[keep]]).astype(np.int64); Q = np.concatenate([[qq[j]], v[keep]]).astype(np.int64)
    out.update(q0=int(qq[j]), K=K, Q=Q)
    bt = t[~good]
    if np.any((bt >= e - GAP) & (bt <= end)) or np.any(bt < 0):
        out['flags'].append('BAD_INPUT:' + coin)
    if off_roster:
        out['flags'].append('OFF_ROSTER:' + coin)
    return out


def readouts_rows(R, W):
    """T3's read-outs of a real path: the minute values (k = 0 to W), the highest and lowest and when (seconds after e), as strings"""
    import numpy as np
    K, Q, e = R['K'], R['Q'], R['e']; sQ = R['sign'] * Q
    mins = []
    for k in range(W + 1):
        i = int(np.searchsorted(K, e + k * MIN, side='right')) - 1
        mins.append(round6(value(R, int(Q[i]))))
    hi = int(np.argmax(sQ)); lo = int(np.argmin(sQ))                        # argmax gives the first: when first reached
    return dict(mins=mins, max=round6(value(R, int(Q[hi]))), tmax=dec(Decimal(int(K[hi]) - e) / Decimal(US)),
                min=round6(value(R, int(Q[lo]))), tmin=dec(Decimal(int(K[lo]) - e) / Decimal(US)))
