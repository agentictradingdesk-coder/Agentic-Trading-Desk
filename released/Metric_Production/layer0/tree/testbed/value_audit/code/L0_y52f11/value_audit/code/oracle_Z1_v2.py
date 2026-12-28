#!/usr/bin/env python3
"""oracle_Z1_v2.py (the JUDGE lane F, 4 Oct 2026). PAPER F258. Edition 2 = edition 1 (579625e56cc18de3) with the day of a time before D taken as the floor (edition 1: a Decimal // truncates toward 0, so the hours of D-3 counted for D-2 and a span reaching back into D-1 was read as D). STEP 3 (test): THE INDEPENDENT READING OF Z1 macro_calendar, written from
registers/CARD_Z1_V1.md (rules 1 to 17) and SETTINGS_Z1_V1.tsv only, never from the producer: the answer of any Z1 setting at a moment,
with its flags, stamps (known_at, stale) and variants (V-NOOTHER, V-OWNDAY; at a fire also V-FIRE and V-PREV). edges_check_v14.py calls
parse() and answer(); T3 calls real() and answer_abs() on the raw calendar file, read here apart from the reader.
THE PLANT, items separated by ';', times in seconds relative to the minute end m; day D = 2026-08-21, m = 12:00 unless m:HH:MM:
 m:HH:MM | day:full
 | print:<KIND>:<t>[:<CONFIDENCE>]  a calendar row at m + t (whole seconds), CONFIRMED unless said, named '<KIND> planted'
 | badprint:<KIND>  a REFUSED row with no date, time or utc_ts (a bad row)
 | calfile:<none|changed>  no calendar file; or one row more after its sha16 was taken
 | cover:<D-3|D-2|D-1|D|D+1|D+2|D+3>:<none|23>  that day's funding grid absent, or its 05:00 FUNDING_RESET_1H row missing
 THE GRID (every plant): FUNDING_RESET_1H at every whole hour and FUNDING_RESET_8H at 00:00, 08:00 and 16:00 of D-3 to D+3 unless cover
 says otherwise; no other day holds a row. at: m (the minute end), or fire+<s> (a fire s seconds after m, 0 <= s < 60).
READING NOTES (choices the card leaves to the reading): G1 two planted prints of one kind at one time are a repeated row (the same utc_ts,
event_type and event_name); G2 the spans of rule 11 also decide the flags of rule 13; G3 times are exact Decimals of seconds from 00:00 of
D, a day is floor(t / 86400) (D-1 is -1); G4 S07 and the coverage read only FUNDING_RESET_1H rows that are not bad."""
import math
from decimal import Decimal
CAP = Decimal(172800)                    # the brief's M8 dial: 2,880 minutes
DAY = Decimal(86400)
REL = {'D-3': -3, 'D-2': -2, 'D-1': -1, 'D': 0, 'D+1': 1, 'D+2': 2, 'D+3': 3}
WORDS = ('PRE_FIVE', 'PRE_THIRTY', 'POST_FIFTEEN', 'POST_SIXTY', 'NONE')


def parse(plant):
    P = dict(m='12:00', prints=[], badprints=[], calfile='', cover={}, full=False, bad=[])
    for it in [x.strip() for x in plant.split(';') if x.strip()]:
        f = it.split(':')
        try:
            if f[0] == 'm':
                assert len(f) == 3 and 0 <= int(f[1]) < 24 and 0 <= int(f[2]) < 60; P['m'] = f[1] + ':' + f[2]
            elif f[0] == 'day':
                assert f[1:] == ['full']; P['full'] = True
            elif f[0] == 'print':
                assert len(f) in (3, 4) and f[1]; t = Decimal(f[2]); assert t == t.to_integral_value()
                P['prints'].append(dict(kind=f[1], t=t, conf=f[3] if len(f) > 3 else 'CONFIRMED'))
            elif f[0] == 'badprint':
                assert len(f) == 2 and f[1]; P['badprints'].append(f[1])
            elif f[0] == 'calfile':
                assert len(f) == 2 and f[1] in ('none', 'changed'); P['calfile'] = f[1]
            elif f[0] == 'cover':
                assert len(f) == 3 and f[1] in REL and f[2] in ('none', '23'); P['cover'][f[1]] = f[2]
            else:
                P['bad'].append(it)
        except (IndexError, ValueError, AssertionError, ArithmeticError):
            P['bad'].append(it)
    return P


def mclock(P):
    h, mi = P['m'].split(':')
    return Decimal(int(h) * 3600 + int(mi) * 60)


