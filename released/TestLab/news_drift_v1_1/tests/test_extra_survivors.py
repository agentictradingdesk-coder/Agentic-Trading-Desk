"""T3 extra tests of news_drift_v1_1: each one catches planted faults that survived the T2 tests (k check 2026-12-09).
They reuse the locked T2 planted lab (test_news_drift_v1_1: Lab, run, crow, gid) and call the imported module, never runpy.
"""
import json
import os
from types import SimpleNamespace

import numpy as np
import pytest

from test_news_drift_v1_1 import US, D, D0, Lab, counts_of, crow, day0, gid, run, table

SX = 'c0ffee00000000f1'
TX = D0 + 30000                                   # minute 500 of the day, so TX + 600 is on the minute grid


@pytest.fixture
def lab(tmp_path):
    return Lab(tmp_path / 'lab')


def fall_world(lab):
    """a BTC P1 story SX at TX, tone -9 (down); BTC rises to TX+600 then falls 100 bps, so its largest 4-hour fall starts at TX+600
    with SX known before it; ZEC falls 80 bps later in the day with no story (the none row)"""
    lab.add_day(D, [crow(gid('g-fx'), 'BTC', 'P1', SX, 2, TX * US, stream='CRYPTO', kind=3)])
    lab.add_tone(D, 'crypto', [('g-fx', 0, -9.0)])
    lab.set_prices({'BTC': [(D0, -50), (TX + 600, 0), (TX + 1200, -100)],
                    'ZEC': [(D0 + 50000, 0), (D0 + 53600, -80)]})


def test_big_falls_hit_row_and_none_row(lab, monkeypatch, capsys):
    """ask Job 4 and V1.0 BIG_FALLS: a fall row with a story carries that story's news_coin and kind; a fall with no P1/P2 story
    is one row whose note says so"""
    fall_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys, coins='BTC,ZEC')
    assert rc == 0, err
    falls = table(out, 'BIG_FALLS')
    hit = [r for r in falls if r['story_id'] == SX]
    assert len(hit) == 1
    assert (hit[0]['coin'], hit[0]['fall_start'], hit[0]['news_coin'], hit[0]['kind']) == ('BTC', TX + 600, 'BTC', 3)
    zec = [r for r in falls if r['coin'] == 'ZEC']
    assert len(zec) == 1 and zec[0]['story_id'] is None
    assert zec[0]['note'] and zec[0]['note'].startswith('no P1 or P2 story known in the 6 hours before the fall')


def test_counts_names_and_all_cut_value(lab, monkeypatch, capsys):
    """V1.0 COUNTS names kept (ask Output COUNTS, the V1.0 counts): prior_not_measurable and p3_stories are rows; TABLE cut ALL has
    value ALL (V1.0 TABLE cells)"""
    fall_world(lab)
    rc, out, err = run(lab, monkeypatch, capsys, coins='BTC,ZEC')
    assert rc == 0, err
    c = counts_of(out)
    assert 'prior_not_measurable' in c and 'p3_stories' in c
    assert c['p3_stories'] == 0
    rows = [r for r in table(out, 'TABLE') if r['cut'] == 'ALL']
    assert len(rows) > 0
    assert {r['value'] for r in rows} == {'ALL'}


def test_half_of_guard_day_edge():
    """V1.0 meaning 12 with the guard day edges (d0, d0+86400]: 2026-01-01 00:00:00 belongs to 31 Dec 2025, so H1; one second later H2"""
    import news_drift_v1_1 as m
    t = day0('20260101')
    assert list(m.half_of(np.array([t, t + 1, t - 1]), 2026)) == ['H1', 'H2', 'H1']


def test_peak_memory_is_in_mb():
    """ask Accepted when 4: peak_rss_mb in MB; this test process is far below 20 GB and above 1 MB"""
    import news_drift_v1_1 as m
    v = m.peak_memory()
    assert 1 < v < 20000, v


