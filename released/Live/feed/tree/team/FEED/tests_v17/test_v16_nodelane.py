"""V1_6 s5.6 / O5: the node-lane day check on planted hour files (decoder injected; the Mac run uses lz4 -dc on the real files)."""
import json, os, shutil, sys, tempfile, time, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code_v17_test'))
import feed_v16_nodelane as L

PER_H = 50


def heights(day_i, h): s = 1000 + (day_i * 24 + h) * PER_H; return list(range(s, s + PER_H))


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix='nl16_'); self.src = os.path.join(self.d, 'src'); self.out = os.path.join(self.d, 'out'); os.makedirs(self.out)
        for di, day in enumerate(('20261021', '20261022', '20261023')):
            for h in range(24):
                for kind in (L.SPINE, L.OTHER): self.put(kind, day, h, heights(di, h))

    def tearDown(self): shutil.rmtree(self.d)

    def put(self, kind, day, h, hs, extra=b''):
        p = os.path.join(self.src, kind, day); os.makedirs(p, exist_ok=True)
        with open(os.path.join(p, '%d.lz4' % h), 'wb') as f:
            f.write(b''.join(b'{"block_number":%d,"events":[]}\n' % x for x in hs) + extra)

    def rm(self, kind, day, h): os.remove(os.path.join(self.src, kind, day, '%d.lz4' % h))

    def check(self, day='20261022'):
        return L.check_day(self.src, day, self.out, decoder=lambda p: open(p, 'rb'))

    def test_all_good_with_day_edges(self):
        r = self.check(); self.assertEqual(set(r.values()), {('GOOD', None)})
        doc = json.load(open(os.path.join(self.out, 'DAY_CHECK_20261022.json')))
        self.assertEqual((doc['good_hours'], doc['hours']['0']['spine']['first']), (24, heights(1, 0)[0]))

    def test_hour23_waits_for_next_day(self):
        for h in range(24): self.rm(L.SPINE, '20261023', h)
        r = self.check(); self.assertEqual(r[23], ('NOT_TERMINAL', 'next hour not there yet')); self.assertEqual(r[22], ('GOOD', None))

    def test_day_edge_break(self):
        self.put(L.SPINE, '20261021', 23, heights(0, 23)[:-1])              # D-1 hour 23 ends one block early
        self.assertEqual(self.check()[0], ('NOT_GOOD', 'node_partial'))

    def test_misc_missing_hour23_like_23_oct(self):
        self.rm(L.OTHER, '20261022', 23)
        r = self.check(); self.assertEqual(r[23], ('NOT_GOOD', 'node_missing')); self.assertEqual(r[22], ('GOOD', None))

    def test_clean_prefix_and_absent(self):
        self.put(L.SPINE, '20261022', 5, heights(1, 5)[:30]); self.put(L.OTHER, '20261022', 5, heights(1, 5)[:30])
        for h in range(10, 24):
            for k in (L.SPINE, L.OTHER): self.rm(k, '20261022', h)
        for h in range(24):
            for k in (L.SPINE, L.OTHER): self.rm(k, '20261023', h)
        r = self.check()
        self.assertEqual(r[5], ('NOT_GOOD', 'node_partial')); self.assertEqual(r[9], ('NOT_TERMINAL', 'next hour not there yet'))
        self.assertEqual(r[12], ('NOT_TERMINAL', 'hour file not there yet'))

    def test_corrupt_line(self):
        self.put(L.OTHER, '20261022', 7, heights(1, 7), extra=b'{"oops":1}\n')
        self.assertEqual(self.check()[7], ('NOT_GOOD', 'node_corrupt'))

    def test_spine_missing_but_next_there(self):
        self.rm(L.SPINE, '20261022', 3)
        r = self.check(); self.assertEqual(r[3], ('NOT_GOOD', 'node_missing'))
        self.assertEqual(r[4][0], 'NOT_TERMINAL')                                         # its first block cannot be proven
        self.assertEqual(r[5], ('GOOD', None))

    def test_first_archive_day(self):
        for h in range(24): self.rm(L.SPINE, '20261021', h)
        r = self.check(); self.assertEqual(r[0][0], 'NOT_TERMINAL'); self.assertEqual(r[1], ('GOOD', None))


class LocalZone(unittest.TestCase):
    """the Mac runs in Europe/Berlin and DST ended 25 Oct 2026: the day edges must not move (SCOUT 26 Oct: hours 0 and 23 came out
    node_partial on 22 and 23 Oct). Real edge heights from that run: 22 Oct h23 ends 1193705503, 23 Oct h0 starts 1193705504."""
    def setUp(self):
        self.tz = os.environ.get('TZ'); os.environ['TZ'] = 'Europe/Berlin'; time.tzset()
        self.d = tempfile.mkdtemp(prefix='nl16z_'); self.src = os.path.join(self.d, 'src'); self.out = os.path.join(self.d, 'out'); os.makedirs(self.out)
        b = 1193705504 - 24 * PER_H
        for day in ('20261022', '20261023', '20261024', '20261025', '20261026'):
            for h in range(24):
                for kind in (L.SPINE, L.OTHER):
                    if day == '20261023' and h == 23 and kind == L.OTHER: continue           # absent on the real disk too
                    p = os.path.join(self.src, kind, day); os.makedirs(p, exist_ok=True)
                    open(os.path.join(p, '%d.lz4' % h), 'wb').write(b''.join(b'{"block_number":%d}\n' % x for x in range(b, b + PER_H)))
                b += PER_H

    def tearDown(self):
        if self.tz is None: os.environ.pop('TZ', None)
        else: os.environ['TZ'] = self.tz
        time.tzset(); shutil.rmtree(self.d)

    def test_day_shift_is_utc(self):
        self.assertEqual([L._day('20261023', -1), L._day('20261023', 1), L._day('20261025', 1), L._day('20261026', -1)],
                         ['20261022', '20261024', '20261026', '20261025'])

    def test_real_edges(self):
        dec = lambda p: open(p, 'rb')
        r22 = L.check_day(self.src, '20261023', self.out, decoder=dec)
        self.assertEqual(r22[0], ('GOOD', None)); self.assertEqual(r22[22], ('GOOD', None))
        self.assertEqual(r22[23], ('NOT_GOOD', 'node_missing'))
        doc = json.load(open(os.path.join(self.out, 'DAY_CHECK_20261023.json')))
        self.assertEqual(doc['hours']['0']['spine']['first'], 1193705504)
        r25 = L.check_day(self.src, '20261025', self.out, decoder=dec)                    # the DST day itself
        self.assertEqual(set(r25.values()), {('GOOD', None)})


if __name__ == '__main__':
    unittest.main()
