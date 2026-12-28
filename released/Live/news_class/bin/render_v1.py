"""render_v1.py (Live/news_class V1.0, LIVE4 30 Oct 2026; V1.2 31 Oct: the code is in code/): writes this machine's launchd plist for the news classifier
from the settings, pointing at this home. Called by `news_class.sh render` (values as S_<KEY>, the home as NC_HOME). Nothing is installed or
started: the files are written to the run folder only.
  python3 -B bin/render_v1.py <run folder>
Writes launchd/com.volat.news_class.plist (the service as installed on 30 Oct, installed_20261030/: --mode COLD --calendar V4, with this
home's news_class_run_v1.py, NEWS_ROOT as --feed-root, CLASS_ROOT as --root, CLASS_ROOT/STOP, CLASS_ROOT/logs, ROSTER_DIR, FOR_ROOT)
and START.txt. Exit 0 written; 2 refused (a value missing, a file exists).
V1.4 (LIVE4_FEEDNEWS 6 Nov 2026): ROSTER_DIR is the service's roster, the release table settings/data/roster (news_class.sh makes a
home-relative value absolute: the rendering home, the release); the history rosters of the tests are TEST_ROSTER_DIR, never the service's."""
import os, plistlib, shlex, sys

KEYS = ('S_PYTHON', 'S_NEWS_ROOT', 'S_CLASS_ROOT', 'S_ROSTER_DIR', 'S_FOR_ROOT', 'NC_HOME')


def write_new(p, data):
    if os.path.exists(p):
        raise SystemExit('REFUSED: %s exists' % p)
    with open(p, 'xb') as f:
        f.write(data)


def main(a):
    if len(a) != 1:
        print(__doc__); return 2
    out = os.path.abspath(a[0]); v = {k: os.environ.get(k, '') for k in KEYS}
    miss = [k for k in KEYS if not v[k]]
    if miss:
        print('REFUSED: values missing: %s' % ','.join(miss)); return 2
    if not os.path.isdir(out):
        print('REFUSED: no run folder %s' % out); return 2
    H = v['NC_HOME']; nc = os.path.join(H, 'code'); root = v['S_CLASS_ROOT']                       # V1.2: the classifier's own code
    args = [v['S_PYTHON'], '-B', os.path.join(nc, 'news_class_run_v1.py'), '--feed-root', v['S_NEWS_ROOT'], '--root', root,
            '--rosters', v['S_ROSTER_DIR'], '--for-root', v['S_FOR_ROOT'], '--stop-file', os.path.join(root, 'STOP'), '--mode', 'COLD', '--calendar', 'V4']
    # V1.1 (LIVE4 30 Oct 18:2xZ): start from the plist AS INSTALLED (installed_20261030/) so every key it holds is kept (ProcessType,
    # LowPriorityIO, RunAtLoad, ThrottleInterval, Nice, KeepAlive; V1.0 dropped the first four); only the paths are this home's
    base = plistlib.load(open(os.path.join(H, 'tree', 'team', 'RESEARCH', 'tools', 'news_class', 'launchd', 'installed_20261030', 'com.volat.news_class.plist'), 'rb'))
    pl = dict(base); pl.update(Label='com.volat.news_class', WorkingDirectory=nc, ProgramArguments=args, StandardOutPath=os.path.join(root, 'logs', 'news_class.out.log'),
                               StandardErrorPath=os.path.join(root, 'logs', 'news_class.err.log'), EnvironmentVariables=dict(base.get('EnvironmentVariables', {}), PYTHONDONTWRITEBYTECODE='1'))
    os.makedirs(os.path.join(out, 'launchd'), exist_ok=True)
    write_new(os.path.join(out, 'launchd', pl['Label'] + '.plist'), plistlib.dumps(pl))
    write_new(os.path.join(out, 'START.txt'), ('news classifier from home %s (rendered, not installed)\n\n%s (LaunchAgent)\n  cd %s && %s\n' % (
        H, pl['Label'], shlex.quote(nc), ' '.join(shlex.quote(x) for x in args))).encode())
    print('RENDERED 1 plist into %s' % out)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
