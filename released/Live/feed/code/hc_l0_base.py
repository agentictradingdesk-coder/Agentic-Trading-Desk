"""hc_l0_base.py (Live/feed V1.4, LIVE4 31 Oct 2026; layer L0 of ARCHITECTURE.md, the health service): the health's numbers and
names, moved verbatim: the levels and the recovery time (feed_v17_1_health), the cycle, the process limits, the disk floors, the memory
shares and the tail size (feed_v16_health_proc), the FEED-HL RAM ceiling (feed_v17_1_health_main); and code_sha16, the code identity
the RECV_P99 .ok names (D2; V1.3 named the sha16 of the release index RELEASE_V1_7_1_1.tsv beside the entry)."""
import hashlib
import os

GREEN, AMBER, RED = 0, 1, 2
NAMES = ('GREEN', 'AMBER', 'RED')
RECOVERY_S = 60

CYCLE_S = 5
PROC_AMBER_S, PROC_RED_S = 30, 90
# V1.4: PROC_LIMITS_S typed (process_level asks it with name None: no limits of its own, 30/90 s)
PROC_LIMITS_S: dict[str | None, tuple[int, int]] = {'FEED-HL': (90, 180)}    # V1.1 (LIVE4 30 Oct): FEED-HL writes no 5 s pulse, only one health row a minute (hl_health_<day>.jsonl),
                                           # so 30 s read AMBER for ever ('PROCESS DOWN/FEED-HL' AMBER since 27 Oct 07:40Z): 1.5 and 3 rows
DISK_FLOORS_GB = {'mac': (200, 150), 'wdblack': (None, 100), 'seagate8': (None, 500)}   # (AMBER under, RED under)
MEM_AMBER, MEM_RED = 0.60, 0.80
TAIL_BYTES = 400000
HL_CEILING_MB = 400                                                       # FEED_SCOPE_ARCH_V1_7 s5.1
CODE_DIR = os.path.dirname(os.path.abspath(__file__))


def code_sha16():
    """the code identity (D2): sha256 over code/*.py in name order, each as name, NUL, bytes, NUL; the first 16 hex"""
    h = hashlib.sha256()
    for n in sorted(x for x in os.listdir(CODE_DIR) if x.endswith('.py')):
        with open(os.path.join(CODE_DIR, n), 'rb') as f:
            h.update(n.encode('utf-8') + b'\0' + f.read() + b'\0')
    return h.hexdigest()[:16]
