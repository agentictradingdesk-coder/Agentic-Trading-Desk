"""render_v1.py (Live/news_feed V1.2, LIVE4 31 Oct 2026; V1.0 30 Oct; TEST): writes this machine's launchd plist for the news feed from
the settings, pointing at this home. Called by `news_feed.sh render` (values as S_<KEY>, the home as NF_HOME). Nothing is installed or
started: the files are written to the run folder only.
  python3 -B bin/render_v1.py <run folder>
Writes launchd/com.volat.news_feed.plist (the service as installed on 30 Oct, installed_20261030/, with this home's code/news_feed.py and
aggregator copy, the pin 41bc350b2e766a8e, NEWS_ROOT, NEWS_ROOT/STOP, NEWS_ROOT/logs and, when set, --gate GATE_FILE: the installed
service names no --gate and takes news_feed.py's default, the dev tree's team/FEED/stops/BACKFILL_GATE.txt; in a home that default
would point inside the home, so the gate is named) and START.txt. Exit 0 written; 2 refused (a value missing, a file exists)."""
import os, plistlib, shlex, sys

KEYS = ('S_PYTHON', 'S_NEWS_ROOT', 'NF_HOME')


def write_new(p, data):
    if os.path.exists(p):
        raise SystemExit('REFUSED: %s exists' % p)
    with open(p, 'xb') as f:
        f.write(data)


def main(a):
    if len(a) != 1:
        print(__doc__); return 2
    out = os.path.abspath(a[0]); v = {k: os.environ.get(k, '') for k in KEYS + ('S_GATE_FILE',)}
    miss = [k for k in KEYS if not v[k]]
    if miss:
        print('REFUSED: values missing: %s' % ','.join(miss)); return 2
    if not os.path.isdir(out):
        print('REFUSED: no run folder %s' % out); return 2
    H = v['NF_HOME']; nf = os.path.join(H, 'code'); root = v['S_NEWS_ROOT']        # V1.2: the feed's code by layer (was tree/team/LIVE4/tools/news_feed)
    args = [v['S_PYTHON'], '-B', os.path.join(nf, 'news_feed.py'), '--root', root,
            '--agg', os.path.join(H, 'tree', '_runtime', 'tools', 'news_pull', 'aggregator.py'), '--agg-sha', '41bc350b2e766a8e',
            '--stop-file', os.path.join(root, 'STOP')]
    if v['S_GATE_FILE']:
        args += ['--gate', v['S_GATE_FILE']]
    # V1.1 (LIVE4 30 Oct 18:2xZ): start from the plist AS INSTALLED (installed_20261030/) so every key it holds is kept (ProcessType,
    # LowPriorityIO, RunAtLoad, ThrottleInterval, Nice, KeepAlive; V1.0 dropped the first four); only the paths are this home's
    base = plistlib.load(open(os.path.join(H, 'tree', 'team', 'LIVE4', 'tools', 'news_feed', 'launchd', 'installed_20261030', 'com.volat.news_feed.plist'), 'rb'))
    pl = dict(base); pl.update(Label='com.volat.news_feed', WorkingDirectory=nf, ProgramArguments=args, StandardOutPath=os.path.join(root, 'logs', 'news_feed.out.log'),
                               StandardErrorPath=os.path.join(root, 'logs', 'news_feed.err.log'), EnvironmentVariables=dict(base.get('EnvironmentVariables', {}), PYTHONDONTWRITEBYTECODE='1'))
    os.makedirs(os.path.join(out, 'launchd'), exist_ok=True)
    write_new(os.path.join(out, 'launchd', pl['Label'] + '.plist'), plistlib.dumps(pl))
    write_new(os.path.join(out, 'START.txt'), ('news feed from home %s (rendered, not installed)\n\n%s (LaunchAgent)\n  cd %s && %s\n' % (
        H, pl['Label'], shlex.quote(nf), ' '.join(shlex.quote(x) for x in args))).encode())
    print('RENDERED 1 plist into %s' % out)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
