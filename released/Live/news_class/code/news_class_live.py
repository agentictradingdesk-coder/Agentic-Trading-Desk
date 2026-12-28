"""news_class_live.py (BUILD1, 23 Oct 2026; ARCH_NEWS_CLASS_V2 sections 5 and 6): the LIVE process of the news classifier. It has NO rule
code of its own: it imports classify() and the driver from news_class (one code path, live = history) and only keeps the items it has
seen, writes them out and saves its state.
  LiveProcess(root, settings, roster_for_day, mode='COLD'|'WARM', seen_items=())
    .step(new_items, now_us)  classifies the new items in (known_at, item_id) order with the same memory the history job builds, writes
                              root/live/day=<D>/seg_<HHMMSS>[_n].jsonl (the new rows, whole), root/state/now.json (the live tab: the
                              budget of section 4c) and root/state/calendar.json (whole: tmp, fsync, os.replace)
    .stop()                   saves root/state/live_state.json (the items seen, whole) for a WARM start
    .seal(D)                  root/sealed/day=D/<class name>/class.csv + MANIFEST.json: the rows known in day D (= the history job's)
A WARM start reads live_state.json; a COLD start is handed the feed items already seen (seen_items); either way the rows are rebuilt by
the driver from the items, so no row is written twice and the rows equal an unbroken run. Research labels are never written here.
V1.2 (LIVE4 31 Oct 2026; layer L5): LiveProcess is V1.1's text; its names come from the layer modules (V1.1: news_class.*), its
files are written by nc_l0_base.write_whole (V1.1 _whole, the same body)."""
import datetime as dt
import json
import os

from news_class import classify, Memory          # the one classify and memory of history and live (T39)
from nc_l0_base import CLASS_COLUMNS, DAY_US, US, day_start, utc_day, write_whole
from nc_l1_settings import class_name
from nc_l3_budget import budget
from nc_l3_calendar import calendar_json
from nc_l3_classify import sort_rows
from nc_l4_store import write_class_csv, write_manifest


class LiveProcess:
    def __init__(self, root, settings, roster_for_day, mode='COLD', seen_items=()):
        self.root, self.S, self.rf, self.mode = root, settings, roster_for_day, mode
        self.items = []; self.rows = []; self.mem = Memory(settings); self.calendar_items = []
        st = os.path.join(root, 'state', 'live_state.json')
        if mode == 'WARM' and os.path.exists(st):
            seen = json.load(open(st, encoding='utf-8'))['items']
        else:
            seen = list(seen_items)
        self._absorb(seen, write=False)

    def _absorb(self, new, write, now_us=None):
        key = lambda x: (int(x['known_at_us']), x['item_id'])
        have = {x['item_id'] for x in self.items}
        new = sorted([x for x in new if x['item_id'] not in have], key=key)
        out = []
        for it in new:
            ro, rs = self.rf(utc_day(int(it['known_at_us'])))
            r = classify(it, self.mem, ro, rs)
            out.extend(r); self.items.append(it)
        self.rows.extend(out)
        return out

    def step(self, new_items, now_us, extra=None):
        """extra (LIVE5): fields added to now.json (feed_health, tool_sha, roster); a segment is written only when there are new rows"""
        rows = self._absorb(new_items, write=True, now_us=now_us)
        D = utc_day(now_us)
        hms = dt.datetime.fromtimestamp(now_us // US, dt.timezone.utc).strftime('%H%M%S')
        d = os.path.join(self.root, 'live', 'day=%d' % D)
        p = os.path.join(d, 'seg_%s.jsonl' % hms); n = 1
        while os.path.exists(p):
            p = os.path.join(d, 'seg_%s_%d.jsonl' % (hms, n)); n += 1
        if rows:
            write_whole(p, ''.join(json.dumps({c: r[c] for c in CLASS_COLUMNS}, sort_keys=True) + '\n' for r in rows))
        b = budget(self.rows, now_us, self.S)
        write_whole(os.path.join(self.root, 'state', 'now.json'),
               dict(written_utc=now_us, rules_sha=self.S.rules_sha, shadow=True, live=b['live'], more=b['more'], **(extra or {})))
        write_whole(os.path.join(self.root, 'state', 'calendar.json'), calendar_json(self.rows, self.calendar_items, now_us))
        return rows

    def prune(self, keep_from_us):
        """LIVE5: bound memory in a long run: drop items and rows known before keep_from_us (the caller keeps at least
        max(memory_s, more_hours) back, so no row the budget or the memory can still use is dropped)"""
        self.items = [x for x in self.items if int(x['known_at_us']) >= keep_from_us]
        self.rows = [r for r in self.rows if int(r['known_at_utc']) >= keep_from_us]

    def stop(self):
        write_whole(os.path.join(self.root, 'state', 'live_state.json'), dict(items=self.items))

    def seal(self, D):
        d0 = day_start(D)
        rows = sort_rows([r for r in self.rows if d0 <= r['known_at_utc'] < d0 + DAY_US])
        d = os.path.join(self.root, 'sealed', 'day=%d' % D, class_name(self.S))
        p = write_class_csv(rows, os.path.join(d, 'class.csv'))
        write_manifest(d, D, self.S, rows)
        return p
