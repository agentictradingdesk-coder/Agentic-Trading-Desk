"""T2 tests of feedbook_depth5_gaps (feedbook_v3.py), written before the code from ASK.md, answers.toml, decisions.toml,
ARCHITECTURE.md and rulings 1-2. The reference is feedbook_v2.py itself, loaded from its own file and run on the same inputs.

Made-up feeds copy the real schema of the stored hour files (probed 12 Dec 2026: depth, depthSnapshot and depth5 hours share
symbol string, U u pu T E int64, b/a _px_m _q_m list<int64>, _px_e _q_e list<int8>, recv_wall_ns int64 and ten more columns;
receipts/real_sample_schema.parquet). The L0 home readers are stood in by a tiny module that gives only what feedbook_v2 uses
with --no-pack (HEADER, path_of, d0_us, PACK_DIR); both editions run with the same stand-in, so byte equality stays a fair test."""
import calendar
import contextlib
import gzip
import importlib.util
import io
import os
import sys
import time
import types
from decimal import Decimal

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

try:
    import feedbook_v3
except ImportError:  # no code yet (T2): every test fails, none errors at collection
    feedbook_v3 = None

V2_PATH = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/tools/feedbook_v1/feedbook_v2.py'
REAL_FEED = '${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2'
REAL_D5 = REAL_FEED + '/sealed'
SCHEMA_RECEIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'receipts', 'real_sample_schema.parquet')
EX = 'binance-futures'
US = 1_000_000
DAY_US = 86400 * US
D = '20261215'                      # a made-up day of the allowed range; no coin or day is special to the tool
D0 = calendar.timegm(time.strptime(D, '%Y%m%d'))
L64 = pa.list_(pa.field('element', pa.int64()))   # the stored list child is named element, not item
L8 = pa.list_(pa.field('element', pa.int8()))
LEVEL_FIELDS = [('b_px_m', L64), ('b_px_e', L8), ('b_q_m', L64), ('b_q_e', L8),
                ('a_px_m', L64), ('a_px_e', L8), ('a_q_m', L64), ('a_q_e', L8)]
TAIL_FIELDS = [('recv_wall_ns', pa.int64()), ('recv_mono_ns', pa.int64()), ('conn', pa.string()), ('frame_seq', pa.int64()),
               ('other_recv_mono_ns', pa.int64()), ('arrival_seq', pa.int64()), ('write_wall_ns', pa.int64()),
               ('src', pa.string()), ('req_sent_ns', pa.int64()), ('used_weight', pa.int64())]
MSG_SCHEMA = pa.schema([('symbol', pa.string()), ('U', pa.int64()), ('u', pa.int64()), ('pu', pa.int64()), ('T', pa.int64()),
                        ('E', pa.int64())] + LEVEL_FIELDS + TAIL_FIELDS)
SNAP_SCHEMA = pa.schema([('symbol', pa.string()), ('lastUpdateId', pa.int64()), ('E', pa.int64()), ('T', pa.int64())]
                        + LEVEL_FIELDS + TAIL_FIELDS)

RB_SRC = '''import calendar, os, time
HEADER = ['exchange', 'symbol', 'timestamp', 'local_timestamp'] + [
    '%s[%d].%s' % (s, i, x) for i in range(25) for s in ('asks', 'bids') for x in ('price', 'amount')]
def d0_us(D):
    return calendar.timegm(time.strptime(D, '%Y%m%d')) * 1000000
def path_of(csv, base, D):
    return os.path.join(csv, 'book_snapshot_25_%s_%s.csv.gz' % (base, D))
'''
RQ_SRC = '''import os
HEADER = 'exchange,symbol,timestamp,local_timestamp,ask_amount,ask_price,bid_price,bid_amount'
PACK_DIR = 'quotes_v2'
def path_of(csv, sym, D):
    return os.path.join(csv, 'quotes_%s_%s.csv.gz' % (sym, D))
'''


# ---------------------------------------------------------------- running the two editions in-process
def _load_v2():
    s = importlib.util.spec_from_file_location('feedbook_v2_reference', V2_PATH)
    assert s is not None and s.loader is not None
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


V2 = _load_v2()


def _call(main, argv):
    """main(argv) in this process: returncode as python would give it, stdout and stderr text"""
    o, e = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(o), contextlib.redirect_stderr(e):
        try:
            rc = main(argv)
        except SystemExit as x:
            if isinstance(x.code, str):
                e.write(x.code)
                rc = 1
            else:
                rc = 0 if x.code is None else x.code
    return types.SimpleNamespace(returncode=rc, stdout=o.getvalue(), stderr=e.getvalue())


def run3(argv):
    assert feedbook_v3 is not None, 'src/feedbook_v3.py is not there yet'
    return _call(feedbook_v3.main, list(argv) + ['--quote', 'USDT'])   # ruling 3: --quote is required, no default


def run2(argv):
    return _call(V2.main, argv)


def make_home(folder):
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, 'prod_reader_book_snapshot_25_v1.py'), 'w') as f:
        f.write(RB_SRC)
    with open(os.path.join(folder, 'prod_reader_quotes_v2.py'), 'w') as f:
        f.write(RQ_SRC)
    return folder


def args(day, feed, out, home, *more):
    return [day, '--feed', feed, '--out', out, '--home-code', home, '--no-pack'] + list(more)


# ---------------------------------------------------------------- made-up feeds with the real schema
def lv(pairs, pe=-1, qe=-3):
    """[(price mantissa, amount mantissa)] -> (px_m, px_e, q_m, q_e) lists"""
    return [p for p, _ in pairs], [pe] * len(pairs), [q for _, q in pairs], [qe] * len(pairs)


SEQ = [0]


