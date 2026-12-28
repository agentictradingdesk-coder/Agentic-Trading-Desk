"""lw_l1_settings.py (Live/live_watch V1.1.3, layer L1): THE ONE SETTINGS FILE and its loader.

The settings file is KEY=VALUE lines ('#' lines and empty lines skipped), read as text: nothing is expanded or executed, an unknown
key is refused. It is the only place where a machine path, an allowed root, a service label or a freshness bar is written (the same
file is read by live_watch.sh). Lists: entries separated by ';', fields of one entry by '|', roots of a list by ':'.
Input: the settings path. Output: a Settings object. Refusal: SettingsError (live_watch.sh and lw_l5_main exit 2, nothing written)."""
import os
import re

KEYS = ('PYTHON', 'FAST', 'BOARD', 'NOTIFY', 'RESTART_AFTER', 'OUT', 'STATE', 'QUEUE', 'SERVICES', 'LIVE_AREA', 'RELEASE_ROOT', 'RELEASE_RE', 'OWN_SETTINGS_DIRS', 'ALLOW_LIVE',
        'ALLOW_SYSTEM', 'TEMP_ROOTS', 'FIRMLINK', 'NAMED_ROOTS', 'ENV_NOTE', 'WATCH_PREFIX', 'DAEMON_DIR', 'FRESH', 'STALE',
        'STALE_WINDOW_S', 'BAND_CODES', 'BAND_LOG', 'BAND_RE', 'BAND_DUE_H', 'BAND_STATUS_MAX_S', 'CMD_TIMEOUT_S', 'RUN_BUDGET_S',
        'DENY_KEYS', 'OWN_OUTPUTS')
REQUIRED = ('OUT', 'STATE', 'SERVICES', 'LIVE_AREA', 'RELEASE_ROOT', 'RELEASE_RE', 'ALLOW_LIVE', 'ALLOW_SYSTEM', 'FRESH', 'BAND_LOG',
            'BAND_RE', 'DAEMON_DIR')
KINDS = ('keep', 'periodic')                      # keep = KeepAlive (a pid must exist); periodic = runs and exits (no pid is fine)
DOMAINS = ('gui', 'system')
FRESH_KINDS = ('tsv_dir', 'mtime', 'tick_dir', 'sealed_dir')
LINE = re.compile(r'^([A-Z_][A-Z0-9_]*)=(.*)$')
KEY_NAME = re.compile(r'[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)*')


class SettingsError(Exception):
    """the settings file is refused; the message names the line or the key"""


class Service(object):
    """one SERVICES entry: a launchd label pattern ('*' = any text), the Live tool it belongs to, its domain and kind"""
    def __init__(self, pattern, tool, domain, kind):
        self.pattern, self.tool, self.domain, self.kind = pattern, tool, domain, kind

    def matches(self, label):
        return label_match(self.pattern, label)


class Fresh(object):
    """one FRESH entry: what is measured (name), how (kind), where (path) and its bars in seconds"""
    def __init__(self, name, kind, path, amber_s, red_s):
        self.name, self.kind, self.path, self.amber_s, self.red_s = name, kind, path, amber_s, red_s


