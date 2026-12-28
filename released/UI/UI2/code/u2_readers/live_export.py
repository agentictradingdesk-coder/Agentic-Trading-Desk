#!/usr/bin/env python3
"""u2_readers/live_export.py -- UI2's reader of the live layer's plain export (UI2 V2.32, UI seat, 1 Nov 2026; contract contracts/live_export.json; LIVE4
hb/LIVE4.txt 2026-11-01T12:57:25Z and 15:32:11Z; Live/live_layer V1.3.1, code/ll_l4_export.py: columns code coin as_of_us known_at_us value stale side setting).
<U2_LIVE_EXPORT>/day=<D>/export_<HH>.tsv, append only, about 1 MB a minute. ONLY THE TAIL of the newest file is read (TAIL_BYTES, plus the
hour before when the new hour is younger than that), so the ask stays small; so a reading that has not moved in the last minutes is not in the
answer, and the page says so. Whole lines only; the reader's rule of the export: first of each key wins. The newest reading per
(code, coin, side, setting) is kept. READ ONLY; nothing computed but ages. PAPER F258."""
import os
import threading
import time

from u2_readers.common import absent

COLS = ('code', 'coin', 'as_of_us', 'known_at_us', 'value', 'stale', 'side', 'setting')
CONTRACT_VERSION = 1
TAIL_BYTES = 3_000_000
MAX_AGE_S = 180                               # LIVE4's own check: red over 3 min
CACHE_S = 4.0
_LOCK = threading.Lock()
_CACHE = {}


def newest_files(root, name='export'):
    """the two newest hours of a store, newest first (the day before too when the newest day holds one hour): a .tsv path, or (V2.50) the hour's
    key <day dir>/<name>_<HH> when LIVE4's binary form of it is there (u2_readers/live_rows: parquet, else arrow parts); hour_size, tail_lines and
    contract_of take either"""
    from u2_readers import live_rows as LR
    out = []
    for dd, st in LR.newest(root, name, 2):
        f, _ = LR.form(dd, st)
        out.append(os.path.join(dd, st + '.tsv') if f == 'tsv' else os.path.join(dd, st))
    return out


def hour_size(p):
    """bytes of text an hour stands for: the tsv's size, else the binary rows x 90 (V2.50)"""
    if p.endswith('.tsv'):
        return os.path.getsize(p)
    from u2_readers import live_rows as LR
    return LR.size_hint(os.path.dirname(p), os.path.basename(p))


def contract_of(path):
    """the file's own contract line (line 2), or None; a binary hour carries no header line: the writer's own export schema, CONTRACT_VERSION"""
    if not path.endswith('.tsv'):
        return CONTRACT_VERSION
    with open(path, encoding='ascii', errors='replace') as f:
        f.readline()
        ln = f.readline()
    return int(ln.split('\t')[1]) if ln.startswith('#contract_version\t') and ln.strip().split('\t')[1].isdigit() else None


def tail_lines(path, n_bytes):
    """whole lines of the last n_bytes: the first (cut) one and an unfinished last one are left out; a binary hour: its last rows as lines (V2.50)"""
    if not path.endswith('.tsv'):
        from u2_readers import live_rows as LR
        return LR.tail(os.path.dirname(path), os.path.basename(path), n_bytes)
    size = os.path.getsize(path)
    start = max(0, size - n_bytes)
    with open(path, 'rb') as f:
        f.seek(start)
        b = f.read()
    end = b.rfind(b'\n') + 1
    b = b[:end]
    if start:
        b = b[b.find(b'\n') + 1:]
    return b.decode('ascii', 'replace').splitlines()


def parse(lines, keep):
    """rows into keep {(code, coin, side, setting): (as_of, known, value text, stale)}; returns (rows, stale rows, newest known_at)"""
    n = st = 0
    new_k = 0
    seen = set()
    for ln in lines:
        if ln.startswith(('code\t', '#')):
            continue
        c = ln.split('\t')
        if len(c) != 8:
            continue
        try:
            as_of, known, side = int(c[2]), int(c[3]), int(c[6])
        except ValueError:
            continue
        k = (c[0], c[1], as_of, side, c[7])
        if k in seen:                         # the reader's rule: first of each key wins
            continue
        seen.add(k)
        n += 1
        st += c[5] == '1'
        new_k = max(new_k, known)
        key = (c[0], c[1], side, c[7])
        old = keep.get(key)
        if old is None or as_of > old[0]:
            keep[key] = (as_of, known, c[4], c[5] == '1')
    return n, st, new_k


def _scan(root):
    files = newest_files(root)
    if not files:
        return {'card': absent('NOT_YET', 'no export file yet under this folder: the live layer writes it when export_dir is set', root)}
    v = contract_of(files[0])
    if v != CONTRACT_VERSION:
        return {'card': absent('BREAK', 'the export says contract_version %s, this UI reads %d: both sides switch together' % (v, CONTRACT_VERSION), files[0])}
    keep = {}
    n = st = kn = 0
    read = []
    for p in reversed(files):                 # older file first, so the newest wins by as_of and the first of a key stays first
        size = hour_size(p)
        if p == files[0]:
            take = min(size, TAIL_BYTES)
        else:
            take = max(0, TAIL_BYTES - hour_size(files[0]))
        if not take:
            continue
        a, b, c = parse(tail_lines(p, take), keep)
        n += a; st += b; kn = max(kn, c)
        read.append(p)
    return {'keep': keep, 'rows': n, 'stale_rows': st, 'newest_known_us': kn, 'file': files[0], 'files_read': read, 'size': hour_size(files[0])}


def scan(root, now=None):
    """the tail, parsed at most once per CACHE_S"""
    now = time.time() if now is None else now
    with _LOCK:
        if _CACHE.get('root') == root and 0 <= now - _CACHE.get('at', 0) < CACHE_S:
            return _CACHE['v']
        v = _scan(root)
        _CACHE.update(root=root, at=now, v=v)
        return v


def _num(x):
    return None if x == 'NaN' else float(x)


def answer(coin, now=None):
    """the status of the export and the newest readings of one coin and of MARKET"""
    now = time.time() if now is None else now
    root = os.environ.get('U2_LIVE_EXPORT', '')
    s = scan(root, now)
    if s.get('card'):
        return {'card': s['card'], 'read_from': root}
    keep = s['keep']
    age = None if not s['newest_known_us'] else round(now - s['newest_known_us'] / 1e6, 1)
    rows = [{'code': k[0], 'coin': k[1], 'side': k[2], 'setting': k[3], 'as_of_us': v[0], 'known_at_us': v[1], 'value': _num(v[2]), 'stale': v[3]}
            for k, v in keep.items() if k[1] in (coin, 'MARKET')]
    rows.sort(key=lambda r: (r['code'], r['coin'], r['side'], r['setting']))
    return {'read_from': s['file'], 'files_read': s['files_read'], 'age_s': age, 'down': age is None or age > MAX_AGE_S, 'max_age_s': MAX_AGE_S,
            'rows_read': s['rows'], 'stale_rows': s['stale_rows'], 'tail_bytes': TAIL_BYTES, 'coins': len({k[1] for k in keep}), 'codes': len({k[0] for k in keep}),
            'coin': coin, 'readings': rows}
