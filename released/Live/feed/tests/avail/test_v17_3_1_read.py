"""V1_7_3_1 reader twin (outside review 15:48Z): a side file with a repeated key is refused (FeedIntegrityError), even with its listed
sha16 updated to match; a clean side file reads as in V1_7_3. Fixture: test_v17_3_avail's signed-writer + signed-sealer root."""
import os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__))                           # V1.5.1 (Live/feed): moved from tree/team/FEED/tests_v17 with
sys.path.insert(0, HERE)                                                    # its fixture test_v17_3_avail.py (tests/avail); the reader twin
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', 'tree', 'team', 'FEED', 'code_v17_3_test')))   # stays in tree/
import test_v17_3_avail as TA                                              # noqa: E402
import av_l0_base as L0                                                    # noqa: E402 (V1.5: the lane's file hash, V1.4's sha16)

if TA.HAVE:
    import feed_v17_3_1_read as R31, pyarrow as pa, pyarrow.parquet as pq


@unittest.skipUnless(TA.HAVE, 'pyarrow needed')
class T(TA.T):
    def test_clean_side_file_reads(self):
        self.assertEqual(R31.check_side_keys(self.root, TA.H, 'aggTrade', self.out), 1)
        h, t = R31.read_hour(self.root, TA.H, 'aggTrade', mode='RECONSTRUCT', cutoff_ns=TA.h0 * 10**6 + 10**12, avail_dir=self.out)
        self.assertEqual(sorted(t.column('a').to_pylist()), [1, 2, 2, 3, 4])

    def test_planted_duplicate_key_refused(self):
        rel = self.rows[0][3]; p = os.path.join(self.out, rel)
        t = pq.read_table(p); t2 = pa.concat_tables([t, t.slice(0, 1)])                       # one key twice
        os.chmod(p, 0o644); os.remove(p); pq.write_table(t2, p)
        idx = os.path.join(self.out, 'day=20261026', 'AVAIL.tsv'); lines = open(idx).read().splitlines()
        c = lines[1].split('\t'); c[4] = L0.file_sha16(p); c[5] = str(t2.num_rows)               # sha16 made to match: only the key check can catch it
        open(idx, 'w').write('\n'.join([lines[0], '\t'.join(c)]) + '\n')
        with self.assertRaises(R31.FeedIntegrityError) as e:
            R31.read_hour(self.root, TA.H, 'aggTrade', mode='RECONSTRUCT', cutoff_ns=TA.h0 * 10**6 + 10**12, avail_dir=self.out)
        self.assertIn('repeats 1 key', str(e.exception))
        h, t = R31.R3.read_hour(self.root, TA.H, 'aggTrade', mode='RECONSTRUCT', cutoff_ns=TA.h0 * 10**6 + 10**12, avail_dir=self.out)
        self.assertGreater(t.num_rows, 5)                                                       # control: the v17_3 reader would have joined it


if __name__ == '__main__':
    unittest.main()
