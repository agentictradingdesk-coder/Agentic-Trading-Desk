"""T3 extra tests of news_drift: the lines the keeper's line count found run by no test (k check 2026-12-09T01:2xZ:
86, 90-91, 133, 141, 155, 162, 191, 206-207, 213, 221-222, 231-232, 263, 289-290, 298-301, 347-351, 368, 393, 463, 474, 586,
641, 686, 755, 764-765, 785, 802, 804, 868). Each test asks what the contract says the path must give (an exit code and its
message, a left-out count, an empty table), never only that the line ran. Helpers come from the locked T2 module.
"""
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from test_news_drift import CLASS_CODE, D, D0, DA, T, US, Lab, crow, gid, run, table

import news_drift


# ---------------------------------------------------------------- L1 arguments and refusals (exit 2 / 3)

def guard_ns():
    return SimpleNamespace(COINS=frozenset({'BTC', 'ETH'}), ALLOWED_CD=frozenset({('BTC', '2026-02-17'), ('ETH', '2026-02-17')}))


def test_load_module_not_python_is_exit3(tmp_path):
    p = tmp_path / 'guard.txt'
    p.write_text('COINS = ()\n', encoding='utf-8')
    with pytest.raises(news_drift.Stop) as e:
        news_drift.load_module('planted_not_py', str(p))
    assert e.value.code == 3
    assert str(p) in str(e.value)


def test_admit_no_coin_refused():
    with pytest.raises(news_drift.Stop) as e:
        news_drift.admit(' , ', D, guard_ns())
    assert e.value.code == 2
    assert 'no coin asked' in str(e.value)


def test_admit_range_end_on_cutoff_refused():
    with pytest.raises(news_drift.Stop) as e:
        news_drift.admit('BTC', '20260101..20260601', guard_ns())
    assert e.value.code == 2
    assert '20260601' in str(e.value)


def test_admit_range_with_no_allowed_day_refused():
    with pytest.raises(news_drift.Stop) as e:
        news_drift.admit('BTC', '20260301..20260305', guard_ns())
    assert e.value.code == 2
    assert 'no allowed day' in str(e.value)


def test_admit_range_keeps_only_allowed_days():
    coins, days, _ok = news_drift.admit('BTC,ETH', '20260215..20260219', guard_ns())
    assert coins == ['BTC', 'ETH']
    assert days == [20260217]


def test_admit_dashed_day_refused():
    with pytest.raises(news_drift.Stop) as e:
        news_drift.admit('BTC', '2026-02-17', guard_ns())
    assert e.value.code == 2
    assert 'not YYYYMMDD' in str(e.value)


def test_verdict_no_matched_minutes_cannot_tell():
    v, why = news_drift.verdict_of('up', 20, 20, 5.0, 5.0, float('nan'), 5.0, 0.0, 20)
    assert v == 'CANNOT TELL'
    assert 'matched' in why


# ---------------------------------------------------------------- L2 readers

def test_cost_file_without_cost_line_is_exit3(tmp_path):
    p = tmp_path / 'PASS_LINE.txt'
    p.write_text('Sizing: $10k per trade.\nno price words here\n', encoding='utf-8')
    with pytest.raises(news_drift.Stop) as e:
        news_drift.read_cost(str(p))
    assert e.value.code == 3
    assert 'round trip' in str(e.value)


def test_class_root_missing_is_exit3(tmp_path):
    with pytest.raises(news_drift.Stop) as e:
        news_drift.class_csv(str(tmp_path / 'no_such_root'), 20260217)
    assert e.value.code == 3
    assert 'root unreadable' in str(e.value)


def test_class_day_without_csv_is_exit3(tmp_path):
    (tmp_path / 'day=20260217' / 'class_r805d1aa7_cdc523713').mkdir(parents=True)
    with pytest.raises(news_drift.Stop) as e:
        news_drift.class_csv(str(tmp_path), 20260217)
    assert e.value.code == 3
    assert 'no class_*/class.csv' in str(e.value)


def test_class_csv_unhashable_is_exit3(tmp_path, monkeypatch):
    lab = Lab(tmp_path)
    lab.add_day(D, [crow(gid('a'), 'BTC', 'P1', 'c1', 1, T * US)])

    def refuse(_path):
        raise OSError('planted read refusal')
    monkeypatch.setattr(news_drift, 'sha16_file', refuse)
    with pytest.raises(news_drift.Stop) as e:
        news_drift.read_class_day(str(lab.class_root), str(tmp_path / 'cache'), int(D))
    assert e.value.code == 3
    assert 'planted read refusal' in str(e.value)


