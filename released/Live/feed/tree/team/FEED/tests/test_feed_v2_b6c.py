"""tests of B6b part 2 (LIVE4): the depthSnapshot block, the depth chain check (pu must equal the last u; else RESYNC), the shed order
(depth, bookTicker, markPrice dropped and counted over their cap) and the spool (aggTrade, trade, forceOrder never dropped: spilled to
<root>/spool, drained back in, chunk files MOVED to spool_done, never deleted). No network; seconds."""
import os, sys, json, time, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
from fake_ws_v1 import FakeWS
import feed_v2_recv as V, feed_v2_read as RD, feed_v2_marks as MK, feed_v2_blocks as B, feed_v2_rest as RS, feed_v2_segment as S

def agg_msg(a, sym='BTCUSDT'):
    T = int(time.time() * 1000)
    return json.dumps({'stream': sym.lower() + '@aggTrade', 'data': {'e': 'aggTrade', 'E': T, 's': sym, 'a': a, 'p': '100.10', 'q': '0.5', 'f': a * 2, 'l': a * 2 + 1, 'T': T, 'm': False}})

def depth_msg(U, u, pu, sym='BTCUSDT'):
    T = int(time.time() * 1000)
    return json.dumps({'stream': sym.lower() + '@depth@100ms', 'data': {'e': 'depthUpdate', 'E': T, 'T': T, 's': sym, 'U': U, 'u': u, 'pu': pu, 'b': [['1.5', '2']], 'a': []}})

def ids_of(root, stream, col):
    out = []
    for h in sorted(os.listdir(os.path.join(root, 'live'))):
        t, _ = RD.read_live_hour(root, h.split('=')[1], stream)
        if t is not None: out += t.column(col).to_pylist()
    return out


class Snapshot(unittest.TestCase):
    def test_block_rows_exact(self):
        raw = '{"lastUpdateId":1027024,"E":1589436922972,"T":1589436922959,"symbol":"BTCUSDT","bids":[["4.00000000","431.00000000"]],"asks":[]}'
        r = B.parse('depthSnapshot', raw)[0]
        self.assertEqual((r['symbol'], r['lastUpdateId'], r['b_px_m'], r['b_px_e'], r['a_px_m']), ('BTCUSDT', 1027024, [400000000], [-8], []))
    def test_no_symbol_refused(self):
        self.assertRaises(B.ParseError, B.parse, 'depthSnapshot', '{"lastUpdateId":1,"E":1,"T":1,"bids":[],"asks":[]}')


class Chain(unittest.TestCase):
    def test_resync_on_broken_pu_only(self):
        rs = []; r = V.Router(lambda s, row: None, on_resync=lambda *a: rs.append(a))
        for U, u, pu in ((10, 20, 5), (21, 30, 20), (31, 40, 30), (45, 50, 44), (51, 60, 50), (70, 80, 60)): r.route('A', depth_msg(U, u, pu), 1, 1, U)
        self.assertEqual(rs, [('BTCUSDT', 40, 44)]); self.assertEqual(r.stats['resync_depth'], 1)   # (70,80,60): U jumps, pu chains: futures rule, no resync
    def test_chain_is_per_symbol(self):
        rs = []; r = V.Router(lambda s, row: None, on_resync=lambda *a: rs.append(a))
        r.route('A', depth_msg(1, 10, 0), 1, 1, 1); r.route('A', depth_msg(1, 7, 0, 'ETHUSDT'), 1, 1, 2); r.route('A', depth_msg(11, 12, 10), 1, 1, 3)
        r.route('A', depth_msg(8, 9, 7, 'ETHUSDT'), 1, 1, 4)
        self.assertEqual(rs, [])


