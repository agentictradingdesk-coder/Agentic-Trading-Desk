#!/usr/bin/env python3
"""test_live_inputs_v1.py: planted cases, seconds. python3 -B test_live_inputs_v1.py <feedbook> <layer0 code> <home code>"""
import sys, tempfile
fb, l0, code = sys.argv[1:]
sys.path[:0] = [fb, l0, code]
import numpy as np, pyarrow as pa
import feedbook_v1 as FB, ll_live_depth_v1 as LD, ll_live_book_v1 as LB, ll_held_tops_v1 as HT, prod_C1_v5 as C1, prod_reader_derivative_ticker_v2 as RB, ll_live_ticker_v3 as LT
LT.no_gzip(RB); bad = 0
def ok(name, c):
    global bad
    print(('ok   ' if c else 'FAIL ') + name); bad += not c
FB.DAY0 = RB.d0_us; FB.DAY = 40 * 86_400_000_000; D = '20261102'; d0 = RB.d0_us(D); E = d0 // 1000 + 1000
def snap(L, bid=100, ask=101):
    return dict(symbol='XUSDT', lastUpdateId=L, E=E, T=E, recv_wall_ns=E * 10**6, b_px_m=[bid], b_px_e=[0], b_q_m=[5], b_q_e=[0], a_px_m=[ask], a_px_e=[0], a_q_m=[7], a_q_e=[0])
def msgs(rows):
    n = len(rows); f = lambda k: [r[k] for r in rows]
    return pa.table(dict(U=f('U'), u=f('u'), pu=f('pu'), T=[E] * n, E=[E + i for i in range(n)], recv_wall_ns=[(E + i) * 10**6 for i in range(n)], arrival_seq=list(range(n)), b_px_m=[[r['bp']] for r in rows], b_px_e=[[0]] * n, b_q_m=[[r['bq']] for r in rows], b_q_e=[[0]] * n, a_px_m=[[] for r in rows], a_px_e=[[] for r in rows], a_q_m=[[] for r in rows], a_q_e=[[] for r in rows]), schema=pa.schema([('U', pa.int64()), ('u', pa.int64()), ('pu', pa.int64()), ('T', pa.int64()), ('E', pa.int64()), ('recv_wall_ns', pa.int64()), ('arrival_seq', pa.int64()), ('b_px_m', pa.list_(pa.int64())), ('b_px_e', pa.list_(pa.int64())), ('b_q_m', pa.list_(pa.int64())), ('b_q_e', pa.list_(pa.int64())), ('a_px_m', pa.list_(pa.int64())), ('a_px_e', pa.list_(pa.int64())), ('a_q_m', pa.list_(pa.int64())), ('a_q_e', pa.list_(pa.int64()))]))
# a message seen before its snapshot is held, and starts the book when the snapshot lands
x = LD.Depth(FB, 'X', 'XUSDT', d0, 180_000_000)
x.table(msgs([dict(U=10, u=12, pu=9, bp=100, bq=6)])); ok('no snapshot: no row', x.sink.rows == [])
x.snaps([snap(11)]); ok('snapshot starts the book from the held message', x.eng.sync and len(x.sink.rows) == 1)
pk = x.pack(D); L = x.levels(D, [0]); ok('levels read back at the book scale', L['bid_qty'][0][0] == 6 * 10 ** x.qp and L['ask_px'][0][0] == 101 * 10 ** x.pp and pk['nb'][0] == 1 and pk['na'][0] == 1)
# a broken chain empties until a later snapshot, never carries on
x.table(msgs([dict(U=20, u=21, pu=19, bp=100, bq=8)])); ok('broken chain stops the book', not x.eng.sync)
for i in range(60):
    x.table(msgs([dict(U=30 + i, u=30 + i, pu=29 + i, bp=100, bq=9)]))
ok('held messages are capped', len(x.held) <= 24)
# funding clock rows survive the trim; other old rows go
T = LT.LiveTicker(RB, 'X', 'XUSDT', 60_000_000)
line = lambda a, f: 'binance-futures,XUSDT,%d,%d,%d,0.0001,,5,1,1,1' % (a, a, f)
T.add(D, [line(d0 + k * 1000000, d0 + (28800 if k >= 3 else 0) * 1000000) for k in range(1, 7)] + [line(d0 + 500 * 1000000, d0 + 28800 * 1000000)])
T.trim(D, d0 + 500 * 1000000); fts = T.pack(D)['fts']
ok('both rows of the funding step stay', len(set(fts.tolist())) == 2)
ok('rows with no step go', len(fts) < 7)
# held tops: a missing moment is a hole, never a borrowed value; returns come from the released code
with tempfile.TemporaryDirectory() as t:
    H = HT.HeldTops(C1, LB, t, [('X', 'XUSDT')], t)
    ok('missing top is a hole', H.at('X', 123) == ('BOOK_HOLE',))
    H.put('X', 100, ('', 200, 0, 90, 95)); H.put('X', 160, ('', 202, 0, 150, 155))
    r = C1.ret(H.at('X', 160), H.at('X', 100), 'pct'); ok('return equals 1 percent', float(r[1]) == 1.0)
    r = C1.ret(H.at('X', 160), H.at('X', 40), 'pct'); ok('hole gives no return', r[1] is None and r[0] == 'BOOK_HOLE')
    H.cut(120); ok('cut drops the old', H.at('X', 100) == ('BOOK_HOLE',) and H.at('X', 160)[0] == '')
print('UNITS', 'PASS' if not bad else 'FAIL %d' % bad); sys.exit(3 if bad else 0)
