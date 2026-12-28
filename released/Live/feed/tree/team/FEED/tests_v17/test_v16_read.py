"""T42 / T46 / T48 / T51 / E30 / E33 / E37 / T39 parts (FEED_SCOPE_ARCH_V1_7, B01, B05, B09, N01, R2-02): merge_key and the three read modes.
Fixture tests always run (temp dirs). Real-hour tests run only when FEED_ROOT points at the live record root (reading only)."""
import hashlib, os, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'code_v17_test'))
import pyarrow as pa, pyarrow.parquet as pq
import feed_v16_read as V

S = 10**9
T0 = 1764583200 * S                     # 2025-12-01 10:00:00Z
HOUR = '2025120110'


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def make_root(rows, refill_rows=(), marker=True, listed=True):
    root = tempfile.mkdtemp(); d = os.path.join(root, 'sealed', 'day=20251201', 'trade'); os.makedirs(d)
    def write(name, rs):
        t = pa.table({'symbol': [r[0] for r in rs], 'id': [r[1] for r in rs], 'feed_known_ns': [r[2] for r in rs]})
        p = os.path.join(d, name); pq.write_table(t, p); return p
    files = [write('hour=10.parquet', rows)]
    if refill_rows:
        files.append(write('hour=10.refill.1.parquet', refill_rows))
    if listed:
        with open(os.path.join(root, 'sealed', 'day=20251201', 'MANIFEST.tsv'), 'w') as f:
            f.write('stream\thour\tkind\tfile\tsha16\trows\n')
            for p in files:
                f.write('trade\t%s\tmain\tday=20251201/trade/%s\t%s\t0\n' % (HOUR, os.path.basename(p), sha16(p)))
    if marker:
        open(os.path.join(root, 'sealed', 'day=20251201', 'SEALED_%s.ok' % HOUR), 'w').write('2025-12-01T11:10:00Z\tabc\tall\n')
    return root, files


class Modes(unittest.TestCase):
    def test_e33_reconstruct_cutoff(self):
        root, _ = make_root([('BTCUSDT', 1, T0 + 4 * S), ('BTCUSDT', 2, T0 + 11 * S)])
        h, t = V.read_hour(root, HOUR, 'trade', mode='RECONSTRUCT', cutoff_ns=T0 + 10 * S)   # read long after the 11:10 seal
        self.assertEqual(t.column('id').to_pylist(), [1])
        h, t = V.read_hour(root, HOUR, 'trade', mode='RECONSTRUCT', cutoff_ns=T0 + 11 * S)
        self.assertEqual(t.column('id').to_pylist(), [1, 2])

    def test_grade_known_at(self):
        root, _ = make_root([('BTCUSDT', 1, T0 + 4 * S)])
        self.assertEqual(V.read_hour(root, HOUR, 'trade', mode='GRADE_KNOWN_AT', cutoff_ns=T0 + 10 * S).code, 'NOT_KNOWN_AT')
        self.assertEqual(V.read_hour(root, HOUR, 'trade', mode='GRADE_KNOWN_AT', cutoff_ns=T0 + 4200 * S).code, 'PROVISIONAL')

    def test_e30_refill_final_only(self):
        root, _ = make_root([('BTCUSDT', 1, T0 + 4 * S)], refill_rows=[('BTCUSDT', 7, T0 + 25 * 3600 * S)])
        h, t = V.read_hour(root, HOUR, 'trade', mode='RECONSTRUCT', cutoff_ns=T0 + 30 * 3600 * S)
        self.assertEqual(t.column('id').to_pylist(), [1])                       # refill never in RECONSTRUCT
        h, t = V.read_hour(root, HOUR, 'trade', mode='MODELLED')
        self.assertEqual(sorted(t.column('id').to_pylist()), [1, 7])
        self.assertEqual((h['clock_mode'], h['max_feed_known_ns']), ('MODELLED', T0 + 25 * 3600 * S))

    def test_absent_vs_corrupt(self):
        root, _ = make_root([('BTCUSDT', 1, T0)], marker=False, listed=False)
        self.assertEqual(V.read_hour(root, HOUR, 'trade', mode='MODELLED').code, 'NOT_SEALED')
        root, _ = make_root([('BTCUSDT', 1, T0)], marker=False)
        with self.assertRaises(V.FeedIntegrityError):
            V.read_hour(root, HOUR, 'trade', mode='MODELLED')                        # listed but no marker
        root, files = make_root([('BTCUSDT', 1, T0)])
        b = bytearray(open(files[0], 'rb').read()); b[20] ^= 1; open(files[0], 'wb').write(bytes(b))
        with self.assertRaises(V.FeedIntegrityError):
            V.read_hour(root, HOUR, 'trade', mode='RECONSTRUCT', cutoff_ns=T0 + S)
        root, files = make_root([('BTCUSDT', 1, T0)])
        os.rename(files[0], files[0] + '.gone')
        with self.assertRaises(V.FeedIntegrityError):
            V.read_hour(root, HOUR, 'trade', mode='MODELLED')

    def test_legacy_hour_refused(self):
        root = tempfile.mkdtemp(); d = os.path.join(root, 'sealed', 'day=20251201', 'trade'); os.makedirs(d)
        p = os.path.join(d, 'hour=10.parquet'); pq.write_table(pa.table({'symbol': ['X'], 'id': [1], 'recv_wall_ns': [T0]}), p)
        open(os.path.join(root, 'sealed', 'day=20251201', 'MANIFEST.tsv'), 'w').write(
            'stream\thour\tkind\tfile\tsha16\trows\ntrade\t%s\tmain\tday=20251201/trade/hour=10.parquet\t%s\t1\n' % (HOUR, sha16(p)))
        open(os.path.join(root, 'sealed', 'day=20251201', 'SEALED_%s.ok' % HOUR), 'w').write('2025-12-01T11:10:00Z\tx\n')
        self.assertEqual(V.read_hour(root, HOUR, 'trade', mode='RECONSTRUCT', cutoff_ns=T0 + S).code, 'NO_AVAILABILITY_CLOCK')


