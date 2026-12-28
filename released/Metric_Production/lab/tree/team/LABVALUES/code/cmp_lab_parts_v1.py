"""cmp_lab_parts_v1.py (LAB3, 6.18 proof; read only). Two lab_days roots, one day, one part (LAB or LABTOP): every code of either index,
every coin of either, every field the reader gives, compared as ARCH 14.6 says (EDGE1 A2): e by reason TEXT, w by word TEXT, every other
field (v, a, o, k) by bytes (v by its 8 bytes: a NaN equals a NaN only with the same bits). Reads only through lab3.days (purpose
'check'). Prints one line a code that differs (cells, first example) and RESULT <codes> codes, <cells> cells, <n> differ.
USE: python3 -B cmp_lab_parts_v1.py <lab3 code dir> <root A> <root B> <D> <part>      EXIT 0 equal, 1 differ, 3 refused"""
import sys
import numpy as np


def main(argv):
    code_dir, ra, rb, D, part = argv[:5]
    sys.path.insert(0, code_dir)
    from lab3 import days as DY
    A, B = DY.Days(ra, 'check'), DY.Days(rb, 'check')
    try:
        ia, ib = A.index(D, part), B.index(D, part)
    except (OSError, LookupError) as e:
        print('REFUSED %s %s: %s' % (D, part, e)); return 3
    ca, cb = set(ia['readings']), set(ib['readings'])
    if ca != cb:
        print('CODES only A %s only B %s' % (sorted(ca - cb)[:10], sorted(cb - ca)[:10]))
    coins = sorted(set(ia['coins']) | set(ib['coins']))
    if set(ia['coins']) != set(ib['coins']):
        print('COINS only A %s only B %s' % (sorted(set(ia['coins']) - set(ib['coins'])), sorted(set(ib['coins']) - set(ia['coins']))))
    ncode = ncell = nbad = 0
    for code in sorted(ca & cb):
        fa, fb = set(ia['readings'][code]['files']), set(ib['readings'][code]['files'])
        if fa != fb:
            print('FIELDS %s A %s B %s' % (code, sorted(fa), sorted(fb))); nbad += 1
        ncode += 1
        bad = {}
        for f in sorted(fa & fb):
            x = A.read(code, f, [D], coins)[0]; y = B.read(code, f, [D], coins)[0]
            if f == 'e':
                la, lb = list(A.reasons(code, D)), list(B.reasons(code, D))
                tx = np.vectorize(lambda i: '<absent>' if i == 255 else (la[i] if i < len(la) else '<id%d>' % i), otypes=[object])(x)
                ty = np.vectorize(lambda i: '<absent>' if i == 255 else (lb[i] if i < len(lb) else '<id%d>' % i), otypes=[object])(y)
                ne = tx != ty
            elif f == 'w':
                wa, wb = list(A.words(code, D)), list(B.words(code, D))
                tx = np.vectorize(lambda i: None if i < 0 else wa[i], otypes=[object])(x)
                ty = np.vectorize(lambda i: None if i < 0 else wb[i], otypes=[object])(y)
                ne = tx != ty
            else:
                ne = (x.view('u%d' % x.dtype.itemsize) != y.view('u%d' % y.dtype.itemsize))
            ncell += x.size
            if ne.any():
                i, j = [int(v[0]) for v in np.nonzero(ne)]
                bad[f] = (int(ne.sum()), coins[i], j, x[i, j].item(), y[i, j].item())
        if bad:
            nbad += 1
            print('DIFF %s %s' % (code, bad))
    print('RESULT %s %s: %d codes, %d cells, %d codes differ' % (D, part, ncode, ncell, nbad))
    return 0 if nbad == 0 and ca == cb else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