class ShedAndSpool(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix='b6c_')
    def run_writers(self, w):
        w.stop.set(); w.run()
    def test_trades_never_lost_book_shed_and_counted(self):
        m = MK.Marks(self.root); w = V.Writers(self.root, ['aggTrade', 'depth'], caps={'aggTrade': 5, 'depth': 3}, marks=m)
        r = V.Router(w.put)
        for a in range(1, 13): r.route('A', agg_msg(a), 1, 1, a)
        for k in range(6): r.route('A', depth_msg(10 * k + 1, 10 * k + 10, 10 * k), 1, 1, 100 + k)
        self.assertEqual((w.stats['spool_aggTrade'], w.stats['shed_depth'], w.stats.get('shed_aggTrade', 0)), (7, 3, 0))
        self.run_writers(w)
        self.assertEqual(sorted(ids_of(self.root, 'aggTrade', 'a')), list(range(1, 13)))       # all 12, none dropped
        self.assertEqual(len(ids_of(self.root, 'depth', 'u')), 3)                               # 3 kept, 3 shed
        lines = [l.split('\t') for l in open(m.path(time.time_ns())).read().splitlines()[1:]]
        self.assertEqual(sorted(set((l[1], l[2]) for l in lines)), [('SHED', 'depth'), ('SPOOL', 'aggTrade')])
    def test_spool_chunks_moved_not_deleted(self):
        sp = V.Spool(self.root, 'aggTrade', chunk_rows=2); w = V.Writers(self.root, ['aggTrade'], caps={'aggTrade': 1})
        w.spools['aggTrade'] = sp; r = V.Router(w.put)
        for a in range(1, 8): r.route('A', agg_msg(a), 1, 1, a)
        self.assertEqual(len(sp.chunks()), 3)                                                  # 6 rows in 3 files, 1 row in the buffer
        self.run_writers(w)
        self.assertEqual(sp.chunks(), []); self.assertEqual(len(os.listdir(sp.done)), 3)
        self.assertEqual(sorted(ids_of(self.root, 'aggTrade', 'a')), list(range(1, 8)))
    def test_order_constants(self):
        self.assertEqual(V.SHED_ORDER, ('ticker', 'depth', 'bookTicker', 'markPrice'))   # 23 Oct: ticker shed first
        self.assertFalse(set(V.SHED_ORDER) & set(V.NEVER_SHED)); self.assertEqual(set(V.NEVER_SHED), {'aggTrade', 'trade', 'forceOrder'})


class StubLane(object):
    """submit() keeps the callbacks; answer(i, status, body) runs one (the real Lane is tested in test_feed_v2_rest)."""
    def __init__(self): self.asks = []
    def submit(self, kind, path, cb, episode=False): self.asks.append((kind, path, cb))
    def answer(self, i, status, body):
        self.asks[i][2](status, body, {'resp_recv_ns': 5, 'resp_recv_mono_ns': 6, 'req_sent_ns': 4, 'used_weight': 20})


class Wiring(unittest.TestCase):
    def test_resync_one_snapshot_in_flight_rows_and_mark(self):
        lane = StubLane(); rows = []; marks = []
        d = RS.DepthResync(lane, rows.extend, on_mark=lambda *a: marks.append(a))
        self.assertTrue(d.broken('BTCUSDT', 40, 44)); self.assertFalse(d.broken('BTCUSDT', 50, 55))
        self.assertEqual((len(lane.asks), d.coalesced), (1, 1)); self.assertEqual(lane.asks[0][:2], ('snapshot', '/fapi/v1/depth?symbol=BTCUSDT&limit=1000'))
        lane.answer(0, 200, b'{"lastUpdateId":77,"E":1,"T":2,"bids":[["1.5","2"]],"asks":[]}')
        self.assertEqual((rows[0]['symbol'], rows[0]['lastUpdateId'], rows[0]['src'], rows[0]['used_weight']), ('BTCUSDT', 77, 'rest_snapshot', 20))
        self.assertEqual(marks, [('RESYNC', 'depth', 'BTCUSDT', 40, 44, '', 'snapshot asked')])
        self.assertTrue(d.broken('BTCUSDT', 90, 95))                                            # answered: a new break asks again
    def test_failed_snapshot_frees_the_symbol(self):
        lane = StubLane(); d = RS.DepthResync(lane, lambda r: None)
        d.broken('ETHUSDT', 1, 3); lane.answer(0, 429, b''); self.assertTrue(d.broken('ETHUSDT', 4, 9))
    def test_fill_done_marks(self):
        lane = StubLane(); done = []; now = [10**13]
        f = RS.AggFill(lane, lambda r: None, clock_ms=lambda: now[0], on_done=done.append)
        f.gap('BTCUSDT', 4, 6, now[0] - 1000)
        lane.answer(0, 200, json.dumps([{'a': a, 'p': '1.0', 'q': '2', 'f': a, 'l': a, 'T': 1, 'm': True} for a in (4, 5, 6)]).encode())
        f.gap('BTCUSDT', 9, 9, now[0] - 1000); lane.answer(1, 418, b'')
        f.gap('BTCUSDT', 20, 30, now[0] - 49 * 3600 * 1000)
        self.assertEqual([RS.gap_mark(g)[0] for g in done], ['FILLED', 'PARTIAL', 'UNFILLABLE'])
        self.assertEqual(RS.gap_mark(done[0]), ('FILLED', 'aggTrade', 'BTCUSDT', 4, 6, 3, 'calls 1'))
        self.assertEqual(RS.gap_mark(done[1])[6], 'calls 1, http 418'); self.assertTrue(RS.gap_mark(done[2])[6].endswith('older than 48 h'))
        for g in done: MK.Marks(tempfile.mkdtemp()).add(*RS.gap_mark(g))                      # every kind is a promised kind


