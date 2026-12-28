#!/usr/bin/env python3
"""l0b_bycoin_v3.py: the coin view of a built day, EACH PART READ ONCE (LAYERS, 11 Oct 2026, PAPER F258; for the owner's 20 minutes:
job 11268's close spent 89.6 s in l0b_bycoin_v2 (eb6c510ce8f73157), whose 8 workers each read all 161,762,632 rows of every part).
= l0b_bycoin_v2.py (E1R for the JUDGE: the same banner (this file's sha16 as the tool), header, rows, row order, file names, gzip
('xb', mtime 0, level 6, no name, ONE stream per coin), INDEX.tsv, checks and the last line) with ONE change, the cut in two stages:
  1. MAP: the producers are split over K processes (by file size, the largest first); each reads ITS parts once (text, utf-8, as v2) and
     writes, per (producer, coin), the rows v2 would write for them ('P<tab>name<tab>rest') into a temp gzip at level 1, in file order;
     it returns, per coin, its rows, producers and names counts (a producer is in one process only, so the counts add up), and per
     producer its rows; a coin name with '/' or a leading '.' stops it (BAD COIN, as v2, said by the parent: v2's worker raises
     SystemExit, which a Pool does not pass back, so v2 waits for ever there).
  2. JOIN: the coins are split over K processes; each writes its coins' files as v2 does (the banner, the header, then for each producer
     in v2's order its temp rows, as they are), so a coin file is v2's byte for byte but the banner's tool sha16 (deflate's output does
     not depend on how the bytes are handed to it). The temp files are this tool's own scratch, outside the day folder (DB2_BYCOIN_TMP,
     else the system's temp folder), removed after the join; DB2_BYCOIN_TMPLEVEL sets their gzip level (default 1; 0: plain files, the
     fastest, about the day's text in size).
The checks before any cut (every producer's sha16 against the ledger) and after (each producer's rows summed against the ledger) are
v2's. --banner-tool <sha16> (proofs only) writes that sha16 into the banner instead of this file's, so a coin file can be compared with
v2's byte for byte.
Use: python3 l0b_bycoin_v3.py <D> [<root>] [--workers K] [--banner-tool <sha16>]
"""
import gzip, hashlib, os, re, shutil, sys, tempfile, time
from multiprocessing import Pool

HEAD = 'producer\tname\tas_of_us\tvalue\tknown_at_us\tstale\tempty_reason\tflags\n'


def sha16(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''):
            h.update(b)
    return h.hexdigest()[:16]


TOOL = sha16(os.path.abspath(__file__))


def cname(coin):
    """a coin's temp file name: hex of its utf-8, so no two coins can share a name on any disk"""
    return coin.encode('utf-8').hex()


def tmp_writer(path, level):
    """a temp file for writing bytes: plain at level 0, else a gzip stream at that level"""
    if level == 0:
        return open(path, 'xb')
    return gzip.GzipFile(filename='', mode='wb', fileobj=open(path, 'xb'), mtime=0, compresslevel=level)


def tmp_close(w, level):
    if level == 0:
        w.close()
    else:
        fo = w.fileobj; w.close(); fo.close()


def map_part(a):
    """stage 1, one process: each of its producers' parts read once; per (producer, coin) a temp file of v2's rows, in file order"""
    d, tmp, group, level = a
    cnt = {}; prods = {}; names = {}; per = {}
    for P in group:
        f = os.path.join(d, P + '.tsv.gz'); n = 0; st = {}
        od = os.path.join(tmp, P); os.makedirs(od)
        with gzip.open(f, 'rt', encoding='utf-8') as fh:
            fh.readline(); fh.readline()
            for line in fh:
                name, coin, rest = line.split('\t', 2)
                s = st.get(coin)
                if s is None:
                    if '/' in coin or coin.startswith('.'):
                        raise RuntimeError('BAD COIN %r in %s' % (coin, P))         # an Exception: a SystemExit in a Pool worker hangs the pool (v2)
                    s = st[coin] = [[], set(), 0, tmp_writer(os.path.join(od, cname(coin) + '.t'), level)]
                s[0].append(P + '\t' + name + '\t' + rest); s[1].add(name); s[2] += 1; n += 1
                if len(s[0]) >= 8192:
                    s[3].write(''.join(s[0]).encode()); s[0] = []
        for coin, s in st.items():
            if s[0]:
                s[3].write(''.join(s[0]).encode())
            tmp_close(s[3], level)
            cnt[coin] = cnt.get(coin, 0) + s[2]; prods[coin] = prods.get(coin, 0) + 1; names[coin] = names.get(coin, 0) + len(s[1])
        per[P] = n
    return dict(cnt=cnt, prods=prods, names=names, per=per)


