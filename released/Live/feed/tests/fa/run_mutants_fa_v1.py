#!/usr/bin/env python3
"""run_mutants_fa_v1.py (Live/feed V1.7, LIVE4 helper 31 Oct 2026; ARCHITECTURE.md 12.3, the mutants guard for FEED-A, the Binance futures
recorder): each mutant is a text patch planted on a COPY of code/ (laid out like the home: code/, tests/fa/, bin/ and what the tests
read: tree/team/FEED (the signed library, the V1.6 copies and their suites, the plist templates) and the anchor suite's folder; the home
is never edited); the planted copy must fail at least one of FEED-A's suites (test_registry_v1, the stream registry against every copy;
test_fa_gaps_v1; test_fa_moved_v1, the moved code's own suites); the unpatched copy passes them all. The suites run in that order and a
mutant stops at the first that fails (killed); mutants run two at a time. A patch whose text is not found exactly once is PATCH_MISSED
(the code moved: the patch is redone). Each mutant names the rule it breaks. Shaped as tests/hl/run_mutants_hl_v1.py (V1.6).
Left out as EQUIVALENT (no output can differ; found 31 Oct): AggFillV172._answer keeping ids from g['first'] instead of g['next'] (a
page starts at the lowest next of the coin's open gaps, so no id below a gap's next can come back while the gap is open: a lower gap
closes before a higher one advances); RecvHook.observe adding a late row to its hour instead of returning (the hour is below
flushed_upto, so it is never written either way).
--scenario (the replay's teeth): the unpatched copy and the SCENARIO_MUTANTS copies each run equality_scenario_v1.py; the gate must say
EQUAL for the control twice and NOT EQUAL for every mutant (a behaviour change the replay cannot see would be a hole in the change gate).
USE: python3 -B run_mutants_fa_v1.py [--scenario]   (exit 0 = control green, every mutant KILLED)"""
import concurrent.futures
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(os.path.dirname(HERE))
S0, L0, L1, L2, L3F, L3R, L4, L5, EN = ('fa_l0_streams.py', 'fa_l0_base.py', 'fa_l1_settings.py', 'fa_l2_inputs.py', 'fa_l3_refill.py',
                                        'fa_l3_router.py', 'fa_l4_store.py', 'fa_l5_recorder.py', 'feed_v17_2_main.py')
