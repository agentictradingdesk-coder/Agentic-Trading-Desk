#!/usr/bin/env python3
"""test_inv_dl_v1.py (LAYERS, 20 Oct 2026): the units of inv_dl_v1.py on PLANTED files only (a scratch folder; nothing real is read
but the pinned raw roll, its windows and bad raw list, and year_manifests_v1, copied into the scratch).
Usage: python3 -B test_inv_dl_v1.py <inv_dl_v1.py> <dir holding raw_roll_year_v5.py STREAM_WINDOWS_V1.tsv BAD_RAW_V1.tsv year_manifests_v1.py>
       [<scratch dir, made new and KEPT (a runner job deletes nothing)>]; without it a temp folder, removed at the end.
Prints one line a test and 'UNITS n of m'; rc 0 only when all pass."""
import contextlib, csv, gzip, importlib.util, io, json, os, shutil, sys, tempfile

INV, SRC = sys.argv[1], sys.argv[2]
sp = importlib.util.spec_from_file_location('inv', INV); INVM = importlib.util.module_from_spec(sp); sp.loader.exec_module(INVM)
KEEP = len(sys.argv) > 3
if KEEP:
    T = sys.argv[3]; os.makedirs(T)
else:
    T = tempfile.mkdtemp(prefix='inv_dl_t_')
RES = []


def ok(name, cond, why=''):
    RES.append(bool(cond)); print('%s %s%s' % ('PASS' if cond else 'FAIL', name, '' if cond else ' :: ' + why), flush=True)


def put(p, data=b'x'):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'wb') as f:
        f.write(data)


def gz(p):
    put(p, gzip.compress(b'a,b\n1,2\n'))


