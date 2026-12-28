"""nc_l0_base.py (Live/news_class V1.2, LIVE4 31 Oct 2026; layer L0 of ARCHITECTURE.md): the names, times, paths and file primitives
every layer of the news classifier shares. No rule, no input, no state. The bodies are V1.1's, moved verbatim: the constants, sha16_bytes,
utc_day and day_start from news_class.py, write_whole from news_class_live.py (_whole), sha16 from adapters_v1.py, sha16_file from
gold_draw_v1.py (_sha16); FAMILY_CODE is V1.1's _FAM. New: the paths (one definition) and code_sha16 (ARCHITECTURE.md D2)."""
import calendar as _cal
import datetime as dt
import hashlib
import json
import os

US = 1_000_000
MIN_US = 60 * US
DAY_US = 86_400 * US
LABEL_KNOWN_AFTER_S = 3600

KINDS = ['delisting', 'listing', 'contract', 'maintenance', 'unlock', 'security', 'regulation', 'trade_policy', 'macro', 'partnership',
         'market', 'other']
KIND_GROUP = {'security': 1, 'listing': 2, 'delisting': 2, 'contract': 3, 'regulation': 4, 'trade_policy': 4, 'macro': 5}
CLASS_COLUMNS = ['item_id', 'row', 'coin', 'stream', 'kind', 'level', 'rule', 'match', 'quality', 'cluster_id', 'n_sources', 'spread_min',
                 'source', 'source_kind', 'family', 'trust', 'published_utc', 'known_at_utc', 'time_rule', 'first_poll_after_start', 'title',
                 'url', 'rules_sha', 'roster_sha']
INT_COLS = ('row', 'kind', 'n_sources', 'published_utc', 'known_at_utc', 'first_poll_after_start')
LIVE_FIELDS = ('cluster_id', 'coin', 'stream', 'kind', 'level', 'rule', 'title', 'url', 'source', 'trust', 'known_at_utc', 'n_sources',
               'spread_min')
NO_TITLE = 'NO_TITLE'
MARKET = 'MARKET'
FAMILY_CODE = {'GDELT': 'G', 'FEED': 'F'}

CODE_DIR = os.path.dirname(os.path.abspath(__file__))                         # code/: the classifier's own code and tables
HOME_DIR = os.path.dirname(CODE_DIR)
RULES_DEFAULT = os.path.join(CODE_DIR, 'RULES_NEWS_V2.tsv')
COINS_DEFAULT = os.path.join(CODE_DIR, 'COINS_NEWS_V1.tsv')
READER_HOME = os.path.join(HOME_DIR, 'tree', 'team', 'LAYERS', 'tools', 'news_reader_v3')         # LAYERS' news reader v3 (a copy)
FEED_READER_HOME = os.path.join(HOME_DIR, 'tree', 'team', 'LIVE4', 'homes', 'news_feed', 'code')  # news_feed V1.2's reader (a copy)


def sha16_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def sha16(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()[:16]


def sha16_file(p):
    with open(p, 'rb') as f:
        return sha16_bytes(f.read())


def code_sha16():
    """the identity of this code: sha256 over code/*.py (by name: the name, a NUL, the bytes, a NUL), first 16 hex. Written as
    MANIFEST.json code_sha16, now.json tool_sha and the history and gold receipts (V1.1 wrote each writing file's own sha16: D2)"""
    h = hashlib.sha256()
    for n in sorted(x for x in os.listdir(CODE_DIR) if x.endswith('.py')):
        with open(os.path.join(CODE_DIR, n), 'rb') as f:
            h.update(n.encode('utf-8') + b'\0' + f.read() + b'\0')
    return h.hexdigest()[:16]


def utc_day(t_us):
    return int(dt.datetime.fromtimestamp(t_us // US, dt.timezone.utc).strftime('%Y%m%d'))


def day_start(D):
    return _cal.timegm(dt.datetime.strptime(str(D), '%Y%m%d').timetuple()) * US


def write_whole(path, obj):
    """a file written whole: a text as it is, any other object as json (sorted keys); tmp, fsync, os.replace"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        if isinstance(obj, str):
            f.write(obj)
        else:
            json.dump(obj, f, sort_keys=True)
        f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path)
