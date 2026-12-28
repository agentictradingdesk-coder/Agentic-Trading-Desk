"""test_rsscap_v1.py (live_inputs V0_14_9, LIVE4 3 Dec 2026: RAM of live processes must be stable): the memory cap.
C1 over LL_RSS_CAP_GB: a planned-downtime note is written and, once the next slot is written, step raises SystemExit 75 (WARM restart);
C2 under the cap: nothing; C3 a capped restart within 6 h: not again; C4 cap 0 = off; C5 (V0_14_10) the cap reads the physical footprint, not ps RSS. Fails on V0_14_8 (no cap). Mutants: --mutants.
USE: python3 -B test_rsscap_v1.py <code dir> [--mutants]"""
import importlib, os, shutil, sys, tempfile
CODE = sys.argv[1]; sys.path.insert(0, CODE)
NOW = 1796000000 * 10**9


class FakeSlots(object):
    def __init__(self): self.writes = []; self.paths = []; self.n = {}; self.seen = []
    def write(self, now_ns, mk, sync=True): self.writes.append(sync); return '/slot'
    def reap(self, block=False): return None


def mk_warm(W, d, cap, rss):
    w = W.Warm.__new__(W.Warm); w.dir = d; w.proc = 'main'; w.version = 'v'; w.say = lambda m: None; w.slots = FakeSlots(); w.parts = None
    w.lineage = '1'; w.next_ns = 0; w.nw = 5; w.slot_s = 60.0; w.prune_h = None; w.cap_gb = cap; w.cap_next = 0; w.cap_exit = False; w.relief_next = 0
    w.rss_gb = lambda: rss
    return w


def run(W):
    fails = []; d = tempfile.mkdtemp(prefix='t_cap_')
    try:
        if not hasattr(W.Warm, 'cap_check'): return ['no cap_check (V0_14_8)']
        if not hasattr(W, 'footprint_gb'): return ['no footprint_gb (V0_14_9 measured ps RSS)']
        g = W.footprint_gb(os.getpid())
        if not 0.001 < g < 4: fails.append('C5 footprint of this test process %r GB' % g)
        w = mk_warm(W, d, 8.0, 12.0)
        try: w.step(NOW, lambda: {}); fails.append('C1 no exit after the slot over the cap')
        except SystemExit as e:
            if e.code != 75: fails.append('C1 exit code %r' % e.code)
            if not w.slots.writes or w.slots.writes[-1] is not True: fails.append('C1 the slot before the exit was not written in-process')
        if not os.path.exists(os.path.join(d, 'cap_restart.txt')): fails.append('C1 no cap_restart.txt')
        if not os.path.isdir(os.path.join(d, 'downtime')) or not os.listdir(os.path.join(d, 'downtime')): fails.append('C1 no planned-downtime note')
        w2 = mk_warm(W, tempfile.mkdtemp(dir=d), 8.0, 5.0)
        try: w2.step(NOW, lambda: {})
        except SystemExit: fails.append('C2 exit under the cap')
        if w2.cap_exit: fails.append('C2 capped under the cap')
        w3 = mk_warm(W, d, 8.0, 12.0)
        try: w3.step(NOW + 3600 * 10**9, lambda: {})
        except SystemExit: fails.append('C3 a second capped restart within 6 h')
        w4 = mk_warm(W, tempfile.mkdtemp(dir=d), 0.0, 99.0)
        try: w4.step(NOW, lambda: {})
        except SystemExit: fails.append('C4 cap 0 still capped')
    finally:
        shutil.rmtree(d, ignore_errors=True)
    return fails


def mutants():
    ms = [("        if g <= self.cap_gb:\n            return False\n", ""), ("if now_ns / 1e9 - last < min_gap_s:", "if False:"),
          ("raise SystemExit(75)", "pass"), ("if self.cap_gb <= 0 or now_ns < self.cap_next or self.cap_exit:", "if now_ns < self.cap_next or self.cap_exit:")]
    src = open(os.path.join(CODE, 'll_warm_v1.py')).read(); k = 0
    for old, new in ms:
        assert old in src, old; t = tempfile.mkdtemp(prefix='t_capm_')
        for f in os.listdir(CODE):
            if f.endswith('.py'): shutil.copyfile(os.path.join(CODE, f), os.path.join(t, f))
        open(os.path.join(t, 'll_warm_v1.py'), 'w').write(src.replace(old, new, 1))
        sys.path.insert(0, t); sys.modules.pop('ll_warm_v1', None)
        try: r = bool(run(importlib.import_module('ll_warm_v1')))
        except BaseException: r = True
        k += r; print('MUTANT %s %s' % ('KILLED' if r else 'SURVIVED', (new or '(removed)')[:50])); sys.path.remove(t); sys.modules.pop('ll_warm_v1', None); shutil.rmtree(t, ignore_errors=True)
    return k, len(ms)


if __name__ == '__main__':
    import ll_warm_v1 as W
    f = run(W); print('RSS CAP TESTS %s %s' % ('PASS' if not f else 'FAIL', f))
    if f: sys.exit(1)
    if '--mutants' in sys.argv:
        k, n = mutants(); print('MUTANTS %d of %d killed' % (k, n))
        if k != n: sys.exit(1)
