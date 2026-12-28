"""feed_v2_marks (team/FEED, LIVE4, 22 Oct 2026; ARCH_FEED_V3 s5.5, s5.6, s5.11; INTERFACE_FEED_V2 #5): THE MARKS FILE.
<root>/marks/marks_<YYYY-MM-DD>.tsv (UTC day of the mark), header: utc_ns kind stream symbol from_id to_id count detail.
One line per event the record must explain: GAP (an id hole seen), FILLED / PARTIAL / UNFILLABLE (its REST outcome), RESYNC (a broken depth
chain), SHED (rows dropped under pressure, by stream), SPOOL (rows spilled to the SSD spool), ROSTER (a roster switch), DISK, RAM (alarms),
RECONNECT (a connection replaced). Append only, one lock, a tab or newline inside a field is refused. utc_ns is strictly increasing within a
run (a clock tie or step back takes the last + 1), so feed_v2_read.read_marks(since_ns=last seen) never repeats a mark."""
import os, time, threading

KINDS = ('GAP', 'FILLED', 'PARTIAL', 'UNFILLABLE', 'RESYNC', 'SHED', 'SPOOL', 'ROSTER', 'DISK', 'RAM', 'RECONNECT', 'THREAD', 'SEAL', 'SILENT', 'EXIT', 'DOWNTIME')   # DOWNTIME: a planned or found stop, with its reason (23 Oct)
HEADER = 'utc_ns\tkind\tstream\tsymbol\tfrom_id\tto_id\tcount\tdetail\n'


class Marks(object):
    def __init__(self, root, clock_ns=time.time_ns):
        self.dir = os.path.join(root, 'marks'); os.makedirs(self.dir, exist_ok=True); self.clock_ns = clock_ns; self.lock = threading.Lock()
        self.counts = {}; self.last_ns = 0

    def path(self, ns):
        return os.path.join(self.dir, 'marks_%s.tsv' % time.strftime('%Y-%m-%d', time.gmtime(ns // 1_000_000_000)))

    def add(self, kind, stream='', symbol='', from_id='', to_id='', count='', detail=''):
        if kind not in KINDS: raise ValueError('unknown mark kind %r' % kind)
        f = [str(x) if x is not None else '' for x in (stream, symbol, from_id, to_id, count, detail)]
        if any('\t' in x or '\n' in x for x in f): raise ValueError('tab or newline in a mark field')
        with self.lock:
            ns = max(self.clock_ns(), self.last_ns + 1); self.last_ns = ns; p = self.path(ns)
            new = not os.path.exists(p)
            with open(p, 'a') as fh:
                if new: fh.write(HEADER)
                fh.write('\t'.join([str(ns), kind] + f) + '\n')
            self.counts[kind] = self.counts.get(kind, 0) + 1
        return ns
