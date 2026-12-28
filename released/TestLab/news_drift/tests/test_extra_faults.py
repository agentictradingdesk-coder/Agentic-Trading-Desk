"""T3 extra tests of news_drift: planted faults that survived the keeper's check of 2026-12-09T01:3xZ. Each test asks what the
contract says (answers.toml output_row, receipt_fields, claims C8, C9, C11; ARCHITECTURE design steps 3, 8, 9), never only that
a line ran. Helpers come from the locked T2 module.
"""
import math
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

import pytest

from test_news_drift import CLASS_CODE, D, S1, Lab, example_world, run, table

import news_drift


@pytest.fixture
def lab(tmp_path):
    return Lab(tmp_path / 'lab')


def nan(v):
    return v is None or (isinstance(v, float) and math.isnan(v))


def example_run(lab, monkeypatch, capsys):
    example_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys, coins='BTC,ETH', days=D)
    assert rc == 0, err
    return out


# ---------------------------------------------------------------- C8: the bootstrap ci of the pooled excess

def test_boot_ci_of_a_constant_excess_is_that_constant():
    """every draw of a constant excess has mean 1.0, so both percentiles are 1.0 (C8: the pooled excess interval)"""
    lo, hi = news_drift.boot_ci(np.array([1.0, 1.0, 1.0]), np.array([1, 2, 3]))
    assert lo == 1.0 and hi == 1.0


def test_cell_ci_leaves_out_a_not_measurable_event():
    """an event whose horizon is not measurable (C6) has no move, so it is not in the pooled excess even when its matched mean
    exists: the ci is that of the measured events only (excess 1.5 and 3.5, one per day)"""
    ev = {'half': np.array(['H2', 'H2', 'H2'], dtype=object), 'abs_cu_60': np.array([2.0, 4.0, np.nan]),
          'signed_cu_60': np.array([2.0, 4.0, np.nan]), 'msig_60': np.array([0.5, 0.5, 0.5]), 'mabs_60': np.array([1.0, 1.0, 1.0]),
          'day': np.array([1, 2, 3]), 'prior_bps': np.zeros(3), 'cost_bps': np.full(3, 17.0), 'move_bps_60': np.array([34.0, 68.0, np.nan])}
    r = news_drift.cell_row(ev, np.arange(3), np.zeros(0, dtype=np.int64), 'up', 'ALL', 60)
    assert r['not_measurable'] == 1 and r['n_h2'] == 2
    assert 1.5 <= r['ci_lo'] <= r['ci_hi'] <= 3.5


# ---------------------------------------------------------------- C8, C9 on a full run

def test_coin_cells_are_only_for_cut_all(lab, monkeypatch, capsys):
    """design step 8: cells by cut and value for coin ALL, and each coin for cut ALL only"""
    rows = table(example_run(lab, monkeypatch, capsys), 'TABLE')
    coin_rows = [r for r in rows if r['coin'] != 'ALL']
    assert coin_rows, 'no per-coin cell at all'
    assert {r['cut'] for r in coin_rows} == {'ALL'}
    assert {r['cut'] for r in rows if r['coin'] == 'ALL'} > {'ALL'}


def test_direction_none_cells_have_no_share_but_a_size_ratio(lab, monkeypatch, capsys):
    """C9: direction none is SIZE ONLY, so its signed numbers (mean, share at 3 cost units) stay empty while the size ratio is shown"""
    rows = table(example_run(lab, monkeypatch, capsys), 'TABLE')
    none_rows = [r for r in rows if r['direction'] == 'none' and r['n_h2'] > 0]
    assert none_rows
    assert all(nan(r['share3_h2']) and nan(r['mean_cu_h2']) and r['verdict'] == 'SIZE ONLY' for r in none_rows)
    sized = [r for r in rows if not nan(r['size_ratio_h2'])]
    assert sized, 'no cell shows a size ratio'
    assert all(r['size_ratio_h2'] >= 0 for r in sized)


def test_size_ratio_is_mean_abs_move_over_matched_abs(lab, monkeypatch, capsys):
    """the size ratio of every per-coin cell with one state, H2: mean |move| / cost of its events over the matched pool's mean
    abs cost units (MATCHED, same coin, half, direction, state, horizon), recounted from EVENTS and MATCHED; empty without a pool"""
    out = example_run(lab, monkeypatch, capsys)
    events = table(out, 'EVENTS')
    pool = {(r['coin'], r['direction'], r['state'], r['horizon_min']): r['mean_abs_cu'] for r in table(out, 'MATCHED') if r['half'] == 'H2'}
    compared = 0
    for c in table(out, 'TABLE'):
        if c['cut'] != 'ALL' or c['coin'] == 'ALL' or c['state'] == 'ALL':
            continue
        h = c['horizon_min']
        ev = [r for r in events if r['coin'] == c['coin'] and r['checkpoint_min'] == c['checkpoint_min'] and r['half'] == 'H2'
              and r['direction'] == c['direction'] and r['state'] == c['state'] and not nan(r[f'abs_cu_{h}'])]
        m = pool.get((c['coin'], c['direction'], c['state'], h))
        if ev and not nan(m) and m > 0:
            want = np.mean([r[f'abs_cu_{h}'] for r in ev]) / m
            assert c['size_ratio_h2'] is not None and abs(c['size_ratio_h2'] - want) < 1e-9, c
            compared += 1
        else:
            assert nan(c['size_ratio_h2']), c
    assert compared > 0


# ---------------------------------------------------------------- C11: BIG_FALLS story rows

