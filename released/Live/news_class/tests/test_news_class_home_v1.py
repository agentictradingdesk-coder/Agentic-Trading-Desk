#!/usr/bin/env python3
"""test_news_class_home_v1.py (Live/news_class V1.0, LIVE4 30 Oct 2026): the home's own tests, on planted values only.
  python3 -B tests/test_news_class_home_v1.py [<work dir>]   prints PASS/FAIL per case and 'TESTS PASS (0 failing)' or 'TESTS FAIL (n failing)'
R1 the plist runs this home's news_class_run_v1.py with the settings' python, --mode COLD --calendar V4; R2 every path is this home or
a settings value; R3 the patched copies find the news feed reader and the news reader inside this home; R4 an existing file is never
overwritten; R5 a missing value refuses.
M2 (V1.1, LIVE4 31 Oct): no code, script or table
of this home outside its tests names the dev repo (TradingPlatform_repo); left out by name: the copy records and nothing else.
V1.2 (LIVE4 31 Oct): the classifier's own code is code/ (R1, R3); R3 finds news_feed V1.2's reader copy (tree/team/LIVE4/homes/news_feed/code).
V1.4 (LIVE4_FEEDNEWS 6 Nov 2026; 'FULLY INDEPENDENT ... NEVER DEPEND ON ANYTHING ELSE'): H1 a home-relative ROSTER_DIR
(settings/data/roster) is made this home's folder by news_class.sh and is the plist's --rosters; D1 the release roster table:
DATA_MANIFEST.tsv true (sha16, rows) and the classifier's own reader (nc_l2_inputs.rosters) reads 85 coins of the week of 2 Nov from it;
M3 the Mac settings give the service a home-relative ROSTER_DIR and the tests a home-relative TEST_ROSTER_DIR (tests/fixtures/roster, the
history rosters copied once, MANIFEST_ROSTER.tsv true). R1 review asks (LIVE4_REVIEW, REVIEW_V1_4_R1): W1 a missing week keeps last
week's list (nc_l2_inputs.roster_in_force, the one definition the service, the history run and now.json use); H2 a home-relative value
with '..' is refused (it could leave the home)."""
import re, os, plistlib, shutil, subprocess, sys, tempfile

M2_SKIP = ()
HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDER = os.path.join(HOME, 'bin', 'render_v1.py')
NC = os.path.join(HOME, 'code')                                            # V1.2


def render(t, out, **over):
    e = dict(os.environ); e.update(S_PYTHON=os.path.join(t, 'py', 'python3'), S_NEWS_ROOT=os.path.join(t, 'news'), S_CLASS_ROOT=os.path.join(t, 'cls'),
                                   S_ROSTER_DIR=os.path.join(t, 'roster'), S_FOR_ROOT=os.path.join(t, 'for'), NC_HOME=HOME); e.update(over)
    p = subprocess.run([sys.executable, '-B', RENDER, out], capture_output=True, text=True, env=e)
    return p.returncode, p.stdout + p.stderr


