"""test_store_v2.py (live_inputs V0_14_2, LIVE4 27 Nov 2026): S5 the sidecar of the newest minute (as_of, rows, lag, per code rows and
non-empty); S6 newest() of a day folder from the sidecar and from a sealed parquet; S7 self-fill v2 finds the newest minute with TEXT=0 (no
text file at all); S8 GAPS.parquet rows appended; S9 (V0_14_4) a restart inside an hour seals nothing of the open hour, an ended hour of two runs is sealed whole; S10 (V0_14_5) a 5 s
stamp never sets the self-fill minute; S11 (V0_14_8) the day before's hour 23 is sealed at midnight. Each fails on V0_14_1 (no ll_store_v2 / ll_selffill_v2); mutants: --mutants.
USE: python3 -B test_store_v2.py <code dir> [--mutants]"""
import importlib, os, shutil, sys, tempfile
CODE = sys.argv[1]; sys.path.insert(0, CODE)


def run():
    os.environ['LL_TEXT'] = '0'
    for m in ('ll_store_v2', 'll_store_v1', 'll_selffill_v2', 'll_selffill_v1'): sys.modules.pop(m, None)
    ST = importlib.import_module('ll_store_v2'); SF = importlib.import_module('ll_selffill_v2'); fails = []; d = tempfile.mkdtemp(prefix='t_st2_')
    try:
        day = os.path.join(d, 'day=20261127'); os.makedirs(day)
        rows = [('C13.S05', 'BTC', 1795777200000000, 1795777203000000, '100.5'), ('C13.S05', 'ETH', 1795777200000000, 1795777205000000, 'NaN'),
                ('C13.S05', 'BTC', 1795777140000000, 1795777143000000, '100.0')]
        with ST.TeeFile(os.path.join(day, 'export_11.tsv')) as f:
            f.write(''.join('%s\t%s\t%d\t%d\t%s\t0\t\t\n' % r for r in rows))
        if os.path.exists(os.path.join(day, 'export_11.tsv')): fails.append('S7 TEXT=0 still wrote text')
        j = ST.last(day)
        c = (j or {}).get('codes', {}).get('C13.S05', {})
        if not j or j['as_of_us'] != 1795777200000000 or c.get('rows') != 2 or c.get('nonempty') != 1 or c.get('lag_max_s') != 5.0:
            fails.append('S5 sidecar %r' % j)
        if ST.newest(day) != 1795777200000000: fails.append('S6 newest from the sidecar %r' % ST.newest(day))
        if SF.last_published(d, '20261127') != 1795777200000000: fails.append('S7 self-fill v2 %r' % SF.last_published(d, '20261127'))
        with ST.TeeFile(os.path.join(day, 'export_12.tsv')) as f:
            f.write('C13.S05\tBTC\t1795780800000000\t1795780803000000\t101\t0\t\t\n')
        for q in [q for q in os.listdir(day) if q.endswith('.last.json')]: os.remove(os.path.join(day, q))
        if ST.newest(day) != 1795777200000000: fails.append('S6 newest from the sealed hour 11 %r' % ST.newest(day))
        # S9 (V0_14_4): a restart inside an hour: the old run's TICKS part of the open hour is NOT sealed; an ended hour's parts of two runs
        #    are sealed together into one parquet
        import time as tm_
        now_day = os.path.join(d, 'day=%s' % tm_.strftime('%Y%m%d', tm_.gmtime())); os.makedirs(now_day, exist_ok=True); hh = tm_.strftime('%H', tm_.gmtime())
        a_now = int(tm_.time() // 60 * 60) * 1_000_000
        with ST.TeeFile(os.path.join(now_day, 'TICKS_%s.tsv' % hh)) as f: f.write('%d\tx\t1\n' % a_now)
        ST._W.clear(); ST.RUN = 'r2'                                       # a new run (restart)
        with ST.TeeFile(os.path.join(now_day, 'export_%s.tsv' % hh)) as f: f.write('C1.S01\tBTC\t%d\t%d\t1\t0\t\t\n' % (a_now, a_now + 1))
        ST.seal_dir(now_day)
        if os.path.exists(os.path.join(now_day, 'TICKS_%s.parquet' % hh)): fails.append('S9 the open hour sealed after a restart')
        old_day = os.path.join(d, 'day=20261120'); os.makedirs(old_day)
        for run in ('ra', 'rb'):
            ST._W.clear(); ST.RUN = run
            with ST.TeeFile(os.path.join(old_day, 'TICKS_05.tsv')) as f: f.write('1795069200000000\t%s\t1\n' % run)
        ST._W.clear(); ST.seal_dir(old_day); T9 = ST.read_hour(old_day, 'TICKS_05')
        if not os.path.exists(os.path.join(old_day, 'TICKS_05.parquet')) or T9 is None or T9.num_rows != 2: fails.append('S9 an ended hour of two runs not sealed whole')
        # S10 (V0_14_5): main's 5 s rows (C1_fine) never set the self-fill minute
        d10 = os.path.join(d, 'm10', 'day=20261127'); os.makedirs(d10); ST._W.clear(); ST.RUN = 'r10'
        with ST.TeeFile(os.path.join(d10, 'export_11.tsv')) as f:
            f.write('C13.S05\tBTC\t1795777200000000\t1795777203000000\t1\t0\t\t\nC1.S01\tBTC\t1795777215000000\t1795777216000000\t1\t0\t\t\n')
        if SF.last_published(os.path.join(d, 'm10'), '20261127') != 1795777200000000: fails.append('S10 a 5 s stamp set the minute: %r' % SF.last_published(os.path.join(d, 'm10'), '20261127'))
        # S11 (V0_14_8): at midnight the day before's hour 23 is sealed when the new day's hour 00 opens (it was never sealed: no write came
        #    to that folder again, and its writer stayed open in this process)
        ST._W.clear(); ST.RUN = 'r11'; d23 = os.path.join(d, 's11', 'day=20261120'); d00 = os.path.join(d, 's11', 'day=20261121'); os.makedirs(d23); os.makedirs(d00)
        with ST.TeeFile(os.path.join(d23, 'export_23.tsv')) as f: f.write('C1.S01\tBTC\t1795129140000000\t1795129141000000\t1\t0\t\t\n')
        with ST.TeeFile(os.path.join(d00, 'export_00.tsv')) as f: f.write('C1.S01\tBTC\t1795129200000000\t1795129201000000\t2\t0\t\t\n')
        if not os.path.exists(os.path.join(d23, 'export_23.parquet')): fails.append('S11 the day before\'s hour 23 not sealed at midnight')
        if [q for q in ST._W if os.path.dirname(q) == d23]: fails.append('S11 hour 23 writer still open after midnight')
        g = os.path.join(day, 'GAPS.parquet')
        for k in range(2): ST.append_table(g, dict(from_minute_us=k, to_minute_us=k + 60, from_utc='a', to_utc='b', minutes=1, cause='c', written_utc='w'))
        import pyarrow.parquet as pq
        if pq.read_table(g).num_rows != 2: fails.append('S8 GAPS rows')
    finally:
        ST._W.clear(); shutil.rmtree(d, ignore_errors=True)
    return fails


def mutants():
    ms = [("x[2] += 1 if (vt is not None or v == v) else 0", "x[2] += 1"), ("if j: out.append(j['as_of_us'])", "pass"),
          ("T = pa.concat_tables([old.cast(schema), new])", "T = new"),
          ("        if he is None or time.time() < he + grace_s: continue", "        pass"),
          ("            for od in sorted(olds): seal_dir(od)", "            pass")]
    src = open(os.path.join(CODE, 'll_store_v2.py')).read(); k = 0
    for old, new in ms:
        assert old in src, old; d = tempfile.mkdtemp(prefix='t_m2_')
        for f in os.listdir(CODE):
            if f.startswith(('ll_store_v', 'll_selffill_v')) and f != 'll_store_v2.py': shutil.copyfile(os.path.join(CODE, f), os.path.join(d, f))   # V0_14_3: no mode copied (the install is read-only)
        open(os.path.join(d, 'll_store_v2.py'), 'w').write(src.replace(old, new)); sys.path.insert(0, d)
        r = bool(run()); k += r; print('MUTANT %s %s' % ('KILLED' if r else 'SURVIVED', new[:50])); sys.path.remove(d); shutil.rmtree(d, ignore_errors=True)
    return k, len(ms)


if __name__ == '__main__':
    f = run(); print('STORE V2 TESTS %s %s' % ('PASS' if not f else 'FAIL', f))
    if f: sys.exit(1)
    if '--mutants' in sys.argv:
        k, n = mutants(); print('MUTANTS V2 %d of %d killed' % (k, n)); sys.exit(0 if k == n else 1)
