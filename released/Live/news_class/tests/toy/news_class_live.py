"""TOY live process (TEST1): only to prove the tests. It imports the one classify() and driver pieces from news_class."""
import glob, json, os
import news_class as NC

M = os.environ.get('NEWS_MUTANT', '')
US = NC.US


def _hms(us):
    import datetime as dt
    return dt.datetime.fromtimestamp(us // US, dt.timezone.utc).strftime('%H%M%S')


def _write_whole(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


class LiveProcess:
    def __init__(self, root, settings, roster_for_day, mode='COLD', seen_items=()):
        self.root, self.s, self.roster_for_day = root, settings, roster_for_day
        self.mem = NC.Memory(settings)
        self.rows = []
        self.done = set()
        self.calendar_items = []
        st = os.path.join(root, 'state', 'memory.json')
        for p in sorted(glob.glob(os.path.join(root, 'live', 'day=*', 'seg_*.jsonl'))):
            for ln in open(p, encoding='utf-8'):
                r = json.loads(ln)
                self.rows.append(r)
                if M != 'warm_dup':
                    self.done.add(r['item_id'])
        if mode == 'WARM' and os.path.exists(st):
            for it in json.load(open(st)):
                self._remember(it)
        elif M != 'cold_forget':
            for it in sorted(seen_items, key=lambda x: (x['known_at_us'], x['item_id'])):
                if it['item_id'] in self.done:
                    self._remember(it)

    def _remember(self, it):
        coins, rsha = self.roster_for_day(NC.day_of(it['known_at_us']))
        NC.classify(it, self.mem, coins, rsha)       # the same code path; rows dropped, memory warmed

    def step(self, new_items, now_us):
        new = []
        for it in sorted(new_items, key=lambda x: (x['known_at_us'], x['item_id'])):
            if it['item_id'] in self.done:
                continue
            coins, rsha = self.roster_for_day(NC.day_of(it['known_at_us']))
            new.extend(NC.classify(it, self.mem, coins, rsha))
            self.done.add(it['item_id'])
        if new:
            by = {}
            for r in new:
                by.setdefault(NC.day_of(r['known_at_utc']), []).append(r)
            for D, rs in sorted(by.items()):
                p = os.path.join(self.root, 'live', 'day=%d' % D, 'seg_%s.jsonl' % _hms(now_us))
                k = 0
                while os.path.exists(p):
                    k += 1
                    p = os.path.join(self.root, 'live', 'day=%d' % D, 'seg_%s_%d.jsonl' % (_hms(now_us), k))
                _write_whole(p, ''.join(json.dumps(r, sort_keys=True) + '\n' for r in rs))
            self.rows.extend(new)
        b = NC.budget(self.rows, now_us, self.s)
        now = dict(written_utc=now_us, rules_sha=self.s.rules_sha, shadow=True, live=b['live'], more=b['more'])
        _write_whole(os.path.join(self.root, 'state', 'now.json'), json.dumps(now, sort_keys=True))
        _write_whole(os.path.join(self.root, 'state', 'calendar.json'), json.dumps(NC.calendar_json(self.rows, self.calendar_items, now_us), sort_keys=True))
        return new

    def stop(self):
        items = [x[2] for x in self.mem.items]
        _write_whole(os.path.join(self.root, 'state', 'memory.json'), json.dumps(items, sort_keys=True))

    def seal(self, D):
        rows = []
        for p in sorted(glob.glob(os.path.join(self.root, 'live', 'day=%d' % D, 'seg_*.jsonl'))):
            rows.extend(json.loads(ln) for ln in open(p, encoding='utf-8'))
        rows.sort(key=NC._row_key)
        d = os.path.join(self.root, 'sealed', 'day=%d' % D, NC.class_name(self.s))
        p = os.path.join(d, 'class.csv')
        NC.write_class_csv(rows, p)
        _write_whole(os.path.join(d, 'MANIFEST.json'), json.dumps(dict(day=D, rows=len(rows), class_csv=NC.sha16_file(p)), sort_keys=True))
        return p
