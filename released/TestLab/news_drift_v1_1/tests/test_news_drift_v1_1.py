"""T2 tests of news_drift_v1_1, written before the code from SCOPE.md, answers.toml (command, input, output_row, claims C1-C12),
ASK.md (examples, design steps, meanings 1-7, rulings 1-4) and ARCHITECTURE.md, never from src/.

The planted shapes are copied from news_drift V1.0's locked T2 tests (testlab/tools/news_drift/tests/test_news_drift.py), because
this tool reads the same four sources the same way (ask "Data it reads": "The same four sources as V1.0, unchanged"):
- class.csv: the 24 columns of news_class CLASS_COLUMNS, known_at_utc integer microseconds UTC, under day=YYYYMMDD/class_*/class.csv;
- tone: a planted news reader module prod_reader_news_v3.NewsReader whose gdelt(D, kind) returns id, bad, tone as adapters_v1._rows
  reads them; item_id = the released sha16(id);
- prices: a planted guard module with COINS, ALLOWED_CD as (coin, 'YYYY-MM-DD') and prices(coin, t_from, t_to) copying guard_v8.prices:
  bins ending in (t_from, t_to] on the 3-second grid, natural-log prices, refusal "REFUSED: the price range reaches N day(s) that are
  not allowed" for a range touching a day not allowed (the guard day edges (d0, d0+86400]);
- cost: the real line "cost 0.17% round trip (HYPE 0.13%)".
The planted tests import the tool as `import news_drift_v1_1` and call news_drift_v1_1.main(argv). The test_real_* tests run the
card's one command (answers.toml command) on the real stores through subprocess.
"""
import calendar
import importlib.util
import json
import math
import random
import resource
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

CLASS_CODE = '${HOME_DIR}/volat_release/Live/news_class/current/code'
REAL_PACKS = '${HOME_DIR}/volat_store/news_class_v1/packs/news_v4'
CLASS_COLUMNS = ['item_id', 'row', 'coin', 'stream', 'kind', 'level', 'rule', 'match', 'quality', 'cluster_id', 'n_sources', 'spread_min',
                 'source', 'source_kind', 'family', 'trust', 'published_utc', 'known_at_utc', 'time_rule', 'first_poll_after_start', 'title',
                 'url', 'rules_sha', 'roster_sha']          # nc_l0_base.CLASS_COLUMNS, the real class.csv header (as V1.0's tests)
US = 1_000_000
COST_LINE = 'cost 0.17% round trip (HYPE 0.13%)'          # the real line of PASS_LINE_20261207T172455Z.txt (answers.toml input (4))
FILES = ('crypto', 'macro', 'political')                   # adapters_v1.FILES
OUTS = ('EVENTS', 'MATCHED', 'TABLE', 'BIG_FALLS', 'COUNTS')   # ask Output
TOL = 1e-6


def day0(d):
    """unix s of 00:00Z of YYYYMMDD"""
    return calendar.timegm(time.strptime(d, '%Y%m%d'))


D = '20260217'                                             # ask Example 2's day (H2)
D0 = day0(D)
T = D0 + 40500                                             # 11:15:00Z, the Hormuz story's first-known time (V1.0 example 1)
T2 = D0 + 10800
T5 = D0 + 72000
T6 = D0 + 21600
DA = '20251105'                                            # an H1 day

GUARD_SRC = '''
import json, os, time
import numpy as np
COINS = frozenset(('BTC', 'ETH', 'SOL', 'HYPE', 'ZEC'))
DAYS = ('2025-11-05', '2026-02-17', '2026-06-01')
ALLOWED = frozenset(DAYS)
ALLOWED_CD = frozenset((c, d) for c in COINS for d in DAYS)
BASE = 11.512925464970229
class NotAllowedDay(Exception):
    pass
def _day(s):
    return time.strftime('%Y-%m-%d', time.gmtime(int(s)))
def prices(coin, t_from, t_to, pxd=None):
    t_from, t_to = int(t_from), int(t_to)
    i0 = t_from // 3; i1 = t_to // 3 - 1
    ends = 3 * (np.arange(i0, i1 + 1, dtype=np.int64) + 1)
    days = {_day(x * 86400) for x in np.unique((ends - 1) // 86400)}
    bad = [d for d in days if (coin, d) not in ALLOWED_CD]
    if bad:
        raise NotAllowedDay(f'REFUSED: the price range reaches {len(bad)} day(s) that are not allowed; caller planted')
    with open(os.environ['NEWS_DRIFT_V1_1_PLANTED_PRICES'], encoding='utf-8') as f:
        knots = json.load(f).get(coin, [])
    if knots:
        bps = np.interp(ends.astype(float), [k[0] for k in knots], [k[1] for k in knots])
    else:
        bps = np.zeros(len(ends))
    return ends, BASE + bps / 1e4
'''

READER_SRC = '''
import json, os
import numpy as np
class NewsReader:
    def __init__(self, for_root, packs=None, calendar='V3', **kw):
        with open(os.path.join(str(for_root), 'planted_tone.json'), encoding='utf-8') as f:
            self.data = json.load(f)
    def gdelt(self, D, kind):
        f = 'crypto' if kind == 'filtered' else kind
        rows = self.data.get(str(D).replace('-', ''), {}).get(f, [])
        n = len(rows)
        return {'id': np.array([r[0] for r in rows], dtype=object), 'bad': np.array([bool(r[1]) for r in rows], dtype=bool),
                'tone': np.array([float(r[2]) for r in rows], dtype=np.float64), 't': np.zeros(n, np.int64),
                'src': np.zeros(n, np.int64), 'url': np.array(['https://planted.example/' + r[0] for r in rows], dtype=object),
                'title': np.array(['t ' + r[0] for r in rows], dtype=object), 'page_title': np.array(['t ' + r[0] for r in rows], dtype=object),
                'meta': {'has': True, 'srcs': ['planted.example']}}
'''


def _sha16_mod():
    spec = importlib.util.spec_from_file_location('nc_l0_base_for_v1_1_tests', CLASS_CODE + '/nc_l0_base.py')
    assert spec is not None and spec.loader is not None
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


SHA = _sha16_mod()


def gid(name):
    """item_id of a GDELT id: the released sha16 (V1.0 answers.toml input (2), unchanged here)"""
    return SHA.sha16(name)


def crow(item, coin, level, cluster, ns, known_us, *, stream='POLITICAL', kind=11, family='GDELT', source='planted.example', title=''):
    r = {c: '' for c in CLASS_COLUMNS}
    r.update(item_id=item, row=0, coin=coin, stream=stream, kind=kind, level=level, rule='R1', cluster_id=cluster, n_sources=ns,
             spread_min=0, source=source, source_kind='desk', family=family, trust='C', published_utc=known_us - 900 * US,
             known_at_utc=known_us, time_rule='BATCH_D', first_poll_after_start=0, title=title or ('title of ' + source),
             url='https://' + source + '/x', rules_sha='planted', roster_sha='planted')
    return r


class Lab:
    """a planted lab: class store, tone reader, guard, cost line, cache and out under one temp folder"""

    def __init__(self, root):
        self.root = Path(root)
        self.class_root = self.root / 'sealed'
        self.reader_home = self.root / 'reader'
        self.for_root = self.root / 'for_root'
        self.guard = self.root / 'guard' / 'guard_v9g.py'
        self.cost = self.root / 'PASS_LINE.txt'
        self.prices_json = self.root / 'prices.json'
        for p in (self.class_root, self.reader_home, self.for_root, self.guard.parent):
            p.mkdir(parents=True, exist_ok=True)
        self.guard.write_text(GUARD_SRC, encoding='utf-8')
        (self.reader_home / 'prod_reader_news_v3.py').write_text(READER_SRC, encoding='utf-8')
        self.cost.write_text('pass line planted\n' + COST_LINE + '\n', encoding='utf-8')
        self.tone = {}
        self.knots = {}
        self.set_prices({})
        self._save_tone()

    def add_day(self, day, rows):
        p = self.class_root / f'day={day}' / 'class_r805d1aa7_cdc523713'
        p.mkdir(parents=True, exist_ok=True)
        lines = [','.join(CLASS_COLUMNS)]
        for i, r in enumerate(rows):
            r = dict(r, row=i)
            lines.append(','.join(str(r[c]).replace(',', ' ') for c in CLASS_COLUMNS))
        (p / 'class.csv').write_text('\n'.join(lines) + '\n', encoding='utf-8')
        return p / 'class.csv'

    def add_tone(self, day, file, entries):
        """entries: (gdelt id, bad, tone) in reader order"""
        self.tone.setdefault(day, {f: [] for f in FILES})[file].extend([list(e) for e in entries])
        self._save_tone()

    def _save_tone(self):
        (self.for_root / 'planted_tone.json').write_text(json.dumps(self.tone), encoding='utf-8')

    def set_prices(self, knots):
        """knots: coin -> [(unix s, bps above the base)], linear between, flat outside"""
        self.knots = {c: [tuple(k) for k in v] for c, v in knots.items()}
        self.prices_json.write_text(json.dumps({c: [list(k) for k in v] for c, v in knots.items()}), encoding='utf-8')

    def argv(self, coins, days, out, cache):
        return ['--coins', coins, '--ref-coin', 'BTC', '--days', days, '--class-root', str(self.class_root), '--guard', str(self.guard),
                '--class-code', CLASS_CODE, '--reader-home', str(self.reader_home), '--for-root', str(self.for_root),
                '--packs', REAL_PACKS, '--cost-line', str(self.cost), '--cache', str(cache), '--out', str(out)]


