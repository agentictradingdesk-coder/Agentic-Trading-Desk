"""l2_readback.py (news_feed V1.2, LIVE4 31 Oct 2026): LAYER 2, the readers of local files: the source list (SOURCES_NEWS_V1.tsv), the
recorder's gate file, and what the feed itself wrote before (ids for the 14-day read-back, the last instrument lists, a segment read
strictly for the sealer). Read only: nothing here writes or computes a rule. Imports layer 0 only.
Each function is the V1.1 function of the same name (news_feed.py a4dec838a55521ad), moved."""
import json
import os

from l0_base import (ITEM_COLUMNS, KINDS, TRUSTS, SealError, is_segment_name, list_state_path, live_dir, sealed_dir)

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES_DEFAULT = os.path.join(HERE, 'SOURCES_NEWS_V1.tsv')
INT_FIELDS = ('poll_s', 'big', 'silence_s', 'timeout_s')


# ------------------------------------------------------------------ the source list
def load_sources(path=None):
    """SOURCES_NEWS_V1.tsv ('#' lines are notes) -> [dict]; poll_s, big, silence_s, timeout_s as int"""
    path = path or SOURCES_DEFAULT
    with open(path, encoding='utf-8') as f:
        lines = [l.rstrip('\n') for l in f if l.strip() and not l.startswith('#')]
    head = lines[0].split('\t'); out = []
    for l in lines[1:]:
        r: dict = dict(zip(head, l.split('\t')))                       # text values; the INT_FIELDS become int below
        for k in INT_FIELDS:
            if k in r:
                r[k] = int(r[k])
        if r['kind'] not in KINDS or r['trust'] not in TRUSTS or r['poll_s'] <= 0:
            raise ValueError('source row %r: kind, trust or poll_s not allowed' % (r.get('name'),))
        out.append(r)
    names = [r['name'] for r in out]
    if len(names) != len(set(names)):
        raise ValueError('a source name twice in %s' % path)
    return out


# ------------------------------------------------------------------ the recorder's gate (sec 2)
def gate_reads_pause(path):
    """BACKFILL_GATE.txt: the first word PAUSE pauses the big lists; RUN, no gate, a missing file or anything else does not"""
    if not path:
        return False
    try:
        with open(path, encoding='utf-8') as f:
            w = f.read().split()
        return bool(w) and w[0].upper() == 'PAUSE'
    except OSError:
        return False


# ------------------------------------------------------------------ reading back what was written (ids only: memory, sec 7)
def ids_of_sealed(root, D):
    p = os.path.join(sealed_dir(root, D), 'items.csv')
    ids = set()
    if os.path.exists(p):
        with open(p, encoding='utf-8') as f:
            f.readline()
            for l in f:
                i = l.find('\t')
                if i > 0:
                    ids.add(l[:i])
    return ids


def ids_of_live(root, D):
    d = live_dir(root, D)
    ids = set()
    if os.path.isdir(d):
        for n in sorted(os.listdir(d)):
            if is_segment_name(n):
                with open(os.path.join(d, n), encoding='utf-8') as f:
                    for l in f:
                        try:
                            ids.add(json.loads(l)['item_id'])
                        except (ValueError, KeyError, TypeError):
                            pass                                  # a torn line: the reader moves the file aside; never a crash here
    return ids


def read_list_state(root, name):
    """the last instrument list of a list source as written by the feed, or None (no list yet: the next poll is the baseline)"""
    p = list_state_path(root, name)
    if not os.path.exists(p):
        return None
    with open(p, encoding='utf-8') as f:
        return json.load(f)['list']


def segment_names(root, D):
    """the day's live segment files, in name order"""
    d = live_dir(root, D)
    return sorted(n for n in os.listdir(d) if is_segment_name(n)) if os.path.isdir(d) else []


def read_segment_strict(p):
    """-> rows, or raises SealError: a segment loads whole (ends with a newline, every line a JSON object with exactly ITEM_COLUMNS)"""
    with open(p, encoding='utf-8') as f:
        txt = f.read()
    if txt and not txt.endswith('\n'):
        raise SealError('%s: cut (no final newline)' % p)
    out = []
    for i, l in enumerate(txt.splitlines()):
        try:
            r = json.loads(l)
        except ValueError:
            raise SealError('%s line %d: not JSON' % (p, i + 1))
        if not isinstance(r, dict) or sorted(r) != sorted(ITEM_COLUMNS):
            raise SealError('%s line %d: columns differ' % (p, i + 1))
        out.append({c: str(r[c]) for c in ITEM_COLUMNS})
    return out