class Settings(object):
    def __init__(self, path, raw):
        self.path, self.raw = path, raw
        self.python = raw.get('PYTHON', '')
        self.out, self.state, self.queue = raw['OUT'], raw['STATE'], raw.get('QUEUE', '')
        self.live_area, self.release_root = raw['LIVE_AREA'].rstrip('/'), raw['RELEASE_ROOT'].rstrip('/')
        self.release_re = raw['RELEASE_RE']
        try:
            re.compile(self.release_re)
        except re.error as e:
            raise SettingsError('RELEASE_RE is not a regular expression: %s' % e)
        self.own_settings_dirs = roots(raw.get('OWN_SETTINGS_DIRS', ''), relative=True)
        self.allow_live, self.allow_system = roots(raw['ALLOW_LIVE']), roots(raw['ALLOW_SYSTEM'])
        self.temp_roots = roots(raw.get('TEMP_ROOTS', ''))
        fl = roots(raw.get('FIRMLINK', ''))
        if len(fl) > 1 or fl == ['/']:
            raise SettingsError('FIRMLINK is one absolute folder (the macOS data volume prefix), not %r' % raw.get('FIRMLINK'))
        self.firmlink = fl[0] if fl else ''
        self.named_roots = named(raw.get('NAMED_ROOTS', ''))
        self.env_note = env_notes(raw.get('ENV_NOTE', ''))
        self.deny_keys = deny_keys(raw.get('DENY_KEYS', ''))
        self.own_outputs = own_outputs(raw.get('OWN_OUTPUTS', ''))
        self.watch_prefix = raw.get('WATCH_PREFIX', '')
        self.daemon_dir = raw['DAEMON_DIR']
        self.services = services(raw['SERVICES'])
        self.fresh = freshes(raw['FRESH'])
        self.stale = stales(raw.get('STALE', ''))
        self.stale_window_s = number(raw.get('STALE_WINDOW_S', '600'), 'STALE_WINDOW_S')
        self.band_codes = [c.strip() for c in raw.get('BAND_CODES', '').split(':') if c.strip()]
        self.band_log, self.band_re = raw['BAND_LOG'], raw['BAND_RE']
        try:
            re.compile(self.band_re)
        except re.error as e:
            raise SettingsError('BAND_RE is not a regular expression: %s' % e)
        if re.compile(self.band_re).groups != 1:
            raise SettingsError('BAND_RE must hold exactly one group (the table day YYYYMMDD)')
        self.band_due_h = number(raw.get('BAND_DUE_H', '3'), 'BAND_DUE_H')
        if not 0 <= self.band_due_h <= 24:
            raise SettingsError('want 0 <= BAND_DUE_H <= 24')
        self.band_status_max_s = number(raw.get('BAND_STATUS_MAX_S', '300'), 'BAND_STATUS_MAX_S')
        self.run_budget_s = number(raw.get('RUN_BUDGET_S', '60'), 'RUN_BUDGET_S')
        self.cmd_timeout_s = number(raw.get('CMD_TIMEOUT_S', '30'), 'CMD_TIMEOUT_S')


def number(text, key):
    try:
        return float(text)
    except ValueError:
        raise SettingsError('%s is not a number: %r' % (key, text))


def roots(text, relative=False):
    """'a:b:c' -> ['a', 'b', 'c']; each absolute (or, relative=True, a plain folder name); '/' alone is allowed (exact match only)"""
    out = []
    for r in [x.strip() for x in text.split(':') if x.strip()]:
        if relative:
            if r.startswith('/') or '..' in r:
                raise SettingsError('OWN_SETTINGS_DIRS entries are folder names inside the tool folder: %r' % r)
        elif not r.startswith('/'):
            raise SettingsError('a root is not absolute: %r' % r)
        out.append(r if r == '/' else r.rstrip('/'))
    return out


def named(text):
    """'name|/root;name|/root' -> [(name, root)]: names given to roots that are NOT allowed (the reason shown on a RED line)"""
    out = []
    for e in [x.strip() for x in text.split(';') if x.strip()]:
        f = e.split('|')
        if len(f) != 2 or not f[1].startswith('/'):
            raise SettingsError('NAMED_ROOTS entry is not name|/root: %r' % e)
        out.append((f[0], f[1].rstrip('/')))
    return out


def env_notes(text):
    """'label pattern|KEY;...' -> [(pattern, KEY)]: environment values that are SAID (NOTE), not judged (HOME of every service, the
    disks feed health reports on); every other environment value is judged as a path"""
    out = []
    for e in [x.strip() for x in text.split(';') if x.strip()]:
        f = e.split('|')
        if len(f) != 2 or not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', f[1]):
            raise SettingsError('ENV_NOTE entry is not labelpattern|KEY: %r' % e)
        out.append((f[0], f[1]))
    return out


