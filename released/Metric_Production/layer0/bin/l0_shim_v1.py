"""l0_shim_v1.py (Metric_Production / layer0 V1.0, LAYERS 30 Oct 2026): the pinned copies (drivers, the day check chain) name files of the
dev tree by its absolute path (their CODE constants, the register's driver and settings paths). They stay exact (their pins hold); in a
process of this home this shim maps, at import and at open, a path under a FORBID root (the dev tree; settings) that lies in testbed/value_audit/
to this home's copy (L0_FX = tree/, the same layout). Loaded by day_build (PATCHES_V1) and by the day check's command (-c boot)."""
import builtins, io, os, re, sys
import importlib.machinery as _IM

_RX = re.compile(r'(?:^|(?<=[\s,=:;]))/[^\s,=:;]*?(?=/testbed/value_audit/)')


def _l0m(v):
    fx = os.environ.get('L0_FX'); fb = [x for x in (os.environ.get('CTXG_FORBID') or '').split(':') if x]
    if not (isinstance(v, str) and fx and fb):
        return v
    def one(m):
        p = m.group(0)
        return fx if (not p.startswith(fx) and any(p == r or p.startswith(r + '/') for r in fb)) else p
    return _RX.sub(one, v)


def _hook(p):
    q = _l0m(p)
    if not isinstance(p, str) or q == p:
        raise ImportError(p)
    return _IM.FileFinder(q, (_IM.ExtensionFileLoader, _IM.EXTENSION_SUFFIXES), (_IM.SourceFileLoader, _IM.SOURCE_SUFFIXES), (_IM.SourcelessFileLoader, _IM.BYTECODE_SUFFIXES))


_o = builtins.open


def _open(f, *a, **k):
    return _o(_l0m(f) if isinstance(f, str) else f, *a, **k)


import importlib.util as _IU
_sffl = _IU.spec_from_file_location
_oc = io.open_code


def _sffl2(name, location=None, *a, **k):
    return _sffl(name, _l0m(location) if isinstance(location, str) else location, *a, **k)


def _oc2(p):
    return _oc(_l0m(p) if isinstance(p, str) else p)


if os.environ.get('L0_FX') and _hook not in sys.path_hooks:   # imports by sys.path, by an explicit file location, opens
    sys.path_hooks.insert(0, _hook); sys.path_importer_cache.clear(); builtins.open = io.open = _open
    _IU.spec_from_file_location = _sffl2; io.open_code = _oc2
