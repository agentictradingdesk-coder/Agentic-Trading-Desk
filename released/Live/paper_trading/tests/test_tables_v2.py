"""test_tables_v2.py (Live/paper_trading V2_0, REPLAY2 for STRATEGY, 22 Nov 2026): every V2_0 table file is Parquet through ONE function
(code/pt_l0_tables_v2.py): fixed column types, zstd, dictionary strings; the decision file in, the referee's tables out.
a rule of the owner: tables are Parquet or binary, never text.
  python3 -B test_tables_v2.py"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rf_fixtures_v2 as F  # noqa: E402,F401  (sets the code path)
import pt_l0_base as B  # noqa: E402
import pt_l0_tables_v2 as TB  # noqa: E402
import pt_l1_decisions_v2 as DEC  # noqa: E402
import pt_l5_referee_v2 as REF  # noqa: E402

SCH = (('a', 'str'), ('n', 'int'), ('x', 'float'))


class Tables(unittest.TestCase):
    def setUp(self):
        self.w = tempfile.mkdtemp(prefix='tb_')

    def test_roundtrip_types_and_nulls(self):
        p = os.path.join(self.w, 'T.parquet')
        rows = [{'a': 'HYPE', 'n': 1760301243000000, 'x': 40.58592204185549}, {'a': None, 'n': None, 'x': None}]
        TB.write_table(p, SCH, rows)
        self.assertEqual(TB.read_table(p, SCH), rows)
        self.assertFalse(os.path.exists(p + '.tmp'))

    def test_zstd_and_dictionary_strings(self):
        import pyarrow.parquet as pq
        p = os.path.join(self.w, 'T.parquet')
        TB.write_table(p, SCH, [{'a': 'SOL', 'n': i, 'x': 0.5} for i in range(50)])
        rg = pq.ParquetFile(p).metadata.row_group(0)
        self.assertEqual({rg.column(i).compression for i in range(3)}, {'ZSTD'})
        self.assertTrue(any('DICTIONARY' in e for e in rg.column(0).encodings))

    def test_bad_schema_refused(self):
        p = os.path.join(self.w, 'T.parquet')
        TB.write_table(p, (('a', 'str'), ('n', 'float'), ('x', 'float')), [{'a': 'x', 'n': 1.0, 'x': 1.0}])
        with self.assertRaises(B.Refused) as e:
            TB.read_table(p, SCH)
        self.assertEqual(e.exception.word, 'BAD_SCHEMA')
        t = os.path.join(self.w, 'T.tsv'); open(t, 'w').write('a\tn\tx\nq\t1\t1.0\n')
        with self.assertRaises(B.Refused) as e:
            TB.read_table(t, SCH)
        self.assertEqual(e.exception.word, 'BAD_SCHEMA')


class DecisionFile(unittest.TestCase):
    def setUp(self):
        self.w = tempfile.mkdtemp(prefix='tbd_')
        coin, case, ts, _ = F.template('SOL')
        self.rows = [F.decision_row(i, coin, case, t) for i, t in enumerate(ts)]

    def test_written_as_parquet_and_admitted(self):
        p = DEC.write_decisions(os.path.join(self.w, 'D.parquet'), self.rows)
        with open(p, 'rb') as f:
            self.assertEqual(f.read(4), b'PAR1')
        ok, bad = DEC.load_decisions(p, F.WINDOW, F.SEAL)
        self.assertEqual((len(ok), bad), (len(self.rows), []))
        self.assertEqual([d.decision_us for d in ok], sorted(int(r['decision_us']) for r in self.rows))

    def test_text_decision_file_refused(self):
        p = os.path.join(self.w, 'D.tsv')
        with open(p, 'w') as f:
            f.write('\t'.join(DEC.COLS) + '\n' + '\t'.join(str(self.rows[0][c]) for c in DEC.COLS) + '\n')
        with self.assertRaises(B.Refused) as e:
            DEC.load_decisions(p, F.WINDOW, F.SEAL)
        self.assertEqual(e.exception.word, 'BAD_HEADER')

    def test_referee_tables_are_parquet(self):
        self.assertTrue(REF.OUT_FILES)
        self.assertTrue(all(n.endswith('.parquet') for n in REF.OUT_FILES))


if __name__ == '__main__':
    r = unittest.main(exit=False, verbosity=1).result
    bad = len(r.failures) + len(r.errors)
    print('%s test_tables_v2: %d tests, %d failures, %d errors' % ('PASS' if bad == 0 else 'FAIL', r.testsRun, len(r.failures), len(r.errors)))
    sys.exit(1 if bad else 0)
