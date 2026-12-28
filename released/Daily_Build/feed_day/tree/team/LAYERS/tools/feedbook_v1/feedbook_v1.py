#!/usr/bin/env python3
"""feedbook_v1.py (LAYERS, 27 Oct 2026; the owner: the daily build reads OUR feed, not Seller). TEST.
THE BOOK FROM OUR FEED: for day D and every coin, the order book is rebuilt from the feed's Binance diff depth stream
(sealed/day=D/depth/hour=HH.parquet) and its REST snapshots (sealed/day=D/depthSnapshot/hour=HH.parquet), message by message in
arrival order (arrival_seq), with Binance's rule: start from a snapshot (lastUpdateId L); drop updates with u < L; the first applied
update has U <= L <= u; then every update's pu must be the u of the update before (else the book is broken: a GAP until the next
snapshot that can start it again); a level with quantity 0 is removed. An update with u at or below the book's u is old (a repeat) and
is dropped. Two outputs, each written by THE HOME READER'S OWN CODE (never copied): the rows are written as the Seller CSV text the
reader parses (a gzip file in <out>/csv named as the reader's path_of names it), then the reader's own build_pack makes the pack:
  book_snapshot_25 (prod_reader_book_snapshot_25_v1): a row each time one of the top 25 levels of either side changes (a level added,
    removed or its amount changed at or above the 25th level as it stood before the message);
  quotes (prod_reader_quotes_v2): a row each time the best bid or best ask (price or amount) changes.
timestamp = the message's E (ms) x 1000 (both readers' specs: Q-N7 / Q-N2, E of the depth update); local_timestamp =
recv_wall_ns // 1000. A change at or above the 25th level always changes the top 25 (a row); the first row of the day and the first
row after a gap are written when the top differs from the last row written.
GAPS (no row is made there; named in <out>/feedbook_<D>_gaps.tsv): the time before the day's book could start from a snapshot
(kind start) and every pu chain break until the next usable snapshot (kind break). WARM: when day D-1's last sealed hour (23) is there,
the book starts from its snapshot and its updates (no rows written for D-1), so day D need not wait for its own first snapshot.
CHECK: every later snapshot met while the book is whole is compared with the book on the top 25 levels of each side that the message
around it did not touch (snap_equal / snap_unequal in <out>/feedbook_<D>_coins.tsv).
Prices and amounts are exact integers at the coin's decimal scale (the finest exponent of its snapshots); a value finer than that, a
negative or a too large value REFUSES the coin (named, no pack).
  python3 -B feedbook_v1.py <D> --feed <feed_v2 root> --out <new folder> --home-code <L0 home code dir> [--coins BTC,ETH] [--no-warm] [--side]
  -> <out>/packs/book_snapshot_25_v1/<BASE>/<D>.npz, <out>/packs/quotes_v2/<SYMBOL>/<D>.npz, <out>/csv/*.csv.gz (the packs' sources),
     <out>/feedbook_<D>_gaps.tsv, <out>/feedbook_<D>_coins.tsv, <out>/feedbook_<D>_manifest.json, [<out>/side/<SYMBOL>_<D>.npz: E and T]"""
import argparse, bisect, collections, datetime, gzip, hashlib, importlib.util, json, os, sys, time
import numpy as np

THIS = os.path.abspath(__file__)
MODULE_SHA16 = hashlib.sha256(open(THIS, 'rb').read()).hexdigest()[:16]
EXCHANGE = 'binance-futures'; DEPTH = 25; US = 1_000_000; HOUR = 3600 * US; DAY = 24 * HOUR


def day_len():
    """the day's length in us: DAY, or the part day's NH hours (--upto): rows received at or after D + NH h are not D's yet"""
    return DAY if NH == 24 else NH * HOUR
SIDES = ('b', 'a')
LCOLS = tuple(s + x for s in SIDES for x in ('_px_m', '_px_e', '_q_m', '_q_e'))
MCOLS = ('U', 'u', 'pu', 'T', 'E', 'recv_wall_ns', 'arrival_seq') + LCOLS
SCOLS = ('symbol', 'lastUpdateId', 'E', 'T', 'recv_wall_ns') + LCOLS
FLUSH = 20000


class Refused(Exception):
    """a coin (or a day) this tool will not build: named, never guessed"""


def sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def load_module(code, name):
    """a home reader module, loaded from its file (its own sha16 goes into its packs)"""
    p = os.path.join(code, name + '.py')
    if code not in sys.path:
        sys.path.insert(0, code)
    s = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m, sha16_file(p)


def dec(v, k):
    """the decimal text of v x 10^k (v an int >= 0)"""
    if k >= 0:
        return str(v * 10 ** k)
    q, r = divmod(v, 10 ** -k)
    return str(q) if r == 0 else '%d.%s' % (q, ('%0*d' % (-k, r)).rstrip('0'))


class Text(dict):
    """value -> its decimal text at exponent k, made once"""
    def __init__(self, k):
        dict.__init__(self); self.k = k

    def __missing__(self, v):
        s = dec(v, self.k); self[v] = s
        return s


def scale(m, e, k, what):
    """mantissas m x 10^e as exact integers at 10^k (k <= every e)"""
    m = np.asarray(m, np.int64); e = np.asarray(e, np.int64)
    if m.size == 0:
        return m
    if int(e.min()) < k:                                                                              # M:scale
        raise Refused('%s: a value at 10^%d, finer than the scale 10^%d' % (what, int(e.min()), k))
    if (m < 0).any():
        raise Refused('%s: a value below 0' % what)
    d = e - k
    if float((m.astype(np.float64) * np.power(10.0, d)).max()) >= 2.0 ** 62:
        raise Refused('%s: a value too large for int64 at 10^%d' % (what, k))
    return m * np.power(10, d).astype(np.int64)


class ListSink:
    """rows kept in lists (the tests)"""
    def __init__(self):
        self.books = []; self.quotes = []

    def book(self, t, a, T, text):
        self.books.append((t, a, T, text))

    def quote(self, t, a, T, text):
        self.quotes.append((t, a, T, text))


