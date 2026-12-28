"""TEST2 run_teeth_gate_v4 (23 Oct 2026): the load gate tests on the oracle: CONTROL must pass; each mutant of oracle_gate_v4.MUTANTS
must FAIL at least one test. One process at a time (the suite takes well under a second). Writes nothing but stdout."""
import os, re, subprocess, sys

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
import oracle_gate_v4 as O


def run(m):
    env = dict(os.environ, GATE_TARGET='oracle', GATE_MUTANT=m, PYTHONDONTWRITEBYTECODE='1')
    p = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', HERE], cwd=HERE, env=env, capture_output=True, text=True)
    return p.returncode, sorted(set(re.findall(r'FAILED \S+::(\S+)', p.stdout))), (p.stdout.strip().splitlines() or [''])[-1]


ok = True; caught = 0
for m in [''] + list(O.MUTANTS):
    rc, failed, tail = run(m)
    good = rc == 0 if not m else (rc != 0 and bool(failed)); ok &= good; caught += bool(m and good)
    print('%-20s %s rc=%d caught_by=%s | %s' % (m or 'CONTROL', 'OK ' if good else 'BAD', rc, ','.join(failed) or '-', tail))
print('TEETH', 'PASS' if ok else 'FAIL', '(control passes, %d of %d mutants caught)' % (caught, len(O.MUTANTS)))
sys.exit(0 if ok else 1)