def test_class_csv_bad_integer_is_exit3(tmp_path):
    lab = Lab(tmp_path)
    lab.add_day(D, [crow(gid('a'), 'BTC', 'P1', 'c1', 1, T * US, kind='eleven')])
    with pytest.raises(news_drift.Stop) as e:
        news_drift.read_class_day(str(lab.class_root), str(tmp_path / 'cache'), int(D))
    assert e.value.code == 3
    assert not (tmp_path / 'cache' / 'class' / f'day={D}').exists() or not list((tmp_path / 'cache' / 'class' / f'day={D}').glob('*.parquet'))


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
    ids, tones = news_drift.tone_day(CLASS_CODE, str(home), str(tmp_path), str(tmp_path / 'packs'), int(D))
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
    monkeypatch.setattr(news_drift.concurrent.futures, 'ProcessPoolExecutor', no_pool)
    tone, paths = news_drift.read_tones(tone_args(lab, tmp_path), [int(DA), int(D)])
    assert tone == {gid('x'): 4.5, gid('y'): -3.5}
    assert len(paths) == 2 and all(Path(p).is_file() for p in paths)
    assert 'no process pool' in capsys.readouterr().err


def test_read_tones_passes_a_stop_through(tmp_path, monkeypatch):
    lab = Lab(tmp_path)

    def stop(*_a):
        raise news_drift.Stop(3, 'planted stop')
    monkeypatch.setattr(news_drift, 'tone_day', stop)
    with pytest.raises(news_drift.Stop) as e:
        news_drift.read_tones(tone_args(lab, tmp_path), [int(D)])
    assert e.value.code == 3
    assert str(e.value) == 'planted stop'


def test_read_tones_reader_failure_is_exit3(tmp_path, monkeypatch):
    lab = Lab(tmp_path)

    def boom(*_a):
        raise RuntimeError('planted reader crash')
    monkeypatch.setattr(news_drift, 'tone_day', boom)
    with pytest.raises(news_drift.Stop) as e:
        news_drift.read_tones(tone_args(lab, tmp_path), [int(D)])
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
    lp, why = news_drift.Prices(PrevGuard('full')).at('BTC', np.array([D0 + 30, D0 + 1200]))
    assert lp.tolist() == [7.0, 5.0]
    assert why.tolist() == ['', '']


def test_price_before_first_bin_day_before_refused_keeps_reason():
    lp, why = news_drift.Prices(PrevGuard('refused')).at('BTC', np.array([D0 + 30, D0 + 1200]))
    assert np.isnan(lp[0]) and lp[1] == 5.0
    assert why.tolist() == ['REFUSED: planted day before', '']


def test_price_before_first_bin_day_before_empty():
    lp, why = news_drift.Prices(PrevGuard('empty')).at('BTC', np.array([D0 + 30]))
    assert np.isnan(lp[0])
    assert why.tolist() == ['no price bin']


# ---------------------------------------------------------------- L3 compute

def class_table(rows):
    return pa.table({k: pa.array([r[k] for r in rows], t) for k, t in news_drift.CLASS_COLS.items()})


def class_row(item, coin, level, cluster, known_us):
    return {'item_id': item, 'coin': coin, 'stream': 'POLITICAL', 'kind': 11, 'level': level, 'cluster_id': cluster, 'n_sources': 1,
            'source': 's', 'family': 'GDELT', 'known_at_utc': known_us, 'title': 't'}


def test_stories_empty_table_is_none():
    counts: dict = {}
    assert news_drift.stories(class_table([]), np.zeros(0, dtype=bool), ['BTC'], {'BTC'}, 'MARKET', {}, counts) is None
    assert counts['rows_read'] == 0


def test_stories_only_p0_is_none_and_counted():
    counts: dict = {}
    rows = class_table([class_row('i1', 'BTC', 'P0', 'c1', T * US), class_row('i2', 'BTC', '', 'c2', T * US)])
    assert news_drift.stories(rows, np.ones(2, dtype=bool), ['BTC'], {'BTC'}, 'MARKET', {}, counts) is None
    assert counts['stories_read'] == 2
    assert counts['stories_left_out_P0_only'] == 2
    assert counts['stories_kept'] == 0


def counts_of(out):
    return {r['name']: r['value'] for r in table(out, 'COUNTS')}


def test_story_of_one_asked_coin_gives_no_rows_for_the_other(tmp_path, monkeypatch, capsys):
    lab = Lab(tmp_path)
    lab.add_day(D, [crow(gid('e1'), 'ETH', 'P1', 'c-eth', 1, T * US)])
    rc, out, err = run(lab, monkeypatch, capsys, coins='BTC,ETH', days=D)
    assert rc == 0, err
    ev = table(out, 'EVENTS')
    assert len(ev) == 3
    assert {r['coin'] for r in ev} == {'ETH'}
    assert sorted(r['checkpoint_min'] for r in ev) == [0, 15, 30]


