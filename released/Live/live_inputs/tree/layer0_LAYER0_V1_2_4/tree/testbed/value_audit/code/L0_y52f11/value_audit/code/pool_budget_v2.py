#!/usr/bin/env python3
"""pool_budget_v2.py (CLK for the JUDGE, 7 Oct 2026 12:5xZ, DRAFT; FOR CLK 11:05:18Z SPEED: the memory first). PAPER F258. = pool_budget_v1.py
bca849ecebb5450d with ONE change: each worker process runs one job and ends (maxtasksperchild=1), so a coin's memory goes back to the
Mac when the coin is done (v1's workers kept it: T5 jobs 8863 to 8865 saw 15 to 26 GB for the process and its 8 children, with a budget
of 5 to 7 GB of coins running). EDITION 1, as written:
ONE scheduler for the coin producers that run one job per coin in a pool (C3, C12, D1 and any other): run(f, jobs, workers, budget_mb,
est) gives [f(job) for job in jobs], in the jobs' own order, as Pool.map would, but starts the jobs heaviest first (by est, the job's
expected peak in MB) and keeps at most budget_mb of expected peaks running at once (a job heavier than the budget runs alone); at most
workers processes. The values are the jobs' own: only when and next to whom a job runs changes. No clock in the values, no randomness, no
file written.
  est_mb(packs_root, sym, days, k, base, family='book_ticker_v2')   a job's expected peak: k MB per MB of the coin's packs of those days
                          (the packs as on disk, compressed) plus base; a pack not there counts 0 (the job then reads less)."""
import os, time

POLL_S = 0.05


def est_mb(packs_root, sym, days, k, base, family='book_ticker_v2'):
    tot = 0
    for d in days:
        p = os.path.join(packs_root, family, sym, '%s.npz' % d)
        tot += os.path.getsize(p) if os.path.exists(p) else 0
    return k * tot / 2**20 + base


def run(f, jobs, workers, budget_mb, est):
    n = len(jobs); res = [None] * n
    if workers <= 1 or n <= 1:
        return [f(j) for j in jobs]
    order = sorted(range(n), key=lambda i: (-est[i], i))
    from multiprocessing import Pool
    pending, used = {}, 0.0
    with Pool(min(workers, n), maxtasksperchild=1) as p:                                     # v2: one job per process
        while order or pending:
            while order and len(pending) < workers:
                i = next((k for k in order if not pending or used + est[k] <= budget_mb), None)
                if i is None:
                    break
                order.remove(i); pending[i] = p.apply_async(f, (jobs[i],)); used += est[i]
            done = [i for i, r in pending.items() if r.ready()]
            if not done:
                time.sleep(POLL_S); continue
            for i in done:
                res[i] = pending.pop(i).get(); used -= est[i]
    return res
