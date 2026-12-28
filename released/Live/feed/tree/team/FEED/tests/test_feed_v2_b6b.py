"""tests of B6b pieces: the marks file (INTERFACE_FEED_V2 #5), the fsync log per segment (#6), read_sealed (#4). Seconds."""
import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import feed_v2_marks as M, feed_v2_segment as S, feed_v2_seal as Z, feed_v2_read as RD
from test_feed_v2_seal import row, write, MS23

class Marks(unittest.TestCase):
    def test_header_line_and_day_file(self):
        d = tempfile.mkdtemp(); m = M.Marks(d, clock_ns=lambda: 1792663200 * 10**9)
        m.add('GAP', 'aggTrade', 'BTCUSDT', 51, 55, 5, 'seen'); m.add('FILLED', 'aggTrade', 'BTCUSDT', 51, 55, 5)
        lines = open(os.path.join(d, 'marks', 'marks_2026-10-22.tsv')).read().splitlines()
        self.assertEqual(lines[0], M.HEADER.strip()); self.assertEqual(lines[1].split('\t')[1:], ['GAP', 'aggTrade', 'BTCUSDT', '51', '55', '5', 'seen']); self.assertEqual(len(lines), 3)
    def test_refusals(self):
        m = M.Marks(tempfile.mkdtemp()); self.assertRaises(ValueError, m.add, 'NOPE'); self.assertRaises(ValueError, m.add, 'GAP', 'a\tb')

class FsyncLog(unittest.TestCase):
    def test_one_line_per_fsync_with_counts(self):
        root = tempfile.mkdtemp(); t = {'m': 0.0}; w = S.SegmentWriter(root, 'aggTrade', mono=lambda: t['m'], fsync=lambda fd: None, clock_ns=lambda: (MS23 + 10) * 10**6)   # its hour (rotation, 23 Oct)
        w.add(row('BTCUSDT', 1, MS23 + 5, MS23 + 6, 1)); t['m'] = 0.2; w.tick(); t['m'] = 1.3; w.tick()
        w.add(row('BTCUSDT', 2, MS23 + 7, MS23 + 8, 2)); w.close()
        log = w.files[0][:-len('.arrow')] + '.fsync.tsv'; lines = open(log).read().splitlines()
        self.assertEqual(lines[0], 'wall_ns\tbatches_through\trows_through\toldest_held_ns')
        self.assertEqual([l.split('\t')[1:] for l in lines[1:]], [['1', '1', ''], ['2', '2', '']])
        self.assertEqual([os.path.basename(p) for p in RD.live_parts(root, '2026102223', 'aggTrade')], ['aggTrade.r1.arrow'])

class ReadSealed(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(); H = MS23
        write(self.root, [row('BTCUSDT', 2, H + 50, H - 80, 2), row('BTCUSDT', 3, H + 1000, H + 1100, 3), row('ETHUSDT', 10, H + 2000, H + 2100, 4),
                          row('BTCUSDT', 7, H + 3000, H + 3600 * 1000 + 61000, 7)])
        sp = os.path.join(self.root, 'spill')
        Z.seal_hour(self.root, 'aggTrade', '2026102223', '{}', 'c', sp); Z.seal_hour(self.root, 'aggTrade', '2026102300', '{}', 'c', sp)
    def test_hour_with_its_late_rows(self):
        t = RD.read_sealed(self.root, '20261022', 'aggTrade'); self.assertEqual(t.column('a').to_pylist(), [2, 3, 10, 7])
        t = RD.read_sealed(self.root, '20261022', 'aggTrade', with_late=False); self.assertEqual(t.column('a').to_pylist(), [2, 3, 10])
    def test_coins_and_columns(self):
        t = RD.read_sealed(self.root, '20261022', 'aggTrade', coins=['ETHUSDT'], columns=['a', 'T'])
        self.assertEqual((t.column_names, t.column('a').to_pylist()), (['a', 'T'], [10]))
    def test_nothing_sealed(self):
        self.assertIsNone(RD.read_sealed(self.root, '20261020', 'aggTrade'))

if __name__ == '__main__': unittest.main()
