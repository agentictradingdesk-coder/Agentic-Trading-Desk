#!/usr/bin/env python3
"""u2_faces/crew.py -- THE CREW TAB (UI2 V2.55, Scribe, 8 Dec 2026).
/crew/   the open tasks, the tasks closed today (gone at the end of the owner's day), the messages between the agents (newest first)
This face opens no file itself and computes nothing: u2_readers/crew.py reads the crew tick's feed; static/crew.js draws it. PAPER F258."""
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import u2_readers.crew as CREW                                    # noqa: E402

FACE_JS = '/static/crew.js'
SUB = ('The agents\' tasks as a board, and their messages to each other. A closed task stays in Done today until the end of the day, then '
       'it is gone. Read from the crew board, written every minute; hover a card for its source.')   # V2.56: the board


def crew(params):
    out = CREW.load()
    out.update({'title': 'KanBan', '_face_js': FACE_JS, '_sub': SUB})
    return out


ROUTES = [('/crew/', crew)]