def test_story_with_no_p1_p3_by_30_minutes_gives_empty_tables(tmp_path, monkeypatch, capsys):
    lab = Lab(tmp_path)
    lab.add_day(D, [crow(gid('a'), 'BTC', 'P0', 'c1', 1, T * US), crow(gid('b'), 'BTC', 'P1', 'c1', 2, (T + 3600) * US)])
    rc, out, err = run(lab, monkeypatch, capsys, coins='BTC,ETH', days=D)
    assert rc == 0, err
    assert table(out, 'EVENTS') == []
    assert table(out, 'TABLE') == []
    names = [n for n, _t in news_drift.EVENT_COLS]
    assert pq.ParquetFile(str(Path(out) / 'EVENTS.parquet')).schema_arrow.names == names
    c = counts_of(out)
    assert c['stories_kept'] == 1
    assert c['checkpoints_left_out_no_P1_P3_yet'] == 3
    assert len(table(out, 'MATCHED')) > 0


class SlopePrices:
    """a price that falls 1e-7 log per second: every 4-hour move is -14.4 bps"""

    def at(self, _coin, times):
        t = np.asarray(times, dtype=np.int64)
        return -t.astype(np.float64) * 1e-7, np.full(len(t), '', dtype=object)


def test_big_falls_stops_at_ten_per_coin():
    out = news_drift.big_falls({}, ['BTC'], [20260217, 20260218], SlopePrices(), {})
    assert len(out) == 10
    starts = [r['fall_start'] for r in out]
    assert all(abs(a - b) >= news_drift.FALL_S for i, a in enumerate(starts) for b in starts[:i])
    assert all(abs(r['fall_bps'] + 14.4) < 1e-6 for r in out)
    assert all(r['story_id'] is None for r in out)


# ---------------------------------------------------------------- L4 receipt and L5 entry

def test_receipt_tool_missing_writes_no_receipt(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(news_drift, 'find_receipt_tool', lambda: '')
    news_drift.run_receipt(str(tmp_path), 0, 1.0, [], [])
    assert 'receipt tool not found' in capsys.readouterr().err
    assert not (tmp_path / 'receipts').exists()
    assert not (tmp_path / 'receipt_draft.parquet').exists()


def test_receipt_tool_failure_is_reported_and_draft_removed(tmp_path, monkeypatch, capsys):
    tool = tmp_path / 'bad_receipt.py'
    tool.write_text('import sys\nsys.stderr.write("planted receipt fault")\nsys.exit(5)\n', encoding='utf-8')
    monkeypatch.setattr(news_drift, 'find_receipt_tool', lambda: str(tool))
    news_drift.run_receipt(str(tmp_path), 0, 1.0, [], [])
    err = capsys.readouterr().err
    assert 'receipt tool exit 5: planted receipt fault' in err
    assert not (tmp_path / 'receipt_draft.parquet').exists()
    assert (tmp_path / 'receipts').is_dir()


def test_find_receipt_tool_none_above(tmp_path, monkeypatch):
    (tmp_path / 'a' / 'b').mkdir(parents=True)
    monkeypatch.setattr(news_drift, '__file__', str(tmp_path / 'a' / 'b' / 'news_drift.py'))
    monkeypatch.chdir(tmp_path / 'a')
    assert news_drift.find_receipt_tool() == ''


def test_find_receipt_tool_found_above(tmp_path, monkeypatch):
    (tmp_path / 'a' / 'b').mkdir(parents=True)
    tool = tmp_path / 'receipt' / 'src' / 'receipt.py'
    tool.parent.mkdir(parents=True)
    tool.write_text('', encoding='utf-8')
    monkeypatch.setattr(news_drift, '__file__', str(tmp_path / 'a' / 'b' / 'news_drift.py'))
    monkeypatch.chdir(tmp_path / 'a')
    assert news_drift.find_receipt_tool() == str(tool)


def test_run_as_command_refused_ref_coin_exits_2(tmp_path, monkeypatch, capsys):
    lab = Lab(tmp_path)
    argv = lab.argv('BTC', D, tmp_path / 'out', tmp_path / 'cache')
    argv[argv.index('--ref-coin') + 1] = 'NOPE'
    monkeypatch.setenv('NEWS_DRIFT_PLANTED_PRICES', str(lab.prices_json))
    monkeypatch.setattr(sys, 'argv', ['news_drift.py'] + argv)
    with pytest.raises(SystemExit) as e:
        runpy.run_path(news_drift.__file__, run_name='__main__')
    assert e.value.code == 2
    assert '--ref-coin NOPE' in capsys.readouterr().err
    assert not (tmp_path / 'out').exists()