class CoinBook:
    """one coin's book through the day. snaps: [{L, E, bp, bq, ap, aq}] (ints at the coin's scales). feed() takes the messages of one
    hour in arrival order: U, u, pu, E, T, R (lists) and per side the level offsets and the scaled prices and amounts"""

    def __init__(self, symbol, snaps, kp, kq, d0, sink):
        self.sym = symbol; self.snaps = sorted(snaps, key=lambda s: s['L']); self.SL = [s['L'] for s in self.snaps]
        self.sp = Text(kp); self.sq = Text(kq); self.d0 = d0; self.sink = sink
        self.bd = {}; self.bs = []; self.ad = {}; self.as_ = []
        self.sync = False; self.cur_u = -1; self.need = -1; self.jt = 0; self.jc = 0
        self.gap = dict(kind='start', frm=None, dropped=0); self.gaps = []
        self.last_text = None; self.last_q = None; self.fa = None; self.fb = None
        self.st = collections.Counter(); self.unequal = []

    # ---- the book
    def _load(self, s):
        self.bd = {p: q for p, q in zip(s['bp'], s['bq']) if q > 0}; self.bs = sorted(self.bd)
        self.ad = {p: q for p, q in zip(s['ap'], s['aq']) if q > 0}; self.as_ = sorted(self.ad)
        self.fa = self.fb = None

    def _try_sync(self, U, u):
        """True when the snapshot the book waits for starts it at this update (the book is then that snapshot)"""
        while self.jt < len(self.SL):
            L = self.SL[self.jt]
            if L < self.need:
                self.jt += 1; continue
            if u < L:                                                                                 # M:stale
                self.st['stale'] += 1
                return False
            if U <= L:                                                                                # M:first_update
                self._load(self.snaps[self.jt]); self.sync = True; self.st['syncs'] += 1
                self.jt += 1; self.jc = max(self.jc, self.jt)
                return True
            self.st['snap_refused'] += 1; self.jt += 1                                                # updates between L and U missing
        self.st['no_snapshot_left'] += 1
        return False

    def _agrees(self, s, tb, ta):
        """the snapshot and the book agree on the top 25 levels of each side, leaving out the prices the message touched"""
        for sp, sq, d, srt, touched, bid in ((s['bp'], s['bq'], self.bd, self.bs, tb, True), (s['ap'], s['aq'], self.ad, self.as_, ta, False)):
            lv = sorted(((p, q) for p, q in zip(sp, sq) if q > 0), reverse=bid)[:DEPTH]
            if not lv:
                continue
            for p, q in lv:
                if p not in touched and d.get(p) != q:
                    return False
            edge = lv[-1][0]; sd = dict(lv)
            mine = srt[-DEPTH:] if bid else srt[:DEPTH]
            for p in mine:
                if p not in touched and ((p >= edge) if bid else (p <= edge)) and sd.get(p) != d[p]:
                    return False
        return True

    def _check(self, U, u, tb, ta):
        while self.jc < len(self.SL) and self.SL[self.jc] <= u:
            L = self.SL[self.jc]; self.jc += 1
            if L < self.cur_u:
                self.st['snap_behind'] += 1; continue
            ok = self._agrees(self.snaps[self.jc - 1], tb if L >= U else (), ta if L >= U else ())
            self.st['snap_equal' if ok else 'snap_unequal'] += 1
            if not ok and len(self.unequal) < 5:
                self.unequal.append(L)

    def _gap_close(self, to_us):
        g = self.gap; self.gap = None
        frm = self.d0 if g['frm'] is None else max(g['frm'], self.d0); to = min(to_us, self.d0 + day_len())
        if to > self.d0 and to > frm:
            self.gaps.append(dict(kind=g['kind'], frm=frm, to=to, dropped=g['dropped']))
        elif to > self.d0 and g['dropped']:
            self.gaps.append(dict(kind=g['kind'], frm=frm, to=frm, dropped=g['dropped']))

    def feed(self, c, emit):
        U, u, pu, E, T, R = c['U'], c['u'], c['pu'], c['E'], c['T'], c['R']
        bo, BP, BQ, ao, AP, AQ = c['bo'], c['bp'], c['bq'], c['ao'], c['ap'], c['aq']
        bd, ad = self.bd, self.ad; st = self.st; ins = bisect.insort; bl = bisect.bisect_left; SL = self.SL; nS = len(SL)
        st['msgs'] += len(U); applied = 0; lo = self.d0 * 1000; hi = (self.d0 + day_len()) * 1000             # LAYERS 27 Oct: rows by ARRIVAL (a Seller day file)
        for k in range(len(U)):
            Uk = U[k]; uk = u[k]
            if self.sync:
                if uk <= self.cur_u:                                                                  # M:old
                    st['old'] += 1; continue
                if pu[k] != self.cur_u:                                                               # M:pu_chain
                    st['breaks'] += 1; self.sync = False; self.need = pu[k]
                    self.jt = bisect.bisect_left(self.SL, pu[k]); self.gap = dict(kind='break', frm=E[k] * 1000, dropped=0)
                elif self.jc < nS and SL[self.jc] <= uk:
                    self._check(Uk, uk, set(BP[bo[k]:bo[k + 1]]), set(AP[ao[k]:ao[k + 1]]))
            forced = False
            if not self.sync:
                if not self._try_sync(Uk, uk):
                    if emit:
                        self.gap['dropped'] += 1
                    continue
                self._gap_close(E[k] * 1000); forced = True
                bd, ad = self.bd, self.ad
            bs, as_ = self.bs, self.as_
            # bids: a change counts for the top 25 when its price is at or above the 25th bid before the message
            thr = bs[-DEPTH] if len(bs) >= DEPTH else -1; bch = False
            for j in range(bo[k], bo[k + 1]):
                p = BP[j]; q = BQ[j]; old = bd.get(p)
                if q == 0:                                                                            # M:zero_removes
                    if old is not None:
                        del bd[p]; del bs[bl(bs, p)]
                        if p >= thr:
                            bch = True
                elif old is None:
                    bd[p] = q; ins(bs, p)
                    if p >= thr:                                                                      # M:top_only
                        bch = True
                elif old != q:
                    bd[p] = q
                    if p >= thr:                                                                      # M:thr_edge
                        bch = True
            thr = as_[DEPTH - 1] if len(as_) >= DEPTH else 1 << 62; ach = False
            for j in range(ao[k], ao[k + 1]):
                p = AP[j]; q = AQ[j]; old = ad.get(p)
                if q == 0:
                    if old is not None:
                        del ad[p]; del as_[bl(as_, p)]
                        if p <= thr:
                            ach = True
                elif old is None:
                    ad[p] = q; ins(as_, p)
                    if p <= thr:
                        ach = True
                elif old != q:
                    ad[p] = q
                    if p <= thr:
                        ach = True
            self.cur_u = uk
            if not (lo <= R[k] < hi):                                                              # M:arrival_day (D-1's late messages are D's rows; D's received after D are not)
                if bch:
                    self.fb = None
                if ach:
                    self.fa = None
                continue
            applied += 1
            if bs and as_ and bs[-1] >= as_[0]:
                st['crossed'] += 1
            if bch or ach or forced or self.last_text is None:
                t = E[k] * 1000; a = R[k] // 1000
                sp, sq = self.sp, self.sq
                if bch or self.fb is None:
                    top = bs[-DEPTH:]; top.reverse()
                    self.fb = [sp[p] + ',' + sq[bd[p]] for p in top] + [','] * (DEPTH - len(top))
                if ach or self.fa is None:
                    top = as_[:DEPTH]
                    self.fa = [sp[p] + ',' + sq[ad[p]] for p in top] + [','] * (DEPTH - len(top))
                text = ','.join([x + ',' + y for x, y in zip(self.fa, self.fb)])
                if bch or ach or text != self.last_text:                                              # M:same_row
                    self.sink.book(t, a, T[k], text); self.last_text = text; st['book_rows'] += 1
                    if t < self.d0 or t >= self.d0 + day_len():
                        st['out_of_day'] += 1
                qv = (as_[0] if as_ else None, ad[as_[0]] if as_ else None, bs[-1] if bs else None, bd[bs[-1]] if bs else None)
                if qv != self.last_q:                                                                 # the best lies in the top 25
                    self.last_q = qv
                    self.sink.quote(t, a, T[k], '%s,%s,%s,%s' % ('' if qv[1] is None else sq[qv[1]], '' if qv[0] is None else sp[qv[0]],
                                                                '' if qv[2] is None else sp[qv[2]], '' if qv[3] is None else sq[qv[3]]))
                    st['quote_rows'] += 1
        st['applied'] += applied

    def finish(self):
        if self.gap is not None:
            self._gap_close(self.d0 + day_len())


