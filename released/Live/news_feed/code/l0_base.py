"""l0_base.py (news_feed V1.2, LIVE4 31 Oct 2026): LAYER 0, the base every layer may use: the item schema, the design constants, the
layout of the files under the feed's root, and the file primitives (sha16, files written whole). No machine path, no network, no clock.
Nothing here imports another module of the tool.
Design: ARCHITECTURE.md (template ARCHITECTURE_TEMPLATE_V1); behaviour = news_feed V1.1 (RELEASE_LIVE_NEWS_FEED_V1_1.json 08356a556b85ff69)."""
import datetime
import hashlib
import json
import os
import re

# ------------------------------------------------------------------ units and clock
US = 1_000_000
DAY_US = 86_400 * US
HOUR_US = 3_600 * US
UTC = datetime.timezone.utc

# ------------------------------------------------------------------ the item schema (THE INTERFACE to tool 2, NEWS_ITEM_V1)
ITEM_COLUMNS = ['item_id', 'source', 'source_kind', 'trust', 'published_utc', 'published_conf', 'known_at_utc', 'first_poll_after_start',
                'title', 'url', 'symbols', 'body_hint']
KINDS = ('venue', 'list_diff', 'policy', 'desk')
TRUSTS = ('A', 'B', 'C')
CONFS = ('PUBLISHER', 'DATE_ONLY', 'NONE')

# ------------------------------------------------------------------ design rules (ARCH_NEWS_FEED_V2 04636f0807a4b7f9)
SEEN_DAYS = 14                     # sec 4: ids of the last 14 days read back; older at first sight = OLD (was news_core_v2.SEEN_DAYS)
FAILS_RED = 3                      # sec 6: RED after 3 failed polls in a row (was news_core_v2.FAILS_RED)
BODY_HINT = 300                    # sec 5: body_hint = the first 300 characters of the summary
BACKOFF_MAX_S = 1800               # sec 2: backoff on 429 or 5xx, doubling up to 30 min
BACKOFF_CODES = (429, 500, 502, 503, 504)
BACKOFF_STEPS_MAX = 8
TRACKING = re.compile(r'^(utm_.*|ref|fbclid)$', re.I)


class SealError(Exception):
    """a day that cannot be sealed: a segment that does not load whole, an id twice, or a written file that does not read back"""


# ------------------------------------------------------------------ the layout under the feed's root (one definition of every place)
def day_dir_name(D):
    return 'day=%d' % int(D)


def live_dir(root, D):
    return os.path.join(root, 'live', day_dir_name(D))


def sealed_dir(root, D):
    return os.path.join(root, 'sealed', day_dir_name(D))


def list_state_path(root, name):
    return os.path.join(root, 'state', 'lists', '%s.json' % name)


def health_now_path(root):
    return os.path.join(root, 'health', 'now.json')


def health_hour_path(root, D, hh):
    return os.path.join(root, 'health', day_dir_name(D), 'health_%s.json' % hh)


def is_segment_name(n):
    return n.startswith('seg_') and n.endswith('.jsonl')


# ------------------------------------------------------------------ identity and files
def sha16(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()[:16]


def sha16_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def file_sha16(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def write_whole(path, text):
    """a text file written whole: tmp, fsync, os.replace (TOOL_DESIGN 5a); never appended, never half written"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def write_whole_bytes(path, raw):
    """a byte file written whole (tmp, fsync, os.replace); the folder must exist"""
    tmp = path + '.tmp'
    with open(tmp, 'wb') as fh:
        fh.write(raw)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def json_line(obj):
    """the one JSON form of every record the feed writes: sorted keys, no spaces, one final newline"""
    return json.dumps(obj, sort_keys=True, separators=(',', ':')) + '\n'


def write_json(path, obj):
    write_whole(path, json_line(obj))