def msg(sym, U, u, pu, e_ms, recv_ns, bids=(), asks=(), bl=None, al=None):
    """one depth or depth5 row; bl/al give the four level lists directly (planted shapes)"""
    SEQ[0] += 1
    b = bl if bl is not None else lv(list(bids))
    a = al if al is not None else lv(list(asks))
    return dict(symbol=sym, U=U, u=u, pu=pu, T=e_ms - 1, E=e_ms, b_px_m=b[0], b_px_e=b[1], b_q_m=b[2], b_q_e=b[3],
                a_px_m=a[0], a_px_e=a[1], a_q_m=a[2], a_q_e=a[3], recv_wall_ns=recv_ns, recv_mono_ns=recv_ns, conn='T',
                frame_seq=SEQ[0], other_recv_mono_ns=None, arrival_seq=SEQ[0], write_wall_ns=recv_ns, src='ws',
                req_sent_ns=None, used_weight=None)


def snap(sym, L, e_ms, bids, asks):
    r = msg(sym, 0, 0, 0, e_ms, e_ms * 10 ** 6 + 3_000_000, bids, asks)
    for k in ('U', 'u', 'pu'):
        del r[k]
    r['lastUpdateId'] = L
    return r


def write_hour(path, rows, schema):
    """one row group per symbol, as the recorder writes (feedbook_v2 rg_map)"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with pq.ParquetWriter(path, schema) as w:
        for s in sorted(set(r['symbol'] for r in rows)):
            part = [r for r in rows if r['symbol'] == s]
            w.write_table(pa.Table.from_pylist(part, schema=schema))
    if not rows:
        pq.write_table(pa.Table.from_pylist([], schema=schema), path)


def write_feed(root, day, depth, snaps, sealed=range(24)):
    """<root>/sealed/day=<day>/: MANIFEST.tsv, SEALED marks, depth and depthSnapshot hours (dicts hour -> rows)"""
    dd = os.path.join(root, 'sealed', 'day=%s' % day)
    os.makedirs(dd, exist_ok=True)
    man = ['stream\thour\tkind\tfile\tsha16\trows']
    for H in range(24):
        for stream, rows, schema in (('depth', depth.get(H, []), MSG_SCHEMA), ('depthSnapshot', snaps.get(H, []), SNAP_SCHEMA)):
            rel = 'day=%s/%s/hour=%02d.parquet' % (day, stream, H)
            write_hour(os.path.join(root, 'sealed', rel), rows, schema)
            man.append('%s\t%s%02d\tmain\t%s\t%016x\t%d' % (stream, day, H, rel, H, len(rows)))
        if H in sealed:
            with open(os.path.join(dd, 'SEALED_%s%02d.ok' % (day, H)), 'w') as f:
                f.write('')
    with open(os.path.join(dd, 'MANIFEST.tsv'), 'w') as f:
        f.write('\n'.join(man) + '\n')


def write_d5(root, day, hours, schema=MSG_SCHEMA):
    """<root>/day=<day>/depth5/hour=HH.parquet (root = a recorder sealed root)"""
    for H, rows in hours.items():
        write_hour(os.path.join(root, 'day=%s' % day, 'depth5', 'hour=%02d.parquet' % H), rows, schema)


def ms(sec):
    return int(round((D0 + sec) * 1000))


def ns(sec, extra_ns=0):
    return int(round((D0 + sec) * 1000)) * 10 ** 6 + extra_ns


A, B = 'BTCUSDT', 'ADAUSDT'
A_BIDS1 = [(9999, 1000), (9998, 1000), (9997, 1000), (9996, 1000), (9995, 1000)]
A_ASKS1 = [(10001, 1000), (10002, 1000), (10003, 1000), (10004, 1000), (10005, 1000)]
A_BIDS2 = [(9990, 1000), (9989, 1000), (9988, 1000), (9987, 1000), (9986, 1000)]
A_ASKS2 = [(9992, 1000), (9993, 1000), (9994, 1000), (9995, 1000), (9996, 1000)]
# the book of A just before its break gap (after m0, m1, m2) and just before its end-of-day gap (after m5, m6, m7)
A_BEFORE_BREAK = ([(10001, 3000), (10002, 1000), (10003, 1000), (10004, 1000), (10005, 1000)],
                  [(9999, 2000), (9998, 1000), (9997, 1000), (9996, 1000), (9994, 1000)])
A_BEFORE_END = ([(9992, 2500), (9993, 1000), (9994, 1000), (9995, 1000), (9996, 1000)],
                [(9990, 500), (9989, 1000), (9988, 1000), (9987, 1000), (9986, 1000)])
K3_ASKS = [(10001, 500), (10002, 1000), (10003, 1500), (10004, 2000), (10005, 2500)]
K3_BIDS = [(9999, 500), (9998, 1000), (9997, 1500), (9996, 2000), (9995, 2500)]


def base_feed():
    """two coins. A (depth5 coin): a start gap [d0, 10 s), a break gap [40 s, 60 s), a gap open at the day's end [86350 s, d0+DAY).
    B (no depth5 rows): a start gap [d0, 12 s) and a break gap [42 s, d0+DAY). Times are E; receipt = E + 5 ms."""
    r = lambda s: ns(s, 5_000_000)
    h0 = [msg(A, 995, 1001, 990, ms(10), r(10), bids=[(9999, 2000)]),
          msg(A, 1002, 1002, 1001, ms(20), r(20), asks=[(10001, 3000)]),
          msg(A, 1003, 1003, 1002, ms(30), r(30), bids=[(9995, 0), (9994, 1000)]),
          msg(A, 1010, 1010, 1008, ms(40), r(40), bids=[(9999, 100)]),         # break
          msg(A, 1011, 1011, 1010, ms(50), r(50), bids=[(9998, 100)]),         # stale, dropped
          msg(A, 1995, 2001, 1990, ms(60), r(60), bids=[(9990, 1500)]),        # starts the book again from S2
          msg(A, 2002, 2002, 2001, ms(70), r(70), asks=[(9992, 2500)]),
          msg(B, 495, 501, 490, ms(12), r(12), bids=[(4999, 2000)]),
          msg(B, 502, 502, 501, ms(22), r(22), asks=[(5001, 2000)]),
          msg(B, 700, 700, 650, ms(42), r(42), bids=[(4999, 100)])]            # break, no snapshot left: open to the day's end
    h23 = [msg(A, 2003, 2003, 2002, ms(86340), r(86340), bids=[(9990, 500)]),
           msg(A, 2600, 2600, 2500, ms(86350), r(86350), bids=[(9990, 700)]),  # break, no snapshot left
           msg(A, 2601, 2601, 2600, ms(86360), r(86360), bids=[(9990, 800)])]
    s0 = [snap(A, 1000, ms(5), A_BIDS1, A_ASKS1), snap(A, 2000, ms(55), A_BIDS2, A_ASKS2),
          snap(B, 500, ms(5), [(4999, 1000), (4998, 1000), (4997, 1000), (4996, 1000), (4995, 1000)],
               [(5001, 1000), (5002, 1000), (5003, 1000), (5004, 1000), (5005, 1000)])]
    return {0: h0, 23: h23}, {0: s0}


def base_d5():
    """A's depth5 messages; receipt = E + 7 ms unless named. Expected: start gap d1 d2; break gap d3 d4 d7; end gap d12 d13."""
    r = lambda s: ns(s, 7_000_000)
    x4 = msg(A, 0, 0, 0, ms(45), r(45),
             bl=([99990, 99980, 99970, 99960, 99950], [-2] * 5, [5, 10, 15, 20, 25], [-1] * 5),
             al=([100015, 100020, 100030, 100040, 100050], [-2] * 5, [5, 10, 15, 20, 25], [-1] * 5))
    x5 = dict(x4)
    x5.update(E=ms(45.5), T=ms(45.5) - 1, recv_wall_ns=r(45.5), recv_mono_ns=r(45.5), write_wall_ns=r(45.5))
    end_same = A_BEFORE_END
    h0 = [msg(A, 1, 1, 0, ms(35), r(35), K3_BIDS, A_ASKS1),                                # d9: before the break gap
          msg(A, 2, 2, 1, ms(1), r(1), A_BIDS1, A_ASKS1),                                  # d1: start gap
          msg(A, 3, 3, 2, ms(3), r(3), [(9999, 1500)] + A_BIDS1[1:], A_ASKS1),             # d2: start gap
          msg(A, 4, 4, 3, ms(40), r(40), K3_BIDS, K3_ASKS),                                # d3: at from_us, written
          dict(x4, U=5, u=5, pu=4),                                                         # d4: finer exponent
          dict(x5, U=6, u=6, pu=5),                                                         # d5: same top 5 as d4, not written
          msg(A, 7, 7, 6, ms(50), r(50), bl=([9999, 9998, 9997, 9996, 9995], [-1] * 5, [1, 2, 3, 4], [-3] * 4),
              asks=K3_ASKS),                                                                # d6: lists of unequal length, not used
          msg(A, 8, 8, 7, ms(55), r(55), K3_BIDS, [(10001, 9000)] + K3_ASKS[1:]),          # d7
          msg(A, 9, 9, 8, ms(60), r(60), K3_BIDS, A_ASKS1),                                # d8: at to_us, not inside
          msg(A, 10, 10, 9, ms(65), r(65), A_BIDS1, K3_ASKS)]                              # d10: after the gap
    h23 = [msg(A, 11, 11, 10, ms(86352), r(86352), end_same[1], end_same[0]),             # d11: equals v2's last row, not written
           msg(A, 12, 12, 11, ms(86355), r(86355), end_same[1][:2] + [(9988, 7000)] + end_same[1][3:], end_same[0]),  # d12: level 3
           msg(A, 13, 13, 12, ms(86399), ns(86399, 999_999_999), [(9990, 900)] + end_same[1][1:], end_same[0]),  # d13: last ns of D
           msg(A, 14, 14, 13, ms(86399.5), (D0 + 86400) * 10 ** 9, [(9990, 901)] + end_same[1][1:], end_same[0]),  # d14: received at d0+DAY
           msg(A, 15, 15, 14, ms(86399.99), (D0 + 86400) * 10 ** 9 + 5_000_000, [(9990, 902)] + end_same[1][1:], end_same[0])]  # d15
    return {0: h0, 23: h23}


