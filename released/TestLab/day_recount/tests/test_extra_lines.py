"""T3 extra tests for day_recount (tester5, 8 Dec 2026): the lines no T2 test ran, called in-process with exact texts.

Each test names the source lines it runs (src/day_recount.py at T3). No lab and no real store is needed here.
"""
import io
import runpy
import sys
import tarfile
import types

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import day_recount as dr

GOOD_ARGS = ['--day', '20260115', '--sample', 'x', '--built-root', 'x', '--lab-days', 'x', '--lab3-code', 'x',
             '--feed-root', 'x', '--archive-root', 'x', '--union-root', 'x', '--out', 'x', '--quote', 'USDT']


def args_with(**over):
    """GOOD_ARGS with some values replaced (key = option name without dashes, _ for -)"""
    out = list(GOOD_ARGS)
    for key, val in over.items():
        out[out.index('--' + key.replace('_', '-')) + 1] = val
    return out


def test_extra_day_not_yyyymmdd_is_bad_input():
    """line 75"""
    with pytest.raises(dr.BadInput) as err:
        dr.day_number('2026011')
    assert str(err.value) == "--day '2026011': not YYYYMMDD"
    with pytest.raises(dr.BadInput):
        dr.day_number('2026O115')


def test_extra_day_not_a_calendar_day_is_bad_input():
    """line 79"""
    with pytest.raises(dr.BadInput) as err:
        dr.day_number('20260230')
    assert str(err.value) == "--day '20260230': not a calendar day"
    assert dr.day_number('20240229') == 19782


def test_extra_raw_bins_of_no_trades_is_empty():
    """line 117"""
    empty = pa.table({c: pa.array([], pa.int64()) for c in ('t', 'p_m', 'p_e', 'q_m', 'q_e', 'T')})
    assert dr.raw_bins(empty) == {}


def test_extra_bin_on_raw_side_only_reason():
    """line 162"""
    raw = {3_000_000: {'n': 1, 'px': 1.0, 'hi': 1.0, 'lo': 1.0, 'tl': 1, 'buy': 1.0, 'sell': 0.0}}
    got = dr.compare_field('n', {}, raw, {})
    assert got == (0, 3_000_000, None, 1.0, 'bin on the raw side only')
    got = dr.compare_field('n', raw, {}, {3_000_000: {'BLOCK'}})
    assert got == (0, 3_000_000, 1.0, None, 'bin on the build side only; non-MARKET trades in the raw bin (X: BLOCK)')


def test_extra_sample_not_parquet_is_bad_input(tmp_path):
    """lines 179-180"""
    p = tmp_path / 'sample.parquet'
    p.write_bytes(b'not a parquet file at all')
    with pytest.raises(dr.BadInput) as err:
        dr.read_sample(p)
    assert str(err.value).startswith('--sample %s: not a parquet file (' % p)
    assert str(err.value).endswith(')')


def test_extra_sample_bad_coin_is_bad_input(tmp_path):
    """line 188"""
    p = tmp_path / 'sample.parquet'
    pq.write_table(pa.table({'coin': ['BT-C'], 'hour': pa.array([3], pa.int64())}), p)
    with pytest.raises(dr.BadInput) as err:
        dr.read_sample(p)
    assert str(err.value) == "--sample %s: coin 'BT-C' is not a coin name" % p
    pq.write_table(pa.table({'coin': [''], 'hour': pa.array([3], pa.int64())}), p)
    with pytest.raises(dr.BadInput):
        dr.read_sample(p)


def test_extra_sample_with_no_rows_is_bad_input(tmp_path):
    """line 193"""
    p = tmp_path / 'sample.parquet'
    pq.write_table(pa.table({'coin': pa.array([], pa.string()), 'hour': pa.array([], pa.int64())}), p)
    with pytest.raises(dr.BadInput) as err:
        dr.read_sample(p)
    assert str(err.value) == '--sample %s: no rows' % p


def test_extra_union_names_no_trades_file():
    """line 233"""
    got = dr.union_verdict({'trades_ETHUSDT_2026-01-15.csv.gz': 'feed'}, 'u', 'BTCUSDT', '20260115')
    assert got == 'NO_RAW: UNION_20260115_20260115.tsv names no trades_BTCUSDT_2026-01-15.csv.gz'
    assert dr.union_verdict({'trades_BTCUSDT_2026-01-15.csv.gz': 'feed'}, 'u', 'BTCUSDT', '20260115') == ''


def add_member(tf, name, data):
    ti = tarfile.TarInfo(name)
    ti.size = len(data)
    tf.addfile(ti, io.BytesIO(data))


