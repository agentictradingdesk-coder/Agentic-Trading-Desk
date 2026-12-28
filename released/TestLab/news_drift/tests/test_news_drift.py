"""T2 tests of news_drift, written before the code from SCOPE.md, answers.toml (command, input, output_row, claims C1-C12),
ASK.md (examples, design steps, meanings) and ruling news_drift_1, never from src/.

Every planted input copies the lab's real shapes:
- class.csv: the 24 columns of news_class CLASS_COLUMNS (nc_l0_base.py of the released news_class code), known_at_utc integer
  microseconds UTC, kind and n_sources integers, under day=YYYYMMDD/class_*/class.csv (answers.toml input (1)).
- tone: a planted news reader module prod_reader_news_v3.NewsReader(for_root, packs, calendar) whose gdelt(D, kind) returns the
  arrays id, bad, tone that the released adapters_v1._rows reads (answers.toml input (2)); item_id = the released sha16(id).
- prices: a planted guard module with COINS, ALLOWED_CD as (coin, 'YYYY-MM-DD') pairs and prices(coin, t_from, t_to) that copies
  guard_v8.prices: bins ending in (t_from, t_to] on the 3-second grid, natural-log prices, and the refusal text
  "REFUSED: the price range reaches N day(s) that are not allowed" for a range touching a day not allowed (answers.toml input (3)).
- cost: a cost line file with the real line "cost 0.17% round trip (HYPE 0.13%)" (answers.toml input (4)).
The tool is imported as `import news_drift` and run through news_drift.main(argv) (tests/conftest.py puts src/ on the path).
"""
import calendar
import hashlib
import importlib.util
import json
import math
import tempfile
import time
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, assume, given, settings
from hypothesis import strategies as st

CLASS_CODE = '${HOME_DIR}/volat_release/Live/news_class/current/code'
REAL_PACKS = '${HOME_DIR}/volat_store/news_class_v1/packs/news_v4'
CLASS_COLUMNS = ['item_id', 'row', 'coin', 'stream', 'kind', 'level', 'rule', 'match', 'quality', 'cluster_id', 'n_sources', 'spread_min',
                 'source', 'source_kind', 'family', 'trust', 'published_utc', 'known_at_utc', 'time_rule', 'first_poll_after_start', 'title',
                 'url', 'rules_sha', 'roster_sha']          # nc_l0_base.CLASS_COLUMNS, the real class.csv header
US = 1_000_000
COST_LINE = 'cost 0.17% round trip (HYPE 0.13%)'          # the real line of PASS_LINE_20261207T172455Z.txt (answers.toml input (4))
FILES = ('crypto', 'macro', 'political')                   # adapters_v1.FILES
OUTS = ('EVENTS', 'MATCHED', 'TABLE', 'BIG_FALLS', 'COUNTS')
TOL = 1e-6


def day0(d):
    """unix s of 00:00Z of YYYYMMDD"""
    return calendar.timegm(time.strptime(d, '%Y%m%d'))


D = '20260217'                                             # the examples' day (ASK.md Example 1)
D0 = day0(D)
T = D0 + 40500                                             # 11:15:00Z, example 1 checkpoint 0 (t_c 1771326900)
T2 = D0 + 10800
T5 = D0 + 72000
T6 = D0 + 21600
DA = '20251105'                                            # an H1 day (design Generic names 20251105)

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
    with open(os.environ['NEWS_DRIFT_PLANTED_PRICES'], encoding='utf-8') as f:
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
    spec = importlib.util.spec_from_file_location('nc_l0_base_for_tests', CLASS_CODE + '/nc_l0_base.py')
    assert spec is not None and spec.loader is not None
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


SHA = _sha16_mod()


def gid(name):
    """item_id of a GDELT id: the released sha16 (answers.toml input (2): item_id = adapters_v1.sha16(id))"""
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
        self.prices_json.write_text(json.dumps({c: [list(k) for k in v] for c, v in knots.items()}), encoding='utf-8')

    def argv(self, coins, days, out, cache):
        return ['--coins', coins, '--ref-coin', 'BTC', '--days', days, '--class-root', str(self.class_root), '--guard', str(self.guard),
                '--class-code', CLASS_CODE, '--reader-home', str(self.reader_home), '--for-root', str(self.for_root),
                '--packs', REAL_PACKS, '--cost-line', str(self.cost), '--cache', str(cache), '--out', str(out)]


