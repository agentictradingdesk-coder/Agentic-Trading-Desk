#!/usr/bin/env python3
"""test_v141_r1_v1.py (Live/live_layer V1.4.1, LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 808f9d6c52e3a925): the tests of the R1 fixes, written
before the fixes (each fails on V1_4: the rule is not there). Planted data only; pyarrow and polars (the Mac).
  K1-K5  the guard on the live kit (A1, A10): a1_roster_switch.dir has a kind; the ALLOW lists (an OWN or LIVE path in no allowed root is
         refused); strict by default (empty root lists refused; only a test opts out by name); the kit's rule (lk_l1_settings by path,
         pinned; RELATIVE_PATH); no code default that points outside (a1_v3 roster, band_v1 LIVELAYER_LAB_DAYS, dead child code gone)
  P1     the rule pins (A5): pct_rule_v2.py, lab3/days.py and the 8 registers Rules() opens; a changed register is named
  A6     a failed flow seal never stops the value parts of the day
  W1     a WARM start from a slot holding a SwitchRoster (A8)
  F2     the follower's column flags of freed parts are freed (A11)
  C1-C6  the bands (M1, M2, M3, A2, A3): after a hole the newest earlier own rows are carried with their day, never the old seed table;
         STATUS band_table_day = the oldest data day used, band_newest_day beside it, ALARM BANDS once an hour (the 8 Nov example);
         the table child at midnight on the live kit with the seed days (own from the first night); B1 with a MARKET owner and a coin
         owner in one part = pct_maker.pct24_rows on the same days; FLOW_LIVE exact_k as the research catalog
USE: python3 -B test_v141_r1_v1.py     (exit 0 = all pass)"""
import inspect, json, os, pickle, random, shutil, sys, tempfile, time, unittest, warnings

warnings.simplefilter('ignore', ResourceWarning)
HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(os.path.dirname(HERE))
CODE = os.path.join(HOME, 'code')
sys.path.insert(0, HERE)
import test_v14_independent_v1 as V14     # noqa: E402  (its planting helpers; it puts code/ on sys.path)
if CODE not in sys.path:
    sys.path.insert(0, CODE)
NS = 1_000_000_000; US = 1_000_000; DAY_NS = 86400 * NS
shift, plant_days, plant_seed, canon, tmpdir, day0_us = V14.shift, V14.plant_days, V14.plant_seed, V14.canon, V14.tmpdir, V14.day0_us


def ns_at(day, h, m=0):
    return day0_us(day) * 1000 + (h * 3600 + m * 60) * NS


