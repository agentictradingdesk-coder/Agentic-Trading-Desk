"""lk_l0_time.py (Live/live_kit V1.0, LIVE4 lane KIT, 6 Nov 2026; ARCHITECTURE.md 6.1, layer L0): the clock words every live tool uses,
ONE definition each. Nothing here reads the disk, the env or the wall clock; it imports nothing of the kit.
Moved from (the same answers, proven by tests/test_lk_equal_v1.py E1):
  day_of(u_us)      live_inputs ll_dayroll_v2.day_of (fdaoi: inline time.strftime of gmtime); here by integer floor, never a float
  day_of_ns(ns)     live_layer livelayer_v1_shadow_v18.day_str
  d0_of(D)          live_inputs ll_dayroll_v2.d0_of = live_layer ll_l0_base.day_start_us
  shift(D, k)       live_inputs ll_dayroll_v2.shift
  minute_of_day(u)  live_inputs ll_ownday_v1.parse_day's k (u // 1e6 % 86400 // 60): 0..1439, minute 0 at 00:00:00, never -1
  utc(ns)           live_layer livelayer_v1_shadow_v18.utc ('' for 0 or None), verbatim
  sha16_file(p)     live_layer ll_l0_base.sha16_file; sha16_bytes(b) the same rule on bytes
Units: US = 1e6 per second (microseconds), NS = 1e9 per second (nanoseconds). A day D is 'YYYYMMDD' in UTC."""
import calendar, datetime, hashlib, time

US = 1_000_000
NS = 1_000_000_000
MIN_US = 60 * US
DAY_S = 86_400
DAY_US = DAY_S * US
DAY_NS = DAY_S * NS


def day_of(u_us):
    """'YYYYMMDD' (UTC) of a moment in microseconds"""
    return time.strftime('%Y%m%d', time.gmtime(int(u_us) // US))


def day_of_ns(ns):
    """'YYYYMMDD' (UTC) of a moment in nanoseconds"""
    return time.strftime('%Y%m%d', time.gmtime(int(ns) // NS))


def d0_of(D):
    """00:00:00Z of day D, in microseconds"""
    return calendar.timegm(time.strptime(str(D), '%Y%m%d')) * US


def shift(D, k):
    """day D plus k days (k may be negative)"""
    return day_of(d0_of(D) + int(k) * DAY_US)


def minute_of_day(u_us):
    """the minute index 0..1439 of a moment within its UTC day"""
    return int(u_us) // US % DAY_S // 60


def utc(ns):
    """'YYYY-MM-DDTHH:MM:SSZ' of a moment in nanoseconds; '' for 0 or None (the live layer's text, verbatim: a float division, so a
    stamp within 0.5 us of the next second shows that second; used for log and downtime text only, never for a day or a key)"""
    return datetime.datetime.fromtimestamp(ns / NS, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') if ns else ''


def sha16_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]
