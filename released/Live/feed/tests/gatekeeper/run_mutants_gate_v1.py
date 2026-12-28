#!/usr/bin/env python3
"""run_mutants_gate_v1.py (Live/feed V1.3, LIVE4 31 Oct 2026; ARCHITECTURE.md 12.3, the mutants guard for the gatekeeper): each mutant
is a text patch planted on a COPY of code/ (laid out like the home: code/, tests/gatekeeper/, and labcore's copy from tree/ for the gate_wait
tests; the home is never edited); the planted copy must fail at least one of the gatekeeper's tests (test_feed_gatekeeper: V3's rules
and tick; test_ticks_v1: V4's tick, the flags, midnight; gate_v4_test2/test_gate_v4: TEST2's load gate through gate_iface_v4); the
unpatched copy passes them all. A patch whose text is not found exactly once is PATCH_MISSED (the code moved: the patch is redone). Each
mutant names the rule it breaks. TEST2's own teeth (gate_v4_test2/run_teeth_gate_v4.py) mutate their oracle, not this code.
USE: python3 -B run_mutants_gate_v1.py   (exit 0 = control green, every mutant KILLED)"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(os.path.dirname(HERE))
L2, L3, L4, L5 = 'gk_l2_inputs.py', 'gk_l3_rules.py', 'gk_l4_store.py', 'gk_l5_tick.py'
SUITES = (('test_feed_gatekeeper', '.', ['-B', 'test_feed_gatekeeper.py']),
          ('test_ticks_v1', '.', ['-B', 'test_ticks_v1.py']),
          ('test_gate_v4', 'gate_v4_test2', ['-B', '-m', 'pytest', '-q', '-p', 'no:cacheprovider', 'test_gate_v4.py']))
# (name, rule, [(file, old, new)])
MUTANTS = [
    ('lag_window_at_15', 'more than 15 lag_red of 30 pauses (exactly 15 runs)', [(L3, '    if lag > lag_max: return', '    if lag >= lag_max: return')]),
    ('calm_hour_59', 'back to RUN only after 60 calm rows', [(L3, '    if len(calm) < calm_rows: return', '    if len(calm) < calm_rows - 1: return')]),
    ('stall_ignored', 'a stall in the last 3 rows pauses', [(L3, "    if any(r['stall'] for r in last): return", '    if False: return')]),
    ('bookticker_counts', 'bookTicker-only lag does not hold the gate', [(L3, "    return any(str(w).split(' ')[0] not in ignore for w in why)", '    return True')]),
    ('dead_stream_alive', 'a heavy stream at 0 frames/s is a stall', [(L3, "'stall': drops - prev >= STALL_DROPS or dead or", "'stall': drops - prev >= STALL_DROPS or False or")]),
    ('write_lag_bar_up', 'write lag p99 over 500 ms pauses', [(L3, '    if w is None or w > WRITE_PAUSE_MS:', '    if w is None or w > WRITE_PAUSE_MS + 200:')]),
    ('idle_rule_flipped', 'load over 20 pauses only with CPU idle under 30 pct', [(L3, "m['idle_pct'] < IDLE_PAUSE_PCT:", "m['idle_pct'] > IDLE_PAUSE_PCT:")]),
    ('calm_minutes_4', 'from PAUSE: 5 calm minutes of samples first', [(L3, 'len(lw) >= CALM_TICKS and', 'len(lw) >= CALM_TICKS - 3 and')]),
    ('stale_bar_up', 'a health file older than 300 s pauses', [(L5, '    elif not os.path.exists(p) or now - os.path.getmtime(p) > stale_s:', '    elif not os.path.exists(p) or now - os.path.getmtime(p) > stale_s * 4:')]),
    ('no_yesterday_tail', 'just after midnight yesterday completes the hour', [(L5, '            if os.path.exists(y): rows = (feed2_rows(y, CALM_ROWS - len(rows)) + rows)[-CALM_ROWS:]', '            pass')]),
    ('free_flag_pauses', 'RESEARCH_ALWAYS_RUN: the gate always reads RUN', [(L5, "research never paused; recorder %s] %s' % (FREE_FLAG, word, reason); state = 'RUN'", "research never paused; recorder %s] %s' % (FREE_FLAG, word, reason)")]),
    ('recorder_state_pauses', 'V1.10.1: RECORDER_STATE.txt always reads RUN (jobs never held)', [(L5, "            write_gate(rs, 'RUN', 'V4 jobs never held", "            write_gate(rs, state, 'V4 jobs never held")]),
    ('health_word_lost', 'V1.10.1: RECORDER_HEALTH.txt reads WARN on a pause', [(L5, "        word = 'OK' if state == 'RUN' else 'WARN'", "        word = 'OK'")]),
    ('ignore_never_expires', 'IGNORE_RECV_LAG lasts 12 h from its mtime', [(L5, '    ignore = os.path.exists(fp) and now - os.path.getmtime(fp) <= IGNORE_MAX_S', '    ignore = os.path.exists(fp)')]),
    ('ignore_hides_disk', 'a stopped disk pauses even under IGNORE_RECV_LAG', [(L5, " and not (raw and raw[-1].get('disk_stopped')):", ':')]),
    ('gate_rewritten', 'the gate is rewritten only on a change', [(L5, "    if state != current:\n        write_gate(gate, state, 'V4 ' + reason, now)", "    if True:\n        write_gate(gate, state, 'V4 ' + reason, now)")]),
    ('gate_not_whole', 'the gate is written whole (a new file, then replace)', [(L4, '    os.replace(tmp, gate)', '    pass')]),
    ('garbage_reads_run', 'an unreadable gate counts as PAUSE', [(L2, "        return first if first in ('RUN', 'PAUSE') else 'PAUSE'", '        return first')]),
    ('machine_keeps_61', 'the machine file keeps the last 60 samples', [(L4, '    rows = read_machine(path, keep - 1) + [s]', '    rows = read_machine(path, keep) + [s]')]),
    # V1.9 (LIVE4_FEEDNEWS 6 Nov 2026): the service reads no old recorder's journal
    ('journal_without_folder', 'with no journal folder a missing or stale live health pauses naming health_<D>.jsonl', [(L5, "    elif not health_dir:", "    elif False:")]),
    ('race_reads_twice', 'with no journal ONE read decides (R1 A1: a file written between two reads)', [(L5, "    elif not health_dir:", "    elif not health_dir and not os.path.exists(p2 or ''):")]),
    ('entry_passes_a_journal', 'the service entry ticks with no journal folder', [('feed_gatekeeper_v4.py', '        state, reason, before = tick(None, a.gate)', "        state, reason, before = tick(os.environ.get('FEED_V2_HEALTH'), a.gate)")]),
]


def plant(patches):
    d = tempfile.mkdtemp(prefix='gk_mut_', dir=os.environ.get('TMPDIR'))
    shutil.copytree(os.path.join(HOME, 'code'), os.path.join(d, 'code'))
    shutil.copytree(HERE, os.path.join(d, 'tests', 'gatekeeper'))
    lab = os.path.join('tree', 'team', 'RESEARCH', 'tools', 'labcore')                              # gate_wait's home (TEST2's iface)
    shutil.copytree(os.path.join(HOME, lab), os.path.join(d, lab))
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
    env = {k: v for k, v in os.environ.items() if k not in ('GATE_V4', 'GK_CODE', 'GATE_TARGET', 'PYTHONPATH')}
    env['PYTHONDONTWRITEBYTECODE'] = '1'; env.setdefault('FEED_V2_HEALTH', os.path.join(d, 'f2'))
    rc, failed, last = 0, [], ''
    for suite, sub, args in SUITES:
        try:
            p = subprocess.run([sys.executable] + args, cwd=os.path.join(d, 'tests', 'gatekeeper', sub), capture_output=True, text=True, env=env, timeout=120)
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
