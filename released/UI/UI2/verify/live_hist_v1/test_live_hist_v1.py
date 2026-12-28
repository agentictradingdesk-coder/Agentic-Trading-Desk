#!/usr/bin/env python3
"""test_live_hist_v1.py (UI2 V2.39, UI seat, 3 Nov 2026): the keeper and reader of today's history of the new live metrics, and the chart's ids for them,
on planted stores, seconds. H1 a coin's code, every row, values as text; H2 a second pass reads only new bytes, no row twice; H3 an unfinished last line
waits for the next pass; H4 a row written twice (a crash between rows and state) counts once; H5 a word value and an empty reason stay words; H6 the
market apart; H7 another day folder apart; H8 a code or coin not kept: None; H9 caught_up says how far behind; H10 ids: NEW.<producer>:<rest>, @MARKET,
the store of a code; H11 the picker's plain names say TEST.
USE: python3 -B test_live_hist_v1.py <home>     exit 0 = all PASS"""
import json, os, shutil, sys, tempfile
HOME = sys.argv[1]
sys.path.insert(0, os.path.join(HOME, 'code'))
import u2_readers.live_hist as H
RES = []
def check(n, ok, info=''):
    RES.append(bool(ok)); print('%s %s%s' % ('PASS' if ok else 'FAIL', n, ' ' + str(info) if not ok else ''))
W = tempfile.mkdtemp(prefix='hist_v1_')
R, HI = os.path.join(W, 'store'), os.path.join(W, 'hist')
D = '20261103'; D0 = H.day0_us(D)
def ln(code, coin, sec, v='1.5', why='', dk=2.0): return '%s\t%s\t%d\t%d\t%s\t0\t\t%s\n' % (code, coin, D0 + sec * 1000000, D0 + sec * 1000000 + int(dk * 1e6), v, why)
d = os.path.join(R, 'day=' + D); os.makedirs(d)
p = os.path.join(d, 'export_10.tsv')
open(p, 'w').write(ln('C1.S01', 'BTC', 36000) + ln('C1.S01', 'ETH', 36000, v='9') + ln('E2.S01', 'BTC', 36000, v='NaN', why='NO_FILE') + ln('X1.CTXM.S14', 'MARKET', 36000, v='LONGS_PAY') + 'short\tline\t1\t2\n' + 'C1.S01\tBTC\t1\t')
n1 = H.keep_once(R, HI, 'inputs')
s = H.series_of(HI, 'inputs', D, 'BTC', 'C1.S01')
check('H1 one coin, one code, values as text', s and s[2] == ['1.5'] and s[0] == [str(D0 + 36000 * 1000000)] and s[1] == [str(D0 + 36000 * 1000000 + 2000000)], s)
open(p, 'a').write('005000\t\t\n'.replace('005000', '0') if False else '')
with open(p, 'r+') as f:
    txt = f.read()
