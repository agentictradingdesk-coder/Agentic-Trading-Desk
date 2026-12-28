"""test_adapter_a4_v1.py (BUILD1, 23 Oct 2026, written BEFORE adapters_v1.binance_items; LIVE5 11:16:36Z: A4 = trust A, FEED family,
PUBLISHER_LAG 120 s). On a planted file of binance_history_v1's shape and on the real one:
  A1 every row one item: family FEED, trust A, source binance_cms (the rules' futures_cms), source_kind venue, time_rule PUBLISHER_LAG, published_conf PUBLISHER (ARCH sec 3, FEED V2 sec 1.3; TEST1 11:25:45Z)
  A2 known_at = published + publisher_lag_s of the rules (120 s), never before published; first_poll_after_start 0
  A3 the '[label] ' prefix leaves the title (it goes to body_hint): the classifier reads the article title only
  A4 item_id = sha16 of the url (stable across walks); a repeated url is one item
  A5 a planted 'Binance Will List Foo (FOO)' with FOO on the roster: kind listing, coin FOO, P1 (spot venue); a futures one ('USD-M
     FOOUSDT Perpetual') kind listing, not R3 spot
  A6 the real BINANCE_CMS_HISTORY_V1 (if present): 1,281 items, all published inside 1 Sep 2025 .. 23 Oct 2026
  A7 venue_catalog_kind (LIVE5 11:19:27Z): on the real file every new-listing item is kind listing, every DELISTING delisting, every
     maintenance maintenance; latest-news falls to the word rules; the same holds with the label left in the title prefix (the live path)
  MUTANT (--mutant no_catalog): the catalogue ignored must FAIL A5 and A7
  MUTANT (--mutant no_lag): known_at = published must FAIL A2
USE: python3 -B test_adapter_a4_v1.py [--mutant no_lag]"""
import os, sys, tempfile, calendar as _cal, datetime as dt
HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'code'); sys.path.insert(0, HERE)   # V1.2: the code is in code/
import news_class as NC, adapters_v1 as AD
REAL = os.environ.get('NEWS_A4', '')
US = 1000000
res = []


def ok(n, c, t):
    res.append(bool(c)); print('%s %s %s' % (n, 'PASS' if c else 'FAIL', t), flush=True)


def ts(s):
    return _cal.timegm(dt.datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ').timetuple()) * US


def main(mutant=None):
    if mutant in AD.MUTANT:
        AD.MUTANT[mutant] = True
    elif mutant:
        NC.MUTANT[mutant] = True
    S = NC._default_settings()
    p = os.path.join(tempfile.mkdtemp(prefix='b1a4_'), 'b.tsv')
    rows = [('2025-10-01T10:00:00Z', 48, '[new-listing] Binance Will List Foo (FOO)', 'https://b/u1'),
            ('2025-10-01T11:00:00Z', 48, '[new-listing] Binance Futures Will Launch USD-M FOOUSDT Perpetual Contract', 'https://b/u2'),
            ('2025-10-02T09:00:00Z', 161, '[delisting] Binance Will Delist BAR on 2025-10-10', 'https://b/u3'),
            ('2025-10-02T09:00:00Z', 161, '[delisting] Binance Will Delist BAR on 2025-10-10', 'https://b/u3')]
    with open(p, 'w') as f:
        f.write('# binance_history_v1 walk test\npublished_utc\tcatalog\ttitle\turl\n' + ''.join('%s\t%d\t%s\t%s\n' % r for r in rows))
    its = AD.binance_items(p, S)
    ok('A1', len(its) == 3 and all(x['family'] == 'FEED' and x['trust'] == 'A' and x['source'] == 'binance_cms' and x['source_kind'] == 'venue'
                                   and x['time_rule'] == 'PUBLISHER_LAG' and x['published_conf'] == 'PUBLISHER' for x in its), '%d items, fields %s' % (len(its), sorted({(x['family'], x['trust'], x['source'], x['source_kind'], x['time_rule']) for x in its})))
    lag = [x['known_at_us'] - x['published_us'] for x in its]
    ok('A2', lag == [S.publisher_lag_s * US] * 3 and all(x['first_poll_after_start'] == 0 for x in its) and its[0]['published_us'] == ts(rows[0][0]),
       'known_at - published %s s (rules publisher_lag_s %s)' % ([l // US for l in lag], S.publisher_lag_s))
    ok('A3', its[0]['title'] == 'Binance Will List Foo (FOO)' and its[0]['body_hint'] == 'new-listing', 'title %r, body_hint %r' % (its[0]['title'], its[0]['body_hint']))
    ok('A4', its[0]['item_id'] == AD.sha16('https://b/u1') and len({x['item_id'] for x in its}) == 3, 'item_id = sha16(url); repeated url once')
    roster = {'FOO', 'BAR'}
    out = NC.run(its, S, lambda D: (roster, 'test'))
    r1 = [r for r in out if r['item_id'] == its[0]['item_id']][0]; r2 = [r for r in out if r['item_id'] == its[1]['item_id']][0]
    ok('A5', r1['coin'] == 'FOO' and NC.KINDS[int(r1['kind'])] == 'listing' and r1['level'] == 'P1' and r1['rule'] == 'R3'
       and NC.KINDS[int(r2['kind'])] == 'listing' and r2['rule'] != 'R3',   # a futures listing is no spot R3 (P2 by the rules)
       'spot: %s %s %s %s; futures: %s %s %s' % (r1['coin'], NC.KINDS[int(r1['kind'])], r1['level'], r1['rule'], NC.KINDS[int(r2['kind'])], r2['level'], r2['rule']))
    if os.path.exists(REAL):
        R = AD.binance_items(REAL, S)
        lo, hi = ts('2025-09-01T00:00:00Z'), ts('2026-10-24T00:00:00Z')
        ok('A6', len(R) == 1281 and all(lo <= x['published_us'] < hi for x in R), 'real file: %d items' % len(R))
        want = {'new-listing': 'listing', 'DELISTING': 'delisting', 'maintenance': 'maintenance'}
        bad = [x for x in R if x['body_hint'] in want and NC.kind_of_item(S, x) != want[x['body_hint']]]
        live = [dict(x, title='[%s] %s' % (x['body_hint'], x['title']), body_hint='') for x in R]
        badl = [x for x in live if x['title'][1:].split(']')[0] in want and NC.kind_of_item(S, x) != want[x['title'][1:].split(']')[0]]]
        news = [x for x in R if x['body_hint'] == 'latest-news']
        fall = all(NC.kind_of_item(S, x) == NC.kind_of(S, x['title'], venue=True) for x in news)
        ok('A7', not bad and not badl and fall, 'catalogue kinds wrong: history %d, live prefix %d; latest-news by words %s' % (len(bad), len(badl), fall))
    print('A4ADAPTER ALL %s: %d of %d PASS' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
    return 0 if all(res) else 1


if __name__ == '__main__':
    m = sys.argv[sys.argv.index('--mutant') + 1] if '--mutant' in sys.argv else None
    rc = main(m)
    if m:
        print('MUTANT %s %s' % (m, 'CAUGHT' if rc else 'MISSED')); sys.exit(0 if rc else 1)
    sys.exit(rc)
