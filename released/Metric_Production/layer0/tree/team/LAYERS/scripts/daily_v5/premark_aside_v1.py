#!/usr/bin/env python3
"""premark_aside_v1.py (LAYERS, 22 Oct 2026; J20261494): THE PACK RECORDS MADE BEFORE THEIR DAY'S DATA. A year day D's ready step makes the
reader-days of every IN reader-map row, TRUTH_MINUTE's D+1 too (L0B_READER_MAP_V4: book_ticker_v2 and quotes_v2 -2..+1); on the daily
build D+1's raw is not there yet, so the packer writes DONE/<reader>_<D+1> with every coin NO_FILE (21 Oct's run: book_ticker_v2_20261022,
quotes_v2_20261022, 86 of 86). day_build_v58.marker_syms counts NO_FILE rows as held, so on D+1's own run the packer builds nothing and the
pack probe STOPS layer 0. This tool, run in D's layer 0 job BEFORE run_day (the union receipt of D is there by its gate), moves aside every
marker DONE/<reader>_<D> (and _v<k>) of the packs root that (a) has coin rows, (b) EVERY row NO_FILE, and (c) for at least one of its
coins the raw file of D is now in the Tardis union (by the reader's file name; a reader not in RAW is named, never moved). A marker with
one OK row, or whose coins still have no raw, stays (a coin truly without a file that day is the reader's NO_FILE, as always).
The move: os.rename into <aside>/<name>.made_before_raw_<UTC> (same disk; never over a file; the aside folder outside DONE so no glob
of the day build sees it). One TSV line a move in --receipt. Nothing else is touched, nothing deleted.
  python3 -B premark_aside_v1.py --packs <K> --day <D> --union <tardis_union root> --aside <dir> [--receipt <tsv>] [--dry]
  python3 -B premark_aside_v1.py --selftest
Prints 'PREMARK <D>: <n> markers of D, <m> moved aside (<names>), <k> kept (<why>)'; exit 0, 2 on a usage fault."""
import argparse, datetime as dt, glob, os, re, sys, time

RAW = {'book_ticker_v2': 'binance-futures/book_ticker_%s_%s.csv.gz', 'quotes_v2': 'binance-futures/quotes_%s_%s.csv.gz',
       'book_snapshot_25_v1': 'binance-futures/book_snapshot_25_%s_%s.csv.gz', 'derivative_ticker_v2': 'binance-futures/derivative_ticker_%s_%s.csv.gz',
       'liquidations_v6': 'binance-futures/liquidations_%s_%s.csv.gz', 'liquidations_v7': 'binance-futures/liquidations_%s_%s.csv.gz',
       'trades_v1': 'binance-futures/trades_%s_%s.csv.gz'}


def rows(p):
    out = []
    for l in open(p, errors='replace'):
        x = l.rstrip('\n').split('\t')
        if l.startswith('#') or len(x) < 3 or x[0] == 'coin':
            continue
        out.append(x)
    return out


def markers(K, D):
    d = os.path.join(K, 'DONE')
    return sorted(p for p in glob.glob(os.path.join(d, '*_%s' % D)) + glob.glob(os.path.join(d, '*_%s_v[0-9]*' % D)) if os.path.isfile(p))


def reader_of(name, D):
    m = re.match(r'^(.+)_%s(_v\d+)?$' % D, name)
    return m.group(1) if m else None


def plan(K, D, U):
    dd = dt.datetime.strptime(D, '%Y%m%d').strftime('%Y-%m-%d'); mv, keep = [], []
    for p in markers(K, D):
        n = os.path.basename(p); r = reader_of(n, D); rs = rows(p)
        if not rs:
            keep.append((n, 'no coin rows')); continue
        if any(x[2] != 'NO_FILE' for x in rs):
            keep.append((n, 'a row is not NO_FILE')); continue
        if r not in RAW:
            keep.append((n, 'reader %s: its raw name is not known here' % r)); continue
        have = [x[1] for x in rs if os.path.exists(os.path.join(U, RAW[r] % (x[1], dd)))]
        if not have:
            keep.append((n, 'every coin NO_FILE and no raw file of %s in the union yet' % D)); continue
        mv.append((p, n, len(rs), len(have)))
    return mv, keep


