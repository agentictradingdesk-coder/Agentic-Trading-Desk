#!/usr/bin/env python3
"""u2_server.py -- UI2 server, port 8762 (JUDGE R3: runs BESIDE uip21's 8761; old UI
untouched). FACE AUTO-DISCOVERY: imports code/u2_faces/*.py; each module exports
ROUTES=[(path, fn)]. Adding a face touches ZERO shared files -- that is the parallel law.
Every page carries the chain badge read from the freeze file itself (A3). READ-ONLY."""
import glob
import importlib
import json
import os
import sys
import threading
import time
import traceback
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import u2_settings                                     # noqa: E402  THE ONE SETTINGS FILE first (team/UI2/settings/ui2_settings.json, 28 Oct 2026)
SETTINGS_USED = u2_settings.apply_once()
import u2_readers.legacy as LEGACY                      # noqa: E402  (V2.11 R3, V2.12 prefix: the old tree's registers, was u2_read)
import u2_chatrun as CHATRUN                          # noqa: E402  (V2.46: hands the Chat tab's calls to the chat runner on this address)
import u2_readers.chat_state as CHAT_STATE          # noqa: E402


FACES_ONLY = [x for x in os.environ.get('U2_FACES', '').split(',') if x]   # UI2 TOOL V2: the release serves the menu's faces only (the owner
                                                                          # 30 Oct 14:2x Berlin: "Only the 4 tabs"); empty = every face


def discover():
    table = {}
    for p in sorted(glob.glob(os.path.join(HERE, 'u2_faces', '*.py'))):
        name = os.path.basename(p)[:-3]
        if name == '__init__' or (FACES_ONLY and name not in FACES_ONLY):
            continue
        mod = importlib.import_module('u2_faces.%s' % name)
        for route, fn in getattr(mod, 'ROUTES', []):
            table[route] = fn
    return table


TABLE = discover()

