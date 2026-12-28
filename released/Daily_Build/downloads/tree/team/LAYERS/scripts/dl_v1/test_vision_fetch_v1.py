#!/usr/bin/env python3
"""test_vision_fetch_v1.py (LAYERS, 20 Oct 2026): units of vision_fetch_v1.py, no network (VF_FAKE_DIR serves planted files).
Usage: python3 -B test_vision_fetch_v1.py <vision_fetch_v1.py> [<scratch dir, made new and kept>]. Prints a line a test, 'UNITS n of m'."""
import contextlib, hashlib, importlib.util, io, os, shutil, sys, tempfile
spec = importlib.util.spec_from_file_location('vf', sys.argv[1]); VF = importlib.util.module_from_spec(spec); spec.loader.exec_module(VF)
KEEP = len(sys.argv) > 2
T = sys.argv[2] if KEEP else tempfile.mkdtemp(prefix='vf_t_')
if KEEP:
    os.makedirs(T)
RES = []
def ok(n, c, why=''):
    RES.append(bool(c)); print('%s %s%s' % ('PASS' if c else 'FAIL', n, '' if c else ' :: ' + str(why)), flush=True)
FK = os.path.join(T, 'fake'); OUT = os.path.join(T, 'out')
def serve(kind, sym, d, data, ck=None):
    name = '%s-%s-%s.zip' % (sym, kind, d)
    p = os.path.join(FK, 'data/futures/um/daily', kind, sym); os.makedirs(p, exist_ok=True)
    if data is not None:
        open(os.path.join(p, name), 'wb').write(data)
    if ck is not False:
        h = ck or hashlib.sha256(data).hexdigest()
        open(os.path.join(p, name + '.CHECKSUM'), 'w').write('%s  %s\n' % (h, name))
serve('aggTrades', 'BTCUSDT', '2026-08-02', b'btc-zip-bytes')
serve('aggTrades', '1000PEPEUSDT', '2026-08-02', b'pepe-zip')
serve('aggTrades', 'ETHUSDT', '2026-08-02', b'eth-zip', ck='0' * 64)          # wrong checksum
serve('aggTrades', 'SOLUSDT', '2026-08-02', None, ck='1' * 64)                # checksum but no zip
serve('aggTrades', 'BTCUSDT', '2026-08-03', b'btc-0803')                      # outside --days in T6
os.makedirs(OUT); open(os.path.join(OUT, 'XRPUSDT-aggTrades-2026-08-02.zip'), 'wb').write(b'already')  # there: skipped
need = os.path.join(T, 'NEED_G.tsv')
rows = [('20260802', 'BTC', 'BTCUSDT'), ('20260802', 'PEPE', '1000PEPEUSDT'), ('20260802', 'ETH', 'ETHUSDT'), ('20260802', 'SOL', 'SOLUSDT'),
        ('20260802', 'DOGE', 'DOGEUSDT'), ('20260802', 'XRP', 'XRPUSDT'), ('20260803', 'BTC', 'BTCUSDT'), ('20260802', 'BTC', 'BTCUSDT')]
open(need, 'w').write('source\tday\tcoin\tpath\n' + ''.join('G\t%s\t%s\t/x/agg/%s-aggTrades-%s-%s-%s.zip\n' % (d, c, s, d[:4], d[4:6], d[6:]) for d, c, s in rows))
os.environ['VF_FAKE_DIR'] = FK
def call(args):
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        rc = VF.main(args)
    return rc, b.getvalue()
