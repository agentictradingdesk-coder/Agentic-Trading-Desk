#!/usr/bin/env python3
"""test_feedbook_v1.py (LAYERS, 27 Oct 2026): planted tiny books for feedbook_v1.py, seconds. FEEDBOOK_PATH = the module under test
(a mutant in the mutant run), L0_HOME_CODE = the home reader code, FEEDBOOK_TEST_TMP = where the end-to-end feed is planted.
Prints one line per case and OK at the end; exit 1 at the first failure."""
import importlib.util, io, json, os, sys, tempfile, traceback, zipfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.environ.get('FEEDBOOK_PATH') or os.path.join(HERE, 'feedbook_v1.py')
HC = os.environ.get('L0_HOME_CODE') or next(c for c in (
    '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code',
    os.path.expanduser('~/mnt/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code')) if os.path.isdir(c))
s = importlib.util.spec_from_file_location('feedbook_v1', P); FB = importlib.util.module_from_spec(s); s.loader.exec_module(FB)
D = '20261025'; D0 = 1792886400000000; E0 = D0 // 1000


def chunk(msgs):
    """msgs: [(U, u, pu, E_ms, bids [(p, q)], asks [(p, q)])] -> the engine's chunk (R = E + 0.1 s, T = E - 1)"""
    c = dict(U=[], u=[], pu=[], E=[], T=[], R=[], bo=[0], bp=[], bq=[], ao=[0], ap=[], aq=[])
    for U, u, pu, E, b, a in msgs:
        c['U'].append(U); c['u'].append(u); c['pu'].append(pu); c['E'].append(E); c['T'].append(E - 1); c['R'].append((E + 100) * 1000000)
        for p, q in b:
            c['bp'].append(p); c['bq'].append(q)
        for p, q in a:
            c['ap'].append(p); c['aq'].append(q)
        c['bo'].append(len(c['bp'])); c['ao'].append(len(c['ap']))
    return c


def snap(L, bids, asks, E=E0):
    return dict(L=L, E=E, bp=[p for p, _ in bids], bq=[q for _, q in bids], ap=[p for p, _ in asks], aq=[q for _, q in asks])


def eng(snaps, kp=0, kq=0):
    sk = FB.ListSink(); return FB.CoinBook('AAAUSDT', snaps, kp, kq, D0, sk), sk


def lv(text):
    """a book row's text -> (asks [(px, qty)], bids [(px, qty)]) as text pairs, empty levels left out"""
    f = text.split(','); a = []; b = []
    for i in range(25):
        if f[4 * i]:
            a.append((f[4 * i], f[4 * i + 1]))
        if f[4 * i + 2]:
            b.append((f[4 * i + 2], f[4 * i + 3]))
    return a, b


CASES = []


def case(f):
    CASES.append(f); return f


@case
def snapshot_then_updates_applied():
    e, sk = eng([snap(10, [(100, 5), (99, 3)], [(101, 2), (102, 4)])])
    e.feed(chunk([(5, 8, 4, E0 + 1000, [(100, 7)], []),                      # u 8 < L 10: stale, dropped
                  (9, 12, 8, E0 + 2000, [(100, 6)], []),                      # U 9 <= 10 <= 12: the first applied update
                  (13, 14, 12, E0 + 3000, [], [(101, 0), (103, 1)])]), True)
    e.finish()
    assert e.st['stale'] == 1 and e.st['syncs'] == 1 and e.st['applied'] == 2, dict(e.st)
    assert len(sk.books) == 2, sk.books
    t, a, T, x = sk.books[0]
    assert t == (E0 + 2000) * 1000 and a == (E0 + 2100) * 1000 and T == E0 + 1999, (t, a, T)
    assert lv(x) == ([('101', '2'), ('102', '4')], [('100', '6'), ('99', '3')]), lv(x)
    assert lv(sk.books[1][3]) == ([('102', '4'), ('103', '1')], [('100', '6'), ('99', '3')]), lv(sk.books[1][3])
    assert [q[3] for q in sk.quotes] == ['2,101,100,6', '4,102,100,6'], sk.quotes
    assert e.gaps == [dict(kind='start', frm=D0, to=(E0 + 2000) * 1000, dropped=1)], e.gaps


