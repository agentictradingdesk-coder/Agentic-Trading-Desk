"""tests of the A/B split in two processes (TEST2 for LIVE4's ask 15:48:37Z, taken over from TEST1; DESIGN_FEED_AB_SPLIT_V1 89983212 sec 4
+ LAB1 PASS 14:15:45Z MUSTs 1-3 and SHOULDs). Written FIRST: they FAIL on today's code. Unit tests on real segments of SegmentWriter with a
fake clock (seconds); the process tests (SIGSTOP A, B killed, restarts, RSS) are test_feed_v2_absplit_proc.py.
CONTRACT asked of the code (names LIVE4 may change by one line here; the meaning stays):
  feed_v2_main.plan(settings, role=None|'a'|'b'): None = today's list; 'a' = every connection except the B halves of the AB streams;
      'b' = only those B halves (AGG*B, TRD*B, FORCEB). a + b = today's list, disjoint.
  feed_v2_segment.SegmentWriter(..., role='a'|'b'): 'a' (default) names parts <stream>.r<k>.arrow as today; 'b' names <stream>.b.r<k>.arrow
      (+ <stream>.b.r<k>.fsync.tsv) in the same hour folder: one writer per FILE.
  feed_v2_read.live_parts(root, hour, stream, role='a'): today's A parts; role='b' the B parts.
  feed_v2_read.read_live_hour(root, hour, stream): A and B parts MERGED by the block key: one row per key, the FIRST arrival kept (min
      recv_mono_ns; its conn, recv_wall_ns, frame_seq, raw), other_recv_mono_ns = the other copy's recv_mono_ns; each part read only to its
      last declared batch (a torn B tail is never read).
  feed_v2_read.new_ab_state() / follow_ab(root, hour, stream, state) -> pyarrow Table of the rows declared since the last call, each key
      once, at its first arrival from either part, never waiting for the other process (LAB1 MUST 2); state['keys'] (the dedupe key set) is
      bounded BY TIME like dedupe (LAB1 17:21:42Z MUST): a key whose recv_mono_ns is more than 120 s older than the newest row seen is
      dropped, so an hour of trades never holds every key of the hour.
  feed_v2_seal.seal_hour(root, stream, H, settings_json, code_sha16, spill_dir, now_ns=None, ab_wait_s=120): merges A and B parts; the
      sealed main file of a split hour equals (sha16) the one sealed from today's in-process merged parts. LAB1 MUST 1: when one role's
      watermark (its parts' last fsync wall_ns) has not passed the hour's cutoff, it waits (returns {'wait': 'B' or 'A', 'main': None}, no
      file) until now_ns >= cutoff + ab_wait_s, then seals on the other role alone and returns out['absent'] = 'B' (or 'A') with a mark
      of kind B_ABSENT (or A_ABSENT) in the marks file (read_marks).
  launchd: com.volat.feed_v2.plist and com.volat.feed_v2_b.plist both ProcessType Interactive with the same Nice (LAB1 MUST 3)."""
import hashlib, json, os, plistlib, sys, tempfile, unittest
sys.path.insert(0, os.environ.get('FEED_CODE') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))   # FEED_CODE: a wip build
import pyarrow as pa
import feed_v2_blocks as B, feed_v2_segment as S, feed_v2_read as R, feed_v2_seal as SE, feed_v2_main as MN, feed_v2_dedupe as D

FEED = os.environ.get('FEED_ROOT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')   # FEED_ROOT: the wip folder (its launchd/)
H10 = 1792663200 * 10**9             # 2026-10-22T10:00:00Z in ns
HOUR = '2026102210'
T_MS = 1792663200 * 1000 + 600 * 1000  # trades at 10:10Z


class Clock(object):
    def __init__(self, ns=H10 + 600 * 10**9): self.m = 0.0; self.ns = ns
    def mono(self): return self.m
    def wall(self): return self.ns
    def step(self, s): self.m = round(self.m + s, 6); self.ns += int(round(s * 1e9))


