"""av_l0_base.py (Live/feed V1.5, LIVE4 31 Oct 2026; layer L0 of ARCHITECTURE.md, the availability lane): the lane's numbers and names,
moved verbatim from feed_v17_3_avail (release_v17_3_2): the released seal twin (feed_v16_seal, an exact copy in
tree/team/FEED/release_v17_3_2, found on the path the entry or a test sets) with the signed modules it carries (S0 the seal, B the
blocks, R the reader), the side files' clock columns, the look-back of --auto, the AVAIL.tsv header, and the file hash (V1.4's sha16,
named file_sha16 here: fd_recvp99.sha16 hashes bytes, and code/ defines a name once, guard S02)."""
import hashlib

import pyarrow as pa

import feed_v16_seal as S16                                                # the released twin of the signed seal (tree/, exact copy)

S0, B, R = S16.S0, S16.B, S16.R


def stamped_batches(path, role):
    """V1.10.6 (LIVE4 4 Dec 2026): S16._stamped_batches, one
    declared batch at a time. The released reader takes R.follow_declared(path, finished=True), a list of EVERY declared batch of the part
    (a bookTicker part is 1.6 GB, all of it in memory at once). Same fsync lines, same reads (R.read_declared_batches, one batch a call),
    same order, same columns: declared ones first with their fsync wall time, then any complete undeclared batch with declared_ns null.
    Installed below as S16._stamped_batches, so seal_hour_v16 (the released twin, unchanged) reads parts this way in the lane only."""
    st = R.new_state(); n = 0; src = None
    try:
        for wall, bt, _rt, _held in R.new_fsync_lines(path, st):
            while st['batches'] < bt:
                if src is None: src = pa.OSFile(path, 'rb')
                bs, st['schema'], st['off'] = R.read_declared_batches(src, st['off'], 1, st['schema'])
                b = bs[0]; del bs; st['batches'] += 1; n += 1
                yield b.append_column('declared_ns', pa.array([wall] * b.num_rows, pa.int64())).append_column('role', pa.array([role] * b.num_rows, pa.string()))
                del b
    finally:
        if src is not None: src.close()
    for i, b in enumerate(R.iter_segment_batches(path)):
        if i < n:
            continue
        yield b.append_column('declared_ns', pa.array([None] * b.num_rows, pa.int64())).append_column('role', pa.array([role] * b.num_rows, pa.string()))


S16._stamped_batches = stamped_batches
AVAIL_COLS = [c for c, _ in S16.NEW_COLS]
AUTO_BACK_H = 12
HEAD = 'stream\thour\tkind\tfile\tsha16\trows\tkeys_signed\tkeys_avail\tkeys_missing\tkeys_extra\tsigned_file\tsigned_sha16\tcode_sha16\twritten_utc\n'


def file_sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()[:16]
