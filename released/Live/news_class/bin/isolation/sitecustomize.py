"""home_kit isolation hook (home_kit V1.0, STRATEGY 30 Oct 2026; TEST, NOT REVIEWED; first built for ctx_grade V1.0, whose names it
keeps: CTXG_*). Source: team/RESEARCH/tools/home_kit/isolation/sitecustomize.py; every tool home holds an exact copy at
bin/isolation/sitecustomize.py. Python loads this file at start-up in every process of a run (the tool's entry script puts
bin/isolation first on PYTHONPATH and sets CTXG_ISOLATE=1), the spawned workers included. A Python audit hook then writes one line to
CTXG_ISOLATION_LOG for every file opened under a CTXG_FORBID root (the dev trees) that is not under a CTXG_ALLOW root (the tool's home,
the interpreter, the files the settings name). Imports are opens, so a module taken from the dev tree is caught too. Nothing else
changes: the hook only writes when it sees such an open. The entry script reads the log at the end (empty = ISOLATION OK)."""
import os
import sys

if os.environ.get('CTXG_ISOLATE') == '1':
    import site
    import sysconfig

    def _roots(var):
        return [os.path.realpath(p) for p in os.environ.get(var, '').split(':') if p]

    _FORBID = _roots('CTXG_FORBID')
    _ALLOW = _roots('CTXG_ALLOW')
    for _p in [sys.prefix, sys.base_prefix, sys.exec_prefix] + [sysconfig.get_paths()[k] for k in ('stdlib', 'platstdlib', 'purelib', 'platlib')]:
        _ALLOW.append(os.path.realpath(_p))
    try:
        _ALLOW += [os.path.realpath(p) for p in site.getsitepackages()]
    except Exception:
        pass
    _LOG = os.environ.get('CTXG_ISOLATION_LOG', '')
    _BUSY = []

    def _under(p, roots):
        return any(p == r or p.startswith(r + os.sep) for r in roots)

    def _hook(event, args):
        if event != 'open' or _BUSY or not args or not isinstance(args[0], (str, bytes, os.PathLike)):
            return
        _BUSY.append(1)
        try:
            p = os.path.realpath(os.path.abspath(os.fsdecode(args[0])))
            if _under(p, _FORBID) and not _under(p, _ALLOW):
                with open(_LOG, 'a') as fh:
                    fh.write('OPEN\t%d\t%s\t%s\n' % (os.getpid(), os.path.basename(sys.argv[0]) if sys.argv else '?', p))
        except Exception:
            pass
        finally:
            _BUSY.pop()

    if _FORBID and _LOG:
        sys.addaudithook(_hook)
