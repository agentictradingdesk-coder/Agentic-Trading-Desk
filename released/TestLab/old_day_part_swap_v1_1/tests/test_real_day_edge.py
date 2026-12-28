"""T2 real test of old_day_part_swap_v1_1 on the guard's day edge (tester, 15 Dec 2026). The helpers are those of
tests/test_real_row_swap.py: real roots and live stores, a refused --dry run, read only."""
import datetime

from test_real_row_swap import day_state, newest_built_day, run_real


def test_real_day_edge_minute_ending_0000_stays_with_day_before(tmp_path):
    """the guard's day edge (d0, d0+86400]: the minute ending at 00:00 of 20261202 belongs to 20261201, so the row
    20261130..20261201 ends at 20261201, never 20261202; the two days, across the month's end, are consecutive (no gap);
    the row is REFUSED only because it ends before the newest built day, one REFUSED row per folder day, lab unchanged"""
    utc = datetime.timezone.utc
    d0 = int(datetime.datetime(2026, 12, 1, tzinfo=utc).timestamp())
    edge = d0 + 86400
    assert datetime.datetime.fromtimestamp(edge - 60, utc).strftime('%Y%m%d') == '20261201'
    assert datetime.datetime.fromtimestamp((edge - 1) // 86400 * 86400, utc).strftime('%Y%m%d') == '20261201'
    assert datetime.datetime.fromtimestamp(edge, utc).strftime('%Y%m%d %H:%M') == '20261202 00:00'
    newest = newest_built_day()
    before = [day_state(d) for d in ('20261201', '20261202')]
    rc, rows = run_real(tmp_path, ['20261130', '20261201'])
    assert rc == 2
    refused = [r for r in rows if r['verdict'] == 'REFUSED']
    assert sorted(r['day'] for r in refused) == ['20261130', '20261201']
    for r in refused:
        assert 'the row ends at 20261201, the newest built day is %s' % newest in r['reason']
        assert 'gap' not in r['reason'].lower()
    assert not [r for r in rows if r['day'] == '20261202' and r['place'] == 'lab_part']
    assert [day_state(d) for d in ('20261201', '20261202')] == before
