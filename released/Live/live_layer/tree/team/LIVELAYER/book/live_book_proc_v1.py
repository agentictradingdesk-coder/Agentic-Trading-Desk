"""live_book_proc_v1.py (BUILD1 for LIVE4, the owner; 23 Oct 2026; LIVE4 16:16:55Z: OWN PROCESS com.volat.live_book, own lock, health and
marks, depth + depthSnapshot only through feed_v2_read.follow_declared, the book rule = feed_v2_book.Book imported, nice 5). PAPER.
THE LIVE BOOK PROCESS: follows the recorder's live depth and depthSnapshot segments, feeds live_book_v1.LiveBooks in RECEIVE order, and
writes the book view (each coin's top 25) as one JSON file, whole, once a second.
  ORDER: a row is fed only when BOTH streams' watermarks (feed_v2_read's wm: every row received before it is on disk) are past its
    recv_wall_ns; rows are fed sorted by (recv_wall_ns, snapshot first), the order of test_live_book_v1 P1 (live = sealed reader there).
  START: the recorder's scheduled snapshots (src rest_snapshot_sched) come once an hour per coin at minutes 25:57 to 30:54 (23 Oct
    15Z, 16Z, 17Z: 84 of 84 each), so a book can only start from them. Started in the first max_catchup_min (40) minutes of an hour,
    the process reads that hour from its first part (catch-up streamed batch by batch, up to about 2 M rows of CPU, bounded memory);
    started later, it follows from the NEXT hour (no book until its snapshots, named in the view): never a whole hour at once.
  BUFFER: a coin with no book keeps only its last buffer_max (300) depth rows (30 s at the busiest coin's 10 a second): a REST
    snapshot's lastUpdateId is taken a fraction of a second before it is received, so the rows it needs are the last few; older ones are
    dropped and counted (buffer_dropped). The smoke at 18Z with 4000 held 230 k rows, 945 MB (BUILD1 18:07Z): 300 bounds it. The depthSnapshot rows are read FIRST at every poll (small): a coin
    with no book drops its depth rows with u below the newest snapshot's lastUpdateId before they are buffered ('pre_snapshot_skipped').
  MEMORY: a poll holds Arrow batches, never all its rows as Python rows: each batch is turned into rows only as it is fed.
  NO BOOK (start, broken chain): rows wait in LiveBooks' bounded buffer until the next snapshot (counted, never guessed). Binance's
    scheduled snapshot comes once an hour per coin (23 Oct: 84 of 84 in the first 5 min of the hour), so a broken chain can cost a coin
    up to an hour: named in the view per coin ('book': null, 'why').
  OUT (out_dir): book_view.json (each second; written whole: tmp, fsync, replace), health.json (every 10 s), marks.tsv (one line per chain
    break and per snapshot used), live_book.lock (fcntl; a second process refuses).
  NOT IN IT: no trade, no alarm, no order; D3 / D4 come next from their producers.
USE: python3 -B live_book_proc_v1.py --settings SETTINGS.json [--run_s N]"""
import calendar, fcntl, json, os, resource, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import live_book_v1 as LB                                                       # noqa: E402
RD = LB.FB.RD                                                                  # feed_v2_read, the one reader (as imported by feed_v2_book)
LV = [s + f for s in ('b_', 'a_') for f in ('px_m', 'px_e', 'q_m', 'q_e')]
COLS = {'depth': ['symbol', 'U', 'u', 'pu', 'T', 'E', 'recv_wall_ns'] + LV,
        'depthSnapshot': ['symbol', 'lastUpdateId', 'E', 'T', 'recv_wall_ns'] + LV}
DEFAULTS = dict(root=os.environ.get('LIVELAYER_FEED_ROOT'), out_dir=None, levels=25, buffer_max=300,
                poll_s=0.25, view_s=1.0, health_s=10.0, max_catchup_min=40, batch_s=0.1)


def hour_of_ns(ns):
    return time.strftime('%Y%m%d%H', time.gmtime(ns / 1e9))


def next_hour(h):
    t = calendar.timegm(time.strptime(h, '%Y%m%d%H')) + 3600                  # UTC (mktime - timezone was wrong under summer time)
    return time.strftime('%Y%m%d%H', time.gmtime(t))


