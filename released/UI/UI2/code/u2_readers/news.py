#!/usr/bin/env python3
"""u2_readers/news.py -- UI2's reader of the old newsfeed (UI2 V2.11; refactor R3, 31 Oct 2026; ARCHITECTURE_UI2_V3 layer L2).

THE NEWS AND THE CALENDAR of the old tree's newsfeed (FOR/newsfeed_live: calendar/ and days/; the Calendar tab, u2_faces/calendar.py).

Every function here was moved WHOLE from code/u2_read.py (V2.10, RELEASE_UI2_V2_10 5c01af84e2399852); no line of a body changed.
READ-ONLY. PAPER F258."""
import csv
import glob
import io
import json
import os
from u2_readers.common import absent, wrap
from u2_readers.legacy import FOR


CALENDAR_DIR = 'newsfeed_live/calendar'


_CAL_CACHE = {}


def _calendar_file():
    """The calendar store's own file, found by its declared name. There is one; if the
    range changes the filename changes with it, so it is GLOBBED and never written down."""
    pat = os.path.join(FOR, CALENDAR_DIR, 'CALENDAR_EVENTS_*.csv')
    got = sorted(glob.glob(pat))
    return (got[-1] if got else None), (CALENDAR_DIR + '/CALENDAR_EVENTS_<from>_<to>.csv')


def calendar_rows():
    """EVERY CALENDAR EVENT, read from the canonical store and never fetched or computed.

    THE ONE LAW ON THIS DATA IS `confidence`, AND IT IS NOT COSMETIC:
        EXACT      the source published an instant     -> the minute is real
        SCHEDULED  a known release time for the series -> the minute is real, and scheduled
        DATE-ONLY  the DAY is known and the minute is NOT
    Measured on this store: 600 of 1,349 rows -- 44% -- are DATE-ONLY, and every one of them
    carries an EMPTY time_utc. So this reader does not decide anything: it hands back
    `time: None` for those rows and a WORD in its place. A face that draws them at a minute
    would be lying about nearly half the calendar, and it cannot, because there is no minute
    here to draw."""
    p, rel = _calendar_file()
    if not p:
        return [], rel, absent('ABSENT', 'no calendar events file on disk', rel)
    try:
        st = os.stat(p)
        stamp = (st.st_mtime_ns, st.st_size)
    except OSError:
        return [], rel, absent('ABSENT', 'calendar events file unreadable', rel)
    if _CAL_CACHE.get('stamp') == stamp:
        return _CAL_CACHE['rows'], rel, None
    rows = []
    try:
        with io.open(p, encoding='utf-8', errors='replace') as fh:
            first = fh.readline()
            if not first.startswith('#'):
                fh.seek(0)
            for r in csv.DictReader(fh):
                d = (r.get('day') or '').strip()
                if not d:
                    continue
                t = (r.get('time_utc') or '').strip()
                conf = (r.get('confidence') or '').strip()
                # THE LAW, APPLIED ONCE, HERE. No face gets a minute it must not draw.
                has_time = bool(t) and conf != 'DATE-ONLY'
                rows.append({
                    'day': d,
                    'time': t if has_time else None,
                    'time_word': None if has_time else 'day only',
                    'name': (r.get('name') or '').strip(),
                    'type': (r.get('type') or '').strip(),
                    'source': (r.get('source') or '').strip(),
                    'confidence': conf,
                    'scope': (r.get('scope') or '').strip(),
                })
    except Exception:
        return [], rel, absent('BREAK', 'calendar events file present but unreadable', rel)
    _CAL_CACHE['stamp'] = stamp
    _CAL_CACHE['rows'] = rows
    return rows, rel, None


