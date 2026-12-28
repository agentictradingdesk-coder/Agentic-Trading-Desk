"""L3 rules: which hours, in which order, behind or not, and the word of an open hour. No file and no clock of its own."""
import calendar
import time

from faa_base import NO_PARTS, NOT_READY

HOUR_FORMAT = '%Y%m%d%H'
HOUR_S = 3600
BEHIND_S = 7200                 # ASK.md design step 6: ended more than 2 hours ago
LEAVING_S = 3600                # ASK.md design step 3: would leave the Mac within the hour
HOURS_LATER = 2                 # ruling 2 point 3: the archive job can work one pair of hours out of order


def start_s(hour):
    return calendar.timegm(time.strptime(hour, HOUR_FORMAT))


def hour_at(second):
    return time.strftime(HOUR_FORMAT, time.gmtime(second))


def hour_add(hour, n):
    return hour_at(start_s(hour) + n * HOUR_S)


def is_hour(text):
    try:
        return hour_add(text, 0) == text
    except ValueError:
        return False


def trio(hour):
    """the three hours the twin reads for one"""
    return [hour_add(hour, n) for n in (-1, 0, 1)]


def back_hours(now, count):
    """the last count hours that have ended, oldest first"""
    return [hour_at(now - n * HOUR_S) for n in range(count, 0, -1)]


def leaves_at(hour, keep_hours):
    return start_s(hour) + (1 + keep_hours) * HOUR_S


def leaves_soon(hour, keep_hours, now):
    return 0 < leaves_at(hour, keep_hours) - now <= LEAVING_S


def order(wanted, leaving, failed):
    """hours about to leave the Mac, newest first; then the oldest; hours that failed (hour: when) last, the one tried longest ago first"""
    fresh = [h for h in wanted if h not in failed]
    soon = sorted((h for h in fresh if h in leaving), reverse=True)
    return soon + sorted(h for h in fresh if h not in leaving) + sorted((h for h in wanted if h in failed), key=lambda h: (failed[h], h))


def behind(wanted, now):
    """how many hours have no arrival times, 0 while the oldest of them ended no more than BEHIND_S ago"""
    return len(wanted) if wanted and now - start_s(min(wanted)) - HOUR_S > BEHIND_S else 0


def open_word(hour, tar_hours):
    """a tar that is not there does not exist only when the tar of an hour at least HOURS_LATER later is there"""
    lost = hour not in tar_hours and any(h >= hour_add(hour, HOURS_LATER) for h in tar_hours)
    return NO_PARTS if lost else NOT_READY