class RestThroughMerge(unittest.TestCase):
    """TEST1 T20: a REST-filled row and a late live copy of the same id are kept ONCE."""
    def rest_row(self, a):
        T = int(time.time() * 1000)
        return {'symbol': 'BTCUSDT', 'a': a, 'f': 2 * a, 'l': 2 * a + 1, 'T': T, 'E': None, 'm': False, 'p_m': 1001, 'p_e': -1, 'q_m': 5, 'q_e': -1,
                'src': 'rest_fill', 'conn': 'REST', 'raw': b'{}', 'recv_wall_ns': time.time_ns(), 'recv_mono_ns': time.monotonic_ns(),
                'other_recv_mono_ns': None, 'frame_seq': None, 'arrival_seq': None, 'write_wall_ns': None, 'req_sent_ns': 1, 'used_weight': 20}
    def test_fill_first_then_late_live_copies(self):
        out = []; gaps = []; r = V.Router(lambda s, row: out.append(row), on_gap=lambda *a: gaps.append(a))
        for a in (1, 2): r.route('AGG1A', agg_msg(a), 1, time.monotonic_ns(), a)
        r.route('AGG1A', agg_msg(4), 1, time.monotonic_ns(), 4)                         # 3 still in flight on B: a false hole
        self.assertEqual([g[2:4] for g in gaps], [(3, 3)])
        r.offer_rest('aggTrade', [self.rest_row(3)])                                   # the fill writes 3
        for a in (1, 2, 3, 4): r.route('AGG1B', agg_msg(a), 1, time.monotonic_ns(), a)  # B's copies, 3 late
        ids = sorted(x['a'] for x in out); self.assertEqual(ids, [1, 2, 3, 4])
        self.assertEqual([x['src'] for x in out if x['a'] == 3], ['rest_fill'])
    def test_live_first_then_fill_dropped(self):
        out = []; r = V.Router(lambda s, row: out.append(row))
        for a in (1, 2, 3): r.route('AGG1A', agg_msg(a), 1, time.monotonic_ns(), a)
        r.offer_rest('aggTrade', [self.rest_row(2), self.rest_row(5)])
        self.assertEqual(sorted(x['a'] for x in out), [1, 2, 3, 5]); self.assertEqual(r.stats['rest_dup_aggTrade'], 1)


class SeedAfterRestart(unittest.TestCase):
    """T1, T13: the id proof starts from the last ids on disk."""
    def test_hole_across_a_restart_is_a_gap(self):
        root = tempfile.mkdtemp(prefix='seed_'); old = int(time.time() * 1000) - 49 * 3600 * 1000
        w = S.SegmentWriter(root, 'aggTrade')
        for a in (1, 2, 3, 4, 5):
            w.add({'symbol': 'BTCUSDT', 'a': a, 'f': a, 'l': a, 'T': old + a, 'E': old + a, 'm': False, 'p_m': 1, 'p_e': 0, 'q_m': 1, 'q_e': 0,
                   'recv_wall_ns': (old + a) * 10**6, 'recv_mono_ns': 1, 'conn': 'A', 'frame_seq': a, 'other_recv_mono_ns': None, 'arrival_seq': a,
                   'write_wall_ns': None, 'src': 'ws', 'raw': b'{}', 'req_sent_ns': None, 'used_weight': None})
        w.close()
        gaps = []; r = V.Router(lambda s, row: None, on_gap=lambda *a: gaps.append(a))
        self.assertEqual(r.seed(root), {'aggTrade': 1, 'trade': 0})
        r.route('AGG1A', agg_msg(9), 1, time.monotonic_ns(), 1)
        self.assertEqual(gaps, [('aggTrade', 'BTCUSDT', 6, 8, old + 5)])
    def test_empty_root_seeds_nothing(self):
        r = V.Router(lambda s, row: None); self.assertEqual(r.seed(tempfile.mkdtemp()), {'aggTrade': 0, 'trade': 0})


