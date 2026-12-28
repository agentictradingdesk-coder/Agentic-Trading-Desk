#!/usr/bin/env python3
"""oracle_Y3_v4.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 = oracle_Y3_v3.py (b178f7d78bab5b43) written from
registers/CARD_Y3_V7.md (rules 20 to 23) and SETTINGS_Y3_V3.tsv only, never from the producer: S22, S23 (REFIRE: the fire's coin's
fires in [e - W, e)), S24 (CROWD: the distinct coins of the fires in [e - 1,800 s, e), the fire's coin among them when it fired earlier),
S25, S26 (PACE: every fire in [e - W, e)), and their variant V-PRESENT (the window [e - W, e]: the fires at e counted), named by the card
(rule 23: S22 to S26); real() keeps each raw row's fid (T3 checks rule 24 against it). The plant grammar is unchanged. Edition 3 follows.
oracle_Y3_v3.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = oracle_Y3_v2.py (6d96f134b37cb02c) on the owner's ruling 5 of 5 Oct 2026 08:50Z (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52 rows 70 and 71, both D: the number leaves its producer), written from registers/CARD_Y3_V5.md and SETTINGS_Y3_V2.tsv only:
the bins (S22, S23, edition 2 rule 12) are gone; nothing else changed. Edition 2's docstring follows.
oracle_Y3_v2.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 2 = oracle_Y3_v1.py (4fec8cdbc30c4035) on the owner's fire-list ruling
(5 Oct 2026, 04:40 UTC), written from registers/CARD_Y3_V3.md (rules 1 to 19) and SETTINGS_Y3_V1.tsv only, never from the producer: the fires
are the engine's CUSUM, CUSUM_W30 and CUSUM_W40 rows of mode EXHAUSTION (rule 1); the replay is never read (rule 17: no V-ENGINE, no replay
refusal); G = 739 s (rule 13); a bad row sits in the list the plant names. The answer of any Y3 setting at a moment, for a fire (coin and side) or
the market minute, with its flags, stamps (known_at, stale) and variants (V-FIRE). edges_check_v14.py calls parse() and answer(); T3 calls real()
and answer_abs() on the raw rows of a real day (the engine's layer2_fires files only).
EDITION 1's docstring follows; where it says the replay is the value, edition 2 reads the engine.
oracle_Y3_v1.py (the JUDGE lane F, 4 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF Y3 other_fires, written from
registers/CARD_Y3_V1.md (rules 1 to 19) and SETTINGS_Y3_V1.tsv only, never from the producer: the answer of any Y3 setting at a moment, for
a fire (coin and side) or the market minute, with its flags, stamps (known_at, stale) and variants (V-ENGINE, V-FIRE). edges_check_v14.py
calls parse() and answer(); T3 calls real() and answer_abs() on the raw rows of a real day.
THE PLANT, items separated by ';', times in seconds relative to the minute end m (exact decimals); day D = 2026-08-21, m = 12:00 unless m:HH:MM:
 roster:A,B | roster:none | m:HH:MM | day:full
 | fire:<id>:<COIN>:<t>:<up|down>[:<EXH|IGN>[:<base|w30|w40>[:<R|E>]]]  a trigger (IGN, base, the replay R unless said; E = the engine,
   whose trigger_type is CUSUM, CUSUM_W30 or CUSUM_W40 by the stream)
 | v2:<COIN>:<t>[:<TYPE>]  an engine row of a V2 type (COIL unless said): seen, never counted
 | bad:<id>:<COIN>:<t>:<nodir|nomode|nocoin|notime>[:<R|E>]  a bad row (the replay R unless said) (notime: its t is not a number; it sits in the file of t's day)
 | dup:<id>  the fire <id> written twice | nofill:<R|E>:<from>:<to>  no filler row stamped in [m + from, m + to]
 | file:<R|E>:<D|D-1>:<none|empty|changed>  none: no file (the replay: no index row either); empty: the header, no row; changed: one row
   more after the index (or the expected list) was taken
 THE FILLER (every plant): the replay holds ZZZ up (IGN, base) at m + 450 + 900 k on D-1 and D; the engine a V2 row (COIL) of ZZZ at
 m + 369.5 + 739 k on D-1 and D. Both are taken out by nofill and by a file that is none or empty.
 at: m (the minute end), or fire+<s> (a fire s seconds after m, 0 <= s < 60). The coin column: <COIN>:<up|down> (ETH:up unless said).
READING NOTES (choices the card leaves to the reading, for step 3): G1 the span of a value for its flags is the span of rule 13 (not the G
before it); G2 a bad row with no valid t flags the values whose span [a, b] touches its file's day; G3 the order of the reasons is
NO_FILE, LIST_SILENT, NO_ROSTER, NO_FIRE; G4 S17 reads no fire (only NO_ROSTER); G5 for S18 and S19 known_at is the latest counted fire of
the window, else as_of; G6 V-FIRE is given for S12 to S16, S20, S21 at a fire (at != m) over [the minute's start, e]; G7 for S15 and S16 the fires counted are those
of the first second (known_at = t_first: the leader is known when it fires)."""
import bisect
from decimal import Decimal, ROUND_HALF_UP, ROUND_CEILING
G_OF = {'R': Decimal(900), 'E': Decimal(739)}                    # card rule 13
CUSUM = {'base': 'CUSUM', 'w30': 'CUSUM_W30', 'w40': 'CUSUM_W40'}
DAY = Decimal(86400)
PRESENT = ('S22', 'S23', 'S24', 'S25', 'S26')                       # card rule 23: V-PRESENT beside these five


