#!/usr/bin/env python3
"""test_ll_l4_export.py: planted stores, expected rows by hand, seconds. Written with the design's T1a-T1e."""
import math, os, sys, tempfile, unittest
from types import SimpleNamespace as NS
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'code'))
import ll_l4_export as X

NOW = 1793523600_000_000            # any write time; the file is found by path_of


def px(j=(10,), kn=(30_000_000,), p=(1.5,), hi=(1.6,), lo=(1.4,), n=(2,), st=(0,)):
    return dict(j=list(j), kn=list(kn), px=list(p), hi=list(hi), lo=list(lo), n=list(n), st=list(st))


def eng():
    return NS(next_j=11, next_k=0, next_m=0, next_f=0, ind_store={}, flow_store={}, out=NS(px={1: {'A': px()}}, a1={}))


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.d = self.t.name; self.addCleanup(self.t.cleanup)

    def rows(self):
        return X.read_rows(X.path_of(self.d, NOW))

    def test_price_rows_by_hand(self):
        x = X.Exporter(self.d); x.step(eng(), NOW)
        r = self.rows()
        self.assertEqual([a['code'] for a in r], ['PRICE.px', 'PRICE.hi', 'PRICE.lo', 'PRICE.n'])
        self.assertEqual((r[0]['coin'], r[0]['as_of_us'], r[0]['known_at_us'], r[0]['value'], r[0]['stale']), ('A', 30_000_000, 30_000_000, 1.5, False))
        self.assertEqual(r[3]['value'], 2.0)

    def test_binary_part_equals_text_v16(self):
        """V1.6: the same rows in the typed binary part of the hour (ll_l4_store_v2), value and stamps typed, and its sidecar"""
        import glob, json, pyarrow as pa, pyarrow.ipc as ipc
        x = X.Exporter(self.d); x.step(eng(), NOW); r = self.rows(); p = X.path_of(self.d, NOW)
        parts = glob.glob(p[:-4] + '.r*.arrow'); self.assertEqual(len(parts), 1)
        with open(parts[0], 'rb') as f: t = ipc.open_stream(f).read_all().to_pydict()
        self.assertEqual(t['code'], [a['code'] for a in r]); self.assertEqual(t['as_of_us'], [a['as_of_us'] for a in r])
        self.assertEqual(t['value'], [a['value'] for a in r])
        j = json.load(open(parts[0][:-6] + '.last.json')); self.assertEqual(j['codes']['PRICE.px']['as_of_us'], 30_000_000)

    def test_day_before_hour23_sealed_at_midnight_v161(self):
        """V1.6.1: the day before's hour 23 is sealed to parquet when the new day's hour 00 opens (V1.6 left it an Arrow part: its writer
        stayed open and no later write came to that day folder)"""
        import ll_l4_store_v2 as ST
        d = tempfile.mkdtemp(prefix='t_ll161_'); ST._W.clear()
        try:
            d23 = os.path.join(d, 'day=20261120'); d00 = os.path.join(d, 'day=20261121'); os.makedirs(d23); os.makedirs(d00)
            ST.append(os.path.join(d23, 'export_23.tsv'), ['C0\tBTC\t1795129140000000\t1795129141000000\t1\t0\t\t'])
            ST.append(os.path.join(d00, 'export_00.tsv'), ['C0\tBTC\t1795129200000000\t1795129201000000\t2\t0\t\t'])
            self.assertTrue(os.path.exists(os.path.join(d23, 'export_23.parquet')))
            self.assertEqual([q for q in ST._W if os.path.dirname(q) == d23], [])
        finally:
            for w in list(ST._W.values()):
                try: w[1].close(); w[0].close()
                except Exception: pass
            ST._W.clear(); import shutil; shutil.rmtree(d, ignore_errors=True)

    def test_price_tl_row_v151(self):
        e = eng(); e.out.px[1]['A']['tl'] = [29_000]                   # ms, as livelayer_v1_out_v3 keeps it
        x = X.Exporter(self.d); x.step(e, NOW); r = self.rows()
        self.assertEqual([a['code'] for a in r], ['PRICE.px', 'PRICE.hi', 'PRICE.lo', 'PRICE.n', 'PRICE.tl'])
        self.assertEqual((r[4]['as_of_us'], r[4]['value']), (30_000_000, 29_000_000.0))

    def test_a1_ind_flow_rows_by_hand(self):
        e = eng(); e.out.px = {}
        e.out.a1 = {1: {'A': dict(k=[2], s01=[7.0], s02=[float('nan')], kn=[11], st=[1])}}
        e.ind_store = {1: {'A': dict(P=[3], kn=[12], v0=[1.0], v1=[2.0], v2=[3.0], st0=[0], st1=[1], st2=[0])}}
        e.flow_store = {1: {'B1.S01': {'A': dict(t=[99], v=[4.0], kn=[13], st=[0])}}}
        x = X.Exporter(self.d); x.step(e, NOW); r = {a['code']: a for a in self.rows()}
        self.assertEqual(r['A1.S01']['as_of_us'], 10_000_000); self.assertTrue(math.isnan(r['A1.S02']['value'])); self.assertTrue(r['A1.S01']['stale'])
        self.assertEqual(r['NAUTILUS.S02']['value'], 2.0); self.assertEqual(r['NAUTILUS.S09']['as_of_us'], 180_000_000); self.assertTrue(r['NAUTILUS.S02']['stale'])
        self.assertEqual((r['B1.S01']['as_of_us'], r['B1.S01']['known_at_us']), (99, 13))

    def test_each_row_once_new_rows_only(self):
        e = eng(); x = X.Exporter(self.d); x.step(e, NOW); x.step(e, NOW)
        self.assertEqual(x.n_rows, 4)
        e.out.px[1]['A'] = px(j=(10, 11), kn=(1, 2), p=(1.5, 1.7), hi=(1.6, 1.8), lo=(1.4, 1.6), n=(2, 1), st=(0, 0)); e.next_j = 12
        x.step(e, NOW)
        self.assertEqual(x.n_rows, 8); self.assertEqual(self.rows()[-4]['value'], 1.7)

    def test_mark_skips_held_rows(self):
        e = eng(); x = X.Exporter(self.d); x.mark(e); e.next_j = 12; x.step(e, NOW)
        self.assertEqual(x.n_rows, 0); self.assertFalse(os.path.exists(X.path_of(self.d, NOW)))

    def test_no_store_moved_no_walk(self):
        e = eng(); x = X.Exporter(self.d); x.mark(e)
        e.out.px[1]['A'] = px(j=(10, 11), kn=(1, 2), p=(1, 2), hi=(1, 2), lo=(1, 2), n=(1, 1), st=(0, 0))
        x.step(e, NOW); self.assertEqual(x.n_rows, 0)
        e.next_j = 12; x.step(e, NOW); self.assertEqual(x.n_rows, 4)

    def test_sink_metrics_and_fires(self):
        x = X.Exporter(self.d); e = eng(); x.mark(e)
        x.sink([dict(alarm='A02', setting='G2', coin='B', side=-1, as_of_us=5, compute_us=8, S=3.0, bar_or_kP=None, forced=1)],
               [dict(code='C0', coin='B', as_of_us=4, known_at_us=6, stale=False, sigma=2.0, name='text'), dict(code='Y', coin='B', as_of_us=4, known_at_us=6, v=9.0, stale=True, k=3)])
        x.step(e, NOW); r = {a['code']: a for a in self.rows()}
        self.assertTrue(math.isnan(r['C0']['value'])); self.assertEqual(r['C0.sigma']['value'], 2.0); self.assertNotIn('C0.name', r); self.assertNotIn('Y.k', r)
        self.assertEqual(r['Y']['value'], 9.0); self.assertTrue(r['Y']['stale'])
        a = r['FIRE.A02']; self.assertEqual((a['value'], a['known_at_us'], a['side'], a['setting']), (-1.0, 8, -1, 'G2'))
        self.assertEqual(r['FIRE.A02.S']['value'], 3.0); self.assertEqual(r['FIRE.A02.forced']['value'], 1.0); self.assertNotIn('FIRE.A02.bar_or_kP', r)

    def test_both_sides_of_one_moment_kept(self):
        x = X.Exporter(self.d); e = eng(); x.mark(e)
        x.sink([], [dict(code='A01.S', coin='B', as_of_us=4, known_at_us=6, v=1.0, side=1), dict(code='A01.S', coin='B', as_of_us=4, known_at_us=6, v=2.0, side=-1),
                    dict(code='A02.q', coin='B', as_of_us=4, known_at_us=6, v=3.0, side=1, setting='a'), dict(code='A02.q', coin='B', as_of_us=4, known_at_us=6, v=4.0, side=1, setting='b')])
        x.step(e, NOW); self.assertEqual([a['value'] for a in self.rows()], [1.0, 2.0, 3.0, 4.0])

    def test_torn_last_line_ignored_then_read(self):
        x = X.Exporter(self.d); x.step(eng(), NOW); p = X.path_of(self.d, NOW)
        with open(p, 'a') as f:
            f.write('PRICE.px\tB\t1')
        self.assertEqual(len(X.read_rows(p)), 4)

    def test_restart_duplicate_first_wins(self):
        x = X.Exporter(self.d); x.step(eng(), NOW)
        y = X.Exporter(self.d); e = eng(); e.out.px[1]['A']['px'] = [9.9]; y.step(e, NOW)
        r = self.rows(); self.assertEqual(len(r), 4); self.assertEqual(r[0]['value'], 1.5)

    def test_write_failure_counted_rows_kept_then_written(self):
        bad = os.path.join(self.d, 'f'); open(bad, 'w').close()
        x = X.Exporter(bad); x.step(eng(), NOW)
        self.assertEqual((x.n_failed, x.n_rows, len(x.buf)), (1, 0, 4))
        x.dir = self.d; x._write(NOW); self.assertEqual((x.n_rows, x.buf), (4, []))

    def test_released_day_cursor_pruned(self):
        e = eng(); x = X.Exporter(self.d); x.step(e, NOW); e.out.px = {}; e.next_j = 12; x.step(e, NOW)
        self.assertEqual(x.lens, {})

    def test_late_known_at_kept_as_given(self):
        e = eng(); e.out.px[1]['A'] = px(kn=(99_000_000,)); x = X.Exporter(self.d); x.step(e, NOW)
        self.assertEqual(self.rows()[0]['known_at_us'], 99_000_000)

    def test_file_named_by_write_time(self):
        self.assertEqual(os.path.basename(X.path_of('/x', 0)), 'export_00.tsv'); self.assertIn('day=19700101', X.path_of('/x', 0))


if __name__ == '__main__':
    unittest.main()
