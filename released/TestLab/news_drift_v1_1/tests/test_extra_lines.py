"""T3 extra tests of news_drift_v1_1: the lines the keeper's line count found run by no test (k check 2026-12-09 ~06:35Z:
94, 98-99, 145, 159, 176, 202, 219, 227-228, 235-236, 240-241, 272, 298-299, 307-310, 358-362, 379, 407, 610, 718, 807-808,
828, 844, 846, 940). Each test asks what the contract says the path must give (exit code 2 or 3 and its message, a left-out
count, a refusal reason kept, no file left behind), never only that the line ran. Helpers come from the locked T2 module.
The tool's own functions are called in-process on the imported module (mutmut maps tests by module; notebook 2026-12-08).
"""
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pyarrow as pa
import pytest

from test_news_drift_v1_1 import CLASS_CODE, D, D0, DA, T, US, Lab, crow, gid

import news_drift_v1_1 as nd


def guard_ns():
    return SimpleNamespace(COINS=frozenset({'BTC', 'ETH'}), ALLOWED_CD=frozenset({('BTC', '2026-02-17'), ('ETH', '2026-02-17')}))


# ---------------------------------------------------------------- L1 arguments and refusals (exit 2 / 3)

def test_load_module_not_python_is_exit3(tmp_path):
    p = tmp_path / 'guard.txt'
    p.write_text('COINS = ()\n', encoding='utf-8')
    with pytest.raises(nd.Stop) as e:
        nd.load_module('planted_not_py_v1_1', str(p))
    assert e.value.code == 3
    assert str(p) in str(e.value)


def test_load_module_syntax_error_is_exit3(tmp_path):
    p = tmp_path / 'broken_guard.py'
    p.write_text('def (:\n', encoding='utf-8')
    with pytest.raises(nd.Stop) as e:
        nd.load_module('planted_broken_v1_1', str(p))
    assert e.value.code == 3
    assert 'cannot load' in str(e.value)


def test_admit_dashed_day_refused():
    with pytest.raises(nd.Stop) as e:
        nd.admit('BTC', '2026-02-17', guard_ns())
    assert e.value.code == 2
    assert 'not YYYYMMDD' in str(e.value)


def test_admit_no_coin_refused():
    with pytest.raises(nd.Stop) as e:
        nd.admit(' , ', D, guard_ns())
    assert e.value.code == 2
    assert 'no coin asked' in str(e.value)


def test_admit_range_with_no_allowed_day_refused():
    with pytest.raises(nd.Stop) as e:
        nd.admit('BTC', '20260301..20260305', guard_ns())
    assert e.value.code == 2
    assert 'no allowed day' in str(e.value)


def test_admit_range_keeps_only_allowed_days():
    coins, days, _ok = nd.admit('BTC,ETH', '20260215..20260219', guard_ns())
    assert coins == ['BTC', 'ETH']
    assert days == [20260217]


def test_verdict_no_control1_minutes_cannot_tell():
    v, why = nd.verdict_of('up', 20, 20, 5.0, 5.0, float('nan'), 5.0, 0.0, 20)
    assert v == 'CANNOT TELL'
    assert 'control 1' in why


# ---------------------------------------------------------------- L2 readers

def test_cost_file_without_cost_line_is_exit3(tmp_path):
    p = tmp_path / 'PASS_LINE.txt'
    p.write_text('Sizing: $10k per trade.\nno price words here\n', encoding='utf-8')
    with pytest.raises(nd.Stop) as e:
        nd.read_cost(str(p))
    assert e.value.code == 3
    assert 'round trip' in str(e.value)


def test_class_day_without_csv_is_exit3(tmp_path):
    (tmp_path / 'day=20260217' / 'class_r805d1aa7_cdc523713').mkdir(parents=True)
    with pytest.raises(nd.Stop) as e:
        nd.class_csv(str(tmp_path), 20260217)
    assert e.value.code == 3
    assert 'no class_*/class.csv' in str(e.value)


