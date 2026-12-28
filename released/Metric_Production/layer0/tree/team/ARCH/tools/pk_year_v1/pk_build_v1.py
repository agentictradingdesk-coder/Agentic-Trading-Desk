#!/usr/bin/env python3
"""pk_build_v1.py (PK, the JUDGE lane, 5 Oct 2026). PAPER F258. THE READERS' PACKS of one (reader, day) for the July l0b build, built
ONCE and shared by every producer: each coin's pack through the reader's own pack() (its own pack_fresh, then its own build_pack when the
pack is missing or not fresh, then its own load and checksum), one process per (coin, day), a Pool of workers; never a parser of PK.
The coins: every coin a producer day P of the July build (6 to 20 Jul) reads on that day through that reader (NEED below: the day read
and the roster that names its coins; ROSTER_<monday>.csv of the forensics knowledge, as the producers read it).
Writes only ROOT/<reader dir>/... (the reader's own layout) and, when every coin's pack is there, the marker ROOT/DONE/<reader>_<D>
(a new file: packs, bytes, coins, seconds), then GO_<P> for every producer day P whose whole input set is DONE.
  python3 pk_build_v1.py <reader> <YYYYMMDD> <workers> [ROOT] [COINS,COMMA,LIST (the form proof: these coins only, no marker)]"""
# YEAR EDITION (ARCH, team/ARCH/tools/pk_year_v1, 11 Oct 2026, PAPER F258; LAYERS' review N1 of year_ready_v1, 14:17:08Z):  # YEAR_ONBOARD
# work_PK's pk_build_v1.py 5da2f53becc3d151 with ONE change, every added line marked YEAR_ONBOARD: coins_for leaves out a coin  # YEAR_ONBOARD
# on a day before its roster onboard_date (a symbol can be another coin's before that day: LITUSDT was Litentry's before  # YEAR_ONBOARD
# Lighter's listing on 23 Dec 2025). Without the marked lines it is the original, byte for byte (test_pk_year_v1.py).  # YEAR_ONBOARD
import csv, datetime, json, os, sys, time, traceback

ROOT0 = '${DATA_DRIVE}/judge_scratch/packs_l0b'
HB = '${DATA_DRIVE}/judge_scratch/hb/PK.txt'
READERS = {   # name: (module, class, the reader's own folder under the packs root)
    'trades_v1': ('prod_reader_trades_v1', 'TradesReader', 'trades_v1'),
    'liquidations_v6': ('prod_reader_liquidations_v6', 'LiqReader', 'reader_v6'),
    'liquidations_v7': ('prod_reader_liquidations_v7', 'LiqReader', 'reader_v7'),
    'derivative_ticker_v2': ('prod_reader_derivative_ticker_v2', 'DerivativeTickerReader', 'derivative_ticker_v2'),
    'hl_derivative_ticker_v1': ('prod_reader_hl_derivative_ticker_v1', 'HlDerivativeTickerReader', 'hl_derivative_ticker_v1'),
    'book_ticker_v2': ('prod_reader_book_ticker_v2', 'BookTickerReader', 'book_ticker_v2'),
    'quotes_v2': ('prod_reader_quotes_v2', 'QuotesReader', 'quotes_v2'),
    'book_snapshot_25_v1': ('prod_reader_book_snapshot_25_v1', 'BookReader', 'book_snapshot_25_v1'),
    'news_v1': ('prod_reader_news_v1', 'NewsReader', 'news_v1'),
}
PDAYS = ['202607%02d' % d for d in range(6, 21)]          # the producer days of the July build (J1 20 Jul, J2 6 to 19 Jul)


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def NEED(reader, P):
    """[(day read, the day whose roster names the coins)] of producer day P through the reader (each producer's lookback, a superset)"""
    if reader in ('trades_v1', 'liquidations_v7'):          # A6: its chain P-14..P on P's roster; A5, B1-B3, C13: P-3..P
        return [(shift(P, -k), P) for k in range(0, 15)] + [(shift(P, -k), shift(P, -1)) for k in (1, 2, 3)]
    if reader == 'liquidations_v6':                          # A1 thin (D, D-1, D-2); A2 runs A1 on D-1 (roster of D-1): D-3
        return [(shift(P, -k), P) for k in range(0, 4)] + [(shift(P, -k), shift(P, -1)) for k in (1, 2, 3)]
    if reader in ('derivative_ticker_v2', 'hl_derivative_ticker_v1'):   # A6 runs E2 on each chain day x (x's roster), E2 carries x-1
        out = [(shift(P, -k), P) for k in range(0, 3)]
        for k in range(0, 15):
            x = shift(P, -k); out += [(x, x), (shift(x, -1), x)]
        return out
    if reader in ('book_ticker_v2', 'quotes_v2', 'book_snapshot_25_v1'):  # D5 reads D-2 (D2, D3), one more for a carry
        return [(shift(P, -k), P) for k in range(0, 4)] + [(shift(P, -k), shift(P, -2)) for k in (2, 3)]
    if reader == 'news_v1':
        return [(shift(P, -k), None) for k in (0, 1)]
    raise ValueError(reader)


