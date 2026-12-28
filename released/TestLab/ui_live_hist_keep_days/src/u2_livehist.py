#!/usr/bin/env python3
"""u2_livehist.py (UI2 V2.39, UI seat, 3 Nov 2026): THE KEEPER of today's history of the new live metrics (u2_readers/live_hist.py), its own small process, never
inside the UI2 server. python3 -B u2_livehist.py --serve <dir>: every LOOP_S it reads the new bytes of LIVE4's three stores into <U2_LIVE_HIST>; it ends by
itself when nobody asked for IDLE_S (the server touches <dir>/hist.asked on each ask and starts this process when it is not running); <dir>/hist.json says
where it is. PAPER F258.
Next edition (test lab, ui_live_hist_keep_days): once a UTC day the live server's keeper DELETES the history days older than U2_HIST_KEEP_DAYS
(trim_hist) where the released one moved them to _old; every other keeper still moves them. Days already in _old stay under trim_once."""
import fcntl
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
# the released readers: beside this file in the installed edition, through PYTHONPATH in the test lab, so pyright alone cannot find them there
import u2_readers.live_hist as H  # noqa: E402  # pyright: ignore[reportMissingImports]
import u2_readers.live_trim as T  # noqa: E402  # pyright: ignore[reportMissingImports]

LOOP_S = 10.0
IDLE_S = 1800.0


def utc_now():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def add_log(d, lines):
    with open(os.path.join(d, 'hist_moves.log'), 'a') as f:
        f.write(''.join(x + '\n' for x in lines))


def keep_days():
    """U2_HIST_KEEP_DAYS: UTC days of history kept, counting today; missing, wrong or below 2: 2"""
    v = os.environ.get('U2_HIST_KEEP_DAYS', '').strip()
    return max(T.MIN_KEEP, int(v)) if v.isascii() and v.isdigit() else T.MIN_KEEP


def days_made_again():
    """the days H.keep_once reads on every pass, chosen as it chooses them: the two newest day names of each export store. One of these
    deleted now would come back on the next pass and be read again whole"""
    out = set()
    for _, key in H.STORES:
        try:
            names = os.listdir(os.environ.get(key, ''))
        except OSError:                                      # no such store: keep_once reads nothing from it either
            continue
        out.update(n[4:] for n in sorted(n for n in names if n.startswith('day=') and len(n) == 12)[-2:])
    return out


def older_days(hist, today, keep):
    """the real folders day=<a true date> directly under hist, keep days or more before today, oldest first"""
    out = []
    for n in sorted(os.listdir(hist)):
        p = os.path.join(hist, n)
        if not n.isascii() or not T._is_day(n, 'day=') or os.path.islink(p) or not os.path.isdir(p):
            continue
        try:
            age = T._age(today, n[4:])
        except ValueError:                                   # eight digits that are no date
            continue
        if age >= keep:
            out.append(n[4:])
    return out


def trim_hist(hist, today, keep, wait, only=None):
    """delete each older day of hist (only: just these days). Never today or yesterday, never anything in _old.
    -> [(day, bytes, 'DELETED' | 'WAIT_EXPORT' | 'SKIP_UNKNOWN' | 'FAILED <error name>')], oldest first"""
    out = []
    for day in older_days(hist, today, max(T.MIN_KEEP, keep)):
        if only is not None and day not in only:
            continue
        p, size = os.path.join(hist, 'day=' + day), 0
        if day in wait:
            word = 'WAIT_EXPORT'
        else:
            try:
                if T._hist_day_ok(p):
                    size = T._size(p)
                    shutil.rmtree(p)
                    word = 'DELETED'
                else:
                    word = 'SKIP_UNKNOWN'
            except OSError as ex:                            # logged, the other days and the keeper go on
                word = 'FAILED ' + type(ex).__name__
        out.append((day, size, word))
    return out


def trim_line(hist, got):
    """the log line of one trim: the days deleted with their size, then what was left and why"""
    deleted, left = [], []
    for day, size, word in got:
        if word != 'DELETED':
            left.append('day=%s %s' % (day, word))
            continue
        deleted.append('day=%s %.2f GB' % (day, size / 1e9))
        if os.path.isdir(os.path.join(hist, '_old', 'day=' + day)):
            left.append('_old/day=' + day)
    return '%s deleted %s%s' % (utc_now(), ', '.join(deleted) or 'nothing', '; left ' + ', '.join(left) if left else '')


