#!/usr/bin/env python3
"""feedagg_v2.py (LAYERS, 28 Oct 2026) = feedagg_v1.py bfa4643a4c7cb9c8 with ONE change: it reads EVERY file the day's MANIFEST.tsv lists
for aggTrade, the hour files (kind main) AND the LATE parts (kind late, day=D/aggTrade/hour=HH.late_by_<YYYYMMDDHH>.parquet: rows of hour
HH that reached the recorder after the hour was sealed, the REST gap fills among them). v1 read only hour=HH.parquet: on 27 Oct it left out
457,343 late rows (1.84%). An hour with no file is read as no rows; the 24 SEALED marks are still required. v1 follows.
feedagg_v1.py (LAYERS, 28 Oct 2026; QUANT 08:30:15Z + asked for by the owner): Binance USD-M aggTrades of
day D FROM OUR RECORDER, as the daily files of data.binance.vision, so X1.FLOWX (prod_reader_agg_trades_v3) reads them the night D ends:
the daily pulled VISION at D+1 ~02:14Z, before VISION publishes the day (MISSING 85 every day since 22 Oct: FLOWX S01..S10 NO_FILE).
IN:  <feed>/sealed/day=<D>/aggTrade/hour=00..23.parquet (all 24 sealed, SEALED_<D><HH>.ok each; refused otherwise). Columns used: symbol, a
     (agg id), p_m/p_e, q_m/q_e (price, quantity = mantissa x 10^exponent), f, l (first/last trade id), T (ms), m (buyer is maker),
     recv_wall_ns, arrival_seq. Rows of the recorder's REST gap fill are in the same stream (src) and count like live rows.
OUT: <out>/<SYM>-aggTrades-<YYYY-MM-DD>.zip, one CSV member <SYM>-aggTrades-<YYYY-MM-DD>.csv, VISION's header
     'agg_trade_id,price,quantity,first_trade_id,last_trade_id,transact_time,is_buyer_maker'; the rows of D by EXCHANGE time (T in
     [D 00:00, D+1 00:00) UTC, VISION's rule), one row per agg id (a repeat with the same values is dropped; with other values it is a
     CONFLICT: the first received kept, counted, named), in agg id order; prices and quantities as exact plain decimals (never E notation,
     no float: the mantissa's digits placed by the exponent, trailing zeros of the fraction dropped); maker 'true'/'false'.
     Written by temp name then rename; an existing file is never replaced (REFUSED). Then <out>/AGG_<D>.tsv (one row a symbol: rows,
     repeats, conflicts, first/last agg id, ids missing in between, rows from the REST fill, sha16 of the zip) is written LAST.
  python3 -B feedagg_v1.py D --feed <feed_v2> --out <dir> [--coins BTCUSDT,ETHUSDT]   |   python3 -B feedagg_v1.py --selftest"""
import argparse, datetime as dt, hashlib, io, os, sys, time, zipfile
import numpy as np

HEADER = 'agg_trade_id,price,quantity,first_trade_id,last_trade_id,transact_time,is_buyer_maker'
COLS = ['symbol', 'a', 'p_m', 'p_e', 'q_m', 'q_e', 'f', 'l', 'T', 'm', 'recv_wall_ns', 'arrival_seq']
DAYMS = 86400000


def dec(m, e):
    """exact plain decimal text of m x 10^e (ints); no float, no E notation"""
    m, e = int(m), int(e); neg = m < 0; s = str(abs(m))
    if e >= 0:
        t = s + '0' * e if m else '0'
    else:
        k = -e; s = s.rjust(k + 1, '0'); ip, fp = s[:-k], s[-k:].rstrip('0')
        t = ip + ('.' + fp if fp else '')
    return ('-' if neg and t != '0' else '') + t


def day_ms(D):
    return int(dt.datetime.strptime(D, '%Y%m%d').replace(tzinfo=dt.timezone.utc).timestamp()) * 1000