# ---- the feed
def sealed(feed, D, stream, H):
    """(path, rel, size, sha16 of the MANIFEST) of a sealed hour, None when it is not sealed"""
    mp = os.path.join(feed, 'sealed', 'day=%s' % D, 'MANIFEST.tsv'); rel = 'day=%s/%s/hour=%02d.parquet' % (D, stream, H)
    p = os.path.join(feed, 'sealed', rel)
    if not os.path.exists(mp) or not os.path.exists(p):
        return None
    for l in open(mp).read().splitlines()[1:]:
        c = l.split('\t')
        if c[0] == stream and c[3] == rel:
            return p, rel, os.path.getsize(p), c[4]
    return None


def prev_day(D):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) - datetime.timedelta(days=1)).strftime('%Y%m%d')


def rg_map(pf):
    """symbol -> its row groups (the feed writes one symbol per row group); None when a row group holds more than one"""
    md = pf.metadata; si = pf.schema_arrow.get_field_index('symbol'); m = {}
    for g in range(md.num_row_groups):
        s = md.row_group(g).column(si).statistics
        if s is None or not s.has_min_max or s.min != s.max:
            return None
        m.setdefault(s.min, []).append(g)
    return m


def read_coin(path, pf, rgm, symbol, cols):
    import pyarrow.parquet as pq
    if rgm is None:
        return pq.read_table(path, columns=list(cols), filters=[('symbol', '=', symbol)])
    g = rgm.get(symbol)
    return pf.read_row_groups(g, columns=list(cols)) if g else None


def levels(tb, s, kp, kq, what):
    """(offsets, prices, amounts) of one side: lists, the values exact at the coin's scales"""
    import pyarrow.compute as pc
    ln = [pc.list_value_length(tb.column(s + x)).fill_null(0).to_numpy() for x in ('_px_m', '_px_e', '_q_m', '_q_e')]
    if any((x != ln[0]).any() for x in ln[1:]):
        raise Refused('%s: a level with a price and no amount (list lengths differ)' % what)
    f = {x: pc.list_flatten(tb.column(s + x)).to_numpy() for x in ('_px_m', '_px_e', '_q_m', '_q_e')}
    off = np.concatenate([[0], np.cumsum(ln[0])]).astype(np.int64)
    return off.tolist(), scale(f['_px_m'], f['_px_e'], kp, what).tolist(), scale(f['_q_m'], f['_q_e'], kq, what).tolist()


