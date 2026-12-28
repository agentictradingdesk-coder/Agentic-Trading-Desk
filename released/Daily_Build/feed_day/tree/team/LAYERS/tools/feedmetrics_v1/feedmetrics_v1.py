#!/usr/bin/env python3
"""feedmetrics_v1.py (LAYERS, 28 Oct 2026; QUANT 10:45:18Z + 10:51:20Z, asked for by the owner): the
Binance top-trader long/short ACCOUNT ratio of day D from OUR recorder (feed_v2 sealed topLongShort, REST polls of 5-minute periods) as ONE
file for the daily intel: <out>/topLongShort_<YYYY-MM-DD>.csv.gz, columns symbol,timestamp_ms,long_short_ratio,long_account,short_account
(exact decimals from mantissa x 10^exponent, never a float; the period stamp in ms), the periods of D only ([D 00:00, D+1 00:00) UTC), one row
a (symbol, period) (a repeat with the same values dropped; with other values a CONFLICT: the first received kept, counted), sorted by symbol
then period. The recorder polls each coin a few times an hour (not every 5 minutes): the file holds what was recorded, nothing filled.
Refused unless the feed sealed the 24 hours of D; an existing file is never replaced (rc 3). Prints one FEEDMETRICS line.
  python3 -B feedmetrics_v1.py D --feed <feed_v2> --out <dir>   |   python3 -B feedmetrics_v1.py --selftest"""
import argparse, datetime as dt, gzip, hashlib, os, sys, time
import numpy as np

COLS = ['symbol', 'ratio_m', 'ratio_e', 'long_acc_m', 'long_acc_e', 'short_acc_m', 'short_acc_e', 'timestamp', 'recv_wall_ns']
HEADER = 'symbol,timestamp_ms,long_short_ratio,long_account,short_account'
DAYMS = 86400000


def dec(m, e):
    m, e = int(m), int(e); neg = m < 0; s = str(abs(m))
    if e >= 0:
        t = s + '0' * e if m else '0'
    else:
        k = -e; s = s.rjust(k + 1, '0'); ip, fp = s[:-k], s[-k:].rstrip('0'); t = ip + ('.' + fp if fp else '')
    return ('-' if neg and t != '0' else '') + t


def manifest_files(feed, D, stream):
    """[(kind, path)] of the day's MANIFEST rows of the stream (kinds main and late); a listed file missing: REFUSED"""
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


NH = 24   # part day (--upto HH): hours 00..HH-1 (their files and late parts; timestamps before D + HH h)


def run(D, feed, out, log=print):
    import pyarrow.parquet as pq
    t0 = time.time(); base = os.path.join(feed, 'sealed', 'day=%s' % D)
    miss = [h for h in range(NH) if not os.path.exists(os.path.join(base, 'SEALED_%s%02d.ok' % (D, h)))]
    if miss:
        raise SystemExit('REFUSED: the feed sealed %d of %d hours of %s (missing %s)' % (NH - len(miss), NH, D, ','.join('%02d' % h for h in miss[:6])))
    rows = []; files = manifest_files(feed, D, 'topLongShort')       # every file the MANIFEST lists: hour files AND late parts; an hour with none = no rows
    if NH != 24:
        files = [(k, p) for k, p in files if int(os.path.basename(p)[5:7]) < NH]
    for kind, p in files:
        rows += pq.read_table(p, columns=COLS).to_pylist()
    lo = int(dt.datetime.strptime(D, '%Y%m%d').replace(tzinfo=dt.timezone.utc).timestamp()) * 1000; hi = lo + DAYMS if NH == 24 else lo + NH * 3600000
    rows = [r for r in rows if lo <= r['timestamp'] < hi]
    rows.sort(key=lambda r: (r['symbol'], r['timestamp'], r['recv_wall_ns']))
    seen = {}; rep = conf = 0; keep = []
    for r in rows:
        k = (r['symbol'], r['timestamp']); v = tuple(r[c] for c in COLS[1:7])
        if k in seen:
            rep += seen[k] == v; conf += seen[k] != v; continue
        seen[k] = v; keep.append(r)
    path = os.path.join(out, 'topLongShort_%s-%s-%s.csv.gz' % (D[:4], D[4:6], D[6:]))
    if os.path.exists(path):
        log('FEEDMETRICS %s: REFUSED, %s exists (never replaced)' % (D, path)); return 3
    os.makedirs(out, exist_ok=True); tmp = path + '.tmp_%d' % os.getpid()
    with gzip.open(tmp, 'wt') as f:
        f.write(HEADER + '\n')
        for r in keep:
            f.write('%s,%d,%s,%s,%s\n' % (r['symbol'], r['timestamp'], dec(r['ratio_m'], r['ratio_e']), dec(r['long_acc_m'], r['long_acc_e']), dec(r['short_acc_m'], r['short_acc_e'])))
    os.link(tmp, path); os.unlink(tmp)
    syms = len({r['symbol'] for r in keep})
    log('FEEDMETRICS %s: topLongShort (%d files, %d late) %d rows, %d symbols, %.1f periods a symbol (of 288), repeats %d, conflicts %d; %s %s; %.1f s'
        % (D, len(files), sum(1 for k, _ in files if k == 'late'), len(keep), syms, len(keep) / max(syms, 1), rep, conf, path, hashlib.sha256(open(path, 'rb').read()).hexdigest()[:16], time.time() - t0))
    return 0


