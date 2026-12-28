#!/usr/bin/env python3
"""server_smoke_v1.py (UI, 21 Oct 2026; kanban 6.2, the learning of the SLIP 13:27:40Z: every test called day_page on the main thread of a
fresh python, the server answers in threads and keeps state across requests): THE REAL UI2 SERVER ON A SPARE PORT, before the owner's port
8762 is touched.
  1 a tree in --work, a NEW folder BESIDE the home (code/u2_readers/legacy.py finds forensics/ as code/../..: the tree must sit where the home sits): the
    home's code/, code/u2_faces/ and static/ files at their CURRENT names only (a name ending in its extension; no .v_, .pre_, .bad_
    copies) COPIED, every other entry of the home's top level LINKED (the server writes nothing: grep of open/makedirs/replace), then
    each --put REL=SRC@SHA16 laid over it (the staged files; refused when a sha16 differs)
  2 python3 -X faulthandler -B u2_server.py <port> started in <work>/code (nothing written beside it: -B), its log <out>/server.log
  3 every page asked one by one: http code, wall, bytes, the payload's mode/source/day/coin/series/card; the server checked alive after each
  4 a burst: --threads threads ask every page at once, in turned orders, --rounds times; the server checked alive after
  5 the server ended (SIGTERM, then SIGKILL after 5 s); <out>/SMOKE.tsv written; with --cleanup the tree is removed (links unlinked,
    never followed; only a tree this run made, its marker file checked)
exit 0 only when every page answered its expected code (200 unless 'path=CODE'), every /api/ page with JSON, and the server never died.
READ-ONLY on the home (copies). USE:
  python3 -B server_smoke_v1.py --home <ui2 home> --work <new dir beside it> --out <dir> [--port 8799] [--put REL=SRC@SHA16 ...]
          [--url PATH[=CODE] ...] [--cleanup]"""
import argparse, hashlib, json, os, re, shutil, signal, socket, subprocess, sys, threading, time, urllib.error, urllib.request

PAGES = ['/api/day/', '/api/day/?day=20260718&coin=ETH&m=A1:S01,C13:S01', '/api/day/?day=20260719&coin=BTC',
         '/api/day/?day=20261018&coin=ETH', '/api/day/?day=20260718&coin=ETH&part=parts', '/api/day/?day=20260715&coin=BTC',
         '/api/live/?coin=BTC', '/api/livefeed/', '/', '/static/dayone.js']
CURRENT = {'code': re.compile(r'^[A-Za-z0-9_\-.]+\.(py|tsv|json)$'), 'code/u2_faces': re.compile(r'^[A-Za-z0-9_]+\.py$'),
           'static': re.compile(r'^[A-Za-z0-9_\-.]+\.(js|html|css|json|svg|png|ico|sha256)$')}
MARK = '_UI_SERVER_SMOKE_TREE'


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def build(home, work, puts):
    if os.path.exists(work):
        raise SystemExit('REFUSED: %s exists (the tree is made in a new folder)' % work)
    if os.path.dirname(os.path.abspath(work)) != os.path.dirname(os.path.abspath(home)):
        raise SystemExit('REFUSED: %s is not beside %s (code/u2_readers/legacy.py finds forensics/ as code/../..)' % (work, home))
    os.makedirs(work)
    with open(os.path.join(work, MARK), 'w') as f:
        f.write('made by server_smoke_v1.py at %s from %s\n' % (time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), home))
    n = 0
    for rel, rx in CURRENT.items():
        os.makedirs(os.path.join(work, rel))
        for name in sorted(os.listdir(os.path.join(home, rel))):
            src = os.path.join(home, rel, name)
            if rx.match(name) and os.path.isfile(src):
                shutil.copy2(src, os.path.join(work, rel, name)); n += 1
    k = 0
    for name in sorted(os.listdir(home)):
        if name not in ('code', 'static'):
            os.symlink(os.path.join(home, name), os.path.join(work, name)); k += 1
    print('TREE %s: %d current files of %s copied, %d other entries linked' % (work, n, home, k), flush=True)
    for put in puts:
        rel, rest = put.split('=', 1); src, want = rest.rsplit('@', 1)
        got = sha16(src)
        if got != want:
            raise SystemExit('REFUSED: %s is %s, the put names %s' % (src, got, want))
        dst = os.path.join(work, rel)
        old = sha16(dst) if os.path.exists(dst) else 'NEW'
        shutil.copy2(src, dst)
        print('PUT %s: %s -> %s (%s)' % (rel, old, got, src), flush=True)


def ask(port, path, timeout):
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen('http://127.0.0.1:%d%s' % (port, path), timeout=timeout) as r:
            code, body = r.status, r.read()
    except urllib.error.HTTPError as ex:
        code, body = ex.code, ex.read()
    except Exception as ex:                                      # noqa: BLE001  (a dead server, a reset: the row says so)
        return {'code': 'ERR', 'wall': time.perf_counter() - t0, 'bytes': 0, 'said': '%s: %s' % (type(ex).__name__, str(ex)[:120])}
    row = {'code': code, 'wall': time.perf_counter() - t0, 'bytes': len(body), 'said': ''}
    if path.startswith('/api/'):
        try:
            p = json.loads(body)
            row.update(mode=p.get('mode', ''), source=p.get('source', ''), day=p.get('day', ''), coin=p.get('coin', ''),
                       series=len(p.get('series') or []), card=(p.get('card') or {}).get('word', '') if isinstance(p.get('card'), dict) else '',
                       ms=p.get('_ms', ''))
        except ValueError:
            row['said'] = 'NOT JSON'
    return row


