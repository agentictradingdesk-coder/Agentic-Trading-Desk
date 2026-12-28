"""uc_events.py (UI_CHAT V1_3, UI seat): turns one stream-json line of claude into the few events the page draws. Pure. Unknown lines give no event.
Events: {k:'start'}, {k:'text',t}, {k:'tool',id,name,line}, {k:'tool_done',id,ok}, {k:'done',text,session}, {k:'error',t}."""
import json, re, shlex

LOGIN = re.compile(r'not logged in|/login|please log ?in', re.I)

SHOW = {'Read': 'file_path', 'Write': 'file_path', 'Edit': 'file_path', 'Glob': 'pattern', 'Grep': 'pattern', 'Bash': 'command'}
VERB = {'Read': 'Read', 'Write': 'Wrote', 'Edit': 'Edited', 'Glob': 'Looked for', 'Grep': 'Searched for', 'Bash': 'Ran'}


def tool_line(name, inp):
    v = str((inp or {}).get(SHOW.get(name, ''), ''))
    return ('%s %s' % (VERB.get(name, name), v))[:160].strip()


def friendly(text, claude):
    """a claude message that means 'not logged in' becomes the one thing the owner has to do; any other message stays as it is"""
    if LOGIN.search(text or ''):
        return 'Claude is not logged in on this Mac. Open Terminal, run: %s  then type /login and finish the sign-in (once).' % shlex.quote(claude)
    return text


def parse(line):
    try:
        o = json.loads(line)
    except ValueError:
        return []
    if not isinstance(o, dict):
        return []
    t = o.get('type')
    if t == 'system' and o.get('subtype') == 'init':
        return [{'k': 'start'}]
    if t == 'stream_event':
        d = (o.get('event') or {}).get('delta') or {}
        if d.get('type') == 'text_delta' and d.get('text'):
            return [{'k': 'text', 't': d['text']}]
        return []
    if t == 'assistant':
        return [{'k': 'tool', 'id': c.get('id', ''), 'name': c.get('name', ''), 'line': tool_line(c.get('name', ''), c.get('input'))}
                for c in (o.get('message') or {}).get('content') or [] if c.get('type') == 'tool_use']
    if t == 'user':
        return [{'k': 'tool_done', 'id': c.get('tool_use_id', ''), 'ok': not c.get('is_error')}
                for c in (o.get('message') or {}).get('content') or [] if isinstance(c, dict) and c.get('type') == 'tool_result']
    if t == 'result':
        if o.get('is_error'):
            return [{'k': 'error', 't': str(o.get('result') or o.get('subtype') or 'error')[:300]}]
        return [{'k': 'done', 'text': str(o.get('result') or ''), 'session': str(o.get('session_id') or '')}]
    return []
