"""test_depth_trim_v1.py (Live/live_inputs, LIVE4 3 Nov 2026): ll_live_depth_v2 trim lets go of passed snapshots and keeps both cursors on the same snapshot. Planted: 10 snapshots, cursors at 6 and 7.
python3 -B test_depth_trim_v1.py <home code>"""
import sys
sys.path.insert(0, sys.argv[1]); import ll_live_depth_v2 as LD
class E: pass
d = LD.LiveDepth.__new__(LD.LiveDepth) if hasattr(LD, 'LiveDepth') else None
cls = [v for v in vars(LD).values() if isinstance(v, type) and hasattr(v, 'trim') and hasattr(v, 'snaps')][0]
d = cls.__new__(cls); d.sink = LD._Sink(); d.tail = 10; d.held = []
e = E(); e.snaps = [dict(L=i) for i in range(10)]; e.SL = list(range(10)); e.jt, e.jc = 6, 7; e.sync = False; d.eng = e
L_jt, L_jc = e.SL[e.jt], e.SL[e.jc]
d.trim(100)
assert len(e.SL) == 6 and e.SL[0] == 4, e.SL
assert e.SL[e.jt] == L_jt and e.SL[e.jc] == L_jc and e.snaps[e.jt]['L'] == L_jt, 'cursors on the same snapshots'
d.trim(100); assert len(e.SL) == 6, 'nothing more to let go'
e2 = E(); e2.snaps = [dict(L=i) for i in range(10)]; e2.SL = list(range(10)); e2.jt, e2.jc, e2.sync = 1, 8, True; d.eng = e2
d.trim(100); assert e2.SL[0] == 6 and e2.SL[e2.jc] == 8 and e2.jt == 0, (e2.SL, e2.jt, e2.jc)   # in sync: jt waits at the sync point, only jc moves
class Tx(dict):
    def __missing__(self, v):
        self[v] = str(v); return self[v]
e2.sp = Tx(); e2.sq = Tx()
for v in range(20001):
    e2.sq[v]
d.trim(100); assert len(e2.sq) == 0 and e2.sq[5] == '5', 'the text cache emptied past 20,000, made again on demand'
d.eng = None; d.trim(100)
print('DEPTH TRIM PASS 5 of 5')