class Merge(unittest.TestCase):
    """V1.7 B05 closure: A receives at .000 but is stalled (declared at 60 s); B receives at .001 and declares at .200. A second world has
    A receive at .002 instead. The declared-only prefix at .200 is the same in both worlds, so the row must be too."""
    MS = 10**6

    def world(self, a_recv_ms, roles=('A', 'B')):
        ra, rb = roles
        return pa.table({'symbol': ['BTCUSDT'] * 3, 'id': [5, 5, 6],
                         'recv_wall_ns': [T0 + a_recv_ms * self.MS, T0 + 1 * self.MS, T0 + 2 * S], 'recv_mono_ns': [100, 101, 200],
                         'declared_ns': [T0 + 60 * S, T0 + 200 * self.MS, T0 + 2 * S + 10**8], 'role': [ra, rb, ra]})

    def live_at(self, t, now_ns):                           # what a declared-only reader can see at now_ns
        return t.filter(pa.compute.less_equal(t.column('declared_ns'), pa.scalar(now_ns, pa.int64())))

    def check(self, roles):
        rows = {}
        for a_ms in (0, 2):
            full = self.world(a_ms, roles)
            live, _ = V.merge_key(self.live_at(full, T0 + 200 * self.MS), ['symbol', 'id'])
            replay, twins = V.merge_key(full, ['symbol', 'id'])
            l = live.to_pylist()[0]; r = replay.to_pylist()[0]
            self.assertEqual(twins, 1)                                              # one emission per key, no duplicate
            for k in ('recv_wall_ns', 'feed_known_ns', 'first_declared_ns', 'role_first_declared'):
                self.assertEqual(l[k], r[k], k)                                     # live == replay for the decision row
            self.assertEqual((r['recv_wall_ns'], r['feed_known_ns'], r['role_first_declared']), (T0 + self.MS, T0 + 200 * self.MS, roles[1]))
            rows[a_ms] = r
        self.assertEqual(rows[0]['recv_wall_ns'], rows[2]['recv_wall_ns'])           # same visible prefix -> same row in both worlds
        self.assertEqual((rows[0]['min_recv_wall_ns_audit'], rows[2]['min_recv_wall_ns_audit']), (T0, T0 + self.MS))   # audit differs
        self.assertEqual((rows[0]['role_first_received_audit'], rows[0]['audit_known_ns']), (roles[0], T0 + 60 * S))

    def test_e37_stalled_first_receiver(self):
        self.check(('A', 'B'))

    def test_e37_roles_reversed(self):
        self.check(('B', 'A'))

    def test_audit_unknown_while_a_copy_is_undeclared(self):
        t = self.world(0); NEVER = 2**63 - 1
        t = t.set_column(t.column_names.index('declared_ns'), 'declared_ns', pa.array([NEVER, T0 + 200 * self.MS, T0 + 2 * S + 10**8], pa.int64()))
        r = V.merge_key(t, ['symbol', 'id'])[0].to_pylist()[0]
        self.assertEqual((r['feed_known_ns'], r['audit_known_ns']), (T0 + 200 * self.MS, NEVER))   # the sealer turns NEVER into null


