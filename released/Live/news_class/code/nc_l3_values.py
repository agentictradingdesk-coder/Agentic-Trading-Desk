"""nc_l3_values.py (Live/news_class V1.2, LIVE4 31 Oct 2026; layer L3): the research values NEWS.COIN (LAB1's NEWS_CODES_V1): the
catalog, the per-minute values of a day from its rows and the research labels. V1.1's functions (news_class.py), moved verbatim; the
family map is nc_l0_base.FAMILY_CODE (V1.1 _FAM). V1.1's unused _CODES = None is gone (nothing read it)."""
import bisect
import collections

from nc_l0_base import DAY_US, FAMILY_CODE, KIND_GROUP, KINDS, LABEL_KNOWN_AFTER_S, MIN_US, US, day_start


def catalog_codes():
    """the codes of NEWS_CODES_V1 (LAB1): G (GDELT) and F (feed) never pooled, C schedules, GL/FL labels"""
    meanings = [('01', 'P1 rows in the last 15 min', 'count'), ('02', 'P2 rows in the last 15 min', 'count'),
                ('03', 'P1 to P3 rows in the last 60 min', 'count'),
                ('04', 'seconds since the last P1 row (absent with its reason when none in 24 h)', 'seconds'),
                ('05', 'seconds since the last P2 or higher row (absent when none in 24 h)', 'seconds'),
                ('06', 'most sources in one story known by the minute end, last 60 min', 'count'),
                ('07', 'rows in the last 60 min, kind group security', 'count'), ('08', 'rows in the last 60 min, kind group venue listing or delisting', 'count'),
                ('09', 'rows in the last 60 min, kind group venue contract', 'count'), ('10', 'rows in the last 60 min, kind group regulation or trade_policy', 'count'),
                ('11', 'rows in the last 60 min, kind group macro', 'count'), ('12', 'rows in the last 60 min, kind group other', 'count'),
                ('13', 'COVERAGE: rows matched to this coin by symbol or unique name, last 30 days (0 = no coverage, not no news)', 'count')]
    out = []
    for fam, words in (('G', 'GDELT items only'), ('F', 'live feed items only')):
        for n, m, u in meanings:
            out.append(dict(code='NEWS.%s%s' % (fam, n), value='%s [%s]' % (m, words), unit=u, clock_s=60, scope='coin+market', role='input', family=fam))
    out += [dict(code='NEWS.C01', value='seconds to the next P1 scheduled release (MARKET; absent beyond 24 h)', unit='seconds', clock_s=60, scope='market', role='input', family='schedule'),
            dict(code='NEWS.C02', value='seconds since the last P1 scheduled release (MARKET; absent beyond 24 h)', unit='seconds', clock_s=60, scope='market', role='input', family='schedule'),
            dict(code='NEWS.C03', value='seconds to the next crypto calendar event of this coin (absent beyond 7 days)', unit='seconds', clock_s=60, scope='coin+market', role='input', family='schedule')]
    for fam, w in (('G', 'GDELT'), ('F', 'live feed')):
        out.append(dict(code='NEWS.%sL01' % fam, value='LABEL, research only, never an input: kind group of the nearest P1 or P2 story about this coin or MARKET PUBLISHED within 30 min of the minute (0 = none); known 60 min after the minute [%s]' % w,
                        unit='kind_code', clock_s=60, scope='coin+market', role='label', family=fam))
        out.append(dict(code='NEWS.%sL02' % fam, value="LABEL: signed seconds from the minute to that story's published time [%s]" % w,
                        unit='seconds', clock_s=60, scope='coin+market', role='label', family=fam))
    return out


def _kgroup(kind):
    return KIND_GROUP.get(KINDS[kind] if isinstance(kind, int) else kind, 6)


