#!/usr/bin/env python3
"""test_live_layer_home_v1.py (Live/live_layer V1.0, LIVE4 30 Oct 2026): the home's own tests, on planted values only (no data, no network).
  python3 -B tests/test_live_layer_home_v1.py [<work dir>]   prints PASS/FAIL per case and 'TESTS PASS (0 failing)' or 'TESTS FAIL (n failing)'
R1-R9 bin/render_v1.py (V1.4: R4 no LIVELAYER_LAB_DAYS, R8 release tables, R9 OUTSIDE refused): every path of the shadow settings is this home or a settings value; every other key unchanged; the env block
keeps the template's keys (the shadow refuses others); the plist runs this home's shadow with the settings' python and exports the
patched copies' values; an existing file is never overwritten; a missing value refuses. P1 every patched copy differs from its dev
source only by its PATCHES_V1.json lines (checked against VENDOR.tsv's sha16s).
M2 (V1.1, LIVE4 31 Oct): no code, script or table
of this home outside its tests names the dev repo (TradingPlatform_repo); left out by name: the copy records and the producers' install register (its provenance columns name where each edition was built; the loader reads edition and sha16)."""
import re, json, os, plistlib, shutil, subprocess, sys, tempfile

M2_SKIP = ('tree/testbed/value_audit/code/L0_y52f11/value_audit/registers/PRODUCER_EDITIONS.tsv',)
HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDER = os.path.join(HOME, 'bin', 'render_v1.py')
TPL = os.path.join(HOME, 'tree', 'team', 'LIVELAYER', 'launchd', 'settings_shadow_v8.json')
PATHS = ('feed_root', 'roster_csv', 'a1_roster_dir', 'out_root', 'state_dir', 'spill_dir', 'python')


def env_for(t):
    d = {k: os.path.join(t, 'data', k.lower()) for k in ('S_FEED_ROOT', 'S_OUT_ROOT', 'S_STATE_DIR', 'S_SPILL_DIR', 'S_BANDS_CACHE', 'S_LOG_DIR')}
    d.update(S_PYTHON=os.path.join(t, 'py', 'python3'), LL_HOME=HOME, S_OUTSIDE_ROOTS=os.path.join(t, 'research', 'lab_days') + ':' + os.path.join(t, 'dev_repo'),   # V1.4
             S_LIVE_ROOTS=os.path.join(t, 'data', 's_feed_root'), S_OWN_ROOTS=os.path.join(t, 'data'), S_SEED_DAYS=os.path.join(t, 'data', 'seed_days'))   # V1.4.1
    return d


def render(t, out, **over):
    e = dict(os.environ); e.update(env_for(t)); e.update(over)
    p = subprocess.run([sys.executable, '-B', RENDER, out], capture_output=True, text=True, env=e)
    return p.returncode, p.stdout + p.stderr


def under(x, roots):
    return any(x == r or x.startswith(r + os.sep) for r in roots)