def put_final(root, files, when='2025-12-02T18:05:00Z'):
    parts = {'day=20251201/trade/' + os.path.basename(p): sha16(p) for p in files}
    h = hashlib.sha256()
    for n, sh in sorted(parts.items()):
        h.update(('%s\t%s\n' % (n, sh)).encode())
    open(os.path.join(root, 'sealed', 'day=20251201', 'HOUR_FINAL_%s.ok' % HOUR), 'w').write(
        '%s\t%s\n' % (when, h.hexdigest()[:16]) + ''.join('%s\t%s\n' % kv for kv in sorted(parts.items())))


class Contract(unittest.TestCase):
    """V1.7 N01: the one reader signature, bound to every documented call (FEED 3.3/13, BUILD F5 and its FINAL call, SHARED 1)."""
    CALLS = [dict(mode='RECONSTRUCT', cutoff_ns=1), dict(mode='GRADE_KNOWN_AT', cutoff_ns=1), dict(mode='GRADE_KNOWN_AT', cutoff_ns=1, grade='FINAL'),
             dict(mode='MODELLED'), dict(mode='MODELLED', grade='FINAL'), dict(mode='RECONSTRUCT', cutoff_ns=1, window=('20251201', '20251201'))]

    def test_signature_binds(self):
        import inspect
        sig = inspect.signature(V.read_hour)
        self.assertEqual(list(sig.parameters), ['root', 'hour', 'stream', 'coins', 'columns', 'mode', 'cutoff_ns', 'grade', 'window'])
        for kw in self.CALLS:
            sig.bind('root', HOUR, 'trade', None, None, **kw)
        with self.assertRaises(TypeError):
            sig.bind('root', HOUR, 'trade', None, None, grade='FINAL', semantics='AS_KNOWN', cutoff_ns=1)   # the old BUILD call

    def test_absent_seal_all_modes(self):
        root, _ = make_root([('BTCUSDT', 1, T0)], marker=False, listed=False)
        for kw in self.CALLS:
            self.assertEqual(V.read_hour(root, HOUR, 'trade', **kw).code, 'NOT_SEALED', kw)

    def test_first_declaration_clock(self):              # receipt 6, declaration 11, cut 10: excluded; declaration exactly 10: included
        root, _ = make_root([('BTCUSDT', 1, T0 + 11 * S), ('BTCUSDT', 2, T0 + 10 * S)])
        h, t = V.read_hour(root, HOUR, 'trade', mode='RECONSTRUCT', cutoff_ns=T0 + 10 * S)
        self.assertEqual(t.column('id').to_pylist(), [2])

    def test_final_grade(self):
        root, files = make_root([('BTCUSDT', 1, T0 + 4 * S)], refill_rows=[('BTCUSDT', 7, T0 + 25 * 3600 * S)])
        self.assertEqual(V.read_hour(root, HOUR, 'trade', mode='MODELLED', grade='FINAL').code, 'NOT_FINAL')
        put_final(root, files)
        h, t = V.read_hour(root, HOUR, 'trade', mode='MODELLED', grade='FINAL')
        self.assertEqual(sorted(t.column('id').to_pylist()), [1, 7])
        fin_at = h['final_written_ns']
        self.assertEqual(V.read_hour(root, HOUR, 'trade', mode='GRADE_KNOWN_AT', cutoff_ns=fin_at - 1, grade='FINAL').code, 'NOT_KNOWN_AT')
        self.assertEqual(V.read_hour(root, HOUR, 'trade', mode='GRADE_KNOWN_AT', cutoff_ns=fin_at).code, 'FINAL')
        self.assertEqual(V.read_hour(root, HOUR, 'trade', mode='GRADE_KNOWN_AT', cutoff_ns=fin_at - 1).code, 'PROVISIONAL')
        with self.assertRaises(ValueError):
            V.read_hour(root, HOUR, 'trade', mode='RECONSTRUCT', cutoff_ns=fin_at, grade='FINAL')
        open(os.path.join(root, 'sealed', 'day=20251201', 'HOUR_FINAL_%s.ok' % HOUR), 'a').write('day=20251201/trade/x.parquet\tff\n')
        with self.assertRaises(V.FeedIntegrityError):
            V.read_hour(root, HOUR, 'trade', mode='MODELLED', grade='FINAL')            # snapshot sha16 no longer matches


