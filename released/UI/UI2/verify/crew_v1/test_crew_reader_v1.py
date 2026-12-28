#!/usr/bin/env python3
"""test_crew_reader_v1.py (UI2 V2.55, Scribe, 8 Dec 2026): the Crew tab's reader u2_readers/crew.py on planted feeds, seconds.
 C1 no setting = ABSENT card  C2 no file = NOT_YET  C3 broken JSON = BREAK  C4 no tasks list = BREAK
 C5 open / closed split by the state word, as stored, order kept; an unknown state goes to "other", never dropped
 C6 messages kept as stored, newest first as written  C7 age and old (over 180 s)  C8 the face /crew/ answers with its page script
USE: python3 -B test_crew_reader_v1.py <home>     exit 0 = all PASS"""
import json, os, sys, tempfile, time
HOME = sys.argv[1]
sys.path.insert(0, os.path.join(HOME, 'code'))
import u2_readers.crew as C
RES = []
def check(name, ok, info=''):
    RES.append(bool(ok)); print('%s %s%s' % ('PASS' if ok else 'FAIL', name, ' ' + str(info) if not ok else ''))
W = tempfile.mkdtemp(prefix='crew_v1_')
os.environ.pop('U2_CREW_FEED', None)
check('C1 no setting: ABSENT', C.load()['card']['word'] == 'ABSENT')
os.environ['U2_CREW_FEED'] = W
check('C2 no file: NOT_YET', C.load()['card']['word'] == 'NOT_YET')
P = os.path.join(W, 'crew.json')
open(P, 'w').write('{"tasks": [')
check('C3 broken: BREAK', C.load()['card']['word'] == 'BREAK')
open(P, 'w').write('{"messages": []}')
check('C4 no tasks: BREAK', C.load()['card']['word'] == 'BREAK')
tasks = [{'agent': 'owner', 'state': 'needs you', 'what': 'a', 'since': '2026-12-08T10:00:00Z'},
         {'agent': 'tester', 'state': 'working', 'what': 'b', 'since': '2026-12-08T11:00:00Z'},
         {'agent': 'scribe', 'state': 'done', 'what': 'c', 'since': '2026-12-08T09:00:00Z'},
         {'agent': 'baker', 'state': 'failed', 'what': 'd', 'since': ''},
         {'agent': 'x', 'state': 'odd', 'what': 'e', 'since': ''},
         {'agent': 'lab owner', 'state': 'case', 'what': 'f', 'since': ''}]
msgs = [{'time': '2026-12-08T12:00:00Z', 'from': 'A', 'to': 'B', 'subject': 's2', 'id': '2'}, {'time': '2026-12-08T11:00:00Z', 'from': 'B', 'to': 'A', 'subject': 's1', 'id': '1'}]
json.dump({'drawn': '2026-12-08T12:00:01Z', 'zone': 'Europe/Berlin', 'day': '2026-12-08', 'tasks': tasks, 'messages': msgs, 'counts': {'done': 1}}, open(P, 'w'))
a = C.load()
check('C5 split', [t['what'] for t in a['open']] == ['a', 'b', 'f'] and [t['what'] for t in a['closed']] == ['c', 'd'] and [t['what'] for t in a['other']] == ['e'], a)
check('C6 messages as stored', a['messages'] == msgs and a['zone'] == 'Europe/Berlin' and a['counts'] == {'done': 1})
os.utime(P, (time.time() - 600, time.time() - 600))
b = C.load()
check('C7 age and old', b['old'] and 590 < b['age_s'] < 700 and not a['old'], (a['age_s'], b['age_s']))
import u2_faces.crew as F
f = F.crew({})
check('C8 the face', f['_face_js'] == '/static/crew.js' and f['title'] == 'KanBan' and len(f['open']) == 3 and F.ROUTES[0][0] == '/crew/')
print('%d of %d PASS' % (sum(RES), len(RES)))
sys.exit(0 if all(RES) else 3)
