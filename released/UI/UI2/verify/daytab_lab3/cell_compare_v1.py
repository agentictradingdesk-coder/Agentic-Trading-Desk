#!/usr/bin/env python3
"""cell_compare_v1.py (UI, 21 Oct 2026; kanban 6.2; rule 18): ONE CODE, ONE ROW, A FEW MOMENTS, IN BOTH STORES, as stored.
  the text layer 0B: <l0b day folder>/<P>.tsv.gz, its rows of (name, coin) at each as_of asked (every row, never one chosen)
  lab_days: lab3.days.Days(root, 'check').read(code, v/w, a, e, o) at the columns whose t_k is each moment asked, its answering as_of
Prints both side by side; nothing is computed but the column index k = (t - D 00:00) / step. READ-ONLY.
USE: python3 -B cell_compare_v1.py --lab3 <dir holding lab3/> --root <lab_days> --l0b <day folder, e.g. ${DATA_DRIVE}/volat_l0b/20260718_r6>
       --code A1.S12 --row MARKET --day 20260718 --t 1784332920000000,1784334180000000"""
import argparse, gzip, os, sys


def main():
    ap = argparse.ArgumentParser()
    for k in ('--lab3', '--root', '--l0b', '--code', '--row', '--day', '--t'):
        ap.add_argument(k, required=True)
    a = ap.parse_args()
    sys.path.insert(0, a.lab3)
    from lab3 import days as DY
    ts = [int(x) for x in a.t.split(',')]
    p, name = a.code.split('.', 1)
    if p == 'X1':
        raise SystemExit('X1 codes have no text layer 0B file: refused')
    f = os.path.join(a.l0b, '%s.tsv.gz' % p)
    want = set(str(t) for t in ts)
    hits = {t: [] for t in want}
    n = 0
    with gzip.open(f, 'rt') as g:
        head = None
        for ln in g:
            if ln.startswith('#'):
                continue
            x = ln.rstrip('\n').split('\t')
            if head is None:
                head = x; ix = {c: i for i, c in enumerate(head)}; continue
            n += 1
            if x[ix['name']] == name and x[ix['coin']] == a.row and x[ix['as_of_us']] in want:
                hits[x[ix['as_of_us']]].append(x)
    print('TEXT %s: %d rows read; header %s' % (f, n, head), flush=True)
    dy = DY.Days(a.root, 'check')
    pt = dy.part_of(a.code, a.day)
    r = dy.index(a.day, pt)['readings'][a.code]
    step = int(r['step']); d0 = DY._day_start_us(a.day)
    vf = 'w' if r.get('value_kind') == 'WORD' else 'v'
    arr = {fl: dy.read(a.code, fl, [a.day], [a.row])[0, 0] for fl in (vf, 'a', 'e', 'o')}
    rs = dy.reasons(a.code, a.day)
    print('LAB_DAYS %s part %s (index %s) step %d s, row %s' % (a.root, pt, dy.index(a.day, pt)['_sha16'], step, a.row), flush=True)
    for t in ts:
        k = (t - d0) // (step * 1_000_000)
        o = int(arr['o'][k]); e = int(arr['e'][k])
        print('t %d (k %d): TEXT %s | LAB_DAYS %s %s, a %d s, reason %r, its as_of %s' % (
            t, k, hits[str(t)] or 'no row', vf, arr[vf][k].item(), int(arr['a'][k]), rs[e] if e < len(rs) else e,
            'none' if o == DY.ABSENT['o'] else t - o), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
