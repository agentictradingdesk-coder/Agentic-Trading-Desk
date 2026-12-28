#!/usr/bin/env python3
"""uc_hook.py (UI_CHAT V1_3, UI seat): the PreToolUse guard claude runs before EVERY tool call of a chat turn. decide() is pure and is what the tests plant.
Reads allowed: the released tools (release_root), the data roots inside the day window, the chat's own work folder, the desk folders (desk_roots). Writes: the chat's own work folder and the desk folders,
never .git and never .claude/settings*. The day window holds in the desk folders too.
Bash: only the read commands and 'python3 -B <released .py>', no shell metacharacters, every path argument and every date argument checked. Anything else is refused.
Used as: python3 -B uc_hook.py <policy.json>  (stdin = claude's hook JSON, stdout = the decision). Any error means refuse."""
import json, os, re, shlex, sys

DATE = re.compile(r'(?<!\d)(20\d{2})[-_]?(0[1-9]|1[0-2])[-_]?(0[1-9]|[12]\d|3[01])(?!\d)')
BAD_NAME = re.compile(r'(^\.env|credential|secret|token|passw|\.pem$|\.key$|id_rsa|\.netrc|keychain)', re.I)
META = set(';&|><$`\\(){}\n\r*?[]~!')
READ_CMDS = {'ls', 'cat', 'head', 'tail', 'wc', 'file', 'stat'}


def _real(p, pol):
    p = os.path.expanduser(p) if p.startswith('~') else p
    if not os.path.isabs(p):
        p = os.path.join(pol['own_dir'], p)
    return os.path.realpath(p)


def _inside(p, root):
    root = os.path.realpath(root)
    return p == root or p.startswith(root.rstrip('/') + '/')


def days_in(text):
    return [a + b + c for a, b, c in DATE.findall(text)]


def _desk_why(real, root, write):
    """why a path inside a desk folder is refused ('' = allowed): never .git, never .claude/settings* for writing, the day window as everywhere"""
    parts = real[len(os.path.realpath(root)):].strip('/').split('/')
    if '.git' in parts:
        return 'the desk .git is off limits'
    if write and any(a == '.claude' and b.startswith('settings') for a, b in zip(parts, parts[1:])):
        return 'the claude settings are off limits'
    return ''


def path_ok(p, pol, write=False):
    """returns '' when allowed, else the reason"""
    if '\x00' in p:
        return 'NUL in path'
    real = _real(p, pol)
    if any(BAD_NAME.search(part) for part in real.split('/')):
        return 'credential-like name'
    if _inside(real, pol['own_dir']):
        return ''
    for r in pol.get('desk_roots', []):
        if _inside(real, r):
            bad = [d for d in days_in(real) if not (pol['day_from'] <= d <= pol['day_to'])]
            return _desk_why(real, r, write) or ('day outside the window %s' % bad[0] if bad else '')
    if write:
        return 'writes only go to the chat work folder and the desk folders'
    if _inside(real, pol['release_root']):
        return ''
    for r in pol['data_roots']:
        if _inside(real, r):
            bad = [d for d in days_in(real) if not (pol['day_from'] <= d <= pol['day_to'])]
            return 'day outside the window %s' % bad[0] if bad else ''
    return 'outside the allowed roots'


def _glob_prefix(pat):
    cut = len(pat)
    for ch in '*?[{':
        i = pat.find(ch)
        if i != -1:
            cut = min(cut, i)
    return pat[:cut] or '.'


def _bash(cmd, pol):
    if any(c in META for c in cmd):
        return 'shell metacharacter'
    try:
        argv = shlex.split(cmd)
    except ValueError:
        return 'unparsable command'
    if not argv:
        return 'empty command'
    bad = [d for d in days_in(cmd) if not (pol['day_from'] <= d <= pol['day_to'])]
    if bad:
        return 'day outside the window %s' % bad[0]
    head, rest = argv[0], argv[1:]
    if head == 'python3':
        if rest[:1] != ['-B'] or len(rest) < 2 or not rest[1].endswith('.py'):
            return 'python3 -B <released .py> only'
        why = path_ok(rest[1], pol)
        if why or not _inside(_real(rest[1], pol), pol['release_root']):
            return why or 'script is not a released tool'
        rest = rest[2:]
    elif head not in READ_CMDS:
        return 'command %r not allowed' % head
    for a in rest:
        if a.startswith('-') and '/' not in a:
            continue
        if '/' in a or a.startswith('.') or head == 'python3' and os.path.exists(a):
            why = path_ok(a, pol)
            if why:
                return '%s: %s' % (a, why)
    return ''


def decide(tool, inp, pol):
    """(allow, reason)"""
    if tool in ('Read', 'Edit', 'Write'):
        why = path_ok(inp.get('file_path', ''), pol, write=tool != 'Read')
    elif tool in ('Glob', 'Grep'):
        why = path_ok(inp.get('path') or pol['own_dir'], pol)
        pat = inp.get('pattern', '') if tool == 'Glob' else inp.get('glob', '') or ''
        if not why and pat:
            if '..' in pat.split('/'):
                why = 'parent step in pattern'
            elif os.path.isabs(pat):
                why = path_ok(_glob_prefix(pat), pol)
    elif tool == 'Bash':
        why = _bash(inp.get('command', ''), pol)
    else:
        why = 'tool %r not allowed' % tool
    return (not why, why or 'ok')


def main(pol_path):
    try:
        with open(pol_path) as f:
            pol = json.load(f)
        ev = json.load(sys.stdin)
        ok, why = decide(ev.get('tool_name', ''), ev.get('tool_input') or {}, pol)
    except Exception as e:                        # any error means refuse
        ok, why = False, 'guard error: %s' % type(e).__name__
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'allow' if ok else 'deny',
                                               'permissionDecisionReason': why}}))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