def chunk_of(tb, kp, kq, what):
    import pyarrow as pa
    o = np.lexsort((tb.column('arrival_seq').to_numpy(), tb.column('recv_wall_ns').to_numpy())); tb = tb.take(pa.array(o))   # LAYERS 27 Oct: receipt time first (arrival_seq restarts with the recorder)
    c = {k: tb.column(n).to_numpy().tolist() for k, n in (('U', 'U'), ('u', 'u'), ('pu', 'pu'), ('E', 'E'), ('T', 'T'), ('R', 'recv_wall_ns'))}
    c['bo'], c['bp'], c['bq'] = levels(tb, 'b', kp, kq, what); c['ao'], c['ap'], c['aq'] = levels(tb, 'a', kp, kq, what)
    return c


def read_snaps(paths):
    """symbol -> [snapshot rows as python values] from every snapshot hour"""
    import pyarrow.parquet as pq
    out = {}
    for p in paths:
        d = pq.read_table(p, columns=list(SCOLS)).to_pydict()
        for i, s in enumerate(d['symbol']):
            out.setdefault(s, []).append({k: d[k][i] for k in SCOLS})
    return out


def coin_snaps(raw, what):
    """the coin's scales (the finest exponents of its snapshots) and its snapshots at those scales"""
    ep = [e for r in raw for s in SIDES for e in r[s + '_px_e']]; eq = [e for r in raw for s in SIDES for e in r[s + '_q_e']]
    kp = min(ep) if ep else 0; kq = min(eq) if eq else 0; out = []
    for r in raw:
        if len(r['b_px_m']) != len(r['b_q_m']) or len(r['a_px_m']) != len(r['a_q_m']):
            raise Refused('%s: a snapshot level with a price and no amount' % what)
        out.append(dict(L=r['lastUpdateId'], E=r['E'], bp=scale(r['b_px_m'], r['b_px_e'], kp, what).tolist(),
                        bq=scale(r['b_q_m'], r['b_q_e'], kq, what).tolist(), ap=scale(r['a_px_m'], r['a_px_e'], kp, what).tolist(),
                        aq=scale(r['a_q_m'], r['a_q_e'], kq, what).tolist()))
    return kp, kq, out


class GzSink:
    """rows as the Seller CSV text the readers parse, gzip level 1, written once ('x': never over a file)"""
    def __init__(self, bpath, qpath, symbol, header_b, header_q, side):
        self.pre = '%s,%s,' % (EXCHANGE, symbol)
        self.fb = gzip.GzipFile(fileobj=open(bpath, 'xb'), mode='wb', compresslevel=1, mtime=0)
        self.fq = gzip.GzipFile(fileobj=open(qpath, 'xb'), mode='wb', compresslevel=1, mtime=0)
        self.fb.write((header_b + '\n').encode()); self.fq.write((header_q + '\n').encode())
        self.bb = []; self.bq = []; self.side = side; self.bt = []; self.qt = []

    def book(self, t, a, T, text):
        self.bb.append('%s%d,%d,%s' % (self.pre, t, a, text))
        if self.side:
            self.bt.append((t, T))
        if len(self.bb) >= FLUSH:
            self.fb.write(('\n'.join(self.bb) + '\n').encode()); self.bb = []

    def quote(self, t, a, T, text):
        self.bq.append('%s%d,%d,%s' % (self.pre, t, a, text))
        if self.side:
            self.qt.append((t, T))
        if len(self.bq) >= FLUSH:
            self.fq.write(('\n'.join(self.bq) + '\n').encode()); self.bq = []

    def close(self):
        for f, b in ((self.fb, self.bb), (self.fq, self.bq)):
            if b:
                f.write(('\n'.join(b) + '\n').encode())
            raw = f.fileobj; f.close(); raw.close()
        self.bb = self.bq = None