class Tail(object):
    """one stream's live parts, hour by hour, read only through feed_v2_read.follow_declared (declared batches only)"""

    def __init__(self, root, stream, hour, batch_s):
        self.root, self.stream, self.hour, self.batch_s = root, stream, hour, batch_s
        self.parts = []; self.states = {}; self.wm = None; self.rows = 0; self.tail_bytes = 0; self.mismatch = 0

    def poll(self, now_ns):
        h = self.hour; last = hour_of_ns(now_ns)
        while True:
            for p in RD.live_parts(self.root, h, self.stream):
                if p not in self.states:
                    self.parts.append(p); self.states[p] = RD.new_state()
            if h >= last:
                break
            h = next_hour(h)
        out = []
        for i, p in enumerate(self.parts):
            st = self.states[p]
            if st['done']:
                continue
            finished = i < len(self.parts) - 1
            tb, mm = st['tail_bytes'], st['mismatch']
            for _, b in RD.follow_declared(p, st, finished=finished, batch_s=self.batch_s):
                out.append(b.select(COLS[self.stream])); self.rows += b.num_rows
            self.tail_bytes += st['tail_bytes'] - tb; self.mismatch += st['mismatch'] - mm
            if st['wm'] is not None and (self.wm is None or st['wm'] > self.wm):
                self.wm = st['wm']
            if finished and st['done']:
                self.hour = max(self.hour, os.path.basename(os.path.dirname(p))[5:])
        for p in [p for p in self.parts if self.states[p]['done']]:     # finished parts keep nothing
            self.parts.remove(p); self.states[p] = {'done': True}
        return out


def rows_of(b):
    d = b.to_pydict(); ks = list(d)
    return [dict(zip(ks, v)) for v in zip(*(d[k] for k in ks))]


def write_whole(path, obj):
    with open(path + '.tmp', 'w') as f:
        json.dump(obj, f, separators=(',', ':')); f.flush(); os.fsync(f.fileno())
    os.replace(path + '.tmp', path)


