#!/usr/bin/env python3
# test_read_once_v2.py (SCO-A151, SCOUT 2026-11-06): the new cases of read_once_v2.py, written before the tool (red first on v1).
# Fault H1 of team/RESEARCH/GPT/receipts/V16_HELPER_REVIEW_20261106 (CHECKS da0f2a41194e80ab, race_second_read_requires_again):
# two public callers held at a real lock barrier on the log both appended a first-read row. Old cases: tests of read_once_v1 run on v2.
# Usage: python3 -B test_read_once_v2.py [<tool path>] [<work dir>]; prints OK/FAIL per case and TESTS <passed> of <n>; exit 0 all pass.
import os, sys, subprocess, fcntl, time, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'read_once_v2.py')
W = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'work', 'r_%s_%d' % (time.strftime('%Y%m%dT%H%M%SZ', time.gmtime()), os.getpid()))
os.makedirs(W)
HDR = 'utc\tfile\tsha16\tlines_read\tpurpose\n'
def run(*a):
    p = subprocess.run([sys.executable, '-B', TOOL] + list(a), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
    return p.returncode, p.stdout
def wr(n, t):
    p = os.path.join(W, n)
    with open(p, 'w') as f: f.write(t)
    return p
def rows(p): return [l.split('\t') for l in open(p).read().split('\n') if l][1:]
def opened(pid, path):
    d = '/proc/%d/fd' % pid
    try: return any(os.path.realpath(os.path.join(d, x)) == path for x in os.listdir(d))
    except OSError: return False
def barrier(log, argvs):
    """GPT's barrier: the parent holds the log's flock; every child must have the log open before the release."""
    held = open(log, 'r+'); fcntl.flock(held, fcntl.LOCK_EX)
    ch = [subprocess.Popen([sys.executable, '-B', '-u', TOOL] + a, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True) for a in argvs]
    real, t, ready = os.path.realpath(log), time.time() + 15, set()
    while time.time() < t and len(ready) < len(ch):
        ready = set(c.pid for c in ch if opened(c.pid, real))
        if len(ready) < len(ch): time.sleep(0.02)
    fcntl.flock(held, fcntl.LOCK_UN); held.close()
    out = [c.communicate(timeout=20)[0] for c in ch]
    return len(ready) == len(ch), [c.returncode for c in ch], out
CASES = []
def case(f): CASES.append(f); return f
@case
def n01_gpt_race_second_read_requires_again():
    src = wr('in1.txt', 'first\nsecond\n'); log = wr('R1.tsv', HDR)
    a = ['read', '--log', log, '--file', src, '--why', 'concurrent synthetic read']
    ok, rc, out = barrier(log, [a, a])
    assert ok, ('barrier not reached', rc, out)
    assert sorted(rc) == [0, 3] and len(rows(log)) == 1, (rc, rows(log), out)
    loser = out[rc.index(3)]
    assert 'REFUSED SECOND_READ' in loser and '1\tfirst' not in loser, loser
@case
def n02_race_both_again_both_written():
    src = wr('in2.txt', 'a\n'); log = wr('R2.tsv', HDR)
    a = ['read', '--log', log, '--file', src, '--why', 'w', '--again']
    ok, rc, out = barrier(log, [a, a])
    r = rows(log)
    assert ok and rc == [0, 0] and len(r) == 2 and all(x[4] == 'second read: w' for x in r), (ok, rc, r)
@case
def n03_race_questions_once():
    q = wr('QUESTIONS_V90.md', '## Q01\n```json\n{"qid":"Q01","step":"CLAIM","question":"q?","answer_from":"f"}\n```\n'); log = wr('R3.tsv', HDR)
    a = ['questions', '--log', log, '--file', q, '--step', 'CLAIM', '--why', 'step CLAIM']
    ok, rc, out = barrier(log, [a, a, a])
    assert ok and sorted(rc) == [0, 3, 3] and len(rows(log)) == 1, (ok, rc, rows(log))
@case
def n04_race_new_log_one_header_one_row():
    src = wr('in4.txt', 'a\nb\n'); log = os.path.join(W, 'R4.tsv')
    ch = [subprocess.Popen([sys.executable, '-B', TOOL, 'read', '--log', log, '--file', src, '--why', 'new log'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True) for _ in range(6)]
    rc = [c.wait(timeout=30) for c in ch]
    text = open(log).read()
    assert sorted(rc) == [0, 3, 3, 3, 3, 3] and text.count('utc\tfile') == 1 and len(rows(log)) == 1, (rc, text)
@case
def n05_empty_existing_log_is_new():
    src = wr('in5.txt', 'a\n'); log = wr('R5.tsv', '')
    rc, o = run('read', '--log', log, '--file', src, '--why', 'empty log')
    assert rc == 0 and open(log).read().startswith(HDR) and len(rows(log)) == 1, (rc, o, open(log).read())
@case
def n06_third_read_without_again_refused():
    src = wr('in6.txt', 'a\n'); log = os.path.join(W, 'R6.tsv')
    assert run('read', '--log', log, '--file', src, '--why', 'one')[0] == 0
    assert run('read', '--log', log, '--file', src, '--why', 'two', '--again')[0] == 0
    rc, o = run('read', '--log', log, '--file', src, '--why', 'three')
    assert rc == 3 and 'REFUSED SECOND_READ' in o and len(rows(log)) == 2, (rc, o)
@case
def n07_refused_race_loser_prints_no_content():
    src = wr('in7.txt', 'secret line\n'); log = wr('R7.tsv', HDR)
    a = ['read', '--log', log, '--file', src, '--why', 'w']
    ok, rc, out = barrier(log, [a, a])
    assert ok and sorted(rc) == [0, 3] and 'secret line' not in out[rc.index(3)] and 'secret line' in out[rc.index(0)], (rc, out)
def main():
    ok = 0
    for f in CASES:
        try: f(); ok += 1; print('OK %s' % f.__name__)
        except Exception as e: print('FAIL %s: %r' % (f.__name__, e))
    print('TESTS %d of %d (tool %s)' % (ok, len(CASES), TOOL)); return 0 if ok == len(CASES) else 1
if __name__ == '__main__': sys.exit(main())
