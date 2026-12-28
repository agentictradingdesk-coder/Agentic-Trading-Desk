"""fa_l4_store.py (Live/feed V1.7, LIVE4 helper 31 Oct 2026; layer L4, FEED-A): the RECV hook, the recorder side of RECV_P99, moved
verbatim from tree/team/FEED/release_v17_2/feed_v16_recvhook.py (3445c7736072bbb1; FEED_SCOPE_ARCH_V1_7 s5.4, B04, B07): one exact 1 ms
histogram (fd_recvp99.RecvHist) per stream per RECEIPT hour of recv_delay_wall = recv_wall_ns - EVENT time, counted on EVERY live
websocket copy before the A/B merge (EVENT_COL: E on Binance, timestamp on DVOL, T on HL trades and book; fa_l0_base, the registry's).
EPOCHS [V1.7 B07]: one hook = one recorder run (epoch id = its start time ns). tick(now) writes RECV_EPOCH_<H>.<process>.<epoch>.start
for the current hour and every hour seen, and the part RECV_HIST_<H>.<process>.<epoch>.bin of every hour over for GRACE_S, zero rows
included; close(now) on a clean stop writes the open hours' parts. A crash leaves a start without a part (HEALTH publishes that hour
incomplete). A row whose receipt hour was already written is counted in late_rows, never written (a part is fixed once written).
The files are written by fd_recvp99 (code/, byte-equal to the feed_v16_recvp99.py copies V1.6 ran: guard S08), the one format the
health reads. The pulse file is fd_pulse's (fa_l5_recorder calls it). Stdlib only."""
import threading, time

import fd_recvp99 as RP
from fa_l0_base import EVENT_COL, GRACE_S, HOUR_NS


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
