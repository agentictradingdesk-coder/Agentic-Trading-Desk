#!/usr/bin/env python3
"""remake_aside_v1.py (LAYERS, 30 Oct 2026; THE ; PLAN_REMAKE_2829_V1 R1). Before a
layer 0 remake of a FILLED feed day D (run_day_v48 --year-remake), sets aside by rename only (nothing deleted, never over a file):
  (1) every file feedfill_v1 FILLED or lagfix_v1 FIXED for D (receipts FILL_<D>_<stream>.tsv, LATE_<D>_<stream>.tsv) that the year's raw store holds: <Y>/build_raw/binance-futures/<name>
      -> <Y>/aside/remake_<TAG>/build_raw/<name>  (the roll then takes the filled file); a copy of the same size and mtime as the
      feed's filled file is already it and stays
  (2) <Y>/build_raw/MANIFEST_<D>.tsv -> <Y>/aside/remake_<TAG>/build_raw/MANIFEST_<D>.tsv (the roll writes it again)
  (2b) the year's packs of D made from the old raw (J20264277 rc 5: the pack probe found book_ticker_v2 of D NOT FRESH against the filled raw,
      and the packer keeps a reader-day whose marker exists): for each stream of --need that a pack reader reads (PACK_READERS),
      <Y>/packs/DONE/<reader>_<D> and every <Y>/packs/<reader>/<dir>/<D>.npz -> <Y>/aside/remake_<TAG>/packs/<same path>; for trades_v1 also
      the fill root's <Y>/packs/fill/DONE/trades_v1_<D>_fill, FILLED_MINUTES_<D>.tsv and every <Y>/packs/fill/trades_v1/<dir>/<D>.npz (a link
      or a filled pack) -> <Y>/aside/remake_<TAG>/packs_fill/<same path>. The run's ready make then packs D again from the filled raw.
  real mode only:
  (3) the stage's day: <stage>/day=<D> -> <stage>/_aside_remake_<TAG>/day=<D> (l0b_write_v3 refuses a part made from another text)
  (4) lab_days/day=<D>/BASE.<G> and TAIL.<G> of the groups -> lab_days/day=<D>/<part>.aside_remake_<TAG> (lab3's aside name: readers skip it)
  test mode only:
  (5) the test root: <troot>/lab_days/day=<D-1>/TAIL.<G> hard-linked from lab_days (the writer reads D-1's TAIL), <troot>/stage made.
REFUSES (rc 2, nothing moved) when a stream of --need has no receipt (fill first), the receipts name no FILLED row, an aside target exists, or (test) the test
root exists. Prints one line a move and 'REMAKE ASIDE <D> <MODE>: <n> moved, <k> linked'.
  python3 -B remake_aside_v1.py <D> <TAG> test|real --fu F --year Y --stage S --lab L --groups G,G,.. --need S,S,.. [--troot T] [--dry]  |  --selftest"""
import argparse, datetime as dt, glob, os, sys, tempfile

EX = 'binance-futures'
PACK_READERS = {'book_ticker': 'book_ticker_v2', 'trades': 'trades_v1'}   # the year's pack readers of the raw streams feedfill_v1 fills


def prev(D):
    return (dt.date(int(D[:4]), int(D[4:6]), int(D[6:])) - dt.timedelta(1)).strftime('%Y%m%d')


def filled(fu, D, need):
    """-> (FILLED file names of every receipt of D, the streams of need with no receipt)"""
    out = []; day = '%s-%s-%s' % (D[:4], D[4:6], D[6:])
    have = set()
    for p in sorted(glob.glob(os.path.join(fu, 'FILL_%s_*.tsv' % D))):
        if p.endswith('_HOURS.tsv') or p.endswith('_RANGES.tsv'):   # feedfill_v1's side receipts (no status column)
            continue
        rows = [l.rstrip('\n').split('\t') for l in open(p) if not l.startswith('#')]
        h = rows[0]; ix = {k: i for i, k in enumerate(h)}; have.add(os.path.basename(p)[len('FILL_%s_' % D):-4])
        out += ['%s_%s_%s.csv.gz' % (r[ix['stream']], r[ix['symbol']], day) for r in rows[1:] if len(r) == len(h) and r[ix['status']] == 'FILLED']
    for p in sorted(glob.glob(os.path.join(fu, 'LATE_%s_*.tsv' % D))):          # lagfix_v1's receipts: a FIXED file changed too
        if p.endswith('_HOURS.tsv'):
            continue
        rows = [l.rstrip('\n').split('\t') for l in open(p) if not l.startswith('#')]
        h = rows[0]; ix = {k: i for i, k in enumerate(h)}
        out += ['%s_%s_%s.csv.gz' % (r[ix['stream']], r[ix['symbol']], day) for r in rows[1:] if len(r) == len(h) and r[ix['status']] == 'FIXED']
    return sorted(set(out)), [s for s in need if s not in have]


