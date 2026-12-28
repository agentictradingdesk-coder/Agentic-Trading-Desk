"""tests of feed_v2_read FOLLOW part (LIVE4, 22 Oct 2026; LAB1 14:18:24Z; BUILD1's follower cases F1 ONCE, F2 TORN, F3 WATERMARK taken as unit
tests on real segments of SegmentWriter with a fake clock): follow_declared reads each declared row exactly once, never an undeclared batch
or a half log line, resumes from a saved state, measures a torn tail (the clean end marker counts nothing), counts a rows mismatch, and the
watermark moves on an fsync with no new row; read_marks filters kinds and since_ns and skips a torn line; marks utc_ns strictly increase.
Seconds; no network."""
import os, sys, json, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
import feed_v2_blocks as B, feed_v2_segment as S, feed_v2_read as R, feed_v2_marks as M
H10 = 1792663200 * 10**9            # 2026-10-22T10:00:00Z in ns


class Clock(object):
    def __init__(self): self.m = 0.0; self.ns = H10
    def mono(self): return self.m
    def wall(self): return self.ns
    def step(self, s): self.m = round(self.m + s, 6); self.ns += int(round(s * 1e9))


def row(i, ns):
    r = B.parse('aggTrade', '{"e":"aggTrade","E":1,"s":"BTCUSDT","a":%d,"p":"1.5","q":"2","f":1,"l":1,"T":1,"m":false}' % i)[0]
    r.update({'recv_wall_ns': ns, 'recv_mono_ns': i, 'conn': 'A', 'frame_seq': i, 'other_recv_mono_ns': None, 'arrival_seq': i,
              'write_wall_ns': None, 'src': 'ws', 'raw': b'x'})
    return r


def ids(pairs): return [a for _, b in pairs for a in b.column('a').to_pylist()]


