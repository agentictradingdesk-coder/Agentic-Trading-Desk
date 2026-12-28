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


def manifest_rows(path):
    """V1.4.1 (LIVE4 judge 23:4xZ): {relative file: (sha16, bytes)} of a store manifest (columns file, sha16, bytes; '#' lines and the
    header skipped): the release holds the manifest, the OWN store the files (seed days, test fixtures)"""
    out = {}
    with open(path) as f:
        for line in f:
            if line.startswith('#') or line.startswith('file\t') or not line.strip():
                continue
            a = line.rstrip('\n').split('\t')
            out[a[0]] = (a[1], int(a[2]) if len(a) > 2 and a[2].isdigit() else -1)
    return out


def check_store(store, manifest, skip=()):
    """[] when every manifest row's file is in store with its sha16 and the store holds no other file (skip: names never compared,
    e.g. the manifest's own copy), else the first refusals named: MISSING, CHANGED, EXTRA (at most 5 of each, and the counts)"""
    import os
    if not store or not os.path.isdir(store):
        return ['STORE_MISSING %s' % store]
    rows = manifest_rows(manifest); seen = set(); bad = {'MISSING': [], 'CHANGED': [], 'EXTRA': []}
    for dp, dn, fs in os.walk(store):
        for f in fs:
            r = os.path.relpath(os.path.join(dp, f), store)
            if f in skip or r in skip:
                continue
            seen.add(r)
            if r not in rows:
                bad['EXTRA'].append(r)
    for r, (s, n) in sorted(rows.items()):
        p = os.path.join(store, r)
        if r not in seen:
            bad['MISSING'].append(r)
        elif (n >= 0 and os.path.getsize(p) != n) or sha16_file(p) != s:
            bad['CHANGED'].append(r)
    return ['%s %d: %s' % (k, len(v), ', '.join(sorted(v)[:5])) for k, v in bad.items() if v]
