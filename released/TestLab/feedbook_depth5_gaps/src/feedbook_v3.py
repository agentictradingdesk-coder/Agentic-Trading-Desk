#!/usr/bin/env python3
"""feedbook_v3.py V1.0 (feedbook_depth5_gaps, builder2, 12 Dec 2026): feedbook_v2.py with the book's gap stretches filled from the
recorder's depth5 stream (ARCHITECTURE.md of feedbook_depth5_gaps). feedbook_v2.py is loaded from its own file and never edited:
its engine (CoinBook), its writers (GzSink, the readers' build_pack) and run_coin make every byte outside the gaps.

When feedbook_v2 closes a gap stretch [from_us, to_us) of a coin, the filler takes the coin's depth5 messages with
from_us <= E x 1000 < to_us, received in [d0, d0 + 86400 s), in recv_wall_ns then u order, and writes into the same day files:
  a book_snapshot_25 row when its row text (levels 1-5 from depth5, levels 6-25 empty) differs from the last book row written;
  a quotes row when its best bid or best ask (price or amount) differs from the last quotes row written;
  timestamp = E x 1000, local_timestamp = recv_wall_ns // 1000; a value's text is feedbook_v2's dec(m, e).
The engine's own last row and last quote are never changed, so feedbook_v2's rows after the gap stay as they are.
A depth5 message whose price and amount lists differ in length is not used (depth5_rows_unequal in the manifest).

  python3 -B feedbook_v3.py <D> --feed <feed_v2 root> --out <new folder> --home-code <L0 home code dir> [--coins BTC,ETH]
      [--no-warm] [--side] [--no-pack] [--depth5 <recorder sealed root>]
  -> feedbook_v2's files; feedbook_<D>_gaps.tsv gains filled_by (depth5 | NONE) and rows_filled; the manifest gains module,
     module_sha16, feedbook_v2_sha16, depth5_root, depth5_files, gaps_depth5, gaps_none, rows_filled_book, rows_filled_quotes.
Refusals (exit 2, REFUSED: <why> on stderr, nothing written): --depth5 without a day=D folder; a depth5 hour file of D whose 14
columns or types differ; feedbook_v2.py not found; a feed hour of D not sealed. --depth5 absent: every book, quotes, coins and
pack byte equals feedbook_v2. Exit 0 done."""
from typing import Any
import argparse
import collections
import concurrent.futures
import csv
import datetime
import hashlib
import importlib.util
import json
import os
import re
import sys
import time

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

THIS = os.path.abspath(__file__)
with open(THIS, 'rb') as _f:
    MODULE_SHA16 = hashlib.sha256(_f.read()).hexdigest()[:16]
FEEDBOOK_V2 = os.path.join('TradingPlatform_repo', 'volat-agent', 'forensics', 'team', 'LAYERS', 'tools', 'feedbook_v1', 'feedbook_v2.py')
LCOLS = tuple(s + x for s in ('b', 'a') for x in ('_px_m', '_px_e', '_q_m', '_q_e'))
D5_COLS = ('symbol', 'U', 'u', 'T', 'E') + LCOLS + ('recv_wall_ns',)    # the 14 known columns (receipts/real_sample_schema.parquet)
D5_READ = ('u', 'T', 'E', 'recv_wall_ns') + LCOLS
HOUR_FILE = re.compile(r'hour=(\d\d)\.parquet')


class Refusal(Exception):
    """a run this tool will not make: REFUSED, exit 2, nothing written"""


def find_v2():
    """feedbook_v2.py, searched at run time: the sibling file when present (the release places it there), else FEEDBOOK_V2 under a
    folder above this file or above the working folder"""
    here = os.path.dirname(THIS)
    if os.path.isfile(os.path.join(here, 'feedbook_v2.py')):
        return os.path.join(here, 'feedbook_v2.py')   # pragma: no cover: only at release, beside feedbook_v2.py
    for start in (here, os.getcwd()):
        d = start
        while True:
            p = os.path.join(d, FEEDBOOK_V2)
            if os.path.isfile(p):
                return p
            if os.path.dirname(d) == d:   # pragma: no cover: the lab always holds feedbook_v2.py above src, so no test walks up to the root
                break   # pragma: no cover: reached only at the root of the disk, which no test walks to since the lab holds feedbook_v2.py above src
            d = os.path.dirname(d)
    raise Refusal('feedbook_v2.py not found beside %s nor at %s above it' % (THIS, FEEDBOOK_V2))   # pragma: no cover: the lab always holds feedbook_v2.py above src, so no test reaches the not-found refusal


