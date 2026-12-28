#!/usr/bin/env python3
"""inputs_n10_v1.py (LAYERS for the JUDGE, 8 Oct 2026; N10, the JUDGE 14:46:52Z (18), 15:12:58Z (B), 15:54:29Z, 15:57:47Z). PAPER F258.
The inputs of the 8 market families at D's 1,440 minute ends, read from layer 0's sealed final of D (and C7 S06 of D-7 to D-1 for
MOVING's ratio), every part read through its SEAL_<d>.tsv sha16 (a part not of its sha16, or a SEAL missing: STOP). No computing here:
  values  {measure: [1,440 rows (who, as_of_us, value text or None, known_at_us, stale bool, reason or None, flags)]} the measure's own
          setting on its coin (MAP: C6 S05 and C1 S16 to S21 on BTC, the rest on MARKET; read map 10016), in minute order; a part
          whose setting has not exactly the 1,440 minute ends of D: STOP
  scales  {measure: {name: row}}  D's LEVELS rows '<key>.c1' to '.c4' and '.n' (fires base) or D's FIFTHS rows '<key>|c1' to '|c4'
          with '|c1+'..'|c4+', '|c1-'..'|c4-' (minute base), as written, for the module's scale_of()
  c7s06   {d: [1,440 rows]} C7 S06 on MARKET of D-7 to D-1 (a day with no final: absent, named in notes)
  notes   [text]   manifest  [ 'part@d sha16' ]
  build(D, l0b_root, MAP) -> dict(values, scales, c7s06, notes, manifest)"""
import datetime, gzip, hashlib, os
US, MIN = 1000000, 60000000
COIN = {'C6.S05': 'BTC', 'C1.S16': 'BTC', 'C1.S17': 'BTC', 'C1.S18': 'BTC', 'C1.S19': 'BTC', 'C1.S20': 'BTC', 'C1.S21': 'BTC'}


class Stop(Exception):
    pass


def sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def d0(d):
    return int(datetime.datetime(int(d[:4]), int(d[4:6]), int(d[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def shift(d, k):
    x = datetime.date(int(d[:4]), int(d[4:6]), int(d[6:])) + datetime.timedelta(days=k)
    return x.strftime('%Y%m%d')


def final(root, d):
    """the realpath of root/<d> and its SEAL {path: sha16}; None when the day has no pointer"""
    p = os.path.join(root, d)
    if not os.path.exists(p):
        return None, None
    dd = os.path.realpath(p); sp = os.path.join(dd, 'SEAL_%s.tsv' % d)
    if not os.path.exists(sp):
        raise Stop('%s: no SEAL_%s.tsv' % (dd, d))
    seal = {}
    with open(sp) as f:
        hdr = None
        for ln in f:
            if ln.startswith('#'):
                continue
            c = ln.rstrip('\n').split('\t')
            if hdr is None:
                hdr = c; continue
            r = dict(zip(hdr, c)); seal[r.get('path') or r.get('file')] = r['sha16']
    return dd, seal


def part(dd, seal, name, man):
    rel = name + '.tsv.gz'; p = os.path.join(dd, rel)
    if rel not in seal:
        raise Stop('%s: %s not in its SEAL' % (dd, rel))
    s = sha16(p)
    if s != seal[rel]:
        raise Stop('%s: %s is %s, its SEAL says %s' % (dd, rel, s, seal[rel]))
    man.append('%s@%s %s' % (name, os.path.basename(dd), s))
    return p


def rows_of(p, want):
    """{name: [row]} of the names in want (a set), rows as the module reads them; one pass"""
    out = {n: [] for n in want}
    with gzip.open(p, 'rt', encoding='utf-8') as f:
        for ln in f:
            if ln[0] == '#' or ln.startswith('name\t'):
                continue
            n, _, rest = ln.partition('\t')
            if n not in out:
                continue
            c, a, v, k, st, rs, fl = rest.rstrip('\n').split('\t')
            out[n].append((c, int(a), v if v != '' else None, int(k) if k else None, st == '1', rs or None, fl))
    return out


def minute_series(rows, d, coin, what):
    rs = sorted((r for r in rows if r[0] == coin), key=lambda r: r[1]); z = d0(d)
    if len(rs) != 1440 or any(r[1] != z + k * MIN for k, r in enumerate(rs)):
        raise Stop('%s %s on %s: %d rows, not the 1,440 minute ends' % (what, d, coin, len(rs)))
    return rs


def build(D, root, MAP):
    notes, man = [], []
    dd, seal = final(root, D)
    if dd is None:
        raise Stop('%s: no final under %s' % (D, root))
    byprod = {}
    for m, (ps, kind, key) in MAP.items():
        if kind is None:
            continue
        p, s = ps.split('.', 1); byprod.setdefault(p, set()).add(s)
    values = {}
    for p, ss in sorted(byprod.items()):
        got = rows_of(part(dd, seal, p, man), ss)
        for m, (ps, kind, key) in MAP.items():
            if kind is not None and ps.split('.', 1)[0] == p:
                values[m] = minute_series(got[ps.split('.', 1)[1]], D, COIN.get(ps, 'MARKET'), ps)
    scales = {}
    for kind, suf in (('LEVELS', ('.c1', '.c2', '.c3', '.c4', '.n')),
                      ('FIFTHS', tuple('|c%d%s' % (i, x) for x in ('', '+', '-') for i in range(1, 5)))):
        keys = {m: key for m, (ps, k, key) in MAP.items() if k == kind}
        want = {key + s for key in keys.values() for s in suf}
        got = rows_of(part(dd, seal, kind, man), want)
        for m, key in keys.items():
            scales[m] = {key + s: got[key + s][0] for s in suf if len(got[key + s]) == 1}
            many = [key + s for s in suf if len(got[key + s]) > 1]
            if many:
                raise Stop('%s %s: more than one row of %s' % (kind, D, ','.join(many)))
    c7 = {}
    for k in range(-7, 0):
        d = shift(D, k); fd, fs = final(root, d)
        if fd is None:
            notes.append('C7 S06 %s: no final (absent)' % d); continue
        got = rows_of(part(fd, fs, 'C7', man), {'S06'})
        c7[d] = minute_series(got['S06'], d, 'MARKET', 'C7.S06')
    return dict(values=values, scales=scales, c7s06=c7, notes=notes, manifest=sorted(man))
