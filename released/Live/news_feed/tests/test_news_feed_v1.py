"""test_news_feed_v1 (TEST1, 23 Oct 2026, PAPER): tests of tool 1, the live news feed, written from ARCH_NEWS_FEED_V2 04636f0807a4b7f9
BEFORE any code (section 8: units on planted pages, no network; mutants). Names: INTERFACE_NEWS_FEED_V1.md. Run:
  TMPDIR=${DATA_DRIVE}/judge_scratch/work_TEST1/tmp /usr/sbin/taskpolicy -b nice -n 10 \\
    ${HOME_DIR}/dev/venvs/analyst/bin/python3 -m pytest -q test_news_feed_v1.py           # the build (fails while the home is empty)
  NEWS_FEED_IMPL=toy ... -m pytest -q test_news_feed_v1.py                                 # the toy reference
  python3 run_teeth_v1.py                                                                  # every mutant must fail a test
The real-network checks of section 8 (1 h smoke, the external check week) are LIVE4's step 9 and 10, not here."""
import datetime as dt, glob, hashlib, json, os, socket, sys, tracemalloc
import pytest

US = 1_000_000
TESTS = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(TESTS)
IMPL_DIR = os.path.join(TESTS, 'toy') if os.environ.get('NEWS_FEED_IMPL') == 'toy' else os.path.join(HOME, 'code')   # V1.2: the code by layer (was HOME)
sys.path.insert(0, IMPL_DIR)
import news_feed as NF          # noqa: E402
import news_feed_read as RD     # noqa: E402

DESIGN_COLUMNS = ['item_id', 'source', 'source_kind', 'trust', 'published_utc', 'published_conf', 'known_at_utc', 'first_poll_after_start',
                  'title', 'url', 'symbols', 'body_hint']


def us(s):
    return int(dt.datetime.strptime(s, '%Y-%m-%d %H:%M:%S').replace(tzinfo=dt.timezone.utc).timestamp()) * US


