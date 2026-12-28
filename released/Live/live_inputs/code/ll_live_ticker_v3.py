"""ll_live_ticker_v3.py = v2 + trim keeps the rows where the funding clock steps; v2 = v1 without the gzip round trip (LIVE4 V72, 2 Nov 2026; design: flow README, "Only the Tape's CONSTRUCTOR is re-made (live rows instead of the day files); every value line is the producer's own method."): the released derivative ticker reader's calls, from lines added as they arrive. Each new chunk goes through the reader's own _parse; the rest is the reader's own at. A tail is kept, plus the newest row of every field before it.
  LiveTicker(RB, coin, symbol, tail_us); .add(D, lines); .trim(D, now_us); pack(D), at, status, has, forget, sources as the reader"""
import types
import numpy as np


def no_gzip(*readers):
    """the live process only: the released readers' _parse decompresses its input; live lines are never compressed. Their other gzip use, the day files, does not run here"""
    for r in readers:
        r.gzip = types.SimpleNamespace(decompress=lambda b: b)


class LiveTicker:
    def __init__(self, RB, coin, symbol, tail_us, cls=None):
        self.RB, self.coin, self.symbol, self.tail = RB, coin, symbol, tail_us
        self.sources = {}; self._d = {}; self._head = ','.join(RB.COLS); self._at = (cls or RB.DerivativeTickerReader).at

    def add(self, D, lines):
        if not lines:
            return
        raw = ('\n'.join([self._head] + lines) + '\n').encode()   # the reader's _parse takes no gzip here: its module's gzip is a pass-through in the live process (no_gzip below)
        out, scales, counts = self.RB._parse(raw, self.symbol)
        h = self._d.get(D)
        if h is None:
            self._d[D] = dict(a=out, s=dict(scales))
            return
        for f, sc in scales.items():
            old = h['s'][f]
            if sc > old:
                h['a'][f] = h['a'][f] * 10 ** (sc - old); h['s'][f] = sc
            elif sc < old:
                out[f] = out[f] * 10 ** (old - sc)
        out['line'] = out['line'] + len(h['a']['t'])
        h['a'] = {k: np.concatenate([h['a'][k], out[k]]) for k in out}

    def pack(self, D):
        h = self._d.get(D)
        if h is None:
            d = {k: np.zeros(0, 'int64') for k in ('t', 'arr')}
            for k in ('bad', 'dup', 'same', 'fresh'):
                d[k] = np.zeros(0, bool)
            for f in self.RB.VF:
                d[f] = np.zeros(0, 'int64'); d['has_' + f] = np.zeros(0, bool)
            d['meta'] = dict(status='NO_FILE', scales={f: 0 for f in self.RB.VF}, rows=0)
            return d
        d = dict(h['a']); d['meta'] = dict(status='OK', scales=h['s'], rows=len(d['t']))
        return d

    def status(self, D):
        return self.pack(D)['meta']['status']

    def scale(self, D, f):
        return 10 ** self.pack(D)['meta']['scales'][f]

    def has(self, D):
        return self.status(D) == 'OK'

    def forget(self, D):
        """the live rows are the only copy: trim lets them go"""

    def at(self, D, f, taus, carry=True):
        return self._at(self, D, f, taus, carry)

    def trim(self, D, now_us):
        h = self._d.get(D)
        if h is None:
            return
        a = h['a']; cut = now_us - self.tail; keep = a['arr'] >= cut
        for f in self.RB.VF:
            ix = np.flatnonzero(a['has_' + f] & (a['arr'] < cut))
            if len(ix):
                keep[ix[np.argmax(a['arr'][ix])]] = True
        ix = np.flatnonzero(a['has_fts'])                               # E1's interval reads the last step of fts: its two rows stay
        if len(ix):
            st = ix[1:][a['fts'][ix[1:]] != a['fts'][ix[:-1]]]; pv = ix[:-1][a['fts'][ix[1:]] != a['fts'][ix[:-1]]]
            keep[st] = True; keep[pv] = True
        h['a'] = {k: v[keep] for k, v in a.items()}
