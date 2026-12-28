"""lw_l2_readers.py (Live/live_watch V1.1, layer L2): READ ONLY. Each function reads one thing as it is stored and returns it with its
source; nothing is judged here (the levels are lw_l3_rules). Three kinds of reader:
  - parsers of command outputs (launchctl list, launchctl print, ps, ps -E, lsof -Fn): text in, values out (so tests plant the text);
  - the path reader path_forms: a path as written (made absolute against its base, normalised, the macOS data-volume prefix taken
    off) and as it really is (os.path.realpath of the text as written: links followed component by component, a missing leaf
    under its real parent): both forms are judged (review R1 M1, R2-A2);
  - readers of the live stores: an export's newest row, the stale rows of the last minutes, the newest TICK line, the newest sealed
    hour, a file's age, the newest STATUS line; they read file tails only (seek), never a whole export.
Sources of command output: LiveSource runs the commands (launchctl, ps, lsof -b -w; read only, each with a time limit and the run's
budget); DirSource reads the same outputs from a folder or from a RAW.txt bundle written by an earlier run."""
import json
import os
import re
import subprocess
import time

PRINT_KEYS = ('pid', 'runs', 'last exit code', 'state', 'working directory', 'stdout path', 'stderr path', 'program')
SETTINGS_EXT = ('.json', '.env')
TAIL_BYTES = 262144
EXPORT_COLUMNS = ('code', 'coin', 'as_of_us', 'known_at_us', 'value', 'stale', 'side', 'setting')   # the live export contract
# (the header of the live layer's export_<HH>.tsv, contract_version 1); live_inputs' hourly files carry the same columns without it
SPLIT = re.compile(r'[:,;]+')
STRIP = '"\'()[]{}<>'
ENV_PAIR = re.compile(r'^([A-Za-z_][A-Za-z0-9_]*)=(.*)$')
RAW_HEAD = re.compile(r'^=== (\S+) ===$')


# ---------------------------------------------------------------- command outputs (parsers)
def parse_list(text):
    """launchctl list -> [(pid or None, last status text, label)], the header line skipped"""
    out = []
    for line in text.splitlines():
        f = line.split('\t')
        if len(f) != 3 or f[0] == 'PID':
            continue
        out.append((int(f[0]) if f[0].strip().isdigit() else None, f[1].strip(), f[2].strip()))
    return out


def parse_print(text):
    """launchctl print <domain>/<label> -> {pid, runs, last exit code, state, working directory, stdout path, stderr path, program,
    arguments: [..], environment: [(KEY, value)]}; the service's own lines are the ones indented by exactly one tab (deeper lines
    belong to nested blocks; of the environment blocks only the plist's own 'environment', not 'inherited' or 'default').
    {} when the service is not loaded (no 'state =' line)."""
    out, block, args, env = {}, None, [], []
    for line in text.splitlines():
        if block:
            if line.strip() == '}':
                block = None
            elif block == 'arguments':
                args.append(line.strip())
            else:
                k, sep, v = line.strip().partition(' => ')
                if sep:
                    env.append((k, v))
            continue
        if not line.startswith('\t') or line.startswith('\t\t'):
            continue
        k, sep, v = line.strip().partition(' = ')
        if not sep:
            continue
        if k in ('arguments', 'environment') and v.strip() == '{':
            block = k
            continue
        if k in PRINT_KEYS and k not in out:
            out[k] = v.strip()
    if 'state' not in out:
        return {}
    if args:
        out['arguments'] = args
    if env:
        out['environment'] = env
    return out


def parse_lsof(text):
    """lsof -Fn output -> [(fd, name)] for every name that is a path (starts with '/'); sockets, pipes and devices without a path
    are not files a tool reads and are skipped"""
    out, fd = [], ''
    for line in text.splitlines():
        if line.startswith('f'):
            fd = line[1:]
        elif line.startswith('n') and line[1:2] == '/':
            out.append((fd, line[1:]))
    return out


def lsof_cwd(opened):
    """the process's working directory from parse_lsof's list, or None"""
    for fd, n in opened:
        if fd == 'cwd':
            return n
    return None


