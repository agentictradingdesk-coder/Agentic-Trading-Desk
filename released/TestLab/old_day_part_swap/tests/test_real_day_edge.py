"""T2 real test of old_day_part_swap on the guard's day edge (tester5, 8 Dec 2026). The helpers are the ones of
tests/test_real_old_day_part_swap.py: a scratch lab_days of symlinks to the real day, the real test root, read only."""
import datetime

from test_real_old_day_part_swap import listing, real_paths, refused, run, scratch_lab


def test_real_day_edge_minute_ending_0000_stays_with_day_before(tmp_path):
    """the guard's day edge (d0, d0+86400]: the minute ending at 00:00 of 20251202 belongs to 20251201, so the folder
    day=20251201 of the real test root holds it and never serves day 20251202: a call for 20251202 with that test root
    is refused and the lab day 20251202 is unchanged"""
    utc = datetime.timezone.utc
    d0 = int(datetime.datetime(2025, 12, 1, tzinfo=utc).timestamp())
    edge = d0 + 86400
    assert datetime.datetime.fromtimestamp(edge - 60, utc).strftime('%Y%m%d') == '20251201'
    assert datetime.datetime.fromtimestamp(edge, utc).strftime('%Y%m%d %H:%M') == '20251202 00:00'
    _live, _cmp, troot = real_paths()
    lab, dd, built = scratch_lab(tmp_path, '20251202')
    before = listing(dd)
    parts = ['X1.POSX', 'PCT', 'BAND.X1.POSX']
    rc, rows = run(tmp_path, '20251202', parts, troot / 'day_20251201', lab=lab, built=built)
    refused(rc, rows, parts)
    assert all(r['day'] == '20251202' for r in rows)
    assert listing(dd) == before
