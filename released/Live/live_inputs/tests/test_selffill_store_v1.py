"""test_selffill_store_v1.py (live_inputs V0_14_1, LIVE4 27 Nov 2026): the two new parts, each test failing before the change (V0_14 has no
ll_store_v1 / ll_selffill_v1) and each with a mutant it kills (run_mutants: below, --mutants).
  S1 last_published: the newest as_of of the runner's own export of the day, from the newest hour file, a header and a torn last line ignored.
  S2 TeeFile: the text file gets exactly the lines written; the binary part holds the same rows typed (as_of, known_at int64, value float64);
     a value whose text is not its float's repr is kept exactly in value_text; read_hour of the open hour returns them.
  S3 seal: an hour whose part is closed becomes one parquet with every row, the part removed; the hour being written is not sealed.
  S4 a text file other than export (TICKS) is kept exactly, column by column.
USE: python3 -B test_selffill_store_v1.py <code dir> [--mutants]"""
import os, shutil, sys, tempfile, importlib

CODE = sys.argv[1]; sys.path.insert(0, CODE)
os.environ['LL_TEXT'] = '1'                                          # this test checks the dual write (V0_14_2's settings say TEXT=0)
import ll_selffill_v1 as SF, ll_store_v1 as ST


def lines_of(rows):
    return ''.join('\t'.join(r) + '\n' for r in rows)


def run(SF, ST):
    fails = []; d = tempfile.mkdtemp(prefix='t_sfst_')
    try:
        day = os.path.join(d, 'day=20261127'); os.makedirs(day)
        with open(os.path.join(day, 'export_09.tsv'), 'w') as f:
            f.write('code\tcoin\tas_of_us\tknown_at_us\tvalue\tstale\tside\tsetting\n#contract_version\t1\n')
            f.write(lines_of([['A', 'BTC', '1795771440000000', '1795771443000000', '1.5', '0', '', '']]))
        with open(os.path.join(day, 'export_10.tsv'), 'w') as f:
            f.write(lines_of([['A', 'BTC', '1795773660000000', '1795773663000000', '3.5', '0', '', ''],     # a late row (self-fill) after it
                              ['A', 'BTC', '1795773600000000', '1795773663500000', '2.5', '0', '', '']]) + 'A\tBTC\t17957737')   # torn line
        got = SF.last_published(d, '20261127')
        if got != 1795773660000000: fails.append('S1 last_published %r' % got)
        if SF.last_published(d, '20261128') is not None: fails.append('S1 a day with no file is not None')
        out = os.path.join(d, 'o', 'day=20261127'); os.makedirs(out); p = os.path.join(out, 'export_11.tsv')
        rows = [['C1.S01', 'BTC', '1795777200000000', '1795777203100000', '0.123', '0', '', ''],
                ['C1.S01', 'ETH', '1795777200000000', '1795777203100000', 'NaN', '1', '', 'BOOK_HOLE'],
                ['X1.CTCA.S01', 'SOL', '1795777200000000', '1795777203100000', '0.100000', '0', 'B', 'SET'],
                ['X1.CTCA.S04', 'SOL', '1795777200000000', '1795777203100000', 'up', '0', '', '']]
        with ST.TeeFile(p) as f:
            f.write(lines_of(rows))
        if open(p).read() != lines_of(rows): fails.append('S2 text lines')
        T = ST.read_hour(out, 'export_11')
        if T is None or T.num_rows != 4: fails.append('S2 binary rows %r' % (None if T is None else T.num_rows))
        else:
            x = T.to_pydict()
            if x['as_of_us'][0] != 1795777200000000 or x['known_at_us'][0] != 1795777203100000: fails.append('S2 int64 stamps')
            if x['value'][0] != 0.123 or x['value_text'][0] is not None: fails.append('S2 float exact')
            if x['value_text'][2] != '0.100000': fails.append('S2 a text that is not its repr kept: %r' % x['value_text'][2])
            if x['value_text'][3] != 'up': fails.append('S2 a word kept')
            if x['stale'][1] != 1 or x['setting'][1] != 'BOOK_HOLE': fails.append('S2 stale / reason')
        p2 = os.path.join(out, 'export_12.tsv')
        with ST.TeeFile(p2) as f:
            f.write(lines_of([['C1.S01', 'BTC', '1795780800000000', '1795780803000000', '1.0', '0', '', '']]))
        if not os.path.exists(os.path.join(out, 'export_11.parquet')): fails.append('S3 hour 11 not sealed when 12 opened')
        elif ST.read_hour(out, 'export_11').num_rows != 4: fails.append('S3 sealed rows')
        if [q for q in os.listdir(out) if q.startswith('export_11.r')]: fails.append('S3 part of 11 not removed')
        if os.path.exists(os.path.join(out, 'export_12.parquet')): fails.append('S3 the hour being written was sealed')
        p3 = os.path.join(out, 'TICKS_11.tsv')
        with ST.TeeFile(p3) as f:
            f.write('1795777200000000\tcoin_feed\t12\t3.5\t1795777203000000\n')
        Tt = ST.read_hour(out, 'TICKS_11')
        if Tt is None or Tt.to_pydict().get('c3') != ['3.5']: fails.append('S4 TICKS columns kept')
    finally:
        ST._W.clear(); shutil.rmtree(d, ignore_errors=True)
    return fails


def mutants():
    """each mutant must make run() fail"""
    killed = 0; ms = [('ll_store_v1', "return (f, None) if repr(f) == s else (f, s)", "return (f, None)"),
                      ('ll_store_v1', "        for q in parts: os.remove(q)", "        pass"),
                      ('ll_selffill_v1', "best = a if best is None or a > best else best", "best = a"),
                      ('ll_store_v1', "cols['stale'].append(1 if x[5] in ('1', 'True', 'true') else 0)", "cols['stale'].append(0)")]
    for mod, old, new in ms:
        src = open(os.path.join(CODE, mod + '.py')).read(); assert old in src, old
        d = tempfile.mkdtemp(prefix='t_mut_'); open(os.path.join(d, mod + '.py'), 'w').write(src.replace(old, new))
        other = 'll_selffill_v1' if mod == 'll_store_v1' else 'll_store_v1'; shutil.copyfile(os.path.join(CODE, other + '.py'), os.path.join(d, other + '.py'))
        sys.path.insert(0, d)
        for m in ('ll_store_v1', 'll_selffill_v1'): sys.modules.pop(m, None)
        S2, T2 = importlib.import_module('ll_selffill_v1'), importlib.import_module('ll_store_v1')
        k = bool(run(S2, T2)); killed += k; print('MUTANT %s %s' % ('KILLED' if k else 'SURVIVED', new[:60]))
        sys.path.remove(d); shutil.rmtree(d, ignore_errors=True)
    return killed, len(ms)


if __name__ == '__main__':
    f = run(SF, ST)
    print('SELFFILL STORE TESTS %s %s' % ('PASS' if not f else 'FAIL', f))
    if f: sys.exit(1)
    if '--mutants' in sys.argv:
        k, n = mutants(); print('MUTANTS %d of %d killed' % (k, n))
        if k != n: sys.exit(1)
