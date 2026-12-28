"""lab3/lab_readings.py (LAB2 took it in, 19 Oct 2026; kanban 4.8, LAB1 13:45:49Z): the lab's own readings as LAB.<name> blocks, for
build_day kind 'lab'. The code below this head is LAB1's team/LAB3/LAB1/code/lab_readings_v1.py a352ae7ea00ce285 byte for byte (its head
kept as the comment lines below) EXCEPT kanban 4.38 (LAB2, EDGE1 PASS 19:38:08Z): J23688 found lab_v2 has no age for any LAB reading
(3,451,680 of 3,451,680 null), so every row had a null known_at and asof kept none. Now: no age -> known_at = ts_end (the cell is the
lab's value as known at its minute end; nowread_v5 5e6dd249 reads rows known by u, line 138 'rr[i][1] <= u'); a word is value_kind 3
(l0bin: 0 empty, 1 float, 2 whole, 3 word), not 2. Tests: tests/test_build_lab_v1.py. pyarrow (the build side only)."""
# lab_readings_v1.py (LAB1, phase 4 card LAB3-4.8, 19 Oct 2026; ARCH rev 11 6.5: the lab's own readings stored as LAB.<name>).
# The 48 lab readings of team/LAB3/METRICS_V1.tsv (codes LAB.<name>) are NOT recomputed: today's lab_v2 holds them, made by TREE's
# build_day_v5 (c7d44170) from nowread_v5 (5e6dd249) = the lab's own code. This module turns one lab_v2 day into lab v3 day blocks
# (LAB2's lab3/binfmt.py encode_block, the same .bin format as every code), so LAB2's day job appends them under ITS root lock (one writer).
# Row per (coin, minute end): as_of_us = ts_end; known_at_us = ts_end - a x 1e6 (a = age: seconds since the row was known, schema.py lines
# 10 to 11; null a -> null known_at); a NUMBER: value_bits = the float64 bits of v, value_kind 1; a WORD: value_txt = w, value_kind 2,
# value_bits = NaN bits; an empty cell (e not ''): value_kind 0, empty_reason = e (the text), value NaN; stale null (lab_v2 keeps none);
# flags null. The band p is NOT stored here (card 4.7 makes the band for every code).
# blocks_for_day(lab_v2_root, day, codes) -> {(code, coin): block}; check_day(...) -> cells compared, cells differing (decode == lab_v2).
import os, re, struct, math
import pyarrow.parquet as pq
NAN_BITS = struct.unpack('<Q', struct.pack('<d', float('nan')))[0]

# kanban 4.41 (LAB2, LAB1 21:16:50Z; tests/test_lab_top_split_v1.py): the 2 text readings '<COIN> <dollars>' (EDGE1 MEANING rows 7, 10;
# J24111: every real cell is '<word> <whole number>', '- 0' when no other coin was liquidated) also give LAB.<name>_coin (the word,
# kind 3) and LAB.<name>_usd (the whole dollars, a float, kind 1), same as_of, age and empty reason; the text code itself stays.
from .labgroups import TOP_SPLIT, DERIVED                               # noqa: E402 (group LABTOP, days/<D>/lab_LABTOP.tsv)
TOP_RE = re.compile(r'(\S+) (0|[1-9][0-9]*)')

def split_top(x):
    """'<COIN> <dollars>' -> (coin word, dollars as a float); None -> (None, None); any other text: ValueError (never guessed)"""
    if x is None:
        return None, None
    m = TOP_RE.fullmatch(x)
    if m is None:
        raise ValueError('a top text that is not <COIN> <whole dollars>: %r' % (x,))
    return m.group(1), float(int(m.group(2)))

def _bits(x):
    return struct.unpack('<Q', struct.pack('<d', x))[0]

def columns_by_group(lab_v2_root, day, names):
    """{group: [name, ...]} for the names, found by their columns in the 15 old groups of lab_v2/minute (day D)"""
    found = {}
    base = os.path.join(lab_v2_root, 'minute')
    for g in sorted(os.listdir(base)):
        if g.startswith('L0_'):
            continue
        p = os.path.join(base, g, 'day=%s' % day, 'part-0.parquet')
        if not os.path.exists(p):
            continue
        cols = set(pq.read_schema(p).names)
        for n in names:
            if n + '_a' in cols:
                found.setdefault(g, []).append(n)
    return found

