"""tests of feed_v2_segment + feed_v2_read (B2): batch cadence, fsync cadence, never append, hour roll, torn tail (T4, T15). Seconds."""
import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
import feed_v2_blocks as B, feed_v2_segment as S, feed_v2_read as R
H10 = 1792663200 * 10**9            # 2026-10-22T10:00:00Z in ns

class Clock(object):
    def __init__(self): self.m = 0.0; self.ns = H10
    def mono(self): return self.m
    def wall(self): return self.ns

def row(i, ns, raw=b'x'):
    r = B.parse('aggTrade', '{"e":"aggTrade","E":1,"s":"BTCUSDT","a":%d,"p":"1.5","q":"2","f":1,"l":1,"T":1,"m":false}' % i)[0]
    r.update({'recv_wall_ns': ns, 'recv_mono_ns': i, 'conn': 'A', 'frame_seq': i, 'other_recv_mono_ns': None, 'arrival_seq': i, 'write_wall_ns': None, 'src': 'ws', 'raw': raw})
    return r

class T(unittest.TestCase):
    def mk(self, **kw):
        self.d = tempfile.mkdtemp(); self.c = Clock(); self.syncs = []
        return S.SegmentWriter(self.d, 'aggTrade', clock_ns=self.c.wall, mono=self.c.mono, fsync=self.syncs.append, **kw)
    def test_batch_every_100ms(self):
        w = self.mk(); w.add(row(1, H10)); w.tick(); self.assertEqual(w.batches, 0)
        self.c.m = 0.1; w.tick(); self.assertEqual((w.batches, w.rows), (1, 1)); w.close()
        t, i = R.read_segment(w.files[0]); self.assertEqual((t.num_rows, i['torn']), (1, False))
    def test_batch_on_bytes(self):
        w = self.mk(batch_bytes=1000); w.add(row(1, H10, raw=b'y' * 2000)); w.tick(); self.assertEqual(w.batches, 1); w.close()
    def test_fsync_every_second(self):
        w = self.mk(); w.add(row(1, H10)); self.c.m = 0.2; w.tick(); n0 = len(self.syncs)
        self.c.m = 0.9; w.tick(); self.assertEqual(len(self.syncs), n0); self.c.m = 1.0; w.tick(); self.assertEqual(len(self.syncs), n0 + 1); w.close()
    def test_write_ns_stamped_and_values_exact(self):
        w = self.mk(); w.add(row(7, H10)); self.c.ns = H10 + 123; w.close()
        t, _ = R.read_segment(w.files[0]); d = t.to_pylist()[0]
        self.assertEqual((d['write_wall_ns'], d['a'], d['p_m'], d['p_e'], d['raw']), (H10 + 123, 7, 15, -1, b'x'))
    def test_never_append_restart_opens_r2(self):
        w = self.mk(); w.add(row(1, H10)); w.close()
        w2 = S.SegmentWriter(self.d, 'aggTrade', clock_ns=self.c.wall, mono=self.c.mono, fsync=self.syncs.append); w2.add(row(2, H10)); w2.close()
        self.assertEqual([os.path.basename(p) for p in R.live_parts(self.d, '2026102210', 'aggTrade')], ['aggTrade.r1.arrow', 'aggTrade.r2.arrow'])
        t, infos = R.read_live_hour(self.d, '2026102210', 'aggTrade'); self.assertEqual(t.column('a').to_pylist(), [1, 2])
    def test_hour_roll(self):
        w = self.mk(); w.add(row(1, H10 + 3599 * 10**9)); w.add(row(2, H10 + 3600 * 10**9)); w.close()
        self.assertEqual(len(w.files), 2); self.assertIn('hour=2026102211', w.files[1])
    def test_torn_tail_reads_complete_batches(self):
        w = self.mk()
        for i in range(3):
            w.add(row(i, H10)); w.flush()
        w.close(); p = w.files[0]; size = os.path.getsize(p)
        with open(p, 'r+b') as f: f.truncate(size - 30)          # a crash mid-write of the last batch / end marker
        t, i = R.read_segment(p); self.assertGreaterEqual(t.num_rows, 2); self.assertLessEqual(t.num_rows, 3)
        with open(p, 'r+b') as f: f.truncate(size // 2)
        t2, i2 = R.read_segment(p); self.assertTrue(i2['torn']); self.assertLess(t2.num_rows, 3)
    def test_empty_file_is_torn_not_fatal(self):
        d = tempfile.mkdtemp(); p = os.path.join(d, 'x.arrow'); open(p, 'wb').close()
        t, i = R.read_segment(p); self.assertIsNone(t); self.assertTrue(i['torn'])
    def test_schema_has_no_float(self):
        for s in B.BLOCKS:
            self.assertFalse(any(str(f.type) in ('float', 'double') for f in S.schema_of(s)), s)

if __name__ == '__main__': unittest.main()
