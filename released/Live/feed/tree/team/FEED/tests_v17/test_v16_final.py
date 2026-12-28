"""T37 / E34 / E30 grade part (FEED_SCOPE_ARCH_V1_6, B02, B01): FINAL inputs, deadline, snapshot, GRADE_KNOWN_AT."""
import os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'code_v17_test'))
import feed_v16_final as F

REG = F.load_registry(os.path.join(HERE, '..', 'code_v17_test', 'settings', 'FINAL_INPUTS_V2.tsv'))
H = 3600 * 10**9
D0 = 1764547200 * 10**9          # 2025-12-01 00:00Z
DL = F.deadline_ns(D0)


def st(**inputs):
    return {'seal_valid': True, 'late_window_closed': True, 'inputs': inputs}


class T(unittest.TestCase):
    def test_deadline_is_d1_18(self):
        self.assertEqual(DL - D0, 42 * H)

    def test_each_input_alone_holds_final(self):           # E34
        for name in ('agg_holes', 'ratio_points', 'kline_minutes', 'trade_holes'):
            v, why = F.final_decision(REG, 'binance', st(**{name: ('OPEN', '')}), D0 + 20 * H, DL)
            self.assertEqual((v, why), ('WAIT', [name]))

    def test_deadline_reasons(self):
        s = st(agg_holes=('OPEN', ''), ratio_points=('OPEN', ''), kline_minutes=('OPEN', ''))
        v, s2 = F.final_decision(REG, 'binance', s, DL, DL)
        self.assertEqual(v, 'FINAL')
        self.assertEqual(s2['inputs'], {'agg_holes': ('UNFILLABLE', 'agg_deadline'), 'ratio_points': ('UNFILLABLE', 'ratio_deadline'),
                                        'kline_minutes': ('UNFILLABLE', 'kline_deadline')})
        v, _ = F.final_decision(REG, 'binance', s, DL - 1, DL)
        self.assertEqual(v, 'WAIT')

    def test_invalid_seal_never_final(self):
        s = st(); s['seal_valid'] = False
        self.assertEqual(F.final_decision(REG, 'binance', s, DL + H, DL), ('NO_FINAL', ['seal_not_valid']))

    def test_late_window(self):                             # V1.7 B02 closure: three cases, one exact answer each
        s = st(); s['late_window_closed'] = False                 # valid H, H+2 seal failed / absent
        self.assertEqual(F.final_decision(REG, 'deribit', s, DL - 1, DL), ('WAIT', ['late_window']))
        v, s2 = F.final_decision(REG, 'deribit', s, DL, DL)
        self.assertEqual((v, s2['late_window']), ('FINAL', ('UNFILLABLE', 'late_window_deadline')))
        v, s3 = F.final_decision(REG, 'deribit', st(), D0 + 13 * H, DL)       # valid H, H+2 completed
        self.assertEqual((v, s3['late_window']), ('FINAL', ('DONE', '')))
        bad = st(); bad['seal_valid'] = False; bad['late_window_closed'] = False   # invalid H: never FINAL, before or after
        self.assertEqual(F.final_decision(REG, 'deribit', bad, DL + 10 * H, DL), ('NO_FINAL', ['seal_not_valid']))
        snap = F.snapshot_sha16([('hour=10.parquet', 'aa')])                  # a later H+2 arrival leaves the frozen snapshot as is
        self.assertEqual(F.classify_arrival(True, 'hour=12.late.1.parquet'), 'LATE_SOURCE')
        self.assertEqual(F.snapshot_sha16([('hour=10.parquet', 'aa')]), snap)

    def test_node_unproven_at_deadline(self):
        v, s2 = F.final_decision(REG, 'hl', st(node_hour=('OPEN', '')), DL, DL)
        self.assertEqual(s2['inputs']['node_hour'], ('UNFILLABLE', 'node_unproven'))

    def test_bad_reason_and_unknown_input(self):
        with self.assertRaises(F.FinalRefused):
            F.final_decision(REG, 'binance', st(agg_holes=('UNFILLABLE', 'vision_late')), D0, DL)
        with self.assertRaises(F.FinalRefused):
            F.final_decision(REG, 'binance', st(oi_check=('OPEN', '')), D0, DL)

    def test_all_venue_waits(self):
        self.assertFalse(F.all_venue_final({'binance': 1, 'hl': 0, 'deribit': 1}))
        self.assertTrue(F.all_venue_final({'binance': 1, 'hl': 1, 'deribit': 1}))

    def test_snapshot_unchanged_by_late_source(self):
        parts = [('hour=10.parquet', 'aa'), ('hour=10.refill.1.parquet', 'bb')]
        s1 = F.snapshot_sha16(parts)
        self.assertEqual(F.classify_arrival(True, 'hour=10.refill.2.parquet'), 'LATE_SOURCE')
        self.assertEqual(F.snapshot_sha16(list(reversed(parts))), s1)
        self.assertNotEqual(F.snapshot_sha16(parts + [('hour=10.refill.2.parquet', 'cc')]), s1)

    def test_grade_known_at(self):                          # E30 / E33 grade part
        m = {'SEALED': D0 + 11 * H + 600 * 10**9, 'FINAL': D0 + 35 * H + 300 * 10**9}
        self.assertEqual(F.grade_known_at(m, 'binance', D0 + 10 * H + 10 * 10**9), 'NOT_KNOWN_AT')
        self.assertEqual(F.grade_known_at(m, 'binance', D0 + 11 * H + 1800 * 10**9), 'PROVISIONAL')
        self.assertEqual(F.grade_known_at(m, 'binance', D0 + 36 * H), 'FINAL')


if __name__ == '__main__':
    unittest.main()
