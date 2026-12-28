#!/usr/bin/env python3
"""test_ll_modules_v1.py (Live/live_layer V1.2, LIVE4 helper 31 Oct 2026; ARCHITECTURE.md 12.1): the V1.2 modules of code/ (ll_l0_base,
ll_l1_paths, ll_l1_settings, ll_l2_pins, ll_l3_price, ll_l3_roster, ll_l4_catalog), each rule on planted inputs (seconds), and wherever V1.1
had the same function, the same answer as V1.1's OWN code (its text read from the V1.1 file in tree/ and run beside: the moved code is
proven to mean what it meant, not only to be the same text, which verbatim_v1.py proves).
  P1-P8  ll_l1_paths: each default names the file or folder V1.1's own line named from V1.1's place (abspath), and it exists (R4)
  P9     the live settings' env block is the five folders, so the service runs on these defaults (R4: what the service still uses)
  P10    the env is still read first (LIVELAYER_E_PX2 on a planted rule folder: refused by its sha16, the planted path named)
  S1-S4  ll_l1_settings: every refusal of load_settings with V1.1's own text; the merge; the env set by this call (S2b); roster(csv);
         = V1.1 on each case
  K1-K3  ll_l2_pins: the rule by sha16 (cached), a changed rule refused (named), pins with and without the maker
  R1-R4  ll_l3_price: bin_of on the edges, bin_row = V1.1 price.bin_row = engine.bin_row_t (dedupe, amount 0, order), iface_value,
         two bins refused
  W1-W2  ll_l3_roster: the switch by day (old before, new from), seen per folder; apply (none, kept, set, refused) = V1.1
  C1-C2  ll_l4_catalog: live_rows and seal_rows = V1.1 catalog_v3's on planted blocks; the 10 bookkeeping codes, none twice
  B1-B2  ll_l0_base: sha16_file = sha256[:16] (empty, 3 MB across the 1 MB chunk); day_start_us
  O1     REASONS, one definition: the seal's OUT_REASONS is out_v3's tuple, equal to V1.1 out_v2's (B5)
USE: python3 -B test_ll_modules_v1.py     (exit 0 = all pass)"""
import ast
import hashlib
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import unittest
import warnings

warnings.simplefilter('ignore', ResourceWarning)                 # V1.1's code opens files without with: as found
HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(os.path.dirname(HERE))
CODE = os.path.join(HOME, 'code')
LL = os.path.join(HOME, 'tree', 'team', 'LIVELAYER')
sys.path.insert(0, CODE)
import ll_l0_base as L0, ll_l1_paths as P, ll_l1_settings as ST, ll_l2_pins as PIN, ll_l3_price as PR, ll_l3_roster as RS, ll_l4_catalog as CAT  # noqa: E402
for _m in (L0, P, ST, PIN, PR, RS, CAT):
    assert os.path.dirname(os.path.abspath(_m.__file__)) == CODE, '%s not from code/: %s' % (_m.__name__, _m.__file__)


def v11_defs(rel, names, extra=None):
    """V1.1's own top-level statements of these names, from its file in tree/ (as written there), run in a namespace whose __file__ is
    that V1.1 file: what V1.1 computed, from V1.1's place"""
    path = os.path.join(LL, rel); src = open(path).read(); tree = ast.parse(src); lines = src.splitlines()
    ns = {'__file__': path, '__name__': 'v11_' + os.path.basename(rel)[:-3]}
    exec('import csv, datetime, hashlib, os, sys, importlib.util, io', ns)
    ns.update(extra or {})
    for n in tree.body:
        nm = getattr(n, 'name', None) or (n.targets[0].id if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) else None)
        if nm in names:
            exec(compile('\n'.join(lines[n.lineno - 1:n.end_lineno]), path, 'exec'), ns)
    missing = [x for x in names if x not in ns]
    assert not missing, 'V1.1 %s has no %s' % (rel, missing)
    return ns