def load_v2(path):
    """a fresh copy of feedbook_v2 for this run (its CoinBook is wrapped below, never its file)"""
    s = importlib.util.spec_from_file_location('feedbook_v2_for_v3', path)
    assert s is not None and s.loader is not None
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def d5_type_ok(name, t: Any):
    """the stored type of one of the 14 columns: symbol string; ids, times and recv_wall_ns int64; mantissa lists int64, exponent
    lists int8"""
    if name == 'symbol':
        return t.equals(pa.string())
    if name in LCOLS:
        want = pa.int8() if name.endswith('_e') else pa.int64()
        return pa.types.is_list(t) and t.value_type.equals(want)
    return t.equals(pa.int64())


def depth5_check(root, D):
    """{hour: path} of the depth5 hour files of day D; {} when day=D holds no depth5 folder. Refusal when root has no day=D folder
    or a depth5 hour file lacks one of the 14 columns or holds another type"""
    dd = os.path.join(root, 'day=%s' % D)
    if not os.path.isdir(dd):
        raise Refusal('depth5 root has no day=%s folder: %s' % (D, root))
    fd = os.path.join(dd, 'depth5')
    if not os.path.isdir(fd):
        return {}
    files = {}
    for name in sorted(os.listdir(fd)):
        m = HOUR_FILE.fullmatch(name)
        if m is None:
            continue
        p = os.path.join(fd, name)
        sc = pq.ParquetFile(p).schema_arrow
        bad = [c for c in D5_COLS if sc.get_field_index(c) < 0 or not d5_type_ok(c, sc.field(c).type)]
        if bad:
            raise Refusal('depth5 %s: columns differ (%s)' % (p, ','.join(bad)))
        files[int(m.group(1))] = p
    return files


D5_LIGHT = ('symbol', 'u', 'E', 'recv_wall_ns')


class Depth5Coin:
    """one coin's depth5 messages of each touched hour: the light columns (symbol, u, E, recv_wall_ns) read once per hour, the
    price and amount lists read later only from the row groups that hold a message inside a gap (speed: feedbook_v2 x 1.10)"""

    def __init__(self, V2: Any, sym, files, reads):
        self.V2 = V2; self.sym = sym; self.files = files; self.reads = reads; self.cache = {}; self.last = None

    def hour(self, H):
        """(pf, starts, rows, E, R, u) of the coin's messages in hour H (rows: their row numbers in the file), or None"""
        if H not in self.cache:
            p = self.files[H]; pf = pq.ParquetFile(p); md = pf.metadata
            starts = np.concatenate([[0], np.cumsum([md.row_group(g).num_rows for g in range(md.num_row_groups)])]).astype(np.int64)
            rgm = self.V2.rg_map(pf)
            groups = list(range(md.num_row_groups)) if rgm is None else rgm.get(self.sym, [])
            self.reads[p] = self.reads.get(p, 0); self.cache[H] = None
            if groups:
                tb = pf.read_row_groups(groups, columns=list(D5_LIGHT))
                rows = np.concatenate([np.arange(starts[g], starts[g + 1], dtype=np.int64) for g in groups])
                keep = np.asarray(pc.call_function('equal', [tb.column('symbol'), pa.scalar(self.sym)]).to_numpy(zero_copy_only=False), dtype=bool)
                if keep.any():
                    tk = tb.filter(pa.array(keep)); self.reads[p] += tk.num_rows
                    self.cache[H] = (pf, starts, rows[keep], tk.column('E').to_numpy(), tk.column('recv_wall_ns').to_numpy(),
                                     tk.column('u').to_numpy())
        return self.cache[H]

    def rows(self, H, sel):
        """{column: [values]} of D5_READ for the file rows sel (ascending), in that order, read by row group"""
        pf, starts = self.cache[H][0], self.cache[H][1]
        g = np.searchsorted(starts, sel, side='right') - 1; parts = []
        for gi in np.unique(g):
            key = (H, int(gi))
            if self.last is None or self.last[0] != key:
                self.last = (key, pf.read_row_groups([int(gi)], columns=list(D5_READ)))
            parts.append(self.last[1].take(pa.array(sel[g == gi] - starts[gi])))
        return pa.concat_tables(parts).to_pydict()


def side_texts(V2: Any, r, i, s):
    """['price,amount'] of one side of message i (best first), or None when its price and amount lists differ in length"""
    pm, pe, qm, qe = (r[s + x][i] for x in ('_px_m', '_px_e', '_q_m', '_q_e'))
    if not len(pm) == len(pe) == len(qm) == len(qe):
        return None
    return [(V2.dec(pm[j], pe[j]), V2.dec(qm[j], qe[j])) for j in range(len(pm))]


