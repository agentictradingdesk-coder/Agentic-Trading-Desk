#!/usr/bin/env python3
"""test_v14_independent_v1.py (Live/live_layer V1.4, LIVE4_LL 6 Nov 2026; ARCHITECTURE.md V1.4 3.1, 12.V4): the tests of V1.4's rules,
written first (each fails on V1_3_6: the module or the behaviour is not there). Planted data only; seconds; pyarrow and polars (the Mac).
  I1-I7  input kinds: every path key has a kind; an input under an outside root, the BUILT store, an env name of the research stores, a
         bands root that is not out_root, (strict) a RELEASE input outside the home are refused; the entry refuses an OUTSIDE settings
         path with rc 2 before any read; the release tables and the seed match their manifests
  R1-R3  the A1 roster: a week with no file = the newest earlier week (no 4-week limit); none = None; a WARM start takes the settings'
         roster folder, never the slot's
  S1-S3  FLOW_LIVE and BAND_LIVE: the values as used, read back through lab3; the BAND part's table days; written before the V1_3_6 parts
  F1     memory (F8): once an hour the follower frees its w histograms and done parts of the hours before the last whole one
  D1-D6  V1.4.1 seed days: the first night's table from 30 seed days = pct_maker.pct24_rows on the same days laid out as BASE; a day with
         own rows of a code uses the own one; an own part with no rows of a code uses the seed day; only live codes in the table and its
         seed list; the seed days are never written into the own store; their manifest matches
  B1-B7  the own band table: own rows = PCTMAKER's pct24_rows on the same values laid out as research's BASE part (the rule imported, not
         re-made); a metric with 14 own days is OWN, else the seed's (its band names the seed's day); the child under nice, never waited
         on, taken when whole; a failing child retried once then FAILED named, the table kept; the BANDS status line and its alarm after
         03:00Z; a start loads the newest whole own table, else the seed
USE: python3 -B test_v14_independent_v1.py     (exit 0 = all pass)"""
import json, math, os, random, shutil, subprocess, sys, tempfile, time, unittest, warnings

warnings.simplefilter('ignore', ResourceWarning)
HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(os.path.dirname(HERE))
CODE = os.path.join(HOME, 'code')
sys.path.insert(0, HERE)
import kit_v1 as KIT     # noqa: E402
if CODE not in sys.path:
    sys.path.insert(0, CODE)
NS = 1_000_000_000; US = 1_000_000; DAY_NS = 86400 * NS
TMP = os.environ.get('LL_TEST_TMP') or None


def tmpdir(p):
    return tempfile.mkdtemp(prefix=p, dir=TMP)