def run(lab, monkeypatch, capsys, coins='BTC,ETH', days=D, out=None, cache=None, argv=None):
    """news_drift.main(argv) on the planted lab -> (exit code, out folder, stderr)"""
    import news_drift                                       # imported here so every test fails alone while there is no code
    out = Path(out) if out else lab.root / 'out'
    cache = Path(cache) if cache else lab.root / 'cache'
    monkeypatch.setenv('NEWS_DRIFT_PLANTED_PRICES', str(lab.prices_json))
    capsys.readouterr()
    try:
        rc = news_drift.main(argv if argv is not None else lab.argv(coins, days, out, cache))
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


# ---------------------------------------------------------------- the example world (ASK.md examples 1 and 2, planted)

S1, S2, S3, S4, S4B, S5, S6 = ('85e724249be0c878', 'c0ffee0000000002', 'c0ffee0000000003', 'c0ffee0000000004', 'c0ffee000000004b',
                               'c0ffee0000000005', 'c0ffee0000000006')


def example_world(lab):
    """S1 = example 1 and 2's story as planted rows (ruling news_drift_1: a duplicate item_id, a row at t_c, a guard refusal for
    +1440): yakimaherald.com at T (P3, n_sources 1, tone -3.243), wral.com exactly at T+900 (P3, 2, -3.481), whdh.com twice at
    T+1800 (P3 rule R10 and P1 rule R6b, same item_id, n_sources 3, tone -3.662) -> tone means -3.243, -3.362, -3.462 (the doubled
    row counted twice would give -3.512). S2 a BTC story with a row 1 s after its 15-min checkpoint (Accepted when (3)). S3 P0 only,
    S4 a SOL story and S4B an OTHER story (left out, counted: claim C3). S5 a MARKET calendar story with no GDELT item (direction
    none) at 20:00Z, whose +240 from checkpoint 0 ends exactly at 24:00 (the guard day edge (d0, d0+86400]). S6 an ETH story with a
    row 1 microsecond after its 15-min checkpoint and tone means exactly +3 and -3 (meaning 4 boundaries)."""
    rows = [
        crow(gid('g-yakima'), 'MARKET', 'P3', S1, 1, T * US, source='yakimaherald.com', title='Strait of Hormuz yakimaherald'),
        crow(gid('g-wral'), 'MARKET', 'P3', S1, 2, (T + 900) * US, source='wral.com'),
        crow(gid('g-whdh'), 'MARKET', 'P3', S1, 3, (T + 1800) * US, source='whdh.com'),
        crow(gid('g-whdh'), 'MARKET', 'P1', S1, 3, (T + 1800) * US, source='whdh.com'),
        crow(gid('g-f'), 'BTC', 'P2', S2, 1, T2 * US, stream='CRYPTO', kind=3),
        crow(gid('g-g'), 'BTC', 'P1', S2, 12, (T2 + 901) * US, stream='CRYPTO', kind=3),
        crow(gid('g-p0'), 'MARKET', 'P0', S3, 1, (D0 + 30000) * US),
        crow(gid('g-sol'), 'SOL', 'P1', S4, 1, (D0 + 31000) * US, stream='CRYPTO', kind=1),
        crow(gid('g-oth'), 'OTHER', 'P1', S4B, 1, (D0 + 32000) * US, stream='CRYPTO', kind=1),
        crow(SHA.sha16('cal-cpi'), 'MARKET', 'P1', S5, 1, T5 * US, stream='TRADFI', kind=8, family='CALENDAR', source='macro_calendar'),
        crow(gid('g-h6'), 'ETH', 'P2', S6, 2, T6 * US, stream='CRYPTO', kind=5),
        crow(gid('g-i6'), 'ETH', 'P1', S6, 4, (T6 + 900) * US + 1, stream='CRYPTO', kind=5),
    ]
    lab.add_day(D, rows)
    lab.add_tone(D, 'crypto', [('g-yakima', 1, -50.0), ('g-yakima', 0, -3.243), ('g-wral', 0, -3.481), ('g-whdh', 0, -3.662),
                               ('g-f', 0, 4.0), ('g-g', 0, 5.0), ('g-h6', 0, 3.0), ('g-i6', 0, -9.0), ('g-p0', 0, -7.0),
                               ('g-sol', 0, -7.0), ('g-oth', 0, -7.0)])
    lab.add_tone(D, 'political', [('g-wral', 0, 9.0)])      # a second tone for the same id: the first (crypto) is kept
    lab.set_prices({
        'BTC': [(T - 900, 0), (T, 30), (T + 3600, -30), (T5, -30), (D0 + 86400, -13)],
        'ETH': [(T - 900, 20), (T, 0), (T + 3600, 34)],
        'HYPE': [(T - 900, 0), (T, 30), (T + 3600, -30)],
    })