def rows_for_day(lab_v2_root, day, names):
    """{(name, coin): {'ts': [...], 'v' or 'w': [...], 'a': [...], 'e': [...]}} sorted by ts_end; a DERIVED name (4.41) from its text"""
    base = sorted({DERIVED[n][0] if n in DERIVED else n for n in names})
    got = _rows_for_day(lab_v2_root, day, base); out = {}
    for (n, coin), d in got.items():
        if n in names:
            out[(n, coin)] = d
    for n in names:
        if n not in DERIVED:
            continue
        b, part = DERIVED[n]
        for (bn, coin), d in got.items():
            if bn != b:
                continue
            xs = []
            for x, e in zip(d['x'], d['e']):
                c, usd = (None, None) if e not in (None, '') else split_top(x)
                xs.append(c if part == 'coin' else usd)
            out[(n, coin)] = {'ts': list(d['ts']), 'x': xs, 'a': list(d['a']), 'e': list(d['e']), 'kind': 'w' if part == 'coin' else 'v'}
    return out

def _rows_for_day(lab_v2_root, day, names):
    out = {}
    for g, ns in columns_by_group(lab_v2_root, day, names).items():
        p = os.path.join(lab_v2_root, 'minute', g, 'day=%s' % day, 'part-0.parquet')
        want = ['coin', 'ts_end'] + [c for n in ns for c in (n + '_v', n + '_w', n + '_a', n + '_e')]
        have = set(pq.read_schema(p).names)
        t = pq.read_table(p, columns=[c for c in want if c in have]).to_pydict()
        order = sorted(range(len(t['coin'])), key=lambda i: (t['coin'][i], t['ts_end'][i]))
        for n in ns:
            kind = 'v' if (n + '_v') in t else 'w'
            for i in order:
                d = out.setdefault((n, t['coin'][i]), {'ts': [], 'x': [], 'a': [], 'e': [], 'kind': kind})
                d['ts'].append(t['ts_end'][i]); d['x'].append(t[n + '_' + kind][i]); d['a'].append(t[n + '_a'][i]); d['e'].append(t[n + '_e'][i])
    return out

def cols_of(d):
    n = len(d['ts']); kind = d['kind']
    c = {k: [] for k in ('as_of_us', 'known_at_us', 'value_bits', 'value_kind', 'stale', 'value_txt', 'empty_reason', 'flags')}
    for i in range(n):
        ts, x, a, e = d['ts'][i], d['x'][i], d['a'][i], d['e'][i]
        empty = e not in (None, '')
        c['as_of_us'].append(ts); c['known_at_us'].append(ts if a is None else ts - int(a) * 1000000)   # 4.38: no age = age 0
        c['stale'].append(None); c['flags'].append(None)
        if empty:
            c['value_kind'].append(0); c['value_bits'].append(NAN_BITS); c['value_txt'].append(None); c['empty_reason'].append(e)
        elif kind == 'v':
            c['value_kind'].append(1); c['value_bits'].append(NAN_BITS if x is None else _bits(float(x))); c['value_txt'].append(None); c['empty_reason'].append(None)
        else:
            c['value_kind'].append(3); c['value_bits'].append(NAN_BITS); c['value_txt'].append(x); c['empty_reason'].append(None)   # 4.38
    return c

def blocks_for_day(lab_v2_root, day, codes, binfmt):
    names = [c[4:] for c in codes]
    return {('LAB.' + n, coin): binfmt.encode_block(cols_of(d)) for (n, coin), d in rows_for_day(lab_v2_root, day, names).items()}

def check_day(lab_v2_root, day, codes, binfmt):
    """decode every block and compare with lab_v2's cells: value (v bits or w word), empty reason, as_of, age"""
    names = [c[4:] for c in codes]; rows = rows_for_day(lab_v2_root, day, names); cells = bad = 0; ex = []
    for (n, coin), d in rows.items():
        dec = binfmt.decode_block(binfmt.encode_block(cols_of(d)))
        for i in range(len(d['ts'])):
            e = d['e'][i]; empty = e not in (None, '')
            exp_val = None if empty else (d['x'][i] if d['kind'] == 'w' else (None if d['x'][i] is None else _bits(float(d['x'][i]))))
            got_val = dec['value_txt'][i] if d['kind'] == 'w' and not empty else (None if empty else dec['value_bits'][i])
            got_age = None if dec['known_at_us'][i] is None else (dec['as_of_us'][i] - dec['known_at_us'][i]) // 1000000
            ok = (dec['as_of_us'][i] == d['ts'][i] and got_age == (0 if d['a'][i] is None else d['a'][i]) and (dec['empty_reason'][i] or '') == (e or '') and
                  (empty or got_val == exp_val))
            cells += 1
            if not ok:
                bad += 1
                if len(ex) < 5: ex.append((n, coin, i, d['x'][i], e, d['a'][i]))
    return len(rows), cells, bad, ex
