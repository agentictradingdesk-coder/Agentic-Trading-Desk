"""test_gold_draw_v1.py (BUILD1, 23 Oct 2026, written BEFORE gold_draw_v1.py; ARCH_NEWS_CLASS_V2 sec 7.3, LIVE5 10:51:58Z). Planted class.csv days
(GDELT items with known levels, matches and kinds, some story rows, a CALENDAR item) and planted weekly rosters:
  D1 per half (DEV Sep-Dec 2025, TEST Jan-May 2026) 75 P1, 75 P2, 75 named-but-low (P3/P0 with a coin match or a kind word), 75 random
  D2 one row per item; an item's level is its best row (a story row's P1 counts); no item twice; only GDELT items (no CALENDAR, no FEED)
  D3 GOLD_SET_V1.tsv holds ONLY item_id, day, title, site, url, time_utc, day_coins: no level, rule, coin, kind, stratum (FIND is blind)
  D4 GOLD_WEIGHTS_V1.tsv: weight = stratum population of the half / drawn; every gold row has one weight row
  D5 a stratum with fewer items than wanted: all taken, its shortfall named in the receipt (never filled from another stratum)
  D6 same inputs + seed: identical sha16s; another seed: a different draw
  D7 day_coins = the coins of the latest weekly roster on or before the day
  D8 the set's row order is not the stratum order (sorted by a seeded hash)
  MUTANTS (--mutant): no_half (one pool for both halves), leak_level (a level column in the set): each must FAIL
USE: python3 -B test_gold_draw_v1.py [--mutant NAME]"""
import csv, hashlib, os, sys, tempfile, datetime as dt
HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'code'); sys.path.insert(0, HERE)   # V1.2: the code is in code/
import news_class as NC
res = []


def ok(n, c, t):
    res.append(bool(c)); print('%s %s %s' % (n, 'PASS' if c else 'FAIL', t), flush=True)


def h(*a):
    return int(hashlib.sha256('|'.join(map(str, a)).encode()).hexdigest()[:12], 16)


def plant(root, cls):
    """items per day; each item gets a planted (level, match, kind); population per half: P1 100, P2 300, low-named 200, other 2000, P1-only-by-story 10;
    TEST half P1 only 40 (shortfall D5)"""
    want = {}
    days = [d for d in (dt.date(2025, 9, 10) + dt.timedelta(n) for n in range(0, 264)) if d <= dt.date(2026, 5, 31)]
    plan = []
    for half, n1 in (('DEV', 100), ('TEST', 40)):
        plan += [(half, 'P1', 'symbol', 'listing', False)] * n1 + [(half, 'P2', 'symbol', 'security', False)] * 300 + \
                [(half, 'P3', 'symbol', 'other', False)] * 100 + [(half, 'P0', 'none', 'regulation', False)] * 100 + \
                [(half, 'P0', 'none', 'other', False)] * 2000 + [(half, 'P3', 'symbol', 'other', True)] * 10
    byday = {}
    for i, (half, lv, m, k, story) in enumerate(plan):
        hd = [d for d in days if (d < dt.date(2026, 1, 1)) == (half == 'DEV')]
        d = hd[h('day', i) % len(hd)]; iid = '%016x' % h('item', i)
        byday.setdefault(d, []).append((iid, lv, m, k, story)); want[iid] = ('P1' if story else lv, half)
    for d, its in byday.items():
        D = int(d.strftime('%Y%m%d')); t0 = NC.day_start(D)
        rows = []
        for j, (iid, lv, m, k, story) in enumerate(its):
            base = dict(item_id=iid, stream='COIN' if m != 'none' else 'OTHER', kind=NC.KINDS.index(k), rule='R', match=m, quality='unique',
                        cluster_id=iid, n_sources=1, spread_min='', source='site%d.com' % (j % 7), source_kind='gdelt', family='GDELT', trust='B',
                        published_utc=t0 + j * 1000000, known_at_utc=t0 + j * 1000000 + 900000000, time_rule='GDELT', first_poll_after_start=0,
                        title='title %s' % iid, url='https://x/%s' % iid, rules_sha='r', roster_sha='s')
            rows.append(dict(base, row=0, coin='AAA' if m != 'none' else 'OTHER', level=lv))
            if story:
                rows.append(dict(base, row=1, coin='AAA', level='P1', n_sources=3, spread_min='12.0'))
        cal = dict(rows[0], item_id='%016x' % h('cal', D), family='CALENDAR', level='P1', row=0)
        feed = dict(rows[0], item_id='%016x' % h('feed', D), family='FEED', level='P1', row=0)
        NC.write_class_csv(rows + [cal, feed], os.path.join(root, 'sealed', 'day=%d' % D, cls, 'class.csv'))
    ros = os.path.join(root, 'roster'); os.makedirs(ros)
    for D, coins in ((20250908, 'AAA,BBB'), (20251201, 'AAA,CCC'), (20260302, 'DDD')):
        with open(os.path.join(ros, 'ROSTER_%d.csv' % D), 'w') as f:
            f.write('rank,coin,x,y,name\n' + ''.join('%d,%s,0,0,%s\n' % (i + 1, c, c) for i, c in enumerate(coins.split(','))))
    return want, ros


