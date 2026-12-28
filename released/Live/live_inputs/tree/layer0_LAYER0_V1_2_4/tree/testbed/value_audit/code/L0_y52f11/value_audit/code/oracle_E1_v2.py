#!/usr/bin/env python3
"""oracle_E1_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (f4ae259eeb272e2f) with S05's cache kept in the plant
(P['_s5']) instead of a module dict keyed by the plant's id: a later plant could take a freed plant's id and read its values (found by
the checker's self-test: E81 S05 read 0 from another case). STEP 3 (test), T2: THE INDEPENDENT READING OF E1 funding, written from
registers/CARD_E1_V1.md (part 3, rules 1 to 18) and the plant grammar of code/plant_E_v2.py's docstring, never from the producer or a
reader: the answer of any E1 setting (registers/SETTINGS_E1_V1.tsv), for a coin or the market, at m or at a fire, with its flags, stamps and
variants. edges_check_v14.py calls parse() and answer(); flag_states() gives the flag conditions of the market settings (S05, S06).
THE MODEL OF A PLANT is oracle_E2_v1.py's (663ca4746f333cba, imported: the background and planted rows of D-1 and D, their places, the
state a row carries, rules 1 to 6 of a read), with what E1 needs beyond it: (1) funding_timestamp, which E2's model does not carry: a row
carries the last planted fts message at or before its place, else the next settle of its own stamp (every 8 h from 00:00 UTC, every 4 h
with fund4h: the first settle strictly after the stamp less 1 s); (2) the Hyperliquid history of hlbase: on each day D-22 to D-2 not
named by hlhole, a row every 60 s whose rate is 0.0000125 plus the listed deviation of its clock hour (counted from 00:00 of D-22), open
interest 1000, oracle 100; the roster of an earlier week is the plant's roster with hlbase, none without; (3) the carry of a read at the
start of D-1 into D-2's last history row (23:59:00).
READING NOTES (choices the card leaves to the reading): N1 to N3 of oracle_E2_v1; N4 the step of rule 7 is searched over the rows of the
file in their places (arrival, then plant order), a copy of a row right after it; N5 a moment's week is the UTC Monday of its day."""
import datetime
from decimal import Decimal
from fractions import Fraction
import oracle_E2_v1 as E2
US, DAYUS = E2.US, E2.DAYUS; MIN = 60 * US; HOUR = 3600 * US
LEVEL = E2.LEVEL; DEFAULT = Fraction(125, 10 ** 7); K = Fraction('1.4826')
ORDER = ('NO_FILE', 'BAD_INPUT', 'NO_VALUE', 'STALE_VALUE')
D_ABS0 = 1787270400000000          # 00:00 UTC of 21 Aug 2026, the plant's D (plant_A1_v1 DAY)
D_DATE = datetime.date(2026, 8, 21)


def parse(plant):
    rest, hb, holes, bad = [], None, set(), []
    for it in [x.strip() for x in plant.split(';') if x.strip()]:
        f = it.split(':')
        try:
            if f[0] == 'hlbase':
                assert len(f) == 2; hb = [Fraction(Decimal(x)) for x in f[1].split(',')]
            elif f[0] == 'hlhole':
                assert len(f) == 2 and 2 <= int(f[1]) <= 22; holes.add(int(f[1]))
            else:
                rest.append(it)
        except (ValueError, AssertionError, ArithmeticError):
            bad.append(it)
    P = E2.parse('; '.join(rest)); P['hb'] = hb; P['holes'] = holes; P['bad'] = P['bad'] + bad; P['_rows'] = {}
    if holes and not hb:
        P['bad'].append('hlhole without hlbase')
    return P