def run_coin(sym, D, hours, snaps_raw, d0, RB, RQ, out, side):
    """one coin: the book through the hours, the two CSV sources, the two packs; returns (stats, gaps)"""
    t0 = time.time(); base = sym[:-4]; csv = os.path.join(out, 'csv')
    kp, kq, snaps = coin_snaps(snaps_raw.get(sym, []), sym)
    bpath = RB.path_of(csv, base, D); qpath = RQ.path_of(csv, sym, D)
    sink = GzSink(bpath, qpath, sym, ','.join(RB.HEADER), RQ.HEADER, side)
    eng = CoinBook(sym, snaps, kp, kq, d0, sink); s_read = 0.0
    try:
        for path, pf, rgm, emit in hours:
            ta = time.time(); tb = read_coin(path, pf, rgm, sym, MCOLS)
            if tb is None or tb.num_rows == 0:
                continue
            c = chunk_of(tb, kp, kq, sym); del tb; s_read += time.time() - ta
            eng.feed(c, emit); del c
        eng.finish()
    finally:
        sink.close()
    t1 = time.time()
    ob = os.path.join(out, 'packs', 'book_snapshot_25_v1'); oq = os.path.join(out, 'packs', RQ.PACK_DIR)
    if os.path.exists(os.path.join(oq, sym, '%s.npz' % D)) or os.path.exists(os.path.join(ob, base, '%s.npz' % D)):
        raise Refused('%s: a pack is already there (never written over)' % sym)
    pb = RB.build_pack(base, D, store=csv, packs=ob); t2 = time.time()
    pq_ = RQ.build_pack(sym, D, store=csv, packs=oq); t3 = time.time()
    if side:
        os.makedirs(os.path.join(out, 'side'), exist_ok=True)
        with open(os.path.join(out, 'side', '%s_%s.npz' % (sym, D)), 'xb') as f:
            np.savez(f, book=np.array(sink.bt, np.int64).reshape(-1, 2), quotes=np.array(sink.qt, np.int64).reshape(-1, 2))
    st = dict(eng.st); st.update(snaps=len(snaps), kp=kp, kq=kq, s_read=round(s_read, 2), s_loop=round(t1 - t0 - s_read, 2),
                                  s_pack_book=round(t2 - t1, 2), s_pack_quotes=round(t3 - t2, 2),
                                  csv_book_mb=round(os.path.getsize(bpath) / 1e6, 1), csv_quotes_mb=round(os.path.getsize(qpath) / 1e6, 1),
                                  pack_book=pb, pack_quotes=pq_, unequal=eng.unequal)
    return st, eng.gaps


STAT_COLS = ('msgs', 'applied', 'stale', 'old', 'breaks', 'syncs', 'snap_refused', 'no_snapshot_left', 'snaps', 'snap_equal',
             'snap_unequal', 'snap_behind', 'crossed', 'book_rows', 'quote_rows', 'out_of_day', 'kp', 'kq', 's_read', 's_loop',
             's_pack_book', 's_pack_quotes', 'csv_book_mb', 'csv_quotes_mb')


NH = 24   # part day (--upto HH): hours 00..HH-1 only


