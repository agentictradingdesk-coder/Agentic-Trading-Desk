"""tests of feed_v2_seal (B3): T7 sealed = segment rows of the hour, T22 same sha16 twice, T25 the seam row, late rows, never overwrite,
id holes, sort order. Planted segments in temp dirs; seconds."""
import os, sys, shutil, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
import feed_v2_blocks as B, feed_v2_segment as S, feed_v2_seal as Z
import pyarrow.parquet as pq
MS23 = 1792713600000 - 3600 * 1000            # 2026-10-22T23:00:00Z in ms (1792713600 = 2026-10-23T00:00:00Z)

def row(sym, a, T_ms, recv_ms, seq):
    r = B.parse('aggTrade', '{"e":"aggTrade","E":%d,"s":"%s","a":%d,"p":"1.5","q":"2","f":1,"l":1,"T":%d,"m":false}' % (T_ms, sym, a, T_ms))[0]
    r.update({'recv_wall_ns': recv_ms * 10**6, 'recv_mono_ns': seq, 'conn': 'A', 'frame_seq': seq, 'other_recv_mono_ns': None, 'arrival_seq': seq, 'write_wall_ns': None, 'src': 'ws', 'raw': b''})
    return r

def write(root, rows):
    w = S.SegmentWriter(root, 'aggTrade', fsync=lambda fd: None)
    for r in rows: w.add(r)
    w.close()

