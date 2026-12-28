"""test_retention_v1.py (live_inputs V0_14_7, LIVE4 3 Dec 2026; approves the retention rule): ll_warm_v1.prune_parts removes
what no start can read and keeps what a WARM start reads. Fails on V0_14_6 (no prune_parts). R1 dead lineage removed only once the current
one is 24 h old; R2 current day parts: today and yesterday kept, older removed; R3 hour parts: the last 60 h kept (main's C4 restore reads
52 h); R4 Warm.prune runs once an hour. Mutants: --mutants.  USE: python3 -B test_retention_v1.py <code dir> [--mutants]"""
import importlib, os, shutil, sys, tempfile, time
CODE = sys.argv[1]; sys.path.insert(0, CODE)
NOW = 1796000000 * 10**9          # 2026-12-01T... fixed clock


def mk(root, *parts):
    p = os.path.join(root, *parts); os.makedirs(p, exist_ok=True); open(os.path.join(p, 'x.pkl'), 'w').write('x'); return p


def run(W):
    fails = []; d = tempfile.mkdtemp(prefix='t_ret_')
    try:
        day = lambda k: time.strftime('%Y%m%d', time.gmtime(NOW / 1e9 - 86400 * k)); hour = lambda k: time.strftime('%Y%m%d%H', time.gmtime(NOW / 1e9 - 3600 * k))
        cur_young = str(NOW - 3600 * 10**9); cur_old = str(NOW - 2 * 86400 * 10**9)
        pd = os.path.join(d, 'coin_parts'); dead = mk(pd, 'run=1'); cur = mk(pd, 'run=%s' % cur_young)
        W.prune_parts(pd, cur_young, NOW)
        if not os.path.isdir(dead): fails.append('R1 dead lineage removed while the current one is 1 h old')
        cur2 = mk(pd, 'run=%s' % cur_old)
        for k in (0, 1, 2, 5): mk(cur2, 'day=%s' % day(k))
        for k in (1, 59, 61, 100): mk(cur2, 'hour=%s' % hour(k))
        W.prune_parts(pd, cur_old, NOW)
        if os.path.isdir(dead) or os.path.isdir(cur): fails.append('R1 dead lineages kept after 24 h')
        if not (os.path.isdir(os.path.join(cur2, 'day=%s' % day(0))) and os.path.isdir(os.path.join(cur2, 'day=%s' % day(1)))): fails.append('R2 today/yesterday removed')
        if os.path.isdir(os.path.join(cur2, 'day=%s' % day(2))) or os.path.isdir(os.path.join(cur2, 'day=%s' % day(5))): fails.append('R2 older day kept')
        if not (os.path.isdir(os.path.join(cur2, 'hour=%s' % hour(1))) and os.path.isdir(os.path.join(cur2, 'hour=%s' % hour(59)))): fails.append('R3 hour within 60 h removed')
        if os.path.isdir(os.path.join(cur2, 'hour=%s' % hour(61))) or os.path.isdir(os.path.join(cur2, 'hour=%s' % hour(100))): fails.append('R3 hour older than 60 h kept')
        w = W.Warm.__new__(W.Warm); w.parts = type('P', (), {'root': cur2})(); w.lineage = cur_old; w.prune_h = None
        mk(cur2, 'day=%s' % day(7)); a = w.prune(NOW); mk(cur2, 'day=%s' % day(8)); b = w.prune(NOW + 60 * 10**9)
        if not a or b: fails.append('R4 prune not once an hour (%d then %d)' % (len(a), len(b)))
    finally:
        shutil.rmtree(d, ignore_errors=True)
    return fails


def mutants():
    ms = [("if (k == 'day' and v < yday) or (k == 'hour' and v < hcut):", "if (k == 'day' and v <= yday) or (k == 'hour' and v < hcut):"),
          ("p != cur and cur_age_s >= dead_after_s", "p != cur"),
          ("keep_hours=60", "keep_hours=24"),
          ("        if self.parts is None or h == self.prune_h:", "        if self.parts is None:")]
    src = open(os.path.join(CODE, 'll_warm_v1.py')).read(); k = 0
    for old, new in ms:
        assert old in src, old
        d = tempfile.mkdtemp(prefix='t_retm_')
        for f in os.listdir(CODE):
            if f.endswith('.py'): shutil.copyfile(os.path.join(CODE, f), os.path.join(d, f))
        open(os.path.join(d, 'll_warm_v1.py'), 'w').write(src.replace(old, new))
        sys.path.insert(0, d); sys.modules.pop('ll_warm_v1', None); W2 = importlib.import_module('ll_warm_v1')
        killed = bool(run(W2)); k += killed; print('MUTANT %s %s' % ('KILLED' if killed else 'SURVIVED', new[:60]))
        sys.path.remove(d); sys.modules.pop('ll_warm_v1', None); shutil.rmtree(d, ignore_errors=True)
    return k, len(ms)


if __name__ == '__main__':
    import ll_warm_v1 as W
    f = run(W); print('RETENTION TESTS %s %s' % ('PASS' if not f else 'FAIL', f))
    if f: sys.exit(1)
    if '--mutants' in sys.argv:
        k, n = mutants(); print('MUTANTS %d of %d killed' % (k, n))
        if k != n: sys.exit(1)
