"""av_l1_settings.py (Live/feed V1.5, LIVE4 31 Oct 2026; layer L1, the availability lane): the lane's command line and its two
refusals, moved from feed_v17_3_avail.main (V1.4 and before: one function parsed, refused and ran). The same options, defaults and
refusal texts; the streams default to every registered block."""
import argparse
import os

from av_l0_base import B


def parse(argv=None):
    ap = argparse.ArgumentParser(prog='feed_v17_3_avail.py')
    ap.add_argument('--root', required=True); ap.add_argument('--out', required=True); ap.add_argument('--hours'); ap.add_argument('--auto', action='store_true')
    ap.add_argument('--streams'); ap.add_argument('--max-load', type=float, default=40.0); ap.add_argument('--code-sha16', default='v17_3-test')
    return ap.parse_args(argv)


def refusal(a):
    """the refusal line for options the lane must not run with (nothing is read or written then), else None"""
    ro, oo = os.path.realpath(a.root), os.path.realpath(a.out)
    if oo == ro or oo.startswith(ro + os.sep): return 'REFUSED: --out must be outside the record root'
    if not a.auto and not a.hours: return 'REFUSED: --hours or --auto'
    return None


def streams_of(a):
    return a.streams.split(',') if a.streams else list(B.BLOCKS)
