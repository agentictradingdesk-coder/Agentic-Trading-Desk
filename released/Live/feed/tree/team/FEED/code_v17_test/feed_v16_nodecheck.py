"""feed_v16_nodecheck (team/FEED, FEED V1_6 TEST build, 26 Oct 2026; FEED_SCOPE_ARCH_V1_6 s5.6, B03; O5 answer a48ed49f): coverage proof of
one HL node hour from block heights already decoded by the one node parser. Spine = node_fills_by_block; misc_events_by_block must agree
on first height, last height and row count. Returns ('GOOD', None), ('NOT_TERMINAL', why) while the source may still grow, or
('NOT_GOOD', reason) with reason node_partial / node_missing / node_mismatch. Decode and hash failures are the parser's (node_corrupt).
A "last block near the hour end" threshold is never used. Stdlib only."""


def contiguous(heights):
    return all(b == a + 1 for a, b in zip(heights, heights[1:]))


# V1.7 B03: the per-kind proof. A kind is provable only if it writes ONE RECORD PER BLOCK, with or without events (O5, SCOUT 15 Oct,
# 1 Dec 2025 and 20-24 Oct 2026: both kinds). Then a complete file of H holds exactly the spine's heights, so a clean prefix, an interior
# hole or an empty file is caught by heights alone, and an hour without events is a set of records with empty event lists. A kind not in
# this set (a sparse kind, a new kind) has no proof: never GOOD, it stays pending and ends node_unproven at the deadline.
EVERY_BLOCK_KINDS = ('node_fills_by_block', 'misc_events_by_block')


def node_hour_check(spine, other, prev_last, next_first, next_exists, other_kind='misc_events_by_block'):
    """spine, other: block heights of hour H in file order (spine kind, cross-check kind); prev_last: last spine height of H-1 or None;
    next_first: first spine height of H+1 or None; next_exists: the H+1 file of the spine kind exists."""
    if other_kind not in EVERY_BLOCK_KINDS:
        return 'NOT_TERMINAL', 'node_unproven: %s has no per-block proof' % other_kind
    if not next_exists or next_first is None:
        return 'NOT_TERMINAL', 'next hour not there yet'
    if prev_last is None:
        return 'NOT_TERMINAL', 'previous hour not there: the first block of H is unproven'
    if not spine:
        return 'NOT_GOOD', 'node_missing'
    if not contiguous(spine):
        return 'NOT_GOOD', 'node_partial'
    if spine[0] != prev_last + 1:
        return 'NOT_GOOD', 'node_partial'
    if spine[-1] != next_first - 1:
        return 'NOT_GOOD', 'node_partial'
    if other is None:
        return 'NOT_GOOD', 'node_missing'
    if (len(other), other[:1], other[-1:]) != (len(spine), spine[:1], spine[-1:]) or not contiguous(other):
        return 'NOT_GOOD', 'node_mismatch'
    return 'GOOD', None
