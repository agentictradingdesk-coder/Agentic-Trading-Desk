"""EDGE2 6.19 tests FIRST for pct_maker.py (T3, T4, T9 of PLAN_6_19_V1): the PCT part of D made from lab_days = the rows EDGE1's
levels_x1_v1.rows_for_x1 makes from the source rows (the rule imported, never re-made); written through lab3_tb (TABLE kind) and read
back equal; no lookahead (D itself and days before the window change nothing); the purpose is fixed in code (build).
Planted: producer X1.TEST, names S01 (14 and 30 days, none 1.25e-05) and S02 (30 only, no none), 2 coins, 31 days, 60 s clock.
Run: PYTHONPATH=/tmp/pa_vm python3 -m unittest test_pct_maker_v1 (LAB3_DIR, LEVELS, X1LEV, TBM, PM to point elsewhere)"""
import datetime, importlib.util, os, struct, sys, tempfile, unittest
from decimal import Decimal
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
def _team(h):
    while h != os.path.dirname(h) and not os.path.isdir(os.path.join(h, 'LAB3', 'code')): h = os.path.dirname(h)
    return h                                   # the team home: the first folder above holding LAB3/code (staged or landed)
TEAM = _team(HERE)
for p in (os.environ.get('LAB3_DIR') or os.path.join(TEAM, 'LAB3', 'code'),
          os.environ.get('LEVELS') or os.path.join(TEAM, 'BED', 'seats', 'EDGE1', 'proposals', 'pct'),
          os.environ.get('X1LEV') or os.path.join(TEAM, 'BED', 'seats', 'EDGE1', 'proposals', 'pctx'),
          os.path.join(TEAM, 'LAB3', 'code', 'lab')):
    sys.path.insert(0, p)
import pyarrow as pa  # noqa: E402
import levels_bin_v2 as V2B  # noqa: E402
import levels_x1_v1 as LX  # noqa: E402
from lab3 import write as W, days as DY  # noqa: E402


def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp)
    sys.modules[name] = m; sp.loader.exec_module(m); return m


from lab3 import tb as TB  # noqa: E402  (the home, 6.12c landed)
PM = load(os.environ.get('PM') or os.path.join(HERE, '..', 'code', 'pct_maker.py'), 'pct_maker')

US = 1_000_000
G = 'TEST'; P = 'X1.' + G
COINS = ['BTC', 'ETH']
D = 20251201
NONE = Decimal('1.25e-05')


def shift(day, k):
    return int((datetime.datetime.strptime(str(day), '%Y%m%d') + datetime.timedelta(days=k)).strftime('%Y%m%d'))


