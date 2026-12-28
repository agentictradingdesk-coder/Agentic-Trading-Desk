#!/usr/bin/env python3
"""inputs_n10_v2.py (LAYERS for the JUDGE, 8 Oct 2026; N10). PAPER F258. EDITION 2 = edition 1 (inputs_n10_v1.py ed2ba3d3f75a67ca,
imported for its readers: final, part, rows_of, minute_series, SEAL checks, STOP) with the MEASURES, SCALE NAMES AND POPULATIONS TAKEN
FROM THE MODULE handed in (L05's words_rules_l05 v2 and later), never retyped here:
  values   every measure of the module's MAP whose source is '<P>.<S>' or '<P>.<S> of <COIN>' (C10 S15, S16, S24 of BTC), the coin
           MARKET when none is named except edition 1's BTC settings; 1,440 minute ends of D, else STOP
  scales   {measure: {name: row}} for MAP's LEVELS keys ('.c1'..'.c4', '.n') and FIFTHS keys ('|c1'..'|c4', '+', '-' forms, and the
           scale's own '|none', '|min_count', '|n', '|signed' rows), as written
  pops     {measure: [Decimal]} for each percent dial the written words read (module M['pct_used'], M['pct'][dial] = (how, n, measure))
           whose measure has a MINUTE base (FIFTHS): the measure's values at the 1,440 minute ends of each of the 14 days before D,
           known by D 00:00, empties left out (the module's docstring); a FIRES base measure (LEVELS) is not built here: noted, the
           module then writes NO_POPULATION
  c7s06    C7 S06 on MARKET of D-7 to D-1 (the base of MOVING's ratio) AND of D (its value at each minute end), 1,440 each
  build(D, root, M, MAP) -> dict(values, scales, pops, c7s06, notes, manifest)"""
import os, re, sys
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import inputs_n10_v1 as E1
WRAPS = ('inputs_n10_v1.py', 'ed2ba3d3f75a67ca')
if E1.sha16(E1.__file__) != WRAPS[1]:
    raise ImportError('%s is %s, not %s' % (WRAPS[0], E1.sha16(E1.__file__), WRAPS[1]))
Stop, shift, d0, final, part, rows_of, minute_series = E1.Stop, E1.shift, E1.d0, E1.final, E1.part, E1.rows_of, E1.minute_series
SRC = re.compile(r'^([A-Z][A-Z0-9_]*)\.(S\d+)(?: of ([A-Z0-9]+))?$')
SUF = {'LEVELS': ('.c1', '.c2', '.c3', '.c4', '.n'),
       'FIFTHS': tuple('|c%d%s' % (i, x) for x in ('', '+', '-') for i in range(1, 5)) + ('|none', '|min_count', '|n', '|signed')}


def sources(MAP):
    """{measure: (producer, setting, coin)} for every value-read measure of MAP"""
    out = {}
    for m, (src, kind, key) in MAP.items():
        g = SRC.match(src)
        if g:
            ps = '%s.%s' % (g.group(1), g.group(2))
            out[m] = (g.group(1), g.group(2), g.group(3) or E1.COIN.get(ps, 'MARKET'))
    return out


def build(D, root, M, MAP):
    notes, man = [], []
    dd, seal = final(root, D)
    if dd is None:
        raise Stop('%s: no final under %s' % (D, root))
    src = sources(MAP); byprod = {}
    for m, (p, s, c) in src.items():
        byprod.setdefault(p, set()).add(s)
    values = {}
    for p, ss in sorted(byprod.items()):
        got = rows_of(part(dd, seal, p, man), ss)
        for m, (pp, s, c) in src.items():
            if pp == p:
                values[m] = minute_series(got[s], D, c, '%s.%s' % (p, s))
    scales = {}
    for kind, suf in SUF.items():
        keys = {m: key for m, (sr, k, key) in MAP.items() if k == kind}
        if not keys:
            continue
        got = rows_of(part(dd, seal, kind, man), {key + s for key in keys.values() for s in suf})
        for m, key in keys.items():
            many = [key + s for s in suf if len(got[key + s]) > 1]
            if many:
                raise Stop('%s %s: more than one row of %s' % (kind, D, ','.join(many)))
            scales[m] = {key + s: got[key + s][0] for s in suf if got[key + s]}
    pops, want = {}, {}
    for dial in M.get('pct_used', []):
        how, n, meas = M['pct'][dial]
        if meas not in MAP or meas not in src:
            notes.append('pop %s (%s): its measure %s is not read here' % (dial, how, meas)); continue
        if MAP[meas][1] != 'FIFTHS':
            notes.append('pop %s: %s has a fires base, not built here (NO_POPULATION)' % (dial, meas)); continue
        want[meas] = src[meas]
    z = d0(D)
    for meas, (p, s, c) in sorted(want.items()):
        vals, days = [], 0
        for k in range(-14, 0):
            d = shift(D, k); fd, fs = final(root, d)
            if fd is None:
                notes.append('pop %s %s: no final' % (meas, d)); continue
            rs = minute_series(rows_of(part(fd, fs, p, man), {s})[s], d, c, '%s.%s' % (p, s)); days += 1
            vals += [Decimal(r[2]) for r in rs if r[2] is not None and r[3] is not None and r[3] <= z]
        pops[meas] = vals
        notes.append('pop %s: %d days, %d values' % (meas, days, len(vals)))
    c7 = {}
    for k in range(-7, 1):                                                  # D-7 to D-1 (the base) and D itself (the moment's own value)
        d = shift(D, k); fd, fs = final(root, d)
        if fd is None:
            notes.append('C7 S06 %s: no final (absent)' % d); continue
        c7[d] = minute_series(rows_of(part(fd, fs, 'C7', man), {'S06'})['S06'], d, 'MARKET', 'C7.S06')
    return dict(values=values, scales=scales, pops=pops, c7s06=c7, notes=notes, manifest=sorted(set(man)))
