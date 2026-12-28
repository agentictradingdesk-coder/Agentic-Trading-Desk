"""T3 extra tests for day_recount (tester5, 8 Dec 2026): the planted faults that survived the first T3 run.

Each test names the surviving fault it is written for. Called in-process; no lab and no real store is needed.
"""
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import day_recount as dr


def test_extra_first_of_march_round_trips():
    """x_civil_from_days__mutmut_41: 1 March is day-of-year 0 in the March-based count"""
    for y in (2024, 2025, 2026):
        z = dr.days_from_civil(y, 3, 1)
        assert dr.civil_from_days(z) == (y, 3, 1)
        assert dr.day_text(z) == '%04d0301' % y
    assert dr.day_number('20260301') == dr.days_from_civil(2026, 3, 1)
    assert dr.hour_files('20260228', 23) == [('20260228', 23), ('20260301', 0)]


def test_extra_no_raw_rows_have_empty_reason():
    """x_coin_hour_rows__mutmut_59: a NO_RAW row's reason is '' in the rows and in the written table"""
    rows = dr.coin_hour_rows('20260115', 'BTC', 12, {}, None, 'NO_RAW: no x', 'USDT')
    assert len(rows) == len(dr.FIELDS)
    for r in rows:
        assert r['reason'] == ''
        assert r['status'] == 'NO_RAW'
        assert r['raw_source'] == 'NO_RAW: no x'
    table = pa.Table.from_pylist(rows, schema=dr.OUT_SCHEMA)
    assert table.column('reason').to_pylist() == [''] * len(dr.FIELDS)


def test_extra_sample_without_coin_hour_exact_text(tmp_path):
    """x_read_sample__mutmut_24: the refusal text of a sample with no hour column"""
    p = tmp_path / 'sample.parquet'
    pq.write_table(pa.table({'coin': ['BTC']}), p)
    with pytest.raises(dr.BadInput) as err:
        dr.read_sample(p)
    assert str(err.value) == "--sample %s: needs columns coin and hour, has ['coin']" % p


def test_extra_union_roots_stay_text(tmp_path):
    """x_read_union_roots__mutmut_19: roots that look like numbers are still read as text"""
    day = '20260115'
    name = 'trades_BTCUSDT_2026-01-15.csv.gz'
    (tmp_path / ('UNION_%s_%s.tsv' % (day, day))).write_text('name\troot\n%s\t7\n' % name)
    roots = dr.read_union_roots(tmp_path, day)
    assert roots == {name: '7'}
    assert isinstance(roots[name], str)


def test_extra_union_missing_exact_text(tmp_path):
    """x_union_verdict__mutmut_10: the NO_RAW text names the union file exactly"""
    day = '20260115'
    want = 'NO_RAW: no %s' % (Path(tmp_path) / ('UNION_%s_%s.tsv' % (day, day)))
    assert dr.union_verdict(None, tmp_path, 'BTCUSDT', day) == want
