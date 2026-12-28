#!/usr/bin/env python3
"""run_mutants_avail_v1.py (Live/feed V1.5, LIVE4 V71 31 Oct 2026; ARCHITECTURE.md 12.3, the mutants guard for the availability lane):
each mutant is a text patch planted on a COPY of code/ (laid out like the home: code/, tests/avail/, and the copies the tests read:
tree/team/FEED/code (the signed writer and sealer), release_v17_3_2 (the seal twin), code_v17_3_test (the reader twin); the home is
never edited); the planted copy must fail at least one of the lane's tests (test_v17_3_avail: the side file, its keys and its first
declaration, moved from tests_v17; test_avail_gaps_v1: --auto, the refusals, done, FAILED, the load pause, the edges, the stores, late
rows, missing keys); the unpatched copy passes them all. A patch whose text is not found exactly once is PATCH_MISSED (the code moved:
the patch is redone). Each mutant names the rule it breaks. Made as tests/health/run_mutants_health_v1.py (V1.4).
USE: python3 -B run_mutants_avail_v1.py   (exit 0 = control green, every mutant KILLED)"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(os.path.dirname(HERE))
L0, L1, L2, L3, L4, L5, EN = ('av_l0_base.py', 'av_l1_settings.py', 'av_l2_inputs.py', 'av_l3_rules.py', 'av_l4_store.py', 'av_l5_process.py',
                              'feed_v17_3_avail.py')
SUITES = ('test_v17_3_avail', 'test_avail_gaps_v1', 'test_streamparts_v1')   # V1.10.6: + the streaming reader
COPIES = [os.path.join('tree', 'team', 'FEED', d) for d in ('code', 'release_v17_3_2', 'code_v17_3_test')]
# (name, rule, [(file, old, new)])
MUTANTS = [
    ('auto_back_11', '--auto looks back 12 hours', [(L0, 'AUTO_BACK_H = 12', 'AUTO_BACK_H = 11')]),
    ('out_eq_root_allowed', '--out may not be the record root', [(L1, 'if oo == ro or oo.startswith(ro + os.sep):', 'if oo.startswith(ro + os.sep):')]),
    ('out_prefix_not_folder', 'inside the root means under its folder, not a name prefix', [(L1, 'oo.startswith(ro + os.sep)', 'oo.startswith(ro)')]),
    ('auto_alone_refused', '--auto alone is enough', [(L1, 'if not a.auto and not a.hours:', 'if not a.hours:')]),
    ('streams_default_one', 'the streams default to every registered block', [(L1, "return a.streams.split(',') if a.streams else list(B.BLOCKS)", "return a.streams.split(',') if a.streams else list(B.BLOCKS)[:1]")]),
    ('late_files_lost', 'the seal of H owns the late files it wrote', [(L2, "            elif c[2] == 'late' and c[3].endswith('.late_by_%s.parquet' % H): out.append(c)\n", '')]),
    ('done_counts_header', 'AVAIL.tsv header is not a pair', [(L2, "        for l in open(p).read().splitlines()[1:]:\n            c = l.split('\\t'); done.add", "        for l in open(p).read().splitlines():\n            c = l.split('\\t'); done.add")]),
    ('auto_window_from_now', 'the hour now is not sealed yet: --auto starts one hour back', [(L3, '    for k in range(1, AUTO_BACK_H + 1):', '    for k in range(0, AUTO_BACK_H):')]),
    ('auto_no_ok_marker', '--auto takes only hours with SEALED_<H>.ok', [(L3, "'SEALED_%s.ok' % H)): continue", "'SEALED_%s.ok' % H)) and False: continue")]),
    ('auto_all_streams_missing', 'an hour is taken when ANY stream is missing', [(L3, '        if any((st, H) not in done', '        if all((st, H) not in done')]),
    ('side_file_overwritten', 'a side file is never written over', [(L4, "    with open(dst, 'xb') as f:", "    with open(dst, 'wb') as f:")]),
    ('header_every_append', 'AVAIL.tsv gets its header once', [(L4, '        if new: f.write(HEAD)', '        f.write(HEAD)')]),
    ('no_sha_check', 'a signed file must match its MANIFEST sha16', [(L5, "            if file_sha16(sp) != c[4]: raise RuntimeError('signed file sha16 differs from MANIFEST: ' + c[3])\n", '')]),
    ('tmp_left_behind', 'the temporary twin folder is removed, also after a raise', [(L5, '        shutil.rmtree(tmp, ignore_errors=True)', '        pass')]),
    ('no_live_parts_sealed_anyway', 'a stream-hour without live parts is listed NO_LIVE_PARTS', [(L5, "    if not any(os.path.exists(p) for p in R.live_parts(root, H, stream, role='a')):", '    if False:')]),
    ('missing_extra_swapped', 'keys_missing = signed keys not in the twin, keys_extra = the reverse', [(L5, 'str(nst), str(nts)', 'str(nts), str(nst)')]),   # V1.10.4: key_counts' numbers
    ('stream_not_installed', 'the re-seal reads parts one batch at a time (V1.10.6)', [(L0, 'S16._stamped_batches = stamped_batches\n', '')]),
    ('stream_tail_off_by_one', 'undeclared complete batches follow the declared ones, none twice, none lost', [(L0, '        if i < n:\n            continue', '        if i <= n:\n            continue')]),
    ('stream_reads_all_declared', 'one declared batch at a time, not the whole part', [(L0, "st['off'], 1, st['schema'])", "st['off'], bt - st['batches'], st['schema'])")]),
    ('pool_mimalloc', 'the lane runs on the system memory pool', [(EN, "os.environ.setdefault('ARROW_DEFAULT_MEMORY_POOL', 'system')", "os.environ.setdefault('ARROW_DEFAULT_MEMORY_POOL', 'mimalloc')")]),
    ('anti_join_one_way', 'keys_extra = twin keys not in the signed file (V1.10.4 key_counts)', [(L2, "b.join(a, keys=names, join_type='left anti').num_rows)", "a.join(b, keys=names, join_type='left anti').num_rows)")]),
    ('done_redone', 'a listed (stream, hour) is not done again', [(EN, '            if (st, H) in done: continue', '            pass')]),
    ('failed_stops_the_run', 'a failed stream-hour is FAILED and the run goes on', [(EN, "                print('FAILED %s %s %r' % (st, H, e), flush=True); continue", "                print('FAILED %s %s %r' % (st, H, e), flush=True); return 3")]),
    ('load_ignored', 'over --max-load the lane waits', [(EN, '            while os.getloadavg()[0] > a.max_load:', '            while os.getloadavg()[0] > a.max_load + 100:')]),
    ('pause_short', 'the load pause is 60 s', [(EN, 'time.sleep(60)', 'time.sleep(1)')]),
    ('rows_other_day', "AVAIL.tsv rows go to their hour's day", [(EN, "append_index(a.out, D, [r for r in rows if r[1][:8] == D])", "append_index(a.out, D, rows)")]),
]


def plant(patches):
    d = tempfile.mkdtemp(prefix='av_mut_', dir=os.environ.get('TMPDIR'))
    shutil.copytree(os.path.join(HOME, 'code'), os.path.join(d, 'code'))
    shutil.copytree(HERE, os.path.join(d, 'tests', 'avail'))
    for c in COPIES:
        shutil.copytree(os.path.join(HOME, c), os.path.join(d, c))
    for f, old, new in patches:
        p = os.path.join(d, 'code', f)
        with open(p, encoding='utf-8') as fh:
            s = fh.read()
        if s.count(old) != 1:
            return d, 'PATCH_MISSED %s: found %d' % (f, s.count(old))
        with open(p, 'w', encoding='utf-8') as fh:
            fh.write(s.replace(old, new))
    return d, ''


def run(m):
    name, rule, patches = m
    d, miss = plant(patches)
    if miss:
        shutil.rmtree(d, ignore_errors=True)
        return name, rule, -1, [], miss
    env = {k: v for k, v in os.environ.items() if k not in ('PYTHONPATH', 'FEED_RELEASE_V17', 'FEED_SIGNED_CODE')}
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    rc, failed, last = 0, [], ''
    for suite in SUITES:
        try:
            p = subprocess.run([sys.executable, '-B', '-W', 'ignore', suite + '.py'], cwd=os.path.join(d, 'tests', 'avail'), capture_output=True,
                               text=True, env=env, timeout=180)
        except subprocess.TimeoutExpired:
            rc, last = 124, '%s timed out' % suite; failed.append(suite + ':timeout'); continue
        out = p.stdout + p.stderr
        if p.returncode != 0:
            rc = rc or p.returncode
            names = sorted(set(re.findall(r'^(?:FAIL|ERROR): (test_\w+)', out, re.M)))
            failed += ['%s:%s' % (suite, n) for n in names] or [suite + ':rc%d' % p.returncode]
            last = (out.strip().splitlines() or [''])[-1]
    shutil.rmtree(d, ignore_errors=True)
    return name, rule, rc, failed, last


def main():
    ctl = run(('(control)', '-', []))
    print('CONTROL %s %s' % ('PASS' if ctl[2] == 0 else 'FAIL', ctl[4] or 'every suite green'))
    bad = ctl[2] != 0
    for m in MUTANTS:
        name, rule, rc, failed, summ = run(m)
        ok = rc > 0 and bool(failed)
        r = 'KILLED' if ok else ('PATCH_MISSED' if rc == -1 else 'SURVIVED')
        bad |= not ok
        print('MUTANT %s %s killed_by=%s (%s) %s' % (r, name, ','.join(failed[:4]) or '-', rule, '' if ok else summ))
    print('END mutants on the real code: %d, %s' % (len(MUTANTS), 'ALL KILLED, control green' if not bad else 'NOT ALL KILLED or control red'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
