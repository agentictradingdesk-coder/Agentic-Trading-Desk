#!/usr/bin/env python3
"""oracle_Z2_v2.py (edition 2: Z2S for the JUDGE, 5 Oct 2026, board item 1m; edition 1 oracle_Z2_v1.py d45096b41be89386 by the JUDGE lane F,
4 Oct 2026). PAPER F258. EDITION 2, THE STAMP OF S05 (CARD_Z2_V3.md rule 13, edition 3 of the card): S05, never empty, is known when its batch
s_u became readable (s_u + 900 s; V-LAG30 the variant's own batch + 1,800 s), as every other value; edition 1 read it at the minute end u,
the same reading as the producer's edition 1, so neither the cases nor T3 could see it. answer() also gives known_at_lag30, the known_at of
the V-LAG30 row (seconds from m), for the cases' stamp key of that name. Nothing else changed.
STEP 3 (test): THE INDEPENDENT READING OF Z2 news_flow, written from
registers/CARD_Z2_V3.md (rules 1 to 14) and SETTINGS_Z2_V1.tsv only, never from the producer: the answer of any Z2 setting at a moment, with
its flags, stamps (known_at, stale) and the variant V-LAG30. edges_check_v14.py calls parse() and answer(); T3 calls real() and answer_abs()
on the raw GDELT files of a real day, read here apart from the reader.
THE PLANT, items separated by ';', times in seconds relative to the minute end m; day D = 2026-08-21, m = 12:00 unless m:HH:MM:
 m:HH:MM | day:full
 | gkgn:<s>:<n>[:<crypto>]  the stamp at m + s holds n rows (tone 1), the first <crypto> with the theme ECON_BITCOIN
 | gkg:<s>:<tone,tone,..>[:<crypto>]  the stamp holds one row per tone (the first value of V1.5TONE as written)
 | manifest:<s>:<OK|MISSING|BADZIP|ABSENT>  the stamp's manifest line (MISSING, BADZIP: the stamp holds no row; ABSENT: no line, rows kept)
 | gbad:<s>:<notone|fields>  one more row in the stamp: its tone not a number, or 26 fields | gdup:<s>  the stamp's first row twice
 | gfile:<D-2|D-1|D>:<none|empty|changed>  the day file missing (and no manifest line of that day), 0 bytes (every stamp OK with 0 rows),
   or one row more after the expected list was taken
 THE DEFAULT (every plant): every stamp of D-2, D-1 and D holds 10 rows when its index in the day (0 to 95) is even and 11 when odd, tone 1,
 no ECON_BITCOIN, OK in the manifest. No other day holds a file. at: m, or fire+<s> (0 <= s < 60).
READING NOTES (choices the card leaves to the reading): G1 the order of S04's reasons: NO_FILE (s_u's day), STAMP_MISSING, NO_FILE (a
baseline stamp's day), BASELINE_HOLE, FLAT; G2 an empty value's known_at is as_of (the card's rule 13 since edition 3); G3 the deviation and the z are computed in Decimal to
60 digits before the one rounding; G4 a stamp's crypto rows and tones are those of its counted rows (a repeated row once, no bad row)."""
import math
from decimal import Decimal, ROUND_HALF_UP, localcontext
STAMP = Decimal(900); DAY = Decimal(86400)
REL = {'D-2': -2, 'D-1': -1, 'D': 0}
LAGS = {'value': Decimal(900), 'V-LAG30': Decimal(1800)}


def parse(plant):
    P = dict(m='12:00', full=False, gkg={}, manifest={}, gbad=[], gdup=set(), gfile={}, bad=[])
    for it in [x.strip() for x in plant.split(';') if x.strip()]:
        f = it.split(':')
        try:
            if f[0] == 'm':
                assert len(f) == 3 and 0 <= int(f[1]) < 24 and 0 <= int(f[2]) < 60; P['m'] = f[1] + ':' + f[2]
            elif f[0] == 'day':
                assert f[1:] == ['full']; P['full'] = True
            elif f[0] == 'gkgn':
                assert len(f) in (3, 4); n = int(f[2]); assert n >= 0
                P['gkg'][Decimal(f[1])] = (['1'] * n, int(f[3]) if len(f) > 3 else 0)
            elif f[0] == 'gkg':
                assert len(f) in (3, 4); tones = f[2].split(','); [Decimal(x) for x in tones]
                P['gkg'][Decimal(f[1])] = (tones, int(f[3]) if len(f) > 3 else 0)
            elif f[0] == 'manifest':
                assert len(f) == 3 and f[2] in ('OK', 'MISSING', 'BADZIP', 'ABSENT'); P['manifest'][Decimal(f[1])] = f[2]
            elif f[0] == 'gbad':
                assert len(f) == 3 and f[2] in ('notone', 'fields'); P['gbad'].append((Decimal(f[1]), f[2]))
            elif f[0] == 'gdup':
                assert len(f) == 2; P['gdup'].add(Decimal(f[1]))
            elif f[0] == 'gfile':
                assert len(f) == 3 and f[1] in REL and f[2] in ('none', 'empty', 'changed'); P['gfile'][f[1]] = f[2]
            else:
                P['bad'].append(it)
        except (IndexError, ValueError, AssertionError, ArithmeticError):
            P['bad'].append(it)
    return P