def calendar_vocab():
    """THE TYPES AND SOURCES THIS STORE ACTUALLY HOLDS, counted from the file every call.
    The order is explicit that the type list GROWS, so nothing here is written down: a new
    type appears in the filters the moment it appears in the store."""
    rows, rel, card = calendar_rows()
    if card:
        return {'card': card}
    ty, so, cf = {}, {}, {}
    for r in rows:
        ty[r['type']] = ty.get(r['type'], 0) + 1
        so[r['source']] = so.get(r['source'], 0) + 1
        cf[r['confidence']] = cf.get(r['confidence'], 0) + 1
    return {
        'types': wrap(sorted(ty), rel, 'distinct type over %d calendar rows' % len(rows)),
        'sources': wrap(sorted(so), rel, 'distinct source over %d calendar rows' % len(rows)),
        'by_type': wrap(ty, rel, 'count of event per type'),
        'by_source': wrap(so, rel, 'count of event per source'),
        'by_confidence': wrap(cf, rel, 'count of event per confidence'),
        'n_events': wrap(len(rows), rel, 'count of row over the calendar store'),
        'n_days': wrap(len({r['day'] for r in rows}), rel,
                       'distinct day over the calendar store'),
        'read_from': rel,
        'time_law': ('confidence says whether the TIME is real. EXACT and SCHEDULED carry a '
                     'minute; DATE-ONLY does not, and no face may draw one for it -- those '
                     'rows reach the glass with no time at all and wear the words "day only". '
                     'They are not midnight.'),
    }


def calendar_month(ym, type_=None, source=None):
    """ONE MONTH, AS A GRID OF DAY COUNTS. Counting and filtering only (F7058 R6): no
    ranking, no score, no importance -- if importance is wanted it arrives as a COLUMN by
    the owner's ruling, never as this face's judgement."""
    rows, rel, card = calendar_rows()
    if card:
        return {'card': card}
    keep = [r for r in rows
            if (not type_ or r['type'] == type_) and (not source or r['source'] == source)]
    ym = str(ym or '')[:6]
    per = {}
    for r in keep:
        if r['day'][:6] == ym:
            per[r['day']] = per.get(r['day'], 0) + 1
    months = sorted({r['day'][:6] for r in keep})
    return {
        'ym': ym, 'months': wrap(months, rel, 'distinct month over the kept rows'),
        'counts': wrap(per, rel, 'count of event per day in %s under the chosen filters' % ym),
        'n_month': wrap(sum(per.values()), rel, 'events kept in %s' % ym),
        'n_kept': wrap(len(keep), rel, 'events kept by the chosen filters, whole store'),
        'read_from': rel,
    }


def calendar_day(day, type_=None, source=None):
    """THE EVENTS ON ONE DAY, in the store's own order, each carrying its time OR the word.

    A DAY WITH NOTHING SCHEDULED IS A FACT, AND AN EMPTY SPACE IS AN UNANSWERED QUESTION.
    So a day with no rows comes back with a WORD saying so, never as an empty list the face
    has to interpret. That distinction is the one the whole program runs on (F6329)."""
    rows, rel, card = calendar_rows()
    if card:
        return {'card': card}
    keep = [r for r in rows if r['day'] == str(day)
            and (not type_ or r['type'] == type_)
            and (not source or r['source'] == source)]
    keep.sort(key=lambda r: (r['time'] is None, r['time'] or '', r['type'], r['name']))
    if not keep:
        return {'rows': [], 'n': wrap(0, rel, 'calendar rows for %s' % day),
                'none_word': absent(
                    'HAVE',
                    'no scheduled events on this day. The calendar store covers %s and this '
                    'day is inside it, so this is a MEASURED nothing, not a gap -- the store '
                    'was read and it holds no row for %s.' % (_cal_range_words(), day), rel),
                'read_from': rel}
    out = []
    for r in keep:
        out.append({
            'time': wrap(r['time'], rel) if r['time'] else dict(absent(
                'HAVE', 'this source published a DAY and not a minute (confidence '
                        'DATE-ONLY), so no time is shown -- it is not midnight', rel),
                show='day only'),
            'time_word': wrap(r['time_word'], rel),
            'name': wrap(r['name'], rel),
            'type': wrap(r['type'], rel),
            'source': wrap(r['source'], rel),
            'confidence': wrap(r['confidence'], rel),
            'scope': wrap(r['scope'], rel),
        })
    return {'rows': out, 'n': wrap(len(out), rel, 'calendar rows for %s' % day),
            'n_dateonly': wrap(len([r for r in keep if r['time'] is None]), rel,
                               'rows on this day whose source gave a day and not a minute'),
            'read_from': rel}


NEWS_DIR = 'newsfeed_live/days'


_NEWS_CACHE = {}


# THE WORDS THAT POSITIVELY DECLARE A PUBLISHED INSTANT. Nothing else does.
NEWS_INSTANT_WORDS = ('PUBLISHER', 'EXACT', 'SCHEDULED', 'PUBLISHED')