# expected S1 rows: (coin, checkpoint) -> prior, state, move_60, move_240 in bps (worked by hand from the planted knots)
S1_EXPECTED = {
    ('BTC', 0): (30.0, 'against', -60.0, -60.0), ('BTC', 15): (-15.0, 'flat', -45.0, -45.0), ('BTC', 30): (-15.0, 'flat', -30.0, -30.0),
    ('ETH', 0): (-20.0, 'with', 34.0, 34.0), ('ETH', 15): (8.5, 'flat', 25.5, 25.5), ('ETH', 30): (8.5, 'flat', 17.0, 17.0),
}
S1_STORY = {0: (T, 'P3', 1, 'small', 1, -3.243), 15: (T + 900, 'P3', 2, 'small', 2, -3.362), 30: (T + 1800, 'P1', 3, 'large', 3, -3.462)}


@pytest.fixture
def lab(tmp_path):
    return Lab(tmp_path / 'lab')


def events_of(out, story):
    return {(r['coin'], r['checkpoint_min']): r for r in table(out, 'EVENTS') if r['story_id'] == story}


def test_known_example1_story_columns(lab, monkeypatch, capsys):
    """C2, C4, ASK Example 1 and 2 (b, c): t_c, level_at, breadth, words, n_items and tone_mean of S1 at 0, 15, 30 min; the doubled
    whdh.com item counts once (n_items 3, tone -3.462 not -3.512) while level_at takes its P1 row; wral.com known exactly at t_c 15 is in;
    a bad GDELT row is left out and the first tone per item_id is kept (answers.toml input (2))"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    ev = events_of(out, S1)
    assert sorted(ev) == sorted(S1_EXPECTED), 'a MARKET story gives one row per asked coin and kept checkpoint (meaning 8)'
    for (coin, cp), r in ev.items():
        t_c, lvl, br, word, n, tone = S1_STORY[cp]
        assert (r['t_first'], r['t_c']) == (T, t_c)
        assert (r['level_at'], r['breadth'], r['breadth_word'], r['n_items']) == (lvl, br, word, n)
        assert abs(r['tone_mean'] - tone) < TOL
        assert r['direction'] == 'down'
        assert (r['news_coin'], r['stream'], r['kind']) == ('MARKET', 'POLITICAL', 11)
        assert r['half'] == 'H2', 'meaning 12: 2026-02-17 is in H2'
        assert r['title_first'] == 'Strait of Hormuz yakimaherald'


def test_known_example1_moves(lab, monkeypatch, capsys):
    """C5, ASK Example 1: prior t_c-900..t_c, moves to +60 and +240 in bps from the last 3-second bin ending at or before each time;
    cost 17 for BTC and ETH; signed_cu = move in the story's direction / cost (a down story with a rising price is negative);
    abs_cu = |move| / cost; state with / against / flat at +1 / -1 cost unit in the story's direction; btc_prior_bps on every row"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    ev = events_of(out, S1)
    for (coin, cp), (prior, state, m60, m240) in S1_EXPECTED.items():
        r = ev[(coin, cp)]
        assert r['cost_bps'] == 17.0
        assert abs(r['prior_bps'] - prior) < TOL and r['state'] == state, (coin, cp)
        assert abs(r['move_bps_60'] - m60) < TOL and abs(r['move_bps_240'] - m240) < TOL, (coin, cp)
        assert abs(r['signed_cu_60'] - (-m60 / 17)) < TOL and abs(r['signed_cu_240'] - (-m240 / 17)) < TOL, (coin, cp)
        assert abs(r['abs_cu_60'] - abs(m60) / 17) < TOL and abs(r['abs_cu_240'] - abs(m240) / 17) < TOL, (coin, cp)
        assert abs(r['btc_prior_bps'] - S1_EXPECTED[('BTC', cp)][0]) < TOL
        assert empty(r['why_not_60']) and empty(r['why_not_240'])


