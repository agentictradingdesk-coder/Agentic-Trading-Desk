"""tests of feed_v2_recv (B6a) on a FAKE websocket server and a FAKE HTTP server (127.0.0.1 only; no exchange): the stream map, the id
proof and its gap records, a hole filled by REST end to end (T3 live form), a drop and reconnect (T1/T2 offline form), A + B merged
(T20 live form), pings answered, a silent connection replaced. Seconds."""
import os, sys, json, time, tempfile, threading, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import feed_v2_recv as V, feed_v2_rest as RS, feed_v2_read as RD
from fake_ws_v1 import FakeWS
from test_feed_v2_rest import Fake as FakeHTTP

def agg_msg(a, sym='BTCUSDT'):
    T = int(time.time() * 1000)
    return json.dumps({'stream': sym.lower() + '@aggTrade', 'data': {'e': 'aggTrade', 'E': T, 's': sym, 'a': a, 'p': '100.10', 'q': '0.5', 'f': a * 2, 'l': a * 2 + 1, 'T': T, 'm': False}})

def read_all(root, stream):
    ids = []; srcs = []
    for h in sorted(os.listdir(os.path.join(root, 'live'))):
        t, _ = RD.read_live_hour(root, h.split('=')[1], stream)
        if t is not None: ids += t.column('a').to_pylist(); srcs += t.column('src').to_pylist()
    return ids, srcs

def wait(cond, s=5.0):
    end = time.time() + s
    while time.time() < end:
        if cond(): return True
        time.sleep(0.02)
    return False

class Unit(unittest.TestCase):
    def test_stream_map_and_url(self):
        self.assertEqual([V.block_of(x) for x in ('btcusdt@aggTrade', '!forceOrder@arr', 'ethusdt@depth@100ms', 'x@markPrice@1s', 'y@kline_1m', 'z@trade', 'z@bookTicker', 'q@other')],
                         ['aggTrade', 'forceOrder', 'depth', 'markPrice', 'kline1m', 'trade', 'bookTicker', None])
        self.assertEqual(V.stream_url(['btcusdt@aggTrade', '!forceOrder@arr'], 'ws://h:1'), 'ws://h:1/stream?streams=btcusdt@aggTrade/!forceOrder@arr')
    def test_id_proof_gap_and_late(self):
        out = []; gaps = []; r = V.Router(lambda s, row: out.append(row), on_gap=lambda *a: gaps.append(a))
        for a in (1, 2, 3, 7, 8, 5): r.route('A', agg_msg(a), 1, 1, a)
        self.assertEqual([g[2:4] for g in gaps], [(4, 6)]); self.assertEqual(r.stats['late_id_aggTrade'], 1); self.assertEqual(len(out), 6)
    def test_unlisted_counted_and_junk_ignored(self):
        out = []; r = V.Router(lambda s, row: out.append(row))
        r.route('A', agg_msg(1).replace('"m": false', '"m": false, "nq": "1"'), 1, 1, 1); r.route('A', '{"result":null,"id":1}', 1, 1, 2); r.route('A', 'not json', 1, 1, 3)
        self.assertEqual(r.unlisted[('aggTrade', 'nq')], 1); self.assertEqual((r.stats['no_envelope'], r.stats['bad_json'], len(out)), (1, 1, 1))

class Live(unittest.TestCase):
    def setUp(self): self.root = tempfile.mkdtemp(); self.servers = []
    def tearDown(self):
        for s in self.servers: s.close()
    def pipeline(self, ws_script, n_conns=1, silent_s=10.0, with_fill=False):
        ws = FakeWS(ws_script); self.servers.append(ws)
        wr = V.Writers(self.root, ['aggTrade']); stop = threading.Event()
        on_gap = None
        if with_fill:
            http = FakeHTTP(); self.servers.append(http); lane = RS.Lane(base=http.base)
            fill = RS.AggFill(lane, lambda rows: [wr.put('aggTrade', x) for x in rows])
            on_gap = lambda stream, sym, first, last, T: fill.gap(sym, first, last, T)
            threading.Thread(target=lambda: [lane.step() or time.sleep(0.005) for _ in iter(stop.is_set, True)], daemon=True).start()
        router = V.Router(wr.put, on_gap=on_gap); wr.merges = router.merge; wr.start()
        conns = [V.Connection(n, V.stream_url(['btcusdt@aggTrade'], ws.base), router, silent_s=silent_s, backoff_s=0.1).start() for n in 'AB'[:n_conns]]
        return ws, wr, router, conns, stop
    def finish(self, wr, conns, stop):
        for c in conns: c.stop()
        stop.set(); wr.close()
    def test_hole_filled_by_rest_end_to_end(self):
        msgs = [('text', agg_msg(a)) for a in list(range(1, 51)) + list(range(56, 61))]
        ws, wr, router, conns, stop = self.pipeline(lambda i: msgs, with_fill=True)
        self.assertTrue(wait(lambda: router.stats['rows_aggTrade'] >= 55)); time.sleep(0.5); self.finish(wr, conns, stop)
        ids, srcs = read_all(self.root, 'aggTrade')
        self.assertEqual(sorted(ids), list(range(1, 61))); self.assertEqual(srcs.count('rest_fill'), 5); self.assertEqual(ws.paths[0], '/stream?streams=btcusdt@aggTrade')
    def test_drop_and_reconnect(self):
        def script(i):
            return [('text', agg_msg(a)) for a in range(1, 21)] + [('drop',)] if i == 0 else [('text', agg_msg(a)) for a in range(21, 31)]
        ws, wr, router, conns, stop = self.pipeline(script)
        self.assertTrue(wait(lambda: router.stats['rows_aggTrade'] >= 30)); self.finish(wr, conns, stop)
        self.assertGreaterEqual(conns[0].stats['drops'], 1); self.assertGreaterEqual(conns[0].stats['connects'], 2)
        self.assertEqual(sorted(read_all(self.root, 'aggTrade')[0]), list(range(1, 31)))
    def test_a_and_b_merged_each_id_once(self):
        def script(i):
            ids = list(range(1, 41)) if i == 0 else [a for a in range(1, 41) if a % 7]
            return [('sleep', 0.01 * (i + 1))] + [('text', agg_msg(a)) for a in ids]
        ws, wr, router, conns, stop = self.pipeline(script, n_conns=2)
        self.assertTrue(wait(lambda: router.merge['aggTrade'].stats['kept'] >= 40)); time.sleep(0.3); self.finish(wr, conns, stop)
        self.assertEqual(sorted(read_all(self.root, 'aggTrade')[0]), list(range(1, 41)))
        self.assertGreaterEqual(router.merge['aggTrade'].stats['twin'], 30)
    def test_ping_answered(self):
        ws, wr, router, conns, stop = self.pipeline(lambda i: [('ping',), ('sleep', 0.5)])
        self.assertTrue(wait(lambda: ws.pongs >= 1)); self.finish(wr, conns, stop)
    def test_silent_connection_replaced(self):
        ws, wr, router, conns, stop = self.pipeline(lambda i: [('text', agg_msg(i + 1))], silent_s=0.4)
        self.assertTrue(wait(lambda: conns[0].stats['silent_replaced'] >= 1 and ws.conns >= 2, 4.0)); self.finish(wr, conns, stop)

if __name__ == '__main__': unittest.main()
