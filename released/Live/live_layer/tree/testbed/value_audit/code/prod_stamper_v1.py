#!/usr/bin/env python3
"""prod_stamper_v1.py (the JUDGE, 3 Oct 2026; owner ruling 3 Oct: three layers, one stamper). PAPER F258.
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
            'producer': ';'.join('%s@%s' % (os.path.basename(p), sha16(p)) for p in producer),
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
