"""feed_v2_dedupe (team/FEED, LIVE4, 22 Oct 2026; ARCH_FEED_V3 s5.3 DEDUPE, s5.4 CONNECTIONS; T20; PAPER F258).

THE A/B MERGE for the streams recorded on two connections (P1a: aggTrade and forceOrder; V3 s5.4). Key per stream = the block's dedupe key
(aggTrade (symbol, a); forceOrder (symbol, T, S, p, q)). The FIRST arrival is kept (V3 [Q2 2]); when its twin comes on the OTHER connection,
the kept row's other_recv_mono_ns is filled (our own jitter, measured for free) if the row is not yet written, else counted late_twin.
A copy on the SAME connection is a replay: dropped and counted. The window is bounded: keys older than WINDOW_S (120 s) by monotonic time
are forgotten, and a key that saw only one connection is counted only_<conn> then (the per-connection loss, in the health file).
Depth is never merged here: one chain from the primary connection (V3 s5.3). Memory: one dict entry per row of the last 120 s."""
import collections
import feed_v2_blocks as B

WINDOW_S = 120.0
EARLIEST_FIELDS = ('recv_mono_ns', 'recv_wall_ns', 'conn', 'frame_seq', 'raw')   # what 'the first arrival' means on a kept row (MUST 8)


class Merge(object):
    def __init__(self, stream, window_s=WINDOW_S):
        self.stream = stream; self.key_cols = B.BLOCKS[stream].key; self.window_ns = int(window_s * 1e9)
        self.seen = {}                                  # key -> [conn, kept row (or None once written), first mono ns, twin seen]
        self.order = collections.deque()                # (mono ns, key) in arrival order, for expiry
        self.stats = collections.Counter(); self.delays_ms = []
        self.on_earlier = None                          # F4: (stream, new recv_wall_ns) when a queued kept row takes an earlier twin's time

    def key(self, row):
        return tuple(row[c] for c in self.key_cols)

    def offer(self, row):
        """row from a connection (row['conn'], row['recv_mono_ns'] set). Returns the row to keep, or None for a duplicate."""
        now = row['recv_mono_ns']; self.expire(now); k = self.key(row)
        e = self.seen.get(k)
        if e is None:
            self.seen[k] = [row['conn'], row, now, False]; self.order.append((now, k)); self.stats['kept'] += 1
            return row
        if row['conn'] == e[0]:
            self.stats['same_conn_dup'] += 1; return None
        if e[3]:
            self.stats['extra_copy'] += 1; return None
        e[3] = True; self.stats['twin'] += 1
        self.delays_ms.append((now - e[2]) / 1e6)              # every pair's delay, fast or late (LAB1 B4 SHOULD): jitter p50/p99
        if len(self.delays_ms) > 100000: del self.delays_ms[:50000]
        kept = e[1]
        if kept is not None and kept.get('write_wall_ns') is None:
            if now < kept['recv_mono_ns']:                               # LAB1 MUST 8: the twin arrived FIRST (routed second): the kept row
                later = kept['recv_mono_ns']                              # takes its receive time, wall time, connection, frame and payload
                for c in EARLIEST_FIELDS: kept[c] = row.get(c)
                kept['other_recv_mono_ns'] = later; e[0] = row['conn']; e[2] = now; self.stats['earlier_twin'] += 1
                if self.on_earlier is not None: self.on_earlier(self.stream, kept.get('recv_wall_ns'))   # F4: its queued time moved back
            else:
                kept['other_recv_mono_ns'] = now
        else:
            self.stats['late_twin'] += 1
            if kept is None and now < e[2]: self.stats['late_earlier_twin'] += 1   # written already: counted, never rewritten
        return None

    def jitter(self):
        """(n, p50 ms, p99 ms) of the twin delays kept (the last 100,000 at most), for the health file."""
        d = sorted(self.delays_ms)
        if not d: return (0, None, None)
        return (len(d), d[len(d) // 2], d[min(len(d) - 1, int(len(d) * 0.99))])

    def written(self, row):
        """the writer tells the merge a row is on disk: its dict is released (the entry keeps the key for the window)."""
        e = self.seen.get(self.key(row))
        if e is not None and e[1] is row: e[1] = None

    def expire(self, now):
        while self.order and now - self.order[0][0] > self.window_ns:
            _, k = self.order.popleft(); e = self.seen.pop(k, None)
            if e is not None and not e[3]: self.stats['only_' + e[0]] += 1

    def size(self):
        return len(self.seen)
