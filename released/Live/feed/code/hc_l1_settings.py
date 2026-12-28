"""hc_l1_settings.py (Live/feed V1.4, LIVE4 31 Oct 2026; layer L1, the health service): the one setting health reads from the
environment, FEED_DISKS (name=path,... of the disks it watches, or NONE; feed.sh and the rendered plist set it). The entry's lines,
verbatim (the V1.0 patch of PATCHES_V1.json): without it health refuses to start."""
import os
import sys

_FD = os.environ.get('FEED_DISKS')
if not _FD:
    sys.exit('REFUSED: FEED_DISKS is not set (name=path,... of the disks health watches, or NONE; feed.sh and the rendered plist set it)')
DISKS = {} if _FD == 'NONE' else dict(x.split('=', 1) for x in _FD.split(',') if '=' in x)