def test_class_csv_unhashable_is_exit3(tmp_path, monkeypatch):
    lab = Lab(tmp_path)
    lab.add_day(D, [crow(gid('a'), 'BTC', 'P1', 'c1', 1, T * US)])

    def refuse(_path):
        raise OSError('planted read refusal')
    monkeypatch.setattr(nd, 'sha16_file', refuse)
    with pytest.raises(nd.Stop) as e:
        nd.read_class_day(str(lab.class_root), str(tmp_path / 'cache'), int(D))
    assert e.value.code == 3
    assert 'planted read refusal' in str(e.value)


def test_cached_class_parquet_unreadable_is_exit3(tmp_path):
    lab = Lab(tmp_path)
    src = lab.add_day(D, [crow(gid('a'), 'BTC', 'P1', 'c1', 1, T * US)])
    folder = tmp_path / 'cache' / 'class' / f'day={D}'
    folder.mkdir(parents=True)
    bad = folder / (nd.sha16_file(str(src)) + '.parquet')
    bad.write_bytes(b'not a parquet file at all')
    with pytest.raises(nd.Stop) as e:
        nd.read_class_day(str(lab.class_root), str(tmp_path / 'cache'), int(D))
    assert e.value.code == 3
    assert str(bad) in str(e.value)


def test_class_csv_bad_integer_is_exit3_and_caches_nothing(tmp_path):
    lab = Lab(tmp_path)
    lab.add_day(D, [crow(gid('a'), 'BTC', 'P1', 'c1', 1, T * US, kind='eleven')])
    with pytest.raises(nd.Stop) as e:
        nd.read_class_day(str(lab.class_root), str(tmp_path / 'cache'), int(D))
    assert e.value.code == 3
    assert 'cannot read' in str(e.value)
    assert not list((tmp_path / 'cache').rglob('*.parquet'))


READER_HAS_FALSE = '''
import numpy as np
class NewsReader:
    def __init__(self, for_root, packs=None, calendar='V3', **kw):
        pass
    def gdelt(self, D, kind):
        if kind != 'crypto':
            return {'meta': {'has': False}}
        rows = [('a', False, 4.0), ('b', True, 9.0), ('a', False, 1.0), ('c', False, -5.0)]
        return {'id': np.array([r[0] for r in rows], dtype=object), 'bad': np.array([r[1] for r in rows], dtype=bool),
                'tone': np.array([r[2] for r in rows], dtype=np.float64), 'meta': {'has': True}}
'''


def test_tone_day_skips_file_with_no_rows(tmp_path):
    home = tmp_path / 'reader'
    home.mkdir()
    (home / 'prod_reader_news_v3.py').write_text(READER_HAS_FALSE, encoding='utf-8')
    ids, tones = nd.tone_day(CLASS_CODE, str(home), str(tmp_path), str(tmp_path / 'packs'), int(D))
    assert dict(zip(ids, tones, strict=True)) == {gid('a'): 4.0, gid('c'): -5.0}   # bad row left out, first tone per item


def tone_args(lab, tmp_path):
    return SimpleNamespace(cache=str(tmp_path / 'cache'), packs=str(tmp_path / 'packs'), class_code=CLASS_CODE,
                           reader_home=str(lab.reader_home), for_root=str(lab.for_root))


def test_read_tones_without_process_pool_reads_days_one_by_one(tmp_path, monkeypatch, capsys):
    lab = Lab(tmp_path)
    lab.add_tone(D, 'crypto', [('x', False, 4.5)])
    lab.add_tone(DA, 'macro', [('y', False, -3.5)])

    def no_pool(*_a, **_k):
        raise OSError('planted: no semaphores')
    monkeypatch.setattr(nd.concurrent.futures, 'ProcessPoolExecutor', no_pool)
    tone, paths = nd.read_tones(tone_args(lab, tmp_path), [int(DA), int(D)])
    assert tone == {gid('x'): 4.5, gid('y'): -3.5}
    assert len(paths) == 2 and all(Path(p).is_file() for p in paths)
    assert 'no process pool' in capsys.readouterr().err


