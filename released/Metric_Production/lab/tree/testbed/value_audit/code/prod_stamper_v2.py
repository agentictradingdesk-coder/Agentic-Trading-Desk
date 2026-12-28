#!/usr/bin/env python3
"""prod_stamper_v2.py (SPEED, 4 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_stamper_v1.py a6da6a72a4724d2f) MADE FASTER, NO STAMP
CHANGED: stamp() gives the same dict as edition 1, field for field, for a code file that is not changed while the process runs; edition 1
hashed every code file of the producer at every value (76,904 file hashes on 17 Sep, 19 of 66 s on one core), here each code file is
hashed once per process (code_sha16). sha16(), iso_us(), STAMPS and write_new() are edition 1's.
THE STAMPER: every basic number leaves the new producers through stamp(), which gives it the 8 stamps of the spec doc
(Volat basic numbers: specifications, artifact 0e1cc366-9dc8-4683-b2c1-8f7d295819ce):
  producer      code files and sha16 that made the number
  source        raw files read, each with sha16
  as_of         the moment the number describes (UTC, microseconds)
  known_at      when it could be known live (never after the decision moment)
  age_at_entry  entry time less as_of, seconds
  max_staleness the oldest input still allowed, seconds
  stale         True when max_staleness is broken
  empty_reason  why the value is empty (None when it has a value)
plus flags (a list of words, for example DUPLICATE_ROW, USDC_MISSING).
write_new() writes a table and refuses to write over any file."""
import csv, datetime, hashlib, os

STAMPS = ['producer', 'source', 'as_of', 'known_at', 'age_at_entry', 'max_staleness', 'stale', 'empty_reason']


def sha16(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


_CODE = {}                                                                         # code file -> its sha16, hashed once per process


def code_sha16(path):
    h = _CODE.get(path)
    if h is None:
        h = _CODE[path] = sha16(path)
    return h


def code_unchanged():
    """the code files this process stamped with, each hashed again now: [] when none changed"""
    return sorted(p for p, h in _CODE.items() if sha16(p) != h)


def iso_us(us):
    if us is None:
        return None
    return datetime.datetime.fromtimestamp(us / 1e6, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ')


def stamp(name, value, producer, source, as_of_us, known_at_us, entry_us, max_staleness_s, stale, empty_reason, flags=()):
    """one stamped number. value is None exactly when empty_reason is set (S3: empty, never 0, when the input is missing)."""
    if (value is None) != (empty_reason is not None):
        raise ValueError('value and empty_reason disagree: %r %r' % (value, empty_reason))
    if known_at_us is not None and as_of_us is not None and known_at_us > as_of_us:
        raise ValueError('known_at after as_of')
    return {'name': name, 'value': value,
            'producer': ';'.join('%s@%s' % (os.path.basename(p), code_sha16(p)) for p in producer),
            'source': ';'.join('%s@%s' % (os.path.basename(p), h) for p, h in source),
            'as_of': iso_us(as_of_us), 'known_at': iso_us(known_at_us),
            'age_at_entry': None if entry_us is None or as_of_us is None else round((entry_us - as_of_us) / 1e6, 6),
            'max_staleness': max_staleness_s, 'stale': bool(stale), 'empty_reason': empty_reason,
            'flags': ','.join(sorted(set(flags)))}


def write_new(path, rows):
    if os.path.exists(path):
        raise SystemExit('EXISTS, never written over: %s' % path)
    cols = ['name', 'value'] + STAMPS + ['flags']
    with open(path, 'x', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore'); w.writeheader()
        for r in rows:
            w.writerow(r)
    return sha16(path)
