#!/usr/bin/env python3
"""test_live_rows_v1.py (UI2 V2.50, UI seat, 27 Nov 2026; the owner via the coordinator 10:32Z: live output moves to parquet, text off at 15:30Z): UI2's
readers on LIVE4's binary hour files (live_inputs V0_15 ll_store_v1: export_HH.r<pid>.arrow while open, export_HH.parquet when sealed; schema
copied here from that writer), planted folders, seconds.
B1 an arrow part gives back the tsv's lines exactly (floats, ints kept as text, NaN with its reason, a word, a negative, stale 1, side, setting);
B2 the sealed parquet the same; B3 the forms: parquet first, then parts, then tsv; B4 newest() spans the hours of the two newest days, newest first;
B5 tail() gives the newest rows across two parts; B6 counts() reads the footer; B7 live_export: newest_files names a binary hour, contract_of reads
it as the writer's contract, tail_lines and hour_size work; B8 TICKS parts (string columns) give the tsv lines back; B9 the keeper: a tsv hour,
then the next hour in an arrow part, then sealed: every row kept once in the reader's view, the parquet not read twice; B10 two parts then sealed:
re-read, the reader's first-of-each-moment rule keeps each row once; B11 caught_up counts binary rows; B12 GAPS.parquet (V2.51, LIVE4 V0_14_2) read first, same rows as GAPS.tsv; B13 (V2.52) arrow_main_thread: the system allocator, threads read parquet without a crash; B14 (V2.53) an hour with its parquet and a newer part: both read.
USE: python3 -B test_live_rows_v1.py <home>     exit 0 = all PASS"""
import os, shutil, sys, tempfile
HOME = sys.argv[1]
sys.path.insert(0, os.path.join(HOME, 'code'))
import pyarrow as pa, pyarrow.ipc as ipc, pyarrow.parquet as pq
import u2_readers.live_rows as LR
import u2_readers.live_export as LE
import u2_readers.live_hist as H
RES = []
def check(n, ok, info=''):
    RES.append(bool(ok)); print('%s %s%s' % ('PASS' if ok else 'FAIL', n, ' ' + str(info)[:300] if not ok else ''))
EXPORT = pa.schema([('code', pa.string()), ('coin', pa.string()), ('as_of_us', pa.int64()), ('known_at_us', pa.int64()), ('value', pa.float64()),
                    ('value_text', pa.string()), ('stale', pa.int8()), ('side', pa.string()), ('setting', pa.string())])
def fe(s):
    try: f = float(s)
    except ValueError: return float('nan'), s
    return (f, None) if repr(f) == s else (f, s)
def batch(lines):
    c = {k: [] for k in EXPORT.names}
    for ln in lines:
        x = ln.split('\t'); x += [''] * (8 - len(x)); v, vt = fe(x[4])
        for k, y in zip(('code', 'coin', 'as_of_us', 'known_at_us', 'value', 'value_text', 'stale', 'side', 'setting'),
                        (x[0], x[1], int(x[2]), int(x[3]), v, vt, 1 if x[5] == '1' else 0, x[6], x[7])):
            c[k].append(y)
    return pa.RecordBatch.from_pydict(c, schema=EXPORT)
def part(path, lines, sch=EXPORT, b=None):
    with open(path, 'wb') as f:
        w = ipc.new_stream(f, sch); w.write_batch(b if b is not None else batch(lines)); w.close()
W = tempfile.mkdtemp(prefix='rows_v1_')
D = '20261127'; D0 = H.day0_us(D)
def ln(code, coin, sec, v, st='0', side='', why=''):
    return '%s\t%s\t%d\t%d\t%s\t%s\t%s\t%s' % (code, coin, D0 + sec * 10**6, D0 + sec * 10**6 + 1500000, v, st, side, why)
L = [ln('C1.S01', 'BTC', 36000, '1.5'), ln('C1.S02', 'BTC', 36000, '7'), ln('E2.S01', 'BTC', 36000, 'NaN', why='NO_FILE'), ln('X1.CTXM.S14', 'MARKET', 36000, 'LONGS_PAY'),
     ln('D2.S02', 'BTC', 36000, '-0.0015', st='1', side='1', why='set=a'), ln('C1.S01', 'ETH', 36000, '61592.6408510638'), ln('C1.S01', 'BTC', 36060, '2.5')]