def row_text(V2: Any, a, b):
    """the book_snapshot_25 row text: asks and bids interleaved per level 0-24, a missing level ',' as feedbook_v2 writes it"""
    n = V2.DEPTH
    fa = [p + ',' + q for p, q in a[:n]] + [','] * (n - len(a[:n]))
    fb = [p + ',' + q for p, q in b[:n]] + [','] * (n - len(b[:n]))
    return ','.join(x + ',' + y for x, y in zip(fa, fb, strict=True))


def quote_text(a, b):
    """the quotes text in feedbook_v2's order: ask_amount, ask_price, bid_price, bid_amount ('' for a missing side)"""
    a1 = a[0] if a else ('', ''); b1 = b[0] if b else ('', '')
    return '%s,%s,%s,%s' % (a1[1], a1[0], b1[0], b1[1])


def engine_quote_text(eng: Any):
    """the text of the engine's last quotes row, or None before its first"""
    qv = eng.last_q
    if qv is None:
        return None
    sp, sq = eng.sp, eng.sq
    return '%s,%s,%s,%s' % ('' if qv[1] is None else sq[qv[1]], '' if qv[0] is None else sp[qv[0]],
                            '' if qv[2] is None else sp[qv[2]], '' if qv[3] is None else sq[qv[3]])


