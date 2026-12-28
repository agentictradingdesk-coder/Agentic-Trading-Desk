"""feed_v16_recvhook (team/FEED, TEST build of FEED_SCOPE_ARCH_V1_7 s5.4 RECV_P99, B04, B07; 26 Oct 2026).

The recorder side of RECV_P99: one exact 1 ms histogram (feed_v16_recvp99.RecvHist) per stream per RECEIPT hour of
recv_delay_wall = recv_wall_ns - EVENT time, counted on EVERY live websocket copy before the A/B merge and the overlap dedupe (A and B
both count). Event time is E on Binance (never T, never the kline bar open), timestamp on DVOL, T on HL trades and book; hl_ctx has none
and is not counted. REST, .refill and node rows never reach the hook.
EPOCHS [V1.7 B07]: one hook = one recorder run (epoch id = its start time ns). tick(now) (every few seconds, from the pulse loop) writes
RECV_EPOCH_<H>.<process>.<epoch>.start for the current hour and every hour seen, and the part RECV_HIST_<H>.<process>.<epoch>.bin of
every hour over for GRACE_S, zero rows included. close(now) on a clean stop writes the current hour's part. A crash leaves a start
without a part, so HEALTH publishes that hour incomplete (w_cap), never as if the epoch had seen nothing. A row whose receipt hour was
already written is counted in late_rows, never written (a part is fixed once written).
RouterV16 is a twin of the signed feed_v2_recv.Router: _route is the signed method copied unchanged plus ONE line (the hook) before the
merge. The signed file is not edited; the class is built from the signed module passed in (it imports pyarrow)."""
import threading, time
import feed_v16_recvp99 as RP

GRACE_S = 2
EVENT_COL = {'aggTrade': 'E', 'trade': 'E', 'forceOrder': 'E', 'bookTicker': 'E', 'depth': 'E', 'markPrice': 'E', 'ticker': 'E',
             'kline1m': 'E', 'dvol': 'timestamp', 'hl_trade': 'T', 'hl_book': 'T'}
HOUR_NS = 3600 * 10**9


