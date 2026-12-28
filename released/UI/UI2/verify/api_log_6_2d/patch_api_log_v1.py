#!/usr/bin/env python3
"""patch_api_log_v1.py (UI, 22 Oct 2026; LAB1 ruling (c): no seat reads UI2 /api/ pages for research; every /api/ request is logged to a UI2 receipts file). Makes the staged u2_server.py by 3 exact replacements (each must match ONCE) on its base fccee7e5 (the 6.2 V4 landing);
refuses another base.
  E1 import threading
  E2 api_log(): one TSV line a request (utc, path with its query, client address, User-Agent, Referer) appended to
     <UI2 home>/receipts/api_log/API_LOG_<UTC day>.tsv (env U2_API_LOG_DIR overrides the folder: the spare-port smoke points it at its own
     receipts); one lock for the threads; a failed write never fails a page (said once on stderr). The server's only write.
  E3 do_GET calls api_log(self, self.path) first thing in the /api/ branch (an unknown face is logged too); /static/ and the shell are not.
USE: python3 -B patch_api_log_v1.py <u2_server.py fccee7e5> <out dir>"""
import hashlib, os, sys

BASE = 'fccee7e58781caf0'
EDITS = [
    ('E1 import threading', """import sys
import time
import traceback
""", """import sys
import threading
import time
import traceback
"""),
    ('E2 api_log', """class H(BaseHTTPRequestHandler):
""", """# ── EVERY /api/ REQUEST LOGGED (6.2d, UI 22 Oct 2026; LAB1 RULING 08:46:18Z (c)). No seat reads UI2 /api/ pages, ever, for research or
# any study: UI2 is the owner's view, a seat reads lab3 with its own purpose. This log is how LAB1 checks it: time, path, client (address,
# User-Agent, Referer), one line a request, one file a UTC day. It is the server's ONLY write. A write that fails never fails the page:
# it is said once on stderr (the server log), and the page answers as before.
API_LOG_DIR = os.environ.get('U2_API_LOG_DIR') or os.path.join(HERE, '..', 'receipts', 'api_log')
API_LOG_COLS = ('utc', 'path', 'client', 'user_agent', 'referer')
_API_LOCK = threading.Lock()
_API_WARNED = []


def _cell(x):
    return str(x or '').replace('\\t', ' ').replace('\\n', ' ').replace('\\r', ' ')[:400]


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
                f.write(('\\t'.join(API_LOG_COLS) + '\\n' if new else '') + '\\t'.join(_cell(x) for x in row) + '\\n')
    except OSError as ex:
        if not _API_WARNED:
            _API_WARNED.append(fn)
            sys.stderr.write('API LOG NOT WRITTEN (said once): %s: %s\\n' % (fn, ex))
            sys.stderr.flush()


class H(BaseHTTPRequestHandler):
"""),
    ('E3 do_GET logs every /api/ request', """        if u.path.startswith('/api/'):
            route = u.path[4:] or '/'
""", """        if u.path.startswith('/api/'):
            api_log(self, self.path)                               # 6.2d: every /api/ request logged (LAB1 08:46:18Z)
            route = u.path[4:] or '/'
"""),
]


def sha16(b):
    return hashlib.sha256(b).hexdigest()[:16]


def main():
    src, out = sys.argv[1:3]
    b = open(src, 'rb').read()
    if sha16(b) != BASE:
        raise SystemExit('%s is %s, this patch is made for %s: refused' % (src, sha16(b), BASE))
    s = b.decode('utf-8')
    for name, old, new in EDITS:
        if s.count(old) != 1:
            raise SystemExit('%s: the text matches %d times, not once: refused' % (name, s.count(old)))
        s = s.replace(old, new)
    os.makedirs(out, exist_ok=True)
    dst = os.path.join(out, 'u2_server.py')
    with open(dst + '.tmp', 'wb') as f:
        f.write(s.encode('utf-8'))
    os.replace(dst + '.tmp', dst)
    print('PATCHED u2_server.py %s -> %s (%d edits) %s' % (BASE, sha16(s.encode('utf-8')), len(EDITS), dst), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