def test_read_tones_writes_the_tone_cache_folder(tmp_path, monkeypatch):
    """ask Input (2): a missing tone day is read and kept as CACHE/tone/day=D/<key>.parquet, folder name tone as V1.0 wrote it"""
    import news_drift_v1_1 as m
    monkeypatch.setattr(m, 'tone_day', lambda *a: (['k1'], [2.5]))
    cache = tmp_path / 'cache'
    args = SimpleNamespace(cache=str(cache), packs=str(tmp_path / 'nopacks'), class_code='x', reader_home='y', for_root='z')
    tone, paths = m.read_tones(args, [20260217])
    assert tone == {'k1': 2.5}
    assert os.listdir(cache) == ['tone']
    assert os.listdir(cache / 'tone') == ['day=20260217']
    assert len(paths) == 1 and os.path.isfile(paths[0])


def test_cell_row_up_direction_pays():
    """design meaning 5: an up cell with 20 batches per half, mean 5 cost units, excess over control 1 above 0 and control 2 n 20
    mean 0 gives PAYS"""
    import news_drift_v1_1 as m
    n_ev, n_pl = 40, 20
    n = n_ev + n_pl
    t_c = np.array([day0('20251105') + 86400 * i for i in range(20)] + [day0('20260105') + 86400 * i for i in range(20)]
                   + [day0('20260105') + 3600 * i for i in range(n_pl)], dtype=np.int64)
    ev = {'half': np.array(['H1'] * 20 + ['H2'] * 20 + ['H2'] * n_pl, dtype=object),
          't_c': t_c, 'day': (t_c - 1) // 86400,
          'abs_cu_60': np.full(n, 5.0), 'signed_cu_60': np.r_[np.full(n_ev, 5.0), np.full(n_pl, np.nan)],
          'msig_60': np.r_[np.zeros(n_ev), np.full(n_pl, np.nan)], 'mabs_60': np.ones(n),
          'prior_bps': np.zeros(n), 'cost_bps': np.full(n, 17.0), 'move_bps_60': np.r_[np.full(n_ev, 85.0), np.zeros(n_pl)]}
    r = m.cell_row(ev, np.arange(n_ev), np.arange(n_ev, n), 'up', 'ALL', 60)
    assert (r['n_batches_h1'], r['n_batches_h2'], r['placebo_n']) == (20, 20, 20)
    assert r['verdict'] == 'PAYS', r['verdict_why']


RECEIPT_STUB = '''
import json, os, sys
import pyarrow.parquet as pq
t = pq.ParquetFile(sys.argv[1]).read().to_pylist()[0]
with open(os.path.join(sys.argv[2], 'seen.json'), 'w', encoding='utf-8') as f:
    json.dump({k: t[k] for k in ('n_cases', 'n_pass', 'n_fail', 'result')}, f)
'''


def test_run_receipt_counts_pays(tmp_path, monkeypatch):
    """receipt_fields: n_cases = cells with direction up or down, n_pass = cells with PAYS, n_fail the rest"""
    import news_drift_v1_1 as m
    stub = tmp_path / 'receipt_stub.py'
    stub.write_text(RECEIPT_STUB, encoding='utf-8')
    monkeypatch.setattr(m, 'find_receipt_tool', lambda: str(stub))
    tab = [{'direction': 'up', 'verdict': 'PAYS', 'verdict_why': 'a'}, {'direction': 'down', 'verdict': 'NO', 'verdict_why': 'b'},
           {'direction': 'none', 'verdict': 'SIZE ONLY', 'verdict_why': 'c'}]
    out = tmp_path / 'out'
    out.mkdir()
    m.run_receipt(str(out), 0, 1.0, 10.0, ['a.parquet'], tab)
    seen = json.loads((out / 'receipts' / 'seen.json').read_text(encoding='utf-8'))
    assert seen == {'n_cases': 2, 'n_pass': 1, 'n_fail': 1, 'result': 'PASS'}
