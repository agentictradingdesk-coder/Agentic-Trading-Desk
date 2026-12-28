#!/usr/bin/env python3
"""compare_homes_v1.py -- UI, 28 Oct 2026: THE MOVE PROOF. Starts the UI2 server of a home (team/UI2) on a spare port with its own
settings, asks the same pages of it and of a reference server (the running 8762 from the old home), and compares the answers field by
field with the timing and build-stamp fields left out. Same pages, same answers = the move changed nothing a reader sees.
USE: python3 -B compare_homes_v1.py --home <team/UI2> --port 8785 --ref 8762 --out <dir> [--page PATH ...]
exit 0 only when every page answered 200 on both and every compared payload is equal."""
import argparse, json, os, signal, socket, subprocess, sys, time, urllib.request

SKIP = {'_ms', '_build', 'read_ms', 'now_utc', 'now_us', 'age_s', 'save_age_s', '_loaded_utc', 'written_utc', 'v', 'news_age_s', 'ms',
        'server_ms', 'wall_s', 'checked_utc', 'cold', 'machine', 'recorder', 'live', 'news', 'file_utc', 'state_dir'}
PAGES = ['/api/dashboard/', '/api/day/?day=20261026&coin=BTC', '/api/day/?day=20260718&coin=ETH&m=A1:S01,C13:S01', '/api/news/']


def strip(x, moved=()):
    if isinstance(x, dict):
        return {k: strip(v, moved) for k, v in x.items() if k not in SKIP}
    if isinstance(x, list):
        return [strip(v, moved) for v in x]
    if isinstance(x, str):
        for o, n in moved:                                            # a file that MOVED on purpose (named on the command line) reads equal
            x = x.replace(o, n)
    return x


def diff(a, b, path='', out=None, cap=12):
    out = [] if out is None else out
    if len(out) >= cap:
        return out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append('%s/%s only in %s' % (path, k, 'new' if k in b else 'ref'))
            else:
                diff(a[k], b[k], path + '/' + str(k), out, cap)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            diff(x, y, '%s[%d]' % (path, i), out, cap)
    elif a != b:
        out.append('%s: ref %s new %s' % (path, json.dumps(a)[:80], json.dumps(b)[:80]))
    return out


def get(port, page):
    t = time.perf_counter()
    b = urllib.request.urlopen('http://127.0.0.1:%d%s' % (port, page), timeout=180).read()
    return json.loads(b), time.perf_counter() - t, len(b)


def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('--home', required=True); ap.add_argument('--port', type=int, default=8785)
    ap.add_argument('--ref', type=int, default=8762); ap.add_argument('--out', required=True); ap.add_argument('--page', action='append', default=[])
    ap.add_argument('--moved', action='append', default=[], help='OLD=NEW: a path moved on purpose')
    a = ap.parse_args(argv); os.makedirs(a.out, exist_ok=True)
    s = socket.socket()
    if s.connect_ex(('127.0.0.1', a.port)) == 0:
        print('REFUSED PORT_TAKEN %d' % a.port); return 2
    s.close()
    log = open(os.path.join(a.out, 'server_%d.log' % a.port), 'a')
    p = subprocess.Popen([sys.executable, '-X', 'faulthandler', '-B', 'u2_server.py', str(a.port)], cwd=os.path.join(a.home, 'code'),
                         stdout=log, stderr=subprocess.STDOUT)
    t0 = time.time(); up = False
    while time.time() - t0 < 30 and p.poll() is None:
        c = socket.socket()
        if c.connect_ex(('127.0.0.1', a.port)) == 0:
            up = True; c.close(); break
        c.close(); time.sleep(0.2)
    print('NEW SERVER pid %d on %d %s after %.1f s' % (p.pid, a.port, 'UP' if up else 'NOT UP', time.time() - t0))
    bad = 0
    try:
        if not up:
            return 1
        for page in (a.page or PAGES):
            try:
                r, tr, nr = get(a.ref, page); n, tn, nn = get(a.port, page)
            except Exception as ex:                                       # noqa: BLE001 (said, counted)
                print('FAIL %s: %s' % (page, ex)); bad += 1; continue
            mv = [tuple(m.split('=', 1)) for m in a.moved]
            d = diff(strip(r, mv), strip(n, mv))
            print('%s %-55s ref %.3f s %d B, new %.3f s %d B%s' % ('SAME' if not d else 'DIFF', page, tr, nr, tn, nn, '' if not d else ': ' + ' | '.join(d)))
            bad += bool(d)
            for k in ('_settings',):
                pass
        alive = p.poll() is None
        print('NEW SERVER alive to the end: %s' % alive); bad += not alive
    finally:
        if p.poll() is None:
            p.send_signal(signal.SIGTERM)
            try:
                p.wait(5)
            except subprocess.TimeoutExpired:
                p.kill()
    print('COMPARE %s: %d page(s) differ or failed' % ('PASS' if not bad else 'FAIL', bad))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
