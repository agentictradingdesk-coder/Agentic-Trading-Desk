"""nc_l3_calendar.py (Live/news_class V1.2, LIVE4 31 Oct 2026; layer L3): the calendars (ARCH_NEWS_CLASS_V2 section 4b): the
release time written in a venue text, the fixed crypto expiry rules and the calendar of the live tab. V1.1's functions (news_class.py),
moved verbatim; expiry_events reads its default settings from nc_l1_settings.default_settings (V1.1 _default_settings)."""
import calendar as _cal
import datetime as dt
import re

from nc_l0_base import DAY_US, US, sha16_bytes
from nc_l1_settings import default_settings

_MONTHS = {m.lower(): i for i, m in enumerate(_cal.month_name) if m}
_MONTHS.update({m.lower(): i for i, m in enumerate(_cal.month_abbr) if m})
_RX_ISO = re.compile(r'(\d{4})-(\d{2})-(\d{2})\D{1,10}?(\d{1,2}):(\d{2})\s*(am|pm)?\s*\(?UTC', re.I)
_RX_MDY = re.compile(r'([A-Za-z]{3,9})\.? (\d{1,2}), (\d{4}),? (?:at )?(\d{1,2}):(\d{2})\s*(am|pm)?\s*\(?UTC', re.I)
_RX_TMDY = re.compile(r'(\d{1,2}):(\d{2})\s*(am|pm)?\s*\(?UTC\)? on ([A-Za-z]{3,9})\.? (\d{1,2}), (\d{4})', re.I)


def _hm(h, m, ap):
    h = int(h); m = int(m)
    if ap:
        ap = ap.lower()
        if ap == 'pm' and h < 12:
            h += 12
        if ap == 'am' and h == 12:
            h = 0
    return h, m


def date_in_text(text):
    """the release time of a dated event written in a venue text ('on 2026-10-30 at 08:00 (UTC)', 'on Oct 30, 2026, 8:00AM UTC', 'at
    8:00 am UTC on October 30, 2026'), or None"""
    t = text or ''
    m = _RX_ISO.search(t)
    if m:
        h, mi = _hm(m.group(4), m.group(5), m.group(6))
        return _cal.timegm((int(m.group(1)), int(m.group(2)), int(m.group(3)), h, mi, 0)) * US
    m = _RX_MDY.search(t)
    if m and m.group(1).lower() in _MONTHS:
        h, mi = _hm(m.group(4), m.group(5), m.group(6))
        return _cal.timegm((int(m.group(3)), _MONTHS[m.group(1).lower()], int(m.group(2)), h, mi, 0)) * US
    m = _RX_TMDY.search(t)
    if m and m.group(4).lower() in _MONTHS:
        h, mi = _hm(m.group(1), m.group(2), m.group(3))
        return _cal.timegm((int(m.group(6)), _MONTHS[m.group(4).lower()], int(m.group(5)), h, mi, 0)) * US
    return None


def _last_friday(y, m):
    last = _cal.monthrange(y, m)[1]
    d = dt.date(y, m, last)
    while d.weekday() != 4:
        d -= dt.timedelta(days=1)
    return d


def expiry_events(first_day, last_day, settings=None):
    """the fixed crypto calendar rules: Deribit options expiry, the last Friday of each month at expiry_hour_utc (quarterly in March,
    June, September and December, monthly otherwise), and the CME bitcoin futures monthly expiry the same Friday at cme_time_london (16:00 London: 15:00 UTC in summer, 16:00 UTC in winter)"""
    S = settings or default_settings()
    a = dt.datetime.strptime(str(first_day), '%Y%m%d').date(); b = dt.datetime.strptime(str(last_day), '%Y%m%d').date()
    out = []; y, m = a.year, a.month
    while (y, m) <= (b.year, b.month):
        f = _last_friday(y, m)
        if a <= f <= b:
            q = m in (3, 6, 9, 12)
            for name, hour, src in (('Deribit %s options expiry' % ('quarterly' if q else 'monthly'), S.expiry_hour_utc, 'deribit'),
                                    ('CME bitcoin futures monthly expiry', None, 'cme')):
                if hour is None:
                    from zoneinfo import ZoneInfo
                    hh, mm = (int(x) for x in S.cme_time_london.split(':'))
                    t = int(dt.datetime(f.year, f.month, f.day, hh, mm, tzinfo=ZoneInfo('Europe/London')).timestamp()) * US
                else:
                    t = _cal.timegm((f.year, f.month, f.day, hour, 0, 0)) * US
                out.append(dict(item_id=sha16_bytes(('%s|%d' % (name, t)).encode()), event_id=sha16_bytes(('%s|%d' % (name, t)).encode()),
                                name=name, title=name, stream='CRYPTO', coin='MARKET', impact='P2', status='scheduled', known_since_us=0,
                                release_us=t, row_type='release', source=src, source_kind='calendar', trust='A', published_us=t, known_at_us=t,
                                first_poll_after_start=0, url='', symbols='', body_hint='', family='CALENDAR', time_rule='SCHEDULE', gdelt_file=''))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def calendar_json(rows, calendar_items, now_us):
    """{macro, crypto}: the events of the last 7 days and the next 30 days, one row per event (its release)"""
    out = {'macro': [], 'crypto': []}; seen = set()
    for x in sorted(calendar_items, key=lambda x: (int(x['release_us']), x.get('event_id', ''))):
        if x.get('row_type', 'release') != 'release':
            continue
        r = int(x['release_us'])
        if not (now_us - 7 * DAY_US <= r <= now_us + 30 * DAY_US):
            continue
        eid = x.get('event_id') or x['item_id']
        if eid in seen:
            continue
        seen.add(eid)
        row = dict(event_id=eid, time_utc=r, name=x.get('name', x.get('title', '')), stream=x.get('stream', 'TRADFI'), coin=x.get('coin', 'MARKET'),
                   impact=x.get('impact', 'P2'), source=x.get('source', ''), trust=x.get('trust', ''), status=x.get('status', 'scheduled'),
                   known_since_utc=int(x.get('known_since_us') or 0))
        out['macro' if row['stream'] == 'TRADFI' else 'crypto'].append(row)
    return out


