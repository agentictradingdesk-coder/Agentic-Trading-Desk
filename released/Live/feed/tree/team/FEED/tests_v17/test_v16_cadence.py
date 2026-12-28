"""T45 / E36 model part (FEED_SCOPE_ARCH_V1_6, B04): declare lag of the signed writer's schedule (batch flush every batch_s, fsync every
fsync_s, a row declared at the first fsync after its batch is flushed) on a fake clock with arrivals spread evenly. Arithmetic, not a
performance certificate: T16/T17 measure the real lag at 3x load. Stdlib only."""
import unittest


def declare_lags_ms(batch_s, fsync_s, span_s=10.0, n=100000, fsync_cost_s=0.0):
    out = []
    for i in range(n):
        t = span_s * i / n
        flush = (int(t / batch_s) + 1) * batch_s
        sync = -(-round(flush / fsync_s, 9) // 1) * fsync_s       # first fsync at or after the flush
        out.append((sync + fsync_cost_s - t) * 1000)
    out.sort()
    return out[int(0.99 * len(out)) - 1]


class T(unittest.TestCase):
    def test_today_fails_r5a(self):                      # signed default fsync_s 0.8 (settings_prod has none): fails 250 ms
        self.assertGreater(declare_lags_ms(0.1, 0.8), 700)
        self.assertGreater(declare_lags_ms(0.1, 1.0), 900)

    def test_v16_passes_r5a(self):                       # settings_prod_v16_test.json: fsync_s 0.1
        p99 = declare_lags_ms(0.1, 0.1, fsync_cost_s=0.02)
        self.assertLess(p99, 250)
        self.assertGreater(p99, 99)



class PowerCut(unittest.TestCase):
    """V1.7 N02 closure: interruption before, during and after fsync, with queued rows."""
    MS = 10**6

    def setUp(self):
        import os, sys
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code_v17_test'))
        import feed_v16_durability as D
        self.D = D
        m = self.MS
        self.batches = {0: (0 * m, 50 * m), 1: (100 * m, 150 * m), 2: (None, None)}   # batch 0 durable at 50; 1 closed 100, fsync done 150; 2 open
        self.rows = [('r0', -60 * m, 0), ('r1', 1 * m, 1), ('r2', 99 * m, 1), ('r3', 120 * m, 2), ('r4', 140 * m, None)]   # r4 still queued

    def test_cut_during_fsync_149(self):                # Codex fixture: row at 1 ms, batch closed 100, fsync done 150, cut 149
        kept, lost = self.D.lost_at_cut(self.rows, self.batches, 149 * self.MS)
        self.assertEqual((kept, lost), (['r0'], ['r1', 'r2', 'r3', 'r4']))
        self.assertEqual(self.D.max_lost_age_ms(self.rows, self.batches, 149 * self.MS), 148)    # older than any 'open 100 ms batch'

    def test_cut_before_and_after_fsync(self):
        self.assertEqual(self.D.lost_at_cut(self.rows, self.batches, 99 * self.MS)[0], ['r0'])            # before the batch closed
        self.assertEqual(self.D.lost_at_cut(self.rows, self.batches, 150 * self.MS), (['r0', 'r1', 'r2'], ['r3', 'r4']))   # fsync done
        self.assertEqual(self.D.lost_at_cut(self.rows, self.batches, 10**12)[0][:3], ['r0', 'r1', 'r2'])  # every durable batch kept


if __name__ == '__main__':
    unittest.main()
