"""tests of bookTicker on A + B (LIVE4, 23 Oct 2026; the owner 09:45Z, LAB1: at the next planned restart). One connection kept about 84% of
Tardis' BTC book_ticker rows; two connections by chunk, merged on (symbol, u), first arrival kept, a 30 s window. Seconds; no network."""
import os, sys, random, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
import feed_v2_blocks as B, feed_v2_dedupe as D, feed_v2_recv as V, feed_v2_main as M
S = 10**9


def bt(u, conn, mono, sym='BTCUSDT'):
    r = B.parse('bookTicker', '{"e":"bookTicker","u":%d,"s":"%s","b":"100.10","B":"3","a":"100.20","A":"4","T":1,"E":2}' % (u, sym))[0]
    r.update({'conn': conn, 'recv_mono_ns': mono, 'other_recv_mono_ns': None, 'write_wall_ns': None}); return r


def settings(n=84):
    return {'ws_base': 'ws://h:1', 'symbols': ['C%02dUSDT' % i for i in range(n)], 'ws_streams': ['aggTrade', 'trade', 'bookTicker', 'depth', 'forceOrder'],
            'chunks': {'aggTrade': 20, 'trade': 20, 'bookTicker': 20, 'depth': 10}, 'silent_s': 10}


class BookAB(unittest.TestCase):
    def test_plan_has_two_connections_per_book_chunk(self):
        s = settings(); s['chunks']['bookTicker'] = 12; p = M.plan(s); book = [x for x in p if x[0].startswith('BOOK')]
        self.assertEqual([x[0] for x in book], ['BOOK%d' % i for i in range(1, 8)])      # 14:20Z: one connection a chunk again
        self.assertEqual(book[0][2][:2], ['c00usdt@bookTicker', 'c07usdt@bookTicker'])   # dealt: coin i to chunk i % 7 (busy coins spread)
        self.assertEqual(sorted(n for x in book for n in x[2]), sorted('c%02dusdt@bookTicker' % i for i in range(84)))   # each coin once
        self.assertEqual(sum(len(x[2]) for x in book), 84)
        self.assertEqual([x[2][:1] for x in p if x[0] in ('TRD1A', 'AGG1A')], [['c00usdt@aggTrade'], ['c00usdt@trade']])
        self.assertEqual(len([x for x in p if x[0].startswith('TRD1A')][0][2]), 17)   # other streams keep their blocks of the roster
        self.assertEqual([x[0] for x in p if x[0].startswith('DEP')], ['DEP%d' % i for i in range(1, 10)])   # depth stays single (one chain)

    def test_merge_window_is_30_s(self):
        r = V.Router(lambda *a: None)                                       # 14:20Z: bookTicker is not merged in this process now
        self.assertNotIn('bookTicker', r.merge); self.assertEqual(r.merge['trade'].window_ns, int(D.WINDOW_S * S))
        self.assertEqual(D.Merge('bookTicker', V.AB_WINDOW_S['bookTicker']).window_ns, 30 * S)   # kept for the split design

    def test_each_update_once_when_both_lose_rows(self):
        rnd = random.Random(20261023)
        A = [bt(u, 'A', u * 400000 + rnd.randint(0, 300000)) for u in range(5000) if u % 37]   # each side loses different rows
        Bs = [bt(u, 'B', u * 400000 + rnd.randint(0, 300000)) for u in range(5000) if u % 41]
        m = D.Merge('bookTicker', V.AB_WINDOW_S['bookTicker'])
        kept = [r for r in sorted(A + Bs, key=lambda r: r['recv_mono_ns']) if m.offer(r) is not None]
        self.assertEqual(sorted(r['u'] for r in kept), [u for u in range(5000) if u % 37 or u % 41])   # only rows lost on BOTH stay lost
        self.assertEqual(len(kept), len(set(r['u'] for r in kept)))

    def test_window_bounded_at_busy_rate(self):
        m = D.Merge('bookTicker', V.AB_WINDOW_S['bookTicker'])
        for u in range(120000): m.offer(bt(u, 'A', u * (S // 1000)))                  # 1,000 rows a second for 120 s
        self.assertLessEqual(m.size(), 30 * 1000 + 2)

    def test_same_u_other_coin_kept(self):
        m = D.Merge('bookTicker', 30.0)
        self.assertIsNotNone(m.offer(bt(7, 'A', 1, 'BTCUSDT'))); self.assertIsNotNone(m.offer(bt(7, 'B', 2, 'ETHUSDT')))


if __name__ == '__main__':
    unittest.main()
