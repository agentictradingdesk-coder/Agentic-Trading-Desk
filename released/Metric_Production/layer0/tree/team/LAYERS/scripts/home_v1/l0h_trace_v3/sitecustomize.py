"""l0h_trace_v3/sitecustomize.py (LAYERS, 14 Oct 2026, PAPER F258): = l0h_trace_v1/sitecustomize.py (5d7fdab8272fd5b2) with THE PLACE OF A PATH
FIXED (FAILURES_V7 row 136, notes/EDGE_CASE_TRACE_V1.md; job 12175: 88 removals by shutil.rmtree and 3 PATH programs were placed in the working
folder). The same events, files and 4 columns ('<DB2_MEMBER or ->\t<pid>\t<way>\t<path>' in DB2_AUDIT_DIR/open_<pid>.tsv), so the same readers work.
Three changes, nothing else:
  (1) A FOLDER HANDLE: os.remove/os.unlink, os.rmdir (dir_fd = argument 1), os.mkdir (argument 2), os.symlink (argument 2), os.rename/os.replace
      and os.link (dst_dir_fd = argument 3): a relative path with a handle is placed under the handle's folder (macOS fcntl F_GETPATH; Linux
      /proc/self/fd). A handle that cannot be read gives the path 'FD?/<name>' written WITHOUT the prefix filter (year_isolation_v3: UNPLACED, a fault).
  (2) A PROGRAM'S NAME (way p, subprocess.Popen): a first argument without '/' is a program found by the PATH (shutil.which with the PATH of the
      Popen's env, else of this process); placed there, not in the working folder. Not found: left out (nothing on the disk is touched by a name).
  (3) THE POPEN'S SCRIPT AND cwd: the script is the first argument after the program that ends .py (v1 read only the second: 'python3 -B x.py'
      was missed); a relative one is placed under the Popen's cwd when one is given.
  way r / w   a file opened to read / to write          way d   a folder made (os.mkdir)
  way l       a link made (the new link's path)         way m   a rename's new path (os.rename, os.replace)
  way x       a path removed (os.remove, os.unlink, os.rmdir)    way c   shutil's copy target    way p   a program started
On PYTHONPATH only when DB2_AUDIT_DIR is set (through l0h_trace_v4/usercustomize.py). It reads nothing, changes nothing, and a failure of its own is
silent: the process runs as without it. Known limit: os.open(name, dir_fd=fd) (rmtree's own folder reads) has no handle in its
audit event, so such a READ is placed in the working folder; reads decide only the 2026-roots check, and rmtree reads only what it removes."""
import os, sys, threading

