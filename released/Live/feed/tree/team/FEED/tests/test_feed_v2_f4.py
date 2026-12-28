"""tests of F4, the fsync log's 4th column oldest_held_ns (LIVE4, 22 Oct 2026; LAB1 MUST 14:25:07Z, BUILD2 F4: 22 rows of a 60 s stall came out
behind the watermark; LAB1 15:30:27Z: wm = last fsync wall - batch_s, capped below the oldest receive time still held). A row received
before an fsync line's wall_ns is declared by it, or its receive time is at or above the line's 4th column: held by a thread (Held), in the
writers' queue, in the spool (buffer, chunks, a previous run's leftovers) or in the SegmentWriter's buffer. Also the earlier-twin case (MUST 8
moves a queued row's receive time back) and the follower: follow_declared reads 3- and 4-column logs and caps wm. Seconds; no network."""
import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import feed_v2_blocks as B, feed_v2_segment as S, feed_v2_read as R, feed_v2_recv as V, feed_v2_dedupe as D
H10 = 1792663200 * 10**9            # 2026-10-22T10:00:00Z in ns
MS = 10**6


class Clock(object):
    def __init__(self): self.m = 0.0; self.ns = H10
    def mono(self): return self.m
    def wall(self): return self.ns
    def step(self, s): self.m = round(self.m + s, 6); self.ns += int(round(s * 1e9))


def row(i, ns, conn='A', mono=None):
    r = B.parse('aggTrade', '{"e":"aggTrade","E":1,"s":"BTCUSDT","a":%d,"p":"1.5","q":"2","f":1,"l":1,"T":1,"m":false}' % i)[0]
    r.update({'recv_wall_ns': ns, 'recv_mono_ns': i if mono is None else mono, 'conn': conn, 'frame_seq': i, 'other_recv_mono_ns': None,
              'arrival_seq': i, 'write_wall_ns': None, 'src': 'ws', 'raw': b'x'})
    return r


def log_lines(w):
    p = w.files[-1][:-len('.arrow')] + '.fsync.tsv'
    with open(p) as f: return [l.split('\t') for l in f.read().splitlines()[1:]]


class Rig(object):
    """Writers on a fake clock (the Held's clock = the fsync wall), never started: the test is the writer thread (_drain_once)."""
    def __init__(self, caps=None, root=None):
        self.c = Clock(); self.root = root or tempfile.mkdtemp(); self.held = V.Held(clock_ns=self.c.wall)
        self.wr = V.Writers(self.root, ['aggTrade'], caps=caps, held=self.held,
                            seg_kw={'mono': self.c.mono, 'clock_ns': self.c.wall, 'fsync': lambda fd: None})
        self.w = self.wr.w['aggTrade']

    def drain(self): self.wr._drain_once(timeout=0)
    def fsync(self):
        """one fsync line now (the writer's 1 s heartbeat), after a drain."""
        self.c.step(1.0); self.drain()
        return log_lines(self.w)[-1]


class Column(unittest.TestCase):
    def test_header_and_empty_when_nothing_held(self):
        g = Rig(); g.wr.put('aggTrade', row(1, H10 + 5)); g.c.step(0.2); g.drain()          # batch written, file open
        ln = g.fsync()
        self.assertEqual(open(g.w.files[0][:-len('.arrow')] + '.fsync.tsv').readline().rstrip('\n').split('\t')[-1], 'oldest_held_ns')
        self.assertEqual(ln[1:], ['1', '1', ''])

    def test_row_in_queue(self):
        g = Rig(); g.wr.put('aggTrade', row(1, H10 + 5)); g.c.step(0.2); g.drain(); g.fsync()
        g.wr.put('aggTrade', row(2, H10 + 7 * MS))                                          # queued, the writer not yet run
        wall, oldest = g.wr.oldest_held('aggTrade')
        self.assertEqual(oldest, H10 + 7 * MS)
        self.assertEqual(wall, g.c.wall())

    def test_row_in_buffer(self):
        g = Rig(); g.wr.put('aggTrade', row(1, H10 + 5)); g.c.step(0.2); g.drain()
        g.w.batch_s = 10.0                                                                  # keep the next row in the buffer
        g.wr.put('aggTrade', row(2, H10 + 9 * MS))
        ln = g.fsync()
        self.assertEqual(ln[1:], ['1', '1', str(H10 + 9 * MS)])

    def test_row_held_by_a_thread(self):
        g = Rig(); g.wr.put('aggTrade', row(1, H10 + 5)); g.c.step(0.2); g.drain()
        t = g.held.stamp('TRD1')
        ln = g.fsync()
        self.assertEqual(int(ln[3]), t)
        g.held.release('TRD1'); ln = g.fsync()
        self.assertEqual(ln[3], '')

    def test_row_in_spool_buffer_and_chunk(self):
        g = Rig(caps={'aggTrade': 1}); g.wr.put('aggTrade', row(1, H10 + 5)); g.c.step(0.2); g.drain()
        g.wr.put('aggTrade', row(2, H10 + 3 * MS))                                          # queued (cap 1)
        g.wr.put('aggTrade', row(3, H10 + 4 * MS))                                          # spooled (queue full)
        self.assertEqual(g.wr.oldest_held('aggTrade')[1], H10 + 3 * MS)
        sp = g.wr.spools['aggTrade']
        self.assertEqual(sp.oldest(), H10 + 4 * MS)
        sp.flush()                                                                          # buffer -> chunk file
        self.assertEqual(sp.oldest(), H10 + 4 * MS)
        g.c.step(0.2); g.drain(); g.c.step(0.2); g.drain()
        self.assertIsNone(sp.oldest())
        self.assertIsNone(g.wr.oldest_held('aggTrade')[1])


