#!/usr/bin/env python3
"""test_live_light_v1.py (UI2 V2.48, UI seat, 27 Nov 2026; to the lighter Live tab): the server half, pure, seconds.
L1 tail_rows keeps the rows at or after since in every list as long as as_of_us, the rest as is; L2 a card (no rows) comes back whole;
L3 a row without a clock is kept; L4 since after every row: empty lists, the whole-day counts unchanged; L5 /api/livenow/ with open=1 sends only
the open groups' rows and the full counts; without open=1 the answer is unchanged.
USE: python3 -B test_live_light_v1.py <home>     exit 0 = all PASS"""
import os, sys
HOME = sys.argv[1]
sys.path.insert(0, os.path.join(HOME, 'code'))
import u2_livechart as LC
RES = []
def check(n, ok, info=''):
    RES.append(bool(ok)); print('%s %s%s' % ('PASS' if ok else 'FAIL', n, ' ' + str(info) if not ok else ''))
s = {'id': 'A:S01', 'rows': 4, 'as_of_us': ['10', '20', '30', '40'], 'v': ['1', '2', '3', '4'], 'known_at_us': ['11', '21', '31', '41'], 'stale': ['0'] * 4,
     'empty_reason': [''] * 4, 'flags': ['', '', '', 'OPEN_MINUTE'], 'n_grid': 4, 'clock': {'ruled': 'LIVE'}, 'other': ['x', 'y']}
t = LC.tail_rows(s, 25)
check('L1 rows at or after since, every row list cut alike', t['as_of_us'] == ['30', '40'] and t['v'] == ['3', '4'] and t['flags'] == ['', 'OPEN_MINUTE']
      and t['known_at_us'] == ['31', '41'] and t['other'] == ['x', 'y'] and t['rows'] == 4 and t['n_grid'] == 4 and t['tail_since'] == '25' and t['tail_rows'] == 2
      and s['v'] == ['1', '2', '3', '4'], t)
c = {'id': 'B:S01', 'card': {'word': 'ABSENT'}}
check('L2 a card comes back whole', LC.tail_rows(c, 25) is c and LC.tail_rows({'id': 'x', 'as_of_us': []}, 5)['as_of_us'] == [])
check('L3 a row without a clock is kept', LC.tail_rows({'as_of_us': ['', '5', '50'], 'v': ['a', 'b', 'c']}, 10)['v'] == ['a', 'c'])
e = LC.tail_rows(s, 99)
check('L4 since after every row: empty lists, counts kept', e['as_of_us'] == [] and e['v'] == [] and e['rows'] == 4)
import u2_faces.livemetrics as F
real = F.NOW.answer
F.NOW.answer = lambda cad, coin: {'coin': coin, 'coin_rows': [{'group': 'A', 'code': 'a1'}, {'group': 'B', 'code': 'b1'}, {'group': 'A', 'code': 'a2'}],
                                  'market_rows': [{'group': 'M', 'code': 'm1'}], 'coin_groups': [{'group': 'A', 'n': 2}, {'group': 'B', 'n': 1}]}
try:
    full = F.livenow({'coin': 'BTC'})
    o = F.livenow({'coin': 'BTC', 'open': '1', 'cg': 'A'})
    o2 = F.livenow({'coin': 'BTC', 'open': '1'})
finally:
    F.NOW.answer = real
check('L5 open=1: only the open groups, full counts; without it unchanged', len(full['coin_rows']) == 3 and 'coin_n' not in full
      and [r['code'] for r in o['coin_rows']] == ['a1', 'a2'] and o['coin_n'] == 3 and o['market_rows'] == [] and o['market_n'] == 1
      and o2['coin_rows'] == [] and o2['coin_n'] == 3 and o['coin_groups'] == full['coin_groups'], (o, o2))
print('LIVE LIGHT %s %d of %d' % ('PASS' if all(RES) else 'FAIL', sum(RES), len(RES)))
sys.exit(0 if all(RES) else 3)
