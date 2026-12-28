"""test_news_class_v1 (TEST1, 23 Oct 2026, PAPER): the tests of tool 2, the news classifier, written from ARCH_NEWS_CLASS_V2
d3be7588ce35fae3 (+ ARCH_NEWS_FEED_V2 04636f08 section 5, HANDOVER_NEWS_BUILD_V1 023971a8, LAB1's NEWS_CODES_V1 9cfc5201) BEFORE any
code. Each test names its section. Names and shapes: INTERFACE_NEWS_CLASS_V1.md. Run (8 cores at most, temp on WDBLACK):
  TMPDIR=${DATA_DRIVE}/judge_scratch/work_TEST1/tmp /usr/sbin/taskpolicy -b nice -n 10 \
    ${HOME_DIR}/dev/venvs/analyst/bin/python3 -m pytest -q test_news_class_v1.py            # the build (fails while the home is empty)
  NEWS_CLASS_IMPL=toy ... -m pytest -q test_news_class_v1.py                                  # the toy reference (all pass)
  python3 run_teeth_v1.py                                                                     # every mutant must fail a test
Tests marked STORED read stored files (GDELT through reader v2, the calendars, the classified history); they skip, with the reason,
until what they need exists."""
import copy, json, os, random, re, statistics, sys
import pytest
import kit_news_v1 as K

US = K.US
NC, AD, LV = K.load()
S = NC.load_settings()
RO, RSHA = K.ROSTER, K.ROSTER_SHA


def run(items, tail=(), settings=None):
    return NC.run(items, settings or S, K.roster_for_day, tail=tail)


def one(item):
    return run([item])


def P(rows):
    return sorted({r['level'] for r in rows})


def kindname(r):
    return NC.KINDS[r['kind']]


def item_rows(rows):
    return [r for r in rows if r['spread_min'] == '']


def story_rows(rows):
    return [r for r in rows if r['spread_min'] != '']


def sha_rows(rows):
    return K.sha16(json.dumps([[r[c] for c in NC.CLASS_COLUMNS] for r in rows], sort_keys=True))


# ---------------------------------------------------------------- catalog and columns (sections 5, 3; LAB1 NEWS_CODES_V1)
def test_T01_catalog_equals_lab1_codes():
    """sec 5 + LAB1 08:20:59Z: the tool's catalog equals NEWS_CODES_V1.tsv (33 codes, same unit, clock, scope, role, family), and the
    home's CATALOG_V1.tsv equals catalog_codes()"""
    want = K.read_tsv(K.NEWS_CODES)
    cols = ('code', 'unit', 'clock_s', 'scope', 'role', 'family')
    got = NC.catalog_codes()
    assert len(want) == 33
    assert [tuple(str(r[c]) for c in cols) for r in got] == [tuple(r[c] for c in cols) for r in want]
    cat = os.path.join(K.IMPL_DIR, 'CATALOG_V1.tsv')
    assert os.path.exists(cat), 'CATALOG_V1.tsv missing in the home'
    filed = K.read_tsv(cat)
    assert [tuple(r[c] for c in cols) for r in filed] == [tuple(r[c] for c in cols) for r in want]


def test_T02_class_columns_exact():
    """sec 5: class.csv has exactly the design's columns, in order"""
    assert NC.CLASS_COLUMNS == ['item_id', 'row', 'coin', 'stream', 'kind', 'level', 'rule', 'match', 'quality', 'cluster_id',
                                'n_sources', 'spread_min', 'source', 'source_kind', 'family', 'trust', 'published_utc', 'known_at_utc',
                                'time_rule', 'first_poll_after_start', 'title', 'url', 'rules_sha', 'roster_sha']


def test_T03_every_row_carries_rule_and_roster_sha():
    """sec 3: every row carries time_rule, family, rules sha16 and roster sha16; rules_sha is the sha16 of the rules file"""
    rows = run([K.item('Bitcoin ETF sees record inflows', '2025-10-10 12:00'),
                K.gdelt('Ethereum exchange outflows rise', '2025-10-10 12:00')])
    assert rows
    for r in rows:
        assert r['time_rule'] and r['family'] and r['roster_sha'] == RSHA and r['rules_sha'] == S.rules_sha
    assert S.rules_sha == K.sha16_file(S.rules_path)


# ---------------------------------------------------------------- step 1: which coin
def test_T04_symbol_fields_first():
    """sec 4 step 1: venue symbol fields first ('(XPL)', 'XPLUSDT', the 1000 prefix dropped)"""
    a = one(K.item('Binance Futures Will Launch USDT-M XPLUSDT Perpetual', '2025-10-10 12:00', source='binance_cms',
                   source_kind='venue', trust='A', symbols='XPLUSDT'))
    b = one(K.item('Binance Futures Will Launch 1000PEPEUSDT Perpetual', '2025-10-10 12:00', source='binance_cms',
                   source_kind='venue', trust='A', symbols='1000PEPEUSDT'))
    c = one(K.item('Upbit Market Support for Plasma (XPL)', '2025-10-10 12:00', source='upbit', source_kind='venue', trust='A'))
    assert [r['coin'] for r in a] == ['XPL'] and a[0]['match'] == 'symbol'
    assert [r['coin'] for r in b] == ['PEPE']
    assert 'XPL' in [r['coin'] for r in c] and by_coin(c, 'XPL')['match'] == 'symbol'


def by_coin(rows, c):
    rs = [r for r in rows if r['coin'] == c]
    assert rs, 'no row for %s in %s' % (c, [r['coin'] for r in rows])
    return rs[0]


def test_T05_longer_span_wins():
    """sec 4 step 1: the longer span wins ('Bitcoin Cash' is BCH, not BTC)"""
    rows = one(K.item('Bitcoin Cash miners vote on new upgrade', '2025-10-10 12:00'))
    assert [r['coin'] for r in rows] == ['BCH']


def test_T06_word_bounded_case_blind_short_names():
    """sec 4 step 1 and 7.1 near miss: case-blind and word-bounded; 'Q' inside a sentence and 'Mon' as a day are not our coins"""
    assert by_coin(one(K.item('ETHEREUM gas fees fall to a year low', '2025-10-10 12:00')), 'ETH')
    for t in ('Apple Q3 earnings beat as stocks rally', 'Q&A: what the Fed rate path means for stocks',
              'Stocks open lower on Mon after jobs report', 'Bitcoiners cheer as Q4 begins'):
        coins = {r['coin'] for r in one(K.item(t, '2025-10-10 12:00'))}
        assert not ({'Q', 'MON'} & coins), (t, coins)


def test_T07_two_coins_two_rows():
    """sec 1 UNIT: an item about BTC and ETH gives two rows"""
    rows = item_rows(one(K.item('Bitcoin and Ethereum ETFs see record inflows', '2025-10-10 12:00')))
    assert sorted(r['coin'] for r in rows) == ['BTC', 'ETH']
    assert sorted(r['row'] for r in rows) == [0, 1]


def test_T08_no_coin_market_or_other():
    """sec 4 step 1-2: no coin of ours: MARKET for crypto, political or traditional market items, else OTHER"""
    cases = [('Stablecoin rules pass the Senate', 'CRYPTO'), ('New sanctions on Russian oil exports announced', 'POLITICAL'),
             ('Treasury yields jump as inflation runs hot', 'TRADFI')]
    for t, st in cases:
        r = item_rows(one(K.item(t, '2025-10-10 12:00')))
        assert [(x['coin'], x['stream']) for x in r] == [('MARKET', st)], (t, r)
    r = item_rows(one(K.item('Local bakery wins regional pie contest', '2025-10-10 12:00')))
    assert [x['coin'] for x in r] == ['OTHER'] and r[0]['level'] == 'P0'


def test_T09_every_roster_coin_has_a_coin_row():
    """sec 4 step 1: a test fails if a roster coin has no COINS_NEWS_V1 row (every weekly roster of the find window, and the live one);
    today PRL, Q, XTZ, CFX are generic until phrased"""
    if K.IMPL == 'toy':
        have = {c for c, _, _ in S.coins}
        assert set(RO) <= have
        return
    coins = K.read_tsv(S.coins_path)
    have = {r['coin'] for r in coins}
    rdir = os.environ['NEWS_ROSTER_DIR']
    miss = {}
    for f in sorted(os.listdir(rdir)):
        m = re.fullmatch(r'ROSTER_(\d{8})\.csv', f)
        if not m or not ('20250901' <= m.group(1) <= '20260531' or m.group(1) == '20261019'):
            continue
        for ln in open(os.path.join(rdir, f)):
            p = ln.split(',')
            if len(p) > 2 and p[0].isdigit() and p[1] not in have:
                miss.setdefault(p[1], []).append(m.group(1))
    assert not miss, 'roster coins with no COINS_NEWS_V1 row: %s' % sorted(miss)
    for c in ('PRL', 'Q', 'XTZ', 'CFX'):
        assert any(r['coin'] == c for r in coins)


def test_T10_past_day_uses_that_days_roster():
    """sec 4 step 1: a past day uses that day's roster; a coin not in it is not 'ours' and the row carries that day's roster sha"""
    old = ['BTC', 'ETH']
    rf = lambda D: (old, K.sha16('old')) if D < 20251101 else (RO, RSHA)
    a = NC.run([K.item('Solana validators ship new client', '2025-10-10 12:00')], S, rf)
    b = NC.run([K.item('Solana validators ship new client', '2025-11-10 12:00')], S, rf)
    assert 'SOL' not in [r['coin'] for r in a] and a[0]['roster_sha'] == K.sha16('old')
    assert 'SOL' in [r['coin'] for r in b] and b[0]['roster_sha'] == RSHA


# ---------------------------------------------------------------- steps 2-4: stream, kind, level
VEN = dict(source='binance_cms', source_kind='venue', trust='A')


