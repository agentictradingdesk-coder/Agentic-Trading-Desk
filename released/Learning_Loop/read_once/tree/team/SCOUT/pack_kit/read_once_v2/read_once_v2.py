#!/usr/bin/env python3
"""read_once_v2.py (SCO-A151 for SCOUT, 6 Nov 2026; PLAYGROUND, TEST, NOT REVIEWED; built test first, tests/test_read_once_v2.py):
read_once_v1.py d013550f467caf1e plus one fix, fault H1 of team/RESEARCH/GPT/receipts/V16_HELPER_REVIEW_20261106 (REPORT e479f0baf773abce):
v1 checked SECOND_READ before it took the log lock, so two callers at a lock barrier both passed the check and both appended a
first-read row. v2 takes the log's flock, reads the log again, refuses SECOND_READ (or BAD_LOG) inside the lock, and only then prints
what is read and appends the row, all in the same critical section: a refused caller prints no content. The outside-lock check of v1
is kept, so a plain duplicate refuses in the same order as v1. One more change: an existing empty log (0 bytes) is a new log (v1
refused it BAD_LOG), because a caller that loses a race on a new log finds the winner's file still empty. Nothing else changed.
v1 text follows (its usage lines name read_once_v2.py).
read_once_v1.py (SCO-A137 for SCOUT, 6 Nov 2026; PLAYGROUND, TEST, NOT REVIEWED; built test first, tests/test_read_once_v1.py).
The READ_ONCE.tsv row writer of ALARM_BUILD step 0 (gap GV15-01) and the questions of one step (gap GV15-13): it prints what is read
and appends the row in the same command, so no row is typed by hand and no parser is written inside a run.
  python3 -B read_once_v2.py read --log work/READ_ONCE.tsv --file F [--lines A-B] --why "<why>" [--again]
  python3 -B read_once_v2.py questions --log work/READ_ONCE.tsv --file QUESTIONS_V<n>.md --step <STEP>|ALL --why "<why>" [--again]
read prints "<n>\\t<line>" for lines A to B (default all) and appends: utc (date -u), file (as given), sha16, "A-B of N", why.
questions reads every "## Qnn" block of a QUESTIONS file (its ```json block: qid equal to the heading, step a comma list) and prints
"qid\\tstep\\tquestion\\tanswer_from" for each block whose step list holds STEP (ALL: every block); the row's lines_read is
"qids <ids> (step <STEP>) of <n blocks>". A second row for a file already in the log needs --again (the row's why then starts
"second read: "). Log header: utc file sha16 lines_read purpose (trial I's READ_ONCE.tsv). Refusals write nothing: NO_FILE, BAD_RANGE,
NO_WHY, BAD_FIELD (tab or newline in a field), SECOND_READ, BAD_LOG (header differs), BAD_QUESTIONS (a block without its json, a qid
unlike its heading, no blocks), NO_QUESTIONS (no block for that step; the steps found are listed).
rc: 0 written, 3 refused (REFUSED <WORD>: why), 2 usage. Writes only the log."""
import fcntl, hashlib, json, os, re, subprocess, sys
HEADER = ['utc', 'file', 'sha16', 'lines_read', 'purpose']
QHEAD = re.compile(r'^## (Q[0-9]+)\s*$')
USAGE = ('usage: read_once_v2.py read --log L --file F [--lines A-B] --why W [--again] | '
         'questions --log L --file QUESTIONS_V<n>.md --step STEP|ALL --why W [--again]')
class Refused(Exception):
    def __init__(self, word, why): Exception.__init__(self, word); self.word, self.why = word, why
def utc_now():
    return subprocess.run(['date', '-u', '+%Y-%m-%dT%H:%M:%SZ'], stdout=subprocess.PIPE, universal_newlines=True, check=True).stdout.strip()
def opts(a, flags, valued):
    o, i = {}, 0
    while i < len(a):
        k = a[i]
        if k in flags: o[k] = True; i += 1
        elif k in valued and i + 1 < len(a): o[k] = a[i + 1]; i += 2
        else: return None
    return o
def field(x, what):
    if '\t' in x or '\n' in x or '\r' in x: raise Refused('BAD_FIELD', '%s holds a tab or newline' % what)
    return x
def log_rows(log):
    if not os.path.exists(log): return None
    t = open(log, encoding='utf-8').read()
    if t == '': return []
    L = t.split('\n')
    if L[0].split('\t') != HEADER: raise Refused('BAD_LOG', '%s header is not %s' % (log, ' '.join(HEADER)))
    return [l.split('\t') for l in L[1:] if l]
def second(log, f, again):
    have = log_rows(log)
    if have and any(r[1] == f for r in have if len(r) > 1) and not again:
        raise Refused('SECOND_READ', '%s already has a row for %s: a second read needs --again and its why' % (log, f))
