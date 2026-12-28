"""L10 THE SIMPLE MOVE ALARM (BED, 15 Oct 2026, code c19; ... "we can quickly test the simple move alarm right?"). The baseline every smarter 'when to look' alarm
must beat. ONE definition; step RD6 carries the same class inline as it was run, and unit 64 proves the two fire alike.
MOVE15: fed (t, px) like the CUSUM (the engine's 20 s feed); fires LONG when the price is at least X above its LOWEST fed price of the last
15 min (SHORT: X below the HIGHEST); the window restarts at each fire, so a new fire needs a NEW move of X (as the CUSUM restarts its sum);
no quiet time (QUIET = 0). Returns [(side, 'CHANGE', S)] with S = that move (log). X = the setting min_move (e.g. 0.015 = 1.5%)."""
import collections, math

class Move15:
    W = 900.0; QUIET = 0.0
    def __init__(self, min_move=0.005, **kw):
        self.X = min_move; self.q = collections.deque(); self.last_fire = -1e18; self.last_move = 0.0
    def update(self, t, px):
        lp_ = math.log(px); q = self.q
        while q and q[0][0] < t - self.W: q.popleft()
        q.append((t, lp_))
        if t - self.last_fire < self.QUIET: return None
        up = lp_ - min(x[1] for x in q); dn = max(x[1] for x in q) - lp_
        if up >= self.X and up >= dn:
            self.last_fire = t; self.last_move = up; q.clear(); q.append((t, lp_)); return [('LONG', 'CHANGE', up)]
        if dn >= self.X:
            self.last_fire = t; self.last_move = dn; q.clear(); q.append((t, lp_)); return [('SHORT', 'CHANGE', dn)]
        return None
