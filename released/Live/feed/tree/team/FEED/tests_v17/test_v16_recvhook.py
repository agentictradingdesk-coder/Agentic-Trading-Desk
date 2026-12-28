"""V1_7 s5.4 B07: the recorder-side histogram hook. Stdlib tests always; the RouterV16 tests need the signed feed_v2_recv (pyarrow) and
are skipped without it (run them on the Mac's feed python)."""
import inspect, json, os, re, shutil, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'code_v17_test'))
sys.path.insert(1, os.environ.get('FEED_SIGNED_CODE', os.path.join(HERE, '..', 'code')))
import feed_v16_recvhook as K, feed_v16_recvp99 as RP

H10 = 1793008800 * 10**9            # 2026-10-26 10:00:00Z
MS = 10**6
try:
    import feed_v2_recv as V
except ImportError:
    V = None


class Hook(unittest.TestCase):
    def setUp(self): self.d = tempfile.mkdtemp(prefix='rh16_'); self.k = K.RecvHook(self.d, 'FEED-A', epoch='e1', clock_ns=lambda: H10 + 5)
    def tearDown(self): shutil.rmtree(self.d)

    def test_hour_label(self): self.assertEqual(K.hour_label(H10 + 5), '2026102610')

    def test_counts_and_part(self):
        for d in (100, 200, 900): self.k.observe('aggTrade', H10 + 10 * 1000 * MS, (H10 + 10 * 1000 * MS) // MS - d)
        self.k.observe('aggTrade', H10 + 3599 * 1000 * MS, None)                         # no event time: not counted
        self.k.observe('hl_ctx', H10 + 1000 * MS, H10 // MS)                              # no event time by design: not counted
        self.assertEqual(self.k.flush(H10 + 3600 * 10**9 + 1 * 10**9), [])                # 1 s after the end: inside the grace
        (hh, path, sha), = self.k.flush(H10 + 3600 * 10**9 + 2 * 10**9)
        self.assertEqual((hh, os.path.basename(path)), ('2026102610', 'RECV_HIST_2026102610.FEED-A.e1.bin'))
        hs, sha2 = RP.read_part(path)
        self.assertEqual((sha2, hs['aggTrade'].rows, hs['aggTrade'].p99_ms(), sorted(hs), self.k.no_event), (sha, 3, 901, ['aggTrade'], 1))

    def test_receipt_hour_and_late(self):
        self.k.observe('trade', H10 - 1, (H10 - 5 * 1000 * MS) // MS)                     # received 09:59:59.999...: hour 09
        self.k.observe('trade', H10, (H10 - 5 * 1000 * MS) // MS)                         # received 10:00:00: hour 10
        got = self.k.flush(H10 + 3 * 10**9)
        self.assertEqual([g[0] for g in got], ['2026102609'])
        self.k.observe('trade', H10 - 2, H10 // MS - 1)                                   # a row of the written hour: late, never written
        self.assertEqual(self.k.late_rows, 1)
        self.assertEqual([g[0] for g in self.k.flush(H10 + 3600 * 10**9 + 2 * 10**9)], ['2026102610'])
        hs, _ = RP.read_part(os.path.join(self.d, 'RECV_HIST_2026102609.FEED-A.e1.bin'))
        self.assertEqual(hs['trade'].rows, 1)

    def test_v17_epochs_zero_part_close_and_crash(self):
        self.assertTrue(os.path.exists(os.path.join(self.d, 'RECV_EPOCH_2026102610.FEED-A.e1.start')))   # written at start
        (hh, p, _), = self.k.tick(H10 + 3600 * 10**9 + 2 * 10**9)                        # saw nothing: zero-row part, still written
        self.assertEqual((hh, RP.read_part(p)[0]), ('2026102610', {}))
        self.assertTrue(os.path.exists(os.path.join(self.d, 'RECV_EPOCH_2026102611.FEED-A.e1.start')))   # next hour started
        k2 = K.RecvHook(self.d, 'FEED-A', epoch='e2', clock_ns=lambda: H10 + 3600 * 10**9 + 600 * 10**9)  # a second run in hour 11
        k2.observe('trade', H10 + 3700 * 10**9, (H10 + 3700 * 10**9) // MS - 500)
        exp, parts = RP.contributions(self.d, '2026102611')
        self.assertEqual((sorted(exp), sorted(parts)), ([('FEED-A', 'e1'), ('FEED-A', 'e2')], []))
        k2.close(H10 + 3800 * 10**9)                                                       # e2 stops cleanly: its part now
        exp, parts = RP.contributions(self.d, '2026102611')
        self.assertEqual(sorted(parts), [('FEED-A', 'e2')])                               # e1 never wrote hour 11 (a crash): incomplete
        self.assertEqual(k2.tick(H10 + 7300 * 10**9), [])                                  # closed hours are never written twice

    def test_v17_clock_step_on_the_wall_statistic(self):
        self.k.observe('trade', H10 + 10 * 1000 * MS + 2 * 10**9, (H10 + 10 * 1000 * MS) // MS - 500)    # +2 s step: 2,500 ms
        self.k.observe('markPrice', H10 + 10 * 1000 * MS - 2 * 10**9, (H10 + 10 * 1000 * MS) // MS - 500)  # -2 s step: -1,500 ms
        hs = self.k.hours[H10]
        self.assertEqual((hs['trade'].p99_ms(), hs['markPrice'].p99_ms(), hs['markPrice'].c[0], hs['markPrice'].censored()), (2501, 0, 1, 'LOW'))


@unittest.skipIf(V is None, 'signed feed_v2_recv (pyarrow) not importable here')
class Router(unittest.TestCase):
    def test_twin_body_equals_signed_plus_one_line(self):
        def norm(src):
            body = src.split('def _route', 1)[1]
            lines = [re.sub(r'\b(V|self\.V)\.', '', l).strip() for l in body.split('\n')]
            return [l for l in lines if l and 'V16: the ONE added line' not in l and not l.startswith('return RouterV16')]
        hook = K.RecvHook(tempfile.mkdtemp(prefix='rh16_'), 'T')
        twin = inspect.getsource(K.router_v16(V, hook)._route); signed = inspect.getsource(V.Router._route)
        self.assertEqual(norm(twin), norm(signed))

    def test_both_copies_counted_one_written(self):
        hook = K.RecvHook(tempfile.mkdtemp(prefix='rh16_'), 'T'); out = []
        R = K.router_v16(V, hook)(lambda s, r: out.append((s, r)))
        f = {'e': 'aggTrade', 'E': H10 // MS + 1000, 's': 'BTCUSDT', 'a': 7, 'p': '65000.10', 'q': '0.010', 'f': 1, 'l': 1, 'T': H10 // MS + 999, 'm': False}
        text = json.dumps({'stream': 'btcusdt@aggTrade', 'data': f})
        R.route('TRD1A', text, H10 + 1500 * MS, 1, 1); R.route('TRD1B', text, H10 + 1700 * MS, 2, 1)
        self.assertEqual(len([o for o in out if o[0] == 'aggTrade']), 1)                  # the merge keeps one
        hs = hook.hours[H10]['aggTrade']
        self.assertEqual((hs.rows, hs.p99_ms()), (2, 701))                                # 500 ms and 700 ms after E: both copies


if __name__ == '__main__':
    unittest.main()
