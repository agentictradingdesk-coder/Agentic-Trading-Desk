#!/usr/bin/env python3
"""test_api_log_v1.py (UI, 22 Oct 2026; LAB1 RULING 08:46:18Z (c): every UI2 /api/ request logged (time, path, client) to a UI2 receipts
file). TESTS FIRST for u2_server.api_log and its wiring in do_GET. The function is taken from the file's own text (ast), so u2_read and the
faces are not imported; the log goes to a scratch folder (U2_API_LOG_DIR).
  A1 one line a request: utc, path (with its query), client, user_agent, referer; the header line once a file
  A2 a tab or a newline inside a field never breaks a line; a field is capped at 400 characters
  A3 one file a UTC day: API_LOG_<YYYYMMDD>.tsv
  A4 a folder that cannot be written: no exception reaches the page; said ONCE on stderr however many requests fail
  A5 8 threads x 50 requests at once: 400 whole lines of 5 fields
  A6 the wiring: do_GET calls api_log(self, self.path) as the FIRST statement of its /api/ branch, and nowhere else
USE: python3 -B test_api_log_v1.py <dir holding u2_server.py> <scratch dir>        exit 0 = every test PASS"""
import ast, io, os, sys, tempfile, threading, time, types

CODE, SCRATCH = sys.argv[1], sys.argv[2]
SRC = open(os.path.join(CODE, 'u2_server.py'), encoding='utf-8').read()
TREE = ast.parse(SRC)
WANT = {'API_LOG_DIR', 'API_LOG_COLS', '_API_LOCK', '_API_WARNED', '_cell', 'api_log'}


def load(log_dir):
    """the api_log block of u2_server.py, run alone with the server's own imports"""
    nodes = []
    for n in TREE.body:
        names = {n.name} if isinstance(n, ast.FunctionDef) else {t.id for t in getattr(n, 'targets', []) if isinstance(t, ast.Name)}
        if names & WANT:
            nodes.append(n)
    if {getattr(n, 'name', None) for n in nodes} & {'api_log'} != {'api_log'}:
        raise AssertionError('u2_server.py has no api_log (tests first)')
    os.environ['U2_API_LOG_DIR'] = log_dir
    ns = {'os': os, 'sys': sys, 'time': time, 'threading': threading, 'HERE': CODE}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), 'u2_server.py[api_log]', 'exec'), ns)
    return ns


def handler(ua='Mozilla/5.0', ref='http://127.0.0.1:8762/day/', addr='127.0.0.1'):
    h = types.SimpleNamespace()
    h.client_address = (addr, 50123)
    h.headers = {'User-Agent': ua, 'Referer': ref}
    return h


def rows(path):
    with open(path, encoding='utf-8') as f:
        return [l.rstrip('\n').split('\t') for l in f]


def main():
    work = tempfile.mkdtemp(prefix='t_api_log_', dir=SCRATCH)
    T = []

    def a1():
        d = os.path.join(work, 'a1'); ns = load(d)
        ns['api_log'](handler(), '/api/day/?day=20260718&coin=ETH&m=A1:S01')
        ns['api_log'](handler(ua='Python-urllib/3.11', ref=''), '/api/live/?coin=BTC')
        files = os.listdir(d); assert len(files) == 1, files
        r = rows(os.path.join(d, files[0]))
        assert r[0] == ['utc', 'path', 'client', 'user_agent', 'referer'], r[0]
        assert len(r) == 3 and r[1][1] == '/api/day/?day=20260718&coin=ETH&m=A1:S01' and r[1][2] == '127.0.0.1', r
        assert r[1][3] == 'Mozilla/5.0' and r[2][3] == 'Python-urllib/3.11' and r[2][4] == '', r
        assert time.strptime(r[1][0], '%Y-%m-%dT%H:%M:%SZ'), r[1][0]
    T.append(('A1 one line a request, the header once', a1))

    def a2():
        d = os.path.join(work, 'a2'); ns = load(d)
        ns['api_log'](handler(ua='evil\tagent\nline2', ref='x' * 1000), '/api/day/?a=1\tb')
        r = rows(os.path.join(d, os.listdir(d)[0]))
        assert len(r) == 2 and len(r[1]) == 5, r
        assert r[1][3] == 'evil agent line2' and len(r[1][4]) == 400 and r[1][1] == '/api/day/?a=1 b', r[1]
    T.append(('A2 tabs and newlines never break a line; fields capped', a2))

    def a3():
        d = os.path.join(work, 'a3'); ns = load(d)
        ns['api_log'](handler(), '/api/day/')
        name = os.listdir(d)[0]
        assert name == 'API_LOG_%s.tsv' % time.strftime('%Y%m%d', time.gmtime()), name
    T.append(('A3 one file a UTC day', a3))

    def a4():
        blocker = os.path.join(work, 'a4_file'); open(blocker, 'w').close()
        ns = load(os.path.join(blocker, 'sub'))                    # a folder under a FILE: makedirs fails
        old, sys.stderr = sys.stderr, io.StringIO()
        try:
            for _ in range(3):
                ns['api_log'](handler(), '/api/day/')               # must not raise
            said = sys.stderr.getvalue()
        finally:
            sys.stderr = old
        assert said.count('API LOG NOT WRITTEN') == 1, said
    T.append(('A4 a failed write never fails the page, said once', a4))

    def a5():
        d = os.path.join(work, 'a5'); ns = load(d)

        def run(i):
            for k in range(50):
                ns['api_log'](handler(ua='thread-%d' % i), '/api/day/?k=%d' % k)
        ts = [threading.Thread(target=run, args=(i,)) for i in range(8)]
        [t.start() for t in ts]; [t.join() for t in ts]
        r = rows(os.path.join(d, os.listdir(d)[0]))
        assert len(r) == 401 and all(len(x) == 5 for x in r), (len(r), [x for x in r if len(x) != 5][:3])
        assert sum(1 for x in r[1:] if x[0].startswith('20')) == 400
    T.append(('A5 8 threads x 50 at once: 400 whole lines', a5))

    def a6():
        do_get = None
        for n in ast.walk(TREE):
            if isinstance(n, ast.ClassDef) and n.name == 'H':
                do_get = next((m for m in n.body if isinstance(m, ast.FunctionDef) and m.name == 'do_GET'), None)
        assert do_get is not None, 'no H.do_GET'
        calls = [c for c in ast.walk(do_get) if isinstance(c, ast.Call) and getattr(c.func, 'id', None) == 'api_log']
        assert len(calls) == 1, '%d api_log calls in do_GET' % len(calls)
        branch = next(n for n in ast.walk(do_get) if isinstance(n, ast.If) and "'/api/'" in ast.unparse(n.test))
        first = branch.body[0]
        assert isinstance(first, ast.Expr) and ast.unparse(first.value) == 'api_log(self, self.path)', ast.unparse(first)
    T.append(('A6 do_GET logs every /api/ request first, and only there', a6))
    n = 0
    for name, fn in T:
        try:
            fn(); n += 1; print('PASS', name, flush=True)
        except Exception as ex:
            print('FAIL', name, '%s: %s' % (type(ex).__name__, str(ex)[:300]), flush=True)
    print('TESTS %d of %d PASS' % (n, len(T)), flush=True)
    return 0 if n == len(T) else 1


if __name__ == '__main__':
    sys.exit(main())