URL = re.compile(r'^([A-Za-z][A-Za-z0-9+.-]*)://(.*)$')
URL_IN = re.compile(r'(?<![A-Za-z0-9+.-])[A-Za-z][A-Za-z0-9+.-]*://(?:[^\s,;:]|:(?![/~]))*')   # a URL inside a list value: it
# ends at a space, ',', ';', or a ':' that starts the next path ('/x:https://h/v1:/y'); a ':' of a port (h:9) stays inside


def url_path(tok):
    """a token holding '://' -> the path it names, '' for a network URL (review R2-A1). file:///a and file://host/a give /a;
    scheme:////a (sqlite, duckdb) gives /a, scheme:///a gives the relative a; any other scheme://host/... (http, https, ws, postgres,
    ...) is a network place and gives ''."""
    m = URL.match(tok)
    if not m:
        return ''
    scheme, rest = m.group(1).lower(), m.group(2)
    if scheme == 'file':
        return '/' + rest.partition('/')[2] if '/' in rest else ''
    if rest.startswith('//'):
        return '/' + rest.lstrip('/')
    if rest.startswith('/'):
        return rest[1:]
    return ''


def flag_path(p):
    """a piece starting with '-' -> the path glued to it AS WRITTEN, '' when none (review R2-A1, R3-A2): a one-letter flag gives
    the text after its letter ('-Ifoo/usr/lib' -> 'foo/usr/lib', judged under the working directory; '-I/a' -> '/a'); '--' gives the
    text after the dashes when it holds a '/'; anything else ('-W', '-1/2') gives ''."""
    if len(p) > 2 and p[0] == '-' and p[1].isalpha():
        glued = p[2:]
    elif p.startswith('--'):
        glued = p[2:]
    else:
        return ''
    return glued if '/' in glued else ''


def cmdline_paths(cmd):
    """a command line (text, or a list of arguments) or a settings value -> every path written in it, in order, once each, AS WRITTEN:
    absolute ('/a'), home ('~/a') or relative ('a/b', './a', '../a'; a piece holding a '/'). A token is cut at the first '=' of a flag
    or a KEY (so '--x=/a/b' and 'A=/b:/c' give their paths, and '/a/day=1/x' stays whole); every URL in it is read first (URL_IN: a
    file: or scheme:/// URL gives its path, a network URL nothing, url_path) and taken out, so a path beside a URL in a list value is
    judged (review R3-A1); the rest is cut at ':', ',', ';'. A flag gives the path glued to it, as written (flag_path)."""
    tokens = cmd.split() if isinstance(cmd, str) else [str(x) for x in cmd]
    seen, out = set(), []

    def keep(p):
        if p and p != '/' and p not in seen:
            seen.add(p)
            out.append(p)
    for tok in tokens:
        tok = tok.strip(STRIP)
        head, eq, rest = tok.partition('=')
        if eq and '/' not in head:
            tok = rest.strip(STRIP)
        for u in URL_IN.findall(tok):
            keep(url_path(u.strip(STRIP)))
        tok = URL_IN.sub(' ', tok)
        for piece in SPLIT.split(tok):
            p = piece.strip(STRIP + ' ')
            if p.startswith('-'):
                p = flag_path(p)
            if not p or p == '/':
                continue
            if p.startswith(('/', '~/')) or ('/' in p and not p.startswith('//')):
                keep(p)
    return out


def path_forms(raw, base, firmlink):
    """one path as written -> [('written', p)] or [('written', p), ('real', r)]. written: '~/' expanded, a relative path joined to
    base (the process's working directory, or the folder of the settings file that holds it), normalised (os.path.normpath: '..' and
    '.' taken out), the data-volume prefix FIRMLINK taken off (/System/Volumes/Data/Users/x is /Users/x). real: os.path.realpath of
    the absolute text BEFORE normalising (so '<link>/..' goes to the link target's parent, and a file not yet created under a link is
    judged by its parent's real path), the same prefix taken off, when it differs."""
    p = os.path.expanduser(raw) if raw.startswith('~/') else raw
    if not p.startswith('/'):
        p = os.path.join(base or '/', p)
    w = unfirm(os.path.normpath(p), firmlink)
    out = [('written', w)]
    r = unfirm(os.path.realpath(p), firmlink)      # review R2-A2: from the text as written, links followed component by component
    if r != w:                                     # before '..' (as the kernel does), a leaf not yet created judged by its parent
        out.append(('real', r))
    return out


