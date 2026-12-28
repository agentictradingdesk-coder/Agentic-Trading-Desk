"""Proof for the B7 dispute on tests/test_day_recount.py::test_planted_build_counted_other_x_gets_that_reason
(builder7, 8 Dec 2026).

The test builds dense_world(seed=24), whose noise() puts 30 INSURANCE_FUND trades of BTCUSDT INSIDE hour 12
(start + 1000 + k x 117000 ms), then plants one more in bin 800 and writes a build where EVERY row is relabelled
MARKET. So the wrong build differs in n at every bin holding a noise INSURANCE_FUND trade, the first one being
bin 0, long before bin 800. The test asserts first_diff_te == the te of bin 800, which no correct code can give:
the test file's own expected_compare() (the 'separate comparison' it uses elsewhere) puts the first difference at
bin 0. This prints both, computed by the test file's own helpers only.
"""
import random
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HOME / 'tests'))

import test_day_recount as T  # noqa: E402

day, hour = '20261206', 12


class Rows:
    """what dense_world(seed=24) and hand() do to w.rows, without writing any file"""
    def __init__(self):
        self.day = day
        rng = random.Random(24)
        self.rows = T.gen_hour(rng, day, hour, 'BTCUSDT') + T.noise(rng, day, hour, 'BTCUSDT')


w = Rows()
te_800 = T.hand(w, hour, 800, [(100, 990, 0, 1000, False, 'MARKET'), (200, 1000, 0, 1000, False, 'INSURANCE_FUND'),
                               (300, 1010, 0, 1000, False, 'MARKET')])
wrong = [dict(r, X='MARKET') for r in w.rows]
build = T.window(T.recount(wrong, 'BTCUSDT'), day, hour)
raw = T.window(T.recount(w.rows, 'BTCUSDT'), day, hour)
eq, first = T.expected_compare(build, raw, 'n')
start = (T.day_ms(day) + hour * T.HOUR_MS) * 1000
ins = sorted(r['T'] for r in w.rows if r['symbol'] == 'BTCUSDT' and r['X'] != 'MARKET'
             and T.day_ms(day) + hour * T.HOUR_MS <= r['T'] < T.day_ms(day) + (hour + 1) * T.HOUR_MS)
print('INSURANCE_FUND BTCUSDT trades inside hour 12: %d, first at T = hour start + %d ms'
      % (len(ins), ins[0] - T.day_ms(day) - hour * T.HOUR_MS))
print('the test asserts first_diff_te ==', te_800, '(bin %d)' % ((te_800 - start) // 3_000_000 - 1))
print('the test file\'s own expected_compare(build, raw, "n") gives first =', first,
      '(bin %d), bins_equal = %d' % ((first[0] - start) // 3_000_000 - 1, eq))
if first[0] != te_800:
    print('so the first differing bin is not bin 800: the assertion first_diff_te == te asks for what no correct '
          'recount gives (it would have to skip the earlier differing bins the noise makes).')
else:
    print('the first difference is bin 800: this proof does not hold')