def test_big_fall_story_row_carries_story_and_its_table_verdict(lab, monkeypatch, capsys):
    """C11: the BTC fall from 11:15Z (-60 bps over 4 h) lists story S1 known at 11:15Z, with its direction, state and the TABLE
    verdict of its cell (cut ALL, coin ALL, checkpoint, state, direction, 240 min)"""
    out = example_run(lab, monkeypatch, capsys)
    falls = [r for r in table(out, 'BIG_FALLS') if r['coin'] == 'BTC' and r['story_id'] == S1]
    assert falls, 'S1 not listed before any BTC fall'
    cells = {(r['checkpoint_min'], r['state'], r['direction']): r['verdict'] for r in table(out, 'TABLE')
             if r['cut'] == 'ALL' and r['coin'] == 'ALL' and r['horizon_min'] == 240}
    for f in falls:
        assert f['direction'] == 'down'
        assert f['state'] in ('with', 'against', 'flat')
        assert f['verdict_240'] and f['verdict_240'] == cells[(f['checkpoint_min'], f['state'], f['direction'])]


def test_big_falls_direct_story_row():
    """big_falls on a planted event: the story row names its story_id and direction, and the verdict of its key"""
    t = 1771286400 + 60
    ev = {k: np.array(v, dtype=object) for k, v in {
        'coin': ['BTC'], 'story_id': ['s-one'], 'news_coin': ['MARKET'], 'stream': ['CRYPTO'], 'level_at': ['P1'],
        'breadth_word': ['small'], 'direction': ['down'], 'state': ['flat'], 'title_first': ['a title']}.items()}
    ev.update(t_c=np.array([t], dtype=np.int64), t_first=np.array([t], dtype=np.int64), checkpoint_min=np.array([0], dtype=np.int64),
              kind=np.array([3], dtype=np.int64))

    class Slope:
        def at(self, _coin, times):
            tt = np.asarray(times, dtype=np.int64)
            return -tt.astype(np.float64) * 1e-7, np.full(len(tt), '', dtype=object)
    out = news_drift.big_falls(ev, ['BTC'], [20260217], Slope(), {(0, 'flat', 'down'): 'NO'})
    rows = [r for r in out if r['story_id'] == 's-one']
    assert rows
    assert all(r['direction'] == 'down' and r['state'] == 'flat' and r['verdict_240'] == 'NO' for r in rows)


# ---------------------------------------------------------------- receipt_fields

def test_receipt_counts_judged_cells_and_keeps_input_fp(lab, monkeypatch, capsys):
    """receipt_fields: input_fp is a field, n_cases = TABLE cells with direction up or down, n_pass + n_fail = n_cases"""
    out = example_run(lab, monkeypatch, capsys)
    rec = sorted(Path(out, 'receipts').rglob('*.parquet'))
    assert rec, 'no receipt written'
    r = pq.ParquetFile(str(rec[-1])).read().to_pylist()[0]
    tab = table(out, 'TABLE')
    judged = [x for x in tab if x['direction'] != 'none']
    assert len(judged) < len(tab)
    assert 'input_fp' in r and r['input_fp']
    assert r['n_cases'] == len(judged)
    assert r['n_pass'] == sum(1 for x in judged if x['verdict'] == 'PAYS')
    assert r['n_fail'] == r['n_cases'] - r['n_pass']


# ---------------------------------------------------------------- design step 3: the reader and the tone cache key

READER_V3_ONLY = '''
import numpy as np
class NewsReader:
    def __init__(self, for_root, packs=None, calendar=None, **kw):
        if calendar != 'V3':
            raise ValueError('planted: calendar must be V3, got ' + repr(calendar))
        if packs != PACKS:
            raise ValueError('planted: packs not passed by name')
    def gdelt(self, D, kind):
        return {'meta': {'has': False}}
'''


def test_tone_day_opens_reader_with_calendar_v3(tmp_path):
    """design step 3: NewsReader(for_root, packs, calendar V3)"""
    home = tmp_path / 'reader'
    home.mkdir()
    packs = str(tmp_path / 'packs')
    (home / 'prod_reader_news_v3.py').write_text(f'PACKS = {packs!r}\n' + READER_V3_ONLY, encoding='utf-8')
    ids, tones = news_drift.tone_day(CLASS_CODE, str(home), str(tmp_path), packs, int(D))
    assert ids == [] and tones == []


def packs_tree(tmp_path):
    packs = tmp_path / 'packs'
    (packs / 'gdelt' / 'crypto').mkdir(parents=True)
    (packs / 'gdelt' / 'crypto' / f'pack_{D}.json').write_text('abc', encoding='utf-8')
    other = packs / 'gdelt' / 'crypto' / 'pack_20251105.json'
    other.write_text('x', encoding='utf-8')
    return packs, other


def test_tone_key_follows_only_the_days_own_pack_files(tmp_path):
    """the tone cache is named by the day's pack manifests: another day's pack changing leaves the key, the day's own changes it"""
    packs, other = packs_tree(tmp_path)
    k0 = news_drift.tone_key(str(packs), int(D))
    other.write_text('a much longer other day', encoding='utf-8')
    assert news_drift.tone_key(str(packs), int(D)) == k0
    (packs / 'gdelt' / 'crypto' / f'pack_{D}.json').write_text('abcdef', encoding='utf-8')
    assert news_drift.tone_key(str(packs), int(D)) != k0


def test_tone_key_does_not_depend_on_the_working_folder(tmp_path, monkeypatch):
    """the same packs give the same cache name from any working folder (R15b: the cache is found again next run)"""
    packs, _other = packs_tree(tmp_path)
    (tmp_path / 'w1' / 'deep').mkdir(parents=True)
    monkeypatch.chdir(tmp_path / 'w1')
    k1 = news_drift.tone_key(str(packs), int(D))
    monkeypatch.chdir(tmp_path / 'w1' / 'deep')
    assert news_drift.tone_key(str(packs), int(D)) == k1