SUITES = ('test_registry_v1', 'test_fa_gaps_v1', 'test_fa_moved_v1')
COPIES = ['bin', os.path.join('tree', 'team', 'FEED'), os.path.join('tree', 'team', 'LIVE4', 'wip', 'ANCHOR_FIX_20261029')]
# (name, rule, [(file, old, new)])
MUTANTS = [
    # L0: the registry
    ('registry_mark_exch_time', "markPrice's exchange time is E (the signed EXCH_TIME tables)",
     [(S0, "Stream('markPrice', BN, 'FEED-A', ('periodic', 3, 'rows'), exch_time='E'", "Stream('markPrice', BN, 'FEED-A', ('periodic', 3, 'rows'), exch_time='T'")]),
    ('registry_lane_order', "the lane's --streams in its installed order", [(S0, "ws_order=6, market=True, cap=20000, shed_rank=4, lane=4)", "ws_order=6, market=True, cap=20000, shed_rank=4, lane=9)")]),
    ('registry_event_kline', 'the RECV hook counts kline1m on E', [(S0, "exch_time='t_open', event_col='E',", "exch_time='t_open',")]),
    ('registry_heavy_order', "the gate's heavy streams in V1.6's order", [(S0, "id_col='a', gate_heavy=2)", "id_col='a', gate_heavy=0)")]),
    ('registry_hl_prefix', "FEED-HL's health file is hl_health_<D>.jsonl", [(S0, "health_prefix='hl_health_')", "health_prefix='hlx_health_')")]),
    ('registry_two_gated', 'the gate judges one recorder', [(S0, "'code/feed_v17_hl_main.py', health_prefix='hl_health_')", "'code/feed_v17_hl_main.py', health_prefix='hl_health_', gated=True)")]),
    ('registry_cap_lost', "trade's queue cap (DEFAULT_CAPS)", [(S0, "ab=True, cap=200000, never_shed=True, id_col='t'", "ab=True, never_shed=True, id_col='t'")]),
    # L0: the base
    ('process_name', 'the recorder is FEED-A to the health', [(L0, "PROCESS = 'FEED-A'", "PROCESS = 'FEED-B'")]),
    ('cool_300', 'a 429 drops the refill ceiling for 10 minutes', [(L0, 'COOL_S = 600', 'COOL_S = 300')]),
    ('retry_two_steps', 'retries at 30, 120, 600 s', [(L0, 'RETRY_S = (30, 120, 600)', 'RETRY_S = (30, 120)')]),
    ('kfill_ranked_snapshot', 'a kline refill shares the fill rank', [(L0, "kfill=RS.PRIO['fill'])", "kfill=RS.PRIO['snapshot'])")]),
    ('refill_fill_only', 'kline refills use the refill ceiling too', [(L0, "REFILL = ('fill', 'kfill')", "REFILL = ('fill',)")]),
    ('minute_30s', 'a missed bar is one more minute', [(L0, 'MIN_MS = 60000', 'MIN_MS = 30000')]),
    ('hook_grace_0', 'an hour part is written 2 s after the hour', [(L0, 'GRACE_S = 2', 'GRACE_S = 0')]),
    ('hour_half', 'a receipt hour is 3,600 s', [(L0, 'HOUR_NS = 3600 * 10**9', 'HOUR_NS = 1800 * 10**9')]),
    ('anchor_router_only', 'the anchor is set on router and rpc', [(L0, "TARGETS = ('router', 'rpc')", "TARGETS = ('router',)")]),
    ('signed_names_swapped', 'the signed Lane and AggFill are put back as they were', [(L0, 'SIGNED_LANE, SIGNED_FILL = M.RS.Lane, M.RS.AggFill', 'SIGNED_LANE, SIGNED_FILL = M.RS.AggFill, M.RS.Lane')]),
    # L1, L2
    ('fill_ceil_2400', '--fill-ceil at most 1800 (75 % of 2,400)', [(L1, 'FILL_CEIL_LO, FILL_CEIL_HI = 1300, 1800', 'FILL_CEIL_LO, FILL_CEIL_HI = 1300, 2400')]),
    ('offset_no_midpoint', 'the wall read sits between two monotonic reads', [(L2, 'return w - (m0 + m1) // 2', 'return w - m0')]),
    # L3: the lane twins
    ('fill_ceil_ignored', 'refills may use the weight up to fill_ceil', [(L3F, 'ceil = self.fill_ceil if (refill and self.fill_ceil is not None and now >= self.cool_until) else self.ceil', 'ceil = self.ceil')]),
    ('no_cool_down', 'a 429 sets the cool-down', [(L3F, "if r.startswith('throttled'): self.cool_until = now + COOL_S * 1000", "if False: self.cool_until = now + COOL_S * 1000")]),
    ('kline_weight_ignored', 'a kline call weighs by its limit', [(L3F, 'return self.weights.get(path, RS.WEIGHT.get(kind, 20))', 'return RS.WEIGHT.get(kind, 20)')]),
    ('never_partial', 'PARTIAL when Binance has no more ids', [(L3F, "elif not full_page and (top is None or top < g['last']): self._close(g, partial=True)", "elif False: self._close(g, partial=True)")]),
    ('retry_never', 'a failed fill is retried at its time', [(L3F, 'if now_ms >= due and s not in self.busy: self._ask_coin(s)', 'if False: self._ask_coin(s)')]),
    ('kline_gap_at_one_minute', 'consecutive bars are not a gap', [(L3F, 'if prev is not None and t - prev > MIN_MS:', 'if prev is not None and t - prev >= MIN_MS:')]),
    ('kline_unclosed_written', 'a bar not closed yet is not written', [(L3F, 'if not (a <= t <= b) or int(k[6]) >= now or t in done: continue', 'if not (a <= t <= b) or t in done: continue')]),
    # L3: the router and the anchor
    ('hook_line_dropped', 'every live copy is counted by the RECV hook', [(L3R, 'hook.observe(blk, recv_wall_ns, r.get(EVENT_COL.get(blk)))', 'None')]),
    ('anchor_not_set', 'the anchor is written to its targets', [(L3R, 'o.anchor_ns = a; n += 1', 'n += 1')]),
    # L4: the hook
    ('late_row_not_counted', 'a row of a written hour is counted (late_rows)', [(L4, 'self.late_rows += 1; return', 'return')]),
    ('no_zero_parts', 'an hour with no row still gets its (empty) part', [(L4, 'take = [(h0, self.hours.pop(h0, {})) for h0 in ready]', 'take = [(h0, self.hours.pop(h0)) for h0 in ready if h0 in self.hours]')]),
    # L5: the recorder
    ('lane_not_restored', 'the signed Lane and AggFill are put back after the build', [(L5, '            M.RS.Lane, M.RS.AggFill = SIGNED_LANE, SIGNED_FILL\n', '            pass\n')]),
    ('kline_rest_observed', 'only live kline rows are observed', [(L5, "if blk == 'kline1m' and r.get('src') == 'ws': kf.observe(r)", "if blk == 'kline1m': kf.observe(r)")]),
    ('health_without_anchor', 'a fresh anchor before every health line', [(L5, '        try: reanchor(self)\n', '        try: pass\n')]),
    ('pulse_no_fill_tick', "the pulse ticks the aggTrade filler's retries", [(L5, '                self.fill.tick()  # pyright: ignore[reportAttributeAccessIssue]  (an AggFillV172: the build swaps it in)\n', '')]),
    ('router_not_restored', 'the signed Router is put back after the build', [(L5, '            M.V.Router = signed\n', '            pass\n')]),
    ('pulse_streams_no_rpc', "the pulse counts rpc's frames too", [(L5, 'frames = collections.Counter(self.router.frames_by); frames.update(self.rpc.frames_by)', 'frames = collections.Counter(self.router.frames_by)')]),
    ('hook_not_closed', 'a clean stop writes the open hours', [(L5, '                try: self.hook.close(time.time_ns())', '                try: pass')]),
    ('fill_ceil_unchecked', '--fill-ceil out of 1300..1800 is refused', [(L5, 'if not FILL_CEIL_LO <= RecorderV172.fill_ceil <= FILL_CEIL_HI:', 'if False:')]),
    ('kline_flag_kept', '--no-kline-fill is the twin\'s, not the signed main\'s', [(L5, "argv.remove('--no-kline-fill'); RecorderV172.kline_fill = False", "RecorderV172.kline_fill = False")]),
    ('recorder_not_installed', 'main runs the twin recorder', [(L5, '    M.Recorder = RecorderV172\n', '')]),
    # the entry
    ('entry_signed_elsewhere', 'the signed library is tree/team/FEED/code', [(EN, "os.path.join(HERE, '..', 'tree', 'team', 'FEED', 'code')", "os.path.join(HERE, '..', 'tree', 'team', 'FEED', 'code', '..', 'code_v17_test')")]),
    ('entry_argv_dropped', 'the entry hands its arguments on', [(EN, '    return twin_main(argv)', '    return twin_main([])')]),
]
# the replay's teeth: behaviour changes the scenario must see (names from MUTANTS)
SCENARIO_MUTANTS = ('hook_line_dropped', 'pulse_no_fill_tick', 'process_name', 'minute_30s', 'kline_flag_kept', 'recorder_not_installed',
                    'registry_event_kline', 'fill_ceil_2400')


