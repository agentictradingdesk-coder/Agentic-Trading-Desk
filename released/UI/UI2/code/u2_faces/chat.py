#!/usr/bin/env python3
"""u2_faces/chat.py -- THE CHAT TAB (UI2 V2.45, UI seat, 4 Nov 2026; look approved 08:29Z). /chat/: where the chat runner is.
This face computes nothing and opens no data file: u2_readers/chat_state.py says whether the runner is up and gives its port and token; static/chat.js talks to the
runner itself (it streams, and this server is GET-only JSON). PAPER F258."""
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import u2_readers.chat_state as CS                               # noqa: E402

FACE_JS = '/static/chat.js'
SUB = 'Ask about the data. Read-only: released tools and the days of the data window only; nothing is changed, deleted or started.'


def chat(params):
    out = CS.answer()
    out.update({'title': 'Chat', '_face_js': FACE_JS, '_sub': SUB})
    return out


ROUTES = [('/chat/', chat)]
