"""test_latestore_v164.py (live layer V1.6.4, LIVE4 4 Dec 2026: RAM of live processes must be stable; 4 Dec 14:26Z go).
On V1.6.3 the engine kept every LATE row as a Python dict (5,403,905 rows at 13:00Z on 4 Dec, ~2.3 GB, growing all day until the seal).
V1.6.4 keeps them in LateStore (fixed-type columns; rows of any other shape kept whole, in order).
L1 a fresh Engine's _late is a LateStore (fails on V1.6.3: a list)
L2 every row shape the engine writes (PRICE value, PRICE empty bin, PRICE hole, dropped PRICE/A1, A1 with reason, odd types) comes back
   equal, same keys, same key order, same value types, in the order appended; len() equal
L3 keep_from(d1) keeps exactly what V1.6.3's list comprehension keeps
L4 pickle round trip equal; the checkpoint form is builtin arrays only (len = rows, no engine class to unpickle: UI2's u2_livesnap
   reads it); a V1.6.3 checkpoint's list of dicts is taken by from_rows (restore)
L5 200,000 PRICE rows hold < 80 bytes a row (a list of dicts: > 300)
USE: python3 -B test_latestore_v164.py [<home dir>] (default: this home)"""
import os, pickle, random, sys, tracemalloc
HOME = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); sys.path.insert(0, os.path.join(HOME, 'code'))
fails = []
try:
    import livelayer_v1_engine_v17 as EN
except Exception as x:                                                    # the engine needs its tree on the path in units; the store does not
    EN = None; fails.append('import engine: %r' % (x,))
LS = getattr(EN, 'LateStore', None)
if LS is None:
    fails.append('L1 no LateStore in the engine (V1.6.3 keeps a list of dicts)')
else:
    BIN_US, A1_US = EN.BIN_US, EN.A1_US
    rnd = random.Random(7); coins = ['BTC', 'ETH', 'SOL', 'HYPE', '1000PEPE']; rows = []
    for i in range(20000):
        c = rnd.choice(coins); k = 598780000 + rnd.randrange(60000); kn = 1796342412380645 + i * 1000; r = rnd.random()
        if r < 0.80: rows.append(dict(code='PRICE', coin=c, k=k, v=(1796342397063000 + i, 1613.78 + rnd.random(), rnd.randrange(1, 50)), known_at_us=kn))
        elif r < 0.83: rows.append(dict(code='PRICE', coin=c, k=k, v=(None, None, 0), known_at_us=kn))                    # an empty bin (PRC.iface_value)
        elif r < 0.84: rows.append(dict(code='PRICE', coin=c, k=k, v=None, known_at_us=kn))
        elif r < 0.86: rows.append(dict(code='PRICE', coin=c, k=k, v=None, known_at_us=kn, hole=True))
        elif r < 0.88: rows.append(dict(code='PRICE', coin=c, k=k, v=None, known_at_us=kn, dropped=True))
        elif r < 0.90: rows.append(dict(code='A1', coin=c, k=k // 2, v=None, known_at_us=kn, dropped=True))
        elif r < 0.96: rows.append(dict(code=rnd.choice(['A1.S01', 'A1.S02']), coin=c, k=k // 2, v=rnd.choice([None, 1.5, 0.0]), known_at_us=kn, reason=rnd.choice(['', None, 'THIN'])))
        elif r < 0.98: rows.append(dict(code='PRICE', coin=c, k=k, v=(1796342397063000, 2, 3), known_at_us=kn))          # an int price: kept whole
        else: rows.append(dict(code='PRICE', coin=c, k=k, v=(1796342397063000, 1.0, 3, 9), known_at_us=kn))            # another shape: kept whole
    s = LS()
    for r in rows:
        s.append(dict(r))
    def same(a, b):
        return len(a) == len(b) and all(x == y and list(x) == list(y) and [type(v) for v in x.values()] == [type(v) for v in y.values()]
                                        and (type(x.get('v')) is not tuple or [type(t) for t in x['v']] == [type(t) for t in y['v']]) for x, y in zip(a, b))
    if not (len(s) == len(rows) and same(list(s), rows)):
        fails.append('L2 rows differ after the store')
    d1 = (598780000 + 30000) * BIN_US
    want = [r for r in rows if r['k'] * (BIN_US if r['code'] == 'PRICE' else A1_US) >= d1]
    s2 = LS.from_rows(rows); s2.keep_from(d1)
    if not same(list(s2), want):
        fails.append('L3 keep_from differs from the list rule')
    s3 = pickle.loads(pickle.dumps(s, protocol=4))
    if not same(list(s3), rows):
        fails.append('L4 pickle round trip differs')
    if not same(list(LS.from_rows(rows)), rows):
        fails.append('L4 from_rows differs')
    src = open(os.path.join(HOME, 'code', 'livelayer_v1_engine_v17.py')).read()
    for need in ("self._late = LateStore()", "self._late.keep_from(d1)", "st['_late'], st['_late_cols'] = self._late.state()",
                 "LateStore.from_state(st['_late'], lc) if lc is not None else LateStore.from_rows(st.get('_late') or [])"):
        if need not in src:
            fails.append('L1 engine does not use the store: %s' % need)
    f, cols = s.state()                                                   # L4: a checkpoint reader needs no engine class
    blob = pickle.dumps({'_late': f, '_late_cols': cols}, protocol=4)
    if b'livelayer' in blob or b'LateStore' in blob:
        fails.append('L4 the checkpoint form names a class of the engine')
    st = pickle.loads(blob)
    if len(st['_late']) != len(rows) or not same(list(LS.from_state(st['_late'], st['_late_cols'])), rows):
        fails.append('L4 from_state differs or len(_late) is not the row count')
    tracemalloc.start(); big = LS(); t0 = tracemalloc.get_traced_memory()[0]
    for i in range(200_000):
        big.append(dict(code='PRICE', coin=coins[i % 5], k=598780000 + i, v=(1796342397063000 + i, 1613.78 + i * 1e-6, 1 + i % 7), known_at_us=1796342412380645 + i))
    per = (tracemalloc.get_traced_memory()[0] - t0) / 2e5; tracemalloc.stop()
    if per >= 80:
        fails.append('L5 %.0f bytes a row' % per)
    print('L5 %.1f bytes a PRICE row' % per)
print('LATESTORE TESTS %s %s' % ('PASS' if not fails else 'FAIL', fails)); sys.exit(1 if fails else 0)