def main(argv):
    if argv[:1] == ['--selftest']:
        return selftest()
    ap = argparse.ArgumentParser(); ap.add_argument('--packs', required=True); ap.add_argument('--day', required=True)
    ap.add_argument('--union', required=True); ap.add_argument('--aside', required=True); ap.add_argument('--receipt'); ap.add_argument('--dry', action='store_true')
    a = ap.parse_args(argv)
    if not re.match(r'^\d{8}$', a.day) or not os.path.isdir(os.path.join(a.packs, 'DONE')) or not os.path.isdir(a.union):
        print('USAGE: --day YYYYMMDD, --packs with DONE/, --union a folder'); return 2
    if os.path.realpath(a.aside).startswith(os.path.realpath(os.path.join(a.packs, 'DONE')) + os.sep):
        print('USAGE: --aside inside DONE: the day build would still read it'); return 2
    mv, keep = plan(a.packs, a.day, a.union); done = []
    stamp = time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())
    for p, n, nr, nh in mv:
        t = os.path.join(a.aside, '%s.made_before_raw_%s' % (n, stamp))
        if a.dry:
            done.append('%s (DRY)' % n); continue
        os.makedirs(a.aside, exist_ok=True)
        if os.path.lexists(t):
            keep.append((n, 'the aside name is there')); continue
        os.rename(p, t); done.append(n)
        if a.receipt:
            with open(a.receipt, 'a') as f:
                f.write('%s\t%s\t%s\t%d rows NO_FILE, %d raw files there now\n' % (stamp, p, t, nr, nh))
    print('PREMARK %s: %d markers of %s, %d moved aside (%s), %d kept (%s)' % (a.day, len(mv) + len(keep) - sum(1 for k in keep if k[1] == 'the aside name is there'),
          a.day, len(done), ', '.join(done) or 'none', len(keep), '; '.join('%s: %s' % k for k in keep[:8]) or 'none'))
    return 0


def selftest():
    import tempfile, io, contextlib
    t = tempfile.mkdtemp(prefix='premark_'); K = os.path.join(t, 'packs'); U = os.path.join(t, 'union'); A = os.path.join(t, 'aside')
    os.makedirs(os.path.join(K, 'DONE')); os.makedirs(os.path.join(U, 'binance-futures')); D = '20261022'; res = []
    def mk(n, st):
        open(os.path.join(K, 'DONE', n), 'w').write('# DAYB marker x\ncoin\tsymbol\tstatus\tbytes\tseconds\tpacks\n' +
                                                    ''.join('%s\t%sUSDT\t%s\t0\t0.0\t\n' % (c, c, s) for c, s in st))
    mk('book_ticker_v2_20261022', [('BTC', 'NO_FILE'), ('ETH', 'NO_FILE')])            # made before the data: raw now there -> aside
    mk('quotes_v2_20261022', [('BTC', 'NO_FILE')])                                      # raw not there yet -> kept
    mk('trades_v1_20261022', [('BTC', 'OK'), ('ETH', 'NO_FILE')])                      # a real pack -> kept
    mk('book_ticker_v2_20261021', [('BTC', 'NO_FILE')])                                 # another day -> untouched
    mk('mystery_v1_20261022', [('BTC', 'NO_FILE')])                                     # an unknown reader -> kept, named
    mk('book_ticker_v2_20261022_v2', [('SOL', 'NO_FILE')])                              # an edition marker, its raw there -> aside
    for s in ('BTCUSDT', 'SOLUSDT'):
        open(os.path.join(U, 'binance-futures', 'book_ticker_%s_2026-10-22.csv.gz' % s), 'w').write('x')
    open(os.path.join(U, 'binance-futures', 'trades_BTCUSDT_2026-10-22.csv.gz'), 'w').write('x')
    o = io.StringIO()
    with contextlib.redirect_stdout(o):
        rc = main(['--packs', K, '--day', D, '--union', U, '--aside', A, '--dry'])
    res.append(('S1 --dry moves nothing', rc == 0 and os.path.exists(os.path.join(K, 'DONE', 'book_ticker_v2_20261022')) and not os.path.exists(A)))
    o = io.StringIO()
    with contextlib.redirect_stdout(o):
        rc = main(['--packs', K, '--day', D, '--union', U, '--aside', A, '--receipt', os.path.join(t, 'R.tsv')])
    left = sorted(os.listdir(os.path.join(K, 'DONE'))); gone = sorted(n.split('.made_before_raw_')[0] for n in os.listdir(A))
    res.append(('S2 the all-NO_FILE markers of D whose raw is there now are moved aside (base and _v2)', gone == ['book_ticker_v2_20261022', 'book_ticker_v2_20261022_v2']))
    res.append(('S3 a raw-less one, a real pack, another day and an unknown reader stay', left == ['book_ticker_v2_20261021', 'mystery_v1_20261022', 'quotes_v2_20261022', 'trades_v1_20261022']))
    res.append(('S4 one receipt line a move; the summary names both', len(open(os.path.join(t, 'R.tsv')).read().splitlines()) == 2 and '2 moved aside' in o.getvalue()))
    o = io.StringIO()
    with contextlib.redirect_stdout(o):
        rc = main(['--packs', K, '--day', D, '--union', U, '--aside', os.path.join(K, 'DONE', 'x')])
    res.append(('S5 an aside folder inside DONE is refused', rc == 2))
    o = io.StringIO()
    with contextlib.redirect_stdout(o):
        rc = main(['--packs', K, '--day', D, '--union', U, '--aside', A])
    res.append(('S6 a second run moves nothing more', rc == 0 and '0 moved aside' in o.getvalue() and len(os.listdir(A)) == 2))
    for n, k in res:
        print(('OK   ' if k else 'FAIL ') + n)
    bad = [n for n, k in res if not k]
    print('%d of %d OK' % (len(res) - len(bad), len(res)))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
