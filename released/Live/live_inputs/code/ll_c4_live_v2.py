"""ll_c4_live_v2.py = v1 + C4Coin.rebase (T4: a process that runs for days). v1: ll_c4_live_v1.py (LIVE4 V72, 2 Nov 2026; coordinator 22:46Z: C4.S01 live tonight): prod_C4's volatility one minute at a time. Its own _apply (top in force), Grid (run on the new 61 samples to make the new block) and ev (every value) are used unchanged; only the Grid's arrays are kept and extended, not rebuilt over a day. Scale: 12 decimals, one for all rows (the producer: the day's largest; ratios of the same integers scaled). Variants (.quotes_off, .step60_off, ...) not computed.
  C4Coin(C4, S0_us, d0, days); .minute(pack, D, tau, cut); .value(sid, P); .raw(i0, i1) / .load(...)"""
import numpy as np

S12 = 12


class C4Coin:
    def __init__(self, C4, S0, d0, seconds):
        self.C4, self.S0, self.d0 = C4, S0, d0; n = seconds + 1; self.taus = S0 + 1_000_000 * np.arange(n, dtype=np.int64)
        self.fday = np.full(n, -9, np.int8); self.t = np.zeros(n, np.int64); self.arr = np.zeros(n, np.int64); self.num = np.zeros(n, np.int64); self.known = np.zeros(n, bool)
        self.T = dict(fday=self.fday, t=self.t, arr=self.arr, num=self.num, known=self.known, there={k: True for k in range(-40, 40)}, bads=[], sources={})
        self.E = 0; self.bsum, self.s60, self.p60, self.bmax = [], [], [0], []; self.unk = np.zeros(n + 1, np.int64)
        g = C4.Grid.__new__(C4.Grid); g.T, g.taus, g.d0 = self.T, self.taus, d0; g.dd = (self.taus - d0) // C4.DAY; g.unk = self.unk; g.bsum, g.s60, g.p60, g.bmax = self.bsum, self.s60, self.p60, self.bmax; g.p1 = None; g.bad = np.zeros((0, 2), np.int64); g.J = 0; g.E = 0; g.cache = {}; self.g = g

    def _sample(self, pack, m0):
        """the top in force at the 60 samples after index m0"""
        C4 = self.C4; sl = slice(m0 + 1, m0 + 61); n = 60; fd = np.full(n, -9, np.int8); t = np.zeros(n, np.int64); ar = np.zeros(n, np.int64); px = np.zeros(n, np.int64); pp = np.zeros(n, np.int64); taus = self.taus[sl]
        for k in sorted(pack):
            if len(pack[k]['t']):
                C4._apply(pack[k], taus, fd, t, ar, px, pp, 0, None)
        hit = fd != -9
        self.fday[sl] = np.where(hit, 0, -9); self.t[sl] = t; self.arr[sl] = ar; self.num[sl] = np.where(hit, px * np.power(10, np.clip(S12 - pp, 0, 18)), 0); self.known[sl] = hit & (taus - t <= C4.KNOWN_US)

    def add_block(self):
        """the Grid over the new 61 samples gives the new block"""
        C4 = self.C4; E = self.E; sl = slice(E, E + 61); Tp = dict(self.T, fday=self.fday[sl], t=self.t[sl], arr=self.arr[sl], num=self.num[sl], known=self.known[sl]); s = C4.Grid(Tp, self.taus[sl], self.d0, 60)
        self.bsum.append(s.bsum[0]); self.s60.append(s.s60[0]); self.p60.append(self.p60[-1] + s.p60[1]); self.bmax.append(s.bmax[0]); self.unk[E + 2:E + 62] = self.unk[E + 1] + np.cumsum(~self.known[E + 1:E + 61])
        self.E = E + 60; self.g.E = self.E; self.g.J = self.E // 60; self.g.cache = {}

    def minute(self, pack):
        self._sample(pack, self.E); self.add_block()

    def value(self, sid):
        p = self.C4.SP[sid]
        if self.E < int(p['base_s'] or p['window_s']):
            return None, 'LIVE_WARMUP', None, False                  # less than one window held: a word of this tool, never a value
        return self.C4.ev(self.g, self.E, sid)

    def rebase(self, keep_s, d0):
        """V2 (LIVE4 6 Nov 2026, T4): the arrays hold 52 h of seconds from S0 and a process now runs for days (no 00:00Z restart): at each
        day roll the samples older than keep_s before the newest block are let go and the arrays shift back, the day origin moves to the new
        day's d0. The Grid reads only differences of its prefix sums and indexes relative to E and J (prod_C4_v1 Grid.win, q, er, ka,
        ev), so the values are unchanged (tests/test_c4_rebase_v1.py: every setting equal at every minute against a never-rebased twin)"""
        K = max(0, (self.E - int(keep_s)) // 60)                 # whole blocks to drop
        if K <= 0:
            self.d0 = self.g.d0 = d0; self.g.dd = (self.taus - d0) // self.C4.DAY; return 0
        s = K * 60; n = len(self.taus)
        for a in (self.fday, self.t, self.arr, self.num, self.known):
            a[:n - s] = a[s:]
            a[n - s:] = -9 if a is self.fday else 0
        self.unk[:n + 1 - s] = self.unk[s:] - self.unk[s]; self.unk[n + 1 - s:] = 0
        self.taus += s * 1_000_000; self.S0 += s * 1_000_000
        del self.bsum[:K]; del self.s60[:K]; del self.bmax[:K]; del self.p60[:K]
        self.E -= s; self.d0 = d0
        g = self.g; g.taus = self.taus; g.d0 = d0; g.dd = (self.taus - d0) // self.C4.DAY; g.unk = self.unk; g.E = self.E; g.J = self.E // 60; g.cache = {}
        return K