def test_planted_guard_refuses_1440(lab, monkeypatch, capsys):
    """C6, ASK Example 2 (a), meaning 7: the next day is not allowed by the guard, so every +1440 is empty (move, signed, abs), never 0,
    why_not_1440 holds the guard's refusal text, and COUNTS counts those horizons"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    ev = table(out, 'EVENTS')
    assert ev
    for r in ev:
        assert empty(r['move_bps_1440']) and empty(r['signed_cu_1440']) and empty(r['abs_cu_1440'])
        assert 'not allowed' in (r['why_not_1440'] or ''), 'the guard refusal text is kept as the reason'
    n_refused = sum(1 for r in ev for h in (60, 240, 1440) if not empty(r[f'why_not_{h}']))
    counted = sum(int(c['value']) for c in table(out, 'COUNTS') if 'measur' in str(c['name']).lower())
    assert counted >= n_refused > 0, 'every horizon not measurable is counted in COUNTS (ask Output COUNTS)'


def test_planted_day_edge_240(lab, monkeypatch, capsys):
    """C5, C6, REAL DATA day edges (d0, d0+86400]: S5 at 20:00Z: from checkpoint 0 the +240 ends exactly at 24:00, the last bin of the
    allowed day, so it is measured (17 bps for BTC); from checkpoint 15 it reaches the next day, which the guard refuses: empty with
    the refusal. S5 has no GDELT item: tone_mean empty, direction none, signed empty, state quiet (meanings 4, 5; ARCH 5.4)"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    ev = events_of(out, S5)
    assert sorted(ev) == [('BTC', 0), ('BTC', 15), ('BTC', 30), ('ETH', 0), ('ETH', 15), ('ETH', 30)]
    b0, b15 = ev[('BTC', 0)], ev[('BTC', 15)]
    assert abs(b0['move_bps_240'] - 17.0) < TOL and abs(b0['abs_cu_240'] - 1.0) < TOL and empty(b0['why_not_240'])
    assert abs(b0['move_bps_60'] - 4.25) < TOL and abs(b0['abs_cu_60'] - 0.25) < TOL
    assert empty(b15['move_bps_240']) and empty(b15['abs_cu_240']) and 'not allowed' in (b15['why_not_240'] or '')
    assert abs(b15['move_bps_60'] - 4.25) < TOL
    for r in ev.values():
        assert empty(r['tone_mean']) and r['direction'] == 'none' and r['state'] == 'quiet'
        assert empty(r['signed_cu_60']) and empty(r['signed_cu_240'])


def test_planted_row_one_second_after_checkpoint(lab, monkeypatch, capsys):
    """C2, C10, Accepted when (3): S2's P1 row with n_sources 12 known 1 s after its 15-min checkpoint is left out of it (level P2,
    breadth 1, one item, tone 4.0 up) and is in at 30 min (P1, 12 very large, 2 items, tone 4.5); a BTC story gives rows for BTC only"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    ev = events_of(out, S2)
    assert sorted(ev) == [('BTC', 0), ('BTC', 15), ('BTC', 30)]
    want = {0: ('P2', 1, 'small', 1, 4.0), 15: ('P2', 1, 'small', 1, 4.0), 30: ('P1', 12, 'very large', 2, 4.5)}
    for (_, cp), r in ev.items():
        lvl, br, word, n, tone = want[cp]
        assert (r['level_at'], r['breadth'], r['breadth_word'], r['n_items']) == (lvl, br, word, n), cp
        assert abs(r['tone_mean'] - tone) < TOL and r['direction'] == 'up' and r['news_coin'] == 'BTC'


def test_planted_row_one_microsecond_after_and_tone_bounds(lab, monkeypatch, capsys):
    """C2 and answers.toml input (1): known_at_utc <= t_c is compared in microseconds, so S6's row 1 microsecond after its 15-min
    checkpoint is out of it; meaning 4 bounds: tone_mean exactly +3 is up, exactly -3 is down"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    ev = events_of(out, S6)
    assert sorted(ev) == [('ETH', 0), ('ETH', 15), ('ETH', 30)]
    assert (ev[('ETH', 15)]['n_items'], ev[('ETH', 15)]['level_at'], ev[('ETH', 15)]['direction']) == (1, 'P2', 'up')
    assert abs(ev[('ETH', 15)]['tone_mean'] - 3.0) < TOL
    assert (ev[('ETH', 30)]['n_items'], ev[('ETH', 30)]['level_at'], ev[('ETH', 30)]['direction']) == (2, 'P1', 'down')
    assert ev[('ETH', 30)]['breadth'] == 4 and ev[('ETH', 30)]['breadth_word'] == 'large'


