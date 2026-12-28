#!/usr/bin/env python3
"""feed_v17_3_avail (team/FEED, TEST build V1_7_3; 26 Oct 2026; BUILD's gap: sealed hours carry no first_declared_ns / feed_known_ns).

THE AVAILABILITY SIDE FILES. For a sealed stream-hour H it writes <out>/day=<D>/<stream>/hour=<HH>.avail.parquet (and
hour=<HH'>.avail.late_by_<H>.parquet for the late rows the seal of H files under an earlier hour H'): the block key columns plus
first_declared_ns, feed_known_ns, role_first_declared, min_recv_wall_ns_audit, role_first_received_audit, audit_known_ns, one row per key.
EXACT BY CONSTRUCTION: the values come from the V1_7 seal twin (release feed_v16_seal.seal_hour_v16, unchanged) run into a temporary
folder under <out>, then projected; the key set is checked against the SIGNED sealed file of the same stream-hour (listed in the signed
MANIFEST, sha16 re-hashed first) and the result is written to <out>/day=<D>/AVAIL.tsv with keys_signed, keys_avail, keys_missing,
keys_extra. A stream-hour whose live parts are gone (DSK frees them after 12 h) is listed NO_LIVE_PARTS and skipped. Sealed files are
never touched: <out> must be outside the record root. Nothing is written into the record.
  python3 -B feed_v17_3_avail.py --root <ROOT> --out <staging dir> --hours YYYYMMDDHH[,..] | --auto [--streams a,b] [--max-load 40] [--code-sha16 x]
--auto (the hourly lane): every hour of the last AUTO_BACK_H hours that has its SEALED_<H>.ok and is not yet in <out>'s AVAIL.tsv.
V1.5 (Live/feed, LIVE4 31 Oct 2026; ARCHITECTURE.md): this file is the SERVICE's entry (com.volat.feed_avail_v17_3_5 runs it); the
code is in code/ by layer (av_l0_base .. av_l5_process); main, the lane's run, stays here (its options and refusals are av_l1_settings').
The released seal twin it uses stays an exact copy in
tree/team/FEED/release_v17_3_2 (FEED_RELEASE_V17 names another folder, as before). Behaviour EQUAL to V1.4
(tests/avail/equality_gate_v1.py).
V1.10.2 (LIVE4 3 Dec 2026; the lane ran 73 min at 16 GB catching up 3 hours under
load): one run does at most FEED_AVAIL_MAX_HOURS hours (default 1, oldest first) and starts no new stream-hour after FEED_AVAIL_MAX_S seconds
(default 780, under the 900 s interval), a load pause included: the rest is the next run's (--auto finds it). Each stop is printed 'BUDGET'."""
import os, sys, time
os.environ.setdefault('ARROW_DEFAULT_MEMORY_POOL', 'system')       # V1.10.6: freed arrow memory goes back to the system (mimalloc kept GBs)

HERE = os.path.dirname(os.path.abspath(__file__))
RELEASE = os.path.abspath(os.environ.get('FEED_RELEASE_V17', os.path.join(HERE, '..', 'tree', 'team', 'FEED', 'release_v17_3_2')))
for p in (RELEASE, HERE):
    if p not in sys.path: sys.path.insert(0, p)
from av_l1_settings import parse, refusal, streams_of                     # noqa: E402
from av_l2_inputs import done_pairs                                       # noqa: E402
from av_l3_rules import auto_hours                                        # noqa: E402
from av_l4_store import append_index                                      # noqa: E402
from av_l5_process import avail_hour                                      # noqa: E402


def main(argv=None):
    a = parse(argv)
    why = refusal(a)
    if why: print(why, flush=True); return 2
    streams = streams_of(a)
    hours = auto_hours(a.root, a.out, streams=streams) if a.auto else a.hours.split(',')
    done = done_pairs(a.out)
    t0 = time.time(); max_s = float(os.environ.get('FEED_AVAIL_MAX_S') or 780); max_h = int(os.environ.get('FEED_AVAIL_MAX_HOURS') or 1)
    todo = [H for H in sorted(hours) if any((st, H) not in done for st in streams)]
    if a.auto and len(todo) > max_h:
        print('BUDGET %d of %d pending hours this run (FEED_AVAIL_MAX_HOURS %d): %s' % (max_h, len(todo), max_h, ','.join(todo[:max_h])), flush=True)
    hours = todo[:max_h] if a.auto else hours
    for H in hours:
        for st in streams:
            if (st, H) in done: continue
            while os.getloadavg()[0] > a.max_load:
                if time.time() - t0 >= max_s: break
                print('PAUSE load %.1f > %.0f' % (os.getloadavg()[0], a.max_load), flush=True); time.sleep(60)
            if time.time() - t0 >= max_s:
                print('BUDGET %.0f s used (FEED_AVAIL_MAX_S %.0f): %s %s and the rest left to the next run' % (time.time() - t0, max_s, st, H), flush=True); return 0
            try:
                rows = avail_hour(a.root, a.out, st, H, a.code_sha16, log=lambda m: print(m, flush=True))
            except Exception as e:
                print('FAILED %s %s %r' % (st, H, e), flush=True); continue
            for D in sorted({r[1][:8] for r in rows}): append_index(a.out, D, [r for r in rows if r[1][:8] == D])
    return 0


if __name__ == '__main__':
    sys.exit(main())
