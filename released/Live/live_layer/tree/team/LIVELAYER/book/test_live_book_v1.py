"""test_live_book_v1.py (BUILD1, 23 Oct 2026; README P1 and P3). THE LIVE BOOK = LIVE4's sealed-day book (read_book25), on a real sealed day:
  P1 the depth and depthSnapshot rows of each coin replayed in the order they were RECEIVED (recv_wall_ns) into LiveBooks: at every u that
     both give a book, the top 25 bids and asks are equal (all 50 levels); rows only one side gives are counted and named (the buffer's
     replay after a snapshot that the sealed reader places earlier, by its u)
  P3 cost of the replay: rows a second, the books' memory, printed
  planted (seconds): a buffered start replays after the snapshot; a broken chain buffers until the next snapshot; a stale row is 'old'
  MUTANT (--mutant no_buffer): depth rows before the snapshot are dropped instead of buffered: the planted replay check must FAIL
USE: python3 -B test_live_book_v1.py [DAY] [SYM,SYM] [--mutant no_buffer]   (default 22 Oct 2026, its 8 coins with snapshots)"""
import collections, os, sys, time, tracemalloc
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import live_book_v1 as LB
FB = LB.FB
import feed_v2_read as RD
ROOT = os.environ.get('LIVELAYER_FEED_ROOT', '')
res = []
LV = [x + y for x in ('b_', 'a_') for y in ('px_m', 'px_e', 'q_m', 'q_e')]


def ok(n, c, t=''):
    res.append(bool(c)); print('%s %s %s' % (n, 'PASS' if c else 'FAIL', t), flush=True)


def lv(b, a):
    """a planted row's level columns: b and a = [(px_m, px_e, q_m, q_e)]"""
    r = {}
    for side, xs in (('b_', b), ('a_', a)):
        for i, f in enumerate(('px_m', 'px_e', 'q_m', 'q_e')):
            r[side + f] = [x[i] for x in xs]
    return r


def planted(mutant):
    L = LB.LiveBooks(levels=2)
    if mutant == 'no_buffer':
        L._buffer = lambda sym, d: L.counts.__setitem__('dropped', L.counts['dropped'] + 1)
    snap = dict(lastUpdateId=10, recv_wall_ns=500, **lv([(100, 0, 1, 0), (99, 0, 1, 0)], [(101, 0, 1, 0), (102, 0, 1, 0)]))
    d = lambda U, u, pu, b, a, t: dict(U=U, u=u, pu=pu, T=t, E=t, recv_wall_ns=t, **lv(b, a))
    r1 = L.on_depth('X', d(9, 11, 8, [(100, 0, 5, 0)], [], 100))                # before the snapshot: buffered
    out = L.on_snapshot('X', snap)                                             # replays it: bid 100 qty 5
    good1 = r1 is None and len(out) == 1 and out[0]['bids'][0] == (100, 0, 5, 0) and out[0]['known_ns'] == 500
    r2 = L.on_depth('X', d(13, 14, 13, [(98, 0, 1, 0)], [], 600))             # pu 13 != last u 11: the chain breaks
    r3 = L.on_depth('X', d(15, 16, 14, [], [], 700))                           # no book: buffered
    good2 = r2 is None and r3 is None and L.counts['chain_breaks'] == 1 and L.top('X') is None
    s2 = dict(lastUpdateId=15, recv_wall_ns=800, **lv([(97, 0, 2, 0)], [(103, 0, 2, 0)]))
    out2 = L.on_snapshot('X', s2)                                              # replays u 14 (old) and u 16 (bridges 15)
    good3 = len(out2) == 1 and out2[0]['u'] == 16 and L.counts['older_than_snapshot'] >= 1
    return good1 and good2 and good3, dict(L.counts)


HOURS = 1.0                                                                # the window from each coin's first snapshot (the full day is 23 Oct's proof)


