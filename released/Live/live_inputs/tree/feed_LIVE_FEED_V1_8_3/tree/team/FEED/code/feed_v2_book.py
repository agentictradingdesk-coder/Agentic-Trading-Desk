"""feed_v2_book (team/FEED, LIVE4, 23 Oct 2026; INTERFACE_FEED_V2 row 20; LAB1 05:33Z: the book rebuild is LIVE4's; read_book25 gives
LAYERS' converter Tardis' book_snapshot_25 and quotes from OUR record). PAPER F258.

DESIGN NOTE (TOOL_DESIGN_V2 section 1)
1. QUESTION: what were the top 25 bid and ask levels of a coin's Binance futures book after each depth event of a day?
2. UNIT: one row = one depth event (depth@100ms) applied to the rebuilt book: its top 25 a side (quotes = the top level of the same row).
3. KNOWN AT: recv_wall_ns of the depth event (the book after it is known when that event is received); exchange times E and T kept.
4. INPUTS: the sealed record of the day (feed_v2_read.read_sealed): depthSnapshot rows (a REST snapshot: lastUpdateId + up to 1,000 levels;
   asked on a broken chain, and on a schedule since 23 Oct) and depth rows (U, u, pu, changed levels). SETTINGS: levels (25).
5. NOT IN IT: no derived value (no mid, spread, imbalance), no trade, no write: a reader. A coin's book is UNKNOWN until its first
   snapshot of the day and after a broken chain until the next snapshot: those events yield no row and are counted (never guessed).

RULES (Binance futures, "How to manage a local order book"): drop diffs with u < lastUpdateId; the first applied diff has
U <= lastUpdateId + 1 and u >= lastUpdateId (futures: U <= L and u >= L is also accepted); after it each diff's pu must equal the previous
u, else the chain is broken: the book is dropped until the next snapshot. A level with quantity 0 is removed; prices and quantities stay
exact (mantissa, power of ten). Output order: by (exchange time T, u) as the depth rows come.
read_book25(root, day, symbol, levels=25) -> (rows, stats) and iter_book25 (streamed, the same rows); a row: {'T', 'E', 'recv_wall_ns', 'u', 'bids': [(px_m, px_e, q_m, q_e)...],
'asks': [...]} best first."""
import bisect, collections
import feed_v2_read as RD


def _levels(m_px, e_px, m_q, e_q):
    return [(a, b, c, d) for a, b, c, d in zip(m_px or [], e_px or [], m_q or [], e_q or [])]


def _key(m, e):
    """an exact decimal as a sortable value without float: m * 10**e compared through a common scale."""
    return m * 10 ** (18 + e)


class Book(object):
    def __init__(self, snap):
        self.last_u = snap['lastUpdateId']; self.synced = False
        self.bids = {}; self.asks = {}
        for side, book in (('b', self.bids), ('a', self.asks)):
            for pm, pe, qm, qe in _levels(snap[side + '_px_m'], snap[side + '_px_e'], snap[side + '_q_m'], snap[side + '_q_e']):
                if qm: book[_key(pm, pe)] = (pm, pe, qm, qe)
        # the price keys kept sorted as levels come and go (bids stored negated so both lists run best first): top() never re-sorts
        self.bkeys = sorted(-k for k in self.bids); self.akeys = sorted(self.asks)

    def apply(self, d):
        """-> 'old' (before the snapshot), 'gap' (the chain broke: the book is invalid), 'ok'."""
        if d['u'] < self.last_u: return 'old'
        if not self.synced:
            if not (d['U'] <= self.last_u + 1 and d['u'] >= self.last_u): return 'gap'
            self.synced = True
        elif d['pu'] != self.last_u:
            return 'gap'
        for side, book, keys, sg in (('b', self.bids, self.bkeys, -1), ('a', self.asks, self.akeys, 1)):
            for pm, pe, qm, qe in _levels(d[side + '_px_m'], d[side + '_px_e'], d[side + '_q_m'], d[side + '_q_e']):
                k = _key(pm, pe)
                if qm:
                    if k not in book: bisect.insort(keys, sg * k)
                    book[k] = (pm, pe, qm, qe)
                elif book.pop(k, None) is not None:
                    del keys[bisect.bisect_left(keys, sg * k)]
        self.last_u = d['u']
        return 'ok'

    def top(self, n):
        return ([self.bids[-k] for k in self.bkeys[:n]], [self.asks[k] for k in self.akeys[:n]])


def iter_book(snaps, diffs, levels=25, stats=None):
    """snaps: list of dict rows of ONE symbol; diffs: dict rows of that symbol IN u ORDER (any iterable: streamed, never held).
    Yields one row per applied depth event; counts go into stats (a Counter). A snapshot starts a book only while none is running
    (at the start, or after a broken chain); a later snapshot while the book runs is not needed and is counted."""
    snaps = sorted(snaps, key=lambda s: s['lastUpdateId']); st = stats if stats is not None else collections.Counter()
    book = None; si = 0; last_u = None
    for d in diffs:
        if last_u is not None and d['u'] < last_u: raise ValueError('depth rows not in u order: %d after %d' % (d['u'], last_u))
        last_u = d['u']
        while si < len(snaps) and snaps[si]['lastUpdateId'] < d['u']:
            if book is None: book = Book(snaps[si]); st['snapshots_used'] += 1
            else: st['snapshots_not_needed'] += 1
            si += 1
        if book is None: st['no_book'] += 1; continue
        r = book.apply(d)
        if r == 'old': st['older_than_snapshot'] += 1; continue
        if r == 'gap':
            st['chain_breaks' if book.synced else 'no_bridge'] += 1; book = None; st['no_book'] += 1; continue
        b, a = book.top(levels); st['rows'] += 1
        yield {'T': d['T'], 'E': d['E'], 'recv_wall_ns': d.get('recv_wall_ns'), 'u': d['u'], 'bids': b, 'asks': a}


def rebuild(snaps, diffs, levels=25):
    """the whole result as a list (tests, small inputs): (rows, stats)."""
    st = collections.Counter(); st['rows'] = 0
    out = list(iter_book(snaps, sorted(diffs, key=lambda d: d['u']), levels, st))
    return out, dict(st)


def _rows(table, chunk=20000):
    """a table's rows as dicts, a chunk at a time (memory: one chunk, never the day)."""
    for b in table.to_batches(max_chunksize=chunk):
        for r in b.to_pylist(): yield r


def iter_book25(root, day, symbol, levels=25, stats=None):
    """the rebuilt book of one coin for one sealed day 'YYYYMMDD', streamed (see the module doc)."""
    lv = [x + y for x in ('b_', 'a_') for y in ('px_m', 'px_e', 'q_m', 'q_e')]
    s = RD.read_sealed(root, day, 'depthSnapshot', coins=[symbol], columns=['lastUpdateId'] + lv)
    d = RD.read_sealed(root, day, 'depth', coins=[symbol], columns=['T', 'E', 'U', 'u', 'pu', 'recv_wall_ns'] + lv)
    snaps = s.to_pylist() if s is not None else []
    if d is None: return iter(())
    return iter_book(snaps, _rows(d.sort_by('u')), levels, stats)


def read_book25(root, day, symbol, levels=25):
    """the whole day as a list: (rows, stats). Prefer iter_book25 for a full day (a list of a busy coin's day is gigabytes)."""
    st = collections.Counter(); st['rows'] = 0
    rows = list(iter_book25(root, day, symbol, levels, st))
    return rows, dict(st)