# ---------------------------------------------------------------- reading outputs, and the recount (separate code)
def lines_gz(path):
    with gzip.open(path, 'rt') as f:
        return f.read().splitlines()


def gaps_rows(out, day):
    with open(os.path.join(out, 'feedbook_%s_gaps.tsv' % day)) as f:
        ls = f.read().splitlines()
    head = ls[0].split('\t')
    return head, [dict(zip(head, x.split('\t'))) for x in ls[1:]], ls


def book_path(out, sym, day):
    return os.path.join(out, 'csv', 'book_snapshot_25_%s_%s.csv.gz' % (sym[:-4], day))


def quotes_path(out, sym, day):
    return os.path.join(out, 'csv', 'quotes_%s_%s.csv.gz' % (sym, day))


def txt(m, e):
    """m x 10^e as the shortest decimal text (Decimal, not feedbook_v2's dec)"""
    s = format(Decimal(int(m)).scaleb(int(e)), 'f')
    return s.rstrip('0').rstrip('.') if '.' in s else s


def d5_texts(r):
    """(book row text, quote text) of a depth5 message, or None when its lists differ in length"""
    sides = {}
    for s in ('a', 'b'):
        cols = [r[s + x] for x in ('_px_m', '_px_e', '_q_m', '_q_e')]
        if len(set(len(c) for c in cols)) != 1:
            return None
        sides[s] = [(txt(cols[0][i], cols[1][i]), txt(cols[2][i], cols[3][i])) for i in range(len(cols[0]))]
    lvls = []
    for i in range(25):
        ap, aq = sides['a'][i] if i < len(sides['a']) else ('', '')
        bp, bq = sides['b'][i] if i < len(sides['b']) else ('', '')
        lvls.append('%s,%s,%s,%s' % (ap, aq, bp, bq))
    a1 = sides['a'][0] if sides['a'] else ('', '')
    b1 = sides['b'][0] if sides['b'] else ('', '')
    return ','.join(lvls), '%s,%s,%s,%s' % (a1[1], a1[0], b1[0], b1[1])