class Filler:
    """fills each gap stretch the engine closes from the coin's depth5 messages (one per coin; d5 None = no depth5 for this run)"""

    def __init__(self, V2: Any, d5, d0, tot):
        self.V2 = V2; self.d5 = d5; self.d0 = d0; self.tot = tot

    def in_gap(self, h, frm, to):
        """the indices of an hour's messages inside [frm, to) by E x 1000 and received in the day"""
        E, R = h[3], h[4]
        t = E * 1000; lo = self.d0 * 1000; hi = (self.d0 + self.V2.DAY) * 1000
        return np.nonzero((t >= frm) & (t < to) & (R >= lo) & (R < hi))[0]

    def fill(self, eng: Any, g):
        g['filled'] = 0
        frm, to = g['frm'], g['to']
        if self.d5 is None or to <= frm:
            return
        V2 = self.V2; HOUR = V2.HOUR
        first = max(0, (frm - self.d0) // HOUR - 1); last = min(23, (to - 1 - self.d0) // HOUR + 1)
        found = []
        for H in range(first, last + 1):
            h = self.d5.hour(H) if H in self.d5.files else None
            if h is None:
                continue
            idx = self.in_gap(h, frm, to)
            if idx.size:
                r = self.d5.rows(H, h[2][idx])
                found += [(r['recv_wall_ns'][k], r['u'][k], r, k) for k in range(len(idx))]
        found.sort(key=lambda x: (x[0], x[1]))
        lb = eng.last_text; lq = engine_quote_text(eng); sink = eng.sink
        for R, _, r, k in found:
            a = side_texts(V2, r, k, 'a'); b = side_texts(V2, r, k, 'b')
            if a is None or b is None:
                self.tot['depth5_rows_unequal'] += 1
                continue
            t = r['E'][k] * 1000; loc = R // 1000; text = row_text(V2, a, b); q = quote_text(a, b)
            if text != lb:
                sink.book(t, loc, r['T'][k], text); lb = text; g['filled'] += 1
            if q != lq:
                sink.quote(t, loc, r['T'][k], q); lq = q; self.tot['rows_filled_quotes'] += 1
        self.tot['rows_filled_book'] += g['filled']


def attach(V2: Any, ctx):
    """V2's run_coin makes its engine through V2.CoinBook: each engine gets a gap close that runs feedbook_v2's own and then fills
    the new gap. ctx['filler'] is the current coin's Filler"""
    base = V2.CoinBook

    def engine(symbol, snaps, kp, kq, d0, sink):
        eng = base(symbol, snaps, kp, kq, d0, sink); own = eng._gap_close; filler = ctx['filler']

        def gap_close(to_us):
            n = len(eng.gaps); own(to_us)
            if len(eng.gaps) > n:
                filler.fill(eng, eng.gaps[-1])
        eng._gap_close = gap_close
        return eng
    vars(V2)['CoinBook'] = engine


def utc(x):
    return datetime.datetime.fromtimestamp(x / 1_000_000, datetime.timezone.utc).strftime('%H:%M:%S.%f')[:-3]


def plan_hours(V2: Any, feed, D, warm):
    """feedbook_v2's plan: [(depth part, snapshot part, emit)] with D-1 hour 23 to warm; Refusal when an hour of D is not sealed"""
    FC = V2.FC; plan = []

    def part(d, stream, H):
        f = FC.hour_files(feed, d, stream, H)
        if not f or not f[0].endswith('hour=%02d.parquet' % H):
            return None
        if len(f) > 1:
            print('NOTE LATE PARTS NOT IN THE BOOK %s %s hour %02d: %d late parts' % (d, stream, H, len(f) - 1), flush=True)
        rel, size, sha = FC.part_info(feed, f[0])
        return f[0], rel, size, sha
    if warm:
        P = V2.prev_day(D); w = (part(P, 'depth', 23), part(P, 'depthSnapshot', 23))
        if w[0] and w[1]:
            plan.append((w[0], w[1], False))
    for H in range(24):
        w = (part(D, 'depth', H), part(D, 'depthSnapshot', H))
        if not (w[0] and w[1]):
            raise Refusal('feed hour %s %02d is not sealed (depth and depthSnapshot, in the MANIFEST)' % (D, H))
        plan.append((w[0], w[1], True))
    return plan


def write_gaps(w, V2: Any, sym, gaps, d0):
    """feedbook_v2's gaps rows of one coin, plus filled_by and rows_filled"""
    for g in gaps:
        hrs = sorted(set(range((g['frm'] - d0) // V2.HOUR, (max(g['to'] - 1, g['frm']) - d0) // V2.HOUR + 1)))
        n = g.get('filled', 0)
        w.writerow([sym, g['kind'], '%d' % g['frm'], '%d' % g['to'], utc(g['frm']), utc(g['to']), '%.3f' % ((g['to'] - g['frm']) / V2.US),
                    '%d' % g['dropped'], ','.join('%02d' % h for h in hrs), 'depth5' if n > 0 else 'NONE', '%d' % n])


def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('D'); ap.add_argument('--feed', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--home-code', required=True); ap.add_argument('--coins', default=None); ap.add_argument('--no-warm', action='store_true')
    ap.add_argument('--side', action='store_true'); ap.add_argument('--no-pack', action='store_true')
    ap.add_argument('--depth5', default=None); ap.add_argument('--quote', required=True); a = ap.parse_args(argv)
    T0 = time.time(); D = a.D
    try:
        v2path = find_v2(); V2 = load_v2(v2path)
        files = depth5_check(a.depth5, D) if a.depth5 else {}
        plan = plan_hours(V2, a.feed, D, not a.no_warm)
    except Refusal as e:
        print('REFUSED: %s' % e, file=sys.stderr)
        return 2
    RB, shab = V2.load_module(a.home_code, 'prod_reader_book_snapshot_25_v1'); RQ, shaq = V2.load_module(a.home_code, 'prod_reader_quotes_v2')
    d0 = RB.d0_us(D)
    snaps_raw = V2.read_snaps([s[0] for _, s, _ in plan])
    hours = []
    for dp, _, emit in plan:
        pf = pq.ParquetFile(dp[0]); hours.append((dp[0], pf, V2.rg_map(pf), emit))
    syms = sorted(set(s for _, pf, m, e in hours if e for s in (m or {})) | set(snaps_raw))
    if a.coins:
        want = set(c + a.quote for c in a.coins.split(',')); syms = [s for s in syms if s in want]
    syms = [s for s in syms if s.endswith(a.quote)]
    os.makedirs(os.path.join(a.out, 'csv'), exist_ok=True)
    reads = {}; fills = collections.Counter()
    pool = concurrent.futures.ThreadPoolExecutor(max_workers=1)   # the depth5 files' sha16 beside the build (hashlib frees the GIL)
    shas = {p: pool.submit(V2.sha16_file, p) for p in files.values()}
    with open(os.path.join(a.out, 'feedbook_%s_gaps.tsv' % D), 'x', newline='') as gf, open(os.path.join(a.out, 'feedbook_%s_coins.tsv' % D), 'x') as cf:
        n_ref, tot = build_coins(V2, a, syms, (hours, snaps_raw, d0, RB, RQ), files, (gf, cf), (reads, fills))
    man = dict(tool=os.path.basename(THIS), tool_sha16=MODULE_SHA16, book_reader_sha16=shab, quotes_reader_sha16=shaq, day=D,
               warm=not plan[0][2], feed=[[dp[1], dp[2], dp[3], sp[1], sp[2], sp[3], e] for dp, sp, e in plan], coins=syms,
               module=THIS, module_sha16=MODULE_SHA16, feedbook_v2=v2path, feedbook_v2_sha16=V2.MODULE_SHA16, depth5_root=a.depth5,
               depth5_files=[[p, shas[p].result(), reads[p]] for p in sorted(reads)], gaps_depth5=fills['gaps_depth5'],
               gaps_none=fills['gaps_none'], rows_filled_book=fills['rows_filled_book'], rows_filled_quotes=fills['rows_filled_quotes'],
               depth5_rows_unequal=fills['depth5_rows_unequal'])
    pool.shutdown()
    with open(os.path.join(a.out, 'feedbook_%s_manifest.json' % D), 'x') as f:
        json.dump(man, f, indent=1, sort_keys=True)
    print('FEEDBOOK %s: coins %d refused %d, msgs %d book_rows %d quote_rows %d | read %.0f loop %.0f pack_book %.0f pack_quotes %.0f | depth5 gaps %d rows %d | total %.1f s' % (
        D, len(syms) - n_ref, n_ref, tot['msgs'], tot['book_rows'], tot['quote_rows'], tot['s_read'], tot['s_loop'], tot['s_pack_book'],
        tot['s_pack_quotes'], fills['gaps_depth5'], fills['rows_filled_book'], time.time() - T0))
    return 0


def build_coins(V2: Any, a, syms, day, files, out, counts):
    """every coin through feedbook_v2's run_coin with the filler attached; writes the coins and gaps rows; returns (refused, totals)"""
    hours, snaps_raw, d0, RB, RQ = day; gf, cf = out; reads, fills = counts; D = a.D
    ctx: dict[str, Any] = {}; attach(V2, ctx); tot = collections.Counter()
    gw = csv.writer(gf, delimiter='\t', lineterminator='\n')
    gw.writerow(['symbol', 'kind', 'from_us', 'to_us', 'from_utc', 'to_utc', 'seconds', 'msgs_dropped', 'hours', 'filled_by', 'rows_filled'])
    cf.write('symbol\tstate\t' + '\t'.join(V2.STAT_COLS) + '\tbook_pp\tbook_qp\tquotes_pp\tquotes_qp\tunequal_L\n')
    n_ref = 0
    for sym in syms:
        ctx['filler'] = Filler(V2, Depth5Coin(V2, sym, files, reads) if files else None, d0, fills)
        try:
            st, gaps = V2.run_coin(sym, D, hours, snaps_raw, d0, RB, RQ, a.out, a.side, pack=not a.no_pack)
        except V2.Refused as e:   # pragma: no cover: feedbook_v2's own coin refusal (scale, pack there), passed on as it writes it
            n_ref += 1; cf.write('%s\tREFUSED: %s\n' % (sym, e)); cf.flush(); print('REFUSED', sym, e); continue
        if a.no_pack:
            pk = ['-'] * 4
        else:   # pragma: no cover: packs need the real L0 readers' build_pack; the tests' stand-in home has none (--no-pack)
            mb = RB._read_meta(st['pack_book']); mq = RQ._meta_of(st['pack_quotes']); pk = [str(mb['pp']), str(mb['qp']), str(mq['pp']), str(mq['qp'])]
        cf.write('%s\tBUILT\t%s\t%s\t%s\n' % (sym, '\t'.join(str(st.get(k, 0)) for k in V2.STAT_COLS), '\t'.join(pk), ','.join(str(x) for x in st['unequal'])))
        write_gaps(gw, V2, sym, gaps, d0)
        for g in gaps:
            fills['gaps_depth5' if g.get('filled', 0) > 0 else 'gaps_none'] += 1
        cf.flush(); gf.flush()
        for k in V2.STAT_COLS:
            if isinstance(st.get(k), (int, float)):
                tot[k] += st[k]
        print('COIN %s msgs %d book_rows %d quote_rows %d gaps %d (%.0f s) breaks %d snap eq/uneq %d/%d crossed %d | read %.1f loop %.1f pack_book %.1f pack_quotes %.1f s' % (
            sym, st.get('msgs', 0), st.get('book_rows', 0), st.get('quote_rows', 0), len(gaps), sum((g['to'] - g['frm']) / V2.US for g in gaps),
            st.get('breaks', 0), st.get('snap_equal', 0), st.get('snap_unequal', 0), st.get('crossed', 0), st['s_read'], st['s_loop'],
            st['s_pack_book'], st['s_pack_quotes']), flush=True)
    return n_ref, tot


if __name__ == '__main__':   # pragma: no cover: the tests call main in-process
    sys.exit(main(sys.argv[1:]))