class Guard(unittest.TestCase):
    def setUp(self):
        import ll_l1_inputs as INP
        self.I = INP; self.h = INP.release_home(); self.t = tmpdir('ll141_k_')
        o = os.path.join(self.t, 'own')
        self.s = dict(feed_root=os.path.join(self.t, 'feed_v2'), roster_csv=os.path.join(self.h, 'settings', 'data', 'coin_roster', 'ROSTER_20261019.csv'),
                      a1_roster_dir=os.path.join(self.h, 'settings', 'data', 'a1_roster'), out_root=os.path.join(o, 'lab_days_live'),
                      state_dir=os.path.join(o, 'state'), engine={'bands_root': os.path.join(o, 'lab_days_live')}, env={},
                      outside_roots=[os.path.join(self.t, 'research')], live_roots=[os.path.join(self.t, 'feed_v2')], own_roots=[o])

    def test_K1_switch_folder_has_a_kind(self):
        self.assertEqual(self.I.KINDS.get('a1_roster_switch.dir'), 'RELEASE')
        with self.assertRaisesRegex(ValueError, r'a1_roster_switch\.dir='):
            self.I.check(dict(self.s, a1_roster_switch={'from_day': '20261110', 'dir': os.path.join(self.t, 'research', 'roster')}), environ={})
        self.I.check(dict(self.s, a1_roster_switch={'from_day': '20261110', 'dir': self.s['a1_roster_dir']}), environ={})

    def test_K2_allow_lists(self):
        self.assertTrue(self.I.check(self.s, environ={}))
        cand = os.path.join(self.t, 'candidate_days')                                        # a store no deny root names: refused by the allow list
        with self.assertRaisesRegex(ValueError, r'out_root=\S+ \(a OWN input in no allowed OWN root'):
            self.I.check(dict(self.s, out_root=cand, engine={'bands_root': cand}), environ={})
        with self.assertRaisesRegex(ValueError, r'feed_root=\S+ \(a LIVE input in no allowed LIVE root'):
            self.I.check(dict(self.s, feed_root=os.path.join(self.t, 'other_feed')), environ={})
        with self.assertRaisesRegex(ValueError, 'under an outside root'):
            self.I.check(dict(self.s, state_dir=os.path.join(self.t, 'research', 'state')), environ={})

    def test_K3_strict_by_default(self):
        for k, code in (('outside_roots', 'NO_OUTSIDE_ROOTS'), ('live_roots', 'NO_LIVE_ROOTS'), ('own_roots', 'NO_OWN_ROOTS')):
            with self.assertRaisesRegex(ValueError, code):
                self.I.check(dict(self.s, **{k: []}), environ={})
        self.I.check(dict(self.s, outside_roots=[], live_roots=[], own_roots=[]), environ={}, strict=False)   # only a test, by name
        import livelayer_v1_shadow_v21 as SH
        self.assertIs(inspect.signature(SH.Shadow.__init__).parameters['strict'].default, True)
        src = open(SH.__file__).read(); self.assertNotIn('strict=False', src)                 # the entry opts out only by the env name of a test world
        self.assertIn("strict=not tw)", src); self.assertIn("os.environ.get('LIVELAYER_TEST_WORLD') == '1'", src)
        import importlib.util
        sp = importlib.util.spec_from_file_location('ll_render_t', os.path.join(HOME, 'bin', 'render_v1.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        self.assertIn('LIVELAYER_TEST_WORLD', m.DROP_ENV)                                       # a rendered service never carries it

    def test_K4_the_kit_rule(self):
        import ll_l2_pins as PI
        LK = PI.load_kit('lk_l1_settings')
        self.assertEqual(os.path.realpath(LK.__file__), os.path.realpath(os.path.join(HOME, 'tree', 'team', 'LIVE4', 'homes', 'live_kit', 'code', 'lk_l1_settings.py')))
        with self.assertRaisesRegex(ValueError, 'RELATIVE_PATH'):
            self.I.check(dict(self.s, state_dir='own/state'), environ={})
        d = tmpdir('ll141_k4_'); open(os.path.join(d, 'lk_l1_settings.py'), 'w').write('# not the pinned kit\n')
        saved = sys.modules.pop('lk_l1_settings')
        try:
            with self.assertRaises(ImportError):
                PI.load_kit('lk_l1_settings', d)
        finally:
            sys.modules['lk_l1_settings'] = saved

    def test_K5_no_code_default_outside(self):
        import livelayer_v1_a1_v3 as A1B, livelayer_v1_band_v1 as BD
        saved = os.environ.pop('LIVELAYER_A1_ROSTER_DIR', None)
        try:
            with self.assertRaisesRegex(ValueError, 'no A1 roster folder'):
                A1B.Roster()
        finally:
            if saved is not None:
                os.environ['LIVELAYER_A1_ROSTER_DIR'] = saved
        self.assertNotIn('/Vol' + 'umes/', open(A1B.__file__).read()); self.assertNotIn("environ.get('LIVELAYER_LAB_DAYS'", open(BD.__file__).read())
        for n in ('prefetch', 'build_file', '_rows', 'table_day', 'load', '_file'):
            self.assertNotIn(n, BD.LiveBands.__dict__, n)                                      # dead research-table code removed (A10)


class Pins(unittest.TestCase):
    def test_P1_rule_files_and_registers_pinned(self):
        import ll_l2_pins as PI, ll_l0_base as B
        self.assertIn('pct_rule_v2.py', PI.PCT_RULE_PINS); self.assertIn('lab3/days.py', PI.PCT_RULE_PINS)
        self.assertEqual(len(PI.PCT_DATA_PINS), 8); self.assertEqual(PI.check_pct_data(), [])
        t = tmpdir('ll141_p1_')
        for f in PI.PCT_DATA_PINS:
            os.makedirs(os.path.dirname(os.path.join(t, f)), exist_ok=True); shutil.copy(os.path.join(HOME, 'tree', f), os.path.join(t, f))
        g = 'testbed/value_audit/registers/SETTINGS_FIFTHS_V9.tsv'; open(os.path.join(t, g), 'a').write('# changed\n')
        bad = PI.check_pct_data(t); self.assertEqual(len(bad), 1); self.assertIn('SETTINGS_FIFTHS_V9.tsv', bad[0])
        import livelayer_v1_band_v1 as BD
        BD._imports(); R = PI.load_pct_rule()                                                  # the child's order: lab3 first
        self.assertEqual(B.sha16_file(sys.modules['lab3.days'].__file__), PI.PCT_RULE_PINS['lab3/days.py'])
        self.assertEqual(B.sha16_file(sys.modules['pct_rule_v2'].__file__), PI.PCT_RULE_PINS['pct_rule_v2.py'])
        self.assertIn('lab3/days.py', R.pins)


class SealFail(unittest.TestCase):
    def test_A6_failed_flow_seal_never_stops_the_value_parts(self):
        import livelayer_v1_engine_v17 as EN, livelayer_v1_seal_v9 as SEAL, ll_l4_seal_flow as SF
        e = V14.Seal().stub(); root = os.path.join(tmpdir('ll141_a6_'), 'lab_days_live'); seen = []
        real_f, real_s = SF.seal_flow, SEAL.seal_day

        def boom(*a):
            raise RuntimeError('planted flow seal failure')
        SF.seal_flow = boom; SEAL.seal_day = lambda eng, day, r: seen.append(day) or {'PRICE': 'p', 'A1': 'a'}
        try:
            got = EN.Engine.seal(e, V14.Seal.D, root)
        finally:
            SF.seal_flow, SEAL.seal_day = real_f, real_s
        self.assertEqual(seen, [str(V14.Seal.D)]); self.assertEqual(got['A1'], 'a')
        self.assertTrue(str(got['FLOW_LIVE']).startswith('FAILED RuntimeError'), got)


class RosterWarm(unittest.TestCase):
    def test_W1_warm_from_a_slot_with_a_switch(self):
        import ll_l3_roster as RS, livelayer_v1_shadow_v21 as SH
        sh, s, w, logs = V14.shadow_world('ll141_w1_')
        nd = os.path.join(w, 'a1_roster_new'); shutil.copytree(os.path.join(w, 'a1_roster'), nd)
        sh.engine.a1.roster = RS.SwitchRoster(sh.engine.a1.roster, nd, '20261110')
        now = time.time_ns(); sh.checkpoint(now)
        b = os.path.join(w, 'a1_roster_b'); shutil.copytree(os.path.join(w, 'a1_roster'), b)
        sh2 = SH.Shadow(dict(s, a1_roster_dir=b), now + NS, log=logs.append, strict=False)
        self.assertIn('WARM', sh2.start_kind); ro = sh2.engine.a1.roster
        self.assertIsInstance(ro, RS.SwitchRoster); self.assertEqual(ro.old.folder, b); self.assertEqual(ro.new.folder, nd)


class FollowerCols(unittest.TestCase):
    def test_F2_freed_parts_free_their_column_flag(self):
        import livelayer_v1_feed_v5 as FD
        sh, s, w, logs = V14.shadow_world('ll141_f2_'); f = sh.fol; now = time.time_ns()
        self.assertEqual(os.path.dirname(FD.__file__), CODE); self.assertIsInstance(f, FD.Follower)        # the service's copy (code/), not tree/'s
        st = dict(f.parts['trade'][0].state) if f.parts['trade'] else {'done': True}
        old = FD.Part('/planted/old_part', '2020010100', dict(st, done=True)); f.parts['trade'].insert(0, old); f.cols[old.path] = True
        live = [p.path for p in f.parts['trade'] if p is not old]
        for p in live:
            f.cols.setdefault(p, True)
        f.release_hours_before(FD.hour_of_ns(now - 3600 * NS))
        self.assertNotIn('/planted/old_part', f.cols)
        self.assertTrue(all(p in f.cols for p in live if any(p == q.path for q in f.parts['trade'])))


def plant_b(root, part, days, seed=7, n=200):
    """a B1 part as research's: coins MARKET, X, Y; B1.S01 (scope coin: rows of X, Y) and B1.S10 (scope market: rows of MARKET)"""
    import livelayer_v1_seal_v9 as SEAL
    W, BN, DY = SEAL.lab3({'lab3': os.path.join(HOME, 'tree', 'team', 'LAB3', 'code')})
    spec = {'B1.S01': (['X', 'Y'], 'coin'), 'B1.S10': (['MARKET'], 'market')}
    for d in days:
        d0 = day0_us(d); rnd = random.Random(seed * 100000 + d); codes, cat = {}, {}
        for code, (cs, sc) in sorted(spec.items()):
            rows = {}
            for c in cs:
                r = SEAL._rows()
                for i in range(n):
                    t = d0 + int((i + 0.5) * 86400 / n) * US
                    SEAL._add(r, d, t, t + US, round(rnd.lognormvariate(8, 1.2), 2))
                rows[c] = r
            codes[code] = {'step': 60, 'kind': 'NUMBER', 'rows': rows}
            cat[code] = {'kind': 'CLOCK', 'clock': 60, 'exact_k': True, 'scope': sc}
        W.write_part(root, d, part, codes, ['MARKET', 'X', 'Y'], catalog=cat)


class Bands(unittest.TestCase):
    T = 20261020
    CODES = ('A1.S01', 'A1.S02', 'B1.', 'B2.', 'B3.')

    @classmethod
    def setUpClass(cls):
        t = tmpdir('ll141_c_'); cls.t = t
        cls.hist = os.path.join(t, 'home', 'history'); cls.sd = os.path.join(t, 'own_store', 'seed_days')   # V1.4.1: an OWN store, not beside the seed
        days = [shift(cls.T, -j) for j in range(0, 31)]
        plant_days(cls.sd, 'BASE.A1', {'A1.S01': 5, 'A1.S02': 5}, days, ['X', 'Y'])
        cls.seed = os.path.join(cls.hist, 'PCT24_SEED_20261005.arrow'); plant_seed(cls.seed, 20261005)
        cls.ownC = os.path.join(t, 'ownC'); plant_days(cls.ownC, 'A1', {'A1.S01': 5, 'A1.S02': 5}, [shift(cls.T, 2)], ['X', 'Y'], seed=91)

    def f(self, cache, d):
        os.makedirs(cache, exist_ok=True)
        return os.path.join(cache, 'PCT_OWN_c0ffee00_PCT24_%d.pkl' % d)

    def rows_of(self, f, metric):
        import ll_l4_bandtable as BT
        return canon([r for r in BT.seed_table(f + '.arrow').to_pylist() if r['metric'] == metric])

    def test_C1_a_hole_carries_the_newest_own_rows_never_the_seed_table(self):
        import ll_l4_bandtable as BT
        cache = os.path.join(self.t, 'cacheC1'); T2 = shift(self.T, 2)
        i1 = BT.build(self.ownC, self.T, self.CODES, self.seed, self.f(cache, self.T), seed_days=self.sd)
        self.assertEqual(i1['own'], ['A1.S01', 'A1.S02']); self.assertEqual(i1['day_of']['A1.S01'], self.T)
        i2 = BT.build(self.ownC, T2, self.CODES, self.seed, self.f(cache, T2), seed_days=self.sd)                  # T+1 has no own day and no seed day: a hole
        self.assertEqual(i2['own'], []); self.assertEqual(i2['carried'], {'A1.S01': self.T, 'A1.S02': self.T})
        self.assertEqual(i2['day_of']['A1.S01'], self.T); self.assertNotIn('A1.S01', i2['seed'])
        self.assertEqual(self.rows_of(self.f(cache, T2), 'A1.S01'), self.rows_of(self.f(cache, self.T), 'A1.S01'))
        b = BT.OwnBands(self.ownC, cache, self.seed, codes=self.CODES); b._take(pickle.load(open(self.f(cache, T2), 'rb')), T2, i2)
        self.assertEqual(b.band('A1.S01', 'X', 1234.0, '', shift(T2, 1), table_day=T2)[1], self.T)   # the band names the carried day
        i3 = BT.build(self.ownC, T2, self.CODES, self.seed, self.f(os.path.join(self.t, 'cacheC1b'), T2), seed_days=self.sd)   # no earlier table: the seed
        self.assertEqual(i3['carried'], {}); self.assertEqual(i3['day_of']['A1.S01'], 20261005)

    def status(self, sh, d, h, m=0):
        n = len(self.logs); sh.status(ns_at(d, h, m)); return self.logs[n:]

    def test_C2_status_oldest_day_and_hourly_alarm(self):
        sh, s, w, logs = V14.shadow_world('ll141_c2_'); self.logs = logs; b = sh.engine.bands
        rows, info = b._seed_rows()
        b._take(rows, 20261107, dict(info, table_day=20261107, own=['A1.S02'], day_of={'A1.S01': 20261024, 'A1.S02': 20261107}))
        x = self.status(sh, 20261108, 4)
        st = [l for l in x if l.startswith('STATUS ')]; self.assertEqual(len(st), 1)
        self.assertTrue(st[0].endswith('; band_newest_day=20261107; band_table_day=20261024'), st[0][-80:])
        self.assertEqual(sum(l.startswith('ALARM BANDS oldest band day 20261024 older than 20261107') for l in x), 1, x)
        self.assertFalse(any(l.startswith('ALARM BANDS') for l in self.status(sh, 20261108, 4, 1)))   # once an hour, not every minute
        self.assertTrue(any(l.startswith('ALARM BANDS') for l in self.status(sh, 20261108, 5, 0)))
        b._take(rows, 20261107, dict(info, table_day=20261107, own=[]))                       # the 8 Nov example: own table T, own [] (all seed)
        x = self.status(sh, 20261108, 6)
        self.assertTrue([l for l in x if l.startswith('STATUS ')][0].endswith('; band_newest_day=20261024; band_table_day=20261024'))
        self.assertTrue(any(l.startswith('ALARM BANDS oldest band day 20261024') for l in x))
        b._take(rows, 20261107, dict(info, table_day=20261107, own=['A1.S01', 'A1.S02'], day_of={'A1.S01': 20261107, 'A1.S02': 20261107}))
        self.assertFalse(any(l.startswith('ALARM BANDS') for l in self.status(sh, 20261108, 7)))

    def test_C3_midnight_table_child_on_the_kit_with_seed_days(self):
        import ll_l4_bandtable as BT
        own = os.path.join(self.t, 'ownM'); plant_days(own, 'A1', {'A1.S01': 5, 'A1.S02': 5}, [self.T], ['X', 'Y'], seed=33)
        before = sorted(os.listdir(own)); cache = os.path.join(self.t, 'cacheM')
        b = BT.OwnBands(own, cache, self.seed, codes=self.CODES, seed_days=self.sd); b.load(shift(self.T, 1))
        self.assertEqual(b.loaded(), 0); self.assertEqual(b.table_day(shift(self.T, 1)), self.T)        # 00:00 of T+1: the table of T
        t0 = time.time(); self.assertFalse(b.prefetch(self.T, cache)); self.assertLess(time.time() - t0, 2.0)
        self.assertEqual(b._task.state, 'RUNNING'); self.assertIsNone(b._task.proc.poll())                    # never waited on: still running when prefetch returns
        self.assertEqual(type(b._task).__name__, 'SpawnTask'); self.assertIn('nice', b._task.proc.args)
        self.assertEqual(b._task.wait(600), 'OK'); self.assertTrue(b.prefetch(self.T, cache))
        self.assertEqual(b.loaded(), self.T); self.assertEqual(b.info['own'], ['A1.S01', 'A1.S02'])
        self.assertEqual(b.oldest_day(), self.T); self.assertEqual(b.newest_day(), self.T); self.assertTrue(b.info['days_seed'])
        self.assertIn('BUILT ', open(b._task.log).read()); self.assertEqual(sorted(os.listdir(own)), before)
        self.assertEqual(b.band('A1.S01', 'X', 1234.0, '', shift(self.T, 1), table_day=self.T)[1], self.T)

    def test_C4_b1_market_and_coin_owners_equal_research(self):
        import ll_l4_bandtable as BT, livelayer_v1_band_v1 as BD
        days = [shift(self.T, -j) for j in range(0, 31)]
        sd = os.path.join(self.t, 'c4', 'history', 'days'); res = os.path.join(self.t, 'c4', 'research'); own0 = os.path.join(self.t, 'c4', 'own0')
        plant_b(sd, 'BASE.B1', days); plant_b(res, 'BASE', days); os.makedirs(own0)
        rows, own = BT.own_rows(own0, self.T, ('B1.',), seed_days=sd)
        self.assertEqual(own, {'B1.S01', 'B1.S10'})
        R = BT.load_pct_rule(); DY = BD._imports()[0]
        ref = [r for r in R.PM.pct24_rows(DY.Days(res, 'build'), 'B1', self.T, R.PF.Rules()) if r['metric'] in ('B1.S01', 'B1.S10')]
        self.assertTrue(ref); self.assertEqual(canon(rows), canon(ref))
        self.assertIn('MARKET', {r['owner'] for r in rows if r['metric'] == 'B1.S10'}); self.assertIn('X', {r['owner'] for r in rows if r['metric'] == 'B1.S01'})

    def test_C5_flow_live_exact_k_as_research(self):
        import ll_l4_seal_flow as SF, livelayer_v1_seal_v9 as SEAL
        e = V14.Seal().stub(); W, BN, DY = SEAL.lab3(e.cfg)
        c = SF._cat({'B1.S01': (60, 'coin'), 'B1.S03': (60, 'coin'), 'B1.S10': (60, 'market')}, W)
        self.assertEqual({k: v['exact_k'] for k, v in c.items()}, {'B1.S01': True, 'B1.S03': False, 'B1.S10': True})
        root = os.path.join(tmpdir('ll141_c5_'), 'lab_days_live'); SF.seal_flow(e, str(V14.Seal.D), root)
        rd = DY.Days(root, 'build'); ix = rd.index(str(V14.Seal.D), 'FLOW_LIVE')
        self.assertTrue(ix['readings']['B1.S01'].get('exact_k')); self.assertFalse(ix['readings']['B2.S01'].get('exact_k'))


class Stores(unittest.TestCase):
    """LIVE4 judge 23:4xZ (7 Nov): the seed DAYS and the G1 fixture are OWN/TEST stores, never in the release; the release holds their manifests"""

    def plant(self, d, files):
        import ll_l0_base as B
        os.makedirs(d, exist_ok=True)
        for f, b in files.items():
            os.makedirs(os.path.dirname(os.path.join(d, f)), exist_ok=True); open(os.path.join(d, f), 'wb').write(b)
        man = os.path.join(os.path.dirname(d), os.path.basename(d) + '_MANIFEST.tsv')
        open(man, 'w').write('# planted\nfile\tsha16\tbytes\n' + ''.join('%s\t%s\t%d\n' % (f, B.sha16_file(os.path.join(d, f)), len(b)) for f, b in sorted(files.items())))
        return man

    def test_S1_store_against_its_manifest(self):
        import ll_l0_base as B
        t = tmpdir('ll141_s1_'); st = os.path.join(t, 'store')
        man = self.plant(st, {'FORMAT.json': b'{}', 'day=20261020/BASE.A1/index.json': b'{"a": 1}', 'day=20261020/BASE.A1/A1.S01.v.lz4': b'xyz'})
        self.assertEqual(B.check_store(st, man), [])
        open(os.path.join(st, 'day=20261020/BASE.A1/A1.S01.v.lz4'), 'wb').write(b'xyw')
        self.assertTrue(any(x.startswith('CHANGED 1') for x in B.check_store(st, man)))
        os.remove(os.path.join(st, 'FORMAT.json')); open(os.path.join(st, 'extra.txt'), 'w').write('x')
        bad = B.check_store(st, man)
        self.assertTrue(any(x.startswith('MISSING 1: FORMAT.json') for x in bad) and any(x.startswith('EXTRA 1: extra.txt') for x in bad), bad)
        self.assertEqual(B.check_store(os.path.join(t, 'none'), man), ['STORE_MISSING %s' % os.path.join(t, 'none')])

    def test_S2_the_start_refuses_a_seed_store_not_its_manifest(self):
        import ll_l1_inputs as INP
        t = tmpdir('ll141_s2_'); home = os.path.join(t, 'release'); o = os.path.join(t, 'own'); st = os.path.join(o, 'seed_days')
        man = self.plant(st, {'FORMAT.json': b'{}', 'day=20261020/BASE.A1/A1.S01.v.lz4': b'xyz'})
        os.makedirs(os.path.join(home, 'history')); shutil.copy(man, os.path.join(home, 'history', 'SEED_DAYS_MANIFEST.tsv'))
        s = dict(feed_root=os.path.join(t, 'feed'), out_root=os.path.join(o, 'out'), state_dir=os.path.join(o, 'state'),
                 engine={'bands': True, 'bands_root': os.path.join(o, 'out')}, env={}, outside_roots=[os.path.join(t, 'research')],
                 live_roots=[os.path.join(t, 'feed')], own_roots=[o], seed_days=st)
        INP._STORE_OK.clear(); INP.check(s, home=home, environ={})
        with self.assertRaisesRegex(ValueError, 'NO_SEED_DAYS'):
            INP.check(dict(s, seed_days=None), home=home, environ={})
        INP.check(dict(s, seed_days=None), home=home, environ={}, strict=False)                     # a planted world may run without
        open(os.path.join(st, 'day=20261020/BASE.A1/A1.S01.v.lz4'), 'wb').write(b'xy!'); INP._STORE_OK.clear()
        with self.assertRaisesRegex(ValueError, r'SEED_DAYS \S+ does not match history/SEED_DAYS_MANIFEST.tsv: CHANGED 1'):
            INP.check(s, home=home, environ={})
        self.assertEqual(INP.KINDS['seed_days'], 'OWN'); self.assertEqual(INP.ENGINE_KINDS['bands_seed_days'], 'OWN')

    def test_S3_the_seed_copy_is_once_deterministic_and_checked(self):
        import importlib.util
        t = tmpdir('ll141_s3_'); res = os.path.join(t, 'research'); home = os.path.join(t, 'home')
        os.makedirs(os.path.join(home, 'history')); os.symlink(CODE, os.path.join(home, 'code'))
        plant_days(res, 'BASE.A1', {'A1.S01': 5, 'A1.S02': 5}, [20261019, 20261020], ['X', 'Y'], n=20)
        sp = importlib.util.spec_from_file_location('ll_seed_tool_t', os.path.join(HOME, 'bin', 'seed_days_v1.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        self.assertEqual(m.main(['copy', res, home, '20261019', '20261020', os.path.join(t, 's1')]), 0)
        self.assertTrue(os.path.isfile(os.path.join(home, 'history', 'SEED_DAYS_MANIFEST.tsv')))     # written into the release home
        self.assertEqual(m.main(['copy', res, home, '20261019', '20261020', os.path.join(t, 's2')]), 0)   # the same bytes again: EQUAL
        self.assertEqual(m.main(['copy', res, home, '20261019', '20261020', os.path.join(t, 's2')]), 2)   # once: an existing store refused
        f = os.path.join(res, 'day=20261020', 'BASE.A1', 'index.json'); j = json.load(open(f)); j['readings']['A1.S01']['note'] = 'rebuilt'
        json.dump(j, open(f, 'w'))
        self.assertEqual(m.main(['copy', res, home, '20261019', '20261020', os.path.join(t, 's3')]), 3)   # research changed: refused
        self.assertEqual(m.main(['check', os.path.join(t, 's2'), os.path.join(home, 'history', 'SEED_DAYS_MANIFEST.tsv')]), 0)
        self.assertEqual(m.main(['check', os.path.join(t, 's3'), os.path.join(home, 'history', 'SEED_DAYS_MANIFEST.tsv')]), 3)
        self.assertFalse(os.path.exists(os.path.join(home, 'history', 'days')))

    def test_S4_g1_fixture_store_checked(self):
        import importlib.util
        sp = importlib.util.spec_from_file_location('ll_g1_tool_t', os.path.join(HOME, 'bin', 'g1_fixture_v1.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        t = tmpdir('ll141_s4_'); st = os.path.join(t, 'g1'); man = self.plant(st, {'FORMAT.json': b'{}', 'day=20261104/PCT/index.json': b'{}'})
        self.assertEqual(m.main(['check', st, man]), 0)
        self.assertEqual(m.main(['check', os.path.join(t, 'missing'), man]), 3)
        self.assertIn('g1_fixture_v1.py" check', open(os.path.join(HOME, 'live_layer.sh')).read())         # units refuses a missing or changed store


if __name__ == '__main__':
    r = unittest.main(exit=False, verbosity=2).result
    n = r.testsRun; bad = len(r.failures) + len(r.errors)
    print('TESTS %s: %d of %d pass (test_v141_r1_v1)' % ('PASS' if not bad else 'FAIL', n - bad, n))
    sys.exit(0 if not bad else 1)
