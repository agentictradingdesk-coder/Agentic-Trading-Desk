"""V1_7_3 availability side files + reader twin (BUILD 15:38Z: signed-sealed hours have no first_declared_ns / feed_known_ns).
A tiny record root is written with the SIGNED segment writer and sealed by the SIGNED sealer; feed_v17_3_avail adds the side file; the
reader twin joins it. Temp folders go under WDBLACK judge_scratch when it exists (not the internal disk), else the system temp."""
import calendar, os, shutil, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
FEED = os.path.abspath(os.path.join(HERE, '..', '..', 'tree', 'team', 'FEED'))               # V1.5 (Live/feed): moved from tree/team/FEED/tests_v17
sys.path.insert(0, os.path.abspath(os.path.join(FEED, 'code')))
sys.path.insert(0, os.path.abspath(os.path.join(FEED, 'code_v17_3_test')))
sys.path.insert(0, os.path.abspath(os.path.join(FEED, 'release_v17_3_2')))     # the released seal twin the lane uses
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', 'code')))    # the lane's entry and its code by layer (V1.5)
SCRATCH = os.environ.get('FEED_TEST_SCRATCH', '')

try:
    import feed_v2_segment as S, feed_v2_seal as SL, feed_v2_blocks as B, feed_v17_3_avail as AV, feed_v17_3_read as RR
    import pyarrow.parquet as pq
    HAVE = True
except ImportError as e:                                                    # stdlib-only machines: pyarrow missing
    HAVE = False; WHY = repr(e)

H = '2026102614'; h0 = calendar.timegm((2026, 10, 26, 14, 0, 0)) * 1000


def agg(a, T_ms, recv_ms, src='ws', conn='AGG1A'):
    r = B.BLOCKS['aggTrade'].parse({'e': 'aggTrade', 'E': T_ms, 's': 'BTCUSDT', 'a': a, 'p': '1.5', 'q': '2', 'f': a, 'l': a, 'T': T_ms, 'm': False})[0]
    r.update({'recv_wall_ns': recv_ms * 10**6, 'recv_mono_ns': recv_ms * 10**6, 'conn': conn, 'frame_seq': a, 'other_recv_mono_ns': None,
              'arrival_seq': a, 'write_wall_ns': None, 'src': src, 'raw': b'{}', 'req_sent_ns': None, 'used_weight': None})
    if src != 'ws': r['E'] = None
    return r


