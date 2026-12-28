#!/usr/bin/env python3
"""run_mutants_hl_v1.py (Live/feed V1.6, LIVE4 31 Oct 2026; ARCHITECTURE.md 12.3, the mutants guard for FEED-HL, the Hyperliquid
recorder): each mutant is a text patch planted on a COPY of code/ (laid out like the home: code/, tests/hl/, and what the tests read:
tree/team/FEED/code (the signed library) and tree/team/FEED/release_v17_1/settings (the keep-list); the home is never edited); the
planted copy must fail at least one of the recorder's tests (test_feed_hl_v1, moved from tree/team/FEED/tests; test_hl_gaps_v1); the
unpatched copy passes them all. A patch whose text is not found exactly once is PATCH_MISSED (the code moved: the patch is redone).
Each mutant names the rule it breaks. Shaped as tests/avail/run_mutants_avail_v1.py (V1.5).
--scenario (the replay's teeth): the unpatched copy and the SCENARIO_MUTANTS copies each run equality_scenario_v1.py; the gate must
say EQUAL for the control and NOT EQUAL for every mutant (a behaviour change the replay cannot see would be a hole in the change gate).
USE: python3 -B run_mutants_hl_v1.py [--scenario]   (exit 0 = control green, every mutant KILLED)"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(os.path.dirname(HERE))
L0, L1, L2, L3C, L3R, L4, L5, EN = ('hl_l0_base.py', 'hl_l1_settings.py', 'hl_l2_inputs.py', 'hl_l3_coins.py', 'hl_l3_router.py',
                                    'hl_l4_store.py', 'hl_l5_recorder.py', 'feed_v17_hl_main.py')
SUITES = ('test_feed_hl_v1', 'test_hl_gaps_v1')
COPIES = [os.path.join('tree', 'team', 'FEED', 'code'), os.path.join('tree', 'team', 'FEED', 'release_v17_1', 'settings')]
# (name, rule, [(file, old, new)])
MUTANTS = [
    ('channel_swapped', 'activeAssetCtx frames are hl_ctx rows', [(L0, "'activeAssetCtx': 'hl_ctx', 'l2Book': 'hl_book'", "'activeAssetCtx': 'hl_book', 'l2Book': 'hl_ctx'")]),
    ('limit_1002', "Hyperliquid's limit is 1,000 subscriptions", [(L0, 'HL_MAX_SUBS = 1000', 'HL_MAX_SUBS = 1002')]),
    ('silent_10', 'a session is silent after 60 s (Hyperliquid is quieter than Binance)', [(L0, 'PING_S, SILENT_S, HEALTH_S = 30.0, 60.0, 60.0', 'PING_S, SILENT_S, HEALTH_S = 30.0, 10.0, 60.0')]),
    ('health_30', 'a health row every 60 s', [(L0, 'PING_S, SILENT_S, HEALTH_S = 30.0, 60.0, 60.0', 'PING_S, SILENT_S, HEALTH_S = 30.0, 60.0, 30.0')]),
    ('conn_name', 'the connection is HL1 (the conn column)', [(L0, "CONN_NAME = 'HL1'", "CONN_NAME = 'HL2'")]),
    ('ids_state_shared', "never the Binance feed's last_ids.json", [(L0, "IDS_STATE = 'last_ids_hl.json'", "IDS_STATE = 'last_ids.json'")]),
    ('mark_venue', 'a marks line names venue hl', [(L0, "MARK_LINE = '%d\\t%s\\thl\\t", "MARK_LINE = '%d\\t%s\\thx\\t")]),
    ('ping_text', "Hyperliquid's ping is {\"method\":\"ping\"}", [(L0, 'PING_TEXT = \'{"method":"ping"}\'', 'PING_TEXT = \'{"method": "ping"}\'')]),
    ('keep_other_release', "the keep-list is release_v17_1's file (V1.5's)", [(L1, "'release_v17_1',", "'release_v17_2',")]),
    ('delisted_kept', 'a delisted coin is not listed', [(L2, "if not u.get('isDelisted')", "if True")]),
    ('list_not_saved', 'the meta list is saved for the next start', [(L2, '        os.replace(tmp, state_path)\n', '')]),
    ('meta_body', 'the info request asks for meta', [(L2, 'data=b\'{"type":"meta"}\'', 'data=b\'{"type":"spotMeta"}\'')]),
    ('kname_slice', '1000PEPE -> kPEPE', [(L3C, "('k' + b[4:])", "('k' + b[3:])")]),
    ('plain_name_last', 'the plain name is tried first', [(L3C, "for c in (b, ('k' + b[4:]) if b.startswith('1000') else None):", "for c in (('k' + b[4:]) if b.startswith('1000') else None, b):")]),
    ('coin_twice', 'each coin once', [(L3C, 'if c and c not in coins: coins.append(c)', 'if c: coins.append(c)')]),
    ('missing_roster_only', 'the missing list names keep symbols too', [(L3C, "return coins, [x for x in syms if not hl_name(x, listed)]", "return coins, [x for x in settings['symbols'] if not hl_name(x, listed)]")]),
    ('raw_every_row', 'the frame text is kept once, on the first row', [(L3R, "'raw': raw if first else None", "'raw': raw")]),
    ('ctx_T_not_stamped', 'hl_ctx T = our receive ms', [(L3R, "                    if st == 'hl_ctx': r['T'] = recv_wall_ns // 1_000_000\n", '')]),
    ('seq_per_frame', 'arrival_seq counts rows across frames', [(L3R, '            first = True\n', '            first = True; self.seq = 0\n')]),
    ('bad_item_ends_frame', 'a bad item is counted and the frame goes on', [(L3R, "except (B.ParseError, KeyError, TypeError, ValueError): self.stats['parse_error_' + st] += 1; continue", "except (B.ParseError, KeyError, TypeError, ValueError): self.stats['parse_error_' + st] += 1; return")]),
    ('subs_channel_major', 'subscriptions go coin by coin', [(L3R, 'for c in coins for t in CHANNELS]', 'for t in CHANNELS for c in coins]')]),
    ('unlisted_not_counted', 'unlisted fields are counted', [(L3R, 'for f in B.unlisted(st, it): self.unlisted[(st, f)] += 1', 'for f in B.unlisted(st, it): pass')]),
    ('health_unsorted', 'a health line has sorted keys', [(L4, "f.write(json.dumps(h, sort_keys=True) + '\\n')", "f.write(json.dumps(h) + '\\n')")]),
    ('marks_day_epoch', "a mark goes to its own UTC day's file", [(L4, 'time.gmtime(ns // 10**9)', 'time.gmtime(0)')]),
    ('mark_session_1', 'a RECONNECT mark from the second session on', [(L5, 'if self.sessions > 1:', 'if self.sessions >= 1:')]),
    ('lock_ignored', 'a second recorder on the same root is refused', [(L5, "    except OSError: print('REFUSED: another feed_hl_v1 holds %s' % lock.name, flush=True); return 2", '    except OSError: pass')]),
    ('fatal_rc0', 'a writer fault ends the run with rc 3', [(L5, "print('FATAL %s' % self.writers.fatal, flush=True); return 3", "print('FATAL %s' % self.writers.fatal, flush=True); return 0")]),
    ('no_last_health', 'a last health row after the loop', [(L5, '            if self.writers.t is not None: self.writers.t.join(30)\n            self.write_health()\n',
                                                            '            if self.writers.t is not None: self.writers.t.join(30)\n')]),
    ('ping_error_silent', 'a failed ping is counted', [(L5, "except Exception: self.router.stats['ping_error'] += 1", 'except Exception: pass')]),
    ('pool_not_released', 'each health row hands the Arrow pool back', [(L5, "        try: pool.release_unused()\n        except Exception: arrow['release_error'] = True\n",
                                                                       "        arrow['release_error'] = True\n")]),
    ('entry_coins_allowed', '--coins is the entry\'s own', [(EN, "if '--coins' in rest: print('REFUSED: --coins is set by the twin from the roster and the keep-list', flush=True); return 2",
                                                           "if '--coins' in rest: pass")]),
    ('entry_rest_dropped', 'the options the entry does not know go to the recorder', [(EN, "return recorder_main(['--settings', a.settings] + rest + ['--coins', ','.join(coins)])",
                                                                                     "return recorder_main(['--settings', a.settings] + ['--coins', ','.join(coins)])")]),
    ('entry_signed_elsewhere', 'the signed library is tree/team/FEED/code', [(EN, "os.path.join(HERE, '..', 'tree', 'team', 'FEED', 'code')", "os.path.join(HERE, '..', 'tree', 'team', 'FEED', 'code', '..', 'code_v17_test')")]),
]
# the replay's teeth: behaviour changes the scenario must see (names from MUTANTS)
SCENARIO_MUTANTS = ('raw_every_row', 'ctx_T_not_stamped', 'mark_session_1', 'subs_channel_major', 'unlisted_not_counted', 'missing_roster_only',
                    'conn_name', 'health_unsorted')


def plant(patches):
    d = tempfile.mkdtemp(prefix='hl_mut_', dir=os.environ.get('TMPDIR'))
    shutil.copytree(os.path.join(HOME, 'code'), os.path.join(d, 'code'))
    shutil.copytree(HERE, os.path.join(d, 'tests', 'hl'))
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
    e = {k: v for k, v in os.environ.items() if k not in ('PYTHONPATH', 'FEED_SIGNED_CODE')}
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
            p = subprocess.run([sys.executable, '-B', '-W', 'ignore', suite + '.py'], cwd=os.path.join(d, 'tests', 'hl'), capture_output=True,
                               text=True, env=env(), timeout=180)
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


def scenario(patches, out):
    d, miss = plant(patches)
    try:
        if miss: return miss
        p = subprocess.run([sys.executable, '-B', 'equality_scenario_v1.py', os.path.join(d, 'code'), out], cwd=os.path.join(d, 'tests', 'hl'),
                           capture_output=True, text=True, env=env(), timeout=300)
        return (p.stdout.strip().splitlines() or [''])[-1]
    finally:
        shutil.rmtree(d, ignore_errors=True)


def gate(a, b):
    p = subprocess.run([sys.executable, '-B', os.path.join(HERE, 'equality_gate_v1.py'), a, b], capture_output=True, text=True, env=env(), timeout=120)
    return p.returncode, (p.stdout.strip().splitlines() or [''])[-1]


def scenario_teeth():
    t = tempfile.mkdtemp(prefix='hl_scen_teeth_', dir=os.environ.get('TMPDIR')); bad = False
    try:
        ctl = os.path.join(t, 'control'); print('SCENARIO control: %s' % scenario([], ctl))
        by = {m[0]: m for m in MUTANTS}
        for name in SCENARIO_MUTANTS:
            o = os.path.join(t, name); s = scenario(by[name][2], o)
            rc, line = gate(ctl, o) if os.path.isdir(o) else (-1, s)
            ok = rc == 1
            bad |= not ok
            print('SCENARIO TOOTH %s %s (%s): %s' % ('CAUGHT' if ok else 'MISSED', name, by[name][1], line))
        twin = os.path.join(t, 'control_2'); scenario([], twin); rc, line = gate(ctl, twin)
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
    for m in MUTANTS:
        name, rule, rc, failed, summ = run(m)
        ok = rc > 0 and bool(failed)
        r = 'KILLED' if ok else ('PATCH_MISSED' if rc == -1 else 'SURVIVED')
        bad |= not ok
        print('MUTANT %s %s killed_by=%s (%s) %s' % (r, name, ','.join(failed[:4]) or '-', rule, '' if ok else summ))
    print('END mutants on the real code: %d, %s' % (len(MUTANTS), 'ALL KILLED, control green' if not bad else 'NOT ALL KILLED or control red'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
