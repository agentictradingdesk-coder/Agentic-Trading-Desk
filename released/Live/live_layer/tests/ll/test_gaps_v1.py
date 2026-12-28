#!/usr/bin/env python3
"""test_gaps_v1.py (Live/live_layer V1.2, LIVE4 helper 31 Oct 2026; DESIGN 5.4 'Gap tests'; MAP s7 G1, G2): the rules no V1.1 suite pins,
each on planted inputs, the live layer's code from code/ only (every module asserted by its file).
  G1  THE INSTALLED ENTRY, as the plist runs it: `python -B code/livelayer_v1_shadow_v18.py --settings <json>` (the service's settings
      and environment, a planted world with the recorder's files of the last seconds; run_s 6, ckpt_s 2, status_s 2: a COLD start, forked checkpoints, a status, the stop): rc 0,
      'SHADOW START livelayer_v1_shadow_v18: COLD', 'DOWNTIME END unknown', a STATUS, 'down: run_s 6', warm_up, both slots, a transport
      file; every LIVELAYER module of that process from code/, none from tree/ (tests/ll/kit/loaded_hook); a second start WARM from its
      slot ('DOWNTIME END short'); `--downtime ... --reason` then a start: 'DOWNTIME END planned'; a bad argv and an unknown settings key:
      rc 2 with their lines
  G2  the class names inside a slot (read, never imported) are V1.1's (D2): livelayer_v1_a1_v3.A1Live, Roster, Thin,
      livelayer_v1_out_v3.MetricStore, livelayer_v1_feed_v5.Part, and no other LIVELAYER name (no ll_ name)
  G2b R9 named: a slot written WITH an A1 roster switch names ll_l3_roster.SwitchRoster (V1.1: livelayer_v1_roster_switch_v1), so it is
      not readable across editions; the live settings (settings_shadow_v8.json) set no a1_roster_switch
  G4  B1 named, not fixed (D6): Engine.add_coin with the indicators on raises KeyError (coin, minute) at the next minute end
  G6  D4: the seal's sources name the code that ran: V1.2's files (ll_l0_base, ll_l1_paths, ll_l2_pins, ll_l3_price, ll_l4_catalog in place
      of V1.1's price and catalog_v3) with their sha16, the indicators' file when the block is on, the rule's two pins
  G7  the copies still read the env first (band_v1 LAB3; alarms_v4 SCOUT, C22, CARDS; ind_v2 NAUTILUS; flow_v1 PRODUCERS; feed_v5 FEED
      code), and without the env they fall on ll_l1_paths' defaults, which load (the producers by their pins)
  G5  the bands' table child runs code/livelayer_v1_band_v1.py by its path (R5): prefetch starts it, it writes the table file whole,
      its modules come from code/ (ll_l1_paths: the LAB3 and PCTMAKER defaults), and the next prefetch takes the table
USE: python3 -B test_gaps_v1.py     (exit 0 = all pass)"""
import json
import os
import pickle
import subprocess
import sys
import tempfile
import time
import unittest
import warnings

warnings.simplefilter('ignore', ResourceWarning)
HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(os.path.dirname(HERE))
CODE = os.path.join(HOME, 'code')
ENTRY = os.path.join(CODE, 'livelayer_v1_shadow_v21.py')
HOOK = os.path.join(HERE, 'kit', 'loaded_hook')
sys.path.insert(0, HERE)
import kit_v1 as KIT          # noqa: E402
D2 = {'livelayer_v1_a1_v3.A1Live', 'livelayer_v1_a1_v3.Roster', 'livelayer_v1_a1_v3.Thin', 'livelayer_v1_out_v3.MetricStore',
      'livelayer_v1_feed_v5.Part'}


def ll_names(names):
    return {n for n in names if n.startswith(('livelayer', 'll_'))}