def run(lab, monkeypatch, capsys, coins='BTC,ETH', days=D, out=None, cache=None, argv=None):
    """news_drift_v1_1.main(argv) on the planted lab -> (exit code, out folder, stderr)"""
    import news_drift_v1_1                                  # imported here so every test fails alone while there is no code
    out = Path(out) if out else lab.root / 'out'
    cache = Path(cache) if cache else lab.root / 'cache'
    monkeypatch.setenv('NEWS_DRIFT_V1_1_PLANTED_PRICES', str(lab.prices_json))
    capsys.readouterr()
    try:
        rc = news_drift_v1_1.main(argv if argv is not None else lab.argv(coins, days, out, cache))
    except SystemExit as e:
        rc = e.code
    err = capsys.readouterr().err
    return (0 if rc is None else rc), out, err


def table(out, name):
    return pq.ParquetFile(str(Path(out) / f'{name}.parquet')).read().to_pylist()


def empty(v):
    return v is None or v == '' or (isinstance(v, float) and math.isnan(v))


def parquets(folder):
    folder = Path(folder)
    return sorted(folder.rglob('*.parquet')) if folder.exists() else []


def counts_of(out):
    return {str(c['name']): int(c['value']) for c in table(out, 'COUNTS')}


def one_col(cols, *words, never=()):
    """the one column whose name holds every word (V1.0's TABLE names: answers.toml output_row says 'matched no-news mean per half',
    'excess per half', 'placebo mean and its n'; the exact names are the builder's, so they are found by their words)"""
    hit = [c for c in cols if all(w in c.lower() for w in words) and not any(w in c.lower() for w in never)]
    assert len(hit) == 1, (words, cols)
    return hit[0]


def mean_col(cols, half):
    """the mean signed cost units column of a half (V1.0 output_row: "mean and median signed cost units per half")"""
    return one_col(cols, 'mean', half, never=('match', 'placebo', 'excess', 'abs', 'median', 'share', 'size', 'ctrl', 'control'))


def matched_col(cols, half):
    """the control 1 (matched) mean signed column of a half"""
    return one_col(cols, 'match', half, never=('abs', 'size', 'minutes', 'n_match', 'matched_n'))


def excess_col(cols, half):
    """the excess column of a half"""
    return one_col(cols, 'excess', half, never=('abs', 'size', 'ci'))


def placebo_cols(cols):
    """(mean column, n column) of control 2, the placebo (V1.0 output_row: 'placebo mean and its n')"""
    pc = [c for c in cols if 'placebo' in c.lower() or 'ctrl2' in c.lower() or 'control2' in c.lower()]
    n_c = [c for c in pc if c.lower().endswith('_n') or c.lower().startswith('n_') or '_n_' in c.lower()]
    m_c = [c for c in pc if 'mean' in c.lower() and c not in n_c]
    assert len(n_c) == 1 and len(m_c) == 1, pc
    return m_c[0], n_c[0]


# ---------------------------------------------------------------- the example world (ask Example 2's story and V1.0's planted stories)

S1, S2, S3, S4, S4B, S5, S6, S7 = ('85e724249be0c878', 'c0ffee0000000002', 'c0ffee0000000003', 'c0ffee0000000004', 'c0ffee000000004b',
                                   'c0ffee0000000005', 'c0ffee0000000006', 'c0ffee0000000007')


def example_world(lab):
    """S1 = ask Example 2's story planted: P3 at checkpoints 0 and 15, P1 (whdh.com, same item_id twice, P3 and P1 rows) at 30.
    S2 a BTC story P2 at 0 with a P1 row 1 s after its 15-min checkpoint. S7 a BTC story first known at T2 like S2 (one batch, ask
    Job 3). S3 P0 only, S4 a SOL story (coin not asked), S4B an OTHER story. S5 a MARKET calendar story with no GDELT item (direction
    none, the control 2 rows) at 20:00Z. S6 an ETH story, P2 at 0, with a P1 row 1 microsecond after its 15-min checkpoint."""
    rows = [
        crow(gid('g-yakima'), 'MARKET', 'P3', S1, 1, T * US, source='yakimaherald.com', title='Strait of Hormuz yakimaherald'),
        crow(gid('g-wral'), 'MARKET', 'P3', S1, 2, (T + 900) * US, source='wral.com'),
        crow(gid('g-whdh'), 'MARKET', 'P3', S1, 3, (T + 1800) * US, source='whdh.com'),
        crow(gid('g-whdh'), 'MARKET', 'P1', S1, 3, (T + 1800) * US, source='whdh.com'),
        crow(gid('g-f'), 'BTC', 'P2', S2, 1, T2 * US, stream='CRYPTO', kind=3),
        crow(gid('g-g'), 'BTC', 'P1', S2, 12, (T2 + 901) * US, stream='CRYPTO', kind=3),
        crow(gid('g-s7'), 'BTC', 'P1', S7, 2, T2 * US, stream='CRYPTO', kind=3),
        crow(gid('g-p0'), 'MARKET', 'P0', S3, 1, (D0 + 30000) * US),
        crow(gid('g-sol'), 'SOL', 'P1', S4, 1, (D0 + 31000) * US, stream='CRYPTO', kind=1),
        crow(gid('g-oth'), 'OTHER', 'P1', S4B, 1, (D0 + 32000) * US, stream='CRYPTO', kind=1),
        crow(SHA.sha16('cal-cpi'), 'MARKET', 'P1', S5, 1, T5 * US, stream='TRADFI', kind=8, family='CALENDAR', source='macro_calendar'),
        crow(gid('g-h6'), 'ETH', 'P2', S6, 2, T6 * US, stream='CRYPTO', kind=5),
        crow(gid('g-i6'), 'ETH', 'P1', S6, 4, (T6 + 900) * US + 1, stream='CRYPTO', kind=5),
    ]
    lab.add_day(D, rows)
    lab.add_tone(D, 'crypto', [('g-yakima', 1, -50.0), ('g-yakima', 0, -3.243), ('g-wral', 0, -3.481), ('g-whdh', 0, -3.662),
                               ('g-f', 0, 4.0), ('g-g', 0, 5.0), ('g-s7', 0, 6.0), ('g-h6', 0, 3.0), ('g-i6', 0, -9.0),
                               ('g-p0', 0, -7.0), ('g-sol', 0, -7.0), ('g-oth', 0, -7.0)])
    lab.add_tone(D, 'political', [('g-wral', 0, 9.0)])
    lab.set_prices({
        'BTC': [(T - 900, 0), (T, 30), (T + 3600, -30), (T5, -30), (D0 + 86400, -13)],
        'ETH': [(T - 900, 20), (T, 0), (T + 3600, 34)],
        'HYPE': [(T - 900, 0), (T, 30), (T + 3600, -30)],
    })


# S1 at checkpoint 30 (t_c T+1800), worked by hand from the planted knots: prior, state, move_60, move_240 in bps
S1_CP30 = {'BTC': (-15.0, 'flat', -30.0, -30.0), 'ETH': (8.5, 'flat', 17.0, 17.0)}


@pytest.fixture
def lab(tmp_path):
    return Lab(tmp_path / 'lab')


def events_of(out, story):
    return {(r['coin'], r['checkpoint_min']): r for r in table(out, 'EVENTS') if r['story_id'] == story}


