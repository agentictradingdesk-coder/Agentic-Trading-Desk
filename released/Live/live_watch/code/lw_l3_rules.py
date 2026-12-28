"""lw_l3_rules.py (Live/live_watch V1.1.3, layer L3): THE RULES, pure functions (no file, no clock, no command: every input is a value,
'now' is given in seconds UTC). One rule per check, one definition per quantity:
  classify_path   which kind of place a path is, and its level (independence, check 1)
  independence    every path of a service, each judged in all its forms (as written, as real): the worst form counts
  deny_key        a settings key that holds the tool's deny list (DENY_KEYS): its paths are said, not judged (V1.1.3)
  freshness       the age of the newest output of a tool against its two bars (check 2)
  stale_rule : the band values are 'the only values stale': any other code with stale rows is AMBER (check 2b)
  band_rule       the live layer's band table day against the clock (check 3)
  restart         a service's pid, launchd runs and last exit against the previous run (check 4)
  exit_code       the run's exit: 0 GREEN, 1 AMBER, 2 RED
A finding is a dict: level, check, subject, cls, path, source, detail."""
import calendar
import re
import time

from lw_l1_settings import label_match

LEVELS = ('GREEN', 'NOTE', 'AMBER', 'RED')       # NOTE = said, not judged (counts as GREEN for the exit code)
RANK = {'GREEN': 0, 'NOTE': 0, 'AMBER': 1, 'RED': 2}
WORST = {'GREEN': 0, 'NOTE': 1, 'AMBER': 2, 'RED': 3}


def finding(level, check, subject, detail, cls='', path='', source=''):
    return {'level': level, 'check': check, 'subject': subject, 'cls': cls, 'path': path, 'source': source, 'detail': detail}


def exit_code(findings):
    return max([RANK[f['level']] for f in findings] or [0])


# ---------------------------------------------------------------- time (one definition each)
def day_of(now_s):
    """the UTC day YYYYMMDD of a time in seconds"""
    return time.strftime('%Y%m%d', time.gmtime(now_s))


def days_back(now_s, n=2):
    """[today, yesterday, ...] as YYYYMMDD, n days, newest first"""
    return [day_of(now_s - 86400 * i) for i in range(n)]


def day_start(day):
    """YYYYMMDD -> its 00:00:00Z in seconds"""
    return calendar.timegm(time.strptime(day, '%Y%m%d'))


def iso_s(text):
    """'2026-11-06T18:44:00Z' -> seconds UTC"""
    return calendar.timegm(time.strptime(text, '%Y-%m-%dT%H:%M:%SZ'))


def iso(t):
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t))


def status_s(line, now_s):
    """the time of a 'STATUS HH:MM:SSZ ...' line in seconds: today's clock time, or yesterday's when that would be after now"""
    m = re.match(r'STATUS (\d\d):(\d\d):(\d\d)Z', line or '')
    if not m:
        return None
    h, mi, s = (int(x) for x in m.groups())
    t = day_start(day_of(now_s)) + h * 3600 + mi * 60 + s
    return t - 86400 if t > now_s + 60 else t


# ---------------------------------------------------------------- check 1: independence
def under(path, root):
    """path is root or inside it (whole folder names: /a/lab_days is not inside /a/lab)"""
    if root == '/':
        return path == '/'
    return path == root or path.startswith(root + '/')


def tool_release(paths, tool, live_area, release_re, is_release):
    """the release a service runs from: the first absolute path of its arguments inside <live_area>/<tool>/<NAME>/ where NAME has
    the area's release form (RELEASE_RE, e.g. LIVE_FEED_V1_8_2) and is_release(NAME) (the folder holds a RELEASE_*.json) -> NAME or
    None. A 'current' pointer, a work folder or launchd/ is never a release."""
    pre = live_area + '/' + tool + '/'
    for p in paths:
        if p.startswith(pre) and '/' in p[len(pre):]:
            rel = p[len(pre):].split('/')[0]
            if re.fullmatch(release_re, rel) and is_release(rel):
                return rel
    return None


