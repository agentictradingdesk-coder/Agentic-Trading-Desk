"""test of the hour rotation of a quiet stream (LIVE4, 23 Oct 2026; LAB1 MUST 22 Oct 17:24Z: depthSnapshot.r1.fsync.tsv of hour 21 was
still written at 22:25Z). A file whose hour ended ROTATE_GRACE_S ago is closed at the next tick when nothing is buffered; its fsync log
stops growing; the next row opens its own hour's file. Seconds; no network."""
import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
import feed_v2_segment as S, feed_v2_blocks as B
H10 = 1792663200 * 10**9                     # 2026-10-22T10:00:00Z


def row(i, ns):
    r = B.parse('aggTrade', '{"e":"aggTrade","E":1,"s":"BTCUSDT","a":%d,"p":"1.5","q":"2","f":1,"l":1,"T":1,"m":false}' % i)[0]
    r.update({'recv_wall_ns': ns, 'recv_mono_ns': i, 'conn': 'A', 'frame_seq': i, 'other_recv_mono_ns': None, 'arrival_seq': i,
              'write_wall_ns': None, 'src': 'ws', 'raw': b'x'})
    return r


class Rotation(unittest.TestCase):
    def test_quiet_file_closes_after_its_hour(self):
        root = tempfile.mkdtemp(); c = {'ns': H10 + 3599 * 10**9, 'm': 0.0}
        w = S.SegmentWriter(root, 'aggTrade', clock_ns=lambda: c['ns'], mono=lambda: c['m'], fsync=lambda fd: None)
        w.add(row(1, c['ns'])); c['m'] += 0.2; w.tick()                    # 10:59:59, written into hour 10
        log = w.files[0][:-len('.arrow')] + '.fsync.tsv'
        c['ns'] = H10 + 3610 * 10**9; c['m'] += 1.1; w.tick()              # 11:00:10: inside the grace, still open
        self.assertIsNotNone(w.f)
        c['ns'] = H10 + 3631 * 10**9; c['m'] += 1.1; w.tick()              # 11:00:31: closed
        n = len(open(log).read().splitlines())
        self.assertIn('hour=2026102211', w.path)                            # the new hour's file is open (LAB1 01:37Z MUST)
        new_log = w.path[:-len('.arrow')] + '.fsync.tsv'
        for k in range(5): c['ns'] += 10**9; c['m'] += 1.1; w.tick()       # quiet: the old log no longer grows, the new one does
        self.assertEqual(len(open(log).read().splitlines()), n)
        self.assertGreaterEqual(len(open(new_log).read().splitlines()), 1 + 5)
        w.add(row(2, c['ns'])); c['m'] += 0.2; w.tick(); w.close()
        self.assertEqual([os.path.basename(os.path.dirname(p)) for p in w.files], ['hour=2026102210', 'hour=2026102211'])
        from feed_v2_read import follow_declared, new_state                 # the follower's watermark moves past the roll
        st = new_state(); follow_declared(new_log[:-len('.fsync.tsv')] + '.arrow', st, finished=True)
        self.assertGreater(st['last_wall'], H10 + 3631 * 10**9)

    def test_buffered_rows_are_written_first(self):
        root = tempfile.mkdtemp(); c = {'ns': H10 + 3599 * 10**9, 'm': 0.0}
        w = S.SegmentWriter(root, 'aggTrade', clock_ns=lambda: c['ns'], mono=lambda: c['m'], fsync=lambda fd: None, batch_s=100.0)
        w.add(row(1, c['ns'])); c['m'] += 0.2; w.tick(); w.flush()
        w.add(row(2, c['ns'])); c['ns'] = H10 + 3700 * 10**9; c['m'] += 1.1; w.tick()   # a row still buffered: not closed yet
        self.assertIsNotNone(w.f)


if __name__ == '__main__':
    unittest.main()
