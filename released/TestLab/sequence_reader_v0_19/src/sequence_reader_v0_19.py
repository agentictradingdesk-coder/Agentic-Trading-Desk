"""sequence_reader_v0_19 (lab tool): the lab tool sequence_reader_v0_18, run as its own command, plus LEGS3 and TEXT3.

use: python -I sequence_reader_v0_19.py read COIN DAY HH:MM LO HI --out OUT_DIR

Design step 1 / meaning 10: v0_18's command refuses through guard_v9g before any read; v0_19 passes its exit code on and
writes nothing. Step 2 / meaning 1: v0_18 is run, never imported or copied. Steps 3-5: LEGS3 and TEXT3 are made from that
run's LEGS and TEXT2 (one read each, named columns) by the ask's Output rules, words from the printed numbers only, and
written once each, parquet, into the one folder the caller names (meaning 9).
"""
import hashlib
import json
import math
import os
import subprocess
import sys

import pyarrow as pa
import pyarrow.parquet as pq

TOOL = 'sequence_reader_v0_19'
V018 = os.path.join('testlab', 'tools', 'sequence_reader_v0_18', 'src', 'sequence_reader_v0_18.py')
USAGE = 'use: read COIN DAY HH:MM LO HI --out OUT_DIR\n'
EXIT_USAGE, EXIT_INPUT = 2, 3

DRIVE, LEAD_MIN, LEAD_X = 1.0, 0.5, 2.0           # ask Output: a part >= 1 drives; lead >= 0.5 and >= 2 x the smaller
DSIDE_MIN = 0.5                                   # ask Output LEGS3.dside: a flat leg's side when abs(price_costs) >= 0.5
HASH_NOTES = ('story 21.37: leg driver from own net and other coins added up; lead of buyers / sellers; rounded words',
              '21.37 correction 3: words and sums from the printed numbers')

# Design meaning 3: v0_18's words, kept as named constants (v0_18 chain WORDS, ruling 1 point 2; v0_18 DRIVER_WORDS)
WORDS = ((4.0, 'very strong'), (2.0, 'strong'), (1.0, 'clear'), (0.05, 'small'))
WORD_NONE = 'none'
DRIVER_WORDS = {'own': "the coin's own {who}", 'market': 'the other coins {mwho}',
                'own+market': "the coin's own {who} and the other coins {mwho}",
                'market+own': "the other coins {mwho} and the coin's own {who}"}
ONSIDE = ('own', 'market', 'own+market', 'market+own')

LEGS_NEED = ('leg', 'side', 'm_start', 'm_end', 'm_known', 'minutes', 'price_costs', 'range_costs', 'buy_mean', 'sell_mean',
             'net_mean', 'mkt_mean', 'parts_buy', 'parts_sell', 'push_n', 'with_n', 'against_n', 'none_n', 'thin_n',
             'before_costs', 'setting', 'coin', 't0', 'def_hash')
TEXT2_NEED = ('kind', 'text', 'coin', 't0')
RECORD = ('coin', 't0', 'tool', 'def_hash')


class InputError(Exception):
    """v0_18's tables are missing or lack a needed column."""


def r1(x):
    """ask Output: Python round(x, 1) on float64, once; -0.0 becomes 0.0"""
    v = round(float(x), 1)
    return 0.0 if v == 0 else v


def f1(x):
    """a signed printed number, or 'not known'"""
    return 'not known' if not math.isfinite(x) else f'{r1(x):+.1f}'


def word(x):
    """v0_18's word for a push size"""
    for at_least, w in WORDS:
        if x >= at_least:
            return w
    return WORD_NONE


def word1(x):
    """the size word of the printed number"""
    return word(r1(x))


def dside_of(side, price_costs):
    """ask Output LEGS3.dside"""
    if side != 0:
        return int(side)
    if abs(price_costs) >= DSIDE_MIN:
        return 1 if price_costs > 0 else -1
    return 0


def driver3(own, mk):
    """ask Output LEGS3.driver3 and against_what, from the printed parts on the leg's side"""
    on = [n for v, n in sorted([(own, 'own'), (mk, 'market')], reverse=True) if v >= DRIVE]
    if on:
        return '+'.join(on), ''
    tog = own + mk
    if tog >= DRIVE:
        return 'together', ''
    if tog <= -DRIVE:
        return 'against', '+'.join(n for v, n in sorted([(own, 'own'), (mk, 'market')]) if v < 0)
    return 'weak', ''


def lead_of(b, s):
    """ask Output LEGS3.lead, from the printed sides"""
    hi, lo = max(b, s), min(b, s)
    if hi >= LEAD_MIN and hi >= LEAD_X * lo:
        return 'buyers' if b >= s else 'sellers'
    if hi >= DRIVE and lo > hi / LEAD_X:
        return 'both'
    return 'none'