def rows_of_plant(P):
    """the calendar rows as the card reads them: dict(t, kind, name, conf, bad); t in seconds from 00:00 of D"""
    R = []
    for rel, k in REL.items():
        st = P['cover'].get(rel, '')
        if st == 'none':
            continue
        R += [dict(t=k * DAY + h * 3600, kind='FUNDING_RESET_1H', name='funding 1h planted', conf='DERIVED', bad=False) for h in range(24) if not (st == '23' and h == 5)]
        R += [dict(t=k * DAY + h * 3600, kind='FUNDING_RESET_8H', name='funding 8h planted', conf='DERIVED', bad=False) for h in (0, 8, 16)]
    R += [dict(t=mclock(P) + x['t'], kind=x['kind'], name='%s planted' % x['kind'], conf=x['conf'], bad=False) for x in P['prints']]
    R += [dict(t=None, kind=k, name='refused planted', conf='REFUSED', bad=True) for k in P['badprints']]
    return R


def index(R):
    """the prints (rule 1) with and without OTHER_MACRO, the repeated print rows, and the covered days (rule 10)"""
    seen, rows = set(), []
    for r in R:
        key = (r['t'], r['kind'], r['name'])
        rows.append(dict(r, dup=key in seen)); seen.add(key)
    M = dict(rows=rows)
    for v, drop in (('all', ()), ('noother', ('OTHER_MACRO',))):
        pr = [r for r in rows if not r['bad'] and r['t'] is not None and not r['kind'].startswith('FUNDING_') and r['conf'] != 'REFUSED'
              and r['kind'] not in drop]
        M[v] = dict(first=[r for r in pr if not r['dup']], dups=[r for r in pr if r['dup']])
    hours = {}
    for r in rows:
        if r['kind'] == 'FUNDING_RESET_1H' and not r['bad'] and r['t'] is not None:
            d = dayof(r['t']); hours.setdefault(d, set()).add(r['t'] - d * DAY)
    M['covered'] = {d for d, hs in hours.items() if all(Decimal(h * 3600) in hs for h in range(24))}
    return M


def dayof(t):
    return math.floor(t / DAY)                     # edition 2: floor (edition 1 used //, which a Decimal truncates toward 0 before D)


def touches(a, b, open_at_u, u):
    """the days a span touches: from the day of its first moment (a span open at u starts on u's day) to the day of its last"""
    return range(dayof(u) if open_at_u else dayof(a), dayof(b) + 1)


def kinds(pr, t):
    return '_AND_'.join(sorted({r['kind'] for r in pr if r['t'] == t}))


def nxt(pr, u):
    ts = [r['t'] for r in pr if u < r['t'] <= u + CAP]
    return min(ts) if ts else None


def lst(pr, u):
    ts = [r['t'] for r in pr if u - CAP <= r['t'] <= u]
    return max(ts) if ts else None


def window(pr, u):
    """rule 6: (word, the time of the print that names it)"""
    tn, tl = nxt(pr, u), lst(pr, u)
    cn = tn is not None and tn - u <= 1800
    cl = tl is not None and u - tl <= 3600
    if cn and (not cl or tn - u <= u - tl):
        return ('PRE_FIVE' if tn - u <= 300 else 'PRE_THIRTY'), tn
    if cl:
        return ('POST_FIFTEEN' if u - tl <= 900 else 'POST_SIXTY'), tl
    return 'NONE', None