def real(day, syms):
    tot = dict(equal=0, differ=0, live_only=0, sealed_only=0); per = {}; t_live = 0.0; nrows = 0; diffs = []
    tracemalloc.start(); L = LB.LiveBooks(25)
    for sym in syms:
        import pyarrow.compute as pc
        s = RD.read_sealed(ROOT, day, 'depthSnapshot', coins=[sym], columns=['lastUpdateId', 'recv_wall_ns'] + LV)
        dd = RD.read_sealed(ROOT, day, 'depth', coins=[sym], columns=['T', 'E', 'U', 'u', 'pu', 'recv_wall_ns'] + LV)
        t0 = min(s.column('recv_wall_ns').to_pylist()); t1 = t0 + int(HOURS * 3600e9)
        dd = dd.filter(pc.less_equal(dd['recv_wall_ns'], t1)); s = s.filter(pc.less_equal(s['recv_wall_ns'], t1))
        umax = max(dd.column('u').to_pylist())
        sealed = {}
        for r in FB.iter_book25(ROOT, day, sym):                             # LIVE4's reader, the whole day, streamed: keep a fingerprint
            if r['u'] > umax:
                break
            sealed[r['u']] = hash((tuple(r['bids']), tuple(r['asks'])))
        ev = [(r['recv_wall_ns'], 0, r) for r in s.to_pylist()] + [(r['recv_wall_ns'], 1, r) for r in dd.to_pylist()]
        ev.sort(key=lambda x: (x[0], x[1]))
        live = {}; a = time.perf_counter()
        for _, kind, r in ev:
            outs = L.on_snapshot(sym, r) if kind == 0 else [L.on_depth(sym, r)]
            for o in outs:
                if o is not None:
                    live[o['u']] = hash((tuple(o['bids']), tuple(o['asks'])))
        t_live += time.perf_counter() - a; nrows += len(ev)
        both = live.keys() & sealed.keys()
        eq = sum(1 for u in both if live[u] == sealed[u]); df = [u for u in both if live[u] != sealed[u]]
        per[sym] = (len(both), eq, len(live.keys() - sealed.keys()), len(sealed.keys() - live.keys()))
        tot['equal'] += eq; tot['differ'] += len(df); tot['live_only'] += per[sym][2]; tot['sealed_only'] += per[sym][3]
        diffs += [(sym, u) for u in df[:2]]
    cur, peak = tracemalloc.get_traced_memory(); tracemalloc.stop()
    return tot, per, diffs, nrows / max(t_live, 1e-9), peak / 1e6, dict(L.counts)


def main(day, syms, mutant=None):
    g, c = planted(mutant)
    ok('PLANT', g, 'buffered start replayed, broken chain buffered, stale row old: %s' % c)
    if mutant:
        return 0 if all(res) else 1
    tot, per, diffs, rate, peak, counts = real(day, syms)
    for s in syms:
        print('  %s joined %d equal %d live-only %d sealed-only %d' % ((s,) + per[s]))
    ok('P1', tot['differ'] == 0 and tot['equal'] > 10000, 'day %s, %d coins: %s (diffs %s); counts %s' % (day, len(syms), tot, diffs[:4], counts))
    print('P3 replay %.0f rows/s, peak traced memory %.1f MB (all %d books held)' % (rate, peak, len(syms)))
    print('LIVEBOOK ALL %s: %d of %d PASS' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
    return 0 if all(res) else 1


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    m = sys.argv[sys.argv.index('--mutant') + 1] if '--mutant' in sys.argv else None
    if m:
        args = [a for a in args if a != m]
    day = args[0] if args else '20261022'
    syms = args[1].split(',') if len(args) > 1 else ['BTCUSDT']
    rc = main(day, syms, m)
    if m:
        print('MUTANT %s %s' % (m, 'CAUGHT' if rc else 'MISSED')); sys.exit(0 if rc else 1)
    sys.exit(rc)