def added(leg):
    """the twelve LEGS3 columns of one leg"""
    d = dside_of(leg['side'], leg['price_costs'])
    own_side = leg['net_mean'] * d
    mkt_side = leg['mkt_mean'] * d
    buy_p, sell_p = r1(leg['buy_mean']), r1(leg['sell_mean'])
    own_p = r1((buy_p - sell_p) * d)
    mkt_p = r1(leg['mkt_mean'] * d)
    tog_p = r1(own_p + mkt_p)
    drv, against = driver3(own_p, mkt_p) if d != 0 else ('flat', '')
    return {'dside': d, 'own_side': own_side, 'mkt_side': mkt_side, 'together': own_side + mkt_side, 'buy_p': buy_p,
            'sell_p': sell_p, 'own_p': own_p, 'mkt_p': mkt_p, 'tog_p': tog_p, 'driver3': drv, 'against_what': against,
            'lead': lead_of(buy_p, sell_p)}


ADDED_TYPES = (('dside', pa.int64()), ('own_side', pa.float64()), ('mkt_side', pa.float64()), ('together', pa.float64()),
               ('buy_p', pa.float64()), ('sell_p', pa.float64()), ('own_p', pa.float64()), ('mkt_p', pa.float64()),
               ('tog_p', pa.float64()), ('driver3', pa.string()), ('against_what', pa.string()), ('lead', pa.string()))


def drv3_text(r, up):
    who, mwho = ('buyers', 'buying') if up else ('sellers', 'selling')
    d = r['driver3']
    if d == 'flat':
        return 'no clear direction'
    if d in ONSIDE:
        return 'driven by ' + DRIVER_WORDS[d].format(who=who, mwho=mwho)
    if d == 'together':
        return (f"driven by the coin's own {who} and the other coins {mwho} together "
                f"({r['own_p']:.1f} + {r['mkt_p']:.1f} = {r['tog_p']:.1f})")
    if d == 'against':
        ow, om = ('sellers', 'selling') if up else ('buyers', 'buying')
        part = {'own': f"the coin's own {ow} ({abs(r['own_p']):.1f})",
                'market': f"the other coins {om} ({abs(r['mkt_p']):.1f})"}
        return f'{"rose" if up else "fell"} against ' + ' and '.join(part[p] for p in r['against_what'].split('+'))
    return f"no clear net push behind it (own and other coins add {f1(r['tog_p'])} on its side)"


def lead_text(r):
    if r['lead'] in ('buyers', 'sellers'):
        hi, lo = (r['buy_p'], r['sell_p']) if r['lead'] == 'buyers' else (r['sell_p'], r['buy_p'])
        return f"{r['lead']} led {hi:.1f} to {lo:.1f}"
    return 'both sides pushed, neither led' if r['lead'] == 'both' else 'no side led'


def leg_line(r):
    """ask Output TEXT3: one leg line from the printed numbers"""
    side = r['side']
    head = 'FLAT' if side == 0 else ('UP leg' if side > 0 else 'DOWN leg')
    up = side > 0 or (side == 0 and r['price_costs'] > 0)
    mk = r1(abs(r['mkt_mean']))
    mkt = (f'other coins {word(mk)} {"buying" if r["mkt_mean"] > 0 else "selling"} {mk:.1f}; ' if mk > 0
           else 'other coins: no push; ')
    book = (f"book on {r['push_n']} takers-push minutes: with {r['with_n']}, against {r['against_n']}, none {r['none_n']}"
            if r['push_n'] else 'book: no takers push to answer')
    thin = f"; book thin {r['thin_n']} of {r['minutes']} min (moves run bigger)" if r['thin_n'] else ''
    t = (f"{r['m_start']:+d}..{r['m_end']:+d} ({r['minutes']} min) {head} {f1(r['price_costs'])} costs, "
         f"range {r1(r['range_costs']):.1f}: {drv3_text(r, up)}; {lead_text(r)}; "
         f"buyers {word1(r['buy_mean'])} {r1(r['buy_mean']):.1f} ({r['parts_buy']}); "
         f"sellers {word1(r['sell_mean'])} {r1(r['sell_mean']):.1f} ({r['parts_sell']}); "
         + mkt + book + thin + f"; known at minute {r['m_known']:+d}; 14 min before {f1(r['before_costs'])}")
    if r['setting']:
        t += '; setting: ' + r['setting']
    return t + '.'


