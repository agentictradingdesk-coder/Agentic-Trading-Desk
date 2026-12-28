"""feed_v17_3_1_read (team/FEED, TEST build V1_7_3_1; outside review 15:48Z): feed_v17_3_read.read_hour with ONE extra refusal: a listed side
file whose block key repeats (two rows for one key) is FeedIntegrityError, checked before any row is read. A repeated key would make
the clock join ambiguous (one sealed row could match two clocks). Everything else is feed_v17_3_read unchanged (imported, not copied)."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import feed_v17_3_read as R3                                               # noqa: E402
import pyarrow.parquet as pq                                               # noqa: E402

V, B = R3.V, R3.B
Typed, FeedIntegrityError, MODES, GRADES = R3.Typed, R3.FeedIntegrityError, R3.MODES, R3.GRADES


def check_side_keys(root, hour, stream, avail_dir=None):
    """every listed side file of (hour, stream): its key must not repeat. -> number of side files checked."""
    avail_dir = avail_dir or os.path.join(root, 'sealed')
    key = list(B.BLOCKS[stream].key); n = 0
    for r in V.manifest_rows(root, hour, stream, V.manifest_days(hour)):
        ap = R3.avail_for(avail_dir, r)
        if ap is None: continue
        t = pq.read_table(ap, columns=key); u = t.group_by(key).aggregate([]).num_rows
        if u != t.num_rows: raise FeedIntegrityError('side file repeats %d key(s): %s' % (t.num_rows - u, os.path.basename(ap)))
        n += 1
    return n


def read_hour(root, hour, stream, coins=None, columns=None, mode='RECONSTRUCT', cutoff_ns=None, grade=None, window=None, avail_dir=None):
    if mode != 'GRADE_KNOWN_AT' and (window is None or window[0] <= hour[:8] <= window[1]):
        check_side_keys(root, hour, stream, avail_dir)
    return R3.read_hour(root, hour, stream, coins=coins, columns=columns, mode=mode, cutoff_ns=cutoff_ns, grade=grade, window=window, avail_dir=avail_dir)