class Entry(unittest.TestCase):
    """G1, G2: the installed entry as a process (the real clock: a few seconds)"""

    @classmethod
    def setUpClass(cls):
        cls.t = tempfile.mkdtemp(prefix='ll_g1_'); cls.w = os.path.join(cls.t, 'world'); cls.ch = os.path.join(cls.t, 'children')
        os.makedirs(cls.ch); KIT.make_world(cls.w, HOME)
        sys.path.insert(0, CODE)
        import livelayer_v1_feed_v5 as FD                                 # the kit below takes this one (code/), never tree's
        assert os.path.dirname(os.path.abspath(FD.__file__)) == CODE
        K = KIT.load_kit(HOME); now = time.time_ns()                      # a few seconds of the recorder's files, up to now
        sim = K.Sim(os.path.join(cls.w, 'feed'), now - 9 * KIT.NS); sim.run(K.planted(now - 8 * KIT.NS, now - KIT.NS, seed=3), now); sim.close()
        s = KIT.settings(cls.w, HOME, sys.executable); s.update(run_s=6, ckpt_s=2, status_s=2)
        cls.sp = os.path.join(cls.t, 'settings.json'); json.dump(s, open(cls.sp, 'w'))
        env = {k: v for k, v in os.environ.items() if not k.startswith('LIVELAYER_') and k not in ('METRICS_V1', 'FEED_CODE')}
        env.update(LIVELAYER_LAB_DAYS=os.path.join(cls.w, 'lab_days'), LIVELAYER_REAL_ROOT=os.path.join(cls.w, 'out'), OMP_NUM_THREADS='1',
                   PYTHONDONTWRITEBYTECODE='1', LL_LOADED_DIR=cls.ch, LL_LOADED_HOME=HOME,
                   PYTHONPATH=os.pathsep.join([HOOK] + [p for p in os.environ.get('PYTHONPATH', '').split(os.pathsep) if p]))
        if KIT.v14(HOME):
            del env['LIVELAYER_LAB_DAYS']                                 # V1.4: the service has none (ll_l1_inputs refuses it)
        env['LIVELAYER_TEST_WORLD'] = '1'                                 # V1.4.1: a planted world opts out of the strict start by name
        cls.env = env
        cls.r1 = cls.entry([ENTRY, '--settings', cls.sp])
        cls.r2 = cls.entry([ENTRY, '--settings', cls.sp])
        cls.r3 = cls.entry([ENTRY, '--downtime', '--settings', cls.sp, '--reason', 'planted planned stop'])
        cls.r4 = cls.entry([ENTRY, '--settings', cls.sp])

    @classmethod
    def entry(cls, argv):
        return subprocess.run([sys.executable, '-B'] + argv, capture_output=True, text=True, env=cls.env, cwd=CODE, timeout=120)

    def test_G1a_cold_start_runs_and_stops(self):
        r = self.r1; out = r.stdout
        self.assertEqual(r.returncode, 0, out + r.stderr)
        self.assertIn('SHADOW START livelayer_v1_shadow_v21: COLD; IND on (producer pinned 2ad9df92f9f4f82f) coins 3', out)
        self.assertIn('DOWNTIME END unknown: no checkpoint', out); self.assertIn('STATUS ', out); self.assertIn('down: run_s 6', out)
        st = os.path.join(self.w, 'state')
        self.assertEqual(len(os.listdir(os.path.join(st, 'warm_up'))), 1)
        self.assertTrue(all(os.path.isfile(os.path.join(st, 'shadow_ckpt_%s.pkl' % x)) for x in 'AB'))
        self.assertGreaterEqual(len(os.listdir(os.path.join(st, 'tx'))), 1)

    def test_G1b_every_module_from_code(self):
        rows = []
        for n in sorted(os.listdir(self.ch)):
            rows += [l.split('\t') for l in open(os.path.join(self.ch, n)).read().splitlines()[1:]]
        ll = [r for r in rows if KIT.edition(HOME)[0] == 'code' and (r[0].startswith(('livelayer_v1_', 'll_')) or r[1].startswith(('code/', 'tree/team/LIVELAYER/')))]
        self.assertTrue(any(r[0] == 'livelayer_v1_engine_v17' and r[1] == 'code/livelayer_v1_engine_v17.py' for r in ll), ll)
        self.assertTrue(any(r[0] == 'll_l1_settings' for r in ll))
        bad = [r for r in ll if not r[1].startswith('code/')]
        self.assertEqual(bad, [], 'LIVELAYER modules not from code/ (R2)')

    def test_G1c_warm_restart_and_planned_downtime(self):
        self.assertEqual(self.r2.returncode, 0, self.r2.stdout + self.r2.stderr)
        self.assertIn('livelayer_v1_shadow_v21: WARM from shadow_ckpt_', self.r2.stdout); self.assertIn('DOWNTIME END short: down', self.r2.stdout)
        self.assertEqual(self.r3.returncode, 0); self.assertIn('DOWNTIME BEGIN planned: planted planned stop at', self.r3.stdout)
        self.assertEqual(self.r4.returncode, 0, self.r4.stdout + self.r4.stderr)
        self.assertIn('DOWNTIME END planned: planted planned stop; down', self.r4.stdout)
        rows = open(os.path.join(self.w, 'state', 'downtime', 'DOWNTIME_V1.tsv')).read().splitlines()
        self.assertEqual([r.split('\t')[:2] for r in rows[1:]], [['end', 'unknown'], ['end', 'short'], ['begin', 'planned'], ['end', 'planned']])

    def test_G1d_refusals(self):
        r = self.entry([ENTRY, '--nope'])
        self.assertEqual(r.returncode, 2); self.assertIn('USE: python3 -B livelayer_v1_shadow_v17.py --settings', r.stdout)   # B3: V1.1's text
        bad = os.path.join(self.t, 'bad.json'); json.dump(dict(json.load(open(self.sp)), nope=1), open(bad, 'w'))
        r = self.entry([ENTRY, '--settings', bad])
        self.assertEqual(r.returncode, 2); self.assertIn("SETTINGS ERROR unknown keys ['nope']", r.stdout)

    def test_G2_slot_class_names_are_V1_1s(self):
        for x in 'AB':
            names = KIT.pickle_names(open(os.path.join(self.w, 'state', 'shadow_ckpt_%s.pkl' % x), 'rb').read())
            self.assertEqual(ll_names(names), D2, 'slot %s: %s' % (x, sorted(ll_names(names))))