def monday(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:]))
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


def roster(D, forensics):
    p = os.path.join(forensics, 'knowledge', 'roster', 'ROSTER_%s.csv' % monday(D))
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in rows]


def onboard(D, forensics):  # YEAR_ONBOARD
    """{symbol: YYYYMMDD} of the onboard_date column of ROSTER_<monday of D>.csv; a row without one is an error"""  # YEAR_ONBOARD
    p = os.path.join(forensics, 'knowledge', 'roster', 'ROSTER_%s.csv' % monday(D))  # YEAR_ONBOARD
    out = {}  # YEAR_ONBOARD
    for r in csv.DictReader(l for l in open(p) if not l.startswith('#')):  # YEAR_ONBOARD
        s, ob = r.get('binance_symbol') or r['coin'] + 'USDT', (r.get('onboard_date') or '').strip().replace('-', '')  # YEAR_ONBOARD
        if not (len(ob) == 8 and ob.isdigit()):  # YEAR_ONBOARD
            raise ValueError('%s: %s has no onboard_date (the year edition needs one)' % (p, s))  # YEAR_ONBOARD
        out[s] = ob  # YEAR_ONBOARD
    return out  # YEAR_ONBOARD
  # YEAR_ONBOARD
  # YEAR_ONBOARD
def coins_for(reader, D, forensics, pdays=PDAYS):
    """the (coin, symbol) pairs read on D through the reader by any producer day of pdays, in roster order, each once"""
    seen, out = set(), []
    for P in pdays:
        for d, rd in NEED(reader, P):
            if d == D and rd is not None:
                ob = onboard(rd, forensics)  # YEAR_ONBOARD
                for c, s in roster(rd, forensics):
                    if ob[s] > D:  # YEAR_ONBOARD
                        continue  # YEAR_ONBOARD
                    if s not in seen:
                        seen.add(s); out.append((c, s))
    return out


def days_for(reader, pdays=PDAYS):
    return sorted({d for P in pdays for d, _ in NEED(reader, P)})


def pack_paths(reader, root, sym, D):
    """the pack files of (sym, D) in the reader's own layout (none for a coin-day the reader packs as NO_FILE without a file)"""
    import glob
    sub = os.path.join(root, READERS[reader][2]); base = sym[:-4]
    if reader in ('trades_v1', 'liquidations_v6', 'liquidations_v7', 'book_snapshot_25_v1'):
        p = [os.path.join(sub, base, '%s.npz' % D)]
    elif reader in ('book_ticker_v2', 'quotes_v2'):
        p = [os.path.join(sub, sym, '%s.npz' % D)]
    elif reader == 'derivative_ticker_v2':
        p = glob.glob(os.path.join(sub, sym, '%s_*.npz' % D))
    elif reader == 'hl_derivative_ticker_v1':
        hn = 'k' + base[4:] if base.startswith('1000') else base
        p = glob.glob(os.path.join(sub, hn, '%s_*.npz' % D))
    else:
        p = glob.glob(os.path.join(sub, 'gdelt', '%s_*.npz' % D)) + glob.glob(os.path.join(sub, 'gdelt', '%s_*.manifest.json' % D))
    return sorted(x for x in p if os.path.exists(x))


def one(job):
    """one coin's pack of D through the reader's own pack(): (coin, symbol, status, paths, bytes, seconds, error)"""
    reader, D, root, coin, sym, calendar = job
    mod, cls, sub = READERS[reader]; t0 = time.time()
    try:
        M = __import__(mod); packs = os.path.join(root, sub)
        if reader == 'news_v1':
            R = M.NewsReader(packs=packs); m = R.gdelt(D)['meta']
            if calendar:
                R.calendar()
            st = 'OK' if m.get('has') else 'NO_FILE'
        else:
            R = getattr(M, cls)(coin, symbol=sym, packs=packs); m = R.pack(D)['meta']
            st = m.get('status') or m.get('state') or ('OK' if (m.get('has') or m.get('has_usdt') or m.get('trades_has')) else 'NO_FILE')
        ps = pack_paths(reader, root, sym, D)
        return (coin, sym, str(st), ps, sum(os.path.getsize(p) for p in ps), round(time.time() - t0, 1), '')
    except Exception as e:
        return (coin, sym, 'FAILED', [], 0, round(time.time() - t0, 1), '%s: %s | %s' % (type(e).__name__, str(e)[:200],
                traceback.format_exc().strip().splitlines()[-3][:200]))


def utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%a %b %d %H:%M:%S UTC %Y')


def hb(line):
    with open(HB, 'a') as f:
        f.write('%s %s\n' % (utc(), line))