def parse(plant):
    P = dict(roster=None, m='12:00', fires=[], v2=[], bads=[], dups=[], nofill=[], files={}, full=False, bad=[])
    for it in [x.strip() for x in plant.split(';') if x.strip()]:
        f = it.split(':')
        try:
            if f[0] == 'roster':
                P['roster'] = [] if f[1] == 'none' else f[1].split(',')
            elif f[0] == 'm':
                P['m'] = f[1] + ':' + f[2]; assert 0 <= int(f[1]) < 24 and 0 <= int(f[2]) < 60 and len(f) == 3
            elif f[0] == 'fire':
                mode = f[5] if len(f) > 5 else 'IGN'; st = f[6] if len(f) > 6 else 'base'; L = f[7] if len(f) > 7 else 'R'
                assert f[4] in ('up', 'down') and mode in ('EXH', 'IGN') and st in CUSUM and L in ('R', 'E') and len(f) <= 8 and f[2]
                P['fires'].append(dict(id=f[1], coin=f[2], t=Decimal(f[3]), side=f[4], mode=mode, stream=st, L=L))
            elif f[0] == 'v2':
                assert len(f) in (3, 4)
                P['v2'].append(dict(coin=f[1], t=Decimal(f[2]), typ=f[3] if len(f) > 3 else 'COIL'))
            elif f[0] == 'bad':
                assert f[4] in ('nodir', 'nomode', 'nocoin', 'notime') and len(f) in (5, 6) and (len(f) == 5 or f[5] in ('R', 'E'))
                P['bads'].append(dict(id=f[1], coin=f[2], t=Decimal(f[3]), why=f[4], L=f[5] if len(f) > 5 else 'R'))
            elif f[0] == 'dup':
                assert len(f) == 2; P['dups'].append(f[1])
            elif f[0] == 'nofill':
                assert f[1] in ('R', 'E') and len(f) == 4; P['nofill'].append((f[1], Decimal(f[2]), Decimal(f[3])))
            elif f[0] == 'file':
                assert f[1] in ('R', 'E') and f[2] in ('D', 'D-1') and f[3] in ('none', 'empty', 'changed') and len(f) == 4
                P['files'][(f[1], f[2])] = f[3]
            elif f[0] == 'day':
                assert f[1] == 'full'; P['full'] = True
            else:
                P['bad'].append(it)
        except (IndexError, ValueError, AssertionError, ArithmeticError):
            P['bad'].append(it)
    if any(d not in [x['id'] for x in P['fires']] for d in P['dups']):
        P['bad'].append('dup of no fire')
    return P


def mclock(P):
    h, mi = P['m'].split(':')
    return Decimal(int(h) * 3600 + int(mi) * 60)


def day_of(P, t):
    """'D-1', 'D' or 'D+1' of a time relative to m"""
    d0 = -mclock(P)
    return 'D-1' if t < d0 else ('D' if t < d0 + DAY else 'D+1')

