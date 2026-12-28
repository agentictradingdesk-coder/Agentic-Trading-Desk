#!/usr/bin/env python3
"""restart_ui2_v2.py (UI, 28 Oct 2026 = v1 012f1130 + --from-code: the running server may be the one of the OLD home when the home moves; v1 refused that, J20263164):
restart_ui2_v1.py (UI, 21 Oct 2026; kanban 6.2 landing): RESTART THE OWNER'S UI2 SERVER so it answers with the landed files (u2_server's
stale guard: a file edited on disk answers only after a restart). Run inside a runner job on the Mac.
  1 the process listening on --port (lsof), its command and cwd printed; refused unless its command is '... u2_server.py <port>' in <code>
  2 SIGTERM, then a bounded check (5 s) that it is gone
  3 the same command started again in <code> in its own session (it outlives the job), stdout and stderr to --log
  4 a bounded check (20 s) that the port answers /api/day/ ; the new pid and the payload's _build (files, stale) printed
Nothing else is touched. USE: python3 -B restart_ui2_v1.py --code <ui2_20260817/code> --port 8762 --log <file>"""
import argparse, json, os, signal, socket, subprocess, sys, time, urllib.request


def listener(port):
    r = subprocess.run(['lsof', '-nP', '-iTCP:%d' % port, '-sTCP:LISTEN', '-t'], capture_output=True, text=True)
    pids = [int(x) for x in r.stdout.split()]
    return pids[0] if pids else None


def alive(pid):
    try:
        os.kill(pid, 0); return True
    except OSError:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--code', required=True); ap.add_argument('--from-code', default=None, help='the code folder the RUNNING server was started in, when it differs (a home move)'); ap.add_argument('--port', type=int, default=8762); ap.add_argument('--log', required=True)
    a = ap.parse_args()
    exe = sys.executable
    pid = listener(a.port)
    if pid is None:
        print('OLD: nothing listens on %d' % a.port, flush=True)
    else:
        cmd = subprocess.run(['ps', '-o', 'command=', '-p', str(pid)], capture_output=True, text=True).stdout.strip()
        lst = subprocess.run(['ps', '-o', 'lstart=', '-p', str(pid)], capture_output=True, text=True).stdout.strip()
        cwd = subprocess.run(['lsof', '-nP', '-a', '-p', str(pid), '-d', 'cwd', '-Fn'], capture_output=True, text=True).stdout
        cwd = next((l[1:] for l in cwd.splitlines() if l.startswith('n')), '')
        print('OLD: pid %d, started %s, cwd %s, command %s' % (pid, lst, cwd, cmd), flush=True)
        if not cmd.endswith('u2_server.py %d' % a.port) or os.path.realpath(cwd) not in (os.path.realpath(a.code), os.path.realpath(a.from_code or a.code)):
            print('REFUSED: the listener is not u2_server.py %d in %s or %s' % (a.port, a.code, a.from_code), flush=True); return 2
        exe = cmd.split(' u2_server.py')[0]
        os.kill(pid, signal.SIGTERM)
        t0 = time.monotonic()
        while alive(pid) and time.monotonic() - t0 < 5:
            pass
        if alive(pid):
            print('STOP: pid %d still alive 5 s after SIGTERM: not restarted' % pid, flush=True); return 3
        print('OLD: pid %d ended after %.2f s' % (pid, time.monotonic() - t0), flush=True)
    with open(a.log, 'ab') as lg:
        p = subprocess.Popen([exe, 'u2_server.py', str(a.port)], cwd=a.code, stdout=lg, stderr=lg, stdin=subprocess.DEVNULL,
                             start_new_session=True)
    print('NEW: pid %d, %s u2_server.py %d in %s, log %s' % (p.pid, exe, a.port, a.code, a.log), flush=True)
    t0 = time.monotonic(); body = None
    while time.monotonic() - t0 < 20:
        if p.poll() is not None:
            print('STOP: the new server ended (rc %s); its log: %s' % (p.returncode, a.log), flush=True); return 4
        try:
            with socket.create_connection(('127.0.0.1', a.port), timeout=1):
                pass
            with urllib.request.urlopen('http://127.0.0.1:%d/api/day/?coin=BTC' % a.port, timeout=60) as r:
                body = r.read(); break
        except OSError:
            continue
    if body is None:
        print('STOP: the port did not answer in 20 s', flush=True); return 5
    pay = json.loads(body)
    b = pay.get('_build') or {}
    print('NEW: /api/day/ answers %.2f s after start: mode %s, source %s, day %s, %d bytes, server %s ms; stale %s; u2_lab3day %s, dayone.js %s' % (
        time.monotonic() - t0, pay.get('mode'), pay.get('source'), pay.get('day'), len(body), pay.get('_ms'), b.get('stale'),
        (b.get('files') or {}).get('u2_lab3day.py', {}).get('sha16'), (b.get('files') or {}).get('dayone.js', {}).get('sha16')), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