def mclock(P):
    h, mi = P['m'].split(':')
    return Decimal(int(h) * 3600 + int(mi) * 60)


def stamps_of_plant(P):
    """{absolute stamp time (s from 00:00 of D): dict(known, n, crypto, tones, flags)}, the days with a file"""
    m = mclock(P); S = {}; files = set()
    for rel, k in REL.items():
        st = P['gfile'].get(rel, '')
        if st == 'none':
            continue
        files.add(k)
        for j in range(96):
            t = k * DAY + j * STAMP; s = t - m; ms = P['manifest'].get(s, 'OK')
            good, flags = [], set()
            if ms not in ('MISSING', 'BADZIP') and st != 'empty':
                tones, cr = P['gkg'].get(s, (['1'] * (10 if j % 2 == 0 else 11), 0))
                good = [(tn, i < cr) for i, tn in enumerate(tones)]
                if s in P['gdup'] and good:
                    flags.add('DUPLICATE_ROW')
                if any(x == s for x, w in P['gbad']):
                    flags.add('BAD_INPUT')
            S[t] = dict(known=ms == 'OK', n=len(good), crypto=sum(1 for tn, c in good if c), tones=[tn for tn, c in good], flags=flags)
    return S, files


def dayof(t):
    return math.floor(t / DAY)


def q(x, places):
    return str(x.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP))


def compute(S, files, s, u, lag):
    """dict(value, flags, known_at, stale) of the setting s (a SETTINGS_Z2 row) at u (seconds from 00:00 of D) with the readable lag"""
    g = s['given']; su = math.floor((u - lag) / STAMP) * STAMP                                   # rule 4: the latest stamp readable by u
    E = lambda r, stale=False: dict(value='EMPTY:' + r, flags=[], known_at=u, stale=stale)
    def z_reason():
        if dayof(su) not in files:
            return 'NO_FILE', None
        if not S[su]['known']:
            return 'STAMP_MISSING', None
        base = [su - k * STAMP for k in range(1, 97)]                                            # rule 7: the 96 stamps before s_u
        if any(dayof(b) not in files for b in base):
            return 'NO_FILE', None
        if any(not S[b]['known'] for b in base):
            return 'BASELINE_HOLE', None
        with localcontext() as c:
            c.prec = 60
            xs = [Decimal(S[b]['n']) for b in base]; mu = sum(xs) / 96; var = sum((x - mu) ** 2 for x in xs) / 96
            if var == 0:
                return 'FLAT', None
            return None, (Decimal(S[su]['n']) - mu) / var.sqrt()
    if g == 'burst_status':
        r, z = z_reason()
        return dict(value=r or 'OK', flags=[], known_at=su + lag, stale=False)               # rule 8: never empty, no flag; rule 13: known when s_u became readable
    if g == 'burst_z':
        r, z = z_reason()
        if r:
            return E(r, r == 'STAMP_MISSING')
        fl = set().union(*[S[su - k * STAMP]['flags'] for k in range(0, 97)])                  # rule 11: s_u and its baseline
        return dict(value=q(z, 4), flags=sorted(fl), known_at=su + lag, stale=False)
    if dayof(su) not in files:
        return E('NO_FILE')                                                                      # rule 9
    st = S[su]
    if not st['known']:
        return E('STAMP_MISSING', True)                                                          # rule 10
    if g == 'rows':
        v = str(st['n'])
    elif g == 'crypto_rows':
        v = str(st['crypto'])
    elif g == 'tone_mean':
        if not st['tones']:
            return E('NO_ROWS')
        v = q(sum(Decimal(x) for x in st['tones']) / len(st['tones']), 6)                       # rule 6
    else:
        raise ValueError(g)
    return dict(value=v, flags=sorted(st['flags']), known_at=su + lag, stale=False)


