#!/usr/bin/env python3
"""drive_db2_ruled_v1.py (DB2, the JUDGE lane, 5 Oct 2026). PAPER F258. Runs one of FID's fire producer drivers for ANY day D whose count of
CUSUM EXHAUSTION fires is RULED in a register (registers/RULED_FIRES_V<n>.tsv, given with its sha16): the driver's own dict of ruled counts
(RULED_FIRES or RULED: 20260917 213 and 20260720 115 only) gets D's ruled count; nothing else changes. The driver is not copied: it is loaded
from its own folder, its sha16 checked, so its paths, packs and side files are the ones FID proved. A day with no RULED row is left as it
was (the driver stops: 'ruled None'); a dict that already holds D with another count stops here.
  python3 drive_db2_ruled_v1.py <register> <sha16> main <driver> <sha16> <dict> -- <driver argv>
      the driver defines main(): loaded as a module (its __main__ block not run), <dict>[D] set, sys.argv = [driver] + argv, main()
  python3 drive_db2_ruled_v1.py <register> <sha16> module <module> <sha16> <dict> <driver> <sha16> -- <driver argv>
      the dict is in a module the driver imports (sh1_common_fid_v2.RULED_FIRES for the 5 shapes): that module imported from its folder,
      <dict>[D] set, then the driver run as __main__ (runpy) with its argv: its import finds the same module object.
D is the first argument of the driver's argv made of 8 digits."""
import hashlib, importlib.util, os, runpy, sys


def sha16(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def ruled(reg, D):
    n = None
    for l in open(reg).read().splitlines():
        f = l.split('\t')
        if l.startswith('#') or len(f) < 3 or f[0] != D:
            continue
        if f[2] == 'RULED':
            if n is not None:
                sys.exit('STOP: two RULED rows for %s in %s' % (D, reg))
            n = int(f[1])
    return n


def load(path):
    name = os.path.splitext(os.path.basename(path))[0]
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def main():
    a = sys.argv[1:]
    if '--' not in a:
        sys.exit(__doc__)
    k = a.index('--'); head, argv = a[:k], a[k + 1:]
    reg, reg_sha, how = head[0], head[1], head[2]
    if how == 'main':
        tgt, tsha, var = head[3], head[4], head[5]; drv, dsha = tgt, tsha
    elif how == 'module':
        tgt, tsha, var, drv, dsha = head[3], head[4], head[5], head[6], head[7]
    else:
        sys.exit('STOP: how is main or module, not %s' % how)
    for p, h in ((reg, reg_sha), (tgt, tsha), (drv, dsha)):
        if sha16(p) != h:
            sys.exit('STOP: %s is %s, not %s' % (p, sha16(p), h))
    days = [x for x in argv if len(x) == 8 and x.isdigit()]
    if not days:
        sys.exit('STOP: no day in the driver argv %s' % argv)
    D = days[0]; n = ruled(reg, D)
    sys.path.insert(0, os.path.dirname(os.path.abspath(tgt)))
    m = load(tgt); d = getattr(m, var)
    if D in d and n is not None and d[D] != n:
        sys.exit('STOP: %s.%s holds %s for %s, the register %s' % (m.__name__, var, d[D], D, n))
    if n is not None:
        d[D] = n
    print('RULED %s: %s CUSUM EXHAUSTION fires from %s (%s); %s.%s = %s; driver %s %s; argv %s' % (
        D, n if n is not None else 'NONE (no RULED row: the driver decides, it stops)', reg, reg_sha, m.__name__, var, dict(d), drv, dsha,
        ' '.join(argv)), flush=True)
    sys.argv = [drv] + argv
    if how == 'main':
        m.main()
    else:
        sys.path.insert(0, os.path.dirname(os.path.abspath(drv)))
        runpy.run_path(drv, run_name='__main__')


if __name__ == '__main__':
    main()
