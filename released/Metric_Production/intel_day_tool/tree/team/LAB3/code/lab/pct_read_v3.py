"""OWNER: EDGE2 (draft for EDGE1 to land). pct_read_v3.py = pct_read_v2 (04b92ad66d657ad1, unchanged, imported) + REASON_GRADES:
EDGE1 ruling PCT-ADDON-A F1 2026-10-19T10:47:35Z: an empty cell whose (metric, reason) is listed in REASON_GRADES_V1.tsv (metric, reason,
band, why) gets that band when the 14-day table has cuts (COST S04, S05, S12, S13 EXHAUSTED: band 24, above every measured
cost; rev b: EDGE1 11:03:47Z the lab grade is the band only, no fifth: fifth_grade_cell gives None for a listed empty cell; the base stays measured costs only, as levels_bin_v4 builds it). The reason is kept beside the grade by the caller.
No cuts (NOT_FILLED and the other codes): no grade, as every other value. A measured value is graded on its value (v2), whatever its reason.
Tests: test_pct_read_v3.py RG1 to RG8, written first."""
import csv

import pct_read_v2 as V2R
from pct_read_v2 import CUTS_CODES, cuts_from_row, pct_grade, fifth_grade  # noqa: F401  (v2 unchanged)

COLS = ('metric', 'reason', 'band', 'why')


def load_reason_grades(path):
    """RG1, RG2: {(metric, reason): band}; ValueError on a bad row"""
    out = {}
    with open(path, newline='') as f:
        rd = csv.DictReader((l for l in f if not l.startswith('#')), delimiter='\t')
        if tuple(rd.fieldnames or ()) != COLS:
            raise ValueError('columns %r, want %r' % (rd.fieldnames, COLS))
        for r in rd:
            k = (r['metric'], r['reason'])
            ba = int(r['band'])
            if not 1 <= ba <= 24:
                raise ValueError('band %d outside 1..24: %r' % (ba, k))
            if k in out:
                raise ValueError('duplicate %r' % (k,))
            out[k] = ba
    return out


def _empty(v):
    return v is None or v != v


def _has_cuts(rows14):
    s = {r['side']: r for r in rows14}
    return s['pooled']['code'] in CUTS_CODES


def pct_grade_cell(metric, v, reason, rows14, none, rg):
    """RG3 to RG8: the band of one cell (value v or empty with its reason)"""
    if not _empty(v):
        return V2R.pct_grade(v, rows14, none)
    g = rg.get((metric, reason or ''))
    return g if (g and _has_cuts(rows14)) else None


def fifth_grade_cell(metric, v, reason, rows14, none, rg):
    """RG3 to RG8: the fifth of one cell; a listed empty cell has no fifth (bands only, EDGE1 11:03:47Z)"""
    if not _empty(v):
        return V2R.fifth_grade(v, rows14, none)
    return None