dd = os.path.join(W, 'inputs', 'day=' + D); os.makedirs(dd)
part(os.path.join(dd, 'export_10.r123.arrow'), L)
f, tabs = LR.tables(dd, 'export_10')
check('B1 an arrow part gives the tsv lines back exactly', f == 'arrow' and LR.lines_of(tabs[0][1]) == L, LR.lines_of(tabs[0][1]))
pq.write_table(pa.Table.from_batches([batch(L)]), os.path.join(dd, 'export_10.parquet'), compression='zstd')
os.remove(os.path.join(dd, 'export_10.r123.arrow'))                       # the writer removes the parts it sealed
f, tabs = LR.tables(dd, 'export_10')
check('B2 the sealed parquet the same', f == 'parquet' and LR.lines_of(tabs[0][1]) == L)
open(os.path.join(dd, 'export_09.tsv'), 'w').write('\n'.join(L[:2]) + '\n')
part(os.path.join(dd, 'export_11.r5.arrow'), L[:3]); part(os.path.join(dd, 'export_11.r60.arrow'), L[3:])
check('B3 forms: parquet, parts, tsv', [LR.form(dd, s)[0] for s in LR.stems(dd, 'export')] == ['tsv', 'parquet', 'arrow'])
dd0 = os.path.join(W, 'inputs', 'day=20261126'); os.makedirs(dd0); open(os.path.join(dd0, 'export_23.tsv'), 'w').write(L[0] + '\n')
check('B4 newest hours, newest first', [s for _, s in LR.newest(os.path.join(W, 'inputs'), 'export', 2)] == ['export_11', 'export_10'])
check('B5 tail across two parts', LR.tail(dd, 'export_11', 90 * 5) == L[2:] and LR.tail(dd, 'export_11', 10_000) == L)
check('B6 counts from the footer and the parts', LR.counts(dd, 'export_10') == ('parquet', [(os.path.join(dd, 'export_10.parquet'), 7)])
      and [n for _, n in LR.counts(dd, 'export_11')[1]] == [3, 4])
nf = LE.newest_files(os.path.join(W, 'inputs'))
check('B7 live_export on binary hours', nf == [os.path.join(dd, 'export_11'), os.path.join(dd, 'export_10')] and LE.contract_of(nf[0]) == LE.CONTRACT_VERSION
      and LE.tail_lines(nf[0], 10_000) == L and LE.hour_size(nf[1]) == 7 * 90 and LE.tail_lines(os.path.join(dd, 'export_09.tsv'), 10_000) == L[:2], nf)
T = ['1795773600000000\tfeed\t7792\t383.9\t1795773906248204', '1795773600000000\tE3\t85\t14.3\t1795773906248204']
sch = pa.schema([('c%d' % i, pa.string()) for i in range(5)])
part(os.path.join(dd, 'TICKS_11.r5.arrow'), None, sch, pa.RecordBatch.from_pydict({'c%d' % i: [t.split('\t')[i] for t in T] for i in range(5)}, schema=sch))
check('B8 TICKS parts give the tsv lines back', LR.tail(dd, 'TICKS_11', 10_000) == T and LR.newest(os.path.join(W, 'inputs'), 'TICKS', 1) == [(dd, 'TICKS_11')])
# the keeper
R = os.path.join(W, 'k'); kd = os.path.join(R, 'day=' + D); os.makedirs(kd); HI = os.path.join(W, 'hist')
open(os.path.join(kd, 'export_09.tsv'), 'w').write('\n'.join(L[:3]) + '\n')
H.keep_once(R, HI, 'inputs')
part(os.path.join(kd, 'export_10.r77.arrow'), L[3:5])
H.keep_once(R, HI, 'inputs')
with open(os.path.join(kd, 'export_10.r77.arrow'), 'wb') as f:
    w = ipc.new_stream(f, EXPORT); w.write_batch(batch(L[3:5])); w.write_batch(batch(L[5:])); w.close()
H.keep_once(R, HI, 'inputs')
pq.write_table(pa.Table.from_batches([batch(L[3:])]), os.path.join(kd, 'export_10.parquet')); os.remove(os.path.join(kd, 'export_10.r77.arrow'))
n_before = os.path.getsize(os.path.join(HI, 'day=' + D, 'inputs', 'BTC.bin'))
H.keep_once(R, HI, 'inputs')
n_after = os.path.getsize(os.path.join(HI, 'day=' + D, 'inputs', 'BTC.bin'))
s = H.series_of(HI, 'inputs', D, 'BTC', 'C1.S01'); m = H.series_of(HI, 'inputs', D, 'MARKET', 'X1.CTXM.S14'); e = H.series_of(HI, 'inputs', D, 'ETH', 'C1.S01')
check('B9 tsv hour, then a part, then sealed: every row once, the parquet not read again', s and s[2] == ['1.5', '2.5'] and m[2] == ['LONGS_PAY'] and e[2] == ['61592.64']
      and n_before == n_after, (s, m, e, n_before, n_after))
part(os.path.join(kd, 'export_11.r1.arrow'), [ln('C1.S01', 'BTC', 39600, '3.5')]); part(os.path.join(kd, 'export_11.r2.arrow'), [ln('C1.S01', 'BTC', 39660, '4.5')])
H.keep_once(R, HI, 'inputs')
pq.write_table(pa.Table.from_batches([batch([ln('C1.S01', 'BTC', 39600, '3.5'), ln('C1.S01', 'BTC', 39660, '4.5')])]), os.path.join(kd, 'export_11.parquet'))
for q in ('export_11.r1.arrow', 'export_11.r2.arrow'):
    os.remove(os.path.join(kd, q))
