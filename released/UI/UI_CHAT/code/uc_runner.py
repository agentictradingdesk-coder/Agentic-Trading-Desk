#!/usr/bin/env python3
"""uc_runner.py (UI_CHAT V1_3, UI seat): the chat runner, its own small process (never inside the UI2 server), 127.0.0.1 only.
python3 -B uc_runner.py --serve <settings.json>. It runs one `claude -p` turn at a time per chat on the owner's own login, saves every event (uc_store) and lets the page
read them. It ends by itself after idle_s without an ask (UI2 touches <work_root>/chat.asked on each ask and starts it when it is not running); <work_root>/state.json says
where it is. Refuses to start when an API key is set (uc_guard)."""
import json, os, secrets, subprocess, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import uc_settings, uc_policy, uc_events, uc_store, uc_guard   # noqa: E402


class Runner:
    def __init__(self, s, token, port=None):
        self.s, self.token, self.port = s, token, s['port'] if port is None else port      # port 0 = any free port, never the live one
        self.procs, self.lock = {}, threading.Lock()
        self.last_ask = time.time()
        os.makedirs(os.path.join(s['work_root'], 'policy'), exist_ok=True)

    def busy(self, cid):
        with self.lock:
            p = self.procs.get(cid)
            return p is not None and p.poll() is None

    def send(self, cid, text):
        """starts one turn; returns (chat id, error)"""
        w = self.s['work_root']
        if not cid:
            cid = uc_store.new_chat(w)
        if not uc_store.valid(cid) or not os.path.isdir(os.path.join(uc_store.chats_dir(w), cid)):
            return '', 'no such chat'
        if not text.strip():
            return cid, 'empty message'
        if self.busy(cid):
            return cid, 'this chat is still answering'
        threading.Thread(target=self._turn, args=(cid, text), daemon=True).start()
        return cid, ''

    def _turn(self, cid, text):
        w = self.s['work_root']
        meta = uc_store.load_meta(w, cid)
        uc_store.append(w, cid, {'k': 'user', 't': text})
        if meta['turns'] == 0:                                    # no turn has finished yet: a failed one may still have used the id, so each try gets its own
            meta['session'] = uc_store.new_session()
            uc_store.save_meta(w, cid, meta)
        claude = uc_policy.claude_bin(self.s)
        if not claude:
            uc_store.append(w, cid, {'k': 'error', 't': 'Claude Code was not found on this Mac.'})
            return
        work = os.path.join(uc_store.chats_dir(w), cid, 'work')
        pol_p = os.path.join(w, 'policy', cid + '.policy.json')
        set_p = os.path.join(w, 'policy', cid + '.settings.json')
        with open(pol_p, 'w') as f:
            json.dump(uc_policy.policy(self.s, work), f)
        with open(set_p, 'w') as f:
            json.dump(uc_policy.claude_settings(uc_policy.hook_command(HERE, pol_p)), f)
        argv = uc_policy.argv(self.s, claude, text, meta['session'], meta['turns'] > 0, set_p)
        err_p = os.path.join(uc_store.chats_dir(w), cid, 'stderr.log')
        err = open(err_p, 'a')
        err_from = err.tell()
        p = subprocess.Popen(argv, cwd=work, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=err, env=uc_policy.env(os.environ), text=True)
        with self.lock:
            self.procs[cid] = p
        timer = threading.Timer(self.s['turn_max_s'], p.terminate)
        timer.start()
        ended = False
        for line in p.stdout:
            for ev in uc_events.parse(line):
                if ev['k'] == 'error':
                    ev['t'] = uc_events.friendly(ev['t'], claude)
                uc_store.append(w, cid, ev)
                ended = ended or ev['k'] in ('done', 'error')
        p.wait(); timer.cancel(); err.close()
        if not ended:
            uc_store.append(w, cid, {'k': 'error', 't': self._stopped_text(err_p, err_from, p.returncode, claude)})
        elif p.returncode == 0:
            meta['turns'] += 1
            meta['updated'] = time.time()
            meta['title'] = meta['title'] or text.strip().replace('\n', ' ')[:60]
            uc_store.save_meta(w, cid, meta)

    @staticmethod
    def _stopped_text(err_p, err_from, code, claude):
        """why a turn ended with no answer: the login step when that is what claude said, else the last line it wrote on stderr"""
        with open(err_p, errors='replace') as f:
            f.seek(err_from)
            lines = [x.strip() for x in f.read().splitlines() if x.strip()]
        last = lines[-1][:200] if lines else ''
        shown = uc_events.friendly(last, claude)
        if shown != last:
            return shown
        return 'The answer stopped (exit %s).%s' % (code, ' ' + last if last else '')

    def stop(self, cid):
        with self.lock:
            p = self.procs.get(cid)
        if p is not None and p.poll() is None:
            p.terminate()
            return True
        return False


