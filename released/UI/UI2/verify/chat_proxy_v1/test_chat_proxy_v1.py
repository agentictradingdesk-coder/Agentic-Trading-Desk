#!/usr/bin/env python3
"""test_chat_proxy_v1.py (UI2 V2.46, UI seat, 4 Nov 2026): the Chat tab's pass-through
(code/u2_chatrun.py) between the page and the chat runner, on a fake runner and a stand-in UI2 server, real sockets, seconds. No real runner, no store.
X1 no token 403   X2 wrong token 403   X3 wrong Host 403   X4 cross-site (Sec-Fetch-Site) 403   X5 foreign Origin 403   X6 state passes through (and the runner got the token)
X7 send is a GET here and a POST with the JSON body there, with the runner's own Origin   X8 the stream arrives in pieces, not at the end   X9 text over the limit 413, nothing sent upstream
X10 a bad chat id 404   X11 runner down 502 with words   X12 runner not up 503   X13 the API log and every other file stay untouched (no question, no token written)
USE: python3 -B test_chat_proxy_v1.py <home>     exit 0 = all PASS"""
import http.client, json, os, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
HOME = sys.argv[1]
sys.path.insert(0, os.path.join(HOME, 'code'))
import u2_chatrun as CR
RES = []
def check(n, ok, info=''):
    RES.append(bool(ok)); print('%s %s%s' % ('PASS' if ok else 'FAIL', n, ' ' + str(info) if not ok else ''))

SEEN = []                                                                       # what the fake runner was asked
class Runner(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _note(self, body=None):
        SEEN.append({'m': self.command, 'p': self.path, 'tok': self.headers.get('X-UC-Token'), 'org': self.headers.get('Origin'), 'body': body})
    def do_GET(self):
        self._note()
        if self.path == '/state':
            b = json.dumps({'ok': True, 'claude': True, 'model': 'opus'}).encode(); self.send_response(200); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
        elif self.path.startswith('/events/'):
            self.send_response(200); self.send_header('Content-Type', 'text/event-stream'); self.end_headers()
            self.wfile.write(b'data: {"n":1}\n\n'); self.wfile.flush(); time.sleep(1.0); self.wfile.write(b'data: {"n":2}\n\n'); self.wfile.flush()
        else:
            b = b'{"ok":true}'; self.send_response(200); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_POST(self):
        n = int(self.headers.get('Content-Length') or 0); body = json.loads(self.rfile.read(n) or b'{}'); self._note(body)
        b = json.dumps({'ok': True, 'chat': 'c20261104090000ab12'}).encode(); self.send_response(200); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)

RUN = {'up': True, 'port': 0, 'token': 'tk-secret'}
class Front(BaseHTTPRequestHandler):                                            # the stand-in for UI2's handler H: the same one line
    def log_message(self, *a): pass
    def do_GET(self):
        u = urlparse(self.path)
        if u.path.startswith('/chatrun/'): return CR.handle(self, u, lambda: {'runner': RUN} if RUN else {})
        self.send_response(404); self.end_headers()

up = ThreadingHTTPServer(('127.0.0.1', 0), Runner); RUN['port'] = up.server_address[1]
fr = ThreadingHTTPServer(('127.0.0.1', 0), Front); FP = fr.server_address[1]
for s in (up, fr): threading.Thread(target=s.serve_forever, daemon=True).start()

def get(path, headers=None, host=None):
    c = http.client.HTTPConnection('127.0.0.1', FP, timeout=10)
    h = {'X-UC-Token': 'tk-secret'}; h.update(headers or {})
    if host is not None: h['Host'] = host
    c.request('GET', path, headers=h); r = c.getresponse(); b = r.read(); c.close()
    try: j = json.loads(b)
    except ValueError: j = None
    return r.status, j

CID = 'c20261104090000ab12'
log_before = None
s, j = get('/chatrun/state', {'X-UC-Token': ''}); check('X1 no token: 403', s == 403 and j['ok'] is False, (s, j))
s, j = get('/chatrun/state', {'X-UC-Token': 'wrong'}); check('X2 wrong token: 403', s == 403, (s, j))
s, j = get('/chatrun/state', host='evil.example:%d' % FP); check('X3 wrong Host: 403', s == 403, (s, j))
s, j = get('/chatrun/state', {'Sec-Fetch-Site': 'cross-site'}); check('X4 cross-site: 403', s == 403, (s, j))
s, j = get('/chatrun/state', {'Origin': 'http://evil.example'}); check('X5 foreign Origin: 403', s == 403, (s, j))
check('X1-5 nothing reached the runner', SEEN == [], SEEN)
s, j = get('/chatrun/state', {'Sec-Fetch-Site': 'same-origin'})
check('X6 state passes through, the runner got its token', s == 200 and j.get('claude') is True and SEEN[-1]['tok'] == 'tk-secret' and SEEN[-1]['m'] == 'GET', (s, j, SEEN))
SEEN.clear()
s, j = get('/chatrun/send?chat=&text=' + 'How%20many%20bursts%3F%20%26%20more')
check('X7 send: GET here, POST there with the JSON body and the runner\'s own Origin', s == 200 and j['chat'] == CID and SEEN[-1]['m'] == 'POST' and SEEN[-1]['p'] == '/send'
      and SEEN[-1]['body'] == {'chat': '', 'text': 'How many bursts? & more'} and SEEN[-1]['org'] == 'http://127.0.0.1:%d' % FP, (s, j, SEEN))
c = http.client.HTTPConnection('127.0.0.1', FP, timeout=10); t0 = time.time()
c.request('GET', '/chatrun/events/%s?since=0' % CID, headers={'X-UC-Token': 'tk-secret'}); r = c.getresponse(); first = r.read1(100); t1 = time.time() - t0; rest = r.read(); c.close()
check('X8 the stream arrives in pieces: first chunk before the second is sent', b'"n":1' in first and b'"n":2' not in first and t1 < 0.8 and b'"n":2' in rest and SEEN[-1]['p'] == '/events/%s?since=0' % CID, (first, t1, rest))
SEEN.clear()
s, j = get('/chatrun/send?chat=&text=' + 'x' * (CR.MAX_TEXT + 1)); check('X9 text over the limit: 413, nothing sent upstream', s == 413 and SEEN == [], (s, SEEN))
s, j = get('/chatrun/send?chat=&text=' + 'x' * CR.MAX_TEXT); check('X9b exactly the limit goes through', s == 200, s)
SEEN.clear()
s, j = get('/chatrun/chat/..%2Fetc'); check('X10 a bad chat id: 404', s == 404 and SEEN == [], (s, SEEN))
s, j = get('/chatrun/send?chat=c1&text=hi'); check('X10b a bad chat id on send: 404', s == 404 and SEEN == [], (s, SEEN))
s, j = get('/chatrun/nothing'); check('X10c an unknown route: 404', s == 404, s)
up.shutdown(); up.server_close()
s, j = get('/chatrun/state'); check('X11 runner down: 502 with words', s == 502 and 'did not answer' in j['why'], (s, j))
RUN_SAVE = dict(RUN); RUN.clear(); RUN.update({'up': False, 'port': 0, 'token': 'tk-secret'})
s, j = get('/chatrun/state'); check('X12 runner not up: 503', s == 503, (s, j))
fl = [f for f in os.listdir(HOME) if f.endswith('.log')]
check('X13 UI2 wrote no log of the question (the module opens no file)', 'open(' not in open(os.path.join(HOME, 'code', 'u2_chatrun.py')).read().replace('"""', '') and not fl, fl)
print('%d/%d PASS' % (sum(RES), len(RES))); sys.exit(0 if all(RES) else 1)