def test_read_tones_passes_a_stop_through(tmp_path, monkeypatch):
    lab = Lab(tmp_path)

    def stop(*_a):
        raise nd.Stop(3, 'planted stop')
    monkeypatch.setattr(nd, 'tone_day', stop)
    with pytest.raises(nd.Stop) as e:
        nd.read_tones(tone_args(lab, tmp_path), [int(D)])
    assert e.value.code == 3
    assert str(e.value) == 'planted stop'


def test_read_tones_reader_failure_is_exit3(tmp_path, monkeypatch):
    lab = Lab(tmp_path)

    def boom(*_a):
        raise RuntimeError('planted reader crash')
    monkeypatch.setattr(nd, 'tone_day', boom)
    with pytest.raises(nd.Stop) as e:
        nd.read_tones(tone_args(lab, tmp_path), [int(D)])
    assert e.value.code == 3
    assert 'news reader failed' in str(e.value) and 'planted reader crash' in str(e.value)
    assert not list((tmp_path / 'cache').rglob('*.parquet'))


class PrevGuard:
    """day D0 starts its bins 600 s late; the day before is (a) a full day ending at 7.0, (b) refused, (c) empty"""

    def __init__(self, mode):
        self.mode = mode

    def prices(self, coin, t_from, t_to):
        if t_from == D0:
            ends = np.arange(D0 + 600, D0 + 86400 + 1, 3, dtype=np.int64)
            return ends, np.full(len(ends), 5.0)
        if self.mode == 'refused':
            raise ValueError('REFUSED: planted day before')
        if self.mode == 'empty':
            return np.zeros(0, np.int64), np.zeros(0)
        ends = np.arange(t_from + 3, t_to + 1, 3, dtype=np.int64)
        vals = np.full(len(ends), 6.0)
        vals[-1] = 7.0
        return ends, vals


def test_price_before_first_bin_takes_last_bin_of_day_before():
    lp, why = nd.Prices(PrevGuard('full')).at('BTC', np.array([D0 + 30, D0 + 1200]))
    assert lp.tolist() == [7.0, 5.0]
    assert why.tolist() == ['', '']


def test_price_before_first_bin_day_before_refused_keeps_reason():
    lp, why = nd.Prices(PrevGuard('refused')).at('BTC', np.array([D0 + 30, D0 + 1200]))
    assert np.isnan(lp[0]) and lp[1] == 5.0
    assert why.tolist() == ['REFUSED: planted day before', '']


def test_price_before_first_bin_day_before_empty():
    lp, why = nd.Prices(PrevGuard('empty')).at('BTC', np.array([D0 + 30]))
    assert np.isnan(lp[0])
    assert why.tolist() == ['no price bin']


# ---------------------------------------------------------------- L3 compute

def class_table(rows):
    return pa.table({k: pa.array([r[k] for r in rows], t) for k, t in nd.CLASS_COLS.items()})


def class_row(item, coin, level, cluster, known_us):
    return {'item_id': item, 'coin': coin, 'stream': 'POLITICAL', 'kind': 11, 'level': level, 'cluster_id': cluster, 'n_sources': 1,
            'source': 's', 'family': 'GDELT', 'known_at_utc': known_us, 'title': 't'}


def test_day_events_empty_table_is_none_with_no_p3():
    counts: dict = {}
    st, pc, pt = nd.day_events(class_table([]), np.zeros(0, dtype=bool), ['BTC'], {'BTC'}, 'MARKET', {}, counts)
    assert st is None
    assert len(pc) == 0 and len(pt) == 0
    assert counts == {}


def test_day_events_only_p0_is_none_and_counted():
    counts: dict = {}
    rows = class_table([class_row('i1', 'BTC', 'P0', 'c1', T * US), class_row('i2', 'BTC', '', 'c2', T * US)])
    st, pc, pt = nd.day_events(rows, np.ones(2, dtype=bool), ['BTC'], {'BTC'}, 'MARKET', {}, counts)
    assert st is None
    assert len(pc) == 0 and len(pt) == 0
    assert counts['stories_read'] == 2
    assert counts['stories_left_out_P0_only'] == 2
    assert counts['stories_kept'] == 0