def test_extra_tar_without_the_member_gives_none(tmp_path):
    """line 249, and a member stored as ./name is found"""
    tar = tmp_path / 'a.tar'
    with tarfile.open(tar, 'w:') as tf:
        add_member(tf, 'sealed/day=20260115/trade/hour=04.parquet', b'other')
        add_member(tf, './sealed/day=20260115/trade/hour=05.parquet', b'five')
    assert dr.tar_member_bytes(tar, 'sealed/day=20260115/trade/hour=03.parquet') is None
    assert dr.tar_member_bytes(tar, 'sealed/day=20260115/trade/hour=05.parquet') == b'five'
    assert dr.tar_member_bytes(tar, 'sealed/day=20260115/trade/hour=04.parquet') == b'other'


def test_extra_lab3_code_without_bins_is_bad_input(tmp_path):
    """line 296"""
    with pytest.raises(dr.BadInput) as err:
        dr.load_lab3(tmp_path, tmp_path, '20260115')
    assert str(err.value) == '--lab3-code %s: no lab3/bins.py' % tmp_path


def test_extra_build_reader_refusal_is_refusal():
    """lines 318-319"""
    class Refused(Exception):
        pass

    class Days:
        def __init__(self, root, purpose):
            assert purpose == 'check'

    def read_bins(days, day, coins):
        raise Refused('held back')

    mod = types.SimpleNamespace(DY=types.SimpleNamespace(Days=Days, Refused=Refused), read_bins=read_bins)
    with pytest.raises(dr.Refusal) as err:
        dr.read_build_bins(mod, 'lab', '20260115', ['BTC'])
    assert str(err.value) == 'refused: held-back data'
    assert isinstance(err.value.__cause__, Refused)


def test_extra_write_recount_never_over_an_existing_file(tmp_path):
    """lines 403-404"""
    out = tmp_path / 'RECOUNT_20260115.parquet'
    out.write_bytes(b'keep me')
    with pytest.raises(dr.BadInput) as err:
        dr.write_recount(out, [], {'day': '20260115'})
    assert str(err.value) == '%s exists: never overwritten' % out
    assert out.read_bytes() == b'keep me'


def test_extra_write_recount_failure_leaves_no_file(tmp_path, monkeypatch):
    """lines 405-407"""
    out = tmp_path / 'RECOUNT_20260115.parquet'

    def broken(table, where):
        where.write(b'half')
        raise RuntimeError('disk full')

    monkeypatch.setattr(dr.pq, 'write_table', broken)
    with pytest.raises(RuntimeError, match='disk full'):
        dr.write_recount(out, [], {'day': '20260115'})
    assert not out.exists()


def test_extra_write_recount_writes_rows_and_receipt(tmp_path):
    """the good path of write_recount, for the metadata as JSON"""
    out = tmp_path / 'RECOUNT_20260115.parquet'
    dr.write_recount(out, [], {'day': '20260115', 'rows': 0})
    t = pq.ParquetFile(out).read()
    assert t.num_rows == 0
    assert t.schema.metadata[b'day'] == b'"20260115"'
    assert t.schema.metadata[b'rows'] == b'0'


@pytest.mark.parametrize('quote', ['', 'US-DT'])
def test_extra_bad_quote_exits_2(quote, capsys):
    """line 440"""
    assert dr.main(args_with(quote=quote)) == 2
    assert capsys.readouterr().err == '--quote %r: not a quote name\n' % quote


def test_extra_out_not_a_folder_exits_2(tmp_path, capsys):
    """line 445"""
    f = tmp_path / 'afile'
    f.write_text('x')
    assert dr.main(args_with(out=str(f))) == 2
    assert capsys.readouterr().err == '--out %s: not a folder\n' % f


def test_extra_existing_output_exits_2(tmp_path, capsys):
    """line 443 in-process"""
    (tmp_path / 'RECOUNT_20260115.parquet').write_bytes(b'x')
    assert dr.main(args_with(out=str(tmp_path))) == 2
    assert capsys.readouterr().err == '%s exists: never overwritten\n' % (tmp_path / 'RECOUNT_20260115.parquet')


def test_extra_run_as_main_exits_with_main_code(monkeypatch, capsys):
    """line 486"""
    monkeypatch.setattr(sys, 'argv', ['day_recount', *args_with(day='2026-01-15')])
    monkeypatch.delitem(sys.modules, 'day_recount', raising=False)
    with pytest.raises(SystemExit) as ex:
        runpy.run_module('day_recount', run_name='__main__')
    assert ex.value.code == 2
    assert capsys.readouterr().err == "--day '2026-01-15': not YYYYMMDD\n"