def day0_us(d):
    import datetime
    return int(datetime.datetime.strptime(str(d), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) * US


def shift(d, k):
    import datetime
    return int((datetime.datetime.strptime(str(d), '%Y%m%d') + datetime.timedelta(days=k)).strftime('%Y%m%d'))


def plant_days(root, part, codes_step, days, coins, seed=5, n=300):
    """lab3 parts of planted values: part with codes {code: step}, n rows a coin a day, positive values"""
    import livelayer_v1_seal_v9 as SEAL
    W, BN, DY = SEAL.lab3({'lab3': os.path.join(HOME, 'tree', 'team', 'LAB3', 'code')})
    for d in days:
        d0 = day0_us(d); rnd = random.Random(seed * 100000 + d)
        codes, cat = {}, {}
        for code, step in sorted(codes_step.items()):
            rows = {}
            for c in coins:
                r = SEAL._rows()
                for i in range(n):
                    t = d0 + int((i + 0.5) * 86400 / n) * US
                    SEAL._add(r, d, t, t + US, round(rnd.lognormvariate(6, 1.5), 2))
                rows[c] = r
            codes[code] = {'step': step, 'kind': 'NUMBER', 'rows': rows}
            cat[code] = {'kind': 'CLOCK', 'clock': step, 'exact_k': False, 'scope': 'market' if coins == ['MARKET'] else 'coin'}
        W.write_part(root, d, part, codes, coins, catalog=cat)


def plant_seed(f, day, extra=()):
    """a seed file: the planted A1 rows of kit_v1 (X, Y, Z) + extra rows, metadata source_day"""
    import pyarrow as pa
    rows = [dict(r, n=100) for r in KIT.pct_rows(day)] + list(extra)
    t = pa.Table.from_pylist(rows).replace_schema_metadata({'source_day': str(day)})
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with pa.OSFile(f, 'wb') as sink, pa.ipc.new_file(sink, t.schema) as w:
        w.write_table(t)


def canon(rows):
    def v(x):
        return 'nan' if isinstance(x, float) and math.isnan(x) else x
    return sorted(json.dumps({k: v(x) for k, x in r.items()}, sort_keys=True, default=str) for r in rows)


class Inputs(unittest.TestCase):
    def setUp(self):
        import ll_l1_inputs as INP
        self.I = INP; self.h = INP.release_home(); self.t = tmpdir('ll14_in_')
        self.s = dict(feed_root=os.path.join(self.t, 'feed_v2'), roster_csv=os.path.join(self.h, 'settings', 'data', 'coin_roster', 'ROSTER_20261019.csv'),
                      a1_roster_dir=os.path.join(self.h, 'settings', 'data', 'a1_roster'), out_root=os.path.join(self.t, 'lab_days_live'),
                      state_dir=os.path.join(self.t, 'state'), engine={'bands_root': os.path.join(self.t, 'lab_days_live')}, env={},
                      outside_roots=[os.path.join(self.t, 'research'), os.path.join(self.t, 'dev_repo')],
                      live_roots=[os.path.join(self.t, 'feed_v2')], own_roots=[self.t])            # V1.4.1: the allow lists (strict start)

    def test_I1_every_path_key_has_a_kind(self):
        import ll_l1_settings as ST
        paths = {'feed_root', 'roster_csv', 'a1_roster_dir', 'bands_seed', 'feed_code', 'out_root', 'state_dir', 'spill_dir', 'export_dir'}
        self.assertTrue(paths <= set(ST.DEFAULTS)); self.assertEqual(set(self.I.KINDS), paths | {'a1_roster_switch.dir', 'seed_days'})   # V1.4.1: the switch's folder (R1 A1a)
        self.assertEqual(self.I.KINDS['roster_csv'], 'RELEASE'); self.assertEqual(self.I.KINDS['a1_roster_dir'], 'RELEASE')
        self.assertEqual(self.I.KINDS['out_root'], 'OWN'); self.assertEqual(self.I.KINDS['feed_root'], 'LIVE')
        self.assertEqual(self.I.check(self.s, environ={})[0][3], '')

    def test_I2_under_an_outside_root_refused(self):
        with self.assertRaisesRegex(ValueError, 'OUTSIDE.*roster_csv'):
            self.I.check(dict(self.s, roster_csv=os.path.join(self.t, 'dev_repo', 'knowledge', 'ROSTER_20261019.csv')), environ={})
        with self.assertRaisesRegex(ValueError, r'state_dir=\S+ \(under an outside root\)'):                  # only this rule catches an OWN key there
            self.I.check(dict(self.s, state_dir=os.path.join(self.t, 'research', 'state')), environ={})

    def test_I3_built_store_and_bands_root(self):
        lab = os.path.join(self.t, 'x', 'lab_days')                                                        # out_root itself the BUILT store
        with self.assertRaisesRegex(ValueError, r'out_root=\S+ \(the BUILT store'):
            self.I.check(dict(self.s, out_root=lab, engine={'bands_root': lab}), environ={})
        with self.assertRaisesRegex(ValueError, 'not out_root'):
            self.I.check(dict(self.s, engine={'bands_root': os.path.join(self.t, 'other')}), environ={})

    def test_I4_env_of_the_research_stores_refused(self):
        for k in ('LIVELAYER_LAB_DAYS', 'LAB3_PCT_ROOT', 'LAB3_PCTX_ROOT', 'LAB3_ROOT'):
            with self.assertRaisesRegex(ValueError, k):
                self.I.check(self.s, environ={k: os.path.join(self.t, 'anything')})

    def test_I5_strict_release_inside_the_home(self):
        with self.assertRaisesRegex(ValueError, 'RELEASE input outside'):
            self.I.check(dict(self.s, a1_roster_dir=os.path.join(self.t, 'a1_roster')), environ={})
        with self.assertRaisesRegex(ValueError, 'OWN input inside'):
            self.I.check(dict(self.s, state_dir=os.path.join(self.h, 'state')), environ={})
        with self.assertRaisesRegex(ValueError, 'NO_OUTSIDE_ROOTS'):                                      # V1.4.1 (R1 A1c): strict is the default
            self.I.check(dict(self.s, outside_roots=[], a1_roster_dir=os.path.join(self.t, 'a1_roster')), environ={})
        self.I.check(dict(self.s, outside_roots=[], a1_roster_dir=os.path.join(self.t, 'a1_roster')), environ={}, strict=False)   # planted worlds opt out by name

    def test_I6_the_entry_refuses_before_any_read(self):
        w = os.path.join(self.t, 'w'); KIT.make_world(w, HOME)
        s = KIT.settings(w, HOME, sys.executable)
        s.update(roster_csv=os.path.join(self.t, 'research', 'ROSTER_20261019.csv'), outside_roots=[os.path.join(self.t, 'research')])
        os.makedirs(os.path.join(self.t, 'research')); shutil.copy(os.path.join(w, 'roster', 'ROSTER_20261019.csv'), s['roster_csv'])
        s['state_dir'] = os.path.join(self.t, 'state_never'); sp = os.path.join(self.t, 's.json'); json.dump(s, open(sp, 'w'))
        env = {k: v for k, v in os.environ.items() if not k.startswith(('LIVELAYER_', 'LAB3_'))}
        r = subprocess.run([sys.executable, '-B', os.path.join(CODE, 'livelayer_v1_shadow_v21.py'), '--settings', sp], capture_output=True, text=True,
                           env=env, cwd=CODE, timeout=120)
        self.assertEqual(r.returncode, 2, r.stdout[-500:] + r.stderr[-500:]); self.assertIn('SETTINGS ERROR OUTSIDE', r.stdout)
        self.assertFalse(os.path.exists(s['state_dir']))

    def test_I7_release_tables_match_their_manifests(self):
        import ll_l0_base as B
        rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(HOME, 'settings', 'data', 'DATA_MANIFEST.tsv')) if not l.startswith(('#', 'file\t'))]
        got = {r[0]: r[1] for r in rows}
        files = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(HOME, 'settings', 'data')) for dp, _, fs in os.walk(os.path.join(HOME, 'settings', 'data'))
                       for f in fs if f.endswith('.csv'))
        self.assertEqual(sorted(got), files); self.assertTrue(files)
        for f in files:
            self.assertEqual(B.sha16_file(os.path.join(HOME, 'settings', 'data', f)), got[f], f)
        hm = [l.rstrip('\n').split('\t') for l in open(os.path.join(HOME, 'history', 'HISTORY_MANIFEST.tsv')) if not l.startswith(('#', 'file\t'))]
        hm = [r for r in hm if r[0].endswith('.arrow')]                                                   # V1.4.1: the days folder has its own manifest (D6)
        self.assertEqual(sorted(r[0] for r in hm), sorted(n for n in os.listdir(os.path.join(HOME, 'history')) if n.endswith('.arrow')))
        for r in hm:
            self.assertEqual(B.sha16_file(os.path.join(HOME, 'history', r[0])), r[1], r[0])


