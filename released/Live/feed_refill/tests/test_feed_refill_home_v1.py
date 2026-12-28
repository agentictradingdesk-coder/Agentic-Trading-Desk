#!/usr/bin/env python3
"""test_feed_refill_home_v1.py (Live/feed_refill V1.0, LIVE4 30 Oct 2026): the home's own tests, planted settings only (no data, no network).
  python3 -B tests/test_feed_refill_home_v1.py [<work dir>]   prints PASS/FAIL per case and 'TESTS PASS (0 failing)' or 'TESTS FAIL (n failing)'
S1 an unknown settings key, S2 a line that is not KEY=VALUE, S3 OUT inside the home: REFUSED exit 2 before any run folder;
F1 refill with a bad day, F2 refill of a day with no marks file, F3 refill with a cache folder missing: REFUSED exit 2, no run folder;
F4 submit refill without a QUEUE: REFUSED exit 2.
M1 (V1.1, LIVE4 31 Oct; 'make all the tools run 100% from the release folder'): the Mac settings name no path in
the dev repo (TradingPlatform_repo) (V1.0: GATE_FILE in team/FEED/stops)."""
import os, shutil, subprocess, sys, tempfile

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SH = os.path.join(HOME, 'feed_refill.sh')


def run(t, text, *args):
    p = os.path.join(t, 's.env'); open(p, 'w').write(text)
    r = subprocess.run(['bash', SH] + list(args[:1]) + [p] + list(args[1:]), capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def main(a):
    t = a[0] if a else tempfile.mkdtemp(prefix='frhome_'); os.makedirs(t, exist_ok=True); res = []
    for d in ('feed/marks', 'trades', 'agg', 'refill', 'out'):
        os.makedirs(os.path.join(t, d), exist_ok=True)
    open(os.path.join(t, 'gate.txt'), 'w').write('RUN\n')
    good = 'PYTHON=%s\nFEED_ROOT=%s/feed\nGATE_FILE=%s/gate.txt\nCACHE_TRADES=%s/trades\nCACHE_AGG=%s/agg\nREFILL_OUT=%s/refill\nOUT=%s/out\n' % ((sys.executable,) + (t,) * 6)
    rc, out = run(t, 'PYTHON=/x\nNOPE=1\n', 'check'); res.append(('S1 an unknown settings key: REFUSED exit 2', rc == 2 and 'unknown settings key NOPE' in out))
    rc, out = run(t, 'PYTHON /x\n', 'check'); res.append(('S2 a line that is not KEY=VALUE: REFUSED exit 2', rc == 2 and 'not KEY=VALUE' in out))
    rc, out = run(t, good.replace('OUT=%s/out' % t, 'OUT=%s/out' % HOME), 'units')
    res.append(('S3 OUT inside the home: REFUSED exit 2, nothing made', rc == 2 and 'outside this home' in out and not os.path.exists(os.path.join(HOME, 'out'))))
    rc, out = run(t, good, 'refill', '2026103'); res.append(('F1 refill with a bad day: REFUSED exit 2', rc == 2 and 'YYYYMMDD' in out))
    rc, out = run(t, good, 'refill', '20261029'); res.append(('F2 refill of a day with no marks file: REFUSED exit 2', rc == 2 and 'no marks file' in out))
    open(os.path.join(t, 'feed', 'marks', 'marks_2026-10-29.tsv'), 'w').write('planted\n')
    rc, out = run(t, good.replace('%s/agg' % t, '%s/nowhere' % t), 'refill', '20261029')
    res.append(('F3 refill with a cache folder missing: REFUSED exit 2, no run folder', rc == 2 and 'CACHE_AGG missing' in out and not os.listdir(os.path.join(t, 'out'))))
    rc, out = run(t, good, 'submit', 'refill', '20261029'); res.append(('F4 submit without a QUEUE: REFUSED exit 2', rc == 2 and 'QUEUE' in out))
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