def _news_instant(conf):
    """TRUE only when the word POSITIVELY declares that a source published an instant.

    THIS IS A WHITELIST AND IT FAILS TOWARDS SILENCE ON PURPOSE. I first wrote it as a
    blacklist of date-only spellings, and it was WRONG on this store within the hour: the
    coverage file spells the missing word `null`, which is not blank and does not end in
    DATE-ONLY, so a row with NO TIME CONFIDENCE AT ALL was counted as a published instant.
    That is the F6329 defect exactly -- an absence counted as a fact -- committed inside the
    reader whose one job is this law.

    A whitelist cannot make that mistake. An unrecognised word loses PRECISION (a real
    instant would be shown as having no minute) and never GAINS it. Losing precision is
    visible and recoverable; inventing a minute nobody published is neither. Every word in
    the store is surfaced with its count by news_vocab(), so a new spelling is seen and
    added deliberately rather than trusted silently."""
    return (conf or '').strip().upper() in NEWS_INSTANT_WORDS


def _news_dateonly(conf):
    """TRUE when the source gave a DAY and not a minute -- said in the store's own words."""
    c = (conf or '').strip().upper()
    return c.endswith('DATE-ONLY') or c in ('DAY-ONLY', 'DATE')


def _news_noword(conf):
    """TRUE when the row carries no usable confidence word at all. `null` is how the
    builder's own coverage file spells this; blank is how the CSV spells it."""
    c = (conf or '').strip().upper()
    return c in ('', 'NULL', 'NONE', 'NAN', 'UNKNOWN')


def _news_window(conf):
    """The bucket width in minutes when the word says a BUCKET, else 0.
    STAMP-15MIN is 85.7% of this store: the majority of the news has a quarter-hour, not a
    minute, and a face that prints its lower edge as an instant is inventing precision on
    sixteen thousand rows."""
    c = (conf or '').strip().upper()
    if c.startswith('STAMP-') and c.endswith('MIN'):
        mid = c[len('STAMP-'):-len('MIN')]
        try:
            n = int(mid)
        except ValueError:
            return 0
        return n if n > 0 else 0
    return 0


def _hhmm(ts):
    """The HH:MM inside an ISO stamp, with no arithmetic on it."""
    if not ts or 'T' not in ts:
        return None
    return ts.split('T', 1)[1][:5]