def plant(patches):
    d = tempfile.mkdtemp(prefix='fa_mut_', dir=os.environ.get('TMPDIR'))
    shutil.copytree(os.path.join(HOME, 'code'), os.path.join(d, 'code'))
    shutil.copytree(HERE, os.path.join(d, 'tests', 'fa'))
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


def env():
    e = {k: v for k, v in os.environ.items() if k not in ('PYTHONPATH', 'FEED_SIGNED_CODE', 'FEED_RELEASE_V17')}
    e['PYTHONDONTWRITEBYTECODE'] = '1'
    return e


def run(m):
    name, rule, patches = m
    d, miss = plant(patches)
    if miss:
        shutil.rmtree(d, ignore_errors=True)
        return name, rule, -1, [], miss
    rc, failed, last = 0, [], ''
    for suite in SUITES:
        try:
            p = subprocess.run([sys.executable, '-B', '-W', 'ignore', suite + '.py'], cwd=os.path.join(d, 'tests', 'fa'), capture_output=True,
                               text=True, env=env(), timeout=240)
        except subprocess.TimeoutExpired:
            rc, last = 124, '%s timed out' % suite; failed.append(suite + ':timeout'); break
        out = p.stdout + p.stderr
        if p.returncode != 0:
            rc = rc or p.returncode
            names = sorted(set(re.findall(r'^(?:FAIL|ERROR): (test_\w+)', out, re.M)))
            failed += ['%s:%s' % (suite, n) for n in names] or [suite + ':rc%d' % p.returncode]
            last = (out.strip().splitlines() or [''])[-1]
            if name != '(control)': break                                         # killed: the next suites are not needed
    shutil.rmtree(d, ignore_errors=True)
    return name, rule, rc, failed, last


