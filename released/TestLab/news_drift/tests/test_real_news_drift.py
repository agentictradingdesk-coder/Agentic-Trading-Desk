"""T2 real-data tests of news_drift (REAL DATA, ALWAYS; RULES.md): the one command of answers.toml on the real stores, for the
examples' call coins BTC,ETH days 20260217 (ASK.md Examples 1 and 2), with values from ASK.md "Values, checked at T2 and V1"
(ruling news_drift_1 points 1 and 3; tolerance 0.1 bps and 0.01 cost units, tone to its 3 written decimals).
The guard day edge: 20260218 is not an allowed day, so every +1440 of story 85e724249be0c878 is not measurable and carries the
guard's refusal (ASK Example 2 (1)); the guard masks dates in its refusal text (guard_v9g.py docstring item 6), so the test asks
for the words "not allowed", not for the date.
Run as a subprocess with the real paths (the real guard installs its open-log hook in the process that imports it)."""
import subprocess
from pathlib import Path

import pyarrow.parquet as pq
import pytest

HOME = Path(__file__).resolve().parents[1]
LAB = next(p for p in Path(__file__).resolve().parents if (p / 'testlab' / '.venv').is_dir())
PY = LAB / 'testlab' / '.venv' / 'bin' / 'python'
REAL = ['--ref-coin', 'BTC',                                # required, ruling news_drift_4 point 1
        '--class-root', '${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed',
        '--guard', '${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py',
        '--class-code', '${HOME_DIR}/volat_release/Live/news_class/current/code',
        '--reader-home', '${HOME_DIR}/volat_release/Live/news_class/current/tree/team/LAYERS/tools/news_reader_v3',
        '--for-root', '${HOME_DIR}/volat_store/news_class_v1/frozen_root/volat-agent/forensics',
        '--packs', '${HOME_DIR}/volat_store/news_class_v1/packs/news_v4',
        '--cost-line', '${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/PASS_LINE_20261207T172455Z.txt']
STORY = '85e724249be0c878'
# ASK Example 1 values: checkpoint -> t_c, breadth, word, n_items, tone_mean, level_at
STORY_AT = {0: (1771326900, 1, 'small', 1, -3.243, 'P3'), 15: (1771327800, 2, 'small', 2, -3.362, 'P3'),
            30: (1771328700, 3, 'large', 3, -3.462, 'P1')}
# (coin, checkpoint) -> prior, state, move_60, signed_60, move_240, signed_240
MOVES = {('BTC', 0): (5.6, 'flat', 27.3, -1.61, -160.2, 9.42), ('ETH', 0): (20.4, 'against', 10.4, -0.61, -91.8, 5.40),
         ('BTC', 15): (2.3, 'flat', 29.6, -1.74, -156.9, 9.23), ('ETH', 15): (-2.8, 'flat', 10.2, -0.60, -99.0, 5.83),
         ('BTC', 30): (-24.5, 'with', 64.8, -3.81, -108.5, 6.38), ('ETH', 30): (-19.1, 'with', 39.1, -2.30, -63.5, 3.73)}


@pytest.fixture(scope='module')
def real_out(tmp_path_factory):
    base = tmp_path_factory.mktemp('real')
    cmd = [str(PY), '-B', str(HOME / 'src' / 'news_drift.py'), '--coins', 'BTC,ETH', '--days', '20260217'] + REAL + \
          ['--cache', str(base / 'cache'), '--out', str(base / 'out')]
    p = subprocess.run(cmd, cwd=str(LAB), capture_output=True, text=True, timeout=900)
    assert p.returncode == 0, p.stderr[-2000:]
    return base / 'out'


def story_rows(out):
    rows = pq.ParquetFile(str(out / 'EVENTS.parquet')).read().to_pylist()
    return {(r['coin'], r['checkpoint_min']): r for r in rows if r['story_id'] == STORY}


def empty(v):
    return v is None or v == '' or v != v


def test_real_example1_rows(real_out):
    """C12, ASK Example 1, Accepted when (1): story 85e724249be0c878 on 20260217, its six rows as the card writes them"""
    ev = story_rows(real_out)
    assert sorted(ev) == sorted(MOVES)
    for (coin, cp), (prior, state, m60, s60, m240, s240) in MOVES.items():
        r = ev[(coin, cp)]
        t_c, br, word, n, tone, lvl = STORY_AT[cp]
        assert (r['t_c'], r['breadth'], r['breadth_word'], r['n_items'], r['level_at']) == (t_c, br, word, n, lvl), (coin, cp)
        assert abs(r['tone_mean'] - tone) < 0.001 and r['direction'] == 'down'
        assert (r['news_coin'], r['stream'], r['kind'], r['cost_bps'], r['half']) == ('MARKET', 'POLITICAL', 11, 17.0, 'H2')
        assert abs(r['prior_bps'] - prior) <= 0.1 and r['state'] == state, (coin, cp)
        assert abs(r['move_bps_60'] - m60) <= 0.1 and abs(r['move_bps_240'] - m240) <= 0.1, (coin, cp)
        assert abs(r['signed_cu_60'] - s60) <= 0.01 and abs(r['signed_cu_240'] - s240) <= 0.01, (coin, cp)


def test_real_day_edge_1440_not_measurable(real_out):
    """C6, C12, ASK Example 2 (1), guard day edges (d0, d0+86400]: +1440 from 20260217 reaches 20260218, not allowed: move and cost
    units empty, never 0, why_not_1440 holds the guard's refusal, and COUNTS counts the horizons not measurable"""
    ev = story_rows(real_out)
    assert len(ev) == 6
    for r in ev.values():
        assert empty(r['move_bps_1440']) and empty(r['signed_cu_1440']) and empty(r['abs_cu_1440'])
        assert 'not allowed' in (r['why_not_1440'] or '')
    counts = pq.ParquetFile(str(real_out / 'COUNTS.parquet')).read().to_pylist()
    assert sum(int(c['value']) for c in counts if 'measur' in str(c['name']).lower()) >= 6


def test_real_example2_doubled_item_and_checkpoint_edge(real_out):
    """C2, C4, ASK Example 2 (2) and (3): whdh.com's two rows are one item at 30 min (n_items 3, tone -3.462 not -3.512, level P1);
    wral.com known 11:30:00Z is in checkpoint 15, not 0 (n_items 1 then 2)"""
    ev = story_rows(real_out)
    assert ev[('BTC', 30)]['n_items'] == 3 and abs(ev[('BTC', 30)]['tone_mean'] + 3.462) < 0.001 and ev[('BTC', 30)]['level_at'] == 'P1'
    assert (ev[('BTC', 0)]['n_items'], ev[('BTC', 15)]['n_items']) == (1, 2)
    assert ev[('BTC', 0)]['t_first'] == 1771326900


def test_real_all_five_outputs_and_verdicts(real_out):
    """F10, C9: the five parquet files are written and every TABLE cell has a verdict and a reason; one day cannot reach 20 a half,
    so no cell says PAYS (meaning 11)"""
    for name in ('EVENTS', 'MATCHED', 'TABLE', 'BIG_FALLS', 'COUNTS'):
        assert (real_out / f'{name}.parquet').is_file()
    tab = pq.ParquetFile(str(real_out / 'TABLE.parquet')).read().to_pylist()
    assert tab and all(r['verdict'] in ('NO', 'CANNOT TELL', 'SIZE ONLY') and not empty(r['verdict_why']) for r in tab)