def unfirm(p, firmlink):
    """'//a' -> '/a'; FIRMLINK/x -> /x"""
    if p.startswith('//'):
        p = '/' + p.lstrip('/')
    if firmlink and (p == firmlink or p.startswith(firmlink + '/')):
        p = p[len(firmlink):] or '/'
    return p


def settings_files(paths):
    """the absolute paths (of path_forms' written forms) that name a settings file (.json or .env) that exists"""
    return [p for p in paths if p.endswith(SETTINGS_EXT) and os.path.isfile(p)]


def settings_paths(path):
    """every path written in a settings file -> [(key, path as written)]. JSON: every string at any depth (key = its key path); .env:
    KEY=VALUE lines. One level only: a settings file named inside a settings file is judged as a path, not opened. A file that does
    not read gives [('(unreadable)', text of the error)]."""
    try:
        with open(path, encoding='utf-8') as f:
            text = f.read()
    except (OSError, UnicodeDecodeError) as e:
        return [('(unreadable)', str(e))]
    out = []
    if path.endswith('.json'):
        try:
            walk_json(json.loads(text), '', out)
        except ValueError as e:
            return [('(unreadable)', 'not JSON: %s' % e)]
    else:
        for line in text.splitlines():
            k, sep, v = line.partition('=')
            if sep and not line.lstrip().startswith('#'):
                out += [(k.strip(), p) for p in cmdline_paths(v)]
    return out


def walk_json(v, key, out):
    if isinstance(v, dict):
        for k in sorted(v):
            walk_json(v[k], (key + '.' if key else '') + str(k), out)
    elif isinstance(v, list):
        for i, x in enumerate(v):
            walk_json(x, '%s[%d]' % (key, i), out)
    elif isinstance(v, str):
        out += [(key, p) for p in cmdline_paths(v)]


def parse_environ(text, command):
    """ps -E -ww -o command= output -> [(KEY, value)] of the environment printed after the command (macOS appends it); only pairs
    whose value holds a '/' are kept (paths; nothing else of the environment is read or written)"""
    rest = text.strip()
    if command and rest.startswith(command.strip()):
        rest = rest[len(command.strip()):]
    out = []
    for tok in rest.split():
        m = ENV_PAIR.match(tok)
        if m and '/' in m.group(2):
            out.append((m.group(1), m.group(2)))
    return out


def current_release(live_area, tool):
    """the release a tool's current pointer names (os.readlink of LIVE_AREA/<tool>/current), or None"""
    try:
        return os.path.basename(os.readlink(os.path.join(live_area, tool, 'current')).rstrip('/'))
    except OSError:
        return None


def is_release(live_area, tool, name):
    """LIVE_AREA/<tool>/<name> holds a RELEASE_*.json (a real installed release)"""
    d = os.path.join(live_area, tool, name)
    try:
        return any(n.startswith('RELEASE_') and n.endswith('.json') for n in os.listdir(d))
    except OSError:
        return False


