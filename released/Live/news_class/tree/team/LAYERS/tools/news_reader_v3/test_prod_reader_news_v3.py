#!/usr/bin/env python3
"""test_prod_reader_news_v3.py (LAYERS, 23 Oct 2026; = test_prod_reader_news_v2 fa7d5a59 with v3 and N6-N8 for the GDELT kind): the units of prod_reader_news_v3, written before its first real use.
N1 planted rows: url = field 5; title = PAGE_TITLE of field 27 (with, without, empty tag); has_title.
N2 v1 tie (planted): every array v1 writes is equal in v2's pack (v2 only adds url, title, has_title).
N3 determinism: the same day built twice into two pack roots gives the same pack sha16; no .tmp file left (written whole).
N4 real-day tie (with --real D): v1 and v2 packs of a real GDELT day into temp pack roots: v1's arrays equal, rows with a url, rows with a title.
N5 mutants: url read from field 4, a greedy title match, has_title always True: each must fail N1.
  python3 -B test_prod_reader_news_v2.py [--real YYYYMMDD]   (temp roots under TMPDIR; set TMPDIR to WDBLACK in a job)"""
import hashlib, importlib.util, os, shutil, sys, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'testbed', 'value_audit', 'code', 'L0_y52f11', 'value_audit', 'code'))   # v1 imports paths_v1 from its home
V1 = os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'testbed', 'value_audit', 'code', 'L0_y52f11', 'value_audit', 'code'), 'prod_reader_news_v1.py')
V2 = os.path.join(HERE, 'prod_reader_news_v3.py')   # the tool under test (v3)
V2OLD = os.path.join(HERE, '..', 'news_reader_v2', 'prod_reader_news_v2.py')
D = '20261020'


def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


def gkg(rid, url, extras, src='example.com', themes='ECON_STOCKMARKET;TAX_FNCACT', tone='-1.5,2,3,4,5,6,7'):
    f = [''] * 27
    f[0], f[1], f[2], f[3], f[4], f[7], f[15], f[26] = rid, rid.split('-')[0], '1', src, url, themes, tone, extras
    return '\t'.join(f)


def plant(t):
    g = os.path.join(t, 'pull', 'gdelt_raw'); os.makedirs(g)
    rows = [gkg(D + '001500-1', 'https://a.example/1', '<PAGE_LINKS>x</PAGE_LINKS><PAGE_TITLE>Fed holds rates</PAGE_TITLE><PAGE_AUTHORS>z</PAGE_AUTHORS><PAGE_TITLE>second</PAGE_TITLE>'),
            gkg(D + '001500-2', 'https://b.example/2', '<PAGE_LINKS>y</PAGE_LINKS>'),
            gkg(D + '003000-1', 'https://c.example/3', '<PAGE_TITLE></PAGE_TITLE>')]
    open(os.path.join(g, 'gdelt_gkg_filtered_%s.csv' % D), 'w').write('\n'.join(rows) + '\n')
    open(os.path.join(g, 'SOURCE_MANIFEST.csv'), 'w').write(''.join('%s%02d%02d00,OK,x,%d\n' % (D, h, m, 2 if (h, m) == (0, 15) else (1 if (h, m) == (0, 30) else 0)) for h in range(24) for m in (0, 15, 30, 45)))
    return os.path.join(t, 'pull')


def n1(M, t):
    pull = plant(t); R = M.NewsReader(pull=pull, packs=os.path.join(t, 'packs_n1')); d = R.gdelt(D)
    return (list(map(str, d['url'])) == ['https://a.example/1', 'https://b.example/2', 'https://c.example/3']
            and list(map(str, d['title'])) == ['Fed holds rates', '', ''] and list(map(bool, d['has_title'])) == [True, False, False]
            and R.url(D, 0) == 'https://a.example/1' and R.title(D, 1) == '')


def pack_sha(packs):
    fs = sorted(f for f in os.listdir(os.path.join(packs, 'gdelt_filtered')) if f.endswith('.npz'))   # v3: packs by kind
    return [hashlib.sha256(open(os.path.join(packs, 'gdelt_filtered', f), 'rb').read()).hexdigest()[:16] for f in fs], os.listdir(os.path.join(packs, 'gdelt_filtered'))


def tie(M1, M2, pull, packs1, packs2, day):
    a = M1.NewsReader(pull=pull, packs=packs1).gdelt(day); b = M2.NewsReader(pull=pull, packs=packs2).gdelt(day)
    keys = [k for k in a if k != 'meta']
    eq = all(k in b and a[k].shape == b[k].shape and (np.array_equal(a[k], b[k], equal_nan=True) if a[k].dtype.kind == 'f' else np.array_equal(a[k], b[k])) for k in keys)
    ma = {k: v for k, v in a['meta'].items() if k not in ('module', 'module_sha16')}; mb = {k: v for k, v in b['meta'].items() if k not in ('module', 'module_sha16', 'gdelt_kind')}   # v3 adds gdelt_kind to the meta
    return eq and ma == mb and set(b) - set(a) == {'url', 'title', 'has_title'}, b


