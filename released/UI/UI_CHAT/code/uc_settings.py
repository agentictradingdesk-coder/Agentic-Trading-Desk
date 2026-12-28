"""uc_settings.py (UI_CHAT V1_3, UI seat): the ONLY place that reads settings/uc_settings.json. Machine paths live there and nowhere else (same rule as UI2).
Unknown keys, missing keys and wrong types are refused with the key named."""
import json, os

KEYS = {
    'claude_glob': str,        # where the bundled claude binary is; the newest match wins (the folder name changes per desktop version)
    'release_root': str,       # released tools and Skills the chat may read and run
    'data_roots': list,        # read-only data folders; every date in a path must lie inside the day window
    'desk_roots': list,        # desk folders the chat may read AND write (never .git, never .claude/settings*), e.g. Clean_repo_V2
    'plugin_dirs': list,       # plugin folders given to claude with --plugin-dir so the desk commands (/desk-setup, /new-alarm) exist
    'work_root': str,          # the chat's own folder on WDBLACK: chats, state and the only place it may write
    'port': int,               # the runner listens on 127.0.0.1:port
    'ui_origin': str,          # the one Origin allowed to call the runner
    'model': str,              # model alias given to claude
    'day_from': str,           # first allowed day, YYYYMMDD
    'day_to': str,             # last allowed day, YYYYMMDD
    'turn_max_s': int,         # a turn running longer than this is stopped
    'idle_s': int,             # the runner ends by itself when nobody asked for this long
    'recent_chats': int,       # how many chats the side bar lists
}


def load(path):
    with open(path) as f:
        s = json.load(f)
    for k in s:
        if k not in KEYS:
            raise ValueError('uc_settings: unknown key %r' % k)
    for k, t in KEYS.items():
        if k not in s:
            raise ValueError('uc_settings: missing key %r' % k)
        if not isinstance(s[k], t):
            raise ValueError('uc_settings: key %r must be %s' % (k, t.__name__))
    for k in ('day_from', 'day_to'):
        if len(s[k]) != 8 or not s[k].isdigit():
            raise ValueError('uc_settings: %s must be YYYYMMDD' % k)
    if s['day_from'] > s['day_to']:
        raise ValueError('uc_settings: day_from is after day_to')
    for k in ('claude_glob', 'release_root', 'work_root'):
        if not os.path.isabs(s[k]):
            raise ValueError('uc_settings: %s must be an absolute path' % k)
    for k in ('desk_roots', 'plugin_dirs'):
        for v in s[k]:
            if not isinstance(v, str) or not os.path.isabs(v):
                raise ValueError('uc_settings: %s entries must be absolute paths' % k)
    return s
