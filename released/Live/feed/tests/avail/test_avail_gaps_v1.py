"""test_avail_gaps_v1.py (Live/feed V1.5, LIVE4 31 Oct 2026): the availability lane's rules the moved test (test_v17_3_avail.py) does
not pin, each on a tiny record root written by the SIGNED writer and sealed by the SIGNED sealer (as that test does):
  G1 --auto: only the last AUTO_BACK_H (12) hours, only hours with SEALED_<H>.ok, only hours with a stream <out> does not list
  G2 the two refusals (out == root, out inside root; neither --hours nor --auto): rc 2, their line, nothing written
  G3 a (stream, hour) <out> already lists is not done again; a stream-hour that raises is FAILED and the next one still runs
  G4 the load pause: over --max-load the lane prints PAUSE and waits 60 s, then goes on
  G5 avail_hour: no signed file -> no row; a signed file whose sha16 differs from the MANIFEST raises; its temporary folder is gone
     after (also after a raise); a signed file without a twin file is listed NO_TWIN_FILE
  G6 the stores: a side file is never written over (xb); AVAIL.tsv gets its header once; done_pairs reads every day folder
  G7 the defaults: streams = every registered block; file_sha16 = the first 16 hex of the file's sha256; --auto alone is no refusal
  G8 a late row (exchange hour 14, received after 14's cutoff, sealed with 15): its side file hour=14.avail.late_by_<15>.parquet
     under day 14's folder, listed in AVAIL.tsv with kind late and hour 14
  G10 a late row across midnight (hour 23 of 26 Oct, sealed with 00 of 27 Oct): each AVAIL.tsv row goes to its own hour's day
  G9 keys_missing and keys_extra count the signed keys the twin lacks and the twin keys the signed file lacks (a twin with a key
     dropped: 1 missing, 0 extra)
  python3 -B test_avail_gaps_v1.py"""
import calendar, contextlib, hashlib, io, os, shutil, sys, tempfile, unittest
from unittest import mock
HERE = os.path.dirname(os.path.abspath(__file__))
FEED = os.path.abspath(os.path.join(HERE, '..', '..', 'tree', 'team', 'FEED'))
sys.path.insert(0, os.path.abspath(os.path.join(FEED, 'code')))
sys.path.insert(0, os.path.abspath(os.path.join(FEED, 'release_v17_3_2')))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', 'code')))
SCRATCH = os.environ.get('FEED_TEST_SCRATCH', '')
import feed_v2_segment as S, feed_v2_seal as SL, feed_v2_blocks as B                              # noqa: E402 (signed)
import av_l0_base as L0, av_l1_settings as L1, av_l2_inputs as L2, av_l3_rules as L3, av_l4_store as L4, av_l5_process as L5   # noqa: E402
import feed_v17_3_avail as AV                                                                     # noqa: E402 (the entry: main)

H = '2026102614'; h0 = calendar.timegm((2026, 10, 26, 14, 0, 0)) * 1000


def agg(a, T_ms, recv_ms):
    r = B.BLOCKS['aggTrade'].parse({'e': 'aggTrade', 'E': T_ms, 's': 'BTCUSDT', 'a': a, 'p': '1.5', 'q': '2', 'f': a, 'l': a, 'T': T_ms, 'm': False})[0]
    r.update({'recv_wall_ns': recv_ms * 10**6, 'recv_mono_ns': recv_ms * 10**6, 'conn': 'AGG1A', 'frame_seq': a, 'other_recv_mono_ns': None,
              'arrival_seq': a, 'write_wall_ns': None, 'src': 'ws', 'raw': b'{}', 'req_sent_ns': None, 'used_weight': None})
    return r


