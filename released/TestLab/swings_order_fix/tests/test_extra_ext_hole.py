"""T3 (tester3, 2026-12-09): the running extreme (ext) across a day not read, for planted fault x_extreme_points__mutmut_98.

Claim (ARCHITECTURE ruling 15, extreme_points docstring): ext is not known while its span reaches back over a day not read.
Types copy SWINGS_V0_1: t int64 unix s minute END, prices float64. Day d0 owns (d0, d0+86400].
"""
import numpy as np

import swings_order_fix as S

D0 = 1767312000  # 2026-01-02 00:00Z
DAY = 86400


def test_extra_ext_moves_without_a_hole():
    """the same rows with no day missing: ext follows each new high after the start (the guard against a test that never moves)"""
    t = np.array([D0 + 60, D0 + 120, D0 + 180], np.int64)
    lo = np.array([9.0, 10.0, 11.0])
    B = S.Bars(lo + 1.0, lo, t)
    out = S.extreme_points(B, np.zeros(3, np.int64), np.array([1.0]), np.array([0], np.int64), None)
    assert out.row['ext'].tolist() == [-1, 1, 2]
    assert out.px['ext'][1:].tolist() == [11.0, 12.0]
