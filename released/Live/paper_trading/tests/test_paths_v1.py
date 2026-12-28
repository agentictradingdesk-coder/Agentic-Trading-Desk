"""test_paths_v1.py (Live/paper_trading V1.0, a LIVE4 helper, 1 Nov 2026): PASS RULE 7, the path scan of the whole home.
  P1 bin/path_scan_v1.py (the home kit's scan): no machine path outside PATH_ALLOW.tsv in any .py .sh .json .tsv .txt of the home
  P2 the dev repo's name (written here in two halves, so this file never holds it) is in no .py .sh .json .tsv .txt of the home,
     settings/ included
  P3 the scan has teeth: a planted machine path and a planted dev repo name, in a scratch copy laid out like the home, are both found
  python3 -B tests/test_paths_v1.py <scratch folder>"""
import os
import shutil
import subprocess
import sys

TESTS = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(TESTS)
REPO = 'TradingPlatform' + '_repo'
EXT = ('.py', '.sh', '.json', '.tsv', '.txt')
SKIP = {'.twins', '__pycache__', '.git'}


def repo_name_hits(root):
    hits = []
    for d, ds, fs in os.walk(root):
        ds[:] = [x for x in ds if x not in SKIP]
        for f in fs:
            if f.endswith(EXT):
                p = os.path.join(d, f)
                with open(p, encoding='utf-8', errors='replace') as fh:
                    if REPO in fh.read():
                        hits.append(os.path.relpath(p, root))
    return hits


def scan(root):
    p = subprocess.run([sys.executable, '-B', os.path.join(HOME, 'bin', 'path_scan_v1.py'), root], capture_output=True, text=True)
    return p.returncode, p.stdout.strip().splitlines()[-1] if p.stdout.strip() else p.stderr.strip()


def main(argv):
    work = os.path.abspath(argv[0]) if argv else None
    bad = 0
    rc, last = scan(HOME)
    print('P1 %s' % last); bad += rc != 0
    hits = repo_name_hits(HOME)
    print('P2 dev repo name: %d files%s' % (len(hits), (': ' + ' '.join(hits)) if hits else '')); bad += bool(hits)
    if work:
        if os.path.exists(work):
            shutil.rmtree(work)
        os.makedirs(os.path.join(work, 'code'))
        with open(os.path.join(work, 'code', 'x.py'), 'w') as f:
            f.write("ROOT = '%sUsers/someone/planted'\nNAME = '%s'\n" % ('/', REPO))
        rc2, last2 = scan(work)
        caught1 = rc2 != 0; caught2 = repo_name_hits(work) == [os.path.join('code', 'x.py')]
        print('P3 teeth: planted machine path %s, planted repo name %s' % ('CAUGHT' if caught1 else 'MISSED', 'CAUGHT' if caught2 else 'MISSED'))
        bad += (not caught1) + (not caught2)
    print('PATHS %s' % ('OK' if not bad else 'FAIL'))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
