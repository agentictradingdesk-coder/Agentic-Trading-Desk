#!/usr/bin/env python3
"""prove_D4_v2.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 3 (test) of D4 on a real day: T3, T4, T5 and the time of
one day() run. A copy of prove_D2_v2.py (4109e7020fe30070) for D4 (prove_D4_v1.py 4c73ad842dae6010 holds T1 and the breaks) with --real:
  T5  day(D) run twice (all roster coins, --workers): the sha16 of every row, name by name, the same both times; the first run timed
  T4  every row of the first run stamped through stamp_rows() (the 8 stamps); a value never beside a reason, empty never 0, known_at never
      after as_of; and the stamper must refuse a value beside a reason and a known_at after as_of
  T3  every value of the coins named (S01 to S11 and their seen at e beside) and of the market (S12, its coverage), at the
      1,440 minute ends, against the independent reading on the raw book rows of every roster coin, oracle_D4_v3.real_day: the value as shown, the reason, known_at and the flags; every difference printed (the
      first 40) and counted
  python3 prove_D4_v2.py --real 20260917 --coins BTC,PEPE,ICP [--workers 8]"""
import argparse, hashlib, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_D4_v1 as A
import prod_stamper_v2 as ST


def digest(out):
    h = hashlib.sha256()
    for name in sorted(out):
        for r in out[name]:
            h.update(repr((name,) + tuple(r)).encode())
    return h.hexdigest()[:16]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--real', required=True); ap.add_argument('--coins', required=True)
    ap.add_argument('--workers', type=int, default=8); ap.add_argument('--skip-oracle', action='store_true')
    a = ap.parse_args(); D = a.real; coins = a.coins.split(',')
    t0 = time.time(); out, man = A.day(D, workers=a.workers); t1 = time.time()
    n = sum(len(v) for v in out.values()); h1 = digest(out)
    print('DAY D4 %s: %d rows, %d names, %d coins, %.1f s with %d workers' % (D, n, len(out), len({r[0] for v in out.values() for r in v}), t1 - t0, a.workers))
    bad = 0; st = 0
    for name, rows in out.items():
        for row, s in zip(rows, A.stamp_rows(name, rows, man, D)):
            st += 1
            if (s['value'] is None) != (s['empty_reason'] is not None) or (row[2] is None and row[5] is None) or row[3] > row[1] \
                    or not all(s[k] not in (None, '') for k in ('producer', 'source', 'as_of', 'known_at')) or s['max_staleness'] != 15 \
                    or (row[2] is not None and row[2] == 0 and row[5] is not None):
                bad += 1
    refused = 0
    for args in (('x', 5, A.PRODUCER, [], 10, 5, None, 30, False, 'NO_FILE'), ('x', 5, A.PRODUCER, [], 10, 11, None, 30, False, None)):
        try:
            ST.stamp(*args)
        except ValueError:
            refused += 1
    print('T4 D4 %s: %d rows stamped, %d faults; the stamper refused %d of 2 bad stamps: %s' % (D, st, bad, refused, 'PASS' if not bad and refused == 2 else 'FAIL'))
    del out
    t2 = time.time(); out2, man2 = A.day(D, workers=a.workers); h2 = digest(out2); t3 = time.time()
    print('T5 D4 %s: run 1 %s, run 2 %s (%.1f s): %s' % (D, h1, h2, t3 - t2, 'PASS' if h1 == h2 and man == man2 else 'FAIL'))
    if a.skip_oracle:
        return
    import oracle_D4_v3 as O
    t4 = time.time(); ref = O.real_day(D, coins, workers=12); t5 = time.time()
    diff = 0; cmp_ = 0; per = {}
    for name, per_coin in sorted(ref.items()):
        for coin, vals in per_coin.items():
            rows = [r for r in out2[name] if r[0] == coin]
            for k, (v, rs, ka, fl) in enumerate(vals):
                r = rows[k]; g = 'EMPTY:%s' % r[5] if r[2] is None else str(r[2]); cmp_ += 1
                if g != v or r[3] != ka or r[6] != fl:
                    diff += 1; per[(name, coin)] = per.get((name, coin), 0) + 1
                    if diff <= 40:
                        print('DIFF %s %s minute %d: oracle %s known_at %d %s, producer %s known_at %d %s' % (name, coin, k, v, ka, fl, g, r[3], r[6]))
    for (name, coin), c in sorted(per.items()):
        print('DIFFS %s %s: %d' % (name, coin, c))
    print('T3 D4 %s: %s, %d values compared (%d names), %d differences; the reading %.1f s: %s' % (D, ','.join(coins), cmp_, len(ref), diff, t5 - t4, 'PASS' if not diff else 'FAIL'))


if __name__ == '__main__':
    main()