def present(P, L, day):
    return P['files'].get((L, day)) != 'none'


def index(m):
    """sorted times of the fires, of the bad rows and of the repeats, and the unseen intervals (rule 13), for fast windows"""
    rows = m['rows']; G = m['G']
    fires = sorted([r for r in rows if r['tv'] and r['good'] and not r['dup'] and m['L'] == 'E' and r['typ'] in CUSUM.values() and r['mode'] == 'EXH'], key=lambda r: r['t'])
    m.update(fires=fires, ft=[r['t'] for r in fires])
    b = sorted((r['t'], r['coin']) for r in rows if not r['good'] and r['tv']); m.update(bad_t=[x[0] for x in b], bad_c=[x[1] for x in b])
    m['bad_nt'] = sorted({(r['day'], r['coin']) for r in rows if not r['good'] and not r['tv']})
    d = sorted((r['t'], r['coin']) for r in rows if r['dup']); m.update(dup_t=[x[0] for x in d], dup_c=[x[1] for x in d])
    T = sorted(r['t'] for r in rows if r['tv']); un = []
    if not T:
        un = [(None, None)]
    else:
        un = [(None, T[0])] + [(T[i] + G, T[i + 1]) for i in range(len(T) - 1) if T[i + 1] - T[i] > G] + [(T[-1] + G, None)]
    m['un'] = un
    return m


def build(P):
    """the two lists of a plant as the card reads them: rows (every row with its t, kind and state) and index()"""
    d0 = -mclock(P); lo, hi = d0 - DAY, d0 + DAY
    M = {}
    for L in ('R', 'E'):
        live = {d: present(P, L, d) and P['files'].get((L, d)) != 'empty' for d in ('D-1', 'D')}
        rows = []
        base, step = (Decimal(450), Decimal(900)) if L == 'R' else (Decimal('369.5'), Decimal(739))
        k = int(((lo - base) / step).to_integral_value(rounding='ROUND_FLOOR')) - 1
        while base + k * step < hi:
            t = base + k * step; k += 1
            if t < lo or not live[day_of(P, t)] or any(n[0] == L and n[1] <= t <= n[2] for n in P['nofill']):
                continue
            rows.append(dict(coin='ZZZ', t=t, tv=True, side='up', mode='IGN' if L == 'R' else 'V2', typ='CUSUM' if L == 'R' else 'COIL', good=True, dup=False))
        for f in P['fires']:
            if f['L'] == L:
                r = dict(coin=f['coin'], t=f['t'], tv=True, side=f['side'], mode=f['mode'], typ=CUSUM[f['stream']], good=True, dup=False)
                rows += [r] + [dict(r, dup=True) for d in P['dups'] if d == f['id']]
        if L == 'E':
            rows += [dict(coin=v['coin'], t=v['t'], tv=True, side='up', mode='V2', typ=v['typ'], good=True, dup=False) for v in P['v2']]
        if True:
            rows += [dict(coin='' if b['why'] == 'nocoin' else b['coin'], t=b['t'], tv=b['why'] != 'notime', side='up', mode='IGN', typ='CUSUM',
                          good=False, dup=False) for b in P['bads'] if b['L'] == L]
        for r in rows:
            r['day'] = day_of(P, r['t'])
        rows = [r for r in rows if r['day'] in ('D-1', 'D') and live[r['day']]]
        M[L] = index(dict(L=L, rows=rows, G=G_OF[L]))
    return M


def seen(m, a, b):
    """rule 13: no unseen moment in [a, b]; an unseen interval is open: (x, y)"""
    return not any((x is None or x < b) and (y is None or y > a) for x, y in m['un'])


def nofile(P, L, a, b):
    """rule 14: a day of the span read [a - G, b] with no file (D+1 is never read)"""
    order = ['D-1', 'D', 'D+1']; i, j = order.index(day_of(P, a - G_OF[L])), order.index(day_of(P, b))
    return any(not present(P, L, d) for d in order[i:j + 1] if d != 'D+1')


