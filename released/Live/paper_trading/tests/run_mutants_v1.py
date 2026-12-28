"""run_mutants_v1.py (Live/paper_trading V1.0, a LIVE4 helper, 1 Nov 2026): PASS RULE 6, the mutants. Each mutant is ONE planted fault
(an exact text found once) in a copy of code/ under <work>; the behaviour tests (planted path, null and no look-ahead, registry and round
trip) run on the copy (PT_CODE); a mutant is KILLED when a test fails. Left out as EQUIVALENT (no input can tell): dropping the
exit's after-entry-bin argument in Slot.on_bin (on_bin fills a pending entry and returns, so an exit can only fill in a later bin;
the rule itself is mutant F2, killed by FillRule on fills_at). The unmutated copy must pass first (else the run is void).
Mutants on pt_l3_rules and pt_l3_fills (the pass rule), the known lag (L1-L4), stale rows (S1, S2), on the strategy track (pt_l4_track) and its type check, and on pt_l5_engine's event order (teeth of the no-look-ahead test: that
mutant must be killed by the look-ahead test alone).
  python3 -B tests/run_mutants_v1.py <work folder>      exit 0 = clean copy passes and every mutant killed; 1 = one alive; 2 = refused"""
import os
import shutil
import subprocess
import sys

TESTS = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(TESTS)
ALL = ('test_planted_path_v1.py', 'test_null_lookahead_v1.py', 'test_registry_roundtrip_v1.py', 'test_track_v1.py')
LOOK = ('test_null_lookahead_v1.py', 'NoLookAhead')

MUTANTS = [   # (id, file, old text, new text, tests)
    ('RA1 no waiting entry', 'pt_l3_rules.py', 'if self.next_entry is None and d == self.st.cross:', 'if False:', ('test_rule_a_v1.py',)),
    ('RA2 waiting entry lost at the fill', 'pt_l3_rules.py', '            if waiting is not None:\n', '            if False:\n', ('test_rule_a_v1.py',)),
    ('R1 up cross boundary', 'pt_l3_rules.py', 'if p < self.thr <= value:', 'if p <= self.thr <= value:', ALL),
    ('R2 down cross boundary', 'pt_l3_rules.py', 'if p > self.thr >= value:', 'if p > self.thr > value:', ALL),
    ('R3 NaN not skipped', 'pt_l3_rules.py', 'if value is None or math.isnan(value):', 'if value is None:', ALL),
    ('R4 first value crosses', 'pt_l3_rules.py', 'if p is None:\n            return None', 'if p is None:\n            p = 0.0', ALL),
    ('R5 entry on the wrong cross', 'pt_l3_rules.py', 'if d != self.st.cross:', 'if d == self.st.cross:', ALL),
    ('R6 time limit 1 s long', 'pt_l3_rules.py', 'self.t_end = t_us + self.hold_us', 'self.t_end = t_us + self.hold_us + 1_000_000', ALL),
    ('R7 opposite cross reversed', 'pt_l3_rules.py', "return self.name if direction != entry_cross else None",
     "return self.name if direction == entry_cross else None", ALL),
    ('R8 stale timer honoured', 'pt_l3_rules.py', 'if self.deadline() != t_us:', 'if self.deadline() is None:', ALL),
    ('R10 entry while busy', 'pt_l3_rules.py', 'if self.entry is None:\n            if d != self.st.cross:',
     'if self.entry is None or d == self.st.cross:\n            if d != self.st.cross:', ALL),
    ('F1 fill in the decision bin (te >= t)', 'pt_l3_fills.py', 'b.te_us > decision_t_us', 'b.te_us >= decision_t_us', ALL),
    ('F2 exit in the entry bin (te >= entry te)', 'pt_l3_fills.py', 'b.te_us > after_te_us', 'b.te_us >= after_te_us', ALL),
    ('F3 buy slippage for you', 'pt_l3_fills.py', "px * (1.0 + s) if side_of_order == 'buy'", "px * (1.0 - s) if side_of_order == 'buy'", ALL),
    ('F4 sell slippage for you', 'pt_l3_fills.py', "else px * (1.0 - s)", "else px * (1.0 + s)", ALL),
    ('F5 half fee', 'pt_l3_fills.py', 'return notional_usd * fee_bps / BPS', 'return notional_usd * fee_bps / BPS / 2', ALL),
    ('F6 short orders as long', 'pt_l3_fills.py', "buy = (action == 'entry') == (side == 'long')", "buy = (action == 'entry')", ALL),
    ('F7 exit qty re-sized', 'pt_l3_fills.py', 'lambda pe: entry.qty', 'lambda pe: st.size_usd / pe', ALL),
    ('F8 short PnL sign', 'pt_l3_fills.py', "if st.side == 'short':\n        gross = -gross", "if st.side == 'long':\n        gross = -gross", ALL),
    ('F9 entry fee dropped', 'pt_l3_fills.py', 'fees = entry.fee_usd + exit_.fee_usd', 'fees = exit_.fee_usd', ALL),
    ('F10 bps scale', 'pt_l3_fills.py', 'BPS = 10_000.0', 'BPS = 1_000.0', ALL),
    ('F11 net before fees', 'pt_l3_fills.py', "'net_usd': gross - fees,", "'net_usd': gross,", ALL),
    ('F12 net bps of the gross', 'pt_l3_fills.py', "'net_bps': (gross - fees) / st.size_usd * BPS", "'net_bps': gross / st.size_usd * BPS", ALL),
    ('K1 track without dedupe (restart duplicates)', 'pt_l4_track.py', "if row['trade_id'] in self.ids:", "if False:", ALL),
    ('K2 summary mean off by one', 'pt_l4_track.py', "s['sum_net_bps'] / s['n_trades']", "s['sum_net_bps'] / max(1, s['n_trades'] - 1)", ALL),
    ('K3 torn line kept', 'pt_l4_track.py', "if not data.endswith(b'\\n'):", "if False:", ALL),
    ('K4 type check skipped', 'pt_l5_engine.py', "if st.strategy_type != strategy_type_of(row.code):", "if False:", ALL),
    ('L1 the lag dropped (known = te)', 'pt_l0_base.py', "    return x\n", "    return 0\n", ALL),
    ('L2 fill by known time, not exchange end', 'pt_l3_fills.py', 'b.te_us > decision_t_us', 'b.known_us > decision_t_us', ALL),
    ('L3 bins stepped at te, not known', 'pt_l5_engine.py', 'event_key(b.known_us, RANK_BIN', 'event_key(b.te_us, RANK_BIN', ALL),
    ('L4 cut shows unknown bins', 'pt_l2_inputs.py', 'if b.known_us <= self.t]', 'if b.te_us <= self.t]', (LOOK,)),
    ('S1 stale rows traded', 'pt_l3_rules.py', 'if o.stale:', 'if False:', ALL),
    ('S2 CLOCK stale not read', 'pt_l2_inputs.py', 'int(e[pos[c], j]) in stale_ids', 'False', ALL),
    ('E1 events by as_of (look-ahead)', 'pt_l5_engine.py', 'event_key(o.known_at_us, RANK_OBS', 'event_key(o.as_of_us, RANK_OBS', (LOOK,)),
    ('E2 timers after later events', 'pt_l5_engine.py', 'self._fire(t, False)\n        self.clock.advance(t)',
     'self.clock.advance(t)', (LOOK,)),
]