def test_known_example2_p3_checkpoints_give_no_row(lab, monkeypatch, capsys):
    """C2, ask Example 2 Expected, ruling news_drift_v1_1_2 point 2: S1 is P3 at checkpoints 0 and 15, so no EVENTS row there, and
    exactly two rows at checkpoint 30 (BTC and ETH, level_at P1) with V1.0's values of that checkpoint: t_c, breadth 3 large,
    n_items 3 (the doubled whdh.com item once), tone_mean -3.462, direction down"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    ev = events_of(out, S1)
    assert sorted(ev) == [('BTC', 30), ('ETH', 30)]
    for (coin, _), r in ev.items():
        assert (r['t_first'], r['t_c']) == (T, T + 1800)
        assert (r['level_at'], r['breadth'], r['breadth_word'], r['n_items']) == ('P1', 3, 'large', 3)
        assert abs(r['tone_mean'] - (-3.462)) < TOL and r['direction'] == 'down'
        assert (r['news_coin'], r['stream'], r['kind']) == ('MARKET', 'POLITICAL', 11)
        assert r['half'] == 'H2' and r['title_first'] == 'Strait of Hormuz yakimaherald'


def test_known_example2_cp30_moves(lab, monkeypatch, capsys):
    """C3, C5 (V1.0 meanings kept, ask Job 'every part not named here unchanged'): S1's checkpoint-30 rows: prior over 900 s, moves to
    +60 and +240 in bps, cost 17, signed_cu in the down direction, abs_cu, state, btc_prior_bps"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    ev = events_of(out, S1)
    for coin, (prior, state, m60, m240) in S1_CP30.items():
        r = ev[(coin, 30)]
        assert r['cost_bps'] == 17.0
        assert abs(r['prior_bps'] - prior) < TOL and r['state'] == state, coin
        assert abs(r['move_bps_60'] - m60) < TOL and abs(r['move_bps_240'] - m240) < TOL, coin
        assert abs(r['signed_cu_60'] - (-m60 / 17)) < TOL and abs(r['signed_cu_240'] - (-m240 / 17)) < TOL, coin
        assert abs(r['abs_cu_60'] - abs(m60) / 17) < TOL and abs(r['abs_cu_240'] - abs(m240) / 17) < TOL, coin
        assert abs(r['btc_prior_bps'] - S1_CP30['BTC'][0]) < TOL
        assert empty(r['why_not_60']) and empty(r['why_not_240'])


def test_known_p3_only_checkpoints_counted_once(lab, monkeypatch, capsys):
    """C2, ask Example 2 Expected ('a story checkpoint is counted once, not once per coin'): with BTC and ETH asked, S1's checkpoints
    0 and 15 add exactly 2 to checkpoints_left_out_p3_only (not 4); no other planted checkpoint is P3 only"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    assert counts_of(out)['checkpoints_left_out_p3_only'] == 2


def test_known_events_are_p1_p2_only(lab, monkeypatch, capsys):
    """C2, C3, ask Output EVENTS: every EVENTS row has level_at P1 or P2; EVENTS holds S1 (2 rows), S2, S7 (3 each, BTC only), S5
    (6, MARKET for BTC and ETH) and S6 (3, ETH only) = 17 rows; P0, SOL and OTHER stories give no row and are counted (V1.0)"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    ev = table(out, 'EVENTS')
    assert {r['level_at'] for r in ev} <= {'P1', 'P2'}
    assert {r['story_id'] for r in ev} == {S1, S2, S5, S6, S7} and len(ev) == 17
    counts = counts_of(out)
    assert any('P0' in n and v >= 1 for n, v in counts.items()), counts


def test_planted_guard_refuses_1440(lab, monkeypatch, capsys):
    """C3, ask Example 2 Expected, V1.0 meaning 7: the next day is not allowed by the guard, so every +1440 is empty, never 0, and
    why_not_1440 holds the guard's refusal text; COUNTS counts those horizons"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    ev = table(out, 'EVENTS')
    assert ev
    for r in ev:
        assert empty(r['move_bps_1440']) and empty(r['signed_cu_1440']) and empty(r['abs_cu_1440'])
        assert 'not allowed' in (r['why_not_1440'] or '')
    counted = sum(v for n, v in counts_of(out).items() if 'measur' in n.lower() and 'control1' not in n.lower())
    assert counted >= len(ev)


def test_planted_row_one_second_and_one_microsecond_after(lab, monkeypatch, capsys):
    """C2, C3 (V1.0 clock kept): S2's P1 row 1 s after its 15-min checkpoint is out of it (P2) and in at 30 (P1, 12 very large);
    S6's row 1 microsecond after its 15-min checkpoint is out of it (known_at_utc <= t_c in microseconds)"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    s2 = events_of(out, S2)
    assert sorted(s2) == [('BTC', 0), ('BTC', 15), ('BTC', 30)]
    assert (s2[('BTC', 15)]['level_at'], s2[('BTC', 15)]['breadth']) == ('P2', 1)
    assert (s2[('BTC', 30)]['level_at'], s2[('BTC', 30)]['breadth'], s2[('BTC', 30)]['breadth_word']) == ('P1', 12, 'very large')
    s6 = events_of(out, S6)
    assert (s6[('ETH', 15)]['n_items'], s6[('ETH', 15)]['level_at']) == (1, 'P2')
    assert (s6[('ETH', 30)]['n_items'], s6[('ETH', 30)]['level_at'], s6[('ETH', 30)]['direction']) == (2, 'P1', 'down')


def test_known_outputs_written_with_new_columns(lab, monkeypatch, capsys):
    """F10, ask Output, answers.toml output_row and key_columns: five parquet files; TABLE adds n_batches_h1 and n_batches_h2 (int);
    MATCHED has coin, half, direction, state, horizon_min, n_minutes, mean_signed_cu, mean_abs_cu, n_left_out; BIG_FALLS adds
    n_p3_6h; COUNTS adds checkpoints_left_out_p3_only and control1_minutes_left_out; EVENTS keys unique, t_first and t_c int64"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    for name in OUTS:
        assert (out / f'{name}.parquet').is_file(), name
    tsch = pq.ParquetFile(str(out / 'TABLE.parquet')).schema_arrow
    assert {'n_batches_h1', 'n_batches_h2', 'n_h1', 'n_h2', 'verdict', 'verdict_why'} <= set(tsch.names)
    assert 'int' in str(tsch.field('n_batches_h1').type) and 'int' in str(tsch.field('n_batches_h2').type)
    msch = pq.ParquetFile(str(out / 'MATCHED.parquet')).schema_arrow
    assert {'coin', 'half', 'direction', 'state', 'horizon_min', 'n_minutes', 'mean_signed_cu', 'mean_abs_cu', 'n_left_out'} <= set(msch.names)
    assert 'n_p3_6h' in pq.ParquetFile(str(out / 'BIG_FALLS.parquet')).schema_arrow.names
    counts = counts_of(out)
    assert 'checkpoints_left_out_p3_only' in counts and 'control1_minutes_left_out' in counts
    esch = pq.ParquetFile(str(out / 'EVENTS.parquet')).schema_arrow
    assert str(esch.field('t_first').type) == 'int64' and str(esch.field('t_c').type) == 'int64'
    keys = [(r['story_id'], r['coin'], r['checkpoint_min']) for r in table(out, 'EVENTS')]
    assert len(keys) == len(set(keys)) and {k[2] for k in keys} <= {0, 15, 30}


def test_known_hype_cost(lab, monkeypatch, capsys):
    """C3, design Never recompute: HYPE's cost is 13 bps from the cost line (S1 cp30 HYPE: move_60 -30 bps, down -> +30/13)"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys, coins='HYPE')
    assert rc == 0, err
    h = events_of(out, S1)[('HYPE', 30)]
    assert h['cost_bps'] == 13.0 and abs(h['signed_cu_60'] - 30 / 13) < TOL


