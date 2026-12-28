"""feed_fill_per_coin T3 last survivors (tester2, 10 Dec 2026): one row per (symbol, t) in the filled day (repeated
sealed row dropped once), the same rows when the hour files are read one row per batch, the day P hour 23 link path,
the CAUGHT file name, a quoted settings value ending in X, a headerless zip and the peak RSS unit on macOS."""
import os
import sys
import zipfile

import pyarrow.parquet as pq

import feed_fill_per_coin as tool
from test_feed_fill_per_coin import NOW, P, D, fdir, hour_path


def fill(w, capsys):
    try:
        rc = tool.main(['fill', w['day'], '--out-root', str(w['out']), '--feed', str(w['feed']), '--refill-tool',
                        str(w['tool']), '--settings', str(w['settings']), '--now', NOW])
    except SystemExit as e:
        rc = e.code
    capsys.readouterr()
    return rc


def day_keys(w):
    keys = []
    for hh in range(24):
        tab = pq.ParquetFile(str(hour_path(w, hh))).read(columns=['symbol', 't'])
        keys += list(zip(tab['symbol'].to_pylist(), tab['t'].to_pylist()))
    return keys


def test_extra_repeated_sealed_row_kept_once(tmp_path, capsys):
    w = P.main_world(tmp_path / 'w', complete=True)
    assert fill(w, capsys) == 0
    keys = day_keys(w)
    assert len(keys) == len(set(keys))
    assert keys.count(('ETHUSDT', 3002)) == 1


def test_extra_one_row_batches_same_rows(tmp_path, capsys, monkeypatch):
    a = P.main_world(tmp_path / 'a', complete=True)
    assert fill(a, capsys) == 0
    monkeypatch.setattr(tool, 'BATCH_ROWS', 1)
    b = P.main_world(tmp_path / 'b', complete=True)
    assert fill(b, capsys) == 0
    for hh in range(24):
        ta = pq.ParquetFile(str(hour_path(a, hh))).read()
        tb = pq.ParquetFile(str(hour_path(b, hh))).read()
        assert ta.to_pylist() == tb.to_pylist()


def test_extra_prev_day_hour23_link_path(tmp_path, capsys):
    w = P.main_world(tmp_path / 'w', complete=True)
    assert fill(w, capsys) == 0
    p_day = P.day_shift(D, -1)
    got = fdir(w) / 'feed' / 'sealed' / ('day=' + p_day) / 'trade' / 'hour=23.parquet'
    want = w['feed'] / 'sealed' / ('day=' + p_day) / 'trade' / 'hour=23.parquet'
    assert os.path.islink(got) and os.path.realpath(got) == os.path.realpath(want)
    assert not os.path.lexists(fdir(w) / 'feed' / 'sealed' / ('day=' + p_day) / 'hour=23.parquet')


def test_extra_caught_name_exact():
    assert tool.caught_name('20261209') == 'CAUGHT_20261209.tsv'


def test_extra_settings_value_ending_in_x(tmp_path):
    s = tmp_path / 's.env'
    s.write_text("REFILL_OUT='/x/OUTX'\nCACHE_TRADES='XCACHEX'\n")
    assert tool.read_settings(s) == {'REFILL_OUT': '/x/OUTX', 'CACHE_TRADES': 'XCACHEX'}


def test_extra_headerless_zip_read(tmp_path):
    z = tmp_path / 'ETHUSDT-trades-2026-11-16.zip'
    with zipfile.ZipFile(z, 'w') as f:
        f.writestr('ETHUSDT-trades-2026-11-16.csv', '101,3000.5,0.1,300.05,1763251200001,true\n'
                                                    '102,3000.6,0.2,600.12,1763251200002,false\n')
    tab = tool.read_zip_ids(str(z))
    assert tab.column_names == ['id', 'time']
    assert tab['id'].to_pylist() == [101, 102] and tab['time'].to_pylist() == [1763251200001, 1763251200002]


def test_extra_rss_gb_is_gb_on_this_platform():
    got = float(tool.rss_gb())
    assert 0.0 <= got < 16.0, (sys.platform, got)