# V1.6 (Scribe, live layer owner, 9 Dec 2026): coin events dated by the exchange itself, read from the feed rows we already collect.
# binance_cms: a [DELISTING], [new-listing] or [maintenance] announcement whose title carries a date (YYYY-MM-DD; "Postponed to" wins), naming
# one of our coins (COINS_NEWS_V1) or, for a network upgrade or hard fork, its network; stock and tokenized-share notices are left out. The
# day is the exchange's; the hour is not in the title, so the event sits at 00:00 UTC and its name says "day only". binance_futures: a
# perpetual's deliveryDate moved from the far future to a real time = its delisting, at that exact time. known_since = when we first saw it.
_RX_DAY = re.compile(r'(\d{4})-(\d{2})-(\d{2})')
_RX_POSTPONED = re.compile(r'postponed to (\d{4})-(\d{2})-(\d{2})', re.I)
_RX_NOT_COINS = re.compile(r'bstocks|stock trading|stocks|tokenized securit|tradfi|earn|yield|apr\b|promotion|vip|copy trading', re.I)
_RX_NETWORK = re.compile(r'network upgrade|hard fork|mainnet|network\b.*upgrade|upgrade.*network', re.I)
_RX_DELIVERY = re.compile(r'(\w+?)USDT? deliveryDate: (\d+) -> (\d+)')
_LABELS = {'DELISTING': 'Delisting', 'new-listing': 'Listing', 'maintenance': 'Upgrade or maintenance'}
_FAR_MS = 4000000000000


_NOT_TICKERS = {'UTC', 'USD', 'USDT', 'USDC', 'API', 'HK', 'US', 'UK', 'EU', 'VIP', 'APR', 'BNB Chain', 'BEP20', 'ERC20', 'TRC20', 'NFT', 'AI', 'FAQ', 'P2P', 'OTC', 'KYC', 'ETF'}


def _coins_in(title, coins):
    """the coin tickers written in the title: ours first (COINS_NEWS_V1), then other all-capital tickers (a delisted coin need not be ours)"""
    out = []
    for w in re.findall(r'\b[A-Z][A-Z0-9]{1,11}\b', title):
        c = w[:-4] if (w.endswith('USDT') or w.endswith('USDC')) and len(w) > 5 else w
        if c in _NOT_TICKERS or c in out:
            continue
        out.append(c)
    return sorted(out, key=lambda c: c not in coins)


def coin_events(rows, coins, now_us, cms_source, futures_source):
    """[calendar item]: the coin events dated by the exchange in the feed rows (see the block comment above); the two source names come from the rules
    (futures_cms, the first of futures_sources), never written here"""
    out, seen = [], set()
    for r in rows:
        src, title = r.get('source', ''), ' '.join((r.get('title') or '').split())
        known = int(r.get('known_at_utc') or 0)
        if src == cms_source:
            m = re.match(r'\[([^\]]*)\]\s*(.*)$', title)
            if not m or m.group(1) not in _LABELS or _RX_NOT_COINS.search(m.group(2)):
                continue
            label, text = m.group(1), m.group(2)
            d = _RX_POSTPONED.search(text) or _RX_DAY.search(text)
            if not d:
                continue
            cs = _coins_in(text, coins)
            if not cs and not (label == 'maintenance' and _RX_NETWORK.search(text)):
                continue
            t = _cal.timegm((int(d.group(1)), int(d.group(2)), int(d.group(3)), 0, 0, 0)) * US
            name = '%s: %s (Binance; day only)' % (_LABELS[label], text)
            moved = (label, tuple(cs)) if _RX_POSTPONED.search(text) else None
            coin = ','.join(cs) if cs else 'MARKET'
        elif src == futures_source:
            m = _RX_DELIVERY.search(title)
            if not m or int(m.group(3)) >= _FAR_MS or int(m.group(2)) < _FAR_MS:
                continue
            if m.group(1) not in coins and len(m.group(1)) >= 8:                          # a share token (ANTHROPICUSDT), not a coin
                continue
            t = int(m.group(3)) * 1000
            name = 'Delisting: Binance Futures closes the %sUSDT perpetual' % m.group(1)
            coin = m.group(1); label, cs, moved = 'FUT', [coin], None
        else:
            continue
        key = (name, t)
        if key in seen:
            continue
        seen.add(key)
        eid = sha16_bytes(('%s|%d' % key).encode())
        out.append(dict(_group=(label, tuple(cs)), _moved=moved, item_id=eid, event_id=eid, name=name, title=name, stream='CRYPTO', coin=coin, impact='P2', status='scheduled',
                        known_since_us=known, release_us=t, row_type='release', source=src, source_kind='calendar', trust='A', published_us=t,
                        known_at_us=max(t, known), first_poll_after_start=0, url=r.get('url', ''), symbols='', body_hint='', family='CALENDAR',
                        time_rule='SCHEDULE', gdelt_file=''))
    # a "Postponed to" notice replaces the earlier dates of the same notice kind and coins (the old day is no longer the day)
    moved = {x['_moved']: x['known_since_us'] for x in out if x['_moved']}
    keep = [x for x in out if x['_moved'] or not (x['_group'] in moved and x['known_since_us'] <= moved[x['_group']])]
    for x in keep:
        x.pop('_group'); x.pop('_moved')
    return keep
