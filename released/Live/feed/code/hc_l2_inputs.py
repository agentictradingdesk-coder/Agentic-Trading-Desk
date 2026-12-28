"""hc_l2_inputs.py (Live/feed V1.4, LIVE4 31 Oct 2026; layer L2, the health service): what health reads: the recorders' newest
health line (a tail, never the whole file), the clock offset (macOS sntp), the seal marker of the last hour due, the free space of a
disk. feed_v16_health_proc's _utc_s, last_health_row, measure_clock and seal_level moved verbatim (seal_level names the levels of L0);
disk_free_gb is the two lines of Health.cycle that read a disk."""
import calendar
import json
import os
import re
import shutil
import subprocess
import time

from hc_l0_base import AMBER, GREEN, RED, TAIL_BYTES


def _utc_s(text):
    return calendar.timegm(time.strptime(text, '%Y-%m-%dT%H:%M:%SZ'))


def last_health_row(health_dir, now_s, prefix='health_'):
    """newest parseable line of today's, else yesterday's <prefix><day>.jsonl (tail only; never the whole file). FEED-A writes
    health_, FEED-HL writes hl_health_ (both signed formats)."""
    for back in (0, 1):
        p = os.path.join(health_dir, prefix + '%s.jsonl' % time.strftime('%Y-%m-%d', time.gmtime(now_s - back * 86400)))
        try:
            size = os.path.getsize(p)
            with open(p, 'rb') as f:
                f.seek(max(0, size - TAIL_BYTES)); lines = f.read().split(b'\n')
        except OSError:
            continue
        for l in reversed(lines):
            try:
                row = json.loads(l); _utc_s(row['utc']); return row
            except (ValueError, KeyError, TypeError):
                continue
    return None


def seal_level(root, now_s):
    """SEAL row for the hour that ended most recently past H+1:15: missing at H+1:15 AMBER, at H+1:30 RED."""
    h0 = (now_s // 3600) * 3600 - 3600                      # hour H whose end was at the start of the current hour
    if now_s - (h0 + 3600) < 15 * 60:
        h0 -= 3600                                          # H's deadline not reached: judge the hour before
    hh = time.strftime('%Y%m%d%H', time.gmtime(h0))
    if os.path.isfile(os.path.join(root, 'sealed', 'day=%s' % hh[:8], 'SEALED_%s.ok' % hh)): return GREEN, hh
    late = now_s - (h0 + 3600)
    return (RED if late >= 30 * 60 else AMBER), hh


def measure_clock(server='time.apple.com', timeout_s=10):
    """-> offset ms from macOS sntp ('+0.003401 +/- 0.010538 ...'), or None. Read only; no install; called at most once a minute."""
    try:
        out = subprocess.run(['/usr/bin/sntp', server], capture_output=True, text=True, timeout=timeout_s).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    m = re.search(r'^([+-]\d+\.\d+)\s+\+/-', out, re.M)
    return float(m.group(1)) * 1000.0 if m else None


def disk_free_gb(path):
    """free GB on the disk holding path; None when it cannot be read (Health.cycle's two lines, V1.3)"""
    try: gb = shutil.disk_usage(path).free / 1e9
    except OSError: gb = None
    return gb
