"""ll_retx_v1.py (LIVE4 V72, 2 Nov 2026; plan PLAN_LIVE_CLASSIFICATION_METRICS_20261102): X1.RETX S01 to S04 one minute at a time. S01, S02 by prod_RETX_v1's own lstsq_twin (its proven brute twin) on one coin and minute, because its day path solves all 1,440 minutes at once; S03, S04 by its r2 unchanged. Past days of C1 S25 from lab_days, today's added minute by minute. Not reproduced here: the FIT_SINGULAR reason (the twin has no such test), so a singular fit would show a number where the table is empty; the nightly compare would show it.
  Retx(RX, rd, coins, D, day_shift); .put(k, {coin: S25 or None}); .tick(k, c1) -> {sid: {coin: (value or None, reason)}}"""
import numpy as np


class Retx:
    def __init__(self, RX, rd, coins, D, shift, exported=None):
        self.RX, self.coins, self.D = RX, list(coins), D; C = len(self.coins); self.b = self.coins.index('BTC')
        self.val = np.full((C, 7200), np.nan); self.ok = np.ones(C, bool)
        for j in range(4):
            dd = shift(D, j - 4)
            for i, c in enumerate(self.coins):
                try:
                    v = np.asarray(rd.read('C1.S25', 'v', [dd], [c])[0][0], float)
                except Exception:
                    v = np.full(1440, np.nan)
                    if exported is not None:                          # the table is not built yet: this tool's own rows of that day
                        x = exported(dd, c)
                        if x is not None:
                            v = x
                v = v[::len(v) // 1440]; self.val[i, j * 1440:(j + 1) * 1440] = v
                if j > 0 and not np.isfinite(v).any():
                    self.ok[i] = False                                 # NO_HISTORY: no row on one of D-3 .. D-1

    def put(self, k, vals):
        for c, x in vals.items():
            self.val[self.coins.index(c), 5760 + k] = np.nan if x is None else float(x)

    def tick(self, k, c1):
        """c1 = {sid: {who: (value or None)}} of S12, S13, S16, S18 at minute k"""
        RX = self.RX; S1, S2, code = {}, {}, {}; C = len(self.coins); beta = np.full((C, 1440), np.nan); em = np.zeros((C, 1440), np.int8); ka = np.zeros((C, 1440), np.int64)
        for i, c in enumerate(self.coins):
            if i == self.b:
                S1[c], S2[c], rs = 1.0, 0.0, None
            elif not self.ok[i]:
                S1[c], S2[c], rs = None, None, 'NO_HISTORY'
            else:
                m = np.arange(5760 + k - RX.W, 5760 + k); n = int((np.isfinite(self.val[i, m]) & np.isfinite(self.val[self.b, m]) & np.isfinite(self.val[self.b, m - 1]) & np.isfinite(self.val[self.b, m - 2])).sum())
                if n < RX.NMIN:
                    S1[c], S2[c], rs = None, None, 'FEW_VALUES'
                else:
                    S1[c], S2[c], _ = RX.lstsq_twin(self.val, self.b, i, k); rs = None
            code[c] = rs
            if rs:
                em[i, k] = RX._code('S01', rs)
            else:
                beta[i, k] = S1[c]
        grid = lambda s: self._grid(c1[s])
        inp = dict(year=dict(C1={s: grid(s) for s in ('S12', 'S13', 'S16', 'S18')}))
        o = RX.r2(self.D, self.coins, inp, dict(value=beta, empty=em, known_at=ka)); res = dict(S01={c: (S1[c], code[c]) for c in self.coins}, S02={c: (S2[c], code[c]) for c in self.coins})
        for s in ('S03', 'S04'):
            res[s] = {}
            for i, c in enumerate(self.coins):
                e = int(o[s]['empty'][i, k]); res[s][c] = (None, RX._word(s, e)) if e else (float(o[s]['value'][i, k]), None)
        return res

    def _grid(self, vals):
        C = len(self.coins); v = np.full((C, 1440), np.nan); k = vals['k']
        for i, c in enumerate(self.coins):
            x = vals['who'].get(c)
            if x is not None:
                v[i, k] = float(x)
        return dict(value=v, empty=np.where(np.isfinite(v), 0, 1).astype(np.int8), known_at=np.zeros((C, 1440), np.int64), has=np.ones((C, 1440), bool), rows=self.coins)