def manifest_files(feed, D, stream):
    """[(kind, path)] of the day's MANIFEST rows of the stream, kinds main and late, in MANIFEST order; a listed file missing: REFUSED"""
    mp = os.path.join(feed, 'sealed', 'day=%s' % D, 'MANIFEST.tsv'); out = []
    if not os.path.exists(mp):
        raise SystemExit('REFUSED: no %s' % mp)
    with open(mp) as f:
        head = f.readline().rstrip('\n').split('\t'); ix = {k: i for i, k in enumerate(head)}
        for ln in f:
            r = ln.rstrip('\n').split('\t')
            if r[ix['stream']] == stream and r[ix['kind']] in ('main', 'late'):
                p = os.path.join(feed, 'sealed', r[ix['file']])
                if not os.path.exists(p):
                    raise SystemExit('REFUSED: the MANIFEST lists %s, not there' % p)
                out.append((r[ix['kind']], p))
    return out


NH = 24   # part day (--upto HH): hours 00..HH-1 (their files and late parts; T before D + HH h)


def read_day(feed, D, coins=None):
    """the day's 24 sealed hours, memory-lean: numeric columns as numpy, the symbol as an int code (sym_names), src as 'not ws' (bool)"""
    import pyarrow.parquet as pq, pyarrow.compute as pc
    base = os.path.join(feed, 'sealed', 'day=%s' % D)
    miss = [h for h in range(NH) if not os.path.exists(os.path.join(base, 'SEALED_%s%02d.ok' % (D, h)))]
    if miss:
        raise SystemExit('REFUSED: the feed sealed %d of %d hours of %s (missing %s)' % (NH - len(miss), NH, D, ','.join('%02d' % h for h in miss[:6])))
    names = {}; parts = []; files = manifest_files(feed, D, 'aggTrade')                       # v2: main + late, as the MANIFEST lists them
    if NH != 24:
        files = [(k, p) for k, p in files if int(os.path.basename(p)[5:7]) < NH]
    for kind, p in files:
        flt = [('symbol', 'in', sorted(coins))] if coins else None
        has_src = 'src' in pq.read_schema(p).names
        t = pq.read_table(p, columns=COLS + (['src'] if has_src else []), filters=flt)
        enc = t.column('symbol').combine_chunks().dictionary_encode()
        dic = enc.dictionary.to_pylist(); loc = enc.indices.to_numpy(zero_copy_only=False)
        glob = np.array([names.setdefault(s, len(names)) for s in dic], np.int32)
        x = {c: t.column(c).to_numpy(zero_copy_only=False) for c in COLS if c != 'symbol'}
        x['sym'] = glob[loc] if len(loc) else np.zeros(0, np.int32)
        x['rest'] = pc.not_equal(t.column('src'), 'ws').to_numpy(zero_copy_only=False) if has_src else np.zeros(len(loc), bool)
        parts.append(x); del t, enc
    if not parts:
        raise SystemExit('REFUSED: the MANIFEST of %s lists no aggTrade file' % D)
    X = {c: np.concatenate([x[c] for x in parts]) for c in parts[0]}; del parts
    X['_late_files'] = sum(1 for k, _ in files if k == 'late')
    return X, [s for s, _ in sorted(names.items(), key=lambda kv: kv[1])]


def write_zip(path, name_csv, chunks):
    if os.path.exists(path):
        raise FileExistsError(path)                                  # never over an existing file: nothing written
    tmp = path + '.tmp_%d' % os.getpid()
    with zipfile.ZipFile(tmp, 'x', zipfile.ZIP_DEFLATED) as z:
        with z.open(name_csv, 'w') as w:
            for c in chunks:
                w.write(c.encode())
    os.link(tmp, path)                                               # fails if the name appeared meanwhile: the tmp stays, named
    os.unlink(tmp)


def lines_of(X, rows, chunk=200000):
    """the CSV text of the given rows (agg id order), HEADER first, in chunks (bounded memory)"""
    yield HEADER + '\n'
    for i in range(0, len(rows), chunk):
        r = rows[i:i + chunk]
        yield ''.join('%d,%s,%s,%d,%d,%d,%s\n' % (a, dec(pm, pe), dec(qm, qe), f, l, T, 'true' if m else 'false') for a, pm, pe, qm, qe, f, l, T, m in
                      zip(X['a'][r].tolist(), X['p_m'][r].tolist(), X['p_e'][r].tolist(), X['q_m'][r].tolist(), X['q_e'][r].tolist(),
                          X['f'][r].tolist(), X['l'][r].tolist(), X['T'][r].tolist(), X['m'][r].tolist()))


