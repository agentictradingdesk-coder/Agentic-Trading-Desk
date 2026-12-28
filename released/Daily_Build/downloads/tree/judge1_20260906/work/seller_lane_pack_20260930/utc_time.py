"""utc_time.py -- the SELLER lane's home of the time law (JUDGE, 30 Sep 2026; stdlib only, the pack runs on a bare Mac).

Importing it sets the process time zone to UTC (os.environ TZ + time.tzset), as testbed/*/code/utc_time.py does, so no
call in the process can read local time. Every stamp below is UTC and ends in Z. The scripts of this pack import it
first (ops/time_law_scan.py rules T2 and T3: the zone is set here and nowhere else).
"""
import datetime as dt
import os
import time

os.environ['TZ'] = 'UTC'
time.tzset()


def now_z():
    """the UTC time now, to the second: 2026-09-30T11:25:37Z"""
    return dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def file_stamp():
    """a UTC stamp for file names that two runs in the same second cannot share: 20260930T112537.123456Z"""
    return dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S.%fZ')
