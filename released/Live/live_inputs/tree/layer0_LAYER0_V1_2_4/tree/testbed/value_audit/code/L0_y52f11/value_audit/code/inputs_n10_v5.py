#!/usr/bin/env python3
"""inputs_n10_v5.py (LAYERS for the JUDGE, 8 Oct 2026; N10). PAPER F258. EDITION 5 = edition 2 (inputs_n10_v2.py c89d6ecf7b46c84a,
imported whole by its sha16) with ONE addition, replacing editions 3 and 4 (both VOID, kept): the population of a percent dial whose
measure has a FIRES base is the one LEVELS cut D's scale from (prod_LEVELS_v15 Source.filled_day, rules 5, 7, 9, 18): the input's value
in its producer's FILL (<fill root>/<P>_<key>/<d>.pkl.gz, rows[<setting>][fire second]) at EVERY engine fire of that day's fill list
(one value per fire, a second shared by two fires counted twice), the 14 days before D, empties left out, zeros kept, known by D 00:00.
WHICH FILL: D's sealed final does not name the fill files (job 10117: parts/LEVELS.inputs.tsv holds the job, the drivers and the
edition only; edition 4 stopped there, job 10114), so the folder is chosen by D's own sealed counts: of the folders <P>_* that hold
all 14 days, the ONE whose population has exactly D's '<key>.n' present values and D's '<key>.n_empty' empties; none or more than one:
no population (a note naming the counts; the module then gives NO_POPULATION where it needs one, never a guess). The module's EQUAL
check (its cuts recomputed against D's sealed cuts) still guards every floor. Each fill file read is in the manifest with its sha16.
Proof on 3 Aug, read only: B1 S15 over 20 Jul to 2 Aug in B1_689bcd8551b8db6a: 2,268 values, 12 empty (D's .n 2268, .n_empty 12),
cuts (0.027, 0.0811, 0.1351, 0.2162), EQUAL to D's.
  build(D, root, M, MAP, fill_root) -> dict(values, scales, pops, c7s06, notes, manifest)"""
import gzip, os, pickle, sys
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import inputs_n10_v2 as E2
WRAPS = ('inputs_n10_v2.py', 'c89d6ecf7b46c84a')
if E2.E1.sha16(E2.__file__) != WRAPS[1]:
    raise ImportError('%s is %s, not %s' % (WRAPS[0], E2.E1.sha16(E2.__file__), WRAPS[1]))
E1 = E2.E1
Stop, shift, d0, final, part, rows_of, minute_series, sources, SUF = E2.Stop, E2.shift, E2.d0, E2.final, E2.part, E2.rows_of, E2.minute_series, E2.sources, E2.SUF


def fire_values(path, P, d, setting, z):
    """(values, empties, known after z, sha16) of the setting at every fire of the fill list of one fill file"""
    s = E1.sha16(path)
    with gzip.open(path, 'rb') as f:
        g = pickle.load(f)
    if g.get('producer') != P or str(g.get('day')) != d or g.get('secs') is None:
        raise Stop('fill %s: producer %s, day %s, secs %s' % (path, g.get('producer'), g.get('day'), g.get('secs') is not None))
    S = g['rows'].get(setting)
    if S is None:
        raise Stop('fill %s: no rows of %s' % (path, setting))
    vals, emp, late = [], 0, 0
    for fr in g['fires'] or []:
        r = S.get(fr[0])
        if r is None:
            raise Stop('fill %s: fire %s has no %s row' % (path, fr[4], setting))
        if r[2] is None:
            emp += 1; continue
        if r[3] is None or r[3] > z:
            late += 1; continue
        vals.append(r[2] if isinstance(r[2], Decimal) else Decimal(str(r[2])))
    return vals, emp, late, s


def population(D, P, setting, fill_root, n_want, e_want):
    """(values, folder, files, notes): the one fill folder of P whose 14 days give D's sealed counts; (None, None, [], notes) otherwise"""
    z = d0(D); days = [shift(D, k) for k in range(-14, 0)]; hits, notes = [], []
    for x in sorted(os.listdir(fill_root)):
        fd = os.path.join(fill_root, x)
        if not (x.startswith(P + '_') and os.path.isdir(fd)):
            continue
        ps = [os.path.join(fd, '%s.pkl.gz' % d) for d in days]
        if not all(os.path.exists(p) for p in ps):
            notes.append('%s: not all 14 days' % x); continue
        vals, emp, late, files = [], 0, 0, []
        for d, p in zip(days, ps):
            v, e, l, s = fire_values(p, P, d, setting, z); vals += v; emp += e; late += l; files.append('FILL %s/%s@%s' % (x, os.path.basename(p), s))
        notes.append('%s: %d values, %d empty, %d known after D 00:00' % (x, len(vals), emp, late))
        if len(vals) == n_want and emp == e_want:
            hits.append((vals, fd, files))
    if len(hits) != 1:
        return None, None, [], notes + ['%d folders give D\'s counts (%s present, %s empty)' % (len(hits), n_want, e_want)]
    return hits[0][0], hits[0][1], hits[0][2], notes


def build(D, root, M, MAP, fill_root):
    X = E2.build(D, root, M, MAP)
    src = sources(MAP); want = {}
    for dial in M.get('pct_used', []):
        how, n, meas = M['pct'][dial]
        if meas in MAP and MAP[meas][1] == 'LEVELS' and meas not in X['pops'] and meas in src:
            want[meas] = src[meas][:2] + (MAP[meas][2],)
    if not want:
        return X
    X['notes'] = [n for n in X['notes'] if not any(n.startswith('pop ') and ('%s has a fires base' % m) in n for m in want)]
    dd, seal = final(root, D); man = list(X['manifest'])
    got = rows_of(part(dd, seal, 'LEVELS', man), {key + s for P, st, key in want.values() for s in ('.n', '.n_empty')})
    for m, (P, setting, key) in sorted(want.items()):
        rn, re_ = got[key + '.n'], got[key + '.n_empty']
        if len(rn) != 1 or len(re_) != 1 or rn[0][2] is None or re_[0][2] is None:
            X['notes'].append('pop %s: D\'s %s.n or .n_empty not one row with a value: no population' % (m, key)); continue
        n_want, e_want = int(Decimal(rn[0][2])), int(Decimal(re_[0][2]))
        vals, fd, files, notes = population(D, P, setting, fill_root, n_want, e_want)
        if vals is None:
            X['notes'].append('pop %s (fires base, %s %s): no population: %s' % (m, P, setting, '; '.join(notes))); continue
        X['pops'][m] = vals; man += files
        X['notes'].append('pop %s (fires base, the fill %s %s at every fire): 14 days, %d values, %d empty = D\'s %s.n and .n_empty'
                          % (m, os.path.basename(fd), setting, len(vals), e_want, key))
    X['manifest'] = sorted(set(man))
    return X