def plan(a):
    D, T = a.D, a.TAG; mv, ln, bad = [], [], []
    names, miss = filled(a.fu, D, [x for x in a.need.split(',') if x])
    if miss:
        return mv, ln, ['no FILL_%s_<stream>.tsv for %s in %s: fill the day first' % (D, ', '.join(miss), a.fu)]
    if not names:
        bad.append('FILL_%s.tsv names no FILLED file: nothing to remake' % D)
    asd = os.path.join(a.year, 'aside', 'remake_%s' % T, 'build_raw')
    for n in names:
        p = os.path.join(a.year, 'build_raw', EX, n)
        if os.path.lexists(p):
            fu = os.path.join(a.fu, EX, n)
            if os.path.isfile(fu) and not os.path.islink(p) and (os.stat(p).st_size, int(os.stat(p).st_mtime)) == (os.stat(fu).st_size, int(os.stat(fu).st_mtime)):
                continue   # the copy is already the filled file (the roll keeps size and mtime): no second aside (WDBLACK space)
            mv.append((p, os.path.join(asd, n)))
    m = os.path.join(a.year, 'build_raw', 'MANIFEST_%s.tsv' % D)
    if os.path.exists(m):
        mv.append((m, os.path.join(asd, 'MANIFEST_%s.tsv' % D)))
    K = os.path.join(a.year, 'packs'); KF = os.path.join(K, 'fill'); ask = os.path.join(a.year, 'aside', 'remake_%s' % T)
    for st in [x for x in a.need.split(',') if x]:
        r = PACK_READERS.get(st)
        if not r:
            continue
        for p in [os.path.join(K, 'DONE', '%s_%s' % (r, D))] + sorted(glob.glob(os.path.join(K, r, '*', D + '.npz'))):
            if os.path.lexists(p):
                mv.append((p, os.path.join(ask, 'packs', os.path.relpath(p, K))))
        if r == 'trades_v1':
            for p in ([os.path.join(KF, 'DONE', 'trades_v1_%s_fill' % D), os.path.join(KF, 'DONE', 'FILLED_MINUTES_%s.tsv' % D)]
                      + sorted(glob.glob(os.path.join(KF, 'trades_v1', '*', D + '.npz')))):
                if os.path.lexists(p):
                    mv.append((p, os.path.join(ask, 'packs_fill', os.path.relpath(p, KF))))
    G = [g for g in a.groups.split(',') if g]
    if a.MODE == 'real':
        s = os.path.join(a.stage, 'day=%s' % D)
        if os.path.exists(s):
            mv.append((s, os.path.join(a.stage, '_aside_remake_%s' % T, 'day=%s' % D)))
        for g in G:
            for k in ('BASE', 'TAIL'):
                p = os.path.join(a.lab, 'day=%s' % D, '%s.%s' % (k, g))
                if os.path.exists(p):
                    mv.append((p, '%s.aside_remake_%s' % (p, T)))
    else:
        if not a.troot:
            bad.append('test mode needs --troot')
        elif os.path.exists(a.troot):
            bad.append('the test root %s exists' % a.troot)
        else:
            P = prev(D)
            for g in G:
                src = os.path.join(a.lab, 'day=%s' % P, 'TAIL.%s' % g)
                if os.path.isdir(src):
                    for dp, ds, fs in os.walk(src):
                        for f in fs:
                            s_ = os.path.join(dp, f)
                            ln.append((s_, os.path.join(a.troot, 'lab_days', 'day=%s' % P, os.path.relpath(s_, os.path.join(a.lab, 'day=%s' % P)))))
    for s_, d in mv:
        if os.path.lexists(d):
            bad.append('the aside target exists: %s' % d)
    return mv, ln, bad


