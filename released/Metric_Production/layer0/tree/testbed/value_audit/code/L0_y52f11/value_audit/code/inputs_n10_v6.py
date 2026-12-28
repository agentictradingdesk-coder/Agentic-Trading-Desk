#!/usr/bin/env python3
"""inputs_n10_v6.py (BED for the JUDGE, 8 Oct 2026; N10; the JUDGE 20:59:35Z: ONE VERSION A DAY for E1 edition 3's wave and WORDS N10).
PAPER F258. EDITION 6 = edition 5 (inputs_n10_v5.py bcd2244acd0859a8, imported whole by its sha16) with ONE addition: build() takes
d_root, the links root D ITSELF is read through (in a pool the row's WRD_L0B: <d_root>/<D> is the version folder being built), and each
part of D is checked against its OWN writer's manifest, <D's folder>/parts/<P>.manifest.tsv (its producer P, its file <P>.tsv.gz, its
file_sha16), in place of D's SEAL_<D>.tsv, which a version has only after its close; so WORDS reads LEVELS, FIFTHS, E1 and the other
parts of its OWN version, after its needs. Every day before D (the 14 population days, C7 S06 of D-7 to D-1) is read through root by its
SEAL, as edition 5. d_root None: edition 5 exactly (D by its SEAL). A part of D with no manifest, a manifest naming another producer or
file, or a file not of its manifest's sha16: STOP (Stop, naming it); <d_root>/<D> missing: STOP. Edition 5's readers are pointed at D's
folder for the time of one build() call only (its module names E2.final and E5.final, put back after, a STOP included).
  build(D, root, M, MAP, fill_root, d_root=None) -> dict(values, scales, pops, c7s06, notes, manifest)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import inputs_n10_v5 as E5
WRAPS = ('inputs_n10_v5.py', 'bcd2244acd0859a8')
if E5.E1.sha16(E5.__file__) != WRAPS[1]:
    raise ImportError('%s is %s, not %s' % (WRAPS[0], E5.E1.sha16(E5.__file__), WRAPS[1]))
E2, E1 = E5.E2, E5.E1
Stop, shift, d0, final, part, rows_of, minute_series, sources, SUF = E5.Stop, E5.shift, E5.d0, E5.final, E5.part, E5.rows_of, E5.minute_series, E5.sources, E5.SUF
fire_values, population = E5.fire_values, E5.population


class ManifestSeal(dict):
    """D's 'seal' read from its parts' own manifests, one producer at a time, when a part of D is first asked for"""

    def __init__(self, dd):
        dict.__init__(self); self.dd = dd

    def _load(self, rel):
        if not rel.endswith('.tsv.gz') or dict.__contains__(self, rel):
            return
        P = rel[:-len('.tsv.gz')]; mp = os.path.join(self.dd, 'parts', P + '.manifest.tsv')
        if not os.path.exists(mp):
            raise Stop('%s: %s has no manifest parts/%s.manifest.tsv (D read by its parts\' manifests)' % (self.dd, rel, P))
        x = open(mp).read().splitlines()
        if len(x) < 2:
            raise Stop('%s: parts/%s.manifest.tsv has no row' % (self.dd, P))
        r = dict(zip(x[0].split('\t'), x[1].split('\t')))
        if r.get('producer') != P or os.path.basename(r.get('file') or '') != rel or not r.get('file_sha16'):
            raise Stop('%s: parts/%s.manifest.tsv names producer %s, file %s' % (self.dd, P, r.get('producer'), r.get('file')))
        dict.__setitem__(self, rel, r['file_sha16'])

    def __contains__(self, rel):
        self._load(rel)
        return dict.__contains__(self, rel)

    def __getitem__(self, rel):
        self._load(rel)
        return dict.__getitem__(self, rel)


def build(D, root, M, MAP, fill_root, d_root=None):
    if d_root is None:
        return E5.build(D, root, M, MAP, fill_root)
    p = os.path.join(d_root, D)
    if not os.path.isdir(p):
        raise Stop('%s: no folder of D under the links root %s' % (D, d_root))
    dd = os.path.realpath(p); seal = ManifestSeal(dd)

    def fin(r, d):
        return (dd, seal) if d == D else E1.final(r, d)
    old = (E2.final, E5.final)
    E2.final = fin; E5.final = fin
    try:
        X = E5.build(D, root, M, MAP, fill_root)
    finally:
        E2.final, E5.final = old
    X['notes'] = list(X['notes']) + ['D %s read through the links root %s (%s), each part by its own manifest' % (D, d_root, os.path.basename(dd))]
    return X
