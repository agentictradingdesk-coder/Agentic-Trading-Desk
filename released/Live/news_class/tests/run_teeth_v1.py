"""run_teeth_v1 (TEST1, 23 Oct 2026): proves the news_class tests have teeth. On the TOY reference: the control (no mutant) must pass
every code test, and every planted mutant must FAIL at least one test (TOOL_DESIGN_V3 6.8: a test no mutant can fail is not a test).
Stored-data checks (marker 'stored') are left out: they judge the data, not the code. At most 4 pytest processes at once (8 cores).
  TMPDIR=${DATA_DRIVE}/judge_scratch/work_TEST1/tmp /usr/sbin/taskpolicy -b nice -n 10 \\
    ${HOME_DIR}/dev/venvs/analyst/bin/python3 run_teeth_v1.py [--out receipt.tsv]
Prints one line per mutant: TEETH PASS|FAIL <mutant> killed_by=<tests> (what it breaks)."""
import concurrent.futures as cf, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
MUTANTS = [   # (switch in the toy, the guard it removes, section)
    ('drop_freshness', 'P1 only when published within 60 min', '4 guards'),
    ('drop_first_poll', 'never P1 on a first poll after start', '4 guards, QUANT MUST 2'),
    ('drop_gdelt_cap', 'single-site GDELT at most P2', '4 guards, QUANT MUST 1'),
    ('drop_generic_guard', 'generic names are P3 and not coverage', 'R10, 7.1'),
    ('swap_rules', 'first matching rule wins (R1 before R7)', '4 step 4, 7.1'),
    ('drop_political_guard', 'political file above P3 only on shock words', '2, STRATEGY note 2'),
    ('arrival_order', 'classify in (known_at, item_id) order', '4, 6.4'),
    ('lookahead', 'memory holds only earlier items', '1.3, 6.5'),
    ('no_tail', 'the day job loads D-1 last 6 h', '6.3'),
    ('long_memory', 'rows depend on the last 6 h only', '6.3 READING'),
    ('minute_start', 'value at the minute end', '5'),
    ('label_no_wait', 'labels use rows known within 60 min', '5, STRATEGY 4'),
    ('label_live', 'labels never in live values', 'QUANT final note'),
    ('pool_families', 'G and F never pooled', 'LAB1 codes'),
    ('p1_budget', 'P1 never dropped by the budget', '4c'),
    ('no_coin_cap', 'P2 at most 2 per coin in 6 h', '4c'),
    ('write_in_place', 'files written whole', 'TOOL_DESIGN 5a'),
    ('batch_no_delay', 'GDELT known_at = batch + D', '3'),
    ('midnight_by_batch', 'a row belongs to its known_at day', '3'),
    ('gdelt_stream_shift', 'feed and GDELT echo classify the same', '6.7'),
    ('dup_files', 'a row in two files is one item', '2 A2'),
    ('drop_no_title', 'NO_TITLE rows kept', 'reader v2'),
    ('shortest_span', 'the longer span wins', '4 step 1'),
    ('no_word_bound', 'word-bounded matching', '4 step 1, 7.1'),
    ('roster_today', 'a past day uses its own roster', '4 step 1'),
    ('cluster_ignore_source', 'n_sources counts different sources', '4 step 5'),
    ('spread_from_second', 'spread_min from the first source', '4 step 5'),
    ('no_story_row', 'one more row at the third source', '4 step 5'),
    ('coverage_generic', 'coverage by symbol or unique name only', '5 X13'),
    ('cal_no_alert', 'alert row 30 min before a P1 release', '4b, R6'),
    ('expiry_first_friday', 'expiry on the last Friday', '4b'),
    ('date_ignore_time', 'the date rule keeps the time', '4b'),
    ('catalog_drop_code', 'catalog equals NEWS_CODES_V1', 'LAB1'),
    ('warm_dup', 'a restart writes no row twice', '6.6'),
    ('cold_forget', 'COLD start rebuilds the memory', '6.6'),
]


def run(mutant):
    env = dict(os.environ, NEWS_CLASS_IMPL='toy', NEWS_MUTANT=mutant, PYTHONDONTWRITEBYTECODE='1')
    p = subprocess.run([PY, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '-m', 'not stored', '-rf', 'test_news_class_v1.py'],
                       cwd=HERE, env=env, capture_output=True, text=True)
    failed = sorted(set(re.findall(r'FAILED test_news_class_v1\.py::(test_T\w+?)(?:\[|\s|$)', p.stdout)))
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