# ── THE BUILD STAMP. Python caches an imported module, so editing u2_read.py changes
# NOTHING until this process restarts -- and a stale server looks exactly like a bug in the
# code. That has now cost two sittings: once through the browser cache (fixed with
# no-store), once through this one. The server hashes the three files it actually loaded AT
# IMPORT TIME and puts the stamp on every payload; the face prints it. A page whose stamp
# does not match the files on disk is a page you are not looking at.
def _build_stamp():
    import hashlib
    out = {}
    # EVERY FILE THAT CAN ANSWER A PAGE, not the four that could when this was written.
    # The Models tab was added after this list and never joined it, so a server running a
    # STALE modelbook.py answered with no `trade` key, the click did nothing, and the guard
    # built to catch exactly that said NOTHING -- because it was not watching the file.
    # A guard with a hand-written list of files is a guard that goes blind on the next face.
    for rel in ('u2_readers/common.py', 'u2_readers/legacy.py', 'u2_readers/venue.py', 'u2_readers/news.py', 'u2_server.py', 'u2_lab3day.py', '../settings/DAYTAB_OPENING_PICKS_V1.tsv',   # 6.2 (UI, 21 Oct 2026)
                'u2_settings.py', '../settings/ui2_settings.json',                                # the one settings file (28 Oct 2026)
                'u2_faces/dayone.py', 'u2_faces/live.py', 'u2_faces/calendar.py',             # V2.6 (refactor R2a): the 6
                'u2_faces/dashboard.py', 'u2_faces/news.py', 'u2_faces/livelayer.py', 'u2_livechart.py',   # served faces and their
                'u2_chatrun.py', 'u2_readers/chat_state.py', 'u2_faces/crew.py', 'u2_readers/crew.py', '../static/crew.js', '../static/crewfloor.js',   # V2.55 the Crew tab, V2.58 its floor
                'u2_faces/project.py', 'u2_readers/project.py', '../static/project.js', '../static/teamphoto.js', 'u2_readers/last_hour.py', '../static/dashfloor.js',   # V2.76 The Project; the Last hour
                                                      # V2.46: the Chat tab's hand-over
                'u2_livesnap.py', 'u2_livefast.py',                                              # files; modelbook moved out
                '../static/u2chart.js', '../static/dayone.js', '../static/dashboard.js', '../static/news.js',
                '../static/livelayer.js', '../static/intel_v9.html', '../static/intel_v10.html', '../static/calendar.js'):
        p = os.path.join(HERE, rel)
        try:
            b = open(p, 'rb').read()
            out[os.path.basename(rel)] = {
                'sha16': hashlib.sha256(b).hexdigest()[:16],
                'mtime': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(os.path.getmtime(p))),
            }
        except OSError:
            out[os.path.basename(rel)] = {'sha16': 'ABSENT', 'mtime': ''}
    out['_loaded_utc'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    return out


BUILD = _build_stamp()


def _disk_stamp():
    """THE SAME FILES, HASHED NOW. If this differs from BUILD the process is stale and the
    page says so instead of the reader guessing -- and the list above must name every file
    that can answer a page, or the guard is blind exactly where the newest work is."""
    return _build_stamp()

# OWNER REVIEW 20260821 (F7432/UIM5): these faces are DISABLED -- parked on disk, routes
# render one line. Re-enable = delete this block (judge/owner word only).
DISABLED_FACES = ('/machine/', '/gallery/', '/models/', '/scoreboard/', '/heatmap/',
                  '/lens/', '/stops/')


def _disabled_face(params):
    return {'title': 'Disabled', '_sub': 'DISABLED BY OWNER REVIEW 20260821 (files kept, '
            'nothing deleted). The kept pages: Overview, Replay, Day, Cockpit, Rankings, '
            'Coverage.'}


for _r in list(TABLE):
    if any(_r == _d or _r.startswith(_d) for _d in DISABLED_FACES):
        TABLE[_r] = _disabled_face
SHELL = open(os.path.join(HERE, '..', 'static', 'u2.html'), 'rb').read()


# ── EVERY /api/ REQUEST LOGGED (6.2d, UI 22 Oct 2026; LAB1 RULING 08:46:18Z (c)). No seat reads UI2 /api/ pages, ever, for research or
# any study: UI2 is the owner's view, a seat reads lab3 with its own purpose. This log is how LAB1 checks it: time, path, client (address,
# User-Agent, Referer), one line a request, one file a UTC day. It is the server's ONLY write. A write that fails never fails the page:
# it is said once on stderr (the server log), and the page answers as before.
API_LOG_DIR = os.environ.get('U2_API_LOG_DIR') or os.path.join(HERE, '..', 'receipts', 'api_log')
API_LOG_COLS = ('utc', 'path', 'client', 'user_agent', 'referer')
_API_LOCK = threading.Lock()
_API_WARNED = []


def _cell(x):
    return str(x or '').replace('\t', ' ').replace('\n', ' ').replace('\r', ' ')[:400]


def api_log(handler, path):
    now = time.gmtime()
    row = (time.strftime('%Y-%m-%dT%H:%M:%SZ', now), path, (handler.client_address or ('',))[0],
           handler.headers.get('User-Agent', '') if handler.headers else '', handler.headers.get('Referer', '') if handler.headers else '')
    fn = os.path.join(API_LOG_DIR, 'API_LOG_%s.tsv' % time.strftime('%Y%m%d', now))
    try:
        with _API_LOCK:
            os.makedirs(API_LOG_DIR, exist_ok=True)
            new = not os.path.exists(fn)
            with open(fn, 'a', encoding='utf-8') as f:
                f.write(('\t'.join(API_LOG_COLS) + '\n' if new else '') + '\t'.join(_cell(x) for x in row) + '\n')
    except OSError as ex:
        if not _API_WARNED:
            _API_WARNED.append(fn)
            sys.stderr.write('API LOG NOT WRITTEN (said once): %s: %s\n' % (fn, ex))
            sys.stderr.flush()


class H(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        # NEVER CACHE ANYTHING THIS SERVER SENDS (20260821). There were no cache headers at
        # all, so the browser fell back to heuristic caching and happily kept serving an
        # OLD u2chart.js / dayone.js after the files on disk had changed. The owner was
        # then testing yesterday's code and reporting that fixed behaviour was not fixed --
        # some knobs new, some knobs stale, in the same page. This is a read-only local
        # server reading straight off disk; there is nothing here worth caching and a
        # stale byte costs a whole sitting.
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        t0 = time.time()
        u = urlparse(self.path)
        params = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path.startswith('/static/'):
            fp = os.path.join(HERE, '..', 'static', os.path.basename(u.path))
            if os.path.isfile(fp):
                ct = ('text/css' if fp.endswith('.css') else 'text/html' if fp.endswith('.html') else 'application/javascript')
                return self._send(200, open(fp, 'rb').read(), ct)
            return self._send(404, b'not here', 'text/plain')
        if u.path.startswith('/chatrun/'):                         # V2.46: the Chat tab's calls to the runner; its own file, never in the API log
            return CHATRUN.handle(self, u, CHAT_STATE.answer)
        if u.path.startswith('/api/'):
            api_log(self, self.path)                               # 6.2d: every /api/ request logged (LAB1 08:46:18Z)
            route = u.path[4:] or '/'
            fn = TABLE.get(route) or TABLE.get(route.rstrip('/') + '/')
            if not fn and route != '/':
                # /day/20260727 -> face '/day/', params['arg']
                head = '/' + route.strip('/').split('/')[0] + '/'
                tail = route.strip('/').split('/')[1:]
                fn = TABLE.get(head)
                if fn and tail:
                    params['arg'] = tail[0]
            if not fn:
                return self._send(404, json.dumps({'absence': 'no such face'}).encode(),
                                  'application/json')
            params['_faces'] = sorted(TABLE)
            # A FACE THAT THROWS MUST STILL ANSWER (UIM77). There was no guard here: an
            # exception in a face escaped the handler, the connection died, and the glass's
            # own catch printed `BREAK: TypeError: Load failed` -- a page that says a fetch
            # failed and NOTHING about what failed or where. The owner has now lost time to
            # that page three times, so the break is DELIVERED: the class word, the
            # exception, the face, and the frame, as JSON with a 200 so the glass renders
            # it. Nothing is swallowed -- the traceback also goes to the console this
            # process was started from.
            try:
                pay = fn(params)
            except Exception as exc:                                   # noqa: BLE001
                tb = traceback.format_exc()
                sys.stderr.write(tb)
                sys.stderr.flush()
                frames = traceback.extract_tb(sys.exc_info()[2])
                last = frames[-1] if frames else None
                return self._send(200, json.dumps({
                    'card': {
                        'word': 'BREAK',
                        'show': 'BREAK<FACE-THREW: %s>' % type(exc).__name__,
                        'why': ('the face for %s raised %s: %s. This is a defect in this '
                                'lane, not an absence in a store -- the page is showing it '
                                'rather than dying in the transport, so the next person to '
                                'see it can name it. Frame: %s'
                                % (route, type(exc).__name__, exc,
                                   ('%s:%d in %s' % (os.path.basename(last.filename),
                                                     last.lineno, last.name))
                                   if last else 'unknown')),
                        'read_from': route,
                    },
                    'traceback': tb.splitlines()[-12:],
                    '_ms': int((time.time() - t0) * 1000),
                }).encode(), 'application/json')
            pay['_badge'] = LEGACY.chain_badge()
            pay['_mixture'] = LEGACY.chain_mixture()   # S2 sitting: the mixture frame on EVERY face
            pay['_vintage'] = LEGACY.vintage()       # UIP0A: G5 vintage, LIVE-READ per render (ER-3 interim)
            _ds = LEGACY.days()
            pay['_asof'] = _ds[-1] if _ds else None
            pay['_ms'] = int((time.time() - t0) * 1000)
            # STALE-SERVER GUARD: compare what this process LOADED with what is on disk now
            now = _disk_stamp()
            stale = [k for k in BUILD
                     if k != '_loaded_utc' and BUILD[k]['sha16'] != now[k]['sha16']]
            pay['_build'] = {'loaded_utc': BUILD['_loaded_utc'],
                             'files': BUILD,
                             'stale': stale,
                             'why': ('this server process loaded these files at the stamp '
                                     'above. Python caches an imported module, so a file '
                                     'edited since then is NOT what is answering you -- '
                                     'restart u2_server.py.') if stale else ''}
            return self._send(200, json.dumps(pay).encode(), 'application/json')
        # any non-api path serves the shell; the JS fetches /api/<same path>
        return self._send(200, SHELL, 'text/html')

    def log_message(self, fmt, *a):
        pass


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8762
    print('UI2 spine -> http://127.0.0.1:%d/   faces: %s' % (port, ', '.join(sorted(TABLE))))
    try:                                        # V2.52: pyarrow loaded here, in the main thread, on the system allocator (u2_readers/live_rows.arrow_main_thread)
        from u2_readers.live_rows import arrow_main_thread
        print('pyarrow memory pool: %s' % arrow_main_thread(), flush=True)
    except ImportError as ex:
        print('pyarrow not loaded: %s' % ex, flush=True)
    # THREADED, AND NOT FOR SPEED (UIM77). This was a single-threaded HTTPServer, so ONE
    # slow face held the whole accept loop: the Models payload takes 6-12s to build, and
    # every other request in that window -- the page's own static/modelbook.js included --
    # waited behind it with no answer. A browser that gives up on a connection that was
    # never accepted reports `TypeError: Load failed`, which is a page that names NOTHING,
    # and this lane's whole law is that an absence is named. One slow face may not be able
    # to make the rest of the spine unreachable.
    ThreadingHTTPServer(('127.0.0.1', port), H).serve_forever()


if __name__ == '__main__':
    main()
