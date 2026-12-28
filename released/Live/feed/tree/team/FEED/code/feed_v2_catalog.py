"""feed_v2_catalog (team/FEED, LIVE4, 22 Oct 2026): CATALOG_V1.tsv generated from feed_v2_blocks (V3 s1 'CATALOG_V1.tsv'; T23).
Usage: python3 -B feed_v2_catalog.py <out.tsv> (refuses an existing file) | --check <CATALOG_V1.tsv> (exit 0 when equal to the code)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import feed_v2_blocks as B

HEADER = ['stream', 'venue', 'phase', 'column', 'arrow_type', 'exchange_field', 'meaning', 'unit', 'exact_rule', 'dedupe_key', 'known_at_rule', 'raw_sealed']


def rows():
    out = [HEADER]
    for name in sorted(B.BLOCKS):
        b = B.BLOCKS[name]
        for c in list(b.columns) + list(B.COMMON_COLUMNS):
            col, typ, field, meaning, unit = c
            exact = 'exact decimal (mantissa x 10^exponent)' if col.endswith('_m') or col.endswith('_e') else ('as sent' if field != '-' else 'ours')
            out.append([b.stream, b.venue, b.phase, col, typ, field, meaning, unit, exact, ','.join(b.key), b.known_at, 'yes' if b.raw_sealed else 'no'])
        for field in sorted(b.dropped):                              # R4: every documented field not kept, with its reason
            out.append([b.stream, b.venue, b.phase, 'dropped:' + field, 'DROPPED', field, b.dropped[field], '-', 'not kept (raw keeps it)', ','.join(b.key), b.known_at, 'yes' if b.raw_sealed else 'no'])
    return out


def text():
    for r in rows():
        assert all('\t' not in x and '\n' not in x for x in r), r
    return ''.join('\t'.join(r) + '\n' for r in rows())


def main(a):
    if len(a) == 2 and a[0] == '--check':
        same = open(a[1]).read() == text()
        print('CATALOG %s %s' % (a[1], 'EQUAL TO THE CODE' if same else 'DIFFERS FROM THE CODE')); return 0 if same else 1
    assert len(a) == 1, __doc__
    with open(a[0], 'x') as f: f.write(text())
    print('WROTE %s rows %d' % (a[0], len(rows()) - 1)); return 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