_DIR = os.environ.get('DB2_AUDIT_DIR')
if _DIR:
    _PFX = tuple(p for p in (os.environ.get('DB2_AUDIT_PREFIXES') or '/Volumes/:/Users/').split(':') if p)
    _WFL = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC
    _st = {'pid': None, 'fh': None, 'seen': set()}
    _lock = threading.RLock()
    _busy = threading.local()
    # event: (way, index of the path, index of its folder handle or None)
    _WAYS = {'os.mkdir': ('d', 0, 2), 'os.symlink': ('l', 1, 2), 'os.rename': ('m', 1, 3), 'os.replace': ('m', 1, 3), 'os.remove': ('x', 0, 1),
             'os.unlink': ('x', 0, 1), 'os.rmdir': ('x', 0, 1), 'shutil.copyfile': ('c', 1, None), 'os.link': ('l', 1, 3)}

    def _fdpath(fd):
        """the folder of a handle, or None"""
        try:
            import fcntl
            if hasattr(fcntl, 'F_GETPATH'):
                b = fcntl.fcntl(fd, fcntl.F_GETPATH, bytes(1024))                         # MAXPATHLEN; Python's fcntl takes at most 1024 bytes (1025 raised: job 12181's units)
                p = os.fsdecode(b.split(b'\0', 1)[0])
                return p if p.startswith('/') else None
        except Exception:
            pass
        try:
            p = os.readlink('/proc/self/fd/%d' % fd)
            return p if p.startswith('/') else None
        except Exception:
            return None

    def _write(k):
        with _lock:
            if _st['pid'] != os.getpid():
                _st['pid'] = os.getpid(); _st['seen'] = set(); _st['fh'] = None
            if k in _st['seen']:
                return
            _st['seen'].add(k)
            if _st['fh'] is None:
                _st['fh'] = open(os.path.join(_DIR, 'open_%d.tsv' % os.getpid()), 'a', buffering=1)
            _st['fh'].write('%s\t%d\t%s\t%s\n' % (k[0], os.getpid(), k[1], k[2]))

    def _put(w, p, fd=None, base=None):
        if p is None or isinstance(p, int):
            return
        p = os.fsdecode(p)
        if not p.startswith('/'):
            if isinstance(fd, int) and fd >= 0:                                             # (1)
                d = _fdpath(fd)
                if d is None:
                    _write((os.environ.get('DB2_MEMBER') or '-', w, 'FD?/' + p))
                    return
                p = os.path.join(d, p)
            else:
                p = os.path.join(base if isinstance(base, str) and base.startswith('/') else os.getcwd(), p)   # (3) the Popen's cwd
        if not p.startswith(_PFX):
            return
        _write((os.environ.get('DB2_MEMBER') or '-', w, p))

    def _prog(x, env):
        """(2) a program's name: by the PATH when it has no '/'"""
        if x is None or isinstance(x, int):
            return None
        x = os.fsdecode(x)
        if '/' in x:
            return x
        try:
            import shutil
            pth = None
            if isinstance(env, dict):
                pth = env.get('PATH') or env.get(b'PATH')
                pth = os.fsdecode(pth) if pth is not None else None
            return shutil.which(x, path=pth if pth is not None else os.environ.get('PATH'))
        except Exception:
            return None

    def _hook(ev, args):
        if getattr(_busy, 'on', False):
            return
        try:
            if ev == 'open':
                fl = args[2] if len(args) > 2 and isinstance(args[2], int) else 0
                md = args[1] if len(args) > 1 and isinstance(args[1], str) else ''
                w = 'w' if (fl & _WFL) or any(c in md for c in 'wax+') else 'r'
                _busy.on = True; _put(w, args[0])
            elif ev in _WAYS:
                w, i, j = _WAYS[ev]; _busy.on = True
                _put(w, args[i] if len(args) > i else None, args[j] if (j is not None and len(args) > j) else None)
            elif ev == 'subprocess.Popen':
                a = args[1] if len(args) > 1 else None
                cwd = args[2] if len(args) > 2 else None
                cwd = os.fsdecode(cwd) if isinstance(cwd, (str, bytes)) else None
                env = args[3] if len(args) > 3 else None
                x = a[0] if isinstance(a, (list, tuple)) and a else (a if isinstance(a, (str, bytes)) else args[0])
                exe = args[0] if len(args) > 0 and isinstance(args[0], (str, bytes)) else None
                _busy.on = True
                q = _prog(exe if exe is not None else x, env)
                if q is not None:
                    _put('p', q, base=cwd)
                if isinstance(a, (list, tuple)):                                            # (3) the script: the first argument ending .py
                    for y in a[1:]:
                        if isinstance(y, (str, bytes)) and os.fsdecode(y).endswith('.py') and not os.fsdecode(y).startswith('-'):
                            _put('p', y, base=cwd); break
            elif ev == 'os.exec':
                _busy.on = True
                q = _prog(args[0] if args else None, args[2] if len(args) > 2 else None)
                if q is not None:
                    _put('p', q)
        except Exception:
            pass
        finally:
            _busy.on = False

    try:
        sys.addaudithook(_hook)
    except Exception:
        pass