def go_check(root, pdays=PDAYS):
    """GO_<P>: every (reader, day) producer day P reads has its DONE marker"""
    for P in pdays:
        g = os.path.join(root, 'DONE', 'GO_%s' % P)
        if os.path.exists(g):
            continue
        need = sorted({(r, d) for r in READERS for d, _ in NEED(r, P)})
        miss = [x for x in need if not os.path.exists(os.path.join(root, 'DONE', '%s_%s' % x))]
        if not miss:
            try:
                with open(g, 'x') as f:
                    f.write('GO %s: %d reader-days DONE at %s\n%s\n' % (P, len(need), utc(), '\n'.join('%s_%s' % x for x in need)))
                hb('GO %s written (%d reader-days DONE)' % (P, len(need)))
            except FileExistsError:
                pass


STREAM = {'trades_v1': 'trades', 'liquidations_v6': 'trades', 'liquidations_v7': 'trades', 'derivative_ticker_v2': 'derivative_ticker',
          'book_ticker_v2': 'book_ticker', 'quotes_v2': 'quotes', 'book_snapshot_25_v1': 'book_snapshot_25'}


def main():
    import hashlib
    import paths_v1 as PT
    reader, D, workers = sys.argv[1], sys.argv[2], int(sys.argv[3])
    root = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != '-' else ROOT0
    only = sys.argv[5].split(',') if len(sys.argv) > 5 else None
    if reader not in READERS:
        raise SystemExit('unknown reader %s' % reader)
    t0 = time.time(); mod = READERS[reader][0]
    msha = hashlib.sha256(open(os.path.join(CODE, mod + '.py'), 'rb').read()).hexdigest()[:16]
    if reader == 'news_v1':
        coins = [('NEWS', 'NEWSUSDT')]
    else:
        coins = coins_for(reader, D, PT.FOR)
        if only:
            coins = [(c, s) for c, s in coins if c in only or s in only] or [(c, c + 'USDT') for c in only]
    ymd = '%s-%s-%s' % (D[:4], D[4:6], D[6:])
    size = lambda s: (os.path.getsize(p) if os.path.exists(p) else 0) if (p := '%s/%s_%s_%s.csv.gz' % (PT.STORE, STREAM.get(reader, 'x'), s, ymd)) else 0
    coins.sort(key=lambda cs: -size(cs[1]))                                        # the largest raw file first
    cal = reader == 'news_v1' and (D == '20260720' or only is not None)
    jobs = [(reader, D, root, c, s, cal) for c, s in coins]
    print('PK %s %s: %d coins, %d workers, root %s, module %s %s, store %s' % (reader, D, len(jobs), workers, root, mod, msha, PT.STORE), flush=True)
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(min(workers, len(jobs))) as p:
            res = []
            for r in p.imap_unordered(one, jobs, chunksize=1):
                res.append(r); print('\t'.join(str(x) for x in (r[0], r[1], r[2], r[4], r[5], ';'.join(r[3]), r[6])), flush=True)
    else:
        res = []
        for j in jobs:
            r = one(j); res.append(r); print('\t'.join(str(x) for x in (r[0], r[1], r[2], r[4], r[5], ';'.join(r[3]), r[6])), flush=True)
    secs = round(time.time() - t0, 1); bad = [r for r in res if r[2] == 'FAILED']
    n = sum(len([p for p in r[3] if p.endswith('.npz')]) for r in res); b = sum(r[4] for r in res)
    nop = [r[0] for r in res if not r[3]]
    print('PK %s %s: %d packs, %d bytes, %d coins, %d without a pack (%s), %d failed, %.1f s' % (reader, D, n, b, len(res), len(nop),
          ','.join(nop), len(bad), secs), flush=True)
    if only is not None:
        return 0
    if bad:
        hb('%s %s FAILED %d of %d coins: %s' % (reader, D, len(bad), len(res), '; '.join('%s %s' % (r[0], r[6][:120]) for r in bad[:3])))
        return 3
    mk = os.path.join(root, 'DONE', '%s_%s' % (reader, D)); os.makedirs(os.path.dirname(mk), exist_ok=True)
    with open(mk, 'x') as f:
        f.write('# PK marker %s %s: %d packs, %d bytes, %d coins (%d without a pack, the reader says why), %.1f s with %d workers; module %s %s; '
                'root %s; written %s\n' % (reader, D, n, b, len(res), len(nop), secs, workers, mod, msha, root, utc()))
        f.write('coin\tsymbol\tstatus\tbytes\tseconds\tpacks\n')
        for r in sorted(res):
            f.write('%s\t%s\t%s\t%d\t%.1f\t%s\n' % (r[0], r[1], r[2], r[4], r[5], ';'.join(r[3])))
    hb('%s %s DONE %d packs %.1f MB (%d coins, %d without a pack: %s; %.0f s, %d workers)' % (reader, D, n, b / 1e6, len(res), len(nop),
       ','.join(nop) or '-', secs, workers))
    go_check(root)
    return 0


CODE = os.environ.get('PK_CODE') or next((c for c in ('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code',
       os.path.expanduser('~/mnt/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')) if os.path.isdir(c)), os.getcwd())
if CODE not in sys.path:
    sys.path.insert(0, CODE)

if __name__ == '__main__':
    sys.exit(main())
