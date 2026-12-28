"""OWNER: EDGE1. pct_read_v2.py: how a table reads the % files (TREE's S3, 06:26:48Z ask; tests test_pct_read_v2.py PRD1 to PRD6 first).
v2 (17 Oct 2026, BED 11:33:50Z, job 14103; EDGE1 ruling 11:4xZ): v1 894c8fef's CUTS_CODES lacked 'POOLED_FALLBACK', the code levels_bin_v4
writes for a side that reads the pooled cuts (fifths_rule_v2.FALLBACK, rule 12c); its row holds the pooled cuts, grid and f1..f4, so a value
on that side got no grade (r_p empty: 45 cells of 24 Sep, B1.S04 ZEC and E3.S01 ETH plus sides). Nothing else changes.
The files: <root>/day=<D>/<P>.parquet (levels_bin_v3/v4), one row per (metric 'P.name', owner, window 14 or 30, side pooled/minus/plus):
code, n, n_none, n_empty, min_count, f1..f4 (the five-grade cuts), c_<edge> for the 23 edges below 100 (0.1, 1, 5, 10 .. 95, 99, 99.9),
empty (the empty bands' edges). A NaN c_<edge> is either an edge the base cannot reach (REACH: edges_for(n)) or an empty band (listed in
'empty'); cuts_from_row() tells them apart (a side's edges are its numbers and its empty bands: the row's n is the pooled base's), so the grade is pct_rule_v2's own grade_signed, never re-made here.
  band (r_p): pct_grade(v, rows14, none) -> int, 0 = the none value, 1 (bottom 0.1%) .. 24 (top 0.1%), minus kept, None = no grade
  fifth (r_f): fifth_grade(v, rows14, none) -> 0 .. 5, minus kept, None = no grade (fifths_rule_v2.grade_signed on f1..f4)
Window 14 gives r_p and r_f (the card's, as FIFTHS); window 30 is beside, for the liquidation readings (the owner)."""

CUTS_CODES = ('CUTS', 'POOLED_FALLBACK', 'FALLBACK', 'UNSIGNED')   # v2: + POOLED_FALLBACK (fifths_rule_v2.FALLBACK); 'FALLBACK' kept as v1


def _edge_key(e):
    return 'c_' + str(float(e)).rstrip('0').rstrip('.').replace('.', '_')


def cuts_from_row(r):
    """PRD1, PRD5: one side's row -> pct_rule_v2 Cuts (with .edges and .full) or the row's reason"""
    import pct_rule_v2 as V2
    if r['code'] not in CUTS_CODES:
        return r['code']
    full = V2._edges(V2.EDGES)
    empty = set(x for x in (r.get('empty') or '').split(',') if x)
    used, vals = [], []
    for e in full[:-1]:                    # the side's own edges: a number or an empty band (n is the pooled base's, not the side's)
        v = r.get(_edge_key(e))
        if str(e) in empty:
            used.append(e)
            vals.append(None)
        elif v is not None and v == v:
            used.append(e)
            vals.append(_num(v))
    used = tuple(used) + (full[-1],)
    c = V2.Cuts(tuple(vals))
    c.edges, c.full = used, full
    return c


def _num(v):
    import fifths_rule_v2 as FR
    return FR.num(repr(float(v)))


def _sides(rows14):
    """rows of one (metric, owner, window 14): {'pooled': row, 'minus': row, 'plus': row}"""
    return {r['side']: r for r in rows14}


def pct_grade(v, rows14, none):
    """PRD2, PRD5: the band of v (pct_rule_v2.grade_signed on the 14-day cuts)"""
    import pct_rule_v2 as V2
    s = _sides(rows14)
    pooled = cuts_from_row(s['pooled'])
    if isinstance(pooled, str):
        import fifths_rule_v2 as FR
        return 0 if (v is not None and FR.is_none(FR.num(repr(float(v))), none)) else None
    cs = (pooled, (cuts_from_row(s['minus']), None), (cuts_from_row(s['plus']), None))
    g, why = V2.grade_signed(float(v), cs, none)
    return g


def fifth_grade(v, rows14, none):
    """PRD3, PRD5: the fifth of v (fifths_rule_v2.grade_signed on f1..f4 of each side)"""
    import fifths_rule_v2 as FR
    s = _sides(rows14)

    def fc(r):
        if r['code'] not in CUTS_CODES:
            return r['code']
        return tuple(None if r['f%d' % i] != r['f%d' % i] else _num(r['f%d' % i]) for i in range(1, 5))
    pooled = fc(s['pooled'])
    if isinstance(pooled, str):
        return 0 if (v is not None and FR.is_none(FR.num(repr(float(v))), none)) else None
    side = lambda r: pooled if r['code'] == 'UNSIGNED' else fc(r)
    cs = (pooled, (side(s['minus']), None), (side(s['plus']), None))
    g, why = FR.grade_signed(FR.num(repr(float(v))), cs, none)
    return g
