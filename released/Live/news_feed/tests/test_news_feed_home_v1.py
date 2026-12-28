#!/usr/bin/env python3
"""test_news_feed_home_v1.py (Live/news_feed V1.2, LIVE4 31 Oct 2026; V1.0 30 Oct): the home's own tests, on planted values only.
  python3 -B tests/test_news_feed_home_v1.py [<work dir>]   prints PASS/FAIL per case and 'TESTS PASS (0 failing)' or 'TESTS FAIL (n failing)'
R1 the plist runs this home's code/news_feed.py (V1.2) with the settings' python, this home's aggregator and its pin; R2 every path is this home or
a settings value; R3 --gate only when GATE_FILE is set; R4 an existing file is never overwritten; R5 a missing value refuses;
A1 the aggregator copy has the sha16 news_feed.py pins (41bc350b2e766a8e).
M1 (V1.1, LIVE4 31 Oct; 'make all the tools run 100% from the release folder'): the Mac settings name no path in
the dev repo (TradingPlatform_repo) (V1.0: GATE_FILE in team/FEED/stops)."""
import re, hashlib, os, plistlib, shutil, subprocess, sys, tempfile

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDER = os.path.join(HOME, 'bin', 'render_v1.py')
AGG = os.path.join(HOME, 'tree', '_runtime', 'tools', 'news_pull', 'aggregator.py')


def render(t, out, **over):
    e = dict(os.environ); e.update(S_PYTHON=os.path.join(t, 'py', 'python3'), S_NEWS_ROOT=os.path.join(t, 'news'),
                                   S_GATE_FILE=os.path.join(t, 'gate', 'BACKFILL_GATE.txt'), NF_HOME=HOME); e.update(over)
    p = subprocess.run([sys.executable, '-B', RENDER, out], capture_output=True, text=True, env=e)
    return p.returncode, p.stdout + p.stderr


def main(a):
    t = a[0] if a else tempfile.mkdtemp(prefix='nfhome_'); os.makedirs(t, exist_ok=True); res = []
    out = os.path.join(t, 'r1'); os.makedirs(out)
    rc, txt = render(t, out)
    pl = plistlib.load(open(os.path.join(out, 'launchd', 'com.volat.news_feed.plist'), 'rb')) if rc == 0 else {}
    ar = pl.get('ProgramArguments', [])
    res.append(('R1 settings python, this home\'s news_feed.py, its aggregator copy and the pin', rc == 0 and ar[0] == os.path.join(t, 'py', 'python3')
                and ar[2] == os.path.join(HOME, 'code', 'news_feed.py') and AGG in ar and '41bc350b2e766a8e' in ar))   # V1.2: code/ (was tree/team/LIVE4/tools/news_feed)
    vals = [x for x in ar[1:] if x.startswith('/')] + [pl.get('WorkingDirectory', ''), pl.get('StandardOutPath', ''), pl.get('StandardErrorPath', '')]
    res.append(('R2 every path is this home or a planted settings value', all(x.startswith(HOME + os.sep) or x.startswith(t + os.sep) for x in vals)))
    out2 = os.path.join(t, 'r2'); os.makedirs(out2); rc2, _ = render(t, out2, S_GATE_FILE='')
    ar2 = plistlib.load(open(os.path.join(out2, 'launchd', 'com.volat.news_feed.plist'), 'rb'))['ProgramArguments'] if rc2 == 0 else ['--gate']
    res.append(('R3 --gate GATE_FILE when set, no --gate when empty', '--gate' in ar and '--gate' not in ar2))
    rc, txt = render(t, out); res.append(('R4 a second render into the same folder: REFUSED', rc != 0 and 'exists' in txt))
    out3 = os.path.join(t, 'r3'); os.makedirs(out3); rc, txt = render(t, out3, S_NEWS_ROOT='')
    res.append(('R5 a value missing: REFUSED exit 2, nothing written', rc == 2 and 'S_NEWS_ROOT' in txt and not os.listdir(out3)))
    res.append(('A1 the aggregator copy has the pinned sha16 41bc350b2e766a8e', hashlib.sha256(open(AGG, 'rb').read()).hexdigest()[:16] == '41bc350b2e766a8e'))
    # R6 (V1.1): the rendered plist keeps every key of the plist AS INSTALLED, with the same values except the paths
    inst = plistlib.load(open(os.path.join(HOME, 'tree', 'team', 'LIVE4', 'tools', 'news_feed', 'launchd', 'installed_20261030', 'com.volat.news_feed.plist'), 'rb'))
    paths = ('ProgramArguments', 'WorkingDirectory', 'StandardOutPath', 'StandardErrorPath')
    res.append(('R6 every key of the installed plist kept (ProcessType, LowPriorityIO, RunAtLoad, ThrottleInterval ...), values unchanged but paths',
                bool(pl) and set(pl) == set(inst) and all(pl[k] == inst[k] for k in inst if k not in paths)))
    # J1 (V1.1, LIVE4 30 Oct 18:1xZ): submit writes a job the runner takes (V1.0 wrote '# WRITES_<n>: <n>', refused by the runner)
    q = os.path.join(t, 'queue_j1'); os.makedirs(os.path.join(q, 'IN'))
    pj = os.path.join(t, 'j1.env'); open(pj, 'w').write('PYTHON=%s\nQUEUE=%s\nMAX_JOB_MIN=60\nOUT=%s/out_j1\n' % (sys.executable, q, t))
    r = subprocess.run(['bash', os.path.join(HOME, 'news_feed.sh'), 'submit', pj, 'units', '20269999'], capture_output=True, text=True)
    jp = os.path.join(q, 'IN', '20269999_judge_LIVE4_news_feed_units.job.sh'); jt = open(jp).read() if os.path.exists(jp) else ''
    hdr = bool(re.search(r'^# WRITES_MB: \d+$', jt, re.M) and re.search(r'^# MEM_MB: \d+$', jt, re.M))
    verbs = re.findall(r'\b(rm|sleep|git|sudo|dd|timeout|alarm)\b', jt)
    res.append(('J1 submit writes a job the runner takes: integer # WRITES_MB and # MEM_MB headers, no forbidden verb %s' % (verbs or ''),
                r.returncode == 0 and hdr and not verbs))
    mac = os.path.join(HOME, 'settings', 'SETTINGS_MAC_MINI.env')
    dev = [l.strip() for l in open(mac) if '=' in l and not l.startswith('#') and 'TradingPlatform_repo' in l.split('=', 1)[1]]
    res.append(('M1 the Mac settings name no path in the dev repo (TradingPlatform_repo) %s' % (dev or ''), not dev))
    bad = 0
    for name, ok in res:
        bad += not ok; print('%s %s' % ('PASS' if ok else 'FAIL', name))
    if not a:
        shutil.rmtree(t, ignore_errors=True)
    print('TESTS %s (%d failing)' % ('PASS' if not bad else 'FAIL', bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