def make_handler(R):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _cors(self):
            if self.headers.get('Origin') == R.s['ui_origin']:
                self.send_header('Access-Control-Allow-Origin', R.s['ui_origin'])
                self.send_header('Access-Control-Allow-Headers', 'X-UC-Token, Content-Type')
                self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')

        def _json(self, code, obj):
            b = json.dumps(obj).encode()
            self.send_response(code); self._cors()
            self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(b)))
            self.end_headers(); self.wfile.write(b)

        def _gate(self, method, need_token):
            ok, why = uc_guard.allowed(method, dict(self.headers), R.port, R.s['ui_origin'], R.token)
            if ok and need_token and not uc_guard.has_token(dict(self.headers), R.token):
                ok, why = False, 'bad token'
            if not ok:
                self._json(403, {'ok': False, 'why': why})
            R.last_ask = time.time()
            return ok

        def do_OPTIONS(self):
            ok, _ = uc_guard.allowed('GET', dict(self.headers), R.port, R.s['ui_origin'], R.token)
            self.send_response(204 if ok else 403); self._cors(); self.end_headers()

        def do_GET(self):
            u = urlparse(self.path); parts = [x for x in u.path.split('/') if x]
            if parts == ['state']:
                if self._gate('GET', False):
                    self._json(200, {'ok': True, 'claude': bool(uc_policy.claude_bin(R.s)), 'port': R.port, 'model': R.s['model'], 'day_from': R.s['day_from'], 'day_to': R.s['day_to']})
                return
            if not self._gate('GET', True):
                return
            w = R.s['work_root']
            if parts == ['chats']:
                return self._json(200, {'ok': True, 'chats': uc_store.list_chats(w, R.s['recent_chats'])})
            if len(parts) == 2 and uc_store.valid(parts[1]) and parts[0] == 'chat':
                try:
                    return self._json(200, {'ok': True, 'meta': uc_store.load_meta(w, parts[1]), 'events': uc_store.events(w, parts[1]), 'busy': R.busy(parts[1])})
                except OSError:
                    return self._json(404, {'ok': False, 'why': 'no such chat'})
            if len(parts) == 2 and uc_store.valid(parts[1]) and parts[0] == 'events':
                return self._sse(parts[1], int((parse_qs(u.query).get('since') or ['0'])[0] or 0))
            self._json(404, {'ok': False, 'why': 'no such route'})

        def _sse(self, cid, since):
            self.send_response(200); self._cors()
            self.send_header('Content-Type', 'text/event-stream'); self.send_header('Cache-Control', 'no-cache'); self.end_headers()
            w = R.s['work_root']; quiet = 0
            try:
                while quiet < 600:                                   # at most 2 minutes without anything new
                    new = uc_store.events(w, cid, since)
                    for e in new:
                        self.wfile.write(('data: %s\n\n' % json.dumps(e)).encode()); since = e['n']
                    self.wfile.flush()
                    if new and new[-1]['k'] in ('done', 'error'):
                        return
                    quiet = 0 if new else quiet + 1
                    if not new and not R.busy(cid) and quiet > 5:
                        return
                    time.sleep(0.2)
            except (BrokenPipeError, ConnectionResetError):
                return

        def do_POST(self):
            parts = [x for x in urlparse(self.path).path.split('/') if x]
            if not self._gate('POST', True):
                return
            n = int(self.headers.get('Content-Length') or 0)
            if n > 100_000:
                return self._json(413, {'ok': False, 'why': 'message too long'})
            try:
                body = json.loads(self.rfile.read(n) or b'{}')
            except ValueError:
                return self._json(400, {'ok': False, 'why': 'bad json'})
            if parts == ['send']:
                cid, why = R.send(str(body.get('chat') or ''), str(body.get('text') or ''))
                return self._json(409 if why == 'this chat is still answering' else 400 if why else 200, {'ok': not why, 'chat': cid, 'why': why})
            if len(parts) == 2 and parts[0] == 'stop' and uc_store.valid(parts[1]):
                return self._json(200, {'ok': True, 'stopped': R.stop(parts[1])})
            self._json(404, {'ok': False, 'why': 'no such route'})
    return H


def make_server(s, token, port=None):
    R = Runner(s, token, port)
    srv = ThreadingHTTPServer(('127.0.0.1', R.port), make_handler(R))
    R.port = srv.server_address[1]
    return R, srv


def main(settings_path):
    s = uc_settings.load(settings_path)
    why = uc_guard.refuse_if_api_key(os.environ)
    if why:
        print(why); return 3
    import fcntl
    os.makedirs(s['work_root'], exist_ok=True)
    lock = open(os.path.join(s['work_root'], '.runner.lock'), 'a')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return 0                                                    # one runner only
    token = secrets.token_hex(16)
    R, srv = make_server(s, token)
    st = os.path.join(s['work_root'], 'state.json')
    fd = os.open(st + '.tmp', os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w') as f:
        json.dump({'port': R.port, 'token': token, 'pid': os.getpid(), 'started': time.time()}, f)
    os.replace(st + '.tmp', st)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    while True:
        try:
            asked = os.path.getmtime(os.path.join(s['work_root'], 'chat.asked'))
        except OSError:
            asked = 0
        if time.time() - max(asked, R.last_ask) > s['idle_s'] and not any(R.busy(c) for c in list(R.procs)):
            srv.shutdown()
            return 0
        time.sleep(5)


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--serve':
        sys.exit(main(sys.argv[2]))
    print('USE: python3 -B uc_runner.py --serve <settings.json>'); sys.exit(2)
