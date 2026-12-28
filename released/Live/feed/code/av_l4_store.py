"""av_l4_store.py (Live/feed V1.5, LIVE4 31 Oct 2026; layer L4, the availability lane): what the lane writes, moved verbatim from
feed_v17_3_avail: one side file (never over an existing one: 'xb'), and the rows of a day's AVAIL.tsv (appended; the header once)."""
import os

import pyarrow.parquet as pq

from av_l0_base import AVAIL_COLS, HEAD, S0, file_sha16


def write_avail(src, dst, key):
    t = pq.read_table(src, columns=key + AVAIL_COLS)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, 'xb') as f:
        pq.write_table(t, f, **S0.WRITER)
    return file_sha16(dst), t.num_rows


def append_index(out, D, rows):
    p = os.path.join(out, 'day=%s' % D, 'AVAIL.tsv'); os.makedirs(os.path.dirname(p), exist_ok=True)
    new = not os.path.exists(p)
    with open(p, 'a') as f:
        if new: f.write(HEAD)
        for r in rows: f.write('\t'.join(r) + '\n')
