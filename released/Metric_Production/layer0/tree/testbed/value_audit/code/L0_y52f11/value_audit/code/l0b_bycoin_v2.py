#!/usr/bin/env python3
"""l0b_bycoin_v2.py: the coin view of a built day, IN PARALLEL (E1R for the JUDGE, 7 Oct 2026; FOR E1R 17:36:16Z (4), day_build_v56). PAPER F258.
= l0b_bycoin_v1.py (JUDGE, 5 Oct 2026: the same banner, header, rows, order, names, INDEX.tsv, checks) with ONE change: the cut runs in
--workers K processes (default 8), each owning the coins whose name falls to it (zlib.crc32(coin) % K), each reading every producer file and
writing only its own coins' files ('xb', gzip mtime 0, level 6, one stream per coin, rows in producer then file order as v1); the parent checks
every producer's sha16 against the ledger first, then sums each producer's rows over the workers against the ledger and writes INDEX.tsv.
A coin file's rows are the same as v1's, line for line; only the banner's tool sha16 is this file's.
Use: python3 l0b_bycoin_v2.py <D> [<root>] [--workers K]
"""
import gzip, hashlib, os, re, sys, time, zlib
from multiprocessing import Pool

HEAD = 'producer\tname\tas_of_us\tvalue\tknown_at_us\tstale\tempty_reason\tflags\n'


def sha16(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''):
            h.update(b)
    return h.hexdigest()[:16]


TOOL = sha16(os.path.abspath(__file__))


def part(a):
    """worker k of K: every producer file in order; write only the coins c with crc32(c) % K == k; return counts"""
    k, K, d, od, D, man, msha, prods_sorted = a
    w = {}; cnt = {}; prods = {}; names = {}; per = {}
    for P in prods_sorted:
        f = os.path.join(d, P + '.tsv.gz'); n = 0
        with gzip.open(f, 'rt', encoding='utf-8') as fh:
            fh.readline(); fh.readline()
            for line in fh:
                name, coin, rest = line.split('\t', 2)
                if zlib.crc32(coin.encode()) % K != k:
                    continue
                g = w.get(coin)
                if g is None:
                    if '/' in coin or coin.startswith('.'):
                        raise SystemExit('BAD COIN %r in %s' % (coin, P))
                    g = w[coin] = gzip.GzipFile(filename='', mode='wb', fileobj=open(os.path.join(od, coin + '.tsv.gz'), 'xb'), mtime=0, compresslevel=6)
                    g.write(('# era TARDIS; l0b by_coin %s; day %s; coin %s; manifest %s %s\n' % (TOOL, D, coin, man, msha) + HEAD).encode())
                    cnt[coin] = 0; prods[coin] = set(); names[coin] = set()
                g.write((P + '\t' + name + '\t' + rest).encode())
                cnt[coin] += 1; prods[coin].add(P); names[coin].add(P + ' ' + name); n += 1
        per[P] = n
    for coin, g in w.items():
        fo = g.fileobj; g.close(); fo.close()
    return dict(cnt=cnt, prods=dict((c, len(v)) for c, v in prods.items()), names=dict((c, len(v)) for c, v in names.items()), per=per)


def main():
    t0 = time.time(); a = [x for x in sys.argv[1:]]
    K = 8
    if '--workers' in a:
        i = a.index('--workers'); K = int(a[i + 1]); del a[i:i + 2]
    D = a[0]
    root = a[1] if len(a) > 1 else next(r for r in ('${DATA_DRIVE}/volat_l0b', os.path.expanduser('~/mnt/WDBLACK/volat_l0b')) if os.path.isdir(r))
    d = os.path.join(root, D)
    mans = [n for n in os.listdir(d) if re.match(r'MANIFEST_%s(_r(\d+))?\.tsv$' % D, n)]
    if not mans:
        raise SystemExit('NO MANIFEST in %s' % d)
    man = max(mans, key=lambda n: int(re.search(r'_r(\d+)\.tsv$', n).group(1)) if '_r' in n else 1)
    mpath = os.path.join(d, man); msha = sha16(mpath)
    lines = open(mpath).read().splitlines()
    hdr = lines[1].split('\t'); rows = [dict(zip(hdr, l.split('\t'))) for l in lines[2:] if l.strip()]
    out = 'by_coin'; j = 1
    while os.path.exists(os.path.join(d, out)):
        j += 1; out = 'by_coin_r%d' % j
    od = os.path.join(d, out)
    rows = sorted(rows, key=lambda r: r['producer']); want = 0
    for r in rows:                                                    # every producer file against the ledger, before any cut
        f = os.path.join(d, r['producer'] + '.tsv.gz')
        if sha16(f) != r['file_sha16']:
            raise SystemExit('SHA16 DIFFERS for %s: file %s, ledger %s' % (r['producer'], sha16(f), r['file_sha16']))
        want += int(r['rows'])
    os.makedirs(od)
    ps = [r['producer'] for r in rows]
    with Pool(K) as pool:
        res = pool.map(part, [(k, K, d, od, D, man, msha, ps) for k in range(K)])
    cnt = {}; np = {}; nn = {}
    for x in res:
        cnt.update(x['cnt']); np.update(x['prods']); nn.update(x['names'])
    for r in rows:
        n = sum(x['per'].get(r['producer'], 0) for x in res)
        if n != int(r['rows']):
            raise SystemExit('ROWS DIFFER for %s: file %d, ledger %s' % (r['producer'], n, r['rows']))
    with open(os.path.join(od, 'INDEX.tsv'), 'x') as fh:
        fh.write('coin\trows\tproducers\tnames\tfile\tfile_sha16\n')
        for coin in sorted(cnt, key=lambda c: (c != 'MARKET', c)):
            p = os.path.join(od, coin + '.tsv.gz')
            fh.write('%s\t%d\t%d\t%d\t%s\t%s\n' % (coin, cnt[coin], np[coin], nn[coin], p, sha16(p)))
    got = sum(cnt.values())
    print('BYCOIN %s %s: %d coins, %d rows (ledger %d): %s, %.1f s, %d workers, tool %s' % (D, out, len(cnt), got, want, 'EQUAL' if got == want else 'DIFFERENT', time.time() - t0, K, TOOL))
    if got != want:
        raise SystemExit(3)


if __name__ == '__main__':
    main()
