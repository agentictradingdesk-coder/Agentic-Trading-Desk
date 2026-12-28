#!/usr/bin/env python3
"""test_cadence_v1.py (UI2 V2.35, UI seat, 2 Nov 2026): the live cadence reader on planted exports, seconds. L1 on time inside cadence + 1 s after the last arrival; L2 late past it, exactly at the edge; L2b a steady 1 min metric with a 4.7 s wait is never late; L2c a 5 s metric arriving in 1 min batches is late;
L3 a code METRICS_V1 does not list is never late; L4 missed ticks counted, none on a clean run; L5 known-after median, worst, within 1 s, by hand; L6 one coin behind is counted, the code stays on time;
L7 worst first; L8 per coin: newest value, side, NaN; L9 first of a key wins; L10 no folder and another contract are named; L11 a second folder adds its codes; L12 an unfinished last line is left out.
USE: python3 -B test_cadence_v1.py <home>     exit 0 = all PASS"""
import os, shutil, sys, tempfile
HOME = sys.argv[1]
sys.path.insert(0, os.path.join(HOME, 'code'))
import u2_readers.live_cadence as C
RES = []
def check(n, ok, info=''):
    RES.append(bool(ok)); print('%s %s%s' % ('PASS' if ok else 'FAIL', n, ' ' + str(info) if not ok else ''))
W = tempfile.mkdtemp(prefix='cadence_v1_')
HEAD = 'code\tcoin\tas_of_us\tknown_at_us\tvalue\tstale\tside\tsetting\n#contract_version\t1\n'
NOW = 1793550000.0; T = int(NOW * 1e6)
def ln(code, coin, asof, delay=0.1, v='1.0', st=0, side=0, setting=''): return '%s\t%s\t%d\t%d\t%s\t%d\t%d\t%s\n' % (code, coin, asof, asof + int(delay * 1e6), v, st, side, setting)
def put(root, text, name='export_15.tsv'):
    d = os.path.join(root, 'day=20261102'); os.makedirs(d, exist_ok=True); open(os.path.join(d, name), 'w').write(text)