def compute(M, s, u, noother=False, ownday=False):
    """(value, flags) of the setting s (a SETTINGS_Z1 row) at the moment u (seconds from 00:00 of D); value 'EMPTY:NOT_COVERED' or a string"""
    V = M['noother' if noother else 'all']; pr, dups = V['first'], V['dups']; g = s['given']
    if g == 'not_covered':
        return ('0' if dayof(u) in M['covered'] else '1'), []
    tn, tl = nxt(pr, u), lst(pr, u)
    spans = []                                                                       # (a, b, open at u)
    if g in ('to_next', 'next_kind', 'capped'):
        spans.append((u, tn if tn is not None else u + CAP, True))
    if g in ('since_last', 'last_kind', 'capped'):
        spans.append((tl if tl is not None else u - CAP, u, False))
    if g in ('window', 'event_type', 'n_active', 'flag'):
        back, ahead = Decimal(s['back_s']), Decimal(s['ahead_s'])
        spans.append((u - back, u + ahead, back == 0))
    days = {d for a, b, o in spans for d in touches(a, b, o, u)}
    need = {dayof(u)} if ownday else days
    if any(d not in M['covered'] for d in need):
        return 'EMPTY:NOT_COVERED', []
    fl = sorted({'DUPLICATE_ROW:' + r['kind'] for r in dups for a, b, o in spans if (a < r['t'] if o else a <= r['t']) and r['t'] <= b})
    if g == 'to_next':
        v = str(math.ceil((tn - u) / 60)) if tn is not None else '2880'
    elif g == 'next_kind':
        v = kinds(pr, tn) if tn is not None else 'NONE'
    elif g == 'since_last':
        v = str(math.floor((u - tl) / 60)) if tl is not None else '2880'
    elif g == 'last_kind':
        v = kinds(pr, tl) if tl is not None else 'NONE'
    elif g == 'capped':
        v = {(False, False): 'NONE', (True, False): 'NEXT', (False, True): 'LAST', (True, True): 'BOTH'}[(tn is None, tl is None)]
    elif g == 'window':
        v = window(pr, u)[0]
    elif g == 'event_type':
        w, t = window(pr, u); v = kinds(pr, t) if t is not None else 'NONE'
    elif g == 'n_active':
        v = str(sum(1 for r in pr if u < r['t'] <= u + 1800 or u - 3600 <= r['t'] <= u))
    elif g == 'flag':
        back, ahead = Decimal(s['back_s']), Decimal(s['ahead_s'])
        hit = any(u < r['t'] <= u + ahead for r in pr) if ahead > 0 else any(u - back <= r['t'] <= u for r in pr)
        v = '1' if hit else '0'
    else:
        raise ValueError(g)
    return v, fl


def at_seconds(at):
    return Decimal(0) if at == 'm' else Decimal(at.split('+')[1])


def value_at(M, s, u, has_file, noother=False, ownday=False):
    if not has_file:
        return 'EMPTY:NO_FILE', []                                                   # rule 12
    return compute(M, s, u, noother, ownday)


def answer(P, s, at='m', coin=None):
    """dict(value, flags, known_at (seconds from m), stale, variants) of setting s at 'at'; None when the plant does not parse"""
    if P['bad']:
        return None
    if P['calfile'] == 'changed':
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})   # rule 17
    has = P['calfile'] != 'none'; M = index(rows_of_plant(P)); m = mclock(P); e = m + at_seconds(at)
    mr = e - (e % 60)                                                                  # rule 14: the minute end at or before e
    v, fl = value_at(M, s, mr, has)
    var = {'V-NOOTHER': value_at(M, s, mr, has, noother=True)[0], 'V-OWNDAY': value_at(M, s, mr, has, ownday=True)[0]}   # rule 15
    if at != 'm':
        var['V-FIRE'] = value_at(M, s, e, has)[0]; var['V-PREV'] = value_at(M, s, mr - 60, has)[0]                     # rule 14
    return dict(value=v, flags=[] if v.startswith('EMPTY') else fl, known_at=float(mr - m), stale=False, variants=var)   # rules 13, 16


def real(D, for_root):
    """(has_file, M) of the real calendar FOR/knowledge/MACROCAL_V2.csv, read apart from the reader with the csv module: a row is bad when
    it has not 12 fields, its date + time_utc is not a time, its utc_ts is not that time, or it has no event_type (the card's source
    paragraph); times in seconds from 00:00 of D"""
    import calendar, csv, datetime, os
    d0 = Decimal(calendar.timegm(datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])).timetuple()))
    p = os.path.join(for_root, 'knowledge', 'MACROCAL_V2.csv')
    if not os.path.isfile(p):
        return False, index([])
    R = []
    with open(p, newline='', encoding='utf-8') as fh:
        rd = csv.reader(fh); hdr = next(rd)
        for f in rd:
            r = dict(zip(hdr, f)); bad = len(f) != 12; t = None
            try:
                tt = calendar.timegm(datetime.datetime.strptime(r.get('date', '') + ' ' + r.get('time_utc', ''), '%Y%m%d %H:%M:%S').timetuple())
            except ValueError:
                tt, bad = None, True
            ts = r.get('utc_ts', '').strip()
            if not ts.lstrip('-').isdigit() or tt is None or int(ts) != tt:
                bad = True
            if not r.get('event_type', '').strip():
                bad = True
            if not bad:
                t = Decimal(int(ts)) - d0
            R.append(dict(t=t, kind=r.get('event_type', ''), name=r.get('event_name', ''), conf=r.get('confidence', ''), bad=bad))
    return True, index(R)


def answer_abs(has, M, s, u, noother=False, ownday=False):
    """T3: (value, flags) of setting s at u seconds after 00:00 of the real day"""
    return value_at(M, s, Decimal(u), has, noother, ownday)
