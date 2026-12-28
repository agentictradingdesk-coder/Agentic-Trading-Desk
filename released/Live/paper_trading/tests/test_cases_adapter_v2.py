"""test_cases_adapter_v2.py (Live/paper_trading V2_0, REPLAY, 22 Nov 2026): the case adapter on planted case homes, by hand.
A case of April 2026 in the list is never opened (its folder holds no SIGNALS: opening it would count no_table, which must stay 0);
a minute label is the minute END; the unit is the try table's unit_pct_at_signal; a decision with another unit refuses UNIT_MISMATCH.
  python3 -B test_cases_adapter_v2.py"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rf_fixtures_v2 as F  # noqa: E402
import pt_l1_cases_v2 as CA  # noqa: E402
import pt_l1_decisions_v2 as DEC  # noqa: E402


def make(w):
    F.write_decisions  # noqa: B018  (fixtures import only)
    lst = os.path.join(w, 'ALL_SET_V1.tsv')
    with open(lst, 'w') as f:
        f.write('# planted\nn\tcase_id\tcoin\tstart_utc\tend_utc\n1\tSOL_case_20250926_1007\tSOL\t2025-09-26 10:07\t2025-09-26 10:40\n'
                '2\tHYPE_case_20260402_0100\tHYPE\t2026-04-02 01:00\t2026-04-02 02:00\n')
    d = os.path.join(w, 'cases', 'SOL_case_20250926_1007', '1_run', 'signals'); os.makedirs(d)
    with open(os.path.join(d, 'SIGNALS.tsv'), 'w') as f:
        f.write('card_id\tcase_id\tcoin\ttry\tsignal_utc\tunit_pct_at_signal\toutcome\n'
                'X\tSOL_case_20250926_1007\tSOL\t1\t2025-09-26 09:45\t0.367183443\tHINDSIGHT\n'
                'X\tSOL_case_20250926_1007\tSOL\t2\tnone\tNA\tHINDSIGHT\n'
                'X\tSOL_case_20250926_1007\tSOL\t6\t2025-09-26 10:20\t0.368511200\tHINDSIGHT\n')
    os.makedirs(os.path.join(w, 'cases', 'HYPE_case_20260402_0100'))
    return lst


class Adapter(unittest.TestCase):
    def test_reference_decisions(self):
        w = tempfile.mkdtemp(prefix='ca_'); lst = make(w)
        rows, ref, cnt = CA.reference_decisions(os.path.join(w, 'cases'), lst, F.WINDOW, F.SEAL)
        self.assertEqual(cnt['list_rows'], 2); self.assertEqual(cnt['cases_in_window'], 1); self.assertEqual(cnt['no_table'], 0)
        self.assertEqual(cnt['no_signal'], 1)
        self.assertEqual([r['decision_id'] for r in rows], ['SOL_case_20250926_1007_try1_conf', 'SOL_case_20250926_1007_try6_conf'])
        self.assertEqual(rows[0]['decision_us'], str(1758879900 * F.US))          # 2025-09-26 09:45:00 UTC (hand: 1758844800 + 9.75 h)
        self.assertEqual(rows[0]['known_at_us'], rows[0]['decision_us'])
        self.assertEqual(ref['SOL_case_20250926_1007_try6_conf'], '0.368511200')
        p = F.write_decisions(os.path.join(w, 'D.parquet'), rows)
        ok, bad = DEC.load_decisions(p, F.WINDOW, F.SEAL, ref)
        self.assertEqual((len(ok), bad), (2, []))
        ref2 = dict(ref); ref2['SOL_case_20250926_1007_try1_conf'] = '0.4'
        ok, bad = DEC.load_decisions(p, F.WINDOW, F.SEAL, ref2)
        self.assertEqual([b[1] for b in bad], ['UNIT_MISMATCH'])


if __name__ == '__main__':
    r = unittest.main(exit=False, verbosity=1).result
    bad = len(r.failures) + len(r.errors)
    print('%s test_cases_adapter_v2: %d tests, %d failures, %d errors' % ('PASS' if bad == 0 else 'FAIL', r.testsRun, len(r.failures), len(r.errors)))
    sys.exit(1 if bad else 0)