def at_seconds(at):
    return Decimal(0) if at == 'm' else Decimal(at.split('+')[1])


def answer(P, s, at='m', coin=None):
    """dict(value, flags, known_at (seconds from m), stale, variants) of setting s at 'at'; None when the plant does not parse"""
    if P['bad']:
        return None
    if 'changed' in P['gfile'].values():
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})         # rule 14
    S, files = stamps_of_plant(P); m = mclock(P); e = m + at_seconds(at); u = e - (e % 60)    # rule 12: the last full minute end
    r = compute(S, files, s, u, LAGS['value']); v = compute(S, files, s, u, LAGS['V-LAG30'])   # rule 3
    return dict(r, known_at=float(r['known_at'] - m), known_at_lag30=float(v['known_at'] - m), variants={'V-LAG30': v['value']})


def _file(p):
    """a file read apart from the reader: a link to the drive (/Volumes/Expansion) is read at ~/mnt/Expansion when the drive is not mounted"""
    import os
    q_ = p
    for _ in range(8):
        if not os.path.islink(q_):
            break
        t = os.readlink(q_); q_ = t if os.path.isabs(t) else os.path.normpath(os.path.join(os.path.dirname(q_), t))
        if q_.startswith('/Volumes/Expansion') and not os.path.isdir('/Volumes/Expansion'):
            q_ = os.path.expanduser('~/mnt/Expansion') + q_[len('/Volumes/Expansion'):]
    return q_ if os.path.isfile(q_) and not q_.endswith('.part') else None


def real(D, for_root):
    """(S, files) of a real day D from the raw GDELT files of D-2, D-1 and D and the pull's manifest, read with plain file reads: a row is bad
    when it has not 27 fields, its GKGRECORDID's batch is not a time of its file's day, its V2.1DATE differs from the batch, or its first
    tone is not a number (the card's rule 1); a repeated GKGRECORDID counts once; times in seconds from 00:00 of D"""
    import calendar, datetime, os
    dd = lambda k: (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k))
    d0 = Decimal(calendar.timegm(dd(0).timetuple()))
    G = os.path.join(os.path.dirname(os.path.abspath(for_root)), 'volat_archive', 'pulled_20260807', 'gdelt_raw')
    mp = _file(os.path.join(G, 'SOURCE_MANIFEST.csv')); man = {}
    for ln in (open(mp, encoding='utf-8', errors='replace').read().splitlines() if mp else []):
        f = ln.split(',')
        if f and f[0]:
            man[f[0]] = f                                                                           # the last line of a stamp stands
    S, files = {}, set()
    for k in (-2, -1, 0):
        day = dd(k).strftime('%Y%m%d'); p = _file(os.path.join(G, 'gdelt_gkg_filtered_%s.csv' % day))
        if p is None:
            continue
        files.add(k); rows = {}
        for j in range(96):
            st = day + '%02d%02d00' % (j // 4, (j % 4) * 15); t = k * DAY + j * STAMP; ml = man.get(st)
            S[t] = dict(known=bool(ml) and len(ml) > 1 and ml[1] == 'OK', n=0, crypto=0, tones=[], flags=set()); rows[st] = t
        seen = set()
        for raw in open(p, 'rb').read().splitlines():
            f = raw.decode('utf-8', 'replace').split('\t')
            rid = f[0]; b = rid.split('-')[0] if '-' in rid else ''
            t = rows.get(b)
            if t is None:
                continue                                                                            # no stamp of the day: it flags nothing
            ok = len(f) == 27 and len(f) > 15 and f[1] == b
            try:
                tone = f[15].split(',')[0] if len(f) > 15 else ''; ok = ok and Decimal(tone).is_finite()
            except ArithmeticError:
                ok = False
            if not ok:
                S[t]['flags'].add('BAD_INPUT'); continue
            if rid in seen:
                S[t]['flags'].add('DUPLICATE_ROW'); continue
            seen.add(rid); S[t]['n'] += 1; S[t]['tones'].append(tone)
            S[t]['crypto'] += 'ECON_BITCOIN' in f[7].split(';')
    return S, files


def answer_abs(S, files, s, u, lag30=False):
    """T3: (value, flags, known_at, stale) of setting s at u seconds after 00:00 of the real day"""
    r = compute(S, files, s, Decimal(u), LAGS['V-LAG30' if lag30 else 'value'])
    return r['value'], tuple(r['flags']), r['known_at'], r['stale']