def main(argv):
    res = []
    M1 = load(V1, 'nv1'); M2 = load(V2, 'nv2')
    with tempfile.TemporaryDirectory() as t:
        res.append(('N1 url = field 5; title = the FIRST PAGE_TITLE of field 27; no tag and an empty tag = NO_TITLE', n1(M2, t)))
    with tempfile.TemporaryDirectory() as t:
        pull = plant(t); ok, _ = tie(M1, M2, pull, os.path.join(t, 'p1'), os.path.join(t, 'p2'), D)
        res.append(('N2 v1 tie on planted rows: every v1 array and the meta equal; v2 adds only url, title, has_title', ok))
    with tempfile.TemporaryDirectory() as t:
        pull = plant(t); M2.NewsReader(pull=pull, packs=os.path.join(t, 'a')).gdelt(D); M2.NewsReader(pull=pull, packs=os.path.join(t, 'b')).gdelt(D)
        sa, la = pack_sha(os.path.join(t, 'a')); sb, lb = pack_sha(os.path.join(t, 'b'))
        res.append(('N3 determinism: two builds, the same pack sha16; written whole (no .tmp left, a manifest beside the pack)',
                    sa == sb and len(sa) == 1 and not [f for f in la + lb if '.tmp' in f] and sum(f.endswith('.manifest.json') for f in la) == 1))
    src = open(V2).read()
    for name, a, b in (('url from field 4', "url=g(4)", "url=g(3)"), ('a greedy title', "r'<PAGE_TITLE>(.*?)</PAGE_TITLE>'", "r'<PAGE_TITLE>(.*)</PAGE_TITLE>'"),
                       ('has_title always True', "has_title=np.array([bool(x['title']) for x in R], dtype=bool)", "has_title=np.array([True for x in R], dtype=bool)")):
        with tempfile.TemporaryDirectory() as t:
            assert src.count(a) == 1, a
            mp = os.path.join(t, 'mut.py'); open(mp, 'w').write(src.replace(a, b)); Mm = load(mp, 'mut')
            try:
                killed = not n1(Mm, t)
            except Exception:
                killed = True
            res.append(('N5 mutant (%s) is caught by N1' % name, killed))
    # N6-N8 (v3): the GDELT kind
    with tempfile.TemporaryDirectory() as t:
        pull = plant(t); g = os.path.join(pull, 'gdelt_raw')
        open(os.path.join(g, 'gdelt_gkg_macro_%s.csv' % D), 'w').write(gkg(D + '004500-9', 'https://m.example/9', '<PAGE_TITLE>CPI beats</PAGE_TITLE>') + '\n')
        R = M2.NewsReader(pull=pull, packs=os.path.join(t, 'p')); dm = R.gdelt(D, 'macro'); df = R.gdelt(D); dp = R.gdelt(D, 'political')
        res.append(('N6 kind macro reads gdelt_gkg_macro_<D> only (1 row, its url and title); the default stays the filtered file (3 rows)',
                    list(map(str, dm['url'])) == ['https://m.example/9'] and R.title(D, 0, 'macro') == 'CPI beats' and len(df['url']) == 3))
        res.append(('N7 a missing political day is NO_FILE (has False, 0 rows), never another kind\'s file', dp['meta']['has'] is False and len(dp['url']) == 0 and R.has(D) is True))
        try:
            R.gdelt(D, 'sports'); ok = False
        except ValueError:
            ok = True
        res.append(('N8 an unknown kind is refused (ValueError)', ok))
        Mold = load(V2OLD, 'nv2old'); a = Mold.NewsReader(pull=pull, packs=os.path.join(t, 'q')).gdelt(D)
        res.append(('N9 v2 tie: the default (filtered) arrays equal v2\'s', all(np.array_equal(a[k], df[k], equal_nan=True) if a[k].dtype.kind == 'f' else np.array_equal(a[k], df[k]) for k in a if k != 'meta')))
    if '--real' in argv:
        day = argv[argv.index('--real') + 1]
        with tempfile.TemporaryDirectory() as t:
            R0 = M1.NewsReader()
            ok, b = tie(M1, M2, R0.pull, os.path.join(t, 'p1'), os.path.join(t, 'p2'), day)
            nu = int(sum(1 for u in b['url'] if str(u).startswith('http'))); nt = int(b['has_title'].sum()); n = len(b['url'])
            print('REAL %s: rows %d, with a url %d, with a title %d' % (day, n, nu, nt))
            res.append(('N4 real-day tie %s: v1 arrays equal, every row has a url, titles counted' % day, ok and n > 0 and nu == n))
            for k in ('macro', 'political'):
                d = M2.NewsReader(packs=os.path.join(t, 'pk_' + k)).gdelt(day, k); n = len(d['url'])
                raw = M2.NewsReader().files('gdelt', day, k)[0][0]
                first = open(raw, 'rb').readline().rstrip(b'\r\n').split(b'\t')[4].decode('utf-8', 'replace') if raw else None
                print('REAL %s %s: rows %d, with a title %d' % (day, k, n, int(d['has_title'].sum())))
                res.append(('N4 real %s %s: rows read, every row has a url, row 1 = the raw file\'s field 5' % (day, k), n > 0 and str(d['url'][0]) == first
                            and int(sum(1 for u in d['url'] if str(u).startswith('http'))) == n))
    for k, ok in res:
        print(('OK   ' if ok else 'FAIL ') + k)
    g = sum(1 for _, ok in res if ok); print('%d of %d OK' % (g, len(res)))
    return 0 if g == len(res) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
