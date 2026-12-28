#!/usr/bin/env python3
"""news_class_run_v1.py (LIVE5, 23 Oct 2026, PAPER; ARCH_NEWS_CLASS_V2 section 5 LIVE): the loop around news_class_live.LiveProcess.
No rule code: it follows tool 1 through its one reader (news_feed_read.follow), turns rows into items (adapters_v1.feed_items), and
calls LiveProcess.step every --interval seconds. Calendar items (MACROCAL through LAYERS' reader, the fixed expiry rules) enter the
classifier only when their known_at has passed, exactly as in history. now.json also carries the feed's health (tool 1 health/now.json),
the tool sha16 and the roster. At each UTC day change the previous day is sealed and memory older than 48 h is pruned. Stops on
--stop-file or after --minutes, saving live_state.json (WARM restart).
usage: news_class_run_v1.py --feed-root DIR --root DIR --rosters DIR --for-root DIR [--calendar V3] [--interval 2] [--minutes N]
       [--stop-file F] [--mode COLD|WARM]
V1.2 (LIVE4 31 Oct 2026; layer L5): main is V1.1's text; its names come from the layer modules (V1.1: news_class.*, history_run_v1.*);
tool_sha is nc_l0_base.code_sha16 (D2); the two readers are copies in this home's tree/ (nc_l0_base.FEED_READER_HOME, READER_HOME).
V1.4 (LIVE4_FEEDNEWS 6 Nov 2026): the roster in force on a day and now.json's roster_day are nc_l2_inputs.roster_in_force (one definition;
the same answers: the newest roster dated on or before the day, else the first).
V1.5 (Scribe, live owner, 8 Dec 2026): the calendar items (the macro calendar
and the fixed expiry rules) were built once at the start, for the start's -7 to +31 days; a process up 15 days had no expiry left inside the
calendar's -7 to +30 days of now. calendar_items(now) builds them again at each UTC day change; an event already past at a rebuild is
marked fed (never alerted late), as at the start."""
import argparse, json, os, sys, time

from nc_l0_base import DAY_US, FEED_READER_HOME, READER_HOME, US, code_sha16, utc_day
sys.path.insert(0, FEED_READER_HOME); sys.path.insert(0, READER_HOME)                     # other tools' readers: copies in tree/
import adapters_v1 as AD, news_class_live as NL                                           # noqa: E402
import news_feed_read as FR                                                                # noqa: E402
from nc_l1_settings import load_settings                                                   # noqa: E402
from nc_l2_inputs import calendar_rows, roster_in_force, rosters                           # noqa: E402
from nc_l3_calendar import coin_events, expiry_events
import nc_l3_venues as VE                                                                  # noqa: E402                                                   # noqa: E402


def _our_coins():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, 'COINS_NEWS_V1.tsv'), encoding='utf-8') as f:
        return {l.split('\t')[0] for l in f if l.strip() and not l.startswith('#') and not l.startswith('coin\t')}


def calendar_items(reader, now, S, feed_root=None):
    """the calendar items of now's -7 to +31 days: the macro calendar through the reader, and the fixed crypto expiry rules (V1.5: also at each day change);
    V1.6: the coin events dated by the exchange, from the feed rows of the last 30 days (coin_events); a failure there leaves them out and says so"""
    cal_rows, _ = calendar_rows(reader)
    out = AD.macro_items(cal_rows, S) + expiry_events(utc_day(now - 7 * DAY_US), utc_day(now + 31 * DAY_US), S)
    if feed_root:
        try:
            out += coin_events(FR.follow(feed_root, now - 30 * DAY_US), _our_coins(), now, S.kv['futures_cms'], S.kv['futures_sources'].split('|')[0])
        except Exception as e:                                                           # noqa: BLE001  (the rest of the calendar stays; said)
            print('COIN EVENTS NOT READ: %s' % e, flush=True)
    if feed_root:                                                                        # V1.6: the venues' own public lists, in the live service only
        try:
            ev, bad = VE.venue_events(_our_coins()); out += ev
            for x in bad:
                print('VENUE LIST NOT READ: %s' % x, flush=True)
        except Exception as e:                                                           # noqa: BLE001
            print('VENUE EVENTS NOT READ: %s' % e, flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    for k in ('--feed-root', '--root', '--rosters', '--for-root'):
        ap.add_argument(k, required=True)
    ap.add_argument('--calendar', default='V3'); ap.add_argument('--interval', type=float, default=2.0)
    ap.add_argument('--minutes', type=float, default=0); ap.add_argument('--stop-file', default='')
    ap.add_argument('--mode', default='COLD', choices=('COLD', 'WARM'))
    o = ap.parse_args()
    S = load_settings(); ros = rosters(o.rosters)
    tool_sha = code_sha16()

    def roster_for_day(D):
        return ros[roster_in_force(ros, D)]                                              # V1.4: one definition (nc_l2_inputs)

    import prod_reader_news_v3 as R
    def reader():
        return R.NewsReader(for_root=o.for_root, calendar=o.calendar, packs=os.path.join(o.root, 'packs'))
    now = int(time.time() * US); today = utc_day(now)
    cal = calendar_items(reader(), now, S, o.feed_root)
    # start: COLD = the feed rows of the last 48 h are the items already seen (classified once, never written twice)
    since = now - 48 * 3600 * US
    seen = AD.feed_items(FR.follow(o.feed_root, since)) if o.mode == 'COLD' else ()
    lp = NL.LiveProcess(o.root, S, roster_for_day, mode=o.mode, seen_items=seen)
    lp.calendar_items = cal
    if seen:
        since = max(int(x['known_at_us']) for x in seen)
    fed_cal = {x['item_id'] for x in cal if int(x['known_at_us']) <= since}   # already past at the start: not alerted again
    t_end = time.time() + o.minutes * 60 if o.minutes else None
    day = today
    while True:
        now = int(time.time() * US)
        rows = FR.follow(o.feed_root, since)
        items = AD.feed_items(rows)
        if items:
            since = max(since, max(int(x['known_at_us']) for x in items))
        due = [x for x in cal if x['item_id'] not in fed_cal and int(x['known_at_us']) <= now]
        fed_cal.update(x['item_id'] for x in due)
        try:
            health = json.load(open(os.path.join(o.feed_root, 'health', 'now.json'), encoding='utf-8'))
        except (OSError, ValueError):
            health = {'status': 'MISSING'}
        lp.step(items + due, now, extra=dict(feed_health=health, tool_sha=tool_sha, roster_day=roster_in_force(ros, utc_day(now))))
        if utc_day(now) != day:
            lp.seal(day); lp.prune(now - 48 * 3600 * US); day = utc_day(now)
            try:                                                                         # V1.5: the calendar of the new day's -7 to +31 days
                cal = calendar_items(reader(), now, S, o.feed_root); lp.calendar_items = cal
                fed_cal.update(x['item_id'] for x in cal if int(x['known_at_us']) <= now)
                print('CALENDAR %s: %d items' % (day, len(cal)), flush=True)
            except Exception as e:                                                       # noqa: BLE001  (the old calendar stays; said)
                print('CALENDAR %s NOT REBUILT: %s' % (day, e), flush=True)
        if (o.stop_file and os.path.exists(o.stop_file)) or (t_end and time.time() >= t_end):
            lp.stop(); print('STOP rows %d items %d' % (len(lp.rows), len(lp.items)), flush=True); return
        time.sleep(o.interval)


if __name__ == '__main__':
    main()
