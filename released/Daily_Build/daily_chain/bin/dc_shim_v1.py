"""dc_shim_v1.py (Daily_Build / daily_chain V1.0, LAYERS 31 Oct 2026; layer 0's method, Metric_Production/layer0 bin/l0_shim_v1.py): the chain's
copies (tree/) are exact, so every pin between them holds; they name each other and their templates by the dev tree's absolute paths
(FXM = .../TradingPlatform_repo/volat-agent/forensics, and the old tree .../TradingPlatform/volat-agent/forensics). In every Python process of
this home (bin/dcsite/sitecustomize.py loads this file when DC_TREE is set), a path under one of those two roots whose tree/<rel> exists is
read from this home's tree: opens (open, io.open, io.open_code), imports (sys.path entries, spec_from_file_location) and the existence
checks os.path.isfile and os.path.exists. Any other path (the data: notes, receipts, boards, the runner, the feed) is left as it is, so a
write never lands in the tree (the tree holds code only, read-only)."""
import builtins, io, os, sys
import importlib.machinery as _IM
import importlib.util as _IU

_TREE = os.environ.get('DC_TREE', '')
_ROOTS = ('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics', '${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics')
_isf, _ex = os.path.isfile, os.path.exists


def dcmap(p):
    """a dev path of a copy this home holds -> that copy; anything else unchanged"""
    if not (_TREE and isinstance(p, str) and p.startswith('${HOME_DIR}/dev/')):
        return p
    for r in _ROOTS:
        if p.startswith(r + '/'):
            q = os.path.join(_TREE, p[len(r) + 1:])
            return q if _ex(q) else p
    return p


def _hook(p):
    q = dcmap(p)
    if not isinstance(p, str) or q == p:
        raise ImportError(p)
    return _IM.FileFinder(q, (_IM.ExtensionFileLoader, _IM.EXTENSION_SUFFIXES), (_IM.SourceFileLoader, _IM.SOURCE_SUFFIXES), (_IM.SourcelessFileLoader, _IM.BYTECODE_SUFFIXES))


_o, _oc, _sffl = builtins.open, io.open_code, _IU.spec_from_file_location


def _open(f, *a, **k):
    return _o(dcmap(f) if isinstance(f, str) else f, *a, **k)


def _oc2(p):
    return _oc(dcmap(p) if isinstance(p, str) else p)


def _sffl2(name, location=None, *a, **k):
    return _sffl(name, dcmap(location) if isinstance(location, str) else location, *a, **k)


if _TREE and _hook not in sys.path_hooks:
    sys.path_hooks.insert(0, _hook); sys.path_importer_cache.clear()
    builtins.open = io.open = _open; io.open_code = _oc2; _IU.spec_from_file_location = _sffl2
    os.path.isfile = lambda p: _isf(dcmap(p) if isinstance(p, str) else p)
    os.path.exists = lambda p: _ex(dcmap(p) if isinstance(p, str) else p)