FIELDS = ('p_m', 'p_e', 'q_m', 'q_e', 'f', 'l', 'T', 'm')


def run(D, feed, out, coins=None, log=print):
    t0 = time.time(); X, names = read_day(feed, D, coins); lo = day_ms(D); hi = lo + DAYMS if NH == 24 else lo + NH * 3600000
    nlate = X.pop('_late_files'); n_all = len(X['T']); keep = np.flatnonzero((X['T'] >= lo) & (X['T'] < hi))
    os.makedirs(out, exist_ok=True); ymd = '%s-%s-%s' % (D[:4], D[4:6], D[6:]); rows = []; refused = []
    order = keep[np.lexsort((X['arrival_seq'][keep], X['recv_wall_ns'][keep], X['sym'][keep]))]    # by symbol, then receipt order
    sy = X['sym'][order]; cuts = np.flatnonzero(np.diff(sy)) + 1; groups = np.split(order, cuts) if len(order) else []
    for ix in groups:
        s = names[int(X['sym'][ix[0]])]
        a = X['a'][ix]; u, fi, inv = np.unique(a, return_index=True, return_inverse=True)   # fi: the first received of each id
        other = np.ones(len(ix), bool); other[fi] = False; oi = np.flatnonzero(other)
        diff = np.zeros(len(oi), bool)
        for c in FIELDS:
            diff |= X[c][ix[oi]] != X[c][ix[fi[inv[oi]]]]
        conf = int(diff.sum()); rep = len(oi) - conf
        keepi = ix[fi]                                                              # one row an id, in agg id order (np.unique sorts)
        name = '%s-aggTrades-%s' % (s, ymd); path = os.path.join(out, name + '.zip')
        try:
            write_zip(path, name + '.csv', lines_of(X, keepi))
        except FileExistsError:
            refused.append(s); continue
        gap = int(u[-1] - u[0] + 1 - len(u)) if len(u) else 0
        rows.append((s, len(keepi), rep, conf, int(u[0]), int(u[-1]), gap, int(X['rest'][keepi].sum()), hashlib.sha256(open(path, 'rb').read()).hexdigest()[:16]))
    rec = os.path.join(out, 'AGG_%s.tsv' % D)
    with open(rec + '.tmp', 'w') as f:
        f.write('symbol\trows\trepeats\tconflicts\tfirst_agg_id\tlast_agg_id\tids_missing\trows_rest_fill\tsha16\n')
        for r in rows:
            f.write('\t'.join(str(x) for x in r) + '\n')
    os.rename(rec + '.tmp', rec)
    log('FEEDAGG %s (v2, %d late files read): %d symbols written, %d refused (exists: %s); rows %d of %d read (T in the day); repeats %d, conflicts %d, ids missing %d; %.1f s'
        % (D, nlate, len(rows), len(refused), ','.join(refused[:5]) or '-', sum(r[1] for r in rows), n_all, sum(r[2] for r in rows), sum(r[3] for r in rows), sum(r[6] for r in rows), time.time() - t0))
    return 0 if not refused else 3