def append(log, row, again, lines):
    """v2: the SECOND_READ guard, the printed lines and the append in one critical section under the log's flock"""
    second(log, row[1], again)
    fd = os.open(log, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    with os.fdopen(fd, 'a', encoding='utf-8') as out:
        fcntl.flock(out.fileno(), fcntl.LOCK_EX)
        second(log, row[1], again)
        if again: row[4] = 'second read: ' + row[4]
        row[0] = utc_now()
        for l in lines: print(l)
        new = os.path.getsize(log) == 0
        out.write(('\t'.join(HEADER) + '\n' if new else '') + '\t'.join(row) + '\n')
        out.flush()
    print('READ_ONCE ROW %s -> %s' % (' | '.join(row), log))
def load(f):
    if not os.path.isfile(f): raise Refused('NO_FILE', 'no file %s' % f)
    b = open(f, 'rb').read()
    return b, hashlib.sha256(b).hexdigest()[:16]
def common(o):
    why = o.get('--why', '')
    if not why.strip(): raise Refused('NO_WHY', 'every read names why it is read (--why)')
    field(why, '--why'); field(o['--file'], '--file')
    second(o['--log'], o['--file'], o.get('--again'))
    return why.strip()
def cmd_read(o):
    why = common(o); b, s = load(o['--file'])
    L = b.decode('utf-8', errors='replace').split('\n')
    if L and L[-1] == '': L.pop()
    n = len(L); a, z = 1, n
    if '--lines' in o:
        m = re.fullmatch(r'([0-9]+)-([0-9]+)', o['--lines'])
        if not m: raise Refused('BAD_RANGE', '--lines is A-B, not %r' % o['--lines'])
        a, z = int(m.group(1)), int(m.group(2))
    if n == 0 or a < 1 or z < a or z > n: raise Refused('BAD_RANGE', 'lines %d-%d of a %d-line file' % (a, z, n))
    append(o['--log'], ['', o['--file'], s, '%d-%d of %d' % (a, z, n), why], o.get('--again'), ['%d\t%s' % (i, L[i - 1]) for i in range(a, z + 1)])
    return 0
def blocks(text, f):
    L = text.split('\n'); out = []; i = 0
    while i < len(L):
        m = QHEAD.match(L[i])
        if not m: i += 1; continue
        qid = m.group(1); j = i + 1
        while j < len(L) and L[j].strip() != '```json' and not QHEAD.match(L[j]): j += 1
        if j >= len(L) or QHEAD.match(L[j]): raise Refused('BAD_QUESTIONS', '%s block %s has no ```json block' % (f, qid))
        k = j + 1
        while k < len(L) and L[k].strip() != '```': k += 1
        try: d = json.loads('\n'.join(L[j + 1:k]))
        except ValueError: raise Refused('BAD_QUESTIONS', '%s block %s json does not parse' % (f, qid))
        if not isinstance(d, dict) or d.get('qid') != qid: raise Refused('BAD_QUESTIONS', '%s block %s json qid is %r' % (f, qid, d.get('qid') if isinstance(d, dict) else None))
        out.append(d); i = k + 1
    if not out: raise Refused('BAD_QUESTIONS', '%s has no "## Qnn" block' % f)
    return out
def cmd_questions(o):
    why = common(o); b, s = load(o['--file']); st = o['--step']
    B = blocks(b.decode('utf-8', errors='replace'), o['--file'])
    steps = lambda d: [x.strip() for x in str(d.get('step', '')).split(',')]
    pick = [d for d in B if st == 'ALL' or st in steps(d)]
    if not pick:
        raise Refused('NO_QUESTIONS', 'no question of step %r in %s; steps found: %s' % (st, o['--file'], ', '.join(sorted(set(x for d in B for x in steps(d))))))
    out = ['qid\tstep\tquestion\tanswer_from'] + ['\t'.join(str(d.get(k, '')).replace('\t', ' ').replace('\n', ' ') for k in ('qid', 'step', 'question', 'answer_from')) for d in pick]
    append(o['--log'], ['', o['--file'], s, 'qids %s (step %s) of %d' % (','.join(d['qid'] for d in pick), st, len(B)), why], o.get('--again'), out)
    return 0
def main(a):
    if not a or a[0] not in ('read', 'questions'): print(USAGE); return 2
    need = ['--log', '--file', '--why'] + (['--step'] if a[0] == 'questions' else [])
    o = opts(a[1:], ('--again',), ('--log', '--file', '--why', '--lines', '--step'))
    if o is None or any(k not in o for k in need) or (a[0] == 'questions' and '--lines' in o) or (a[0] == 'read' and '--step' in o):
        print(USAGE); return 2
    try: return cmd_read(o) if a[0] == 'read' else cmd_questions(o)
    except Refused as e: print('REFUSED %s: %s' % (e.word, e.why)); return 3
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
