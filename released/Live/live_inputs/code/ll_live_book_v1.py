"""ll_live_book_v1.py (LIVE4 V72, 2 Nov 2026; design: flow README, "Only the Tape's CONSTRUCTOR is re-made (live rows instead of the day files); every value line is the producer's own method."): the book_ticker reader's pack, from the recorder's bookTicker rows held in memory, a tail only. Fields as prod_reader_book_ticker_v2's pack: t, arr, bid_px, ask_px, bid_qty, ask_qty (integers at the coin's largest decimals), bad, why, dup, meta. Rows are numbers already checked by the recorder's block; a row the reader would call bad is not expected here and is counted.
  Book(coin, symbol, tail_us); .add(D, t, arr, bm, be, bqm, bqe, am, ae, aqm, aqe); .trim(D, now_us); pack(D), forget(D), status(D), sources"""
import numpy as np

KEYS = ('t', 'arr', 'bid_px', 'ask_px', 'bid_qty', 'ask_qty')


class Book:
    def __init__(self, coin, symbol, tail_us):
        self.coin, self.symbol, self.tail = coin, symbol, tail_us
        self.sources = {}; self._d = {}; self.pp = 0; self.qp = 0

    def _scale(self, name, new):
        old = getattr(self, name)
        if new > old:
            k = 10 ** (new - old); keys = ('bid_px', 'ask_px') if name == 'pp' else ('bid_qty', 'ask_qty')
            for d in self._d.values():
                for f in keys:
                    d[f] = d[f] * k
            setattr(self, name, new)

    def add(self, D, t, arr, bm, be, bqm, bqe, am, ae, aqm, aqe):
        self._scale('pp', int(max((-be).max(), (-ae).max(), 0))); self._scale('qp', int(max((-bqe).max(), (-aqe).max(), 0)))
        up = lambda m, e, p: m * 10 ** (p + e)
        new = dict(t=t, arr=arr, bid_px=up(bm, be, self.pp), ask_px=up(am, ae, self.pp), bid_qty=up(bqm, bqe, self.qp), ask_qty=up(aqm, aqe, self.qp))
        h = self._d.get(D)
        self._d[D] = new if h is None else {k: np.concatenate([h[k], new[k]]) for k in KEYS}
        h = self._d[D]
        if len(h['t']) > 1 and (h['t'][1:] < h['t'][:-1]).any():              # the day file is sorted by stamp; a late row takes its place (the flow reads consecutive rows)
            o = np.argsort(h['t'], kind='stable'); self._d[D] = {k: v[o] for k, v in h.items()}

    def trim(self, D, now_us):
        h = self._d.get(D)
        if h is None:
            return
        i = np.flatnonzero(np.maximum(h['t'], h['arr']) < now_us - self.tail)
        if len(i):
            k = max(int(i[-1]) - 1, 0)
            self._d[D] = {f: v[k:] for f, v in h.items()}

    def pack(self, D):
        h = self._d.get(D)
        if h is None:
            z = np.zeros(0, 'int64'); d = {k: z for k in KEYS}; n = 0; st = 'NO_FILE' if self._d == {} else 'OK'
        else:
            d = dict(h); n = len(d['t']); st = 'OK'
        d['bad'] = np.zeros(n, bool); d['why'] = np.zeros(n, 'int8'); d['dup'] = np.zeros(n, bool)
        d['meta'] = dict(status=st, pp=self.pp, qp=self.qp, rows=n, manifest=[], parse='live')
        return d

    def status(self, D):
        return self.pack(D)['meta']['status']

    def forget(self, D):
        """the live rows are the only copy: trim lets them go"""
