#!/usr/bin/env python3
"""fake_claude.py (UI_CHAT tests): stands in for claude. Prints stream-json like claude -p does. The PROMPT decides what it does:
NOLOGIN -> error result; SLOW -> waits (for the stop test); HOOK <Tool> <json> -> runs the hook command from the --settings file exactly as claude would and says what it decided;
FLAGS -> says which session flag it got; anything else -> a short answer with one tool step."""
import json, os, re, subprocess, sys, time

a = sys.argv[1:]
prompt = a[a.index('--') + 1] if '--' in a else ''
def out(o): print(json.dumps(o), flush=True)
sid = a[a.index('--session-id') + 1] if '--session-id' in a else a[a.index('--resume') + 1]
if not re.match(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$', sid):  # the real claude refuses any other session id
    sys.stderr.write('Error: Invalid session ID. Must be a valid UUID.\n'); sys.exit(1)
marks = os.path.join(os.path.dirname(a[a.index('--settings') + 1]), 'fake_sessions'); os.makedirs(marks, exist_ok=True)
if '--session-id' in a and os.path.exists(os.path.join(marks, sid)):                  # the real claude remembers a session id once it was used, even by a failed turn
    sys.stderr.write('Error: Session ID %s is already in use.\n' % sid); sys.exit(1)
open(os.path.join(marks, sid), 'w').close()
out({'type': 'system', 'subtype': 'init', 'session_id': sid})
if prompt == 'NOLOGIN':
    out({'type': 'result', 'subtype': 'success', 'is_error': True, 'result': 'Not logged in · Please run /login', 'session_id': sid}); sys.exit(1)
if prompt == 'NOLOGIN_ERR':
    sys.stderr.write('Not logged in · Please run /login\n'); sys.exit(1)
if prompt == 'CRASH':
    sys.stderr.write('something\nboom happened\n'); sys.exit(2)
if prompt == 'SLOW':
    time.sleep(30)
if prompt.startswith('HOOK '):
    _, tool, js = prompt.split(' ', 2)
    cmd = json.load(open(a[a.index('--settings') + 1]))['hooks']['PreToolUse'][0]['hooks'][0]['command']
    r = subprocess.run(cmd, shell=True, input=json.dumps({'tool_name': tool, 'tool_input': json.loads(js)}), capture_output=True, text=True)
    d = json.loads(r.stdout)['hookSpecificOutput']['permissionDecision']
    out({'type': 'result', 'subtype': 'success', 'is_error': False, 'result': d, 'session_id': sid}); sys.exit(0)
if prompt == 'FLAGS':
    out({'type': 'result', 'subtype': 'success', 'is_error': False, 'result': ('resume' if '--resume' in a else 'new') + ' tools=' + a[a.index('--tools') + 1], 'session_id': sid}); sys.exit(0)
out({'type': 'stream_event', 'event': {'type': 'content_block_delta', 'delta': {'type': 'text_delta', 'text': 'Hel'}}})
out({'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'id': 't1', 'name': 'Read', 'input': {'file_path': '/x/y.md'}}]}})
out({'type': 'user', 'message': {'content': [{'type': 'tool_result', 'tool_use_id': 't1', 'is_error': False}]}})
out({'type': 'stream_event', 'event': {'type': 'content_block_delta', 'delta': {'type': 'text_delta', 'text': 'lo'}}})
out({'type': 'result', 'subtype': 'success', 'is_error': False, 'result': 'Hello', 'session_id': sid})
