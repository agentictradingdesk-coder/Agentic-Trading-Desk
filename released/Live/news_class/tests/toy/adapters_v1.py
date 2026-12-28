"""TOY adapters (TEST1): only to prove the tests. Interface: tests/INTERFACE_NEWS_CLASS_V1.md."""
import hashlib, os
import news_class as NC

M = os.environ.get('NEWS_MUTANT', '')
US = NC.US
STREAMS = ('crypto', 'macro', 'political')


def gdelt_items(reader, D, settings):
    out, seen = [], {}
    official = set(settings.words('official_sites'))
    for st in STREAMS:
        d = reader.gdelt(D, st)
        srcs = d['meta']['srcs']
        for i in range(len(d['t'])):
            if d['bad'][i] or d['dup'][i]:
                continue
            gid = str(d['id'][i])
            iid = hashlib.sha256(gid.encode('utf-8')).hexdigest()[:16]
            key = iid if M != 'dup_files' else iid + st
            if key in seen:
                continue
            title = str(d['page_title'][i])
            if M == 'drop_no_title' and title == 'NO_TITLE':
                continue
            site = srcs[int(d['src'][i])].lower()
            t = int(d['t'][i])
            a = site in official
            seen[key] = dict(item_id=iid if M != 'dup_files' else NC.sha16_bytes(key.encode()), source=site, source_kind='policy' if a else 'desk',
                             trust='A' if a else 'C', published_us=t, published_conf='BATCH', known_at_us=t + settings.batch_delay_s * US,
                             first_poll_after_start=0, title=title, url=str(d['url'][i]), symbols='', body_hint='', family='GDELT',
                             time_rule='BATCH_D', gdelt_file=st)
            out.append(seen[key])
    return out


def macro_items(cal_rows, settings):
    hi, me = set(settings.words('macro_high')), set(settings.words('macro_medium'))
    out = []
    for r in cal_rows:
        k = r['event_type']
        if k not in hi and k not in me:
            continue
        t = int(r['utc_ts']) * US
        eid = '%s_%s' % (k, r['utc_ts'])
        base = dict(event_id=eid, name=r['event_name'], stream='TRADFI', coin='MARKET', impact='P1' if k in hi else 'P2',
                    status='scheduled', known_since_us=int(r.get('known_since_us', 0)), release_us=t, source='macrocal', source_kind='calendar',
                    trust='A', published_conf='SCHEDULE', first_poll_after_start=0, title=r['event_name'], url='', symbols='', body_hint='',
                    family='CALENDAR', time_rule='SCHEDULE', gdelt_file='')
        if k in hi and M != 'cal_no_alert':
            out.append(dict(base, item_id=NC.sha16_bytes((eid + '|alert').encode()), row_type='alert', published_us=t - 1800 * US,
                            known_at_us=t - 1800 * US))
        out.append(dict(base, item_id=NC.sha16_bytes((eid + '|release').encode()), row_type='release', published_us=t, known_at_us=t))
    return out


def feed_items(rows):
    out = []
    for r in rows:
        out.append(dict(item_id=r['item_id'], source=r['source'], source_kind=r['source_kind'], trust=r['trust'],
                        published_us=int(r['published_utc']), published_conf=r['published_conf'], known_at_us=int(r['known_at_utc']),
                        first_poll_after_start=int(r['first_poll_after_start']), title=r['title'], url=r['url'], symbols=r['symbols'],
                        body_hint=r.get('body_hint', ''), family='FEED', time_rule='FIRST_SEEN', gdelt_file=''))
    return out