class T(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(); H = MS23
        self.rows = [
            row('BTCUSDT', 1, H - 200, H - 100, 1),                 # exch 22:59:59.8: hour 22, not in 23's main
            row('BTCUSDT', 2, H + 50, H - 80, 2),                   # NEGATIVE lag: exch 23:00:00.05, received 22:59:59.92 (segment 22)
            row('BTCUSDT', 3, H + 1000, H + 1100, 3),
            row('ETHUSDT', 10, H + 2000, H + 2100, 4),
            row('BTCUSDT', 5, H + 3600 * 1000 - 100, H + 3600 * 1000 + 300, 5),   # T25 seam: exch 23:59:59.9, received 00:00:00.3 next day
            row('BTCUSDT', 6, H + 3600 * 1000 + 10, H + 3600 * 1000 + 20, 6),     # exch hour 00 of the next day
            row('BTCUSDT', 7, H + 3000, H + 3600 * 1000 + 61000, 7),              # exch hour 23, received after 23's cutoff: LATE
        ]
        write(self.root, self.rows)
    def test_main_rows_and_seam(self):
        o = Z.seal_hour(self.root, 'aggTrade', '2026102223', '{"s":1}', 'c0de', os.path.join(self.root, 'spill'))
        t = pq.read_table(o['main']); self.assertEqual(t.column('a').to_pylist(), [2, 3, 5, 10])   # sorted by symbol then time
        self.assertIn('day=20261022', o['main'])
    def test_late_rows_go_to_the_late_file_of_their_hour(self):
        Z.seal_hour(self.root, 'aggTrade', '2026102223', '{"s":1}', 'c0de', os.path.join(self.root, 'spill'))
        o = Z.seal_hour(self.root, 'aggTrade', '2026102300', '{"s":1}', 'c0de', os.path.join(self.root, 'spill'))
        self.assertEqual(o['late'], {'2026102223': 1}); self.assertEqual(pq.read_table(o['main']).column('a').to_pylist(), [6])
        lp = os.path.join(self.root, 'sealed', 'day=20261022', 'aggTrade', 'hour=23.late_by_2026102300.parquet')
        self.assertEqual(pq.read_table(lp).column('a').to_pylist(), [7])
    def test_same_sha16_twice(self):
        r2 = tempfile.mkdtemp(); shutil.rmtree(r2); shutil.copytree(self.root, r2)
        a = Z.seal_hour(self.root, 'aggTrade', '2026102223', '{"s":1}', 'c0de', os.path.join(self.root, 'spill')); b = Z.seal_hour(r2, 'aggTrade', '2026102223', '{"s":1}', 'c0de', os.path.join(self.root, 'spill'))
        self.assertEqual(Z._sha16_file(a['main']), Z._sha16_file(b['main']))
    def test_never_overwrite(self):
        Z.seal_hour(self.root, 'aggTrade', '2026102223', '{"s":1}', 'c0de', os.path.join(self.root, 'spill'))
        self.assertRaises(FileExistsError, Z.seal_hour, self.root, 'aggTrade', '2026102223', '{"s":1}', 'c0de', os.path.join(self.root, 'spill'))
    def test_manifest_ids_and_holes(self):
        Z.seal_hour(self.root, 'aggTrade', '2026102223', '{"s":1}', 'c0de', os.path.join(self.root, 'spill'))
        m = open(os.path.join(self.root, 'sealed', 'day=20261022', 'MANIFEST.tsv')).read().splitlines()
        self.assertEqual(len(m), 2); f = m[1].split('\t')
        self.assertEqual((f[0], f[1], f[2], f[5]), ('aggTrade', '2026102223', 'main', '4'))
        self.assertIn('"BTCUSDT": [2, 5, 1]', f[6])            # ids 2, 3, 5 in the main file: one hole (id 4 was never sent)
    def test_exact_values_survive_the_seal(self):
        o = Z.seal_hour(self.root, 'aggTrade', '2026102223', '{"s":1}', 'c0de', os.path.join(self.root, 'spill')); d = pq.read_table(o['main']).to_pylist()[0]
        self.assertEqual((d['p_m'], d['p_e'], d['q_m'], d['q_e']), (15, -1, 2, 0))
    def test_empty_hour(self):
        o = Z.seal_hour(self.root, 'aggTrade', '2026102210', '{"s":1}', 'c0de', os.path.join(self.root, 'spill')); self.assertIsNone(o['main'])

class Streamed(unittest.TestCase):
    """LAB1 11:00:09Z B3 MUSTs: raw only where raw_sealed; memory bounded by one batch, one row group per symbol."""
    def test_raw_dropped_for_aggtrade(self):
        root = tempfile.mkdtemp(); write(root, [row('BTCUSDT', 1, MS23 + 5, MS23 + 6, 1)])
        o = Z.seal_hour(root, 'aggTrade', '2026102223', '{}', 'c', os.path.join(root, 'spill')); self.assertNotIn('raw', pq.read_table(o['main']).column_names)
    def test_raw_kept_for_forceorder(self):
        root = tempfile.mkdtemp(); w = S.SegmentWriter(root, 'forceOrder', fsync=lambda fd: None)
        r = B.parse('forceOrder', '{"e":"forceOrder","E":%d,"o":{"s":"BTCUSDT","S":"SELL","o":"LIMIT","f":"IOC","q":"1","p":"2","ap":"2","X":"FILLED","l":"1","z":"1","T":%d}}' % (MS23 + 5, MS23 + 5))[0]
        r.update({'recv_wall_ns': (MS23 + 6) * 10**6, 'recv_mono_ns': 1, 'conn': 'A', 'frame_seq': 1, 'other_recv_mono_ns': None, 'arrival_seq': 1, 'write_wall_ns': None, 'src': 'ws', 'raw': b'{"x":1}'})
        w.add(r); w.close()
        o = Z.seal_hour(root, 'forceOrder', '2026102223', '{}', 'c', os.path.join(root, 'spill')); self.assertEqual(pq.read_table(o['main']).column('raw').to_pylist(), [b'{"x":1}'])
    def test_memory_bounded_by_one_batch(self):
        root = tempfile.mkdtemp(); w = S.SegmentWriter(root, 'aggTrade', fsync=lambda fd: None); n = 0
        for bnum in range(40):
            for j in range(50):
                n += 1; w.add(row(['BTCUSDT', 'ETHUSDT', 'SOLUSDT'][n % 3], n, MS23 + n, MS23 + n + 5, n))
            w.flush()
        w.close()
        o = Z.seal_hour(root, 'aggTrade', '2026102223', '{}', 'c', os.path.join(root, 'spill'))
        self.assertEqual(o['rows'], 2000); self.assertEqual(o['max_batch_rows'], 50)
        pf = pq.ParquetFile(o['main']); self.assertEqual(pf.metadata.num_row_groups, 3)
        self.assertEqual(sorted(pf.read_row_group(0).column('a').to_pylist()), pf.read_row_group(0).column('a').to_pylist())
    def test_read_back_difference_refused(self):
        from unittest import mock
        root = tempfile.mkdtemp(); write(root, [row('BTCUSDT', 1, MS23 + 5, MS23 + 6, 1)])
        real = pq.ParquetFile.read_row_group
        def bad(self, i, *a, **k):
            t = real(self, i, *a, **k); return t.slice(0, 0)              # a read-back that lost its rows
        with mock.patch.object(pq.ParquetFile, 'read_row_group', bad):
            self.assertRaises(RuntimeError, Z.seal_hour, root, 'aggTrade', '2026102223', '{}', 'c', os.path.join(root, 'spill'))
    def test_manifest_names_source_parts(self):
        root = tempfile.mkdtemp(); write(root, [row('BTCUSDT', 1, MS23 + 5, MS23 + 6, 1)])
        Z.seal_hour(root, 'aggTrade', '2026102223', '{}', 'c', os.path.join(root, 'spill'))
        m = open(os.path.join(root, 'sealed', 'day=20261022', 'MANIFEST.tsv')).read().splitlines()
        self.assertTrue(m[0].endswith('source_parts')); self.assertIn('live/hour=2026102223/aggTrade.r1.arrow:', m[1].split('\t')[11])

class Spill(unittest.TestCase):
    """LAB1 11:18:23Z ruling: spill_dir required; only the call's own seal_* folder removed; sealed/ and live/ untouched."""
    def test_spill_dir_required(self):
        root = tempfile.mkdtemp(); write(root, [row('BTCUSDT', 1, MS23 + 5, MS23 + 6, 1)])
        self.assertRaises(TypeError, Z.seal_hour, root, 'aggTrade', '2026102223', '{}', 'c')
    def test_record_untouched_and_spill_left_empty(self):
        root = tempfile.mkdtemp(); write(root, [row('BTCUSDT', i, MS23 + i, MS23 + i + 1, i) for i in range(1, 20)])
        sp = os.path.join(root, 'spill'); os.makedirs(sp); keep = os.path.join(sp, 'other_file'); open(keep, 'w').write('x')
        live_before = sorted(os.listdir(os.path.join(root, 'live', 'hour=2026102223')))
        o = Z.seal_hour(root, 'aggTrade', '2026102223', '{}', 'c', sp)
        self.assertEqual(sorted(os.listdir(os.path.join(root, 'live', 'hour=2026102223'))), live_before)
        self.assertTrue(os.path.exists(o['main'])); self.assertEqual(sorted(os.listdir(sp)), ['other_file'])

if __name__ == '__main__': unittest.main()