def test_known_one_batch_two_stories(lab, monkeypatch, capsys):
    """C7, ask Job 3, design meaning 4: S2 and S7 (BTC, up) share every t_c, so the cell ALL/0/ALL/up/60/BTC has n_h2 2 and
    n_batches_h2 1; with S6 (ETH, up, another t_c) the coin-ALL cell has n_h2 3 and n_batches_h2 2; every n_batches_h1 is 0 (one H2 day)"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    tab = table(out, 'TABLE')
    btc = [r for r in tab if (r['cut'], r['checkpoint_min'], r['state'], r['direction'], r['horizon_min'], r['coin'])
           == ('ALL', 0, 'ALL', 'up', 60, 'BTC')]
    allc = [r for r in tab if (r['cut'], r['checkpoint_min'], r['state'], r['direction'], r['horizon_min'], r['coin'])
            == ('ALL', 0, 'ALL', 'up', 60, 'ALL')]
    assert len(btc) == 1 and (btc[0]['n_h2'], btc[0]['n_batches_h2']) == (2, 1)
    assert len(allc) == 1 and (allc[0]['n_h2'], allc[0]['n_batches_h2']) == (3, 2)
    assert all(r['n_batches_h1'] == 0 and r['n_h1'] == 0 for r in tab)


def test_recount_table_n_batches_and_mean(lab, monkeypatch, capsys):
    """C7, Accepted when 3 (on planted data): every cut-ALL up/down cell's n, n_batches (distinct t_c of the events with a measurable
    move) and mean signed cost units in H2, recounted by this test's own code from EVENTS; n_batches never above n"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    ev = table(out, 'EVENTS')
    tab = [r for r in table(out, 'TABLE') if r['cut'] == 'ALL' and r['direction'] in ('up', 'down')]
    assert tab
    m2 = mean_col(list(tab[0]), 'h2')
    for c in tab:
        h = c['horizon_min']
        xs = [e for e in ev if e['checkpoint_min'] == c['checkpoint_min'] and e['direction'] == c['direction'] and e['half'] == 'H2'
              and (c['coin'] == 'ALL' or e['coin'] == c['coin']) and (c['state'] == 'ALL' or e['state'] == c['state'])
              and not empty(e[f'signed_cu_{h}'])]
        assert c['n_h2'] == len(xs) and c['n_batches_h2'] == len({e['t_c'] for e in xs}), c
        assert c['n_batches_h2'] <= c['n_h2'] and c['n_batches_h1'] <= c['n_h1']
        if xs:
            assert abs(c[m2] - float(np.mean([e[f'signed_cu_{h}'] for e in xs]))) < TOL, c


# ---------------------------------------------------------------- control 1 (ask Job 2, design step 5, meaning 2)

def price_at(knots, x):
    """the planted price in bps at time x: np.interp of the knots, flat outside, 0 with no knots (the planted guard's own rule; every
    minute end is on the 3-second grid, so the last bin ending at or before it ends at it)"""
    if not knots:
        return 0.0
    return float(np.interp(float(x), [k[0] for k in knots], [k[1] for k in knots]))


def state_of(x, cost):
    """V1.0 meaning 5: with above +1 cost unit in the direction, against below -1, else flat"""
    return 'with' if x > cost else 'against' if x < -cost else 'flat'


def control1_recount(knots, d0, cost, horizons=(60, 240, 1440)):
    """control 1 of one allowed day whose neighbour days the guard refuses, by this test's own loop: minute ends d0+60 .. d0+86400
    (the guard day (d0, d0+86400]); the prior needs the price at t-900, which lies on the day before when t-900 <= d0 (refused), the
    move needs t+60h <= d0+86400; signed = direction sign x move / cost, abs = |move| / cost. -> {(direction, state, h): [signed],
    [abs]}, {h: minutes left out}"""
    pools, left = {}, {h: 0 for h in horizons}
    for i in range(1, 1441):
        t = d0 + 60 * i
        for h in horizons:
            if t - 900 <= d0 or t + 60 * h > d0 + 86400:
                left[h] += 1
                continue
            prior = price_at(knots, t) - price_at(knots, t - 900)
            move = price_at(knots, t + 60 * h) - price_at(knots, t)
            for s, dname in ((1, 'up'), (-1, 'down')):
                p = pools.setdefault((dname, state_of(s * prior, cost), h), ([], []))
                p[0].append(s * move / cost)
                p[1].append(abs(move) / cost)
    return pools, left


