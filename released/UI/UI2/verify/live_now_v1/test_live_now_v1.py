#!/usr/bin/env python3
"""test_live_now_v1.py (UI2 V2.38, UI seat, 3 Nov 2026): the Live tab's new-metrics reader on planted stores, seconds.
N1 the coin's rows from every store, the market's apart; N2 newest per code and coin, first of a key wins; N3 cadence: register, contract, 60 s rest; N4 late by arrival + 1 s,
the planned wait not late; N5 groups: register family or context part and family word, with counts, late first; N6 names from the context list and the register;
N7 empty value and its reason; N8 an unfinished and a short line are left out; N9 a store not set or missing is named; N10 the tail only.
USE: python3 -B test_live_now_v1.py <home>     exit 0 = all PASS"""
import os, shutil, sys, tempfile
HOME = sys.argv[1]
sys.path.insert(0, os.path.join(HOME, 'code'))
import u2_readers.live_now as N
RES = []
def check(n, ok, info=''):
    RES.append(bool(ok)); print('%s %s%s' % ('PASS' if ok else 'FAIL', n, ' ' + str(info) if not ok else ''))
W = tempfile.mkdtemp(prefix='livenow_v1_')
NOW = 1793550000.0; T = int(NOW * 1e6)
def ln(code, coin, asof, delay=2.0, v='1.0', why=''): return '%s\t%s\t%d\t%d\t%s\t0\t\t%s\n' % (code, coin, asof, asof + int(delay * 1e6), v, why)
def put(store, text, name='export_15.tsv'):
    d = os.path.join(W, store, 'day=20261103'); os.makedirs(d, exist_ok=True); open(os.path.join(d, name), 'w').write(text)
nm = os.path.join(W, 'names.tsv'); open(nm, 'w').write('# x\ncode\tlabel\tfamily\tpart\nX1.CTCA.S01\tcoin_move_1h\tcoin\tX1.CTCA\nX1.CTXA.S01\tmove_6h\twindows\tX1.CTXA\n')
os.environ.update(U2_LIVE_INPUTS=os.path.join(W, 'inputs'), U2_LIVE_COIN=os.path.join(W, 'coin'), U2_LIVE_CTXM=os.path.join(W, 'ctxm'), U2_LIVE_CTX_NAMES=nm)
put('inputs', ln('C1.S01', 'BTC', T - 10000000) + ln('C1.S01', 'BTC', T - 5000000) + ln('C1.S01', 'BTC', T - 5000000, v='99') + ln('C1.S01', 'BTC', T - 15000000, v='55') + ln('E2.S01', 'BTC', T - 60000000, delay=2.5) + ln('E2.S01', 'ETH', T - 60000000)
    + ln('X1.CTXP.S01', 'MARKET', T - 120000000) + ln('D2.S01', 'BTC', T - 60000000, v='NaN', why='BOOK_HOLE') + 'short\tline\t1\t2\n' + 'C1.S01\tBTC\t%d\t%d\t7\t0\t\t' % (T, T))