class StateFileSeed(unittest.TestCase):
    """LAB1 B7 MUST 6b: last ids from a state file in milliseconds; a symbol missing there is searched in the background and its hole
    opened when found, even after live rows began."""
    def row(self, sym, a, T):
        return {'symbol': sym, 'a': a, 'f': a, 'l': a, 'T': T, 'E': T, 'm': False, 'p_m': 1, 'p_e': 0, 'q_m': 1, 'q_e': 0,
                'recv_wall_ns': T * 10**6, 'recv_mono_ns': time.monotonic_ns(), 'conn': 'A', 'frame_seq': a, 'other_recv_mono_ns': None,
                'arrival_seq': a, 'write_wall_ns': None, 'src': 'ws', 'raw': b'{}', 'req_sent_ns': None, 'used_weight': None}
    def test_writers_save_last_ids_whole(self):
        root = tempfile.mkdtemp(prefix='st_'); w = V.Writers(root, ['aggTrade']); T = int(time.time() * 1000)
        for a in (5, 3, 9): w.put('aggTrade', self.row('BTCUSDT', a, T + a))
        w.put('aggTrade', self.row('ETHUSDT', 4, T)); w.stop.set(); w.run()
        d = json.load(open(os.path.join(root, 'state', 'last_ids.json')))
        self.assertEqual(d, {'aggTrade': {'BTCUSDT': [9, T + 9], 'ETHUSDT': [4, T]}})
        self.assertEqual([f for f in os.listdir(os.path.join(root, 'state')) if '.new_' in f], [])
    def test_state_seed_is_fast_even_beside_a_big_hour(self):
        root = tempfile.mkdtemp(prefix='st_'); T = int(time.time() * 1000) - 3600 * 1000
        w = S.SegmentWriter(root, 'aggTrade')
        for a in range(1, 200001): w.add(self.row('BTCUSDT', a, T))
        w.close()
        os.makedirs(os.path.join(root, 'state')); json.dump({'aggTrade': {'BTCUSDT': [200000, T]}}, open(os.path.join(root, 'state', 'last_ids.json'), 'w'))
        gaps = []; r = V.Router(lambda s, row: None, on_gap=lambda *a: gaps.append(a))
        t0 = time.time(); self.assertEqual(r.seed_from_state(root), {'aggTrade': 1}); self.assertLess(time.time() - t0, 0.05)
        r.route('AGG1A', agg_msg(200005), 1, time.monotonic_ns(), 1)
        self.assertEqual(gaps, [('aggTrade', 'BTCUSDT', 200001, 200004, T)])
    def test_missing_symbol_found_late_opens_its_hole(self):
        root = tempfile.mkdtemp(prefix='st_'); T = int(time.time() * 1000) - 7200 * 1000
        w = S.SegmentWriter(root, 'aggTrade')
        for a in (1, 2, 3): w.add(self.row('ETHUSDT', a, T + a))
        w.close()
        gaps = []; r = V.Router(lambda s, row: None, on_gap=lambda *a: gaps.append(a))
        self.assertEqual(r.seed_from_state(root), {})                                         # no state file
        r.route('AGG1A', agg_msg(10, 'ETHUSDT'), 1, time.monotonic_ns(), 1)                    # live began first: no gap yet
        self.assertEqual(gaps, [])
        found = r.seed_search(root, {('aggTrade', 'ETHUSDT'), ('aggTrade', 'SOLUSDT')})
        self.assertEqual(found, {('aggTrade', 'ETHUSDT'): (3, T + 3)})
        self.assertEqual(gaps, [('aggTrade', 'ETHUSDT', 4, 9, T + 3)])
    def test_search_stops_at_the_age_limit(self):
        root = tempfile.mkdtemp(prefix='st_'); T = int(time.time() * 1000) - 60 * 3600 * 1000
        w = S.SegmentWriter(root, 'aggTrade'); w.add(self.row('ETHUSDT', 1, T)); w.close()
        r = V.Router(lambda s, row: None); self.assertEqual(r.seed_search(root, {('aggTrade', 'ETHUSDT')}, max_age_h=48), {})


