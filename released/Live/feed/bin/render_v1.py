"""render_v1.py (Live/feed V1.0, LIVE4 30 Oct 2026; TEST, NOT REVIEWED): writes this machine's files for the feed services from the
settings, all pointing at this home. Called by `feed.sh render` (which reads the settings file and passes the values as S_<KEY>, the
home as FEED_HOME). Nothing is installed, loaded or started.
  python3 -B bin/render_v1.py <render folder>
The render folder is RENDER_DIR/<stamp> (a stable folder on the machine's own disk, never a scratch or run folder: the recorder reads its
settings json from there for as long as it runs; agent review 30 Oct, blocker 5). Writes into it:
  settings_prod.json    the recorders' settings (FEED-A and FEED-HL): the home's copy tree/team/FEED/launchd/settings_prod.json with
                        root = FEED_ROOT and roster_dir = ROSTER_DIR; every other key unchanged (the signed loader refuses unknown keys)
  launchd/<label>.plist the 5 services AS INSTALLED on 30 Oct (tree/team/FEED/launchd/installed_20261030/, read from the Mac): every key
                        kept (ProcessType, LowPriorityIO, ThrottleInterval, Umask, RunAtLoad, Nice ...; agent review blocker 4); only the
                        machine strings change: each Mac path of the template is mapped to this home or a settings value (longest
                        prefix first), UserName/GroupName/HOME to the user who renders; a Mac path left unmapped REFUSES the render;
                        the variables the patched copies require are added (FEED_V2_HEALTH to the gatekeeper, FEED_DISKS to health)
  START.txt             each service's environment and command line, for a hand start or a review
V1.3 (LIVE4 31 Oct 2026): the gatekeeper's script maps to this home's code/feed_gatekeeper_v4.py (its code by layer in code/); the
other services' scripts still map into tree/team/FEED.
V1.4 (LIVE4 V71 31 Oct 2026): the health's script and WorkingDirectory map to this home's code/ (feed_v17_1_health_main.py, its code by
layer in code/): the template's release_v17_1_1 folder is code/.
V1.5 (LIVE4 V71 31 Oct 2026): the availability lane's script and WorkingDirectory map to this home's code/ (feed_v17_3_avail.py, its
code by layer in code/; its seal twin stays in tree/team/FEED/release_v17_3_2, found by the entry): the template's release_v17_3_2
folder is code/. The lane's --code-sha16 argument (RELEASE_V1_7_3_2, the AVAIL.tsv code_sha16 field) is kept as installed.
V1.6 (LIVE4 31 Oct 2026): FEED-HL's script maps to this home's code/feed_v17_hl_main.py (the Hyperliquid recorder's code by layer in
code/; its signed library stays in tree/team/FEED/code, found by the entry) and its WorkingDirectory to code/ (the installed plist names
team/FEED, which FEED-A's plist names too, so the HL label is mapped by WORKDIR, not by a prefix); its --settings is the rendered json.
V1.7 (LIVE4 helper 31 Oct 2026; DESIGN_feed_V1_7_fa.md): FEED-A's script maps to this home's code/feed_v17_2_main.py (its glue by layer
in code/fa_*; the signed library stays in tree/team/FEED/code) and its WorkingDirectory to code/ (WORKDIR, as FEED-HL); SERVICES is the
stream registry's (code/fa_l0_streams.py SERVICE_ROWS) and the lane's --streams the registry's lane list: both the values installed
on 30 Oct (tests/fa/test_registry_v1.py T7), so a new stream or service is a registry row, not an edit here.
V1.9 (LIVE4_FEEDNEWS 6 Nov 2026; 'FULLY INDEPENDENT ... NEVER DEPEND ON ANYTHING ELSE'): the gatekeeper's --health-dir
its value (the old recorder's journal, _feed_ssd/journal_feed/health, retired 30 Oct) are dropped from its arguments (DROP_ARGS): the
service judges FEED_ROOT/health only (FEED_V2_HEALTH); the settings key JOURNAL_HEALTH is gone. roster_dir comes from ROSTER_DIR as
before; feed.sh gives it as an absolute path (a home-relative ROSTER_DIR, settings/data/roster, names the rendering home: the release).
Exit 0 written; 2 refused (run as root, a value missing, a file exists, an unmapped machine path)."""
import getpass, grp, json, os, plistlib, shlex, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'code'))   # V1.7: the stream registry
import fa_l0_streams as REG                                               # noqa: E402

