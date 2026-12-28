"""T3 extra tests: the lines no T2 test ran (reading shapes per field, a list of tables, a census never overwritten,
the module run as a program)."""
import os
import runpy
import sys

import pytest

import part_census


def test_x_shapes_per_field_take_the_largest():
    """a reading with shapes per field counts the largest shape product"""
    assert part_census.reading_rows({'shapes': {'a': [2, 3], 'b': [10], 'c': [1, 1]}}) == 10


def test_x_no_shape_counts_zero():
    """a reading with no shape and no shapes counts 0 rows"""
    assert part_census.reading_rows({}) == 0
    assert part_census.reading_rows({'shapes': None}) == 0


def test_x_tables_as_a_list():
    """a TABLE index whose tables are a list: names from 'name', else the position; rows summed"""
    ix = {'tables': [{'name': 'zeta', 'rows': 3}, {'rows': 4}]}
    assert [n for n, _ in part_census.table_entries(ix)] == ['zeta', '1']
    assert part_census.rows_of_index(ix, 'TABLE') == 7
    assert part_census.data_files(ix, 'TABLE') == ['zeta.t.lz4', '1.t.lz4']


def test_x_census_never_overwritten(tmp_path):
    """write_census leaves an existing file byte for byte as it was"""
    path = str(tmp_path / 'store' / 'CENSUS_20260101.parquet')
    marker = [('p1', 'aaaa')]
    first = {'p1': {'index_sha16': 'aaaa', 'kind': 'BIN', 'rows': 5, 'bytes': 50}}
    part_census.write_census(path, '20260101', marker, first)
    with open(path, 'rb') as f:
        before = f.read()
    second = {'p1': {'index_sha16': 'aaaa', 'kind': 'BIN', 'rows': 999, 'bytes': 999}}
    part_census.write_census(path, '20260101', marker, second)
    with open(path, 'rb') as f:
        assert f.read() == before
    assert part_census.read_stored_census(path)['p1']['rows'] == 5


def test_x_run_as_program_exits_with_main(tmp_path, monkeypatch, capsys):
    """python part_census.py exits with main's code: a window of 0 is refused with exit 2 and nothing written"""
    out = tmp_path / 'out'
    argv = ['part_census.py', '--day', '20260101', '--window', '0', '--markers', str(tmp_path),
            '--lab-days', str(tmp_path), '--lab-code', str(tmp_path), '--store', str(tmp_path / 'store'),
            '--out', str(out)]
    monkeypatch.setattr(sys, 'argv', argv)
    with pytest.raises(SystemExit) as ex:
        runpy.run_path(part_census.__file__, run_name='__main__')
    assert ex.value.code == 2
    assert 'window' in capsys.readouterr().err
    assert not os.path.exists(out)
