"""test_keycounts_v1.py (Live/feed V1.10.4, LIVE4 4 Dec 2026).
On V1.10.3 the availability lane counted the keys of a signed file and of its twin with two Python sets of tuples (av_l2_inputs.keyset):
12-16 GB for 15-25 min on every bookTicker hour. V1.10.4 counts them on arrow columns (av_l2_inputs.key_counts).
K1 av_l5_process uses key_counts, not two keysets (fails on V1.10.3)
K2 planted files (duplicates, a null in each key column, keys only on one side, string and integer keys): the four numbers equal the sets'
K3 a float key column: the sets' answer (fallback), equal
K4 two different real sealed hours of markPrice (the record root, read only): equal to the sets'
python3 -B test_keycounts_v1.py <home> [record root]"""
import glob, os, sys, tempfile
HOME = os.path.abspath(sys.argv[1]); ROOT = sys.argv[2] if len(sys.argv) > 2 else None
sys.path[:0] = [os.path.join(HOME, 'tree', 'team', 'FEED', 'release_v17_3_2'), os.path.join(HOME, 'code')]
import pyarrow as pa, pyarrow.parquet as pq
import av_l2_inputs as I
fails = []
src = open(os.path.join(HOME, 'code', 'av_l5_process.py')).read()
if 'key_counts(sp, twin, key)' not in src or 'ks, kt = keyset(sp, key), keyset(twin, key)' in src:
    fails.append('K1 av_l5_process still builds two key sets')
def sets(a, b, key):
    ks, kt = I.keyset(a, key), I.keyset(b, key); return len(ks), len(kt), len(ks - kt), len(kt - ks)
if not hasattr(I, 'key_counts'):
    fails.append('K2 no key_counts')
else:
    d = tempfile.mkdtemp(prefix='kc_')
    a = pa.table({'symbol': ['BTC', 'BTC', 'ETH', None, 'SOL', 'ETH', ''], 'u': [1, 1, 2, 3, None, 2, 0], 'x': [0.1] * 7})
    b = pa.table({'symbol': ['BTC', 'ETH', None, None, 'XRP', '', None], 'u': [1, 2, 3, 3, 9, 0, None], 'x': [0.2] * 7})
    pa_, pb_ = os.path.join(d, 'a.parquet'), os.path.join(d, 'b.parquet'); pq.write_table(a, pa_); pq.write_table(b, pb_)
    for key in (['symbol', 'u'], ['symbol'], ['u']):
        for x, y in ((pa_, pb_), (pb_, pa_), (pa_, pa_)):
            got, want = I.key_counts(x, y, key), sets(x, y, key)
            if got != want: fails.append('K2 %s %s %s: %s, sets %s' % (key, os.path.basename(x), os.path.basename(y), got, want))
    got, want = I.key_counts(pa_, pb_, ['symbol', 'x']), sets(pa_, pb_, ['symbol', 'x'])
    if got != want: fails.append('K3 float key: %s, sets %s' % (got, want))
    if ROOT:
        f = sorted(x for x in glob.glob(os.path.join(ROOT, 'sealed', 'day=*', 'markPrice', 'hour=*.parquet')) if 'late' not in x)[-2:]
        if len(f) == 2:
            for x, y in ((f[0], f[1]), (f[1], f[1])):
                got, want = I.key_counts(x, y, ['symbol', 'E']), sets(x, y, ['symbol', 'E'])
                if got != want: fails.append('K4 %s: %s, sets %s' % (x, got, want))
            print('K4 real markPrice', f[0][-30:], f[1][-30:], I.key_counts(f[0], f[1], ['symbol', 'E']))
print('KEYCOUNTS TESTS %s %s' % ('PASS' if not fails else 'FAIL', fails)); sys.exit(1 if fails else 0)