class Paths(unittest.TestCase):
    def _same(self, mine, rel, name, env_unset=()):
        saved = {k: os.environ.pop(k) for k in env_unset if k in os.environ}
        try:
            v = v11_defs(rel, [name])[name]
        finally:
            os.environ.update(saved)
        self.assertEqual(os.path.abspath(mine), os.path.abspath(v), '%s: V1.2 %s, V1.1 %s' % (name, mine, v))
        self.assertTrue(os.path.exists(mine), 'not in the home: %s' % mine)

    def test_P1_feed_code(self):
        self._same(P.FEED_CODE_DEFAULT, 'code/livelayer_v1_feed_v5.py', 'FEED_CODE_DEFAULT')

    def test_P2_e_px2(self):
        self._same(P.E_PX2_DEFAULT, 'code/livelayer_v1_price.py', 'E_PX2_DEFAULT')

    def test_P3_price_maker(self):
        self._same(P.MAKER_DEFAULT, 'code/livelayer_v1_price.py', 'MAKER_DEFAULT')

    def test_P4_lab3_seal_and_bands(self):
        self._same(P.LAB3_DEFAULT, 'code/livelayer_v1_seal_v9.py', 'LAB3_DEFAULT')
        self._same(P.LAB3_DEFAULT, 'flow/livelayer_v1_band_v1.py', 'LAB3', env_unset=('LIVELAYER_LAB3',))

    def test_P5_pctmaker(self):
        self._same(P.PCTMAKER_DEFAULT, 'flow/livelayer_v1_band_v1.py', 'PCTMAKER')

    def test_P6_alarms_team(self):
        self._same(P.ALARMS_TEAM, 'code/livelayer_v1_alarms_v4.py', 'R')
        for sub in ('RESEARCH/tools/alarms', 'BED/scripts/cusum/frozen_c22_7e2a11d33f0ed7f4', 'RESEARCH/alarms'):
            self.assertTrue(os.path.isdir(P.ALARMS_TEAM + '/' + sub), sub)

    def test_P7_flow_producers(self):
        self._same(P.PRODUCER_DIR, 'flow/livelayer_v1_flow_v1.py', 'PRODUCER_DIR')

    def test_P8_nautilus(self):
        self._same(P.NAUTILUS_DEFAULT, 'indicators/livelayer_v1_ind_v2.py', 'PRODUCER_DEFAULT')

    def test_P9_the_service_runs_on_the_defaults(self):
        s = json.load(open(os.path.join(LL, 'launchd', 'settings_shadow_v8.json')))
        self.assertEqual(sorted(s['env']), sorted(ST.ENV_ALLOWED))
        for k in ('LIVELAYER_NAUTILUS', 'LIVELAYER_PRODUCERS', 'LIVELAYER_CARDS', 'LIVELAYER_PRICE_MAKER'):
            self.assertNotIn(k, s['env'])

    def test_P10_env_first(self):
        t = tempfile.mkdtemp(prefix='ll_p10_'); f = os.path.join(t, 'px3s_v2.py')
        shutil.copy(os.path.join(P.E_PX2_DEFAULT, 'px3s_v2.py'), f); open(f, 'a').write('# changed\n')
        old, PIN._V = PIN._V, None; saved = os.environ.get('LIVELAYER_E_PX2'); os.environ['LIVELAYER_E_PX2'] = t
        try:
            with self.assertRaises(ImportError) as c:
                PIN.load_rule()
            self.assertIn(f, str(c.exception)); self.assertIn('not the pinned c835e40ae004cdd2', str(c.exception))
        finally:
            PIN._V = old
            if saved is None:
                os.environ.pop('LIVELAYER_E_PX2', None)
            else:
                os.environ['LIVELAYER_E_PX2'] = saved


V11_SET = None


def v11_settings():
    global V11_SET
    if V11_SET is None:
        V11_SET = v11_defs('code/livelayer_v1_shadow_v18.py', ['DEFAULTS', 'ENV_REQUIRED', 'ENV_ALLOWED', 'load_settings', 'roster'])
    return V11_SET