def trade(t, conn, mono, wall, sym='BTCUSDT'):
    r = B.parse('trade', '{"e":"trade","E":%d,"s":"%s","t":%d,"p":"1.5","q":"2","T":%d,"m":false}' % (T_MS + t, sym, t, T_MS + t))[0]
    r.update({'recv_wall_ns': wall, 'recv_mono_ns': mono, 'conn': conn, 'frame_seq': t, 'other_recv_mono_ns': None, 'arrival_seq': t,
              'write_wall_ns': None, 'src': 'ws', 'raw': ('%s:%d' % (conn, t)).encode(), 'req_sent_ns': None, 'used_weight': None})
    return r


def write_parts(root, rows_by_role, end_wall_ns=None):
    """rows of each role through its own SegmentWriter (fake clock, one row per 10 ms), closed whole; returns the clock"""
    out = {}
    for role, rows in rows_by_role.items():
        c = Clock(); kw = {} if role is None else {'role': role}
        w = S.SegmentWriter(root, 'trade', clock_ns=c.wall, mono=c.mono, fsync=lambda fd: None, **kw)
        for r in sorted(rows, key=lambda x: x['recv_wall_ns']):
            c.ns = max(c.ns, r['recv_wall_ns']); w.add(dict(r)); c.step(0.01); w.tick()
        if end_wall_ns is not None:
            while c.ns < end_wall_ns:
                c.step(1.0); w.tick()
        w.close(); out[role] = c
    return out


def plant(n=300, seed=7):
    """A and B copies of n trade ids: A misses ids % 37 == 0, B misses ids % 41 == 0; B arrives first on odd ids"""
    import random
    rnd = random.Random(seed); A = []; Bs = []; base_wall = H10 + 600 * 10**9
    for t in range(1, n + 1):
        ma = t * 1000 + (300 if t % 2 else 0); mb = t * 1000 + (0 if t % 2 else 300) + rnd.randint(0, 50)
        if t % 37: A.append(trade(t, 'TRD1A', ma, base_wall + ma * 1000))
        if t % 41: Bs.append(trade(t, 'TRD1B', mb, base_wall + mb * 1000))
    return A, Bs


def in_process(A, Bs):
    """today's in-process merge of the same arrivals (feed_v2_dedupe.Merge, first arrival)"""
    m = D.Merge('trade'); kept = []
    for r in sorted([dict(x) for x in A + Bs], key=lambda x: x['recv_mono_ns']):
        k = m.offer(r)
        if k is not None: kept.append(k)
    return kept


class Plan(unittest.TestCase):
    def test_roles_split_today_plan(self):
        s = dict(ws_base='ws://x', symbols=['BTCUSDT', 'ETHUSDT', 'SOLUSDT'], ws_streams=['aggTrade', 'trade', 'forceOrder', 'depth', 'markPrice'],
                 chunks={'aggTrade': 20, 'trade': 20, 'depth': 20, 'markPrice': 20})
        all_ = [c[0] for c in MN.plan(s)]; a = [c[0] for c in MN.plan(s, role='a')]; b = [c[0] for c in MN.plan(s, role='b')]
        self.assertEqual(sorted(a + b), sorted(all_)); self.assertFalse(set(a) & set(b))
        self.assertTrue(b and all(n.endswith('B') and n[:3] in ('AGG', 'TRD', 'FOR') for n in b))
        self.assertTrue(any(n.startswith('DEP') for n in a) and not any(n.startswith('DEP') for n in b))


class Parts(unittest.TestCase):
    def test_b_writer_names_its_own_parts(self):
        d = tempfile.mkdtemp(prefix='ab_'); write_parts(d, {'a': [trade(1, 'TRD1A', 1, H10 + 600 * 10**9)], 'b': [trade(1, 'TRD1B', 2, H10 + 600 * 10**9)]})
        names = sorted(os.listdir(os.path.join(d, 'live', 'hour=%s' % HOUR)))
        self.assertIn('trade.r1.arrow', names); self.assertIn('trade.b.r1.arrow', names); self.assertIn('trade.b.r1.fsync.tsv', names)
        self.assertEqual([os.path.basename(p) for p in R.live_parts(d, HOUR, 'trade')], ['trade.r1.arrow'])
        self.assertEqual([os.path.basename(p) for p in R.live_parts(d, HOUR, 'trade', role='b')], ['trade.b.r1.arrow'])