@unittest.skipUnless(HAVE, 'pyarrow needed')
class T(unittest.TestCase):
    def setUp(self):
        base = SCRATCH if os.path.isdir(SCRATCH) else None
        self.d = tempfile.mkdtemp(prefix='av173_', dir=base); self.root = os.path.join(self.d, 'feed'); self.out = os.path.join(self.d, 'staging')
        clk = {'ns': 0}
        # part r1: ids 1, 2, 3 declared at h0+2 s; part r2 (a restart): id 2 again (a rotation twin) and id 4, declared at h0+9 s
        for decl_ms, rows in ((h0 + 2000, [agg(1, h0 + 500, h0 + 1000), agg(2, h0 + 600, h0 + 1100), agg(3, h0 + 700, h0 + 1200)]),
                              (h0 + 9000, [agg(2, h0 + 600, h0 + 8000, conn='AGG1B'), agg(4, h0 + 800, h0 + 8100, src='rest_fill', conn='REST')])):
            clk['ns'] = decl_ms * 10**6
            w = S.SegmentWriter(self.root, 'aggTrade', clock_ns=lambda: clk['ns'], fsync_s=0.0)
            for r in rows: w.add(r)
            w.flush(); w.close()
        spill = os.path.join(self.d, 'spill'); os.makedirs(spill)
        SL.seal_hour(self.root, 'aggTrade', H, '{}', 'test', spill)                       # the SIGNED sealer: no clock columns
        open(os.path.join(self.root, 'sealed', 'day=20261026', 'SEALED_%s.ok' % H), 'w').write('2026-10-26T15:02:00Z\ttest\tall 1 streams\n')
        self.rows = AV.avail_hour(self.root, self.out, 'aggTrade', H, 'test', log=lambda m: None)
        AV.append_index(self.out, '20261026', self.rows)

    def tearDown(self): shutil.rmtree(self.d)

    def test_side_file_exact_keys_and_first_declaration(self):
        r = self.rows[0]
        self.assertEqual((r[2], r[6], r[7], r[8], r[9]), ('main', '4', '4', '0', '0'))        # 4 signed keys, 4 side keys, none missing/extra
        a = pq.read_table(os.path.join(self.out, r[3])).to_pydict()
        got = dict(zip(a['a'], a['feed_known_ns']))
        decl1 = int(open(os.path.join(self.root, 'live', 'hour=%s' % H, 'aggTrade.r1.fsync.tsv')).read().splitlines()[1].split('\t')[0])
        decl2 = int(open(os.path.join(self.root, 'live', 'hour=%s' % H, 'aggTrade.r2.fsync.tsv')).read().splitlines()[1].split('\t')[0])
        self.assertEqual(got, {1: decl1, 2: decl1, 3: decl1, 4: decl2})                        # id 2: its FIRST declaration (r1), not r2's
        self.assertEqual(set(a['role_first_declared']), {'A'})
        self.assertEqual(pq.read_schema(os.path.join(self.root, 'sealed', 'day=20261026', 'aggTrade', 'hour=14.parquet')).names.count('feed_known_ns'), 0)

    def test_reader_twin_reconstruct_with_cutoff(self):
        decl1 = int(open(os.path.join(self.root, 'live', 'hour=%s' % H, 'aggTrade.r1.fsync.tsv')).read().splitlines()[1].split('\t')[0])
        self.assertEqual(repr(RR.V.read_hour(self.root, H, 'aggTrade', mode='RECONSTRUCT', cutoff_ns=decl1)), 'Typed(NO_AVAILABILITY_CLOCK, hour=14.parquet)')
        h, t = RR.read_hour(self.root, H, 'aggTrade', mode='RECONSTRUCT', cutoff_ns=decl1, avail_dir=self.out)
        self.assertEqual(sorted(t.column('a').to_pylist()), [1, 2, 2, 3])                       # id 4 (declared later) not yet known; the SIGNED
        k = dict(zip(t.column('a').to_pylist(), t.column('feed_known_ns').to_pylist()))      # sealed file keeps both copies of id 2, and both
        self.assertEqual(k[2], decl1)                                                         # carry the key's FIRST declaration
        h, t = RR.read_hour(self.root, H, 'aggTrade', mode='RECONSTRUCT', cutoff_ns=decl1 + 10**10, avail_dir=self.out)
        self.assertEqual(sorted(t.column('a').to_pylist()), [1, 2, 2, 3, 4]); self.assertEqual(h['avail_files'], ['hour=14.avail.parquet'])
        h, t = RR.read_hour(self.root, H, 'aggTrade', columns=['a', 'feed_known_ns'], mode='MODELLED', avail_dir=self.out)
        self.assertEqual(t.column_names, ['a', 'feed_known_ns']); self.assertEqual(h['max_feed_known_ns'], max(t.column('feed_known_ns').to_pylist()))

    def test_tampered_side_file_is_integrity_error(self):
        p = os.path.join(self.out, self.rows[0][3]); os.chmod(p, 0o644)
        with open(p, 'ab') as f: f.write(b'x')
        with self.assertRaises(RR.FeedIntegrityError):
            RR.read_hour(self.root, H, 'aggTrade', mode='RECONSTRUCT', cutoff_ns=h0 * 10**6 + 10**12, avail_dir=self.out)

    def test_unlisted_side_file_is_no_clock(self):
        os.remove(os.path.join(self.out, 'day=20261026', 'AVAIL.tsv'))
        got = RR.read_hour(self.root, H, 'aggTrade', mode='RECONSTRUCT', cutoff_ns=h0 * 10**6 + 10**12, avail_dir=self.out)
        self.assertEqual(got.code, 'NO_AVAILABILITY_CLOCK')

    def test_missing_column_typed_not_integrity_error(self):
        got = RR.read_hour(self.root, H, 'aggTrade', columns=['a', 'no_such_column'], mode='MODELLED', avail_dir=self.out)
        self.assertEqual((got.code, got.detail), ('MISSING_COLUMN', 'hour=14.parquet: no_such_column'))
        with self.assertRaises(RR.FeedIntegrityError):                                          # control: the released reader
            RR.V.read_hour(self.root, H, 'aggTrade', columns=['a', 'no_such_column'], mode='MODELLED')

    def test_side_file_keys_differ_is_integrity_error(self):
        p = os.path.join(self.out, 'day=20261026', 'AVAIL.tsv'); lines = open(p).read().splitlines()
        c = lines[1].split('\t'); c[8] = '1'; open(p, 'w').write('\n'.join([lines[0], '\t'.join(c)]) + '\n')
        with self.assertRaises(RR.FeedIntegrityError):
            RR.read_hour(self.root, H, 'aggTrade', mode='RECONSTRUCT', cutoff_ns=h0 * 10**6 + 10**12, avail_dir=self.out)

    def test_out_inside_root_refused_and_no_live_parts_listed(self):
        self.assertEqual(AV.main(['--root', self.root, '--out', os.path.join(self.root, 'x'), '--hours', H]), 2)
        shutil.rmtree(os.path.join(self.root, 'live'))
        rows = AV.avail_hour(self.root, os.path.join(self.d, 'staging2'), 'aggTrade', H, 'test', log=lambda m: None)
        self.assertTrue(rows and rows[0][-1].endswith('NO_LIVE_PARTS'))


if __name__ == '__main__':
    unittest.main()