def d0(day):
    return int(datetime.datetime.strptime(str(day), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) * US


class Rules:
    """the RulesX interface on two planted names (the rule files' parsing is EDGE1's T1)"""
    def __init__(self):
        self.rule = {(G, 'S01'): dict(cls='F03', step=60 * US, windows=(14, 30), min_count=50, none=NONE),
                     (G, 'S02'): dict(cls='F06', step=60 * US, windows=(30,), min_count=50, none=None)}
        self.step = {(P, n): r['step'] for (g, n), r in self.rule.items()}
        self.fires = set()
    group = staticmethod(LX.RulesX.group)
    table_names = LX.RulesX.table_names
    windows_of = LX.RulesX.windows_of
    classify_for = LX.RulesX.classify_for
    by_owner = LX.RulesX.by_owner


def spec_day(day, seed):
    rng = np.random.default_rng(seed); out = {}
    for name in ('S01', 'S02'):
        for coin in COINS:
            s = []
            for m in range(0, 1440, 3):
                u = rng.random()
                v = None if u < 0.05 else (0.0 if u < 0.1 else (float(NONE) if (u < 0.15 and name == 'S01') else float(np.round(rng.normal(0, 2), 6))))
                s.append((m * 60, v))
            out[(name, coin)] = s
    return out


def rows_of(spec, day):
    r = {k: [] for k in ('day', 'as_of_us', 'known_at_us', 'value_kind', 'value_bits', 'value_txt', 'empty_reason', 'stale')}
    for off, v in spec:
        a = d0(day) + off * US
        r['day'].append(day); r['as_of_us'].append(a); r['known_at_us'].append(a)
        r['value_kind'].append(1 if v is not None else 0)
        r['value_bits'].append(struct.unpack('<Q', struct.pack('<d', v))[0] if v is not None else None)
        r['value_txt'].append(None); r['empty_reason'].append(None if v is not None else 'NO_HISTORY'); r['stale'].append(0)
    return r


def table_of(spec, day):
    c = {k: [] for k in LX.READ_COLS}
    for (name, coin), s in sorted(spec.items()):
        for off, v in s:
            a = d0(day) + off * US
            c['name'].append(name); c['coin'].append(coin); c['as_of_us'].append(a); c['value_kind'].append(1 if v is not None else 0)
            c['value_f64'].append(v if v is not None else float('nan')); c['known_at_us'].append(a)
    return pa.table(c)


def plant(days, seed0=0, change=None):
    root = tempfile.mkdtemp(prefix='pm_'); specs = {}
    cat = {'%s.%s' % (P, n): {'kind': 'CLOCK', 'clock': 60, 'exact_k': False, 'scope': 'coin'} for n in ('S01', 'S02')}
    for i, day in enumerate(days):
        sp_ = spec_day(day, seed0 + i)
        if change and day in change:
            sp_ = spec_day(day, 10_000 + i)
        specs[day] = sp_
        codes = {'%s.%s' % (P, n): {'step': 60, 'kind': 'NUMBER', 'rows': {c: rows_of(sp_[(n, c)], day) for c in COINS}} for n in ('S01', 'S02')}
        W.write_part(root, day, P, codes, COINS, catalog=cat)
    return root, specs


def oracle_rows(specs, Dd, rules):
    """EDGE1's path on the source rows: summaries of the source tables, rows_for_x1"""
    summ = {str(d): dict(day=str(d), producer=P, edition='x1', rows=V2B.summarize_fast(table_of(s, d), P, rules, str(d))) for d, s in specs.items()}
    sD = summ[str(Dd)]
    sums = {str(shift(Dd, -j)): summ[str(shift(Dd, -j))] for j in range(1, 31) if str(shift(Dd, -j)) in summ}
    return LX.rows_for_x1(P, str(Dd), sD, sums, rules)


def canon(rows):
    """rows with floats as their bits (NaN equals NaN, -0.0 apart from 0.0)"""
    return [{k: (struct.pack('<d', v) if isinstance(v, float) else v) for k, v in r.items()} for r in rows]


DAYS = [shift(D, -k) for k in range(30, -1, -1)]          # D-30 .. D


class T3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules = Rules()
        cls.root, cls.specs = plant(DAYS)

    def test_T3_rows_equal_source_path(self):
        got = PM.pct_rows(DY.Days(self.root, PM.PURPOSE), G, D, self.rules)
        want = oracle_rows(self.specs, D, self.rules)
        self.assertEqual(len(got), len(want)); self.assertGreater(len(want), 0)
        self.assertTrue(any(r['code'] == 'CUTS' for r in want))
        for a, b in zip(got, want):
            self.assertEqual(set(a), set(b))
            for k in a:
                x, y = a[k], b[k]
                if isinstance(x, float) and isinstance(y, float):
                    self.assertEqual(struct.pack('<d', x), struct.pack('<d', y), (a['metric'], a['owner'], k))
                else:
                    self.assertEqual(x, y, (a['metric'], a['owner'], k))

    def test_T3b_written_and_read_back(self):
        ix = PM.make_pct_day(self.root, D, {G: self.rules})
        t = TB.read_table(DY.Days(self.root, 'build'), 'PCTX', D)
        rows = PM.pct_rows(DY.Days(self.root, PM.PURPOSE), G, D, self.rules)
        self.assertEqual(t.num_rows, len(rows))
        self.assertEqual(t.to_pylist()[0]['metric'], rows[0]['metric'])
        self.assertIn('%d/%s' % (shift(D, -1), P), ix['inputs']); self.assertIn('%d/%s' % (shift(D, -30), P), ix['inputs'])
        self.assertIn('%d/%s' % (D, P), ix['inputs'])                      # D's part gives the KEYS only (which names, owners), as
        # levels_x1_v1's worker; its values never enter (T4): an input so a rebuilt D reads STALE_INPUT

    def test_T3c_by_name_equals_whole(self):
        rd = DY.Days(self.root, PM.PURPOSE)
        a = PM.pct_rows(rd, G, D, self.rules, by_name=True); b = PM.pct_rows(rd, G, D, self.rules, by_name=False)
        self.assertEqual(len(a), len(b)); self.assertGreater(len(a), 0)
        for x, y in zip(a, b):
            self.assertEqual(set(x), set(y))
            for k in x:
                if isinstance(x[k], float) and isinstance(y[k], float):
                    self.assertEqual(struct.pack('<d', x[k]), struct.pack('<d', y[k]), k)
                else:
                    self.assertEqual(x[k], y[k], k)
        ua, ub = [], []
        PM.pct_rows(rd, G, D, self.rules, used=ua, by_name=True); PM.pct_rows(rd, G, D, self.rules, used=ub, by_name=False)
        self.assertEqual(ua, ub)

    def test_T3e_name_without_rows(self):                     # a ruled name with no coin rows (a MARKET-only name): by name = whole
        R = Rules(); R.rule = dict(R.rule); R.rule[(G, 'S03')] = dict(cls='F06', step=60 * US, windows=(30,), min_count=50, none=None)
        R.step = {(P, n): r['step'] for (g, n), r in R.rule.items()}
        rd = DY.Days(self.root, PM.PURPOSE)
        a = PM.pct_rows(rd, G, D, R, by_name=True); b = PM.pct_rows(rd, G, D, R, by_name=False)
        self.assertEqual(len(a), len(b)); self.assertGreater(len(a), 0)
        self.assertFalse(any(r['metric'].endswith('.S03') for r in a))
        for x, y in zip(a, b):
            self.assertEqual(sorted(x), sorted(y))

    def test_T3f_inputs_exactly_D_and_its_window(self):            # the inputs list: D, then D-1 back to D-W where built, nothing else
        W = PM.window_of(G, self.rules)
        days = [shift(D, -k) for k in range(W + 1, -1, -1)]              # D-W-1 .. D: a window too long would read D-W-1
        root, _ = plant(days); used = []
        PM.pct_rows(DY.Days(root, PM.PURPOSE), G, D, self.rules, used=used)
        want = [(int(D), P)] + [(int(shift(D, -j)), P) for j in range(1, W + 1)]
        self.assertEqual([(int(d), p) for d, p in used], want)

    def test_T9_purpose_fixed(self):
        self.assertEqual(PM.PURPOSE, 'build')
        import inspect
        self.assertNotIn('purpose', inspect.signature(PM.make_pct_day).parameters)


class T4(unittest.TestCase):
    def test_T4_window_edges(self):
        rules = Rules()
        base_root, _ = plant(DAYS)
        base = PM.pct_rows(DY.Days(base_root, PM.PURPOSE), G, D, rules)
        r_d, _ = plant(DAYS, change={D})                                   # D itself changed: nothing moves
        self.assertEqual(canon(PM.pct_rows(DY.Days(r_d, PM.PURPOSE), G, D, rules)), canon(base))
        r_15, _ = plant(DAYS, change={shift(D, -15)})                      # D-15: 14-day rows same, 30-day rows move
        got = PM.pct_rows(DY.Days(r_15, PM.PURPOSE), G, D, rules)
        self.assertEqual(canon([r for r in got if r['window'] == 14]), canon([r for r in base if r['window'] == 14]))
        self.assertNotEqual(canon([r for r in got if r['window'] == 30]), canon([r for r in base if r['window'] == 30]))
        r_14, _ = plant(DAYS, change={shift(D, -14)})                      # D-14: inside the 14-day window
        got = PM.pct_rows(DY.Days(r_14, PM.PURPOSE), G, D, rules)
        self.assertNotEqual(canon([r for r in got if r['window'] == 14]), canon([r for r in base if r['window'] == 14]))

    def test_T4b_missing_window_day_not_filled(self):
        rules = Rules()
        root, _ = plant([d for d in DAYS if d != shift(D, -20)])
        got = PM.pct_rows(DY.Days(root, PM.PURPOSE), G, D, rules)
        self.assertTrue(all(r['code'] == 'NOT_FILLED' for r in got if r['window'] == 30))
        self.assertTrue(any(r['code'] != 'NOT_FILLED' for r in got if r['window'] == 14))


if __name__ == '__main__':
    unittest.main()
