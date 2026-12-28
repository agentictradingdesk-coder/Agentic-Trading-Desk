"""run_mutants_real_v1.py (news_feed V1.2, LIVE4 31 Oct 2026): the 14 guards of run_teeth_v1.py planted in the REAL code (code/), not
the toy: each mutant is one small text change in a copy of code/, the unchanged feature tests (tests/test_news_feed_v1.py) run against
that copy, and each mutant must make at least one test FAIL; the control (no change) must pass all. ARCHITECTURE.md section 12.3 (mutants).
usage: python3 -B tests/run_mutants_real_v1.py [--out MUTANTS_REAL.tsv]          (from the home; at most 4 pytest processes at once)
rc 0: control green and every mutant killed; rc 1 otherwise."""
import concurrent.futures as cf
import os
import re
import shutil
import subprocess
import sys
import tempfile

TESTS = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(TESTS)
CODE = os.path.join(HOME, 'code')
PY = sys.executable

# (name, guard, [(file in code/, old text, new text)]): every old text must occur exactly once
MUTANTS = [
    ('keep_tracking', 'tracking parameters dropped from links',
     [('l0_base.py', "TRACKING = re.compile(r'^(utm_.*|ref|fbclid)$', re.I)", "TRACKING = re.compile(r'^(?!)$', re.I)")]),
    ('keep_slash', 'trailing slash dropped from links', [('l3_rules.py', "path = p.path.rstrip('/')", 'path = p.path')]),
    ('no_dedupe', 'an item is written once across passes',
     [('l5_feed.py', 'return any(iid in s for s in self.seen.values())', 'return False')]),
    ('no_readback', 'the 14-day read-back at start',
     [('l5_feed.py', 'ids = ids_of_sealed(root, D) | ids_of_live(root, D)', 'ids = set()')]),
    ('ignore_gate', 'big list polls skipped on PAUSE',
     [('l5_feed.py', 'pause = gate_reads_pause(self.gate_path)\n        rows = []', 'pause = False\n        rows = []')]),
    ('write_in_place', 'files written whole (tmp + replace)',
     [('l0_base.py', "    tmp = path + '.tmp'\n    with open(tmp, 'w', encoding='utf-8', newline='') as f:\n        f.write(text)\n"
                     "        f.flush()\n        os.fsync(f.fileno())\n    os.replace(tmp, path)\n",
       "    with open(path, 'w', encoding='utf-8', newline='') as f:\n        f.write(text)\n        f.flush()\n        os.fsync(f.fileno())\n")]),
    ('backdate', 'known_at = our sight, never published',
     [('l5_feed.py', "'known_at_utc': str(t_back),", "'known_at_utc': str(pub_us if pub_us is not None else t_back),")]),
    ('first_poll_zero', 'first_poll_after_start marked', [('l5_feed.py', 'first = st.good == 0', 'first = False')]),
    ('list_first_rows', 'first list run is a baseline only', [('l5_feed.py', 'old = self.lists.get(n)\n', 'old = self.lists.get(n, {})\n')]),
    ('red_after_5', 'RED after 3 failed polls', [('l0_base.py', 'FAILS_RED = 3 ', 'FAILS_RED = 5 ')]),
    ('no_silence', 'silence bars turn a source RED', [('l3_rules.py', 'if bar > 0 and now - st.last_new > bar * US:', 'if False:')]),
    ('seal_no_check', 'the sealer refuses a day that does not read back',
     [('l4_store.py', '        rows.extend(read_segment_strict(os.path.join(d, n)))\n',
       '        try:\n            rows.extend(read_segment_strict(os.path.join(d, n)))\n        except SealError:\n            continue\n'),
      ('l4_store.py', 'if [{c: r[c] for c in ITEM_COLUMNS} for r in back] != rows:', 'if False:')]),
    ('adopt_torn', 'a cut segment is never adopted',
     [('news_feed_read.py', "    if txt and not txt.endswith('\\n'):\n        return None\n", ''),
      ('news_feed_read.py', '        except ValueError:\n            return None\n', '        except ValueError:\n            continue\n')]),
    ('write_old', 'OLD items counted, not written',
     [('l5_feed.py', 'if pub is not None and pub < t_back - SEEN_DAYS * DAY_US:', 'if False:')]),
]


def plant(work, changes):
    for name, old, new in changes:
        p = os.path.join(work, 'code', name)
        with open(p, encoding='utf-8') as f:
            s = f.read()
        if s.count(old) != 1:
            raise SystemExit('MUTANT TEXT NOT FOUND ONCE in %s: %r' % (name, old[:60]))
        with open(p, 'w', encoding='utf-8') as f:
            f.write(s.replace(old, new))


def run(m):
    name, _, changes = m
    work = tempfile.mkdtemp(prefix='nf_mut_%s_' % (name or 'control'))
    try:
        shutil.copytree(CODE, os.path.join(work, 'code'))
        os.makedirs(os.path.join(work, 'tests'))
        shutil.copy(os.path.join(TESTS, 'test_news_feed_v1.py'), os.path.join(work, 'tests'))
        plant(work, changes)
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1'); env.pop('NEWS_FEED_IMPL', None)
        p = subprocess.run([PY, '-B', '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '-rf', 'test_news_feed_v1.py'],
                           cwd=os.path.join(work, 'tests'), env=env, capture_output=True, text=True)
        failed = sorted(set(re.findall(r'FAILED test_news_feed_v1\.py::(test_[TF]\w+?)(?:\[|\s|$)', p.stdout)))
        return name, p.returncode, failed, (p.stdout.strip().splitlines() or [''])[-1]
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
    ctl = run(('', '', []))
    print('CONTROL %s rc=%d %s' % ('PASS' if ctl[1] == 0 else 'FAIL', ctl[1], ctl[3]))
    lines = ['mutant\tguard\tresult\tkilled_by\tsummary', '\t'.join(['(control)', '-', 'PASS' if ctl[1] == 0 else 'FAIL', '', ctl[3]])]
    bad = ctl[1] != 0
    with cf.ThreadPoolExecutor(4) as ex:
        res = list(ex.map(run, MUTANTS))
    for (m, guard, _), (_, rc, failed, summ) in zip(MUTANTS, res):
        ok = rc != 0 and bool(failed)
        bad |= not ok
        print('MUTANT %s %s killed_by=%s (%s)' % ('KILLED' if ok else 'SURVIVED', m, ','.join(t.split('_')[1] for t in failed) or '-', guard))
        lines.append('\t'.join([m, guard, 'KILLED' if ok else 'SURVIVED', ' '.join(failed), summ]))
    if out:
        with open(out + '.tmp', 'w') as f:
            f.write('\n'.join(lines) + '\n')
        os.replace(out + '.tmp', out)
    print('END mutants on the real code: %d, %s' % (len(MUTANTS), 'ALL KILLED, control green' if not bad else 'NOT ALL KILLED or control red'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