class RosterSwitchSlot(unittest.TestCase):
    def test_G2b_switch_in_a_slot_is_named(self):
        sys.path.insert(0, CODE)
        import livelayer_v1_a1_v3 as A1B, ll_l3_roster as RS
        self.assertEqual(os.path.dirname(os.path.abspath(RS.__file__)), CODE)
        t = tempfile.mkdtemp(prefix='ll_g2b_')
        for d in ('old', 'new'):
            os.makedirs(os.path.join(t, d)); open(os.path.join(t, d, 'ROSTER_20261019.csv'), 'w').write('coin\nX\n')
        a1 = A1B.A1Live(['X'], 1792886400 * 1_000_000, None, RS.SwitchRoster(os.path.join(t, 'old'), os.path.join(t, 'new'), '20261026'))
        self.assertIn('ll_l3_roster.SwitchRoster', KIT.pickle_names(pickle.dumps(dict(a1=a1), protocol=4)))
        live = json.load(open(os.path.join(HOME, 'tree', 'team', 'LIVELAYER', 'launchd', 'settings_shadow_v8.json')))
        self.assertNotIn('a1_roster_switch', live)


class AddCoin(unittest.TestCase):
    def test_G4_B1_add_coin_with_indicators_raises(self):
        sys.path.insert(0, CODE)
        import livelayer_v1_engine_v17 as EN
        self.assertEqual(os.path.dirname(os.path.abspath(EN.__file__)), CODE)
        S = 1792540800 * 1_000_000
        e = EN.Engine(dict(coins=['X'], start_us=S, alarms='none', ind=True))
        self.assertIsNotNone(e.ind, e.ind_refused)
        e.add_coin('Z', S)
        rows = [dict(coin=c, symbol=c + 'USDT', id=k, t_ex_us=S + k * 700_000, t_recv_us=S + k * 700_000 + 50_000, px=10.0 + k / 100,
                     qty=1.0, buyer_maker=bool(k % 2)) for k in range(1, 120) for c in ('X', 'Z')]
        e.feed('trade', rows, S + 85 * 1_000_000)
        with self.assertRaises(KeyError) as c:
            e.advance(S + 90 * 1_000_000)
        self.assertEqual(c.exception.args[0][0], 'Z')                      # MAP B1: KeyError ('Z', P) in _ind_minute