open(p, 'w').write(txt[:txt.rfind('\n') + 1] + ln('C1.S01', 'BTC', 36060, v='2.5'))
n2 = H.keep_once(R, HI, 'inputs')
s = H.series_of(HI, 'inputs', D, 'BTC', 'C1.S01')
check('H2 only new bytes, no row twice', s[2] == ['1.5', '2.5'] and n2 < n1 + 200, (s[2], n1, n2))
check('H3 an unfinished line waited', H.keep_once(R, HI, 'inputs') == 0)
st = json.load(open(os.path.join(HI, 'day=' + D, 'inputs', 'state.json'))); st['export_10.tsv'] = 0
json.dump(st, open(os.path.join(HI, 'day=' + D, 'inputs', 'state.json'), 'w'))
H.keep_once(R, HI, 'inputs')
s = H.series_of(HI, 'inputs', D, 'BTC', 'C1.S01')
check('H4 rows written twice count once', s[2] == ['1.5', '2.5'], s[2])
e = H.series_of(HI, 'inputs', D, 'BTC', 'E2.S01'); m = H.series_of(HI, 'inputs', D, 'MARKET', 'X1.CTXM.S14')
check('H5 empty reason and word value stay words', e[2] == [''] and e[3] == ['NO_FILE'] and m[2] == ['LONGS_PAY'] and m[4] is True and e[4] is False, (e, m))
check('H6 the market apart', H.series_of(HI, 'inputs', D, 'BTC', 'X1.CTXM.S14') is None and H.series_of(HI, 'inputs', D, 'ETH', 'C1.S01')[2] == ['9'])
d2 = os.path.join(R, 'day=20261104'); os.makedirs(d2); open(os.path.join(d2, 'export_00.tsv'), 'w').write('C1.S01\tBTC\t%d\t%d\t7\t0\t\t\n' % (H.day0_us('20261104'), H.day0_us('20261104')))
H.keep_once(R, HI, 'inputs')
check('H7 another day apart', H.series_of(HI, 'inputs', '20261104', 'BTC', 'C1.S01')[2] == ['7'] and len(H.series_of(HI, 'inputs', D, 'BTC', 'C1.S01')[2]) == 2)
check('H8 not kept: None', H.series_of(HI, 'inputs', D, 'BTC', 'NOPE.S01') is None and H.series_of(HI, 'inputs', D, 'DOGE', 'C1.S01') is None)
ok, why = H.caught_up(HI, 'inputs', D, R)
check('H9 caught up, and behind when the file grows', ok and (lambda: (open(p, 'a').write('x' * 20_000_000 + '\n'), H.caught_up(HI, 'inputs', D, R))[1])()[0] is False)
import u2_livechart as LC
check('H10 ids and stores', LC.new_id('X1.CTCA.S01', False) == 'NEW.X1.CTCA:S01' and LC.new_id('C1.S01', True) == 'NEW.C1:S01@MARKET' and LC.new_p('X1.CTXP.S01') == 'X1.CTXP'
      and LC.new_store('X1.CTCA.S01', False) == 'coin' and LC.new_store('X1.CTXA.S01', True) == 'ctxm' and LC.new_store('C1.S01', False) == 'inputs' and LC.new_store('X1.CTCA.S01', True) == 'inputs' and LC.new_store('X1.CTXA.S01', False) == 'inputs')
pw = LC.new_pwords([{'p': 'NEW.X1.CTXA', 'id': 'a'}, {'p': 'NEW.X1.CTCB', 'id': 'b'}])
check('H11 plain names, no TEST label (V2.48)', 'TEST' not in pw['NEW.X1.CTXA']['name']['v'] and pw['NEW.X1.CTXA']['name']['v'].endswith(' · X1.CTXA') and 'price moves over windows' in pw['NEW.X1.CTXA']['name']['v'] and 'Coin context B' in pw['NEW.X1.CTCB']['name']['v'], pw)
os.makedirs(os.path.join(HI, 'day=20261101', 'coin')); open(os.path.join(HI, 'day=20261101', 'coin', 'BTC.bin'), 'wb').write(b'x' * 32)
mv = H.move_old(HI, '20261103')
left = sorted(n for n in os.listdir(HI) if n.startswith('day='))
check('H12 older than yesterday moves whole to _old, nothing deleted', mv == [('20261101', 32)] and left == ['day=20261103', 'day=20261104'] and os.path.getsize(os.path.join(HI, '_old', 'day=20261101', 'coin', 'BTC.bin')) == 32, (mv, left))
os.makedirs(os.path.join(HI, 'day=20261101')); open(os.path.join(HI, 'day=20261101', 'x'), 'w').write('y')
check('H13 never over an existing _old day', H.move_old(HI, '20261103') == [] and os.path.exists(os.path.join(HI, 'day=20261101', 'x')))
shutil.rmtree(W, ignore_errors=True)
print('LIVE HIST %s %d of %d' % ('PASS' if all(RES) else 'FAIL', sum(RES), len(RES)))
sys.exit(0 if all(RES) else 3)
