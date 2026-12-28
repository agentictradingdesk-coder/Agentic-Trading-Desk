"""L8 GUARD (BED, 15 Oct 2026, code c15; EDGE1 08:47:16Z: every reader keeps BOTH its declared list AND the ALLOWED_PERIODS guard): ONE
definition for every CUSUM reader. A DAY [d0, d0 + 86,400) may be opened only if it lies inside one OPEN period of the guard file
(ALLOWED_PERIODS_V3.tsv columns period_id, start_utc, end_utc, status, ...; UTC times, [start, end)). A reader opens a (coin, month) or a
(coin, day) only if it is in the reader's DECLARED list AND every day it would open passes the guard; else it is REFUSED with its reason and
nothing of it is opened. The guard alone is not enough: ARCHIVE_2022_JUL2025 is OPEN, so 2025 days pass it, while CONFIRM (2025 to Jun 2026)
stays unread until the owner's word; the declared list closes that door."""
import datetime as dt

def _ts(s):
    return int(dt.datetime.strptime(s, '%Y-%m-%dT%H:%M').replace(tzinfo=dt.timezone.utc).timestamp())

def open_periods(guard_path):
    """-> [(start, end)] of the OPEN periods, UTC seconds."""
    out = []
    for line in open(guard_path):
        if not line.strip() or line.startswith('#') or line.startswith('period_id'):
            continue
        a = line.rstrip('\n').split('\t')
        if a[3] == 'OPEN':
            out.append((_ts(a[1]), _ts(a[2])))
    return out

def day_open(periods, d0):
    """the day [d0, d0 + 86,400) lies inside one OPEN period."""
    return any(a <= d0 and d0 + 86400 <= b for a, b in periods)

def month_start(month):
    y, m = map(int, month.split('-'))
    return int(dt.datetime(y, m, 1, tzinfo=dt.timezone.utc).timestamp())

def check_month(coin, month, declared, periods, ndays):
    """a reader that opens days 1 to ndays of a month: '' (may read) or the refusal reason."""
    if (coin, month) not in declared:
        return 'REFUSED (not declared)'
    a = month_start(month)
    if not all(day_open(periods, a + k * 86400) for k in range(ndays)):
        return 'REFUSED (guard)'
    return ''

def check_day(coin, d0, declared, periods):
    """a reader that opens one day d0 (UTC seconds of its start): '' or the refusal reason; declared: a set of (coin, d0)."""
    if (coin, d0) not in declared:
        return 'REFUSED (not declared)'
    if not day_open(periods, d0):
        return 'REFUSED (guard)'
    return ''
