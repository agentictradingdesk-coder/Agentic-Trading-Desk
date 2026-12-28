"""l2_collectors.py (news_feed V1.2, LIVE4 31 Oct 2026): LAYER 2, one collector per source row (make_collectors), including the
aggregator's OWN collectors (rss, binance, kucoin, treasury_json, treasury, fedreg, nyfed) from tools/news_pull/aggregator.py
41bc350b2e766a8e: another tool's file, kept as an exact copy under tree/ (H3), loaded by path with its sha16 checked, never edited.
The aggregator's meaning filter (classify, DROP) is NOT applied (ARCH_NEWS_FEED_V2 sec 3). Its get() turns a failure into b'', so an
empty answer raises EmptyAnswer. load_agg and AGG_CALLS are news_watch_v1.py's load_agg and collector (402fd8b8c8d93c90), moved;
agg_collector and make_collectors are collectors_v1.py's (17a6be49d8a98d30). Imports layers 0 and 2."""
import importlib.util

from l0_base import file_sha16
from l2_net import LIST_COLLECTORS, VENUE_COLLECTORS, EmptyAnswer, calendar_raw, gdelt_time

AGG_PIN = '41bc350b2e766a8e'
CONF_OF = {'PUBLISHER': 'PUBLISHER', 'URL-DATE-ONLY': 'DATE_ONLY', 'NO-PUBLISHER-TIME': 'NONE'}
# the aggregator's live call for each 'how' (its run(live=True) arguments); gkg is history only: no live call
AGG_CALLS = {'rss': lambda agg, name, url: (lambda: agg.collect_rss(name, url, None)),
             'binance': lambda agg, name, url: (lambda: agg.collect_binance(None, max_pages=2)),
             'kucoin': lambda agg, name, url: (lambda: agg.collect_kucoin(url, None)),
             'treasury_json': lambda agg, name, url: (lambda: agg.collect_treasury_json(url, None)),
             'treasury': lambda agg, name, url: (lambda: agg.collect_treasury(url, None)),
             'fedreg': lambda agg, name, url: (lambda: agg.collect_fedreg(url, None)),
             'nyfed': lambda agg, name, url: (lambda: agg.collect_nyfed(url, None))}
AGG_HOWS = tuple(AGG_CALLS)


def load_agg(path, want):
    """the aggregator module loaded from its file, refused (ValueError) when its sha16 is not the pin"""
    got = file_sha16(path)
    if got != want:
        raise ValueError('aggregator %s is %s, not %s' % (path, got, want))
    spec = importlib.util.spec_from_file_location('aggregator_pinned', path)
    if spec is None or spec.loader is None:
        raise ValueError('aggregator %s cannot be loaded' % path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def agg_collector(agg, src):
    how = src['how']
    if how not in AGG_CALLS:
        raise ValueError('%s: the aggregator has no live collector for how=%s' % (src['name'], how))
    call = AGG_CALLS[how](agg, src['name'] if how != 'binance' else 'binance', src['url'])

    def f(now_us):
        rows = call()
        if not rows:
            raise EmptyAnswer('the aggregator returned nothing (its get() hides HTTP errors as an empty body)')
        out = []
        for r in rows:
            pub, title, link = (r[0] or ''), (r[1] if len(r) > 1 else ''), (r[2] if len(r) > 2 else '')
            conf = CONF_OF.get(r[3] if len(r) > 3 else 'PUBLISHER', 'PUBLISHER') if pub else 'NONE'
            out.append(dict(published=pub, title=title or '', link=link or '', time_conf=conf, symbols='', summary=''))
        return out
    return f


def make_collectors(sources, agg_path, agg_sha, root):
    """{name: callable(now_us)} for every source row; refuses (ValueError) a source whose how has no collector"""
    agg = load_agg(agg_path, agg_sha); out = {}
    for s in sources:
        how = s['how']
        if how in AGG_HOWS:
            out[s['name']] = agg_collector(agg, s)
        elif how == 'listdiff':
            if s['name'] not in LIST_COLLECTORS:
                raise ValueError('%s: no list collector' % s['name'])
            out[s['name']] = LIST_COLLECTORS[s['name']](s)
        elif how in VENUE_COLLECTORS:
            out[s['name']] = VENUE_COLLECTORS[how](s)
        elif how == 'calendar_raw':
            out[s['name']] = calendar_raw(s, root)
        elif how == 'gdelt_time':
            out[s['name']] = gdelt_time(s)
        else:
            raise ValueError('%s: how=%s has no collector' % (s['name'], how))
    return out
