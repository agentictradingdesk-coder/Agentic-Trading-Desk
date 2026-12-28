"""tests of balanced chunks and the quiet bar (LIVE4, 22 Oct 2026; AGG5A, AGG5B, TRD5 with 4 coins dropped 'silent 10 s' together at night).
Seconds; no network."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
import feed_v2_main as M


def S(n, **kw):
    s = {'ws_base': 'ws://h:1', 'symbols': ['C%02dUSDT' % i for i in range(n)], 'ws_streams': ['aggTrade', 'trade', 'depth', 'forceOrder'],
         'chunks': {'aggTrade': 20, 'trade': 20, 'depth': 10}, 'silent_s': 10}
    s.update(kw); return s


class Chunks(unittest.TestCase):
    def sizes(self, s, prefix):
        return [len(st) for name, _, st, _ in M.plan(s) if name.startswith(prefix) and not name.endswith('B')]
    def test_84_by_20_is_balanced(self):
        self.assertEqual(self.sizes(S(84), 'AGG'), [17, 17, 17, 17, 16])
        self.assertEqual(self.sizes(S(84), 'TRD'), [17, 17, 17, 17, 16])
    def test_every_symbol_once_and_no_tiny_chunk(self):
        for n in (1, 19, 20, 21, 41, 84, 86, 100):
            for pre in ('AGG', 'TRD', 'DEP'):
                z = self.sizes(S(n), pre)
                self.assertEqual(sum(z), n); self.assertLessEqual(max(z) - min(z), 1, (n, pre, z))
    def test_names_and_ab(self):
        names = [x[0] for x in M.plan(S(84))]
        self.assertIn('AGG5A', names); self.assertIn('AGG5B', names); self.assertNotIn('AGG6A', names); self.assertIn('FORCEA', names)


class Quiet(unittest.TestCase):
    def test_few_trade_coins_wait_longer(self):
        s = S(84)
        self.assertEqual(M.silent_for(s, 'AGG5A', ['a@aggTrade'] * 4), 60)
        self.assertEqual(M.silent_for(s, 'TRD5', ['a@trade'] * 14), 60)
        self.assertEqual(M.silent_for(s, 'AGG1A', ['a@aggTrade'] * 17), 10)
        self.assertEqual(M.silent_for(s, 'DEP9', ['a@depth@100ms'] * 4), 10)


if __name__ == '__main__':
    unittest.main()