class LiveSource(object):
    """runs the read-only commands on this machine; every output is kept (raw) so the run holds what was judged. deadline: the
    monotonic time the run must end by (each command gets at most what is left, and at most timeout_s)"""
    def __init__(self, timeout_s, daemon_dir, deadline=None, uid=None):
        self.timeout_s, self.daemon_dir, self.deadline = timeout_s, daemon_dir, deadline
        self.uid, self.raw = os.getuid() if uid is None else uid, {}

    def _run(self, name, argv, keep=True):
        left = self.timeout_s if self.deadline is None else min(self.timeout_s, self.deadline - time.monotonic())
        if left <= 0:
            self.raw[name + '.err'] = 'not run: the run budget is spent'
            return ''
        try:
            p = subprocess.run(argv, capture_output=True, text=True, timeout=left)
            text = p.stdout if p.returncode == 0 else p.stdout + p.stderr
        except (OSError, subprocess.TimeoutExpired) as e:
            text = ''
            self.raw[name + '.err'] = str(e)
        if keep:
            self.raw[name] = text
        return text

    def launchctl_list(self):
        return self._run('launchctl_list.txt', ['launchctl', 'list'])

    def launchctl_print(self, domain, label):
        target = 'system/%s' % label if domain == 'system' else 'gui/%d/%s' % (self.uid, label)
        return self._run(('print_sys_%s.txt' if domain == 'system' else 'print_%s.txt') % label, ['launchctl', 'print', target])

    def system_labels(self):
        """labels of the plists in DAEMON_DIR (the system domain's services are not in a user's launchctl list)"""
        try:
            names = sorted(n[:-6] for n in os.listdir(self.daemon_dir) if n.endswith('.plist'))
        except OSError:
            names = []
        self.raw['daemons.txt'] = '\n'.join(names) + '\n'
        return names

    def command(self, pid):
        return self._run('cmd_%d.txt' % pid, ['ps', '-ww', '-o', 'command=', '-p', str(pid)]).strip()

    def environ(self, pid, command):
        """the process environment's path pairs; RAW keeps only those pairs (env_<pid>.txt), never the whole environment"""
        pairs = parse_environ(self._run('env', ['ps', '-E', '-ww', '-o', 'command=', '-p', str(pid)], keep=False), command)
        self.raw['env_%d.txt' % pid] = ''.join('%s=%s\n' % kv for kv in pairs)
        return pairs

    def lsof(self, pid):
        return self._run('lsof_%d.txt' % pid, ['lsof', '-b', '-w', '-n', '-P', '-p', str(pid), '-Fn'])


class DirSource(object):
    """the same outputs read from a folder (launchctl_list.txt, print_<label>.txt, print_sys_<label>.txt, daemons.txt, cmd_<pid>.txt
    or ps_all.txt, env_<pid>.txt, lsof_<pid>.txt) or from a RAW.txt bundle ('=== <name> ===' then the text). Missing reads as empty."""
    def __init__(self, folder):
        self.folder, self.raw, self.bundle = folder, {}, None
        b = folder if os.path.isfile(folder) else os.path.join(folder, 'RAW.txt')
        if os.path.isfile(b):
            self.bundle = read_bundle(b)

    def _read(self, name):
        if self.bundle is not None:
            return self.bundle.get(name, '')
        p = os.path.join(self.folder, name)
        if not os.path.isfile(p):
            return ''
        with open(p, encoding='utf-8', errors='replace') as f:
            return f.read()

    def launchctl_list(self):
        return self._read('launchctl_list.txt')

    def launchctl_print(self, domain, label):
        return self._read(('print_sys_%s.txt' if domain == 'system' else 'print_%s.txt') % label)

    def system_labels(self):
        return [x.strip() for x in self._read('daemons.txt').splitlines() if x.strip()]

    def command(self, pid):
        t = self._read('cmd_%d.txt' % pid).strip()
        if t:
            return t
        for line in self._read('ps_all.txt').splitlines():
            f = line.split()
            if f and f[0] == str(pid):
                m = re.search(r'\d\d:\d\d:\d\d \d{4}\s+(\S.*)$', line)   # ps -o pid,ppid,user,lstart,command: after 'HH:MM:SS YYYY'
                return m.group(1).strip() if m else ''
        return ''

    def environ(self, pid, command):
        return [(m.group(1), m.group(2)) for m in (ENV_PAIR.match(l) for l in self._read('env_%d.txt' % pid).splitlines()) if m]

    def lsof(self, pid):
        return self._read('lsof_%d.txt' % pid)


def bundle_text(raw):
    """{name: text} -> one RAW.txt text ('=== name ===' lines); read back by read_bundle"""
    return ''.join('=== %s ===\n%s%s' % (n, raw[n], '' if raw[n].endswith('\n') or not raw[n] else '\n') for n in sorted(raw))


