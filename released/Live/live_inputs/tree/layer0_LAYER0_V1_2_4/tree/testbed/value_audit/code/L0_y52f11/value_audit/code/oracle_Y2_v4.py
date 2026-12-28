#!/usr/bin/env python3
"""oracle_Y2_v4.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 = oracle_Y2_v3.py with the plant item of CARD_Y2_V7 E24:
fadew:<id>:<COIN>:<t>:<w30|w40>[:<S01>...] a fade of that window, read as a fade (the window changes no value: rule 2, strictly before tf);
nothing else changed (the fid is the producer's key, rule 17, checked by the prover). Edition 3 follows.
oracle_Y2_v3.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = oracle_Y2_v2.py on the owner's ruling 5 of 5 Oct 2026 08:50Z (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52 rows 1, 26 to 34), written from registers/CARD_Y2_V5.md and SETTINGS_Y2_V2.tsv only:
the done book (rule 13) and S10 to S15 (rules 14 to 16) on Y1 S25 to S28; THE PLANT's fade item carries S25, S26, S27, S28 after S05:
fade:<id>:<COIN>:<t>[:<S01>[:<S04>[:<S05>[:<S25>[:<S26>[:<S27>[:<S28>]]]]]]] (0.5000, 0, 0.0000, 0 unless said; E empty; known at t + 14400 s);
G4: a value that rounds to 0 is 0.0000, never -0.0000. Edition 2 follows.
oracle_Y2_v2.py (the JUDGE lane FL, 5 Oct 2026). EDITION 2 = oracle_Y2_v1.py on the owner's fire-list ruling (5 Oct 2026, 04:40 UTC): the fires are the engine's CUSUM EXHAUSTION triggers, Y1 edition 3's E:<fid> rows (prod_Y1_v2); the replay is never read; Y1's positions beside ('<S>.positions_off') are never read by Y2: the coin column E:<COIN> (the fade F of the engine), from_y1() reads the E rows; from registers/CARD_Y2_V3.md. Edition 1 follows.
oracle_Y2_v1.py (the JUDGE lane F, 5 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF Y2 track_record, written from
registers/CARD_Y2_V1.md (rules 1 to 12) and SETTINGS_Y2_V1.tsv only, never from the producer: the answer of any Y2 setting at a fire or a
moment, with its stamps (known_at, stale). edges_check_v14.py calls parse() and answer(); T3 calls from_y1() and value() on Y1's real rows.
THE PLANT (Y1's rows, the only input of Y2), items separated by ';', times in seconds relative to the minute end m; day D = 2026-08-21,
m = 12:00 unless m:HH:MM:
 m:HH:MM | noinput:<D-1|D>  the caller hands no Y1 rows of that day
 | fade:<id>:<COIN>:<t>[:<S01>[:<S04>[:<S05>]]]  a replayed EXHAUSTION trigger of the coin at m + t, in Y1's rows of its day (D-2 and earlier,
   D+1 and later are not handed in), with Y1's S01 and S04 (1, 0, or E: empty) and S05 (a move, or E); 1, 1 and 0.5000 unless said; S01
   known at t + 1800 s, S04 and S05 at t + 14400 s (Y1 rule 18); the fade with id F is the case's fire
 at: m (the fire F through the day), or fire+<s> (at(): the coin of the coin column X:<COIN> at m + s).
READING NOTES (choices the card leaves to the reading): G1 a fire of D with the D-1 rows missing is NO_INPUT (rule 10: the history needs
both days); G2 S05's known_at is the latest as_of of the S05 rows counted (an empty row's as_of is its end, Y1 rule 18); G3 S09's known_at
is the t of the fade it reads (the fire list's t is known at its t)."""
import math
from decimal import Decimal, ROUND_HALF_UP
DAY = Decimal(86400); Q4 = Decimal('0.0001')
ASOF = {'S01': 1800, 'S04': 14400, 'S05': 14400, 'S25': 14400, 'S26': 14400, 'S27': 14400, 'S28': 14400}


def parse(plant):
    P = dict(m='12:00', fades=[], noinput=set(), bad=[])
    for it in [x.strip() for x in plant.split(';') if x.strip()]:
        f = it.split(':')
        try:
            if f[0] == 'fadew':
                assert len(f) >= 5 and f[4] in ('w30', 'w40'); f = ['fade'] + f[1:4] + f[5:]
            if f[0] == 'm':
                assert len(f) == 3 and 0 <= int(f[1]) < 24 and 0 <= int(f[2]) < 60; P['m'] = f[1] + ':' + f[2]
            elif f[0] == 'noinput':
                assert len(f) == 2 and f[1] in ('D-1', 'D'); P['noinput'].add(-1 if f[1] == 'D-1' else 0)
            elif f[0] == 'fade':
                assert 4 <= len(f) <= 11 and f[2]
                v = f[4:11] + ['1', '1', '0.5000', '0.5000', '0', '0.0000', '0'][len(f) - 4:]
                assert v[0] in ('1', '0', 'E') and v[1] in ('1', '0', 'E') and (v[2] == 'E' or Decimal(v[2]).is_finite())
                assert v[4] in ('1', '0', 'E') and v[6] in ('1', '0', 'E') and all(x == 'E' or Decimal(x).is_finite() for x in (v[3], v[5]))
                P['fades'].append(dict(id=f[1], coin=f[2], t=Decimal(f[3]), S01=None if v[0] == 'E' else int(v[0]),
                                       S04=None if v[1] == 'E' else int(v[1]), S05=None if v[2] == 'E' else Decimal(v[2]),
                                       S25=None if v[3] == 'E' else Decimal(v[3]), S26=None if v[4] == 'E' else int(v[4]),
                                       S27=None if v[5] == 'E' else Decimal(v[5]), S28=None if v[6] == 'E' else int(v[6])))
            else:
                P['bad'].append(it)
        except (IndexError, ValueError, AssertionError, ArithmeticError):
            P['bad'].append(it)
    return P


