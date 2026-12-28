"""ll_live_depth_v2.py = v1 + trim lets go of the snapshots the book has passed (jc beyond them in sync; jt and jc out of sync): v1 kept every depthSnapshot all day, +0.5 GB an hour in main (J20267759: 43.6M -> 45.0M held items in 20 minutes); + the book's text caches (sp, sq) emptied past 20,000 entries. The book reads the same snapshots, so the same rows. v1: ll_live_depth_v1.py (LIVE4 V72, 2 Nov 2026; plan PLAN_LIVE_CLASSIFICATION_METRICS_20261102; design: flow README, "Only the Tape's CONSTRUCTOR is re-made (live rows instead of the day files); every value line is the producer's own method."): the book_snapshot_25 reader, from the recorder's depth and depthSnapshot rows. feedbook_v1's CoinBook runs unchanged, message by message, and its rows are kept as a tail; prod_D3 reads them through pack() and levels() as it reads a day's pack. Differences from the daily build, forced by being live: a snapshot is known only when it arrives, so messages seen while the book waits are held and fed again when one lands; scales are the first snapshot's two decimals finer, written values unchanged.
  Depth(FB, coin, symbol, d0, tail_us); .snaps(rows); .table(tb); .trim(now_us); pack(D), levels(D, rows), sources"""
import bisect, time
import numpy as np


class _Sink:
    def __init__(self):
        self.rows = []

    def book(self, t, a, T, text):
        self.rows.append((t, a, text))

    def quote(self, t, a, T, text):
        pass


class _Count:
    """nb or na of a row, counted only for the rows asked (the rows in force)"""
    def __init__(self, rows, side):
        self.rows, self.side = rows, side

    def __getitem__(self, i):
        x = self.rows[i][2].split(',')
        return sum(1 for k in range(self.side, 100, 4) if x[k])


def num(s, p):
    if not s:
        return 0
    a, _, b = s.partition('.')
    return int(a + b.ljust(p, '0'))


class Depth:
    def __init__(self, FB, coin, symbol, d0, tail_us):
        self.FB, self.coin, self.sym, self.d0, self.tail = FB, coin, symbol, d0, tail_us
        self.eng = None; self.sink = _Sink(); self.held = []; self.raw = []; self.sources = {}; self.bad = 0; self.pp = self.qp = 0

    def snaps(self, rows):
        """new depthSnapshot rows of this coin, as python values by feedbook's SCOLS"""
        if not rows:
            return
        if self.eng is None:
            ep = [e for r in rows for s in self.FB.SIDES for e in r[s + '_px_e']]; eq = [e for r in rows for s in self.FB.SIDES for e in r[s + '_q_e']]
            if not ep or not eq:
                return
            self.kp, self.kq = min(ep) - 2, min(eq) - 2; self.pp, self.qp = -self.kp, -self.kq
            self.eng = self.FB.CoinBook(self.sym, [], self.kp, self.kq, self.d0, self.sink)
        S = self.FB.scale
        for r in sorted(rows, key=lambda r: r['lastUpdateId']):
            if self.eng.SL and r['lastUpdateId'] <= self.eng.SL[-1]:
                continue
            self.eng.snaps.append(dict(L=r['lastUpdateId'], E=r['E'], bp=S(r['b_px_m'], r['b_px_e'], self.kp, self.sym).tolist(), bq=S(r['b_q_m'], r['b_q_e'], self.kq, self.sym).tolist(), ap=S(r['a_px_m'], r['a_px_e'], self.kp, self.sym).tolist(), aq=S(r['a_q_m'], r['a_q_e'], self.kq, self.sym).tolist()))
            self.eng.SL.append(r['lastUpdateId'])
        raw, self.raw = self.raw, []
        for tb in raw:
            self.table(tb)
        if not self.eng.sync and self.held:
            h, self.held = self.held, []
            self.eng.jt = bisect.bisect_left(self.eng.SL, self.eng.need)
            for c in h:
                self._feed(c)

    def _feed(self, c):
        self.eng.feed(c, True)
        if not self.eng.sync:
            self.held.append(c)
            if len(self.held) > 24:
                del self.held[:-24]

    def table(self, tb):
        """new depth messages of this coin, a pyarrow table"""
        if self.eng is None:
            self.raw.append(tb); return
        try:
            self._feed(self.FB.chunk_of(tb, self.kp, self.kq, self.sym))
        except self.FB.Refused:
            self.bad += 1

    def trim(self, now_us):
        r = self.sink.rows; lim = now_us - self.tail; k = 0
        while k < len(r) - 1 and max(r[k + 1][0], r[k + 1][1]) < lim:
            k += 1
        if k:
            del r[:k]
        if len(self.held) > 24:
            del self.held[:-24]   # a snapshot lands seconds after its update id: older held messages can never start the book
        e = self.eng
        if e is not None:
            k = (e.jc if e.sync else min(e.jt, e.jc)) - 2   # in sync only jc moves (jt waits until a break, which sets it again by bisect on SL); out of sync both: the snapshots before can never be read again
            if k > 0:
                del e.snaps[:k]; del e.SL[:k]; e.jt = max(e.jt - k, 0); e.jc -= k
            for tx in (getattr(e, 'sp', None), getattr(e, 'sq', None)):
                if tx is not None and len(tx) > 20000:
                    tx.clear()                            # feedbook's Text: a value -> text cache (dict with __missing__), never emptied; every amount ever seen stayed (J20267814: ETH 42k -> 99k entries in an hour). Made again on demand, same text

    def _rows(self, D):
        lo = self.FB.DAY0(D); return [r for r in self.sink.rows if lo <= r[1] < lo + 86_400_000_000]

    def pack(self, D):
        r = self._rows(D); n = len(r); self._last = getattr(self, '_last', {}); self._last[D] = r
        return dict(t=np.array([x[0] for x in r], 'int64'), arr=np.array([x[1] for x in r], 'int64'), bad=np.zeros(n, bool), why=np.zeros(n, 'int64'), nb=_Count(r, 2), na=_Count(r, 0), meta=dict(state='ROWS' if self.eng is not None else 'NO_FILE', pp=self.pp, qp=self.qp, rows=n))

    def levels(self, D, rows=None):
        """{kind: rows of 25 integers}: the text is ask price, ask amount, bid price, bid amount per level"""
        out = dict(bid_px=[], bid_qty=[], ask_px=[], ask_qty=[]); r = self._last[D]; pp, qp = self.pp, self.qp
        for i in rows:
            x = r[i][2].split(',')
            out['ask_px'].append([num(v, pp) for v in x[0::4]]); out['ask_qty'].append([num(v, qp) for v in x[1::4]])
            out['bid_px'].append([num(v, pp) for v in x[2::4]]); out['bid_qty'].append([num(v, qp) for v in x[3::4]])
        return out


class NoQuotes:
    sources = {}

    def pack(self, D):
        z = np.zeros(0, 'int64')
        return dict(t=z, arr=z, bad=np.zeros(0, bool), why=z, meta=dict(state='NO_FILE', pp=0, qp=0, rows=0))


def split(pc, tb, syms):
    """{symbol: its rows}"""
    if tb is None or tb.num_rows == 0:
        return {}
    out = {}; sy = np.asarray(tb.column('symbol').to_pylist(), dtype=object)
    for s in set(sy.tolist()):
        if s in syms:
            import pyarrow as pa
            out[s] = tb.take(pa.array(np.flatnonzero(sy == s)))
    return out
