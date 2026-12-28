"""hl_l4_store.py (Live/feed V1.6, LIVE4 31 Oct 2026; layer L4, FEED-HL): the two files the recorder writes beside its live segments
(the segments themselves are the signed writer's, feed_v2_recv.Writers): the marks line (marks/hl_marks_<D>.tsv, one line per event,
the feed's marks columns with venue hl) and the health line (health/hl_health_<D>.jsonl, read by the health service's FEED-HL row).
V1.6 (by design, DESIGN_feed_V1_6_hl.md D-HL4): moved from the method bodies HLRecorder.mark and HLRecorder.write_health of feed_hl_v1
(self.root -> root; the file names and the line from hl_l0_base, the same bytes); the methods now call these."""
import json
import os
import time

from hl_l0_base import HEALTH_FILE, MARK_LINE, MARKS_FILE


def write_mark(root, kind, detail):
    ns = time.time_ns(); p = os.path.join(root, 'marks', MARKS_FILE % time.strftime('%Y-%m-%d', time.gmtime(ns // 10**9)))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'a') as f: f.write(MARK_LINE % (ns, kind, detail))


def append_health(root, h):
    d = os.path.join(root, 'health'); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, HEALTH_FILE % h['utc'][:10]), 'a') as f: f.write(json.dumps(h, sort_keys=True) + '\n')
