#!/usr/bin/env python3
"""u2_readers/crew.py -- UI2's reader of the crew board's feed (UI2 V2.55, Scribe, 8 Dec 2026).
THE FILE: <U2_CREW_FEED>/crew.json, written whole each minute by the crew tick (AI_Trading_Team tools/crew/board.py feed(), TESTLAB):
  {drawn, zone, day, rule, tasks: [{agent, state, what, since, from, source, times?, step_since?}], messages: [{time, from, to, subject, id}], counts}
The feed already holds only the open tasks and the tasks closed on the owner's day (gone the next day): this reader keeps them as stored, splits
them open / closed by their state word and says the file's age. Nothing else is computed. READ ONLY. PAPER F258."""
import json
import os
import time

from u2_readers.common import absent

OPEN_STATES = ('needs you', 'blocked', 'case', 'working', 'waiting')
CLOSED_STATES = ('failed', 'done')
OLD_S = 180                     # the feed is written every minute: 3 minutes without a new one = the crew tick is behind


def path():
    return os.path.join(os.environ.get('U2_CREW_FEED', ''), 'crew.json')


def load(now=None):
    now = time.time() if now is None else now
    p = path()
    out = {'read_from': p}
    if not os.environ.get('U2_CREW_FEED'):
        out['card'] = absent('ABSENT', 'the setting U2_CREW_FEED is not in this machine\'s settings file', p)
        return out
    try:
        st = os.stat(p)
        with open(p, encoding='utf-8') as f:
            d = json.load(f)
    except FileNotFoundError:
        out['card'] = absent('NOT_YET', 'the crew tick has not written its feed yet', p)
        return out
    except (OSError, ValueError) as ex:
        out['card'] = absent('BREAK', '%s: %s' % (type(ex).__name__, ex), p)
        return out
    if not isinstance(d, dict) or not isinstance(d.get('tasks'), list) or not isinstance(d.get('messages'), list):
        out['card'] = absent('BREAK', 'the feed has no tasks or messages list', p)
        return out
    tasks = [t for t in d['tasks'] if isinstance(t, dict)]
    out.update({'drawn': d.get('drawn'), 'zone': d.get('zone'), 'day': d.get('day'), 'rule': d.get('rule'),
                'age_s': round(now - st.st_mtime, 1), 'old': (now - st.st_mtime) > OLD_S,
                'open': [t for t in tasks if t.get('state') in OPEN_STATES],
                'closed': [t for t in tasks if t.get('state') in CLOSED_STATES],
                'other': [t for t in tasks if t.get('state') not in OPEN_STATES + CLOSED_STATES],
                'messages': [m for m in d['messages'] if isinstance(m, dict)],
                'messages_hours': d.get('messages_hours'),          # V2.95: the feed's message window in hours, when it says it
                'counts': d.get('counts') or {}})
    return out
