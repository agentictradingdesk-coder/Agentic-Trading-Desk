"""The guard's day edge on the real stores (guard_v9g.open_numbers: a day is (d0, d0 + 86400], a minute ending at 00:00 is of the day before).

This tool reads whole hours, not guard minutes, so the edge is the hour: 23 of 11 Dec ends at 00:00 and is of the 11th, 00 starts there
and is of the 12th (answers.toml real_days). The tars of hours 22 to 01 are not in PROOF but later ones are, so both hours come out as
NO_LIVE_PARTS rows (ruling 2 point 3): what is tested is the day each row is filed under, with the real MANIFESTs."""
import calendar
import time

import feed_avail_from_archive as tool
from test_real_hours import SMALL, real_run

assert tool
DAY_S = 86400


def guard_day(end_s):
    """the guard's day of something that ends at end_s: the day whose (d0, d0 + 86400] holds it"""
    return time.strftime('%Y%m%d', time.gmtime((end_s - 1) // DAY_S * DAY_S))


def test_real_guard_day_edge_hour_ending_at_midnight_is_of_the_day_before(tmp_path):
    midnight = calendar.timegm((2026, 12, 12, 0, 0, 0))
    for n, (hour, end_s) in enumerate((('2026121123', midnight), ('2026121200', midnight + 3600))):
        day = guard_day(end_s)
        assert day == hour[:8]
        w, said = real_run(tmp_path / str(n), hour)
        rows = [r for r in w.rows() if r['hour'] == hour and r['kind'] == 'main']
        assert [r['stream'] for r in rows] == SMALL, said
        assert [r for r in w.rows(day) if r['hour'] == hour and r['kind'] == 'main'] == rows
        assert all(r['signed_file'] == 'day=%s/%s/hour=%s.parquet' % (day, r['stream'], hour[8:]) for r in rows)