def classify_path(path, tool, release, s, label=''):
    """(level, cls, reason) of one ABSOLUTE, normalised path (lw_l2_readers.path_forms) a service opened or names. s: Settings.
    GREEN: the service's own release folder, its tool's own settings folders, its own output folder (OWN_OUTPUTS: only for the labels
    of its pattern, only that folder; V1.1.3), a live store, the system. NOTE (said, not judged): a shared temp folder (TEMP_ROOTS).
    Anything else is RED, with the most precise reason found."""
    la, rr = s.live_area, s.release_root
    own = la + '/' + tool
    if release and under(path, own + '/' + release):
        return 'GREEN', 'OWN_RELEASE', 'inside its own release %s' % release
    for d in s.own_settings_dirs:
        if under(path, own + '/' + d):
            return 'GREEN', 'OWN_SETTINGS', 'its tool\'s own %s/ folder' % d
    for pat, r, why in s.own_outputs:
        if label and label_match(pat, label) and under(path, r):
            return 'GREEN', 'OWN_OUTPUT', 'its own output folder %s (%s)' % (r, why)
    for r in s.allow_live:
        if under(path, r):
            return 'GREEN', 'LIVE_STORE', 'live store %s' % r
    for r in s.allow_system:
        if under(path, r):
            return 'GREEN', 'SYSTEM', 'system %s' % r
    for r in s.temp_roots:
        if under(path, r):
            return 'NOTE', 'TEMP', 'shared temp folder %s (said, not judged)' % r
    if under(path, own):
        rest = path[len(own) + 1:].split('/')[0]
        if rest.startswith('current'):
            return 'RED', 'OWN_CURRENT', 'its tool\'s current pointer, not its release folder (PROTOCOL_LIVE_V1 s11)'
        return 'RED', 'OWN_OTHER_RELEASE', 'another folder of its tool (%s), not the release it runs (%s)' % (rest, release)
    if under(path, rr):
        parts = path[len(rr) + 1:].split('/')
        area, other = parts[0], parts[1] if len(parts) > 1 else ''
        where = '%s/%s' % (area, other)
        if area == 'Daily_Build':
            return 'RED', 'DAILY_BUILD', 'a Daily_Build release (%s)' % where
        if len(parts) > 2 and parts[2].startswith('current'):
            return 'RED', 'OTHER_CURRENT', 'another tool\'s current (%s)' % where
        return 'RED', 'OTHER_RELEASE', 'another tool\'s release folder (%s)' % where
    best = None
    for name, r in s.named_roots:
        if under(path, r) and (best is None or len(r) > len(best[1])):
            best = (name, r)
    if best:
        return 'RED', best[0].upper(), '%s (%s)' % (best[0], best[1])
    return 'RED', 'OUTSIDE', 'not an allowed root'


def deny_key(tool, key, deny):
    """a settings key (as settings_paths names it: key, key[i] of a JSON list, or an .env KEY) that holds the DENY list of this tool
    (DENY_KEYS): the paths in it are what the tool refuses, not what it reads (V1.1.3)"""
    return any(t == tool and re.fullmatch(re.escape(k) + r'(\[\d+\])*', key) for t, k in deny)


def env_noted(label, key, env_note):
    """an environment key whose value is said (NOTE), not judged, for this label (ENV_NOTE)"""
    return any(k == key and label_match(pat, label) for pat, k in env_note)


def independence(label, tool, release, facts, s, said=()):
    """facts: [(source, raw, forms)], forms = [(kind, absolute path)] from lw_l2_readers.path_forms. Each distinct path (by its
    written form) is judged in every form; the worst form counts (a link or '..' cannot make an outside path GREEN). -> one RED per
    distinct outside path, one NOTE for what is said and not judged (temp folders, ENV_NOTE values), one summary line."""
    out, seen, notes, n = [], set(), list(said), 0
    for source, raw, forms in facts:
        key = forms[0][1]
        if key in seen:
            continue
        seen.add(key)
        n += 1
        judged = [(classify_path(p, tool, release, s, label), kind, p) for kind, p in forms]
        (level, cls, reason), kind, p = max(judged, key=lambda j: WORST[j[0][0]])
        if level == 'NOTE':
            notes.append('%s (%s)' % (p, source))
        elif level != 'GREEN':
            extra = '' if raw == p else '; written %s' % raw
            if kind == 'real':
                extra += '; real path of %s' % forms[0][1]
            out.append(finding(level, 'independence', label, reason + extra, cls, p, source))
    if release is None:
        out.append(finding('RED', 'independence', label, 'its arguments name no release folder of %s under %s' % (
            tool, s.live_area), 'NO_RELEASE'))
    if notes:
        out.append(finding('NOTE', 'independence', label, 'said, not judged: ' + '; '.join(notes), 'SAID'))
    outside = len([f for f in out if f['path']])
    out.append(finding('RED' if any(f['level'] == 'RED' for f in out) else 'GREEN', 'independence', label,
                       '%s %s: %d paths seen now, %d outside' % (tool, release or '(no release)', n, outside), 'SUMMARY'))
    return out


def release_note(label, tool, release, current):
    """a service running a release other than its tool's current pointer: NOTE (helps a switch), else None"""
    if release and current and release != current:
        return finding('NOTE', 'independence', label, 'runs %s, %s/current is %s' % (release, tool, current), 'NOT_CURRENT')
    return None


