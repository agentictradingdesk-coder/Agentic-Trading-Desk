"""ll_l0_base.py (Live/live_layer V1.2, LIVE4 helper 31 Oct 2026; ARCHITECTURE.md 6.1, layer L0): what every module of code/ may use and
nothing above it. Moved, not rewritten (verbatim_v1.py): the time units and the one file sha16 of the PRICE block (V1.1
livelayer_v1_price.py: US, BIN_US, sha16_file) and the day start of the A1 roster switch (V1.1 livelayer_v1_roster_switch_v1.py:
day_start_us). The copies of V1.3 and V1.4's modules (engine, seal, alarms, ind, flow) still define their own units and sha16 (B5, named in
ARCHITECTURE.md 19); they move here when those modules are refactored."""
import datetime, hashlib

US = 1_000_000
BIN_US = 3 * US


def sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def day_start_us(day):
    return int(datetime.datetime.strptime(str(day), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) * US
