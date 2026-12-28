#!/usr/bin/env python3
"""mutants_api_log_v1.py (UI, 22 Oct 2026; 6.2d): do test_api_log_v1's tests catch faults in the staged u2_server.py api_log? Each mutant
is ONE exact text change (it must match once, else STALE); the tests must FAIL on it. Not a mutant here: the lock (a race the tests cannot
force every run; the lock stays by design and A5 runs 8 threads at once).
USE: python3 -B mutants_api_log_v1.py <staged u2_server.py> <test_api_log_v1.py> <scratch dir>     exit 0 = every mutant killed"""
import os, subprocess, sys, tempfile

MUTANTS = [
    ('M1 do_GET does not log', "            api_log(self, self.path)                               # 6.2d", "            pass  # 6.2d"),
    ('M2 the header on every line', "f.write(('\\t'.join(API_LOG_COLS) + '\\n' if new else '')", "f.write(('\\t'.join(API_LOG_COLS) + '\\n')"),
    ('M3 tabs kept', "return str(x or '').replace('\\t', ' ')", "return str(x or '')"),
    ('M4 said on every failure', "        if not _API_WARNED:\n", "        if True:\n"),
    ('M5 one file for ever', "'API_LOG_%s.tsv' % time.strftime('%Y%m%d', now)", "'API_LOG.tsv'"),
    ('M6 the path without its query', "row = (time.strftime('%Y-%m-%dT%H:%M:%SZ', now), path,", "row = (time.strftime('%Y-%m-%dT%H:%M:%SZ', now), path.split('?')[0],"),
]


def main():
    mod, test, scratch = sys.argv[1:4]
    src = open(mod).read()
    killed = surv = stale = 0
    for name, old, new in MUTANTS:
        if src.count(old) != 1:
            print('STALE %s: the text matches %d times' % (name, src.count(old)), flush=True); stale += 1; continue
        d = tempfile.mkdtemp(prefix='mut_api_', dir=scratch)
        with open(os.path.join(d, 'u2_server.py'), 'w') as f:
            f.write(src.replace(old, new))
        r = subprocess.run([sys.executable, '-B', test, d, scratch], capture_output=True, text=True)
        fails = [l.split(' ', 2)[1] for l in r.stdout.splitlines() if l.startswith('FAIL')]
        if r.returncode != 0:
            killed += 1; print('KILLED %s by %s' % (name, ', '.join(fails) or 'an error'), flush=True)
        else:
            surv += 1; print('SURVIVED %s' % name, flush=True)
    print('MUTANTS %d killed, %d survived, %d stale of %d' % (killed, surv, stale, len(MUTANTS)), flush=True)
    return 0 if surv == 0 and stale == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
