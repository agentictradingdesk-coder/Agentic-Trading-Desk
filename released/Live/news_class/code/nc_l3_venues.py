"""nc_l3_venues.py (Live/news_class V1.6, Scribe 9 Dec 2026; layer L3, beside the calendar it feeds): coin events from the public, keyless announcement lists of VENUE_EVENTS_V1.tsv, for the crypto calendar. Read once a day
news_class_run_v1.calendar_items; a list that fails is left out and said, the rest of the calendar stays.
A listing, a delisting or an upgrade (network upgrade, hard fork, mainnet, token migration, contract swap) of a coin; stock and TradFi notices
are left out. Its time: the time written in the title ("on Dec 8, 2026, 11:00AM UTC"), else the day written in the title (day only), else,
for an upgrade, the time written in the notice itself ("take place on Dec 8, 2026, 02:30AM UTC"; at most MAX_PAGES notices read a day), else
the list's own start time when it is after the notice. A notice with none of these is left out (no guessed day)."""
import calendar as _cal
import html
import json
import os
import re
import urllib.request

from nc_l0_base import US, sha16_bytes
from nc_l3_calendar import _coins_in, date_in_text

MAX_PAGES = 25
_UA = {'User-Agent': 'Mozilla/5.0 (news_class calendar)'}
_RX_NOT_COIN_NOTICE = re.compile(r'tradfi|stocks?\b|xstocks|tokenized|campaign|earn\b|apr\b|promotion|competition|challenge|airdrop|launchpool|portfolio margin|risk parameter', re.I)
_RX_UPGRADE = re.compile(r'network upgrade|hard ?fork|mainnet|token migration|contract swap|rebrand|redenomination', re.I)
_RX_DAY_WORDS = re.compile(r'\b([A-Z][a-z]{2,8})\.? (\d{1,2}), (\d{4})')
_RX_PLACE = re.compile(r'(?:take place|expected|scheduled)[^.]{0,80}?((?:[A-Z][a-z]{2,8}\.? \d{1,2}, \d{4},? (?:at )?\d{1,2}:\d{2}\s*(?:AM|PM)?\s*\(?UTC))', re.I)
_MONTH_NUM = {m.lower(): i for i, m in enumerate(_cal.month_abbr) if m}
_MONTH_NUM.update({m.lower(): i for i, m in enumerate(_cal.month_name) if m})
_LABEL = {'listing': 'Listing', 'delisting': 'Delisting', 'upgrade': 'Upgrade'}
_pages = {}                                                                              # url -> time or None, kept for the life of the process


def table():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, 'VENUE_EVENTS_V1.tsv'), encoding='utf-8') as f:
        rows = [l.rstrip('\n').split('\t') for l in f if l.strip() and not l.startswith('#')]
    return [dict(zip(rows[0], r)) for r in rows[1:]]


def _get(url, timeout=15):
    with urllib.request.urlopen(urllib.request.Request(url, headers=_UA), timeout=timeout) as r:
        return r.read().decode('utf-8', 'replace')


def _day_in(text):
    m = _RX_DAY_WORDS.search(text or '')
    if m and m.group(1).lower() in _MONTH_NUM:
        return _cal.timegm((int(m.group(3)), _MONTH_NUM[m.group(1).lower()], int(m.group(2)), 0, 0, 0)) * US
    return None


def _page_time(url, get):
    if url in _pages:
        return _pages[url]
    t = None
    try:
        s = html.unescape(re.sub(r'<[^>]+>', ' ', get(url)).replace('\\u003c', '<').replace('\\u003e', '>'))
        s = re.sub(r'<[^>]+>', ' ', s); s = ' '.join(s.split())
        m = _RX_PLACE.search(s)
        t = date_in_text(m.group(1)) if m else date_in_text(s)
    except Exception:                                                                    # noqa: BLE001  (a notice that cannot be read: no time)
        t = None
    _pages[url] = t
    return t


def parse(items, kind, source, coins, get=None, budget=None):
    """[calendar item] from one list's items ({title, url, publishTime ms, startDateTimestamp ms, tags}); budget = [pages left]"""
    out = []
    for x in items:
        title = ' '.join((x.get('title') or '').split()); tags = ' '.join(x.get('tags') or [])
        if _RX_NOT_COIN_NOTICE.search(title) or _RX_NOT_COIN_NOTICE.search(tags):
            continue
        if kind == 'upgrade' and not _RX_UPGRADE.search(title):
            continue
        pub = int(x.get('publishTime') or 0) * 1000
        t, day_only = date_in_text(title), False
        if t is None:
            t = _day_in(title); day_only = t is not None
        if t is None and kind == 'upgrade' and get and budget and budget[0] > 0 and x.get('url'):
            if x['url'] not in _pages:
                budget[0] -= 1
            t = _page_time(x['url'], get)
        if t is None:
            st = int(x.get('startDateTimestamp') or 0) * 1000
            if st > pub + 60 * US:
                t = st
        if t is None:
            continue
        cs = _coins_in(title, coins)
        name = '%s: %s (%s%s)' % (_LABEL[kind], title, source.split('_')[0].capitalize(), '; day only' if day_only else '')
        eid = sha16_bytes(('%s|%d' % (name, t)).encode())
        out.append(dict(item_id=eid, event_id=eid, name=name, title=name, stream='CRYPTO', coin=','.join(cs) if cs else 'MARKET', impact='P2',
                        status='scheduled', known_since_us=pub, release_us=t, row_type='release', source=source, source_kind='calendar', trust='A',
                        published_us=t, known_at_us=max(t, pub), first_poll_after_start=0, url=x.get('url', ''), symbols='', body_hint='',
                        family='CALENDAR', time_rule='SCHEDULE', gdelt_file=''))
    return out


def venue_events(coins, get=_get):
    """([calendar item], [failure words]): every list of VENUE_EVENTS_V1.tsv"""
    out, bad, budget = [], [], [MAX_PAGES]
    for r in table():
        try:
            items = json.loads(get(r['url']))['result']['list']
            out += parse(items, r['kind'], r['source'], coins, get, budget)
        except Exception as e:                                                           # noqa: BLE001
            bad.append('%s %s: %s' % (r['source'], r['kind'], e))
    return out, bad
