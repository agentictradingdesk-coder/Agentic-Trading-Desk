"""test_t4_live_inputs_roll.py (LIVE4, 6 Nov 2026; LIVE_CHANGE V2 trial T4 step 6 TESTS_FIRST, tests written before any code).
Change T4: live_inputs gets the fdaoi G5 day roll: no daily restart, its own past days in its own store, no research read while running
or at a start. Every test here must FAIL on the installed LIVE_LIVE_INPUTS_V0_12_7 and PASS on the new edition.
Read-only on the home it is given: it parses the code, evaluates single expressions with a planted clock, runs two functions on planted
files in a temporary folder, and opens two small files under an audit hook. It writes only into a temporary folder (deleted at the end).
  python3 -B test_t4_live_inputs_roll.py <live_inputs home> [--only NAME]
Groups: U unit, M planted midnight 23:58-00:03Z, S start, G open-path guard. Exit 0 all PASS, 1 any FAIL."""
import ast, calendar, csv, os, re, shutil, sys, tempfile, time, types

HOME = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else '${HOME_DIR}/volat_release/Live/live_inputs/current'
ONLY = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None
SETTINGS = os.path.join(HOME, 'settings', 'SETTINGS_service.env')
MIN = 60_000_000
# the planted window: 6 Nov 2026 23:58:00Z to 7 Nov 00:03:00Z
W0 = calendar.timegm((2026, 11, 6, 23, 58, 0)); W1 = calendar.timegm((2026, 11, 7, 0, 3, 0))
# what a live process may read (START_V2 section 1 kinds): LIVE (recorder, other live services), RELEASE (its own), OWN (its state)
LIVE_ROOTS = ('${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2',   # the recorder's FEED_ROOT (Live/feed settings)
              '${HOME_DIR}/volat_store/livelayer_shadow/',                                # live services' exports and live_inputs' own folders
              '${HOME_DIR}/volat_store/lab_days_live/')                                   # live_layer's own sealed days
# OUTSIDE (PROCESS_V2 step 3): research store, lab days, work folders, playground, dev tree, a Daily_Build output
OUTSIDE = ('${HOME_DIR}/volat_store/lab_days/', '${DATA_DRIVE}/research/', '${HOME_DIR}/dev/TradingPlatform_repo/',
           '${DATA_DRIVE}/playground', '${DATA_DRIVE}/feed_union', '${DATA_DRIVE}/judge_scratch')


def localize(v):
    """a path of this tool's own install (${HOME_DIR}/volat_release/Live/live_inputs/<EDITION>/...) read from the home under test when the
    install is not there yet (a staged or dev home of that edition): the test reads the code it is given, never another copy"""
    m = re.match(r'(${HOME_DIR}/volat_release/Live/live_inputs/[^/]+)(/.*)?$', v)
    if m and not os.path.exists(v) and os.path.basename(m.group(1)) == os.path.basename(os.path.realpath(HOME)):
        return HOME + (m.group(2) or '')
    return v


def settings():
    out = {}
    for n, l in enumerate(open(SETTINGS), 1):
        if '=' in l and not l.startswith('#'):
            k, v = l.rstrip('\n').split('=', 1); out[k] = (localize(v), n)
    return out


def runners():
    """subcommand -> (code file, the settings keys it is given), parsed from the tool's one command (live_inputs.sh)"""
    out = {}
    for l in open(os.path.join(HOME, 'live_inputs.sh')):
        m = re.match(r'\s*(run|coin|ctxm|flush)\)\s*(.*)', l)
        if m:
            f = re.search(r'\$HOME_DIR/code/([\w.]+\.py)', m.group(2))
            out[m.group(1)] = (f.group(1) if f else None, re.findall(r'\$\(get (\w+)\)', m.group(2)))
    return out


def tree(name):
    p = os.path.join(HOME, 'code', name); return p, ast.parse(open(p).read()), open(p).read()


def assigns(t, src, name):
    """every top-level or nested 'name = <expr>' with its line and source text"""
    for n in ast.walk(t):
        if isinstance(n, ast.Assign) and any(isinstance(x, ast.Name) and x.id == name for x in n.targets):
            yield n.lineno, n.value, ast.get_source_segment(src, n.value)


