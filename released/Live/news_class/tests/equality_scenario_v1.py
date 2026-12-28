#!/usr/bin/env python3
"""equality_scenario_v1.py (Live/news_class V1.2, LIVE4 31 Oct 2026; ARCHITECTURE.md 12.4, the change gate): ONE run of the classifier
found in CODE over real and planted inputs, every output written under OUT. Run it once with the old edition's code and once with this
home's code/, then equality_gate_v1.py compares the two folders file by file. CODE is either a V1.1 folder (news_class.py holds the whole
classifier) or a V1.2 code/ (the layer modules); the scenario calls only the names both have.
  inputs   real: the news feed's sealed items of 4 days (FEED, 12 columns), the Binance CMS history (A4: 1,281 venue titles), the macro
           calendars MACROCAL V3 and V4 (through LAYERS' reader v3), the weekly rosters, TEST1's stored GDELT fixtures (1,259 rows of
           10 Oct 2025 in three files; 57 Binance titles); planted: the expiry rules over 16 months, 40 dated venue texts
  outputs  items.json (every adapter's items), history (class.csv + MANIFEST.json of every day with items), the live process (COLD,
           steps every 10 min, seals at midnight, a stop and a WARM restart), minute_values (live and research), budget and
           calendar_json at 8 instants, date_in_text, the catalog, read_class_csv, the gold draw, and the service loop
           (news_class_run_v1.main) on a planted clock against a planted feed that writes a segment every 10 minutes
No network. The clock is planted (time.time and time.sleep inside the service loop only).
USE: python3 -B equality_scenario_v1.py CODE OUT FEED_SEALED ROSTER_DIR FOR_ROOT A4_TSV FIXTURES"""
import csv
import datetime as dt
import json
import os
import shutil
import sys
import time

CODE, OUT, FEED_SEALED, ROSTER_DIR, FOR_ROOT, A4, FIX = sys.argv[1:8]
V12 = os.path.exists(os.path.join(CODE, 'nc_l0_base.py'))
READER = (os.path.join(os.path.dirname(CODE), 'tree', 'team', 'LAYERS', 'tools', 'news_reader_v3') if V12 else
          os.path.join(CODE, '..', '..', '..', 'LAYERS', 'tools', 'news_reader_v3'))
sys.path.insert(0, CODE)
sys.path.insert(0, READER)
import news_class as NC                    # noqa: E402
import adapters_v1 as AD                   # noqa: E402
import news_class_live as NL               # noqa: E402
import history_run_v1 as H                 # noqa: E402
import gold_draw_v1 as G                   # noqa: E402
import prod_reader_news_v3 as R            # noqa: E402

US = 1_000_000
os.makedirs(OUT)


def dump(name, obj):
    p = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(obj, f, sort_keys=True, separators=(',', ':'), default=str)
        f.write('\n')


def ts(s):
    return int(dt.datetime.strptime(s, '%Y-%m-%d %H:%M').replace(tzinfo=dt.timezone.utc).timestamp()) * US


S = NC.load_settings()
CLS = NC.class_name(S)
dump('settings.json', dict(rules_sha=S.rules_sha, coins_sha=S.coins_sha, class_name=CLS))

# ------------------------------------------------------------------ inputs through the adapters
feed_rows = []
for dname in sorted(os.listdir(FEED_SEALED)):
    with open(os.path.join(FEED_SEALED, dname, 'items.csv'), encoding='utf-8', newline='') as f:
        feed_rows += list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
feed = AD.feed_items(feed_rows)
binance = AD.binance_items(A4, S)


class FakeReader:
    """TEST1's reader v2 shape (kit_news_v1.FakeReaderV2): gdelt(D, stream) -> equal-length lists and meta"""

    def __init__(self, rows):
        self.rows = rows

    def gdelt(self, D, stream):
        pick = [r for r in self.rows if r[0] == stream and r[1][:8] == str(D)]
        srcs = sorted({r[2] for r in pick})
        return dict(t=[ts('%s-%s-%s %s:%s' % (r[1][:4], r[1][4:6], r[1][6:8], r[1][8:10], r[1][10:12])) for r in pick], id=[r[1] for r in pick],
                    url=[r[3] for r in pick], page_title=[r[4] if r[4] else 'NO_TITLE' for r in pick], src=[srcs.index(r[2]) for r in pick],
                    bad=[False] * len(pick), dup=[False] * len(pick), meta=dict(srcs=srcs, rows=len(pick), has=True))


def tsv(p):
    with open(p, encoding='utf-8') as f:
        lines = [ln for ln in f if not ln.startswith('#') and ln.strip()]
    return list(csv.DictReader(lines, delimiter='\t', quoting=csv.QUOTE_NONE))


tariff = tsv(os.path.join(FIX, 'GDELT_20251010_TARIFF_V1.tsv'))
gd = AD.gdelt_items(FakeReader([(r['stream'], r['gkgrecordid'], r['site'], r['url'], '' if r['title'] == 'NO_TITLE' else r['title'])
                                for r in tariff]), 20251010, S)