def flags(P, m, a, b):
    """rule 15: BAD_INPUT and DUPLICATE_ROW of the rows the span [a, b] holds (G1); a bad row with no t: the days [a, b] touches (G2)"""
    i, j = bisect.bisect_left(m['bad_t'], a), bisect.bisect_right(m['bad_t'], b)
    out = {'BAD_INPUT:' + (c or '?') for c in m['bad_c'][i:j]}
    days = {day_of(P, a), day_of(P, b)}
    out |= {'BAD_INPUT:' + (c or '?') for d, c in m['bad_nt'] if d in days}
    i, j = bisect.bisect_left(m['dup_t'], a), bisect.bisect_right(m['dup_t'], b)
    out |= {'DUPLICATE_ROW:' + c for c in m['dup_c'][i:j]}
    return sorted(out)


def inwin(m, a, b, incl=False):
    """the fires stamped in [a, b) (or [a, b] with incl)"""
    i = bisect.bisect_left(m['ft'], a); j = bisect.bisect_right(m['ft'], b) if incl else bisect.bisect_left(m['ft'], b)
    return m['fires'][i:j]


def fmt_s(d):
    return format(d.normalize(), 'f') if d != 0 else '0'


def share(n, N):
    return str((Decimal(n) / Decimal(N)).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP))


def roster_less_btc(P):
    return None if not P['roster'] else [c for c in P['roster'] if c != 'BTC']

def empty(rs, as_of):
    return dict(value='EMPTY:' + rs, flags=[], known_at=as_of, stale=rs == 'LIST_SILENT')


def val(v, fl, fs, as_of):
    return dict(value=v, flags=fl, known_at=max([f['t'] for f in fs], default=as_of), stale=False)


def minute_value(P, m, L, s, a, b, incl, as_of):
    """rule 9 over the fires of [a, b) (V-FIRE: [a, b]): S12 to S16, S20, S21"""
    fs = inwin(m, a, b, incl); k = s['counted']
    if s['side'] in ('up', 'down'):
        fs = [f for f in fs if f['side'] == s['side']]
    fl = flags(P, m, a, b)
    if k == 'fires':
        return val(str(len(fs)), fl, fs, as_of)
    if k == 'coins':
        return val(str(len({f['coin'] for f in fs})), fl, fs, as_of)
    if not fs:
        return empty('NO_FIRE', as_of)
    t0 = min(f['t'] for f in fs)
    if k == 'span':
        return val(fmt_s(max(f['t'] for f in fs) - t0), fl, fs, as_of)
    if k == 'leader':
        return val('_AND_'.join(sorted({f['coin'] for f in fs if f['t'] == t0})), fl, [f for f in fs if f['t'] == t0], as_of)
    if k == 'leader_t':
        return val(fmt_s(t0 - a), fl, [f for f in fs if f['t'] == t0], as_of)
    raise ValueError(k)


