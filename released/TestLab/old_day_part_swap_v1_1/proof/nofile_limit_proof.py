"""Ruling 13 proof: take_part_locks on 14 planted days x 55 part locks, run in child processes.

(a) soft limit 256, hard high: all 770 locks held, no reason. (b) hard 300, below the need 834: the decision 3 reason,
no lock held. Prints PASS or FAIL per case. Text for the tester's tests/test_extra_nofile_limit.py.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
N_DAYS = 14
N_PARTS = 55
NEED = N_DAYS * N_PARTS + 64

CHILD = r'''
import json, resource, sys, types
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import rs_plan
root, soft, hard = Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
resource.setrlimit(resource.RLIMIT_NOFILE, (soft, hard))
ctx = rs_plan.Ctx(args=types.SimpleNamespace(), stamp='t')
for i in range(int(sys.argv[5])):
    day = '202611%02d' % (i + 1)
    d = root / ('day=' + day)
    for j in range(int(sys.argv[6])):
        part = d / ('P%02d' % j)
        part.mkdir(parents=True)
        (part / 'index.json').write_text('{}')
        (d / ('.lock_P%02d' % j)).write_text('')
    ctx.days.append(day)
    ctx.real[day] = d
rs_plan.take_part_locks(ctx)
print(json.dumps({'held': len(ctx.held), 'reasons': ctx.reasons,
                  'soft': resource.getrlimit(resource.RLIMIT_NOFILE)[0]}))
'''


def run_child(root, soft, hard):
    """take_part_locks under the given limits in a child; its result"""
    res = subprocess.run([sys.executable, '-c', CHILD, str(HOME / 'src'), str(root), str(soft), str(hard),
                          str(N_DAYS), str(N_PARTS)], capture_output=True, text=True, timeout=120, check=False)
    if res.returncode != 0:
        return {'error': res.stderr[-1000:]}
    return json.loads(res.stdout.strip().splitlines()[-1])


def main():
    """both cases of ruling 13"""
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        out_a = run_child(Path(a), 256, NEED + 1000)
        ok_a = out_a.get('reasons') == [] and out_a.get('held') == N_DAYS * N_PARTS and out_a.get('soft', 0) >= NEED
        print('(a) soft 256:', 'PASS' if ok_a else 'FAIL', out_a)
        out_b = run_child(Path(b), 256, 300)
        want = ['open-file limit 300 below the %d files the part locks need' % NEED]
        ok_b = out_b.get('held') == 0 and out_b.get('reasons') == want
        print('(b) hard 300:', 'PASS' if ok_b else 'FAIL', out_b)
    return 0 if ok_a and ok_b else 1


if __name__ == '__main__':
    sys.exit(main())