class Window(unittest.TestCase):
    """V1.7 B09 closure (kit row 14) with a NoRead stub: no path of a day outside the caller's window is ever opened."""
    def opened(self, fn):
        import builtins
        seen = []; real_open = builtins.open; real_isfile = os.path.isfile
        def o(p, *a, **k): seen.append(str(p)); return real_open(p, *a, **k)
        def f(p): seen.append(str(p)); return real_isfile(p)
        builtins.open = o; os.path.isfile = f
        try: r = fn()
        finally: builtins.open = real_open; os.path.isfile = real_isfile
        return r, seen

    def test_in_window_neighbour_and_outside(self):
        hour23 = '2025120123'
        root = tempfile.mkdtemp(); d = os.path.join(root, 'sealed', 'day=20251201', 'trade'); os.makedirs(d)
        p = os.path.join(d, 'hour=23.parquet'); pq.write_table(pa.table({'symbol': ['X'], 'id': [1], 'feed_known_ns': [T0]}), p)
        open(os.path.join(root, 'sealed', 'day=20251201', 'MANIFEST.tsv'), 'w').write(
            'stream\thour\tkind\tfile\tsha16\trows\ntrade\t%s\tmain\tday=20251201/trade/hour=23.parquet\t%s\t1\n' % (hour23, sha16(p)))
        open(os.path.join(root, 'sealed', 'day=20251201', 'SEALED_%s.ok' % hour23), 'w').write('2025-12-02T00:10:00Z\tx\n')
        r, seen = self.opened(lambda: V.read_hour(root, hour23, 'trade', mode='MODELLED', window=('20251201', '20251202')))
        self.assertEqual(r[1].num_rows, 1)
        self.assertTrue(any('day=20251202' in x for x in seen))                         # the neighbour inside the window is read
        r, seen = self.opened(lambda: V.read_hour(root, hour23, 'trade', mode='MODELLED', window=('20251201', '20251201')))
        self.assertEqual(r.code, 'OUTSIDE_WINDOW')
        self.assertFalse(any('day=20251202' in x for x in seen), seen)                   # never opened
        r, seen = self.opened(lambda: V.read_hour(root, '2025120110', 'trade', mode='MODELLED', window=('20251202', '20251203')))
        self.assertEqual((r.code, [x for x in seen if 'sealed' in x]), ('OUTSIDE_WINDOW', []))


@unittest.skipUnless(os.environ.get('FEED_ROOT'), 'FEED_ROOT not set: real-hour checks skipped')
class RealHours(unittest.TestCase):
    """reading only, on the live record root: MODELLED returns exactly the MANIFEST rows; RECONSTRUCT refuses a legacy hour."""
    HOURS = [('2026102510', 'aggTrade'), ('2026102510', 'topLongShort'), ('2026102523', 'trade')]

    def test_modelled_matches_manifest(self):
        root = os.environ['FEED_ROOT']
        for hour, stream in self.HOURS:
            h, t = V.read_hour(root, hour, stream, mode='MODELLED', columns=['symbol'] if stream != 'dvol' else None)
            self.assertEqual(t.num_rows, sum(int(r['rows']) for r in V.manifest_rows(root, hour, stream)), (hour, stream, h['files']))

    def test_reconstruct_refuses_legacy(self):
        root = os.environ['FEED_ROOT']
        r = V.read_hour(root, '2026102510', 'aggTrade', mode='RECONSTRUCT', cutoff_ns=2 * 10**18)
        self.assertEqual(r.code, 'NO_AVAILABILITY_CLOCK')


if __name__ == '__main__':
    unittest.main()