def test_planted_left_out_stories_counted(lab, monkeypatch, capsys):
    """C3, design step 4, meaning 7 (no silent cuts): the P0-only story, the SOL story (coin not asked) and the OTHER story give no
    row and are counted in COUNTS; EVENTS holds exactly the 18 rows of S1, S2, S5, S6"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    ev = table(out, 'EVENTS')
    ids = {r['story_id'] for r in ev}
    assert ids == {S1, S2, S5, S6} and len(ev) == 18
    counts = {str(c['name']): int(c['value']) for c in table(out, 'COUNTS')}
    assert any('P0' in n and v >= 1 for n, v in counts.items()), counts
    assert sum(v for n, v in counts.items() if any(w in n.lower() for w in ('coin', 'other', 'roster')) and 'P0' not in n) >= 2, counts


def test_known_outputs_written_and_keys(lab, monkeypatch, capsys):
    """F10, answers.toml output_row and key_columns: the five parquet files are written, EVENTS keys (story_id, coin, checkpoint_min)
    are unique, checkpoint_min only 0, 15, 30, t_first and t_c int64 unix s, COUNTS has name and value"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    for name in OUTS:
        assert (out / f'{name}.parquet').is_file(), name
    sch = pq.ParquetFile(str(out / 'EVENTS.parquet')).schema_arrow
    assert str(sch.field('t_first').type) == 'int64' and str(sch.field('t_c').type) == 'int64'
    assert str(sch.field('checkpoint_min').type) == 'int64'
    ev = table(out, 'EVENTS')
    keys = [(r['story_id'], r['coin'], r['checkpoint_min']) for r in ev]
    assert len(keys) == len(set(keys)) and {k[2] for k in keys} <= {0, 15, 30}
    assert {'name', 'value'} <= set(pq.ParquetFile(str(out / 'COUNTS.parquet')).schema_arrow.names)


def cells(out, *, cut='ALL', cp=0, state='ALL', direction='down', horizon=60, coin='ALL'):
    return [r for r in table(out, 'TABLE') if r['cut'] == cut and r['checkpoint_min'] == cp and r['state'] == state
            and r['direction'] == direction and r['horizon_min'] == horizon and r['coin'] == coin]


def test_known_table_cells_example_world(lab, monkeypatch, capsys):
    """C8, C9, meaning 11, ARCH 5.4: one day gives n < 20 in each half, so every up/down cell says CANNOT TELL, direction none cells say
    SIZE ONLY, and every cell has a verdict reason; the ALL/0/ALL/down/60/ALL cell has n_h1 0 and n_h2 2 (S1's BTC and ETH rows)"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    tab = table(out, 'TABLE')
    assert tab
    for r in tab:
        assert r['verdict'] in ('PAYS', 'NO', 'CANNOT TELL', 'SIZE ONLY') and not empty(r['verdict_why'])
        assert r['verdict'] == ('SIZE ONLY' if r['direction'] == 'none' else 'CANNOT TELL'), r
    c = cells(out)
    assert len(c) == 1 and (c[0]['n_h1'], c[0]['n_h2']) == (0, 2)


def mean_col(cols, half):
    """the mean signed cost units column of a half (output_row: "mean and median signed cost units per half")"""
    never = ('match', 'placebo', 'excess', 'abs', 'median', 'share', 'size')
    hit = [c for c in cols if 'mean' in c.lower() and half in c.lower() and not any(w in c.lower() for w in never)]
    assert len(hit) == 1, (half, cols)
    return hit[0]


def test_recount_table_from_events(lab, monkeypatch, capsys):
    """C8, Accepted when (2): every coin-ALL, state-ALL, cut-ALL up/down cell's n per half and mean signed cost units, recounted by this
    test's own code from EVENTS (rows of that checkpoint and direction with the horizon measured)"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    ev = table(out, 'EVENTS')
    tab = [r for r in table(out, 'TABLE') if r['cut'] == 'ALL' and r['state'] == 'ALL' and r['coin'] == 'ALL'
           and r['direction'] in ('up', 'down')]
    assert tab
    m2 = mean_col(list(tab[0]), 'h2')
    for c in tab:
        xs = [e[f"signed_cu_{c['horizon_min']}"] for e in ev if e['checkpoint_min'] == c['checkpoint_min']
              and e['direction'] == c['direction'] and e['half'] == 'H2' and not empty(e[f"signed_cu_{c['horizon_min']}"])]
        assert c['n_h2'] == len(xs) and c['n_h1'] == 0, c
        if xs:
            assert abs(c[m2] - float(np.mean(xs))) < TOL, c