class BandChild(unittest.TestCase):
    def test_G5_band_child_by_path(self):
        """V1.4.1 (REVIEW_V1_4_R1 A10): the band table child is ll_l4_bandtable.py run BY PATH by the live kit's SpawnTask (the old
        livelayer_v1_band_v1 child is removed): its modules come from code/ and the pinned rule from tree/"""
        t = tempfile.mkdtemp(prefix='ll_g5_'); own = os.path.join(t, 'lab_days_live'); cache = os.path.join(t, 'cache'); ch = os.path.join(t, 'ch')
        w = os.path.join(t, 'w'); os.makedirs(ch); KIT.plant_seed(w)
        sys.path.insert(0, HERE)
        import test_v14_independent_v1 as V14
        V14.plant_days(own, 'A1', {'A1.S01': 5, 'A1.S02': 5}, [V14.shift(20261024, -j) for j in range(0, 15)], ['X', 'Y'])
        saved = dict(os.environ)
        os.environ.update(LL_LOADED_DIR=ch, LL_LOADED_HOME=HOME,
                          PYTHONPATH=os.pathsep.join([HOOK] + [p for p in os.environ.get('PYTHONPATH', '').split(os.pathsep) if p]))
        os.environ.pop('LIVELAYER_LAB3', None)
        try:
            sys.path.insert(0, CODE)
            import ll_l4_bandtable as BT
            self.assertEqual(os.path.dirname(os.path.abspath(BT.__file__)), CODE)
            b = BT.OwnBands(own, cache, KIT.seed_path(w), codes=('A1.S01', 'A1.S02')); b.load(20261025)
            self.assertFalse(b.prefetch(20261024, cache))                  # the child started
            p = b._task.proc
            self.assertEqual(p.args[-7:-5], [os.path.join(CODE, 'll_l4_bandtable.py'), 'build'])
            self.assertEqual(b._task.wait(300), 'OK')
            self.assertTrue(b.prefetch(20261024, cache)); self.assertEqual(b.loaded(), 20261024)
            pp, td, why = b.band('A1.S01', 'X', 1234.0, '', 20261025, table_day=20261024)
            self.assertEqual((td, why), (20261024, '')); self.assertGreater(pp, 0)
        finally:
            os.environ.clear(); os.environ.update(saved)
        rows = [l.split('\t') for l in open(os.path.join(ch, 'LOADED_own_table_child.tsv')).read().splitlines()[1:]]
        files = {r[0]: r[1] for r in rows}
        self.assertEqual(files.get('__main__'), 'code/ll_l4_bandtable.py'); self.assertEqual(files.get('ll_l1_paths'), 'code/ll_l1_paths.py')
        self.assertEqual(files.get('band_maker'), 'tree/team/PCTMAKER/code/band_maker.py')


