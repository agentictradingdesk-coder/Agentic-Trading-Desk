"""l0h_trace_v4/usercustomize.py (LAYERS, 14 Oct 2026, PAPER F258): = l0h_trace_v2/usercustomize.py with ONE change: it loads
l0h_trace_v3/sitecustomize.py (the place of a path fixed: folder handles, PATH programs, the Popen's cwd; FAILURES_V7 136) in place of
l0h_trace_v1's. Loaded as usercustomize, so it runs also in a process whose sitecustomize is another one. On PYTHONPATH in place of
l0h_trace_v2 (never both). Its test: test_l0h_trace_v4.py --selftest."""
import os as _os
_F = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'l0h_trace_v3', 'sitecustomize.py')
if _os.environ.get('DB2_AUDIT_DIR'):
    try:
        with open(_F) as _f:
            _src = _f.read()
        exec(compile(_src, _F, 'exec'), {'__name__': 'l0h_trace_v3_as_usercustomize', '__file__': _F})
    except Exception:
        pass
