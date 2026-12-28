"""hl_l2_inputs.py (Live/feed V1.6, LIVE4 31 Oct 2026; layer L2, FEED-HL): what the recorder reads from Hyperliquid besides the
websocket: the listed perp coins (the info endpoint's meta), saved to the state file for the next start; moved verbatim from
feed_hl_v1.listed_coins. Exchange-specific: a new exchange's copy reads its own listing here (same return: (set of names, source))."""
import json
import os
import urllib.request

from hl_l0_base import INFO_URL


def listed_coins(state_path, fetch=None):
    """Hyperliquid's listed perp coins (meta), saved to state_path; if the call fails, the last saved list; else an empty set."""
    try:
        if fetch is None:
            req = urllib.request.Request(INFO_URL, data=b'{"type":"meta"}', headers={'Content-Type': 'application/json'})
            meta = json.loads(urllib.request.urlopen(req, timeout=15).read())
        else:
            meta = fetch()
        coins = sorted(u['name'] for u in meta['universe'] if not u.get('isDelisted'))
        os.makedirs(os.path.dirname(state_path), exist_ok=True)
        tmp = state_path + '.new'
        with open(tmp, 'w') as f: json.dump(coins, f)
        os.replace(tmp, state_path)
        return set(coins), 'meta'
    except Exception:
        try:
            with open(state_path) as f: return set(json.load(f)), 'saved'
        except (OSError, ValueError):
            return set(), 'none'
