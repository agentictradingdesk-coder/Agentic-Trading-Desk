#!/usr/bin/env python3
"""run_mutants_v1.py (Live/live_layer V1.2, LIVE4 helper 31 Oct 2026; ARCHITECTURE.md 12.3, SKILL gate 7; made as the feed kit's
run_mutants_avail_v1.py): each mutant is a text patch planted on a COPY of the home (code/, tests/, tree/: the tests read the V1.1 files
and the producers there; the home is never edited); the planted copy must fail at least one of the BEHAVIOUR suites named for it
(test_ll_modules_v1, test_gaps_v1 by -k, the moved feed test), never a structure guard (S07's receipt and S08's byte-compare would catch
any edit and prove nothing about meaning); the unpatched copy passes every suite named. A patch whose text is not found exactly once is
PATCH_MISSED (the code moved: the patch is redone). Each mutant names the rule it breaks. Only code/ is mutated (gate 7: the changed files).
USE: python3 -B run_mutants_v1.py     (exit 0 = control green, every mutant KILLED)"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(os.path.dirname(HERE))
L0, PA, ST, PI, PR, RS, CA = ('ll_l0_base.py', 'll_l1_paths.py', 'll_l1_settings.py', 'll_l2_pins.py', 'll_l3_price.py', 'll_l3_roster.py',
                              'll_l4_catalog.py')
EN, BD, AL = 'livelayer_v1_engine_v17.py', 'livelayer_v1_band_v1.py', 'livelayer_v1_alarms_v5.py'
MOD = ('test_ll_modules_v1.py', None)
XP = 'll_l4_export.py'
EXP = ('test_ll_l4_export.py', None)
G6, G7, G2B = ('test_gaps_v1.py', 'G6'), ('test_gaps_v1.py', 'G7'), ('test_gaps_v1.py', 'G2b')
FEED = ('test_livelayer_v1_feed_v5.py', None)
V14 = lambda k: ('test_v14_independent_v1.py', k)
R141 = lambda k: ('test_v141_r1_v1.py', k)                                   # V1.4.1 (LIVE4_LL): the REVIEW_V1_4_R1 fixes                                     # V1.4 (LIVE4_LL 6 Nov): the independence rules
IN, BT, SF, A1F, SH = 'll_l1_inputs.py', 'll_l4_bandtable.py', 'll_l4_seal_flow.py', 'livelayer_v1_a1_v3.py', 'livelayer_v1_shadow_v21.py'
# (name, rule, [(file in code/, old, new)], [(suite, -k or None)])
MUTANTS = [
    ('export_mark_writes', 'mark counts held rows as written, it writes none', [(XP, "        self._walk(e, False); self.clocks", "        self._walk(e, True); self.clocks")], [EXP]),
    ('export_key_no_side', 'both sides of one moment are two readings', [(XP, "k = (c[0], c[1], int(c[2]), int(c[6]), c[7])", "k = (c[0], c[1], int(c[2]))")], [EXP]),
    ('export_torn_line_read', 'a torn last line is not read', [(XP, "text[:text.rfind('\\n') + 1].splitlines()", "text.splitlines()")], [EXP]),
    ('export_failure_loses_rows', 'a failed write keeps its rows', [(XP, "self.n_failed += 1; self.last_error = repr(x)", "self.n_failed += 1; self.buf = []")], [EXP]),
    ('export_extras_dropped', 'every number of a metric row is exported', [(XP, "if key not in ROW_KEYS and isinstance(val, (int, float)):", "if False:")], [EXP]),
    ('export_fire_known_at', 'a fire is known at its compute time', [(XP, "int(f.get('compute_us') or f['as_of_us'])", "int(f['as_of_us'])")], [EXP]),
    ('export_a1_clock', 'an A1 step ends at k x 5 s', [(XP, "A1_STEP_US = 5_000_000", "A1_STEP_US = 3_000_000")], [EXP]),
    ('sha16_first_chunk_only', 'sha16_file hashes the whole file, chunk by chunk',
     [(L0, "        for b in iter(lambda: f.read(1 << 20), b''):", "        for b in [f.read(1 << 20)]:")], [MOD]),
    ('bin_us_4s', 'a PRICE bin is 3 s', [(L0, 'BIN_US = 3 * US', 'BIN_US = 4 * US')], [MOD]),
    ('day_start_local', "a day starts at 00:00 UTC (the day's own number)",
     [(L0, "strptime(str(day), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) * US", "strptime(str(day), '%Y%m%d').timestamp() + 3600) * US")], [MOD]),
    ('paths_feed_code', "the follower's default is FEED's code in tree/",
     [(PA, "FEED_CODE_DEFAULT = os.path.join(CODE, '..', 'tree', 'team', 'FEED', 'code')", "FEED_CODE_DEFAULT = os.path.join(CODE, '..', 'tree', 'team', 'FEED', 'tests')")], [MOD, FEED]),
    ('paths_lab3', "lab3's default is LAB3/code", [(PA, "LAB3_DEFAULT = os.path.join(CODE, '..', 'tree', 'team', 'LAB3', 'code')", "LAB3_DEFAULT = os.path.join(CODE, '..', 'tree', 'team', 'LAB3', 'code', 'lab')")], [MOD, G7]),
    ('paths_alarms_team', "the cards, SCOUT and c22 are under tree/team", [(PA, "ALARMS_TEAM = os.path.join(CODE, '..', 'tree', 'team')", "ALARMS_TEAM = os.path.join(CODE, '..', 'tree')")], [MOD, G7]),
    ('paths_nautilus_v3', 'the NAUTILUS producer is prod_NAUTILUS_v4.py', [(PA, "                    'prod_NAUTILUS_v4.py')", "                    'prod_NAUTILUS_v3.py')")], [MOD, G7]),
    ('settings_unknown_key_taken', 'an unknown settings key is refused',
     [(ST, "    bad = sorted(set(cfg) - set(DEFAULTS))\n    if bad:", "    bad = sorted(set(cfg) - set(DEFAULTS))\n    if False:")], [MOD]),
    ('settings_env_not_set', "the env block is set in this process (the alarms, lab3, the feed and the seal child read it)",
     [(ST, '    os.environ.update(env)   ', '    dict(env)   ')], [MOD]),
    ('settings_feed_code_overwritten', 'a feed_code given in the settings is kept',
     [(ST, "    if not s['feed_code']:", "    if True:")], [MOD]),
    ('settings_poll_default', 'the defaults are V1.1s (poll_s 0.25)', [(ST, 'poll_s=0.25, ckpt_s=60', 'poll_s=0.5, ckpt_s=60')], [MOD]),
    ('roster_no_usdc_pair', 'a USDT symbol pairs with its USDC symbol', [(ST, "sym[:-4] + 'USDC' if sym.endswith('USDT')", "sym[:-4] + 'USDT' if sym.endswith('USDT')")], [MOD]),
    ('pins_no_sha_check', 'the PRICE rule is imported only with its pinned sha16', [(PI, '    if got != PX3S_V2_SHA16:', '    if False:')], [MOD]),
    ('pins_env_ignored', 'LIVELAYER_E_PX2 is read before the default',
     [(PI, "    d = e_px2 or os.environ.get('LIVELAYER_E_PX2') or E_PX2_DEFAULT\n    p = os.path.join(d, 'px3s_v2.py')", "    d = e_px2 or E_PX2_DEFAULT\n    p = os.path.join(d, 'px3s_v2.py')")], [MOD]),
    ('pins_maker_always', "the price maker is pinned only when it is there", [(PI, '    if os.path.isfile(mk):', '    if True:')], [MOD]),
    ('price_bin_edge', 'a trade at k x 3 s belongs to the bin ending at (k+1) x 3 s', [(PR, '    return (t_ex_us // 1000) // 3000 + 1', '    return (t_ex_us // 1000) // 3000')], [MOD]),
    ('price_keeps_amount_0', 'amount 0 is dropped (day_bins_lm)', [(PR, "        if r['qty'] == 0:\n            continue\n", '')], [MOD]),
    ('price_no_dedupe', 'the first of each id is kept', [(PR, "        if r['id'] in seen:\n            continue\n", '')], [MOD]),
    ('price_iface_tl_ms', "the interface's tl is in us", [(PR, '    return (int(row[1]) * 1000, float(row[2]), int(row[3]))', '    return (int(row[1]), float(row[2]), int(row[3]))')], [MOD]),
    ('roster_switch_day_late', 'the new folder from from_day itself', [(RS, '(self.new if d0_us >= self.from_d0 else self.old)', '(self.new if d0_us > self.from_d0 else self.old)')], [MOD]),
    ('roster_apply_never_kept', 'a restored switch that is the same switch is kept, not rebuilt',
     [(RS, "    if isinstance(r, SwitchRoster) and r.same(switch['dir'], switch['from_day']):", "    if False:")], [MOD]),
    ('roster_class_renamed', 'the class inside a slot is named (G2b, R9)', [(RS, 'class SwitchRoster(object):', 'class SwitchRoster2(object):'),
                                                                          (RS, '\n\ndef apply(engine, switch):', '\n\nSwitchRoster = SwitchRoster2\n\n\ndef apply(engine, switch):')], [G2B]),
    ('catalog_price_rows', "PRICE is the BIN store", [(CA, "        st = 'BIN' if b['code'] == 'PRICE' else", "        st = 'ROWS' if b['code'] == 'PRICE' else")], [MOD]),
    ('catalog_code_dropped', 'the 10 bookkeeping codes are sealed',
     [(CA, "    ('LIVE.NROWS.A1', 'ROWS', 'event', 'market', 'an A1 step: liquidation rows in it over all coins when computed', 'count'),\n", '')], [MOD]),
    ('engine_code_files_no_pins', "D4: the seal's sources name ll_l2_pins (the rule's loader)",
     [(EN, "'ll_l1_paths.py', 'll_l2_pins.py', 'll_l3_price.py'", "'ll_l1_paths.py', 'll_l3_price.py'")], [G6]),
    ('band_lab3_env_ignored', 'the bands read LIVELAYER_LAB3 first', [(BD, "LAB3 = os.environ.get('LIVELAYER_LAB3') or LAB3_DEFAULT", 'LAB3 = LAB3_DEFAULT')], [G7]),
    ('v14_outside_roots_ignored', 'V4-R1 an input under an outside root refuses the start', [('ll_l1_inputs.py', "    return {OUTSIDE: [_folder(r) for r in (s.get('outside_roots') or ()) if r], RELEASE", '    return {OUTSIDE: [], RELEASE')], [V14('I2')]),
    ('v14_built_store_taken', 'V4-R1 the BUILT lab_days is never an input', [(IN, "    if os.path.basename(os.path.realpath(path).rstrip('/')) == BUILT_NAME:", "    if False:")], [V14('I3')]),
    ('v14_research_env_taken', 'V4-R1 LIVELAYER_LAB_DAYS set refuses', [(IN, "ENV_CHECKED = {'LIVELAYER_LAB_DAYS': None, ", "ENV_CHECKED = {")], [V14('I4')]),
    ('v14_strict_off', 'V4-R1 strict: a RELEASE input is inside the home', [('ll_l1_inputs.py', "        if kind == RELEASE:\n            return 'a RELEASE input outside this release home", "        if False:\n            return 'a RELEASE input outside this release home")], [V14('I5')]),
    ('v14_start_unchecked', 'V4-R1 the start checks the inputs', [('livelayer_v1_shadow_v21.py', '        self.inputs = INP.check(self.s, strict=strict)', '        self.inputs = [] or (self.s, strict)'), ('livelayer_v1_shadow_v21.py', '            INP.check(dict(self.s, engine=ecfg), strict=self.strict)\n', '            pass\n')], [V14('I6')]),
    ('v14_roster_4_weeks', 'V4-R3 no 4-week limit', [(A1F, "                if older:\n", "                if older and older[-1][7:15] >= monday(d0_us - 4 * 7 * 86400 * 1_000_000):\n")], [V14('R1')]),
    ('v14_warm_keeps_slot_roster', "V4-R4 the settings' roster folder after a WARM restore", [('livelayer_v1_shadow_v21.py', "                base.folder = self.engine.cfg['a1_roster'] = self.s['a1_roster_dir']\n", '                pass\n')], [V14('R3')]),
    ('v14_flow_after_a1', 'V4-R5 FLOW_LIVE and BAND_LIVE before A1', [('livelayer_v1_engine_v17.py', '        try:                                                               # V1.4.1 (R1 A6): a failed flow seal never stops the value parts\n', '        got0 = SEAL.seal_day(self, str(day), root)\n        try:\n')], [V14('S3')]),
    ('v14_no_band_as_value', 'V4-R5 NO_BAND is an empty', [(SF, "p = x[field][i]; SEAL._add(r, D, tk, known, None if p == NO_BAND else float(p)", "p = x[field][i]; SEAL._add(r, D, tk, known, float(p)")], [V14('S1')]),
    ('v14_window_13', 'V4-R7 own needs the full 14-day window', [(BT, "FULL_WINDOW = 14", "FULL_WINDOW = 13")], [V14('B2')]),
    ('v14_seed_day_hidden', "V4-R7 a seed metric's band names the seed's day", [('ll_l4_bandtable.py', "            d = getattr(self, 'day_of', {}).get(code, self.seed_day)", '            pass')], [V14('B4')]),
    ('v14_child_waited', 'V4-R6 the step never waits on the child', [('ll_l4_bandtable.py', '            t.start(); self.tries[d] = t.tries', '            t.start(); t.wait(600); self.tries[d] = t.tries')], [V14('B3')]),
    ('v14_child_retried_forever', 'V4-R8 retried once, then FAILED', [('ll_l4_bandtable.py', 'tries_max=2, nice=10, background=True,', 'tries_max=3, nice=10, background=True,')], [V14('B5')]),
    ('v14_no_bands_alarm', 'V4-R9 ALARM BANDS after 03:00Z', [(SH, "            if (now_ns % DAY_NS) >= 3 * 3600 * NS and", "            if False and")], [V14('B6')]),
    ('v14_alarm_any_hour', 'V4-R9 no alarm before 03:00Z', [(SH, "            if (now_ns % DAY_NS) >= 3 * 3600 * NS and", "            if (now_ns % DAY_NS) >= 0 and")], [V14('B6')]),
    ('v14_status_no_table_day', 'LIVE4 19:21Z every STATUS line ends band_table_day', [('livelayer_v1_shadow_v21.py', "'; band_newest_day=%d; band_table_day=%d' %", "'; band_newest_day=%d; band_table_dey=%d' %")], [V14('B6')]),
    ('v14_follower_never_freed', 'F8 the follower frees its old hours', [(SH, "            self._freed_before = hr; f.release_hours_before(min([hr] + list(f.hour.values())))", "            self._freed_before = hr")], [V14('F1')]),
    ('v14_own_name_wrong', 'V4-R6 own rows = pct_maker.pct24_rows', [(BT, "    r['name'] = np.full(len(r['coin']), name, object)", "    r['name'] = np.full(len(r['coin']), 'S01', object)")], [V14('B1')]),
    ('v14_pins_unchecked', 'V4-R6 the rule code only by its pins', [(PI, "        if got != want:\n            raise ImportError('%s is %s, not the pinned %s: refused (the band table rule", "        if False:\n            raise ImportError('%s is %s, not the pinned %s: refused (the band table rule")], [V14('B8')]),
    ('v141_seed_first', 'V1.4.1 a day with own rows uses the own one', [(BT, "        if r.get('coins_with_rows'):\n            return rd\n", "        if r.get('coins_with_rows') and sd is None:\n            return rd\n")], [V14('D2')]),
    ('v141_empty_own_taken', 'V1.4.1 an own part without rows uses the seed day', [(BT, "        if r.get('coins_with_rows'):\n", "        if True:\n")], [V14('D3')]),
    ('v141_seed_days_ignored', 'V1.4.1 the release seed days are read', [(BT, "    return seed_days if seed_days and os.path.isfile(os.path.join(seed_days, 'FORMAT.json')) else None", "    return None")], [V14('D1')]),
    ('v141_non_live_kept', 'V1.4.1 only live codes in the table', [('ll_l4_bandtable.py', "if r['metric'] not in day_of and r['metric'] in live]", "if r['metric'] not in day_of]")], [V14('D5')]),
    ('v141_seed_list_all', 'V1.4.1 the STATUS seed list names only live codes', [(BT, "        t = t.filter(pa.array([m in live for m in t['metric'].to_pylist()]))", "        t = t")], [V14('D5')]),
    ('v141r1_switch_no_kind', 'R1 A1a the switch folder has a kind', [('ll_l1_inputs.py', "'export_dir': OWN, 'a1_roster_switch.dir': RELEASE,\n", "'export_dir': OWN,\n")], [R141('K1')]),
    ('v141r1_allow_off', 'R1 A1b the allow lists refuse a store in no allowed root', [('ll_l1_inputs.py', "        if got == kind:\n            return ''", "        if got == kind or got == 'OTHER':\n            return ''")], [R141('K2')]),
    ('v141r1_not_strict', 'R1 A1c strict by default', [('ll_l1_inputs.py', 'def check(s, home=None, environ=None, strict=True, stores=True):', 'def check(s, home=None, environ=None, strict=False, stores=True):')], [R141('K3')]),
    ('v141r1_kit_unpinned', 'R1 A10 the kit is loaded only with its pinned bytes', [('ll_l1_paths.py', "    if got != KIT_PINS.get(name + '.py'):\n        raise ImportError", '    if False:\n        raise ImportError')], [R141('K4')]),
    ('v141r1_roster_default', 'R1 A1d no A1 roster default', [('livelayer_v1_a1_v3.py', '        if self.folder is None and planted is None and coins_ref is None:\n', '        if False:\n')], [R141('K5')]),
    ('v141r1_registers_unpinned', 'R1 A5 the rule registers are pinned', [('ll_l2_pins.py', '        if got != want:\n            out.append(', '        if False:\n            out.append(')], [R141('P1')]),
    ('v141r1_seal_unguarded', 'R1 A6 a failed flow seal never stops the value parts', [('livelayer_v1_engine_v17.py', '        try:                                                               # V1.4.1 (R1 A6): a failed flow seal never stops the value parts\n            got = SF.seal_flow(self, str(day), root)\n        except Exception as x:\n', '        if True:\n            got = SF.seal_flow(self, str(day), root)\n        if False:\n            x = RuntimeError()\n')], [R141('A6')]),
    ('v141r1_switch_warm', 'R1 A8 a WARM slot with a SwitchRoster', [('livelayer_v1_shadow_v21.py', '            base = ro.old if isinstance(ro, RS.SwitchRoster) else ro', '            base = ro')], [R141('W1')]),
    ('v141r1_cols_kept', 'R1 A11 freed parts free their column flag', [('livelayer_v1_feed_v5.py', '        self.cols = {k: v for k, v in self.cols.items() if k in keep}\n', '        self.cols = dict(self.cols)\n')], [R141('F2')]),
    ('v141r1_no_carry', 'R1 M1/A2 a hole carries the newest own rows', [('ll_l4_bandtable.py', 'merge(R, rows, own, seed, int(T), prev_tables(f, int(T)))', 'merge(R, rows, own, seed, int(T), [])')], [R141('C1')]),
    ('v141r1_band_day_seed', "R1 M2 a band names its metric's day", [('ll_l4_bandtable.py', "            d = getattr(self, 'day_of', {}).get(code, self.seed_day)", '            d = self.seed_day if code not in self._own.get(d, ()) else d')], [R141('C1')]),
    ('v141r1_oldest_is_newest', 'R1 M2 band_table_day is the oldest day used', [('ll_l4_bandtable.py', "        return min(getattr(self, 'day_of', {}).values() or [0])", "        return max(getattr(self, 'day_of', {}).values() or [0])")], [R141('C2')]),
    ('v141r1_status_newest', 'R1 M2 STATUS names the oldest day', [('livelayer_v1_shadow_v21.py', '(e.bands.newest_day(), e.bands.oldest_day())', '(e.bands.newest_day(), e.bands.newest_day())')], [R141('C2')]),
    ('v141r1_alarm_every_minute', 'R1 M2 ALARM BANDS once an hour', [('livelayer_v1_shadow_v21.py', "and od < d1 and getattr(self, '_bands_alarm_hr', None) != hr:", 'and od < d1:')], [R141('C2')]),
    ('v141r1_child_waited', 'R1 M3 the table child is never waited on', [('ll_l4_bandtable.py', '            t.start(); self.tries[d] = t.tries', '            t.start(); t.wait(600); self.tries[d] = t.tries')], [R141('C3')]),
    ('v141r1_exact_k_false', 'R1 A3 FLOW_LIVE exact_k as research', [('ll_l4_seal_flow.py', "'exact_k': bool((_KNOWN.get(code) or {}).get('exact_k'))", "'exact_k': False")], [R141('C5')]),
    ('v141s_store_unchecked', 'seed/test stores checked file by file against their manifest', [('ll_l0_base.py', '        elif (n >= 0 and os.path.getsize(p) != n) or sha16_file(p) != s:\n', '        elif False:\n')], [R141('S1')]),
    ('v141s_start_no_store_check', 'the start refuses a seed store that is not its manifest', [('ll_l1_inputs.py', '    bad += seed_days_refusals(s, home or release_home(), strict) if stores else []', '    bad += []')], [R141('S2')]),
    ('v141s_child_no_seed_days', 'the table child reads the OWN seed days store it is given', [('ll_l4_bandtable.py', '+ ([self.seed_days] if self.seed_days else [])', '+ []')], [R141('C3')]),
    ('alarms_cards_env_ignored', 'the alarms read LIVELAYER_CARDS first', [(AL, "CARDS_DIR = os.environ.get('LIVELAYER_CARDS', R + '/RESEARCH/alarms')", "CARDS_DIR = R + '/RESEARCH/alarms'")], [G7]),
]


def plant(patches):
    d = tempfile.mkdtemp(prefix='ll_mut_')
    for sub in ('code', 'tests', 'tree', 'settings', 'history', 'bin'):                    # V1.4: the release tables and the seed (I7)
        if os.path.isdir(os.path.join(HOME, sub)):
            shutil.copytree(os.path.join(HOME, sub), os.path.join(d, sub), ignore=shutil.ignore_patterns('__pycache__', '*.pre_*', 'days', 'fixtures'))   # V1.4.1: not the seed days (D6 skips), not the G1 fixture (a tree/ suite)
    for f, old, new in patches:
        p = os.path.join(d, 'code', f)
        s = open(p, encoding='utf-8').read()
        if s.count(old) != 1:
            return d, 'PATCH_MISSED %s: found %d' % (f, s.count(old))
        open(p, 'w', encoding='utf-8').write(s.replace(old, new))
    return d, ''


def run(m, suites):
    name, rule, patches = m[:3]
    d, miss = plant(patches)
    if miss:
        return name, rule, -1, [], miss
    env = {k: v for k, v in os.environ.items() if k not in ('PYTHONPATH',) and not k.startswith('LIVELAYER_')}
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    rc, failed, last = 0, [], ''
    for suite, k in suites:
        argv = [sys.executable, '-B', '-W', 'ignore', suite] + (['-k', k] if k else [])
        try:
            p = subprocess.run(argv, cwd=os.path.join(d, 'tests', 'll'), capture_output=True, text=True, env=env, timeout=300)
        except subprocess.TimeoutExpired:
            rc, last = 124, '%s timed out' % suite; failed.append(suite + ':timeout'); continue
        out = p.stdout + p.stderr
        if p.returncode != 0:
            rc = rc or p.returncode
            names = sorted(set(re.findall(r'^(?:FAIL|ERROR): (test_\w+)', out, re.M)) | set(re.findall(r'^(G\d+\w*) FAIL', out, re.M)))
            failed += ['%s:%s' % (suite[:-3], n) for n in names] or ['%s:rc%d' % (suite[:-3], p.returncode)]
            last = (out.strip().splitlines() or [''])[-1]
    return name, rule, rc, failed, last


def main():
    every = sorted({s for m in MUTANTS for s in m[3]}, key=str)
    ctl = run(('(control)', '-', []), every)
    print('CONTROL %s %s' % ('PASS' if ctl[2] == 0 else 'FAIL', ctl[4] or 'every suite green: %s' % ', '.join('%s%s' % (s, ' -k ' + k if k else '') for s, k in every)))
    bad = ctl[2] != 0
    for m in MUTANTS:
        name, rule, rc, failed, summ = run(m, m[3])
        ok = rc > 0 and bool(failed)
        r = 'KILLED' if ok else ('PATCH_MISSED' if rc == -1 else 'SURVIVED')
        bad |= not ok
        print('MUTANT %s %s killed_by=%s (%s) %s' % (r, name, ','.join(failed[:4]) or '-', rule, '' if ok else summ), flush=True)
    print('END mutants on code/: %d, %s' % (len(MUTANTS), 'ALL KILLED, control green' if not bad else 'NOT ALL KILLED or control red'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
