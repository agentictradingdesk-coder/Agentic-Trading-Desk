#!/usr/bin/env python3
"""u2_faces/project.py -- THE PROJECT TAB (UI2 V2.76, Scribe, 8 Dec 2026; the page's later sections wait for his structure: "inspiration from the book on how to work with agents
build a crew, lab tools").
/project/   what the project is about, then Meet the crew: the floor (static/crewfloor.js, drawn from the crew board's feed) and one card per
member from its own page. This face opens no file itself and computes nothing: u2_readers/project.py reads the member pages,
u2_readers/crew.py the board's feed for the floor; static/project.js draws them. PAPER F258."""
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import u2_readers.project as PROJECT                               # noqa: E402
import u2_readers.crew as CREW                                     # noqa: E402

FACE_JS = '/static/project.js'
SUB = 'What the project is about, and the crew that runs it: a team photo, then each member from its own page.'   # V2.78: the floor is back on the KanBan


def project(params):
    out = PROJECT.load()
    out.update({'title': 'The Project', '_face_js': FACE_JS, '_sub': SUB, 'crew': CREW.load()})
    return out


ROUTES = [('/project/', project)]