class Sources(unittest.TestCase):
    def test_G6_seal_sources_name_the_V1_2_code(self):
        sys.path.insert(0, CODE)
        import livelayer_v1_engine_v17 as EN, livelayer_v1_seal_v9 as SEAL, ll_l0_base as L0
        self.assertEqual(os.path.dirname(os.path.abspath(SEAL.__file__)), CODE)
        S = 1792540800 * 1_000_000
        for ind, extra in ((False, ()), (True, ('livelayer_v1_ind_v2.py',))):
            e = EN.Engine(dict(coins=['X'], start_us=S, alarms='none', ind=ind))
            src = SEAL.sources(e)
            want = ('livelayer_v1_engine_v17.py', 'll_l0_base.py', 'll_l1_paths.py', 'll_l2_pins.py', 'll_l3_price.py', 'livelayer_v1_a1_v3.py',
                    'livelayer_v1_seal_v9.py', 'll_l4_catalog.py', 'livelayer_v1_out_v3.py', 'll_l4_seal_flow.py', 'livelayer_v1_alarms_v5.py') + extra   # V1.4: + ll_l4_seal_flow (D4)
            self.assertEqual({k: v for k, v in src.items() if k.endswith('.py') and k not in ('px3s_v2.py', 'make_price_past_v1.py')},
                             {f: L0.sha16_file(os.path.join(CODE, f)) for f in want})
            self.assertEqual((src['px3s_v2.py'], src['make_price_past_v1.py']), ('c835e40ae004cdd2', '7271bdff18991347'))


ENV_PROBE = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
import livelayer_v1_band_v1 as B, livelayer_v1_alarms_v5 as A, livelayer_v1_ind_v2 as I, livelayer_v1_flow_v1 as F, livelayer_v1_feed_v5 as FD
out = dict(lab3=B.LAB3, scout=A.SCOUT_DIR, c22=A.C22_DIR, cards=A.CARDS_DIR, feed=FD.feed_modules()[2])
for k, f in (('ind', lambda: I.load_producer()), ('flow', lambda: F.load_producers())):
    try:
        f(); out[k] = 'loaded'
    except Exception as e:
        out[k] = str(e)
print(json.dumps(out))
'''


class EnvFirst(unittest.TestCase):
    def probe(self, env):
        base = {k: v for k, v in os.environ.items() if not k.startswith('LIVELAYER_')}
        r = subprocess.run([sys.executable, '-B', '-c', ENV_PROBE, CODE], capture_output=True, text=True, env=dict(base, **env), timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout.strip().splitlines()[-1])

    def test_G7_the_copies_read_the_env_first(self):
        t = tempfile.mkdtemp(prefix='ll_g7_'); e = {k: os.path.join(t, k) for k in ('LIVELAYER_LAB3', 'LIVELAYER_SCOUT_ALARMS', 'LIVELAYER_C22',
                                                                                'LIVELAYER_CARDS', 'LIVELAYER_PRODUCERS')}
        e['LIVELAYER_NAUTILUS'] = os.path.join(t, 'prod_NAUTILUS_v4.py'); e['LIVELAYER_FEED_CODE'] = KIT.env_block(HOME)['LIVELAYER_FEED_CODE']
        got = self.probe(e)
        self.assertEqual((got['lab3'], got['scout'], got['c22'], got['cards']), (e['LIVELAYER_LAB3'], e['LIVELAYER_SCOUT_ALARMS'],
                                                                                e['LIVELAYER_C22'], e['LIVELAYER_CARDS']))
        self.assertIn('producer file %s missing' % e['LIVELAYER_NAUTILUS'], got['ind']); self.assertIn(e['LIVELAYER_PRODUCERS'], got['flow'])
        d = self.probe({})                                                 # no env: the defaults of ll_l1_paths, and they load
        T = os.path.join(HOME, 'tree', 'team')
        for k, want in (('lab3', T + '/LAB3/code'), ('scout', T + '/RESEARCH/tools/alarms'), ('cards', T + '/RESEARCH/alarms'),
                        ('feed', T + '/FEED/code')):
            self.assertEqual(os.path.abspath(d[k]), want, k)
        self.assertEqual((d['ind'], d['flow']), ('loaded', 'loaded'))


if __name__ == '__main__':
    t0 = time.time()
    r = unittest.main(exit=False, verbosity=2).result
    n = r.testsRun; bad = len(r.failures) + len(r.errors)
    print('TESTS %s: %d of %d pass (test_gaps_v1, %.0f s)' % ('PASS' if not bad else 'FAIL', n - bad, n, time.time() - t0))
    sys.exit(1 if bad else 0)
