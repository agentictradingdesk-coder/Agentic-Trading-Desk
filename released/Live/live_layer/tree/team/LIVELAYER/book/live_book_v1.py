"""live_book_v1.py (BUILD1 for LIVE4, the owner; 23 Oct 2026; design team/LIVELAYER/book/README.md; LIVE4 16:16:55Z: own process
com.volat.live_book, nice 5, depth + depthSnapshot only through feed_v2_read, the book rule = feed_v2_book.Book imported). PAPER.
THE LIVE BOOK: each coin's Binance futures order book, kept up to date from depth events in the order they are RECEIVED.
  LiveBooks(levels=25, buffer_max=4000)
    .on_snapshot(sym, row)  a depthSnapshot row (lastUpdateId + up to 1,000 levels)
    .on_depth(sym, row)     a depth row (U, u, pu, changed levels) -> the coin's top 25 after it, or None (no book: counted)
    .top(sym)               the coin's current top 25 (bids, asks) or None; .counts: what happened, never guessed
THE RULE is LIVE4's feed_v2_book.Book (Binance 'How to manage a local order book': drop u < lastUpdateId, the first applied diff bridges
lastUpdateId, then each pu = the previous u, else the chain is broken): imported, never re-coded. THE ONE LIVE DIFFERENCE from the sealed
reader (iter_book, which sorts the day by u and knows every snapshot): live, a coin with no book (at the start, after a broken chain)
BUFFERS its depth rows (bounded, buffer_max) until a snapshot arrives, then replays the buffered rows through the same Book; a replayed
book's row is known when the SNAPSHOT is received (later than its depth row), named in each row as known_ns."""
import collections, os, sys

FEED = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'FEED', 'code')
if FEED not in sys.path:
    sys.path.insert(0, FEED)
import feed_v2_book as FB                                                      # noqa: E402  the book rule (LAB1 PASS, 97e18232)

BOOK_SHA16 = '97e182322402e467'


class _Coin(object):
    __slots__ = ('book', 'buf')

    def __init__(self):
        self.book = None; self.buf = collections.deque()


class LiveBooks(object):
    def __init__(self, levels=25, buffer_max=4000):
        self.levels, self.buffer_max = levels, buffer_max
        self.c = collections.defaultdict(_Coin); self.counts = collections.Counter()

    def _row(self, sym, d, known_ns):
        b, a = self.c[sym].book.top(self.levels); self.counts['rows'] += 1
        return {'sym': sym, 'T': d['T'], 'E': d['E'], 'u': d['u'], 'recv_wall_ns': d.get('recv_wall_ns'), 'known_ns': known_ns, 'bids': b, 'asks': a}

    def _apply(self, sym, d, known_ns):
        k = self.c[sym]
        r = k.book.apply(d)
        if r == 'old':
            self.counts['older_than_snapshot'] += 1; return None
        if r == 'gap':
            self.counts['chain_breaks' if k.book.synced else 'no_bridge'] += 1; k.book = None
            self._buffer(sym, d); return None
        return self._row(sym, d, known_ns)

    def _buffer(self, sym, d):
        k = self.c[sym]; k.buf.append(d); self.counts['buffered'] += 1
        while len(k.buf) > self.buffer_max:
            k.buf.popleft(); self.counts['buffer_dropped'] += 1

    def on_snapshot(self, sym, s):
        """a snapshot starts a book only while none is running (as iter_book); the buffered rows are replayed through it"""
        k = self.c[sym]
        if k.book is not None:
            self.counts['snapshots_not_needed'] += 1; return []
        k.book = FB.Book(s); self.counts['snapshots_used'] += 1
        out = []; buf, k.buf = k.buf, collections.deque()
        known = s.get('recv_wall_ns')
        for d in buf:
            if k.book is None:                                                 # broke again inside the replay: keep the rest waiting
                self._buffer(sym, d); continue
            r = self._apply(sym, d, known)
            if r is not None:
                out.append(r)
        return out

    def on_depth(self, sym, d):
        k = self.c[sym]
        if k.book is None:
            self.counts['no_book'] += 1; self._buffer(sym, d); return None
        return self._apply(sym, d, d.get('recv_wall_ns'))

    def top(self, sym):
        k = self.c.get(sym)
        return None if k is None or k.book is None else k.book.top(self.levels)
