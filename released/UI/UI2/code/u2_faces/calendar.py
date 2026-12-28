#!/usr/bin/env python3
"""u2_faces/calendar.py -- THE CALENDAR / NEWS FACE.

SELECTING A DAY SHOWS TWO TABLES, ONE UNDER THE OTHER: the day's EVENTS, then the day's
NEWS. Both come from the kit's ONE table function, because the Day page shows the same two
and "same shapes" is a law, not a coincidence.

IT IS A READING FACE. It counts, filters and sorts; it does not rank, score or invent an
"importance" -- the order is explicit that importance is the owner's ruling and arrives as a
COLUMN, never as this face's judgement (F7058 R6).

NO CONDUCTOR. This order forbids it and nothing here reads it.

THE TIME LAW IS APPLIED IN THE READ PATH, NOT HERE, on BOTH stores -- and they do not share
a vocabulary. The calendar says EXACT / SCHEDULED / DATE-ONLY; the news says STAMP-15MIN,
PUBLISHER, DATE-ONLY, URL-DATE-ONLY and one row with no word at all. 1,113 of 1,870 calendar
rows and 2,220 of 18,972 news items carry NO minute, and 16,254 news items carry a
QUARTER-HOUR rather than an instant. Every one of them reaches this face with the minute
already withheld, so a face that wanted to draw one could not: there is none here to draw."""
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import u2_readers.news as NEWS                                  # noqa: E402  (V2.11, R3: was u2_read)

FACE_JS = '/static/calendar.js'


def calendar(params):
    vocab = NEWS.calendar_vocab()
    if 'card' in vocab:
        return {'title': 'Calendar', '_face_js': FACE_JS, 'card': vocab['card']}
    ty = params.get('type') or None
    src = params.get('source') or None
    # THE NEWS FILTERS ARE ITS OWN. The two stores share no vocabulary, so sharing one
    # `type` box between them would silently blank a table the moment a reader picked a
    # word the other store has never heard of.
    mean = params.get('meaning') or None
    nsrc = params.get('nsource') or None
    tier = params.get('tier') or None
    months = None
    ym = params.get('ym') or None
    day = params.get('d') or params.get('arg') or None
    if not ym:
        # default to the month of the day in view, else the store's own last month
        probe = NEWS.calendar_month('', type_=ty, source=src)
        months = (probe.get('months') or {}).get('v') or []
        ym = (day[:6] if day else None) or (months[-1] if months else '')
    m = NEWS.calendar_month(ym, type_=ty, source=src)
    out = {
        'title': 'Calendar',
        '_sub': ('every event and every story the two stores hold. It counts, filters and '
                 'sorts — it does not rank, and it never shows a time the source did not '
                 'give.'),
        '_face_js': FACE_JS,
        'vocab': vocab,
        'month': m,
        'ym': ym,
        'type': ty,
        'source': src,
        'day': day,
        'news_vocab': NEWS.news_vocab(),
        'meaning': mean,
        'nsource': nsrc,
        'tier': tier,
    }
    if day:
        out['day_events'] = NEWS.calendar_day(day, type_=ty, source=src)
        out['day_news'] = NEWS.news_day(day, meaning=mean, source=nsrc, tier=tier)
        # WHY A DAY IS THIN, IN THE BUILDER'S OWN COUNTS. Measured over the 32 built days:
        # weekdays carry 439-1,388 items and weekends 150-310, and three weekend days carry
        # no venue notice at all because the exchanges post nothing. Without this a quiet
        # Sunday looks like a broken pipeline.
        out['news_coverage'] = NEWS.news_coverage(day)
    return out


ROUTES = [('/calendar/', calendar)]
