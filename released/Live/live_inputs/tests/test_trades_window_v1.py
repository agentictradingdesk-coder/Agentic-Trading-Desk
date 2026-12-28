"""test_trades_window_v1.py (Live/live_inputs, LIVE4 3 Nov 2026): main's trades window as arrays (V0_12_5) gives the very rows, in the very order, of the sorted tuple list it replaces, tick after tick, with late rows, ties and an empty coin. Planted, seeded.
python3 -B test_trades_window_v1.py"""
import random, numpy as np
W = 60_000_000
def old(lst, u):
    T = sorted(lst); j = 0; lim = u - 2 * W
    while j < len(T) - 1 and T[j + 1][0] < lim:
        j += 1
    return T[j:]
def new(o, add, u):
    lim = u - 2 * W
    if add:   # as main: chunks of 1 s reads, sorted, appended when all later, else the whole window sorted
        chunks = [add[i:i + 7] for i in range(0, len(add), 7)]
        ch = [tuple(np.array([x[i] for x in c], t_) for i, t_ in enumerate(('int64', 'int64', 'int64', 'float64', 'int64'))) for c in chunks]
        nw = tuple(np.concatenate([x[i] for x in ch]) for i in range(5)); nw = tuple(x[np.lexsort((nw[4], nw[3], nw[2], nw[1], nw[0]))] for x in nw)
        if o is None or not len(o[0]) or not len(nw[0]) or nw[0][0] > o[0][-1]:
            o = nw if o is None else tuple(np.concatenate([o[i], nw[i]]) for i in range(5))
        else:
            o = tuple(np.concatenate([o[i], nw[i]]) for i in range(5)); o = tuple(x[np.lexsort((o[4], o[3], o[2], o[1], o[0]))] for x in o)
    if o is None:
        o = tuple(np.zeros(0, t_) for t_ in ('int64', 'int64', 'int64', 'float64', 'int64'))
    n = len(o[0]); j = max(min(int(np.searchsorted(o[0], lim, 'left')), n) - 1, 0) if n else 0
    return tuple(x[j:] for x in o)
rnd = random.Random(7); keep = []; o = None; u = 10 * W; checks = 0
for tick in range(40):
    add = []
    for _ in range(rnd.choice([0, 0, 5, 50, 300])):
        t = u - rnd.randint(0, 90_000_000) * (rnd.random() < 0.5) - (rnd.random() < 0.1) * 200_000_000     # late rows, some before the window
        px = rnd.choice([1.5, 2.25, 3.0]); add.append((t, rnd.randint(1, 30), t + rnd.randint(0, 5000), px, int(px * 10 ** 10)))
    if add and rnd.random() < 0.3:
        add += add[:3]                                                                # exact repeats (ties on every key)
    keep = old(keep + add, u); o = new(o, add, u)
    got = list(zip(*(x.tolist() for x in o))) if len(o[0]) else []
    assert got == [tuple(x) for x in keep], ('tick', tick, len(got), len(keep))
    checks += 1; u += W
print('TRADES WINDOW PASS %d ticks equal' % checks)
