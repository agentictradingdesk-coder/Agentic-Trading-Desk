#!/usr/bin/env python3
"""run_mutants_real_v1.py (Live/feed_refill V1.2, LIVE4 31 Oct 2026; ARCHITECTURE.md 12.3, the mutants guard): each mutant is a text
patch planted on a COPY of code/ (with tree/, the pinned library; the home is never edited); the planted copy must fail at least one of the refill's unit tests
(test_run_vision_refill_v1, test_run_vision_aggrefill_v1); the unpatched copy passes. A patch whose text is not found exactly as written
is PATCH_MISSED (the code moved: the patch is redone). Each mutant names the rule it breaks.
USE: python3 -B run_mutants_real_v1.py   (exit 0 = control green, every mutant KILLED)"""
import os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(os.path.dirname(HERE), 'code')
TESTS = ('test_run_vision_refill_v1.py', 'test_run_vision_aggrefill_v1.py')
L0, L2, L3, L4, TR, AG = 'fr_l0_base.py', 'fr_l2_inputs.py', 'fr_l3_rules.py', 'fr_l4_store.py', 'run_vision_refill_v1.py', 'run_vision_aggrefill_v1.py'
# (name, rule, [(file, old, new)])
MUTANTS = [
    ('forbidden_dropped', 'never write inside the live feed or sealed/', [(L3, '        if bad in a: raise ValueError(', '        if False: raise ValueError(')]),
    ('e_notation_dropped', 'E-notation decimals read exactly', [(L3, "    if 'e' in s.lower():", '    if False:')]),
    ('window_open_end', 'the seen-time window keeps [from, to)', [(L3, '(seen_to is None or h[2] < seen_to)', 'True')]),
    ('agg_no_minus_filled', 'aggTrade holes = GAP minus FILLED/PARTIAL', [(L2, "        cov = sorted((a, b) for a, b, _ in done.get(s, []))", '        cov = []')]),
    ('gate_skipped', 'the gate before every daily file', [(L2, "        if url.endswith('.CHECKSUM'):", '        if False:')]),
    ('agg_checksum_skipped', 'a daily zip is used only when its sha256 is the CHECKSUM', [(L2, "    if hashlib.sha256(open(p, 'rb').read()).hexdigest() != want: raise", '    if False: raise')]),
    ('agg_late_as_missing', 'a file not published = open (retry), never unfillable', [(AG, '(open_.append((sym, a, b)) if late else', '(open_.append((sym, a, b)) if False else')]),
    ('agg_trade_folder', 'aggTrade parts in their own folder', [(AG, "parquet_writer(out, parts, AGG_COLS, 'aggTrade')", "parquet_writer(out, parts, AGG_COLS, 'trade')")]),
    ('agg_trade_columns', 'the sealed aggTrade columns', [(AG, "parquet_writer(out, parts, AGG_COLS, 'aggTrade')", "parquet_writer(out, parts, COLS[:21], 'aggTrade')")]),
    ('day_check_dropped', 'the day is YYYYMMDD', [(L0, "    if len(day) != 8 or not day.isdigit(): raise ValueError", '    if False: raise ValueError')]),
    ('trade_dec_unpatched', 'the trade rows read E notation too (the library\'s dec patched)', [(TR, "setattr(R, 'dec', lambda text: dec_plain(signed_dec, text))", 'None')]),
    ('report_rows_wrong', 'the report counts the rows written', [(TR, "'ids': n_ids, 'rows': res['rows'],", "'ids': n_ids, 'rows': n_ids,")]),
    ('stream_cols_swapped', 'trade parts carry the trade columns', [(L4, "def parquet_writer(out, parts, cols=TRADE_COLS, stream='trade'):", "def parquet_writer(out, parts, cols=TRADE_COLS[1:], stream='trade'):")]),
    ('agg_rows_unpicked', 'only the ids inside a hole', [(L2, '            if i not in ranges: continue', '            pass')]),
]


def plant(patches):
    d = tempfile.mkdtemp(prefix='fr_mut_', dir=os.environ.get('TMPDIR'))
    code = os.path.join(d, 'code'); shutil.copytree(CODE, code); os.mkdir(os.path.join(d, 'tests'))
    shutil.copytree(os.path.join(os.path.dirname(CODE), 'tree'), os.path.join(d, 'tree'))          # the pinned library and the gate
    for t in TESTS:
        shutil.copy2(os.path.join(HERE, t), os.path.join(d, 'tests', t))
    for f, old, new in patches:
        p = os.path.join(code, f); s = open(p, encoding='utf-8').read()
        if s.count(old) != 1:
            return d, 'PATCH_MISSED %s: found %d' % (f, s.count(old))
        open(p, 'w', encoding='utf-8').write(s.replace(old, new))
    return d, ''


def run(m):
    name, rule, patches = m
    d, miss = plant(patches)
    if miss:
        return name, rule, -1, [], miss
    try:                                                   # a mutant may make a run wait on the gate for ever: 120 s, then it is caught
        p = subprocess.run([sys.executable, '-B', '-m', 'unittest'] + list(TESTS), cwd=os.path.join(d, 'tests'), capture_output=True, text=True,
                           env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1', FEED_GATE_FILE=''), timeout=120)
    except subprocess.TimeoutExpired:
        shutil.rmtree(d, ignore_errors=True)
        return name, rule, 124, ['(timed out: a run waited on the gate)'], 'timeout'
    failed = sorted(set(re.findall(r'^(?:FAIL|ERROR): (test_\w+)', p.stderr, re.M)))
    shutil.rmtree(d, ignore_errors=True)
    return name, rule, p.returncode, failed, (p.stderr.strip().splitlines() or [''])[-1]


def main():
    ctl = run(('(control)', '-', []))
    print('CONTROL %s %s' % ('PASS' if ctl[2] == 0 else 'FAIL', ctl[4]))
    bad = ctl[2] != 0
    for m in MUTANTS:
        name, rule, rc, failed, summ = run(m)
        ok = rc > 0 and bool(failed)
        r = 'KILLED' if ok else ('PATCH_MISSED' if rc == -1 else 'SURVIVED')
        bad |= not ok
        print('MUTANT %s %s killed_by=%s (%s) %s' % (r, name, ','.join(failed) or '-', rule, '' if ok else summ))
    print('END mutants on the real code: %d, %s' % (len(MUTANTS), 'ALL KILLED, control green' if not bad else 'NOT ALL KILLED or control red'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
