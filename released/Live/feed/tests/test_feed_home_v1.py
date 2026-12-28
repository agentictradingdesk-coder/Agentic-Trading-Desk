#!/usr/bin/env python3
"""test_feed_home_v1.py (Live/feed V1.0, LIVE4 30 Oct 2026): the home's own tests, on planted files only (no data, no network).
  python3 -B tests/test_feed_home_v1.py [<work dir>]     prints PASS/FAIL per case and 'TESTS PASS (0 failing)' or 'TESTS FAIL (n failing)'
R1-R8 bin/render_v1.py: the recorder settings keep every key but root and roster_dir; the 5 plists point only at this home and the
settings' values; an existing file is never overwritten; a missing value refuses. S1-S5 feed.sh's settings reader: unknown key, a line
that is not KEY=VALUE, a missing file, OUT inside the home: each REFUSED with exit 2; a good file passes the reader.
J1 (V1.1, LIVE4 30 Oct 17:5xZ) feed.sh submit writes a job the runner takes: integer '# WRITES_MB:' and '# MEM_MB:' header lines and
no forbidden verb (V1.0 wrote '# WRITES_200: 200' and '# 2000_200: 2000': the runner refuses a job without '# WRITES_MB: <integer>').
M1 (V1.2, LIVE4 31 Oct; 'make all the tools run 100% from the release folder'): the Mac settings name no path in
the dev repo (TradingPlatform_repo): the services read and write only their release folder and data folders (V1.1: GATE_DIR).
G1 (V1.3, LIVE4 31 Oct): the gatekeeper's plist runs this home's code/feed_gatekeeper_v4.py (its code by layer in code/); the other 4
services still run their copies in tree/team/FEED. V1.4 (LIVE4 V71 31 Oct): the health's plist runs code/feed_v17_1_health_main.py with
WorkingDirectory code/; the other 3 their copies in tree/team/FEED. V1.5: the availability lane's too. V1.6 (LIVE4 31 Oct): FEED-HL's
plist runs code/feed_v17_hl_main.py with WorkingDirectory code/; FEED-A alone runs its copy in tree/team/FEED (its WorkingDirectory
team/FEED, mapped to tree/team/FEED as before). V1.5 (LIVE4 V71 31 Oct): the availability lane's plist runs
code/feed_v17_3_avail.py with WorkingDirectory code/; the other 2 (FEED-A, FEED-HL) their copies in tree/team/FEED.
V1.7 (LIVE4 helper 31 Oct): FEED-A's plist runs code/feed_v17_2_main.py with WorkingDirectory code/ (G1: every service in code/ now);
R1 counts the stream registry's services (code/fa_l0_streams.py SERVICE_ROWS, 5); the lane's --streams is the registry's list (R8 holds:
the same arguments as installed).
V1.9 (LIVE4_FEEDNEWS 6 Nov 2026; 'FULLY INDEPENDENT ... NEVER DEPEND ON ANYTHING ELSE'): R9 the gatekeeper's plist carries
no --health-dir and no path of the old recorder's journal (R8: its arguments are the installed ones without that pair); H1 a home-relative
ROSTER_DIR (settings/data/roster) is made this home's folder by feed.sh and travels to the rendered settings_prod.json; D1 the release
roster table: DATA_MANIFEST.tsv true (sha16, rows), the recorder's own reader picks the newest list dated on or before the day, a missing
week keeps last week's list, a day before the table refuses; M2 the Mac settings name no OUTSIDE folder for a service (only this home,
the recorder's live folders, and AVAIL_OUT, the lane's own store: ARCHITECTURE.md section 5.5); no JOURNAL_HEALTH key."""
import json, os, plistlib, re, shutil, subprocess, sys, tempfile

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDER = os.path.join(HOME, 'bin', 'render_v1.py')
TPL = os.path.join(HOME, 'tree', 'team', 'FEED', 'launchd', 'settings_prod.json')
sys.path.insert(0, os.path.join(HOME, 'code'))
import fa_l0_streams as REG                                                   # noqa: E402  (V1.7: the services are the registry's)


def env_for(t):
    d = {k: os.path.join(t, 'data', k.lower()) for k in ('S_FEED_ROOT', 'S_ROSTER_DIR', 'S_HEALTH_OUT', 'S_GATE_DIR',      # V1.9: no S_JOURNAL_HEALTH
                                                          'S_AVAIL_OUT', 'S_AVAIL_TMP', 'S_AVAIL_LOGS')}
    d.update(S_PYTHON=os.path.join(t, 'py', 'python3'), FEED_HOME=HOME, S_DISKS='wd=%s/disk' % t)
    return d