def run_tests(code, tests, work):
    env = dict(os.environ, PT_CODE=code, PYTHONDONTWRITEBYTECODE='1')
    for t in tests:
        f, *names = t if isinstance(t, tuple) else (t,)
        p = subprocess.run([sys.executable, '-B', os.path.join(TESTS, f)] + names, capture_output=True, text=True, env=env, cwd=work, timeout=120)
        if p.returncode != 0:
            return False, '%s: %s' % (f, (p.stdout + p.stderr).strip().splitlines()[-1][:120])
    return True, 'all passed'


def copy_code(dst):
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(os.path.join(HOME, 'code'), dst)
    return dst


def main(argv):
    if len(argv) != 1:
        print(__doc__); return 2
    work = os.path.abspath(argv[0]); os.makedirs(work, exist_ok=True)
    ok, why = run_tests(copy_code(os.path.join(work, 'clean')), ALL, work)
    print('CLEAN copy: %s' % ('passes' if ok else 'FAILS ' + why))
    if not ok:
        return 2
    alive = 0
    for i, (mid, f, old, new, tests) in enumerate(MUTANTS):
        d = copy_code(os.path.join(work, 'm%02d' % i)); p = os.path.join(d, f)
        text = open(p, encoding='utf-8').read()
        if text.count(old) != 1:
            print('REFUSED mutant %s: its text is found %d times in %s (want 1)' % (mid, text.count(old), f)); return 2
        with open(p, 'w', encoding='utf-8') as fh:
            fh.write(text.replace(old, new))
        passed, why = run_tests(d, tests, work)
        alive += passed
        print('%s %-44s %s' % ('ALIVE ' if passed else 'KILLED', mid, '' if passed else why))
    print('MUTANTS %s: %d of %d killed' % ('OK' if not alive else 'FAIL', len(MUTANTS) - alive, len(MUTANTS)))
    return 0 if not alive else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
