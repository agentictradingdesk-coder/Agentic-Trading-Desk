"""Exact decimal fallback for cancellation in a canonical quantity reconciliation.

Fast grouped floats find suspects. Only suspects are recomputed from the shortest
round-trip decimal representation of canonical numeric inputs. No rounding,
clamping or tolerance change; this checks the decimal quantities represented by
the converted table, not a claim to recover precision discarded by conversion.
"""
from decimal import Decimal,localcontext
import numpy as np

def reconcile_suspects(rebuilt,target,snapshot_ids,snapshot_qty,fill_ids,fill_qty,relative=1e-9,absolute=1e-12,eligible=None):
    rebuilt=np.asarray(rebuilt).copy();target=np.asarray(target)
    bad=np.abs(rebuilt-target)>relative*np.maximum(np.abs(rebuilt),np.abs(target))+absolute
    if eligible is not None:bad &= eligible
    suspect=np.flatnonzero(bad)
    with localcontext() as context:
        context.prec=80
        for k in suspect:
            values=[*snapshot_qty[snapshot_ids==k],*fill_qty[fill_ids==k]]
            if not np.isfinite(values).all():continue
            rebuilt[k]=float(sum((Decimal(str(float(v))) for v in values),Decimal(0)))
    return rebuilt,len(suspect)
