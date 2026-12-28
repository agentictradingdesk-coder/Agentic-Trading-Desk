#!/usr/bin/env python3
"""u2_chatrun.py (UI2 V2.46, UI seat, 4 Nov 2026). Hands the Chat tab's calls to the
chat runner (UI_CHAT) on THIS address: the built-in browser can reach the UI's own port only, never the runner's. UI2 stays GET-only: a send arrives as a GET and is passed
on to the runner as the POST it is there. It computes nothing and keeps nothing.
  /chatrun/state  /chatrun/chats  /chatrun/chat/<id>  /chatrun/events/<id>?since=n (a stream)  /chatrun/send?chat=<id or empty>&text=...  /chatrun/stop/<id>
Doors, all of them: (1) the header X-UC-Token must be the runner's token (a page gets it from /api/chat/; another site cannot read that answer and cannot set a header without
a pre-flight, which this server never grants); (2) Host must be this server's own; (3) a request marked cross-site by the browser (Sec-Fetch-Site) or carrying a foreign Origin is
refused; (4) the question text is limited. This path is not in the API log: no question and no token is ever written anywhere by UI2.
route() is pure (decides and maps, no network); handle() does the call and the copying. Python stdlib only."""
import hmac
import http.client
import json
import re
from urllib.parse import parse_qs

MAX_TEXT = 8000
CHAT_ID = re.compile(r'^c\d{14}[0-9a-f]{4}$')


def _no(code, why):
    return {'refuse': code, 'why': why}


def route(path, query, headers, runner, own_port):
    """-> {'method','path','body'} for the runner, or {'refuse': http code, 'why': words}. headers: lower-case keys; runner: {'up','port','token'} or None."""
    if not runner or not runner.get('up'):
        return _no(503, 'The chat runner is not up yet.')
    if headers.get('host', '') not in ('127.0.0.1:%d' % own_port, 'localhost:%d' % own_port):
        return _no(403, 'Wrong Host.')
    site = headers.get('sec-fetch-site', '')
    if site and site not in ('same-origin', 'none'):
        return _no(403, 'Cross-site request.')
    org = headers.get('origin', '')
    if org and org not in ('http://127.0.0.1:%d' % own_port, 'http://localhost:%d' % own_port):
        return _no(403, 'Foreign Origin.')
    if not hmac.compare_digest(str(headers.get('x-uc-token', '')), str(runner.get('token', ''))):
        return _no(403, 'Token missing or wrong.')
    q = {k: v[0] for k, v in parse_qs(query, keep_blank_values=True).items()}
    parts = [x for x in path.split('/') if x][1:]                              # after 'chatrun'
    if parts == ['state'] or parts == ['chats']:
        return {'method': 'GET', 'path': '/' + parts[0], 'body': None}
    if len(parts) == 2 and parts[0] in ('chat', 'events', 'stop') and CHAT_ID.match(parts[1]):
        if parts[0] == 'stop':
            return {'method': 'POST', 'path': '/stop/' + parts[1], 'body': {}}
        if parts[0] == 'events':
            since = q.get('since', '0')
            return {'method': 'GET', 'path': '/events/%s?since=%d' % (parts[1], int(since) if since.isdigit() else 0), 'body': None}
        return {'method': 'GET', 'path': '/chat/' + parts[1], 'body': None}
    if parts == ['send']:
        text, chat = q.get('text', ''), q.get('chat', '')
        if len(text) > MAX_TEXT:
            return _no(413, 'The question is longer than %d characters.' % MAX_TEXT)
        if chat and not CHAT_ID.match(chat):
            return _no(404, 'No such chat.')
        return {'method': 'POST', 'path': '/send', 'body': {'chat': chat, 'text': text}}
    return _no(404, 'No such chat route.')


def _reply(h, code, obj):
    b = json.dumps(dict(obj, ok=False) if code != 200 else obj).encode()
    h.send_response(code); h.send_header('Content-Type', 'application/json'); h.send_header('Content-Length', str(len(b)))
    h.send_header('Cache-Control', 'no-store'); h.end_headers(); h.wfile.write(b)


def handle(h, u, runner_now):
    """h: the request handler, u: the parsed URL, runner_now(): the reader's answer ({'runner': {...}} or an absence)."""
    own = h.server.server_address[1]
    ans = runner_now() or {}
    run = ans.get('runner')
    hd = {k.lower(): v for k, v in h.headers.items()}
    r = route(u.path, u.query, hd, run, own)
    if 'refuse' in r:
        return _reply(h, r['refuse'], {'why': r['why']})
    try:
        c = http.client.HTTPConnection('127.0.0.1', int(run['port']), timeout=900)
        c.request(r['method'], r['path'], body=json.dumps(r['body']) if r['body'] is not None else None,
                  headers={'X-UC-Token': run['token'], 'Origin': 'http://127.0.0.1:%d' % own, 'Content-Type': 'application/json'})
        resp = c.getresponse()
    except (OSError, http.client.HTTPException) as ex:
        return _reply(h, 502, {'why': 'The chat runner did not answer (%s).' % type(ex).__name__})
    h.send_response(resp.status); h.send_header('Content-Type', resp.getheader('Content-Type', 'application/json'))
    h.send_header('Cache-Control', 'no-store'); h.end_headers()
    try:
        while True:
            b = resp.read1(8192) if hasattr(resp, 'read1') else resp.read(8192)
            if not b:
                break
            h.wfile.write(b); h.wfile.flush()
    except (OSError, http.client.HTTPException):
        pass                                                                    # the page left, or the runner ended: the saved chat is read again by the page
    finally:
        c.close()
