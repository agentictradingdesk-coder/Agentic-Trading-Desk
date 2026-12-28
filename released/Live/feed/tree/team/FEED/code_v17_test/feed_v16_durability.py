"""feed_v16_durability (team/FEED, TEST model of FEED_SCOPE_ARCH_V1_7 R7, N02; 26 Oct 2026).

R7 as V1.7 states it: a power cut keeps every batch whose declaration (its fsync line) COMPLETED before the cut and loses every row not
yet covered by one: rows still queued, the open batch, and closed batches whose fsync had not completed. There is no hard bound on the
age of a lost row: the 250 ms p99 declare target (R5) is a measured percentile, not a maximum. This model is the contract the tests
check; the real writer is measured in T16/T17 and by the power-interruption fixture of T45. Stdlib only."""


def lost_at_cut(rows, batches, cut_ns):
    """rows: [(row_id, recv_ns, batch_id or None)]; batches: {batch_id: (closed_ns or None, durable_ns or None)}.
    -> (kept row ids, lost row ids). A row is kept only if its batch's declaration completed at or before cut_ns."""
    kept, lost = [], []
    for rid, recv, b in rows:
        if recv > cut_ns:
            continue                                         # not received yet
        d = None if b is None else batches[b][1]
        (kept if d is not None and d <= cut_ns else lost).append(rid)
    return kept, lost


def max_lost_age_ms(rows, batches, cut_ns):
    """the age at the cut of the oldest lost row (ms), or 0."""
    _, lost = lost_at_cut(rows, batches, cut_ns)
    ages = [(cut_ns - r[1]) / 1e6 for r in rows if r[0] in set(lost)]
    return max(ages) if ages else 0