H.keep_once(R, HI, 'inputs')
s = H.series_of(HI, 'inputs', D, 'BTC', 'C1.S01')
check('B10 two parts then sealed: read again, each row once in the reader', s[2] == ['1.5', '2.5', '3.5', '4.5'], s[2] if s else s)
ok, why = H.caught_up(HI, 'inputs', D, R)
part(os.path.join(kd, 'export_12.r1.arrow'), L)
ok2, why2 = H.caught_up(HI, 'inputs', D, R)
check('B11 caught_up counts binary rows', ok and ok2 and why == '0 MB to read', (why, why2))
import u2_readers.live_now as N
gd = os.path.join(W, 'g', 'day=' + D); os.makedirs(gd)
open(os.path.join(gd, 'GAPS.tsv'), 'w').write('from_minute_us\tto_minute_us\tfrom_utc\tto_utc\tminutes\tcause\twritten_utc\n1\t2\t2026-11-27T02:13:00Z\t2026-11-27T07:09:00Z\t297\tnot running\t2026-11-27T07:10:02Z\n')
g1 = N.gaps(os.path.join(W, 'g'))
pq.write_table(pa.table({'from_minute_us': pa.array([1], pa.int64()), 'to_minute_us': pa.array([2], pa.int64()), 'from_utc': ['2026-11-27T02:13:00Z'],
                         'to_utc': ['2026-11-27T07:09:00Z'], 'minutes': pa.array([297], pa.int64()), 'cause': ['not running'], 'written_utc': ['2026-11-27T07:10:02Z']}),
               os.path.join(gd, 'GAPS.parquet'))
g2 = N.gaps(os.path.join(W, 'g'))
check('B12 GAPS.parquet read first, the same rows as GAPS.tsv', g2['rows'] == g1['rows'] and g2['read_from'].endswith('GAPS.parquet') and g1['rows'][0]['minutes'] == '297', (g1, g2))
# B14 (V2.53, LIVE4 13:25Z): an hour holding its parquet and a newer part: both read, nothing short, nothing twice
md = os.path.join(W, 'mixed', 'day=' + D); os.makedirs(md)
pq.write_table(pa.Table.from_batches([batch(L[:4])]), os.path.join(md, 'export_13.parquet')); part(os.path.join(md, 'export_13.r20261127T132154_1356.arrow'), L[4:])
f13, _ = LR.form(md, 'export_13')
whole = [l for _, t in LR.tables(md, 'export_13')[1] for l in LR.lines_of(t)]
R2 = os.path.join(W, 'mixed'); HI2 = os.path.join(W, 'hist2')
H.keep_once(R2, HI2, 'inputs'); H.keep_once(R2, HI2, 'inputs')
s2 = H.series_of(HI2, 'inputs', D, 'BTC', 'C1.S01'); ok3, why3 = H.caught_up(HI2, 'inputs', D, R2)
check('B14 a parquet and a newer part in one hour: both read, in order, once', f13 == 'mixed' and whole == L and LR.tail(md, 'export_13', 10_000) == L
      and [n for _, n in LR.counts(md, 'export_13')[1]] == [4, 3] and s2[2] == ['1.5', '2.5'] and ok3 and why3 == '0 MB to read', (f13, whole, s2, why3))
import subprocess
probe = os.path.join(W, 'probe.parquet'); pq.write_table(pa.Table.from_batches([batch(L)]), probe)
code = ("import sys, threading; sys.path.insert(0, %r); import u2_readers.live_rows as LR; print(LR.arrow_main_thread()); "
        "f = lambda: print(LR.table_of(%r).num_rows, LR.counts(%r, 'probe')[0], flush=True); "
        "ts = [threading.Thread(target=f) for _ in range(4)]; [t.start() for t in ts]; [t.join() for t in ts]; print('OK')") % (os.path.join(HOME, 'code'), probe, W)
env = {k: v for k, v in os.environ.items() if k != 'ARROW_DEFAULT_MEMORY_POOL'}
r = subprocess.run([sys.executable, '-B', '-c', code], capture_output=True, text=True, env=env, timeout=120)
check('B13 the server main-thread load (system allocator): parquet read in request threads does not crash', r.returncode == 0 and r.stdout.startswith('system') and r.stdout.strip().endswith('OK'), (r.returncode, r.stdout[-200:], r.stderr[-200:]))
shutil.rmtree(W, ignore_errors=True)
print('LIVE ROWS %s %d of %d' % ('PASS' if all(RES) else 'FAIL', sum(RES), len(RES)))
sys.exit(0 if all(RES) else 3)