def render(t, out, **over):
    e = dict(os.environ); e.update(env_for(t)); e.update(over)
    p = subprocess.run([sys.executable, '-B', RENDER, out], capture_output=True, text=True, env=e)
    return p.returncode, p.stdout + p.stderr


def main(a):
    t = a[0] if a else tempfile.mkdtemp(prefix='feedhome_'); os.makedirs(t, exist_ok=True); res = []
    out = os.path.join(t, 'r1'); os.makedirs(out)
    rc, txt = render(t, out)
    res.append(('R1 render writes the settings json, 5 plists (the registry\'s services) and START.txt', rc == 0 and len(REG.service_labels()) == 5
                and sorted(os.listdir(os.path.join(out, 'launchd'))) == sorted(x + '.plist' for x in REG.service_labels())
                and os.path.isfile(os.path.join(out, 'START.txt'))))
    if rc != 0:                                                               # V1.9: a refused render fails every case below by name, no traceback
        print('RENDER REFUSED rc %s: %s' % (rc, txt.strip()[-300:]))
        for name in ('R2', 'R3', 'R4', 'G1', 'R8', 'R9'):
            res.append(('%s (the render was refused: nothing to check)' % name, False))
        return finish(res, t, a)
    s = json.load(open(os.path.join(out, 'settings_prod.json'))); src = json.load(open(TPL))
    res.append(('R2 settings: root and roster_dir from the settings, every other key unchanged',
                s['root'] == env_for(t)['S_FEED_ROOT'] and s['roster_dir'] == env_for(t)['S_ROSTER_DIR']
                and {k: v for k, v in s.items() if k not in ('root', 'roster_dir')} == {k: v for k, v in src.items() if k not in ('root', 'roster_dir')}))
    allowed = [HOME, t, os.path.expanduser('~')]; bad = []
    for f in sorted(os.listdir(os.path.join(out, 'launchd'))):
        pl = plistlib.load(open(os.path.join(out, 'launchd', f), 'rb'))
        vals = list(pl['ProgramArguments']) + [pl.get('WorkingDirectory', HOME), pl['StandardOutPath'], pl['StandardErrorPath']] + list(pl.get('EnvironmentVariables', {}).values())
        for x in vals:
            if isinstance(x, str) and x.startswith('/') and not any(x == r or x.startswith(r + os.sep) for r in allowed):
                bad.append((f, x))
        if pl['ProgramArguments'][0] != env_for(t)['S_PYTHON'] or not pl['ProgramArguments'][2].startswith(HOME + os.sep):
            bad.append((f, 'python or script'))
    res.append(('R3 every plist path is this home, the settings\' folders or HOME; python from the settings, script from this home', not bad))
    gk = plistlib.load(open(os.path.join(out, 'launchd', 'com.volat.feed_gatekeeper.plist'), 'rb'))
    hl = plistlib.load(open(os.path.join(out, 'launchd', 'com.volat.feed_health_v17_1.plist'), 'rb'))
    res.append(('R4 the patched values travel: FEED_V2_HEALTH to the gatekeeper, FEED_DISKS to health',
                gk['EnvironmentVariables']['FEED_V2_HEALTH'] == os.path.join(env_for(t)['S_FEED_ROOT'], 'health')
                and hl['EnvironmentVariables']['FEED_DISKS'] == env_for(t)['S_DISKS']))
    rc, txt = render(t, out)
    res.append(('R5 a second render into the same (now full) folder: REFUSED, nothing overwritten', rc == 2 and 'empty' in txt))
    out2 = os.path.join(t, 'r2'); os.makedirs(out2)
    rc, txt = render(t, out2, S_GATE_DIR='')
    res.append(('R6 a value missing: REFUSED, exit 2, nothing written', rc == 2 and 'S_GATE_DIR' in txt and not os.listdir(out2)))
    rc, txt = render(t, out2, S_DISKS='')
    res.append(('R7 DISKS missing: REFUSED (health would refuse to start; QUANT 11:24:07Z)', rc == 2 and 'S_DISKS' in txt and not os.listdir(out2)))
    tdir = os.path.join(HOME, 'tree', 'team', 'FEED', 'launchd', 'installed_20261030'); same = True; why = []
    for f in sorted(os.listdir(os.path.join(out, 'launchd'))):
        a_ = plistlib.load(open(os.path.join(out, 'launchd', f), 'rb')); b_ = plistlib.load(open(os.path.join(tdir, f), 'rb'))
        if f == 'com.volat.feed_gatekeeper.plist' and '--health-dir' in b_['ProgramArguments']:           # V1.9: the installed arguments but that pair
            i = b_['ProgramArguments'].index('--health-dir'); b_['ProgramArguments'] = b_['ProgramArguments'][:i] + b_['ProgramArguments'][i + 2:]
        if set(a_) != set(b_):
            same = False; why.append((f, 'keys', sorted(set(a_) ^ set(b_))))
        for k in b_:
            if k in ('ProgramArguments', 'WorkingDirectory', 'StandardOutPath', 'StandardErrorPath', 'EnvironmentVariables', 'UserName', 'GroupName'):
                continue
            if a_.get(k) != b_[k]:
                same = False; why.append((f, k))
        if len(a_['ProgramArguments']) != len(b_['ProgramArguments']) or [x for x, y in zip(a_['ProgramArguments'], b_['ProgramArguments']) if not y.startswith('/') and x != y]:
            same = False; why.append((f, 'arguments'))
        if not set(b_.get('EnvironmentVariables', {})) <= set(a_.get('EnvironmentVariables', {})):
            same = False; why.append((f, 'env'))
    scripts = {f[:-6]: plistlib.load(open(os.path.join(out, 'launchd', f), 'rb'))['ProgramArguments'][2] for f in os.listdir(os.path.join(out, 'launchd'))}
    gks = os.path.join(HOME, 'code', 'feed_gatekeeper_v4.py'); tf = os.path.join(HOME, 'tree', 'team', 'FEED') + os.sep
    hcs = os.path.join(HOME, 'code', 'feed_v17_1_health_main.py')                                                   # V1.4
    hwd = plistlib.load(open(os.path.join(out, 'launchd', 'com.volat.feed_health_v17_1.plist'), 'rb')).get('WorkingDirectory')
    avs = os.path.join(HOME, 'code', 'feed_v17_3_avail.py')                                                         # V1.5
    awd = plistlib.load(open(os.path.join(out, 'launchd', 'com.volat.feed_avail_v17_3_5.plist'), 'rb')).get('WorkingDirectory')
    hls = os.path.join(HOME, 'code', 'feed_v17_hl_main.py')                                                         # V1.6
    hlwd = plistlib.load(open(os.path.join(out, 'launchd', 'com.volat.feed_hl_v17.plist'), 'rb')).get('WorkingDirectory')
    fawd = plistlib.load(open(os.path.join(out, 'launchd', 'com.volat.feed_v2_v17_2d18.plist'), 'rb')).get('WorkingDirectory')
    fas = os.path.join(HOME, 'code', 'feed_v17_2_main.py')                                                          # V1.7
    res.append(('G1 the gatekeeper runs code/feed_gatekeeper_v4.py (V1.3), the health code/feed_v17_1_health_main.py in code/ (V1.4), the availability lane code/feed_v17_3_avail.py in code/ (V1.5), FEED-HL code/feed_v17_hl_main.py in code/ (V1.6), FEED-A code/feed_v17_2_main.py in code/ (V1.7)',
                scripts.pop('com.volat.feed_gatekeeper', '') == gks and os.path.isfile(gks)
                and scripts.pop('com.volat.feed_health_v17_1', '') == hcs and os.path.isfile(hcs) and hwd == os.path.join(HOME, 'code')
                and scripts.pop('com.volat.feed_avail_v17_3_5', '') == avs and os.path.isfile(avs) and awd == os.path.join(HOME, 'code')
                and scripts.pop('com.volat.feed_hl_v17', '') == hls and os.path.isfile(hls) and hlwd == os.path.join(HOME, 'code')
                and scripts.pop('com.volat.feed_v2_v17_2d18', '') == fas and os.path.isfile(fas) and fawd == os.path.join(HOME, 'code')
                and not scripts))
    res.append(('R8 every plist keeps every key of the installed one (ProcessType, LowPriorityIO, ThrottleInterval, Umask, RunAtLoad, Nice ...), the same arguments but paths, and its variables %s' % (why[:3] if why else ''), same))
    gka = gk['ProgramArguments']
    res.append(('R9 (V1.9) the gatekeeper reads no old recorder\'s journal: no --health-dir, no journal_feed path; it judges FEED_ROOT/health (FEED_V2_HEALTH) %s' % gka[3:],
                '--health-dir' not in gka and not [x for x in gka + list(gk['EnvironmentVariables'].values()) if 'journal' in str(x)]
                and '--gate' in gka and gk['EnvironmentVariables']['FEED_V2_HEALTH'] == os.path.join(env_for(t)['S_FEED_ROOT'], 'health')))
    sh = os.path.join(HOME, 'feed.sh')

    def run_sh(content, name):
        p = os.path.join(t, name)
        if content is not None:
            open(p, 'w').write(content)
        r = subprocess.run(['bash', sh, 'read', p, t], capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr
    rc, txt = run_sh('PYTHON=/x\nNOPE=1\n', 's1.env'); res.append(('S1 an unknown settings key: REFUSED exit 2', rc == 2 and 'unknown settings key NOPE' in txt))
    rc, txt = run_sh('PYTHON /x\n', 's2.env'); res.append(('S2 a line that is not KEY=VALUE: REFUSED exit 2', rc == 2 and 'not KEY=VALUE' in txt))
    rc, txt = run_sh(None, 's3.env'); res.append(('S3 no settings file: REFUSED exit 2', rc == 2 and 'not found' in txt))
    p4 = os.path.join(t, 's4.env'); open(p4, 'w').write('PYTHON=%s\nDISKS=NONE\nOUT=%s/out\n' % (sys.executable, HOME))
    r = subprocess.run(['bash', sh, 'units', p4], capture_output=True, text=True)
    res.append(('S4 OUT inside the home: REFUSED exit 2 before any run folder', r.returncode == 2 and 'outside this home' in r.stdout + r.stderr
                and not os.path.exists(os.path.join(HOME, 'out'))))
    open(os.path.join(t, 'RESULT.txt'), 'w').write('planted\n')
    rc, txt = run_sh('# c\n\nPYTHON=/x\nOUT=/tmp/x\n', 's5.env'); res.append(('S5 comments, blank lines and known keys: read prints RESULT.txt', rc == 0 and 'planted' in txt))
    q = os.path.join(t, 'queue'); os.makedirs(os.path.join(q, 'IN'))
    p6 = os.path.join(t, 's6.env'); open(p6, 'w').write('PYTHON=%s\nQUEUE=%s\nMAX_JOB_MIN=60\nOUT=%s/out6\n' % (sys.executable, q, t))
    r = subprocess.run(['bash', sh, 'submit', p6, 'units', '20269999'], capture_output=True, text=True)
    jp = os.path.join(q, 'IN', '20269999_judge_LIVE4_feed_units.job.sh'); jt = open(jp).read() if os.path.exists(jp) else ''
    hdr = bool(re.search(r'^# WRITES_MB: \d+$', jt, re.M) and re.search(r'^# MEM_MB: \d+$', jt, re.M))
    verbs = re.findall(r'\b(rm|sleep|git|sudo|dd|timeout|alarm)\b', jt)
    res.append(('J1 submit writes a job the runner takes: integer # WRITES_MB and # MEM_MB headers, no forbidden verb %s' % (verbs or ''),
                r.returncode == 0 and hdr and not verbs))
    # H1 (V1.9): feed.sh render with a home-relative ROSTER_DIR: the rendered recorder settings name this home's settings/data/roster
    rd = os.path.join(t, 'render_h1'); ph = os.path.join(t, 'h1.env'); dd = env_for(t)
    open(ph, 'w').write(''.join('%s=%s\n' % kv for kv in (
        ('PYTHON', sys.executable), ('FEED_ROOT', dd['S_FEED_ROOT']), ('ROSTER_DIR', 'settings/data/roster'), ('HEALTH_OUT', dd['S_HEALTH_OUT']),
        ('GATE_DIR', dd['S_GATE_DIR']), ('AVAIL_OUT', dd['S_AVAIL_OUT']), ('AVAIL_TMP', dd['S_AVAIL_TMP']), ('AVAIL_LOGS', dd['S_AVAIL_LOGS']),
        ('DISKS', 'NONE'), ('RENDER_DIR', rd), ('OUT', os.path.join(t, 'out_h1')))))
    r = subprocess.run(['bash', sh, 'render', ph], capture_output=True, text=True, cwd=t)
    got = [os.path.join(rd, x, 'settings_prod.json') for x in (sorted(os.listdir(rd)) if os.path.isdir(rd) else [])]
    rj = json.load(open(got[-1])) if got and os.path.isfile(got[-1]) else {}
    res.append(('H1 (V1.9) a home-relative ROSTER_DIR is this home\'s settings/data/roster in the rendered settings_prod.json %s' % (rj.get('roster_dir') or (r.stdout + r.stderr)[-300:]),
                r.returncode == 0 and rj.get('roster_dir') == os.path.join(HOME, 'settings', 'data', 'roster')))
    # D1 (V1.9): the release roster table
    dm = os.path.join(HOME, 'settings', 'data', 'DATA_MANIFEST.tsv'); okm = os.path.isfile(dm); rows_ok = []
    if okm:
        import hashlib
        for ln in open(dm).read().splitlines()[1:]:
            c = ln.split('\t'); fp = os.path.join(HOME, 'settings', 'data', c[0])
            n = sum(1 for x in open(fp) if x.strip() and not x.startswith('#')) - 1 if os.path.isfile(fp) else -1
            rows_ok.append(os.path.isfile(fp) and hashlib.sha256(open(fp, 'rb').read()).hexdigest()[:16] == c[1] and str(n) == c[2])
    sys.path.insert(0, os.path.join(HOME, 'tree', 'team', 'FEED', 'code'))
    try:
        import feed_v2_main as M
        rdir = os.path.join(HOME, 'settings', 'data', 'roster')
        f1, s1 = M.roster_symbols(rdir, '20261106'); f2, s2 = M.roster_symbols(rdir, '20261116')
        try:
            M.roster_symbols(rdir, '20261101'); early = False
        except M.SettingsError:
            early = True
        rost = (f1, len(s1), f2 == f1 and s2 == s1, early)
    except Exception as e:                                                    # noqa: BLE001  (the case fails, its reason printed)
        rost = ('ERROR %r' % e,)
    res.append(('D1 (V1.9) the release roster table: DATA_MANIFEST.tsv true; 20261106 -> ROSTER_20261102.csv 85 coins; 20261116 (no file for the week of 9 Nov) keeps it; 20261101 refuses %s' % (rost,),
                okm and rows_ok and all(rows_ok) and rost == ('ROSTER_20261102.csv', 85, True, True)))
    mac = os.path.join(HOME, 'settings', 'SETTINGS_MAC_MINI.env')
    dev = [l.strip() for l in open(mac) if '=' in l and not l.startswith('#') and 'TradingPlatform_repo' in l.split('=', 1)[1]]
    res.append(('M1 the Mac settings name no path in the dev repo (TradingPlatform_repo) %s' % (dev or ''), not dev))
    kv = dict(l.strip().split('=', 1) for l in open(mac) if '=' in l and not l.startswith('#'))
    ssd = os.path.dirname(kv.get('FEED_ROOT', '/x/feed_v2')); live = ('feed_v2', 'feed_v2_health', 'feed_gate', 'feed_avail_logs')
    out_kind = []
    for k in ('FEED_ROOT', 'ROSTER_DIR', 'HEALTH_OUT', 'GATE_DIR', 'AVAIL_TMP', 'AVAIL_LOGS'):
        v = kv.get(k, '')
        if v.startswith('/') and not (v.startswith(ssd + '/') and v[len(ssd) + 1:].split('/')[0] in live):
            out_kind.append((k, v))
    if 'JOURNAL_HEALTH' in kv:
        out_kind.append(('JOURNAL_HEALTH', kv['JOURNAL_HEALTH']))
    lane_tpl = plistlib.load(open(os.path.join(HOME, 'tree', 'team', 'FEED', 'launchd', 'installed_20261030', 'com.volat.feed_avail_v17_3_5.plist'), 'rb'))
    lane_out = lane_tpl['ProgramArguments'][lane_tpl['ProgramArguments'].index('--out') + 1]
    if kv.get('AVAIL_OUT') != lane_out:                                       # R1 A6: the full path: the folder the installed lane writes (its OWN store)
        out_kind.append(('AVAIL_OUT', kv.get('AVAIL_OUT')))
    res.append(('M2 (V1.9) the Mac settings name no OUTSIDE folder for a service (this home, the recorder\'s live folders, AVAIL_OUT the lane\'s own store) %s' % (out_kind or ''), not out_kind))
    return finish(res, t, a)


def finish(res, t, a):
    bad = 0
    for name, ok in res:
        bad += not ok; print('%s %s' % ('PASS' if ok else 'FAIL', name))
    if not a:
        shutil.rmtree(t, ignore_errors=True)
    print('TESTS %s (%d failing)' % ('PASS' if not bad else 'FAIL', bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