KEYS = ('S_PYTHON', 'S_FEED_ROOT', 'S_ROSTER_DIR', 'S_HEALTH_OUT', 'S_GATE_DIR', 'S_AVAIL_OUT', 'S_AVAIL_TMP',
        'S_AVAIL_LOGS', 'S_DISKS', 'FEED_HOME')                                  # V1.9: S_JOURNAL_HEALTH gone
MAC_PY = '/Library/Frameworks/Python.framework/Versions/3.11/bin/python3'
MAC_F = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/FEED'
MAC_SSD = '${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd'
SERVICES = REG.service_labels()                                           # V1.7: the registry's SERVICE_ROWS (R14), the same 5 in order
LANE = 'com.volat.feed_avail_v17_3_5'                                      # its --streams is the registry's lane list (R12)
ADD_ENV = {'com.volat.feed_gatekeeper': lambda v: {'FEED_V2_HEALTH': os.path.join(v['S_FEED_ROOT'], 'health')},
           'com.volat.feed_health_v17_1': lambda v: {'FEED_DISKS': v['S_DISKS']}}
DROP_ARGS = {'com.volat.feed_gatekeeper': ('--health-dir',)}               # V1.9: an option and its value left out of the arguments
WORKDIR = {'com.volat.feed_hl_v17': lambda v: os.path.join(v['FEED_HOME'], 'code'),     # V1.6: a label whose folder no prefix tells apart
           'com.volat.feed_v2_v17_2d18': lambda v: os.path.join(v['FEED_HOME'], 'code')}  # V1.7: FEED-A's code/ (its template names team/FEED too)


def mapping(v, js):
    """(Mac prefix, this machine's value), longest prefix first"""
    m = [(MAC_F + '/launchd/settings_prod.json', js), (MAC_F + '/stops', v['S_GATE_DIR']), (MAC_F, os.path.join(v['FEED_HOME'], 'tree', 'team', 'FEED')),
         (MAC_F + '/code/feed_gatekeeper_v4.py', os.path.join(v['FEED_HOME'], 'code', 'feed_gatekeeper_v4.py')),      # V1.3: code/
         (MAC_F + '/release_v17_1_1', os.path.join(v['FEED_HOME'], 'code')),                                         # V1.4: the health's code/
         (MAC_F + '/release_v17_3_2', os.path.join(v['FEED_HOME'], 'code')),                                         # V1.5: the lane's code/
         (MAC_F + '/release_v17_1/feed_v17_hl_main.py', os.path.join(v['FEED_HOME'], 'code', 'feed_v17_hl_main.py')),  # V1.6: FEED-HL's code/
         (MAC_F + '/release_v17_2/feed_v17_2_main.py', os.path.join(v['FEED_HOME'], 'code', 'feed_v17_2_main.py')),  # V1.7: FEED-A's code/
         (MAC_SSD + '/feed_v2_health', v['S_HEALTH_OUT']),
         (MAC_SSD + '/feed_avail_logs', v['S_AVAIL_LOGS']), (MAC_SSD + '/feed_v2', v['S_FEED_ROOT']),
         ('${DATA_DRIVE}/research/current/feed_avail', v['S_AVAIL_OUT']), ('${DATA_DRIVE}/judge_scratch/work_FEED/tmp', v['S_AVAIL_TMP']),
         (MAC_PY, v['S_PYTHON']), ('${HOME_DIR}', os.path.expanduser('~'))]
    return sorted(m, key=lambda x: -len(x[0]))


def remap(x, m, bad):
    if not isinstance(x, str):
        return x
    for old, new in m:
        if x == old or (x.startswith(old + '/') and old != '${HOME_DIR}'):     # the user's home maps only as itself (HOME)
            return new + x[len(old):]
    if x.startswith(('/Users/', '/Volumes/', '/opt/', '/Library/')):
        bad.append(x)
    return x


def drop_args(args, options):
    """the arguments without each named option and the value after it (V1.9)"""
    out, skip = [], False
    for x in args:
        if skip:
            skip = False; continue
        if x in options:
            skip = True; continue
        out.append(x)
    return out


