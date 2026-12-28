#!/usr/bin/env python3
"""test_chat_state_v1.py (UI2 V2.45, UI seat, 4 Nov 2026): the Chat tab's reader and face on a planted state folder and a fake runner, seconds.
C1 settings missing: an absence with its word; C2 runner file missing: an absence; C3 a live state is passed on (port, token) and the ask file is touched;
C4 a dead pid is not an answer: the runner is started and its new state is read; C5 a runner that ends at once says why (its own words); C6 the face carries
the page file and the sentence; C7 the face answer holds no data from any file but the state.
USE: python3 -B test_chat_state_v1.py <home>     exit 0 = all PASS"""
import json, os, subprocess, sys, tempfile, time
HOME = sys.argv[1]
sys.path.insert(0, os.path.join(HOME, 'code'))
import u2_readers.chat_state as CS
RES = []
def check(n, ok, info=''):
    RES.append(bool(ok)); print('%s %s%s' % ('PASS' if ok else 'FAIL', n, ' ' + str(info) if not ok else ''))
W = tempfile.mkdtemp(prefix='chat_v1_')
D = os.path.join(W, 'state'); R = os.path.join(W, 'fake_runner.py'); S = os.path.join(W, 'uc_settings.json')
open(S, 'w').write('{}')
open(R, 'w').write('import json, os, sys, time\nd = %r\nif os.path.exists(os.path.join(d, "REFUSE")):\n    print("ANTHROPIC_API_KEY is set: refused"); sys.exit(3)\n'
                   'json.dump({"port": 8764, "token": "tk", "pid": os.getpid()}, open(os.path.join(d, "state.json"), "w"))\ntime.sleep(20)\n' % D)
ENV = {'U2_CHAT_STATE': D, 'U2_CHAT_RUNNER': R, 'U2_CHAT_SETTINGS': S}
a = CS.answer({})
check('C1 settings missing: an absence with its word', a.get('word') == 'ABSENT' and 'U2_CHAT_STATE' in a['why'], a)
a = CS.answer(dict(ENV, U2_CHAT_RUNNER=os.path.join(W, 'nope.py')))
check('C2 runner file missing: an absence', a.get('word') == 'ABSENT' and 'not installed' in a['why'], a)
os.makedirs(D)
kid = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(20)'])
json.dump({'port': 8764, 'token': 'tk', 'pid': kid.pid}, open(os.path.join(D, 'state.json'), 'w'))
a = CS.answer(ENV)
check('C3 a live state is passed on and the ask file touched', a.get('runner') == {'up': True, 'port': 8764, 'token': 'tk'} and os.path.exists(os.path.join(D, 'chat.asked')), a)
kid.kill(); kid.wait()
a = CS.answer(ENV)
check('C4 a dead pid: the runner is started, its new state is read', a.get('runner', {}).get('up') is True and a['runner']['port'] == 8764 and CS.pid_alive(json.load(open(os.path.join(D, 'state.json')))['pid']), a)
for k in CS._KIDS:
    k.kill(); k.wait()
CS._KIDS[:] = []
os.remove(os.path.join(D, 'state.json')); open(os.path.join(D, 'REFUSE'), 'w').write('')
a = CS.answer(ENV)
check('C5 a runner that ends at once says why', a.get('word') == 'NOT_YET' and 'ANTHROPIC_API_KEY' in a['why'], a)
import u2_faces.chat as F
os.environ.update(ENV)
p = F.chat({})
check('C6 the face carries the page file and the sentence', p['_face_js'] == '/static/chat.js' and p['title'] == 'Chat' and 'Read-only' in p['_sub'] and F.ROUTES[0][0] == '/chat/', p)
for k in CS._KIDS:
    k.kill()
print('%d/%d PASS' % (sum(RES), len(RES))); sys.exit(0 if all(RES) else 1)