class Proc(object):
    def __init__(self, cfg, now_ns=None):
        self.cfg = dict(DEFAULTS, **cfg); c = self.cfg
        now_ns = now_ns or time.time_ns()
        h = hour_of_ns(now_ns)
        if (now_ns // 10 ** 9) % 3600 >= 60 * c['max_catchup_min']:
            h = next_hour(h)
        self.start_hour = h
        self.tails = {s: Tail(c['root'], s, h, c['batch_s']) for s in ('depthSnapshot', 'depth')}
        self.books = LB.LiveBooks(c['levels'], c['buffer_max'])
        self.pend = {'depthSnapshot': [], 'depth': []}
        self.snap_u = {}                                                       # symbol -> lastUpdateId of its newest snapshot read (not yet fed)
        self.last = {}                                                         # symbol -> its newest book row
        self.counts = dict(pre_snapshot_skipped=0, fed=0); self.marks = []
        self.fed_to_ns = None; self.t0 = time.time()

    def step(self, now_ns):
        for b in self.tails['depthSnapshot'].poll(now_ns):                    # snapshots first: their lastUpdateId trims the depth rows
            for r in rows_of(b):
                self.snap_u[r['symbol']] = max(self.snap_u.get(r['symbol'], -1), r['lastUpdateId']); self.pend['depthSnapshot'].append(r)
        n = 0
        for b in self.tails['depth'].poll(now_ns):
            for r in rows_of(b):
                if self.books.top(r['symbol']) is None and r['u'] < self.snap_u.get(r['symbol'], -1):
                    self.counts['pre_snapshot_skipped'] += 1; continue
                self.pend['depth'].append(r)
            if len(self.pend['depth']) > 20000 and self.tails['depthSnapshot'].wm is not None:   # catch-up: feed as it goes
                n += self._feed(min(self.tails['depthSnapshot'].wm, self.pend['depth'][-1]['recv_wall_ns'] - 10 ** 9))
        wms = [self.tails[s].wm for s in self.tails]
        if None in wms:
            return n
        return n + self._feed(min(wms))

    def _feed(self, cut):
        """feed every pending row received at or before cut, in (recv_wall_ns, snapshot first) order"""
        if self.fed_to_ns is not None and cut <= self.fed_to_ns:
            return 0
        ev = []
        for k, s in enumerate(('depthSnapshot', 'depth')):
            p = self.pend[s]; take = [r for r in p if r['recv_wall_ns'] <= cut]
            self.pend[s] = [r for r in p if r['recv_wall_ns'] > cut]
            ev.extend((r['recv_wall_ns'], k, r) for r in take)
        ev.sort(key=lambda x: (x[0], x[1]))
        for _, k, r in ev:
            sym = r['symbol']
            if k == 0:
                b0 = self.books.counts['snapshots_used']; outs = self.books.on_snapshot(sym, r)
                if self.books.counts['snapshots_used'] > b0:
                    self.marks.append((r['recv_wall_ns'], 'SNAPSHOT_USED', sym, r['lastUpdateId']))
            else:
                cb = self.books.counts['chain_breaks']; outs = [self.books.on_depth(sym, r)]
                if self.books.counts['chain_breaks'] > cb:
                    self.marks.append((r['recv_wall_ns'], 'CHAIN_BREAK', sym, r['u']))
            for o in outs:
                if o is not None:
                    self.last[sym] = o
        self.counts['fed'] += len(ev); self.fed_to_ns = cut
        return len(ev)

    def view(self, now_ns):
        coins = {}
        for sym in sorted(set(self.last) | set(self.books.c) | set(self.snap_u)):
            o = self.last.get(sym); ok = self.books.top(sym) is not None
            coins[sym] = (dict(u=o['u'], E=o['E'], known_ns=o['known_ns'], bids=o['bids'], asks=o['asks']) if ok and o else
                          dict(book=None, why='no book yet (waits for a snapshot)' if o is None else 'chain broken (waits for the next snapshot)'))
        return dict(written_ns=now_ns, fed_to_ns=self.fed_to_ns, levels=self.cfg['levels'], book_sha16=LB.BOOK_SHA16, coins=coins)

    def health(self, now_ns):
        ru = resource.getrusage(resource.RUSAGE_SELF)
        return dict(written_ns=now_ns, lag_s=None if self.fed_to_ns is None else (now_ns - self.fed_to_ns) / 1e9,
                    rss_mb=ru.ru_maxrss / 1e6 if sys.platform == 'darwin' else ru.ru_maxrss / 1e3,
                    cpu_s=ru.ru_utime + ru.ru_stime, up_s=time.time() - self.t0, counts=dict(self.counts), books=dict(self.books.counts),
                    pending={s: len(v) for s, v in self.pend.items()},
                    streams={s: dict(rows=t.rows, wm=t.wm, tail_bytes=t.tail_bytes, mismatch=t.mismatch, hour=t.hour) for s, t in self.tails.items()})


def main(argv):
    cfg = json.load(open(argv[argv.index('--settings') + 1]))
    run_s = float(argv[argv.index('--run_s') + 1]) if '--run_s' in argv else None
    out = cfg['out_dir']; os.makedirs(out, exist_ok=True)
    lk = open(os.path.join(out, 'live_book.lock'), 'a')
    try:
        fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sys.exit('REFUSED: another live_book process holds %s' % os.path.join(out, 'live_book.lock'))
    P = Proc(cfg); c = P.cfg; t_view = t_health = 0.0; t_end = None if run_s is None else time.time() + run_s
    marks_path = os.path.join(out, 'marks.tsv')
    while t_end is None or time.time() < t_end:
        a = time.time(); now = time.time_ns()
        P.step(now)
        if P.marks:
            with open(marks_path, 'a') as f:
                f.write(''.join('%d\t%s\t%s\t%d\n' % m for m in P.marks))
            P.marks = []
        if a - t_view >= c['view_s']:
            write_whole(os.path.join(out, 'book_view.json'), P.view(now)); t_view = a
        if a - t_health >= c['health_s']:
            h = P.health(now); h['step_s'] = time.time() - a
            write_whole(os.path.join(out, 'health.json'), h); t_health = a
        time.sleep(max(0.0, c['poll_s'] - (time.time() - a)))
    write_whole(os.path.join(out, 'health.json'), P.health(time.time_ns()))


if __name__ == '__main__':
    main(sys.argv[1:])