def deny_keys(text):
    """'tool|key;...' -> [(tool, key)]: V1.1.3 (LIVE4 03:45Z 7 Nov). A settings key of that Live tool that holds the tool's DENY list
    (paths the tool refuses at start, e.g. live_layer's outside_roots, ll_l1_inputs.py): its paths are not reads, so they are said
    (one NOTE line with their count), not judged. Only that tool, only that key (key, key[i]); never a path the service opens."""
    out = []
    for e in [x.strip() for x in text.split(';') if x.strip()]:
        f = e.split('|')
        if len(f) != 2 or not f[0] or not KEY_NAME.fullmatch(f[1]):
            raise SettingsError('DENY_KEYS entry is not tool|key: %r' % e)
        out.append((f[0], f[1]))
    return out


def own_outputs(text):
    """'labelpattern|/folder|decision;...' -> [(pattern, folder, decision)]: V1.1.3. A service's OWN output folder outside the live
    stores, allowed only for the labels of the pattern and only that folder (and what is inside it), with the decision that made it
    its own (feed availability lane: D-IN3, Live/feed ARCHITECTURE 5.5). Never '/', never without a decision."""
    out = []
    for e in [x.strip() for x in text.split(';') if x.strip()]:
        f = e.split('|')
        if len(f) != 3 or not f[0] or not f[1].startswith('/') or f[1].rstrip('/') == '' or not f[2].strip():
            raise SettingsError('OWN_OUTPUTS entry is not labelpattern|/folder|decision: %r' % e)
        out.append((f[0], f[1].rstrip('/'), f[2].strip()))
    return out


def stales(text):
    """'name|/export folder;...' -> [(name, folder)]: the exports whose stale rows are counted over STALE_WINDOW_S"""
    out = []
    for e in [x.strip() for x in text.split(';') if x.strip()]:
        f = e.split('|')
        if len(f) != 2 or not f[1].startswith('/'):
            raise SettingsError('STALE entry is not name|/folder: %r' % e)
        out.append((f[0], f[1]))
    return out


def label_match(pattern, label):
    """a label pattern ('*' = any text) against a launchd label"""
    return re.fullmatch(re.escape(pattern).replace(r'\*', '.*'), label) is not None


def services(text):
    out = []
    for e in [x.strip() for x in text.split(';') if x.strip()]:
        f = e.split('|')
        if len(f) != 4:
            raise SettingsError('SERVICES entry is not pattern|tool|domain|kind: %r' % e)
        if f[2] not in DOMAINS or f[3] not in KINDS:
            raise SettingsError('SERVICES entry %r: domain in %s, kind in %s' % (e, DOMAINS, KINDS))
        out.append(Service(*f))
    if not out:
        raise SettingsError('SERVICES is empty')
    return out


def freshes(text):
    out = []
    for e in [x.strip() for x in text.split(';') if x.strip()]:
        f = e.split('|')
        if len(f) != 5 or f[1] not in FRESH_KINDS or not f[2].startswith('/'):
            raise SettingsError('FRESH entry is not name|kind|/path|amber_s|red_s (kind in %s): %r' % (FRESH_KINDS, e))
        a, r = number(f[3], 'FRESH amber_s'), number(f[4], 'FRESH red_s')
        if not 0 < a <= r:
            raise SettingsError('FRESH entry %r: want 0 < amber_s <= red_s' % e)
        out.append(Fresh(f[0], f[1], f[2], a, r))
    return out


def read_raw(path):
    """KEY=VALUE lines -> dict; refuses a line that is not KEY=VALUE, an unknown key, a key twice"""
    if not os.path.isfile(path):
        raise SettingsError('settings file not found: %s' % path)
    raw = {}
    with open(path, encoding='utf-8') as f:
        lines = f.read().splitlines()
    for i, line in enumerate(lines, 1):
        line = line.rstrip('\n')
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        m = LINE.match(line)
        if not m:
            raise SettingsError('line %d is not KEY=VALUE: %r' % (i, line))
        k, v = m.groups()
        if k not in KEYS:
            raise SettingsError('line %d: unknown key %s' % (i, k))
        if k in raw:
            raise SettingsError('line %d: key %s twice' % (i, k))
        raw[k] = v
    for k in REQUIRED:
        if not raw.get(k):
            raise SettingsError('key %s is missing or empty' % k)
    return raw


def load(path):
    return Settings(os.path.abspath(path), read_raw(path))
