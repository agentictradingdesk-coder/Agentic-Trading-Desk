"""tests of feed_v2_book (LIVE4, 23 Oct 2026): a snapshot + diffs give the right top levels; a zero quantity removes a level; diffs before
the snapshot are dropped; the bridge rule; a broken chain drops the book until the next snapshot (counted, no guessed row); best first;
exact decimals. Seconds; no network."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
import feed_v2_book as K


def lv(pairs):
    return [p for p, _ in pairs], [-1] * len(pairs), [q for _, q in pairs], [0] * len(pairs)


def snap(L, bids, asks):
    bm, be, bq, bqe = lv(bids); am, ae, aq, aqe = lv(asks)
    return {'lastUpdateId': L, 'b_px_m': bm, 'b_px_e': be, 'b_q_m': bq, 'b_q_e': bqe, 'a_px_m': am, 'a_px_e': ae, 'a_q_m': aq, 'a_q_e': aqe}


def diff(U, u, pu, bids=(), asks=(), T=0):
    d = snap(0, list(bids), list(asks)); del d['lastUpdateId']; d.update({'U': U, 'u': u, 'pu': pu, 'T': T, 'E': T}); return d


class Rebuild(unittest.TestCase):
    def test_snapshot_then_diffs(self):
        s = snap(100, [(1000, 5), (999, 3)], [(1001, 4), (1002, 2)])
        rows, st = K.rebuild([s], [diff(90, 99, 89), diff(95, 101, 99, bids=[(1000, 0), (998, 7)], asks=[(1001, 1)], T=1),
                                   diff(102, 103, 101, asks=[(1000, 2)], T=2)], levels=2)
        self.assertEqual(st['no_book'], 1); self.assertEqual(st['rows'], 2)                # a diff before the snapshot: no book yet
        self.assertEqual([x[0] for x in rows[0]['bids']], [999, 998]); self.assertEqual(rows[0]['asks'][0][:3], (1001, -1, 1))
        self.assertEqual([x[0] for x in rows[1]['asks']], [1000, 1001])            # a new better ask comes first

    def test_no_bridge_and_broken_chain(self):
        s = snap(100, [(1000, 5)], [(1001, 4)])
        rows, st = K.rebuild([s], [diff(105, 110, 104)])                          # U > L+1: no bridge
        self.assertEqual((st['rows'], st['no_bridge']), (0, 1))
        s2 = snap(200, [(1000, 5)], [(1001, 4)])
        rows, st = K.rebuild([s, s2], [diff(100, 101, 99), diff(102, 103, 101), diff(150, 160, 149), diff(201, 205, 200), diff(206, 207, 205)])
        self.assertEqual(st['chain_breaks'], 1); self.assertEqual(st['snapshots_used'], 2)
        self.assertEqual([r['u'] for r in rows], [101, 103, 205, 207])            # nothing guessed between the break and the next snapshot

    def test_no_snapshot_no_row(self):
        rows, st = K.rebuild([], [diff(1, 2, 0)])
        self.assertEqual((rows, st['no_book']), ([], 1))

    def test_same_price_other_exponent_is_one_level(self):
        s = snap(100, [(1000, 5)], [(1001, 4)])                                       # 100.0 (m 1000, e -1)
        d = diff(100, 101, 99, bids=[(10000, 9)]); d['b_px_e'] = [-2]                 # 100.00 (m 10000, e -2): the same price
        rows, st = K.rebuild([s], [d], levels=5)
        self.assertEqual(len(rows[0]['bids']), 1); self.assertEqual(rows[0]['bids'][0][2], 9)

    def test_sorted_book_equals_brute_force(self):
        import random; rnd = random.Random(20261023)                                  # a fixed seed: the same test every run
        s = snap(100, [(1000 - i, 1 + i) for i in range(40)], [(1001 + i, 1 + i) for i in range(40)])
        diffs = []; u = 100
        for k in range(3000):
            b = [(rnd.randint(940, 1000), rnd.choice([0, 0, rnd.randint(1, 9)])) for _ in range(rnd.randint(0, 4))]
            a = [(rnd.randint(1001, 1060), rnd.choice([0, 0, rnd.randint(1, 9)])) for _ in range(rnd.randint(0, 4))]
            b = list(dict(b).items()); a = list(dict(a).items())
            diffs.append(diff(u + 1 if k == 0 else u + 1, u + 3, u if k else 99, bids=b, asks=a, T=k)); u += 3
        rows, st = K.rebuild([s], diffs, levels=25)
        self.assertEqual(st['rows'], 3000)
        bids = {p: q for p, q in [(1000 - i, 1 + i) for i in range(40)]}; asks = {p: q for p, q in [(1001 + i, 1 + i) for i in range(40)]}
        for d, r in zip(diffs, rows):
            for book, side in ((bids, 'b'), (asks, 'a')):
                for p, q in zip(d[side + '_px_m'], d[side + '_q_m']):
                    if q: book[p] = q
                    else: book.pop(p, None)
            self.assertEqual([(x[0], x[2]) for x in r['bids']], sorted(bids.items(), reverse=True)[:25])
            self.assertEqual([(x[0], x[2]) for x in r['asks']], sorted(asks.items())[:25])

    def test_stream_refuses_out_of_order(self):
        s = snap(100, [(1000, 5)], [(1001, 4)])
        with self.assertRaises(ValueError): list(K.iter_book([s], [diff(100, 103, 99), diff(101, 102, 99)]))

    def test_stream_equals_list(self):
        s = snap(100, [(1000, 5)], [(1001, 4)]); ds = [diff(100, 101, 99, bids=[(999, 1)]), diff(102, 103, 101, asks=[(1001, 0), (1002, 3)])]
        import collections; st = collections.Counter()
        self.assertEqual(list(K.iter_book([s], iter(ds), 25, st)), K.rebuild([s], ds)[0]); self.assertEqual(st['rows'], 2)

    def test_book_drops_diff_older_than_snapshot(self):
        b = K.Book(snap(100, [(1000, 5)], [(1001, 4)]))
        self.assertEqual(b.apply(diff(90, 99, 89, bids=[(1000, 0)])), 'old'); self.assertEqual(b.top(5)[0][0][2], 5)   # the level is kept


if __name__ == '__main__':
    unittest.main()