def test_known_hype_cost_and_cost_from_file(lab, monkeypatch, capsys):
    """C5, design Never recompute: HYPE's cost is 13 bps from the cost line; the cost is read from the given file, so a planted line
    "cost 0.20% round trip (HYPE 0.10%)" gives 20 and 10 (no cost written in the code, R7)"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys, coins='HYPE')
    assert rc == 0, err
    h = events_of(out, S1)[('HYPE', 0)]
    assert h['cost_bps'] == 13.0 and abs(h['signed_cu_60'] - 60 / 13) < TOL
    lab.cost.write_text('pass line planted\ncost 0.20% round trip (HYPE 0.10%)\n', encoding='utf-8')
    rc, out2, err = run(lab, monkeypatch, capsys, coins='BTC,HYPE', out=lab.root / 'out2', cache=lab.root / 'cache2')
    assert rc == 0, err
    ev = events_of(out2, S1)
    assert ev[('BTC', 0)]['cost_bps'] == 20.0 and ev[('HYPE', 0)]['cost_bps'] == 10.0
    assert abs(ev[('BTC', 0)]['signed_cu_60'] - 3.0) < TOL


# ---------------------------------------------------------------- refusals (C1, ASK Example 3) and unreadable inputs

@pytest.mark.parametrize('coins,days,word', [('BTC', '20251010', '20251010'), ('DOGE', D, 'DOGE'), ('BTC,ETH', '20251010,' + D, '20251010')])
def test_planted_refusal_before_any_read(lab, monkeypatch, capsys, coins, days, word):
    """C1, ASK Example 3, R12: a named day not in the guard's ALLOWED_CD or a coin not in COINS: exit 2 before any read (the class root
    does not even exist, which would be exit 3 after a read), stderr names it, nothing written"""
    lab.class_root.rename(lab.root / 'no_such_store')
    rc, out, err = run(lab, monkeypatch, capsys, coins=coins, days=days)
    assert rc == 2 and word in err
    assert parquets(out) == [] and parquets(lab.root / 'cache') == []


def test_planted_ref_coin_refused(lab, monkeypatch, capsys):
    """C1, ruling news_drift_4 point 1: the required --ref-coin must be a guard COINS coin; --ref-coin DOGE is refused before any read
    (the class root does not exist, which would be exit 3 after a read): exit 2, stderr names DOGE, nothing written"""
    lab.class_root.rename(lab.root / 'no_such_store')
    out, cache = lab.root / 'out', lab.root / 'cache'
    argv = lab.argv('BTC,ETH', D, out, cache)
    argv[argv.index('--ref-coin') + 1] = 'DOGE'
    rc, out, err = run(lab, monkeypatch, capsys, out=out, cache=cache, argv=argv)
    assert rc == 2 and 'DOGE' in err
    assert 'unrecognized arguments' not in err      # the tool's own refusal, not argparse failing on an unknown --ref-coin
    assert parquets(out) == [] and parquets(cache) == []


def test_cutoff_day_on_or_after_20260601_refused(lab, monkeypatch, capsys):
    """C1, ASK Not its job and Example 3: a day on or after 2026-06-01 is refused before any read even when the guard lists it (the
    planted guard allows 2026-06-01): exit 2, stderr names the day, nothing written"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys, coins='BTC', days='20260601')
    assert rc == 2 and ('20260601' in err or '2026-06-01' in err)
    assert parquets(out) == [] and parquets(lab.root / 'cache') == []


