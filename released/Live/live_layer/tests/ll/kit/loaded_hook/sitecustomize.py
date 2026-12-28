"""tests/ll/kit/loaded_hook/sitecustomize.py (Live/live_layer V1.2, LIVE4 helper 31 Oct 2026): the CHILD half of the scenario's module
guard (DESIGN 5.1 'Module guard', MAP s3 risk). equality_scenario_v1.py puts this folder first on PYTHONPATH of the processes the
service starts (the seal child `python -B <entry> --seal ...`, the bands' table child `python -B livelayer_v1_band_v1.py build ...`);
Python loads it at start-up. When LL_LOADED_DIR is set it:
  - at exit writes LL_LOADED_DIR/LOADED_<role>.tsv: every module with a file, its os.path.abspath(__file__) relative to LL_LOADED_HOME
    and the file's sha16 (role: seal_child, band_child or other; a second process of a role adds _2, _3);
  - when LL_FIXED_TIME_NS is set, makes time.time and time.time_ns of that process return that instant (the seal child prints its
    elapsed seconds on its SEALED line: a planted clock makes the line the same in every run; DESIGN 5.1 'Fixed clocks');
  - then runs the next sitecustomize.py on PYTHONPATH (the home's isolation hook in `units`), so isolation is still proven.
A forked checkpoint child leaves by os._exit and writes nothing (it imports nothing either: the fork copies the parent)."""
import os
import sys

_DIR = os.environ.get('LL_LOADED_DIR')
if _DIR:
    import atexit
    import hashlib

    if os.environ.get('LL_FIXED_TIME_NS'):
        import time as _time
        _NOW = int(os.environ['LL_FIXED_TIME_NS'])
        _time.time = lambda: _NOW / 1e9
        _time.time_ns = lambda: _NOW

    def _role():
        a = sys.argv
        if '--seal' in a:
            return 'seal_child'
        if len(a) > 1 and a[1] == 'build' and a[0].endswith('livelayer_v1_band_v1.py'):
            return 'band_child'
        if len(a) > 1 and a[1] == 'build' and a[0].endswith('ll_l4_bandtable.py'):      # V1.4: the own band table child
            return 'own_table_child'
        return 'other'

    def _write():
        home = os.path.realpath(os.environ.get('LL_LOADED_HOME', '/'))
        rows = []
        main = [('__main__', sys.argv[0])] if sys.argv and sys.argv[0] else []      # at exit __main__ has no __file__ any more
        for name, f in main + [(n, getattr(m, '__file__', None)) for n, m in sorted(list(sys.modules.items())) if n != '__main__']:
            if not f or not os.path.isfile(f):
                continue
            p = os.path.abspath(f)
            if not os.path.realpath(p).startswith(home + os.sep):
                continue
            with open(p, 'rb') as fh:
                s = hashlib.sha256(fh.read()).hexdigest()[:16]
            rows.append('%s\t%s\t%s' % (name, os.path.relpath(os.path.realpath(p), home), s))
        base = os.path.join(_DIR, 'LOADED_%s' % _role()); p = base + '.tsv'; k = 1
        while os.path.exists(p):
            k += 1; p = '%s_%d.tsv' % (base, k)
        with open(p, 'x') as fh:
            fh.write('module\tfile\tsha16\n' + ''.join(r + '\n' for r in rows))

    atexit.register(_write)

    _me = os.path.dirname(os.path.abspath(__file__))
    for _d in os.environ.get('PYTHONPATH', '').split(os.pathsep):
        _q = os.path.join(_d, 'sitecustomize.py')
        if _d and os.path.abspath(_d) != _me and os.path.isfile(_q):
            with open(_q) as _fh:
                exec(compile(_fh.read(), _q, 'exec'), {'__name__': 'sitecustomize_next', '__file__': _q})
            break