class Spool(unittest.TestCase):
    def test_leftovers_numbered_after_read_and_drained_at_start(self):
        root = tempfile.mkdtemp()
        sp = V.Spool(root, 'aggTrade', chunk_rows=2)
        for i, ns in enumerate([H10 + 8 * MS, H10 + 6 * MS, H10 + 9 * MS, H10 + 7 * MS]): sp.add(row(i + 1, ns))
        self.assertEqual(sp.chunks(), ['000000000001.arrow', '000000000002.arrow'])
        sp2 = V.Spool(root, 'aggTrade', chunk_rows=1)                                      # a new run on the same folder
        self.assertEqual(sp2.oldest(), H10 + 6 * MS)                                        # leftovers are held rows
        sp2.add(row(9, H10 + 20 * MS))                                                      # chunk 3: no name collision
        self.assertEqual(sp2.chunks(), ['000000000001.arrow', '000000000002.arrow', '000000000003.arrow'])
        g = Rig(root=root)                                                                  # Writers opens the leftover spool at start
        self.assertIn('aggTrade', g.wr.spools)
        self.assertEqual(g.wr.oldest_held('aggTrade')[1], H10 + 6 * MS)
        g.drain()
        self.assertEqual(g.wr.spools['aggTrade'].chunks(), [])
        self.assertEqual(g.wr.stats['unspooled_aggTrade'], 5)


class EarlierTwin(unittest.TestCase):
    def test_queued_kept_row_takes_an_earlier_time(self):
        g = Rig(); g.wr.put('aggTrade', row(1, H10 + 5)); g.c.step(0.2); g.drain()
        m = D.Merge('aggTrade'); m.on_earlier = g.wr.lower; g.wr.merges = {'aggTrade': m}
        a = row(2, H10 + 10 * MS, conn='A', mono=500)
        self.assertIs(m.offer(a), a); g.wr.put('aggTrade', a)
        self.assertIsNone(m.offer(row(2, H10 + 4 * MS, conn='B', mono=400)))               # routed second, received first
        self.assertEqual(a['recv_wall_ns'], H10 + 4 * MS)
        self.assertEqual(g.wr.oldest_held('aggTrade')[1], H10 + 4 * MS)
        g.w.batch_s = 10.0; ln = g.fsync()                                                  # popped into the buffer: read there
        self.assertEqual(ln[3], str(H10 + 4 * MS))
        self.assertEqual(g.wr.lowered['aggTrade'], [])


class Follow(unittest.TestCase):
    def write_log(self, text):
        root = tempfile.mkdtemp(); p = os.path.join(root, 'aggTrade.r1.arrow'); open(p, 'wb').close()
        with open(p[:-len('.arrow')] + '.fsync.tsv', 'w') as f: f.write(text)
        return p

    def test_three_column_log_reads_with_no_cap(self):
        p = self.write_log('wall_ns\tbatches_through\trows_through\n%d\t0\t0\n' % (H10 + 10**9))
        st = R.new_state(); R.follow_declared(p, st)
        self.assertEqual((st['last_wall'], st['held_ns'], st['wm']), (H10 + 10**9, None, H10 + 10**9 - 10**8))

    def test_four_column_log_caps_wm(self):
        p = self.write_log('wall_ns\tbatches_through\trows_through\toldest_held_ns\n%d\t0\t0\t%d\n%d\t0\t0\t\n'
                           % (H10 + 10**9, H10 + 5 * MS, H10 + 2 * 10**9))
        st = R.new_state(); out = R.follow_declared(p, st)
        self.assertEqual(out, [])
        self.assertEqual((st['held_ns'], st['wm']), (None, H10 + 2 * 10**9 - 10**8))
        st = R.new_state(); st_lines = R.new_fsync_lines(p, st)
        self.assertEqual(st_lines[0][3], H10 + 5 * MS)
        p2 = self.write_log('wall_ns\tbatches_through\trows_through\toldest_held_ns\n%d\t0\t0\t%d\n' % (H10 + 10**9, H10 + 5 * MS))
        st = R.new_state(); R.follow_declared(p2, st, batch_s=0.2)
        self.assertEqual(st['wm'], H10 + 5 * MS - 1)
        p3 = self.write_log('wall_ns\tbatches_through\trows_through\toldest_held_ns\n%d\t0\t0\t%d\n' % (H10 + 10**9, H10 + 10**9))
        st = R.new_state(); R.follow_declared(p3, st, batch_s=0.5)
        self.assertEqual(st['wm'], H10 + 10**9 - 5 * 10**8)                                 # the batch rule is lower here

    def test_bad_field_count_refused(self):
        p = self.write_log('wall_ns\tbatches_through\trows_through\toldest_held_ns\n1\t0\t0\t\t9\n')
        with self.assertRaises(ValueError): R.follow_declared(p, R.new_state())

    def test_state_saved_before_f4_still_reads(self):
        p = self.write_log('wall_ns\tbatches_through\trows_through\n%d\t0\t0\n' % (H10 + 10**9))
        st = R.new_state(); del st['held_ns'], st['wm']
        R.follow_declared(p, st)
        self.assertEqual(st['wm'], H10 + 10**9 - 10**8)


