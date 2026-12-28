"""adapters_v1.py (BUILD1, 23 Oct 2026; ARCH_NEWS_CLASS_V2 section 2): the ONLY source-specific code of the news classifier. Each source
becomes NEWS_ITEM_V1 dicts; every site list, event type and number comes from the settings (the rules file), never from this text.
  gdelt_items(reader, D, settings)  the GDELT rows of day D's three files through LAYERS' news reader (prod_reader_news_v3: gdelt(D,
                                    kind), kind 'filtered' for the crypto file, field 'title'; also the tests' fake: gdelt(D, 'crypto'),
                                    field 'page_title'); a row in two files is one item (the first of crypto, macro, political)
  macro_items(cal_rows, settings)   the macro calendar rows (MACROCAL columns utc_ts, event_type, event_name): an alert item and a release
                                    item for a high-impact type, a release item for a medium one
  feed_items(rows)                  tool 1's items.csv rows (text) as items, family FEED
  binance_items(path, settings)     A4 (LIVE5 11:16:36Z): binance_history_v1's TSV (published_utc, catalog, '[label] title', url) as FEED
                                    items: trust A, source and source_kind from the rules' source_binance (binance_cms, venue: the
                                    futures_cms, so spot or futures by the title's words), known_at = published + publisher_lag_s (the rules: 120 s), the label to body_hint,
                                    item_id = sha16(url) (a repeated url is one item)
V1.2 (LIVE4 31 Oct 2026; layer L2): the same text; US, NO_TITLE, MARKET and sha16 come from nc_l0_base (one definition)."""
import calendar as _cal, csv, datetime as _dt, re, html
from typing import Any
from nc_l0_base import MARKET, NO_TITLE, US, sha16          # the market coin key (a name, not a rule); V1.2: one definition each

FILES = ('crypto', 'macro', 'political')
MUTANT = {'no_lag': False}


def _rows(reader, D, f) -> tuple[Any, Any]:          # V1.2: the arrays or [] (typed for pyright)
    """one file's arrays: the real reader names the crypto file 'filtered'"""
    real = hasattr(reader, 'files')
    a = reader.gdelt(str(D), 'filtered' if (real and f == FILES[0]) else f)   # the real reader wants the day as text (TEST1 11:25:45Z)
    meta = a.get('meta', {})
    if hasattr(meta, 'item'):
        import json
        meta = json.loads(str(meta.item())) if not isinstance(meta, dict) else meta
    if meta.get('has') is False:
        return [], meta
    return a, meta


def gdelt_items(reader, D, settings):
    out = []; seen = set()
    for f in FILES:
        a, meta = _rows(reader, D, f)
        if not len(a):
            continue
        srcs = meta.get('srcs') or meta.get('sources_vocab') or []
        titles = a['page_title'] if 'page_title' in a else a['title']
        for i in range(len(a['id'])):
            if bool(a['bad'][i]):
                continue
            rid = str(a['id'][i])
            if rid in seen:
                continue
            seen.add(rid)
            site = srcs[int(a['src'][i])] if srcs else str(a['src'][i])
            title = html.unescape(str(titles[i])) or NO_TITLE   # LIVE4 15:04:23Z: entities decoded once, here
            b = int(a['t'][i])
            trust = 'A' if site in settings.policy_sites else 'C'
            out.append(dict(item_id=sha16(rid), source=site, source_kind='policy' if trust == 'A' else 'desk', trust=trust, published_us=b,
                            published_conf='BATCH', known_at_us=b + settings.batch_delay_s * US, first_poll_after_start=0, title=title,
                            url=str(a['url'][i]), symbols='', body_hint='', family='GDELT', time_rule='BATCH_D', gdelt_file=f))
    return out


def macro_items(cal_rows, settings):
    out = []
    for r in cal_rows:
        ev = (r.get('event_type') or '').strip()
        hi = ev in settings.macro_high; me = ev in settings.macro_medium
        if not (hi or me):
            continue
        t = int(r['utc_ts']) * US
        ks = int(r['known_since_us']) if str(r.get('known_since_us') or '').strip() else 0
        name = r.get('event_name') or ev
        eid = sha16('%s|%d' % (ev, t))
        # D08-02 (OX-CODE2, LIVE5 ruling 14:33:25Z): availability = max(scheduled time, known_since); a row with no vintage (no
        # known_since_us) gets NO 30-min alert row, and its release row is known at the release time only (time_rule SCHEDULE_NO_VINTAGE)
        if ks > 0:
            kinds = (('alert', t - settings.alert_before_s * US), ('release', t)) if hi else (('release', t),); rule = 'SCHEDULE'
        else:
            kinds = (('release', t),); rule = 'SCHEDULE_NO_VINTAGE'
        for rt, k in kinds:
            out.append(dict(item_id=sha16('%s|%s' % (eid, rt)), event_id=eid, name=name, title=name, stream='TRADFI', coin=MARKET,
                            impact='P1' if hi else 'P2', status='scheduled', known_since_us=ks, release_us=t, row_type=rt, source='macro_calendar',
                            source_kind='calendar', trust='A', published_us=k, published_conf='SCHEDULE', known_at_us=max(k, ks), first_poll_after_start=0,
                            url='', symbols='', body_hint='', family='CALENDAR', time_rule=rule, gdelt_file=''))
    return out


def feed_items(rows):
    out = []
    for r in rows:
        out.append(dict(item_id=r['item_id'], source=r['source'], source_kind=r.get('source_kind', ''), trust=r.get('trust', ''),
                        published_us=int(r['published_utc'] or r['known_at_utc']), published_conf=r.get('published_conf', '') or 'NONE', known_at_us=int(r['known_at_utc']),   # LIVE5: no publisher time = first sight (written once, at first sight)
                        first_poll_after_start=int(r.get('first_poll_after_start') or 0), title=html.unescape(r.get('title', '')), url=r.get('url', ''),
                        symbols=r.get('symbols', ''), body_hint=r.get('body_hint', ''), family='FEED', time_rule='FIRST_SEEN', gdelt_file=''))
    return out


def binance_items(path, settings):
    lag = 0 if MUTANT['no_lag'] else int(settings.publisher_lag_s) * US
    src, kind = settings.kv['source_binance'].split('|')                     # the source name and kind come from the rules (TEST1's guard)
    out, seen = [], set()
    with open(path, encoding='utf-8') as f:
        for r in csv.DictReader((l for l in f if not l.startswith('#')), delimiter='\t'):
            iid = sha16(r['url'])
            if iid in seen:
                continue
            seen.add(iid)
            m = re.match(r'\[([^\]]*)\]\s*(.*)$', r['title'])
            label, title = (m.group(1), m.group(2)) if m else ('', r['title'])
            pub = _cal.timegm(_dt.datetime.strptime(r['published_utc'], '%Y-%m-%dT%H:%M:%SZ').timetuple()) * US
            out.append(dict(item_id=iid, source=src, source_kind=kind, trust='A', published_us=pub, published_conf='PUBLISHER',
                            known_at_us=pub + lag, first_poll_after_start=0, title=' '.join(title.split()), url=r['url'], symbols='',
                            body_hint=label, family='FEED', time_rule='PUBLISHER_LAG', gdelt_file=''))
    return out