class MergeOnRead(unittest.TestCase):
    def test_equals_in_process_merge(self):
        A, Bs = plant(); d = tempfile.mkdtemp(prefix='ab_'); write_parts(d, {'a': A, 'b': Bs})
        t, _ = R.read_live_hour(d, HOUR, 'trade')
        want = {r['t']: r for r in in_process(A, Bs)}
        got = {r['t']: r for r in t.to_pylist()}
        self.assertEqual(sorted(got), sorted(want))                           # every id once: only-A, only-B and both
        for k, w in want.items():
            g = got[k]
            self.assertEqual((g['conn'], g['recv_mono_ns'], g['other_recv_mono_ns']), (w['conn'], w['recv_mono_ns'], w['other_recv_mono_ns']), k)

    def test_row_only_in_b_appears_once(self):
        d = tempfile.mkdtemp(prefix='ab_'); w0 = H10 + 600 * 10**9
        write_parts(d, {'a': [trade(1, 'TRD1A', 10, w0)], 'b': [trade(1, 'TRD1B', 5, w0), trade(2, 'TRD1B', 20, w0 + 10**7)]})
        t, _ = R.read_live_hour(d, HOUR, 'trade'); rows = sorted(t.to_pylist(), key=lambda r: r['t'])
        self.assertEqual([r['t'] for r in rows], [1, 2])
        self.assertEqual((rows[0]['conn'], rows[0]['other_recv_mono_ns']), ('TRD1B', 10)); self.assertEqual(rows[1]['conn'], 'TRD1B')

    def test_torn_b_part_read_to_its_last_declared_batch(self):
        A, Bs = plant(60); d = tempfile.mkdtemp(prefix='ab_'); write_parts(d, {'a': A, 'b': Bs})
        p = os.path.join(d, 'live', 'hour=%s' % HOUR, 'trade.b.r1.arrow')
        with open(p, 'ab') as f:
            f.write(b'\x07' * 333)                                           # a crash mid-batch after the last declared one
        t, _ = R.read_live_hour(d, HOUR, 'trade')
        self.assertEqual(sorted(r['t'] for r in t.to_pylist()), sorted({r['t'] for r in in_process(A, Bs)}))


class Follow(unittest.TestCase):
    def test_each_row_once_at_first_arrival_never_waiting(self):
        A, Bs = plant(120); d = tempfile.mkdtemp(prefix='ab_')
        write_parts(d, {'b': Bs})                                            # B first; A has written nothing yet
        st = R.new_ab_state(); got = R.follow_ab(d, HOUR, 'trade', st)
        first = sorted(got.column('t').to_pylist())
        self.assertEqual(first, sorted(r['t'] for r in Bs))                  # emitted from B alone, not waiting for A
        write_parts(d, {'a': A})
        more = R.follow_ab(d, HOUR, 'trade', st).column('t').to_pylist()
        self.assertEqual(sorted(first + more), sorted({r['t'] for r in A + Bs}))   # each key once over both calls
        self.assertFalse(set(first) & set(more))

    def test_key_set_bounded_by_time_over_an_hour(self):
        """1 h of planted trades at 10 a second on A and B (36,000 ids), followed minute by minute: the key set stays under 120 s of keys"""
        d = tempfile.mkdtemp(prefix='ab_'); w0 = H10; st = R.new_ab_state(); peak = 0; seen = 0
        for minute in range(60):
            A = []; Bs = []
            for k in range(600):
                t = minute * 600 + k + 1; mono = (minute * 60 + k / 10.0) * 10**9
                A.append(trade(t, 'TRD1A', int(mono + 2e7), w0 + int(mono + 2e7))); Bs.append(trade(t, 'TRD1B', int(mono), w0 + int(mono)))
            write_parts(d, {'a': A, 'b': Bs})
            got = R.follow_ab(d, '2026102210', 'trade', st); seen += got.num_rows; peak = max(peak, len(st['keys']))
        self.assertEqual(seen, 36000)                                         # each id once
        self.assertLessEqual(peak, 1300 + 600)                                # 120 s x 10 a second, plus one minute's batch


SET = json.dumps({'test': 'absplit'}, sort_keys=True)