def main(argv):
    if argv[:1] == ['--selftest']:
        return selftest()
    ap = argparse.ArgumentParser(); ap.add_argument('D'); ap.add_argument('TAG'); ap.add_argument('MODE', choices=('test', 'real'))
    for k in ('--fu', '--year', '--stage', '--lab', '--groups', '--need'):
        ap.add_argument(k, required=True)
    ap.add_argument('--troot'); ap.add_argument('--dry', action='store_true')
    a = ap.parse_args(argv)
    mv, ln, bad = plan(a)
    if bad:
        for b in bad:
            print('REFUSED: ' + b)
        print('REMAKE ASIDE %s %s: 0 moved (refused)' % (a.D, a.MODE)); return 2
    n = k = 0
    for s, d in mv:
        if a.dry:
            print('WOULD MOVE %s -> %s' % (s, d)); continue
        os.makedirs(os.path.dirname(d), exist_ok=True)
        if os.path.lexists(d):
            print('REFUSED: %s appeared meanwhile' % d); return 2
        os.rename(s, d); n += 1; print('MOVED %s -> %s' % (s, d), flush=True)
    if a.MODE == 'test' and not a.dry:
        os.makedirs(os.path.join(a.troot, 'stage')); os.makedirs(os.path.join(a.troot, 'lab_days'), exist_ok=True)
    for s, d in ln:
        if a.dry:
            continue
        os.makedirs(os.path.dirname(d), exist_ok=True); os.link(s, d); k += 1
    print('REMAKE ASIDE %s %s%s: %d %s, %d linked' % (a.D, a.MODE, ' DRY' if a.dry else '', len(mv) if a.dry else n, 'would move' if a.dry else 'moved',
          len(ln) if a.dry else k)); return 0