def expected(path):
    m = re.match(r'^(.*)=(\d{3})$', path)
    return (m.group(1), int(m.group(2))) if m else (path, 200)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--home', required=True); ap.add_argument('--work', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--port', type=int, default=8799); ap.add_argument('--put', action='append', default=[])
    ap.add_argument('--url', action='append', default=[]); ap.add_argument('--threads', type=int, default=4)
    ap.add_argument('--rounds', type=int, default=2); ap.add_argument('--timeout', type=float, default=120)
    ap.add_argument('--cleanup', action='store_true')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    try:
        with socket.create_connection(('127.0.0.1', a.port), timeout=1):
            raise SystemExit('REFUSED: port %d already answers' % a.port)
    except OSError:
        pass
    build(a.home, a.work, a.put)
    pages = [expected(u) for u in (a.url or PAGES)]
    log = open(os.path.join(a.out, 'server.log'), 'ab')
    env = dict(os.environ, PYTHONFAULTHANDLER='1', PYTHONUNBUFFERED='1')
    srv = subprocess.Popen([sys.executable, '-X', 'faulthandler', '-B', 'u2_server.py', str(a.port)], cwd=os.path.join(a.work, 'code'),
                           stdout=log, stderr=log, stdin=subprocess.DEVNULL, env=env)
    rows, ok = [], True
    try:
        t0 = time.monotonic()
        while time.monotonic() - t0 < 60:
            if srv.poll() is not None:
                raise SystemExit('STOP: the server ended at start (rc %s), see server.log' % srv.returncode)
            try:
                with socket.create_connection(('127.0.0.1', a.port), timeout=1):
                    break
            except OSError:
                time.sleep(0.2)
        print('SERVER pid %d on %d, up after %.1f s' % (srv.pid, a.port, time.monotonic() - t0), flush=True)
        for path, want in pages:
            r = ask(a.port, path, a.timeout); time.sleep(0.3); r.update(phase='one', url=path, want=want, alive=srv.poll() is None)
            good = r['alive'] and r['code'] == want and r['said'] == ''
            ok &= good; rows.append(r)
            print('%s one   %-55s %s %6.3f s %9d B  %s %s %s %s series %s card %s %s' % (
                'PASS' if good else 'FAIL', path, r['code'], r['wall'], r['bytes'], r.get('mode', ''), r.get('source', ''), r.get('day', ''),
                r.get('coin', ''), r.get('series', ''), r.get('card', ''), r['said']), flush=True)
            if not r['alive']:
                break
        if srv.poll() is None:
            for rnd in range(a.rounds):
                got, ths = [], []
                for i in range(a.threads):
                    order = pages[i % len(pages):] + pages[:i % len(pages)]

                    def run(order=order, i=i):
                        for path, want in order:
                            r = ask(a.port, path, a.timeout); r.update(phase='burst%d.%d' % (rnd + 1, i), url=path, want=want); got.append(r)
                    ths.append(threading.Thread(target=run))
                t1 = time.perf_counter(); [t.start() for t in ths]; [t.join() for t in ths]
                time.sleep(0.3); alive = srv.poll() is None
                bad = [r for r in got if r['code'] != r['want'] or r['said']]
                for r in got:
                    r['alive'] = alive
                rows.extend(got); ok &= alive and not bad
                print('%s burst %d: %d threads x %d pages in %.1f s, %d bad, server %s' % (
                    'PASS' if alive and not bad else 'FAIL', rnd + 1, a.threads, len(pages), time.perf_counter() - t1, len(bad),
                    'alive' if alive else 'DEAD rc %s' % srv.returncode), flush=True)
                for r in bad[:5]:
                    print('   bad: %s %s %s' % (r['url'], r['code'], r['said']), flush=True)
                if not alive:
                    break
    finally:
        died = srv.poll()
        if died is None:
            srv.send_signal(signal.SIGTERM)
            try:
                srv.wait(5)
            except subprocess.TimeoutExpired:
                srv.kill(); srv.wait()
        log.close()
    cols = ['phase', 'url', 'want', 'code', 'wall', 'bytes', 'mode', 'source', 'day', 'coin', 'series', 'card', 'ms', 'alive', 'said']
    with open(os.path.join(a.out, 'SMOKE.tsv'), 'w') as f:
        f.write('\t'.join(cols) + '\n')
        for r in rows:
            f.write('\t'.join(('%.3f' % r[c]) if c == 'wall' else str(r.get(c, '')) for c in cols) + '\n')
    if a.cleanup and os.path.isfile(os.path.join(a.work, MARK)):
        shutil.rmtree(a.work)
        print('CLEANUP: the tree %s removed (%s)' % (a.work, 'gone' if not os.path.exists(a.work) else 'STILL THERE'), flush=True)
    print('SMOKE_SERVER %s: %d asks, server %s' % ('PASS' if ok and died is None else 'FAIL', len(rows),
          'alive to the end' if died is None else 'DIED rc %s (see server.log)' % died), flush=True)
    return 0 if ok and died is None else 1


if __name__ == '__main__':
    sys.exit(main())
