"""nc_l3_budget.py (Live/news_class V1.2, LIVE4 31 Oct 2026; layer L3): the attention budget of the live tab (ARCH_NEWS_CLASS_V2
section 4c). V1.1's budget, _line and _TRUST (news_class.py), moved verbatim."""
import collections

from nc_l0_base import LIVE_FIELDS, US


_TRUST = {'A': 0, 'B': 1, 'C': 2}


def _line(r):
    return {k: r[k] for k in LIVE_FIELDS} | {'level': r['level']}


def budget(rows, now_us, settings):
    """the live tab: P1 always, P2 within p2_per_hour lines a clock hour and p2_per_coin_6h per coin in 6 h (most sources, then trust,
    then earliest stay), one line per story (cluster), newest first; the rest of P2 and P3 to 'more' (last more_hours, at most more_max)"""
    S = settings; lo = now_us - S.more_hours * 3600 * US
    rs = [r for r in rows if lo < int(r['known_at_utc']) <= now_us and r['level'] in ('P1', 'P2', 'P3')]
    best = {}
    for r in sorted(rs, key=lambda r: ({'P1': 0, 'P2': 1, 'P3': 2}[r['level']], -int(r['n_sources']), int(r['known_at_utc']), r['item_id'])):
        key = (r['cluster_id'], r['coin'])
        if key not in best:
            best[key] = r
    lines = list(best.values())
    live = [r for r in lines if r['level'] == 'P1']; more = [r for r in lines if r['level'] == 'P3']
    hour = collections.Counter(); per = collections.defaultdict(list)
    for r in sorted((r for r in lines if r['level'] == 'P2'), key=lambda r: (-int(r['n_sources']), _TRUST.get(r['trust'], 3), int(r['known_at_utc']), r['item_id'])):
        k = int(r['known_at_utc']); h = k // (3600 * US)
        if hour[h] < S.p2_per_hour and sum(1 for x in per[r['coin']] if abs(x - k) < 6 * 3600 * US) < S.p2_per_coin_6h:
            live.append(r); hour[h] += 1; per[r['coin']].append(k)
        else:
            more.append(r)
    order = lambda xs: sorted(xs, key=lambda r: (-int(r['known_at_utc']), r['item_id'], r['coin']))
    return {'live': [_line(r) for r in order(live)], 'more': [_line(r) for r in order(more)][:S.more_max]}
