#!/usr/bin/env python3
"""test_live_export_v1.py: the reader of the live layer's plain export (code/u2_readers/live_export.py) on planted folders, seconds.
 E1-E9: no folder NOT_YET; another contract BREAK; only whole lines of the tail; newest per key, first of a key wins; NaN = None; MARKET kept, other coins not;
 the hour before fills a young file; age and down.
USE: python3 -B test_live_export_v1.py <home>     exit 0 = all PASS"""
import os, shutil, sys, tempfile
HOME = sys.argv[1]
sys.path.insert(0, os.path.join(HOME, 'code'))
import u2_readers.live_export as E
RES = []
def check(name, ok, info=''):
    RES.append(bool(ok)); print('%s %s%s' % ('PASS' if ok else 'FAIL', name, ' ' + str(info) if info and not ok else ''))
W = tempfile.mkdtemp(prefix='live_export_v1_')
os.environ['U2_LIVE_EXPORT'] = R = os.path.join(W, 'export')
E.CACHE_S = -1
check('E1 no folder: NOT_YET', E.answer('BTC')['card']['word'] == 'NOT_YET')
D = os.path.join(R, 'day=20261101'); os.makedirs(D)
HEAD = '\t'.join(E.COLS) + '\n#contract_version\t1\n'
def line(code, coin, asof, known, v, st=0, side=0, setting=''): return '%s\t%s\t%d\t%d\t%s\t%d\t%d\t%s\n' % (code, coin, asof, known, v, st, side, setting)
now = 1793550000.0; K = int(now * 1e6)
open(os.path.join(D, 'export_15.tsv'), 'w').write('code\tcoin\n#contract_version\t9\n')
check('E2 another contract: BREAK', E.answer('BTC', now)['card']['word'] == 'BREAK')
open(os.path.join(D, 'export_14.tsv'), 'w').write(HEAD + line('OLD.HOUR', 'BTC', 50, K - 3600000000, 7.0))
open(os.path.join(D, 'export_15.tsv'), 'w').write(HEAD + line('A', 'BTC', 100, K - 5000000, 1.0) + line('A', 'BTC', 200, K - 2000000, 2.0) + line('A', 'BTC', 200, K - 1000000, 99.0) + line('A', 'BTC', 150, K - 2000000, 77.0) + line('N', 'BTC', 100, K - 2000000, 'NaN')
   + line('M', 'MARKET', 100, K - 2000000, 3.0) + line('A', 'ETH', 100, K - 2000000, 4.0) + line('S', 'BTC', 100, K - 2000000, 5.0, st=1, side=1, setting='x') + line('A', 'BTC', 999, K - 500000, 55.0).rstrip('\n'))
a = E.answer('BTC', now); by = {(r['code'], r['side'], r['setting']): r for r in a['readings']}
check('E3 an unfinished last line is left out', by[('A', 0, '')]['as_of_us'] == 200)
check('E4 newest per key; first of a key wins', by[('A', 0, '')]['value'] == 2.0)
check('E5 NaN is no value', by[('N', 0, '')]['value'] is None)
check('E6 MARKET kept, ETH not', {r['coin'] for r in a['readings']} == {'BTC', 'MARKET'})
check('E7 a young file: the hour before is read too', ('OLD.HOUR', 0, '') in by and len(a['files_read']) == 2)
check('E8 age from the newest known_at, not behind', a['age_s'] == 2.0 and not a['down'] and a['stale_rows'] == 1, (a['age_s'], a['stale_rows']))
check('E8b behind after 180 s', E.answer('BTC', now + 200)['down'] is True)
big = HEAD + ''.join(line('BBBBBBBBBBBB', 'BTC', i, K, 1.0) for i in range(1000))
open(os.path.join(D, 'export_15.tsv'), 'w').write(big); E.TAIL_BYTES = 200
good = True
for n in range(150, 230):                    # whatever byte the tail starts on, no cut name
    E.TAIL_BYTES = n; a = E.answer('BTC', now)
    good = good and [r['code'] for r in a['readings']] == ['BBBBBBBBBBBB'] and a['readings'][0]['as_of_us'] == 999 and 1 <= a['rows_read'] < 20
check('E9 the tail: a cut first line is left out', good, a['readings'])
shutil.rmtree(W, ignore_errors=True)
print('LIVE EXPORT READER %s %d of %d' % ('PASS' if all(RES) else 'FAIL', sum(RES), len(RES)))
sys.exit(0 if all(RES) else 3)