blist = tsv(os.path.join(FIX, 'GDELT_BINANCE_LISTINGS_V1.tsv'))
streams = ('crypto', 'macro', 'political')
gd_b = []
for D in sorted({r['gkgrecordid'][:8] for r in blist}):
    gd_b += AD.gdelt_items(FakeReader([(streams[i % 3], r['gkgrecordid'], r['site'], 'https://%s/%d' % (r['site'], i), r['title'])
                                       for i, r in enumerate(blist)]), D, S)
rd = R.NewsReader(for_root=FOR_ROOT, calendar='V4', packs=os.path.join(OUT, '_packs'))
cal_rows, cal_src = H.calendar_rows(rd)
macro = AD.macro_items(cal_rows, S)
rd3 = R.NewsReader(for_root=FOR_ROOT, calendar='V3', packs=os.path.join(OUT, '_packs3'))
macro3 = AD.macro_items(H.calendar_rows(rd3)[0], S)
expiry = NC.expiry_events(20250801, 20261231, S)
cal_items = macro + expiry
dump('items.json', dict(feed=feed, binance=binance, gdelt_tariff=gd, gdelt_binance=gd_b, macro_v4=macro, macro_v3=macro3, expiry=expiry,
                        calendar_sources=cal_src))
shutil.rmtree(os.path.join(OUT, '_packs'), ignore_errors=True); shutil.rmtree(os.path.join(OUT, '_packs3'), ignore_errors=True)

ros = H.rosters(ROSTER_DIR)
first_ro = min(ros)


def roster_for_day(D):
    k = [d for d in ros if d <= D]
    return ros[max(k)] if k else ros[first_ro]


everything = feed + binance + gd + gd_b + macro
by_day = {}
for it in everything:
    by_day.setdefault(NC.utc_day(int(it['known_at_us'])), []).append(it)

# ------------------------------------------------------------------ history: every day with items, and the day after
days = sorted(set(by_day) | {NC.utc_day(NC.day_start(D) + NC.DAY_US) for D in by_day})
hist = os.path.join(OUT, 'hist')
for D in days:
    NC.history_day(D, lambda d: list(by_day.get(d, [])), S, roster_for_day, hist)

# ------------------------------------------------------------------ the live process: COLD, steps, seals, stop, WARM
live_root = os.path.join(OUT, 'live')
T0, T1 = ts('2026-10-28 18:00'), ts('2026-10-31 00:30')
stream = sorted([x for x in feed + macro + expiry if int(x['known_at_us']) <= T1], key=lambda x: (int(x['known_at_us']), x['item_id']))
seen = [x for x in stream if int(x['known_at_us']) <= T0 and x['family'] == 'FEED']
lp = NL.LiveProcess(live_root, S, roster_for_day, mode='COLD', seen_items=seen)
lp.calendar_items = [x for x in macro + expiry if x.get('row_type', 'release') == 'release']
extra = dict(feed_health={'status': 'PLANTED'}, tool_sha='SCENARIO', roster_day=first_ro)
fed = {x['item_id'] for x in seen}
now, day, n_steps, restarted = T0, NC.utc_day(T0), 0, False
while now < T1:
    now += 600 * US; n_steps += 1
    new = [x for x in stream if x['item_id'] not in fed and int(x['known_at_us']) <= now]
    fed.update(x['item_id'] for x in new)
    lp.step(new, now, extra=extra)
    if NC.utc_day(now) != day:
        lp.seal(day); lp.prune(now - 48 * 3600 * US); day = NC.utc_day(now)
    if not restarted and now >= ts('2026-10-30 06:00'):
        lp.stop()
        lp = NL.LiveProcess(live_root, S, roster_for_day, mode='WARM')
        lp.calendar_items = [x for x in macro + expiry if x.get('row_type', 'release') == 'release']
        restarted = True
lp.stop()
dump('live_summary.json', dict(steps=n_steps, rows=len(lp.rows), items=len(lp.items), memory=lp.mem.size()))

# ------------------------------------------------------------------ values, budget, calendar, dates, catalog, read back
coins = ['MARKET', 'BTC', 'ETH', 'SOL', 'XRP']
for D in (20261028, 20261029, 20261030):
    p = os.path.join(hist, 'sealed', 'day=%d' % D, CLS, 'class.csv')
    rows = NC.read_class_csv(p)
    prev = os.path.join(hist, 'sealed', 'day=%d' % NC.utc_day(NC.day_start(D) - NC.DAY_US), CLS, 'class.csv')
    rows = (NC.read_class_csv(prev) if os.path.exists(prev) else []) + rows
    for live in (False, True):
        dump('values/day=%d_live=%s.json' % (D, live), NC.minute_values(rows, D, coins, S, calendar_items=macro3 + expiry, live=live))
    dump('readback/day=%d.json' % D, rows)