rc, so = call(['--need', need, '--kind', 'aggTrades', '--out', OUT, '--record', os.path.join(T, 'r1.tsv'), '--days', '20260802:20260802'])
f = lambda n: os.path.join(OUT, n)
ok('T1 a good zip placed with its bytes', open(f('BTCUSDT-aggTrades-2026-08-02.zip'), 'rb').read() == b'btc-zip-bytes')
ok('T2 the symbol from the path (1000PEPEUSDT), its CHECKSUM kept', os.path.isfile(f('1000PEPEUSDT-aggTrades-2026-08-02.zip')) and os.path.isfile(f('1000PEPEUSDT-aggTrades-2026-08-02.zip.CHECKSUM')))
ok('T3 a mismatch places nothing and keeps the bytes aside', not os.path.exists(f('ETHUSDT-aggTrades-2026-08-02.zip')) and any(n.startswith('ETHUSDT-aggTrades-2026-08-02.zip.bad_vf_') for n in os.listdir(OUT)))
ok('T4 no zip at the source: MISSING, nothing placed', not os.path.exists(f('SOLUSDT-aggTrades-2026-08-02.zip')) and 'MISSING 2' in so, so)
ok('T5 an existing file is skipped, never written over', open(f('XRPUSDT-aggTrades-2026-08-02.zip'), 'rb').read() == b'already' and 'SKIP 1' in so, so)
ok('T6 --days leaves the other days', not os.path.exists(f('BTCUSDT-aggTrades-2026-08-03.zip')))
ok('T7 a mismatch gives rc 3', rc == 3, rc)
ok('T8 duplicate NEED rows asked once (6 asked)', '6 asked' in so, so)
ok('T9 no .part_vf left as a final name', not [n for n in os.listdir(OUT) if n.endswith('.part_vf')])
rec = open(os.path.join(T, 'r1.tsv')).read().splitlines()
ok('T10 one record row a file', len(rec) == 7 and rec[0].startswith('kind\t'), len(rec))
rc2, so2 = call(['--need', need, '--kind', 'aggTrades', '--out', OUT, '--record', os.path.join(T, 'r1.tsv'), '--days', '20260802:20260802'])
ok('T11 the record is never written over (rerun to the same record refuses)', rc2 != 0)
os.remove(os.path.join(FK, 'data/futures/um/daily/aggTrades/ETHUSDT/ETHUSDT-aggTrades-2026-08-02.zip.CHECKSUM'))
serve('aggTrades', 'ETHUSDT', '2026-08-02', b'eth-zip')
rc3, so3 = call(['--need', need, '--kind', 'aggTrades', '--out', OUT, '--record', os.path.join(T, 'r2.tsv'), '--days', '20260802:20260802'])
ok('T12 a rerun fetches only what is missing (ETH now, BTC skipped)', open(f('ETHUSDT-aggTrades-2026-08-02.zip'), 'rb').read() == b'eth-zip' and 'OK 1' in so3 and rc3 == 0, so3)
rc4, so4 = call(['--need', need, '--kind', 'metrics', '--out', OUT, '--record', os.path.join(T, 'r3.tsv')])
ok('T13 a NEED of another kind is refused (rc 2)', rc4 == 2, so4)
rc5, so5 = call(['--need', need, '--kind', 'aggTrades', '--out', OUT, '--record', os.path.join(T, 'r4.tsv'), '--days', '20260803:20260802'])
ok('T14 a bad --days is refused (rc 2)', rc5 == 2, so5)
serve('metrics', 'BTCUSDT', '2026-10-14', b'm')
needm = os.path.join(T, 'NEED_M.tsv'); open(needm, 'w').write('source\tday\tcoin\tpath\nM\t20261014\tBTC\t/x/m/BTCUSDT-metrics-2026-10-14.zip\n')
rc6, so6 = call(['--need', needm, '--kind', 'metrics', '--out', OUT, '--record', os.path.join(T, 'r5.tsv')])
ok('T15 metrics kind: the metrics URL and name', rc6 == 0 and os.path.isfile(f('BTCUSDT-metrics-2026-10-14.zip')), so6)
serve('aggTrades', 'ADAUSDT', '2026-08-05', b'ada-new')
needr = os.path.join(T, 'NEED_R.tsv'); open(needr, 'w').write('source\tday\tcoin\tpath\nG\t20260805\tADA\t/x/ADAUSDT-aggTrades-2026-08-05.zip\n')
real_get = VF.get
def racing_get(url, dest=None):
    r = real_get(url, dest)
    if dest:                                             # another writer places the target while our zip arrives
        open(f('ADAUSDT-aggTrades-2026-08-05.zip'), 'wb').write(b'theirs')
    return r
