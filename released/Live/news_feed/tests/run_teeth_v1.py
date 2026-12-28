"""run_teeth_v1 (TEST1, 23 Oct 2026): proves the news_feed tests have teeth. On the TOY reference: the control (no mutant) must pass
every code test, and every planted mutant must FAIL at least one test (TOOL_DESIGN_V3 6.8: a test no mutant can fail is not a test).
At most 4 pytest processes at once (8 cores).
  TMPDIR=${DATA_DRIVE}/judge_scratch/work_TEST1/tmp /usr/sbin/taskpolicy -b nice -n 10 \\
    ${HOME_DIR}/dev/venvs/analyst/bin/python3 run_teeth_v1.py [--out receipt.tsv]
Prints one line per mutant: TEETH PASS|FAIL <mutant> killed_by=<tests> (what it breaks)."""
import concurrent.futures as cf, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
MUTANTS = [   # (switch in the toy, the guard it removes, section of ARCH_NEWS_FEED_V2)
    ('keep_tracking', 'tracking parameters dropped from links', '4'),
    ('keep_slash', 'trailing slash dropped from links', '4'),
    ('no_dedupe', 'an item is written once across passes', '4, 8'),
    ('no_readback', 'the 14-day read-back at start', '4, 8 mutant'),
    ('ignore_gate', 'big list polls skipped on PAUSE', '2, 8 mutant'),
    ('write_in_place', 'files written whole (tmp + replace)', '5, 8 mutant'),
    ('backdate', 'known_at = our sight, never published', '1.3, 8 mutant'),
    ('first_poll_zero', 'first_poll_after_start marked', '5, QUANT MUST 2'),
    ('list_first_rows', 'first list run is a baseline only', '3, 8'),
    ('red_after_5', 'RED after 3 failed polls', '6'),
    ('no_silence', 'silence bars turn a source RED', '6'),
    ('seal_no_check', 'the sealer refuses a day that does not read back', '5, 8'),
    ('adopt_torn', 'a cut segment is never adopted', '5a, 8'),
    ('write_old', 'OLD items counted, not written', '4'),
]


def run(mutant):
    env = dict(os.environ, NEWS_FEED_IMPL='toy', NEWS_MUTANT=mutant, PYTHONDONTWRITEBYTECODE='1')
    p = subprocess.run([PY, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '-rf', 'test_news_feed_v1.py'],
                       cwd=HERE, env=env, capture_output=True, text=True)
    failed = sorted(set(re.findall(r'FAILED test_news_feed_v1\.py::(test_[TF]\w+?)(?:\[|\s|$)', p.stdout)))
    summ = (p.stdout.strip().splitlines() or [''])[-1]
    return mutant, p.returncode, failed, summ


def main():
    out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
    ctl = run('')
    print('CONTROL %s rc=%d %s' % ('PASS' if ctl[1] == 0 else 'FAIL', ctl[1], ctl[3]))
    lines = ['mutant\tguard\tsection\tresult\tkilled_by\tsummary', '\t'.join(['(control)', '-', '-', 'PASS' if ctl[1] == 0 else 'FAIL', ' '.join(ctl[2]), ctl[3]])]
    bad = ctl[1] != 0
    with cf.ThreadPoolExecutor(4) as ex:
        res = list(ex.map(run, [m for m, _, _ in MUTANTS]))
    for (m, guard, sec), (_, rc, failed, summ) in zip(MUTANTS, res):
        ok = rc != 0 and bool(failed)
        bad |= not ok
        print('TEETH %s %s killed_by=%s (%s)' % ('PASS' if ok else 'FAIL', m, ','.join(t.split('_')[1] for t in failed) or '-', guard))
        lines.append('\t'.join([m, guard, sec, 'KILLED' if ok else 'SURVIVED', ' '.join(failed), summ]))
    if out:
        with open(out + '.tmp', 'w') as f:
            f.write('\n'.join(lines) + '\n')
        os.replace(out + '.tmp', out)
    print('END teeth: %d mutants, %s' % (len(MUTANTS), 'ALL KILLED, control green' if not bad else 'NOT ALL KILLED or control red'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
