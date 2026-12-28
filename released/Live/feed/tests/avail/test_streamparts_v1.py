"""test_streamparts_v1.py (Live/feed V1.10.6, LIVE4 4 Dec 2026).
On V1.10.5 the availability lane's re-seal (feed_v16_seal.seal_hour_v16) read each live part through _stamped_batches, which takes
R.follow_declared(..., finished=True): a LIST of every declared batch of the part (a bookTicker part is 1.6 GB), so the whole part sat in
memory at once (peak 8-11 GB on bookTicker hours with the mimalloc pool keeping freed blocks). V1.10.6 reads one declared batch at a time
(av_l0_base.stamped_batches, installed as S16._stamped_batches) and the lane runs on the system memory pool.
S1 the lane's re-seal uses the streaming reader (fails on V1.10.5)
S2 planted parts (declared lines of several batches, a line that declares nothing new, an undeclared complete tail, a torn tail, an empty
   log, no log): the streamed batches equal the old _stamped_batches' (values, declared_ns, role, order)
S3 memory: a 330 MB planted part streamed holds under 20 MB of arrow memory at once (the old reader: the whole part)
S4 the entry sets ARROW_DEFAULT_MEMORY_POOL=system before pyarrow is imported
python3 -B test_streamparts_v1.py [<home>] (default: this home; the mutants guard runs it so)"""
import os, sys, tempfile
HOME = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path[:0] = [os.path.join(HOME, 'tree', 'team', 'FEED', 'release_v17_3_2'), os.path.join(HOME, 'code')]
import pyarrow as pa, pyarrow.ipc as ipc
import feed_v16_seal as S16
OLD = S16._stamped_batches                                                 # before av_l0_base is imported: the released reader
import av_l0_base as A
fails = []
NEW = getattr(A, 'stamped_batches', None)
if NEW is None or S16._stamped_batches is not NEW:
    fails.append('S1 the re-seal does not use av_l0_base.stamped_batches')


def part(d, name, nb, rows, declared, tail='', log=True):
    """an IPC stream of nb batches; fsync lines (wall, batches_through, rows_through, held) for the batch counts in declared"""
    p = os.path.join(d, name + '.arrow'); sch = pa.schema([('symbol', pa.string()), ('u', pa.int64()), ('px', pa.float64())])
    with open(p, 'wb') as f:
        w = ipc.new_stream(f, sch)
        for i in range(nb):
            w.write_batch(pa.record_batch([pa.array(['S%d' % (j % 7) for j in range(rows)]), pa.array([i * rows + j for j in range(rows)], pa.int64()),
                                           pa.array([float(i + j) for j in range(rows)])], schema=sch))
        if tail != 'torn': w.close()
    if tail == 'torn':
        with open(p, 'ab') as f: f.write(b'\xff\xff\xff\xff\x40\x00')
    if log:
        with open(p[:-len('.arrow')] + '.fsync.tsv', 'w') as f:
            f.write('wall_ns\tbatches_through\trows_through\theld_ns\n')
            for k, bt in enumerate(declared):
                f.write('%d\t%d\t%d\t%s\n' % (1796000000000000000 + k * 10**9, bt, bt * rows, '' if k % 2 else str(1796000000000000000 + k)))
    return p


if NEW is not None:
    d = tempfile.mkdtemp(prefix='sp_')
    cases = [('a', 6, 50, [1, 3, 3, 6], ''), ('b', 5, 40, [2, 2, 4], ''), ('c', 4, 30, [1], 'torn'), ('d', 3, 20, [], ''),
             ('e', 3, 20, [3], ''), ('f', 2, 10, None, '')]
    for name, nb, rows, dec, tail in cases:
        p = part(d, name, nb, rows, dec or [], tail, log=dec is not None)
        for role in ('A', 'B'):
            o, n = list(OLD(p, role)), list(NEW(p, role))
            if len(o) != len(n) or any(not x.equals(y) for x, y in zip(o, n)):
                fails.append('S2 part %s role %s: %d batches old, %d new, or values differ' % (name, role, len(o), len(n)))
    big = part(d, 'big', 60, 250000, [10, 20, 40, 60])                     # about 330 MB of columns, 5.5 MB a batch
    pool = pa.default_memory_pool()

    def peak(gen):
        hi = 0; base = pool.bytes_allocated()
        for b in gen:
            hi = max(hi, pool.bytes_allocated() - base); del b
        return hi
    pn = peak(NEW(big, 'A'))
    if pn >= 20 * 2**20:
        fails.append('S3 streaming held %.0f MB at once' % (pn / 2**20))
    po = peak(OLD(big, 'A'))
    print('S3 arrow memory at once: old %.0f MB, new %.0f MB' % (po / 2**20, pn / 2**20))
    if not pn * 5 < po:
        fails.append('S3 streaming not well under the old reader (%.0f vs %.0f MB)' % (pn / 2**20, po / 2**20))
src = open(os.path.join(HOME, 'code', 'feed_v17_3_avail.py')).read()
i, j = src.find("os.environ.setdefault('ARROW_DEFAULT_MEMORY_POOL', 'system')"), src.find('from av_l1_settings')
if i < 0 or not i < j:
    fails.append('S4 the entry does not set the system pool before the lane imports pyarrow')
print('STREAMPARTS TESTS %s %s' % ('PASS' if not fails else 'FAIL', fails)); sys.exit(1 if fails else 0)