class Roster(unittest.TestCase):
    def test_R1_R2_newest_earlier_week_no_limit(self):
        import livelayer_v1_a1_v3 as A1B
        t = tmpdir('ll14_ro_')
        open(os.path.join(t, 'ROSTER_20260907.csv'), 'w').write('# planted\ncoin,binance_symbol\nX,XUSDT\nY,YUSDT\n')
        open(os.path.join(t, 'ROSTER_20260831.csv'), 'w').write('coin,binance_symbol\nX,XUSDT\n')
        r = A1B.Roster(folder=t)
        self.assertEqual(r.coins(day0_us(20261104)), frozenset({'X', 'Y'}))          # 8 weeks after the newest file (V1_3_6: None after 4)
        self.assertEqual(r.coins(day0_us(20260902)), frozenset({'X'}))               # the week's own file
        self.assertIsNone(A1B.Roster(folder=tmpdir('ll14_ro0_')).coins(day0_us(20261104)))

    def test_R3_warm_start_takes_the_settings_roster_folder(self):
        sh, s, w, logs = shadow_world('ll14_r3_')
        now = time.time_ns(); sh.checkpoint(now)
        b = os.path.join(w, 'a1_roster_b'); shutil.copytree(os.path.join(w, 'a1_roster'), b)
        import livelayer_v1_shadow_v21 as SH
        sh2 = SH.Shadow(dict(s, a1_roster_dir=b), now + NS, log=logs.append, strict=False)
        self.assertIn('WARM', sh2.start_kind); self.assertEqual(sh2.engine.a1.roster.folder, b)


