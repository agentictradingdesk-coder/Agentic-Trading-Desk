"""gk_l1_settings.py (Live/feed V1.3, LIVE4 31 Oct 2026; layer L1, the gatekeeper): the gatekeeper's one setting from the environment,
the recorder's health folder (FEED_ROOT/health; feed.sh and the rendered plist set it). V3's line, verbatim: without it the gatekeeper
refuses to start (it never decides blind)."""
import os
import sys

FEED2_HEALTH = os.environ.get('FEED_V2_HEALTH') or sys.exit('REFUSED: FEED_V2_HEALTH is not set (the recorder health folder, FEED_ROOT/health; feed.sh and the rendered plist set it)')