def selftest():
    import tempfile, pyarrow as pa, pyarrow.parquet as pq, importlib.util
    res = []
    res.append(('A1 dec: exact plain decimals', [dec(42706, -7), dec(295658, 0), dec(5, 3), dec(1200, -2), dec(7, -1), dec(0, -3), dec(11145694, 0), dec(123, -3)] ==
                ['0.0042706', '295658', '5000', '12', '0.7', '0', '11145694', '0.123']))
    t = tempfile.mkdtemp(prefix='feedagg_'); F = os.path.join(t, 'feed'); O = os.path.join(t, 'out'); D = '20261027'; lo = day_ms(D)
    base = os.path.join(F, 'sealed', 'day=%s' % D); os.makedirs(os.path.join(base, 'aggTrade'))
    def hour(h, rows, late=None):
        cols = {c: [] for c in COLS + ['src']}
        for r in rows:
            for c, v in zip(COLS + ['src'], r):
                cols[c].append(v)
        types = dict(symbol=pa.string(), a=pa.int64(), p_m=pa.int64(), p_e=pa.int8(), q_m=pa.int64(), q_e=pa.int8(), f=pa.int64(), l=pa.int64(), T=pa.int64(), m=pa.bool_(),
                     recv_wall_ns=pa.int64(), arrival_seq=pa.int64(), src=pa.string())
        name = 'hour=%02d.parquet' % h if late is None else 'hour=%02d.late_by_%s.parquet' % (h, late)
        pq.write_table(pa.table({c: pa.array(cols[c], types[c]) for c in cols}), os.path.join(base, 'aggTrade', name))
        open(os.path.join(base, 'SEALED_%s%02d.ok' % (D, h)), 'w').write('x')
        with open(os.path.join(base, 'MANIFEST.tsv'), 'a') as mf:
            if mf.tell() == 0:
                mf.write('stream\thour\tkind\tfile\n')
            mf.write('aggTrade\t%s%02d\t%s\tday=%s/aggTrade/%s\n' % (D, h, 'main' if late is None else 'late', D, name))
    R = lambda s, a, pm, pe, qm, qe, T, m=True, seq=0, src='ws': (s, a, pm, pe, qm, qe, a * 10, a * 10 + 2, T, m, (T + 50) * 10**6, seq, src)
    for h in range(23):
        hour(h, [R('BTCUSDT', 100 + h, 6500012, -2, 15, -3, lo + h * 3600000 + 5)] if h else
             [R('BTCUSDT', 99, 6500000, -2, 1, -3, lo - 20, seq=1),                       # T in D-1: left out
              R('BTCUSDT', 100, 6500012, -2, 15, -3, lo + 5, seq=2),
              R('BTCUSDT', 100, 6500012, -2, 15, -3, lo + 5, seq=3),                      # a repeat: dropped
              R('ETHUSDT', 7, 254, -1, 11145694, 0, lo + 9, False, seq=4, src='rest_fill'),
              R('ETHUSDT', 7, 255, -1, 11145694, 0, lo + 9, False, seq=5)])                # same id, other price: CONFLICT, first kept
    hour(23, [R('BTCUSDT', 130, 6500100, -2, 2, 0, lo + DAYMS - 1), R('BTCUSDT', 125, 6500100, -2, 2, 0, lo + 23 * 3600000, seq=9),
              R('BTCUSDT', 131, 6500100, -2, 2, 0, lo + DAYMS)])                          # T at D+1 00:00: left out
    hour(23, [R('BTCUSDT', 126, 6500100, -2, 3, 0, lo + 23 * 3600000 + 60000, seq=8, src='rest_fill')], late='%s00' % '20261028')   # v2: a LATE part of hour 23 (a REST fill)
    rc = run(D, F, O, log=lambda *x: None)
    rec = open(os.path.join(O, 'AGG_%s.tsv' % D)).read().splitlines()
    z = zipfile.ZipFile(os.path.join(O, 'BTCUSDT-aggTrades-2026-10-27.zip')); csv = z.read('BTCUSDT-aggTrades-2026-10-27.csv').decode().splitlines()
    res.append(('A2 VISION name, one CSV member, VISION header', z.namelist() == ['BTCUSDT-aggTrades-2026-10-27.csv'] and csv[0] == HEADER))
    ids = [int(l.split(',')[0]) for l in csv[1:]]
    res.append(('A3 rows of D by exchange time only (D-1 row and D+1 00:00 row out), agg id order, the repeat once; v2: the LATE row 126 is in', ids == sorted(ids) and 99 not in ids and 131 not in ids
                and ids.count(100) == 1 and ids[0] == 100 and ids[-1] == 130 and 125 in ids and 126 in ids))
    res.append(('A4 the row text: exact decimals, ms time, maker true/false', csv[1] == '100,65000.12,0.015,1000,1002,%d,true' % (lo + 5)))
    e = zipfile.ZipFile(os.path.join(O, 'ETHUSDT-aggTrades-2026-10-27.zip')).read('ETHUSDT-aggTrades-2026-10-27.csv').decode().splitlines()
    res.append(('A5 a CONFLICT keeps the first received (25.4), no E notation for 11145694', e[1:] == ['7,25.4,11145694,70,72,%d,false' % (lo + 9)]))
    rr = {l.split('\t')[0]: l.split('\t') for l in rec[1:]}
    res.append(('A6 the receipt: rows, repeats, conflicts, ids missing (100..130 has 26 rows with the late one: 5 missing), REST rows, sha16; rc 0',
                rc == 0 and rr['BTCUSDT'][1:4] == ['26', '1', '0'] and rr['BTCUSDT'][6] == '5' and rr['ETHUSDT'][1:4] == ['1', '0', '1'] and rr['ETHUSDT'][7] == '1' and len(rr['BTCUSDT'][8]) == 16))
    rc2 = run(D, F, O, log=lambda *x: None)
    res.append(('A7 a second run never replaces a file and leaves no temp file: rc 3, the zip unchanged', not [x for x in os.listdir(O) if '.tmp' in x] and rc2 == 3 and zipfile.ZipFile(os.path.join(O, 'BTCUSDT-aggTrades-2026-10-27.zip')).read('BTCUSDT-aggTrades-2026-10-27.csv').decode().splitlines() == csv))
    with open(os.path.join(base, 'MANIFEST.tsv'), 'a') as mf:
        mf.write('aggTrade\t%s07\tlate\tday=%s/aggTrade/hour=07.late_by_%s08.parquet\n' % (D, D, D))
    try:
        run(D, F, os.path.join(t, 'o3'), log=lambda *x: None); ok = False
    except SystemExit as x:
        ok = 'REFUSED' in str(x) and 'not there' in str(x)
    res.append(('A10 v2: a file the MANIFEST lists but not there is REFUSED', ok))
    os.remove(os.path.join(base, 'SEALED_%s23.ok' % D))
    try:
        run(D, F, os.path.join(t, 'o2'), log=lambda *x: None); ok = False
    except SystemExit as x:
        ok = 'REFUSED' in str(x) and 'missing 23' in str(x)
    res.append(('A8 a day not sealed (hour 23) is REFUSED', ok))
    RD = os.environ.get('AGG_READER_DIR')                                      # the real reader, when its folder is given
    if RD:
        sys.path.insert(0, RD); s_ = importlib.util.spec_from_file_location('ag3', os.path.join(RD, 'prod_reader_agg_trades_v3.py')); A3 = importlib.util.module_from_spec(s_); s_.loader.exec_module(A3)
        r = A3.build_pack('BTCUSDT', D, store=O, packs=os.path.join(t, 'packs')); p = r[0] if isinstance(r, tuple) else r
        meta = r[1] if isinstance(r, tuple) else {}
        zz = np.load(p) if isinstance(p, str) and p else None
        ok = zz is not None and list(zz['agg_id'][:3]) == [100, 101, 102] and int(zz['T'][0]) == (lo + 5) * 1000 and bool(zz['maker'][0]) and int(zz['bad'].sum()) == 0 and len(zz['agg_id']) == 26
        res.append(('A9 prod_reader_agg_trades_v3 reads the file: 26 rows, ids, T in us, maker, no bad row (status %s)' % (meta.get('status') if isinstance(meta, dict) else '?'), ok))
    else:
        res.append(('A9 SKIPPED (no AGG_READER_DIR): the real reader not tried', True))
    for n, k in res:
        print(('OK   ' if k else 'FAIL ') + n)
    bad = [n for n, k in res if not k]; print('%d of %d OK' % (len(res) - len(bad), len(res))); return 0 if not bad else 1


def main(argv):
    if argv[:1] == ['--selftest']:
        return selftest()
    ap = argparse.ArgumentParser(); ap.add_argument('D'); ap.add_argument('--feed', required=True); ap.add_argument('--out', required=True); ap.add_argument('--coins')
    ap.add_argument('--upto', type=int); a = ap.parse_args(argv)
    global NH
    if a.upto is not None:
        if not 1 <= a.upto <= 23:
            raise SystemExit('REFUSED: --upto must be 1..23')
        NH = a.upto
    return run(a.D, a.feed, a.out, set(a.coins.split(',')) if a.coins else None)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