try:                                       # V1.1 defect kept (ARCHITECTURE.md section 19): two releases at one time (V4: GDP and PCE)
    NC.minute_values([], 20261125, coins, S, calendar_items=cal_items, live=True); err = 'no error'
except TypeError as e:
    err = 'TypeError: %s' % e
dump('values/v4_tie.json', dict(minute_values_with_macrocal_v4=err))
all_rows = []
for D in (20261029, 20261030):
    all_rows += NC.read_class_csv(os.path.join(hist, 'sealed', 'day=%d' % D, CLS, 'class.csv'))
for t in ('2026-10-29 06:00', '2026-10-29 13:30', '2026-10-29 23:59', '2026-10-30 08:00', '2026-10-30 14:30', '2026-10-30 20:00',
          '2026-10-31 00:00', '2025-10-10 22:00'):
    dump('budget/%s.json' % t.replace(' ', 'T').replace(':', ''), NC.budget(all_rows, ts(t), S))
    dump('calendar/%s.json' % t.replace(' ', 'T').replace(':', ''), NC.calendar_json(all_rows, cal_items, ts(t)))
texts = sorted({x.get('title') or '' for x in everything} | {x.get('body_hint') or '' for x in everything})
texts += ['Binance will delist FOO on 2026-10-30 at 08:00 (UTC)', 'on Oct 30, 2026, 8:00AM UTC', 'at 8:00 am UTC on October 30, 2026',
          'at 12:00 pm UTC on Sept 1, 2026', 'on 2026-01-05 12:30 PM (UTC)', 'at 12:15 am (UTC) on Jan. 3, 2027', 'on Feb 30, 2026, 9:00 UTC']
with open(os.path.join(OUT, 'date_in_text.tsv'), 'w', encoding='utf-8') as f:
    for x in texts:
        try:
            v = NC.date_in_text(x)
        except ValueError as e:
            v = 'ValueError %s' % e
        f.write('%s\t%s\n' % (v, x.replace('\t', ' ').replace('\n', ' ')))
dump('catalog.json', NC.catalog_codes())
dump('kinds.json', dict(kinds=NC.KINDS, columns=NC.CLASS_COLUMNS))

# ------------------------------------------------------------------ the gold draw over the history
here = os.getcwd(); os.chdir(OUT)            # relative paths: the receipt hashes the input paths, the same in both runs
G.draw('hist', CLS, ROSTER_DIR, 'gold', seed=7, first=20250901, last=20261031, dev_last=20251231)
os.chdir(here)

# ------------------------------------------------------------------ the service loop on a planted clock and a planted feed
feed_root = os.path.join(OUT, 'feed_root')
os.makedirs(os.path.join(feed_root, 'health'))
with open(os.path.join(feed_root, 'health', 'now.json'), 'w') as f:
    json.dump(dict(status='PLANTED', sources=48), f, sort_keys=True)
cols = ['item_id', 'source', 'source_kind', 'trust', 'published_utc', 'published_conf', 'known_at_utc', 'first_poll_after_start', 'title',
        'url', 'symbols', 'body_hint']
rows_by_k = sorted(feed_rows, key=lambda r: (int(r['known_at_utc']), r['item_id']))
clock = {'t': ts('2026-10-29 18:00') / US, 'written': ts('2026-10-27 00:00')}


def publish(upto_us):
    """the planted feed writes one segment with the rows known in (written, upto]"""
    new = [r for r in rows_by_k if clock['written'] < int(r['known_at_utc']) <= upto_us]
    if new:
        D = NC.utc_day(upto_us); hms = dt.datetime.fromtimestamp(upto_us // US, dt.timezone.utc).strftime('%H%M%S')
        d = os.path.join(feed_root, 'live', 'day=%d' % D); os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'seg_%s.jsonl' % hms), 'w', encoding='utf-8') as f:
            f.write(''.join(json.dumps({c: r[c] for c in cols}, sort_keys=True) + '\n' for r in new))
    clock['written'] = upto_us


def planted_time():
    return clock['t']


def planted_sleep(s):
    clock['t'] += s
    publish(int(clock['t'] * US))


publish(int(clock['t'] * US))
import news_class_run_v1 as RUN            # noqa: E402
real_time, real_sleep = time.time, time.sleep
time.time, time.sleep = planted_time, planted_sleep
sys.argv = ['news_class_run_v1.py', '--feed-root', feed_root, '--root', os.path.join(OUT, 'run'), '--rosters', ROSTER_DIR, '--for-root',
            FOR_ROOT, '--calendar', 'V4', '--interval', '600', '--minutes', '1800', '--mode', 'COLD']
try:
    RUN.main()
finally:
    time.time, time.sleep = real_time, real_sleep
shutil.rmtree(os.path.join(OUT, 'run', 'packs'), ignore_errors=True)
print('SCENARIO %s days %d steps %d rows %d items %d' % (CODE, len(days), n_steps, len(lp.rows), len(lp.items)))