class Settings(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.mkdtemp(prefix='ll_set_'); self.env = {k: os.path.join(self.t, k) for k in ST.ENV_ALLOWED}
        for d in self.env.values():
            os.makedirs(d)
        self.saved = dict(os.environ)

    def tearDown(self):
        os.environ.clear(); os.environ.update(self.saved)

    def both(self, cfg):
        """(V1.2's answer, V1.1's answer): the settings or the refusal's text"""
        out = []
        for f in (ST.load_settings, v11_settings()['load_settings']):
            try:
                out.append(('ok', f(json.loads(json.dumps(cfg)))))
            except ValueError as e:
                out.append(('refused', str(e)))
        return out

    def test_S1_refusals_as_V1_1(self):
        base = dict(feed_root='f', roster_csv='r', state_dir='s', env=dict(self.env))
        cases = [dict(base, nope=1), {k: v for k, v in base.items() if k != 'feed_root'}, dict(base, state_dir=''),
                 dict(base, env=dict(self.env, LIVELAYER_X='y')), dict(base, env={k: v for k, v in self.env.items() if k != 'LIVELAYER_C22'}),
                 dict(base, env=dict(self.env, LIVELAYER_LAB3=os.path.join(self.t, 'missing')))]
        want = ['unknown keys', 'feed_root missing', 'state_dir missing', 'env: unknown', 'missing [\'LIVELAYER_C22\']', 'not a folder']
        for c, w in zip(cases, want):
            a, b = self.both(c)
            self.assertEqual(a[0], 'refused', c); self.assertIn(w, a[1]); self.assertEqual(a, b)

    def test_S2_merge_and_env_as_V1_1(self):
        cfg = dict(feed_root='f', roster_csv='r', state_dir='s', env=dict(self.env), poll_s=0.5)
        a, b = self.both(cfg)
        self.assertIsNone(a[1].pop('export_dir'))                      # V1.3: the one new key, off by default; every other key as V1.1
        self.assertIsNone(a[1].pop('bands_seed')); self.assertEqual(a[1].pop('outside_roots'), [])   # V1.4: two keys, off by default
        self.assertEqual(a[1].pop('live_roots'), []); self.assertEqual(a[1].pop('own_roots'), []); self.assertIsNone(a[1].pop('seed_days'))        # V1.4.1: the allow lists, empty by default (a strict start refuses them empty)
        self.assertEqual(a, b); s = a[1]
        self.assertEqual(s['poll_s'], 0.5); self.assertEqual(s['ckpt_s'], 60); self.assertEqual(s['feed_code'], self.env['LIVELAYER_FEED_CODE'])
        self.assertEqual(os.environ['LIVELAYER_C22'], self.env['LIVELAYER_C22'])
        self.assertEqual({k: v for k, v in ST.DEFAULTS.items() if k not in ('export_dir', 'bands_seed', 'outside_roots', 'live_roots', 'own_roots', 'seed_days')}, v11_settings()['DEFAULTS']); self.assertEqual(ST.ENV_ALLOWED, v11_settings()['ENV_ALLOWED'])

    def test_S2b_env_set_by_this_call(self):
        for k in ST.ENV_ALLOWED:
            os.environ.pop(k, None)
        ST.load_settings(dict(feed_root='f', roster_csv='r', state_dir='s', env=dict(self.env)))
        self.assertEqual({k: os.environ.get(k) for k in ST.ENV_ALLOWED}, self.env)    # the alarms, lab3, the feed and the seal child read it

    def test_S3_feed_code_kept_when_given(self):
        s = ST.load_settings(dict(feed_root='f', roster_csv='r', state_dir='s', env=dict(self.env), feed_code='mine'))
        self.assertEqual(s['feed_code'], 'mine')

    def test_S4_roster_csv_as_V1_1(self):
        p = os.path.join(self.t, 'R.csv')
        open(p, 'w').write('# planted\ncoin,binance_symbol\nBTC,BTCUSDT\nETH,\nAAA,AAAUSDC\n')
        got = ST.roster(p)
        self.assertEqual(got, {'BTC': ('BTCUSDT', 'BTCUSDC'), 'ETH': ('ETHUSDT', 'ETHUSDC'), 'AAA': ('AAAUSDC', None)})
        self.assertEqual(got, v11_settings()['roster'](p))


class Pins(unittest.TestCase):
    def test_K1_rule_by_sha16_cached(self):
        a = PIN.load_rule(); b = PIN.load_rule()
        self.assertIs(a, b); self.assertTrue(hasattr(a, 'bins_3s_v2'))
        self.assertEqual(L0.sha16_file(a.__file__), PIN.PX3S_V2_SHA16)

    def test_K2_changed_rule_refused(self):
        t = tempfile.mkdtemp(prefix='ll_k2_'); f = os.path.join(t, 'px3s_v2.py')
        shutil.copy(os.path.join(P.E_PX2_DEFAULT, 'px3s_v2.py'), f); open(f, 'a').write('\n')
        old, PIN._V = PIN._V, None
        try:
            with self.assertRaises(ImportError) as c:
                PIN.load_rule(t)
            self.assertIn('refused (the PRICE rule is imported by sha16)', str(c.exception)); self.assertIn(L0.sha16_file(f), str(c.exception))
        finally:
            PIN._V = old

    def test_K3_pins(self):
        p = PIN.pins(P.E_PX2_DEFAULT, P.MAKER_DEFAULT)
        self.assertEqual(p, {'px3s_v2.py': PIN.PX3S_V2_SHA16, 'make_price_past_v1.py': PIN.MAKE_PRICE_PAST_SHA16})
        self.assertEqual(PIN.pins(P.E_PX2_DEFAULT, os.path.join(tempfile.mkdtemp(), 'none.py')), {'px3s_v2.py': PIN.PX3S_V2_SHA16})


def v11_price():
    saved = list(sys.path)
    try:
        sp = importlib.util.spec_from_file_location('v11_livelayer_v1_price', os.path.join(LL, 'code', 'livelayer_v1_price.py'))
        m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    finally:
        sys.path[:] = saved
    return m


class Price(unittest.TestCase):
    ROWS = [dict(t_ex_us=1_792_972_801_200_000 + k * 97_000, id=500 + (k % 7), px=100.0 + k / 10, qty=0.0 if k == 3 else 1.0 + k,
                 buyer_maker=bool(k % 2)) for k in (5, 1, 3, 0, 2, 6, 4, 8)]

    def test_R1_bin_of_edges(self):
        self.assertEqual(PR.bin_of(0), 1); self.assertEqual(PR.bin_of(2_999_999), 1); self.assertEqual(PR.bin_of(3_000_000), 2)
        self.assertEqual(PR.bin_of(1_792_972_800_000_000), 1_792_972_800 // 3 + 1)

    def test_R2_bin_row_as_V1_1_and_the_engine(self):
        rows = [r for r in self.ROWS if PR.bin_of(r['t_ex_us']) == PR.bin_of(self.ROWS[3]['t_ex_us'])]
        mine = PR.bin_row(rows)
        self.assertIsNotNone(mine)
        self.assertEqual(mine, v11_price().bin_row(rows))
        import livelayer_v1_engine_v17 as EN
        self.assertEqual(os.path.dirname(os.path.abspath(EN.__file__)), CODE)
        self.assertEqual(mine, EN.bin_row_t([(r['t_ex_us'], r['id'], r['px'], r['qty'], r['buyer_maker']) for r in rows]))
        self.assertIsNone(PR.bin_row([])); self.assertIsNone(PR.bin_row([dict(rows[0], qty=0)]))

    def test_R3_iface_value(self):
        self.assertEqual(PR.iface_value(None), (None, None, 0))
        self.assertEqual(PR.iface_value((6, 5123, 100.5, 4, 1.0, 2.0, 101.0, 99.0)), (5_123_000, 100.5, 4))

    def test_R4_two_bins_refused(self):
        with self.assertRaises(AssertionError):
            PR.bin_row([dict(self.ROWS[0], t_ex_us=1_000_000), dict(self.ROWS[1], t_ex_us=4_000_000)])


class Roster(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.mkdtemp(prefix='ll_rs_'); self.old = os.path.join(self.t, 'old'); self.new = os.path.join(self.t, 'new')
        for d, coins in ((self.old, 'X\nY\n'), (self.new, 'X\nY\nZ\n')):
            os.makedirs(d); open(os.path.join(d, 'ROSTER_20261019.csv'), 'w').write('# r\ncoin\n' + coins)

    def test_W1_switch_by_day(self):
        sw = RS.SwitchRoster(self.old, self.new, '20261021')
        self.assertEqual(sw.coins(L0.day_start_us(20261020)), frozenset('XY')); self.assertEqual(sw.coins(L0.day_start_us(20261021)), frozenset('XYZ'))
        self.assertEqual(sorted(sw.seen), ['new:ROSTER_20261019.csv', 'old:ROSTER_20261019.csv'])
        self.assertEqual(sw.folder, '%s until 20261021, then %s' % (self.old, self.new)); self.assertTrue(sw.same(self.new, 20261021))

    def test_W2_apply(self):
        import livelayer_v1_a1_v3 as A1B

        class E(object):
            pass
        e = E(); e.a1 = A1B.A1Live(['X'], L0.day_start_us(20261020), None, A1B.Roster(folder=self.old))
        self.assertIsNone(RS.apply(e, None))
        self.assertEqual(RS.apply(e, {'from_day': '20261021', 'dir': self.new}), 'A1 ROSTER SWITCH set: %s' % e.a1.roster.folder)
        self.assertEqual(RS.apply(e, {'from_day': '20261021', 'dir': self.new}), 'A1 ROSTER SWITCH kept: %s' % e.a1.roster.folder)
        with self.assertRaises(ValueError):
            RS.apply(e, {'from_day': '20261022', 'dir': os.path.join(self.t, 'missing')})
        self.assertEqual(type(e.a1.roster).__module__, 'll_l3_roster')


class Catalog(unittest.TestCase):
    BLOCKS = [dict(code='PRICE', step_s=3, kind='CLOCK', dtype='d', inputs='trades', card='', rule='px3s'),
              dict(code='A1.S01', step_s=5, kind='CLOCK', dtype='<f8', inputs='liq', card='', rule='A1'),
              dict(code='NAUTILUS.S01', step_s=60, kind='CLOCK', dtype='<f8', inputs='t', card='', rule='n', block='ind', unit='price'),
              dict(code='A01', step_s='event', kind='ROWS', dtype='rows', inputs='alarms', card='cc22a745e126fbc6'),
              dict(code='C0', step_s=3, kind='CLOCK', inputs='PRICE')]

    def test_C1_rows_as_V1_1(self):
        v = v11_defs('code/livelayer_v1_catalog_v3.py', ['SEAL_CODES', 'live_rows', 'seal_rows'])
        self.assertEqual(CAT.live_rows(self.BLOCKS), v['live_rows'](self.BLOCKS)); self.assertEqual(CAT.seal_rows(), v['seal_rows']())
        r = {x['code']: x for x in CAT.live_rows(self.BLOCKS)}
        self.assertEqual((r['PRICE']['store'], r['PRICE']['clock']), ('BIN', '')); self.assertEqual((r['A01']['store'], r['A01']['clock']), ('ROWS', 'event'))
        self.assertEqual((r['A1.S01']['store'], r['A1.S01']['clock'], r['A1.S01']['block']), ('CLOCK', '5', 'engine'))
        self.assertEqual(r['NAUTILUS.S01']['block'], 'ind'); self.assertEqual(r['C0']['block'], 'alarms')

    def test_C2_bookkeeping_codes(self):
        codes = [x['code'] for x in CAT.seal_rows()]
        self.assertEqual(len(codes), 10); self.assertEqual(len(set(codes)), 10); self.assertIn('LIVE.C0_FIRE_INPUT_HOLED', codes)


class Base(unittest.TestCase):
    def test_B1_sha16_file(self):
        t = tempfile.mkdtemp(prefix='ll_b1_')
        for n, b in (('empty', b''), ('big', bytes(range(256)) * 12289)):
            p = os.path.join(t, n); open(p, 'wb').write(b)
            self.assertEqual(L0.sha16_file(p), hashlib.sha256(b).hexdigest()[:16])
            self.assertEqual(L0.sha16_file(p), v11_price().sha16_file(p))

    def test_B2_day_start_us(self):
        self.assertEqual(L0.day_start_us(20261026), 1792972800 * 1_000_000); self.assertEqual(L0.day_start_us('20261025'), 1792886400 * 1_000_000)
        self.assertEqual((L0.US, L0.BIN_US), (1_000_000, 3_000_000))


class Reasons(unittest.TestCase):
    def test_O1_one_reasons(self):
        import livelayer_v1_seal_v9 as SEAL, livelayer_v1_out_v3 as OUT
        self.assertEqual(os.path.dirname(os.path.abspath(SEAL.__file__)), CODE)
        self.assertIs(SEAL.OUT_REASONS, OUT.REASONS)
        v2 = [n for n in ast.parse(open(os.path.join(LL, 'code', 'livelayer_v1_out_v2.py')).read()).body
              if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'REASONS'][0]
        self.assertEqual(OUT.REASONS, ast.literal_eval(v2.value))


if __name__ == '__main__':
    r = unittest.main(exit=False, verbosity=2).result
    n = r.testsRun; bad = len(r.failures) + len(r.errors)
    print('TESTS %s: %d of %d pass (test_ll_modules_v1)' % ('PASS' if not bad else 'FAIL', n - bad, n))
    sys.exit(1 if bad else 0)