def sealed_sha(d, **kw):
    out = SE.seal_hour(d, 'trade', HOUR, SET, '0' * 16, os.path.join(d, 'spill'), **kw)
    return out, (hashlib.sha256(open(out['main'], 'rb').read()).hexdigest()[:16] if out.get('main') else None)


class Seal(unittest.TestCase):
    def test_split_equals_unsplit(self):
        A, Bs = plant(); late = SE.cutoff_ns(HOUR) + 10**9
        one = tempfile.mkdtemp(prefix='ab1_'); write_parts(one, {None: in_process(A, Bs)}, end_wall_ns=late)
        two = tempfile.mkdtemp(prefix='ab2_'); write_parts(two, {'a': A, 'b': Bs}, end_wall_ns=late)
        o1, s1 = sealed_sha(one); o2, s2 = sealed_sha(two, now_ns=late)
        self.assertEqual(o1['rows'], o2['rows']); self.assertIsNotNone(s1)
        # LAB1 17:21:42Z ruling: write_wall_ns is the writing process's own clock (it differs by design); EVERY other column equal (by
        # sha16 of the sorted table without it), and write_wall_ns >= recv_wall_ns on every row of the split hour
        import pyarrow.parquet as pq
        t1, t2 = pq.read_table(o1['main']), pq.read_table(o2['main'])
        self.assertEqual(t1.schema, t2.schema)
        def body(t):
            t = t.drop_columns(['write_wall_ns']).sort_by([('symbol', 'ascending'), ('t', 'ascending')])
            return hashlib.sha256(json.dumps(t.to_pylist(), sort_keys=True, default=lambda v: v.hex() if isinstance(v, bytes) else str(v)).encode()).hexdigest()[:16]
        self.assertEqual(body(t1), body(t2))
        w, r = t2.column('write_wall_ns').to_pylist(), t2.column('recv_wall_ns').to_pylist()
        self.assertTrue(all(a is not None and a >= b for a, b in zip(w, r)))

    def test_dead_b_waits_then_seals_on_a_alone_named(self):
        A, Bs = plant(); cut = SE.cutoff_ns(HOUR)
        d = tempfile.mkdtemp(prefix='ab_'); write_parts(d, {'a': A}, end_wall_ns=cut + 10**9); write_parts(d, {'b': Bs})   # B stopped early
        o, _ = sealed_sha(d, now_ns=cut + 60 * 10**9)
        self.assertEqual(o.get('wait'), 'B'); self.assertIsNone(o.get('main'))
        o, s = sealed_sha(d, now_ns=cut + 121 * 10**9)
        self.assertEqual(o.get('absent'), 'B'); self.assertIsNotNone(s)
        kinds = [m.get('kind') for m in R.read_marks(d, HOUR[:8])]
        self.assertIn('B_ABSENT', kinds)

    def test_dead_a_named_too(self):
        A, Bs = plant(); cut = SE.cutoff_ns(HOUR)
        d = tempfile.mkdtemp(prefix='ab_'); write_parts(d, {'b': Bs}, end_wall_ns=cut + 10**9); write_parts(d, {'a': A})
        o, s = sealed_sha(d, now_ns=cut + 121 * 10**9)
        self.assertEqual(o.get('absent'), 'A'); self.assertIn('A_ABSENT', [m.get('kind') for m in R.read_marks(d, HOUR[:8])])


class Plists(unittest.TestCase):
    def test_both_interactive_same_nice(self):
        L = os.path.join(FEED, 'launchd'); a = os.path.join(L, 'com.volat.feed_v2.plist'); b = os.path.join(L, 'com.volat.feed_v2_b.plist')
        self.assertTrue(os.path.exists(b), 'com.volat.feed_v2_b.plist missing')
        pa_, pb = plistlib.load(open(a, 'rb')), plistlib.load(open(b, 'rb'))
        self.assertEqual((pa_.get('ProcessType'), pb.get('ProcessType')), ('Interactive', 'Interactive'))
        self.assertEqual(pa_.get('Nice'), pb.get('Nice'))
        self.assertIn('b', ' '.join(pb.get('ProgramArguments', [])).split('--role')[-1][:4])


if __name__ == '__main__':
    unittest.main()