def make_root(d, hours=(H,), ok=True):
    """aggTrade ids 1..3 in each hour, declared 2 s into the hour, sealed by the signed sealer; SEALED_<H>.ok when ok"""
    root = os.path.join(d, 'feed'); clk = {'ns': 0}
    for hh in hours:
        t0 = calendar.timegm((int(hh[:4]), int(hh[4:6]), int(hh[6:8]), int(hh[8:]), 0, 0)) * 1000
        clk['ns'] = (t0 + 2000) * 10**6
        w = S.SegmentWriter(root, 'aggTrade', clock_ns=lambda: clk['ns'], fsync_s=0.0)
        for a in (1, 2, 3): w.add(agg(a, t0 + 100 * a, t0 + 1000 + a))
        w.flush(); w.close()
        spill = os.path.join(d, 'spill'); os.makedirs(spill, exist_ok=True)
        SL.seal_hour(root, 'aggTrade', hh, '{}', 'test', spill)
        if ok:
            open(os.path.join(root, 'sealed', 'day=%s' % hh[:8], 'SEALED_%s.ok' % hh), 'w').write('x\ttest\tall\n')
    return root


def run_main(argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = AV.main(argv)
    return rc, buf.getvalue().splitlines()


class G(unittest.TestCase):
    def setUp(self):
        base = SCRATCH if os.path.isdir(SCRATCH) else None
        self.d = tempfile.mkdtemp(prefix='avg_', dir=base); self.out = os.path.join(self.d, 'staging')

    def tearDown(self): shutil.rmtree(self.d)

    def test_G1_auto_window_ok_marker_and_done(self):
        now = calendar.timegm((2026, 10, 26, 20, 30, 0))                     # hours 08..19 are the last 12
        hs = ['2026102607', '2026102608', '2026102614', '2026102619', '2026102620']
        root = make_root(self.d, hours=hs)
        os.remove(os.path.join(root, 'sealed', 'day=20261026', 'SEALED_2026102614.ok'))     # sealed files, but no .ok: not taken
        self.assertEqual(L3.auto_hours(root, self.out, now_s=now, streams=['aggTrade']), ['2026102608', '2026102619'])
        L4.append_index(self.out, '20261026', [['aggTrade', '2026102608'] + ['-'] * 12])
        self.assertEqual(L3.auto_hours(root, self.out, now_s=now, streams=['aggTrade']), ['2026102619'])           # 08 is listed
        self.assertEqual(L3.auto_hours(root, self.out, now_s=now, streams=['aggTrade', 'trade']), ['2026102608', '2026102619'])   # trade is not
        self.assertEqual(L3.auto_hours(root, self.out, now_s=now), ['2026102608', '2026102619'])                    # streams None: every block

    def test_G2_refusals_write_nothing(self):
        root = make_root(self.d)
        for out in (root, os.path.join(root, 'sub')):
            rc, lines = run_main(['--root', root, '--out', out, '--hours', H])
            self.assertEqual((rc, lines), (2, ['REFUSED: --out must be outside the record root']))
        rc, lines = run_main(['--root', root, '--out', self.out])
        self.assertEqual((rc, lines), (2, ['REFUSED: --hours or --auto']))
        self.assertFalse(os.path.exists(self.out)); self.assertFalse(os.path.exists(os.path.join(root, 'sub')))

    def test_G3_done_skipped_and_failed_goes_on(self):
        root = make_root(self.d, hours=(H, '2026102615'))
        rc, lines = run_main(['--root', root, '--out', self.out, '--hours', H, '--streams', 'aggTrade', '--max-load', '1000'])
        self.assertEqual(rc, 0); self.assertTrue(lines[0].startswith('AVAIL aggTrade %s rows 3' % H), lines)
        rc, lines = run_main(['--root', root, '--out', self.out, '--hours', H, '--streams', 'aggTrade', '--max-load', '1000'])
        self.assertEqual((rc, lines), (0, []))                                                           # listed: not done again
        real = AV.avail_hour
        def boom(root_, out_, st, hh, *a, **k):
            if hh == '2026102615': raise ValueError('planted')
            return real(root_, out_, st, hh, *a, **k)
        with mock.patch.object(AV, 'avail_hour', boom):
            rc, lines = run_main(['--root', root, '--out', self.out, '--hours', '2026102615,' + H + ',2026102616', '--streams', 'aggTrade', '--max-load', '1000'])
        self.assertEqual(rc, 0); self.assertEqual(lines, ["FAILED aggTrade 2026102615 ValueError('planted')"])     # 14 listed, 16 has no seal
        self.assertEqual(L2.done_pairs(self.out), {('aggTrade', H)})

    def test_G4_load_pause(self):
        root = make_root(self.d)
        loads = iter([50.0, 50.0, 1.0])
        with mock.patch.object(AV.os, 'getloadavg', lambda: (next(loads), 0.0, 0.0)), mock.patch.object(AV.time, 'sleep') as sl:
            rc, lines = run_main(['--root', root, '--out', self.out, '--hours', H, '--streams', 'aggTrade', '--max-load', '40'])
        self.assertEqual(rc, 0); self.assertEqual(lines[0], 'PAUSE load 50.0 > 40'); sl.assert_called_once_with(60)
        self.assertTrue(lines[1].startswith('AVAIL aggTrade'), lines)

    def test_G5_avail_hour_edges(self):
        root = make_root(self.d)
        self.assertEqual(L5.avail_hour(root, self.out, 'trade', H, 'test', log=lambda m: None), [])                  # no signed trade file
        sp = os.path.join(root, 'sealed', 'day=20261026', 'aggTrade', 'hour=14.parquet'); os.chmod(sp, 0o644)
        good = open(sp, 'rb').read()
        with open(sp, 'ab') as f: f.write(b'x')
        with self.assertRaises(RuntimeError) as e:
            L5.avail_hour(root, self.out, 'aggTrade', H, 'test', log=lambda m: None)
        self.assertIn('signed file sha16 differs from MANIFEST: day=20261026/aggTrade/hour=14.parquet', str(e.exception))
        self.assertEqual([n for n in os.listdir(self.out) if n.startswith('_tmp_')], [])                                # gone after a raise
        open(sp, 'wb').write(good)
        real = L0.S16.seal_hour_v16
        def no_twin(root_, tmp, *a, **k):
            res = real(root_, tmp, *a, **k)
            os.remove(os.path.join(tmp, 'sealed', 'day=20261026', 'aggTrade', 'hour=14.parquet')); return res
        with mock.patch.object(L5.S16, 'seal_hour_v16', no_twin):
            rows = L5.avail_hour(root, self.out, 'aggTrade', H, 'test', log=lambda m: None)
        self.assertEqual(len(rows), 1); self.assertTrue(rows[0][-1].endswith(' NO_TWIN_FILE'), rows)
        self.assertEqual(rows[0][3:10], ['-', '-', '0', '3', '0', '-', '-'])
        self.assertEqual([n for n in os.listdir(self.out) if n.startswith('_tmp_')], [])

    def test_G6_stores(self):
        root = make_root(self.d)
        rows = L5.avail_hour(root, self.out, 'aggTrade', H, 'test', log=lambda m: None)
        dst = os.path.join(self.out, rows[0][3]); self.assertTrue(dst.endswith('day=20261026/aggTrade/hour=14.avail.parquet'))
        twin_src = dst                                                                                  # any parquet with the key + clock columns
        with self.assertRaises(FileExistsError):
            L4.write_avail(twin_src, dst, ['symbol', 'a'])
        L4.append_index(self.out, '20261026', rows); L4.append_index(self.out, '20261026', rows)
        lines = open(os.path.join(self.out, 'day=20261026', 'AVAIL.tsv')).read().splitlines()
        self.assertEqual(lines[0] + '\n', L0.HEAD); self.assertEqual(len(lines), 3); self.assertEqual(lines.count(lines[0]), 1)
        L4.append_index(self.out, '20261027', [['trade', '2026102700'] + ['-'] * 12])
        self.assertEqual(L2.done_pairs(self.out), {('aggTrade', H), ('trade', '2026102700')})

    def test_G7_defaults(self):
        a = L1.parse(['--root', '/r', '--out', '/o', '--auto'])
        self.assertEqual(L1.streams_of(a), list(B.BLOCKS)); self.assertEqual((a.max_load, a.code_sha16), (40.0, 'v17_3-test'))
        self.assertEqual(L1.streams_of(L1.parse(['--root', '/r', '--out', '/o', '--auto', '--streams', 'trade,aggTrade'])), ['trade', 'aggTrade'])
        p = os.path.join(self.d, 'f.bin'); open(p, 'wb').write(b'abc' * 1000)
        self.assertEqual(L0.file_sha16(p), hashlib.sha256(b'abc' * 1000).hexdigest()[:16])
        self.assertIsNone(L1.refusal(L1.parse(['--root', '/r', '--out', '/rx', '--hours', H])))            # '/rx' is not inside '/r'
        self.assertIsNone(L1.refusal(L1.parse(['--root', '/r', '--out', '/o', '--auto'])))

    def test_G8_late_rows_side_file(self):
        root = make_root(self.d, hours=(H,))
        h15 = calendar.timegm((2026, 10, 26, 15, 0, 0)) * 1000; clk = {'ns': (h15 + 300000) * 10**6}         # declared 15:05:00
        w = S.SegmentWriter(root, 'aggTrade', clock_ns=lambda: clk['ns'], fsync_s=0.0)
        w.add(agg(7, h0 + 1800000, h15 + 299000)); w.add(agg(8, h15 + 100, h15 + 299500))   # id 7: exchange 14:30, received 15:04:59
        w.flush(); w.close()
        SL.seal_hour(root, 'aggTrade', '2026102615', '{}', 'test', os.path.join(self.d, 'spill'))
        rows = L5.avail_hour(root, self.out, 'aggTrade', '2026102615', 'test', log=lambda m: None)
        kinds = sorted((r[1], r[2], r[3], r[6], r[7], r[8], r[9]) for r in rows)
        self.assertEqual(kinds, [('2026102614', 'late', 'day=20261026/aggTrade/hour=14.avail.late_by_2026102615.parquet', '1', '1', '0', '0'),
                                 ('2026102615', 'main', 'day=20261026/aggTrade/hour=15.avail.parquet', '1', '1', '0', '0')])

    def test_G10_late_row_across_midnight_goes_to_its_day(self):
        root = make_root(self.d, hours=('2026102623',))
        m0 = calendar.timegm((2026, 10, 27, 0, 0, 0)) * 1000; clk = {'ns': (m0 + 300000) * 10**6}
        w = S.SegmentWriter(root, 'aggTrade', clock_ns=lambda: clk['ns'], fsync_s=0.0)
        w.add(agg(9, m0 - 1800000, m0 + 299000)); w.add(agg(10, m0 + 100, m0 + 299500))        # id 9: exchange 23:30, received 00:04:59
        w.flush(); w.close()
        SL.seal_hour(root, 'aggTrade', '2026102700', '{}', 'test', os.path.join(self.d, 'spill'))
        rc, lines = run_main(['--root', root, '--out', self.out, '--hours', '2026102700', '--streams', 'aggTrade', '--max-load', '1000'])
        self.assertEqual(rc, 0, lines)
        got = {D: [l.split('\t')[:3] for l in open(os.path.join(self.out, 'day=%s' % D, 'AVAIL.tsv')).read().splitlines()[1:]] for D in ('20261026', '20261027')}
        self.assertEqual(got, {'20261026': [['aggTrade', '2026102623', 'late']], '20261027': [['aggTrade', '2026102700', 'main']]})

    def test_G9_missing_and_extra_keys(self):
        import pyarrow.parquet as pq
        root = make_root(self.d)
        real = L0.S16.seal_hour_v16
        def drop_one(root_, tmp, *a, **k):
            res = real(root_, tmp, *a, **k)
            p = os.path.join(tmp, 'sealed', 'day=20261026', 'aggTrade', 'hour=14.parquet'); t = pq.read_table(p)
            pq.write_table(t.slice(1), p); return res
        with mock.patch.object(L5.S16, 'seal_hour_v16', drop_one):
            rows = L5.avail_hour(root, self.out, 'aggTrade', H, 'test', log=lambda m: None)
        self.assertEqual(rows[0][5:10], ['2', '3', '2', '1', '0'])                  # 2 side rows; 3 signed keys, 2 in the twin, 1 missing, 0 extra


if __name__ == '__main__':
    unittest.main()