def selftest():
    import io, contextlib
    t = tempfile.mkdtemp(prefix='remakeaside_'); FU = os.path.join(t, 'fu'); Y = os.path.join(t, 'y'); S = os.path.join(t, 'stage'); L = os.path.join(t, 'lab')
    res = []; D = '20261028'; day = '2026-10-28'
    def w(p, x='x'):
        os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(x)
    def run(*a):
        o = io.StringIO()
        with contextlib.redirect_stdout(o):
            rc = main(list(a))
        return rc, o.getvalue()
    base = ['--fu', FU, '--year', Y, '--stage', S, '--lab', L, '--groups', 'C4,A1', '--need', 'book_ticker,trades']
    rc, out = run(D, 'r2', 'real', *base)
    res.append(('A1 no FILL_<D>.tsv: REFUSED, fill first', rc == 2 and 'fill the day first' in out))
    w(os.path.join(FU, 'FILL_%s_book_ticker.tsv' % D), '# FILL\nstream\tsymbol\tstatus\tours\n' 'book_ticker\tBTCUSDT\tFILLED\t1\n' 'book_ticker\tSOLUSDT\tFILLED\t1\n')
    w(os.path.join(FU, 'FILL_%s_book_ticker_RANGES.tsv' % D), '# R\nsymbol\tstart\tend\n' 'BTCUSDT\t1\t2\n')
    w(os.path.join(FU, 'FILL_%s_book_ticker_HOURS.tsv' % D), '# H\nsymbol\thour\tadded\n' 'BTCUSDT\t0\t5\n')
    rc, out = run(D, 'r2', 'real', *base)
    res.append(('A1b the trades receipt missing (need book_ticker,trades; the RANGES and HOURS side receipts beside are skipped, J20264212 KeyError): REFUSED, fill first',
                rc == 2 and 'trades' in out and 'fill the day first' in out))
    w(os.path.join(FU, 'FILL_%s_trades.tsv' % D), '# FILL\nstream\tsymbol\tstatus\tours\n' 'trades\tBTCUSDT\tNO_GAP\t1\n')
    w(os.path.join(FU, 'LATE_%s_book_ticker.tsv' % D), '# LATE\nstream\tsymbol\tstatus\trows\n' 'book_ticker\tETHUSDT\tFIXED\t5\n' 'book_ticker\tBTCUSDT\tFIXED\t5\n')
    w(os.path.join(FU, 'LATE_%s_book_ticker_HOURS.tsv' % D), 'symbol\thour\tlate\n' 'ETHUSDT\t00\t1\n')
    for n in ('book_ticker_BTCUSDT_%s.csv.gz' % day, 'trades_BTCUSDT_%s.csv.gz' % day, 'book_ticker_ETHUSDT_%s.csv.gz' % day):
        w(os.path.join(Y, 'build_raw', EX, n))
    w(os.path.join(FU, EX, 'book_ticker_BTCUSDT_%s.csv.gz' % day), 'filled')   # the feed's filled file: another size than the copy
    w(os.path.join(FU, EX, 'book_ticker_SOLUSDT_%s.csv.gz' % day), 'filled')
    w(os.path.join(Y, 'build_raw', EX, 'book_ticker_SOLUSDT_%s.csv.gz' % day), 'filled'); st_ = os.stat(os.path.join(FU, EX, 'book_ticker_SOLUSDT_%s.csv.gz' % day))
    os.utime(os.path.join(Y, 'build_raw', EX, 'book_ticker_SOLUSDT_%s.csv.gz' % day), (st_.st_atime, st_.st_mtime))   # SOL: the copy IS the filled file: stays
    w(os.path.join(Y, 'build_raw', 'MANIFEST_%s.tsv' % D)); w(os.path.join(Y, 'build_raw', 'MANIFEST_20261027.tsv'))
    K = os.path.join(Y, 'packs')
    for q in ('DONE/book_ticker_v2_%s' % D, 'book_ticker_v2/BTCUSDT/%s.npz' % D, 'book_ticker_v2/ETHUSDT/%s.npz' % D, 'book_ticker_v2/BTCUSDT/20261027.npz',
              'DONE/book_ticker_v2_20261027', 'DONE/trades_v1_%s' % D, 'trades_v1/BTC/%s.npz' % D, 'DONE/quotes_v2_%s' % D, 'quotes_v2/BTCUSDT/%s.npz' % D,
              'fill/DONE/trades_v1_%s_fill' % D, 'fill/DONE/FILLED_MINUTES_%s.tsv' % D, 'fill/trades_v1/ETH/%s.npz' % D):
        w(os.path.join(K, q))
    os.makedirs(os.path.join(K, 'fill', 'trades_v1', 'BTC')); os.symlink(os.path.join(K, 'trades_v1', 'BTC', D + '.npz'), os.path.join(K, 'fill', 'trades_v1', 'BTC', D + '.npz'))
    os.symlink(os.path.join(K, 'DONE', 'trades_v1_%s' % D), os.path.join(K, 'fill', 'DONE', 'trades_v1_%s' % D))
    w(os.path.join(S, 'day=%s' % D, 'BASE.C4', 'index.json'))
    for k in ('BASE', 'TAIL'):
        for g in ('C4', 'A1', 'C6'):
            w(os.path.join(L, 'day=%s' % D, '%s.%s' % (k, g), 'index.json'))
    w(os.path.join(L, 'day=20261027', 'TAIL.C4', 'index.json'), '27'); w(os.path.join(L, 'day=20261027', 'TAIL.C4', 'C4.S01.v.lz4'), '27v')
    w(os.path.join(L, 'day=20261027', 'BASE.C4', 'index.json'), '27b')
    rc, out = run(D, 'r2', 'real', *(base + ['--dry']))
    res.append(('A2 --dry real: the FILLED or lagfix FIXED files the raw store holds (BTC book_ticker in both receipts, once; ETH only FIXED by lagfix (replaces SOL\'s count); '
                'SOL held but already the filled file (size, mtime): stays; trades NO_GAP), MANIFEST_<D>, the packs of D '
                '(book_ticker_v2: marker + 2; trades_v1: marker + 1; fill: marker, minutes, the BTC link, the ETH pack), the stage day, '
                'BASE and TAIL of C4 and A1 = 2 + 1 + 3 + 2 + 4 + 1 + 4 = 17; nothing moved', rc == 0 and 'REMAKE ASIDE 20261028 real DRY: 17 would move' in out
                and os.path.isfile(os.path.join(L, 'day=%s' % D, 'BASE.C4', 'index.json'))))
    rc, out = run(D, 'r2', 'test', *(base + ['--troot', os.path.join(t, 'troot')]))
    tr = os.path.join(t, 'troot')
    KA = os.path.join(Y, 'aside', 'remake_r2')
    res.append(('A3 test: the raw store and packs asides only (12: the FILLED file, the FIXED file, the manifest, 9 of packs); stage and lab_days untouched; the test root holds D-1 TAIL.C4 '
                'hard-linked (2 files) and an empty stage', rc == 0 and '12 moved, 2 linked' in out
                and os.path.isfile(os.path.join(Y, 'aside', 'remake_r2', 'build_raw', 'book_ticker_ETHUSDT_%s.csv.gz' % day)) and os.path.isdir(os.path.join(S, 'day=%s' % D))
                and os.path.isdir(os.path.join(L, 'day=%s' % D, 'BASE.C4')) and os.path.isfile(os.path.join(Y, 'aside', 'remake_r2', 'build_raw', 'book_ticker_BTCUSDT_%s.csv.gz' % day))
                and os.path.isfile(os.path.join(Y, 'build_raw', EX, 'trades_BTCUSDT_%s.csv.gz' % day)) and os.path.isfile(os.path.join(Y, 'build_raw', 'MANIFEST_20261027.tsv'))
                and os.path.isfile(os.path.join(Y, 'build_raw', EX, 'book_ticker_SOLUSDT_%s.csv.gz' % day))
                and os.stat(os.path.join(tr, 'lab_days', 'day=20261027', 'TAIL.C4', 'C4.S01.v.lz4')).st_ino == os.stat(os.path.join(L, 'day=20261027', 'TAIL.C4', 'C4.S01.v.lz4')).st_ino
                and not os.path.exists(os.path.join(tr, 'lab_days', 'day=20261027', 'BASE.C4')) and os.path.isdir(os.path.join(tr, 'stage'))))
    res.append(('A3b the packs of D: book_ticker_v2 and trades_v1 (markers, packs), the fill root (marker, minutes, the link kept a link, the pack) aside; '
                'D-1 packs, quotes_v2 (not in --need) and the fill root\'s marker links stay', os.path.isfile(os.path.join(KA, 'packs', 'DONE', 'book_ticker_v2_%s' % D))
                and os.path.isfile(os.path.join(KA, 'packs', 'book_ticker_v2', 'ETHUSDT', D + '.npz')) and os.path.isfile(os.path.join(KA, 'packs', 'trades_v1', 'BTC', D + '.npz'))
                and os.path.islink(os.path.join(KA, 'packs_fill', 'trades_v1', 'BTC', D + '.npz')) and os.path.isfile(os.path.join(KA, 'packs_fill', 'DONE', 'FILLED_MINUTES_%s.tsv' % D))
                and os.path.isfile(os.path.join(KA, 'packs_fill', 'trades_v1', 'ETH', D + '.npz')) and not glob.glob(os.path.join(K, '*', '*', D + '.npz')).__contains__(os.path.join(K, 'book_ticker_v2', 'BTCUSDT', D + '.npz'))
                and os.path.isfile(os.path.join(K, 'book_ticker_v2', 'BTCUSDT', '20261027.npz')) and os.path.isfile(os.path.join(K, 'DONE', 'book_ticker_v2_20261027'))
                and os.path.isfile(os.path.join(K, 'quotes_v2', 'BTCUSDT', D + '.npz')) and os.path.isfile(os.path.join(K, 'DONE', 'quotes_v2_%s' % D))
                and os.path.islink(os.path.join(K, 'fill', 'DONE', 'trades_v1_%s' % D)) and not os.path.lexists(os.path.join(K, 'fill', 'trades_v1', 'BTC', D + '.npz'))))
    rc, out = run(D, 'r2', 'test', *(base + ['--troot', tr]))
    res.append(('A4 test again: the test root exists: REFUSED', rc == 2 and 'test root' in out))
    rc, out = run(D, 'r3', 'real', *base)
    res.append(('A5 real: the stage day and BASE/TAIL of C4, A1 aside (lab3 aside names), C6 untouched (5 moved)', rc == 0 and '5 moved' in out
                and os.path.isdir(os.path.join(S, '_aside_remake_r3', 'day=%s' % D)) and os.path.isdir(os.path.join(L, 'day=%s' % D, 'BASE.C4.aside_remake_r3'))
                and not os.path.exists(os.path.join(L, 'day=%s' % D, 'TAIL.A1')) and os.path.isdir(os.path.join(L, 'day=%s' % D, 'BASE.C6'))))
    w(os.path.join(S, 'day=%s' % D, 'x'))
    rc, out = run(D, 'r3', 'real', *base)
    res.append(('A6 the same tag again: the aside target exists: REFUSED, nothing moved', rc == 2 and 'target exists' in out and os.path.isdir(os.path.join(S, 'day=%s' % D))))
    for n, k in res:
        print(('OK   ' if k else 'FAIL ') + n)
    bad = [n for n, k in res if not k]
    print('%d of %d OK' % (len(res) - len(bad), len(res)))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
