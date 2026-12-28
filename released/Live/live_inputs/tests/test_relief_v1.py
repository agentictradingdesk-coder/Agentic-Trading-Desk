"""test_relief_v1.py (live_inputs V0_14_11, LIVE4 4 Dec 2026; the owner: Memory Used must not sit at 50 GB): ll_warm_v1.relieve hands freed
memory back to macOS. M1 after freeing ~1.5 GB of numpy arrays the process's reclaimable memory is large; after relieve() it is under 64 MB;
M2 Warm.step calls relieve at most once a minute. Fails on V0_14_10 (no relieve). Mutants: --mutants. USE: python3 -B test_relief_v1.py <code dir> [--mutants]"""
import importlib, os, shutil, subprocess, sys, tempfile
CODE = sys.argv[1]; sys.path.insert(0, CODE)


def reclaimable_mb():
    o = subprocess.run(['footprint', '-p', str(os.getpid())], capture_output=True, text=True).stdout
    t = [l for l in o.splitlines() if l.strip().endswith('TOTAL')][-1].split(); v, u = float(t[4]), t[5]
    return v * {'B': 1 / 2**20, 'KB': 1 / 1024, 'MB': 1, 'GB': 1024}[u]


def run(W):
    import numpy as np
    if not hasattr(W, 'relieve'): return ['no relieve (V0_14_10)']
    fails = []
    xs = [np.ones(2_000_000) * i for i in range(100)]; del xs
    before = reclaimable_mb(); W.relieve(); after = reclaimable_mb()
    if not (before > 256 and after < 64): fails.append('M1 reclaimable %.0f MB -> %.0f MB' % (before, after))
    n = [0]; W.relieve, real = (lambda: n.__setitem__(0, n[0] + 1)), W.relieve
    try:
        w = W.Warm.__new__(W.Warm); w.dir = tempfile.mkdtemp(prefix='t_rel_'); w.proc = 'x'; w.version = 'v'; w.say = lambda m: None
        w.slots = type('S', (), {'write': lambda *a, **k: None, 'reap': lambda *a, **k: None, 'paths': [], 'n': {}})(); w.parts = None
        w.lineage = '1'; w.next_ns = 10**30; w.nw = 5; w.slot_s = 60.0; w.prune_h = None; w.cap_gb = 0; w.cap_next = 0; w.cap_exit = False; w.relief_next = 0
        for k in range(5): w.step(1796000000 * 10**9 + k * 10**9, lambda: {})
        w.step(1796000000 * 10**9 + 61 * 10**9, lambda: {})
        if n[0] != 2: fails.append('M2 relieve calls %d in 61 s (want 2)' % n[0])
        shutil.rmtree(w.dir, ignore_errors=True)
    finally:
        W.relieve = real
    return fails


def mutants():
    ms = [("        return int(_LIBC[0].malloc_zone_pressure_relief(None, 0))", "        return 0"),
          ("            self.relief_next = now_ns + 60 * 10**9; relieve()", "            relieve()")]
    src = open(os.path.join(CODE, 'll_warm_v1.py')).read(); k = 0
    for old, new in ms:
        assert old in src, old; t = tempfile.mkdtemp(prefix='t_relm_')
        for f in os.listdir(CODE):
            if f.endswith('.py'): shutil.copyfile(os.path.join(CODE, f), os.path.join(t, f))
        open(os.path.join(t, 'll_warm_v1.py'), 'w').write(src.replace(old, new, 1))
        sys.path.insert(0, t); sys.modules.pop('ll_warm_v1', None)
        try: r = bool(run(importlib.import_module('ll_warm_v1')))
        except BaseException: r = True
        k += r; print('MUTANT %s %s' % ('KILLED' if r else 'SURVIVED', new[:50])); sys.path.remove(t); sys.modules.pop('ll_warm_v1', None); shutil.rmtree(t, ignore_errors=True)
    return k, len(ms)


if __name__ == '__main__':
    import ll_warm_v1 as W
    f = run(W); print('RELIEF TESTS %s %s' % ('PASS' if not f else 'FAIL', f))
    if f: sys.exit(1)
    if '--mutants' in sys.argv:
        k, n = mutants(); print('MUTANTS %d of %d killed' % (k, n))
        if k != n: sys.exit(1)
