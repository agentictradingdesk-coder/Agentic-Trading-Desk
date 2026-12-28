"""T31 / E11 / E35 (FEED_SCOPE_ARCH_V1_6, B03): node coverage proof on planted heights."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code_v17_test'))
import feed_v16_nodecheck as N

H = list(range(1000, 1000 + 3600 * 12))     # about 12 blocks a second
NEXT = H[-1] + 1


class T(unittest.TestCase):
    def test_complete(self):
        self.assertEqual(N.node_hour_check(H, list(H), 999, NEXT, True), ('GOOD', None))

    def test_clean_prefix_e11(self):
        pre = H[:int(len(H) * 2400 / 3600)]
        self.assertEqual(N.node_hour_check(pre, list(pre), 999, NEXT, True), ('NOT_GOOD', 'node_partial'))

    def test_interior_gap(self):
        g = H[:1000] + H[1050:]
        self.assertEqual(N.node_hour_check(g, list(g), 999, NEXT, True), ('NOT_GOOD', 'node_partial'))

    def test_still_growing(self):
        self.assertEqual(N.node_hour_check(H[:10], H[:10], 999, None, False)[0], 'NOT_TERMINAL')

    def test_empty_events_hour_is_good(self):
        # rows exist for every block even with no fills (O5): heights continuous -> GOOD and simply empty of events
        self.assertEqual(N.node_hour_check(H, list(H), 999, NEXT, True)[0], 'GOOD')

    def test_left_edge_and_mismatch_and_missing(self):
        self.assertEqual(N.node_hour_check(H, list(H), 990, NEXT, True), ('NOT_GOOD', 'node_partial'))
        self.assertEqual(N.node_hour_check(H, H[:-1], 999, NEXT, True), ('NOT_GOOD', 'node_mismatch'))
        self.assertEqual(N.node_hour_check([], [], 999, NEXT, True), ('NOT_GOOD', 'node_missing'))
        self.assertEqual(N.node_hour_check(H, None, 999, NEXT, True), ('NOT_GOOD', 'node_missing'))


class PerKind(unittest.TestCase):
    """V1.7 B03 closure (Codex fixture): spine 100-199 complete, H-1 ends 99, H+1 starts 200, next files present."""
    SP = list(range(100, 200))

    def chk(self, other, kind='misc_events_by_block'):
        return N.node_hour_check(self.SP, other, 99, 200, True, kind)

    def test_complete_control_passes(self):
        self.assertEqual(self.chk(list(range(100, 200))), ('GOOD', None))

    def test_truncated_interior_empty_fail(self):
        self.assertEqual(self.chk(list(range(100, 141))), ('NOT_GOOD', 'node_mismatch'))                  # clean prefix to 140
        self.assertEqual(self.chk([b for b in range(100, 200) if b != 150]), ('NOT_GOOD', 'node_mismatch'))   # interior hole
        self.assertEqual(self.chk([]), ('NOT_GOOD', 'node_mismatch'))                                     # empty file
        self.assertEqual(self.chk([101, 140, 180]), ('NOT_GOOD', 'node_mismatch'))                        # sparse events only

    def test_kind_without_proof_never_good(self):
        st, why = self.chk(list(range(100, 200)), kind='some_sparse_kind')
        self.assertEqual(st, 'NOT_TERMINAL'); self.assertIn('node_unproven', why)

    def test_previous_hour_needed(self):
        self.assertEqual(N.node_hour_check(self.SP, list(self.SP), None, 200, True)[0], 'NOT_TERMINAL')


if __name__ == '__main__':
    unittest.main()
