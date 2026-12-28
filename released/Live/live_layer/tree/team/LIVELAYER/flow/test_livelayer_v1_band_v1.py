"""test_livelayer_v1_band_v1.py (BUILD1, 23 Oct 2026; flow/README.md F6, written before livelayer_v1_band_v1 is used). THE LIVE BAND LOOKUP =
THE BUILD'S BAND, cell by cell, on real built days of lab_days (purpose 'build'): for parts BASE.A1 and BASE.B1 of day D (default
20261021), every code and coin and step: band(code, coin, value, reason) with the table of D itself = BAND.BASE.<G> of D. And:
  G2 table_day picks the newest built PCT at or before a day; a day with no PCT part before it gives TABLE_NOT_BUILT (NO_BAND)
  G3 a reason text with ';STALE' grades as without it (the reader's own grade)
  MUTANT (--mutant table_d_minus_1): the D-1 table used for D's values must FAIL G1 (the table matters)
USE: python3 -B test_livelayer_v1_band_v1.py [D] [--mutant table_d_minus_1]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np

res = []


def ok(name, cond, txt):
    res.append(bool(cond)); print('%s %s %s' % (name, 'PASS' if cond else 'FAIL', txt), flush=True)


def main(D, mutant=None):
    import livelayer_v1_band_v1 as BD
    lb = BD.LiveBands()
    rd = lb.rd
    tday = D if mutant != 'table_d_minus_1' else int(D) - 1
    tot = eq = 0; bad = []
    for part in ('BASE.A1', 'BASE.B1'):
        ix = rd.index(str(D), part); coins = ix['coins']
        for code in sorted(ix['readings']):
            r = ix['readings'][code]
            if r.get('kind') != 'CLOCK' or r.get('value_kind') == 'WORD' or code.endswith('_off') or '.' in code.split('.', 1)[1]:
                continue
            try:
                want = lb.TB.read_band(rd, code, [D], coins)[0]
            except lb.DY.NotBuilt:
                continue
            v = rd.read(code, 'v', [D], coins)[0]; e = rd.read(code, 'e', [D], coins)[0]; rs = rd.reasons(code, D)
            for ci, coin in enumerate(coins):
                for k in range(0, v.shape[1], 37):                                   # every 37th step (a sample of every coin and code)
                    x = v[ci, k]; why = rs[int(e[ci, k])] if 0 < int(e[ci, k]) < len(rs) else ''
                    p, td, w = lb.band(code, coin, None if np.isnan(x) else float(x), why, D, table_day=tday)
                    tot += 1; eq += p == int(want[ci, k])
                    if p != int(want[ci, k]) and len(bad) < 6:
                        bad.append((code, coin, k, float(x), why, p, int(want[ci, k])))
    ok('G1', eq == tot and tot > 1000, 'live band lookup = BAND.BASE.A1/B1 of %s on %d of %d sampled cells' % (D, eq, tot))
    for b in bad:
        print('  DIFF %s' % (b,))
    td = lb.table_day(D); none = lb.table_day(20200101)
    p0, d0, w0 = lb.band('B1.S01', 'BTC', 1.0, '', 20200101)
    ok('G2', td == int(D) and none is None and (p0, d0, w0) == (BD.NO_BAND, None, 'TABLE_NOT_BUILT'),
       'newest PCT at or before %s: %s; before any: %s -> %s' % (D, td, none, (p0, d0, w0)))
    a = lb.band('A1.S01', 'BTC', None, 'TRADES_HOLE;STALE', D, table_day=int(D)); b = lb.band('A1.S01', 'BTC', None, 'TRADES_HOLE', D, table_day=int(D))
    ok('G3', a == b, "';STALE' grades as without it: %s = %s" % (a, b))
    print('BAND ALL %s: %d of %d PASS' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
    return 0 if all(res) else 1


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    m = sys.argv[sys.argv.index('--mutant') + 1] if '--mutant' in sys.argv else None
    rc = main(int(args[0]) if args and args[0].isdigit() else 20261021, m)
    if m:
        print('MUTANT %s %s' % (m, 'CAUGHT' if rc else 'MISSED')); sys.exit(0 if rc else 1)
    sys.exit(rc)