class SlopePrices:
    """a price that falls 1e-7 log per second: every 4-hour move is -14.4 bps"""

    def at(self, _coin, times):
        t = np.asarray(times, dtype=np.int64)
        return -t.astype(np.float64) * 1e-7, np.full(len(t), '', dtype=object)


def test_big_falls_stops_at_ten_per_coin():
    p3 = (np.zeros(0, dtype=object), np.zeros(0, dtype=np.int64))
    out = nd.big_falls({}, ['BTC'], [20260217, 20260218], SlopePrices(), {}, p3, 'MARKET')
    assert len(out) == 10
    starts = [r['fall_start'] for r in out]
    assert all(abs(a - b) >= nd.FALL_S for i, a in enumerate(starts) for b in starts[:i])
    assert all(abs(r['fall_bps'] + 14.4) < 1e-6 for r in out)
    assert all(r['story_id'] is None and r['n_p3_6h'] == 0 for r in out)


# ---------------------------------------------------------------- L4 receipt and L5 entry

def test_receipt_tool_missing_writes_no_receipt(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(nd, 'find_receipt_tool', lambda: '')
    nd.run_receipt(str(tmp_path), 0, 1.0, 10.0, [], [])
    assert 'receipt tool not found' in capsys.readouterr().err
    assert not (tmp_path / 'receipts').exists()
    assert not (tmp_path / 'receipt_draft.parquet').exists()


def test_receipt_tool_failure_is_reported_and_draft_removed(tmp_path, monkeypatch, capsys):
    tool = tmp_path / 'bad_receipt.py'
    tool.write_text('import sys\nsys.stderr.write("planted receipt fault")\nsys.exit(5)\n', encoding='utf-8')
    monkeypatch.setattr(nd, 'find_receipt_tool', lambda: str(tool))
    nd.run_receipt(str(tmp_path), 0, 1.0, 10.0, [], [])
    err = capsys.readouterr().err
    assert 'receipt tool exit 5: planted receipt fault' in err
    assert not (tmp_path / 'receipt_draft.parquet').exists()
    assert (tmp_path / 'receipts').is_dir()


def test_find_receipt_tool_none_above(tmp_path, monkeypatch):
    (tmp_path / 'a' / 'b').mkdir(parents=True)
    monkeypatch.setattr(nd, '__file__', str(tmp_path / 'a' / 'b' / 'news_drift_v1_1.py'))
    monkeypatch.chdir(tmp_path / 'a')
    assert nd.find_receipt_tool() == ''


def test_find_receipt_tool_found_above(tmp_path, monkeypatch):
    (tmp_path / 'a' / 'b').mkdir(parents=True)
    tool = tmp_path / 'receipt' / 'src' / 'receipt.py'
    tool.parent.mkdir(parents=True)
    tool.write_text('', encoding='utf-8')
    monkeypatch.setattr(nd, '__file__', str(tmp_path / 'a' / 'b' / 'news_drift_v1_1.py'))
    monkeypatch.chdir(tmp_path / 'a')
    assert nd.find_receipt_tool() == str(tool)


def test_run_as_command_refused_ref_coin_exits_2(tmp_path, monkeypatch, capsys):
    lab = Lab(tmp_path)
    argv = lab.argv('BTC', D, tmp_path / 'out', tmp_path / 'cache')
    argv[argv.index('--ref-coin') + 1] = 'NOPE'
    monkeypatch.setenv('NEWS_DRIFT_V1_1_PLANTED_PRICES', str(lab.prices_json))
    monkeypatch.setattr(sys, 'argv', ['news_drift_v1_1.py'] + argv)
    with pytest.raises(SystemExit) as e:
        runpy.run_path(nd.__file__, run_name='__main__')
    assert e.value.code == 2
    assert '--ref-coin NOPE' in capsys.readouterr().err
    assert not (tmp_path / 'out').exists()
