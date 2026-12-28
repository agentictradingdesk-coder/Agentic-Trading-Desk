#!/usr/bin/env python3
"""feed_v17_hl_main (team/FEED release_v17_1; FEED_SCOPE_ARCH_V1_7 s2.1 keep-list; 26 Oct 2026).

THE HYPERLIQUID RECORDER TWIN'S ENTRY POINT. It runs the signed code/feed_hl_v1 (imported from FEED_SIGNED_CODE, default ../code; never
copied, never edited) with ONE change: the coin set is the signed one (settings symbols mapped to Hyperliquid names, intersected with
Hyperliquid's meta list) PLUS the keep-list coins of settings/KEEP_ADD_V1.csv (today 1000BONKUSDT -> kBONK, OPUSDT -> OP), mapped and
intersected the same way. The list is handed to the signed main as --coins; everything else (lock, columns, clocks, health, marks, the
hourly seal by feed_v2_main) is the signed recorder's.
  python3 -B feed_v17_hl_main.py --settings <settings.json> [--run-s N] [--ws-url URL] [--keep <csv>]
V1.6 (Live/feed, LIVE4 31 Oct 2026; DESIGN_feed_V1_6_hl.md): this file is the SERVICE's entry (com.volat.feed_hl_v17 runs it); the
recorder's code is in code/ by layer (hl_l0_base .. hl_l5_recorder), moved verbatim from feed_hl_v1 and from this entry (coin_set,
KEEP_DEFAULT); feed_hl_v1 is no longer imported (its V1.5 copy is moved aside). FEED_SIGNED_CODE (default ../tree/team/FEED/code) now
names the signed recorder LIBRARY only (feed_v2_main, feed_v2_recv, feed_v2_blocks and what they import), shared with FEED-A. The
keep-list is the same file as before (hl_l1_settings.KEEP_DEFAULT: tree/team/FEED/release_v17_1/settings/KEEP_ADD_V1.csv). Behaviour
EQUAL to V1.5 (tests/hl/equality_gate_v1.py)."""
import os, sys, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
SIGNED = os.path.abspath(os.environ.get('FEED_SIGNED_CODE', os.path.join(HERE, '..', 'tree', 'team', 'FEED', 'code')))
for p in (HERE, SIGNED):
    if p not in sys.path: sys.path.insert(0, p)
from hl_l0_base import COINS_STATE, M                                     # noqa: E402  (M: the signed feed_v2_main)
from hl_l1_settings import KEEP_DEFAULT                                   # noqa: E402
from hl_l2_inputs import listed_coins                                     # noqa: E402
from hl_l3_coins import coin_set, hl_name                                 # noqa: E402
from hl_l5_recorder import recorder_main                                  # noqa: E402


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    ap = argparse.ArgumentParser(prog='feed_v17_hl_main.py'); ap.add_argument('--settings', required=True); ap.add_argument('--keep', default=KEEP_DEFAULT)
    a, rest = ap.parse_known_args(argv)
    if '--coins' in rest: print('REFUSED: --coins is set by the twin from the roster and the keep-list', flush=True); return 2
    s = M.load_settings(a.settings, env=os.environ)
    keep = M.read_symbol_list(a.keep)
    listed, src = listed_coins(os.path.join(s['root'], 'state', COINS_STATE))
    coins, missing = coin_set(s, keep, listed)
    added = [c for c in coins if c not in {hl_name(x, listed) for x in s['symbols']}]
    print('coins %d from %s (keep-list added: %s); not on Hyperliquid: %s' % (len(coins), src, ','.join(added) or '-', ','.join(missing)), flush=True)
    if not coins: print('REFUSED: no Hyperliquid coin', flush=True); return 2
    return recorder_main(['--settings', a.settings] + rest + ['--coins', ','.join(coins)])


if __name__ == '__main__':
    sys.exit(main())
