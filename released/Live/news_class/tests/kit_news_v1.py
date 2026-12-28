"""kit_news_v1 (TEST1, 23 Oct 2026): what every news_class test shares. Planted items, a fake GDELT reader v2, the test roster, and the
switch between the build under test and the toy reference:
  NEWS_CLASS_IMPL=real (default): the home team/RESEARCH/tools/news_class (news_class.py, adapters_v1.py, news_class_live.py)
  NEWS_CLASS_IMPL=toy: tests/toy (proof that the tests pass on a correct build and fail on each mutant, env NEWS_MUTANT)
Standard Python only. Never reads keys, never touches the network, writes only in temp folders (TMPDIR)."""
import calendar, datetime as dt, hashlib, importlib, os, sys

US = 1_000_000
TESTS = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(TESTS)
R = os.path.join(HOME, 'tree')                                            # forensics/ (V1.2, LIVE4: the home's tree/ holds the copies)
IMPL = os.environ.get('NEWS_CLASS_IMPL', 'real')
IMPL_DIR = os.environ.get('NEWS_CLASS_DIR') or (os.path.join(TESTS, 'toy') if IMPL == 'toy' else os.path.join(HOME, 'code'))   # NEWS_CLASS_DIR: a mutant copy of the build (V1.2: the code is in code/)
NEWS_CODES = os.path.join(R, 'team', 'LAB3', 'LAB1', 'NEWS_CODES_V1.tsv')
LAW = os.path.join(R, 'team', 'LAB3', 'code', 'lab3', 'law.py')
FIX = os.path.join(TESTS, 'fixtures')


def load():
    """(news_class, adapters_v1, news_class_live) of the implementation under test"""
    if IMPL_DIR not in sys.path:
        sys.path.insert(0, IMPL_DIR)
    mods = []
    for n in ('news_class', 'adapters_v1', 'news_class_live'):
        if n in sys.modules and not os.path.abspath(getattr(sys.modules[n], '__file__', '')).startswith(IMPL_DIR):
            del sys.modules[n]
        mods.append(importlib.import_module(n))
    return tuple(mods)


def us(s):
    """'2025-10-10 16:15:00' or '2025-10-10 16:15' -> microseconds UTC"""
    s = s.strip()
    f = '%Y-%m-%d %H:%M:%S' if s.count(':') == 2 else '%Y-%m-%d %H:%M'
    return calendar.timegm(dt.datetime.strptime(s, f).timetuple()) * US


def day(s):
    return int(s.replace('-', '')[:8])


def sha16(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode('utf-8')).hexdigest()[:16]


def sha16_file(p):
    with open(p, 'rb') as f:
        return sha16(f.read())


# the test roster: real coins of ROSTER_20261019 chosen for their traps (BCH vs BTC, 1000PEPE, Q and MON as words, XPL by symbol)
ROSTER = ['BTC', 'ETH', 'BCH', 'SOL', 'XPL', 'PEPE', 'Q', 'MON', 'HYPE', 'DOGE', 'LINK', 'XRP']
ROSTER_SHA = sha16(','.join(ROSTER))


def roster_for_day(D):
    return ROSTER, ROSTER_SHA


_n = [0]


def item(title, known, published=None, source='coindesk.com', source_kind='desk', trust='B', family='FEED', symbols='', url=None,
         first_poll=0, gdelt_file='', item_id=None, time_rule=None, **extra):
    """one NEWS_ITEM_V1 item; known and published are '2025-10-10 16:15' texts or microseconds"""
    _n[0] += 1
    k = known if isinstance(known, int) else us(known)
    p = k if published is None else (published if isinstance(published, int) else us(published))
    iid = item_id or sha16('%s|%s|%s|%d' % (source, title, url, _n[0]))
    d = dict(item_id=iid, source=source, source_kind=source_kind, trust=trust, published_us=p,
             published_conf='PUBLISHER' if family == 'FEED' else 'BATCH', known_at_us=k, first_poll_after_start=first_poll,
             title=title, url=url if url is not None else 'https://%s/a/%s' % (source, iid), symbols=symbols, body_hint='', family=family,
             time_rule=time_rule or {'FEED': 'FIRST_SEEN', 'GDELT': 'BATCH_D', 'CALENDAR': 'SCHEDULE'}[family], gdelt_file=gdelt_file)
    d.update(extra)
    return d


def gdelt(title, batch, site='example.com', gfile='crypto', delay_s=900, **kw):
    """a GDELT item as the adapter makes it: published = the batch, known = batch + D (D = 900 s here)"""
    b = batch if isinstance(batch, int) else us(batch)
    tr = 'A' if site in ('whitehouse.gov', 'treasury.gov', 'ustr.gov', 'commerce.gov', 'sec.gov', 'federalreserve.gov', 'cftc.gov') else 'C'
    return item(title, b + delay_s * US, published=b, source=site, source_kind='policy' if tr == 'A' else 'desk', trust=tr,
                family='GDELT', gdelt_file=gfile, **kw)


class FakeReaderV2:
    """the shape TEST1 expects of LAYERS' prod_reader_news_v2 (v1 pack + url, page_title with NO_TITLE, source): gdelt(D, stream) ->
    dict of equal-length lists t, id, url, page_title, src (codes into meta['srcs']), bad, dup, and meta. Aligned to reader v2's own
    interface sheet when it lands, before any result is judged."""

    def __init__(self, rows):
        # rows: (stream, gkgrecordid, site, url, title or '' for none)
        self.rows = rows

    def gdelt(self, D, stream):
        pick = [r for r in self.rows if r[0] == stream and r[1][:8] == str(D)]
        srcs = sorted({r[2] for r in pick})
        def b(rid):
            s = rid.split('-')[0]
            return calendar.timegm(dt.datetime.strptime(s, '%Y%m%d%H%M%S').timetuple()) * US
        seen = set(); dup = []
        for r in pick:
            dup.append(r[1] in seen); seen.add(r[1])
        return dict(t=[b(r[1]) for r in pick], id=[r[1] for r in pick], url=[r[3] for r in pick],
                    page_title=[r[4] if r[4] else 'NO_TITLE' for r in pick], src=[srcs.index(r[2]) for r in pick],
                    bad=[False] * len(pick), dup=dup, meta=dict(srcs=srcs, rows=len(pick), has=True))


def read_tsv(p):
    out, hdr = [], None
    for ln in open(p, encoding='utf-8'):
        if ln.startswith('#') or not ln.strip():
            continue
        f = ln.rstrip('\n').split('\t')
        if hdr is None:
            hdr = f
            continue
        out.append(dict(zip(hdr, f)))
    return out


def read_macrocal(p):
    import csv
    with open(p, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def by_key(rows, **want):
    return [r for r in rows if all(r.get(k) == v for k, v in want.items())]


def level_of(rows, **want):
    rs = by_key(rows, **want)
    return sorted({r['level'] for r in rs})


def utc_day(us_):
    return int(dt.datetime.fromtimestamp(us_ // US, dt.timezone.utc).strftime('%Y%m%d'))


def utc_text(us_):
    return dt.datetime.fromtimestamp(us_ // US, dt.timezone.utc).strftime('%Y-%m-%d %H:%M')
