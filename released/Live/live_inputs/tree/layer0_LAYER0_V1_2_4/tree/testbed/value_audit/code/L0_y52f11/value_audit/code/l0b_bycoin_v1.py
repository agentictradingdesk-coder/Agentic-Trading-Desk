#!/usr/bin/env python3
"""l0b_bycoin_v1.py: the coin view of a built day (UI_NUMBERS_INTERFACE_V1 V1.50, THE COIN VIEW). JUDGE, 5 Oct 2026.
Reads the day's newest ledger MANIFEST_<D>.tsv (or MANIFEST_<D>_r<k>.tsv, the highest k), checks every producer file's sha16 against
it, and cuts every producer's rows into one file per coin: <root>/<D>/by_coin/<COIN>.tsv.gz (a later cut goes to by_coin_r2/, ...;
nothing is ever written over: every file is opened with 'x').
  banner: '# era TARDIS; l0b by_coin <sha16 of this tool>; day <D>; coin <COIN>; manifest <file> <sha16>'
  header: producer name as_of_us value known_at_us stale empty_reason flags
  rows sorted by producer, name, as_of_us (each producer file is sorted by name, coin, as_of_us, so one coin's rows of a producer
  arrive in name, as_of_us order; the producers are taken in sorted order).
  INDEX.tsv beside: coin, rows, producers, names, file, file_sha16.
The cut checks that every coin file's rows add up to the ledger's rows of every producer, and refuses a file whose sha16 differs.
Use: python3 l0b_bycoin_v1.py <D> [<root>]   (root: ${DATA_DRIVE}/volat_l0b on the Mac, ~/mnt/WDBLACK/volat_l0b in the VM)
"""
import gzip, hashlib, os, re, sys, time

HEAD = 'producer\tname\tas_of_us\tvalue\tknown_at_us\tstale\tempty_reason\tflags\n'


def sha16(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''):
            h.update(b)
    return h.hexdigest()[:16]


TOOL = sha16(os.path.abspath(__file__))


def main():
    t0 = time.time(); D = sys.argv[1]
    root = sys.argv[2] if len(sys.argv) > 2 else next(r for r in ('${DATA_DRIVE}/volat_l0b', os.path.expanduser('~/mnt/WDBLACK/volat_l0b')) if os.path.isdir(r))
    d = os.path.join(root, D)
    mans = [n for n in os.listdir(d) if re.match(r'MANIFEST_%s(_r(\d+))?\.tsv$' % D, n)]
    if not mans:
        raise SystemExit('NO MANIFEST in %s' % d)
    man = max(mans, key=lambda n: int(re.search(r'_r(\d+)\.tsv$', n).group(1)) if '_r' in n else 1)
    mpath = os.path.join(d, man); msha = sha16(mpath)
    lines = open(mpath).read().splitlines()
    hdr = lines[1].split('\t'); rows = [dict(zip(hdr, l.split('\t'))) for l in lines[2:] if l.strip()]
    out = 'by_coin'; k = 1
    while os.path.exists(os.path.join(d, out)):
        k += 1; out = 'by_coin_r%d' % k
    od = os.path.join(d, out); os.makedirs(od)
    w = {}; cnt = {}; prods = {}; names = {}; want = 0
    for r in sorted(rows, key=lambda r: r['producer']):
        P = r['producer']; f = os.path.join(d, P + '.tsv.gz')
        if sha16(f) != r['file_sha16']:
            raise SystemExit('SHA16 DIFFERS for %s: file %s, ledger %s' % (P, sha16(f), r['file_sha16']))
        want += int(r['rows']); n = 0
        with gzip.open(f, 'rt', encoding='utf-8') as fh:
            fh.readline(); fh.readline()
            for line in fh:
                name, coin, rest = line.split('\t', 2)
                g = w.get(coin)
                if g is None:
                    if '/' in coin or coin.startswith('.'):
                        raise SystemExit('BAD COIN %r in %s' % (coin, P))
                    g = w[coin] = gzip.GzipFile(filename='', mode='wb', fileobj=open(os.path.join(od, coin + '.tsv.gz'), 'xb'), mtime=0, compresslevel=6)
                    g.write(('# era TARDIS; l0b by_coin %s; day %s; coin %s; manifest %s %s\n' % (TOOL, D, coin, man, msha) + HEAD).encode())
                    cnt[coin] = 0; prods[coin] = set(); names[coin] = set()
                g.write((P + '\t' + name + '\t' + rest).encode())
                cnt[coin] += 1; prods[coin].add(P); names[coin].add(P + ' ' + name); n += 1
        if n != int(r['rows']):
            raise SystemExit('ROWS DIFFER for %s: file %d, ledger %s' % (P, n, r['rows']))
    for coin, g in w.items():
        fo = g.fileobj; g.close(); fo.close()
    with open(os.path.join(od, 'INDEX.tsv'), 'x') as fh:
        fh.write('coin\trows\tproducers\tnames\tfile\tfile_sha16\n')
        for coin in sorted(w, key=lambda c: (c != 'MARKET', c)):
            p = os.path.join(od, coin + '.tsv.gz')
            fh.write('%s\t%d\t%d\t%d\t%s\t%s\n' % (coin, cnt[coin], len(prods[coin]), len(names[coin]), p, sha16(p)))
    got = sum(cnt.values())
    print('BYCOIN %s %s: %d coins, %d rows (ledger %d): %s, %.1f s, tool %s' % (D, out, len(w), got, want, 'EQUAL' if got == want else 'DIFFERENT', time.time() - t0, TOOL))
    if got != want:
        raise SystemExit(3)


if __name__ == '__main__':
    main()