def test_T11_kinds_are_numbers_with_a_word_table():
    """sec 4 step 3: kinds stored as numbers with their word table; the design's kinds all exist"""
    for k in ('delisting', 'listing', 'contract', 'maintenance', 'unlock', 'security', 'regulation', 'trade_policy', 'macro',
              'partnership', 'market', 'other'):
        assert k in NC.KINDS
    r = one(K.item('Binance Futures Will Delist USDT-M XPLUSDT Perpetual Contract', '2025-10-10 12:00', symbols='XPLUSDT', **VEN))
    assert isinstance(r[0]['kind'], int) and kindname(r[0]) == 'delisting'
    groups = dict(security=1, listing=2, delisting=2, contract=3, regulation=4, trade_policy=4, macro=5, other=6)
    for k, g in groups.items():
        assert NC.KIND_GROUP.get(k, 6) == g


def test_T12_R1_delisting_on_futures_and_near_miss():
    """R1: a delisting of our coin on Binance futures or Hyperliquid is P1; near miss: a delisting of a coin not ours is not P1"""
    a = one(K.item('Binance Futures Will Delist USDT-M XPLUSDT Perpetual Contract', '2025-10-10 12:00', symbols='XPLUSDT', **VEN))
    b = one(K.item('hyperliquid XPL isDelisted: False -> True', '2025-10-10 12:00', source='hyperliquid', source_kind='list_diff',
                   trust='A', symbols='XPL'))
    c = one(K.item('binance_futures XPLUSDT status: TRADING -> SETTLING', '2025-10-10 12:00', source='binance_futures',
                   source_kind='list_diff', trust='A', symbols='XPLUSDT'))
    d = one(K.item('Binance Futures Will Delist USDT-M ZZZUSDT Perpetual Contract', '2025-10-10 12:00', symbols='ZZZUSDT', **VEN))
    for x in (a, b, c):
        r = by_coin(x, 'XPL')
        assert (r['level'], r['rule'], kindname(r)) == ('P1', 'R1', 'delisting'), r
    assert 'P1' not in P(d) and 'ZZZ' not in [r['coin'] for r in d]


def test_T13_R2_contract_change():
    """R2: leverage, margin, funding interval or cap change of our coin on Binance futures or Hyperliquid is P1"""
    a = one(K.item('hyperliquid XPL maxLeverage: 10 -> 5', '2025-10-10 12:00', source='hyperliquid', source_kind='list_diff',
                   trust='A', symbols='XPL'))
    b = one(K.item('Binance Futures Will Update the Leverage and Margin Tiers of XPLUSDT Perpetual', '2025-10-10 12:00',
                   symbols='XPLUSDT', **VEN))
    for x in (a, b):
        r = by_coin(x, 'XPL')
        assert (r['level'], r['rule'], kindname(r)) == ('P1', 'R2', 'contract'), r


def test_T14_R3_spot_listing_and_near_miss():
    """R3: a new spot listing of our coin on Upbit, Coinbase or Binance spot is P1; the same on KuCoin is not R3"""
    a = one(K.item('Market Support for Plasma (XPL) (KRW, BTC, USDT Market)', '2025-10-10 12:00', source='upbit',
                   source_kind='venue', trust='A'))
    b = one(K.item('coinbase_products XPL-USD status: none -> online', '2025-10-10 12:00', source='coinbase_products',
                   source_kind='list_diff', trust='A', symbols='XPL-USD'))
    c = one(K.item('KuCoin Will List Plasma (XPL)', '2025-10-10 12:00', source='kucoin', source_kind='venue', trust='A'))
    for x in (a, b):
        r = by_coin(x, 'XPL')
        assert (r['level'], r['rule'], kindname(r)) == ('P1', 'R3', 'listing'), r
    r = by_coin(c, 'XPL')
    assert r['rule'] != 'R3' and r['level'] == 'P2'


def test_T15_R4_security_one_A_or_three_sources():
    """R4: security news of our coin from one A source is P1; one desk is not; 3 different desks within 60 min give one P1 story row at
    the third's known_at; 3 desks over 61 min do not"""
    a = one(K.item('Hyperliquid bridge exploit drained, deposits paused', '2025-10-10 12:00', source='hyperliquid_status',
                   source_kind='policy', trust='A'))
    assert by_coin(a, 'HYPE')['level'] == 'P1' and by_coin(a, 'HYPE')['rule'] == 'R4'
    b = one(K.item('Hyperliquid bridge exploit drained, deposits paused', '2025-10-10 12:00', source='coindesk.com'))
    assert 'P1' not in P(b)
    t = 'Hyperliquid bridge exploit drained, deposits paused'
    fast = [K.item(t, '2025-10-10 12:00', source='coindesk.com'), K.item(t, '2025-10-10 12:20', source='theblock.co'),
            K.item(t, '2025-10-10 12:40', source='decrypt.co')]
    rows = run(fast)
    st = story_rows(rows)
    assert [(r['coin'], r['level'], r['rule']) for r in st] == [('HYPE', 'P1', 'R4')]
    assert st[0]['known_at_utc'] == K.us('2025-10-10 12:40') and st[0]['item_id'] == fast[2]['item_id']
    assert all(r['level'] != 'P1' for r in item_rows(rows))
    slow = [K.item(t, '2025-10-10 12:00', source='coindesk.com'), K.item(t, '2025-10-10 12:30', source='theblock.co'),
            K.item(t, '2025-10-10 13:01', source='decrypt.co')]
    assert 'P1' not in P(run(slow))


def test_T16_R5_crypto_regulation_from_policy_originator():
    """R5: crypto regulation from SEC, CFTC, White House or Treasury is P1; the same words from a desk are not"""
    t = 'SEC approves new crypto custody rule for broker dealers'
    a = one(K.item(t, '2025-10-10 12:00', source='sec.gov', source_kind='policy', trust='A'))
    b = one(K.item(t, '2025-10-10 12:00', source='coindesk.com'))
    r = by_coin(a, 'MARKET')
    assert (r['level'], r['rule'], kindname(r)) == ('P1', 'R5', 'regulation')
    assert 'P1' not in P(b)


def test_T17_R5b_tariff_from_white_house_market_p1():
    """R5b (STRATEGY change 1): trade_policy from a policy originator, MARKET, P1, with no crypto words (the 10 Oct 2025 kind);
    near miss: the same text from one desk is not P1"""
    t = 'President announces additional tariff of 100% on imports from China starting November 1'
    a = one(K.item(t, '2025-10-10 20:50', source='whitehouse.gov', source_kind='policy', trust='A'))
    r = by_coin(a, 'MARKET')
    assert (r['level'], r['rule'], kindname(r), r['stream']) == ('P1', 'R5b', 'trade_policy', 'POLITICAL')
    assert 'P1' not in P(one(K.item(t, '2025-10-10 20:50', source='cnbc.com')))


def test_T18_R6b_shock_from_three_sources():
    """R6b: a POLITICAL or TRADFI shock from 3 different sources within 60 min is one MARKET P1 story row"""
    t = 'Missile strike hits oil terminal, invasion fears grow'
    rows = run([K.item(t, '2025-10-10 12:00', source='bbc.co.uk'), K.item(t, '2025-10-10 12:10', source='cnn.com'),
                K.item(t, '2025-10-10 12:15', source='aljazeera.com')])
    st = story_rows(rows)
    assert [(r['coin'], r['level'], r['rule']) for r in st] == [('MARKET', 'P1', 'R6b')]


