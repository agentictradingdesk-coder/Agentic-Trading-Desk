#!/usr/bin/env python3
"""news_feed.py (news_feed V1.2, LIVE4 31 Oct 2026): LAYER 5, THE ENTRY of news tool 1, the live news feed (the process the LaunchAgent
com.volat.news_feed runs), and the tool's public names (the V1.1 names other code and the tests import, re-exported unchanged).
What the feed does (and only this; ARCH_NEWS_FEED_V2 04636f0807a4b7f9, built exactly): polls each source of SOURCES_NEWS_V1.tsv when due,
stamps known_at = the moment the source's answer came back (our clock, never backdated), writes every item ONCE at first sight, keeps the
venues' instrument lists and writes one row per changed field, and says the health of every source. It does NOT judge an item (coin,
kind, importance, alerts, clusters: tool 2, news_class).
Layers (ARCHITECTURE.md section 6.1; calls go down only): l0_base (schema, constants, layout, whole-file writes) < l1 (this command
line) < l2_readback, l2_net, l2_collectors (local files, the network) < l3_rules (pure rules) < l4_store (files written) < l5_feed (one
pass) and this entry.
usage: news_feed.py --root R [--sources SOURCES_NEWS_V1.tsv] [--gate G] --agg aggregator.py --agg-sha 41bc350b2e766a8e
                    [--stop-file F] [--minutes N] [--tick 5] [--workers 4] [--source-timeout 60] [--jitter 0.2] [--seal-at 00:20]
       news_feed.py --catalog            (prints CATALOG_V1.tsv's text; the shipped file is kept equal to it by a test)
rc 0 clean stop; rc 3 refused start (a pin moved, the lock held, a source without a collector)."""
import argparse
import datetime
import os
import sys
import time

from l0_base import (BACKOFF_MAX_S, BODY_HINT, CONFS, DAY_US, FAILS_RED, HOUR_US, ITEM_COLUMNS, KINDS, SEEN_DAYS, TRACKING, US, UTC,
                     SealError, file_sha16, sealed_dir, live_dir, sha16, write_json, write_whole)
from l2_readback import SOURCES_DEFAULT, gate_reads_pause, load_sources
from l3_rules import canonical_link, clean, day_of, fold, hms_of, item_id, list_rows, parse_published
from l4_store import catalog, catalog_text, seal
from l5_feed import Feed

HERE = os.path.dirname(os.path.abspath(__file__))
__all__ = ['BACKOFF_MAX_S', 'BODY_HINT', 'CONFS', 'DAY_US', 'FAILS_RED', 'HOUR_US', 'ITEM_COLUMNS', 'KINDS', 'SEEN_DAYS', 'TRACKING', 'US',
           'UTC', 'SealError', 'file_sha16', 'sha16', 'write_json', 'write_whole', 'gate_reads_pause', 'load_sources', 'canonical_link',
           'clean', 'day_of', 'fold', 'hms_of', 'item_id', 'list_rows', 'parse_published', 'catalog', 'catalog_text', 'seal', 'Feed',
           'parse_args', 'main']


# ------------------------------------------------------------------ layer 1: the command line (the plist passes every machine path)
def parse_args(argv):
    ap = argparse.ArgumentParser(prog='news_feed.py')
    ap.add_argument('--root'); ap.add_argument('--sources', default=SOURCES_DEFAULT)
    ap.add_argument('--gate', default=None)
    ap.add_argument('--agg'); ap.add_argument('--agg-sha'); ap.add_argument('--stop-file'); ap.add_argument('--minutes', type=float)
    ap.add_argument('--tick', type=float, default=5.0); ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--source-timeout', type=float, default=60.0); ap.add_argument('--jitter', type=float, default=0.2)
    ap.add_argument('--seal-at', default='00:20'); ap.add_argument('--catalog', action='store_true')
    return ap.parse_args(argv)


# ------------------------------------------------------------------ the process
def main(argv):
    import concurrent.futures
    import fcntl
    x = parse_args(argv)
    if x.catalog:
        sys.stdout.write(catalog_text())
        return 0
    if not (x.root and x.agg and x.agg_sha):
        print('STOP: --root, --agg and --agg-sha are needed'); return 3
    try:
        os.nice(10)
    except OSError:
        pass
    import l2_collectors as CV
    import l2_net
    os.makedirs(x.root, exist_ok=True)
    lock = open(os.path.join(x.root, 'news_feed.lock'), 'a')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print('STOP: another news_feed holds %s' % lock.name); return 3
    try:
        sources = load_sources(x.sources)
        cols = CV.make_collectors(sources, x.agg, x.agg_sha, x.root)
    except (ValueError, ImportError) as e:
        print('STOP: %s' % e); return 3
    clock = lambda: int(time.time() * US)
    ex = concurrent.futures.ThreadPoolExecutor(max_workers=x.workers); busy = {}
    timeouts = {s['name']: float(s.get('timeout_s') or x.source_timeout) for s in sources}

    def runner(name, fn, now):
        f = busy.get(name)
        if f is not None and not f.done():
            raise TimeoutError('the last call has not returned')
        f = ex.submit(lambda: (fn(now), clock()))
        busy[name] = f
        return f.result(timeout=max(timeouts[name], 1.0) + 5.0)
    code_sha = file_sha16(os.path.abspath(__file__)); src_sha = file_sha16(x.sources)
    feed = Feed(x.root, sources, cols, x.gate, clock, jitter=x.jitter, ntp=l2_net.ntp_offset_ms, runner=runner, log=print)
    print('START news_feed %s sources %s (%d) root %s' % (code_sha, src_sha, len(sources), x.root), flush=True)
    t0 = clock(); passes = 0; reason = None; sh, sm = (int(v) for v in x.seal_at.split(':'))
    try:
        while True:
            now = clock()
            if x.stop_file and os.path.exists(x.stop_file):
                reason = 'STOP FILE'; break
            if x.minutes is not None and now - t0 >= x.minutes * 60 * US:
                reason = 'TIME'; break
            n = feed.tick(); passes += 1
            if n:
                print('PASS %d %s new %d' % (passes, datetime.datetime.fromtimestamp(now // US, UTC).strftime('%H:%M:%SZ'), n), flush=True)
            dt = datetime.datetime.fromtimestamp(now // US, UTC)
            if (dt.hour, dt.minute) >= (sh, sm):
                D1 = day_of(now - DAY_US)
                if not os.path.exists(os.path.join(sealed_dir(x.root, D1), 'items.csv')) and os.path.isdir(live_dir(x.root, D1)):
                    try:
                        print('SEALED %s' % seal(x.root, D1, code_sha, src_sha), flush=True)
                    except SealError as e:
                        print('SEAL REFUSED (RED): %s' % e, flush=True)
            time.sleep(x.tick)
    finally:
        ex.shutdown(wait=False); feed.stop()
    print('STOPPED (%s) after %d passes' % (reason, passes), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
