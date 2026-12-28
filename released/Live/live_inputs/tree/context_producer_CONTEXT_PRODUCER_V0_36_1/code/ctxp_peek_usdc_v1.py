#!/usr/bin/env python3
"""ctxp_peek_usdc_v1.py (CTXPROD): the cells where oi_v2's day-wide USDC rule and the producer's minute rule differ, named, for the days given (BUILD days only)."""
import os, sys
import numpy as np
sys.path.append(sys.argv[2])
from lab3 import days as LD
rd = LD.Days(sys.argv[1], 'build')
for d in sys.argv[3].split(','):
    for pa, pu, side in (('A1.S08', 'A1.S10', 'long'), ('A1.S09', 'A1.S11', 'short')):
        pt = rd.part_of(pa, d); coins = [c for c in rd.index(d, pt)['coins'] if c != 'MARKET']
        A = rd.read(pa, 'v', [d], coins)[0]; U = rd.read(pu, 'v', [d], coins)[0]; Ul = rd.read('A1.S10', 'v', [d], coins)[0]; Us = rd.read('A1.S11', 'v', [d], coins)[0]; e = rd.read(pu, 'e', [d], coins)[0]; w = rd.reasons(pu, d)
        has = (np.isfinite(Ul) | np.isfinite(Us)).any(1)[:, None]; hole = np.isfinite(A) & ~np.isfinite(U) & has
        for i, k in zip(*np.nonzero(hole)):
            fu = np.flatnonzero(np.isfinite(U[i])); print(d, side, coins[i], 'minute', k, 'all-contract USD', A[i, k], 'USDC reason', w[e[i, k]], 'first USDC value at minute', fu[0] if len(fu) else None, flush=True)