def day_step(d, hist, today):
    """once a day: the live keeper deletes the older days, any other keeper moves them to _old as released. -> the days that wait"""
    if T.live_keeper_only()[0] is None:
        moved = H.move_old(hist, today)
        add_log(d, ['%s moved %s' % (utc_now(), ', '.join('day=%s %.2f GB' % (x, n / 1e9) for x, n in moved) or 'nothing')])
        return set()
    got = trim_hist(hist, today, keep_days(), days_made_again())
    add_log(d, [trim_line(hist, got)])
    return {day for day, _, word in got if word == 'WAIT_EXPORT'}


def waiting_step(d, hist, today, waiting):
    """each later pass: the days whose wait has ended are deleted and logged. -> the days that still wait"""
    ready = waiting - days_made_again()
    if not ready or T.live_keeper_only()[0] is None:
        return waiting
    add_log(d, [trim_line(hist, trim_hist(hist, today, keep_days(), set(), ready))])
    return waiting - ready


def trim_once(d, hist, today):
    """V2.47 (UI seat, 27 Nov 2026): once a day, only in the live server's keeper (u2_readers/live_trim.live_keeper_only): delete _old days
    and trim Live cache days keep_days or more before today (the cache only where lab_days_live holds the sealed day); each line in
    <d>/hist_moves.log. A failed trim is logged and never stops the keeper."""
    now = utc_now()
    kd, why = T.live_keeper_only()
    lines = []
    if kd is None:
        lines.append('%s trim off: %s' % (now, why))
    else:
        try:
            got = T.trim_hist_old(hist, today, kd)
            lines.append('%s trim _old keep %d days: %s' % (now, kd, ', '.join('day=%s %s %.2f GB' % (x, s, n / 1e9) for x, n, s in got) or 'nothing'))
            got = T.trim_cache(os.environ.get('U2_LIVE_CACHE', ''), os.environ.get('U2_LAB_DAYS_LIVE', ''), today, kd)
            lines.append('%s trim cache keep %d days: %s' % (now, kd, ', '.join('%s %s %.2f GB deleted, kept %s' % (x, s, n / 1e9, '+'.join(m) or '-') for x, n, m, s in got) or 'nothing'))
        except Exception as ex:                              # noqa: BLE001 - logged, the keeper goes on
            lines.append('%s trim FAILED %s: %s' % (now, type(ex).__name__, ex))
    add_log(d, lines)


def main(d):
    hist = os.environ.get('U2_LIVE_HIST', '')
    if hist and os.path.basename(os.path.realpath(hist)) == '_old':   # before anything is made: the days in _old are not this setting's
        print('REFUSED U2_LIVE_HIST is an _old folder: %s' % hist, file=sys.stderr)
        return 2
    os.makedirs(d, exist_ok=True)
    if not hist:
        return serve(d, hist)
    os.makedirs(hist, exist_ok=True)
    with open(os.path.join(hist, '.keeper.lock'), 'a') as lock:   # one keeper per history folder: a test server's never writes beside the live one
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return 0
        return serve(d, hist)


def serve(d, hist):
    """the keeper's loop, until nobody asked for IDLE_S"""
    last_day, waiting = None, set()
    while True:
        t0 = time.time()
        got = {}
        for store, key in H.STORES:
            root = os.environ.get(key, '')
            if root and hist:
                got[store] = H.keep_once(root, hist, store, max_bytes=64_000_000)
        today = time.strftime('%Y%m%d', time.gmtime())
        if hist and today != last_day:                     # once a day, and at each start
            waiting = day_step(d, hist, today)
            last_day = today
            trim_once(d, hist, today)                      # V2.47: _old and the Live cache kept to the last U2_TRIM_KEEP_DAYS days
        elif waiting:
            waiting = waiting_step(d, hist, today, waiting)
        tmp = os.path.join(d, 'hist.json.tmp')
        with open(tmp, 'w') as f:
            json.dump({'made_ns': time.time_ns(), 'read': got, 'ms': int((time.time() - t0) * 1000), 'hist': hist}, f)
        os.replace(tmp, os.path.join(d, 'hist.json'))
        try:
            asked = os.path.getmtime(os.path.join(d, 'hist.asked'))
        except OSError:
            asked = 0
        if time.time() - asked > IDLE_S:
            return 0
        if not any(got.values()):
            time.sleep(LOOP_S)


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--serve':
        sys.exit(main(sys.argv[2]))
    print('USE: python3 -B u2_livehist.py --serve <dir>')
    sys.exit(2)