def test_recount_control1_pools_from_prices(lab, monkeypatch, capsys):
    """C6, ask Job 2, design step 5: MATCHED for BTC and ETH, H2, up and down, every state and horizon, equals this test's own count
    of every minute end of the asked day (no news filter): n_minutes, mean_signed_cu and mean_abs_cu; +1440 reaches the refused next
    day so no minute is measured there; n_minutes + n_left_out never above the 1,440 minute ends of the day"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    matched = table(out, 'MATCHED')
    for coin in ('BTC', 'ETH'):
        pools, _ = control1_recount(lab.knots[coin], D0, 17.0)
        got = {(r['direction'], r['state'], r['horizon_min']): r for r in matched
               if r['coin'] == coin and r['half'] == 'H2' and r['direction'] in ('up', 'down') and r['n_minutes'] > 0}
        assert set(got) == set(pools), (coin, sorted(set(got) ^ set(pools)))
        for k, (sig, ab) in pools.items():
            r = got[k]
            assert r['n_minutes'] == len(sig), (coin, k)
            assert abs(r['mean_signed_cu'] - float(np.mean(sig))) < TOL and abs(r['mean_abs_cu'] - float(np.mean(ab))) < TOL, (coin, k)
    for r in matched:
        assert r['n_left_out'] >= 0 and r['n_minutes'] + r['n_left_out'] <= 1440, r
        if r['horizon_min'] == 1440:
            assert r['n_minutes'] == 0, r
    assert counts_of(out)['control1_minutes_left_out'] > 0


def test_recount_excess_is_cell_minus_control1(lab, monkeypatch, capsys):
    """C7, ask Example 1 Expected ('excess = the cell mean minus the control 1 mean of the same coin, half, direction, state and
    horizon'): every per-coin, one-state up/down cell with events in H2 shows matched = this test's control 1 mean and excess = its
    mean minus that"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    tab = table(out, 'TABLE')
    cols = list(tab[0])
    m2, mt2, ex2 = mean_col(cols, 'h2'), matched_col(cols, 'h2'), excess_col(cols, 'h2')
    pools = {c: control1_recount(lab.knots[c], D0, 17.0, (60, 240))[0] for c in ('BTC', 'ETH')}
    checked = 0
    for c in tab:
        if c['cut'] != 'ALL' or c['coin'] == 'ALL' or c['state'] == 'ALL' or c['direction'] not in ('up', 'down'):
            continue
        if c['horizon_min'] == 1440 or not c['n_h2']:
            continue
        sig = pools[c['coin']].get((c['direction'], c['state'], c['horizon_min']), ([], []))[0]
        if not sig:
            continue
        want = float(np.mean(sig))
        assert abs(c[mt2] - want) < TOL and abs(c[ex2] - (c[m2] - want)) < TOL, c
        checked += 1
    assert checked > 0


def test_recount_control2_placebo(lab, monkeypatch, capsys):
    """C7, design meaning 3 (V1.0 meaning 10 kept): control 2 of each cut-ALL up/down cell at 60 min = the P1/P2 events with direction
    none of the same checkpoint (and coin), put in the state the cell's direction gives, signed in that direction: here S5's rows
    (BTC and ETH at 20:00Z), recounted from EVENTS"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    ev = [e for e in table(out, 'EVENTS') if e['direction'] == 'none']
    assert ev
    tab = table(out, 'TABLE')
    pm, pn = placebo_cols(list(tab[0]))
    checked = 0
    for c in tab:
        if c['cut'] != 'ALL' or c['direction'] not in ('up', 'down') or c['horizon_min'] != 60:
            continue
        s = 1 if c['direction'] == 'up' else -1
        xs = [s * e['move_bps_60'] / e['cost_bps'] for e in ev if e['checkpoint_min'] == c['checkpoint_min']
              and (c['coin'] == 'ALL' or e['coin'] == c['coin']) and not empty(e['move_bps_60'])
              and (c['state'] == 'ALL' or state_of(s * e['prior_bps'], e['cost_bps']) == c['state'])]
        assert c[pn] == len(xs), c
        if xs:
            assert abs(c[pm] - float(np.mean(xs))) < TOL, c
            checked += 1
    assert checked > 0


@settings(max_examples=5, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(lv=st.lists(st.integers(-400, 400), min_size=25, max_size=25))
def test_property_control1_any_price_path(tmp_path, monkeypatch, capsys, lv):
    """C6 for any price path: hourly knots over the day; MATCHED for BTC equals this test's control 1 count (ask Job 2)"""
    lab = Lab(tempfile.mkdtemp(dir=tmp_path))
    lab.add_day(D, [crow(gid('g-c1'), 'MARKET', 'P1', 'prop0000000003', 1, T * US)])
    lab.add_tone(D, 'crypto', [('g-c1', 0, -5.0)])
    lab.set_prices({'BTC': [(D0 + 3600 * i, v + 0.37 * i) for i, v in enumerate(lv)]})
    rc, out, err = run(lab, monkeypatch, capsys, coins='BTC')
    assert rc == 0, err
    pools, _ = control1_recount(lab.knots['BTC'], D0, 17.0, (60, 240))
    got = {(r['direction'], r['state'], r['horizon_min']): r for r in table(out, 'MATCHED')
           if r['coin'] == 'BTC' and r['half'] == 'H2' and r['direction'] in ('up', 'down') and r['horizon_min'] in (60, 240)
           and r['n_minutes'] > 0}
    assert set(got) == set(pools)
    for k, (sig, _) in pools.items():
        assert got[k]['n_minutes'] == len(sig) and abs(got[k]['mean_signed_cu'] - float(np.mean(sig))) < TOL, k


# ---------------------------------------------------------------- checkpoints for any story (hypothesis)

LEVELS = ('P1', 'P2', 'P3')
row_st = st.tuples(st.integers(0, 2400), st.sampled_from(LEVELS), st.integers(1, 15), st.integers(0, 3))
tone_st = st.one_of(st.none(), st.integers(-16, 16).map(lambda x: x / 2))


@settings(max_examples=6, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(rows=st.lists(row_st, min_size=1, max_size=6), tones=st.lists(tone_st, min_size=4, max_size=4))
def test_property_checkpoints_p1_p2_only(tmp_path, monkeypatch, capsys, rows, tones):
    """C2 for any story: at each checkpoint only rows known at or before t_c count; the checkpoint is an EVENTS row only when the best
    of those levels is P1 or P2, with V1.0's columns (breadth, n_items, tone_mean, direction); each P3-only checkpoint adds 1 to
    checkpoints_left_out_p3_only (one coin asked)"""
    lab = Lab(tempfile.mkdtemp(dir=tmp_path))
    rows = [(0,) + tuple(rows[0][1:])] + rows[1:]

    def iid(i):
        return gid(f'g-p{i}') if tones[i] is not None else SHA.sha16(f'cal-p{i}')
    lab.add_day(D, [crow(iid(i), 'MARKET', lvl, 'prop0000000001', ns, (T + off) * US,
                         family='GDELT' if tones[i] is not None else 'CALENDAR') for off, lvl, ns, i in rows])
    lab.add_tone(D, 'crypto', [(f'g-p{i}', 0, tones[i]) for i in range(4) if tones[i] is not None])
    rc, out, err = run(lab, monkeypatch, capsys, coins='BTC')
    assert rc == 0, err
    ev = events_of(out, 'prop0000000001')
    p3_only = 0
    for cp in (0, 15, 30):
        known = [r for r in rows if r[0] <= 60 * cp]
        best = min(r[1] for r in known)
        if best == 'P3':
            p3_only += 1
            assert ('BTC', cp) not in ev
            continue
        e = ev[('BTC', cp)]
        items = sorted({r[3] for r in known})
        ts = [tones[i] for i in items if tones[i] is not None]
        br = max(r[2] for r in known)
        assert e['level_at'] == best and e['breadth'] == br and e['n_items'] == len(items)
        if ts:
            tm = float(np.mean(ts))
            assert abs(e['tone_mean'] - tm) < TOL
            assert e['direction'] == ('down' if tm <= -3 else 'up' if tm >= 3 else 'none')
        else:
            assert empty(e['tone_mean']) and e['direction'] == 'none'
    assert counts_of(out)['checkpoints_left_out_p3_only'] == p3_only


# ---------------------------------------------------------------- the pass line on batches (design meaning 5, C9)

def pass_world(lab, n_down_h1=20, sign=1, pairs=False):
    """two days, DA (H1) and D (H2), BTC only, MARKET P1 stories. Each day: down stories at 00:30, 01:00, ... (every 30 min, 20 slots),
    each followed by a 100 bps fall over 5 minutes (sign 1; a rise for sign -1); then up stories every 30 min from 11:00Z, each followed
    by a 100 bps rise (a fall for sign -1), so the day's minutes move as much down as up and control 1 sits near 0; then 20 neutral
    stories (tone 0) every 5 min from 21:06:40Z on a flat price (control 2 = 0, n 40). pairs: in H1 the 20 down stories sit two by two
    on 10 slots (n 20, 10 batches)."""
    knots, level = [], 0.0
    for day in (DA, D):
        d0 = day0(day)
        downs = [d0 + 1800 * (j + 1) for j in range(20)]
        ups = [d0 + 39600 + 1800 * j for j in range(20)]
        if day == DA and pairs:
            story_t = [downs[k // 2] for k in range(20)]
        else:
            story_t = downs[:n_down_h1 if day == DA else 20]
        for slot in downs + ups:
            delta = (-100.0 if slot in downs else 100.0) * sign
            knots += [(slot, level), (slot + 300, level + delta)]
            level += delta
        rows = [crow(gid(f'g-{day}-d{k}'), 'MARKET', 'P1', f'd{day}{k:04d}', 1, t * US, stream='CRYPTO', kind=10)
                for k, t in enumerate(story_t)]
        rows += [crow(gid(f'g-{day}-u{k}'), 'MARKET', 'P1', f'u{day}{k:04d}', 1, t * US, stream='CRYPTO', kind=10)
                 for k, t in enumerate(ups)]
        rows += [crow(gid(f'g-{day}-n{k}'), 'MARKET', 'P1', f'n{day}{k:04d}', 1, (d0 + 76000 + 300 * k) * US, stream='CRYPTO', kind=10)
                 for k in range(20)]
        lab.add_day(day, rows)
        lab.add_tone(day, 'crypto', [(f'g-{day}-d{k}', 0, -5.0) for k in range(len(story_t))]
                     + [(f'g-{day}-u{k}', 0, 5.0) for k in range(20)] + [(f'g-{day}-n{k}', 0, 0.0) for k in range(20)])
    lab.set_prices({'BTC': knots})


def cells(out, *, cut='ALL', cp=0, state='ALL', direction='down', horizon=60, coin='ALL'):
    return [r for r in table(out, 'TABLE') if r['cut'] == cut and r['checkpoint_min'] == cp and r['state'] == state
            and r['direction'] == direction and r['horizon_min'] == horizon and r['coin'] == coin]


@pytest.mark.parametrize('n_down_h1,sign,pairs,verdict', [(20, 1, False, 'PAYS'), (20, -1, False, 'NO'), (19, 1, False, 'CANNOT TELL'),
                                                          (20, 1, True, 'CANNOT TELL')])
def test_known_pass_line_on_batches(lab, monkeypatch, capsys, n_down_h1, sign, pairs, verdict):
    """C9, design meaning 5: the ALL/0/ALL/down/60/ALL cell: PAYS when 20 batches a half, mean >= 3 cost units in both halves, pooled
    excess over control 1 with ci_lo > 0 and the mean above control 2 (n 40); NO when the moves go the other way; CANNOT TELL with 19
    batches in H1; and CANNOT TELL with 20 events in H1 that sit in only 10 batches (n read as n_batches)"""
    pass_world(lab, n_down_h1, sign, pairs)
    rc, out, err = run(lab, monkeypatch, capsys, coins='BTC', days=f'{DA},{D}')
    assert rc == 0, err
    c = cells(out)
    assert len(c) == 1, c
    c = c[0]
    assert (c['n_h1'], c['n_h2']) == (n_down_h1, 20)
    assert (c['n_batches_h1'], c['n_batches_h2']) == ((10 if pairs else n_down_h1), 20)
    assert c['verdict'] == verdict and not empty(c['verdict_why'])
    if verdict == 'PAYS':
        assert c['ci_lo'] > 0
    for r in table(out, 'TABLE'):
        assert r['verdict'] in ('PAYS', 'NO', 'CANNOT TELL', 'SIZE ONLY') and not empty(r['verdict_why'])
        if r['direction'] == 'none':
            assert r['verdict'] == 'SIZE ONLY'
    halves = {(r['t_c'] - 1) // 86400 * 86400: r['half'] for r in table(out, 'EVENTS')}
    assert set(halves.items()) == {(day0(DA), 'H1'), (day0(D), 'H2')}


# ---------------------------------------------------------------- BIG_FALLS (ask Job 4, meaning 6, C10)

F = D0 + 43200                                             # 12:00Z: the planted BTC fall start
FA, FH, FB, FC, FE, FG, FJ = ('fa00000000000001', 'fh00000000000002', 'fb00000000000003', 'fc00000000000004', 'fe00000000000005',
                              'fg00000000000006', 'fj00000000000007')


def falls_world(lab):
    """BTC rises 100 bps from 08:00Z to 12:00Z and falls 400 bps from 12:00Z to 16:00Z, so its most negative 4-hour move starts at
    12:00Z alone (-400 bps). Stories: FA BTC P1 at 11:00Z and FH MARKET P2 at 07:00Z (P1/P2 in the 6 h before: listed); FB BTC P3 at
    10:00Z and FC MARKET P3 at 11:50Z (P3 in the 6 h: counted, n_p3_6h 2, never listed); FE BTC P3 at 05:00Z (7 h before: neither);
    FG ETH P2 and FJ ETH P3 (not BTC's coin: neither for BTC)"""
    rows = [crow(gid('g-fa'), 'BTC', 'P1', FA, 1, (F - 3600) * US, stream='CRYPTO', kind=3),
            crow(gid('g-fh'), 'MARKET', 'P2', FH, 1, (F - 18000) * US),
            crow(gid('g-fb'), 'BTC', 'P3', FB, 1, (F - 7200) * US, stream='CRYPTO', kind=3),
            crow(gid('g-fc'), 'MARKET', 'P3', FC, 1, (F - 600) * US),
            crow(gid('g-fe'), 'BTC', 'P3', FE, 1, (F - 25200) * US, stream='CRYPTO', kind=3),
            crow(gid('g-fg'), 'ETH', 'P2', FG, 1, (F - 3600) * US, stream='CRYPTO', kind=5),
            crow(gid('g-fj'), 'ETH', 'P3', FJ, 1, (F - 1200) * US, stream='CRYPTO', kind=5)]
    lab.add_day(D, rows)
    lab.add_tone(D, 'crypto', [(n, 0, -5.0) for n in ('g-fa', 'g-fh', 'g-fb', 'g-fc', 'g-fe', 'g-fg', 'g-fj')])
    lab.set_prices({'BTC': [(F - 14400, 0.0), (F, 100.0), (F + 14400, -300.0)]})


def test_known_big_falls_p1_p2_with_p3_count(lab, monkeypatch, capsys):
    """C10, ask Job 4 and Accepted when 5, design meaning 6: the BTC fall starting 12:00Z lists FA and FH (the P1/P2 stories of BTC or
    MARKET known in the 6 hours before), never a P3 story, and every row of that fall gives n_p3_6h 2 (FB and FC)"""
    falls_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys, coins='BTC')
    assert rc == 0, err
    bf = table(out, 'BIG_FALLS')
    at_f = [r for r in bf if r['coin'] == 'BTC' and int(r['fall_start']) == F]
    assert at_f, sorted({(r['coin'], r['fall_start']) for r in bf})
    assert {r['story_id'] for r in at_f} == {FA, FH}
    assert all(r['n_p3_6h'] == 2 for r in at_f)
    listed = {r['story_id'] for r in bf if not empty(r['story_id'])}
    assert not listed & {FB, FC, FE, FJ}, 'a P3 story is listed in BIG_FALLS'
    assert all(not empty(r['n_p3_6h']) for r in bf), 'every fall row gives n_p3_6h'


# ---------------------------------------------------------------- refusals (C1, ask Example 3) and unreadable inputs

@pytest.mark.parametrize('coins,days,word', [('BTC', '20251010', '20251010'), ('DOGE', D, 'DOGE'), ('BTC,ETH', '20251010,' + D, '20251010')])
def test_planted_refusal_before_any_read(lab, monkeypatch, capsys, coins, days, word):
    """C1, ask Example 3, R12: a named day not in the guard's ALLOWED_CD or a coin not in COINS: exit 2 before any read (the class
    root does not even exist, which would be exit 3 after a read), stderr names it, no output folder written"""
    lab.class_root.rename(lab.root / 'no_such_store')
    rc, out, err = run(lab, monkeypatch, capsys, coins=coins, days=days)
    assert rc == 2 and word in err
    assert not out.exists() and parquets(lab.root / 'cache') == []


def test_planted_ref_coin_refused(lab, monkeypatch, capsys):
    """C1 (ruling news_drift_4 kept, card command): --ref-coin DOGE is refused before any read: exit 2, stderr names DOGE, not
    argparse's unknown-argument error, no output folder"""
    lab.class_root.rename(lab.root / 'no_such_store')
    out, cache = lab.root / 'out', lab.root / 'cache'
    argv = lab.argv('BTC,ETH', D, out, cache)
    argv[argv.index('--ref-coin') + 1] = 'DOGE'
    rc, out, err = run(lab, monkeypatch, capsys, out=out, cache=cache, argv=argv)
    assert rc == 2 and 'DOGE' in err and 'unrecognized arguments' not in err
    assert not out.exists()


def test_cutoff_day_on_or_after_20260601_refused(lab, monkeypatch, capsys):
    """C1, ask Not its job: a day on or after 2026-06-01 is refused before any read even when the guard lists it (the planted guard
    allows 2026-06-01): exit 2, stderr names the day, no output folder"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys, coins='BTC', days='20260601')
    assert rc == 2 and ('20260601' in err or '2026-06-01' in err)
    assert not out.exists()


def test_planted_unreadable_input_exit3(lab, monkeypatch, capsys):
    """card command: an allowed day whose class folder and cache are missing stops with exit 3, stderr naming the day, no output
    parquet; a missing cost line file stops with exit 3 naming it"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys, days=DA)
    assert rc == 3 and DA in err and parquets(out) == []
    lab.cost.unlink()
    rc, out, err = run(lab, monkeypatch, capsys, out=lab.root / 'out_b')
    assert rc == 3 and 'PASS_LINE' in err and parquets(out) == []


def test_known_rerun_same_rows_and_range(lab, monkeypatch, capsys):
    """N5 and card command: a re-run gives the same five tables; the range 20260215..20260218 keeps only 20260217 and gives the same
    EVENTS and MATCHED as the named day"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    rc, out2, err = run(lab, monkeypatch, capsys, out=lab.root / 'out2')
    assert rc == 0, err
    for name in OUTS:
        assert table(out2, name) == table(out, name), name
    rc, out3, err = run(lab, monkeypatch, capsys, days='20260215..20260218', out=lab.root / 'out3')
    assert rc == 0, err
    assert table(out3, 'EVENTS') == table(out, 'EVENTS') and table(out3, 'MATCHED') == table(out, 'MATCHED')


def test_speed_cached_two_day_run(lab, monkeypatch, capsys):
    """N1, design Speed budget (about 0.6 s a day, full 116 days about 70 s, limit 300 s): a planted two-day run with its caches
    present is under 30 s"""
    pass_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys, coins='BTC', days=f'{DA},{D}')
    assert rc == 0, err
    t0 = time.monotonic()
    rc, out, err = run(lab, monkeypatch, capsys, coins='BTC', days=f'{DA},{D}', out=lab.root / 'out2')
    assert rc == 0, err
    assert time.monotonic() - t0 < 30


# ================================================================ REAL DATA: the card's command on the real stores

TOOL = Path(__file__).resolve().parents[1] / 'src' / 'news_drift_v1_1.py'
REAL = {
    '--class-root': '${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed',
    '--guard': '${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/story_states_v0_1/picture_v1/cont_model_v1/plan_ab/MODEL1/tool_v4/guard_v9g.py',
    '--class-code': CLASS_CODE,
    '--reader-home': '${HOME_DIR}/volat_release/Live/news_class/current/tree/team/LAYERS/tools/news_reader_v3',
    '--for-root': '${HOME_DIR}/volat_store/news_class_v1/frozen_root/volat-agent/forensics',
    '--packs': REAL_PACKS,
    '--cost-line': '${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/PASS_LINE_20261207T172455Z.txt',
    '--cache': '${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_drift_v0_1/cache',
}                                                          # answers.toml command, word for word
V1_0_EVENTS = '${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_drift_v0_1/v1_0_slices/days_20251011_20251020/EVENTS.parquet'
FIVE = 'BTC,ETH,SOL,HYPE,ZEC'


def real_run(coins, days, out, timeout=900):
    """the card's one command through subprocess -> CompletedProcess"""
    argv = [sys.executable, '-B', str(TOOL), '--coins', coins, '--ref-coin', 'BTC', '--days', days]
    for k, v in REAL.items():
        argv += [k, v]
    return subprocess.run(argv + ['--out', str(out)], capture_output=True, text=True, timeout=timeout, check=False)


@pytest.fixture(scope='module')
def real_ex1(tmp_path_factory):
    """ask Example 1's call: five coins, 20251011..20251020"""
    out = tmp_path_factory.mktemp('real_ex1') / 'out'
    p = real_run(FIVE, '20251011..20251020', out)
    return p, out


@pytest.fixture(scope='module')
def real_ex2(tmp_path_factory):
    """ask Example 2's call: BTC,ETH on 20260217"""
    out = tmp_path_factory.mktemp('real_ex2') / 'out'
    p = real_run('BTC,ETH', '20260217', out)
    return p, out


def test_real_example3_refused(tmp_path):
    """C1, ask Example 3 Values (ruling news_drift_v1_1_2 point 2): day 20251013 for five coins: exit 2, the exact message, no output
    folder written"""
    out = tmp_path / 'out'
    p = real_run(FIVE, '20251013', out, timeout=300)
    assert p.returncode == 2, p.stderr
    assert 'REFUSED: day 20251013 is not an allowed day (guard_v9g ALLOWED_CD) for BTC,ETH,SOL,HYPE,ZEC' in p.stderr
    assert not out.exists()


def test_real_example1_events_equal_v1_0_filtered(real_ex1):
    """C4, ask Accepted when 2 and Example 1 Values: EVENTS equals V1.0's stored EVENTS of the same call filtered to level_at P1 or
    P2, cell by cell after sorting both by story_id, coin and checkpoint_min: 7,513 rows, P1 510, P2 7,003, BTC 3,647, ETH 1,196, HYPE
    836, SOL 1,043, ZEC 791; half H1 on every row; cost_bps 17, HYPE 13; on rows whose V1.0 prior_bps is empty the state is empty,
    not V1.0's (ruling news_drift_v1_1_6 point b, after ruling 5: an empty prior has no state)"""
    p, out = real_ex1
    assert p.returncode == 0, p.stderr[-2000:]
    ev = table(out, 'EVENTS')
    old = [r for r in pq.ParquetFile(V1_0_EVENTS).read().to_pylist() if r['level_at'] in ('P1', 'P2')]
    assert len(ev) == 7513 and len(old) == 7513
    lv = {k: sum(1 for r in ev if r['level_at'] == k) for k in ('P1', 'P2', 'P3')}
    assert lv == {'P1': 510, 'P2': 7003, 'P3': 0}
    assert {c: sum(1 for r in ev if r['coin'] == c) for c in FIVE.split(',')} == {'BTC': 3647, 'ETH': 1196, 'SOL': 1043,
                                                                                  'HYPE': 836, 'ZEC': 791}
    assert {r['half'] for r in ev} == {'H1'}
    assert all(r['cost_bps'] == (13.0 if r['coin'] == 'HYPE' else 17.0) for r in ev)

    def key(r):
        return (r['story_id'], r['coin'], r['checkpoint_min'])
    ev.sort(key=key)
    old.sort(key=key)
    assert set(old[0]) <= set(ev[0]), sorted(set(old[0]) - set(ev[0]))
    for a, b in zip(ev, old):
        for col, vb in b.items():
            va = a[col]
            if col == 'state' and empty(b['prior_bps']):        # ruling news_drift_v1_1_5: an empty prior has no state
                assert empty(va), (key(b), col, va)
            elif isinstance(vb, float) or isinstance(va, float):
                assert (empty(va) and empty(vb)) or (not empty(va) and not empty(vb) and abs(va - vb) <= 1e-9 * max(1.0, abs(vb))), (key(b), col)
            else:
                assert va == vb, (key(b), col, va, vb)


def test_real_example1_cell_values(real_ex1):
    """C8, ask Example 1 Values and Expected: the cell ALL / 0 / flat / down / 60 / BTC: n_h1 201, n_h2 0, mean 0.3421 cost units in
    H1, n_batches_h1 142; control 1 (MATCHED BTC, H1, down, flat, 60) n_minutes 7,818, mean 0.0727, at most 12,960 minute ends with
    n_left_out; excess 0.2694; control 2 n 337, mean 0.3221 (ruling news_drift_v1_1_6 point a, after ruling 5: events with an
    empty prior have no state and are left out); every n_h2 and n_batches_h2 0 and n_batches <= n per half"""
    p, out = real_ex1
    assert p.returncode == 0, p.stderr[-2000:]
    tab = table(out, 'TABLE')
    cols = list(tab[0])
    c = cells(out, cp=0, state='flat', direction='down', horizon=60, coin='BTC')
    assert len(c) == 1
    c = c[0]
    assert (c['n_h1'], c['n_h2'], c['n_batches_h1']) == (201, 0, 142)
    assert abs(c[mean_col(cols, 'h1')] - 0.3421) <= 0.00006
    assert abs(c[matched_col(cols, 'h1')] - 0.0727) <= 0.00006
    assert abs(c[excess_col(cols, 'h1')] - 0.2694) <= 0.00011
    pm, pn = placebo_cols(cols)
    assert c[pn] == 337 and abs(c[pm] - 0.3221) <= 0.00006
    m = [r for r in table(out, 'MATCHED') if (r['coin'], r['half'], r['direction'], r['state'], r['horizon_min'])
         == ('BTC', 'H1', 'down', 'flat', 60)]
    assert len(m) == 1 and m[0]['n_minutes'] == 7818 and abs(m[0]['mean_signed_cu'] - 0.0727) <= 0.00006
    for r in table(out, 'MATCHED'):
        assert r['n_minutes'] + r['n_left_out'] <= 12960
    for r in tab:
        assert r['n_h2'] == 0 and r['n_batches_h2'] == 0 and r['n_batches_h1'] <= r['n_h1']


def test_real_example2_story_values(real_ex2):
    """C5, ask Example 2 Values: story 85e724249be0c878 on 20260217 gives no row at checkpoints 0 and 15 and two rows at 30: t_c
    1771328700, breadth 3 large, n_items 3, tone_mean -3.462, level_at P1; BTC prior -24.5 with, move_60 +64.8 (signed -3.81),
    move_240 -108.5 (+6.38); ETH prior -19.1 with, move_60 +39.1 (-2.30), move_240 -63.5 (+3.73); move_1440 empty for both with the
    guard's reason; values as the ask rounds them (0.1 bps, 0.01 cost units)"""
    p, out = real_ex2
    assert p.returncode == 0, p.stderr[-2000:]
    ev = events_of(out, '85e724249be0c878')
    assert sorted(ev) == [('BTC', 30), ('ETH', 30)]
    want = {'BTC': (-24.5, 64.8, -3.81, -108.5, 6.38), 'ETH': (-19.1, 39.1, -2.30, -63.5, 3.73)}
    for coin, (prior, m60, s60, m240, s240) in want.items():
        r = ev[(coin, 30)]
        assert r['t_c'] == 1771328700 and (r['breadth'], r['breadth_word'], r['n_items'], r['level_at']) == (3, 'large', 3, 'P1')
        assert abs(r['tone_mean'] - (-3.462)) <= 0.0005 and r['state'] == 'with'
        assert abs(r['prior_bps'] - prior) <= 0.05 and abs(r['move_bps_60'] - m60) <= 0.05 and abs(r['move_bps_240'] - m240) <= 0.05
        assert abs(r['signed_cu_60'] - s60) <= 0.005 and abs(r['signed_cu_240'] - s240) <= 0.005
        assert empty(r['move_bps_1440']) and empty(r['signed_cu_1440']) and not empty(r['why_not_1440'])
    assert counts_of(out)['checkpoints_left_out_p3_only'] >= 2


def test_real_day_edge_control1(real_ex2):
    """C6 at the guard's day edge (d0, d0+86400], REAL DATA: on 20260217 the next day 20260218 is refused (ask Example 2 Values), so
    the minute ends of the day are 00:01 .. 24:00 and the minute ending at 24:00 is the day's last: for BTC and ETH, each direction,
    the states of the 60-min pool hold at most 1,440 - 60 minutes (the last 60 reach 20260218) and at least 1,440 - 60 - 15 (the first
    15 need a prior from the day before, which may be refused); the 240-min pool at most 1,200 and at least 1,185; no 1440-min minute"""
    p, out = real_ex2
    assert p.returncode == 0, p.stderr[-2000:]
    m = table(out, 'MATCHED')
    for coin in ('BTC', 'ETH'):
        for d in ('up', 'down'):
            n = {h: sum(r['n_minutes'] for r in m if (r['coin'], r['half'], r['direction'], r['horizon_min']) == (coin, 'H2', d, h))
                 for h in (60, 240, 1440)}
            assert 1365 <= n[60] <= 1380 and 1185 <= n[240] <= 1200 and n[1440] == 0, (coin, d, n)
    assert counts_of(out)['control1_minutes_left_out'] >= 60


def load_real_guard():
    spec = importlib.util.spec_from_file_location('guard_v9g_for_v1_1_tests', REAL['--guard'])
    assert spec is not None and spec.loader is not None
    g = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(g)
    return g


def real_price_fn(g, coin, day):
    """the log price at a time from guard_v9g.prices over the day and its allowed neighbour days, by this test's own code: the last
    3-second bin ending at or before the time; None when no bin (a refused day)"""
    ends, logp, ok_days = [], [], set()
    for k in (-1, 0, 1):
        a = day0(day) + 86400 * k
        try:
            e, lp = g.prices(coin, a, a + 86400)
        except Exception as ex:                             # a refused day: not measurable (V1.0 meaning 7)
            assert 'not allowed' in str(ex) or 'REFUSED' in str(ex), ex
            continue
        ok_days.add(a // 86400)
        ends.append(np.asarray(e, dtype=np.int64))
        logp.append(np.asarray(lp, dtype=np.float64))
    e = np.concatenate(ends)
    lp = np.concatenate(logp)

    def at(x):
        if (int(x) - 1) // 86400 not in ok_days:           # the guard day of x is (d0, d0+86400]: a refused day has no price
            return None
        i = int(np.searchsorted(e, x, side='right')) - 1
        return None if i < 0 else float(lp[i])
    return at


def test_real_generic_run_recounted(tmp_path):
    """design Generic 'Proven by': SOL and HYPE on an H2 day not in the examples: three events' prior and +60 move and
    the 60-min control 1 pools of SOL recounted by this test's own code from guard_v9g.prices (minute ends of the day, prior over
    900 s, cost 17); half H2 on every row, HYPE cost 13. The design names 20260120, but that day is not in guard ALLOWED_DAYS
    (stamp 8e1dfb3b42cdd117) for SOL or HYPE, so C1 makes the tool refuse it with exit 2 (builder dispute 2026-12-09T05:52:44Z,
    proof/day_20260120_not_allowed.py); the nearest allowed H2 day before it, 20260119, is used instead"""
    out = tmp_path / 'out'
    p = real_run('SOL,HYPE', '20260119', out)
    assert p.returncode == 0, p.stderr[-2000:]
    ev = table(out, 'EVENTS')
    assert ev and {r['half'] for r in ev} == {'H2'} and {r['level_at'] for r in ev} <= {'P1', 'P2'}
    assert all(r['cost_bps'] == (13.0 if r['coin'] == 'HYPE' else 17.0) for r in ev)
    g = load_real_guard()
    at = {c: real_price_fn(g, c, '20260119') for c in ('SOL', 'HYPE')}
    meas = sorted((r for r in ev if not empty(r['move_bps_60'])), key=lambda r: (r['story_id'], r['coin'], r['checkpoint_min']))
    assert len(meas) >= 3
    for r in random.Random(20261209).sample(meas, 3):
        f = at[r['coin']]
        pa, pb, pc = f(r['t_c'] - 900), f(r['t_c']), f(r['t_c'] + 3600)
        assert None not in (pa, pb, pc)
        assert abs(r['prior_bps'] - (pb - pa) * 1e4) < 1e-6 and abs(r['move_bps_60'] - (pc - pb) * 1e4) < 1e-6, r
    d0 = day0('20260119')
    f = at['SOL']
    pools = {}
    for i in range(1, 1441):
        t = d0 + 60 * i
        pa, pb, pc = f(t - 900), f(t), f(t + 3600)
        if None in (pa, pb, pc):
            continue
        prior, move = (pb - pa) * 1e4, (pc - pb) * 1e4
        for s, dname in ((1, 'up'), (-1, 'down')):
            pools.setdefault((dname, state_of(s * prior, 17.0)), []).append(s * move / 17.0)
    got = {(r['direction'], r['state']): r for r in table(out, 'MATCHED')
           if (r['coin'], r['half'], r['horizon_min']) == ('SOL', 'H2', 60) and r['direction'] in ('up', 'down') and r['n_minutes'] > 0}
    assert set(got) == set(pools)
    for k, xs in pools.items():
        assert got[k]['n_minutes'] == len(xs) and abs(got[k]['mean_signed_cu'] - float(np.mean(xs))) < 1e-6, k


@pytest.fixture(scope='module')
def real_full(tmp_path_factory):
    """ask Accepted when 4: the full run, every allowed day (the range 20251011..20260328 keeps only the 116 allowed days) and five
    coins, with the V1.0 caches present; wall seconds and the peak memory of the child process tree"""
    out = tmp_path_factory.mktemp('real_full') / 'out'
    t0 = time.monotonic()
    p = real_run(FIVE, '20251011..20260328', out, timeout=1200)
    secs = time.monotonic() - t0
    rss = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    gb = rss / 1e9 if sys.platform == 'darwin' else rss / 1e6     # ru_maxrss is bytes on macOS, KB on Linux
    return p, out, secs, gb


def test_real_speed_full_run_300s_4gb(real_full):
    """C12, ask Accepted when 4, design Speed budget: the full real run takes at most 300 s and at most 4 GB peak memory, measured on
    the run itself (not a two-day proxy); both halves are present"""
    p, out, secs, gb = real_full
    assert p.returncode == 0, p.stderr[-2000:]
    assert secs <= 300, secs
    assert gb <= 4.0, gb
    assert {r['half'] for r in table(out, 'EVENTS')} == {'H1', 'H2'}


def test_real_full_big_falls_no_p3(real_full):
    """C10, ask Accepted when 5: BIG_FALLS of the full run holds no P3 story (every listed story_id is a P1/P2 event story of EVENTS)
    and every fall row gives n_p3_6h"""
    p, out, _, _ = real_full
    assert p.returncode == 0, p.stderr[-2000:]
    bf = table(out, 'BIG_FALLS')
    assert bf
    stories = {r['story_id'] for r in table(out, 'EVENTS')}
    for r in bf:
        assert not empty(r['n_p3_6h']) and r['n_p3_6h'] >= 0, r
        if not empty(r['story_id']):
            assert r['story_id'] in stories, r
            if 'level_at' in r:
                assert r['level_at'] in ('P1', 'P2'), r


def test_real_full_three_random_cells_recounted(real_full):
    """C11, ask Accepted when 3: three cut-ALL, one-coin, one-state up/down cells drawn at random (seed 20261209) on the full run are
    recounted from EVENTS and MATCHED by this test's own code: n, n_batches and mean per half, excess = mean - control 1 of the same
    coin, half, direction, state, horizon, and control 2 from the direction-none events (n and mean, at 60 min)"""
    p, out, _, _ = real_full
    assert p.returncode == 0, p.stderr[-2000:]
    ev = table(out, 'EVENTS')
    tab = table(out, 'TABLE')
    cols = list(tab[0])
    pool = {(r['coin'], r['half'], r['direction'], r['state'], r['horizon_min']): r for r in table(out, 'MATCHED')}
    pm, pn = placebo_cols(cols)
    pick = sorted((c for c in tab if c['cut'] == 'ALL' and c['coin'] != 'ALL' and c['state'] != 'ALL' and c['horizon_min'] == 60
                   and c['direction'] in ('up', 'down') and c['n_h1'] > 0 and c['n_h2'] > 0),
                  key=lambda c: (c['checkpoint_min'], c['state'], c['direction'], c['coin']))
    assert len(pick) >= 3
    for c in random.Random(20261209).sample(pick, 3):
        s = 1 if c['direction'] == 'up' else -1
        for half in ('h1', 'h2'):
            xs = [e for e in ev if e['checkpoint_min'] == c['checkpoint_min'] and e['direction'] == c['direction'] and e['coin'] == c['coin']
                  and e['state'] == c['state'] and e['half'] == half.upper() and not empty(e['signed_cu_60'])]
            assert c[f'n_{half}'] == len(xs) and c[f'n_batches_{half}'] == len({e['t_c'] for e in xs}), (c, half)
            mean = float(np.mean([e['signed_cu_60'] for e in xs]))
            assert abs(c[mean_col(cols, half)] - mean) < 1e-9, (c, half)
            m = pool[(c['coin'], half.upper(), c['direction'], c['state'], 60)]['mean_signed_cu']
            assert abs(c[excess_col(cols, half)] - (mean - m)) < 1e-9, (c, half)
        ys = [s * e['move_bps_60'] / e['cost_bps'] for e in ev if e['direction'] == 'none' and e['checkpoint_min'] == c['checkpoint_min']
              and e['coin'] == c['coin'] and not empty(e['move_bps_60'])
              and not empty(e['prior_bps']) and state_of(s * e['prior_bps'], e['cost_bps']) == c['state']]
        # an event with an empty prior (start bin on a refused day) has no state, so it is left out of a one-state
        # control 2 cell (ruling news_drift_v1_1_5: an empty prior has no state)
        assert c[pn] == len(ys), c
        if ys:
            assert abs(c[pm] - float(np.mean(ys))) < 1e-9, c
