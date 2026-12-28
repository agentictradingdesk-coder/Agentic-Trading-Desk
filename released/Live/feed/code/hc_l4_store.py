"""hc_l4_store.py (Live/feed V1.4, LIVE4 31 Oct 2026; layer L4, the health service): what health writes into its out folder: an
alert start or end line (alerts_<day>.tsv, appended; the header once) and HEALTH_NOW.json (whole, by atomic rename). Health._alert's
body and Health.cycle's last write, moved verbatim (the levels' names from L0; the RECV_P99 files are fd_recvp99's)."""
import json
import os
import time

from fd_recvp99 import _atomic_write
from hc_l0_base import GREEN, NAMES


def write_alert(out_dir, now_s, key, before, after):
    """one alert line: START when it leaves GREEN, END when it returns (Health._alert, V1.3)"""
    p = os.path.join(out_dir, 'alerts_%s.tsv' % time.strftime('%Y-%m-%d', time.gmtime(now_s)))
    new = not os.path.exists(p)
    with open(p, 'a') as f:
        if new: f.write('utc\talert\tfrom\tto\tline\n')
        line = 'END' if after == GREEN else 'START'
        f.write('%s\t%s\t%s\t%s\t%s\n' % (time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now_s)), '/'.join(key), NAMES[before], NAMES[after], line))


def write_now(out_dir, doc):
    """HEALTH_NOW.json, whole (Health.cycle's last write, V1.3)"""
    _atomic_write(os.path.join(out_dir, 'HEALTH_NOW.json'), (json.dumps(doc, sort_keys=True, indent=1) + '\n').encode())
