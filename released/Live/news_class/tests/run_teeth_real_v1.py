"""run_teeth_real_v1 (TEST1, 23 Oct 2026; BUILD1 09:23:48Z: 'plant your mutants on a copy of this build'): the same guards as
run_teeth_v1, planted as text patches on a COPY of BUILD1's code (the home is never edited). Each patch must apply exactly as written
(else PATCH_MISSED: the code moved, the patch is redone); each planted copy must fail at least one code test; the unpatched copy passes.
  TMPDIR=${DATA_DRIVE}/judge_scratch/work_TEST1/tmp /usr/sbin/taskpolicy -b nice -n 10 \\
    ${HOME_DIR}/dev/venvs/analyst/bin/python3 run_teeth_real_v1.py [--out receipts/TEETH_REAL_V1_runN.tsv]
V1.2 (LIVE4 31 Oct 2026, Live/news_class): the code moved to code/ by layer (verbatim); the copy is code/ whole and each patch names
the file its text now lives in (the same 37 mutants, the same old and new texts; no_tail and pool_families name V1.2's sort_rows and
FAMILY_CODE, V1.1's _sorted and _FAM)."""
import concurrent.futures as cf, hashlib, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
CODE = os.path.join(HOME, 'code')                                          # V1.2
PY = sys.executable
FILES = tuple(sorted(f for f in os.listdir(CODE) if os.path.isfile(os.path.join(CODE, f))))   # V1.2: code/ whole
NC, AD, LV = 'nc_l3_classify.py', 'adapters_v1.py', 'news_class_live.py'                         # V1.2: NC = the classifier's layer
ST, VA, BU, CA, SO = 'nc_l1_settings.py', 'nc_l3_values.py', 'nc_l3_budget.py', 'nc_l3_calendar.py', 'nc_l4_store.py'
# (name, guard, [(file, old, new, count)])
MUTANTS = [
    ('drop_freshness', 'P1 only when published within 60 min', [(NC, 'fresh = 0 <= known - pub <= S.fresh_s * US', 'fresh = True', 1)]),
    ('drop_first_poll', 'never P1 on a first poll', [(NC, "p1_ok = fresh and int(item.get('first_poll_after_start') or 0) == 0 and", 'p1_ok = fresh and', 1)]),
    ('drop_gdelt_cap', 'single-site GDELT at most P2', [(NC, " and not (fam == 'GDELT' and item.get('trust') == 'C')", '', 1)]),
    ('drop_political_guard', 'political file above P3 only on shock words',
     [(NC, "    if fam == 'GDELT' and item.get('gdelt_file') == 'political' and not shock:", '    if False:', 1),
      (NC, "    if item['family'] == 'GDELT' and item.get('gdelt_file') == 'political' and not S.shock_rx.search(title):", '    if False:', 1)]),
    ('swap_rules', 'first matching rule wins', [(NC, "    src = item['source']\n    if p1_ok:", "    src = item['source']\n    if strong and venue:\n        return 'P2', 'R7'\n    if p1_ok:", 1)]),
    ('generic_strong', 'generic names stay P3', [(NC, "strong = ours and (match == 'symbol' or quality in ('unique', 'phrase'))", "strong = ours and (match == 'symbol' or quality in ('unique', 'phrase', 'generic'))", 1)]),
    ('shortest_span', 'the longer span wins', [(NC, 'key=lambda x: (-(x[1] - x[0]), x[0], x[2])', 'key=lambda x: ((x[1] - x[0]), x[0], x[2])', 1)]),
    ('no_word_bound', 'word-bounded names', [(ST, "re.compile(r'(?i)(?<![A-Za-z0-9])' + re.escape(ph) + r'(?![A-Za-z0-9])')", "re.compile(r'(?i)' + re.escape(ph))", 1)]),
    ('arrival_order', 'classify in (known_at, item_id) order', [(NC, '    for it in sorted(items, key=key):', '    for it in items:', 1)]),
    ('lookahead', 'memory holds only earlier items', [(NC, '    for it in sorted(tail, key=key):', '    for it in sorted(list(tail) + list(items), key=key):', 1)]),
    ('no_tail', 'the day job loads the 6 h tail', [(SO, 'rows = sort_rows(run(day, settings, roster_for_day, tail=tail))', 'rows = sort_rows(run(day, settings, roster_for_day, tail=()))', 1)]),
    ('long_memory', 'rows depend on the last 6 h only', [(NC, 'self.S.memory_s * US', '2 * self.S.memory_s * US', 2)]),
    ('midnight_by_batch', 'a row belongs to its known_at day', [(SO, "day = [x for x in uniq if d0 <= int(x['known_at_us']) < d0 + DAY_US]", "day = [x for x in uniq if d0 <= int(x['published_us']) < d0 + DAY_US]", 1)]),
    ('roster_today', 'a past day uses its own roster', [(NC, 'ro, rs = roster_for_day(D)', 'ro, rs = roster_for_day(99991231)', 2)]),
    ('no_story_row', 'one more row at the third source', [(NC, 'if n == 3 and len(srcs_before) == 2', 'if False and n == 3', 1)]),
    ('cluster_ignore_source', 'n_sources counts different sources', [(NC, "n = len(srcs_before | {item['source']})", 'n = len(st) + 1', 1)]),
    ('spread_from_second', 'spread_min from the first source', [(NC, 'spread_min=(known - first[0]) / 60.0 / US', 'spread_min=(known - sorted(members)[1][0]) / 60.0 / US', 1)]),
    ('minute_start', 'value at the minute end', [(VA, 'hi = bisect.bisect_right(ks, t)', 'hi = bisect.bisect_right(ks, t + MIN_US)', 1)]),
    ('label_no_wait', 'labels use rows known within 60 min', [(VA, 'k <= t + LABEL_KNOWN_AFTER_S * US', 'True', 1)]),
    ('label_live', 'labels never in live values', [(VA, "if not (live and c['role'] == 'label')}", '}', 1), (VA, '            if not live:\n', '            if True:\n', 1)]),
    ('pool_families', 'G and F never pooled', [(VA, "f = FAMILY_CODE.get(r['family'])", "f = 'G' if r['family'] in ('GDELT', 'FEED') else None", 1)]),
    ('coverage_generic', 'coverage by symbol or unique name', [(VA, "(rs[i]['match'] == 'phrase' and rs[i]['quality'] == 'unique')", "rs[i]['match'] == 'phrase'", 1)]),
    ('p1_budget', 'P1 never dropped by the budget', [(BU, "live = [r for r in lines if r['level'] == 'P1']; more =", 'live = []; more =', 1),
                                                     (BU, "for r in sorted((r for r in lines if r['level'] == 'P2'),", "for r in sorted((r for r in lines if r['level'] in ('P1', 'P2')),", 1)]),
    ('no_coin_cap', 'P2 at most 2 per coin in 6 h', [(BU, " and sum(1 for x in per[r['coin']] if abs(x - k) < 6 * 3600 * US) < S.p2_per_coin_6h", '', 1)]),
    ('write_in_place', 'files written whole', [(SO, "    tmp = path + '.tmp'\n    with open(tmp, 'w', encoding='utf-8', newline='') as f:", "    tmp = path\n    with open(tmp, 'w', encoding='utf-8', newline='') as f:", 1)]),
    ('expiry_first_friday', 'expiry on the last Friday', [(CA, '    while d.weekday() != 4:\n        d -= dt.timedelta(days=1)', '    d = dt.date(y, m, 1)\n    while d.weekday() != 4:\n        d += dt.timedelta(days=1)', 1)]),
    ('date_ignore_time', 'the date rule keeps the time', [(CA, "        h, mi = _hm(m.group(4), m.group(5), m.group(6))\n        return _cal.timegm((int(m.group(1))", "        h, mi = 0, 0\n        return _cal.timegm((int(m.group(1))", 1)]),
    ('catalog_drop_code', 'catalog equals NEWS_CODES_V1', [(VA, '        for n, m, u in meanings:', '        for n, m, u in meanings[:-1]:', 1)]),
    ('batch_no_delay', 'GDELT known_at = batch + D', [(AD, 'known_at_us=b + settings.batch_delay_s * US', 'known_at_us=b', 1)]),
    ('dup_files', 'a row in two files is one item', [(AD, '            if rid in seen:\n                continue\n', '', 1)]),
    # LIVE4 30 Oct 18:3xZ (CLAIM, TEST1 silent): the patch names adapters_v1.py's line as it is since LIVE4's 23 Oct 15:04Z html.unescape change
    ('drop_no_title', 'NO_TITLE rows kept', [(AD, '            title = html.unescape(str(titles[i])) or NO_TITLE   # LIVE4 15:04:23Z: entities decoded once, here\n', '            title = html.unescape(str(titles[i])) or NO_TITLE   # LIVE4 15:04:23Z: entities decoded once, here\n            if title == NO_TITLE:\n                continue\n', 1)]),
    ('cal_no_alert', 'alert row 30 min before a P1 release', [(AD, "kinds = (('alert', t - settings.alert_before_s * US), ('release', t)) if hi else (('release', t),)", "kinds = (('release', t),)", 1)]),
    ('warm_dup', 'a restart writes no row twice', [(LV, "new = sorted([x for x in new if x['item_id'] not in have], key=key)", 'new = sorted(list(new), key=key)', 1)]),
    ('cold_forget', 'COLD start rebuilds the memory', [(LV, '            seen = list(seen_items)', '            seen = []', 1)]),
    ('d08_story_guard', 'story rows keep the P1 guards (D08-01)', [(NC, "    if int(item.get('first_poll_after_start') or 0) or not (0 <= age <= S.fresh_s * US):\n        return 'P2', 'R8'", "    if False:\n        return 'P2', 'R8'", 1)]),
    ('d08_backdate', 'calendar availability = max(schedule, known_since) (D08-02)', [(AD, 'known_at_us=max(k, ks)', 'known_at_us=k', 1)]),
    ('d08_alert_without_vintage', 'no vintage: no alert row (D08-02, LIVE5)', [(AD, '        if ks > 0:\n            kinds', '        if True:\n            kinds', 1)]),
]