def join_part(a):
    """stage 2, one process: its coins' files, each as v2 writes it: banner, header, then each producer's temp rows in v2's order"""
    od, tmp, D, man, msha, tool, ps, coins, level = a
    for coin in coins:
        g = gzip.GzipFile(filename='', mode='wb', fileobj=open(os.path.join(od, coin + '.tsv.gz'), 'xb'), mtime=0, compresslevel=6)
        g.write(('# era TARDIS; l0b by_coin %s; day %s; coin %s; manifest %s %s\n' % (tool, D, coin, man, msha) + HEAD).encode())
        for P in ps:
            p = os.path.join(tmp, P, cname(coin) + '.t')
            if os.path.exists(p):
                with (open(p, 'rb') if level == 0 else gzip.open(p, 'rb')) as c:
                    shutil.copyfileobj(c, g, 1 << 22)
        fo = g.fileobj; g.close(); fo.close()
    return len(coins)


def split_by(items, weight, K):
    """K groups, the heaviest first into the lightest group (LPT); each group keeps the given order"""
    order = sorted(items, key=lambda x: -weight(x)); load = [0] * K; grp = [[] for _ in range(K)]
    for x in order:
        i = load.index(min(load)); grp[i].append(x); load[i] += weight(x)
    rank = dict((x, i) for i, x in enumerate(items))
    return [sorted(g, key=lambda x: rank[x]) for g in grp if g]


def main():
    t0 = time.time(); a = [x for x in sys.argv[1:]]
    K = 8; tool = TOOL
    if '--workers' in a:
        i = a.index('--workers'); K = int(a[i + 1]); del a[i:i + 2]
    if '--banner-tool' in a:
        i = a.index('--banner-tool'); tool = a[i + 1]; del a[i:i + 2]
        if not re.match(r'^[0-9a-f]{16}$', tool):
            raise SystemExit('--banner-tool wants a sha16')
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
    for r in rows:                                                    # every producer file against the ledger, before any cut (v2)
        f = os.path.join(d, r['producer'] + '.tsv.gz')
        if sha16(f) != r['file_sha16']:
            raise SystemExit('SHA16 DIFFERS for %s: file %s, ledger %s' % (r['producer'], sha16(f), r['file_sha16']))
        want += int(r['rows'])
    ps = [r['producer'] for r in rows]
    base = os.environ.get('DB2_BYCOIN_TMP') or None; level = int(os.environ.get('DB2_BYCOIN_TMPLEVEL') or 1)
    if not 0 <= level <= 9:
        raise SystemExit('DB2_BYCOIN_TMPLEVEL %d: 0 to 9' % level)
    if base and (os.path.realpath(base) + os.sep).startswith(os.path.realpath(d) + os.sep):
        raise SystemExit('the temp folder %s is inside the day folder %s' % (base, d))
    if base:
        os.makedirs(base, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix='bycoin_v3_%s_' % D, dir=base)
    try:
        os.makedirs(od)
        size = dict((P, os.path.getsize(os.path.join(d, P + '.tsv.gz'))) for P in ps)
        t1 = time.time()
        with Pool(K) as pool:
            try:
                res = pool.map(map_part, [(d, tmp, g, level) for g in split_by(ps, lambda P: size[P], K)])
            except RuntimeError as e:
                raise SystemExit(str(e))
        t2 = time.time()
        cnt = {}; np = {}; nn = {}; per = {}
        for x in res:
            for c, v in x['cnt'].items():
                cnt[c] = cnt.get(c, 0) + v
            for c, v in x['prods'].items():
                np[c] = np.get(c, 0) + v
            for c, v in x['names'].items():
                nn[c] = nn.get(c, 0) + v
            per.update(x['per'])
        for r in rows:
            n = per.get(r['producer'], 0)
            if n != int(r['rows']):
                raise SystemExit('ROWS DIFFER for %s: file %d, ledger %s' % (r['producer'], n, r['rows']))
        coins = sorted(cnt)
        with Pool(K) as pool:
            pool.map(join_part, [(od, tmp, D, man, msha, tool, ps, g, level) for g in split_by(coins, lambda c: cnt[c], K)])
        t3 = time.time()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    with open(os.path.join(od, 'INDEX.tsv'), 'x') as fh:
        fh.write('coin\trows\tproducers\tnames\tfile\tfile_sha16\n')
        for coin in sorted(cnt, key=lambda c: (c != 'MARKET', c)):
            p = os.path.join(od, coin + '.tsv.gz')
            fh.write('%s\t%d\t%d\t%d\t%s\t%s\n' % (coin, cnt[coin], np[coin], nn[coin], p, sha16(p)))
    got = sum(cnt.values())
    print('BYCOIN %s %s: %d coins, %d rows (ledger %d): %s, %.1f s, %d workers, tool %s (v3: map %.1f s, join %.1f s, temp level %d%s)' % (
        D, out, len(cnt), got, want, 'EQUAL' if got == want else 'DIFFERENT', time.time() - t0, K, TOOL, t2 - t1, t3 - t2, level,
        ('; banner tool %s' % tool) if tool != TOOL else ''))
    if got != want:
        raise SystemExit(3)


if __name__ == '__main__':
    main()
