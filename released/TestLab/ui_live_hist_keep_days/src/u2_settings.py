#!/usr/bin/env python3
"""u2_settings.py -- THE ONE SETTINGS LOADER of UI2 (UI seat, 28 Oct 2026). Loads settings/ui2_settings.json (or the file named by U2_SETTINGS), checks it
puts every path into os.environ as its U2_* key BEFORE any face is imported, so every module reads its place from one file.
Rules: only the keys listed in KEYS (an unknown or a missing key refuses by name); every path absolute; a U2_* value already in the
environment wins (test jobs point a copy at planted folders); nothing is created, read or written here. Refusal = SettingsRefused."""
import json
import os

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # .../team/UI2
DEFAULT = os.path.join(HOME, 'settings', 'ui2_settings.json')
KEYS = ('U2_FORENSICS_ROOT', 'U2_LAB3_CODE', 'U2_LAB_DAYS', 'U2_LAB_DAYS_LIVE', 'U2_INTEL_DAYS', 'U2_NEWS_STATE', 'U2_NEWS_CLASS',
        'U2_FEED_ROOT', 'U2_FEED_CODE', 'U2_LIVE_DIR', 'U2_LIVE_CODE', 'U2_LIVE_SETTINGS', 'U2_LIVE_STATE', 'U2_LIVE_CACHE',
        'U2_API_LOG_DIR', 'U2_DAYTAB_PICKS', 'U2_PRODUCER_WORDS')
# UI2 V2.0 (30 Oct 2026: a portable released tool, ui2_settings.json the one settings file per machine):
# HOME_KEYS name CODE or the home's own tables: their value may be relative, then it is inside this home (tree/, tree_old/, settings/), so
# the same file works wherever the home is installed. Every other key is DATA on this machine and must be absolute.
HOME_KEYS = ('U2_LAB3_CODE', 'U2_NEWS_CLASS', 'U2_FEED_CODE', 'U2_LIVE_DIR', 'U2_LIVE_CODE', 'U2_DAYTAB_PICKS', 'U2_PRODUCER_WORDS',
             'U2_OLD_CODE_ROOT', 'U2_LIVE_CLASSPATH', 'U2_PAPER_TRACK_TEST', 'U2_LIVE_CTX_NAMES')
# Next edition (test lab, ui_live_hist_keep_days): the UTC days the live keeper keeps of ui2_live_hist, counting today (a whole number, at
# least 2; missing or wrong = 2, read by u2_livehist.py). A wrong value of this one key never stops the server (see load).
HIST_KEEP = 'U2_HIST_KEEP_DAYS'
# OPTIONAL keys a file may hold (a code that misses one keeps its old behaviour): U2_OLD_CODE_ROOT the old tree's code copied into the
# home; U2_LIVE_CLASSPATH the live layer's class folders inside the home (colon list); U2_DISKS the disks the dashboard shows
# ('name=path,...'); U2_FACES the faces the server loads (comma list; ui2.sh sets the 4 tabs' faces).
# V2.47: U2_TRIM_KEEP_DAYS the days the live keeper keeps of ui2_live_hist/_old and of the Live cache (a whole number; absent = no trim).
# V2.118: U2_BUILT_MARKS the nightly build's BUILT_<D>.ok markers (the Day page offers a day only once it is built).
# V2.55: U2_CREW_FEED the folder of the crew board's feed crew.json (the Crew tab).
# V2.32: U2_LIVE_EXPORT the live layer's plain export, U2_PAPER_TRACK the paper trading track, U2_PAPER_TRACK_TEST the home's TEST copy of it.
OPTIONAL = ('U2_BUILT_MARKS', 'U2_OLD_CODE_ROOT', 'U2_LIVE_CLASSPATH', 'U2_FACES', 'U2_DISKS', 'U2_LIVE_EXPORT', 'U2_LIVE_EXPORT_MORE', 'U2_LIVE_INPUTS', 'U2_LIVE_COIN', 'U2_LIVE_CTXM', 'U2_LIVE_CTX_NAMES', 'U2_LIVE_HIST', 'U2_PAPER_TRACK', 'U2_PAPER_TRACK_TEST', 'U2_CHAT_STATE', 'U2_CHAT_RUNNER', 'U2_CHAT_SETTINGS', 'U2_TRIM_KEEP_DAYS', HIST_KEEP, 'U2_CREW_FEED', 'U2_SEATS')   # V2.76: U2_SEATS the crew members' homes (The Project tab)


def home_path(k, v):
    """a HOME_KEYS value: relative = inside this home (each part of a colon list)"""
    return ':'.join(p if os.path.isabs(p) else os.path.normpath(os.path.join(HOME, p)) for p in v.split(':') if p)


class SettingsRefused(Exception):
    pass


def load(path=None, environ=None):
    """Read, check and apply the settings; returns {key: (value, 'env' or 'file')}."""
    environ = os.environ if environ is None else environ
    path = path or environ.get('U2_SETTINGS') or DEFAULT
    try:
        with open(path) as f:
            s = json.load(f)
    except (OSError, ValueError) as ex:
        raise SettingsRefused('SETTINGS_UNREADABLE %s: %s' % (path, ex)) from ex
    paths = s.get('paths') if isinstance(s, dict) else None
    if not isinstance(paths, dict):
        raise SettingsRefused('SETTINGS_NO_PATHS %s' % path)
    unknown = sorted(set(paths) - set(KEYS) - set(OPTIONAL))
    missing = sorted(set(KEYS) - set(paths))
    if unknown:
        raise SettingsRefused('SETTINGS_UNKNOWN_KEY %s' % ', '.join(unknown))
    if missing:
        raise SettingsRefused('SETTINGS_MISSING_KEY %s' % ', '.join(missing))
    keep = paths.pop(HIST_KEEP, None)
    if type(keep) is int:                                              # a bare JSON whole number (true and false are not one)
        keep = str(keep)
    if isinstance(keep, str) and keep:                                 # anything else is left out, so the keeper uses 2
        paths[HIST_KEEP] = keep
    for k, v in paths.items():
        if not isinstance(v, str) or not v:
            raise SettingsRefused('SETTINGS_NOT_ABSOLUTE %s=%r' % (k, v))
        if k in HOME_KEYS:
            paths[k] = home_path(k, v)
        elif k not in OPTIONAL and not os.path.isabs(v):
            raise SettingsRefused('SETTINGS_NOT_ABSOLUTE %s=%r' % (k, v))
    used = {}
    for k in KEYS:
        if environ.get(k):
            used[k] = (environ[k], 'env')
        else:
            environ[k] = paths[k]
            used[k] = (paths[k], 'file')
    for k in OPTIONAL:
        if environ.get(k):
            used[k] = (environ[k], 'env')
        elif k in paths:
            environ[k] = paths[k]
            used[k] = (paths[k], 'file')
    environ['U2_SETTINGS_FILE'] = os.path.abspath(path)
    return used


USED = None


def apply_once():
    global USED
    if USED is None:
        USED = load()
    return USED
