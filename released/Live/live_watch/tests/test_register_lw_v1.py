#!/usr/bin/env python3
"""test_register_lw_v1.py (Live/live_watch V1.0): runs the Live area's agent-file guard tests/test_register_v1.py (vendored unchanged
from Live/news_feed LIVE_NEWS_FEED_V1_3_1, sha16 in VENDOR.tsv) with ONE named difference: the exit codes a subcommand may declare
are {0, 1, 2, 3}, not {0, 2, 3}, because `live_watch.sh run` exits 1 for AMBER (the owner's watch spec, 6 Nov: 0 GREEN, 1 AMBER, 2 RED).
Every other rule and every plant of the guard is unchanged.
USE: python3 -B tests/test_register_lw_v1.py <home> <work folder> [--area DIR]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_register_v1 as G  # noqa: E402

G.EXITS = {0, 1, 2, 3}

if __name__ == '__main__':
    sys.exit(G.main(sys.argv[1:]))
