#!/usr/bin/env python3
"""u2_faces/news.py -- THE NEWS TAB (UI, 23 Oct 2026; coordinator 15:02Z: the news panel and the Macro and Crypto calendar tabs first).
THE CONTRACT IS LIVE5's ARCH_NEWS_CLASS_V2 section 5: the UI reads ONLY the live news process's two files, written whole by it:
  <state>/now.json       {written_utc, tool_sha, rules_sha, roster_day, shadow, feed_health, live: [...], more: [...]}
  <state>/calendar.json  {macro: [...], crypto: [...]}  (the last 7 days and the next 30)
and never calls a news source. <state> = env U2_NEWS_STATE, else the production folder _feed_ssd/news_class_v1/state.
Shown as stored: a row's kind is the classifier's index into news_class.KINDS (its own list, copied below with its source); P1 and P2 as
the classifier set them (the live list is already the attention budget of section 4c, made by the classifier); "shadow": true = no sound;
a now.json older than 3 min = NEWS DOWN. Nothing is computed but the file's age. READ ONLY. PAPER F258."""
import json
import os
import time

STATE = os.environ.get('U2_NEWS_STATE', '')             # the settings (UI2 TOOL V2: no machine path in code)
KINDS = ['delisting', 'listing', 'contract', 'maintenance', 'unlock', 'security', 'regulation', 'trade_policy', 'macro', 'partnership',
         'market', 'other']          # = team/RESEARCH/tools/news_class/news_class.py KINDS (23 Oct 2026); a kind outside it is shown by its number
DOWN_S = 180
SUB = ('News as it happens, and the calendars. Live news shows the newest 400 stories, one line each, newest first (P1 alert, P2 mark, '
       'P3 the rest). The macro calendar holds the market-moving releases (FOMC, CPI, jobs, PCE ...), the crypto calendar the CME and Deribit '
       'expiries and the coin notices of Binance and Bybit (delistings, contract closes, network upgrades; unlocks are not fed yet). '
       'It reads the news process\'s own files only, every 10 s.')   # V2.85 (9 Dec 2026; was V2.70)


def _read(name):
    p = os.path.join(STATE, name)
    try:
        st = os.stat(p)
        with open(p, 'rb') as f:
            return json.loads(f.read()), p, st.st_mtime
    except FileNotFoundError:
        return None, p, None
    except (OSError, ValueError) as ex:
        return {'_error': '%s: %s' % (type(ex).__name__, ex)}, p, None


NEWS_CLASS = os.environ.get('U2_NEWS_CLASS', '')
_KW = {}


def kinds():
    """THE ONE SOURCE (TEST1 note 15:45:14Z): news_class.py's own KINDS list, read as a literal from the file (ast, never imported or run),
    again when the file changes; the copy above only when the file cannot be read"""
    import ast
    try:
        st = os.stat(NEWS_CLASS)
    except OSError:
        return KINDS
    key = (st.st_mtime_ns, st.st_size)
    if _KW.get('key') != key:
        got = KINDS
        try:
            for node in ast.parse(open(NEWS_CLASS).read()).body:
                if isinstance(node, ast.Assign) and any(getattr(t, 'id', '') == 'KINDS' for t in node.targets):
                    got = list(ast.literal_eval(node.value)); break
        except (OSError, SyntaxError, ValueError):
            got = KINDS
        _KW.clear(); _KW.update(key=key, v=got)
    return _KW['v']


def _kind(k):
    try:
        return kinds()[int(k)]
    except (ValueError, TypeError, IndexError):
        return str(k)


def news(params):
    out = {'title': 'News', '_face_js': '/static/news.js', '_sub': SUB, 'state_dir': STATE, 'now_us': int(time.time() * 1e6)}
    now, p1, m1 = _read('now.json')
    cal, p2, m2 = _read('calendar.json')
    if now is None:
        out['news'] = {'word': 'NOT_RUNNING', 'why': 'the live news process has not written %s yet: it is not installed or not started' % p1,
                       'read_from': p1}
    elif '_error' in now:
        out['news'] = {'word': 'BREAK', 'why': now['_error'], 'read_from': p1}
    else:
        w = now.get('written_utc')
        age = (time.time() - w / 1e6) if w else None
        for lst in ('live', 'more'):
            for r in now.get(lst) or []:
                r['kind_word'] = _kind(r.get('kind'))
        out['news'] = {'read_from': p1, 'written_utc': w, 'age_s': None if age is None else round(age, 1),
                       'down': age is None or age > DOWN_S, 'shadow': bool(now.get('shadow')), 'tool_sha': now.get('tool_sha'),
                       'rules_sha': now.get('rules_sha'), 'roster_day': now.get('roster_day'), 'live': now.get('live') or [],
                       'more': now.get('more') or [], 'health': now.get('feed_health') or {}}
    if cal is None:
        out['calendar'] = {'word': 'NOT_RUNNING', 'why': 'no %s yet' % p2, 'read_from': p2}
    elif '_error' in cal:
        out['calendar'] = {'word': 'BREAK', 'why': cal['_error'], 'read_from': p2}
    else:
        out['calendar'] = {'read_from': p2, 'age_s': None if m2 is None else round(time.time() - m2, 1),
                           'macro': cal.get('macro') or [], 'crypto': cal.get('crypto') or []}
    if params.get('v') and params.get('v') == '%s|%s' % ((out['news'] or {}).get('written_utc'), m2):
        return {'title': 'News', 'same': True, 'news_age_s': (out['news'] or {}).get('age_s'), 'down': (out['news'] or {}).get('down')}
    out['v'] = '%s|%s' % ((out['news'] or {}).get('written_utc'), m2)
    return out


ROUTES = [('/news/', news)]