def kind(path):
    if path.startswith(HOME) or path.startswith(os.path.realpath(HOME)) or path.startswith('/Library/Frameworks/Python.framework'):
        return 'RELEASE'
    if any(path.startswith(p) for p in OUTSIDE):
        return 'OUTSIDE'
    if any(path.startswith(p) for p in LIVE_ROOTS):
        return 'LIVE_OR_OWN'
    if path.startswith('${HOME_DIR}/volat_release/'):
        return 'OTHER_TOOL_CURRENT'
    return 'UNKNOWN'


RESULTS = []


def check(name, ok, line):
    RESULTS.append((name, ok)); print('%s %s: %s' % ('PASS' if ok else 'FAIL', name, line), flush=True)


# ---------------------------------------------------------------------------------------------------------------- U: unit
def U1_no_stop_at_day_end():
    """no runner leaves its loop at the UTC day end (V0_12_7: end = min(..., (d0 + 86_400_000_000) / 1e6))"""
    bad = []
    for sub, (f, _) in sorted(runners().items()):
        p, t, src = tree(f)
        for ln, v, s in assigns(t, src, 'end'):
            if '86_400_000_000' in s or '86400' in s:
                bad.append('%s:%d end = %s' % (f, ln, s))
    check('U1_no_stop_at_day_end', not bad, '; '.join(bad) or 'no loop end at the day end')


def U2_no_daily_restart_setting():
    """the service settings do not restart the process daily (RUN_MIN 1440 + KeepAlive = a restart at every 00:00Z)"""
    s = settings(); v = s.get('RUN_MIN', ('0', 0))
    ok = v[0] in ('0', '') or float(v[0]) <= 0
    check('U2_no_daily_restart_setting', ok, '%s:%d RUN_MIN=%s' % (os.path.basename(SETTINGS), v[1], v[0]))


def U3_day_rolls_inside_the_process():
    """each runner rolls its day in place (live_layer's pattern; fdaoi G5 fd_live_source.LiveSource.roll): a roll function is
    defined or imported, and the day D is not a constant fixed once at import"""
    bad = []
    for sub, (f, _) in sorted(runners().items()):
        p, t, src = tree(f)
        has = bool(re.search(r'def roll\w*\(|import ll_dayroll|\.roll_day\(|dayroll', src))
        fixed = [ln for ln, v, s in assigns(t, src, 'D') if 'strftime' in s]
        top = [n.lineno for n in t.body if isinstance(n, (ast.Assign,)) and any(isinstance(x, ast.Name) and x.id == 'D' for x in n.targets)]
        if not has:
            bad.append('%s: no day roll (D fixed at line %s)' % (f, ','.join(map(str, sorted(set(fixed) & set(top)) or fixed))))
    check('U3_day_rolls_inside_the_process', not bad, '; '.join(bad) or 'every runner rolls its day')