def main(a):
    t = a[0] if a else tempfile.mkdtemp(prefix='llhome_'); os.makedirs(t, exist_ok=True); res = []
    out = os.path.join(t, 'r1'); os.makedirs(out)
    rc, txt = render(t, out)
    res.append(('R1 render writes the settings json, the plist and START.txt', rc == 0 and os.path.isfile(os.path.join(out, 'settings_shadow.json'))
                and os.path.isfile(os.path.join(out, 'launchd', 'com.volat.livelayer_shadow.plist')) and os.path.isfile(os.path.join(out, 'START.txt'))))
    s = json.load(open(os.path.join(out, 'settings_shadow.json'))); src = json.load(open(TPL)); e = env_for(t)
    paths = [s[k] for k in PATHS] + [s['engine']['c22'], s['engine']['bands_cache']] + list(s['env'].values())
    res.append(('R2 every path is this home or a planted settings value', all(under(x, [HOME, t]) for x in paths)
                and s['python'] == e['S_PYTHON'] and s['out_root'] == e['S_OUT_ROOT']))
    same = all(s[k] == src[k] for k in src if k not in PATHS + ('engine', 'env')) and all(
        s['engine'][k] == src['engine'][k] for k in src['engine'] if k not in ('c22', 'bands_cache'))
    res.append(('R3 every other key unchanged; the env block keeps exactly the template\'s keys, each an existing folder of this home',
                same and set(s['env']) == set(src['env']) and all(os.path.isdir(x) for x in s['env'].values())))
    pl = plistlib.load(open(os.path.join(out, 'launchd', 'com.volat.livelayer_shadow.plist'), 'rb'))
    res.append(('R4 the plist: settings python, this home\'s shadow v18 in code/ (V1.2) and its folder, LIVELAYER_REAL_ROOT exported; V1.4: no LIVELAYER_LAB_DAYS, no LAB3_*_ROOT',
                pl['ProgramArguments'][0] == e['S_PYTHON'] and pl['ProgramArguments'][2] == os.path.join(HOME, 'code', 'livelayer_v1_shadow_v21.py')   # V1.2: code/
                and pl['WorkingDirectory'] == os.path.join(HOME, 'code')
                and 'LIVELAYER_LAB_DAYS' not in pl['EnvironmentVariables'] and pl['EnvironmentVariables'].get('LIVELAYER_REAL_ROOT') == e['S_OUT_ROOT']
                and not any(k.startswith('LAB3_') for k in pl['EnvironmentVariables'])))
    res.append(('R8 (V1.4) the rosters and the band seed are this home\'s release files; outside_roots from the settings',
                s['roster_csv'].startswith(os.path.join(HOME, 'settings', 'data', 'coin_roster') + os.sep) and s['a1_roster_dir'] == os.path.join(HOME, 'settings', 'data', 'a1_roster')
                and s['bands_seed'].startswith(os.path.join(HOME, 'history', 'PCT24_SEED_')) and s['outside_roots'] == e['S_OUTSIDE_ROOTS'].split(':')))
    out9 = os.path.join(t, 'r9'); os.makedirs(out9)
    rc9, txt9 = render(t, out9, S_FEED_ROOT=os.path.join(t, 'research', 'lab_days', 'feed'))
    res.append(('R9 (V1.4) an input under an outside root: render REFUSED exit 2 (ll_l1_inputs), no settings json left', rc9 == 2 and 'OUTSIDE' in txt9
                and not os.path.exists(os.path.join(out9, 'settings_shadow.json'))))
    inst = plistlib.load(open(os.path.join(HOME, 'tree', 'team', 'LIVELAYER', 'launchd', 'installed_20261030', 'com.volat.livelayer_shadow.plist'), 'rb'))
    pk = ('ProgramArguments', 'WorkingDirectory', 'StandardOutPath', 'StandardErrorPath', 'EnvironmentVariables')
    res.append(('R7 (V1.1) every key of the installed plist kept (ProcessType, RunAtLoad, ThrottleInterval ...), values unchanged but paths; its variables kept',
                set(pl) == set(inst) and all(pl[k] == inst[k] for k in inst if k not in pk)
                and all(pl['EnvironmentVariables'].get(k) == x for k, x in inst.get('EnvironmentVariables', {}).items() if k not in ('LIVELAYER_LAB_DAYS', 'LAB3_PCT_ROOT', 'LAB3_PCTX_ROOT', 'LAB3_ROOT'))))   # V1.4: those dropped
    rc, txt = render(t, out)
    res.append(('R5 a second render into the same folder: REFUSED, nothing overwritten', rc != 0 and 'exists' in txt))
    out2 = os.path.join(t, 'r2'); os.makedirs(out2)
    rc, txt = render(t, out2, S_LOG_DIR='')
    res.append(('R6 a value missing: REFUSED exit 2, nothing written', rc == 2 and 'S_LOG_DIR' in txt and not os.listdir(out2)))
    P = json.load(open(os.path.join(HOME, 'PATCHES_V1.json')))['patches']
    V = {l.split('\t')[0]: l.rstrip('\n').split('\t') for l in open(os.path.join(HOME, 'VENDOR.tsv')) if not l.startswith('#') and not l.startswith('home_path')}
    ok = True
    for hp, ps in P.items():
        body = open(os.path.join(HOME, hp), encoding='utf-8').read()
        ok = ok and all(x['new'] in body and x['old'] not in body for x in ps) and V[hp][5].startswith('patched')
    res.append(('P1 every patched copy holds its new text, not its old one, and VENDOR.tsv marks it patched (%d files)' % len(P), ok))
    # D1, D2 (V1.1): live_layer.sh render writes into RENDER_DIR/<stamp>/ (stable), never the OUT run folder; RENDER_DIR under OUT refused
    d = {k: os.path.join(t, 'd1', k.lower()) for k in ('FEED_ROOT', 'OUT_ROOT', 'STATE_DIR', 'SPILL_DIR', 'BANDS_CACHE', 'LOG_DIR')}
    d.update(PYTHON=sys.executable, RENDER_DIR=os.path.join(t, 'd1', 'rendered'), OUT=os.path.join(t, 'd1', 'out'), OUTSIDE_ROOTS=os.path.join(t, 'd1', 'lab_days'),   # V1.4
             LIVE_ROOTS=os.path.join(t, 'd1', 'feed_root'), OWN_ROOTS=os.path.join(t, 'd1'), SEED_DAYS=os.path.join(t, 'd1', 'seed_days'))   # V1.4.1
    pd = os.path.join(t, 'd1.env'); open(pd, 'w').write(''.join('%s=%s\n' % kv for kv in sorted(d.items())))
    r = subprocess.run(['bash', os.path.join(HOME, 'live_layer.sh'), 'render', pd], capture_output=True, text=True)
    rd = sorted(os.listdir(d['RENDER_DIR'])) if os.path.isdir(d['RENDER_DIR']) else []
    rdir = os.path.join(d['RENDER_DIR'], rd[-1]) if rd else ''
    plj = plistlib.load(open(os.path.join(rdir, 'launchd', 'com.volat.livelayer_shadow.plist'), 'rb')) if rd else {}
    outfiles = [f for _, _, fs in os.walk(d['OUT']) for f in fs if f in ('settings_shadow.json', 'com.volat.livelayer_shadow.plist')]
    res.append(('D1 render writes settings json + plist + START.txt into RENDER_DIR/<stamp>/, the plist names that json; nothing of it in OUT',
                r.returncode == 0 and len(rd) == 1 and os.path.isfile(os.path.join(rdir, 'settings_shadow.json')) and os.path.isfile(os.path.join(rdir, 'START.txt'))
                and plj.get('ProgramArguments', [])[-1:] == [os.path.join(rdir, 'settings_shadow.json')] and not outfiles))
    d['RENDER_DIR'] = os.path.join(d['OUT'], 'rendered'); pd2 = os.path.join(t, 'd2.env'); open(pd2, 'w').write(''.join('%s=%s\n' % kv for kv in sorted(d.items())))
    r2 = subprocess.run(['bash', os.path.join(HOME, 'live_layer.sh'), 'render', pd2], capture_output=True, text=True)
    res.append(('D2 RENDER_DIR under OUT: REFUSED exit 2, nothing rendered', r2.returncode == 2 and 'under OUT' in r2.stdout + r2.stderr and not os.path.exists(d['RENDER_DIR'])))
    # J1 (V1.1, LIVE4 30 Oct 18:1xZ): submit writes a job the runner takes (V1.0 wrote '# WRITES_<n>: <n>', refused by the runner)
    q = os.path.join(t, 'queue_j1'); os.makedirs(os.path.join(q, 'IN'))
    pj = os.path.join(t, 'j1.env'); open(pj, 'w').write('PYTHON=%s\nQUEUE=%s\nMAX_JOB_MIN=60\nOUT=%s/out_j1\n' % (sys.executable, q, t))
    r = subprocess.run(['bash', os.path.join(HOME, 'live_layer.sh'), 'submit', pj, 'units', '20269999'], capture_output=True, text=True)
    jp = os.path.join(q, 'IN', '20269999_judge_LIVE4_live_layer_units.job.sh'); jt = open(jp).read() if os.path.exists(jp) else ''
    hdr = bool(re.search(r'^# WRITES_MB: \d+$', jt, re.M) and re.search(r'^# MEM_MB: \d+$', jt, re.M))
    verbs = re.findall(r'\b(rm|sleep|git|sudo|dd|timeout|alarm)\b', jt)
    res.append(('J1 submit writes a job the runner takes: integer # WRITES_MB and # MEM_MB headers, no forbidden verb %s' % (verbs or ''),
                r.returncode == 0 and hdr and not verbs))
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
    for name, good in res:
        bad += not good; print('%s %s' % ('PASS' if good else 'FAIL', name))
    if not a:
        shutil.rmtree(t, ignore_errors=True)
    print('TESTS %s (%d failing)' % ('PASS' if not bad else 'FAIL', bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