def test_T19_R6_high_impact_release_two_rows_and_R9_medium():
    """R6 and sec 4b: a high-impact release (CPI) gives MARKET P1 rows 30 min before and at the time; a medium one (PPI) gives one P2 row
    at the time and no alert"""
    cal = [dict(utc_ts=str(K.us('2025-09-11 12:30') // US), event_type='CPI', event_name='Consumer Price Index, August 2025', known_since_us=str(K.us('2025-08-01 00:00'))),
           dict(utc_ts=str(K.us('2025-09-10 12:30') // US), event_type='PPI', event_name='Producer Price Index, August 2025', known_since_us=str(K.us('2025-08-01 00:00')))]
    items = AD.macro_items(cal, S)
    rows = run(items)
    cpi = sorted((r['known_at_utc'], r['level'], r['rule'], r['coin']) for r in rows if 'Consumer' in r['title'])
    assert cpi == [(K.us('2025-09-11 12:00'), 'P1', 'R6', 'MARKET'), (K.us('2025-09-11 12:30'), 'P1', 'R6', 'MARKET')]
    ppi = sorted((r['known_at_utc'], r['level']) for r in rows if 'Producer' in r['title'])
    assert ppi == [(K.us('2025-09-10 12:30'), 'P2')]
    assert all(r['time_rule'] == 'SCHEDULE' and r['family'] == 'CALENDAR' for r in rows)


def test_T20_P2_rules():
    """R7 any other venue item about our coin (maintenance, unlock) is P2; R8 a story about our coin by symbol or unique name is P2; R8
    a story of any stream reaching 3 sources within 6 h is a P2 story row"""
    a = one(K.item('Binance Will Support the Solana (SOL) Network Upgrade, Wallet Maintenance', '2025-10-10 12:00', **VEN))
    assert (by_coin(a, 'SOL')['level'], by_coin(a, 'SOL')['rule']) == ('P2', 'R7')
    b = one(K.item('Solana developers publish new validator client', '2025-10-10 12:00'))
    assert (by_coin(b, 'SOL')['level'], by_coin(b, 'SOL')['rule']) == ('P2', 'R8')
    t = 'Stablecoin issuers report record supply growth this quarter'
    rows = run([K.item(t, '2025-10-10 08:00', source='coindesk.com'), K.item(t, '2025-10-10 10:00', source='theblock.co'),
                K.item(t, '2025-10-10 13:30', source='decrypt.co')])
    st = story_rows(rows)
    assert [(r['level'], r['rule']) for r in st] == [('P2', 'R8')]
    assert st[0]['n_sources'] == 3


def test_T21_P3_and_P0_rules():
    """R10 generic-name matches and single-source stories are P3; R11 OTHER and no stream words are P0"""
    gen = [c for c, ph, q in S.coins if q == 'generic' and c in RO and len(ph) > 2] if K.IMPL == 'toy' else \
        [(r['coin'], r['phrase']) for r in K.read_tsv(S.coins_path) if r['quality'] == 'generic' and r['coin'] in RO and len(r['phrase']) > 2]
    assert gen, 'no generic coin phrase of the test roster to plant'
    c, ph = (gen[0], [p for cc, p, q in S.coins if cc == gen[0] and q == 'generic'][0]) if K.IMPL == 'toy' else gen[0]
    r = by_coin(one(K.item('Scientists study %s physics in new lab' % ph, '2025-10-10 12:00')), c)
    assert (r['level'], r['quality']) == ('P3', 'generic')
    r = one(K.item('Stablecoin rules pass the Senate', '2025-10-10 12:00'))
    assert P(r) == ['P3']
    r = one(K.item('Local bakery wins regional pie contest', '2025-10-10 12:00'))
    assert P(r) == ['P0']


def test_T22_first_matching_rule_wins():
    """sec 4 step 4: first matching rule wins: a futures delisting is also 'a venue item about our coin' (R7) but must be R1"""
    r = by_coin(one(K.item('Binance Futures Will Delist USDT-M XPLUSDT Perpetual Contract', '2025-10-10 12:00', symbols='XPLUSDT',
                           **VEN)), 'XPL')
    assert r['rule'] == 'R1'


def test_T23_freshness_and_first_poll_guards():
    """P1 guards: P1 only when published within 60 min before known_at; never when first_poll_after_start = 1"""
    t = 'Binance Futures Will Delist USDT-M XPLUSDT Perpetual Contract'
    ok = one(K.item(t, '2025-10-10 12:00', published='2025-10-10 11:01', symbols='XPLUSDT', **VEN))
    old = one(K.item(t, '2025-10-10 12:00', published='2025-10-10 10:59', symbols='XPLUSDT', **VEN))
    first = one(K.item(t, '2025-10-10 12:00', symbols='XPLUSDT', first_poll=1, **VEN))
    assert by_coin(ok, 'XPL')['level'] == 'P1'
    assert 'P1' not in P(old) and 'P1' not in P(first)


def test_T24_gdelt_single_site_capped_at_P2_official_site_allowed():
    """QUANT MUST 1 / sec 4: a single-site GDELT row (trust C) is at most P2, even a delisting or an exploit by name; a GDELT row from an
    official site (trust A) can be P1 (R5b)"""
    a = one(K.gdelt('Binance Futures Will Delist USDT-M XPLUSDT Perpetual Contract', '2025-10-10 12:00', site='binance.com'))
    assert by_coin(a, 'XPL')['level'] == 'P2' and kindname(by_coin(a, 'XPL')) == 'delisting'
    b = one(K.gdelt('Hyperliquid bridge exploit drained, deposits paused', '2025-10-10 12:00', site='cryptonews.com'))
    assert 'P1' not in P(a) and 'P1' not in P(b)
    c = one(K.gdelt('President imposes additional 100% tariff on imports from China', '2025-10-10 21:30', site='whitehouse.gov',
                    gfile='political'))
    assert by_coin(c, 'MARKET')['level'] == 'P1' and by_coin(c, 'MARKET')['rule'] == 'R5b'


def test_T25_political_file_only_shock_words_above_P3():
    """sec 2 + STRATEGY final note 2: rows of the political file can be above P3 only when they hit the R5b/R6b shock words; a political
    story of 3 sites in 60 min without them stays at P3 or lower; with them it is P1"""
    t = 'Senate committee debates farm bill amendments on election year'
    rows = run([K.gdelt(t, '2025-10-10 12:00', site='a.com', gfile='political'), K.gdelt(t, '2025-10-10 12:15', site='b.com', gfile='political'),
                K.gdelt(t, '2025-10-10 12:30', site='c.com', gfile='political')])
    assert all(r['level'] in ('P3', 'P0') for r in rows), [(r['level'], r['rule']) for r in rows]
    t = 'Missile strike on capital, invasion feared, says defense ministry'
    rows = run([K.gdelt(t, '2025-10-10 12:00', site='a.com', gfile='political'), K.gdelt(t, '2025-10-10 12:15', site='b.com', gfile='political'),
                K.gdelt(t, '2025-10-10 12:30', site='c.com', gfile='political')])
    assert 'P1' in P(story_rows(rows))


# ---------------------------------------------------------------- step 5: stories
def test_T26_story_join_rules():
    """sec 4 step 5: an item joins an earlier item's story (same coin or MARKET, within 6 h) when the title word sets overlap 60 pct;
    cluster_id = the first item's id; n_sources = different sources (one source twice counts once). Plants only cases both readings
    of 'overlap' agree on (READING in INTERFACE)"""
    a = K.item('Solana validators approve Alpenglow consensus upgrade', '2025-10-10 12:00', source='coindesk.com')
    b = K.item('Solana validators approve Alpenglow upgrade vote', '2025-10-10 12:30', source='theblock.co')       # 4 of 5 shared
    c = K.item('Solana validators approve Alpenglow consensus upgrade', '2025-10-10 12:40', source='coindesk.com')   # same source again
    d = K.item('Solana price rallies on ETF hopes', '2025-10-10 12:50', source='decrypt.co')                         # 1 of 5
    e = K.item('Solana validators approve Alpenglow consensus upgrade', '2025-10-10 18:01', source='cointelegraph.com')  # > 6 h after a
    rows = {r['item_id']: r for r in item_rows(run([a, b, c, d, e])) if r['coin'] == 'SOL'}
    assert rows[b['item_id']]['cluster_id'] == a['item_id'] and rows[b['item_id']]['n_sources'] == 2
    assert rows[c['item_id']]['cluster_id'] == a['item_id'] and rows[c['item_id']]['n_sources'] == 2
    assert rows[d['item_id']]['cluster_id'] == d['item_id'] and rows[d['item_id']]['n_sources'] == 1
    assert rows[e['item_id']]['cluster_id'] != a['item_id']
    btc = K.item('Solana validators approve Alpenglow consensus upgrade', '2025-10-10 12:05', source='x.com')
    other = [r for r in item_rows(run([K.item('Bitcoin validators approve Alpenglow consensus upgrade', '2025-10-10 12:00'), btc]))]
    assert by_coin(other, 'SOL')['cluster_id'] == btc['item_id']                                                   # another coin: no join


def test_T27_third_source_story_row_spread():
    """sec 4 step 5 (STRATEGY change 2): when a story reaches 3 sources ONE more row is written at the third source's known_at, with
    spread_min = minutes from the first source to the third; a fourth source writes no second story row"""
    t = 'Ethereum Foundation sells 10,000 ETH to fund research'
    its = [K.item(t, '2025-10-10 12:00', source='a.com'), K.item(t, '2025-10-10 12:07', source='b.com'),
           K.item(t, '2025-10-10 12:21', source='c.com'), K.item(t, '2025-10-10 12:30', source='d.com')]
    st = [r for r in story_rows(run(its)) if r['coin'] == 'ETH']
    assert len(st) == 1
    assert st[0]['known_at_utc'] == K.us('2025-10-10 12:21') and abs(float(st[0]['spread_min']) - 21.0) < 1e-6
    assert st[0]['cluster_id'] == its[0]['item_id'] and st[0]['n_sources'] == 3


# ---------------------------------------------------------------- section 3: when it was received
def test_T28_gdelt_known_at_is_batch_plus_D():
    """sec 3: GDELT known_at = batch stamp + D (D from the rules file, never under 900 s), time_rule BATCH_D, published = batch,
    published_conf BATCH; a D under 900 is refused"""
    rd = K.FakeReaderV2([('crypto', '20251010161500-27', 'marketscreener.com', 'https://m.com/x', 'Bitcoin slides as tariff fears grow')])
    it = AD.gdelt_items(rd, 20251010, S)
    assert len(it) == 1
    x = it[0]
    assert S.batch_delay_s >= 900
    assert x['published_us'] == K.us('2025-10-10 16:15') and x['known_at_us'] == K.us('2025-10-10 16:15') + S.batch_delay_s * US
    assert (x['time_rule'], x['published_conf'], x['family'], x['trust']) == ('BATCH_D', 'BATCH', 'GDELT', 'C')
    assert x['item_id'] == K.sha16('20251010161500-27')
    bad = os.path.join(os.environ.get('TMPDIR', '/tmp'), 'rules_D600_%d.tsv' % os.getpid())
    txt = open(S.rules_path, encoding='utf-8').read()
    txt2 = re.sub(r'(?m)^(batch_delay_s)\t\d+', r'\1\t600', txt)
    assert txt2 != txt, 'the rules file must carry batch_delay_s as a row (key<TAB>value)'
    open(bad, 'w', encoding='utf-8').write(txt2)
    with pytest.raises(ValueError):
        NC.load_settings(bad, S.coins_path)


def test_T29_midnight_row_day_is_known_at_day(tmp_path):
    """sec 3: a row's day is its known_at's UTC day: the 23:45 batch of the 10 Oct file (+ 900 s) is a row of 11 Oct"""
    rd = K.FakeReaderV2([('crypto', '20251010234500-5', 'cointelegraph.com', 'https://c.com/1', 'Bitcoin ETF outflows hit a record'),
                         ('crypto', '20251010120000-6', 'cointelegraph.com', 'https://c.com/2', 'Ethereum ETF inflows hit a record')])
    f = lambda D: AD.gdelt_items(rd, D, S)
    p10 = NC.history_day(20251010, f, S, K.roster_for_day, str(tmp_path))
    p11 = NC.history_day(20251011, f, S, K.roster_for_day, str(tmp_path))
    r10, r11 = NC.read_class_csv(p10), NC.read_class_csv(p11)
    assert {r['url'] for r in r10} == {'https://c.com/2'}
    assert {r['url'] for r in r11} == {'https://c.com/1'}
    assert all(r['known_at_utc'] >= K.us('2025-10-11 00:00') for r in r11)


def test_T30_feed_known_at_never_backdated():
    """sec 3: FEED known_at = our first sight; never moved to published; time_rule FIRST_SEEN"""
    it = K.item('Binance Will List Monad (MON)', '2025-10-10 12:00:07', published='2025-10-10 11:59:00', **VEN)
    rows = one(it)
    assert all(r['known_at_utc'] == K.us('2025-10-10 12:00:07') and r['published_utc'] == K.us('2025-10-10 11:59') for r in rows)
    assert all(r['time_rule'] == 'FIRST_SEEN' for r in rows)
    feed = AD.feed_items([dict(item_id='abc', source='binance_cms', source_kind='venue', trust='A', published_utc=str(K.us('2025-10-10 11:59')),
                               published_conf='PUBLISHER', known_at_utc=str(K.us('2025-10-10 12:00:07')), first_poll_after_start='0',
                               title='Binance Will List Monad (MON)', url='https://b.com/1', symbols='', body_hint='')])
    assert feed[0]['known_at_us'] == K.us('2025-10-10 12:00:07') and feed[0]['family'] == 'FEED' and feed[0]['time_rule'] == 'FIRST_SEEN'


def test_T31_calendar_known_since_not_before():
    """sec 3 + 4b: calendar alert row = release - 30 min, release row = release; NEWS.C01 never counts a release before we had its
    date (known_since)"""
    t = K.us('2025-10-24 12:30')
    items = AD.macro_items([dict(utc_ts=str(t // US), event_type='CPI', event_name='Consumer Price Index, September 2025',
                                 known_since_us=str(K.us('2025-10-24 06:00')))], S)
    assert sorted((x['row_type'], x['known_at_us']) for x in items) == [('alert', t - 1800 * US), ('release', t)]
    v = NC.minute_values([], 20251024, ['MARKET'], S, calendar_items=items)['NEWS.C01']['MARKET']
    k5, k7 = 5 * 60, 7 * 60
    assert v[k5][0] is None and v[k7][0] == (t - K.us('2025-10-24 07:00')) // US


def test_T32_publisher_lag_rule():
    """sec 3: Binance history (A4) rows: known_at = release + L (120 s until measured), time_rule PUBLISHER_LAG"""
    assert S.publisher_lag_s == 120


def test_T33_row_in_two_files_is_one_item():
    """sec 2 A2: item_id = sha16(GKGRECORDID): a row in two files (crypto and macro) is one item"""
    rd = K.FakeReaderV2([('crypto', '20251010160000-253', 'newsday.com', 'https://n.com/1', 'Dow drops 456 after tariff threat; bitcoin slides'),
                         ('macro', '20251010160000-253', 'newsday.com', 'https://n.com/1', 'Dow drops 456 after tariff threat; bitcoin slides')])
    it = AD.gdelt_items(rd, 20251010, S)
    assert len(it) == 1 and it[0]['gdelt_file'] == 'crypto'


def test_T34_no_title_rows_kept_and_never_matched():
    """LAYERS reader v2: empty titles come as NO_TITLE: the row is kept and classified as if the title were empty"""
    rd = K.FakeReaderV2([('crypto', '20251010160000-9', 'example.com', 'https://e.com/bitcoin-etf', '')])
    it = AD.gdelt_items(rd, 20251010, S)
    assert len(it) == 1 and it[0]['title'] == 'NO_TITLE'
    a = one(it[0])
    b = one(dict(it[0], title=''))
    strip = lambda rs: [{k: v for k, v in r.items() if k != 'title'} for r in rs]
    assert strip(a) == strip(b)


# ---------------------------------------------------------------- section 6: live = history, no look-ahead
def batch_items():
    t = 'Bitcoin slides as tariff fears grow'
    out = [K.gdelt(t if i % 3 else 'Ethereum ETF outflows rise %d' % i, '2025-10-10 16:15', site='s%d.com' % i, gfile='crypto') for i in range(30)]
    out += [K.gdelt('Bitcoin slides as tariff fears grow', '2025-10-10 16:30', site='s%d.com' % i) for i in range(30, 40)]
    return out


def test_T35_order_shuffled_batch_same_rows():
    """sec 6.4: a GDELT batch fed in shuffled order gives the same rows (classify in (known_at, item_id) order)"""
    its = batch_items()
    base = sha_rows(sorted(run(its), key=lambda r: (r['known_at_utc'], r['item_id'], r['row'])))
    for seed in (1, 2, 3):
        sh = its[:]
        random.Random(seed).shuffle(sh)
        assert sha_rows(sorted(run(sh), key=lambda r: (r['known_at_utc'], r['item_id'], r['row']))) == base


def test_T36_prefix_cut_never_changes_earlier_rows():
    """sec 6.5: cutting all items after t never changes a row at or before t"""
    its = batch_items() + [K.item('Solana validators approve upgrade %d' % i, K.us('2025-10-10 12:00') + i * 600 * US,
                                  source='s%d.com' % (i % 5)) for i in range(40)]
    full = run(its)
    for t in (K.us('2025-10-10 14:00'), K.us('2025-10-10 16:30'), K.us('2025-10-10 18:00')):
        cut = run([x for x in its if x['known_at_us'] <= t])
        want = [r for r in full if r['known_at_utc'] <= t]
        assert sha_rows(sorted(cut, key=lambda r: (r['known_at_utc'], r['item_id'], r['row']))) == \
            sha_rows(sorted(want, key=lambda r: (r['known_at_utc'], r['item_id'], r['row'])))


def test_T37_known_at_plant_after_changes_nothing():
    """sec 1.3 + TOOL_DESIGN 6.1: a huge plant (40 sources of the same story) known 1 s after t changes no row at or before t"""
    t0 = K.us('2025-10-10 12:00')
    base = [K.item('Hyperliquid bridge exploit drained, deposits paused', t0, source='coindesk.com')]
    plant = [K.item('Hyperliquid bridge exploit drained, deposits paused', t0 + 1 * US, source='p%d.com' % i) for i in range(40)]
    a = [r for r in run(base) if r['known_at_utc'] <= t0]
    b = [r for r in run(base + plant) if r['known_at_utc'] <= t0]
    assert sha_rows(a) == sha_rows(b)


def two_days():
    """items of 9 and 10 Oct with stories across the midnight seam, and the 6 h trap of the READING in INTERFACE"""
    t = 'Ethereum staking ETF filing draws record interest'
    its = [K.item(t, '2025-10-09 17:00', source='a.com'),           # older than 6 h at the seam's third item
           K.item(t, '2025-10-09 18:30', source='b.com'),
           K.item(t, '2025-10-10 00:15', source='c.com'),
           K.item(t, '2025-10-10 00:20', source='d.com')]
    u = 'Solana validators approve Alpenglow consensus upgrade'
    its += [K.item(u, '2025-10-09 23:10', source='a.com'), K.item(u, '2025-10-09 23:50', source='b.com'),
            K.item(u, '2025-10-10 00:05', source='c.com')]
    its += [K.item('Bitcoin hashrate hits record %d' % i, K.us('2025-10-09 20:00') + i * 1800 * US, source='h%d.com' % (i % 4))
            for i in range(14)]
    return its


def file_day(its):
    """items_for_day for planted FEED items: the file day of a feed item is its known_at day"""
    return lambda D: [x for x in its if K.utc_day(x['known_at_us']) == D]


def test_T38_day_seam_D_alone_equals_D1_plus_D(tmp_path):
    """sec 6.3 (QUANT MUST 3): classifying day D alone (with D-1's 6 h tail) gives the same rows as D-1 and D in one run"""
    its = two_days()
    p = NC.history_day(20251010, file_day(its), S, K.roster_for_day, str(tmp_path / 'alone'))
    alone = NC.read_class_csv(p)
    both = [r for r in run(its) if r['known_at_utc'] >= K.us('2025-10-10 00:00')]
    w = os.path.join(str(tmp_path), 'both.csv')
    NC.write_class_csv(sorted(both, key=lambda r: (r['known_at_utc'], r['item_id'], r['row'])), w)
    assert K.sha16_file(p) == K.sha16_file(w), 'D alone differs from D-1 + D'


def test_T39_one_code_path_no_rule_words_in_live_or_adapters():
    """sec 6.1: the live process and the history job import the same classify() and driver; neither has rule code of its own (no word
    of the rules file inside news_class_live.py or adapters_v1.py)"""
    words = set()
    for ln in open(S.rules_path, encoding='utf-8'):
        p = ln.rstrip('\n').split('\t')
        if len(p) >= 2 and not ln.startswith('#'):
            words |= {w.lower() for w in re.split(r'[|;,]', p[-1]) if len(w) >= 5 and not re.fullmatch(r'[\d.]+', w)}
    for f in ('news_class_live.py', 'adapters_v1.py'):
        src = open(os.path.join(K.IMPL_DIR, f), encoding='utf-8').read()
        code = '\n'.join(ln for ln in src.splitlines() if not ln.strip().startswith('#'))
        code = re.sub(r'"""(.|\n)*?"""', '', code).lower()
        hits = sorted(w for w in words - {'crypto', 'macro', 'political'} if re.search(r'["\']' + re.escape(w) + r'["\']', code))
        assert not hits, '%s holds rule words of its own: %s' % (f, hits[:10])
    live = open(os.path.join(K.IMPL_DIR, 'news_class_live.py'), encoding='utf-8').read()
    assert re.search(r'^\s*(import news_class|from news_class import)', live, re.M) and 'classify' in live


def live_items():
    its = []
    base = K.us('2025-10-10 00:00')
    for i in range(120):
        k = base + i * 700 * US
        t = ['Hyperliquid bridge exploit drained, deposits paused', 'Solana validators approve Alpenglow consensus upgrade',
             'Binance Will List Monad (MON)', 'Stablecoin rules pass the Senate'][i % 4]
        its.append(K.item(t, k, source=['coindesk.com', 'theblock.co', 'decrypt.co', 'binance_cms'][i % 4],
                          source_kind='venue' if i % 4 == 3 else 'desk', trust='A' if i % 4 == 3 else 'B',
                          first_poll=1 if i < 4 else 0))
    return its


def feed_live(root, its, stops=(), mode='WARM'):
    """the live process fed in 2-s steps; stopped and started again at each index in stops"""
    lp = LV.LiveProcess(root, S, K.roster_for_day, mode='COLD')
    seen = []
    for i, it in enumerate(its):
        if i in stops:
            lp.stop()
            lp = LV.LiveProcess(root, S, K.roster_for_day, mode=mode, seen_items=list(seen))
            lp.step(list(seen[-5:]), it['known_at_us'])           # after a restart the feed re-delivers its last items: no row twice
        lp.step([it], it['known_at_us'] + 2 * US)
        seen.append(it)
    return lp.seal(20251010)


def test_T40_replay_equality_live_equals_history(tmp_path):
    """sec 6.2: the history job re-classifies tool 1's sealed day: its class.csv equals the live process's, row for row (sha16)"""
    its = live_items()
    pl = feed_live(str(tmp_path / 'live'), its)
    ph = NC.history_day(20251010, lambda D: [x for x in its if D == 20251010], S, K.roster_for_day, str(tmp_path / 'hist'))
    assert K.sha16_file(pl) == K.sha16_file(ph)
    assert os.path.basename(os.path.dirname(pl)) == NC.class_name(S)


@pytest.mark.parametrize('mode', ['WARM', 'COLD'])
def test_T41_restart_warm_and_cold_equal_unbroken(tmp_path, mode):
    """sec 6.6: stopping the live process mid-day and starting it again (WARM and COLD) gives the same rows as an unbroken run"""
    its = live_items()
    a = feed_live(str(tmp_path / 'a'), its)
    b = feed_live(str(tmp_path / 'b'), its, stops=(17, 61, 62), mode=mode)
    assert K.sha16_file(a) == K.sha16_file(b)


def test_T42_echo_feed_and_gdelt_same_coin_stream_kind():
    """sec 6.7: a desk story seen live (FEED) and later in GDELT with the same link gets the same coin, stream and kind"""
    for t in ('Stablecoin rules pass the Senate after long debate', 'Ethereum ETF inflows hit a record',
              'New sanctions on Russian oil exports announced'):
        f = one(K.item(t, '2025-10-10 12:00', url='https://www.reuters.com/x'))
        g = one(K.gdelt(t, '2025-10-10 12:30', site='reuters.com', url='https://www.reuters.com/x'))
        key = lambda rs: sorted((r['coin'], r['stream'], r['kind']) for r in item_rows(rs))
        assert key(f) == key(g), t


def test_T43_determinism_two_builds_same_sha(tmp_path):
    """sec 8 + TOOL_DESIGN 5: same days, rules, coin file and roster give the same sha16s (class.csv and the minute values)"""
    its = two_days()
    a = NC.history_day(20251010, file_day(its), S, K.roster_for_day, str(tmp_path / 'a'))
    b = NC.history_day(20251010, file_day(its), S, K.roster_for_day, str(tmp_path / 'b'))
    assert K.sha16_file(a) == K.sha16_file(b)
    rows = NC.read_class_csv(a)
    m1 = json.dumps(NC.minute_values(rows, 20251010, RO + ['MARKET'], S), sort_keys=True, default=str)
    m2 = json.dumps(NC.minute_values(NC.read_class_csv(b), 20251010, RO + ['MARKET'], S), sort_keys=True, default=str)
    assert K.sha16(m1) == K.sha16(m2)


# ---------------------------------------------------------------- section 5: the research values (NEWS.COIN)
def row(level, coin, known, family='GDELT', kind='other', n_sources=1, match='symbol', quality='unique', published=None, cid=None,
        trust='C'):
    k = known if isinstance(known, int) else K.us(known)
    p = k if published is None else (published if isinstance(published, int) else K.us(published))
    return dict(item_id=cid or K.sha16('%s%s%d' % (level, coin, k)), row=0, coin=coin, stream='COIN' if coin != 'MARKET' else 'CRYPTO',
                kind=NC.KINDS.index(kind), level=level, rule='R8', match=match, quality=quality, cluster_id=cid or K.sha16('c%s%d' % (coin, k)),
                n_sources=n_sources, spread_min='', source='x', source_kind='desk', family=family, trust=trust, published_utc=p,
                known_at_utc=k, time_rule='BATCH_D', first_poll_after_start=0, title='t', url='u', rules_sha=S.rules_sha, roster_sha=RSHA)


def mv(rows, coins=('BTC', 'MARKET'), D=20251010, **kw):
    return NC.minute_values(rows, D, list(coins), S, **kw)


def test_T44_minute_end_rule():
    """sec 5: one value per minute at the minute end: an item known at 12:00:30 is in the 12:01 value, not the 12:00 one"""
    v = mv([row('P1', 'BTC', '2025-10-10 12:00:30')])['NEWS.G01']['BTC']
    assert v[720][0] == 0 and v[721][0] == 1


def test_T45_families_never_pooled():
    """LAB1 (NEWS_CODES_V1): G codes count GDELT rows only, F codes feed rows only; calendar rows are in neither"""
    rs = [row('P1', 'BTC', '2025-10-10 12:00', family='GDELT'), row('P1', 'BTC', '2025-10-10 12:00', family='FEED'),
          row('P1', 'BTC', '2025-10-10 12:00', family='FEED', cid='zz'), row('P1', 'MARKET', '2025-10-10 12:00', family='CALENDAR')]
    v = mv(rs)
    assert v['NEWS.G01']['BTC'][721][0] == 1 and v['NEWS.F01']['BTC'][721][0] == 2
    assert v['NEWS.G01']['MARKET'][721][0] == 0 and v['NEWS.F01']['MARKET'][721][0] == 0


def test_T46_windows_counts_and_seconds_since():
    """sec 5 codes 01 to 12: the 15 and 60 min windows, seconds since the last P1 and P2 (absent with a reason past 24 h), the most
    sources in one story, the kind groups"""
    t = K.us('2025-10-10 12:00')
    rs = [row('P1', 'BTC', t - 899 * US), row('P1', 'BTC', t - 901 * US), row('P2', 'BTC', t - 60 * US, n_sources=4),
          row('P3', 'BTC', t - 3599 * US, kind='security'), row('P3', 'BTC', t - 3601 * US, kind='security'),
          row('P2', 'BTC', t - 120 * US, kind='trade_policy'), row('P0', 'BTC', t - 10 * US)]
    v = mv(rs)
    k = 720
    g = lambda c: v[c]['BTC'][k][0]
    assert g('NEWS.G01') == 1 and g('NEWS.G02') == 2 and g('NEWS.G03') == 5
    assert g('NEWS.G04') == 899 and g('NEWS.G05') == 60 and g('NEWS.G06') == 4
    assert g('NEWS.G07') == 1 and g('NEWS.G10') == 1 and g('NEWS.G12') >= 1
    e = mv([])['NEWS.G04']['BTC'][k]
    assert e[0] is None and e[1]


def test_T47_market_values_on_the_market_row():
    """NEWS_CODES_V1: market values on the coin row MARKET (as Z2)"""
    v = mv([row('P1', 'MARKET', '2025-10-10 12:00', kind='trade_policy', match='none', quality='')])
    assert v['NEWS.G01']['MARKET'][720][0] == 1 and v['NEWS.G01']['BTC'][720][0] == 0


def test_T48_schedule_codes():
    """NEWS.C01 seconds to the next P1 release (absent beyond 24 h), C02 since the last (absent beyond 24 h), C03 seconds to the next
    crypto calendar event of the coin (absent beyond 7 days)"""
    t = K.us('2025-10-10 12:30')
    cal = [dict(row_type='release', impact='P1', stream='TRADFI', release_us=t, known_since_us=0, coin='MARKET'),
           dict(row_type='release', impact='P2', stream='CRYPTO', release_us=K.us('2025-10-15 08:00'), known_since_us=0, coin='BTC')]
    v = mv([], calendar_items=cal)
    assert v['NEWS.C01']['MARKET'][720][0] == 1800 and v['NEWS.C02']['MARKET'][760][0] == 600
    assert v['NEWS.C01']['MARKET'][0][0] == t // US - K.us('2025-10-10 00:00') // US
    v2 = mv([], D=20251012, calendar_items=cal)
    assert v2['NEWS.C01']['MARKET'][0][0] is None and v2['NEWS.C02']['MARKET'][0][0] is None
    assert v['NEWS.C03']['BTC'][0][0] == (K.us('2025-10-15 08:00') - K.us('2025-10-10 00:00')) // US
    v3 = mv([], D=20251007, calendar_items=cal)
    assert v3['NEWS.C03']['BTC'][0][0] is None


def test_T49_labels_look_30_min_and_wait_60():
    """STRATEGY change 4 + NEWS_CODES_V1: GL01 = kind group of the nearest P1/P2 story about the coin or MARKET PUBLISHED within 30 min
    of the minute (0 = none); GL02 signed seconds; a label uses only rows known within 60 min after the minute"""
    t = K.us('2025-10-10 12:00')
    rs = [row('P2', 'BTC', t + 1200 * US, published=t + 600 * US, kind='security')]
    v = mv(rs)
    assert v['NEWS.GL01']['BTC'][720][0] == 1 and v['NEWS.GL02']['BTC'][720][0] == 600
    late = [row('P2', 'BTC', t + 3700 * US, published=t + 600 * US, kind='security')]
    assert mv(late)['NEWS.GL01']['BTC'][720][0] == 0
    far = [row('P2', 'BTC', t + 1900 * US, published=t + 1860 * US, kind='security')]
    assert mv(far)['NEWS.GL01']['BTC'][720][0] == 0
    mk = [row('P1', 'MARKET', t - 300 * US, published=t - 300 * US, kind='trade_policy')]
    assert mv(mk)['NEWS.GL01']['BTC'][720][0] == 4 and mv(mk)['NEWS.GL02']['BTC'][720][0] == -300
    assert NC.LABEL_KNOWN_AFTER_S == 3600


LIVE_DIRS = [os.path.join(K.R, 'team', 'LIVELAYER', 'code'), os.path.join(K.R, 'team', 'RESEARCH', 'tools', 'alarms'),
             os.path.join(K.R, 'team', 'RESEARCH', 'tools', 'alarm_screen')]


def test_T50_labels_never_reach_a_live_gate(tmp_path):
    """QUANT final note + NEWS_CODES_V1: NEWS.GL*/FL* are labels: role 'label' in the catalog, absent from live values and from the live
    files (now.json, segments), and no live layer or alarm code names them"""
    cat = {c['code']: c['role'] for c in NC.catalog_codes()}
    assert all(cat[c] == 'label' for c in ('NEWS.GL01', 'NEWS.GL02', 'NEWS.FL01', 'NEWS.FL02'))
    assert sum(r == 'label' for r in cat.values()) == 4
    v = mv([row('P2', 'BTC', '2025-10-10 12:00', kind='security')], live=True)
    assert not [c for c in v if re.match(r'NEWS\.[GF]L\d', c)]
    feed_live(str(tmp_path / 'l'), live_items()[:20])
    for dp, _, fs in os.walk(str(tmp_path / 'l')):
        for f in fs:
            assert not re.search(r'NEWS\.[GF]L\d|XL0', open(os.path.join(dp, f), encoding='utf-8', errors='replace').read()), f
    hits = []
    for d in LIVE_DIRS:
        for dp, _, fs in os.walk(d):
            for f in fs:
                if f.endswith('.py') and '.pre_' not in f:
                    if re.search(r'NEWS\.[GFX]L\d', open(os.path.join(dp, f), encoding='utf-8', errors='replace').read()):
                        hits.append(os.path.join(dp, f))
    assert not hits, 'live or alarm code names a news label: %s' % hits


def test_T51_coverage_symbol_or_unique_30_days_across_month():
    """sec 5 X13 (STRATEGY change 3): coverage = rows matched to the coin by symbol or unique name in the last 30 days (generic matches do
    not count); the window crosses the month seam; 0 means no coverage"""
    rs = [row('P3', 'BTC', '2025-09-12 10:00', match='symbol'), row('P3', 'BTC', '2025-09-20 10:00', match='phrase', quality='unique'),
          row('P3', 'BTC', '2025-09-25 10:00', match='phrase', quality='generic'), row('P3', 'BTC', '2025-10-09 10:00', match='symbol')]
    v = mv(rs, D=20251010)['NEWS.G13']['BTC']
    assert v[0][0] == 3
    v2 = mv(rs, D=20251013)['NEWS.G13']['BTC']
    assert v2[0][0] == 2
    assert mv([], D=20251010, coins=('SOL',))['NEWS.G13']['SOL'][0][0] == 0


# ---------------------------------------------------------------- section 4c: the attention budget
def bline(level, coin, known, n=1, trust='B', cid=None):
    r = row(level, coin, known, n_sources=n, trust=trust, cid=cid)
    return r


def test_T52_budget_P2_hour_and_coin_caps_P1_never_dropped():
    """sec 4c: P2 at most 12 lines an hour across all streams and at most 2 per coin in 6 h; when over, most sources, then trust, then
    earliest stay; the rest go to 'more' (with P3); P1 never dropped; one line per story; newest first"""
    t = K.us('2025-10-10 12:00')
    coins = ['BTC', 'ETH', 'BCH', 'SOL', 'XPL', 'PEPE', 'Q', 'MON', 'HYPE', 'DOGE', 'LINK', 'XRP', 'MARKET']
    p2 = [bline('P2', coins[i], t + i * 60 * US, n=2, cid='s%02d' % i) for i in range(13)]
    p2[12]['n_sources'] = 1                                   # the weakest of 13 goes to more
    p1 = [bline('P1', 'BTC', t + i * 30 * US, cid='p%02d' % i) for i in range(30)]
    btc = [bline('P2', 'BTC', K.us('2025-10-10 15:00') + i * 60 * US, n=3, cid='b%d' % i) for i in range(5)]
    dup = [dict(bline('P2', 'ETH', t + 5 * US, n=2, cid='s01'), item_id='other')]
    p3 = [bline('P3', 'SOL', t, cid='q1')]
    b = NC.budget(p2 + p1 + dup + p3, K.us('2025-10-10 14:00'), S)
    live, more = b['live'], b['more']
    assert sum(x['level'] == 'P1' for x in live) == 30
    assert sum(x['level'] == 'P2' for x in live) == 12 and 's12' in [x['cluster_id'] for x in more]
    assert len([x for x in live if x['cluster_id'] == 's01']) == 1
    assert 'q1' in [x['cluster_id'] for x in more] and 'q1' not in [x['cluster_id'] for x in live]
    assert [x['known_at_utc'] for x in live] == sorted([x['known_at_utc'] for x in live], reverse=True)
    b2 = NC.budget(btc, K.us('2025-10-10 16:00'), S)
    assert sum(x['coin'] == 'BTC' and x['level'] == 'P2' for x in b2['live']) == 2
    assert not [x for x in b['live'] + b['more'] if x['level'] == 'P0']


# ---------------------------------------------------------------- section 4b: the calendars
def test_T53_date_rule_on_venue_texts():
    """sec 4b: the date pattern rule reads the dated events inside A items (planted Binance, Bybit, OKX phrasings)"""
    want = K.us('2026-10-30 08:00')
    for t in ('Binance Futures will close all positions and delist XPLUSDT on 2026-10-30 at 08:00 (UTC).',
              'Bybit will delist XPLUSDT Perpetual Contract on Oct 30, 2026, 8:00AM UTC.',
              'OKX will delist XPL spot trading pairs at 8:00 am UTC on October 30, 2026.'):
        assert NC.date_in_text(t) == want, t
    assert NC.date_in_text('Binance lists a new token today') is None


EXPIRY_KEY = ['2025-09-26', '2025-10-31', '2025-11-28', '2025-12-26', '2026-01-30', '2026-02-27', '2026-03-27', '2026-04-24',
              '2026-05-29']


def test_T54_expiry_rules_last_friday():
    """sec 4b fixed rules: Deribit monthly and quarterly options expiry (last Friday 08:00 UTC; quarterly in Mar, Jun, Sep, Dec) and the
    CME bitcoin monthly expiry (last Friday), Sep 2025 to May 2026 (TEST1's list of last Fridays)"""
    ev = NC.expiry_events(20250901, 20260531)
    der = sorted(ev, key=lambda x: x['release_us'])
    d = [x for x in der if 'deribit' in x['name'].lower()]
    assert [K.us(s + ' 08:00') for s in EXPIRY_KEY] == [x['release_us'] for x in d]
    q = [x for x in d if 'quarter' in x['name'].lower()]
    assert sorted(x['release_us'] for x in q) == [K.us(s + ' 08:00') for s in ('2025-09-26', '2025-12-26', '2026-03-27')]
    cme = [x for x in der if 'cme' in x['name'].lower()]
    import datetime as dtm
    assert [dtm.datetime.utcfromtimestamp(x['release_us'] // US).strftime('%Y-%m-%d') for x in cme] == EXPIRY_KEY
    assert all(x['stream'] == 'CRYPTO' and x['coin'] == 'MARKET' for x in ev)


def test_T55_calendar_json_shape():
    """sec 4b + 5: calendar.json = {macro, crypto}, the last 7 days and the next 30 days, rows with event_id, time_utc, name, stream,
    coin, impact, source, trust, status, known_since_utc"""
    cal = AD.macro_items([dict(utc_ts=str(K.us('2025-10-24 12:30') // US), event_type='CPI', event_name='CPI'),
                          dict(utc_ts=str(K.us('2025-12-30 12:30') // US), event_type='CPI', event_name='far')], S)
    cal += NC.expiry_events(20251001, 20251130)
    j = NC.calendar_json([], cal, K.us('2025-10-20 00:00'))
    assert set(j) == {'macro', 'crypto'}
    assert [x['name'] for x in j['macro']] == ['CPI']
    assert {x['time_utc'] for x in j['crypto']} == {K.us('2025-10-31 08:00'), min(x['release_us'] for x in cal if 'CME' in x['name'] and x['release_us'] > K.us('2025-10-20 00:00'))}
    for x in j['macro'] + j['crypto']:
        assert {'event_id', 'time_utc', 'name', 'stream', 'coin', 'impact', 'source', 'trust', 'status', 'known_since_utc'} <= set(x)


# ---------------------------------------------------------------- answer keys (section 7.2) on stored data
def macro_key():
    return [(r['event_type'], K.us(r['release_utc'])) for r in K.read_tsv(os.path.join(K.FIX, 'MACRO_KEY_V1.tsv'))]


YEAR_MACROCAL = '${DATA_DRIVE}/judge_scratch/work_ARCH/roots/root_year52/volat-agent/forensics/knowledge/MACROCAL_V2.csv'


def key_as_calendar():
    """MACRO_KEY_V1 written as MACROCAL rows (utc_ts, event_type, event_name)"""
    return [dict(utc_ts=str(t // US), event_type=k, event_name='%s key' % k, known_since_us=str(t - 60 * 86400 * US)) for k, t in macro_key()]  # a vintage 60 days ahead (D08-02)


def key_misses(cal_rows):
    rows = run(AD.macro_items(cal_rows, S))
    got = {(r['known_at_utc'], r['level']) for r in rows if r['coin'] == 'MARKET' and r['family'] == 'CALENDAR'}
    miss = []
    for k, t in macro_key():
        for when in (t - 1800 * US, t):
            if (when, 'P1') not in got:
                miss.append('%s %s' % (k, K.utc_text(when)))
    return miss


def test_T56_macro_answer_key_P1_at_the_right_minute():
    """sec 7.2 + 4b: every high-impact release of the find window (MACRO_KEY_V1, 28 rows: CPI, jobs, FOMC statement and press
    conference) comes out MARKET P1 at release - 30 min and at the release minute"""
    miss = key_misses(key_as_calendar())
    assert not miss, 'answer key misses (%d): %s' % (len(miss), miss)


@pytest.mark.stored
@pytest.mark.skipif(not os.path.exists(YEAR_MACROCAL), reason='STORED: the year MACROCAL_V2 (WDBLACK) is not mounted')
def test_T56b_stored_year_calendar_holds_the_key():
    """sec 7.2 STORED: the calendar the history run reads (the year build's MACROCAL_V2 3f0ad13c) gives the same P1 rows as the key; each
    miss is named. Known 23 Oct: it lacks the 10 Dec 2025 FOMC press conference; the live repo's copy (7a7a2564) lacks 16 rows"""
    cal = [r for r in K.read_macrocal(YEAR_MACROCAL) if r['utc_ts'].strip().lstrip('-').isdigit()]
    miss = key_misses(cal)
    assert not miss, 'stored calendar misses (%d): %s' % (len(miss), miss)


def tariff_fixture():
    return [r for r in K.read_tsv(os.path.join(K.FIX, 'GDELT_20251010_TARIFF_V1.tsv'))]


def test_T57_tariff_shock_10_oct_2025_market_P1_at_the_right_minute():
    """sec 7.2 + STRATEGY change 1: the 10 Oct 2025 tariff cascade comes out MARKET P1 at the right minute: the first threat (Trump
    posted about 14:57Z; first GDELT rows in the 15:45 and 16:00 batches) gives a MARKET P1 known by 17:30Z, and the 100 pct tariff
    (posted about 20:50Z; GDELT from the 21:30 batch) gives another MARKET P1 known between 21:45Z and 23:00Z. Real rows of the stored
    day (fixture GDELT_20251010_TARIFF_V1, 1,259 rows of three files) through the GDELT adapter and the driver."""
    fx = tariff_fixture()
    rd = K.FakeReaderV2([(r['stream'], r['gkgrecordid'], r['site'], r['url'], '' if r['title'] == 'NO_TITLE' else r['title']) for r in fx])
    its = AD.gdelt_items(rd, 20251010, S)
    assert len(its) == len({r['gkgrecordid'] for r in fx})
    rows = run(its)
    p1 = sorted(r['known_at_utc'] for r in rows if r['coin'] == 'MARKET' and r['level'] == 'P1' and kindname(r) == 'trade_policy')
    assert p1, 'no MARKET P1 trade_policy row on 10 Oct 2025'
    first = [t for t in p1 if t >= K.us('2025-10-10 15:00')]
    assert first and first[0] <= K.us('2025-10-10 17:30'), 'first threat: first P1 at %s' % (first[:1])
    assert [t for t in p1 if K.us('2025-10-10 21:45') <= t <= K.us('2025-10-10 23:00')], 'the 100 pct tariff: no P1 21:45 to 23:00'
    early = [t for t in p1 if t < K.us('2025-10-10 15:00')]
    if early:
        print('WARN T57: %d MARKET P1 trade_policy rows before 15:00Z (crowding to check): %s' % (len(early), early[:5]))


def binance_fixture():
    p = os.path.join(K.FIX, 'GDELT_BINANCE_LISTINGS_V1.tsv')
    return K.read_tsv(p) if os.path.exists(p) else []


def test_T58_binance_listing_delisting_titles_known_answers():
    """sec 7.2: Binance listing news of our coins in the find window (stored GDELT titles, labelled by TEST1 by hand, fixture
    GDELT_BINANCE_LISTINGS_V1) comes out as listing, P1 or P2, right coin (single-site GDELT is capped at P2, so P2 is the answer);
    the 'Pepeto' and 'AlphaPepe' presale titles are NOT PEPE. Every miss is named"""
    fx = binance_fixture()
    roster = sorted({r['coin'] for r in fx} | set(RO))
    rf = lambda D: (roster, K.sha16(','.join(roster)))
    miss = []
    for r in fx:
        g = r['gkgrecordid']
        it = K.gdelt(r['title'], '%s-%s-%s %s:%s' % (g[:4], g[4:6], g[6:8], g[8:10], g[10:12]), site=r['site'])
        rows = [x for x in NC.run([it], S, rf) if x['coin'] == r['coin']]
        if r['expect'] == 'is_about':
            ok = rows and kindname(rows[0]) == r['kind'] and rows[0]['level'] in ('P1', 'P2')
        else:
            ok = not rows
        if not ok:
            miss.append((r['expect'], r['title'][:70], r['coin'], [(x['coin'], kindname(x), x['level']) for x in rows]))
    assert not miss, 'Binance key misses %d of %d: %s' % (len(miss), len(fx), miss[:10])


A4 = os.environ.get('NEWS_A4', '${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/news_class_v1/inputs/BINANCE_CMS_HISTORY_V1.tsv')
RDIR = os.environ.get('NEWS_ROSTER_DIR', '')


def week_rosters():
    out = {}
    for f in sorted(os.listdir(RDIR)):
        m = re.fullmatch(r'ROSTER_(\d{8})\.csv', f)
        if m:
            out[int(m.group(1))] = [ln.split(',')[1] for ln in open(os.path.join(RDIR, f)) if ln[:1].isdigit()]
    return out


def a4_expected(title, roster):
    """TEST1's own reading of a Binance title (not the build's): the coins named in '(XPL)', in a pair 'XPLUSDT' (1000 prefix dropped),
    or in the list after 'Delist' ('Delist BAKE, HIFI, SLF'), kept when on the day's roster"""
    out = set(re.findall(r'\(([A-Z0-9]{2,12})\)', title))
    for m in re.findall(r'(?<![A-Za-z0-9])([A-Z0-9]{2,16})USD[TC]?(?![a-z])', title):
        out.add(m[4:] if m.startswith('1000') and len(m) > 4 else m)
    m = re.search(r'[Dd]elist ((?:[A-Z0-9]{2,12}(?:, | and |,? ?& ?)?)+)', title)
    if m:
        out |= set(re.findall(r'[A-Z0-9]{2,12}', m.group(1)))
    return sorted(c for c in out if c in roster)


@pytest.mark.stored
@pytest.mark.skipif(not os.path.exists(A4), reason='STORED: the Binance announcement history (A4) is not there')
def test_T59_binance_A4_every_listing_and_delisting_of_our_coins():
    """sec 7.2 + sec 3 (A4, LIVE5 11:16:36Z c78dc0b3): every Binance listing (catalogue 48) and delisting (161) article of the find window
    (Sep 2025 to May 2026) that names a coin of that day's roster comes out as listing or delisting, P1 or P2, for that coin; A4 rows
    are trust A, family FEED, time_rule PUBLISHER_LAG, known_at = published + 120 s. Target 100 pct, every miss named; articles that
    name no coin of ours in the title (e.g. 'Notice of Removal of Spot Trading Pairs') are counted, not judged"""
    its = AD.binance_items(A4, S)
    assert its, 'no A4 items'
    fields = sorted({(x['trust'], x['family'], x['time_rule'], x['published_conf'], (x['known_at_us'] - x['published_us']) // US) for x in its})
    field_bad = [f for f in fields if f != ('A', 'FEED', 'PUBLISHER_LAG', 'PUBLISHER', 120)]
    cat = {}
    for ln in open(A4, encoding='utf-8'):
        f = ln.rstrip('\n').split('\t')
        if len(f) == 4 and not ln.startswith(('#', 'published_utc')):
            cat[f[3]] = (f[1], f[2], f[0])
    ros = week_rosters()
    def rf(D):
        ks = [k for k in ros if k <= D] or [min(ros)]
        c = ros[max(ks)]
        return c, K.sha16(','.join(c))
    want = {'48': 'listing', '161': 'delisting'}
    judged, no_coin, miss = 0, 0, []
    for x in its:
        c, raw, pub = cat.get(x['url'], ('', '', ''))
        if c not in want or not ('2025-09-01' <= pub[:10] <= '2026-05-31'):
            continue
        D = K.utc_day(x['known_at_us'])
        exp = a4_expected(re.sub(r'^\[[^\]]*\]\s*', '', raw), rf(D)[0])
        if not exp:
            no_coin += 1
            continue
        rows = NC.run([x], S, rf)
        for coin in exp:
            judged += 1
            r = [y for y in rows if y['coin'] == coin and y['spread_min'] == '']
            if not (r and kindname(r[0]) == want[c] and r[0]['level'] in ('P1', 'P2')):
                miss.append((pub[:10], coin, want[c], raw[:70], [(y['coin'], kindname(y), y['level'], y['rule']) for y in rows][:3]))
    print('T59 A4: %d coin-articles judged, %d articles name no coin of ours, %d misses' % (judged, no_coin, len(miss)))
    print('T59 A4 fields (trust, family, time_rule, published_conf, lag s) not as sec 3 says: %s' % field_bad)
    assert judged > 0
    assert not field_bad and not miss, 'A4 fields %s; misses %d of %d: %s' % (field_bad, len(miss), judged, miss[:12])


# ---------------------------------------------------------------- files, memory, names, the seal
def test_T60_files_written_whole(tmp_path):
    """TOOL_DESIGN 5a: class.csv is written whole (tmp + replace): a write that fails midway leaves no partial file at the final path"""
    p = str(tmp_path / 'x' / 'class.csv')

    class Boom(dict):
        def __getitem__(self, k):
            raise RuntimeError('boom')

    good = run([K.item('Bitcoin ETF sees record inflows', '2025-10-10 12:00')])
    with pytest.raises(RuntimeError):
        NC.write_class_csv(good + [Boom()], p)
    assert not os.path.exists(p)
    NC.write_class_csv(good, p)
    before = K.sha16_file(p)
    with pytest.raises(RuntimeError):
        NC.write_class_csv(good + [Boom()], p)
    assert K.sha16_file(p) == before


def test_T61_memory_holds_6_hours_only():
    """sec 4 + 8: memory = the last 6 h of earlier items (bounded: 24 h of items at one a minute leave at most 6 h in memory)"""
    mem = NC.Memory(S)
    t0 = K.us('2025-10-10 00:00')
    for i in range(1440):
        NC.classify(K.item('Bitcoin hashrate update %d' % i, t0 + i * 60 * US), mem, RO, RSHA)
    assert mem.size() <= 6 * 60 + 1


def test_T62_new_rules_new_class_name(tmp_path):
    """sec 1.5 + QUANT: a new rules file is a new class name, written beside the old, never over it"""
    p2 = str(tmp_path / 'RULES_X.tsv')
    open(p2, 'w', encoding='utf-8').write(open(S.rules_path, encoding='utf-8').read() + '\n# changed\n')
    S2 = NC.load_settings(p2, S.coins_path)
    assert NC.class_name(S2) != NC.class_name(S)
    its = [K.item('Bitcoin ETF sees record inflows', '2025-10-10 12:00')]
    a = NC.history_day(20251010, lambda D: its if D == 20251010 else [], S, K.roster_for_day, str(tmp_path))
    sa = K.sha16_file(a)
    b = NC.history_day(20251010, lambda D: its if D == 20251010 else [], S2, K.roster_for_day, str(tmp_path))
    assert os.path.dirname(a) != os.path.dirname(b) and K.sha16_file(a) == sa


def test_T63_no_seal_dates_in_code():
    """sec 5 (LAB1 08:14:40Z): every day is written, blind months included; research reads stay refused by lab3/law.py alone, so the
    tool keeps no copy of the seal dates (20260601) in its code"""
    for f in ('news_class.py', 'adapters_v1.py', 'news_class_live.py'):
        src = open(os.path.join(K.IMPL_DIR, f), encoding='utf-8').read()
        assert '20260601' not in src and 'RESEARCH_REFUSED' not in src, f


def test_T64_settings_from_the_rules_file():
    """sec 4c + 3: the budget numbers and D come from the rules file (12 an hour, 2 per coin in 6 h, D at least 900)"""
    assert (S.p2_per_hour, S.p2_per_coin_6h) == (12, 2) and S.batch_delay_s >= 900


# ---------------------------------------------------------------- STORED checks on the classified history (step 7 and section 7.5)
CLASSED = os.environ.get('NEWS_CLASS_HISTORY', '')


@pytest.mark.stored
@pytest.mark.skipif(not CLASSED, reason='STORED: set NEWS_CLASS_HISTORY to the sealed history root once step 7 has run')
def test_T65_crowding_median_day_at_most_10_P1_stories():
    """sec 7.5: on the classified history the median day shows at most 10 P1 stories and the budget cuts no P1"""
    per_day = []
    for d in sorted(os.listdir(os.path.join(CLASSED, 'sealed'))):
        p = os.path.join(CLASSED, 'sealed', d, NC.class_name(S), 'class.csv')
        if not os.path.exists(p):
            continue
        rows = NC.read_class_csv(p)
        stories = {(r['cluster_id'], r['coin']) for r in rows if r['level'] == 'P1' and r['family'] != 'CALENDAR'}
        per_day.append(len(stories))
    assert per_day and statistics.median(per_day) <= 10, statistics.median(per_day) if per_day else None


@pytest.mark.stored
@pytest.mark.skipif(not CLASSED, reason='STORED: set NEWS_CLASS_HISTORY to the sealed history root once step 7 has run')
def test_T66_coverage_per_coin_and_month_reported():
    """STRATEGY change 3: coverage per coin and month (rows matched by symbol or unique name) is reported for every roster coin; a coin
    with 0 in a month is named (no coverage, not 'nothing happened')"""
    cov = {}
    for d in sorted(os.listdir(os.path.join(CLASSED, 'sealed'))):
        p = os.path.join(CLASSED, 'sealed', d, NC.class_name(S), 'class.csv')
        if not os.path.exists(p):
            continue
        mon = d.split('=')[1][:6]
        for r in NC.read_class_csv(p):
            if r['match'] == 'symbol' or (r['match'] == 'phrase' and r['quality'] == 'unique'):
                cov[(r['coin'], mon)] = cov.get((r['coin'], mon), 0) + 1
    months = sorted({m for _, m in cov})
    zero = [(c, m) for c in RO for m in months if cov.get((c, m), 0) == 0]
    print('COVERAGE coin x month zeros: %s' % zero)
    assert months


READER_V3 = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/tools/news_reader_v3'
PULL = '${DATA_DRIVE}/judge_scratch/work_ARCH/roots/root_year52r/volat-agent/volat_archive/pulled_20260807'
PACKS = '${DATA_DRIVE}/judge_scratch/work_TEST1/gold_pilot/packs'


@pytest.mark.stored
@pytest.mark.skipif(not (os.path.isdir(READER_V3) and os.path.isdir(PULL)), reason='STORED: reader v3 or the year GDELT root not here')
def test_T67_real_reader_v3_through_the_adapter():
    """sec 2 A2 on the REAL reader (prod_reader_news_v3): history_day hands items_for_day an int day; the adapter must work with it
    and give one item per GKGRECORDID of the three files of 5 Nov 2025 (63,115 items, 7,176 crypto, 7,559 macro, 48,380 political
    in TEST1's pilot); every GDELT item has its batch + D and a title or NO_TITLE"""
    sys.path.insert(0, READER_V3)
    import prod_reader_news_v3 as RN
    rd = RN.NewsReader(pull=PULL, packs=PACKS)
    its = AD.gdelt_items(rd, 20251105, S)
    import collections
    assert len(its) == 63115 and len({x['item_id'] for x in its}) == len(its)
    assert dict(collections.Counter(x['gdelt_file'] for x in its)) == {'crypto': 7176, 'macro': 7559, 'political': 48380}
    assert all(x['known_at_us'] - x['published_us'] == S.batch_delay_s * US and x['title'] for x in its)



# ---------------------------------------------------------------- D08 (OUTSIDE CODE2 REVIEW_D08; LIVE5 14:33:25Z rulings)
def test_T68_third_source_on_a_first_poll_is_not_P1():
    """D08-01: a story row is held to the item P1 guards: when the third source's item is a first poll after a start (or stale), the
    story row is not P1 (it falls to its P2 rule)"""
    t = 'Hyperliquid bridge exploit drained, deposits paused'
    its = [K.item(t, '2025-10-10 12:00', source='coindesk.com'), K.item(t, '2025-10-10 12:20', source='theblock.co'),
           K.item(t, '2025-10-10 12:40', source='decrypt.co', first_poll=1)]
    st = story_rows(run(its))
    assert st and all(r['level'] != 'P1' for r in st), [(r['level'], r['rule']) for r in st]
    stale = [K.item(t, '2025-10-10 12:00', source='coindesk.com'), K.item(t, '2025-10-10 12:20', source='theblock.co'),
             K.item(t, '2025-10-10 12:40', published='2025-10-10 11:30', source='decrypt.co')]
    assert all(r['level'] != 'P1' for r in story_rows(run(stale)))


def test_T69_calendar_never_precedes_schedule_knowledge():
    """D08-02: availability = max(scheduled time, known_since): a schedule first known 1 min after the release gives no row before
    that minute (no 30-min-early alert from a date we did not have)"""
    t = K.us('2025-10-24 12:30')
    items = AD.macro_items([dict(utc_ts=str(t // US), event_type='CPI', event_name='CPI late vintage', known_since_us=str(t + 60 * US))], S)
    assert items and all(x['known_at_us'] >= t + 60 * US for x in items), [(x['row_type'], x['known_at_us'] - t) for x in items]
    rows = run(items)
    assert all(r['known_at_utc'] >= t + 60 * US for r in rows)


def test_T70_no_vintage_keeps_the_release_row_only():
    """D08-02 as LIVE5 ruled (14:33:25Z): a calendar row with no known_since gets NO 30-min alert row; its release row is kept, known at
    the release time, time_rule SCHEDULE_NO_VINTAGE (not refused)"""
    t = K.us('2025-10-24 12:30')
    items = AD.macro_items([dict(utc_ts=str(t // US), event_type='CPI', event_name='CPI no vintage')], S)
    assert [x['row_type'] for x in items] == ['release'], [x['row_type'] for x in items]
    assert items[0]['known_at_us'] == t and items[0]['time_rule'] == 'SCHEDULE_NO_VINTAGE'
    rows = run(items)
    assert [r['known_at_utc'] for r in rows] == [t] and rows[0]['time_rule'] == 'SCHEDULE_NO_VINTAGE'