def read_bundle(path):
    out, name, buf = {}, None, []
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            m = RAW_HEAD.match(line.rstrip('\n'))
            if m:
                if name is not None:
                    out[name] = ''.join(buf)
                name, buf = m.group(1), []
            else:
                buf.append(line)
    if name is not None:
        out[name] = ''.join(buf)
    return out


# ---------------------------------------------------------------- live stores (tails only)
def tail_lines(path, nbytes=TAIL_BYTES):
    """the complete lines of the last nbytes of a file (a last line without its newline is still being written: dropped)"""
    with open(path, 'rb') as f:
        f.seek(0, 2)
        size = f.tell()
        f.seek(max(0, size - nbytes))
        data = f.read()
    lines = data.split(b'\n')
    if size > nbytes:
        lines = lines[1:]                                  # the first piece may be cut in the middle
    if lines and lines[-1] != b'':
        lines = lines[:-1]
    return [l.decode('utf-8', 'replace') for l in lines if l]


def day_files(root, days, prefix, suffix):
    """the newest file root/day=<D>/<prefix>*<suffix> of the first day of days that has one -> (path, day) or (None, None)"""
    for d in days:
        folder = os.path.join(root, 'day=%s' % d)
        if os.path.isdir(folder):
            names = sorted(n for n in os.listdir(folder) if n.startswith(prefix) and n.endswith(suffix))
            if names:
                return os.path.join(folder, names[-1]), d
    return None, None


def newest_known_at(root, days, column='known_at_us'):
    """an export folder (root/day=<D>/export_<HH>.tsv) -> {file, newest_us (the largest known_at of the file's last complete rows,
    None when the file holds no data row), mtime, note}"""
    path, _ = day_files(root, days, 'export_', '.tsv')
    if path is None:
        return {'file': None, 'note': 'no export file for days %s' % ','.join(days)}
    with open(path, encoding='utf-8', errors='replace') as f:
        head = f.readline().rstrip('\n').split('\t')
    out = {'file': path, 'mtime': os.path.getmtime(path), 'newest_us': None, 'note': ''}
    if column in head:
        i = head.index(column)
    elif len(head) == len(EXPORT_COLUMNS) and head[0] != EXPORT_COLUMNS[0] and column in EXPORT_COLUMNS:
        i = EXPORT_COLUMNS.index(column)                 # no header line: the contract's column
        out['note'] = 'no header: %s is column %d of the export contract' % (column, i + 1)
    else:
        out['note'] = 'no %s column in the header' % column
        return out
    best = None
    for line in tail_lines(path, 65536):
        if line.startswith('#') or line.startswith(EXPORT_COLUMNS[0] + '\t' + EXPORT_COLUMNS[1] + '\t'):
            continue
        f = line.split('\t')
        if len(f) > i and f[i].isdigit():
            v = int(f[i])
            best = v if best is None or v > best else best
    out['newest_us'] = best
    if best is None:
        out['note'] = 'header only (no data row)'
    return out


def lines_backwards(path, chunk):
    """the complete lines of a file, last first, read in chunks from the end (the last line without its newline is dropped)"""
    with open(path, 'rb') as f:
        f.seek(0, 2)
        pos, buf, first = f.tell(), b'', True
        while pos > 0:
            n = min(chunk, pos)
            pos -= n
            f.seek(pos)
            parts = (f.read(n) + buf).split(b'\n')
            if first:
                if len(parts) == 1:                        # no newline yet: all of it is the line being written
                    buf = parts[0]
                    continue
                parts, first = parts[:-1], False           # '' after the last newline, or a line being written
            buf, body = parts[0], parts[1:]
            for l in reversed(body):
                if l:
                    yield l.decode('utf-8', 'replace')
        if buf and not first:
            yield buf.decode('utf-8', 'replace')


def is_value(text):
    """the export's value column holds a number (not '', not NaN): ll_l4_export writes NaN for no value"""
    try:
        return float(text) == float(text)
    except ValueError:
        return False