EQUIVALENT = {   # a guard no input can reach in this build: named, not counted as a test gap (re-checked when the rules change)
    'drop_gdelt_cap': 'every item P1 rule of this build needs trust A, a venue source_kind or a named originator, and a GDELT row is a desk '
                      'row of trust C, so the cap changes no row today; it guards a later rule that would let trust C reach P1',
}


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def plant(patches):
    d = tempfile.mkdtemp(prefix='nc_mut_', dir=os.environ.get('TMPDIR'))
    for f in FILES:
        if os.path.exists(os.path.join(CODE, f)):
            shutil.copy2(os.path.join(CODE, f), os.path.join(d, f))
    for f, old, new, n in patches:
        p = os.path.join(d, f)
        s = open(p, encoding='utf-8').read()
        if s.count(old) != n:
            return d, 'PATCH_MISSED %s: found %d, want %d' % (f, s.count(old), n)
        open(p, 'w', encoding='utf-8').write(s.replace(old, new))
    return d, ''


def run(m):
    name, guard, patches = m
    d, miss = plant(patches)
    if miss:
        return name, guard, -1, [], miss
    env = dict(os.environ, NEWS_CLASS_IMPL='real', NEWS_CLASS_DIR=d, PYTHONDONTWRITEBYTECODE='1')
    p = subprocess.run([PY, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '-m', 'not stored', '-rf', 'test_news_class_v1.py'],
                       cwd=HERE, env=env, capture_output=True, text=True)
    failed = sorted(set(re.findall(r'FAILED test_news_class_v1\.py::(test_T\w+?)(?:\[|\s|$)', p.stdout)))
    return name, guard, p.returncode, failed, (p.stdout.strip().splitlines() or [''])[-1]