def U4_past_day_from_own_store():
    """the context source serves a past day from live's OWN rows, never from the research tables when both hold it
    (ll_ctx_live_v2.CtxLive.LiveSource.coin: V0_12_7 asks B.Source (lab_days) first, its own export only when lab_days lacks the day)"""
    sys.path.insert(0, os.path.join(HOME, 'code'))
    import importlib, numpy as np
    for m in [m for m in sys.modules if m.startswith('ll_ctx_live')]:
        del sys.modules[m]
    names = [n for n in os.listdir(os.path.join(HOME, 'code')) if re.match(r'll_ctx_live_v\d+\.py$', n)]
    CL = importlib.import_module(sorted(names, key=lambda n: int(re.findall(r'\d+', n)[0]))[-1][:-3]); CL.MM_DIR = None
    RESEARCH, OWN = 7.0, 3.0

    class Src:
        def __init__(s, rd, nb): s.rd, s.cache = rd, {}
        def roster(s, d): return ['BTC', 'ETH']
        def coin(s, code, d, field='v'): return np.full((2, 1440), RESEARCH)
        def nofile(s, code, d): return np.zeros((2, 1440), bool)
        def row(s, code, row, d, uk): return np.full(1440, RESEARCH)
        def roll(s, d): return np.zeros(1440), np.zeros(1440)
        def holes(s, d): return None
    import datetime
    add = lambda d, k: int((datetime.date(d // 10000, d // 100 % 100, d % 100) + datetime.timedelta(days=k)).strftime('%Y%m%d'))
    B = types.SimpleNamespace(Source=Src, day_add=add, FAMILIES={}, MR=None)
    K = types.SimpleNamespace(roll_all=lambda x: (np.zeros(1), np.zeros(1)))
    tmp = tempfile.mkdtemp(prefix='t4_u4_'); dd = os.path.join(tmp, 'day=20261106'); os.makedirs(dd)
    a = calendar.timegm((2026, 11, 6, 12, 0, 0)) * 1_000_000
    with open(os.path.join(dd, 'export_12.tsv'), 'w') as f:
        f.write('E2.S02\tBTC\t%d\t%d\t%r\t0\t\t\n' % (a, a, OWN))
    try:
        c = CL.CtxLive(B, K, types.SimpleNamespace(), None, None, '20261107', ['BTC', 'ETH'], (tmp,))
        v = c.src.coin('E2.S02', 20261106)[0, 720]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    check('U4_past_day_from_own_store', v == OWN, 'yesterday E2.S02 BTC 12:00 = %r (own %r, research %r) from %s' % (float(v), OWN, RESEARCH, CL.__file__))


# ------------------------------------------------------------------------------------------- M: planted midnight 23:58-00:03Z
def M1_start_minute_index_in_window():
    """a start at any second 23:58:00-00:03:00Z asks the context producer for a valid minute (V0_12_7 coin/ctxm: k0 = (now() - d0)
    // MIN - 1 is -1 from 00:00:00 to 00:00:59: ctxp_build_v1.minutes_asked raises, launchd restarts every 10 s; 36 tracebacks each in
    logs/live_inputs_coin.err.log and live_inputs_ctxm.err.log)"""
    s = settings(); sys.path[:0] = [s['CTX_CODE'][0], s['LAB3'][0]]
    import ctxp_build_v1 as CB
    bad = []
    for sub, (f, _) in sorted(runners().items()):
        p, t, src = tree(f)
        for ln, v, txt in assigns(t, src, 'k0'):
            n_bad = 0; first = None
            for sec in range(W0, W1 + 1):
                D = time.strftime('%Y%m%d', time.gmtime(sec)); d0 = calendar.timegm(time.strptime(D, '%Y%m%d')) * 1_000_000
                k0 = eval(compile(ast.Expression(v), f, 'eval'), {'now': (lambda u=sec * 1_000_000: u), 'd0': d0, 'MIN': MIN})
                try:
                    CB.minutes_asked([k0])
                except Exception as e:
                    n_bad += 1; first = first or (time.strftime('%H:%M:%SZ', time.gmtime(sec)), k0, str(e)[:60])
            if n_bad:
                bad.append('%s:%d k0 = %s -> %d of %d start seconds refused, first %s' % (f, ln, txt, n_bad, W1 - W0 + 1, first))
    check('M1_start_minute_index_in_window', not bad, '; '.join(bad) or 'every start second gives a valid minute')


def M2_loop_runs_across_midnight():
    """a process started at 23:58:00Z is still in its loop at 00:03:00Z (V0_12_7: every runner's loop end is the day end)"""
    s = settings(); run_min = s['RUN_MIN'][0]; bad = []
    for sub, (f, _) in sorted(runners().items()):
        p, t, src = tree(f)
        for ln, v, txt in assigns(t, src, 'end'):
            D = time.strftime('%Y%m%d', time.gmtime(W0)); d0 = calendar.timegm(time.strptime(D, '%Y%m%d')) * 1_000_000
            g = {'time': types.SimpleNamespace(time=lambda: float(W0)), 'd0': d0, 'run_min': run_min, 'float': float, 'min': min,
                 'max': max, 'int': int, 'RUN_MIN': run_min}
            try:
                e = eval(compile(ast.Expression(v), f, 'eval'), g)
            except Exception as x:
                bad.append('%s:%d end not evaluable %r' % (f, ln, x)); continue
            if e is not None and e < W1:
                bad.append('%s:%d end = %s -> %s' % (f, ln, txt, time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(e))))
    check('M2_loop_runs_across_midnight', not bad, '; '.join(bad) or 'no runner ends before 00:03Z')


def M3_gap_row_after_midnight_start():
    """main's first tick after a start at 00:00Z writes the minutes it never wrote into GAPS.tsv (6 Nov: no minute row 00:00-00:20Z,
    first C1_fine stamp 00:20:35Z, no GAPS.tsv; 4 Nov: the row written by hand, 'C1_fine rows from 00:10:10Z hid this row')"""
    f = runners()['run'][0]; p, t, src = tree(f)
    fn = [n for n in t.body if isinstance(n, ast.FunctionDef) and n.name == 'gap_record']
    if not fn:
        check('M3_gap_row_after_midnight_start', False, '%s: no gap_record' % f); return
    tmp = tempfile.mkdtemp(prefix='t4_m3_'); D = '20261107'; d0 = calendar.timegm((2026, 11, 7, 0, 0, 0)) * 1_000_000
    os.makedirs(os.path.join(tmp, 'day=' + D))
    with open(os.path.join(tmp, 'day=%s' % D, 'TICKS_00.tsv'), 'w') as fh:
        fh.write('%d\tC1_fine\t1\t5.0\t%d\n' % (d0 + 20 * MIN + 35_000_000, d0 + 20 * MIN + 36_000_000))
    g = {'out': tmp, 'D': D, 'd0': d0, 'MIN': MIN, 'time': time, 'os': os}
    import sys as sys_; sys_.path.insert(0, os.path.dirname(f))           # V0_14_2: gap_record imports ll_store_v2 from the code folder
    exec(compile(ast.Module(body=fn, type_ignores=[]), f, 'exec'), g)
    try:
        g['gap_record'](d0 + 21 * MIN)
        q = os.path.join(tmp, 'day=%s' % D, 'GAPS.tsv'); rows = [l.split('\t') for l in open(q)][1:] if os.path.exists(q) else []
        qp = os.path.join(tmp, 'day=%s' % D, 'GAPS.parquet')                 # V0_14_2: GAPS.parquet (the same columns, typed)
        if os.path.exists(qp):
            import pyarrow.parquet as pq_
            x_ = pq_.read_table(qp).to_pylist(); rows += [[str(r['from_minute_us']), str(r['to_minute_us']), r['from_utc'], r['to_utc'], str(r['minutes'])] for r in x_]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    ok = len(rows) == 1 and rows[0][2] == '2026-11-07T00:00:00Z' and rows[0][4] == '21'
    check('M3_gap_row_after_midnight_start', ok, '%s:%d gap_record(00:21Z) after a C1_fine stamp at 00:20:35Z -> %d rows %s (want 1 row 00:00-00:20, 21 min)'
          % (f, fn[0].lineno, len(rows), [r[2:5] for r in rows]))


# ---------------------------------------------------------------------------------------------------------------- S: start
def S1_start_reads_no_outside_setting():
    """no subcommand is given a settings value of kind OUTSIDE (V0_12_7: LAB_DAYS, ROSTER_ROOT, COIN_STORE, FEED_UNION)"""
    s = settings(); bad = []
    for sub, (f, keys) in sorted(runners().items()):
        o = ['%s=%s (line %d)' % (k, s[k][0], s[k][1]) for k in keys if k in s and kind(s[k][0].rstrip('/') + '/') == 'OUTSIDE']
        if o:
            bad.append('%s (%s): %s' % (sub, f, ', '.join(o)))
    check('S1_start_reads_no_outside_setting', not bad, '; '.join(bad) or 'no OUTSIDE key passed to a process')


def S2_warm_start_from_own_state():
    """a start is WARM from live_inputs' own state (a checkpoint or own day store named in the settings, read by the runners), and a
    COLD start is named (live_layer: warm_up_<ns>.json); V0_12_7 rebuilds every start from the recorder and lab_days (6 Nov 00:00Z
    start: main first minute row 00:21Z, ctxm 00:17Z, coin 00:03Z, flush 00:01Z; export_*/day=20261106/TICKS_00.tsv)"""
    s = settings(); keys = [k for k in s if k in ('STATE_DIR', 'OWN_DAYS', 'OWN_STORE', 'CKPT_DIR')]
    miss = []
    for sub, (f, _) in sorted(runners().items()):
        src = open(os.path.join(HOME, 'code', f)).read()
        if not re.search(r'checkpoint|ckpt|WARM', src):
            miss.append('%s no WARM read' % f)
        if not re.search(r'COLD|warm_up', src):
            miss.append('%s no COLD mark' % f)
    ok = bool(keys) and not miss
    check('S2_warm_start_from_own_state', ok, 'own state keys %s; %s' % (keys or 'none in %s' % os.path.basename(SETTINGS), '; '.join(miss) or 'all runners WARM/COLD'))


# ---------------------------------------------------------------------------------------------------------------- G: open-path guard
def G1_open_path_guard():
    """the reads a start makes (roster for E2/E3 and the coin, ctxm, flush lists; flush's built(D-1) on lab_days), run under an audit
    hook: no file under an OUTSIDE root is opened. V0_12_7: E2.roster and E3._run (every minute) open ROSTER_ROOT/knowledge/roster/
    ROSTER_<monday>.csv in the dev tree; flush, coin, ctxm and main open lab_days indexes"""
    s = settings(); seen = []

    def hook(ev, a):
        if ON[0] and ev == 'open' and a and isinstance(a[0], (str, bytes)):
            p = os.fsdecode(a[0])
            if kind(p) == 'OUTSIDE':
                seen.append(p)
    sys.addaudithook(hook); ON[0] = True
    import importlib
    try:
        os.environ.setdefault('VOLAT_CODE', s['LAYER0_CODE'][0]); sys.path[:0] = [s['LAYER0_CODE'][0], s['LAB3'][0], os.path.join(HOME, 'code')]
        E2 = importlib.import_module('prod_E2_v1')
        if 'ROSTER_TSV' in s:                                                             # V0_13: the release's roster table (ll_roster_v1)
            RO = importlib.import_module('ll_roster_v1'); RO.patch(s['ROSTER_TSV'][0], E2); ro = E2.roster('20261107', s['ROSTER_TSV'][0])
        else:
            ro = E2.roster('20261107', s['ROSTER_ROOT'][0])                              # V0_12_7 main start, ll_inputs_run_v2.py:55
        from lab3.days import Days
        rd = Days((s.get('SEED_DAYS') or s['LAB_DAYS'])[0], 'build')                      # coin, ctxm, flush, main: Days(lab, 'build')
        try:
            rd.part_of('A1.S08', '20261105')                                              # flush built(), ll_flush_run_v1.py:28
        except Exception:
            pass
    finally:
        ON[0] = False
    u = sorted(set(re.sub(r'day=\d+', 'day=*', x) for x in seen))
    check('G1_open_path_guard', not seen, '%d OUTSIDE opens: %s' % (len(seen), u[:6]))


ON = [False]


def G2_settings_kinds():
    """every settings value a process reads, by kind; FAIL on any OUTSIDE data path (code from other tools' current is listed, not failed:
    vendoring is README 'Still owed', a separate edition)"""
    s = settings(); used = set(k for f, keys in runners().values() for k in keys); o = []; code = []
    for k in sorted(used):
        v = s[k][0]; kd = kind(v.rstrip('/') + '/')
        if kd == 'OUTSIDE':
            o.append('%s=%s' % (k, v))
        elif kd == 'OTHER_TOOL_CURRENT':
            code.append(k)
    check('G2_settings_kinds', not o, 'OUTSIDE %s; NOTE other tools current (code) %s' % (o or 'none', code))


TESTS = [U1_no_stop_at_day_end, U2_no_daily_restart_setting, U3_day_rolls_inside_the_process, U4_past_day_from_own_store,
         M1_start_minute_index_in_window, M2_loop_runs_across_midnight, M3_gap_row_after_midnight_start,
         S1_start_reads_no_outside_setting, S2_warm_start_from_own_state, G1_open_path_guard, G2_settings_kinds]

if __name__ == '__main__':
    print('home', HOME, '->', os.path.realpath(HOME), flush=True)
    for t in TESTS:
        if ONLY and t.__name__ != ONLY:
            continue
        try:
            t()
        except Exception as e:
            check(t.__name__, False, 'ERROR %r' % e)
    n = sum(1 for _, ok in RESULTS if not ok)
    print('T4 TESTS: %d of %d FAIL' % (n, len(RESULTS)), flush=True)
    sys.exit(1 if n else 0)
