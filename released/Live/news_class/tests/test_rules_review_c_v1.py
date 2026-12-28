"""test_rules_review_c_v1.py (BUILD1, 23 Oct 2026, written BEFORE the change): LIVE5's RULES_REVIEW_V1 section C, one check each.
  C1 'launch' is a partnership, never a listing; 'will list' stays a listing
  C2 'settlement' is a delisting only from a venue or list_diff source; an 'SEC settlement' from a news source is not a delisting
  C3 'Fed president' and 'border' alone are not POLITICAL; 'tariff' still is
  C4 CME monthly expiry at 16:00 London: 15:00 UTC on a summer Friday (BST), 16:00 UTC on a winter Friday (GMT); 30 Oct 2026 is after
     the 25 Oct clock change, so winter (16:00 UTC)
  C5 COINS_NEWS_V1: Sui (SUI) and Monad (MON) are 'generic'; their phrases stay
USE: python3 -B test_rules_review_c_v1.py"""
import calendar, datetime as dt, os, sys
HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'code'); sys.path.insert(0, HERE)   # V1.2: the code is in code/
import news_class as NC
US = 1000000
res = []


def ok(n, c, t):
    res.append(bool(c)); print('%s %s %s' % (n, 'PASS' if c else 'FAIL', t), flush=True)


def main():
    S = NC._default_settings()
    ok('C1', NC.kind_of(S, 'Acme launches new wallet') == 'partnership' and NC.kind_of(S, 'Binance will list FOO') == 'listing',
       'launch -> %s, will list -> %s' % (NC.kind_of(S, 'Acme launches new wallet'), NC.kind_of(S, 'Binance will list FOO')))
    a = NC.kind_of(S, 'Ripple reaches SEC settlement', venue=False); b = NC.kind_of(S, 'FOOUSDT perpetual settling at 08:00', venue=True)
    c = NC.kind_of(S, 'FOOUSDT perpetual settling at 08:00', venue=False)
    ok('C2', a != 'delisting' and b == 'delisting' and c != 'delisting', 'news settlement -> %s; venue settling -> %s; news settling -> %s' % (a, b, c))
    p = dict(S.stream_rx)['POLITICAL']
    ok('C3', not p.search('Fed president speaks on rates') and not p.search('border crossing reopened') and p.search('new tariff on imports'),
       'president/border not political, tariff political')
    ev = [x for x in NC.expiry_events(20260601, 20270131) if x['source'] == 'cme']
    hrs = {dt.datetime.utcfromtimestamp(x['release_us'] // US).strftime('%Y-%m'): dt.datetime.utcfromtimestamp(x['release_us'] // US).hour for x in ev}
    ok('C4', hrs.get('2026-07') == 15 and hrs.get('2027-01') == 16 and hrs.get('2026-09') == 15 and hrs.get('2026-10') == 16,
       'CME hour UTC by month: %s' % hrs)
    q = {(c, ph): qq for c, ph, qq in S.coins}
    ok('C5', q.get(('SUI', 'Sui')) == 'generic' and q.get(('MON', 'Monad')) == 'generic' and q.get(('SUI', 'Sui network')) == 'phrase',
       'Sui %s, Monad %s, Sui network %s' % (q.get(('SUI', 'Sui')), q.get(('MON', 'Monad')), q.get(('SUI', 'Sui network'))))
    print('RULES_C ALL %s: %d of %d PASS' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
    return 0 if all(res) else 1


if __name__ == '__main__':
    sys.exit(main())