put('coin', ln('X1.CTCA.S01', 'BTC', T - 60000000) + ln('X1.CTCA.S01', 'ETH', T - 60000000))
put('ctxm', ln('X1.CTXA.S01', 'MARKET', T - 60000000, delay=3.0) + ln('X1.CTXA.S02', 'MARKET', T - 60000000, v='LONGS_PAY'))
CAD = {'C1.S01': (5.0, 'c1 short'), 'E2.S01': (60.0, 'e2 short'), 'D2.S01': (60.0, 'd2 short')}
cad = lambda c: CAD.get(c, (None, ''))
N.CACHE_S = -1
a = N.answer(cad, 'BTC', now=NOW); cr = {r['code']: r for r in a['coin_rows']}; mr = {r['code']: r for r in a['market_rows']}
check('N1 coin and market apart, every store', set(cr) == {'C1.S01', 'E2.S01', 'D2.S01', 'X1.CTCA.S01'} and set(mr) == {'X1.CTXP.S01', 'X1.CTXA.S01', 'X1.CTXA.S02'} and a['test'], (cr.keys(), mr.keys()))
check('N2 newest per code and coin; first of a key wins', cr['C1.S01']['value'] == 1.0 and cr['C1.S01']['as_of_us'] == T - 5000000 and cr['C1.S01']['seen'] == 3, cr['C1.S01'])
check('N3 cadence: register, contract, rest', cr['C1.S01']['cadence_s'] == 5.0 and cr['X1.CTCA.S01']['cadence_s'] == 60.0 and mr['X1.CTXP.S01']['cadence_s'] == 60.0)
check('N4 late by arrival + 1 s; the planned wait is not late', cr['E2.S01']['state'] == 'ON_TIME' and cr['C1.S01']['state'] == 'ON_TIME' and mr['X1.CTXP.S01']['state'] == 'LATE' and a['market_late'] == 1 and a['coin_late'] == 0 and cr['E2.S01']['since_arrival_s'] == 57.5, mr['X1.CTXP.S01'])
g = {x['group']: x for x in a['market_groups']}
check('N5 groups with counts, late first', a['market_groups'][0]['group'] == 'X1.CTXP' and 'X1.CTXA windows' in g and {x['group'] for x in a['coin_groups']} == {'C1', 'E2', 'D2', 'X1.CTCA coin'}, a['market_groups'])
check('N6 names', cr['X1.CTCA.S01']['name'] == 'coin_move_1h' and cr['C1.S01']['name'] == 'c1 short' and mr['X1.CTXA.S01']['name'] == 'move_6h')
check('N7 empty value and its reason', cr['D2.S01']['value'] is None and cr['D2.S01']['empty_reason'] == 'BOOK_HOLE' and [x['empty'] for x in a['coin_groups'] if x['group'] == 'D2'] == [1])
check('N7b a word reading stays a word', mr['X1.CTXA.S02']['value'] == 'LONGS_PAY', mr['X1.CTXA.S02'])
check('N8 unfinished and short lines left out', cr['C1.S01']['as_of_us'] != T)
open(os.path.join(W, 'inputs', 'day=20261103', 'GAPS.tsv'), 'w').write('from_minute_us\tto_minute_us\tfrom_utc\tto_utc\tminutes\tcause\twritten_utc\n1\t2\t2026-11-03T11:41:00Z\t2026-11-03T12:16:00Z\t36\twatchdog\tx\n')
g = N.answer(cad, 'BTC', now=NOW)['gaps']
check('N11 GAPS.tsv of the day read as rows', [r['minutes'] for r in g['rows']] == ['36'] and g['rows'][0]['cause'] == 'watchdog', g)
os.environ['U2_LIVE_CTXM'] = os.path.join(W, 'none')
b = N.answer(cad, 'BTC', now=NOW); check('N9 a missing store is named', b['stores']['ctxm']['card']['word'] == 'NOT_YET' and len(b['market_rows']) == 1)
for k in ('U2_LIVE_INPUTS', 'U2_LIVE_COIN', 'U2_LIVE_CTXM'): os.environ[k] = ''
check('N9b nothing set', N.answer(cad, 'BTC', now=NOW)['card']['word'] == 'NOT_YET')
os.environ['U2_LIVE_INPUTS'] = os.path.join(W, 'inputs')
put('inputs', ''.join(ln('BBBBBBBBBB', 'BTC', T - 1000000 * (500 - i)) for i in range(500)))
N.STORES = (('inputs', 'U2_LIVE_INPUTS', 300),)
x = N.answer(cad, 'BTC', now=NOW); check('N10 tail only, no cut name', [r['code'] for r in x['coin_rows']] == ['BBBBBBBBBB'] and x['coin_rows'][0]['seen'] < 10, x['coin_rows'])
shutil.rmtree(W, ignore_errors=True)
print('LIVE NOW %s %d of %d' % ('PASS' if all(RES) else 'FAIL', sum(RES), len(RES)))
sys.exit(0 if all(RES) else 3)