def dayk(P, tau):
    """k of the day D-k holding the moment tau (us from m)"""
    return -((tau + E2.mclock(P)) // DAYUS)


def dstart_k(P, k):
    return -E2.mclock(P) - k * DAYUS


def absu(P, tau):
    return D_ABS0 + E2.mclock(P) + tau


def roster_at(P, tau):
    """rule 17: the roster of tau's week: the plant's for D's week (21 Aug is a Friday: from D-4), and with hlbase for the earlier weeks"""
    if not P['roster']:
        return None
    k = dayk(P, tau); d = D_DATE - datetime.timedelta(days=k)
    same = (d - datetime.timedelta(days=d.weekday())) == (D_DATE - datetime.timedelta(days=D_DATE.weekday()))
    return P['roster'] if (same or P['hb']) else None


def period(P, c):
    return (4 if c in P['f4h'] else 8) * HOUR


def stamp_of(V):
    if V['kind'] == 'bg':
        return V['a'] - 50_000
    if V['kind'] == 'msg':
        return V['t']
    return stamp_of(V['orig'])


def fts_of(P, c, V):
    """the funding_timestamp (absolute us) a Binance row carries: the last planted fts at or before its place, else its stamp's next settle"""
    ms = [x for x in P['msgs'] if x['coin'] == c and x['v'] == 'B' and 'fts' in x['set'] and (x['a'], x['seq']) <= V['key']]
    if ms:
        x = max(ms, key=lambda y: (y['a'], y['seq']))
        return absu(P, E2.us(x['set']['fts']))
    t = absu(P, stamp_of(V)); p = period(P, c)
    return ((t - US) // p + 1) * p


def read_b(P, c, f, tau, stale=True):
    """rules 1 to 6 of a Binance field (E2's read; funding_timestamp by fts_of): dict(reason, value, a, dup, row, day)"""
    if f != 'fts':
        r = E2.read(P, c, 'B', f, tau, stale)
        d1 = E2.day_of(P, tau); V = E2.carrying(P, c, 'B', f, d1, tau); dd = d1
        if V is None and E2.fstate(P, c, 'B', E2.prev_day(d1)) != 'none':
            dd = E2.prev_day(d1); V = E2.carrying(P, c, 'B', f, dd, tau)
        return dict(r, row=V, day=dd)
    d1 = E2.day_of(P, tau); touched = [d1]; dd = d1
    V = E2.carrying(P, c, 'B', 'fts', d1, tau)
    if V is None:
        dd = E2.prev_day(d1); touched.append(dd)
        V = E2.carrying(P, c, 'B', 'fts', dd, tau) if E2.fstate(P, c, 'B', dd) != 'none' else None
    st = [E2.fstate(P, c, 'B', d) for d in touched]
    out = dict(reason=None, value=None, a=None, dup=False, row=V, day=dd)
    if any(s in ('none', 'part') for s in st):
        return dict(out, reason='NO_FILE')
    if 'broken' in st:
        return dict(out, reason='BAD_INPUT')
    for d in touched:
        for b in E2.planted(P, c, 'B', d):
            if b['kind'] == 'bad' and (V is None or b['key'] > V['key']) and E2.eff_arrival(P, c, 'B', d, b) <= tau:
                return dict(out, reason='BAD_INPUT')
        for x in E2.dup_copies(P, c, 'B', d):
            if x['orig']['kind'] == 'bad' and (V is None or x['key'] > V['key']) and E2.eff_arrival(P, c, 'B', d, x['orig']) <= tau:
                return dict(out, reason='BAD_INPUT')
    if V is None:
        return dict(out, reason='NO_VALUE')
    if stale and tau - V['key'][0] > LEVEL['B']:
        return dict(out, reason='STALE_VALUE', a=V['key'][0])
    return dict(out, value=fts_of(P, c, V), a=V['key'][0], dup=V['kind'] == 'copy')


def file_rows(P, c, d):
    """every row of BTC-like coin c's Binance file of day d in its places: [(key, good, fts or None)] (note N4)"""
    ck = (c, d)
    if ck in P['_rows']:
        return P['_rows'][ck]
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
            has = good and E2.present(P, c, 'B', 'fts', r['key'])
            out.append((r['key'], has, fts_of(P, c, r) if has else None))
    P['_rows'][ck] = out
    return out


def interval(P, c, tau, stale=True):
    """rule 7: dict(reason, hours (Fraction), a) of coin c at tau"""
    r1 = read_b(P, c, 'fts', tau, stale)
    if r1['reason']:
        return dict(reason=r1['reason'], hours=None, a=None, dup=False)
    T1, K1 = r1['value'], r1['row']['key']; d1 = E2.day_of(P, tau)
    days = [r1['day']] + ([E2.prev_day(d1)] if r1['day'] == d1 else [])
    T0 = None
    for i, d in enumerate(days):
        if i > 0:
            s = E2.fstate(P, c, 'B', d)
            if s in ('none', 'part'):
                return dict(reason='NO_FILE', hours=None, a=None, dup=False)
            if s == 'broken':
                return dict(reason='BAD_INPUT', hours=None, a=None, dup=False)
        for key, has, v in reversed(file_rows(P, c, d)):
            if (i > 0 or key < K1) and has and v != T1:
                T0 = v; break
        if T0 is not None:
            break
    if T0 is None:
        return dict(reason='NO_INTERVAL', hours=None, a=None, dup=False)
    if T1 - T0 <= 0:
        return dict(reason='BAD_INPUT', hours=None, a=None, dup=False)
    return dict(reason=None, hours=Fraction(T1 - T0, HOUR), a=r1['a'], dup=r1['dup'])


def hist_value(P, f, a):
    """the value of field f on the history row received at a (hlbase)"""
    if f == 'fr':
        j = (a - dstart_k(P, 22)) // HOUR
        return DEFAULT + P['hb'][j % len(P['hb'])]
    return Fraction({'oi': 1000, 'index': 100, 'mark': 100}[f])


def read_h(P, c, f, tau, stale=True):
    """rules 1 to 6 of a Hyperliquid field, D-22 to D: dict(reason, value (Fraction), a, dup)"""
    k = dayk(P, tau); out = dict(reason=None, value=None, a=None, dup=False)
    if k >= 2:
        if not P['hb'] or k > 22 or k in P['holes'] or c not in (P['roster'] or []):
            return dict(out, reason='NO_FILE')
        ds = dstart_k(P, k); a = ds + ((tau - ds) // MIN) * MIN
        return dict(out, value=hist_value(P, f, a), a=a)
    r = E2.read(P, c, 'H', f, tau, stale)
    if r['reason'] == 'NO_FILE' and k == 1 and P['hb'] and 2 not in P['holes'] and c in (P['roster'] or []) and \
            E2.fstate(P, c, 'H', 'D-1') in ('ok', 'changed') and E2.carrying(P, c, 'H', f, 'D-1', tau) is None:
        for b in E2.planted(P, c, 'H', 'D-1'):
            if b['kind'] == 'bad' and E2.eff_arrival(P, c, 'H', 'D-1', b) <= tau:
                return dict(out, reason='BAD_INPUT')
        a = dstart_k(P, 1) - MIN                                     # 23:59:00 of D-2, the last history row
        if stale and tau - a > LEVEL['H']:
            return dict(out, reason='STALE_VALUE', a=a)
        return dict(out, value=hist_value(P, f, a), a=a)
    if r['reason'] is None:
        r = dict(r, value=Fraction(r['value']))
    return r


def first_reason(rs):
    return min(rs, key=ORDER.index)


def coins_at(P, tau, fields, stale=True):
    """per coin of tau's roster: ('ok', d or rate, w, a, dup) or (reason,)"""
    ro = roster_at(P, tau)
    if ro is None:
        return None
    res = {}
    for c in ro:
        rs = [read_h(P, c, f, tau, stale) for f in fields]
        bad = [r['reason'] for r in rs if r['reason']]
        if bad:
            res[c] = (first_reason(bad),)
        else:
            V = {f: r['value'] for f, r in zip(fields, rs)}
            res[c] = ('ok', V, max(r['a'] for r in rs), any(r['dup'] for r in rs))
    return res


def median(xs):
    s = sorted(xs); n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def market(P, tau, which, stale=True):
    """rules 11 and 12: dict(reason, value (Fraction), ka, stale, cov, flags, res)"""
    res = coins_at(P, tau, ('fr', 'oi', 'index') if which == 'S05' else ('fr',), stale)
    if res is None:
        return dict(reason='NO_ROSTER', value=None, ka=tau, stale=False, cov=0, flags=[], res={})
    vis = [c for c in res if res[c][0] == 'ok']; left = {c: res[c][0] for c in res if res[c][0] != 'ok'}
    if not vis:
        rs = set(left.values())
        return dict(reason=rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY', value=None, ka=tau,
                    stale=bool(left) and all(x == 'STALE_VALUE' for x in left.values()), cov=0, flags=[], res=res)
    fl = sorted(['DUPLICATE_ROW:' + c for c in vis if res[c][3]] + ['BAD_INPUT:' + c for c, x in left.items() if x == 'BAD_INPUT'])
    ka = max(res[c][2] for c in vis)
    if which == 'S06':
        return dict(reason=None, value=median([res[c][1]['fr'] for c in vis]), ka=ka, stale=False, cov=len(vis), flags=fl, res=res)
    pts = sorted((res[c][1]['fr'] - DEFAULT, res[c][1]['oi'] * res[c][1]['index']) for c in vis)
    W = sum(w for d, w in pts)
    if W == 0:
        return dict(reason='ZERO_WEIGHT', value=None, ka=tau, stale=False, cov=len(vis), flags=[], res=res)
    run = 0
    for d, w in pts:
        run += w
        if 2 * run >= W:
            return dict(reason=None, value=d, ka=ka, stale=False, cov=len(vis), flags=fl, res=res)


def round_half_away(q, nd):
    n = q * 10 ** nd; k = int(abs(n) + Fraction(1, 2))
    return Fraction(k if n >= 0 else -k, 10 ** nd)


def canon(q):
    """a finite decimal written exactly, trailing zeros dropped"""
    q = Fraction(q)
    for k in range(40):
        if (q * 10 ** k).denominator == 1:
            s = format(Decimal(int(q * 10 ** k)).scaleb(-k), 'f')
            break
    else:
        raise ValueError('not a finite decimal: %r' % q)
    if '.' in s:
        s = s.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '0', '') else s


def last_hour(P, tau):
    return ((tau + E2.mclock(P)) // HOUR) * HOUR - E2.mclock(P)


def s05_at(P, tau):
    C = P.setdefault('_s5', {})
    if tau not in C:
        C[tau] = market(P, tau, 'S05')
    return C[tau]


def zval(P, e, partial=False):
    """rule 13: dict(reason, z (Fraction, rounded to 4 decimals), ka, stale, flags)"""
    x = s05_at(P, e)
    if x['reason']:
        return dict(reason=x['reason'], z=None, ka=e, stale=x['stale'], flags=[])
    h0 = last_hour(P, e); base = [s05_at(P, h0 - j * HOUR) for j in range(504)]
    vals = [b['value'] for b in base if b['reason'] is None]
    if (len(vals) < 504 and not partial) or not vals:
        return dict(reason='NO_BASELINE', z=None, ka=e, stale=False, flags=[])
    med = median(vals); mad = median([abs(b - med) for b in vals])
    if mad == 0:
        return dict(reason='ZERO_SPREAD', z=None, ka=e, stale=False, flags=[])
    return dict(reason=None, z=round_half_away((x['value'] - med) / (K * mad), 4), ka=x['ka'], stale=False, flags=x['flags'])


def run(P, tau):
    """rule 14: dict(reason, n, ka, stale)"""
    h0 = last_hour(P, tau); z0 = zval(P, h0)
    if z0['reason']:
        return dict(reason=z0['reason'], n=None, ka=tau, stale=z0['stale'])
    if abs(z0['z']) < 2:
        return dict(reason=None, n=0, ka=z0['ka'], stale=False)
    s = 1 if z0['z'] > 0 else -1; n = 0
    for j in range(24):
        z = zval(P, h0 - j * HOUR)
        if z['reason'] or s * z['z'] < 2:
            break
        n += 1
    return dict(reason=None, n=s * n, ka=z0['ka'], stale=False)


def coin_value(P, sid, c, e, any_age=False, own=False):
    """(value string, flags, known_at us, stale) of a coin setting at e"""
    st = not any_age
    if sid in ('S01', 'S02'):
        r = read_b(P, c, 'fr', e, st)
        if r['reason']:
            return 'EMPTY:' + r['reason'], [], e, r['reason'] == 'STALE_VALUE'
        rate = Fraction(r['value']); fl = ['DUPLICATE_ROW:' + c] if r['dup'] else []
        if sid == 'S02':
            return ('LONGS_PAY' if rate > 0 else 'SHORTS_PAY' if rate < 0 else 'NONE'), fl, r['a'], False
        if own:
            return canon(rate), fl, r['a'], False
        iv = interval(P, c, e, st)
        if iv['reason']:
            return 'EMPTY:' + iv['reason'], [], e, iv['reason'] == 'STALE_VALUE'
        fl = ['DUPLICATE_ROW:' + c] if (r['dup'] or iv['dup']) else []
        return canon(round_half_away(rate * 8 / iv['hours'], 10)), fl, max(r['a'], iv['a']), False
    if sid == 'S03':
        r = read_b(P, c, 'fts', e, st)
        if r['reason']:
            return 'EMPTY:' + r['reason'], [], e, r['reason'] == 'STALE_VALUE'
        return str(r['value']), ['DUPLICATE_ROW:' + c] if r['dup'] else [], r['a'], False
    iv = interval(P, c, e, st)
    if iv['reason']:
        return 'EMPTY:' + iv['reason'], [], e, iv['reason'] == 'STALE_VALUE'
    return canon(iv['hours']), ['DUPLICATE_ROW:' + c] if iv['dup'] else [], iv['a'], False


def at_us(at):
    return 0 if at == 'm' else E2.us(at.split('+')[1])


SID = lambda s: s['setting']


def mk_value(P, sid, tau):
    """(value string, flags, ka, stale, cov) of a market setting at tau"""
    if sid in ('S05', 'S06'):
        mk = market(P, tau, sid) if sid == 'S06' else s05_at(P, tau)
        if mk['reason']:
            return 'EMPTY:' + mk['reason'], [], tau, mk['stale'], mk['cov']
        return canon(mk['value']), mk['flags'], mk['ka'], False, mk['cov']
    if sid == 'S07':
        z = zval(P, tau)
        if z['reason']:
            return 'EMPTY:' + z['reason'], [], tau, z['stale'], None
        return canon(z['z']), z['flags'], z['ka'], False, None
    r = run(P, tau)
    if r['reason']:
        return 'EMPTY:' + r['reason'], [], tau, r['stale'], None
    return str(r['n']), [], r['ka'], False, None


def answer(P, s, at='m', coin=None):
    """the answer of setting s (a SETTINGS_E1 row) at 'at' for coin (coin scope; the first roster coin when none) or the market:
    dict(value, flags, known_at (s from m), stale, variants); None when the plant does not parse"""
    if P['bad']:
        return None
    if any(x == 'changed' for x in P['tfile'].values()):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})
    sid = SID(s); x = at_us(at); fire = s['window_ends_at'] == 'fire second'; e = x if fire else 0
    if not P['roster']:
        return dict(value='EMPTY:NO_ROSTER', flags=[], known_at=e / US, stale=False, variants={})
    var = {}
    if s['scope'] == 'market':
        v, fl, ka, st, cov = mk_value(P, sid, e)
        if sid in ('S05', 'S06'):
            var['V-COV'] = str(cov)
        if sid == 'S07':
            zp = zval(P, e, partial=True)
            var['V-PARTIAL'] = ('EMPTY:' + zp['reason']) if zp['reason'] else canon(zp['z'])
        if not fire and at != 'm':
            var['V-FIRE'] = mk_value(P, sid, x)[0]
    else:
        c = coin or P['roster'][0]
        v, fl, ka, st = coin_value(P, sid, c, e)
        if sid == 'S01':
            var['V-ANY_AGE'] = coin_value(P, sid, c, e, any_age=True)[0]
            var['V-OWN'] = coin_value(P, sid, c, e, own=True)[0]
        if not fire and at != 'm':
            var['V-FIRE'] = coin_value(P, sid, c, x)[0]
    return dict(value=v, flags=sorted(fl), known_at=ka / US, stale=st, variants=var)


def flag_states(P, s, at='m'):
    """for EG7: (code, coin, state) of every flag condition of the market settings S05 and S06 at m: counted, left_out or empty"""
    sid = SID(s)
    if sid not in ('S05', 'S06') or not P['roster'] or P['bad'] or any(x == 'changed' for x in P['tfile'].values()):
        return []
    mk = s05_at(P, 0) if sid == 'S05' else market(P, 0, 'S06'); res = mk['res']
    vis = [c for c in res if res[c][0] == 'ok']
    state = lambda c: 'counted' if c in vis else ('left_out' if vis else 'empty')
    out = set()
    for c in res:
        fields = ('fr', 'oi', 'index') if sid == 'S05' else ('fr',)
        if any(read_h(P, c, f, 0, stale=False)['dup'] for f in fields):
            out.add(('DUPLICATE_ROW', c, state(c)))
        if res[c][0] == 'BAD_INPUT':
            out.add(('BAD_INPUT', c, state(c)))
    return sorted(out)
