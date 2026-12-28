"""check_avail_exact_v1 (team/FEED TEST V1_7_3; coordinator 15:48Z: prove EXACT per stream before the reader reads it). READ ONLY.
An INDEPENDENT recomputation of the availability clock of one stream-hour, compared with its staging side file:
- from the raw live parts (feed_v2_read.follow_declared, both roles, receipt hours H-1, H, H+1): every DECLARED copy with exchange time
  in H and recv_wall_ns <= the signed cutoff (H end + 60 s); per block key the minimum declaration wall time (pyarrow group_by min, not
  the twin's merge code);
- against the side file: keys equal, first_declared_ns equal per key, feed_known_ns == first_declared_ns;
- against the SIGNED sealed file: its key set (and how many of its rows repeat a key).
Usage: check_avail_exact_v1.py <root> <staging> <stream> <hour>   prints one JSON line; exit 0 only when EXACT."""
import glob, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
import feed_v2_read as R, feed_v2_seal as S0, feed_v2_blocks as B          # signed, read only
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq


def main(root, staging, stream, H):
    key = list(B.BLOCKS[stream].key); et = S0.EXCH_TIME[stream]
    h0 = S0.hour_start_ms(H); h1 = h0 + 3600000; cut = S0.cutoff_ns(H)
    parts = [p for h in (S0.hour_add(H, -1), H, S0.hour_add(H, 1)) for role in ('a', 'b') for p in R.live_parts(root, h, stream, role=role)]
    tabs = []
    for p in parts:
        for wall, b in R.follow_declared(p, R.new_state(), finished=True):
            t = pa.Table.from_batches([b]).select(list(dict.fromkeys(key + [et, 'recv_wall_ns'])))
            m = pc.and_(pc.and_(pc.greater_equal(t.column(et), h0), pc.less(t.column(et), h1)), pc.less_equal(t.column('recv_wall_ns'), cut))
            t = t.filter(m)
            if t.num_rows: tabs.append(t.select(key).append_column('declared_ns', pa.array([wall] * t.num_rows, pa.int64())))
    ind = pa.concat_tables(tabs).group_by(key).aggregate([('declared_ns', 'min')]) if tabs else None
    ind = ind.rename_columns(key + ['ind_first_declared_ns'])
    side_p = os.path.join(staging, 'day=%s' % H[:8], stream, 'hour=%s.avail.parquet' % H[8:])
    side = pq.read_table(side_p, columns=key + ['first_declared_ns', 'feed_known_ns'])
    sig = pq.read_table(os.path.join(root, 'sealed', 'day=%s' % H[:8], stream, 'hour=%s.parquet' % H[8:]), columns=key)
    sig_u = sig.group_by(key).aggregate([]) if sig.num_rows else sig
    j = side.join(ind, keys=key, join_type='full outer')
    both = j.filter(pc.and_(pc.is_valid(j.column('first_declared_ns')), pc.is_valid(j.column('ind_first_declared_ns'))))
    eq = pc.sum(pc.cast(pc.equal(both.column('first_declared_ns'), both.column('ind_first_declared_ns')), pa.int64())).as_py() or 0
    fk = pc.sum(pc.cast(pc.equal(side.column('first_declared_ns'), side.column('feed_known_ns')), pa.int64())).as_py() or 0
    js = sig_u.join(side.select(key), keys=key, join_type='full outer', left_suffix='', right_suffix='_s')
    out = {'stream': stream, 'hour': H, 'side_rows': side.num_rows, 'independent_keys': ind.num_rows, 'signed_rows': sig.num_rows,
           'signed_keys': sig_u.num_rows, 'signed_repeated_rows': sig.num_rows - sig_u.num_rows, 'clock_equal': eq,
           'only_in_side': j.num_rows - ind.num_rows, 'only_in_independent': j.num_rows - side.num_rows, 'feed_known_eq_first_declared': fk,
           'signed_vs_side_union': js.num_rows, 'side_dup_keys': side.num_rows - side.group_by(key).aggregate([]).num_rows}
    out['EXACT'] = (eq == side.num_rows == ind.num_rows == sig_u.num_rows == js.num_rows and fk == side.num_rows and out['side_dup_keys'] == 0)
    print(json.dumps(out, sort_keys=True), flush=True)
    return 0 if out['EXACT'] else 1


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:5]))