class NoRowBehindTheWatermark(unittest.TestCase):
    """the F4 race end to end on real segments: a thread stamps a receive time, then is slow to queue its rows while fsync lines go by;
    a follower reading only declared batches never sees a row whose receive time is at or under a watermark it already gave out."""
    def test_slow_thread_and_queue_and_spool(self):
        g = Rig(caps={'aggTrade': 3}); g.w.batch_s = 0.1
        st = R.new_state(); seen_wm = [None]; behind = []; got = []

        def follow():
            for _, b in R.follow_declared(g.w.files[-1], st):
                for v in b.column('recv_wall_ns').to_pylist():
                    got.append(v)
                    if seen_wm[0] is not None and v <= seen_wm[0]: behind.append(v)
            if st['wm'] is not None: seen_wm[0] = st['wm'] if seen_wm[0] is None else max(seen_wm[0], st['wm'])

        g.wr.put('aggTrade', row(1, g.c.wall())); g.c.step(0.2); g.drain(); g.fsync(); follow()
        i = 2
        for k in range(6):
            t = g.held.stamp('SLOW')                                                         # stamped, not yet queued
            g.fsync(); follow()                                                              # fsync lines pass meanwhile
            g.c.step(0.3); g.fsync(); follow()
            for _ in range(5):                                                               # then queued, over the cap: spooled
                g.wr.put('aggTrade', row(i, t)); i += 1
            g.held.release('SLOW')
            g.wr.put('aggTrade', row(i, g.c.wall())); i += 1                                 # a fresh row behind them
            g.fsync(); follow()
        for _ in range(12): g.c.step(0.2); g.drain(); g.fsync(); follow()
        self.assertEqual(len(got), i - 1)
        self.assertEqual(behind, [])

    def test_without_the_cap_the_same_run_goes_behind(self):
        """the guard has teeth: the same race read with the 4th column ignored puts rows behind the watermark."""
        g = Rig(); g.wr.put('aggTrade', row(1, g.c.wall())); g.c.step(0.2); g.drain(); g.fsync()
        st = R.new_state(); R.follow_declared(g.w.files[-1], st)
        t = g.held.stamp('SLOW'); g.c.step(0.5); g.fsync(); R.follow_declared(g.w.files[-1], st)
        g.wr.put('aggTrade', row(2, t)); g.held.release('SLOW')
        uncapped = st['last_wall'] - 10**8
        self.assertLess(st['wm'], t)
        self.assertGreater(uncapped, t)


class Wiring(unittest.TestCase):
    def test_main_shares_one_held(self):
        """feed_v2_main build(): every connection (and its rotation successor, which copies it), the REST lane and the writers share ONE
        Held, and each A/B merge tells the writers of an earlier twin."""
        import feed_v2_main as M, test_feed_v2_main as TM
        d = tempfile.mkdtemp(prefix='f4w_'); p, _ = TM.write_settings(d, ws_streams=['aggTrade', 'forceOrder'])
        r = M.Recorder(M.load_settings(p, env={})); os.makedirs(r.root); r.build()
        self.assertIsInstance(r.held, V.Held)
        self.assertTrue(r.conns and all(c.held is r.held for c in r.conns))
        self.assertIs(r.lane.held, r.held); self.assertIs(r.writers.held, r.held)
        self.assertTrue(all(m.on_earlier == r.writers.lower for m in r.router.merge.values()))


if __name__ == '__main__':
    unittest.main()