class DiskStopGate(unittest.TestCase):
    """LAB1 B7 MUST 7: a segment never opens while the disk is stopped."""
    def test_no_open_when_refused(self):
        root = tempfile.mkdtemp(prefix='ds_'); ok = [False]; w = S.SegmentWriter(root, 'aggTrade', may_open=lambda: ok[0])
        w.add(StateFileSeed.row(None, 'BTCUSDT', 1, int(time.time() * 1000)))
        self.assertRaises(OSError, w.flush); self.assertFalse(os.path.exists(os.path.join(root, 'live')))
        ok[0] = True; w.flush(); w.close(); self.assertTrue(os.path.exists(os.path.join(root, 'live')))
    def test_blocked_writers_queue_nothing(self):
        w = V.Writers(tempfile.mkdtemp(prefix='ds_'), ['aggTrade']); w.blocked = True
        w.put('aggTrade', StateFileSeed.row(None, 'BTCUSDT', 1, 1)); self.assertEqual((w.q.qsize(), w.stats['blocked_aggTrade']), (0, 1))


class RawWsWrap(unittest.TestCase):
    def test_raw_forceorder_frame_is_routed(self):
        force = '{"e":"forceOrder","E":1568014460893,"o":{"s":"BTCUSDT","S":"SELL","o":"LIMIT","f":"IOC","q":"0.014","p":"9910","ap":"9910","X":"FILLED","l":"0.014","z":"0.014","T":1568014460893}}'
        ws = FakeWS(lambda i: [('text', force)]); out = []
        try:
            r = V.Router(lambda s, row: out.append((s, row)))
            c = V.Connection('FORCEA', ws.base + '/market/ws/!forceOrder@arr', r, backoff_s=0.1, wrap='!forceOrder@arr'); c.start()
            end = time.time() + 3
            while time.time() < end and not out: time.sleep(0.02)
            c.stop()
            self.assertEqual((out[0][0], out[0][1]['symbol'], out[0][1]['S']), ('forceOrder', 'BTCUSDT', 'SELL'))
            self.assertEqual(ws.paths[0], '/market/ws/!forceOrder@arr')
        finally:
            ws.close()


class TailSeed(unittest.TestCase):
    """LAB1 MUST 6c (TEST1 T1): the seed is never below the ids readable on disk, even when the state file lags them."""
    def write(self, root, sym, ids, T):
        w = S.SegmentWriter(root, 'aggTrade')
        for a in ids: w.add(StateFileSeed.row(None, sym, a, T))
        w.close()
    def test_state_behind_disk_is_raised_to_the_tail(self):
        root = tempfile.mkdtemp(prefix='tail_'); T = int(time.time() * 1000)
        self.write(root, 'BTCUSDT', range(1, 401), T)
        os.makedirs(os.path.join(root, 'state')); json.dump({'aggTrade': {'BTCUSDT': [309, T]}}, open(os.path.join(root, 'state', 'last_ids.json'), 'w'))
        gaps = []; r = V.Router(lambda s, row: None, on_gap=lambda *a: gaps.append(a))
        r.seed_from_state(root); self.assertEqual(r.seed_tail(root), {'aggTrade': 1, 'trade': 0})
        r.route('AGG1A', agg_msg(410), 1, time.monotonic_ns(), 1)
        self.assertEqual([g[2:4] for g in gaps], [(401, 409)])                                  # not 310..409: nothing on disk is fetched twice
    def test_state_ahead_of_tail_keeps_the_state(self):
        root = tempfile.mkdtemp(prefix='tail_'); T = int(time.time() * 1000)
        self.write(root, 'BTCUSDT', range(1, 11), T)
        os.makedirs(os.path.join(root, 'state')); json.dump({'aggTrade': {'BTCUSDT': [50, T]}}, open(os.path.join(root, 'state', 'last_ids.json'), 'w'))
        r = V.Router(lambda s, row: None); r.seed_from_state(root); r.seed_tail(root)
        self.assertEqual(r.last_id[('aggTrade', 'BTCUSDT')], 50)
    def test_tail_of_a_big_part_is_fast(self):
        root = tempfile.mkdtemp(prefix='tail_'); T = int(time.time() * 1000); w = S.SegmentWriter(root, 'aggTrade', batch_bytes=1 << 30)
        syms = ['S%02dUSDT' % k for k in range(80)]
        for a in range(1, 400001): w.add(StateFileSeed.row(None, syms[a % 80], a, T))
        w.close()
        r = V.Router(lambda s, row: None); t0 = time.time(); got = r.seed_tail(root); dt = time.time() - t0
        self.assertEqual(got['aggTrade'], 80); self.assertEqual(r.last_id[('aggTrade', 'S00USDT')], 400000); self.assertLess(dt, 2.0)


if __name__ == '__main__':
    unittest.main()
