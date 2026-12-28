"""Proof for the dispute on tests/test_extra_lines.py::test_extra_place_drops_leg_without_bar.

The test calls place(B, dirs=[1.0, -1.0], ...) and asks ks == [True, False] (leg 0 a HIGH, leg 1 a LOW).
In this tool dir > 0 is an UP leg, and an up leg starts at a LOW. A down leg (dir < 0) starts at a HIGH.
The locked test test_extra_texts_not_known_and_no_start asks for 'down leg ... from the high 110', and the ask's
Example 1 wants kinds right ('a HIGH ..., not a low'). So for dirs [1.0, -1.0], the kinds must be [False, True].
Asking [True, False] asks for the very kind swap this tool was made to fix.
Ruling 12 point 1 itself is met: both points stay (len 2), leg 0 keeps row 0, leg 1 (no bar) has row -1.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
import swings_order_fix as S  # noqa: E402


def main() -> None:
    """prints the place() result on the test's own inputs and the text the tool gives for each direction"""
    B = S.Bars(np.array([1.0, np.nan]), np.array([0.5, np.nan]))
    xs, ks, _ = S.place(B, np.array([1.0, -1.0]), np.array([0, 1], np.int64), 1, 1)
    print(f'place on the test inputs: rows {xs}, is-high {ks}')
    print('ruling 12 point 1 met: two points kept, row 0 kept, the no-bar leg has row -1:', xs == [0, -1])
    px = {p: np.nan for p in S.POINTS + ('ext',)}
    tt = {p: -1 for p in S.POINTS + ('ext',)}
    tt['start'] = 0
    px['start'] = 1.0
    for d in (1.0, -1.0):
        txt, _ = S.leg_text('large', d, 1.0, px, tt, 60)
        print(f'dir {d:+.0f}: {txt}')
    print('so an up leg (dir +1) starts at a LOW (is-high False) and a down leg at a HIGH (is-high True);')
    print('the test asks [True, False] for dirs [+1, -1], the swapped kinds; [False, True] is right.')


if __name__ == '__main__':
    main()
