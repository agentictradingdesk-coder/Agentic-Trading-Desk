#!/usr/bin/env python3
"""u2_livehist.py (UI2 V2.39, UI seat, 3 Nov 2026): THE KEEPER of today's history of the new live metrics (u2_readers/live_hist.py), its own small process, never
inside the UI2 server. python3 -B u2_livehist.py --serve <dir>: every LOOP_S it reads the new bytes of LIVE4's three stores into <U2_LIVE_HIST>; it ends by
itself when nobody asked for IDLE_S (the server touches <dir>/hist.asked on each ask and starts this process when it is not running); <dir>/hist.json says
where it is. PAPER F258."""
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import u2_readers.live_hist as H   # noqa: E402

LOOP_S = 10.0
IDLE_S = 1800.0


def trim_once(d, hist, today):
    """V2.47 (UI seat, 27 Nov 2026): once a day, only in the live server's keeper (u2_readers/live_trim.live_keeper_only): delete _old days
    and trim Live cache days keep_days or more before today (the cache only where lab_days_live holds the sealed day); each line in
    <d>/hist_moves.log. A failed trim is logged and never stops the keeper."""
    import u2_readers.live_trim as T
    now = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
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
    with open(os.path.join(d, 'hist_moves.log'), 'a') as f:
        f.write(''.join(x + '\n' for x in lines))


def main(d):
    hist = os.environ.get('U2_LIVE_HIST', '')
    os.makedirs(d, exist_ok=True)
    if hist:                                         # one keeper per history folder: a test server's keeper never writes beside the live one
        import fcntl
        os.makedirs(hist, exist_ok=True)
        lock = open(os.path.join(hist, '.keeper.lock'), 'a')
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return 0
    last_move_day = None
    while True:
        t0 = time.time(); got = {}
        for store, key in H.STORES:
            root = os.environ.get(key, '')
            if root and hist:
                got[store] = H.keep_once(root, hist, store, max_bytes=64_000_000)
        today = time.strftime('%Y%m%d', time.gmtime())
        if hist and today != last_move_day:                # once a day: older days move to _old/
            moved = H.move_old(hist, today)
            last_move_day = today
            with open(os.path.join(d, 'hist_moves.log'), 'a') as f:
                f.write('%s moved %s\n' % (time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), ', '.join('day=%s %.2f GB' % (x, n / 1e9) for x, n in moved) or 'nothing'))
            trim_once(d, hist, today)                      # V2.47: _old and the Live cache kept to the last U2_TRIM_KEEP_DAYS days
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
    print('USE: python3 -B u2_livehist.py --serve <dir>'); sys.exit(2)