def unwatched(labels, prefix, services):
    """labels with the watch prefix that match no SERVICES pattern: one NOTE (a new live service cannot run unwatched), else None"""
    if not prefix:
        return None
    left = sorted(l for l in labels if l.startswith(prefix) and not any(sv.matches(l) for sv in services))
    if not left:
        return None
    return finding('NOTE', 'restart', 'unwatched', '%d labels with prefix %s match no SERVICES pattern: %s' % (
        len(left), prefix, ', '.join(left)), 'UNWATCHED')


def watch_slow(budget_s, left_labels):
    return finding('AMBER', 'restart', 'live_watch', 'WATCH_SLOW: the run budget %d s was spent; not judged: %s' % (
        budget_s, ', '.join(left_labels) or '(freshness and band checks)'), 'WATCH_SLOW')


# ---------------------------------------------------------------- check 2: freshness
def freshness(name, newest_s, now_s, amber_s, red_s, what, path='', note=''):
    """the age now - newest_s against the bars: <= amber_s GREEN, <= red_s AMBER, else RED; no newest value at all is RED"""
    if newest_s is None:
        return finding('RED', 'freshness', name, 'NO OUTPUT: %s not found%s' % (what, (': ' + note) if note else ''), 'NO_OUTPUT', path)
    age = now_s - newest_s
    level = 'GREEN' if age <= amber_s else 'AMBER' if age <= red_s else 'RED'
    return finding(level, 'freshness', name, '%s %s, age %d s (AMBER over %d s, RED over %d s)%s' % (
        what, iso(newest_s), age, amber_s, red_s, ('; ' + note) if note else ''), 'AGE', path)


def sealed_end_s(hour):
    """YYYYMMDDHH -> the end of that hour in seconds (a sealed hour is fresh from the moment it ends)"""
    return calendar.timegm(time.strptime(hour, '%Y%m%d%H')) + 3600


def is_band(code, band_codes):
    return any(code == b or (b.endswith('.') and code.startswith(b)) for b in band_codes)


def stale_rule(name, counts, window_s, band_codes, path='', empty=None):
    """: 'it is fine to use an older table until the next one is available. But those should be the only values
    stale for a few hours' (PLAN_LIVE_247 s1.4: every other value fresh every step). counts: {code: [stale rows with a value, rows,
    stale rows without a value]} of the last window_s; empty: {code: {reason: rows}} of the stale rows without a value. A stale VALUE
    is a stale row whose value is a number (LIVE4 20:1xZ: the producers also mark an empty THIN_FEED or TRADES_HOLE row stale, as in
    research; that is no stale value). A code that is not a band code (BAND_CODES) with a stale value: AMBER, the codes named; band
    codes: NOTE (judged by the band table day, band_rule); stale rows without a value: NOTE, by code and reason."""
    other = sorted((c, v) for c, v in counts.items() if v[0] and not is_band(c, band_codes))
    band = sorted((c, v) for c, v in counts.items() if v[0] and is_band(c, band_codes))
    hollow = sorted((c, v) for c, v in counts.items() if len(v) > 2 and v[2])
    rows = sum(v[1] for v in counts.values())
    out = []
    if not rows:
        return [finding('NOTE', 'stale', name, 'no row in the last %d s (see its freshness line)' % window_s, 'NO_ROWS', path)]
    if other:
        txt = ', '.join('%s %d/%d' % (c, v[0], v[1]) for c, v in other[:15]) + (' +%d codes' % (len(other) - 15) if len(other) > 15 else '')
        out.append(finding('AMBER', 'stale', name, '%d codes other than the band codes have stale values in the last %d s '
                           '(stale rows with a value/rows): %s' % (len(other), window_s, txt), 'STALE_CODES', path))
    if band:
        out.append(finding('NOTE', 'stale', name, 'band codes with stale values (judged by the band table day): %s' % ', '.join(
            '%s %d/%d' % (c, v[0], v[1]) for c, v in band[:15]), 'STALE_BAND', path))
    if hollow:
        def why(c):
            r = (empty or {}).get(c, {})
            return ', '.join('%s %d' % (k or 'no reason in the export', r[k]) for k in sorted(r, key=lambda k: (-r[k], k)))
        out.append(finding('NOTE', 'stale', name, '%d codes have stale rows without a value (an empty row the producer marks stale, '
                           'not a stale value), last %d s: %s' % (len(hollow), window_s, '; '.join(
                               '%s %d (%s)' % (c, v[2], why(c)) for c, v in hollow[:15]) + (' +%d codes' % (len(hollow) - 15) if len(hollow) > 15 else '')),
                           'STALE_EMPTY', path))
    if not other:
        out.append(finding('GREEN', 'stale', name, 'no stale value outside the band codes in the last %d s (%d rows)' % (window_s, rows),
                           'NO_STALE', path))
    return out


