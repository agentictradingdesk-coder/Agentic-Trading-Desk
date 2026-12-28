"""T44 / E32 (FEED_SCOPE_ARCH_V1_7, B07, B09, R2-01): exact pooled p99, receipt-hour membership, clock step, commit-time eligibility."""
import os, random, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code_v17_test'))
import feed_v16_recvp99 as P

MS = 10**6; S = 10**9


def h_of(delays_ms):
    h = P.RecvHist()
    for d in delays_ms:
        h.add(10**15 + int(d * MS), 10**15)
    return h


def brute_p99(delays_ms):
    xs = sorted(delays_ms); n = len(xs); r = -(-99 * n // 100)
    x = xs[r - 1]
    return 0 if x < 0 else (60000 if x >= 60000 else int(x) + 1)


class T(unittest.TestCase):
    def test_exact_against_brute_force(self):
        rnd = random.Random(7)
        for n in (1, 99, 100, 101, 1000, 12345):
            xs = [rnd.expovariate(1 / 400.0) for _ in range(n)]
            self.assertEqual(h_of(xs).p99_ms(), brute_p99(xs))

    def test_minute_summaries_not_enough_but_bins_are(self):
        # two populations, identical per-minute p50/p99 summaries would hide this; pooled bins give the true answer
        a = [10] * 990 + [50] * 10          # minute 1
        b = [10] * 990 + [50] * 10          # minute 2
        c = [10] * 1980 + [10] * 20         # a different hour with the same "p99 ~ 10 or 50" summaries possible
        self.assertEqual(h_of(a).merge(h_of(b)).p99_ms(), brute_p99(a + b))
        self.assertEqual(h_of(c).p99_ms(), 11)

    def test_unequal_volume_minutes(self):
        busy = [5] * 9900 + [900] * 100; quiet = [2000] * 10
        self.assertEqual(h_of(busy).merge(h_of(quiet)).p99_ms(), brute_p99(busy + quiet))

    def test_edges_neg_ovf_empty(self):
        self.assertEqual(h_of([-2000] * 100).p99_ms(), 0)       # clock step backwards lands in NEG
        self.assertEqual(h_of([70000] * 100).p99_ms(), 60000)
        self.assertIsNone(P.RecvHist().p99_ms())

    def test_e32_file_and_commit_rule(self):
        d = tempfile.mkdtemp()
        parts = []
        for proc, mult in (('FEED-A', 1), ('FEED-B', 1)):
            hs = {'trade': h_of([1199.5] * 100), 'bookTicker': h_of([3399.5] * 100), 'depth': h_of([7899.5] * 100)}
            parts.append(P.write_part(d, '2026112710', proc, hs)[0])
        clock = iter([1000 * S, 1020 * S])
        P.write_recv_p99(d, '2026112710', parts, ['trade', 'bookTicker', 'depth', 'hl_ctx'], 'c0de', lambda: next(clock))
        committed, rows = P.read_recv_p99(d, '2026112710')
        self.assertEqual(committed, 1020 * S)                    # the .ok time, not written_at (1000 s)
        self.assertEqual(rows, {'trade': (1200, 200), 'bookTicker': (3400, 200), 'depth': (7900, 200), 'hl_ctx': (None, 0)})
        self.assertFalse(P.usable_for_step(committed, 1005 * S))  # a step ending before the commit uses w_cap
        self.assertTrue(P.usable_for_step(committed, 1020 * S))
        open(os.path.join(d, 'RECV_P99_2026112710.tsv'), 'ab').write(b'x')
        self.assertIsNone(P.read_recv_p99(d, '2026112710'))      # invalid -> w_cap
        self.assertIsNone(P.read_recv_p99(d, '2026112711'))      # missing -> w_cap

    def test_part_roundtrip_and_torn(self):
        d = tempfile.mkdtemp()
        p, _ = P.write_part(d, 'H', 'X', {'trade': h_of([1, 2, 3])})
        hs, _ = P.read_part(p)
        self.assertEqual(hs['trade'].rows, 3)
        data = open(p, 'rb').read(); open(p, 'wb').write(data[:-8])
        with self.assertRaises(ValueError):
            P.read_part(p)



class V17(unittest.TestCase):
    """V1.7 B07 and B09 closure tests (Codex round 2 fixtures)."""
    def test_censored_label(self):                      # in-range boundary, NEG and OVF ranks, judged without the histogram code
        self.assertEqual((h_of([999.9] * 100).p99_ms(), h_of([999.9] * 100).censored()), (1000, ''))
        self.assertEqual((h_of([1000.0] * 100).p99_ms(), h_of([1000.0] * 100).censored()), (1001, ''))
        self.assertEqual((h_of([90000] * 100).p99_ms(), h_of([90000] * 100).censored()), (60000, 'HIGH'))   # true value 90,000
        self.assertEqual((h_of([-1500] * 100).p99_ms(), h_of([-1500] * 100).censored()), (0, 'LOW'))       # true value -1,500
        mix = [100] * 98 + [90000] * 2                                   # 2 % overflow: the rank (99) is in OVF
        self.assertEqual(h_of(mix).censored(), 'HIGH')
        mix = [100] * 99 + [90000] * 1                                   # 1 %: rank 99 is still in range
        self.assertEqual((h_of(mix).p99_ms(), h_of(mix).censored()), (101, ''))

    def publish(self, d, with_b=True, extra_epoch=None):
        a = {'trade': h_of([1000] * 100)}; b = {'trade': h_of([4000] * 100)}
        P.write_epoch_start(d, 'H', 'FEED-A', 'e1'); P.write_part(d, 'H', 'FEED-A', a, epoch='e1')
        P.write_epoch_start(d, 'H', 'FEED-B', 'e1')
        if with_b: P.write_part(d, 'H', 'FEED-B', b, epoch='e1')
        if extra_epoch: P.write_epoch_start(d, 'H', 'FEED-A', extra_epoch)
        exp, parts = P.contributions(d, 'H')
        clock = iter([1, 2])
        P.write_recv_p99(d, 'H', parts, ['trade'], 'c0de', lambda: next(clock), expected=exp)
        return P.read_recv_p99(d, 'H')[1]['trade'], open(os.path.join(d, 'RECV_P99_H.tsv')).read()

    def test_missing_part_is_not_zero(self):            # A 100 at 1,000 ms, B 100 at 4,000 ms
        self.assertEqual(self.publish(tempfile.mkdtemp())[0], (4001, 200))       # complete: wait 4 s
        got, tsv = self.publish(tempfile.mkdtemp(), with_b=False)
        self.assertEqual(got, (None, 100))                                        # only A: unavailable -> w_cap, never 1,000 ms
        self.assertIn('\tN\t', tsv)

    def test_zero_count_part_and_restart(self):
        d = tempfile.mkdtemp()
        P.write_epoch_start(d, 'H', 'FEED-A', 'e1'); P.write_part(d, 'H', 'FEED-A', {'trade': h_of([1000] * 100)}, epoch='e1')
        P.write_epoch_start(d, 'H', 'FEED-B', 'e1'); P.write_part(d, 'H', 'FEED-B', {}, epoch='e1')    # B saw nothing: complete, zero
        exp, parts = P.contributions(d, 'H')
        P.write_recv_p99(d, 'H', parts, ['trade'], 'c', lambda: 5, expected=exp)
        self.assertEqual(P.read_recv_p99(d, 'H')[1]['trade'], (1001, 100))
        got, _ = self.publish(tempfile.mkdtemp(), extra_epoch='e2')              # FEED-A restarted in H, e2 left no part (crash)
        self.assertEqual(got[0], None)
        d = tempfile.mkdtemp(); self.publish(d)                                   # clean restart: e2 wrote its part -> complete
        P.write_epoch_start(d, 'H', 'FEED-A', 'e2'); P.write_part(d, 'H', 'FEED-A', {'trade': h_of([2000] * 1)}, epoch='e2')
        exp, parts = P.contributions(d, 'H')
        P.write_recv_p99(d, 'H', parts, ['trade'], 'c', lambda: 9, expected=exp)
        self.assertEqual(P.read_recv_p99(d, 'H')[1]['trade'], (4001, 201))

    def test_clock_step_both_directions(self):          # wall statistic: +2 s step 500 -> 2,500; -2 s step 500 -> -1,500 (NEG only then)
        up = P.RecvHist(); up.add(10**15 + 500 * MS + 2 * S, 10**15)
        dn = P.RecvHist(); dn.add(10**15 + 500 * MS - 2 * S, 10**15)
        self.assertEqual((up.p99_ms(), up.c[0], up.censored()), (2501, 0, ''))
        self.assertEqual((dn.p99_ms(), dn.c[0], dn.censored()), (0, 1, 'LOW'))

    def test_identity_frozen_until_commit(self):        # kit row 4 (T48): change between admission and commit refuses publication
        d = tempfile.mkdtemp(); p, _ = P.write_part(d, 'H', 'X', {'trade': h_of([1])})
        ids = iter(['code1|set1', 'code1|set2'])
        with self.assertRaises(P.IdentityChanged):
            P.write_recv_p99(d, 'H', [p], ['trade'], 'c', lambda: 1, identity_fn=lambda: next(ids))
        self.assertIsNone(P.read_recv_p99(d, 'H'))
        self.assertFalse(os.path.exists(os.path.join(d, 'RECV_P99_H.tsv')))
        P.write_recv_p99(d, 'H', [p], ['trade'], 'c', lambda: 1, identity_fn=lambda: 'code1|set1')   # unchanged control publishes
        self.assertEqual(P.read_recv_p99(d, 'H')[1]['trade'], (2, 1))


if __name__ == '__main__':
    unittest.main()