@case
def old_update_dropped_after_sync():
    e, sk = eng([snap(10, [(100, 5)], [(101, 2)])])
    e.feed(chunk([(9, 12, 8, E0 + 2000, [(100, 6)], []), (9, 12, 8, E0 + 2001, [(100, 9)], []), (11, 12, 9, E0 + 2002, [(100, 8)], []),
                  (13, 14, 12, E0 + 3000, [(99, 1)], [])]), True)
    assert e.st['old'] == 2 and e.st['breaks'] == 0 and e.bd == {100: 6, 99: 1}, (dict(e.st), e.bd)
    assert len(sk.books) == 2


@case
def pu_break_gap_until_next_snapshot():
    e, sk = eng([snap(10, [(100, 5)], [(101, 2)]), snap(30, [(98, 1)], [(105, 1)], E0 + 9000)])
    e.feed(chunk([(9, 12, 8, E0 + 2000, [(100, 6)], []),
                  (20, 22, 18, E0 + 4000, [(100, 1)], []),                    # pu 18 != 12: the chain breaks
                  (23, 25, 22, E0 + 5000, [(100, 2)], []),                    # waits for a snapshot with L >= 18: L 30 > u 25, dropped
                  (29, 31, 25, E0 + 10000, [(97, 4)], []),                    # U 29 <= 30 <= 31: the book starts again from snapshot 30
                  (32, 33, 31, E0 + 11000, [(98, 2)], [])]), True)
    e.finish()
    assert e.st['breaks'] == 1 and e.st['syncs'] == 2, dict(e.st)
    assert [b[0] // 1000 - E0 for b in sk.books] == [2000, 10000, 11000], [b[0] for b in sk.books]
    assert lv(sk.books[1][3])[1] == [('98', '1'), ('97', '4')], lv(sk.books[1][3])
    g = [x for x in e.gaps if x['kind'] == 'break']
    assert g == [dict(kind='break', frm=(E0 + 4000) * 1000, to=(E0 + 10000) * 1000, dropped=2)], e.gaps
    assert e.bd == {98: 2, 97: 4}, e.bd


@case
def resync_on_the_same_book_makes_no_row():
    e, sk = eng([snap(10, [(100, 5)], [(101, 2)]), snap(30, [(100, 6)], [(101, 2)], E0 + 9000)])
    e.feed(chunk([(9, 12, 8, E0 + 2000, [(100, 6)], []), (20, 22, 18, E0 + 4000, [(100, 1)], []),
                  (29, 31, 25, E0 + 10000, [], [])]), True)                     # starts again on snapshot 30: the same top, no row
    assert e.st['syncs'] == 2 and len(sk.books) == 1 and len(sk.quotes) == 1, (dict(e.st), sk.books)
    e.feed(chunk([(32, 33, 31, E0 + 11000, [(100, 6)], []), (34, 35, 33, E0 + 12000, [(50, 4)], [])]), True)
    assert len(sk.books) == 2 and len(sk.quotes) == 1 and lv(sk.books[-1][3])[1] == [('100', '6'), ('50', '4')]


@case
def no_snapshot_left_gap_to_day_end():
    e, sk = eng([snap(10, [(100, 5)], [(101, 2)])])
    e.feed(chunk([(9, 12, 8, E0 + 2000, [(100, 6)], []), (20, 22, 18, E0 + 4000, [(100, 1)], []), (23, 25, 22, E0 + 5000, [], [])]), True)
    e.finish()
    assert [x for x in e.gaps if x['kind'] == 'break'] == [dict(kind='break', frm=(E0 + 4000) * 1000, to=D0 + FB.DAY, dropped=2)], e.gaps
    assert len(sk.books) == 1


@case
def zero_quantity_removes_a_level():
    e, sk = eng([snap(10, [(100, 5), (99, 3), (98, 1)], [(101, 2), (102, 4), (103, 1)])])
    e.feed(chunk([(9, 12, 8, E0 + 2000, [], []), (13, 14, 12, E0 + 3000, [(100, 0), (95, 0)], [(101, 0)])]), True)
    assert e.bd == {99: 3, 98: 1} and e.bs == [98, 99], (e.bd, e.bs)
    assert e.ad == {102: 4, 103: 1} and e.as_ == [102, 103], (e.ad, e.as_)
    assert lv(sk.books[-1][3]) == ([('102', '4'), ('103', '1')], [('99', '3'), ('98', '1')]), lv(sk.books[-1][3])
    assert sk.quotes[-1][3] == '4,102,99,3', sk.quotes
    n = len(sk.books)
    e.feed(chunk([(15, 16, 14, E0 + 4000, [(90, 0)], [(110, 0)])]), True)        # removing levels that are not there: nothing
    assert len(sk.books) == n and e.bd == {99: 3, 98: 1}


@case
def top25_change_emits_deep_change_does_not():
    bids = [(200 - 2 * i, 10 + i) for i in range(30)]; asks = [(202 + 2 * i, 10 + i) for i in range(30)]   # bid 25th = 152, 26th = 150
    e, sk = eng([snap(10, bids, asks)])
    e.feed(chunk([(9, 12, 8, E0 + 1000, [], [])]), True); nb, nq = len(sk.books), len(sk.quotes)
    assert nb == 1 and nq == 1
    e.feed(chunk([(13, 14, 12, E0 + 2000, [(146, 99), (147, 5), (144, 0)], [(254, 99), (255, 5), (256, 0)])]), True)   # deep only
    assert len(sk.books) == nb and len(sk.quotes) == nq, 'a deep change made a row'
    e.feed(chunk([(15, 16, 14, E0 + 3000, [(196, 77)], [])]), True)               # rank 3: a book row, no quote row
    assert len(sk.books) == nb + 1 and len(sk.quotes) == nq
    e.feed(chunk([(17, 18, 16, E0 + 4000, [(152, 5)], [])]), True)                # the 25th level itself
    assert len(sk.books) == nb + 2
    e.feed(chunk([(19, 20, 18, E0 + 5000, [(180, 0)], [])]), True)                # a top level removed: the 26th comes in
    a, b = lv(sk.books[-1][3])
    assert len(sk.books) == nb + 3 and len(b) == 25 and b[-1] == ('150', '35') and ('180', '20') not in b, b[-3:]
    e.feed(chunk([(21, 22, 20, E0 + 6000, [(200, 1)], [])]), True)                # the best bid: book and quote rows
    assert len(sk.books) == nb + 4 and len(sk.quotes) == nq + 1 and sk.quotes[-1][3] == '10,202,200,1', sk.quotes[-1]
    e.feed(chunk([(23, 24, 22, E0 + 7000, [(201, 3)], [])]), True)                # a new best bid inside the spread
    assert len(sk.quotes) == nq + 2 and sk.quotes[-1][3] == '10,202,201,3' and lv(sk.books[-1][3])[1][0] == ('201', '3')


@case
def same_quantity_again_is_no_change():
    e, sk = eng([snap(10, [(100, 5)], [(101, 2)])])
    e.feed(chunk([(9, 12, 8, E0 + 1000, [], []), (13, 14, 12, E0 + 2000, [(100, 5)], [(101, 2)])]), True)
    assert len(sk.books) == 1 and len(sk.quotes) == 1


@case
def hours_before_first_snapshot_and_warm():
    e, sk = eng([snap(10, [(100, 5)], [(101, 2)], E0 - 3600000)])
    e.feed(chunk([(9, 12, 8, E0 - 1000, [(100, 6)], []), (13, 14, 12, E0 - 500, [(99, 1)], [])]), False)   # day D-1: no rows
    assert sk.books == [] and sk.quotes == []
    e.feed(chunk([(15, 16, 14, E0 + 500, [(50, 1)], [])]), True)                # day D: a deep change, but the first row of the day
    e.finish()
    assert len(sk.books) == 1 and len(sk.quotes) == 1 and e.gaps == [], (sk.books, e.gaps)
    assert lv(sk.books[0][3])[1] == [('100', '6'), ('99', '1'), ('50', '1')]
    e2, sk2 = eng([snap(10, [(100, 5)], [(101, 2)], E0 + 1560000)])            # no warm, the first snapshot at 00:26
    e2.feed(chunk([(1, 2, 0, E0 + 1000, [(100, 1)], []), (3, 4, 2, E0 + 2000, [(100, 2)], []), (9, 12, 4, E0 + 1560100, [], [])]), True)
    e2.finish()
    assert e2.gaps == [dict(kind='start', frm=D0, to=(E0 + 1560100) * 1000, dropped=2)] and len(sk2.books) == 1, e2.gaps


@case
def first_update_must_cover_the_snapshot():
    e, sk = eng([snap(10, [(100, 5)], [(101, 2)]), snap(20, [(90, 5)], [(91, 2)])])
    e.feed(chunk([(11, 12, 9, E0 + 1000, [(100, 1)], []),                      # U 11 > L 10: updates 10..11 missing for snapshot 10
                  (13, 19, 12, E0 + 2000, [], []), (19, 21, 19, E0 + 3000, [(89, 1)], [])]), True)
    assert e.st['snap_refused'] == 1 and e.st['syncs'] == 1 and e.bd == {90: 5, 89: 1}, (dict(e.st), e.bd)
    assert len(sk.books) == 1 and sk.books[0][0] == (E0 + 3000) * 1000


@case
def later_snapshots_checked():
    s1 = snap(10, [(100, 5), (99, 3)], [(101, 2)]); s2 = snap(13, [(100, 6), (99, 3)], [(101, 2)])          # agrees (between messages)
    s3 = snap(15, [(100, 6), (99, 4)], [(101, 2)])                                                           # 99 differs, untouched
    s4 = snap(17, [(100, 7), (99, 3)], [(101, 2)])                                                           # 100 differs, but touched
    e, sk = eng([s1, s2, s3, s4])
    e.feed(chunk([(9, 12, 8, E0 + 1000, [(100, 6)], []), (14, 15, 12, E0 + 2000, [], [(102, 1)]),
                  (16, 18, 15, E0 + 3000, [(100, 8)], [])]), True)
    assert e.st['snap_equal'] == 2 and e.st['snap_unequal'] == 1 and e.unequal == [15], (dict(e.st), e.unequal)


@case
def decimals_and_scales():
    assert FB.dec(8077650, -2) == '80776.5' and FB.dec(100, -2) == '1' and FB.dec(5, 0) == '5' and FB.dec(12, 1) == '120'
    assert FB.dec(1, -3) == '0.001' and FB.dec(45068, -7) == '0.0045068'
    assert FB.scale([8077650, 80776], [-2, -1], -2, 'x').tolist() == [8077650, 807760]
    try:
        FB.scale([1], [-3], -2, 'x'); raise AssertionError('a finer value was not refused')
    except FB.Refused:
        pass


# ---- the end to end: a planted feed, main(), the packs read back with the readers' own functions
def plant_feed(root, days):
    import pyarrow as pa, pyarrow.parquet as pq
    L64 = pa.list_(pa.int64()); L8 = pa.list_(pa.int8())
    dsch = pa.schema([('symbol', pa.string()), ('U', pa.int64()), ('u', pa.int64()), ('pu', pa.int64()), ('T', pa.int64()), ('E', pa.int64())] +
                     [(s + x, L64 if x.endswith('_m') else L8) for s in 'ba' for x in ('_px_m', '_px_e', '_q_m', '_q_e')] +
                     [('recv_wall_ns', pa.int64()), ('arrival_seq', pa.int64())])
    ssch = pa.schema([('symbol', pa.string()), ('lastUpdateId', pa.int64()), ('E', pa.int64()), ('T', pa.int64())] +
                     [(s + x, L64 if x.endswith('_m') else L8) for s in 'ba' for x in ('_px_m', '_px_e', '_q_m', '_q_e')] +
                     [('recv_wall_ns', pa.int64())])

    def lists(levels):   # [(px_m, px_e, q_m, q_e)]
        return [l[0] for l in levels], [l[1] for l in levels], [l[2] for l in levels], [l[3] for l in levels]
    for day, hours in days.items():
        man = ['stream\thour\tkind\tfile\tsha16\trows']
        for H in range(24):
            msgs, snaps = hours.get(H, ([], []))
            for stream, rows, sch in (('depth', msgs, dsch), ('depthSnapshot', snaps, ssch)):
                d = {n: [] for n in sch.names}
                for r in rows:
                    for n in sch.names:
                        if n[:2] in ('b_', 'a_'):
                            continue
                        d[n].append(r[n])
                    for s in 'ba':
                        m_, e_, qm, qe = lists(r[s])
                        d[s + '_px_m'].append(m_); d[s + '_px_e'].append(e_); d[s + '_q_m'].append(qm); d[s + '_q_e'].append(qe)
                rel = 'day=%s/%s/hour=%02d.parquet' % (day, stream, H); p = os.path.join(root, 'sealed', rel)
                os.makedirs(os.path.dirname(p), exist_ok=True); pq.write_table(pa.table(d, schema=sch), p)
                man.append('%s\t%s%02d\tmain\t%s\tabc\t%d' % (stream, day, H, rel, len(rows)))
        open(os.path.join(root, 'sealed', 'day=%s' % day, 'MANIFEST.tsv'), 'w').write('\n'.join(man) + '\n')


def msg(sym, U, u, pu, E, b, a, seq):
    return dict(symbol=sym, U=U, u=u, pu=pu, T=E - 1, E=E, b=b, a=a, recv_wall_ns=(E + 120) * 1000000 + 7, arrival_seq=seq)


def snp(sym, L, E, b, a):
    return dict(symbol=sym, lastUpdateId=L, E=E, T=E - 1, b=b, a=a, recv_wall_ns=(E + 50) * 1000000)


def read_book_pack(p, RB):
    with zipfile.ZipFile(p) as zf:
        meta = json.loads(zf.read('meta.json').decode())
        rows = {k: RB._member(zf, k + '.npy', meta) for k in RB.ROW_ARRAYS}
        lvl = {k: np.concatenate([RB._member(zf, '%s_%05d.npy' % (k, b), meta) for b in range(meta['blocks'])]) if meta['blocks'] else None
               for k in RB.KINDS}
    return meta, rows, lvl


@case
def end_to_end_packs_by_the_readers():
    tmp = os.environ.get('FEEDBOOK_TEST_TMP') or tempfile.mkdtemp(prefix='feedbook_t_')
    root = os.path.join(tmp, 'feed'); out = os.path.join(tmp, 'out')
    S = 'AAAUSDT'; B = [(8077650, -2, 6114, -3), (8077640, -2, 1, -3)]; A = [(8077660, -2, 25, -3)]
    h0 = ([msg(S, 5, 8, 4, E0 + 1000, [(8077650, -2, 7000, -3)], [], 1),                       # before the snapshot: a gap
           msg(S, 9, 12, 8, E0 + 1600000, [(8077650, -2, 5000, -3)], [], 2),                   # starts the book (00:26:40)
           msg(S, 13, 14, 12, E0 + 1700000, [], [(807766, -1, 0, 0), (8077670, -2, 2, -3)], 3),
           msg(S, 15, 16, 14, E0 + 1800000, [(8077000, -2, 3, -3)], [], 4)],                     # a deep-enough change (3 levels: in the top 25)
          [snp(S, 10, E0 + 1590000, B, A)])
    h5 = ([msg(S, 30, 33, 29, E0 + 5 * 3600000, [(8077650, -2, 1, -3)], [], 10),               # pu 29 != 16: a break, no snapshot after
           msg(S, 34, 35, 33, E0 + 5 * 3600000 + 1, [], [], 11)], [])
    plant_feed(root, {D: {0: h0, 5: h5}})
    rc = FB.main([D, '--feed', root, '--out', out, '--home-code', HC, '--side'])
    assert rc == 0
    RB, _ = FB.load_module(HC, 'prod_reader_book_snapshot_25_v1'); RQ, _ = FB.load_module(HC, 'prod_reader_quotes_v2')
    meta, rows, lvl = read_book_pack(os.path.join(out, 'packs', 'book_snapshot_25_v1', 'AAA', '%s.npz' % D), RB)
    assert meta['state'] == 'ROWS' and meta['rows'] == 3 and meta['pp'] == 1 and meta['qp'] == 3, meta
    assert meta['module_sha16'] == RB.MODULE_SHA16 and meta['manifest'][0][0] == 'book_snapshot_25_AAAUSDT_2026-10-25.csv.gz'
    assert rows['t'].tolist() == [(E0 + 1600000) * 1000, (E0 + 1700000) * 1000, (E0 + 1800000) * 1000], rows['t']
    assert rows['arr'].tolist() == [(E0 + 1600120) * 1000, (E0 + 1700120) * 1000, (E0 + 1800120) * 1000], rows['arr']
    assert not rows['bad'].any() and rows['nb'].tolist() == [2, 2, 3] and rows['na'].tolist() == [1, 1, 1], rows
    assert lvl['bid_px'][0, :3].tolist() == [807765, 807764, 0] and lvl['bid_qty'][0, :3].tolist() == [5000, 1, 0], lvl['bid_px'][0]
    assert lvl['ask_px'][1, :2].tolist() == [807767, 0] and lvl['ask_qty'][1, 0] == 2 and lvl['bid_px'][2, 2] == 807700
    q = RQ.load_pack(os.path.join(out, 'packs', 'quotes_v2', S, '%s.npz' % D))
    assert q['meta']['status'] == 'OK' and q['meta']['rows'] == 2 and not q['bad'].any(), q['meta']
    assert q['bid_px'].tolist() == [807765, 807765] and q['ask_px'].tolist() == [807766, 807767] and q['bid_qty'].tolist() == [5000, 5000]
    assert q['meta']['pp'] == 1 and q['meta']['qp'] == 3 and q['ask_qty'].tolist() == [25, 2], q['meta']
    g = open(os.path.join(out, 'feedbook_%s_gaps.tsv' % D)).read().splitlines()[1:]
    assert [x.split('\t')[1] for x in g] == ['start', 'break'] and g[0].split('\t')[2] == str(D0) and g[0].split('\t')[8] == '00', g
    assert g[1].split('\t')[3] == str(D0 + FB.DAY) and g[1].split('\t')[7] == '2', g
    c = open(os.path.join(out, 'feedbook_%s_coins.tsv' % D)).read().splitlines()
    assert len(c) == 2 and c[1].split('\t')[1] == 'BUILT', c
    sd = np.load(os.path.join(out, 'side', '%s_%s.npz' % (S, D)))
    assert sd['book'][:, 1].tolist() == [E0 + 1600000 - 1, E0 + 1700000 - 1, E0 + 1800000 - 1], sd['book']
    try:                                                                                          # never over an earlier run
        FB.main([D, '--feed', root, '--out', out, '--home-code', HC]); raise AssertionError('a second run wrote over the first')
    except FileExistsError:
        pass
    # warm from day D-1 hour 23: no start gap; a finer value than the coin's scale refuses the coin
    root2 = os.path.join(tmp, 'feed2'); out2 = os.path.join(tmp, 'out2'); P = FB.prev_day(D)
    w = ([msg(S, 9, 12, 8, E0 - 600000, [(8077650, -2, 5000, -3)], [], 1)], [snp(S, 10, E0 - 610000, B, A)])
    d = ([msg(S, 13, 14, 12, E0 + 1000, [(8077000, -2, 3, -3)], [], 2), msg('BBBUSDT', 9, 12, 8, E0 + 1000, [(1001, -3, 1, 0)], [], 3)],
         [snp('BBBUSDT', 10, E0 + 500, [(100, -2, 1, 0)], [(101, -2, 1, 0)])])
    plant_feed(root2, {P: {23: w}, D: {0: d}})
    assert FB.main([D, '--feed', root2, '--out', out2, '--home-code', HC]) == 0
    g = open(os.path.join(out2, 'feedbook_%s_gaps.tsv' % D)).read().splitlines()[1:]
    assert [x for x in g if x.startswith(S)] == [], g
    meta, rows, lvl = read_book_pack(os.path.join(out2, 'packs', 'book_snapshot_25_v1', 'AAA', '%s.npz' % D), RB)
    assert meta['rows'] == 1 and rows['t'].tolist() == [(E0 + 1000) * 1000] and lvl['bid_qty'][0, :3].tolist() == [5000, 1, 3], lvl['bid_qty'][0]
    c = open(os.path.join(out2, 'feedbook_%s_coins.tsv' % D)).read()
    assert 'BBBUSDT\tREFUSED' in c and json.load(open(os.path.join(out2, 'feedbook_%s_manifest.json' % D)))['warm'] is True, c
    root3 = os.path.join(tmp, 'feed3'); plant_feed(root3, {D: {0: h0}})
    os.rename(os.path.join(root3, 'sealed', 'day=%s' % D, 'depth', 'hour=07.parquet'), os.path.join(root3, 'sealed', 'day=%s' % D, 'depth', 'hour=07.aside'))
    try:
        FB.main([D, '--feed', root3, '--out', os.path.join(tmp, 'out3'), '--home-code', HC]); raise AssertionError('a missing hour was not refused')
    except SystemExit as e:
        assert 'REFUSED' in str(e), e


@case
def rows_by_arrival_day():
    e, sk = eng([snap(10, [(100, 5)], [(101, 2)])])
    e.feed(chunk([(9, 12, 8, E0 - 3000, [(100, 6)], []),                      # D-1's hour, received before D: applied, no row
                  (13, 14, 12, E0 - 50, [(100, 7)], [])]), False)               # D-1's hour, received at D + 50 ms: D's first row
    assert len(sk.books) == 1 and lv(sk.books[0][3])[1] == [('100', '7')], sk.books
    E1 = E0 + 86400000 - 50
    e.feed(chunk([(15, 16, 14, E0 + 1000, [(100, 8)], []),                     # in D: a row
                  (17, 18, 16, E1, [(100, 9)], [])]), True)                     # D's last hour, received after D ends: no row
    assert len(sk.books) == 2 and lv(sk.books[1][3])[1] == [('100', '8')], sk.books
    assert all(D0 <= a < D0 + 86400 * 1000000 for _, a, _, _ in sk.books + sk.quotes), sk.books


def main():
    for f in CASES:
        try:
            f(); print('PASS', f.__name__)
        except Exception:
            print('FAIL', f.__name__); traceback.print_exc(); return 1
    print('OK %d cases (%s, %s)' % (len(CASES), os.path.basename(P), FB.MODULE_SHA16))
    return 0


if __name__ == '__main__':
    sys.exit(main())
