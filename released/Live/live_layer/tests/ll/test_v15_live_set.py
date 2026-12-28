"""test_v15_live_set.py (LIVE4, 26 Nov 2026; V1.5): the live alarm set of V1.5 refuses every gap, as TEST2's L-T19 does for V1.4 (L-T19,
L-T14, L-T1 and L-T5 are TEST2's suites written for the two-setting set: units runs them on the V1.4.2 pair engine_v16 + alarms_v4, whose
code paths V1.5 keeps; this file checks what V1.5 adds).
  V1 control: alarms_v5 with its own settings and require('live') starts; the engine's LIVE_ALARMS = the module's LIVE_SET
  V2 a live start without a02n_G1_Q30 (the V1.4 two settings) is refused, naming the gap
  V3 a02n_G1_Q30 with a changed value (Q 15 s, or G 2) under the same tag is refused
  V4 the card values: a02n_G1_Q30 = (1.0, 0.10, 30) = A02N_CARD_V2 (G 1, D 0.10, Q 30 s)
usage: python3 -B test_v15_live_set.py"""
import os, sys, unittest
HOME = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(HOME, 'code'))
import livelayer_v1_alarms_v5 as A5, livelayer_v1_engine_v17 as EN
C = ['BTC', 'ETH']


def start(a02):
    cfg = dict(coins=C, start_us=0, metrics=False, require={a: s for a, s in A5.LIVE_SET.items() if a != 'C0'})   # C0 needs the c22 build: L-T19 covers it
    if a02 is not None: cfg['a02'] = a02
    return A5.AlarmModule(cfg)


class LiveSet(unittest.TestCase):
    def test_V1_control(self):
        self.assertTrue(start(None)); self.assertEqual({a: sorted(s) for a, s in EN.LIVE_ALARMS.items()}, {a: sorted(s) for a, s in A5.LIVE_SET.items()})
        self.assertEqual(os.path.basename(EN.ALARMS_DEFAULT), 'livelayer_v1_alarms_v5.py')

    def test_V2_without_a02n_refused(self):
        with self.assertRaises(RuntimeError) as e:
            start([s for s in A5.A02_SETTINGS if s[0] != 'a02n_G1_Q30'])
        self.assertIn('a02n_G1_Q30', str(e.exception))

    def test_V3_changed_value_refused(self):
        for bad in (('a02n_G1_Q30', 1.0, 0.10, 15), ('a02n_G1_Q30', 2.0, 0.10, 30)):
            with self.assertRaises(RuntimeError):
                start([s for s in A5.A02_SETTINGS if s[0] != 'a02n_G1_Q30'] + [bad])

    def test_V4_card_values(self):
        self.assertIn(('a02n_G1_Q30', 1.0, 0.10, 30), A5.A02_SETTINGS)


if __name__ == '__main__':
    r = unittest.main(exit=False, verbosity=2).result
    n = r.testsRun; bad = len(r.failures) + len(r.errors)
    print('TESTS %s: %d of %d pass (test_v15_live_set)' % ('PASS' if not bad else 'FAIL', n - bad, n))
    sys.exit(1 if bad else 0)
