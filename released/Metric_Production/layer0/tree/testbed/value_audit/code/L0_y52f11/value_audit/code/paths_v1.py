#!/usr/bin/env python3
"""paths_v1.py (the JUDGE, 4 Oct 2026). PAPER F258. THE ROOTS, the same code on the Mac (runner jobs) and in the Cowork VM: every root is
read from its environment variable when set, else the first that exists of the Mac path and the VM path. No other module names a root."""
import os


def _first(env, *cands):
    v = os.environ.get(env)
    if v:
        return v
    for c in cands:
        c = os.path.expanduser(c)
        if os.path.isdir(c):
            return c
    return os.path.expanduser(cands[-1])


STORE = _first('VOLAT_STORE', '/Volumes/Expansion/volat_archive/pulled_20260910_eramap/tardis/binance-futures',
               '~/mnt/Expansion/volat_archive/pulled_20260910_eramap/tardis/binance-futures')
FOR = _first('VOLAT_FOR', '${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics', '~/mnt/dev/TradingPlatform/volat-agent/forensics')
REPO_FOR = _first('VOLAT_REPO_FOR', '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics', '~/mnt/dev/TradingPlatform_repo/volat-agent/forensics')
VA = os.path.join(REPO_FOR, 'testbed', 'value_audit')
PACKS = os.environ.get('VOLAT_PACKS') or os.path.join(VA, 'packs')