def mclock(P):
    h, mi = P['m'].split(':')
    return Decimal(int(h) * 3600 + int(mi) * 60)


def dayof(t):
    return math.floor(t / DAY)


def history_of_plant(P):
    """the fades of the days handed in, times in seconds from 00:00 of D: dict(coin, t, S01, S04, S05, asof)"""
    m = mclock(P); H = []
    for x in P['fades']:
        t = m + x['t']
        if dayof(t) in (-1, 0) and dayof(t) not in P['noinput']:
            H.append(dict(coin=x['coin'], t=t, S01=x['S01'], S04=x['S04'], S05=x['S05'], S25=x['S25'], S26=x['S26'], S27=x['S27'], S28=x['S28'], asof={k: t + v for k, v in ASOF.items()}))
    return H


def q(x):
    return str(Decimal(x).quantize(Q4, rounding=ROUND_HALF_UP) + 0)                                   # G4


def value(H, s, tf, coin, missing):
    """dict(value, known_at, stale) of setting s at tf (seconds from 00:00 of D) for the coin; missing = a day of the history not handed in"""
    g, y1 = s['given'], s['y1']
    E = lambda r: dict(value='EMPTY:' + r, known_at=tf, stale=False)
    if missing:
        return E('NO_INPUT')                                                                         # rule 10
    early = [f for f in H if f['t'] < tf]                                                          # rule 2
    pop = [f for f in early if dayof(f['t']) == dayof(tf)] if s['population'] == 'today' else [f for f in early if f['coin'] == coin]
    known = lambda f: f[y1] is not None and f['asof'][y1] <= tf
    V = lambda v, fs: dict(value=v, known_at=max([f['asof'][y1] for f in fs], default=tf), stale=False)
    if g == 'days_since':
        if not pop:
            return E('NO_HISTORY')
        t = max(f['t'] for f in pop)
        return dict(value=q((tf - t) / DAY), known_at=t, stale=False)                               # rule 8
    if g == 'no_path':
        fs = [f for f in pop if f['t'] + 14400 <= tf and f['S05'] is None]
        return V(str(len(fs)), fs)                                                                   # rule 5
    fs = [f for f in pop if known(f)]
    if s.get('book') == 'done':
        fs = [f for f in fs if f['S05'] is not None and f['asof']['S05'] <= tf]                     # rule 13: the done book
    if g == 'count':
        return V(str(len(fs)), fs)
    if g == 'share':
        return V(q(Decimal(sum(f[y1] for f in fs)) / len(fs)), fs) if fs else E('NO_HISTORY')       # rule 3
    if g == 'mean':
        return V(q(sum(f[y1] for f in fs) / len(fs)), fs) if fs else E('NO_HISTORY')                 # rule 4
    if g == 'sum':
        return V(q(sum(f[y1] for f in fs)), fs) if fs else E('NO_HISTORY')                          # rule 15, OPEN-5 A
    if g == 'mean_neg':
        return V(q(-sum(f[y1] for f in fs) / len(fs)), fs) if fs else E('NO_HISTORY')               # rule 15
    if g == 'share_last':
        n = int(s['lookback']); fs = sorted(fs, key=lambda f: f['t'])[-n:]
        return V(q(Decimal(sum(f[y1] for f in fs)) / n), fs) if len(fs) == n else E('SHORT_HISTORY')   # rule 7
    raise ValueError(g)


def answer(P, s, at='m', coin=None):
    """dict(value, flags, known_at (seconds from m), stale, variants); None when the plant does not parse"""
    if P['bad']:
        return None
    m = mclock(P); c = (coin or 'E:ETH').split(':')
    if c[0] == 'X':
        tf = m + (Decimal(at.split('+')[1]) if at != 'm' else 0); who = c[1]
    else:
        F = [x for x in P['fades'] if x['id'] == 'F'][0]; tf = m + F['t']; who = F['coin']
    missing = bool({-1, 0} & P['noinput'])
    r = value(history_of_plant(P), s, tf, who, missing)
    return dict(value=r['value'], flags=[], known_at=float(r['known_at'] - m), stale=r['stale'], variants={})


def from_y1(rows_by_day, D):
    """T3: the history from Y1's real rows ({day: {name: [row]}}): every R row of S15 (its as_of is the fade's t) with S01, S04, S05"""
    import calendar, datetime
    d0 = calendar.timegm(datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])).timetuple()) * 10**6; H = []
    for day, out in rows_by_day.items():
        idx = {k: {r[0]: r for r in out[k]} for k in ('S01', 'S04', 'S05', 'S25', 'S26', 'S27', 'S28')}
        for r in out['S15']:
            if not r[0].startswith('E:'):
                continue
            f = dict(who=r[0], coin=r[0][2:].split('_')[0], t=Decimal(r[1] - d0) / 10**6, asof={})
            for k in ('S01', 'S04', 'S05', 'S25', 'S26', 'S27', 'S28'):
                x = idx[k][r[0]]; f[k] = None if x[2] is None else (Decimal(str(x[2])) if k in ('S05', 'S25', 'S27') else int(x[2])); f['asof'][k] = Decimal(x[1] - d0) / 10**6
            H.append(f)
    return H