def read_named(path, need):
    """one read, named columns; refuse when a needed column is missing"""
    if not os.path.isfile(path):
        raise InputError(f'v0_18 table missing: {os.path.basename(path)}')
    f = pq.ParquetFile(path)
    names = f.schema_arrow.names
    lack = [c for c in need if c not in names]
    if lack:
        raise InputError(f'{os.path.basename(path)} lacks {lack}')
    return f.read(columns=names)


def def_hash_of(v018_hash):
    return hashlib.sha256(json.dumps([TOOL, v018_hash, DRIVE, LEAD_MIN, LEAD_X, *HASH_NOTES]).encode()).hexdigest()[:12]


def legs3_table(legs, dh):
    """LEGS columns unchanged, the twelve added columns, then the record columns with v0_19's tool and def hash"""
    rows = legs.to_pylist()
    add = [added(r) for r in rows]
    keep = [c for c in legs.column_names if c not in RECORD]
    cols = {c: legs.column(c) for c in keep}
    for c, typ in ADDED_TYPES:
        cols[c] = pa.array([a[c] for a in add], type=typ)
    cols['coin'] = legs.column('coin')
    cols['t0'] = legs.column('t0')
    cols['tool'] = pa.array([TOOL] * len(rows), type=pa.string())
    cols['def_hash'] = pa.array([dh] * len(rows), type=pa.string())
    return pa.table(cols), [{**r, **a} for r, a in zip(rows, add, strict=True)]


def text3_table(text2, legs3_rows, dh):
    """TEXT2's header and important lines byte for byte, one leg line per leg in LEGS order"""
    t2 = text2.to_pylist()
    header = next(r['text'] for r in t2 if r['kind'] == 'header')
    important = next(r['text'] for r in t2 if r['kind'] == 'important')
    kinds = ['header'] + ['leg'] * len(legs3_rows) + ['important']
    legno = [-1] + [int(r['leg']) for r in legs3_rows] + [-1]
    texts = [header] + [leg_line(r) for r in legs3_rows] + [important]
    n = len(texts)
    return pa.table({'kind': pa.array(kinds, type=pa.string()), 'leg': pa.array(legno, type=pa.int64()),
                     'text': pa.array(texts, type=pa.string()), 'line': pa.array(range(n), type=pa.int64()),
                     'coin': pa.array([t2[0]['coin']] * n, type=pa.string()),
                     't0': pa.array([int(t2[0]['t0'])] * n, type=pa.int64()),
                     'tool': pa.array([TOOL] * n, type=pa.string()), 'def_hash': pa.array([dh] * n, type=pa.string())})


def find_v018():
    """the lab tool v0_18, searched above this file and the working folder (never a fixed ../..)"""
    starts = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
    for s in starts:
        p = s
        while True:
            f = os.path.join(p, V018)
            if os.path.isfile(f):
                return f
            up = os.path.dirname(p)
            if up == p:
                break
            p = up
    return None


def parse(a):
    """-> (coin, day, hhmm, lo, hi, out) or None"""
    if len(a) != 8 or a[0] != 'read' or a[6] != '--out':
        return None
    try:
        lo, hi = int(a[4]), int(a[5])
    except ValueError:
        return None
    if not lo < 0 <= hi:
        return None
    return a[1], a[2], a[3], lo, hi, os.path.abspath(a[7])


def main(argv):
    got = parse(argv)
    if got is None:
        sys.stderr.write(USAGE)
        return EXIT_USAGE
    coin, day, hhmm, lo, hi, out = got
    v018 = find_v018()
    if v018 is None:
        sys.stderr.write('the lab tool sequence_reader_v0_18 was not found\n')
        return EXIT_INPUT
    p = subprocess.run([sys.executable, '-I', v018, 'read', coin, day, hhmm, str(lo), str(hi), '--out', out],
                       capture_output=True, text=True, check=False)
    if p.returncode != 0:
        sys.stderr.write(p.stderr[-4000:])
        return p.returncode
    tag = f'{coin}_{day}_{hhmm.replace(":", "")}'
    try:
        legs = read_named(os.path.join(out, f'{tag}_LEGS.parquet'), LEGS_NEED)
        text2 = read_named(os.path.join(out, f'{tag}_TEXT2.parquet'), TEXT2_NEED)
    except InputError as e:
        sys.stderr.write(f'{e}\n')
        return EXIT_INPUT
    v018_hash = text2.column('def_hash')[0].as_py() if 'def_hash' in text2.column_names else ''
    dh = def_hash_of(v018_hash)
    l3, l3_rows = legs3_table(legs, dh)
    t3 = text3_table(text2, l3_rows, dh)
    pq.write_table(l3, os.path.join(out, f'{tag}_LEGS3.parquet'))
    pq.write_table(t3, os.path.join(out, f'{tag}_TEXT3.parquet'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
