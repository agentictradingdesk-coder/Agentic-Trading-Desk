#!/usr/bin/env python3
"""news_feed_read.py (news_feed V1.2, LIVE4 31 Oct 2026): LAYER 2, THE ONLY READER of news tool 1 (ARCH_NEWS_FEED_V2 sec 5). Tool 2
(news_class) and the UI read the feed through it only.
  day(root, D)            -> the sealed rows of day D (sealed/day=D/items.csv), text values as written
  follow(root, since_us)  -> the live segment rows with known_at_utc > since_us, in (known_at_utc, item_id) order
A segment adopts only when it loads whole (ends with a newline, every line a JSON object with exactly the item columns: TOOL_DESIGN 5a).
One that does not is never adopted: it is moved aside (rename, never removed) to root/aside/day=<D>_<name> and named on stdout.
Files ending .tmp are a write in progress (or a crash before its replace): never read.
Behaviour = V1.1 news_feed_read.py (c47d02d94991ba02); it now needs l0_base.py only (the item columns), not the whole feed."""
import csv
import json
import os

from l0_base import ITEM_COLUMNS, is_segment_name, sealed_dir


def day(root, D):
    p = os.path.join(sealed_dir(root, D), 'items.csv')
    with open(p, encoding='utf-8', newline='') as f:
        return [{c: r[c] for c in ITEM_COLUMNS} for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)]


def load_segment(p):
    """-> rows, or None when the file does not load whole"""
    try:
        with open(p, encoding='utf-8') as f:
            txt = f.read()
    except (OSError, UnicodeDecodeError):
        return None
    if txt and not txt.endswith('\n'):
        return None
    out = []
    for l in txt.splitlines():
        try:
            r = json.loads(l)
        except ValueError:
            return None
        if not isinstance(r, dict) or sorted(r) != sorted(ITEM_COLUMNS):
            return None
        out.append({c: str(r[c]) for c in ITEM_COLUMNS})
    return out


def _aside(root, dname, name, log):
    a = os.path.join(root, 'aside'); os.makedirs(a, exist_ok=True)
    dst = os.path.join(a, '%s_%s' % (dname, name)); k = 1
    while os.path.exists(dst):
        dst = os.path.join(a, '%s_%s.%d' % (dname, name, k)); k += 1
    os.rename(os.path.join(root, 'live', dname, name), dst)
    log('ASIDE %s/%s -> %s (did not load whole; never adopted)' % (dname, name, dst))


def follow(root, since_us=0, log=print):
    live = os.path.join(root, 'live'); out = []
    if not os.path.isdir(live):
        return out
    for dname in sorted(n for n in os.listdir(live) if n.startswith('day=')):
        d = os.path.join(live, dname)
        for name in sorted(n for n in os.listdir(d) if is_segment_name(n)):
            rows = load_segment(os.path.join(d, name))
            if rows is None:
                _aside(root, dname, name, log)
                continue
            out.extend(r for r in rows if int(r['known_at_utc']) > int(since_us))
    out.sort(key=lambda r: (int(r['known_at_utc']), r['item_id']))
    return out