# ---------------------------------------------------------------- check 3: the band table
def band_rule(status_line, table_re, now_s, due_h, status_max_s):
    """band_table_day = the UTC data day the live layer's band table was built from (so on day T the newest possible is T-1).
    'it is fine to use an older table until the next one is available. But those should be the only values stale
    for a few hours'; PLAN_LIVE_247 s1.4 and LIVE4's decision (review R1): the previous table at most until due_h (03:00Z). On day T:
    T-1 GREEN; T-2 GREEN before due_h, RED from due_h; older RED; T or later RED (no table is built from a day not ended).
    -> [findings]: the table day, and an AMBER when the STATUS line itself is older than status_max_s."""
    if status_line is None:
        return [finding('AMBER', 'band_table', 'live_layer', 'no STATUS line in the live layer log', 'NO_STATUS')]
    out = []
    st = status_s(status_line, now_s)
    if st is not None and now_s - st > status_max_s:
        out.append(finding('AMBER', 'band_table', 'live_layer', 'the newest STATUS line is %d s old (over %d s): its table day may '
                           'be old' % (now_s - st, status_max_s), 'STATUS_OLD'))
    m = re.search(table_re, status_line)
    if not m:
        out.append(finding('NOTE', 'band_table', 'live_layer', 'NOT YET MEASURED: the STATUS line holds no band_table_day '
                           '(the live layer edition does not print it yet)', 'NOT_MEASURED'))
        return out
    table, today = m.group(1), day_of(now_s)
    hour = (now_s - day_start(today)) / 3600.0
    y1, y2 = day_of(now_s - 86400), day_of(now_s - 2 * 86400)
    if table >= today:
        out.append(finding('RED', 'band_table', 'live_layer', 'band_table_day %s is today or later (%s): a table is built from an '
                           'ended day' % (table, today), 'FUTURE'))
        return out
    if table == y1 or (table == y2 and hour < due_h):
        level = 'GREEN'
    else:
        level = 'RED'
    out.append(finding(level, 'band_table', 'live_layer', 'band_table_day %s, now %s %02d:%02dZ (%s needed; %s allowed only before '
                       '%02d:00Z)' % (table, today, int(hour), int(hour * 60) % 60, y1, y2, due_h), 'TABLE_DAY'))
    return out


# ---------------------------------------------------------------- check 4: restarts
def restart(label, kind, cur, prev):
    """cur, prev: {pid, runs, last_exit} (prev None on the first run). keep: no pid RED; a new pid or more runs than last time
    AMBER; a last exit other than 0 AMBER when first seen (first run, or runs changed). periodic: a last exit other than 0 AMBER."""
    pid, runs, ex = cur.get('pid'), cur.get('runs'), cur.get('last_exit', '')
    clean = ex in ('0', '(never exited)', '')
    detail = 'pid %s, runs %s, last exit %s' % (pid if pid else '-', runs if runs is not None else '?', ex or '?')
    if kind == 'periodic':
        return finding('GREEN' if clean else 'AMBER', 'restart', label, ('periodic: ' + detail), 'PERIODIC')
    if not pid:
        return finding('RED', 'restart', label, 'NOT RUNNING: ' + detail, 'NOT_RUNNING')
    if prev is None:
        return finding('GREEN' if clean else 'AMBER', 'restart', label, 'FIRST RUN (no previous pid): ' + detail, 'FIRST')
    moved = []
    if prev.get('pid') != pid:
        moved.append('pid %s -> %s' % (prev.get('pid'), pid))
    if prev.get('runs') is not None and runs is not None and runs != prev.get('runs'):
        moved.append('runs %s -> %s' % (prev.get('runs'), runs))
    if moved:
        return finding('AMBER', 'restart', label, 'RESTARTED (%s): %s' % ('; '.join(moved), detail), 'RESTARTED')
    return finding('GREEN', 'restart', label, 'same process: ' + detail, 'SAME')


def loaded(service_pattern, tool, labels):
    """a SERVICES pattern with no loaded launchd label is RED (the service is gone); else None"""
    if labels:
        return None
    return finding('RED', 'restart', service_pattern, 'NOT LOADED: no launchd label matches (tool %s)' % tool, 'NOT_LOADED')


def nongreen_key(findings):
    """the set of what is not GREEN (level, check, subject, cls, path), as one sorted text: a run whose key differs from the last
    run's keeps its report and RAW (changes/)"""
    return '\n'.join(sorted('%s|%s|%s|%s|%s' % (f['level'], f['check'], f['subject'], f['cls'], f['path'])
                            for f in findings if f['level'] in ('AMBER', 'RED')))
