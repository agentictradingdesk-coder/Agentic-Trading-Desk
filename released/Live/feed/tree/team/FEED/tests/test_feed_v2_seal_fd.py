"""test of the seal's open-file limit (LIVE4, 22 Oct 2026; shadow hour 16: EMFILE at a soft limit of 256 with hundreds of forceOrder
symbols). A child process with a soft limit of 64 seals an hour of 300 symbols: it must succeed and read back every row. Seconds."""
import os, sys, json, tempfile, subprocess, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); CODE = os.path.join(HERE, '..', 'code')
CHILD = r"""
import os, sys, resource
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2])
import feed_v2_seal as Z, feed_v2_segment as S, test_feed_v2_seal as TS
import pyarrow.parquet as pq
root = sys.argv[3]; H = TS.MS23
w = S.SegmentWriter(root, 'aggTrade', fsync=lambda fd: None)
for i in range(300): w.add(TS.row('C%03dUSDT' % i, i + 1, H + 1000 + i, H + 1100 + i, i + 1))
w.close()
resource.setrlimit(resource.RLIMIT_NOFILE, (64, resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
o = Z.seal_hour(root, 'aggTrade', '2026102223', '{"s":1}', 'c0de', os.path.join(root, 'spill'))
print('ROWS', pq.read_table(o['main']).num_rows)
"""


class OpenFiles(unittest.TestCase):
    def test_300_symbols_under_a_soft_limit_of_64(self):
        root = tempfile.mkdtemp(prefix='sealfd_')
        r = subprocess.run([sys.executable, '-B', '-c', CHILD, CODE, HERE, root], capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        self.assertIn('ROWS 300', r.stdout)

    def test_raise_never_lowers(self):
        import resource
        sys.path.insert(0, CODE); import feed_v2_seal as Z
        before = resource.getrlimit(resource.RLIMIT_NOFILE)[0]
        self.assertGreaterEqual(Z.raise_nofile(), before)


if __name__ == '__main__':
    unittest.main()
