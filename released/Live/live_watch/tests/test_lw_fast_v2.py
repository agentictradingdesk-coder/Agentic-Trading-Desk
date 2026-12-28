"""V1.2.1 planted test of code/lw_fast_v2.py: (F1) fresh rows -> GREEN; (F2) rows published 2 h late (known_at fresh, as_of 2 h old: the 26-27 Nov
case the hourly check missed) -> RED, and an ALERT on the second RED run, written to ALERTS.tsv and the board; (F3) back to fresh -> RECOVERED."""
import os, sys, tempfile, time, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'code'))
import lw_fast_v2 as F


def write_export(root, now, as_of_lag_s):
    g = time.gmtime(now); d = os.path.join(root, 'day=%s' % time.strftime('%Y%m%d', g)); os.makedirs(d, exist_ok=True)
    a = int((now - as_of_lag_s) // 60 * 60 * 1e6); k = a + 2_000_000 if as_of_lag_s < 600 else int(now * 1e6)   # fresh: published 2 s after as_of
    with open(os.path.join(d, 'export_%s.tsv' % time.strftime('%H', g)), 'w') as f:
        f.write('code\tcoin\tas_of_us\tknown_at_us\tvalue\tstale\tside\tsetting\n')
        for c in ('BTC', 'ETH'): f.write('C13.S05\t%s\t%d\t%d\t1.0\t0\t0\t\n' % (c, a, k))


class T(unittest.TestCase):
    def run_fast(self, tmp, lag):
        now = time.time(); write_export(os.path.join(tmp, 'exp'), now, lag)
        env = os.path.join(tmp, 's.env')
        open(env, 'w').write('OUT=%s\nBOARD=%s\nNOTIFY=\nRESTART_AFTER=2\nFAST=x|%s|C13.S05|30|120\n' % (os.path.join(tmp, 'out'), os.path.join(tmp, 'board.txt'), os.path.join(tmp, 'exp')))
        F.main([env])
        return open(os.path.join(tmp, 'out', 'FAST_%s.tsv' % time.strftime('%Y%m%d', time.gmtime(now)))).read().splitlines()[-1]

    def test_lag(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIn('GREEN', self.run_fast(tmp, 0))                                   # F1
            self.assertIn('RED', self.run_fast(tmp, 7200)); self.run_fast(tmp, 7200)          # F2
            al = open(os.path.join(tmp, 'out', 'ALERTS.tsv')).read(); self.assertIn('ALERT x', al)
            self.assertIn('ALERT x', open(os.path.join(tmp, 'board.txt')).read())
            self.assertTrue(os.path.exists(os.path.join(tmp, 'out', 'RESTART_REQUEST_x.json')))                          # F4 (V1.2.1)
            self.run_fast(tmp, 0); self.assertIn('RECOVERED x', open(os.path.join(tmp, 'out', 'ALERTS.tsv')).read())   # F3


if __name__ == '__main__':
    r = unittest.main(exit=False).result; print('FAST TESTS %s' % ('PASS' if r.wasSuccessful() else 'FAIL')); sys.exit(0 if r.wasSuccessful() else 1)