def test_planted_unreadable_input_exit3(lab, monkeypatch, capsys):
    """answers.toml command, ARCH 6.5: an allowed day whose class folder is missing, or a missing cost line file, stops with exit 3,
    stderr naming the file or folder, and no output parquet"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys, days=DA)
    assert rc == 3 and (DA in err or 'day=' + DA in err) and parquets(out) == []
    lab.cost.unlink()
    rc, out, err = run(lab, monkeypatch, capsys, out=lab.root / 'out_b')
    assert rc == 3 and 'PASS_LINE' in err and parquets(out) == []


def test_known_range_keeps_allowed_days(lab, monkeypatch, capsys):
    """answers.toml command, ASK Input days: a range a..b keeps only the allowed days within it (20260215..20260218 -> 20260217 alone)
    and gives the same EVENTS as the named day"""
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    rc, out2, err = run(lab, monkeypatch, capsys, days='20260215..20260218', out=lab.root / 'out2')
    assert rc == 0, err
    assert table(out2, 'EVENTS') == table(out, 'EVENTS')


# ---------------------------------------------------------------- cache and same output (F2, N5)

def test_known_class_cache_named_by_sha16(lab, monkeypatch, capsys):
    """F2, answers.toml input (1): class.csv is cached as CACHE/class/day=D/<sha16 of the csv>.parquet (sha16 = the first 16 hex of
    sha256, nc_l0_base.sha16_bytes); a second run reads the cache (the file is not written again) and gives the same rows (N5)"""
    example_world(lab)
    csv = next(lab.class_root.glob(f'day={D}/class_*/class.csv'))
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    want = lab.root / 'cache' / 'class' / f'day={D}' / (hashlib.sha256(csv.read_bytes()).hexdigest()[:16] + '.parquet')
    assert want.is_file(), sorted(str(p) for p in parquets(lab.root / 'cache'))
    assert len(list((lab.root / 'cache' / 'tone' / f'day={D}').glob('*.parquet'))) == 1
    stamp = want.stat().st_mtime_ns
    rc, out2, err = run(lab, monkeypatch, capsys, out=lab.root / 'out2')
    assert rc == 0, err
    assert want.stat().st_mtime_ns == stamp
    for name in OUTS:
        assert table(out2, name) == table(out, name), name


# ---------------------------------------------------------------- the pass line world (C7, C8, C9)

def pass_world(lab, n_down_h1=20, sign=1):
    """two days, DA (H1) and D (H2), BTC only: per day n down stories (P1, tone -5) every 30 min from 01:00Z while the price falls
    100 bps an hour (times sign), a flat no-news gap 11:30-15:00Z, then 20 neutral stories (tone 0) every 20 min from 16:00Z on a flat
    price. So the down cell at 60 min has mean signed +5.88 cost units (sign 1), the matched no-news mean 0 and the placebo 0 with
    n 40 -> PAYS by meaning 11; sign -1 -> NO; 19 stories in H1 -> CANNOT TELL"""
    knots, level = [], 0.0
    for day in (DA, D):
        d0 = day0(day)
        n_down = n_down_h1 if day == DA else 20
        rows = [crow(gid(f'g-{day}-d{k}'), 'MARKET', 'P1', f'd{day}{k:04d}', 1, (d0 + 3600 + 1800 * k) * US, stream='CRYPTO', kind=10)
                for k in range(n_down)]
        rows += [crow(gid(f'g-{day}-n{k}'), 'MARKET', 'P1', f'n{day}{k:04d}', 1, (d0 + 57600 + 1200 * k) * US, stream='CRYPTO', kind=10)
                 for k in range(20)]
        lab.add_day(day, rows)
        lab.add_tone(day, 'crypto', [(f'g-{day}-d{k}', 0, -5.0) for k in range(n_down)] + [(f'g-{day}-n{k}', 0, 0.0) for k in range(20)])
        knots += [(d0 + 3600, level), (d0 + 41400, level - 1050.0 * sign)]
        level -= 1050.0 * sign
    lab.set_prices({'BTC': knots})


@pytest.mark.parametrize('n_down_h1,sign,verdict', [(20, 1, 'PAYS'), (20, -1, 'NO'), (19, 1, 'CANNOT TELL')])
def test_known_pass_line_verdicts(lab, monkeypatch, capsys, n_down_h1, sign, verdict):
    """C7, C8, C9, meaning 11 and 12: the ALL/0/ALL/down/60/ALL cell: n per half, half H1 for 2025-11-05 and H2 for 2026-02-17,
    pooled excess interval above 0 when the moves beat the flat no-news pool, and the verdict PAYS / NO / CANNOT TELL as written"""
    pass_world(lab, n_down_h1, sign)
    rc, out, err = run(lab, monkeypatch, capsys, coins='BTC', days=f'{DA},{D}')
    assert rc == 0, err
    c = cells(out)
    assert len(c) == 1, c
    c = c[0]
    assert (c['n_h1'], c['n_h2']) == (n_down_h1, 20) and c['verdict'] == verdict and not empty(c['verdict_why'])
    assert c['n_days'] == 2
    if verdict == 'PAYS':
        assert c['ci_lo'] > 0
    halves = {(r['t_c'] - 1) // 86400 * 86400: r['half'] for r in table(out, 'EVENTS')}
    assert set(halves.items()) == {(day0(DA), 'H1'), (day0(D), 'H2')}
    for r in table(out, 'EVENTS'):
        if r['direction'] == 'down' and r['checkpoint_min'] == 0:
            assert abs(r['signed_cu_60'] - sign * 100 / 17) < 1e-4


def test_known_big_falls(lab, monkeypatch, capsys):
    """C11, design step 9, meaning 13: BTC's most negative 4-hour move of the example world starts at 11:15Z (T, -60 bps); at most 10
    falls per coin, no two starts within 240 min, both ends inside the allowed day (d0, d0+86400], every row carries the words
    "the table holds this day" """
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys)
    assert rc == 0, err
    bf = table(out, 'BIG_FALLS')
    btc = sorted({int(r['fall_start']) for r in bf if r['coin'] == 'BTC'})
    assert T in btc and 1 <= len(btc) <= 10
    assert all(b - a >= 14400 for a, b in zip(btc, btc[1:]))
    assert all(D0 < s and s + 14400 <= D0 + 86400 for s in btc)
    for r in bf:
        assert any(isinstance(v, str) and 'the table holds this day' in v for v in r.values()), r


# ---------------------------------------------------------------- properties (hypothesis), each recounted by this test's code

LEVELS = ('P1', 'P2', 'P3')
row_st = st.tuples(st.integers(0, 2400), st.sampled_from(LEVELS), st.integers(1, 15), st.integers(0, 3))
tone_st = st.one_of(st.none(), st.integers(-16, 16).map(lambda x: x / 2))


@settings(max_examples=6, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(rows=st.lists(row_st, min_size=1, max_size=6), tones=st.lists(tone_st, min_size=4, max_size=4))
def test_property_checkpoint_columns_match_recount(tmp_path, monkeypatch, capsys, rows, tones):
    """C2, C4 for any story: at each checkpoint only rows known at or before t_c count; level_at is the best level, breadth the largest
    n_sources with its word, n_items the distinct item_id count, tone_mean the mean over distinct items with a GDELT tone (empty when
    none), direction by -3 / +3"""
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
    assert sorted(ev) == [('BTC', 0), ('BTC', 15), ('BTC', 30)]
    for cp in (0, 15, 30):
        known = [r for r in rows if r[0] <= 60 * cp]
        items = sorted({r[3] for r in known})
        ts = [tones[i] for i in items if tones[i] is not None]
        tm = float(np.mean(ts)) if ts else None
        word_of = max(r[2] for r in known)
        e = ev[('BTC', cp)]
        assert e['level_at'] == min(r[1] for r in known) and e['breadth'] == word_of and e['n_items'] == len(items)
        assert e['breadth_word'] == ('small' if word_of <= 2 else 'large' if word_of <= 9 else 'very large')
        if tm is None:
            assert empty(e['tone_mean']) and e['direction'] == 'none'
        else:
            assert abs(e['tone_mean'] - tm) < TOL
            assert e['direction'] == ('down' if tm <= -3 else 'up' if tm >= 3 else 'none')


@settings(max_examples=6, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(lv=st.lists(st.integers(-200, 200), min_size=4, max_size=4), tone=st.sampled_from([-5.0, 5.0, 0.0]))
def test_property_moves_and_state_match_recount(tmp_path, monkeypatch, capsys, lv, tone):
    """C5 for any price path: prior, +60, +240 in bps, signed and abs cost units and the state at checkpoint 0, recounted from the
    planted knots (meanings 5 and 6)"""
    a, b, c, d = lv
    assume(abs(b - a) != 17)
    lab = Lab(tempfile.mkdtemp(dir=tmp_path))
    lab.add_day(D, [crow(gid('g-m'), 'MARKET', 'P1', 'prop0000000002', 1, T * US)])
    lab.add_tone(D, 'crypto', [('g-m', 0, tone)])
    lab.set_prices({'BTC': [(T - 900, a), (T, b), (T + 3600, c), (T + 14400, d)]})
    rc, out, err = run(lab, monkeypatch, capsys, coins='BTC')
    assert rc == 0, err
    e = events_of(out, 'prop0000000002')[('BTC', 0)]
    prior, m60, m240 = b - a, c - b, d - b
    assert abs(e['prior_bps'] - prior) < 1e-6 and abs(e['move_bps_60'] - m60) < 1e-6 and abs(e['move_bps_240'] - m240) < 1e-6
    assert abs(e['abs_cu_60'] - abs(m60) / 17) < 1e-6 and abs(e['abs_cu_240'] - abs(m240) / 17) < 1e-6
    if tone == 0.0:
        assert e['direction'] == 'none' and empty(e['signed_cu_60'])
        assert e['state'] == ('moving' if abs(prior) > 17 else 'quiet')
    else:
        s = 1 if tone > 0 else -1
        assert abs(e['signed_cu_60'] - s * m60 / 17) < 1e-6 and abs(e['signed_cu_240'] - s * m240 / 17) < 1e-6
        x = s * prior
        assert e['state'] == ('with' if x > 17 else 'against' if x < -17 else 'flat')


# ---------------------------------------------------------------- speed (N1)

def test_speed_cached_two_day_run(lab, monkeypatch, capsys):
    """N1, ASK design Speed budget: the full 116-day run with caches is under 60 s (limit 300 s), so a two-day run with its caches
    present must be well under 60 s"""
    pass_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys, coins='BTC', days=f'{DA},{D}')
    assert rc == 0, err
    t0 = time.monotonic()
    rc, out, err = run(lab, monkeypatch, capsys, coins='BTC', days=f'{DA},{D}', out=lab.root / 'out2')
    assert rc == 0, err
    assert time.monotonic() - t0 < 60