def main():
    out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
    shas = ' '.join('%s=%s' % (f, sha16(os.path.join(CODE, f))) for f in FILES)
    print('BUILD under test: %s' % shas)
    ctl = run(('(control)', '-', []))
    print('CONTROL %s %s' % ('PASS' if ctl[2] == 0 else 'FAIL', ctl[4]))
    bad = ctl[2] != 0
    with cf.ThreadPoolExecutor(1) as ex:
        res = list(ex.map(run, MUTANTS))
    lines = ['# BUILD ' + shas, 'mutant\tguard\tresult\tkilled_by\tsummary', '(control)\t-\t%s\t%s\t%s' % ('PASS' if ctl[2] == 0 else 'FAIL', ' '.join(ctl[3]), ctl[4])]
    for name, guard, rc, failed, summ in res:
        ok = rc > 0 and bool(failed)
        r = 'KILLED' if ok else ('PATCH_MISSED' if rc == -1 else ('EQUIVALENT' if name in EQUIVALENT else 'SURVIVED'))
        bad |= r in ('PATCH_MISSED', 'SURVIVED')
        if r == 'EQUIVALENT':
            summ = EQUIVALENT[name]
        print('TEETH %s %s killed_by=%s (%s) %s' % (r, name, ','.join(t.split('_')[1] for t in failed) or '-', guard, summ if not ok else ''))
        lines.append('\t'.join([name, guard, r, ' '.join(failed), summ]))
    if out:
        with open(out + '.tmp', 'w') as f:
            f.write('\n'.join(lines) + '\n')
        os.replace(out + '.tmp', out)
    print('END teeth on the build: %d mutants, %s' % (len(MUTANTS), 'ALL KILLED or named EQUIVALENT, control green' if not bad else 'NOT ALL KILLED or control red'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
