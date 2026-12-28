"""TEST2 run_all_v2 (= v1 on test_oracle_v2, the producers' expectations; env LIVELAYER_A1PROD, LIVELAYER_PX3S too). v1: runs test_oracle_v1 then every test_LT*.py in order, each in its own process, and prints each test's ONE line
and a total. Usage: python3 run_all_v1.py [<SCOUT alarms dir>]   env: LIVELAYER_ENGINE (LIVE4's engine; unset = the oracle),
LIVELAYER_C22 (c22 import root), LIVELAYER_SCOUT_ALARMS. Exit 0 only when every test PASSES (L-T13 SKIP without c22 counts as FAIL)."""
import glob, os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
SC = sys.argv[1] if len(sys.argv) > 1 else os.environ.get('LIVELAYER_SCOUT_ALARMS', '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/RESEARCH/tools/alarms')


def main():
    py = sys.executable; res = []
    tests = [('ORACLE', [py, '-B', os.path.join(HERE, 'test_oracle_v2.py'), SC, os.environ.get('LIVELAYER_C22', '')])]
    for f in sorted(glob.glob(os.path.join(HERE, 'test_LT*.py')), key=lambda p: int(re.search(r'LT(\d+)', p).group(1))):
        tests.append((os.path.basename(f), [py, '-B', f]))
    for name, cmd in tests:
        t0 = time.time(); p = subprocess.run(cmd, capture_output=True, text=True)
        last = (p.stdout.strip().splitlines() or ['(no output) ' + p.stderr.strip()[-200:]])[-1]
        res.append((name, p.returncode == 0, last, time.time() - t0)); print('%-34s %5.1f s  %s' % (name, time.time() - t0, last), flush=True)
    n = sum(r[1] for r in res)
    print('ALL %s: %d of %d PASS (%s)' % ('PASS' if n == len(res) else 'FAIL', n, len(res), 'ENGINE ' + os.environ['LIVELAYER_ENGINE'] if os.environ.get('LIVELAYER_ENGINE') else 'ORACLE'))
    sys.exit(0 if n == len(res) else 1)


if __name__ == '__main__':
    main()