VF.get = racing_get
rc7, so7 = call(['--need', needr, '--kind', 'aggTrades', '--out', OUT, '--record', os.path.join(T, 'r6.tsv')])
VF.get = real_get
ok('T16 a target that appears meanwhile is never written over', open(f('ADAUSDT-aggTrades-2026-08-05.zip'), 'rb').read() == b'theirs' and rc7 == 3, so7)
# v1.1 (EDGE1 07:43:22Z items 1 and 2)
syms = ['A%02dUSDT' % i for i in range(12)]
needb = os.path.join(T, 'NEED_B.tsv'); open(needb, 'w').write('source\tday\tcoin\tpath\n' + ''.join('G\t20260806\t%s\t/x/%s-aggTrades-2026-08-06.zip\n' % (s[:-4], s) for s in syms))
asked = []
def blocked_get(url, dest=None):
    asked.append(url); return 403, None
VF.get = blocked_get
rc8, so8 = call(['--need', needb, '--kind', 'aggTrades', '--out', OUT, '--record', os.path.join(T, 'r7.tsv')])
VF.get = real_get
ok('T17 a blocked host (403): ends after 5 failures in a row, rc 7, named, 5 requests (not 12)', rc8 == 7 and len(asked) == 5 and 'STOPPED' in so8, (rc8, len(asked), so8))
ok('T18 the stop is in the record (5 ERROR rows and a STOP row)', sum(1 for l in open(os.path.join(T, 'r7.tsv')) if '\tERROR' in l or 'ERROR:' in l) == 5 and 'STOP' in open(os.path.join(T, 'r7.tsv')).read())
asked2 = []
def flaky_get(url, dest=None):
    asked2.append(url)
    if ('A04USDT' in url or 'A09USDT' in url) and dest is None:
        return 404, None                                  # a MISSING breaks the streak
    return 429, None
VF.get = flaky_get
rc9, so9 = call(['--need', needb, '--kind', 'aggTrades', '--out', OUT, '--record', os.path.join(T, 'r8.tsv')])
VF.get = real_get
ok('T19 the streak counts in a row: a 404 resets it (12 asked, no stop, rc 3)', rc9 == 3 and len(asked2) == 12 and 'STOPPED' not in so9, (rc9, len(asked2), so9))
serve('aggTrades', 'BNBUSDT', '2026-08-07', b'bnb')
open(f('BNBUSDT-aggTrades-2026-08-07.zip'), 'wb').close()               # a 0-byte file at the target
neede = os.path.join(T, 'NEED_E.tsv'); open(neede, 'w').write('source\tday\tcoin\tpath\nG\t20260807\tBNB\t/x/BNBUSDT-aggTrades-2026-08-07.zip\n')
asked3 = []
def count_get(url, dest=None):
    asked3.append(url); return real_get(url, dest)
VF.get = count_get
rc10, so10 = call(['--need', neede, '--kind', 'aggTrades', '--out', OUT, '--record', os.path.join(T, 'r9.tsv')])
VF.get = real_get
ok('T20 a 0-byte file at the target is named before any fetch (no request, left as is, rc 3, EMPTY 1)', rc10 == 3 and not asked3 and os.path.getsize(f('BNBUSDT-aggTrades-2026-08-07.zip')) == 0 and 'EMPTY 1' in so10 and 'EMPTY' in open(os.path.join(T, 'r9.tsv')).read(), (rc10, asked3, so10))
n, m = sum(RES), len(RES); print('UNITS %d of %d' % (n, m))
if not KEEP:
    shutil.rmtree(T, ignore_errors=True)
sys.exit(0 if n == m else 1)