class Follow(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix='fol_'); self.c = Clock()
        self.w = S.SegmentWriter(self.d, 'aggTrade', clock_ns=self.c.wall, mono=self.c.mono, fsync=lambda fd: None)
        self.i = 0

    def feed(self, n, secs=1.0):
        """n rows over secs, ticking every 0.1 s (a batch per 0.1 s, an fsync per 1 s)"""
        for k in range(int(round(secs * 10))):
            for _ in range(n // int(round(secs * 10)) + (1 if k < n % int(round(secs * 10)) else 0)):
                self.i += 1; self.w.add(row(self.i, self.c.ns))
            self.c.step(0.1); self.w.tick()

    def test_once_incremental_in_order(self):
        st = R.new_state(); got = []
        for _ in range(7):
            self.feed(23, 1.0); got += R.follow_declared(self.w.files[0], st)
        self.w.close(); got += R.follow_declared(self.w.files[0], st, finished=True)
        self.assertEqual(ids(got), list(range(1, self.i + 1)))
        self.assertEqual((st['rows'], st['mismatch'], st['tail_bytes'], st['done']), (self.i, 0, 0, True))
        self.assertEqual(R.follow_declared(self.w.files[0], st, finished=True), [])

    def test_undeclared_batch_not_read_then_visible_at_its_fsync(self):
        self.feed(5, 1.0); st = R.new_state(); first = R.follow_declared(self.w.files[0], st); n = len(ids(first))
        self.i += 1; self.w.add(row(self.i, self.c.ns)); self.w.flush()                      # written, not fsynced
        self.assertEqual(R.follow_declared(self.w.files[0], st), [])
        self.c.step(1.0); self.w.tick()                                                        # the fsync declares it
        got = R.follow_declared(self.w.files[0], st)
        self.assertEqual((ids(got), got[0][0]), ([self.i], self.c.ns)); self.assertEqual(n, 5)

    def test_half_log_line_waits(self):
        self.feed(5, 1.0); self.i += 1; self.w.add(row(self.i, self.c.ns)); self.w.flush()
        self.w.flog.write('%d\t%d' % (self.c.ns, self.w.file_batches)); self.w.flog.flush()   # the writer is mid-line
        st = R.new_state(); a = ids(R.follow_declared(self.w.files[0], st))
        self.w.flog.write('\t%d\n' % self.w.file_rows); self.w.flog.flush()
        b = ids(R.follow_declared(self.w.files[0], st))
        self.assertEqual((a, b, st['mismatch']), ([1, 2, 3, 4, 5], [6], 0))

    def test_resume_from_saved_state_after_restart(self):
        self.feed(12, 1.0); st = R.new_state(); got = R.follow_declared(self.w.files[0], st)
        saved = json.loads(json.dumps(dict(st, schema=None)))                                  # what a restarted reader has
        self.feed(9, 1.0); got += R.follow_declared(self.w.files[0], saved)
        self.assertEqual(ids(got), list(range(1, self.i + 1)))

    def test_torn_tail_measured_never_read(self):
        self.feed(10, 1.0); p = self.w.files[0]; size0 = os.path.getsize(p)
        self.w.f.write(b'\xff\xff\xff\xff\x40\x00\x00\x00' + b'z' * 20); self.w.f.flush()      # a crash mid-batch
        st = R.new_state(); got = R.follow_declared(p, st, finished=True)
        self.assertEqual((ids(got), st['tail_bytes']), (list(range(1, 11)), os.path.getsize(p) - size0))
        self.assertEqual((R.follow_declared(p, st, finished=True), st['tail_bytes']), ([], os.path.getsize(p) - size0))   # counted once

    def test_rows_mismatch_counted(self):
        self.feed(4, 1.0); self.w.flog.write('%d\t%d\t%d\n' % (self.c.ns, self.w.file_batches, self.w.file_rows + 3)); self.w.flog.flush()
        st = R.new_state(); R.follow_declared(self.w.files[0], st); self.assertEqual(st['mismatch'], 1)

    def test_watermark_moves_without_rows(self):
        self.feed(3, 1.0); st = R.new_state(); R.follow_declared(self.w.files[0], st); w0 = st['last_wall']
        self.c.step(1.0); self.w.tick(); self.assertEqual(R.follow_declared(self.w.files[0], st), [])
        self.assertEqual(st['last_wall'], w0 + 10**9)

    def test_restart_parts_each_once(self):
        self.feed(6, 1.0); self.w.close()
        w2 = S.SegmentWriter(self.d, 'aggTrade', clock_ns=self.c.wall, mono=self.c.mono, fsync=lambda fd: None); self.w = w2; self.feed(4, 1.0); w2.close()
        parts = R.live_parts(self.d, '2026102210', 'aggTrade'); got = []
        for k, p in enumerate(parts):
            st = R.new_state(); got += R.follow_declared(p, st, finished=k < len(parts) - 1) + R.follow_declared(p, st, finished=True)
        self.assertEqual(ids(got), list(range(1, 11)))


class Marks(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix='mk_'); self.t = [H10]
        self.m = M.Marks(self.d, clock_ns=lambda: self.t[0])

    def test_strictly_increasing_on_a_tied_clock(self):
        a = self.m.add('GAP', 'trade', 'BTCUSDT', 5, 9); b = self.m.add('FILLED', 'trade', 'BTCUSDT', 5, 9); self.t[0] -= 7
        c = self.m.add('SHED', 'depth'); self.assertEqual((b - a, c - b), (1, 1))

    def test_read_kinds_since_and_torn_line(self):
        a = self.m.add('GAP', 'trade', 'BTCUSDT', 5, 9); self.t[0] += 10; self.m.add('SHED', 'depth', count=3); self.t[0] += 10
        c = self.m.add('GAP', 'trade', 'ETHUSDT', 1, 2)
        with open(self.m.path(c), 'a') as f: f.write('%d\tGAP\tbroken\n%d\tGAP\ttrade' % (c + 1, c + 2))   # a bad whole line; the writer mid-line
        allm = R.read_marks(self.d, '2026-10-22'); self.assertEqual([r['kind'] for r in allm], ['GAP', 'SHED', 'GAP'])
        self.assertEqual(allm[0], {'utc_ns': a, 'kind': 'GAP', 'stream': 'trade', 'symbol': 'BTCUSDT', 'from_id': '5', 'to_id': '9',
                                   'count': '', 'detail': ''})
        self.assertEqual([r['symbol'] for r in R.read_marks(self.d, '20261022', kinds=['GAP'], since_ns=a)], ['ETHUSDT'])
        self.assertEqual(R.MARKS_BAD[self.m.path(c)], 1); self.assertEqual(R.read_marks(self.d, '20261023'), [])


if __name__ == '__main__':
    unittest.main()