def main(a):
    t = a[0] if a else tempfile.mkdtemp(prefix='nchome_'); os.makedirs(t, exist_ok=True); res = []
    out = os.path.join(t, 'r1'); os.makedirs(out)
    rc, txt = render(t, out)
    pl = plistlib.load(open(os.path.join(out, 'launchd', 'com.volat.news_class.plist'), 'rb')) if rc == 0 else {}
    ar = pl.get('ProgramArguments', [])
    res.append(('R1 settings python, this home\'s news_class_run_v1.py, --mode COLD --calendar V4', rc == 0 and ar[0] == os.path.join(t, 'py', 'python3')
                and ar[2] == os.path.join(NC, 'news_class_run_v1.py') and ar[ar.index('--mode') + 1] == 'COLD' and ar[ar.index('--calendar') + 1] == 'V4'))
    vals = [x for x in ar[1:] if x.startswith('/')] + [pl.get('WorkingDirectory', ''), pl.get('StandardOutPath', ''), pl.get('StandardErrorPath', '')]
    res.append(('R2 every path is this home or a planted settings value', bool(vals) and all(x.startswith(HOME + os.sep) or x.startswith(t + os.sep) for x in vals)))
    src = open(os.path.join(NC, 'news_class_run_v1.py')).read() + open(os.path.join(NC, 'history_run_v1.py')).read()
    ok = '/Users/' not in src.split('import adapters_v1')[0] and os.path.isfile(os.path.join(HOME, 'tree', 'team', 'LIVE4', 'homes', 'news_feed', 'code', 'news_feed_read.py')) \
        and os.path.isfile(os.path.join(HOME, 'tree', 'team', 'LAYERS', 'tools', 'news_reader_v3', 'prod_reader_news_v3.py'))
    res.append(('R3 the run script names no machine path before its imports; the feed reader and the news reader are in this home', ok))
    rc, txt = render(t, out); res.append(('R4 a second render into the same folder: REFUSED', rc != 0 and 'exists' in txt))
    out3 = os.path.join(t, 'r3'); os.makedirs(out3); rc, txt = render(t, out3, S_FOR_ROOT='')
    res.append(('R5 a value missing: REFUSED exit 2, nothing written', rc == 2 and 'S_FOR_ROOT' in txt and not os.listdir(out3)))
    # R6 (V1.1): the rendered plist keeps every key of the plist AS INSTALLED, with the same values except the paths
    inst = plistlib.load(open(os.path.join(HOME, 'tree', 'team', 'RESEARCH', 'tools', 'news_class', 'launchd', 'installed_20261030', 'com.volat.news_class.plist'), 'rb'))
    paths = ('ProgramArguments', 'WorkingDirectory', 'StandardOutPath', 'StandardErrorPath')
    res.append(('R6 every key of the installed plist kept (ProcessType, LowPriorityIO, RunAtLoad, ThrottleInterval ...), values unchanged but paths',
                bool(pl) and set(pl) == set(inst) and all(pl[k] == inst[k] for k in inst if k not in paths)))
    # J1 (V1.1, LIVE4 30 Oct 18:1xZ): submit writes a job the runner takes (V1.0 wrote '# WRITES_<n>: <n>', refused by the runner)
    q = os.path.join(t, 'queue_j1'); os.makedirs(os.path.join(q, 'IN'))
    pj = os.path.join(t, 'j1.env'); open(pj, 'w').write('PYTHON=%s\nQUEUE=%s\nMAX_JOB_MIN=60\nOUT=%s/out_j1\n' % (sys.executable, q, t))
    r = subprocess.run(['bash', os.path.join(HOME, 'news_class.sh'), 'submit', pj, 'units', '20269999'], capture_output=True, text=True)
    jp = os.path.join(q, 'IN', '20269999_judge_LIVE4_news_class_units.job.sh'); jt = open(jp).read() if os.path.exists(jp) else ''
    hdr = bool(re.search(r'^# WRITES_MB: \d+$', jt, re.M) and re.search(r'^# MEM_MB: \d+$', jt, re.M))
    verbs = re.findall(r'\b(rm|sleep|git|sudo|dd|timeout|alarm)\b', jt)
    res.append(('J1 submit writes a job the runner takes: integer # WRITES_MB and # MEM_MB headers, no forbidden verb %s' % (verbs or ''),
                r.returncode == 0 and hdr and not verbs))
    # H1 (V1.4): news_class.sh render with a home-relative ROSTER_DIR: the plist's --rosters is this home's settings/data/roster
    ph = os.path.join(t, 'h1.env')
    open(ph, 'w').write('PYTHON=%s\nNEWS_ROOT=%s\nCLASS_ROOT=%s\nROSTER_DIR=settings/data/roster\nFOR_ROOT=%s\nOUT=%s\n' % (
        sys.executable, os.path.join(t, 'news'), os.path.join(t, 'cls'), os.path.join(t, 'for'), os.path.join(t, 'out_h1')))
    r = subprocess.run(['bash', os.path.join(HOME, 'news_class.sh'), 'render', ph], capture_output=True, text=True, cwd=t)
    got = []
    for root, _, files in os.walk(os.path.join(t, 'out_h1')):
        got += [os.path.join(root, f) for f in files if f == 'com.volat.news_class.plist']
    ah = plistlib.load(open(got[0], 'rb'))['ProgramArguments'] if got else []
    rh = ah[ah.index('--rosters') + 1] if '--rosters' in ah else (r.stdout + r.stderr)[-300:]
    res.append(('H1 (V1.4) a home-relative ROSTER_DIR is this home\'s settings/data/roster in the plist (--rosters %s)' % rh,
                r.returncode == 0 and rh == os.path.join(HOME, 'settings', 'data', 'roster')))
    # D1 (V1.4): the release roster table and the classifier's own reader
    import hashlib
    dm = os.path.join(HOME, 'settings', 'data', 'DATA_MANIFEST.tsv'); rows_ok = []
    if os.path.isfile(dm):
        for ln in open(dm).read().splitlines()[1:]:
            c = ln.split('\t'); fp = os.path.join(HOME, 'settings', 'data', c[0])
            n = sum(1 for x in open(fp) if x.strip() and not x.startswith('#')) - 1 if os.path.isfile(fp) else -1
            rows_ok.append(os.path.isfile(fp) and hashlib.sha256(open(fp, 'rb').read()).hexdigest()[:16] == c[1] and str(n) == c[2])
    sys.path.insert(0, NC)
    try:
        from nc_l2_inputs import rosters
        ro = rosters(os.path.join(HOME, 'settings', 'data', 'roster'))
        got_ro = sorted((d, len(cs), sha) for d, (cs, sha) in ro.items())
    except Exception as e:                                                    # noqa: BLE001  (the case fails, its reason printed)
        got_ro = ['ERROR %r' % e]
    res.append(('D1 (V1.4) the release roster table: DATA_MANIFEST.tsv true; the classifier\'s reader finds the week of 2 Nov, 85 coins %s' % got_ro,
                bool(rows_ok) and all(rows_ok) and got_ro == [(20261102, 85, '61a18d1c8d12bd1e')]))
    kv = dict(l.strip().split('=', 1) for l in open(os.path.join(HOME, 'settings', 'SETTINGS_MAC_MINI.env')) if '=' in l and not l.startswith('#'))
    fm = os.path.join(HOME, 'tests', 'fixtures', 'roster', 'MANIFEST_ROSTER.tsv'); fx_ok = []
    if os.path.isfile(fm):
        for ln in open(fm).read().splitlines()[1:]:
            c = ln.split('\t'); fp = os.path.join(HOME, 'tests', 'fixtures', 'roster', c[0])
            fx_ok.append(os.path.isfile(fp) and hashlib.sha256(open(fp, 'rb').read()).hexdigest()[:16] == c[1])
    res.append(('M3 (V1.4) the Mac settings: ROSTER_DIR %s and TEST_ROSTER_DIR %s, both this home\'s (home-relative); the %d test rosters match MANIFEST_ROSTER.tsv' % (
                kv.get('ROSTER_DIR'), kv.get('TEST_ROSTER_DIR'), len(fx_ok)),
                kv.get('ROSTER_DIR') == 'settings/data/roster' and kv.get('TEST_ROSTER_DIR') == 'tests/fixtures/roster' and len(fx_ok) == 57 and all(fx_ok)))
    # W1 (V1.4, R1 ask 3): a missing week keeps last week's list (the one rule the service, the history run and now.json use)
    try:
        from nc_l2_inputs import roster_in_force
        one = rosters(os.path.join(HOME, 'settings', 'data', 'roster'))
        many = rosters(os.path.join(HOME, 'tests', 'fixtures', 'roster'))
        w1 = [roster_in_force(one, d) for d in (20261102, 20261108, 20261109, 20261116, 20261101)] + \
             [roster_in_force(many, d) for d in (20251005, 20251006, 20251012, 20261101, 20261104, 20261231, 20261026, 20261102)]
    except Exception as e:                                                    # noqa: BLE001  (the case fails, its reason printed)
        w1 = ['ERROR %r' % e]
    res.append(('W1 (V1.4) a missing week keeps last week\'s list: %s' % w1,
                w1 == [20261102] * 5 + [20251006, 20251006, 20251006, 20261026, 20261102, 20261102, 20261026, 20261102]))   # the Monday itself takes its own list
    # H2 (V1.4, R1 ask 4): a home-relative value with '..' is refused before any run folder
    p2 = os.path.join(t, 'h2.env')
    open(p2, 'w').write('PYTHON=%s\nNEWS_ROOT=%s\nCLASS_ROOT=%s\nROSTER_DIR=../../x\nFOR_ROOT=%s\nOUT=%s\n' % (
        sys.executable, os.path.join(t, 'news'), os.path.join(t, 'cls'), os.path.join(t, 'for'), os.path.join(t, 'out_h2')))
    r2 = subprocess.run(['bash', os.path.join(HOME, 'news_class.sh'), 'render', p2], capture_output=True, text=True, cwd=t)
    res.append(('H2 (V1.4) ROSTER_DIR=../../x is refused (exit 2, nothing rendered)', r2.returncode == 2 and 'inside this home' in r2.stdout + r2.stderr
                and not os.path.exists(os.path.join(t, 'out_h2'))))
    devref = []                                                 # M2 (V1.1, LIVE4 31 Oct): no dev-repo path left in the code
    for root, dirs, files in os.walk(HOME):
        rel_root = os.path.relpath(root, HOME)
        dirs[:] = sorted(d for d in dirs if d not in ('.twins', '__pycache__', 'tests', 'settings') and not d.startswith('.'))
        for f in sorted(files):
            rel = os.path.normpath(os.path.join(rel_root, f))
            if (not f.endswith(('.py', '.sh', '.json', '.tsv', '.txt')) or f.startswith(('test_', 'RELEASE_')) or rel in M2_SKIP
                    or f in ('VENDOR.tsv', 'VENDOR_PLAN.tsv', 'PATCHES_V1.json', 'PATH_ALLOW.tsv')):
                continue
            if 'TradingPlatform_repo' in open(os.path.join(root, f), encoding='utf-8', errors='replace').read():
                devref.append(rel)
    res.append(('M2 no code, script or table of this home outside its tests names the dev repo (TradingPlatform_repo) %s' % (devref[:4] or ''), not devref))
    bad = 0
    for name, ok in res:
        bad += not ok; print('%s %s' % ('PASS' if ok else 'FAIL', name))
    if not a:
        shutil.rmtree(t, ignore_errors=True)
    print('TESTS %s (%d failing)' % ('PASS' if not bad else 'FAIL', bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