def read(p):
    return list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'))


def main(mutant=None):
    import gold_draw_v1 as G
    if mutant:
        G.MUTANT[mutant] = True
    tmp = tempfile.mkdtemp(prefix='b1gold_'); cls = 'class_rtest'
    want, ros = plant(tmp, cls)
    outs = []
    for k, seed in (('a', 7), ('b', 7), ('c', 8)):
        o = os.path.join(tmp, 'out_' + k)
        G.draw(tmp, cls, ros, o, seed=seed, first=20250910, last=20260531)
        outs.append(o)
    gs = read(os.path.join(outs[0], 'GOLD_SET_V1.tsv')); gw = read(os.path.join(outs[0], 'GOLD_WEIGHTS_V1.tsv'))
    W = {r['item_id']: r for r in gw}
    cnt = {}
    for r in gw:
        cnt[(r['half'], r['stratum'])] = cnt.get((r['half'], r['stratum']), 0) + 1
    exp = {('DEV', 'P1'): 75, ('DEV', 'P2'): 75, ('DEV', 'LOW_NAMED'): 75, ('DEV', 'RANDOM'): 75,
           ('TEST', 'P1'): 50, ('TEST', 'P2'): 75, ('TEST', 'LOW_NAMED'): 75, ('TEST', 'RANDOM'): 75}
    ok('D1', cnt == exp, 'drawn by half and stratum %s' % sorted(cnt.items()))
    ids = [r['item_id'] for r in gs]
    lvl_ok = all(want[i][0] == 'P1' for i in ids if W[i]['stratum'] == 'P1') and all(want[i][0] == 'P2' for i in ids if W[i]['stratum'] == 'P2')
    half_ok = all(want[i][1] == W[i]['half'] for i in ids)
    ok('D2', len(ids) == len(set(ids)) and set(ids) <= set(want) and lvl_ok and half_ok,
       '%d rows, unique %s, GDELT only %s, levels by best row %s, halves %s' % (len(ids), len(ids) == len(set(ids)), set(ids) <= set(want), lvl_ok, half_ok))
    cols = list(gs[0].keys())
    ok('D3', cols == ['item_id', 'day', 'title', 'site', 'url', 'time_utc', 'day_coins'], 'set columns %s' % cols)
    pop = {('DEV', 'P1'): 100 + 10, ('TEST', 'P2'): 300}
    w1 = {float(W[i]['weight']) for i in ids if (W[i]['half'], W[i]['stratum']) == ('DEV', 'P1')}
    w2 = {float(W[i]['weight']) for i in ids if (W[i]['half'], W[i]['stratum']) == ('TEST', 'P2')}
    ok('D4', set(W) == set(ids) and w1 == {round(pop[('DEV', 'P1')] / 75.0, 6)} and w2 == {round(300 / 75.0, 6)}, 'weights DEV P1 %s, TEST P2 %s' % (w1, w2))
    rc = open(os.path.join(outs[0], 'GOLD_RECEIPT_V1.txt')).read()
    ok('D5', 'SHORT TEST P1 50 of 75' in rc, 'shortfall named: %s' % [l for l in rc.splitlines() if 'SHORT' in l])
    sha = lambda o: [hashlib.sha256(open(os.path.join(o, f), 'rb').read()).hexdigest()[:16] for f in ('GOLD_SET_V1.tsv', 'GOLD_WEIGHTS_V1.tsv')]
    ok('D6', sha(outs[0]) == sha(outs[1]) and sha(outs[0]) != sha(outs[2]), 'seed 7 twice equal, seed 8 differs: %s %s' % (sha(outs[0]), sha(outs[2])))
    dc = {r['day'][:6]: r['day_coins'] for r in gs}
    ok('D7', dc.get('202510') == 'AAA,BBB' and dc.get('202512') == 'AAA,CCC' and dc.get('202604') == 'DDD', 'day coins by month %s' % sorted(dc.items())[:9])
    order = [W[i]['stratum'] for i in ids]
    runs = sum(1 for a, b in zip(order, order[1:]) if a != b)
    ok('D8', runs > 200, 'stratum changes along the set: %d (sorted would be 7)' % runs)
    print('temp root %s (kept)' % tmp)
    print('GOLD ALL %s: %d of %d PASS' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
    return 0 if all(res) else 1


if __name__ == '__main__':
    m = sys.argv[sys.argv.index('--mutant') + 1] if '--mutant' in sys.argv else None
    rc = main(m)
    if m:
        print('MUTANT %s %s' % (m, 'CAUGHT' if rc else 'MISSED')); sys.exit(0 if rc else 1)
    sys.exit(rc)