def compute(P, M, L, s, e, c, sd, vfire=False, present=False):
    """the value of setting s (a SETTINGS_Y3 row) from list L at the moment e (relative to m) for the fire (c, sd), as the card's rules say"""
    m = M[L]; d0 = -mclock(P); W = s['window']; k = s['counted']
    day0 = d0 if e >= d0 else d0 - DAY
    if s['scope'] == 'minute':
        me = ((mclock(P) + e) // 60) * 60 - mclock(P)                  # rule 16: the minute end at or before e
        if vfire:
            a, b, as_of = e - ((mclock(P) + e) % 60), e, e
        elif W == 'minute':
            a, b, as_of = me - 60, me, me
        elif W == 'week':
            ro = roster_less_btc(P)
            return empty('NO_ROSTER', me) if ro is None else val(str(len(ro)), [], [], me)     # rule 10, G4
        else:
            Wd = Decimal(W); a, b, as_of = me - 60 - Wd, me, me                               # rule 11
        if nofile(P, L, a, b):
            return empty('NO_FILE', as_of)
        if not seen(m, a, b):
            return empty('LIST_SILENT', as_of)
        if k == 'share':
            ro = roster_less_btc(P)
            if ro is None:
                return empty('NO_ROSTER', as_of)
            first = inwin(m, a, a + 60)
            if not first:
                return empty('NO_FIRE', as_of)
            t0 = min(f['t'] for f in first)
            fs = [f for f in inwin(m, t0, t0 + Wd) if f['coin'] in ro]
            return val(share(len({f['coin'] for f in fs}), len(ro)), flags(P, m, a, b), fs, as_of)
        return minute_value(P, m, L, s, a, b, vfire, as_of)
    a = {'day': day0, 'minute_so_far': e - ((mclock(P) + e) % 60)}.get(W) if W in ('day', 'minute_so_far') else e - Decimal(W)
    if nofile(P, L, a, e):
        return empty('NO_FILE', e)
    if not seen(m, a, e):
        return empty('LIST_SILENT', e)
    fl = flags(P, m, a, e); fs = inwin(m, a, e, present)                                    # rule 3: [a, e); rule 23 V-PRESENT: [a, e]
    if s['side'] == 'same':
        fs = [f for f in fs if f['side'] == sd]
    elif s['side'] == 'other':
        fs = [f for f in fs if f['side'] != sd]
    if k == 'fires':
        return val(str(len(fs)), fl, fs, e)
    if k == 'fades':
        fs = [f for f in fs if f['mode'] == 'EXH']; return val(str(len(fs)), fl, fs, e)
    if k == 'coins':
        fs = [f for f in fs if f['coin'] != c]; return val(str(len({f['coin'] for f in fs})), fl, fs, e)
    if k == 'ordinal':
        fs = [f for f in fs if f['coin'] == c]; return val(str(1 + len(fs)), fl, fs, e)
    if k == 'own_fires':
        fs = [f for f in fs if f['coin'] == c]; return val(str(len(fs)), fl, fs, e)          # rule 20: the fire's coin, any side, any window
    if k == 'coins_all':
        return val(str(len({f['coin'] for f in fs})), fl, fs, e)                              # rule 21: distinct coins, the fire's own too (OPEN-11 A)
    if k == 'rank':
        return val(str(1 + len(fs)), fl, fs, e)
    if k == 'before':
        return val(str(len(fs)), fl, fs, e)
    if k == 'secs_since_first':
        return val(fmt_s(e - min(f['t'] for f in fs)) if fs else '0', fl, fs, e)
    if k == 'is_leader':
        return val('0' if fs else '1', fl, fs, e)
    raise ValueError(k)


def at_seconds(at):
    return Decimal(0) if at == 'm' else Decimal(at.split('+')[1])


def side_of(coin):
    c = (coin or 'ETH:up').split(':')
    return c[0], (c[1] if len(c) > 1 else 'up')


def answer(P, s, at='m', coin=None):
    """dict(value, flags, known_at (seconds from m), stale, variants) of setting s at 'at' for the fire named by coin; None when the plant
    does not parse"""
    if P['bad']:
        return None
    if any(v == 'changed' for (L, d), v in P['files'].items() if L == 'E'):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})      # rule 18
    M = build(P); e = at_seconds(at); c, sd = side_of(coin)
    r = compute(P, M, 'E', s, e, c, sd)                                                     # rule 1: the engine's EXHAUSTION list
    var = {}                                                                                # rule 17: the replay never read
    if s['scope'] == 'minute' and s['window'] == 'minute' and at != 'm':
        var['V-FIRE'] = compute(P, M, 'E', s, e, c, sd, vfire=True)['value']                # rule 16, G6
    if s['setting'] in PRESENT:
        var['V-PRESENT'] = compute(P, M, 'E', s, e, c, sd, present=True)['value']           # rule 23
    r = dict(r, known_at=float(r['known_at']), variants=var)
    return r



def num_ok(r):
    """the replay's number fields as the reader's NUM rule: k, px, Sp, Sn, sigma_gate, h_gate, h_ign_gate, last_move_pct numbers, n whole"""
    try:
        ok = all(Decimal(r.get(f, 'x')).is_finite() for f in ('k', 'px', 'Sp', 'Sn', 'sigma_gate', 'h_gate', 'h_ign_gate', 'last_move_pct'))
        n = Decimal(r.get('n', 'x'))
        return ok and n.is_finite() and n == n.to_integral_value()
    except ArithmeticError:
        return False


def _file(p):
    """a file read apart from the reader: a link to the drive (/Volumes/Expansion) is read at ~/mnt/Expansion when the drive is not mounted"""
    import os
    q = p
    for _ in range(8):
        if not os.path.islink(q):
            break
        t = os.readlink(q); q = t if os.path.isabs(t) else os.path.normpath(os.path.join(os.path.dirname(q), t))
        if q.startswith('/Volumes/Expansion') and not os.path.isdir('/Volumes/Expansion'):
            q = os.path.expanduser('~/mnt/Expansion') + q[len('/Volumes/Expansion'):]
    return q if os.path.isfile(q) and not q.endswith('.part') else None


