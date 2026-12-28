#!/usr/bin/env python3
"""gate_wait_v1.py (LAYERS, 23 Oct 2026; LAB1 RULING 23 Oct, after LIVE4 04:21:41Z: J20261433's Seller pull at 8 MB/s with no feed guard made
17,850 trades reach the live layer late; every download reads the feed's gate and keeps a 3-4 MB/s cap while the recorder runs).
The feed's gate: team/FEED/stops/BACKFILL_GATE.txt, its FIRST LINE 'RUN' or 'PAUSE' (feed_gatekeeper.py writes it; the second line is a
comment that names both words, so only the first word of the first line counts). No sleep loop: between reads it BLOCKS on the kernel's file
events (kqueue NOTE_WRITE) of the gate's folder, at most STEP seconds a block. Read only, except the stop file of 'watch'.
  python3 -B gate_wait_v1.py run   <gate file> <limit s>               exit 0 when the gate says RUN (prints WAITED <s>), 2 at the limit
  python3 -B gate_wait_v1.py watch <gate file> <stop file> <limit s>   when the gate says PAUSE (or cannot be read): creates <stop file>
                                                                       (O_EXCL; text PAUSE <utc>) and exits 0; 2 at the limit, nothing made
  python3 -B gate_wait_v1.py --selftest
A gate that is missing or unreadable counts as PAUSE (a download never runs on an unknown gate).
RECORDER_STATE (LAYERS 24 Oct 2026; LIVE4 06:38Z, LAB1 START PASS 06:35:38Z MUST: downloads keep their brake when BACKFILL_GATE stops holding
research): when the gate named is BACKFILL_GATE.txt and stops/RECORDER_STATE.txt exists beside it, the RECORDER_STATE verdict is read instead
(same first-word rule); without it, BACKFILL_GATE as before."""
import os, select, sys, tempfile, threading, time
STEP = 60.0


def source(p):
    """the file whose first word decides: RECORDER_STATE.txt beside a BACKFILL_GATE.txt when it exists, else the file named"""
    if os.path.basename(p) == 'BACKFILL_GATE.txt':
        r = os.path.join(os.path.dirname(os.path.abspath(p)), 'RECORDER_STATE.txt')
        if os.path.exists(r):
            return r
    return p


def state(p):
    p = source(p)
    try:
        with open(p, errors='replace') as f:
            w = f.readline().split()
    except OSError:
        return 'PAUSE'
    return 'RUN' if w and w[0] == 'RUN' else 'PAUSE'


def block(paths, step):
    """blocks on the file events of the gate file itself (a write in place) and of its folder (a write by rename), at most step s"""
    fds = []
    for p in paths:
        try:
            fds.append(os.open(p, os.O_RDONLY))
        except OSError:
            pass
    if not fds:
        time.sleep(min(step, 5.0)); return
    try:
        kq = select.kqueue()
        evs = [select.kevent(fd, filter=select.KQ_FILTER_VNODE, flags=select.KQ_EV_ADD | select.KQ_EV_CLEAR,
                             fflags=select.KQ_NOTE_WRITE | select.KQ_NOTE_EXTEND | select.KQ_NOTE_ATTRIB | select.KQ_NOTE_DELETE | select.KQ_NOTE_RENAME)
               for fd in fds]
        kq.control(evs, 0, 0); kq.control(None, 1, step); kq.close()
    finally:
        for fd in fds:
            os.close(fd)


def wait_for(gate, want, limit, step=STEP):
    t0 = time.time()
    while True:
        paths = (os.path.abspath(gate), os.path.dirname(os.path.abspath(gate)), os.path.abspath(source(gate)))   # + RECORDER_STATE when there
        if state(gate) == want:
            return round(time.time() - t0, 1)
        left = limit - (time.time() - t0)
        if left <= 0:
            return None
        block(paths, min(step, left))


