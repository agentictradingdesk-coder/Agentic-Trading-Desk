"""db2_audit_v1/sitecustomize.py: THE INPUT MAP of day_build_v47 (edition 47 (I); E1R for the JUDGE, 7 Oct 2026, FOR E1R 11:34:41Z). PAPER F258.
On PYTHONPATH only when DB2_AUDIT_DIR is set (day_build_v47's envpfx). Each file a Python process opens under the prefixes
(DB2_AUDIT_PREFIXES, ':'-separated; by default /Volumes/ and /Users/) is logged once per process and way (r or w) as one line
'<DB2_MEMBER or ->\t<pid>\t<r|w>\t<path>' in DB2_AUDIT_DIR/open_<pid>.tsv, written at once (a forked child writes its own file).
It reads nothing, changes no open, and a failure of its own is silent: the process runs as without it."""
import os, sys, threading

_DIR = os.environ.get('DB2_AUDIT_DIR')
if _DIR:
    _PFX = tuple(p for p in (os.environ.get('DB2_AUDIT_PREFIXES') or '/Volumes/:/Users/').split(':') if p)
    _WFL = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC
    _st = {'pid': None, 'fh': None, 'seen': set()}
    _lock = threading.RLock()
    _busy = threading.local()

    def _hook(ev, args):
        if ev != 'open' or getattr(_busy, 'on', False):
            return
        try:
            p = args[0]
            if p is None or isinstance(p, int):
                return
            p = os.fsdecode(p)
            if not p.startswith('/'):
                p = os.path.join(os.getcwd(), p)
            if not p.startswith(_PFX):
                return
            fl = args[2] if len(args) > 2 and isinstance(args[2], int) else 0
            md = args[1] if len(args) > 1 and isinstance(args[1], str) else ''
            w = 'w' if (fl & _WFL) or any(c in md for c in 'wax+') else 'r'
            _busy.on = True
            with _lock:
                if _st['pid'] != os.getpid():
                    _st['pid'] = os.getpid(); _st['seen'] = set(); _st['fh'] = None
                k = (os.environ.get('DB2_MEMBER') or '-', w, p)
                if k in _st['seen']:
                    return
                _st['seen'].add(k)
                if _st['fh'] is None:
                    _st['fh'] = open(os.path.join(_DIR, 'open_%d.tsv' % os.getpid()), 'a', buffering=1)
                _st['fh'].write('%s\t%d\t%s\t%s\n' % (k[0], os.getpid(), w, p))
        except Exception:
            pass
        finally:
            _busy.on = False

    try:
        sys.addaudithook(_hook)
    except Exception:
        pass