def fixture(base):
    rr = os.path.join(base, 'rr'); os.makedirs(rr)
    for n in ('raw_roll_year_v5.py', 'STREAM_WINDOWS_V1.tsv', 'BAD_RAW_V1.tsv', 'year_manifests_v1.py'):
        shutil.copy(os.path.join(SRC, n), rr)
    yr = os.path.join(base, 'ROSTER_YEAR_T.tsv')
    with open(yr, 'w') as f:
        f.write('# planted\ncoin\tname\tbinance_symbol\thl_symbol\tonboard_date\n')
        f.write('BTC\tBitcoin\tBTCUSDT\tBTC\t2019-09-08\nPEPE\tPepe\t1000PEPEUSDT\tkPEPE\t2023-05-05\n')
    lv = os.path.join(base, 'live'); os.makedirs(lv)
    for wk, rows in (('20261005', [('BTC', 'BTCUSDT', '2019-09-08'), ('NEWC', 'NEWCUSDT', '2026-09-30'), ('BABY', 'BABYUSDT', '2026-10-07')]),
                     ('20261012', [('BTC', 'BTCUSDT', '2019-09-08'), ('NEWC', 'NEWCUSDT', '2026-09-30'), ('LATE', 'LATEUSDT', '2026-10-01')])):
        with open(os.path.join(lv, 'ROSTER_%s.csv' % wk), 'w') as f:
            f.write('# planted week %s\nrank,coin,binance_symbol,cg_id,name,market_cap_usd,cap_stamp,vol_rank_prev_week,onboard_date\n' % wk)
            for i, (c, s, ob) in enumerate(rows):
                f.write('%d,%s,%s,x,x,1,x,1,%s\n' % (i + 1, c, s, ob))
    td = os.path.join(base, 'seller')
    gz(os.path.join(td, 'binance-futures', 'trades_BTCUSDT_2026-10-06.csv.gz'))
    gz(os.path.join(td, 'binance-futures', 'trades_BTCUSDT_2026-10-05.csv.gz'))
    put(os.path.join(td, 'binance-futures', 'quotes_BTCUSDT_2026-10-06.csv.gz'), b'')        # 0 bytes = absent
    gz(os.path.join(td, 'deribit', 'deribit_dvol_BTC_2026-10-05.csv.gz'))
    det = os.path.join(base, 'det'); os.makedirs(det)
    json.dump({'availableSymbols': [{'id': 'btcusdt', 'availableSince': '2019-09-08T00:00:00.000Z'},
                                    {'id': '1000pepeusdt', 'availableSince': '2023-05-05T00:00:00.000Z'},
                                    {'id': 'newcusdt', 'availableSince': '2026-09-30T00:00:00.000Z'},
                                    {'id': 'btcusdc', 'availableSince': '2026-10-06T00:00:00.000Z'},
                                    {'id': 'lateusdt', 'availableSince': '2026-10-01T00:00:00.000Z'}]},
              open(os.path.join(det, 'D_binance-futures.json'), 'w'))
    json.dump({'availableSymbols': [{'id': 'BTC', 'availableSince': '2020-01-01T00:00:00.000Z'},
                                    {'id': 'kPEPE', 'availableSince': '2023-05-05T00:00:00.000Z'}]},
              open(os.path.join(det, 'D_hyperliquid.json'), 'w'))
    lg = os.path.join(base, 'LEDGER.csv')
    with open(lg, 'w') as f:
        f.write('day,exchange,stream,symbol,status,bytes\n')
        f.write('2026-10-06,binance-futures,derivative_ticker,NEWCUSDT,NOSUCH,0\n')
        f.write('2026-09-01,binance-futures,trades,BTCUSDT,OK,1000\n2026-09-02,binance-futures,trades,BTCUSDT,OK,3000\n')
    ns = os.path.join(base, '_nosuch_pull.txt')
    with open(ns, 'w') as f:
        f.write('binance-futures/liquidations_NEWCUSDT_2026-10-06.csv.gz\n')
    ag = os.path.join(base, 'agg')
    put(os.path.join(ag, 'BTCUSDT-aggTrades-2026-10-05.zip'))
    put(os.path.join(ag, '1000PEPEUSDT-aggTrades-2026-10.zip'))
    me = os.path.join(base, 'metrics')
    put(os.path.join(me, 'BTCUSDT-metrics-2026-10-05.zip'))
    e1, e2 = os.path.join(base, 'ex1'), os.path.join(base, 'ex2')
    put(os.path.join(e1, '20261006', 'klines', 'BTCUSDT_20261005.json')); put(os.path.join(e1, '20261006', 'klines', 'BTCUSDT_20261006.json'))
    put(os.path.join(e2, '20261006', 'trades', 'BTCUSDT-trades-2026-10-06.zip')); put(os.path.join(e2, '20261006', 'trades', 'BTCUSDT-trades-2026-10-06.zip.CHECKSUM'))
    put(os.path.join(e1, '20261005', 'klines', 'BTCUSDT_20261004.json'))                     # 5 Oct BTC: only one of four
    for r in ('klines/1000PEPEUSDT_20261005.json', 'trades/1000PEPEUSDT-trades-2026-10-05.zip', 'trades/1000PEPEUSDT-trades-2026-10-05.zip.CHECKSUM'):
        put(os.path.join(e2, '20261005', r))                                                    # 5 Oct PEPE: all but the D-1 klines
    nm = os.path.join(base, 'NEWS.csv')
    with open(nm, 'w') as f:
        f.write('stamp,status\n')
        for d in ('20260928', '20260929', '20260930', '20261001', '20261002', '20261003', '20261004', '20261005', '20261006'):
            n = 95 if d in ('20261003', '20261004') else 96
            for k in range(n):
                f.write('%s%02d%02d00,OK\n' % (d, k // 4, (k % 4) * 15))
    kn = os.path.join(base, 'KNOWN.tsv')
    with open(kn, 'w') as f:
        f.write('stamp\twhy\n20261004234500\truled\n')
    return dict(rr=rr, yr=yr, lv=lv, td=td, det=det, lg=lg, ns=ns, ag=ag, me=me, e1=e1, e2=e2, nm=nm, kn=kn)


def argv(F, out, a='20261005', b='20261006', sw='20261006', rr=None):
    return ['--a', a, '--b', b, '--switch', sw, '--raw-roll', rr or os.path.join(F['rr'], 'raw_roll_year_v5.py'),
            '--year-manifests', os.path.join(F['rr'], 'year_manifests_v1.py'), '--year-roster', F['yr'], '--live-rosters', F['lv'],
            '--seller', F['td'], '--ledger', F['lg'], '--details-dir', F['det'], '--agg', F['ag'], '--metrics', F['me'],
            '--extcheck', F['e1'] + ',' + F['e2'], '--dvol', 'BTC,ETH', '--news-manifest', F['nm'], '--known-news', F['kn'],
            '--out', out, '--nosuch', F['ns']]


def call(args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = INVM.main(args)
    return rc, buf.getvalue()


def rows(p, delim=','):
    return list(csv.DictReader((l for l in open(p) if not l.startswith('#')), delimiter=delim))


F = fixture(T)
out = os.path.join(T, 'out1')
rc, so = call(argv(F, out))
ok('T01 runs rc 0', rc == 0, so)
man = rows(os.path.join(out, 'MANIFEST_T.csv'))
key = {(r['day'], r['exchange'], r['stream'], r['symbol']) for r in man}
ok('T02 a file on the store is not asked', ('2026-10-06', 'binance-futures', 'trades', 'BTCUSDT') not in key)
ok('T03 an absent coin file is MISSING', ('2026-10-06', 'binance-futures', 'trades', '1000PEPEUSDT') in key)
ok('T04 a 0-byte file counts absent', ('2026-10-06', 'binance-futures', 'quotes', 'BTCUSDT') in key)
ok('T05 the ledger NOSUCH is not asked', ('2026-10-06', 'binance-futures', 'derivative_ticker', 'NEWCUSDT') not in key
   and ('2026-10-05', 'binance-futures', 'derivative_ticker', 'NEWCUSDT') in key)
ok('T06 a --nosuch name is not asked', ('2026-10-06', 'binance-futures', 'liquidations', 'NEWCUSDT') not in key
   and ('2026-10-05', 'binance-futures', 'liquidations', 'NEWCUSDT') in key)
ok('T07 the onboard guard: no NEWC file before 2026-09-30', not [r for r in man if r['symbol'] == 'NEWCUSDT' and r['day'] < '2026-09-30'])
ok('T08 nothing before A is asked', not [r for r in man if r['day'] < '2026-10-05'])
ok('T09 nothing after B is asked (TOMORROW)', not [r for r in man if r['day'] > '2026-10-06'])
ok('T10 HL by the HL name, a symbol on Seller', ('2026-10-06', 'hyperliquid', 'derivative_ticker', 'kPEPE') in key)
ok('T11 HL of a coin not on Seller is not asked', not [r for r in man if r['exchange'] == 'hyperliquid' and r['symbol'] == 'NEWC'])
ok('T12 USDC on Seller from its first day only', ('2026-10-06', 'binance-futures', 'liquidations', 'BTCUSDC') in key
   and ('2026-10-05', 'binance-futures', 'liquidations', 'BTCUSDC') not in key)
ok('T13 a coin of a later live week is named only where the week of D+1 is that week (none here)', not [r for r in man if r['symbol'] == 'LATEUSDT'])
summ = rows(os.path.join(out, 'SUMMARY.tsv'), '\t')
st = {(r['source'], r['status']): int(r['files']) for r in summ}
ok('T14 TOMORROW counted', sum(v for (s, x), v in st.items() if x == 'TOMORROW') > 0)
ok('T15 BEFORE_A counted, not asked', sum(v for (s, x), v in st.items() if x.startswith('BEFORE_A')) > 0)
eb = [int(r['est_bytes']) for r in summ if r['source'] == 'T.coin.binance-futures.trades' and r['status'] == 'MISSING']
ok('T16 size by the symbol mean, else the stream mean (2,000 a file)', eb and eb[0] == 2000 * st[('T.coin.binance-futures.trades', 'MISSING')], str(eb))
nd = rows(os.path.join(out, 'NEED_D.tsv'), '\t')
ok('T17 DVOL: 3 of 4 absent', sorted((r['day'], r['coin']) for r in nd) == [('20261005', 'ETH'), ('20261006', 'BTC'), ('20261006', 'ETH')], str(nd))
ng = rows(os.path.join(out, 'NEED_G.tsv'), '\t')
ok('T18 aggTrades: daily or monthly covers; the day roster switches on 6 Oct', sorted((r['day'], r['coin']) for r in ng) == [('20261006', 'BTC'), ('20261006', 'NEWC')], str(ng))
nmm = rows(os.path.join(out, 'NEED_M.tsv'), '\t')
ok('T19 metrics: the same coin-days', sorted((r['day'], r['coin']) for r in nmm) == [('20261005', 'PEPE'), ('20261006', 'BTC'), ('20261006', 'NEWC')], str(nmm))
nf = rows(os.path.join(out, 'NEED_F.tsv'), '\t')
fk = {(r['day'], r['coin']): r['missing'] for r in nf}
ok('T20 fill files across two roots count as there', ('20261006', 'BTC') not in fk, str(fk))
ok('T21 fill: a partial day names exactly what is missing', fk.get(('20261005', 'BTC')) == 'BTCUSDT_20261005.json;BTCUSDT-trades-2026-10-05.zip;BTCUSDT-trades-2026-10-05.zip.CHECKSUM', str(fk.get(('20261005', 'BTC'))))
ok('T22 fill: every trades coin-day of A..B (NEWC from 6 Oct roster too)', ('20261006', 'NEWC') in fk and ('20261005', 'PEPE') in fk)
ok('T22d fill: no day outside A..B', all('20261005' <= r['day'] <= '20261006' for r in nf), str(sorted({r['day'] for r in nf})))
ok('T22b fill: the klines of D-1 is asked', fk.get(('20261005', 'PEPE')) == '1000PEPEUSDT_20261004.json', str(fk.get(('20261005', 'PEPE'))))
ok('T22c a coin before its onboard day is in no list', 'BABY' not in {r['coin'] for r in ng + nmm + nf} and not [r for r in man if r['symbol'] == 'BABYUSDT'])
nn = rows(os.path.join(out, 'NEED_N.tsv'), '\t')
ok('T23 news: 95 stamps not whole, a known gap completes a day', [r['day'] for r in nn] == ['20261003'], str(nn))
rc2, so2 = call(argv(F, out))
ok('T24 an existing out refuses (rc 2)', rc2 == 2 and 'exists' in so2, so2)
bad = os.path.join(T, 'rr_bad.py'); shutil.copy(os.path.join(F['rr'], 'raw_roll_year_v5.py'), bad)
with open(bad, 'a') as f:
    f.write('\n# changed\n')
rc3, so3 = call(argv(F, os.path.join(T, 'out3'), rr=bad))
ok('T25 a raw roll not the pinned one refuses (rc 2)', rc3 == 2 and 'pinned' in so3, so3)
rc4, so4 = call(argv(F, os.path.join(T, 'out4'), b='20261019'))
ok('T26 a live week the run touches with no roster file refuses (rc 2)', rc4 == 2 and 'ROSTER_20261019' in so4, so4)
out5 = os.path.join(T, 'out5')
rc5, so5 = call(argv(F, out5, a='20261011', b='20261011'))
man5 = rows(os.path.join(out5, 'MANIFEST_T.csv'))
ok('T27 Sunday 11 Oct: the week of D+1 (12 Oct) brings LATE', rc5 == 0 and any(r['symbol'] == 'LATEUSDT' and r['day'] == '2026-10-11' for r in man5), so5)
out6 = os.path.join(T, 'out6')
rc6, so6 = call(argv(F, out6, a='20261002', b='20261002'))
man6 = rows(os.path.join(out6, 'MANIFEST_T.csv'))
ok('T28 before the switch week only the year coins (2 Oct: no NEWC)', rc6 == 0 and not [r for r in man6 if r['symbol'] == 'NEWCUSDT'], so6)
n, m = sum(RES), len(RES)
print('UNITS %d of %d' % (n, m))
if not KEEP:
    shutil.rmtree(T, ignore_errors=True)
sys.exit(0 if n == m else 1)