class Memory(unittest.TestCase):
    def test_F1_follower_hours_freed_once_an_hour(self):
        from array import array
        import livelayer_v1_feed_v5 as FD
        sh, s, w, logs = shadow_world('ll14_f1_'); now = time.time_ns()
        prev = FD.hour_of_ns(now - 3600 * NS)
        for h in ('2020010100', '2020010101', prev):
            sh.fol.hist[('trade', h)] = array('q', [0]) * 10
        st = dict(sh.fol.parts['trade'][0].state) if sh.fol.parts['trade'] else {'done': True}
        old = FD.Part('/planted/old_part', '2020010100', dict(st, done=True)); sh.fol.parts['trade'].insert(0, old)
        sh.step(now + NS)
        self.assertNotIn(('trade', '2020010100'), sh.fol.hist); self.assertNotIn(('trade', '2020010101'), sh.fol.hist)
        self.assertIn(('trade', prev), sh.fol.hist)                                              # w_for reads the last whole hour
        self.assertNotIn(old, sh.fol.parts['trade'])


def shadow_world(prefix):
    """a COLD Shadow of this home on a planted world (in this process), a few seconds of the recorder's files"""
    t = tmpdir(prefix); w = os.path.join(t, 'w'); KIT.make_world(w, HOME); KIT.service_env(w, HOME)
    K = KIT.load_kit(HOME); now = time.time_ns()
    sim = K.Sim(os.path.join(w, 'feed'), now - 9 * NS); sim.run(K.planted(now - 8 * NS, now - NS, seed=3), now); sim.close()
    import livelayer_v1_shadow_v21 as SH
    s = KIT.settings(w, HOME, sys.executable); logs = []
    return SH.Shadow(s, now, log=logs.append, strict=False), s, w, logs           # a planted world: not strict (V1.4.1, by name)