def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('D'); ap.add_argument('--feed', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--home-code', required=True); ap.add_argument('--coins', default=None); ap.add_argument('--no-warm', action='store_true')
    ap.add_argument('--side', action='store_true'); ap.add_argument('--upto', type=int); a = ap.parse_args(argv)
    global NH
    if a.upto is not None:
        if not 1 <= a.upto <= 23:
            raise SystemExit('REFUSED: --upto must be 1..23')
        NH = a.upto
    import pyarrow.parquet as pq
    T0 = time.time(); D = a.D
    RB, shab = load_module(a.home_code, 'prod_reader_book_snapshot_25_v1'); RQ, shaq = load_module(a.home_code, 'prod_reader_quotes_v2')
    d0 = RB.d0_us(D); plan = []
    if not a.no_warm:
        P = prev_day(D); w = (sealed(a.feed, P, 'depth', 23), sealed(a.feed, P, 'depthSnapshot', 23))
        if w[0] and w[1]:
            plan.append((w[0], w[1], False))
    for H in range(NH):
        w = (sealed(a.feed, D, 'depth', H), sealed(a.feed, D, 'depthSnapshot', H))
        if not (w[0] and w[1]):
            raise SystemExit('REFUSED: feed hour %s %02d is not sealed (depth and depthSnapshot, in the MANIFEST)' % (D, H))
        plan.append((w[0], w[1], True))
    snaps_raw = read_snaps([s[0] for _, s, _ in plan])
    hours = []
    for dp, _, emit in plan:
        pf = pq.ParquetFile(dp[0]); hours.append((dp[0], pf, rg_map(pf), emit))
    syms = sorted(set(s for _, pf, m, e in hours if e for s in (m or {})) | set(snaps_raw))
    if a.coins:
        want = set(c + 'USDT' for c in a.coins.split(',')); syms = [s for s in syms if s in want]
    syms = [s for s in syms if s.endswith('USDT')]
    os.makedirs(os.path.join(a.out, 'csv'), exist_ok=True)
    man = dict(tool=os.path.basename(THIS), tool_sha16=MODULE_SHA16, book_reader_sha16=shab, quotes_reader_sha16=shaq, day=D,
               warm=not plan[0][2], feed=[[dp[1], dp[2], dp[3], sp[1], sp[2], sp[3], e] for dp, sp, e in plan], coins=syms)
    with open(os.path.join(a.out, 'feedbook_%s_manifest.json' % D), 'x') as f:
        json.dump(man, f, indent=1, sort_keys=True)
    gf = open(os.path.join(a.out, 'feedbook_%s_gaps.tsv' % D), 'x'); cf = open(os.path.join(a.out, 'feedbook_%s_coins.tsv' % D), 'x')
    gf.write('symbol\tkind\tfrom_us\tto_us\tfrom_utc\tto_utc\tseconds\tmsgs_dropped\thours\n')
    cf.write('symbol\tstate\t' + '\t'.join(STAT_COLS) + '\tbook_pp\tbook_qp\tquotes_pp\tquotes_qp\tunequal_L\n')
    n_ref = 0; tot = collections.Counter()
    for sym in syms:
        try:
            st, gaps = run_coin(sym, D, hours, snaps_raw, d0, RB, RQ, a.out, a.side)
        except Refused as e:
            n_ref += 1; cf.write('%s\tREFUSED: %s\n' % (sym, e)); cf.flush(); print('REFUSED', sym, e); continue
        mb = RB._read_meta(st['pack_book']); mq = RQ._meta_of(st['pack_quotes'])
        cf.write('%s\tBUILT\t%s\t%d\t%d\t%d\t%d\t%s\n' % (sym, '\t'.join(str(st.get(k, 0)) for k in STAT_COLS), mb['pp'], mb['qp'], mq['pp'], mq['qp'],
                                                    ','.join(str(x) for x in st['unequal'])))
        for g in gaps:
            hrs = sorted(set(range((g['frm'] - d0) // HOUR, (max(g['to'] - 1, g['frm']) - d0) // HOUR + 1)))
            f_ = lambda x: datetime.datetime.utcfromtimestamp(x / US).strftime('%H:%M:%S.%f')[:-3]
            gf.write('%s\t%s\t%d\t%d\t%s\t%s\t%.3f\t%d\t%s\n' % (sym, g['kind'], g['frm'], g['to'], f_(g['frm']), f_(g['to']),
                                                            (g['to'] - g['frm']) / US, g['dropped'], ','.join('%02d' % h for h in hrs)))
        cf.flush(); gf.flush()
        for k in STAT_COLS:
            if isinstance(st.get(k), (int, float)):
                tot[k] += st[k]
        print('COIN %s msgs %d book_rows %d quote_rows %d gaps %d (%.0f s) breaks %d snap eq/uneq %d/%d crossed %d | read %.1f loop %.1f pack_book %.1f pack_quotes %.1f s' % (
            sym, st.get('msgs', 0), st.get('book_rows', 0), st.get('quote_rows', 0), len(gaps), sum((g['to'] - g['frm']) / US for g in gaps),
            st.get('breaks', 0), st.get('snap_equal', 0), st.get('snap_unequal', 0), st.get('crossed', 0), st['s_read'], st['s_loop'],
            st['s_pack_book'], st['s_pack_quotes']), flush=True)
    gf.close(); cf.close()
    print('FEEDBOOK %s: coins %d refused %d, msgs %d book_rows %d quote_rows %d | read %.0f loop %.0f pack_book %.0f pack_quotes %.0f | total %.1f s' % (
        D, len(syms) - n_ref, n_ref, tot['msgs'], tot['book_rows'], tot['quote_rows'], tot['s_read'], tot['s_loop'], tot['s_pack_book'],
        tot['s_pack_quotes'], time.time() - T0))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
