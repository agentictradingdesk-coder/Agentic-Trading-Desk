"""nc_l3_gold.py (Live/news_class V1.2, LIVE4 31 Oct 2026; layer L3): THE GOLD SET DRAW's rules (ARCH_NEWS_CLASS_V2 sec 7.3; the
tool is gold_draw_v1.py): the halves, the strata, the seeded draw and the weights. V1.1's constants and functions (gold_draw_v1.py),
moved verbatim; gold_items is the counting half of V1.1's items (the reading half is nc_l2_inputs) and draw_rows the drawing half of
V1.1's draw (the writing half is gold_draw_v1.draw). No file is read or written here."""
import hashlib
import time
from typing import Any

SET_COLS = ['item_id', 'day', 'title', 'site', 'url', 'time_utc', 'day_coins']
W_COLS = ['item_id', 'half', 'stratum', 'population', 'drawn', 'weight']
STRATA = ('P1', 'P2', 'LOW_NAMED', 'RANDOM')
PER = 75
RANK = {'P1': 4, 'P2': 3, 'P3': 2, 'P0': 1}
MUTANT = {'no_half': False, 'leak_level': False}


def _h(*a):
    return hashlib.sha256('|'.join(map(str, a)).encode()).hexdigest()


DEV_LAST = 20251231                                                        # default per ARCH_NEWS_CLASS_V2 sec 7.3; a SETTING (--dev-last)


def half_of(D, dev_last=DEV_LAST):
    if MUTANT['no_half']:
        return 'DEV'
    return 'DEV' if D <= dev_last else 'TEST'


def day_coins(ros, D):
    ds = [d for d in ros if d <= D]
    return ','.join(ros[max(ds)]) if ds else ''


def gold_items(day_rows):
    """{item_id: dict(best level, named, day, title, site, url, published)} of the GDELT rows of [(day, rows of its class.csv as texts)]"""
    its: dict[str, dict[str, Any]] = {}
    for D, rows in day_rows:
        for r in rows:
            if r['family'] != 'GDELT':
                continue
            x = its.get(r['item_id'])
            if x is None:
                x = its[r['item_id']] = dict(level='P0', named=False, day=D, title=r['title'], site=r['source'], url=r['url'],
                                             published=int(r['published_utc']))
            if RANK.get(r['level'], 0) > RANK[x['level']]:
                x['level'] = r['level']
            if r['match'] not in ('', 'none') or int(r['kind']) != 11:   # 11 = 'other' in news_class.KINDS
                x['named'] = True
    return its


def stratum(x):
    if x['level'] in ('P1', 'P2'):
        return x['level']
    return 'LOW_NAMED' if x['named'] else 'RANDOM'


def draw_rows(its, ros, seed, dev_last):
    """(gold rows, weight rows, receipt lines) of the draw: per half and stratum the PER smallest seeded hashes; rows ordered as V1.1"""
    pools = {}
    for iid, x in its.items():
        pools.setdefault((half_of(x['day'], int(dev_last)), stratum(x)), []).append(iid)
    gold, wrows, lines = [], [], []
    for half in ('DEV', 'TEST'):
        for st in STRATA:
            pool = pools.get((half, st), [])
            got = sorted(pool, key=lambda i: _h(seed, half, st, i))[:PER]
            lines.append('%s %s population %d drawn %d' % (half, st, len(pool), len(got)))
            if len(got) < PER:
                lines.append('SHORT %s %s %d of %d' % (half, st, len(got), PER))
            for i in got:
                x = its[i]
                g = dict(item_id=i, day=x['day'], title=x['title'], site=x['site'], url=x['url'],
                         time_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(x['published'] // 1000000)), day_coins=day_coins(ros, x['day']))
                if MUTANT['leak_level']:
                    g['level'] = x['level']
                gold.append(g)
                wrows.append(dict(item_id=i, half=half, stratum=st, population=len(pool), drawn=len(got), weight='%.6f' % (len(pool) / float(len(got)))))
    gold.sort(key=lambda g: _h(seed, 'order', g['item_id']))
    wrows.sort(key=lambda r: r['item_id'])
    return gold, wrows, lines