def hour_label(t_ns):
    return time.strftime('%Y%m%d%H', time.gmtime(t_ns // 10**9))


class RecvHook(object):
    def __init__(self, out_dir, process, epoch=None, clock_ns=time.time_ns):
        self.out = out_dir; self.process = process; self.lock = threading.Lock()
        self.epoch = str(epoch if epoch is not None else clock_ns())
        self.hours = {}                 # hour start ns -> {stream: RecvHist}
        self.started = set()            # hours whose start file this epoch wrote
        self.flushed_upto = None        # every hour starting before this has been written
        self.late_rows = 0; self.no_event = 0
        self.tick(clock_ns(), flush=False)

    def observe(self, stream, recv_wall_ns, event_ms):
        if stream not in EVENT_COL: return
        if event_ms is None: self.no_event += 1; return
        h0 = recv_wall_ns - recv_wall_ns % HOUR_NS
        with self.lock:
            if self.flushed_upto is not None and h0 < self.flushed_upto: self.late_rows += 1; return
            hs = self.hours.get(h0)
            if hs is None: hs = self.hours[h0] = {}
            h = hs.get(stream)
            if h is None: h = hs[stream] = RP.RecvHist()
            h.add(recv_wall_ns, int(event_ms) * 10**6)

    def _write(self, h0, hs):
        if h0 not in self.started:
            RP.write_epoch_start(self.out, hour_label(h0), self.process, self.epoch); self.started.add(h0)
        path, sha = RP.write_part(self.out, hour_label(h0), self.process, hs, epoch=self.epoch)
        return hour_label(h0), path, sha

    def tick(self, now_ns, flush=True):
        """start files for the current hour and every hour seen; then (flush) the parts of hours over for GRACE_S.
        -> [(hour, path, sha16)] written."""
        cur = now_ns - now_ns % HOUR_NS
        with self.lock:
            want = (set(self.hours) | {cur}) - self.started
            if self.flushed_upto is not None: want = {h for h in want if h >= self.flushed_upto}
        for h0 in sorted(want):
            RP.write_epoch_start(self.out, hour_label(h0), self.process, self.epoch); self.started.add(h0)
        if not flush: return []
        with self.lock:
            ready = sorted(h0 for h0 in self.started | set(self.hours)
                           if now_ns >= h0 + HOUR_NS + GRACE_S * 10**9 and (self.flushed_upto is None or h0 >= self.flushed_upto))
            take = [(h0, self.hours.pop(h0, {})) for h0 in ready]
            if ready: self.flushed_upto = max(self.flushed_upto or 0, ready[-1] + HOUR_NS)
        return [self._write(h0, hs) for h0, hs in take]   # disk work outside the lock; empty hours give zero-row parts

    flush = tick

    def close(self, now_ns):
        """clean stop: write every open hour's part now (the current one included), so this epoch's contribution is complete."""
        with self.lock:
            open_h = sorted(h for h in self.started | set(self.hours) if self.flushed_upto is None or h >= self.flushed_upto)
            take = [(h0, self.hours.pop(h0, {})) for h0 in open_h]
            self.flushed_upto = (max(open_h) + HOUR_NS) if open_h else self.flushed_upto
        return [self._write(h0, hs) for h0, hs in take]


def router_v16(V, hook):
    """-> a Router subclass of the signed module V (feed_v2_recv) whose _route also feeds hook. Built at run time, so this module needs no
    pyarrow; the copied body below must equal the signed _route except the marked line (test_v16_recvhook checks that on the Mac)."""
    B = V.B

    class RouterV16(V.Router):
        def _route(self, conn, text, recv_wall_ns, recv_mono_ns, frame_seq):
            recv_wall_ns += self.wall_offset_ns
            try:
                env = V.json.loads(text, parse_float=str, parse_int=str)
            except ValueError:
                self.stats['bad_json'] += 1; return
            if not isinstance(env, dict) or 'stream' not in env or 'data' not in env:
                self.stats['no_envelope'] += 1; return                            # e.g. a subscription answer
            blk = V.block_of(env['stream'])
            if blk is None:
                self.stats['unknown_stream'] += 1; return
            items = env['data'] if isinstance(env['data'], list) else [env['data']]
            raw = text.encode() if isinstance(text, str) else text
            self.frames_by[blk] += 1; self.bytes_by[blk] += len(raw); et = V.EXCH_TIME[blk]
            for it in items:
                for f in B.unlisted(blk, it): self.unlisted[(blk, f)] += 1
                try:
                    rows = B.BLOCKS[blk].parse(it)
                except (B.ParseError, KeyError, TypeError, ValueError):
                    self.stats['parse_error_' + blk] += 1; continue
                for r in rows:
                    r.update({'recv_wall_ns': recv_wall_ns, 'recv_mono_ns': recv_mono_ns, 'conn': conn, 'frame_seq': frame_seq,
                              'other_recv_mono_ns': None, 'arrival_seq': next(self.seq), 'write_wall_ns': None, 'src': 'ws', 'raw': raw,
                              'req_sent_ns': None, 'used_weight': None})
                    hook.observe(blk, recv_wall_ns, r.get(EVENT_COL.get(blk)))     # V16: the ONE added line (every live copy, before merge)
                    if blk in self.merge:
                        r = self.merge[blk].offer(r)
                        if r is None: continue
                    elif conn in self.pairs and self._overlap_dup(blk, r, conn): continue
                    if r.get(et) is not None: self.lag.add(blk, (recv_mono_ns + self.anchor_ns) / 1e6 - r[et])
                    if blk in V.ID_COL: self._prove(blk, r)
                    if blk == 'depth': self._chain(r)
                    self.stats['rows_' + blk] += 1
                    self.out(blk, r)

    return RouterV16
