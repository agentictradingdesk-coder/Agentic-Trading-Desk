"""L-T16 THE CATALOG EQUALS THE CODE AND METRICS_V1 (V3 716edd7f s7 L-T16, s1 'CATALOG_V1.tsv'). WHAT IT PROVES: CATALOG_V1.tsv is
generated from the engine's blocks (one a producer, one an alarm) and says what the document says: the live set is PRICE (3 s),
A1.S01 and A1.S02 (5 s), C0 (card 77a1bcd5), A01 (cc22a745), A02 (5ac4318a), nothing else; and for codes METRICS_V1 also lists, the
shared columns agree.
PLANTED: the expected rows written from V3 s0, s2 (EXPECTED below, by hand from the document, not from any code); the catalog made from
blocks() by catalog_text(). PASS: blocks = EXPECTED on (code, step_s, card), the generated catalog = blocks, no extra code.
MUTANT: catalog_drift (a block says A1.S01 steps 3 s).
REAL: python3 test_LT16_catalog.py --real <team/LIVELAYER/CATALOG_V1.tsv> <METRICS_V1.tsv>: the file = blocks() of LIVE4's engine and
= EXPECTED; METRICS_V1 rows of the same codes agree on every column both files have."""
import csv, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lt_common_v2 as LC, planted_v2 as P, expect_v1 as X

EXPECTED = {('PRICE', 3.0, ''), ('A1.S01', 5.0, ''), ('A1.S02', 5.0, ''), ('C0', 3.2, '77a1bcd5c4ef398e'), ('A01', 5.0, 'cc22a745e126fbc6'),
            ('A02', 5.0, '5ac4318af95d7805')}
COLS = ('code', 'step_s', 'kind', 'dtype', 'inputs', 'card')


def catalog_text(blocks):
    out = io.StringIO(); out.write('\t'.join(COLS) + '\n')
    for b in sorted(blocks, key=lambda b: b['code']):
        out.write('\t'.join(str(b.get(c, '')) for c in COLS) + '\n')
    return out.getvalue()


def rows_of(text):
    return {(r['code'], float(r['step_s']), r['card']) for r in csv.DictReader(io.StringIO(text), delimiter='\t')}


def check(make, label):
    e = make(dict(coins=['X'], start_us=P.D21 + P.US))
    b = e.blocks(); got = {(x['code'], float(x['step_s']), x['card']) for x in b}
    cat = rows_of(catalog_text(b))
    fixture = catalog_text([dict(code=c, step_s=s, card=k) for c, s, k in sorted(EXPECTED)])
    ok = got == EXPECTED and cat == got and rows_of(fixture) == got
    return ok, 'blocks = document %d of %d, extra %d; generated catalog = blocks %s' % (len(got & EXPECTED), len(EXPECTED), len(got - EXPECTED), cat == got)


def real(a):
    cat_path, met_path = a[:2]
    if not os.path.isfile(cat_path):
        print('L-T16 REAL NOT_READY: no %s' % cat_path); return False
    make, label = LC.IF.load_engine(None); e = make(dict(coins=['X'], start_us=P.D21 + P.US))
    txt = open(cat_path).read(); cat = rows_of(txt); blk = {(x['code'], float(x['step_s']), x['card']) for x in e.blocks()}
    met = list(csv.DictReader(open(met_path), delimiter='\t')) if os.path.isfile(met_path) else []
    crow = {r['code']: r for r in csv.DictReader(io.StringIO(txt), delimiter='\t')}; bad = []
    for m in met:
        c = m.get('code')
        if c in crow:
            bad += ['%s.%s' % (c, k) for k in m if k in crow[c] and k != 'code' and m[k] != crow[c][k]]
    ok = cat == blk == EXPECTED and not bad
    print('L-T16 REAL %s catalog = blocks %s, = document %s, METRICS_V1 shared columns differing %d %s' % ('PASS' if ok else 'FAIL', cat == blk,
          cat == EXPECTED, len(bad), bad[:5])); return ok


if __name__ == '__main__':
    if '--real' in sys.argv:
        sys.exit(0 if real(sys.argv[sys.argv.index('--real') + 1:]) else 1)
    ok = LC.run('L-T16', check, ['catalog_drift'])
    sys.exit(0 if ok else 1)