class Seal(unittest.TestCase):
    D = 20261025

    def stub(self):
        import types, livelayer_v1_a1_v3 as A1B
        from array import array
        d0 = day0_us(self.D); P = d0 + 600 * US
        cols = lambda v, p, bd: dict(t=array('q', [P, P + 60 * US]), v=array('d', [v, float('nan')]), why=array('h', [0, 1]), st=array('b', [0, 1]),
                                     kn=array('q', [P + 7, P + 60 * US + 7]), pk=array('q', [P, P]), fl=array('h', [0, 0]), p=array('b', [p, -128]),
                                     bd=array('i', [bd, 0]))
        fs = {d0: {'B1.S01': {'MARKET': cols(12.5, 40, 20261024)}, 'B2.S01': {'X': cols(-3.0, -20, 20261024)},
                   'B2.S03.coverage': {'MARKET': cols(0.9, -128, 0)}}}
        ab = {d0: {'X': dict(k=array('q', [d0 // (5 * US), d0 // (5 * US) + 1]), p1=array('b', [55, -128]), p2=array('b', [-10, 3]), bd=array('i', [20261024, 20261024]))}}
        a1o = {d0: {'X': dict(k=array('q', [d0 // (5 * US), d0 // (5 * US) + 1]), kn=array('q', [d0 + 2 * US, d0 + 7 * US]))}}
        ro = A1B.Roster(coins_ref=['X', 'Y'])
        return types.SimpleNamespace(cfg=dict(start_us=d0 - 600 * US, lab3=os.path.join(HOME, 'tree', 'team', 'LAB3', 'code')), coins=['X', 'Y'],
                                     w={'trade': 1, 'liq': 1}, clock='replay', keep=200, a1=types.SimpleNamespace(roster=ro), code_files=(),
                                     flow_names=['', 'THIN_FEED'], flow_store=fs, a1_band=ab, out=types.SimpleNamespace(a1=a1o), ind=None)

    def test_S1_S2_flow_and_band_parts_as_used(self):
        import ll_l4_seal_flow as SF, livelayer_v1_seal_v9 as SEAL
        root = os.path.join(tmpdir('ll14_s_'), 'lab_days_live'); e = self.stub()
        got = SF.seal_flow(e, str(self.D), root)
        self.assertEqual(sorted(got), ['BAND_LIVE', 'FLOW_LIVE'])
        W, BN, DY = SEAL.lab3(e.cfg); rd = DY.Days(root, 'build'); D = str(self.D); k = 11                 # as_of 00:10:00, known 7 us later: first shown at step 11 (00:11)
        self.assertEqual(rd.index(D, 'FLOW_LIVE')['readings'].keys(), {'B1.S01', 'B2.S01', 'B2.S03.coverage'})
        self.assertEqual(rd.read('B1.S01', 'v', [D], ['MARKET'])[0][0][k], 12.5); self.assertEqual(rd.read('B2.S01', 'v', [D], ['X'])[0][0][k], -3.0)
        self.assertTrue(math.isnan(rd.read('B2.S01', 'v', [D], ['X'])[0][0][k + 1]))
        self.assertTrue(any(x.startswith('THIN_FEED') for x in rd.reasons('B2.S01', D)), rd.reasons('B2.S01', D))   # lab3 adds ';STALE'
        self.assertEqual(rd.read('BAND.B1.S01', 'v', [D], ['MARKET'])[0][0][k], 40); self.assertEqual(rd.read('BANDDAY.B2.S01', 'v', [D], ['X'])[0][0][k], 20261024)
        self.assertNotIn('BAND.B2.S03.coverage', rd.index(D, 'BAND_LIVE')['readings'])
        a1 = lambda code, j: rd.read(code, 'v', [D], ['X'])[0][0][j]                                      # steps of 5 s: known 2 s and 7 s in
        self.assertEqual(a1('BAND.A1.S01', 1), 55); self.assertTrue(math.isnan(a1('BAND.A1.S01', 2)))
        self.assertEqual(a1('BAND.A1.S02', 2), 3); self.assertEqual(a1('BANDDAY.A1', 1), 20261024)
        self.assertEqual(SF.seal_flow(e, D, root), got)                                                  # up to date: the same parts

    def test_S3_flow_and_bands_before_A1(self):
        import livelayer_v1_engine_v17 as EN, livelayer_v1_seal_v9 as SEAL
        root = os.path.join(tmpdir('ll14_s3_'), 'lab_days_live'); e = self.stub(); seen = []
        real = SEAL.seal_day
        SEAL.seal_day = lambda eng, day, r: seen.append(os.path.isfile(os.path.join(r, 'day=%s' % day, 'FLOW_LIVE', 'index.json'))) or {'A1': 'x'}
        try:
            got = EN.Engine.seal(e, self.D, root)
        finally:
            SEAL.seal_day = real
        self.assertEqual(seen, [True]); self.assertEqual(sorted(got), ['A1', 'BAND_LIVE', 'FLOW_LIVE'])


class Table(unittest.TestCase):
    T = 20261020
    CODES = ('A1.S01', 'A1.S02', 'B1.', 'B2.', 'B3.')

    @classmethod
    def setUpClass(cls):
        t = tmpdir('ll14_bt_'); cls.t = t
        cls.own = os.path.join(t, 'lab_days_live'); cls.base = os.path.join(t, 'research_lab_days')
        days = [shift(cls.T, -j) for j in range(0, 16)]
        plant_days(cls.own, 'A1', {'A1.S01': 5, 'A1.S02': 5}, days, ['X', 'Y'])
        plant_days(cls.base, 'BASE', {'A1.S01': 5, 'A1.S02': 5}, days, ['X', 'Y'])
        plant_days(cls.own, 'FLOW_LIVE', {'B1.S01': 60}, days[:3], ['MARKET'])
        cls.seed = os.path.join(t, 'history', 'PCT24_SEED_20261005.arrow')
        b1 = [dict(metric='B1.S01', owner='MARKET', window=14, side=sd, code='CUTS', empty='', n=50, **{'c_' + e: float(i + 1) for i, e in enumerate(KIT.EDGES)})
              for sd in ('pooled', 'minus', 'plus')]
        plant_seed(cls.seed, 20261005, b1)

    def test_B1_own_rows_equal_pctmaker_on_research_layout(self):
        import ll_l4_bandtable as BT, livelayer_v1_band_v1 as BD
        rows, own = BT.own_rows(self.own, self.T, self.CODES)
        self.assertEqual(own, {'A1.S01', 'A1.S02'})
        R = BT.load_pct_rule(); DY = BD._imports()[0]
        ref = R.PM.pct24_rows(DY.Days(self.base, 'build'), 'A1', self.T, R.PF.Rules())
        self.assertTrue(ref); self.assertEqual(canon(rows), canon(ref))
        self.assertTrue(any(r['window'] == 14 and r['code'] == 'CUTS' for r in rows))
        self.assertTrue(all(r['code'] == 'NOT_FILLED' for r in rows if r['window'] == 30))                # 16 own days: no 30-day window

    def test_B2_own_or_seed_per_metric_and_the_seed_day(self):
        import ll_l4_bandtable as BT
        f = os.path.join(self.t, 'b2', 'PCT_OWN_T.pkl'); os.makedirs(os.path.dirname(f))
        info = BT.build(self.own, self.T, self.CODES, self.seed, f)
        self.assertEqual(info['own'], ['A1.S01', 'A1.S02']); self.assertEqual(info['seed'], ['B1.S01']); self.assertEqual(info['seed_day'], 20261005)
        info2 = BT.build(self.own, shift(self.T, -2), self.CODES, self.seed, f + '2')                       # 13 of 14 own days back: A1 from the seed
        self.assertEqual(info2['own'], []); self.assertIn('A1.S01', info2['seed'])

    def test_B3_B7_child_taken_when_whole_and_start_load(self):
        import ll_l4_bandtable as BT
        cache = os.path.join(self.t, 'cache3')
        b = BT.OwnBands(self.own, cache, self.seed, codes=self.CODES); b.load(shift(self.T, 1))
        self.assertEqual(b.loaded(), 0)                                                                    # no table file yet: the seed (key 0)
        self.assertEqual(b.table_day(shift(self.T, 1)), self.T)
        t0 = time.time(); self.assertFalse(b.prefetch(self.T, cache)); p = b._task.proc                   # V1.4.1: the live kit's SpawnTask
        self.assertIsNone(p.poll()); self.assertLess(time.time() - t0, 2.0)                               # never waited on
        self.assertEqual(p.args[-7:-5], [os.path.join(CODE, 'll_l4_bandtable.py'), 'build']); self.assertIn('nice', p.args)
        self.assertEqual(p.wait(300), 0)
        self.assertTrue(b.prefetch(self.T, cache)); self.assertEqual(b.loaded(), self.T)
        self.assertTrue(any('child started' in x for x in b.events) and any('BANDS TABLE %d in use' % self.T in x for x in b.events))
        pp, td, why = b.band('A1.S01', 'X', 1234.0, '', shift(self.T, 1), table_day=self.T)
        self.assertEqual((td, why), (self.T, '')); self.assertGreater(pp, 0)
        b2 = BT.OwnBands(self.own, cache, self.seed, codes=self.CODES); b2.load(shift(self.T, 1))           # B7: a start takes the whole file
        self.assertEqual(b2.loaded(), self.T)

    def test_B9_seed_day_equal_to_an_own_day_still_builds(self):
        import ll_l4_bandtable as BT
        cache = os.path.join(self.t, 'cache9'); seed = os.path.join(self.t, 'history9', 'PCT24_SEED_%d.arrow' % self.T)
        plant_seed(seed, self.T)
        b = BT.OwnBands(self.own, cache, seed, codes=self.CODES); b.load(shift(self.T, 1))
        self.assertEqual(b.loaded(), 0); self.assertEqual(b.table_day(shift(self.T, 1)), self.T)
        self.assertFalse(b.prefetch(self.T, cache)); b._task.wait(300); self.assertTrue(b.prefetch(self.T, cache))
        self.assertEqual(b.loaded(), self.T); self.assertEqual(b.info['own'], ['A1.S01', 'A1.S02'])

    def test_B8_rule_code_refused_unless_pinned(self):
        import ll_l2_pins as PI
        saved = PI._R; PI._R = None
        try:
            d = tmpdir('ll14_b8_'); open(os.path.join(d, 'pct_maker.py'), 'w').write('# not the pinned file\n')
            with self.assertRaises(ImportError):
                PI.load_pct_rule(dirs=[d])
        finally:
            PI._R = saved

    def test_B4_seed_metric_names_the_seed_day(self):
        import ll_l4_bandtable as BT
        cache = os.path.join(self.t, 'cache4'); D = shift(self.T, -3)
        b = BT.OwnBands(self.own, cache, self.seed, codes=self.CODES); b.load(D)
        self.assertFalse(b.prefetch(D, cache)); b._task.wait(300); self.assertTrue(b.prefetch(D, cache))
        pp, td, why = b.band('A1.S01', 'X', 1234.0, '', shift(D, 1), table_day=D)
        self.assertEqual(td, 20261005)

    def test_B5_failing_child_retried_once_then_named(self):
        import ll_l4_bandtable as BT
        cache = os.path.join(self.t, 'cache5')
        b = BT.OwnBands(self.own, cache, self.seed, codes=self.CODES); b.load(self.T); b.seed = os.path.join(self.t, 'no_such_seed.arrow')
        self.assertFalse(b.prefetch(self.T, cache)); b._task.wait(300)                                   # the kit retries once inside wait()
        self.assertEqual(b._task.tries, 2); self.assertFalse(b.prefetch(self.T, cache))
        self.assertIn(self.T, b.failed); self.assertTrue(any('BANDS TABLE FAILED %d' % self.T in x for x in b.events))
        self.assertEqual(b.loaded(), 0); self.assertFalse(b.prefetch(self.T, cache)); self.assertIsNone(getattr(b, '_task', None))

    def test_B6_status_names_the_table_and_alarms_after_3(self):
        """V4-R9 and LIVE4 19:21Z: every STATUS line ends band_table_day=YYYYMMDD (the seed's day for the seed alone)"""
        sh, s, w, logs = shadow_world('ll14_b6_')
        d0 = (time.time_ns() // DAY_NS) * DAY_NS
        n = len(logs); sh.status(d0 + 2 * 3600 * NS); early = logs[n:]
        n = len(logs); sh.status(d0 + 4 * 3600 * NS); late = logs[n:]
        self.assertTrue(any(x.startswith('BANDS table seed own - seed A1 (seed day 20261024)') for x in early), early)
        self.assertFalse(any(x.startswith('ALARM BANDS') for x in early))
        self.assertTrue(any(x.startswith('ALARM BANDS oldest band day 20261024 older than') for x in late), late)   # V1.4.1 (R1 M2): the oldest day used
        st = [x for x in early + late if x.startswith('STATUS ')]
        self.assertEqual(len(st), 2); self.assertTrue(all(x.endswith('; band_table_day=20261024') for x in st), st)   # LIVE4 19:21Z: the watch's key


class SeedDays(unittest.TestCase):
    """V1.4.1 (LIVE4 judge 20:0xZ): the own table rolls from the first night on the release's seed days"""
    T = 20261020
    CODES = ('A1.S01', 'A1.S02', 'B1.', 'B2.', 'B3.')

    @classmethod
    def setUpClass(cls):
        t = tmpdir('ll141_sd_'); cls.t = t
        days = [shift(cls.T, -j) for j in range(0, 31)]
        cls.hist = os.path.join(t, 'home', 'history'); cls.sd = os.path.join(t, 'own_store', 'seed_days')   # V1.4.1: an OWN store, not beside the seed
        plant_days(cls.sd, 'BASE.A1', {'A1.S01': 5, 'A1.S02': 5}, days, ['X', 'Y'])
        # the references: the same days as one part BASE (pct_maker.summary reads part BASE by name; the seed days keep research's split names)
        cls.base = os.path.join(t, 'research'); plant_days(cls.base, 'BASE', {'A1.S01': 5, 'A1.S02': 5}, days, ['X', 'Y'])
        cls.base2 = os.path.join(t, 'research2')
        plant_days(cls.base2, 'BASE', {'A1.S01': 5, 'A1.S02': 5}, [d for d in days if d != shift(cls.T, -5)], ['X', 'Y'])
        plant_days(cls.base2, 'BASE', {'A1.S01': 5, 'A1.S02': 5}, [shift(cls.T, -5)], ['X', 'Y'], seed=77)
        cls.own0 = os.path.join(t, 'own_empty'); os.makedirs(cls.own0)
        cls.own5 = os.path.join(t, 'own5'); plant_days(cls.own5, 'A1', {'A1.S01': 5, 'A1.S02': 5}, [shift(cls.T, -5)], ['X', 'Y'], seed=77)
        cls.own6 = os.path.join(t, 'own6'); plant_days(cls.own6, 'A1', {'A1.S01': 5, 'A1.S02': 5}, [shift(cls.T, -6)], ['X', 'Y'], n=0)
        cls.seed = os.path.join(cls.hist, 'PCT24_SEED_20261005.arrow')
        extra = [dict(metric=m, owner='X', window=14, side=sd, code='CUTS', empty='', n=50, **{'c_' + e: float(i + 1) for i, e in enumerate(KIT.EDGES)})
                 for m in ('B1.S03.seen_at_e_off', 'B1.S01') for sd in ('pooled', 'minus', 'plus')]
        plant_seed(cls.seed, 20261005, extra)

    def ref(self, root):
        import ll_l4_bandtable as BT, livelayer_v1_band_v1 as BD
        R = BT.load_pct_rule(); DY = BD._imports()[0]
        ref = R.PM.pct24_rows(DY.Days(root, 'build'), 'A1', self.T, R.PF.Rules()); self.assertTrue(ref)
        return ref

    def test_D1_first_night_equals_research_on_the_same_days(self):
        import ll_l4_bandtable as BT
        self.assertEqual(BT.seed_days_root(self.sd), self.sd); self.assertIsNone(BT.seed_days_root(self.hist))
        used = []; rows, own = BT.own_rows(self.own0, self.T, self.CODES, seed_days=self.sd, used=used)
        self.assertEqual(own, {'A1.S01', 'A1.S02'}); self.assertEqual(canon(rows), canon(self.ref(self.base)))
        self.assertTrue(any(r['window'] == 30 and r['code'] == 'CUTS' for r in rows))                # 30 seed days: the 30-day window too
        self.assertEqual({k for d, k in used}, {'seed'})

    def test_D2_a_day_with_own_rows_uses_the_own_one(self):
        import ll_l4_bandtable as BT
        used = []; rows, own = BT.own_rows(self.own5, self.T, self.CODES, seed_days=self.sd, used=used)
        self.assertEqual(canon(rows), canon(self.ref(self.base2))); self.assertNotEqual(canon(rows), canon(self.ref(self.base)))
        self.assertIn((shift(self.T, -5), 'own'), used)

    def test_D3_an_own_part_without_rows_uses_the_seed_day(self):
        import ll_l4_bandtable as BT
        used = []; rows, own = BT.own_rows(self.own6, self.T, self.CODES, seed_days=self.sd, used=used)
        self.assertEqual(canon(rows), canon(self.ref(self.base))); self.assertNotIn((shift(self.T, -6), 'own'), used)

    def test_D4_build_reports_its_days_and_never_writes_the_own_store(self):
        import ll_l4_bandtable as BT
        before = sorted(os.listdir(self.own5)); f = os.path.join(self.t, 'd4', 'PCT_OWN_T.pkl'); os.makedirs(os.path.dirname(f))
        info = BT.build(self.own5, self.T, self.CODES, self.seed, f, seed_days=self.sd)
        self.assertEqual(info['own'], ['A1.S01', 'A1.S02']); self.assertEqual(info['days_own'], [shift(self.T, -5)])
        self.assertEqual(len(info['days_seed']), 30); self.assertEqual(sorted(os.listdir(self.own5)), before)   # seed days never written into the own store

    def test_D5_only_live_codes(self):
        import ll_l4_bandtable as BT, livelayer_v1_flow_v1 as FL
        lc = BT.live_codes(); P1, P2, P3 = FL.load_producers()
        self.assertEqual(len(lc), 2 + len(P1.SET) + len(P2.SET) + len(P3.SET)); self.assertIn('B3.S04', lc)
        self.assertNotIn('B1.S03.seen_at_e_off', lc)
        f = os.path.join(self.t, 'd5', 'PCT_OWN_T.pkl'); os.makedirs(os.path.dirname(f))
        info = BT.build(self.own0, shift(self.T, -20), self.CODES, self.seed, f, seed_days=self.sd)                          # 10 seed days: A1 from the table seed
        self.assertEqual(info['seed'], ['A1.S01', 'A1.S02', 'B1.S01'])
        b = BT.OwnBands(self.own0, os.path.join(self.t, 'c5'), self.seed, codes=self.CODES); b.load(self.T)
        self.assertEqual(b.info['seed'], ['A1.S01', 'A1.S02', 'B1.S01'])

    def test_D6_the_release_holds_the_manifest_not_the_days(self):
        """LIVE4 judge 23:4xZ: the seed DAYS are an OWN store, never in the release; the release holds their manifest"""
        import ll_l0_base as B
        self.assertFalse(os.path.exists(os.path.join(HOME, 'history', 'days')))
        man = os.path.join(HOME, 'history', 'SEED_DAYS_MANIFEST.tsv')
        if not os.path.isfile(man):
            self.skipTest('no seed days manifest in this home (a planted test home)')
        rows = B.manifest_rows(man); self.assertTrue(rows); self.assertIn('FORMAT.json', rows)
        self.assertTrue(all(len(s) == 16 for s, n in rows.values()))


if __name__ == '__main__':
    r = unittest.main(exit=False, verbosity=2).result
    n = r.testsRun; bad = len(r.failures) + len(r.errors)
    print('TESTS %s: %d of %d pass (test_v14_independent_v1)' % ('PASS' if not bad else 'FAIL', n - bad, n))
    sys.exit(0 if not bad else 1)
