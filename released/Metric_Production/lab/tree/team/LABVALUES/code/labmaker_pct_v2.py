"""labmaker_pct_v2.py (LAB3; v2 = v1 16c109d2 + the fifths restored, LAB3 16:13Z FINDING: lean (pct_maker 39950057 on) drops f1..f4,
and TREE's grades_pct.cuts_f reads them: LAB of 0310 on REFUSED 'f1' (J31805)). A lean row's f1..f4 are made from its own c_* columns by
EDGE1's rule, imported, never re-made: levels_bin_v4.fifths_fast over the FULL edge list (_full()[:-1], _spans, _cols): fifth k = the
last non-empty cut whose edge lies in (EDGE_F[k-1], EDGE_F[k]] (EDGE_F = 20, 40, 60, 80 %), NaN when none; a side row of an UNSIGNED
metric and a row whose code is a word (NOT_FILLED, FEW_VALUES, ONE_VALUE) get NaN, as levels_bin_v4.rows_for writes them. A row that
already holds f1 is left as it is. Proof: every row of a published day (pct24_y52v3, pctx_v1) re-made from its lean copy = its f1..f4.
load_part as v1 otherwise (one definition of the cuts: TREE's)."""
import math

CUT_CODES = ('CUTS', 'POOLED_FALLBACK', 'UNSIGNED')    # fifths_rule_v2.FALLBACK is 'POOLED_FALLBACK' (J31821)


def fifths_of(r):
    """(f1, f2, f3, f4) of a lean row by levels_bin_v4's own rule (see the head)"""
    import levels_bin_v4 as L4
    nan = float('nan')
    code, side = str(r.get('code')), str(r.get('side'))
    if code not in CUT_CODES or (side != 'pooled' and code == 'UNSIGNED'):
        return (nan, nan, nan, nan)
    edges = tuple(L4._full()[:-1]); cols = L4._cols(); out = [nan] * 4
    for e, k in zip(edges, L4._spans(edges)):
        v = r.get(cols[e])
        if k >= 0 and v is not None and v == v:
            out[k] = float(v)
    return tuple(out)


def restore(r):
    if 'f1' in r:
        return r
    for i, v in enumerate(fifths_of(r)):
        r['f%d' % (i + 1)] = v
    return r


def load_part(rd, D, parts, window=14, table='PCT24'):
    from lab3 import tb
    t = tb.read_table(rd, table, int(D))
    want = set(parts)
    has_group = 'group' in t.column_names
    out = {}
    for r in t.to_pylist():
        g = r.pop('group') if has_group else str(r['metric']).split('.')[0]
        if g not in want or r['window'] != window:
            continue
        out.setdefault((str(r['owner']), str(r['metric'])), {})[str(r['side'])] = restore(r)
    return out
