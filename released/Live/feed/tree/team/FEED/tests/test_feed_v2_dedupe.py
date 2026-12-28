"""tests of feed_v2_dedupe (B4, T20 offline form): A and B reordered, first arrival kept, the twin's time recorded, same-connection
replays dropped, the window bounded, only_<conn> counted at expiry. Seconds."""
import os, sys, random, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
import feed_v2_blocks as B, feed_v2_dedupe as D
S = 10**9
FO = B.parse('forceOrder', '{"e":"forceOrder","E":1,"o":{"s":"BTCUSDT","S":"SELL","o":"LIMIT","f":"IOC","q":"0.014","p":"9910","ap":"9910","X":"FILLED","l":"0.014","z":"0.014","T":1}}')[0]

def agg(a, conn, mono, sym='BTCUSDT'):
    r = B.parse('aggTrade', '{"e":"aggTrade","E":1,"s":"%s","a":%d,"p":"1","q":"1","f":1,"l":1,"T":1,"m":false}' % (sym, a))[0]
    r.update({'conn': conn, 'recv_mono_ns': mono, 'other_recv_mono_ns': None, 'write_wall_ns': None}); return r

class T(unittest.TestCase):
    def test_first_arrival_kept_and_twin_time_recorded(self):
        m = D.Merge('aggTrade'); b = agg(1, 'B', 100); a = agg(1, 'A', 130)
        self.assertIs(m.offer(b), b); self.assertIsNone(m.offer(a)); self.assertEqual(b['other_recv_mono_ns'], 130)
        self.assertEqual((m.stats['kept'], m.stats['twin']), (1, 1))
    def test_reordered_streams_give_each_id_once(self):
        rnd = random.Random(7); A = [agg(i, 'A', i * 1000 + rnd.randint(0, 900)) for i in range(500)]
        Bs = [agg(i, 'B', i * 1000 + rnd.randint(0, 900)) for i in range(500) if i % 50]       # B lost 10 rows
        rows = sorted(A + Bs, key=lambda r: r['recv_mono_ns'])
        m = D.Merge('aggTrade'); kept = [r for r in rows if m.offer(r) is not None]
        self.assertEqual(sorted(r['a'] for r in kept), list(range(500)))
        m.expire(10**15); self.assertEqual(m.stats['only_A'], 10); self.assertEqual(m.stats.get('only_B', 0), 0)
    def test_same_connection_replay_dropped(self):
        m = D.Merge('aggTrade'); m.offer(agg(1, 'A', 1)); self.assertIsNone(m.offer(agg(1, 'A', 2))); self.assertEqual(m.stats['same_conn_dup'], 1)
    def test_late_twin_after_write(self):
        m = D.Merge('aggTrade'); r = agg(1, 'A', 1); m.offer(r); r['write_wall_ns'] = 5; m.written(r)
        self.assertIsNone(m.offer(agg(1, 'B', 2))); self.assertEqual(m.stats['late_twin'], 1)
    def test_window_bounded(self):
        m = D.Merge('aggTrade')
        for i in range(1000): m.offer(agg(i, 'A', i * S))       # one row a second for 1,000 s
        self.assertLessEqual(m.size(), 122)
    def test_symbols_are_part_of_the_key(self):
        m = D.Merge('aggTrade'); self.assertIsNotNone(m.offer(agg(1, 'A', 1, 'BTCUSDT'))); self.assertIsNotNone(m.offer(agg(1, 'B', 2, 'ETHUSDT')))
    def test_forceorder_key(self):
        f = '{"e":"forceOrder","E":1,"o":{"s":"BTCUSDT","S":"SELL","o":"LIMIT","f":"IOC","q":"0.014","p":"9910","ap":"9910","X":"FILLED","l":"0.014","z":"0.014","T":5}}'
        def fo(conn, mono):
            r = B.parse('forceOrder', f)[0]; r.update({'conn': conn, 'recv_mono_ns': mono, 'other_recv_mono_ns': None, 'write_wall_ns': None}); return r
        m = D.Merge('forceOrder'); self.assertIsNotNone(m.offer(fo('A', 1))); self.assertIsNone(m.offer(fo('B', 2)))
        g = fo('B', 3); g['q_m'] = 15; self.assertIsNotNone(m.offer(g))               # another quantity = another liquidation

class Jitter(unittest.TestCase):
    def test_every_pair_delay_kept_late_ones_too(self):
        m = D.Merge('aggTrade'); r = agg(1, 'A', 0); m.offer(r); r['write_wall_ns'] = 1; m.written(r); m.offer(agg(1, 'B', 5 * 10**6))
        m.offer(agg(2, 'A', 10**9)); m.offer(agg(2, 'B', 10**9 + 2 * 10**6))
        n, p50, p99 = m.jitter(); self.assertEqual((n, sorted(m.delays_ms)), (2, [2.0, 5.0])); self.assertEqual(m.stats['late_twin'], 1)

class EarliestKept(unittest.TestCase):
    """LAB1 MUST 8: when the twin was RECEIVED first but routed second, the kept row takes its receive fields."""
    def test_earlier_twin_moves_the_receive_time(self):
        m = D.Merge('forceOrder')
        late = dict(FO, recv_mono_ns=2000, recv_wall_ns=20, conn='A', frame_seq=7, raw=b'a', write_wall_ns=None, other_recv_mono_ns=None)
        early = dict(FO, recv_mono_ns=1000, recv_wall_ns=10, conn='B', frame_seq=3, raw=b'b')
        kept = m.offer(late); self.assertIs(kept, late); self.assertIsNone(m.offer(early))
        self.assertEqual((kept['recv_mono_ns'], kept['recv_wall_ns'], kept['conn'], kept['frame_seq'], kept['raw'], kept['other_recv_mono_ns']),
                         (1000, 10, 'B', 3, b'b', 2000))
        self.assertEqual(m.stats['earlier_twin'], 1)
    def test_later_twin_only_fills_other(self):
        m = D.Merge('forceOrder')
        first = dict(FO, recv_mono_ns=1000, recv_wall_ns=10, conn='A', frame_seq=3, raw=b'a', write_wall_ns=None, other_recv_mono_ns=None)
        m.offer(first); m.offer(dict(FO, recv_mono_ns=1500, recv_wall_ns=15, conn='B', frame_seq=4, raw=b'b'))
        self.assertEqual((first['recv_mono_ns'], first['conn'], first['other_recv_mono_ns']), (1000, 'A', 1500))


if __name__ == '__main__': unittest.main()