CAD = {'F5': (5.0, 'five'), 'M60': (60.0, 'minute')}
cad = lambda c: CAD.get(c, (None, ''))
R = os.path.join(W, 'a'); os.environ['U2_LIVE_EXPORT'] = R; os.environ['U2_LIVE_EXPORT_MORE'] = ''
C.CACHE_S = -1
s = HEAD
for i in range(5, -1, -1): s += ln('F5', 'BTC', T - i * 5000000 - 2000000, delay=.5 if i else 2.5)
s += ln('F5', 'ETH', T - 30000000) + ln('M60', 'BTC', T - 63000000, delay=0.5) + ln('X', 'BTC', T - 9000000) + ln('X', 'BTC', T - 6000000) + ln('X', 'BTC', T - 3000000)
s += ln('N', 'BTC', T - 1000000)
s += 'F5\tBTC\t%d\t%d\t9.0\t0\t0\t' % (T, T)
put(R, s)
a = C.answer(cad, now=NOW); by = {r['code']: r for r in a['codes']}
check('L1 on time', by['F5']['state'] == 'ON_TIME' and by['F5']['age_s'] == 2.0 and by['F5']['since_arrival_s'] == -0.5, by['F5'])
check('L2 late past cadence + 1 s', by['M60']['state'] == 'LATE' and C.state_of(6.0, 5.0) == 'ON_TIME' and C.state_of(6.1, 5.0) == 'LATE', by['M60'])
put(R, HEAD + ln('M60', 'BTC', T - 64000000, delay=4.7))
check('L2b the planned wait is not late', C.answer(cad, now=NOW)['codes'][0]['state'] == 'ON_TIME' and C.answer(cad, now=NOW)['codes'][0]['age_s'] == 64.0)
put(R, HEAD + ''.join(ln('F5', 'BTC', T - 40000000 - i * 5000000, delay=(i * 5 + .1)) for i in range(11, -1, -1)))
check('L2c a 5 s metric in a 1 min batch is late', C.answer(cad, now=NOW)['codes'][0]['state'] == 'LATE', C.answer(cad, now=NOW)['codes'][0])
put(R, s)
check('L3 no cadence is never late', by['X']['state'] == 'NO_CADENCE' and by['X']['missed'] is None and by['X']['seen_every_s'] == 3.0)
check('L4 no missed tick on a clean run; gaps counted', by['F5']['missed'] == 0 and C.missed_ticks([0, 5, 10], 5) == 0 and C.missed_ticks([0, 5, 15], 5) == 1 and C.missed_ticks([0, 20], 5) == 3)
check('L5 known after, by hand', by['F5']['delay_max_s'] == 2.5 and by['F5']['delay_p50_s'] == .5 and 'on_tick_share' not in by['F5'] and by['F5']['compute_ms'] is None, by['F5'])
check('L6 one coin behind', by['F5']['coins'] == 2 and by['F5']['coins_late'] == 1)
check('L7 worst first', a['codes'][0]['code'] in ('M60', 'F5') and a['codes'][-1]['state'] == 'NO_CADENCE' and a['late'] == 1 and a['on_time'] == 1 and a['no_cadence'] == 2, a['codes'])
put(R, HEAD + ln('F5', 'BTC', T - 9000000, v='1.0') + ln('F5', 'BTC', T - 4000000, v='NaN', side=1, setting='s') + ln('F5', 'BTC', T - 2000000, v='2.0') + ln('F5', 'BTC', T - 2000000, v='99.0') + ln('F5', 'ETH', T - 2000000, v='3.0'))
a = C.answer(cad, 'F5', now=NOW); rows = a['coins']
check('L8 newest value per coin, side, setting; NaN', [(r['coin'], r['side'], r['value']) for r in rows] == [('BTC', 0, 2.0), ('BTC', 1, None), ('ETH', 0, 3.0)], rows)
check('L9 first of a key wins', rows[0]['value'] == 2.0)
put(R, HEAD + ln('F5', 'BTC', T - 2000000, delay=.5) + ln('F5', 'BTC', T - 2000000, delay=50) + 'short\tline\t1\t2\n')
b2 = C.answer(cad, now=NOW)['codes']
check('L9b a repeat does not count; a short line is skipped', len(b2) == 1 and b2[0]['delay_max_s'] == .5, b2)
os.environ['U2_LIVE_EXPORT'] = os.path.join(W, 'none')
check('L10 no folder', C.answer(cad, now=NOW)['cards'][0]['word'] == 'NOT_YET')
os.environ['U2_LIVE_EXPORT'] = R
put(R, 'code\n#contract_version\t2\n'); check('L10b another contract', C.answer(cad, now=NOW)['cards'][0]['word'] == 'BREAK')
put(R, HEAD + ln('F5', 'BTC', T - 1000000)); R2 = os.path.join(W, 'b'); put(R2, HEAD + ln('M60', 'BTC', T - 1000000)); os.environ['U2_LIVE_EXPORT_MORE'] = R2
check('L11 a second folder adds its codes', {r['code'] for r in C.answer(cad, now=NOW)['codes']} == {'F5', 'M60'})
# the trial store (contract live_inputs): no header, side empty, last column empty_reason
I = os.path.join(W, 'inputs'); os.environ['U2_LIVE_INPUTS'] = I; os.environ['U2_LIVE_EXPORT_MORE'] = ''
def li(code, coin, asof, delay=2.0, v='1.0', why=''): return '%s\t%s\t%d\t%d\t%s\t0\t\t%s\n' % (code, coin, asof, asof + int(delay * 1e6), v, why)
d = os.path.join(I, 'day=20261102'); os.makedirs(d)
open(os.path.join(d, 'export_15.tsv'), 'w').write(li('F5', 'BTC', T - 10000000) + li('F5', 'BTC', T - 5000000) + li('F5', 'BTC', T - 5000000, v='99', delay=50) + 'short\tline\t1\t2\n' + li('X1.CTXP.S01', 'MARKET', T - 30000000) + li('D2.S01', 'BTC', T - 70000000, v='NaN', why='BOOK_HOLE') + li('D2.S01', 'BTC', T - 190000000) + li('C1.S01', 'BTC', T - 8000000) + 'torn\tline')
tk = lambda t, p, ms: '%d\t%s\t52\t%s\t%d\n' % (t, p, ms, t + 2000000)
M0 = 1793550000000000 - 1793550000000000 % 60000000
open(os.path.join(d, 'TICKS_15.tsv'), 'w').write(tk(M0, 'E2', 400.0) + tk(M0, 'CTX', 700.0) + tk(M0 + 5000000, 'C1_fine', 60.0) + tk(M0 + 30000000, 'C1_fine', 200.0))
a = C.answer(cad, now=NOW); i = a['inputs']; ib = {r['code']: r for r in i['codes']}
check('I1 read with no header and an empty side; the main table apart', i['test'] and set(ib) == {'F5', 'X1.CTXP.S01', 'D2.S01', 'C1.S01'} and i['card'] is None and 'X1.CTXP.S01' not in {r['code'] for r in a['codes']}, ib.keys())
check('I2 cadence: register first, contract for the rest', ib['F5']['cadence_s'] == 5.0 and ib['X1.CTXP.S01']['cadence_s'] == 60.0 and ib['C1.S01']['cadence_s'] == 5.0, ib['C1.S01'])
check('I3 late only past cadence + 1 s after arrival', ib['X1.CTXP.S01']['state'] == 'ON_TIME' and ib['C1.S01']['state'] == 'ON_TIME' and C.state_of(61.1, 60.0) == 'LATE', ib['C1.S01'])
check('I4 known after a plain number, first of a key wins', ib['F5']['delay_max_s'] == 2.0 and 'on_tick_share' not in ib['F5'])
check('I5 missed ticks: a 2 min gap on a 1 min metric', ib['D2.S01']['missed'] == 1, ib['D2.S01'])
check('I6 empty values and their reason', ib['D2.S01']['empty'] == 1 and ib['D2.S01']['empty_why'] == {'BOOK_HOLE': 1})
r6 = C.answer(cad, 'D2.S01', now=NOW, store='inputs')
check('I7 per coin from the trial store; the reason kept', r6['store'] == 'inputs' and r6['coins'][0]['value'] is None and r6['coins'][0]['empty_reason'] == 'BOOK_HOLE' and C.answer(cad, 'D2.S01', now=NOW)['coins'] == [], r6['coins'])
k = i['ticks']; cl = {c['clock']: c for c in k['clocks']}; pr = {p['producer']: p for p in k['producers']}
r7 = C.answer(cad, 'F5', now=NOW, store='inputs')
check('I7b no crash on a word value', r7['store'] == 'inputs')
check('I8 compute: sum per tick, by clock, by hand', cl['1 min tick']['newest_ms'] == 1100.0 and cl['1 min tick']['over_1s'] == 1 and cl['5 s tick']['newest_ms'] == 60.0 and cl['30 s tick']['over_100ms'] == 1 and pr['CTX']['worst_ms'] == 700.0, k)
os.environ['U2_LIVE_INPUTS'] = os.path.join(W, 'none2')
n2 = C.answer(cad, now=NOW)['inputs']; check('I9 no store: named, no crash', n2['card']['word'] == 'NOT_YET' and n2['ticks']['card']['word'] == 'NOT_YET')
os.environ['U2_LIVE_INPUTS'] = ''; check('I10 not set: no inputs section', 'inputs' not in C.answer(cad, now=NOW))
shutil.rmtree(W, ignore_errors=True)
print('CADENCE %s %d of %d' % ('PASS' if all(RES) else 'FAIL', sum(RES), len(RES)))
sys.exit(0 if all(RES) else 3)