def main(a):
    if a[:1] == ['--selftest']:
        return selftest()
    if len(a) == 3 and a[0] == 'run':
        w = wait_for(a[1], 'RUN', float(a[2]))
        if w is None:
            print('LIMIT: the gate %s did not say RUN within %s s' % (a[1], a[2])); return 2
        print('WAITED %s s: the gate says RUN' % w); return 0
    if len(a) == 4 and a[0] == 'watch':
        w = wait_for(a[1], 'PAUSE', float(a[3]))
        if w is None:
            print('LIMIT: no PAUSE within %s s' % a[3]); return 2
        fd = os.open(a[2], os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
        os.write(fd, ('PAUSE %s (gate_wait_v1: the feed gate said PAUSE)\n' % time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())).encode()); os.close(fd)
        print('PAUSE after %s s: stop file %s made' % (w, a[2])); return 0
    print(__doc__); return 1


def selftest():
    res = []
    with tempfile.TemporaryDirectory() as t:
        g = os.path.join(t, 'BACKFILL_GATE.txt')
        open(g, 'w').write('PAUSE\n# first line RUN or PAUSE. comment\n')
        res.append(('G1 PAUSE first line with RUN in the comment: PAUSE', state(g) == 'PAUSE'))
        open(g, 'w').write('RUN\n# first line RUN or PAUSE\n')
        res.append(('G2 RUN first line: RUN', state(g) == 'RUN'))
        res.append(('G3 a missing gate counts as PAUSE', state(os.path.join(t, 'none.txt')) == 'PAUSE'))
        open(g, 'w').write('RUNNING\n')
        res.append(('G4 a first word other than RUN (RUNNING) is PAUSE', state(g) == 'PAUSE'))
        open(g, 'w').write('PAUSE\n')
        threading.Timer(0.5, lambda: open(g, 'w').write('RUN\n')).start()
        w = wait_for(g, 'RUN', 10, step=5)
        res.append(('G5 run: wakes on the file event when PAUSE turns RUN (no sleep loop), well before the 5 s block', w is not None and w < 3))
        open(g, 'w').write('PAUSE\n')
        res.append(('G6 run: the limit is kept (PAUSE stays): None', wait_for(g, 'RUN', 1, step=1) is None))
        open(g, 'w').write('RUN\n'); s = os.path.join(t, 'STOP')
        threading.Timer(0.5, lambda: open(g, 'w').write('PAUSE\n# RUN\n')).start()
        t1 = time.time(); rc = main(['watch', g, s, '10'])
        res.append(('G7 watch: on PAUSE (a write in place) the stop file is made at once (O_EXCL), rc 0', rc == 0 and open(s).read().startswith('PAUSE ') and time.time() - t1 < 3))
        open(g, 'w').write('RUN\n')
        res.append(('G8 watch: no PAUSE within the limit: rc 2, no stop file', main(['watch', g, os.path.join(t, 'STOP2'), '1']) == 2 and not os.path.exists(os.path.join(t, 'STOP2'))))
        r = os.path.join(t, 'RECORDER_STATE.txt'); open(g, 'w').write('RUN\n'); open(r, 'w').write('PAUSE\n')
        res.append(('G9 RECORDER_STATE beside the gate decides: gate RUN, recorder PAUSE -> PAUSE', state(g) == 'PAUSE'))
        threading.Timer(0.5, lambda: open(r, 'w').write('RUN\n')).start()
        w = wait_for(g, 'RUN', 10, step=5)
        res.append(('G10 run wakes when RECORDER_STATE turns RUN (the folder event)', w is not None and w < 3))
        os.rename(r, r + '.gone'); open(g, 'w').write('PAUSE\n')
        res.append(('G11 without RECORDER_STATE the gate decides again (PAUSE)', state(g) == 'PAUSE'))
    for n, ok in res:
        print(('OK   ' if ok else 'FAIL ') + n)
    k = sum(1 for _, ok in res if ok); print('%d of %d OK' % (k, len(res)))
    return 0 if k == len(res) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