def scenario(patches, out):
    d, miss = plant(patches)
    try:
        if miss: return miss
        try:
            p = subprocess.run([sys.executable, '-B', 'equality_scenario_v1.py', os.path.join(d, 'code'), out], cwd=os.path.join(d, 'tests', 'fa'),
                               capture_output=True, text=True, env=env(), timeout=300)
        except subprocess.TimeoutExpired:
            return 'TIMEOUT: the replay did not end in 300 s'
        return (p.stdout.strip().splitlines() or [''])[-1]
    finally:
        shutil.rmtree(d, ignore_errors=True)


def gate(a, b):
    p = subprocess.run([sys.executable, '-B', os.path.join(HERE, 'equality_gate_v1.py'), a, b], capture_output=True, text=True, env=env(), timeout=120)
    return p.returncode, (p.stdout.strip().splitlines() or [''])[-1]


def scenario_teeth():
    t = tempfile.mkdtemp(prefix='fa_scen_teeth_', dir=os.environ.get('TMPDIR')); bad = False
    try:
        by = {m[0]: m for m in MUTANTS}
        jobs = [('control', []), ('control_2', [])] + [(n, by[n][2]) for n in SCENARIO_MUTANTS]
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
            res = dict(zip([j[0] for j in jobs], ex.map(lambda j: scenario(j[1], os.path.join(t, j[0])), jobs)))
        print('SCENARIO control: %s' % res['control'])
        ctl = os.path.join(t, 'control')
        for name in SCENARIO_MUTANTS:
            o = os.path.join(t, name)
            rc, line = gate(ctl, o) if os.path.isdir(o) else (-1, res[name])
            ok = rc == 1
            bad |= not ok
            print('SCENARIO TOOTH %s %s (%s): %s' % ('CAUGHT' if ok else 'MISSED', name, by[name][1], line))
        rc, line = gate(ctl, os.path.join(t, 'control_2'))
        bad |= rc != 0
        print('SCENARIO control twice: %s' % line)
    finally:
        shutil.rmtree(t, ignore_errors=True)
    print('END scenario teeth: %d planted behaviour changes, %s' % (len(SCENARIO_MUTANTS), 'ALL CAUGHT, control twice EQUAL' if not bad else 'NOT ALL CAUGHT or control not EQUAL'))
    return bad


def main(a):
    if a == ['--scenario']:
        return 1 if scenario_teeth() else 0
    ctl = run(('(control)', '-', []))
    print('CONTROL %s %s' % ('PASS' if ctl[2] == 0 else 'FAIL', ctl[4] or 'every suite green'))
    bad = ctl[2] != 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        results = list(ex.map(run, MUTANTS))
    for name, rule, rc, failed, summ in results:
        ok = rc > 0 and bool(failed)
        r = 'KILLED' if ok else ('PATCH_MISSED' if rc == -1 else 'SURVIVED')
        bad |= not ok
        print('MUTANT %s %s killed_by=%s (%s) %s' % (r, name, ','.join(failed[:4]) or '-', rule, '' if ok else summ))
    print('END mutants on the real code: %d, %s' % (len(MUTANTS), 'ALL KILLED, control green' if not bad else 'NOT ALL KILLED or control red'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