def iso(t_us):
    return dt.datetime.fromtimestamp(t_us // US, dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def sha16(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()[:16]


class Clock:
    def __init__(self, t):
        self.t = us(t) if isinstance(t, str) else t

    def __call__(self):
        return self.t

    def add(self, s):
        self.t += int(s * US)


SRC = [dict(name='binance_cms', kind='venue', trust='A', poll_s=60, big=0, silence_s=86400),
       dict(name='binance_futures', kind='list_diff', trust='A', poll_s=3600, big=1, silence_s=0),
       dict(name='hyperliquid', kind='list_diff', trust='A', poll_s=300, big=1, silence_s=0),
       dict(name='coinbase_products', kind='list_diff', trust='A', poll_s=900, big=1, silence_s=0),
       dict(name='whitehouse.gov', kind='policy', trust='A', poll_s=300, big=0, silence_s=259200),
       dict(name='coindesk.com', kind='desk', trust='B', poll_s=180, big=0, silence_s=21600)]


class Pages:
    """planted pages per source; a value that is an Exception is raised (a failed poll)"""

    def __init__(self):
        self.page = {s['name']: [] for s in SRC}
        self.page.update(binance_futures={}, hyperliquid={}, coinbase_products={})
        self.calls = {s['name']: 0 for s in SRC}

    def collectors(self):
        def mk(n):
            def f(now):
                self.calls[n] += 1
                v = self.page[n]
                if isinstance(v, Exception):
                    raise v
                return json.loads(json.dumps(v))
            return f
        return {s['name']: mk(s['name']) for s in SRC}


def ann(title, published, link=None, symbols='', summary='', conf='PUBLISHER'):
    return dict(published=published, title=title, link=link if link is not None else 'https://www.binance.com/en/support/announcement/' + sha16(title),
                time_conf=conf, symbols=symbols, summary=summary)


def gate(tmp, word):
    p = os.path.join(str(tmp), 'BACKFILL_GATE.txt')
    with open(p, 'w') as f:
        f.write(word + '\n# planted\n')
    return p


def feed(tmp, pages, clock, word='RUN', sources=SRC):
    return NF.Feed(os.path.join(str(tmp), 'root'), [dict(s) for s in sources], pages.collectors(), gate(tmp, word), clock)


def rows_of(tmp):
    return RD.follow(os.path.join(str(tmp), 'root'), 0)


def health(tmp):
    return json.load(open(os.path.join(str(tmp), 'root', 'health', 'now.json')))


# ---------------------------------------------------------------- interface and identity (sections 4, 5)
def test_F01_columns_and_catalog():
    """sec 5: the items columns are NEWS_ITEM_V1 in the design's order; CATALOG_V1.tsv equals catalog() and names every column"""
    assert NF.ITEM_COLUMNS == DESIGN_COLUMNS
    cat = os.path.join(IMPL_DIR, 'CATALOG_V1.tsv')
    assert os.path.exists(cat)
    with open(cat, encoding='utf-8') as f:
        hdr = f.readline().rstrip('\n').split('\t')
        filed = [dict(zip(hdr, ln.rstrip('\n').split('\t'))) for ln in f if ln.strip() and not ln.startswith('#')]
    gen = NF.catalog()
    key = lambda rs: sorted((r['file'], r['column']) for r in rs)
    assert key(filed) == key(gen)
    assert set(DESIGN_COLUMNS) <= {r['column'] for r in gen if 'items' in r['file']}


def test_F02_canonical_link():
    """sec 4: host lower-cased, tracking parameters (utm_*, ref, fbclid) dropped, trailing slash dropped"""
    a = NF.canonical_link('https://WWW.CoinDesk.com/markets/2025/10/10/x/?utm_source=tw&utm_medium=s&ref=home&fbclid=abc&id=7')
    assert a == 'https://www.coindesk.com/markets/2025/10/10/x?id=7'
    assert NF.canonical_link('https://www.coindesk.com/a/') == NF.canonical_link('https://www.coindesk.com/a')


def test_F03_item_id_rules():
    """sec 4: item_id = sha16(source + canonical link); no link: sha16(source + folded title + published); two sources = two ids"""
    l = 'https://www.coindesk.com/a/?utm_source=x'
    assert NF.item_id('coindesk.com', l, 'T', '') == NF.item_id('coindesk.com', 'https://www.coindesk.com/a', 'other title', 'x')
    assert NF.item_id('coindesk.com', l, 'T', '') != NF.item_id('theblock.co', l, 'T', '')
    a = NF.item_id('fed', '', 'Rate  decision\n statement', '2025-10-29T18:00:00Z')
    b = NF.item_id('fed', '', 'Rate decision statement', '2025-10-29T18:00:00Z')
    c = NF.item_id('fed', '', 'Rate decision statement', '2025-12-10T19:00:00Z')
    assert a == b and a != c


# ---------------------------------------------------------------- first sight, restarts, seams (sections 4, 5)
def test_F04_first_sight_once_across_passes(tmp_path):
    """sec 4 + 8: an item seen in many polls is written once, at its first sight"""
    pg, ck = Pages(), Clock('2025-10-10 12:00:00')
    pg.page['binance_cms'] = [ann('Binance Will List Monad (MON)', '2025-10-10T11:59:30Z')]
    f = feed(tmp_path, pg, ck)
    n = [f.tick()]
    for _ in range(4):
        ck.add(61)
        n.append(f.tick())
    rs = [r for r in rows_of(tmp_path) if r['source'] == 'binance_cms']
    assert len(rs) == 1 and int(rs[0]['known_at_utc']) == us('2025-10-10 12:00:00') and pg.calls['binance_cms'] == 5


def test_F05_restart_reads_14_days_of_ids(tmp_path):
    """sec 4 + 8: a restart reading 14 days of ids writes no duplicate (the item is still on the page 10 days later)"""
    pg, ck = Pages(), Clock('2025-10-01 12:00:00')
    pg.page['binance_cms'] = [ann('Binance Will Delist XPL', '2025-10-01T11:58:00Z')]
    f = feed(tmp_path, pg, ck)
    f.tick()
    f.stop()
    NF.seal(os.path.join(str(tmp_path), 'root'), 20251001)
    ck2 = Clock('2025-10-11 12:00:00')
    f2 = feed(tmp_path, pg, ck2)
    assert f2.tick() == 0
    assert len([r for r in rows_of(tmp_path) if r['source'] == 'binance_cms']) == 1


def test_F06_midnight_seam(tmp_path):
    """sec 8: an item first seen at 23:59:59 and again after midnight is one row, of the day it was first seen; a row first seen after
    midnight belongs to the new day"""
    pg, ck = Pages(), Clock('2025-10-10 23:59:59')
    pg.page['binance_cms'] = [ann('Binance Will List Monad (MON)', '2025-10-10T23:59:00Z')]
    f = feed(tmp_path, pg, ck)
    f.tick()
    ck.add(62)
    pg.page['binance_cms'] = pg.page['binance_cms'] + [ann('Binance Will List Plasma (XPL)', '2025-10-11T00:00:30Z')]
    f.tick()
    root = os.path.join(str(tmp_path), 'root')
    d10 = glob.glob(os.path.join(root, 'live', 'day=20251010', 'seg_*.jsonl'))
    d11 = glob.glob(os.path.join(root, 'live', 'day=20251011', 'seg_*.jsonl'))
    t10 = [json.loads(ln)['title'] for p in d10 for ln in open(p)]
    t11 = [json.loads(ln)['title'] for p in d11 for ln in open(p)]
    assert t10 == ['Binance Will List Monad (MON)'] and t11 == ['Binance Will List Plasma (XPL)']


def test_F07_torn_page_and_failed_poll(tmp_path):
    """sec 8: a torn page: a row with neither title nor link is not written; a page that raises is a failed poll with no rows"""
    pg, ck = Pages(), Clock('2025-10-10 12:00:00')
    pg.page['coindesk.com'] = [dict(published='2025-10-10T11:59:00Z', title='', link='', time_conf='PUBLISHER', symbols='', summary=''),
                               ann('Ethereum ETF inflows hit a record', '2025-10-10T11:59:00Z', link='https://www.coindesk.com/x')]
    pg.page['whitehouse.gov'] = ConnectionError('cut')
    f = feed(tmp_path, pg, ck)
    f.tick()
    rs = rows_of(tmp_path)
    assert [r['title'] for r in rs if r['source'] == 'coindesk.com'] == ['Ethereum ETF inflows hit a record']
    assert not [r for r in rs if r['source'] == 'whitehouse.gov']
    assert health(tmp_path)['sources']['whitehouse.gov']['errors'] == 1


# ---------------------------------------------------------------- health (section 6)
def test_F08_health_amber_red_green(tmp_path):
    """sec 6 + 8: a source erroring then recovering: AMBER after 1 failure, RED after 3 in a row (with a reason), GREEN after a good poll"""
    pg, ck = Pages(), Clock('2025-10-10 12:00:00')
    pg.page['coindesk.com'] = TimeoutError('slow')
    f = feed(tmp_path, pg, ck)
    seen = []
    for i in range(3):
        f.tick()
        seen.append(health(tmp_path)['sources']['coindesk.com']['status'])
        ck.add(181)
    assert seen == ['AMBER', 'AMBER', 'RED']
    assert health(tmp_path)['sources']['coindesk.com']['reasons']
    pg.page['coindesk.com'] = [ann('Bitcoin ETF sees record inflows', iso(ck()), link='https://www.coindesk.com/y')]
    f.tick()
    assert health(tmp_path)['sources']['coindesk.com']['status'] == 'GREEN'


def test_F09_silence_bars(tmp_path):
    """sec 6: a desk silent longer than 6 h is RED (reason given); a venue is still GREEN at 7 h (its bar is 24 h)"""
    pg, ck = Pages(), Clock('2025-10-10 00:00:00')
    pg.page['coindesk.com'] = [ann('Bitcoin ETF sees record inflows', '2025-10-09T23:59:00Z', link='https://www.coindesk.com/z')]
    pg.page['binance_cms'] = [ann('Binance Will List Monad (MON)', '2025-10-09T23:59:00Z')]
    f = feed(tmp_path, pg, ck)
    f.tick()
    for _ in range(7 * 20):
        ck.add(180)
        f.tick()
    h = health(tmp_path)['sources']
    assert h['coindesk.com']['status'] == 'RED' and h['coindesk.com']['reasons']
    assert h['binance_cms']['status'] == 'GREEN'


def test_F10_health_written_every_pass(tmp_path):
    """sec 5 + 6: health/now.json written whole every pass (written_utc = this pass), one hourly file a hour"""
    pg, ck = Pages(), Clock('2025-10-10 12:00:00')
    f = feed(tmp_path, pg, ck)
    f.tick()
    ck.add(5)
    f.tick()
    h = health(tmp_path)
    assert h['written_utc'] == us('2025-10-10 12:00:05') and 'clock_offset_ms' in h
    assert glob.glob(os.path.join(str(tmp_path), 'root', 'health', 'day=20251010', 'health_12*.json'))


# ---------------------------------------------------------------- list sources (section 3)
def test_F11_list_diff_baseline_then_changes(tmp_path):
    """sec 3 + 8: the first run writes a baseline and no rows; a planted change gives one row per change, for EVERY symbol, titled
    '<venue> <symbol> <field>: <old> -> <new>'; a new and a gone symbol each give a row"""
    pg, ck = Pages(), Clock('2025-10-10 12:00:00')
    pg.page['hyperliquid'] = {'XPL': dict(maxLeverage=10, isDelisted=False), 'ZZZ': dict(maxLeverage=3, isDelisted=False)}
    f = feed(tmp_path, pg, ck)
    f.tick()
    assert not [r for r in rows_of(tmp_path) if r['source'] == 'hyperliquid']
    assert os.path.exists(os.path.join(str(tmp_path), 'root', 'state', 'lists', 'hyperliquid.json'))
    pg.page['hyperliquid'] = {'XPL': dict(maxLeverage=5, isDelisted=False), 'ZZZ': dict(maxLeverage=3, isDelisted=True),
                              'NEW': dict(maxLeverage=20, isDelisted=False)}
    ck.add(301)
    f.tick()
    rs = sorted(r['title'] for r in rows_of(tmp_path) if r['source'] == 'hyperliquid')
    assert 'hyperliquid XPL maxLeverage: 10 -> 5' in rs and 'hyperliquid ZZZ isDelisted: False -> True' in rs
    assert [t for t in rs if t.startswith('hyperliquid NEW ')]
    assert all(r['source_kind'] == 'list_diff' and r['trust'] == 'A' for r in rows_of(tmp_path) if r['source'] == 'hyperliquid')
    pg.page['hyperliquid'] = {'XPL': dict(maxLeverage=5, isDelisted=False), 'ZZZ': dict(maxLeverage=3, isDelisted=True)}
    ck.add(301)
    f.tick()
    assert [r for r in rows_of(tmp_path) if r['source'] == 'hyperliquid' and r['title'].startswith('hyperliquid NEW ') and 'none' in r['title'].split(':', 1)[1]]


def test_F12_list_failed_poll_is_red(tmp_path):
    """sec 6: a list source is RED after a failed poll"""
    pg, ck = Pages(), Clock('2025-10-10 12:00:00')
    pg.page['binance_futures'] = ConnectionError('cut')
    f = feed(tmp_path, pg, ck)
    f.tick()
    assert health(tmp_path)['sources']['binance_futures']['status'] == 'RED'


def test_F13_gate_pause_skips_big_lists_only(tmp_path):
    """sec 2 + 8 (LAB1): while BACKFILL_GATE reads PAUSE the big list polls (S1, S2, S4) are skipped and counted; nothing else is skipped;
    on RUN they are polled"""
    pg, ck = Pages(), Clock('2025-10-10 12:00:00')
    f = feed(tmp_path, pg, ck, word='PAUSE')
    f.tick()
    for n in ('binance_futures', 'hyperliquid', 'coinbase_products'):
        assert pg.calls[n] == 0 and health(tmp_path)['sources'][n]['polls_skipped_gate'] >= 1
    for n in ('binance_cms', 'whitehouse.gov', 'coindesk.com'):
        assert pg.calls[n] == 1
    gate(tmp_path, 'RUN')
    ck.add(3601)
    f.tick()
    assert all(pg.calls[n] >= 1 for n in ('binance_futures', 'hyperliquid', 'coinbase_products'))


# ---------------------------------------------------------------- the item fields tool 2 reads (section 5)
def test_F14_first_poll_after_start(tmp_path):
    """sec 5 (QUANT MUST 2): first_poll_after_start is 1 exactly on the rows of each source's first poll after a start, 0 after; a new start
    marks its first poll again"""
    pg, ck = Pages(), Clock('2025-10-10 12:00:00')
    pg.page['binance_cms'] = [ann('Binance Will List Monad (MON)', '2025-10-10T11:00:00Z')]
    f = feed(tmp_path, pg, ck)
    f.tick()
    ck.add(61)
    pg.page['binance_cms'] = pg.page['binance_cms'] + [ann('Binance Will List Plasma (XPL)', iso(ck()))]
    f.tick()
    f.stop()
    ck.add(61)
    pg.page['binance_cms'] = pg.page['binance_cms'] + [ann('Binance Will Delist ZZZ', iso(ck()))]
    f2 = feed(tmp_path, pg, ck)
    f2.tick()
    got = {r['title']: r['first_poll_after_start'] for r in rows_of(tmp_path) if r['source'] == 'binance_cms'}
    assert got == {'Binance Will List Monad (MON)': '1', 'Binance Will List Plasma (XPL)': '0', 'Binance Will Delist ZZZ': '1'}


def test_F15_known_at_is_our_sight_never_backdated(tmp_path):
    """sec 1.3 + 8 mutant: known_at = the moment the source's answer came back (our clock), never the published time"""
    pg, ck = Pages(), Clock('2025-10-10 12:00:07')
    pg.page['binance_cms'] = [ann('Binance Will List Monad (MON)', '2025-10-10T11:58:00Z')]
    f = feed(tmp_path, pg, ck)
    f.tick()
    r = [x for x in rows_of(tmp_path) if x['source'] == 'binance_cms'][0]
    assert int(r['known_at_utc']) == us('2025-10-10 12:00:07') and int(r['published_utc']) == us('2025-10-10 11:58:00')
    assert r['published_conf'] == 'PUBLISHER'


def test_F16_fields_for_tool2(tmp_path):
    """sec 5: every row carries the NEWS_ITEM_V1 fields; no publisher time = published_conf NONE and published ''; symbols kept;
    body_hint at most 300 characters"""
    pg, ck = Pages(), Clock('2025-10-10 12:00:00')
    pg.page['binance_cms'] = [ann('Binance Futures Will Delist XPLUSDT', '', symbols='XPLUSDT', summary='x' * 900, conf='NONE')]
    f = feed(tmp_path, pg, ck)
    f.tick()
    r = [x for x in rows_of(tmp_path) if x['source'] == 'binance_cms'][0]
    assert set(r) == set(DESIGN_COLUMNS)
    assert r['published_conf'] == 'NONE' and r['published_utc'] == '' and r['symbols'] == 'XPLUSDT' and len(r['body_hint']) <= 300
    assert (r['source_kind'], r['trust']) == ('venue', 'A')


def test_F17_old_items_counted_not_written(tmp_path):
    """sec 4: an item published before the 14-day window is OLD at first sight: counted in health, not written"""
    pg, ck = Pages(), Clock('2025-10-30 12:00:00')
    pg.page['binance_cms'] = [ann('Binance Will List Monad (MON)', '2025-10-10T12:00:00Z'), ann('Binance Will List Plasma (XPL)', '2025-10-30T11:59:00Z')]
    f = feed(tmp_path, pg, ck)
    f.tick()
    assert [r['title'] for r in rows_of(tmp_path) if r['source'] == 'binance_cms'] == ['Binance Will List Plasma (XPL)']
    assert health(tmp_path)['sources']['binance_cms']['old'] == 1


# ---------------------------------------------------------------- files whole, reader, sealer (sections 5, TOOL_DESIGN 5a)
def test_F18_segment_written_whole(tmp_path, monkeypatch):
    """TOOL_DESIGN 5a + sec 8 mutant: a segment is written whole (tmp, fsync, os.replace): a crash before the replace leaves no file at
    a segment's final name"""
    pg, ck = Pages(), Clock('2025-10-10 12:00:00')
    pg.page['binance_cms'] = [ann('Binance Will List Monad (MON)', '2025-10-10T11:59:00Z')]
    f = feed(tmp_path, pg, ck)

    def boom(fd):
        raise RuntimeError('power cut before the replace')

    monkeypatch.setattr(os, 'fsync', boom)
    with pytest.raises(RuntimeError):
        f.tick()
    monkeypatch.undo()
    assert not glob.glob(os.path.join(str(tmp_path), 'root', 'live', 'day=*', 'seg_*.jsonl'))


def test_F18b_segment_written_whole_when_it_is_the_first_write(tmp_path, monkeypatch):
    """V1.2 (LIVE4 31 Oct 2026; found by the mutants on the real code: F18's first failing write is a list state file, so F18 never
    reached a segment): with announcement sources only, the segment is the pass's first write; a crash before its replace leaves no
    file at a segment's final name"""
    pg, ck = Pages(), Clock('2025-10-10 12:00:00')
    pg.page['binance_cms'] = [ann('Binance Will List Monad (MON)', '2025-10-10T11:59:00Z')]
    f = feed(tmp_path, pg, ck, sources=[s for s in SRC if s['kind'] != 'list_diff'])

    def boom(fd):
        raise RuntimeError('power cut before the replace')

    monkeypatch.setattr(os, 'fsync', boom)
    with pytest.raises(RuntimeError):
        f.tick()
    monkeypatch.undo()
    assert not glob.glob(os.path.join(str(tmp_path), 'root', 'live', 'day=*', 'seg_*.jsonl'))


def test_F19_torn_segment_never_adopted(tmp_path):
    """sec 8 (5a): a segment file cut half-way is never adopted by the reader: none of its rows, moved aside and kept"""
    pg, ck = Pages(), Clock('2025-10-10 12:00:00')
    pg.page['binance_cms'] = [ann('Binance Will List Monad (MON)', '2025-10-10T11:59:00Z'), ann('Binance Will List Plasma (XPL)', '2025-10-10T11:59:00Z')]
    f = feed(tmp_path, pg, ck)
    f.tick()
    root = os.path.join(str(tmp_path), 'root')
    p = glob.glob(os.path.join(root, 'live', 'day=20251010', 'seg_*.jsonl'))[0]
    txt = open(p).read()
    open(p, 'w').write(txt[:len(txt.splitlines()[0]) + 1 + 40])
    rs = RD.follow(root, 0)
    assert not [r for r in rs if r['source'] == 'binance_cms']
    assert not os.path.exists(p) and glob.glob(os.path.join(root, 'aside', '*'))


def test_F20_sealer_equals_segments_and_refuses_a_torn_day(tmp_path):
    """sec 5 + 8: the sealed items.csv holds the day's segment rows in (known_at, item_id) order with a MANIFEST; the sealer refuses
    (SealError, no items.csv) when the segments do not read back whole"""
    pg, ck = Pages(), Clock('2025-10-10 12:00:00')
    f = feed(tmp_path, pg, ck)
    for i in range(5):
        pg.page['binance_cms'] = pg.page['binance_cms'] + [ann('Binance Will List Coin %d' % i, iso(ck()))]
        f.tick()
        ck.add(61)
    root = os.path.join(str(tmp_path), 'root')
    p = NF.seal(root, 20251010)
    sealed = RD.day(root, 20251010)
    live = [r for r in RD.follow(root, 0) if int(r['known_at_utc']) < us('2025-10-11 00:00:00')]
    assert [r['item_id'] for r in sealed] == [r['item_id'] for r in live]
    assert [int(r['known_at_utc']) for r in sealed] == sorted(int(r['known_at_utc']) for r in sealed)
    m = json.load(open(os.path.join(os.path.dirname(p), 'MANIFEST.json')))
    assert m['rows'] == 5
    seg = sorted(glob.glob(os.path.join(root, 'live', 'day=20251010', 'seg_*.jsonl')))[2]
    open(seg, 'a').write('{"cut": ')
    os.rename(p, p + '.first')
    with pytest.raises(NF.SealError):
        NF.seal(root, 20251010)
    assert not os.path.exists(p)


# ---------------------------------------------------------------- no network, memory, sameness
def test_F21_no_network_with_injected_collectors(tmp_path, monkeypatch):
    """sec 9 step 0 + gate G1: the core opens no socket of its own: with injected collectors and sockets refused, a pass works"""
    def refuse(*a, **k):
        raise AssertionError('a socket was opened')

    monkeypatch.setattr(socket, 'socket', refuse)
    monkeypatch.setattr(socket, 'create_connection', refuse)
    pg, ck = Pages(), Clock('2025-10-10 12:00:00')
    pg.page['binance_cms'] = [ann('Binance Will List Monad (MON)', '2025-10-10T11:59:00Z')]
    f = feed(tmp_path, pg, ck)
    assert f.tick() == 1


def test_F22_memory_with_50000_ids(tmp_path):
    """sec 7 RAM: a start reading 50,000 planted ids (14 days of sealed rows) stays well under 150 MB"""
    root = os.path.join(str(tmp_path), 'root')
    for k in range(10):
        D = 20251001 + k
        d = os.path.join(root, 'sealed', 'day=%d' % D)
        os.makedirs(d)
        with open(os.path.join(d, 'items.csv'), 'w') as f:
            f.write('\t'.join(DESIGN_COLUMNS) + '\n')
            for i in range(5000):
                f.write('\t'.join([sha16('coindesk.com' + 'https://x/%d/%d' % (D, i)), 'coindesk.com', 'desk', 'B', '', 'NONE', str(us('2025-10-01 00:00:00') + k * 86400 * US),
                                   '0', 't%d' % i, 'https://x/%d/%d' % (D, i), '', '']) + '\n')
    tracemalloc.start()
    pg, ck = Pages(), Clock('2025-10-11 12:00:00')
    pg.page['coindesk.com'] = [ann('t1', '', link='https://x/20251003/1', conf='NONE')]
    f = NF.Feed(root, [dict(s) for s in SRC], pg.collectors(), gate(tmp_path, 'RUN'), ck)
    n = f.tick()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    assert peak < 150 * 1024 * 1024
    assert n == 0, 'an id of the 14 days was written again'


def tree_sha(root):
    h = hashlib.sha256()
    for dp, _, fs in sorted(os.walk(root)):
        for f in sorted(fs):
            if 'health' in dp:
                continue
            p = os.path.join(dp, f)
            h.update(os.path.relpath(p, root).encode() + open(p, 'rb').read())
    return h.hexdigest()[:16]


def test_F23_same_input_same_files(tmp_path):
    """TOOL_DESIGN 3b: determinism: the same planted polls give the same files (segments, lists, sealed day)"""
    out = []
    for k in ('a', 'b'):
        pg, ck = Pages(), Clock('2025-10-10 12:00:00')
        pg.page['hyperliquid'] = {'XPL': dict(maxLeverage=10)}
        t = tmp_path / k
        t.mkdir()
        f = feed(t, pg, ck)
        for i in range(6):
            pg.page['binance_cms'] = pg.page['binance_cms'] + [ann('Binance Will List Coin %d' % i, iso(ck()))]
            if i == 3:
                pg.page['hyperliquid'] = {'XPL': dict(maxLeverage=5)}
            f.tick()
            ck.add(301)
        NF.seal(os.path.join(str(t), 'root'), 20251010)
        out.append(tree_sha(os.path.join(str(t), 'root')))
    assert out[0] == out[1]


def test_F24_desk_and_policy_rows_kept_unfiltered(tmp_path):
    """sec 3: the aggregator's meaning filter is NOT applied: a desk row about nothing crypto is kept (tool 2 judges it)"""
    pg, ck = Pages(), Clock('2025-10-10 12:00:00')
    pg.page['coindesk.com'] = [ann('Local bakery wins regional pie contest', '2025-10-10T11:59:00Z', link='https://www.coindesk.com/pie')]
    f = feed(tmp_path, pg, ck)
    f.tick()
    assert [r['title'] for r in rows_of(tmp_path) if r['source'] == 'coindesk.com'] == ['Local bakery wins regional pie contest']


def test_F25_sources_file_has_the_design_sources():
    """sec 2: the source list names the trust, kind, poll, big flag and silence bar of every source; S1, S2, S4 are 'big'"""
    ss = NF.load_sources()
    names = {s['name'] for s in ss}
    assert {'binance_cms', 'binance_futures', 'hyperliquid', 'coinbase_products'} <= names, sorted(names)
    for s in ss:
        assert s['kind'] in ('venue', 'list_diff', 'policy', 'desk') and s['trust'] in ('A', 'B', 'C') and int(s['poll_s']) > 0
    big = {s['name'] for s in ss if int(s['big'])}
    assert {'binance_futures', 'hyperliquid', 'coinbase_products'} == big
