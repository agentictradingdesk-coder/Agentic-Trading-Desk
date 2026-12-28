"""test_avail_budget_v1.py (Live/feed V1.10.2, LIVE4 3 Dec 2026: live RAM must be stable): the lane's run is bounded.
B1 --auto with 3 pending hours does FEED_AVAIL_MAX_HOURS (1) hour, the oldest; B2 no stream-hour starts after FEED_AVAIL_MAX_S; B3 a load
pause never outlives the budget. Each fails on V1.10.1 (no budget). Mutants: --mutants. USE: python3 -B test_avail_budget_v1.py [code dir] [--mutants]"""
import importlib, os, shutil, sys, tempfile, types
HOME = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE = next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(HOME, 'code'))


def load(code):
    for m in ('feed_v17_3_avail',): sys.modules.pop(m, None)
    sys.path.insert(0, code); M = importlib.import_module('feed_v17_3_avail'); sys.path.remove(code); return M


def run(M):
    fails = []; calls = []; clock = [0.0]
    a = types.SimpleNamespace(auto=True, hours='', root='/r', out='/o', max_load=40.0, code_sha16='x')
    M.parse = lambda argv: a; M.refusal = lambda a_: ''; M.streams_of = lambda a_: ['trade']; M.done_pairs = lambda out: set()
    M.auto_hours = lambda root, out, streams=None: ['2026120314', '2026120312', '2026120313']; M.append_index = lambda *x: None
    def fake(root, out, st, H, sha, log=None):
        calls.append(H); clock[0] += 100; return []
    M.avail_hour = fake
    def sleep(s_):
        clock[0] += s_
        if clock[0] > 100000: raise RuntimeError('the load pause never ends')
    M.time = types.SimpleNamespace(time=lambda: clock[0], sleep=sleep)
    load_ = [1.0]; M.os = types.SimpleNamespace(getloadavg=lambda: (load_[0], 0, 0), environ={'FEED_AVAIL_MAX_S': '780', 'FEED_AVAIL_MAX_HOURS': '1'})
    M.main([])
    if calls != ['2026120312']: fails.append('B1 hours run %r (want the oldest one)' % calls)
    calls.clear(); clock[0] = 0.0; M.os.environ = {'FEED_AVAIL_MAX_S': '0', 'FEED_AVAIL_MAX_HOURS': '3'}
    M.main([]); clock[0] = 0.0
    if calls: fails.append('B2 a stream-hour started after the budget %r' % calls)
    calls.clear(); load_[0] = 99.0; M.os.environ = {'FEED_AVAIL_MAX_S': '300', 'FEED_AVAIL_MAX_HOURS': '3'}
    M.main([])
    if calls or clock[0] > 400: fails.append('B3 the load pause outlived the budget: %.0f s, %r' % (clock[0], calls))
    return fails


def mutants():
    ms = [("    hours = todo[:max_h] if a.auto else hours", "    hours = todo if a.auto else hours"), ("                if time.time() - t0 >= max_s: break\n", ""), ("            if time.time() - t0 >= max_s:", "            if False:")]
    src = open(os.path.join(CODE, 'feed_v17_3_avail.py')).read(); k = 0
    for old, new in ms:
        assert old in src, old; d = tempfile.mkdtemp(prefix='t_avb_')
        for f in os.listdir(CODE):
            if f.endswith('.py'): shutil.copyfile(os.path.join(CODE, f), os.path.join(d, f))
        open(os.path.join(d, 'feed_v17_3_avail.py'), 'w').write(src.replace(old, new, 1))
        try: r = bool(run(load(d)))
        except Exception: r = True
        k += r; print('MUTANT %s %s' % ('KILLED' if r else 'SURVIVED', new[:50].strip() or '(removed)')); shutil.rmtree(d, ignore_errors=True)
    return k, len(ms)


if __name__ == '__main__':
    try: f = run(load(CODE))
    except Exception as ex: f = ['raised %r' % ex]
    print('AVAIL BUDGET TESTS %s %s' % ('PASS' if not f else 'FAIL', f))
    if f: sys.exit(1)
    if '--mutants' in sys.argv:
        k, n = mutants(); print('MUTANTS %d of %d killed' % (k, n))
        if k != n: sys.exit(1)
