#!/usr/bin/env python3
"""smoke_ui2_v1.py (UI2 V2.0, UI seat 30 Oct 2026; TEST, NOT REVIEWED): asks a running UI2 server every page and API of the 4 menu tabs
(Dashboard, Day, Live, News with its Calendar) and judges each answer. Read-only on the server; writes only into <pages dir>.
  python3 -B bin/smoke_ui2_v1.py <base url> <live cache dir> <pages dir>     exit 0 = every check PASS, 3 = a check failed
Checks: every tab's page (the shell) 200 with UI2's html; every static file the 4 tabs load 200 and not empty; every API 200 with JSON and
no BREAK card (a face that threw); the Day tab on its newest day and on the day before with series; the Live tab's snapshot made (the
cache's latest.json written) and /api/livelayer/ answering from it; an old face (/api/e1/) refused 'no such face' (the release serves the
4 tabs only); the server still answering at the end."""
import json, os, sys, time, urllib.error, urllib.request

BASE, CACHE, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
RES = []


def ask(path, timeout=300):
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(BASE + path, timeout=timeout) as r:
            return r.status, r.read(), time.perf_counter() - t0
    except urllib.error.HTTPError as e:
        return e.code, e.read(), time.perf_counter() - t0


def check(name, ok, info=''):
    RES.append(ok); print('%s %s%s' % ('PASS' if ok else 'FAIL', name, ('  ' + info) if info else ''), flush=True)


def api(path, need=None):
    code, body, s = ask(path)
    try:
        p = json.loads(body)
    except ValueError:
        check('API %s' % path, False, 'http %s, not JSON (%d bytes)' % (code, len(body))); return None
    with open(os.path.join(OUT, 'api_%s.json' % path.strip('/').replace('/', '_').replace('?', '_').replace('&', '_').replace('=', '-')[:120]), 'wb') as f:
        f.write(body)
    c = p.get('card') if isinstance(p, dict) else None
    word = (c or {}).get('word') if isinstance(c, dict) else None
    bad = code != 200 or word == 'BREAK' or (need and not need(p))
    check('API %s' % path, not bad, 'http %s, %.2f s, %d bytes, card %s' % (code, s, len(body), (c or {}).get('show', 'none') if isinstance(c, dict) else c))
    return p


for page in ('/', '/day/', '/live/', '/news/', '/dashboard/', '/livemetrics/', '/crew/', '/project/'):
    code, body, s = ask(page)
    check('PAGE %s' % page, code == 200 and b'UI2' in body and b'/static/u2.js' in body, 'http %s, %d bytes' % (code, len(body)))
for f in ('u2.js', 'u2.css', 'u2chart.js', 'dayone.js', 'news.js', 'dashboard.js', 'intel_v9.html', 'intel_v10.html', 'calendar.js', 'livelayer.js', 'livemetrics.js', 'crew.js', 'crewfloor.js', 'dashfloor.js', 'project.js', 'teamphoto.js', 'livenow.js',
          'lightweight-charts-5.2.1.standalone.production.js'):
    code, body, s = ask('/static/' + f)
    check('STATIC %s' % f, code == 200 and len(body) > 100, 'http %s, %d bytes' % (code, len(body)))

dash = api('/api/dashboard/', lambda p: isinstance(p, dict) and p.get('_face_js') == '/static/dashboard.js')
day = api('/api/day/?coin=BTC', lambda p: p.get('mode') == 'L0B' and p.get('day') and len(p.get('series') or []) > 0)
if day:
    days = [d['day'] for d in (day.get('days') or {}).get('v') or []]
    if len(days) > 1:
        api('/api/day/?day=%s&coin=ETH' % days[-2], lambda p: p.get('day') == days[-2] and not p.get('card'))
        api('/api/day/?day=%s&coin=BTC&part=parts' % days[-2], lambda p: p.get('mode') == 'L0B_PARTS')
    sid = ((day.get('series') or [{}])[0]).get('id')
    if sid:
        api('/api/day/?day=%s&coin=BTC&part=series&m=%s' % (day['day'], sid), lambda p: p.get('mode') == 'L0B_SERIES' and len(p.get('series') or []) == 1)
api('/api/live/', lambda p: isinstance(p, dict))
api('/api/livelayer/', lambda p: isinstance(p, dict))
api('/api/livelayerfast/', lambda p: isinstance(p, dict))
api('/api/livelayerseries/?coin=BTC', lambda p: isinstance(p, dict))
api('/api/news/', lambda p: isinstance(p, dict) and p.get('_face_js') == '/static/news.js')
api('/api/calendar/', lambda p: isinstance(p, dict))
api('/api/livemetrics/', lambda p: 'codes' in p and p.get('_face_js') == '/static/livemetrics.js')
api('/api/livemetrics/?code=B1.S01', lambda p: 'coins' in p)
api('/api/livemetrics/?code=D2.S01&store=inputs', lambda p: 'inputs' in p)
api('/api/live/?coin=BTC&part=series&m=NEW.C1%3AS01', lambda p: p.get('mode') == 'L0B_SERIES' or (p.get('card') or {}).get('word') == 'NOT_YET')   # a fresh smoke server's Live cache may not be made yet
api('/api/livenow/?coin=BTC', lambda p: 'coin_rows' in p or (p.get('card') or {}).get('word') == 'NOT_YET')
api('/api/crew/', lambda p: p.get('_face_js') == '/static/crew.js' and ('open' in p or 'card' in p))
api('/api/project/', lambda p: p.get('_face_js') == '/static/project.js' and ('members' in p or 'card' in p))   # V2.76 The Project
latest = os.path.join(CACHE, 'latest.json')
for i in range(80):                                  # the Live tab's snapshot: started by the first ask and by the server's 60 s thread
    if os.path.isfile(latest):
        break
    time.sleep(1.5)
check('LIVE snapshot written', os.path.isfile(latest), latest)
api('/api/livelayer/', lambda p: isinstance(p, dict) and not p.get('err'))
code, body, s = ask('/api/e1/')
check('OLD FACE /api/e1/ refused', code == 404 and b'no such face' in body, 'http %s: %s' % (code, body[:60]))
code, body, s = ask('/')
check('SERVER alive at the end', code == 200)
print('SMOKE %s: %d of %d checks' % ('PASS' if all(RES) else 'FAIL', sum(RES), len(RES)))
sys.exit(0 if all(RES) else 3)