def minute_values(rows, D, coins, settings, calendar_items=(), live=False):
    """{code: {coin: [(value, reason)] x 1440}}; entry k = the value as known at D 00:00 + 60 k s: rows with known_at <= t (an item known
    at 12:00:30 is in the 12:01 value); a value None is absent with its reason"""
    S = settings; d0 = day_start(D); T = [d0 + k * MIN_US for k in range(1440)]
    by = collections.defaultdict(list)
    for r in rows:
        f = FAMILY_CODE.get(r['family'])
        if f:
            by[(f, r['coin'])].append(r)
    out = {c['code']: {} for c in catalog_codes() if not (live and c['role'] == 'label')}
    W15, W60, W24, W30d = 15 * MIN_US, 60 * MIN_US, DAY_US, S.coverage_days * DAY_US
    for f in ('G', 'F'):
        for coin in coins:
            rs = sorted(by.get((f, coin), []), key=lambda r: (r['known_at_utc'], r['item_id'], r['row']))
            ks = [r['known_at_utc'] for r in rs]
            lv = [r['level'] for r in rs]
            res = {n: [] for n in range(1, 14)}
            for t in T:
                hi = bisect.bisect_right(ks, t)
                lo15 = bisect.bisect_right(ks, t - W15); lo60 = bisect.bisect_right(ks, t - W60); lo24 = bisect.bisect_right(ks, t - W24)
                lo30 = bisect.bisect_right(ks, t - W30d)
                res[1].append((sum(1 for i in range(lo15, hi) if lv[i] == 'P1'), ''))
                res[2].append((sum(1 for i in range(lo15, hi) if lv[i] == 'P2'), ''))
                res[3].append((sum(1 for i in range(lo60, hi) if lv[i] in ('P1', 'P2', 'P3')), ''))
                p1 = [ks[i] for i in range(lo24, hi) if lv[i] == 'P1']
                res[4].append(((t - p1[-1]) // US, '') if p1 else (None, 'NONE_IN_24H'))
                p2 = [ks[i] for i in range(lo24, hi) if lv[i] in ('P1', 'P2')]
                res[5].append(((t - p2[-1]) // US, '') if p2 else (None, 'NONE_IN_24H'))
                res[6].append((max([int(rs[i]['n_sources']) for i in range(lo60, hi)] or [0]), ''))
                g = collections.Counter(_kgroup(rs[i]['kind']) for i in range(lo60, hi) if lv[i] in ('P1', 'P2', 'P3'))
                for n, grp in zip(range(7, 13), range(1, 7)):
                    res[n].append((g.get(grp, 0), ''))
                res[13].append((sum(1 for i in range(lo30, hi) if rs[i]['match'] == 'symbol' or (rs[i]['match'] == 'phrase' and rs[i]['quality'] == 'unique')), ''))
            for n in range(1, 14):
                out['NEWS.%s%02d' % (f, n)][coin] = res[n]
            if not live:
                l1, l2 = _labels(by.get((f, coin), []) + (by.get((f, 'MARKET'), []) if coin != 'MARKET' else []), T)
                out['NEWS.%sL01' % f][coin] = l1; out['NEWS.%sL02' % f][coin] = l2
    rel = sorted((int(x['release_us']), int(x.get('known_since_us') or 0), x) for x in calendar_items if x.get('row_type', 'release') == 'release')
    for coin in coins:
        c1, c2, c3 = [], [], []
        for t in T:
            if coin == 'MARKET':
                nxt = [r for r, ks, x in rel if x.get('impact') == 'P1' and x.get('stream', 'TRADFI') == 'TRADFI' and ks <= t and t < r <= t + DAY_US]
                prv = [r for r, ks, x in rel if x.get('impact') == 'P1' and x.get('stream', 'TRADFI') == 'TRADFI' and ks <= t and t - DAY_US <= r <= t]
                c1.append(((nxt[0] - t) // US, '') if nxt else (None, 'NONE_IN_24H'))
                c2.append(((t - prv[-1]) // US, '') if prv else (None, 'NONE_IN_24H'))
            else:
                c1.append((None, 'MARKET_SCOPE')); c2.append((None, 'MARKET_SCOPE'))
            ev = [r for r, ks, x in rel if x.get('stream') == 'CRYPTO' and (x.get('coin') or 'MARKET') == coin and ks <= t and t < r <= t + 7 * DAY_US]
            c3.append(((ev[0] - t) // US, '') if ev else (None, 'NONE_IN_7D'))
        out['NEWS.C01'][coin] = c1; out['NEWS.C02'][coin] = c2; out['NEWS.C03'][coin] = c3
    return out


def _labels(rs, T):
    """GL01/GL02 (or FL): the nearest P1 or P2 row PUBLISHED within 30 min of the minute, using rows known by the minute + 60 min"""
    cand = sorted((int(r['published_utc']), int(r['known_at_utc']), r['item_id'], r['kind']) for r in rs if r['level'] in ('P1', 'P2'))
    l1, l2 = [], []
    for t in T:
        best = None
        for p, k, iid, kind in cand:
            if abs(p - t) <= 30 * MIN_US and k <= t + LABEL_KNOWN_AFTER_S * US:
                key = (abs(p - t), p, iid)
                if best is None or key < best[0]:
                    best = (key, p, kind)
        if best is None:
            l1.append((0, '')); l2.append((None, 'NO_STORY'))
        else:
            l1.append((_kgroup(best[2]), '')); l2.append(((best[1] - t) // US, ''))
    return l1, l2