def tail(line, n=4):
    return line.split(',', n)[n]


def ts(line):
    return int(line.split(',', 4)[2])


def recount(v2_book, v2_quotes, gaps, d5rows, sym, d0):
    """expected v3 book and quotes lines of one coin, and rows_filled per gap (key from_us), from feedbook_v2's lines"""
    book, quotes = list(v2_book), list(v2_quotes)
    filled = {}
    mine = sorted([r for r in d5rows if r['symbol'] == sym], key=lambda r: (r['recv_wall_ns'], r['u']))
    for g in sorted((g for g in gaps if g['symbol'] == sym), key=lambda g: -int(g['from_us'])):
        lo, hi = int(g['from_us']), int(g['to_us'])
        nb = next((i for i in range(1, len(book)) if ts(book[i]) >= hi), len(book))
        nq = next((i for i in range(1, len(quotes)) if ts(quotes[i]) >= hi), len(quotes))
        lb = tail(book[nb - 1]) if nb > 1 else None
        lq = tail(quotes[nq - 1]) if nq > 1 else None
        add_b, add_q = [], []
        for r in mine:
            t = r['E'] * 1000
            if not (lo <= t < hi and d0 * 10 ** 9 <= r['recv_wall_ns'] < (d0 + 86400) * 10 ** 9):
                continue
            x = d5_texts(r)
            if x is None:
                continue
            pre = '%s,%s,%d,%d,' % (EX, sym, t, r['recv_wall_ns'] // 1000)
            if x[0] != lb:
                add_b.append(pre + x[0])
                lb = x[0]
            if x[1] != lq:
                add_q.append(pre + x[1])
                lq = x[1]
        book[nb:nb] = add_b
        quotes[nq:nq] = add_q
        filled[int(g['from_us'])] = len(add_b)
    return book, quotes, filled


# ---------------------------------------------------------------- shared runs
@pytest.fixture(scope='module')
def lab(tmp_path_factory):
    """the made-up feed, depth5 root, home stand-in; feedbook_v2 run once, feedbook_v3 with and without --depth5"""
    t = tmp_path_factory.mktemp('lab')
    feed, d5, home = str(t / 'feed'), str(t / 'd5'), make_home(str(t / 'home'))
    depth, snaps = base_feed()
    write_feed(feed, D, depth, snaps)
    d5rows = base_d5()
    write_d5(d5, D, d5rows)
    o2, o3, o3n = str(t / 'o2'), str(t / 'o3'), str(t / 'o3n')
    r2 = run2(args(D, feed, o2, home, '--no-warm'))
    assert r2.returncode == 0, r2.stdout + r2.stderr
    r3 = run3(args(D, feed, o3, home, '--no-warm', '--depth5', d5)) if feedbook_v3 is not None else None
    r3n = run3(args(D, feed, o3n, home, '--no-warm')) if feedbook_v3 is not None else None
    return types.SimpleNamespace(t=t, feed=feed, d5=d5, home=home, o2=o2, o3=o3, o3n=o3n, r3=r3, r3n=r3n,
                                 d5rows=[r for h in d5rows.values() for r in h])


def need(r):
    assert feedbook_v3 is not None and r is not None, 'src/feedbook_v3.py is not there yet'
    assert r.returncode == 0, r.stdout + r.stderr
    return r


def files_under(p):
    return [os.path.join(a, f) for a, _, fs in os.walk(p) for f in fs] if os.path.exists(p) else []


# ---------------------------------------------------------------- known answers
def test_known_schema_copy_matches_receipt():
    """the made-up tables use the real depth5 schema the keeper stored from day=20261210/depth5/hour=13.parquet"""
    rows = pq.ParquetFile(SCHEMA_RECEIPT).read().to_pylist()
    real = [(r['column'], r['type']) for r in rows]
    mine = [(f.name, str(f.type)) for f in MSG_SCHEMA]
    assert mine == real
    assert feedbook_v3 is not None


def test_known_no_depth5_is_feedbook_v2(lab):
    """F1: --depth5 absent: book and quotes bytes equal feedbook_v2; gaps rows as v2 plus NONE, 0; manifest depth5_root null"""
    need(lab.r3n)
    for sym in (A, B):
        for p in (book_path, quotes_path):
            with open(p(lab.o2, sym, D), 'rb') as f2, open(p(lab.o3n, sym, D), 'rb') as f3:
                assert f2.read() == f3.read(), (sym, p.__name__)
    _, _, l2 = gaps_rows(lab.o2, D)
    _, _, l3 = gaps_rows(lab.o3n, D)
    assert l3[0] == l2[0] + '\tfilled_by\trows_filled'
    assert l3[1:] == [x + '\tNONE\t0' for x in l2[1:]]
    import json
    with open(os.path.join(lab.o3n, 'feedbook_%s_manifest.json' % D)) as f:
        man = json.load(f)
    assert man['depth5_root'] is None
    assert man['gaps_depth5'] == 0 and man['rows_filled_book'] == 0 and man['rows_filled_quotes'] == 0


def test_known_gaps_file_columns_and_counts(lab):
    """F6, ruling 1 points 1-2, ruling 2: same rows and stored columns, filled_by and rows_filled appended, counts by hand"""
    need(lab.r3)
    _, _, l2 = gaps_rows(lab.o2, D)
    head, rows, l3 = gaps_rows(lab.o3, D)
    assert head[-2:] == ['filled_by', 'rows_filled']
    assert [x.rsplit('\t', 2)[0] for x in l3] == l2
    got = [(r['symbol'], r['kind'], int(r['from_us']), r['filled_by'], int(r['rows_filled'])) for r in rows]
    d0us = D0 * US
    assert got == [(B, 'start', d0us, 'NONE', 0), (B, 'break', d0us + 42 * US, 'NONE', 0),
                   (A, 'start', d0us, 'depth5', 2), (A, 'break', d0us + 40 * US, 'depth5', 3),
                   (A, 'break', d0us + 86350 * US, 'depth5', 2)]


def test_known_filled_row_text(lab):
    """F3, F5: the depth5 message at from_us (d3) gives this exact line: levels 1-5 from it, levels 6-25 empty, E x 1000, recv // 1000"""
    need(lab.r3)
    t = (D0 + 40) * US
    a = ((D0 + 40) * 10 ** 9 + 7_000_000) // 1000
    lv5 = ['1000.1,0.5,999.9,0.5', '1000.2,1,999.8,1', '1000.3,1.5,999.7,1.5', '1000.4,2,999.6,2', '1000.5,2.5,999.5,2.5']
    want = '%s,%s,%d,%d,' % (EX, A, t, a) + ','.join(lv5 + [',,,'] * 20)
    book = lines_gz(book_path(lab.o3, A, D))
    assert want in book
    q = lines_gz(quotes_path(lab.o3, A, D))
    assert '%s,%s,%d,%d,0.5,1000.1,999.9,0.5' % (EX, A, t, a) in q


def test_known_value_text_finer_exponent(lab):
    """D15: a depth5 value is written as m x 10^e in its shortest text: 100015 x 10^-2 -> 1000.15, 99990 x 10^-2 -> 999.9, 5 x 10^-1 -> 0.5"""
    need(lab.r3)
    t = (D0 + 45) * US
    rows = [x for x in lines_gz(book_path(lab.o3, A, D))[1:] if ts(x) == t]
    assert len(rows) == 1
    assert tail(rows[0]).startswith('1000.15,0.5,999.9,0.5,1000.2,1,999.8,1,')


def test_known_quote_only_when_best_changes(lab):
    """F4: in the end-of-day gap d12 changes only bid level 3 (a book row, no quote row); d13 changes the best bid (both)"""
    need(lab.r3)
    lo = (D0 + 86350) * US
    book = [x for x in lines_gz(book_path(lab.o3, A, D))[1:] if ts(x) >= lo]
    quotes = [x for x in lines_gz(quotes_path(lab.o3, A, D))[1:] if ts(x) >= lo]
    assert [ts(x) for x in book] == [(D0 + 86355) * US, (D0 + 86399) * US]
    assert [ts(x) for x in quotes] == [(D0 + 86399) * US]


def test_known_same_bytes_on_rerun(lab, tmp_path):
    """N5: the same inputs give the same bytes"""
    need(lab.r3)
    o = str(tmp_path / 'again')
    need(run3(args(D, lab.feed, o, lab.home, '--no-warm', '--depth5', lab.d5)))
    for sym in (A, B):
        for p in (book_path, quotes_path):
            with open(p(lab.o3, sym, D), 'rb') as f1, open(p(o, sym, D), 'rb') as f2:
                assert f1.read() == f2.read()


def test_known_manifest_new_fields(lab):
    """receipt fields: module, depth5_root, depth5_files, gaps_depth5, gaps_none, rows_filled_book, rows_filled_quotes"""
    need(lab.r3)
    import json
    with open(os.path.join(lab.o3, 'feedbook_%s_manifest.json' % D)) as f:
        man = json.load(f)
    assert 'feedbook_v3' in str(man['module'])
    assert man['depth5_root'] == lab.d5
    assert man['gaps_depth5'] == 3 and man['gaps_none'] == 2
    assert man['rows_filled_book'] == 7
    q2 = len(lines_gz(quotes_path(lab.o2, A, D)))
    q3 = len(lines_gz(quotes_path(lab.o3, A, D)))
    assert man['rows_filled_quotes'] == q3 - q2
    assert len(man['depth5_files']) >= 2


# ---------------------------------------------------------------- the recount by separate code
def test_recount_book_quotes_and_gaps(lab):
    """F2-F6, F8: every line of v3 equals feedbook_v2's lines with each gap's depth5 block put where the gap is, by the recount"""
    need(lab.r3)
    _, gaps2, _ = gaps_rows(lab.o2, D)
    _, rows3, _ = gaps_rows(lab.o3, D)
    for sym in (A, B):
        eb, eq, filled = recount(lines_gz(book_path(lab.o2, sym, D)), lines_gz(quotes_path(lab.o2, sym, D)), gaps2, lab.d5rows, sym, D0)
        assert lines_gz(book_path(lab.o3, sym, D)) == eb, sym
        assert lines_gz(quotes_path(lab.o3, sym, D)) == eq, sym
        for r in rows3:
            if r['symbol'] == sym:
                n = filled[int(r['from_us'])]
                assert int(r['rows_filled']) == n
                assert r['filled_by'] == ('depth5' if n > 0 else 'NONE')


# ---------------------------------------------------------------- planted inputs
def test_planted_no_day_folder_refused(lab, tmp_path):
    """F7, example 3: --depth5 at a folder with no day=D layout: REFUSED, exit 2, nothing written"""
    bad = tmp_path / 'not_a_root'
    (bad / 'something').mkdir(parents=True)
    o = str(tmp_path / 'out')
    r = run3(args(D, lab.feed, o, lab.home, '--no-warm', '--depth5', str(bad)))
    assert r.returncode == 2
    assert 'REFUSED' in r.stderr
    assert files_under(o) == []


@pytest.mark.parametrize('change', ['drop_recv_wall_ns', 'E_int32', 'px_e_int64', 'drop_symbol'])
def test_planted_depth5_columns_differ_refused(lab, tmp_path, change):
    """F7, example 3: a depth5 hour file of D whose columns or types differ: REFUSED, exit 2, nothing written"""
    fields = list(MSG_SCHEMA)
    if change == 'drop_recv_wall_ns':
        fields = [f for f in fields if f.name != 'recv_wall_ns']
    elif change == 'drop_symbol':
        fields = [f for f in fields if f.name != 'symbol']
    elif change == 'E_int32':
        fields = [pa.field('E', pa.int32()) if f.name == 'E' else f for f in fields]
    else:
        fields = [pa.field('b_px_e', L64) if f.name == 'b_px_e' else f for f in fields]
    schema = pa.schema(fields)
    rows = [{k: v for k, v in r.items() if k in schema.names} for r in base_d5()[0]]
    d5 = str(tmp_path / 'd5')
    p = os.path.join(d5, 'day=%s' % D, 'depth5', 'hour=00.parquet')
    os.makedirs(os.path.dirname(p))
    pq.write_table(pa.Table.from_pylist(rows, schema=pa.schema([MSG_SCHEMA.field(n) for n in schema.names])).cast(schema, safe=False), p)
    o = str(tmp_path / 'out')
    r = run3(args(D, lab.feed, o, lab.home, '--no-warm', '--depth5', d5))
    assert r.returncode == 2
    assert 'REFUSED' in r.stderr
    assert files_under(o) == []


def test_planted_no_quote_refused(lab, tmp_path):
    """ruling 3: the command without --quote (required, no default) exits 2 by argparse and writes nothing"""
    assert feedbook_v3 is not None, 'src/feedbook_v3.py is not there yet'
    o = str(tmp_path / 'out')
    r = _call(feedbook_v3.main, args(D, lab.feed, o, lab.home, '--no-warm', '--depth5', lab.d5))
    assert r.returncode == 2
    assert '--quote' in r.stderr
    assert files_under(o) == []


def test_planted_unsealed_feed_hour_refused_exit_2(tmp_path):
    """decisions.toml exit codes: feedbook_v2's own refusal of an unsealed hour exits 2 in v3, nothing written"""
    feed = str(tmp_path / 'feed')
    depth, snaps = base_feed()
    write_feed(feed, D, depth, snaps, sealed=[h for h in range(24) if h != 7])
    home = make_home(str(tmp_path / 'home'))
    o = str(tmp_path / 'out')
    r = run3(args(D, feed, o, home, '--no-warm'))
    assert r.returncode == 2
    assert 'REFUSED' in r.stdout + r.stderr
    assert files_under(o) == []


def test_planted_day_folder_without_depth5_not_refused(lab, tmp_path):
    """5.4: a day=D folder with no depth5 folder is not refused: exit 0, every gap NONE, bytes equal feedbook_v2"""
    d5 = tmp_path / 'd5'
    (d5 / ('day=%s' % D) / 'trade').mkdir(parents=True)
    o = str(tmp_path / 'out')
    need(run3(args(D, lab.feed, o, lab.home, '--no-warm', '--depth5', str(d5))))
    _, rows, _ = gaps_rows(o, D)
    assert [(r['filled_by'], r['rows_filled']) for r in rows] == [('NONE', '0')] * 5
    with open(book_path(lab.o2, A, D), 'rb') as f2, open(book_path(o, A, D), 'rb') as f3:
        assert f2.read() == f3.read()


def test_planted_unequal_lists_and_outside_messages_not_used(lab):
    """d6 (price list 5, amount list 4), d8 (E x 1000 = to_us), d9 and d10 (outside), d14 and d15 (received at or after d0+DAY)"""
    need(lab.r3)
    times = set(ts(x) for x in lines_gz(book_path(lab.o3, A, D))[1:])
    for sec in (50, 35, 65, 86399.5, 86399.99):
        assert int(round((D0 + sec) * 1000)) * 1000 not in times, sec
    v2_60 = [x for x in lines_gz(book_path(lab.o2, A, D)) if x.startswith(EX) and ts(x) == (D0 + 60) * US]
    v3_60 = [x for x in lines_gz(book_path(lab.o3, A, D)) if x.startswith(EX) and ts(x) == (D0 + 60) * US]
    assert v3_60 == v2_60


def test_planted_coin_without_depth5_unchanged(lab):
    """example 2 (made up): B has gaps and no depth5 rows: its bytes equal feedbook_v2, its gaps NONE 0, no gaps row added"""
    need(lab.r3)
    for p in (book_path, quotes_path):
        with open(p(lab.o2, B, D), 'rb') as f2, open(p(lab.o3, B, D), 'rb') as f3:
            assert f2.read() == f3.read()
    _, rows, _ = gaps_rows(lab.o3, D)
    assert [(r['kind'], r['filled_by'], r['rows_filled']) for r in rows if r['symbol'] == B] == [('start', 'NONE', '0'), ('break', 'NONE', '0')]


# ---------------------------------------------------------------- property (hypothesis)
D5_MSG = st.tuples(st.integers(40_000, 59_999), st.integers(0, 40), st.sampled_from([0, 1, 2]), st.sampled_from([0, 1]),
                   st.sampled_from([-1, -2]))


@settings(max_examples=10, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(st.lists(D5_MSG, min_size=0, max_size=14))
def test_property_random_depth5_in_break_gap(lab, msgs):
    """any depth5 messages inside A's break gap: v3 equals the recount, filled rows have levels 6-25 empty and never repeat"""
    need(lab.r3)
    SEQ[0] += 1
    root = os.path.join(str(lab.t), 'prop_%d' % SEQ[0])
    rows = []
    for i, (e_off, delay, ab, bq, pe) in enumerate(msgs):
        f = 10 if pe == -2 else 1
        asks = ([10001 * f + ab, 10002 * f, 10003 * f, 10004 * f, 10005 * f], [pe] * 5, [500 + 100 * ab] * 5, [-3] * 5)
        bids = ([9999 * f, 9998 * f, 9997 * f, 9996 * f, 9995 * f], [pe] * 5, [700 + 300 * bq] * 5, [-3] * 5)
        rows.append(msg(A, 100 + i, 100 + i, 99 + i, ms(e_off / 1000), ns(e_off / 1000, delay * 1_000_000), bl=bids, al=asks))
    write_d5(root, D, {0: rows})
    o = os.path.join(root, 'out')
    need(run3(args(D, lab.feed, o, lab.home, '--no-warm', '--depth5', root)))
    _, gaps2, _ = gaps_rows(lab.o2, D)
    eb, eq, filled = recount(lines_gz(book_path(lab.o2, A, D)), lines_gz(quotes_path(lab.o2, A, D)), gaps2, rows, A, D0)
    got = lines_gz(book_path(o, A, D))
    assert got == eb
    assert lines_gz(quotes_path(o, A, D)) == eq
    lo, hi = (D0 + 40) * US, (D0 + 60) * US
    inside = [x for x in got[1:] if lo <= ts(x) < hi]
    assert len(inside) == filled[lo]
    for x in inside:
        assert tail(x).split(',')[20:] == [''] * 80
    for a, b in zip(inside, inside[1:]):
        assert tail(a) != tail(b)


# ---------------------------------------------------------------- speed
def test_speed_within_10_percent_of_v2(tmp_path):
    """N1 on a made-up day of 30000 updates and a 300-message gap: v3 with --depth5 at most 1.10 x feedbook_v2 (+0.3 s for timer noise)"""
    assert feedbook_v3 is not None, 'src/feedbook_v3.py is not there yet'
    feed, d5, home = str(tmp_path / 'feed'), str(tmp_path / 'd5'), make_home(str(tmp_path / 'home'))
    n = 30000
    snaps = {0: [snap(A, 1000, ms(5), A_BIDS1, A_ASKS1), snap(A, 50000, ms(3000), A_BIDS1, A_ASKS1)]}
    h = {}
    u = 1001
    for i in range(n):
        sec = 10 + i * 0.2
        pu = u - 1 if i != 15000 else 40000                      # one break, healed by the second snapshot
        U = 995 if i == 0 else (49990 if i == 15100 else u)
        uu = 50001 if i == 15100 else u
        if i == 15100:
            pu = 49989
        h.setdefault(int(sec // 3600), []).append(msg(A, U, uu, pu, ms(sec), ns(sec, 5_000_000), bids=[(9999 - i % 3, 1000 + i % 7)]))
        u = uu + 1
    write_feed(feed, D, h, snaps)
    gap_sec = 10 + 15000 * 0.2
    d5rows = [msg(A, j, j, j - 1, ms(gap_sec + j * 0.06), ns(gap_sec + j * 0.06, 7_000_000), [(9999, 1000 + j)] + A_BIDS1[1:], A_ASKS1)
              for j in range(300)]
    write_d5(d5, D, {int(gap_sec // 3600): d5rows})
    t2, t3 = [], []
    for k in range(2):
        a = time.perf_counter()
        assert run2(args(D, feed, str(tmp_path / ('o2_%d' % k)), home, '--no-warm')).returncode == 0
        t2.append(time.perf_counter() - a)
        a = time.perf_counter()
        need(run3(args(D, feed, str(tmp_path / ('o3_%d' % k)), home, '--no-warm', '--depth5', d5)))
        t3.append(time.perf_counter() - a)
    assert min(t3) <= 1.10 * min(t2) + 0.3, (t2, t3)


# ---------------------------------------------------------------- real stores (REAL GATE)
REAL_DAYS = ('20261210',)   # ruling 7: one real day, BTC and ADA; 20261211 goes to V1


@pytest.fixture(scope='module')
def real(tmp_path_factory):
    """feedbook_v2 and v3 run on the real feed and the real recorder depth5 root, coins BTC (depth5) and ADA (none), both days"""
    t = tmp_path_factory.mktemp('real')
    home = make_home(str(t / 'home'))
    out = {}
    for day in REAL_DAYS if feedbook_v3 is not None else ():   # no code yet: fail fast, no long feedbook_v2 runs
        o2, o3 = str(t / ('o2_' + day)), str(t / ('o3_' + day))
        a = time.perf_counter()
        r2 = run2(args(day, REAL_FEED, o2, home, '--coins', 'BTC,ADA'))
        t2 = time.perf_counter() - a
        assert r2.returncode == 0, r2.stdout + r2.stderr
        a = time.perf_counter()
        r3 = run3(args(day, REAL_FEED, o3, home, '--coins', 'BTC,ADA', '--depth5', REAL_D5)) if feedbook_v3 is not None else None
        t3 = time.perf_counter() - a
        out[day] = types.SimpleNamespace(o2=o2, o3=o3, r3=r3, t2=t2, t3=t3, d0=calendar.timegm(time.strptime(day, '%Y%m%d')))
    return types.SimpleNamespace(t=t, home=home, days=out)


def real_day(real, day):
    assert feedbook_v3 is not None, 'src/feedbook_v3.py is not there yet'
    return real.days[day]


def real_d5(day, sym, hours):
    """the coin's depth5 messages of the given hours of the real store (python dicts), read with ParquetFile.read(columns=)"""
    cols = ['symbol', 'u', 'E', 'recv_wall_ns'] + [c for c, _ in LEVEL_FIELDS]
    rows = []
    for H in sorted(hours):
        p = os.path.join(REAL_D5, 'day=%s' % day, 'depth5', 'hour=%02d.parquet' % H)
        if os.path.exists(p):
            rows += [r for r in pq.ParquetFile(p).read(columns=cols).to_pylist() if r['symbol'] == sym]
    return rows


def split_extras(v2, v3):
    """v2's lines must be v3's lines in order with extra lines only; returns the extra lines (each with its place)"""
    extra, j = [], 0
    for x in v3:
        if j < len(v2) and x == v2[j]:
            j += 1
        else:
            extra.append(x)
    assert j == len(v2), 'a feedbook_v2 line is missing or changed in v3 (line %d of %d)' % (j, len(v2))
    return extra


def in_some_gap(t, gaps):
    return any(int(g['from_us']) <= t < int(g['to_us']) for g in gaps)


@pytest.mark.parametrize('day', REAL_DAYS)
def test_real_outside_gaps_byte_equal(real, day):
    """Accepted when 2 (ruling 1 point 4): on both real days every feedbook_v2 line is kept in order; each added line lies in a gap
    of its coin; the gaps file keeps every v2 row and column"""
    r = real_day(real, day)
    need(r.r3)
    _, gaps2, l2 = gaps_rows(r.o2, day)
    _, _, l3 = gaps_rows(r.o3, day)
    assert [x.rsplit('\t', 2)[0] for x in l3] == l2
    for sym in ('BTCUSDT', 'ADAUSDT'):
        g = [x for x in gaps2 if x['symbol'] == sym]
        for p in (book_path, quotes_path):
            for x in split_extras(lines_gz(p(r.o2, sym, day)), lines_gz(p(r.o3, sym, day))):
                assert in_some_gap(ts(x), g), (sym, p.__name__, x[:80])


def test_real_example1_btc_hour13_shape(real):
    """Example 1 by ruling 1: each BTCUSDT gap of hour 13 on 20261210 is depth5 when depth5 holds BTC rows inside it, else NONE;
    rows_filled > 0 exactly for depth5; each filled row equals the depth5 message it came from, levels 6-25 empty"""
    day = '20261210'
    r = real_day(real, day)
    need(r.r3)
    _, rows, _ = gaps_rows(r.o3, day)
    g13 = [x for x in rows if x['symbol'] == 'BTCUSDT' and '13' in x['hours'].split(',')]
    assert len(g13) == 31
    d5 = real_d5(day, 'BTCUSDT', {12, 13, 14})
    d0 = r.d0
    by_key = {}
    for m in d5:
        x = d5_texts(m)
        if x is not None:
            by_key.setdefault((m['E'] * 1000, m['recv_wall_ns'] // 1000), set()).add(x[0])
    for g in g13:
        lo, hi = int(g['from_us']), int(g['to_us'])
        holds = any(lo <= m['E'] * 1000 < hi and d0 * 10 ** 9 <= m['recv_wall_ns'] < (d0 + 86400) * 10 ** 9 for m in d5)
        assert g['filled_by'] == ('depth5' if holds else 'NONE'), g['from_utc']
        assert (int(g['rows_filled']) > 0) == holds, g['from_utc']
    extras = split_extras(lines_gz(book_path(r.o2, 'BTCUSDT', day)), lines_gz(book_path(r.o3, 'BTCUSDT', day)))
    n13 = 0
    for x in extras:
        t, a = ts(x), int(x.split(',', 4)[3])
        if not any(int(g['from_us']) <= t < int(g['to_us']) for g in g13):
            continue
        n13 += 1
        assert tail(x).split(',')[20:] == [''] * 80
        assert tail(x) in by_key.get((t, a), set()), x[:120]
    assert n13 == sum(int(g['rows_filled']) for g in g13)


def test_real_example2_coin_without_depth5(real):
    """Example 2 by ruling 2 point 2: a coin with no depth5 rows (ADAUSDT; AAVEUSDT is not in the 20261210 feed coins) keeps
    feedbook_v2's bytes, its gaps rows NONE 0, and no row is added for it"""
    for day in REAL_DAYS:
        r = real_day(real, day)
        need(r.r3)
        for p in (book_path, quotes_path):
            with open(p(r.o2, 'ADAUSDT', day), 'rb') as f2, open(p(r.o3, 'ADAUSDT', day), 'rb') as f3:
                assert f2.read() == f3.read()
        _, g2, _ = gaps_rows(r.o2, day)
        _, g3, _ = gaps_rows(r.o3, day)
        a3 = [x for x in g3 if x['symbol'] == 'ADAUSDT']
        assert len(a3) == len([x for x in g2 if x['symbol'] == 'ADAUSDT'])
        assert all(x['filled_by'] == 'NONE' and x['rows_filled'] == '0' for x in a3)


@pytest.mark.parametrize('day', REAL_DAYS)
def test_real_day_edge(real, day):
    """day edge (feedbook_v2 line 242 and 275): every row added from depth5 was received in [d0, d0 + 86400 s) and lies in a gap
    that ends at or before d0 + 86400 s; a filled row's times are E x 1000 and recv // 1000 of a real depth5 message"""
    r = real_day(real, day)
    need(r.r3)
    d0us = r.d0 * US
    _, rows, _ = gaps_rows(r.o3, day)
    assert all(d0us <= int(x['from_us']) <= int(x['to_us']) <= d0us + DAY_US for x in rows)
    extras = split_extras(lines_gz(book_path(r.o2, 'BTCUSDT', day)), lines_gz(book_path(r.o3, 'BTCUSDT', day)))
    for x in extras:
        a = int(x.split(',', 4)[3])
        assert d0us <= a < d0us + DAY_US, x[:80]
    late = [x for x in rows if x['symbol'] == 'BTCUSDT' and int(x['to_us']) == d0us + DAY_US]
    for g in late:
        hrs = {int(h) for h in g['hours'].split(',')}
        d5 = real_d5(day, 'BTCUSDT', hrs)
        n = sum(1 for m in d5 if int(g['from_us']) <= m['E'] * 1000 and m['recv_wall_ns'] < (r.d0 + 86400) * 10 ** 9)
        assert (int(g['rows_filled']) > 0) <= (n > 0)


def test_real_refuses_folder_without_day_layout(real, tmp_path):
    """Example 3 on the real store: --depth5 at the feed root (it holds sealed/, not day=D): REFUSED, exit 2, nothing written"""
    o = str(tmp_path / 'out')
    r = run3(args('20261210', REAL_FEED, o, real.home, '--coins', 'BTC', '--depth5', REAL_FEED))
    assert r.returncode == 2
    assert 'REFUSED' in r.stderr
    assert files_under(o) == []


def test_real_speed_within_10_percent(real):
    """Accepted when 3: on 20261210 (coins BTC, ADA) v3 with --depth5 takes at most 1.10 x feedbook_v2's time"""
    cov = sys.modules.get('coverage')   # ruling T2 20261212T084311Z: timing under coverage is not the speed budget
    if (cov is not None and cov.Coverage.current() is not None) or os.environ.get('COV_CORE_SOURCE') is not None:
        pytest.skip('a coverage measurement runs: timing under coverage is not the speed budget (ruling 20261212T084311Z)')
    r = real_day(real, '20261210')
    need(r.r3)
    assert r.t3 <= 1.10 * r.t2, (r.t2, r.t3)


if __name__ == '__main__':
    sys.exit(pytest.main([__file__]))