def real(D, for_root):
    """(P, M) of a real day D from the raw files, read apart from the reader (T3): the replay FIRES of D-1 and D named by the chain's index,
    the engine's layer2_fires of D-1 and D, the week's roster; m = 00:00 of D, times in seconds from it"""
    import calendar, csv, datetime, gzip, json, os
    dd = lambda k: (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k))
    d0 = Decimal(calendar.timegm(dd(0).timetuple()))
    ix = {r['day']: r for r in csv.DictReader(open(os.path.join(for_root, 'judge1_20260906/work/_replayprep_lane/vm_tests/finish_chain_20250929_20260920/RECEIPTS.tsv')), delimiter='\t')}
    P = dict(m='00:00', files={}, roster=None, bad=[], fires=[], v2=[], bads=[], dups=[], nofill=[], full=False)
    M = {}
    for L in ('E',):                                                     # rule 17: the replay never read
        rows = []
        for lab, k in (('D-1', -1), ('D', 0)):
            day = dd(k).strftime('%Y%m%d'); lo = Decimal(calendar.timegm(dd(k).timetuple())) - d0
            if L == 'R':
                p = _file(os.path.join(for_root, ix[day]['fires_file'])) if day in ix else None
                lines = list(csv.reader(open(p, newline=''), delimiter='\t')) if p else None
            else:
                ds = os.path.join(os.path.dirname(os.path.abspath(for_root)), 'db', 'data_storage')
                p = _file(os.path.join(ds, 'layer2_fires_%s.jsonl' % day)) or _file(os.path.join(ds, 'layer2_fires_%s.jsonl.gz' % day))
                lines = (gzip.open(p, 'rt') if p.endswith('.gz') else open(p)).read().splitlines() if p else None
            if lines is None:
                P['files'][(L, lab)] = 'none'; continue
            seenf = set()
            for x in (lines[1:] if L == 'R' else lines):
                if L == 'R':
                    r = dict(zip(lines[0], x)); ok = len(x) == len(lines[0])
                    tt = r.get('t_full', '')
                else:
                    try:
                        r = json.loads(x); ok = isinstance(r, dict)
                    except ValueError:
                        r, ok = {}, False
                    tt = str(r.get('t', '')) if ok else ''
                try:
                    t = Decimal(tt) - d0; tv = t.is_finite()
                except ArithmeticError:
                    t, tv = lo, False
                fid = str(r.get('fid') or ''); typ = str(r.get('trigger_type') or '')
                good = ok and tv and lo <= t < lo + DAY and all(str(r.get(f) or '') for f in ('coin', 'mode', 'fid', 'trigger_type')) \
                    and r.get('dir') in ('LONG', 'SHORT') and (L == 'E' or (r.get('stream') in ('base', 'w30', 'w40') and num_ok(r)))
                rows.append(dict(coin=str(r.get('coin') or ''), t=t, tv=tv, side='up' if r.get('dir') == 'LONG' else 'down', fid=fid,
                                 mode={'EXHAUSTION': 'EXH', 'IGNITION': 'IGN'}.get(r.get('mode'), str(r.get('mode'))), typ=typ, good=good,
                                 dup=bool(fid) and fid in seenf, day=lab))
                seenf.add(fid)
        M[L] = index(dict(L=L, rows=rows, G=G_OF[L]))
    mon = dd(-dd(0).weekday()).strftime('%Y%m%d'); rp = os.path.join(for_root, 'knowledge', 'roster', 'ROSTER_%s.csv' % mon)
    if os.path.exists(rp):
        P['roster'] = [r['coin'] for r in csv.DictReader(l for l in open(rp) if not l.startswith('#'))]
    return P, M


def answer_abs(P, M, s, e, coin, side, L='E', present=False):
    """T3: the value of setting s from list L at e seconds after 00:00 of the real day, for the fire (coin, side); present: V-PRESENT"""
    r = compute(P, M, L, s, e, coin, side, present=present)
    return r['value'], r['known_at'], r['stale'], tuple(r['flags'])