def stale_counts(root, days, since_us, chunk=4194304, max_bytes=134217728):
    """the rows of an export folder whose known_at >= since_us, newest files first -> {codes: {code: [stale rows with a value,
    rows, stale rows without a value]}, empty: {code: {reason (the setting column, '' when none): stale rows without a value}}, rows,
    files, note}. A row has a value when its value column is a number (is_value); the producers mark an empty row (THIN_FEED,
    TRADES_HOLE) stale too, which is not a stale value (LIVE4 20:1xZ 6 Nov, from the live layer lane). Reads backwards and stops at the first row older than since_us - 60 s (rows come in known_at order; 60 s for
    late rows) or after max_bytes (note says so)."""
    out = {'codes': {}, 'empty': {}, 'rows': 0, 'files': [], 'note': ''}
    files = []
    for d in days:
        folder = os.path.join(root, 'day=%s' % d)
        if os.path.isdir(folder):
            files += [os.path.join(folder, n) for n in sorted(os.listdir(folder), reverse=True)
                      if n.startswith('export_') and n.endswith('.tsv')]
    read, ki, si, ci = 0, EXPORT_COLUMNS.index('known_at_us'), EXPORT_COLUMNS.index('stale'), EXPORT_COLUMNS.index('code')
    vi, wi = EXPORT_COLUMNS.index('value'), EXPORT_COLUMNS.index('setting')
    for p in files:
        out['files'].append(p)
        done = False
        for line in lines_backwards(p, chunk):
            read += len(line) + 1
            if read > max_bytes:
                out['note'] = 'stopped after %d MB' % (max_bytes // 1048576)
                return out
            f = line.split('\t')
            if len(f) < len(EXPORT_COLUMNS) or not f[ki].isdigit():
                continue
            k = int(f[ki])
            if k < since_us - 60000000:
                done = True
                break
            if k >= since_us:
                c = out['codes'].setdefault(f[ci], [0, 0, 0])
                c[1] += 1
                out['rows'] += 1
                if f[si] == '1':
                    if is_value(f[vi]):
                        c[0] += 1
                    else:
                        c[2] += 1
                        e = out['empty'].setdefault(f[ci], {})
                        e[f[wi]] = e.get(f[wi], 0) + 1
        if done:
            break
    return out


def newest_tick(root, days):
    """the fdaoi store (root/day=<D>/fdaoi_log_<HH>.tsv) -> {file, tick (the ISO time of its last TICK line or None), mtime}"""
    path, _ = day_files(root, days, 'fdaoi_log_', '.tsv')
    if path is None:
        return {'file': None, 'note': 'no fdaoi_log file for days %s' % ','.join(days)}
    tick = None
    for line in tail_lines(path, 65536):
        f = line.split('\t')
        if len(f) > 1 and f[1] == 'TICK':
            tick = f[0]
    return {'file': path, 'tick': tick, 'mtime': os.path.getmtime(path), 'note': '' if tick else 'no TICK line in the file'}


def newest_sealed(root, days):
    """the recorder's sealed folder (root/day=<D>/SEALED_<YYYYMMDDHH>.ok) -> {file, hour (YYYYMMDDHH or None)}"""
    for d in days:
        folder = os.path.join(root, 'day=%s' % d)
        if os.path.isdir(folder):
            hours = sorted(n[7:17] for n in os.listdir(folder) if re.fullmatch(r'SEALED_\d{10}\.ok', n))
            if hours:
                return {'file': os.path.join(folder, 'SEALED_%s.ok' % hours[-1]), 'hour': hours[-1], 'note': ''}
    return {'file': None, 'hour': None, 'note': 'no SEALED_<hour>.ok for days %s' % ','.join(days)}


def file_mtime(path):
    """-> {file, mtime or None}"""
    try:
        return {'file': path, 'mtime': os.path.getmtime(path), 'note': ''}
    except OSError as e:
        return {'file': path, 'mtime': None, 'note': 'not readable: %s' % e.strerror}


def last_status(log_path):
    """the live layer's log -> the text of its last 'STATUS HH:MM:SSZ ...' line, or None"""
    try:
        lines = tail_lines(log_path)
    except OSError:
        return None
    for line in reversed(lines):
        if line.startswith('STATUS '):
            return line
    return None