def write_new(p, data):
    if os.path.exists(p):
        raise SystemExit('REFUSED: %s exists' % p)
    with open(p, 'xb') as f:
        f.write(data)


def main(a):
    if len(a) != 1:
        print(__doc__); return 2
    if os.geteuid() == 0:
        print('REFUSED: render as the user the services run as, not as root (UserName, GroupName and HOME come from the user who renders)'); return 2
    out = os.path.abspath(a[0]); v = {k: os.environ.get(k, '') for k in KEYS}
    miss = [k for k in KEYS if not v[k]]
    if miss:
        print('REFUSED: values missing: %s' % ','.join(miss)); return 2
    if not os.path.isdir(out) or os.listdir(out):
        print('REFUSED: the render folder must exist and be empty: %s' % out); return 2
    FD = os.path.join(v['FEED_HOME'], 'tree', 'team', 'FEED'); tdir = os.path.join(FD, 'launchd', 'installed_20261030')
    js = os.path.join(out, 'settings_prod.json'); m = mapping(v, js)
    s = json.load(open(os.path.join(FD, 'launchd', 'settings_prod.json')))
    if set(('root', 'roster_dir')) - set(s):
        print('REFUSED: the settings template has no root or roster_dir'); return 2
    s['root'] = v['S_FEED_ROOT']; s['roster_dir'] = v['S_ROSTER_DIR']
    plists, bad = [], []
    for label in SERVICES:
        t = plistlib.load(open(os.path.join(tdir, label + '.plist'), 'rb'))
        if t.get('Label') != label:
            print('REFUSED: template %s holds Label %r' % (label, t.get('Label'))); return 2
        t['ProgramArguments'] = drop_args(t['ProgramArguments'], DROP_ARGS.get(label, ()))
        t['ProgramArguments'] = [remap(x, m, bad) for x in t['ProgramArguments']]
        if label == LANE and '--streams' in t['ProgramArguments']:                 # V1.7 (R12): the lane takes the registry's list
            t['ProgramArguments'][t['ProgramArguments'].index('--streams') + 1] = REG.lane_streams()
        for k in ('WorkingDirectory', 'StandardOutPath', 'StandardErrorPath'):
            if k in t:
                t[k] = remap(t[k], m, bad)
        if label in WORKDIR and 'WorkingDirectory' in t:
            t['WorkingDirectory'] = WORKDIR[label](v)
        env = {k: remap(x, m, bad) for k, x in t.get('EnvironmentVariables', {}).items()}
        env.update(ADD_ENV.get(label, lambda v: {})(v))
        if 'HOME' in env:
            env['HOME'] = os.path.expanduser('~')
        t['EnvironmentVariables'] = env
        if 'UserName' in t:
            t['UserName'] = getpass.getuser()
        if 'GroupName' in t:
            t['GroupName'] = grp.getgrgid(os.getgid()).gr_name
        plists.append(t)
    if bad:
        print('REFUSED: Mac paths in the templates with no mapping (add a settings key or a mapping): %s' % sorted(set(bad))); return 2
    write_new(js, (json.dumps(s, indent=2) + '\n').encode())
    os.makedirs(os.path.join(out, 'launchd')); lines = []
    for t in plists:
        write_new(os.path.join(out, 'launchd', t['Label'] + '.plist'), plistlib.dumps(t))
        envs = ' '.join('%s=%s' % (k, shlex.quote(x)) for k, x in sorted(t['EnvironmentVariables'].items()))
        lines.append('%s (%s)\n  cd %s && env %s %s\n' % (t['Label'], 'LaunchDaemon: install as root' if 'UserName' in t else 'LaunchAgent',
                                                          shlex.quote(t.get('WorkingDirectory', '/')), envs, ' '.join(shlex.quote(x) for x in t['ProgramArguments'])))
    write_new(os.path.join(out, 'START.txt'), ('feed services from home %s (rendered, not installed; every key as installed on 30 Oct)\n\n' % v['FEED_HOME'] + '\n'.join(lines)).encode())
    print('RENDERED settings_prod.json and %d plists into %s' % (len(plists), out))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
