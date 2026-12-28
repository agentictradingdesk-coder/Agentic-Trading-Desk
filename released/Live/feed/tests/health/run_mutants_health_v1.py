#!/usr/bin/env python3
"""run_mutants_health_v1.py (Live/feed V1.4, LIVE4 V71 31 Oct 2026; ARCHITECTURE.md 12.3, the mutants guard for the health service):
each mutant is a text patch planted on a COPY of code/ (laid out like the home: code/, tests/health/, and tree/team/FEED/code_v17_test
for the kline test's V1.6 control table; the home is never edited); the planted copy must fail at least one of the health tests
(test_v16_health: the table's rules; test_v16_health_proc: the process; test_v17_1_health_kline: kline on frames;
test_v17_1_2_health_hl_limits: FEED-HL's limits; test_health_gaps_v1: disks, memory, default limits, seals, the END line, the tail);
the unpatched copy passes them all. A patch whose text is not found exactly once is PATCH_MISSED (the code moved: the patch is redone).
Each mutant names the rule it breaks. Made as tests/gatekeeper/run_mutants_gate_v1.py (V1.3).
USE: python3 -B run_mutants_health_v1.py   (exit 0 = control green, every mutant KILLED)"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(os.path.dirname(HERE))
L0, L2, L3T, L3R, L4, L5 = 'hc_l0_base.py', 'hc_l2_inputs.py', 'hc_l3_table.py', 'hc_l3_rules.py', 'hc_l4_store.py', 'hc_l5_process.py'
S0 = 'fa_l0_streams.py'                                                        # V1.7: STREAMS are the stream registry's rows
SUITES = ('test_v16_health', 'test_v16_health_proc', 'test_v17_1_health_kline', 'test_v17_1_2_health_hl_limits', 'test_health_gaps_v1')
# (name, rule, [(file, old, new)])
MUTANTS = [
    # L0: the numbers
    ('recovery_59', 'an alert ends only after 60 s below its level', [(L0, 'RECOVERY_S = 60', 'RECOVERY_S = 59')]),
    ('hl_limits_lost', "FEED-HL's process limits are 90/180 s (one row a minute)", [(L0, "= {'FEED-HL': (90, 180)}", "= {'FEED-HL': (30, 90)}")]),
    ('disk_floor_mac_down', 'mac disk AMBER under 200 GB, RED under 150', [(L0, "'mac': (200, 150)", "'mac': (190, 150)")]),
    ('mem_red_share_up', 'memory RED over 80 pct of the ceiling', [(L0, 'MEM_AMBER, MEM_RED = 0.60, 0.80', 'MEM_AMBER, MEM_RED = 0.60, 0.90')]),
    # L2: the readers
    ('tail_reads_first_line', 'the NEWEST parseable line is the process state', [(L2, '        for l in reversed(lines):', '        for l in lines:')]),
    ('no_yesterday_file', 'just after midnight the tail reads yesterday', [(L2, '    for back in (0, 1):', '    for back in (0,):')]),
    ('seal_red_at_20', 'a missing seal is RED only from H+1:30', [(L2, '    return (RED if late >= 30 * 60 else AMBER), hh', '    return (RED if late >= 20 * 60 else AMBER), hh')]),
    ('seal_window_10', 'an hour is judged from H+1:15', [(L2, '    if now_s - (h0 + 3600) < 15 * 60:', '    if now_s - (h0 + 3600) < 10 * 60:')]),
    ('seal_marker_ignored', 'a sealed hour is GREEN', [(L2, "'SEALED_%s.ok' % hh)): return GREEN, hh", "'SEALED_%s.ok' % hh)) and False: return GREEN, hh")]),
    # L3: the table and the rules
    ('liveness_red_at_2w', 'event/periodic streams RED after 3 windows', [(L3T, '    return RED if seconds_since_proof > 3 * w else AMBER if seconds_since_proof > w else GREEN', '    return RED if seconds_since_proof > 2 * w else AMBER if seconds_since_proof > w else GREEN')]),
    ('poll_amber_at_1p', 'polls AMBER after 2 periods', [(L3T, 'AMBER if seconds_since_proof > 2 * w else GREEN', 'AMBER if seconds_since_proof > 1 * w else GREEN')]),
    ('lag_amber_at_3', 'LAG AMBER over 2 s', [(L3T, '    return RED if recv_p99_s > 5 else AMBER if recv_p99_s > 2 else GREEN', '    return RED if recv_p99_s > 5 else AMBER if recv_p99_s > 3 else GREEN')]),
    ('clock_50_inclusive', 'clock AMBER over 50.000 ms, not at it', [(L3T, '    if a > 50:', '    if a >= 50:')]),
    ('kline_on_rows', 'kline1m liveness on frames (V1.7.1)', [(S0, "Stream('kline1m', BN, 'FEED-A', ('periodic', 10, 'frames')", "Stream('kline1m', BN, 'FEED-A', ('periodic', 10, 'rows')")]),   # V1.7: the row is the stream registry's
    ('dwell_ignored', 'a row enters only after its dwell', [(L3T, '            if l in self._since and now_s - self._since[l] >= self.dwell:', '            if l in self._since:')]),
    ('reduce_best_wins', 'the one reducer: worst wins', [(L3T, '    return max(levels) if levels else GREEN', '    return min(levels) if levels else GREEN')]),
    ('proc_limit_amber_60', 'a process is AMBER after 30 s without a sign of life', [(L0, 'PROC_AMBER_S, PROC_RED_S = 30, 90', 'PROC_AMBER_S, PROC_RED_S = 60, 90')]),
    ('proc_none_green', 'no sign of life at all is RED', [(L3R, '    if age_s is None: return RED', '    if age_s is None: return GREEN')]),
    ('disk_unread_green', 'an unreadable disk is AMBER', [(L3R, '    if free_gb is None: return AMBER', '    if free_gb is None: return GREEN')]),
    # L4: the writers
    ('alert_end_never', 'an alert writes END when it returns to GREEN', [(L4, "        line = 'END' if after == GREEN else 'START'", "        line = 'START'")]),
    ('header_every_line', 'the alerts file header is written once', [(L4, '        if new: f.write(', '        if True: f.write(')]),
    ('now_not_written', 'HEALTH_NOW.json is written every cycle', [(L4, "    _atomic_write(os.path.join(out_dir, 'HEALTH_NOW.json')", "    0 and _atomic_write(os.path.join(out_dir, 'HEALTH_NOW.json')")]),
    # L5: the process
    ('out_inside_root', 'the out folder must be outside the feed root', [(L5, "if oo == ro or oo.startswith(ro + os.sep): raise ValueError", "if False: raise ValueError")]),
    ('stale_line_is_dead', 'a stale input is PROCESS DOWN, not STREAM DEAD (judged on the input time)', [(L5, '                since = row_s - self.proof[(name, st)]', '                since = now_s - self.proof[(name, st)]')]),
    ('poll_alive_any_rows', 'a poll is alive only on NEW rows', [(L5, '                        alive = rows is not None and rows != self.rows_seen.get((name, st))', '                        alive = rows is not None')]),
    ('pulse_alive_always', 'a pulse proves life only when its counter moved', [(L5, "alive = cnt != self.rows_seen.get((name, st, 'pulse'))", 'alive = True')]),
    ('memory_row_dropped', 'a process row carries its MEMORY row', [(L5, "                p_level = H.reduce(lv)\n", "                p_level = lv[0]\n")]),
    ('recv_p99_no_wait', 'RECV_P99 waits for every started epoch', [(L5, '                complete = bool(exp) and all(e in parts for e in exp)', '                complete = bool(exp)')]),
    ('recv_p99_early', 'an incomplete hour is published at H end + 30 s', [(L5, '                if complete or (exp and now_s >= h0 + 3600 + 30):', '                if complete or (exp and now_s >= h0 + 3600 + 10):')]),
    ('recv_p99_twice', 'RECV_P99 is published once (committed_at never moves)', [(L5, '            if k == 1 and hh not in self.recv_p99_done:', '            if k == 1:')]),
    ('recv_p99_red_at_2', 'RECV_P99 RED only after 3 hours late', [(L5, '        return H.RED if late >= 3 else', '        return H.RED if late >= 2 else')]),
]


def plant(patches):
    d = tempfile.mkdtemp(prefix='hc_mut_', dir=os.environ.get('TMPDIR'))
    shutil.copytree(os.path.join(HOME, 'code'), os.path.join(d, 'code'))
    shutil.copytree(HERE, os.path.join(d, 'tests', 'health'))
    ctl = os.path.join('tree', 'team', 'FEED', 'code_v17_test')                                  # the kline test's V1.6 control table
    shutil.copytree(os.path.join(HOME, ctl), os.path.join(d, ctl))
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
    env = {k: v for k, v in os.environ.items() if k not in ('HP_DIR', 'HEALTH_V13_DIR', 'PYTHONPATH')}
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    rc, failed, last = 0, [], ''
    for suite in SUITES:
        try:
            p = subprocess.run([sys.executable, '-B', suite + '.py'], cwd=os.path.join(d, 'tests', 'health'), capture_output=True, text=True,
                               env=env, timeout=120)
        except subprocess.TimeoutExpired:
            rc, last = 124, '%s timed out' % suite; failed.append(suite + ':timeout'); continue
        out = p.stdout + p.stderr
        if p.returncode != 0:
            rc = rc or p.returncode
            names = sorted(set(re.findall(r'^(?:FAIL|ERROR): (test_\w+)', out, re.M)) | set(re.findall(r'FAILED \S+::(\S+)', out)))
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
