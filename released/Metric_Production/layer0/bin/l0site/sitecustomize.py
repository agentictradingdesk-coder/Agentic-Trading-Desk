"""bin/l0site/sitecustomize.py (Metric_Production / layer0 V1.0, LAYERS 30 Oct 2026): first on PYTHONPATH in the processes the day check
starts (its spawned workers): loads this home's shim (L0_SHIM: dev-tree paths of the pinned copies read as this home's copies), then the next
sitecustomize on sys.path (the trace's db2_audit_v1), so the trace still logs every open."""
import importlib.util, os, sys

_s = os.environ.get('L0_SHIM')
if _s:
    exec(compile(open(_s).read(), _s, 'exec'), {'__name__': 'l0_shim_v1'})
_here = os.path.dirname(os.path.abspath(__file__))
for _d in list(sys.path):
    _f = os.path.join(_d or '.', 'sitecustomize.py')
    if _d and os.path.abspath(_d) != _here and os.path.isfile(_f):
        _sp = importlib.util.spec_from_file_location('_l0_next_sitecustomize', _f); _m = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_m)
        break
