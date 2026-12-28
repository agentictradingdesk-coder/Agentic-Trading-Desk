"""bin/dcsite/sitecustomize.py (Daily_Build / daily_chain V1.0, LAYERS 31 Oct 2026): first on PYTHONPATH in every Python process of this
home (layer 0's l0site method): loads this home's shim (DC_SHIM: dev paths of the copies read as this home's tree), then the next
sitecustomize on sys.path (the home kit's isolation hook, bin/isolation), so a run still logs every open under FORBID."""
import importlib.util, os, sys

_s = os.environ.get('DC_SHIM')
if _s:
    exec(compile(open(_s).read(), _s, 'exec'), {'__name__': 'dc_shim_v1'})
_here = os.path.dirname(os.path.abspath(__file__))
for _d in list(sys.path):
    _f = os.path.join(_d or '.', 'sitecustomize.py')
    if _d and os.path.abspath(_d) != _here and os.path.isfile(_f):
        _sp = importlib.util.spec_from_file_location('_dc_next_sitecustomize', _f); _m = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_m)
        break