def selftest():
    import tempfile, pyarrow as pa, pyarrow.parquet as pq
    res = []
    res.append(('M1 dec exact', [dec(15927, -4), dec(6143, -4), dec(5, 0), dec(10000, -4)] == ['1.5927', '0.6143', '5', '1']))
    t = tempfile.mkdtemp(prefix='feedmet_'); F = os.path.join(t, 'feed'); O = os.path.join(t, 'out'); D = '20261027'
    lo = int(dt.datetime(2026, 10, 27, tzinfo=dt.timezone.utc).timestamp()) * 1000; base = os.path.join(F, 'sealed', 'day=%s' % D); os.makedirs(os.path.join(base, 'topLongShort'))
    def hour(h, rs, late=None):
        cols = {c: [r[i] for r in rs] for i, c in enumerate(COLS)}
        name = 'hour=%02d.parquet' % h if late is None else 'hour=%02d.late_by_%s.parquet' % (h, late)
        with open(os.path.join(base, 'MANIFEST.tsv'), 'a') as mf:
            if mf.tell() == 0:
                mf.write('stream\thour\tkind\tfile\n')
            mf.write('topLongShort\t%s%02d\t%s\tday=%s/topLongShort/%s\n' % (D, h, 'main' if late is None else 'late', D, name))
        ty = dict(symbol=pa.string(), timestamp=pa.int64(), recv_wall_ns=pa.int64())
        pq.write_table(pa.table({c: pa.array(cols[c], ty.get(c, pa.int64() if not c.endswith('_e') else pa.int8())) for c in COLS}), os.path.join(base, 'topLongShort', name))
        open(os.path.join(base, 'SEALED_%s%02d.ok' % (D, h)), 'w').write('x')
    R = lambda s, T, r, la, sa, rv: (s, r, -4, la, -4, sa, -4, T, rv)
    for h in range(24):
        rs = []
        if h == 0:
            rs = [R('BTCUSDT', lo - 300000, 10000, 5000, 5000, 1), R('BTCUSDT', lo, 15927, 6143, 3857, 2), R('BTCUSDT', lo, 15927, 6143, 3857, 3),
                  R('ETHUSDT', lo + 300000, 9000, 4737, 5263, 4), R('ETHUSDT', lo + 300000, 9100, 4764, 5236, 5)]
        if h == 23:
            rs = [R('BTCUSDT', lo + DAYMS - 300000, 12000, 5455, 4545, 9), R('BTCUSDT', lo + DAYMS, 12000, 5455, 4545, 10)]
        if not rs:
            rs = [R('AAAUSDT', lo + h * 3600000, 10000, 5000, 5000, 7)]
        if h == 15:                                                   # an hour with no file (27 Oct: none in hour 15): sealed, no rows
            open(os.path.join(base, 'SEALED_%s%02d.ok' % (D, h)), 'w').write('x'); continue
        hour(h, rs)
    hour(14, [R('ZZZUSDT', lo + 14 * 3600000 + 300000, 20000, 6667, 3333, 99)], late='%s15' % D)   # a LATE part
    rc = run(D, F, O, log=lambda *x: None)
    lines = gzip.open(os.path.join(O, 'topLongShort_2026-10-27.csv.gz'), 'rt').read().splitlines()
    res.append(('M2 (v1b: MANIFEST main + late, an hour with no file = no rows) header, D only (D-1 and D+1 00:00 out), one row a period (repeat dropped), conflict keeps the first, sorted', rc == 0 and lines[0] == HEADER
                and lines[1:3] == ['AAAUSDT,%d,1,0.5,0.5' % (lo + 3600000), 'AAAUSDT,%d,1,0.5,0.5' % (lo + 7200000)]
                and 'BTCUSDT,%d,1.5927,0.6143,0.3857' % lo in lines and 'BTCUSDT,%d,1.2,0.5455,0.4545' % (lo + DAYMS - 300000) in lines
                and 'ETHUSDT,%d,0.9,0.4737,0.5263' % (lo + 300000) in lines and not any(str(lo - 300000) in l or str(lo + DAYMS) + ',' in l for l in lines)
                and len(lines) == 1 + 21 + 2 + 1 + 1 and 'ZZZUSDT,%d,2,0.6667,0.3333' % (lo + 14 * 3600000 + 300000) in lines))
    res.append(('M3 never replaced: rc 3, no temp left', run(D, F, O, log=lambda *x: None) == 3 and not [x for x in os.listdir(O) if '.tmp' in x]))
    os.remove(os.path.join(base, 'SEALED_%s05.ok' % D))
    try:
        run(D, F, os.path.join(t, 'o2'), log=lambda *x: None); ok = False
    except SystemExit as x:
        ok = 'REFUSED' in str(x) and 'missing 05' in str(x)
    res.append(('M4 a day not sealed is REFUSED', ok))
    for n, k in res:
        print(('OK   ' if k else 'FAIL ') + n)
    bad = [n for n, k in res if not k]; print('%d of %d OK' % (len(res) - len(bad), len(res))); return 0 if not bad else 1


def main(argv):
    if argv[:1] == ['--selftest']:
        return selftest()
    ap = argparse.ArgumentParser(); ap.add_argument('D'); ap.add_argument('--feed', required=True); ap.add_argument('--out', required=True); ap.add_argument('--upto', type=int); a = ap.parse_args(argv)
    global NH
    if a.upto is not None:
        if not 1 <= a.upto <= 23:
            raise SystemExit('REFUSED: --upto must be 1..23')
        NH = a.upto
    return run(a.D, a.feed, a.out)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
