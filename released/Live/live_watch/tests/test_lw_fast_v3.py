"""V1.2.5: (B4) an hour with BOTH a stale text file (the switch to binary only) and a fresh sidecar -> GREEN from the binary.
V1.2.4 planted test of code/lw_fast_v3.py: an export with NO text file, only the typed binary's sidecar (live_inputs V0_14_2): (B1) fresh ->
GREEN with 'binary' in the line; (B2) rows published 2 h late -> RED; (B3) a code filter that is not in the sidecar -> RED 'no row'."""
import json, os, sys, tempfile, time, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'code'))
import lw_fast_v3 as F


def write_sidecar(root, now, lag_s):
    g = time.gmtime(now); d = os.path.join(root, 'day=%s' % time.strftime('%Y%m%d', g)); os.makedirs(d, exist_ok=True)
    a = int((now - lag_s) // 60 * 60 * 1e6); l = 2.0 if lag_s < 600 else lag_s
    j = dict(as_of_us=a, written_us=int(now * 1e6), codes={'C13.S05': dict(as_of_us=a, rows=2, nonempty=2, lag_p50_s=l, lag_max_s=l)})
    json.dump(j, open(os.path.join(d, 'export_%s.r20261127T100000_1.last.json' % time.strftime('%H', g)), 'w'))


class T(unittest.TestCase):
    def run_fast(self, tmp, lag, codes='C13.S05'):
        now = time.time(); write_sidecar(os.path.join(tmp, 'exp'), now, lag); env = os.path.join(tmp, 's.env')
        open(env, 'w').write('OUT=%s\nBOARD=\nNOTIFY=\nRESTART_AFTER=0\nFAST=x|%s|%s|30|120\n' % (os.path.join(tmp, 'out'), os.path.join(tmp, 'exp'), codes))
        F.main([env]); return open(os.path.join(tmp, 'out', 'FAST_%s.tsv' % time.strftime('%Y%m%d', time.gmtime(now)))).read().splitlines()[-1]

    def test_binary(self):
        with tempfile.TemporaryDirectory() as tmp:
            l = self.run_fast(tmp, 0); self.assertIn('GREEN', l); self.assertIn('binary', l)      # B1
            self.assertIn('RED', self.run_fast(tmp, 7200))                                      # B2
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIn('no row', self.run_fast(tmp, 0, codes='E9.S99'))                       # B3
        with tempfile.TemporaryDirectory() as tmp:                                              # B4
            now = time.time(); g = time.gmtime(now); d = os.path.join(tmp, 'exp', 'day=%s' % time.strftime('%Y%m%d', g)); os.makedirs(d)
            a = int((now - 1500) // 60 * 60 * 1e6)
            open(os.path.join(d, 'export_%s.tsv' % time.strftime('%H', g)), 'w').write('C13.S05\tBTC\t%d\t%d\t1.0\t0\t0\t\n' % (a, a + 2_000_000))
            l = self.run_fast(tmp, 0); self.assertIn('GREEN', l); self.assertIn('binary', l)


if __name__ == '__main__':
    r = unittest.main(exit=False, verbosity=0).result; print('FAST V3 TESTS', 'PASS' if r.wasSuccessful() else 'FAIL'); sys.exit(0 if r.wasSuccessful() else 1)