def _plus_min(hhmm, add):
    """The other end of a declared bucket. This is the ONE place minutes are added, it is
    addition inside a stated window and not a re-bucketing of anybody's data, and it never
    rolls past a day: 23:55 + 15 says 24:00 rather than pretending the next day."""
    try:
        h, m = int(hhmm[:2]), int(hhmm[3:5])
    except (ValueError, TypeError, IndexError):
        return None
    t = h * 60 + m + add
    if t >= 1440:
        return '24:00'
    return '%02d:%02d' % (t // 60, t % 60)


def _news_file(day, kind):
    rel = '%s/NEWS_%s_%s.%s' % (NEWS_DIR, kind, day, 'json' if kind == 'COVERAGE' else 'csv')
    return os.path.join(FOR, rel), rel


def news_days():
    """WHICH DAYS THE NEWS STORE HOLDS, globbed from the directory every call. The feed
    grows; nothing here is written down."""
    pat = os.path.join(FOR, NEWS_DIR, 'NEWS_DAY_*.csv')
    got = sorted(os.path.basename(g)[9:17] for g in glob.glob(pat))
    return got, NEWS_DIR + '/NEWS_DAY_<day>.csv'


def news_coverage(day):
    """WHAT RAN AND WHAT WAS ABSENT, read from the builder's own coverage file.

    THIS IS THE ANSWER TO "WHY IS THIS DAY THIN". Measured across the 32 built days:
    weekdays carry 439-1,388 items, weekends 150-310, and three weekend days carry no
    venue notice at all because the exchanges post nothing on a Sunday. A face that shows
    a quiet Sunday with no explanation invites the reader to diagnose a broken pipeline.
    The counts are the BUILDER's, not mine -- I do not recount them."""
    p, rel = _news_file(day, 'COVERAGE')
    if not os.path.isfile(p):
        return {'card': absent('ABSENT', 'no coverage file was built for %s' % day, rel)}
    try:
        with io.open(p, encoding='utf-8', errors='replace') as fh:
            c = json.load(fh)
    except Exception:
        return {'card': absent('BREAK', 'coverage file present but unreadable', rel)}
    by_src = c.get('by_source') or {}
    tc = c.get('time_confidence') or {}
    exact = sum(v for k, v in tc.items() if _news_instant(k))
    return {
        'day': day,
        'era': c.get('era'),
        'n_sources': wrap(len(by_src), rel, 'distinct source that answered on this day'),
        'n_items': wrap(c.get('n_items'), rel, 'items the builder kept for this day'),
        'n_stories': wrap(c.get('n_clusters'), rel, "the BUILDER's own cluster count"),
        'n_exact': wrap(exact, rel,
                        'items whose source published an INSTANT (not a bucket, not a day)'),
        'by_source': wrap(by_src, rel, 'count of item per source'),
        'by_meaning': wrap(c.get('by_meaning') or {}, rel, 'count of item per meaning'),
        'by_tier': wrap(c.get('by_tier') or {}, rel, 'count of item per tier'),
        'time_confidence': wrap(tc, rel, 'count of item per time-confidence word'),
        'minutes_with_news': wrap(c.get('minutes_with_news'), rel,
                                  'minutes of the day carrying at least one item'),
        'built_utc': c.get('built_utc'),
        'read_from': rel,
    }


def news_rows(day):
    """EVERY NEWS ITEM ON ONE DAY, one dict per stored row, with LAW 1 applied HERE so that
    no face ever receives a minute it must not draw."""
    p, rel = _news_file(day, 'DAY')
    if not os.path.isfile(p):
        return [], rel, absent('ABSENT', 'no news file was built for %s' % day, rel)
    try:
        st = os.stat(p)
        stamp = (st.st_mtime_ns, st.st_size)
    except OSError:
        return [], rel, absent('ABSENT', 'news file unreadable', rel)
    hit = _NEWS_CACHE.get(day)
    if hit and hit[0] == stamp:
        return hit[1], rel, None
    rows = []
    try:
        with io.open(p, encoding='utf-8', errors='replace') as fh:
            for r in csv.DictReader(fh):
                conf = (r.get('time_confidence') or '').strip()
                ts = (r.get('published_utc') or '').strip()
                win = _news_window(conf)
                dayonly = _news_dateonly(conf)
                noword = _news_noword(conf)
                # AN UNRECOGNISED WORD IS NOT AN INSTANT. Only the whitelist grants a minute.
                if not (win or _news_instant(conf)):
                    dayonly = dayonly or not noword
                hm = None if (dayonly or noword) else _hhmm(ts)
                # THE LAW, APPLIED ONCE, HERE. Three classes, and two of them show no minute:
                #   a DAY the source gave      -> "day only"   (we know what it published)
                #   NO WORD at all             -> "no time"    (we do not, so we say nothing)
                #   a BUCKET                   -> a window, never its lower edge
                if noword:
                    t, tword, twin = None, 'no time', None
                elif dayonly:
                    t, tword, twin = None, 'day only', None
                elif win:
                    t, tword = None, None
                    end = _plus_min(hm, win) if hm else None
                    twin = (hm + '–' + end) if (hm and end) else None
                    if not twin:
                        t, tword = None, 'no time'
                else:
                    t, tword, twin = hm, (None if hm else 'no time'), None
                mj = (r.get('minute_joinable') or '').strip()
                rows.append({
                    'time': t, 'time_word': tword, 'time_window': twin,
                    'confidence': conf, 'window_min': win, 'dayonly': dayonly,
                    'joinable': mj,
                    # K-R: the two columns must agree. If they ever stop agreeing the face
                    # SAYS SO instead of silently believing one of them.
                    'noword': noword,
                    'joins_disagree': bool(mj) and ((mj == '1') == bool(dayonly or noword)),
                    'source': (r.get('source') or '').strip(),
                    'outlet': (r.get('outlet') or '').strip(),
                    'tier': (r.get('tier') or '').strip(),
                    'meaning': (r.get('meaning') or '').strip(),
                    'title': (r.get('title') or '').strip(),
                    'url': (r.get('url') or '').strip(),
                    'cluster': (r.get('cluster_id') or '').strip(),
                    'n_carriers': (r.get('n_carriers') or '').strip(),
                    'first': (r.get('is_first_carrier') or '').strip() == '1',
                })
    except Exception:
        return [], rel, absent('BREAK', 'news file present but unreadable', rel)
    _NEWS_CACHE[day] = (stamp, rows)
    return rows, rel, None


def news_vocab(day=None):
    """THE MEANINGS, SOURCES, TIERS AND TIME WORDS THIS STORE ACTUALLY HOLDS, counted from
    the files every call. Read from the FILE so a source added tomorrow appears in the
    filter tomorrow with no code change -- the same law the calendar tab already obeys."""
    days, drel = news_days()
    if not days:
        return {'card': absent('ABSENT', 'the news store holds no built day', drel)}
    look = [day] if (day and day in days) else days
    me, so, ti, tc, ou = {}, {}, {}, {}, set()
    n = 0
    for d in look:
        rows, rel, card = news_rows(d)
        if card:
            continue
        for r in rows:
            n += 1
            me[r['meaning']] = me.get(r['meaning'], 0) + 1
            so[r['source']] = so.get(r['source'], 0) + 1
            ti[r['tier']] = ti.get(r['tier'], 0) + 1
            w = r['confidence'] or '(none)'
            tc[w] = tc.get(w, 0) + 1
            ou.add(r['outlet'])
    return {
        'meanings': wrap(sorted(k for k in me if k), drel, 'distinct meaning'),
        'sources': wrap(sorted(k for k in so if k), drel, 'distinct source'),
        'tiers': wrap(sorted(k for k in ti if k), drel, 'distinct tier'),
        'by_meaning': wrap(me, drel, 'count of item per meaning'),
        'by_source': wrap(so, drel, 'count of item per source'),
        'by_confidence': wrap(tc, drel, 'count of item per time-confidence word'),
        'n_items': wrap(n, drel, 'count of item over the days read'),
        'n_days': wrap(len(days), drel, 'built day in the news store'),
        'n_outlets': wrap(len([k for k in ou if k]), drel, 'distinct outlet'),
        'days': wrap(days, drel, 'the days the news store holds'),
        'read_from': drel,
        'time_law': ('time_confidence says whether the TIME is real. PUBLISHER carries a '
                     'real instant; STAMP-15MIN carries a QUARTER-HOUR and prints as a '
                     'window, never a minute; DATE-ONLY and URL-DATE-ONLY carry no minute '
                     'at all and print the words "day only". They are not midnight, even '
                     'though the file stamps them 00:00.'),
        'cluster_law': ('one line per STORY, not per copy. Rows sharing a cluster_id are '
                        'one story; the line shows the first carrier and how many carried '
                        'it. Eight affiliates running one wire copy is ONE row, x8.'),
    }


def news_day(day, meaning=None, source=None, tier=None):
    """THE DAY'S NEWS AS STORIES -- one row per cluster_id, never one per copy.

    THE FOLDS ARE `first` AND `count`, BOTH INSIDE THE F7058 R6 CARVE-OUT. The representative
    row is the store's own is_first_carrier (exactly one per cluster on every day measured);
    when a file is missing that flag the FIRST row in the store's own order is used. Nothing
    is averaged, ranked or scored: this face may count, filter and sort, and it may not
    compute an importance. If the owner wants importance it arrives as a COLUMN."""
    rows, rel, card = news_rows(day)
    if card:
        return {'card': card}
    keep = [r for r in rows
            if (not meaning or r['meaning'] == meaning)
            and (not source or r['source'] == source)
            and (not tier or r['tier'] == str(tier))]
    order, seen = [], {}
    for r in keep:
        cid = r['cluster'] or ('~' + r['title'])
        if cid not in seen:
            seen[cid] = {'rep': r, 'n': 0, 'outlets': [], 'first_seen': len(order)}
            order.append(cid)
        g = seen[cid]
        g['n'] += 1
        if r['first'] and not g['rep']['first']:
            g['rep'] = r
        if r['outlet'] and r['outlet'] not in g['outlets']:
            g['outlets'].append(r['outlet'])
    groups = [seen[c] for c in order]
    groups.sort(key=lambda g: (g['rep']['time_window'] is None and g['rep']['time'] is None,
                               g['rep']['time'] or g['rep']['time_window'] or '',
                               g['first_seen']))
    if not groups:
        why = ('no news captured for this day. ' + (
            'The news store holds %d built days and %s is not one of them, so nothing was '
            'read.' % (len(news_days()[0]), day) if not rows else
            'The store holds %d items for %s and none matches this filter.' % (len(rows), day)))
        return {'rows': [], 'n': wrap(0, rel, 'stories for %s' % day),
                'n_items': wrap(len(rows), rel, 'stored items for %s before filtering' % day),
                'none_word': absent('HAVE', why, rel), 'read_from': rel}
    out = []
    for g in groups:
        r = g['rep']
        # THE WORD THE READER SEES IS THE HUMAN ONE. `HAVE` is the F6329 CLASS of the
        # absence -- the store was read and it holds no minute -- and it is meaningless to
        # a person looking at a table. The class rides in `word` for the checks; `show`
        # carries what the glass prints. A code name is not
        # a word a person can read.
        if r.get('noword'):
            tcell = absent('HAVE', 'this row carries NO time-confidence word, so nothing '
                                   'here declares its minute to be real -- no time is '
                                   'shown. The file stamps it 00:00; that stamp is not '
                                   'evidence.', rel)
            tcell['show'] = 'no time'
        elif r['dayonly']:
            tcell = absent('HAVE', 'this source published a DAY and not a minute '
                                   '(%s), so no time is shown -- it is not midnight, even '
                                   'though the file stamps it 00:00'
                                   % (r['confidence'] or 'no confidence word'), rel)
            tcell['show'] = 'day only'
        elif r['time_window']:
            tcell = wrap(r['time_window'], rel,
                         'a %d-minute bucket the source published in, not an instant'
                         % r['window_min'])
        elif r['time']:
            tcell = wrap(r['time'], rel, 'the instant the source published (%s)'
                         % (r['confidence'] or 'no word'))
        else:
            tcell = absent('HAVE', 'this row carries no usable time', rel)
            tcell['show'] = 'no time'
        out.append({
            'time': tcell,
            'time_window': wrap(r['time_window'], rel) if r['time_window'] else None,
            'meaning': wrap(r['meaning'], rel),
            'title': wrap(r['title'], rel),
            'outlet': wrap(r['outlet'], rel),
            'source': wrap(r['source'], rel),
            'tier': wrap(r['tier'], rel),
            'url': r['url'],
            'confidence': wrap(r['confidence'], rel),
            # THE CARRIER COUNT IS THE CLUSTER'S, AND THE OUTLET COUNT IS DISTINCT.
            # 109 copies of one story from ONE outlet must not read as 109 outlets.
            'carriers': wrap(g['n'], rel, 'stored copies of this one story'),
            'n_outlets': wrap(len(g['outlets']), rel, 'DISTINCT outlets that carried it'),
            'outlets': wrap(g['outlets'][:12], rel, 'the distinct outlets, first 12'),
        })
    dis = [r for r in keep if r['joins_disagree']]
    return {
        'rows': out,
        'n': wrap(len(out), rel, 'stories (distinct cluster_id) for %s' % day),
        'n_items': wrap(len(keep), rel, 'stored items folded into those stories'),
        'n_dayonly': wrap(len([g for g in groups if g['rep']['dayonly']]), rel,
                          'stories whose source gave a day and not a minute'),
        'n_noword': wrap(len([g for g in groups if g['rep'].get('noword')]), rel,
                         'stories carrying no time-confidence word at all'),
        'n_window': wrap(len([g for g in groups if g['rep']['time_window']]), rel,
                         'stories carrying a BUCKET rather than an instant'),
        'n_exact': wrap(len([g for g in groups
                             if g['rep']['time'] and not g['rep']['time_window']]), rel,
                        'STORIES whose source published an instant -- a story count, and '
                        'the coverage file counts ITEMS, so the two need not be equal'),
        'collapsed': wrap(len(keep) - len(out), rel,
                          'copies folded away by the one-line-per-story law'),
        'disagree': (absent('BREAK', '%d rows have a minute_joinable that contradicts their '
                                     'time-confidence word' % len(dis), rel) if dis else None),
        'read_from': rel,
    }


def _cal_range_words():
    p, rel = _calendar_file()
    if not p:
        return 'no range'
    b = os.path.basename(p).replace('CALENDAR_EVENTS_', '').replace('.csv', '')
    return b.replace('_', '..')
