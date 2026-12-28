#!/usr/bin/env python3
"""feedpack_derivative_ticker_v1.py (LAYERS, 27 Oct 2026; the owner: the daily build from OUR feed, Parquet straight in). TEST.
The derivative_ticker pack of prod_reader_derivative_ticker_v2.py (the year home L0_y52f11) made from the feed's sealed hours of day D
instead of Seller' derivative_ticker_<SYMBOL>_<YYYY-MM-DD>.csv.gz, with THE READER'S OWN rules: the coin's day is made IN MEMORY as the
Seller-shaped text (converter_v2_1's own rows_derivative_ticker, oi_rows and num, imported and pinned by sha16) and given to the reader's
_parse; the pack is written by the reader's _arrays_sha16 and _write_npz (imported, never copied).
THE ROWS (the converter's mapping, measured against Seller by converter_v1): one row per markPrice event, sorted by E: timestamp E x 1000,
  local_timestamp recv_wall_ns // 1000, funding_timestamp T_next_funding x 1000, funding_rate r, predicted_funding_rate empty, index_price i,
  mark_price p; open_interest = the newest openInterest RECEIVED by the row's own receipt (ties of receipt by time, then value);
  last_price = the price of the newest KEPT trade by (T, id) with T <= E (price 0 AND amount 0 is not a trade). Seller also writes rows
  when only open interest or last price change: those are not made (the tie is judged at minute ends, converter_v1's README).
  The day starts with no state, as Seller' day file (empty fields until the day's first OI and trade; the reader's O3 carries the day before).
ONE READ of every hour file for every coin: the day's openInterest first (small), then per hour trade and markPrice; per coin and hour only
  the trades a markPrice row of the hour takes, and the newest kept trade of the hours before (the carry), are given to the converter's walk:
  it gives the same last_price as the walk over every trade (the newest with T <= E is always among them).
THE PACK: <out>/derivative_ticker_v2/<SYMBOL>/<D>_<sha16 of the day's text>_<this module's sha16>.npz (the reader's name rule: a changed
  source or module makes a new pack; a pack already there is reused, never written over); the reader's arrays and meta keys, with
  module = this file, file = the Seller name of the text, manifest = the 72 hour files [file, bytes, sha16 from the day's MANIFEST.tsv],
  source 'feed', text_sha16, reader_sha16, converter_sha16.
  python3 -B feedpack_derivative_ticker_v1.py <D> --feed <feed_v2 root> --out <packs root> --home-code <L0 home code dir> [--coins BTC,ETH]"""
import argparse, csv, gzip, hashlib, importlib.util, io, json, os, sys, time
import numpy as np

THIS = os.path.abspath(__file__)
MODULE_SHA16 = hashlib.sha256(open(THIS, 'rb').read()).hexdigest()[:16]
CONVERTER = os.path.join(os.path.dirname(os.path.dirname(THIS)), 'converter_v2_1', 'converter_v2_1.py')
STREAMS = ('markPrice', 'openInterest', 'trade')
MCOLS = ['symbol', 'p_m', 'p_e', 'i_m', 'i_e', 'r_m', 'r_e', 'T_next_funding', 'E', 'recv_wall_ns', 'arrival_seq']
OCOLS = ['symbol', 'oi_m', 'oi_e', 'time', 'recv_wall_ns']
TCOLS = ['symbol', 't', 'p_m', 'p_e', 'q_m', 'T']
SHA = {}


def _module(name, path):
    with open(path, 'rb') as f:
        SHA[name] = hashlib.sha256(f.read()).hexdigest()[:16]
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


def reader(code):
    if code not in sys.path:
        sys.path.insert(0, code)
    return _module('prod_reader_derivative_ticker_v2', os.path.join(code, 'prod_reader_derivative_ticker_v2.py'))


def converter():
    return _module('converter_v2_1', CONVERTER)


NH = 24   # part day: the union sets it (--upto): hours 00..NH-1 only


def hour_files(feed, D, streams):
    """{(stream, H): (path, [file, bytes, sha16])} of the 24 hours of each stream, and the MANIFEST files of these streams not read (late
    or refill parts); REFUSED when an hour file is missing or not in the day's MANIFEST"""
    man = {}
    with open(os.path.join(feed, 'sealed', 'day=%s' % D, 'MANIFEST.tsv')) as f:
        head = f.readline().rstrip('\n').split('\t')
        for l in f:
            r = dict(zip(head, l.rstrip('\n').split('\t')))
            if r.get('stream') in streams:
                man[r['file']] = r['sha16']
    out = {}
    for H in range(NH):
        for s in streams:
            rel = 'day=%s/%s/hour=%02d.parquet' % (D, s, H); p = os.path.join(feed, 'sealed', rel)
            if not os.path.exists(p) or rel not in man:
                raise SystemExit('REFUSED: no feed hour %s (or not in the MANIFEST)' % rel)
            out[(s, H)] = (p, [rel, os.path.getsize(p), man[rel]])
    return out, sorted(set(man) - set(v[1][0] for v in out.values()))


def split(tab):
    """{symbol: row indices} of a pyarrow table, the rows' order kept"""
    import pyarrow.compute as pc
    if tab.num_rows == 0:
        return {}
    a = pc.fill_null(tab.column('symbol'), '').combine_chunks().dictionary_encode()
    ix = a.indices.to_numpy(zero_copy_only=False).astype(np.int64); names = a.dictionary.to_pylist()
    o = np.argsort(ix, kind='stable'); b = np.bincount(ix, minlength=len(names)); st = np.concatenate([[0], np.cumsum(b)])
    return {names[k]: o[st[k]:st[k + 1]] for k in range(len(names)) if b[k]}


def cols_of(tab, cols, what, nullable=()):
    for c in cols:
        if c not in nullable and tab.column(c).null_count:
            raise SystemExit('REFUSED: %d empty %s in %s' % (tab.column(c).null_count, c, what))
    return {c: tab.column(c).to_numpy(zero_copy_only=False) for c in cols}


def ours(sym, coins):
    return sym.endswith('USDT') and (not coins or sym[:-4] in coins)


class Text:
    """one coin's day text, gzipped as it grows (mtime 0, no name), and its sha16"""

    def __init__(self, header):
        self.b = io.BytesIO(); self.g = gzip.GzipFile(filename='', mode='wb', fileobj=self.b, mtime=0, compresslevel=6)
        self.h = hashlib.sha256(); self.rows = 0; self.add([header])

    def add(self, rows):
        buf = io.StringIO(); csv.writer(buf, lineterminator='\n').writerows(rows); x = buf.getvalue().encode('utf-8')
        self.g.write(x); self.h.update(x)

    def done(self):
        self.g.close(); return self.b.getvalue(), self.h.hexdigest()[:16]


def read_day(CV, feed, D, coins=None):
    """-> ({symbol: Text}, manifest list, MANIFEST files not read): every hour file read once"""
    import pyarrow.parquet as pq
    files, unread = hour_files(feed, D, STREAMS); oi = {}
    for H in range(NH):                                                            # the day's open interest, as the converter sorts it
        p = files[('openInterest', H)][0]; tab = pq.read_table(p, columns=OCOLS); c = cols_of(tab, OCOLS[1:], p)
        for sym, ix in split(tab).items():
            if ours(sym, coins):
                oi.setdefault(sym, []).extend(CV.oi_rows({k: c[k][ix] for k in OCOLS[1:]}))
    oi = {s: sorted(v) for s, v in oi.items()}
    text = {}; carry = {}
    for H in range(NH):
        p = files[('trade', H)][0]; tt = pq.read_table(p, columns=TCOLS); tc = cols_of(tt, TCOLS[1:], p); ti = split(tt); del tt
        p = files[('markPrice', H)][0]; mt = pq.read_table(p, columns=MCOLS); mc = cols_of(mt, MCOLS[1:], p, nullable=('arrival_seq',)); mi = split(mt); del mt
        for sym in sorted(set(mi) | set(ti)):
            if not ours(sym, coins):
                continue
            tix = ti.get(sym, np.zeros(0, np.int64))
            tix = tix[~((tc['p_m'][tix] == 0) & (tc['q_m'][tix] == 0))]                 # price 0 AND amount 0: not a trade
            tix = tix[np.lexsort((tc['t'][tix], tc['T'][tix]))]; TT = tc['T'][tix]          # (T, id): the converter's order
            if sym in mi:
                ix = mi[sym]; ix = ix[np.lexsort((np.nan_to_num(mc['arrival_seq'][ix].astype(np.float64), nan=-1.0), mc['recv_wall_ns'][ix]))]
                c = {k: mc[k][ix] for k in MCOLS[1:]}
                j = np.searchsorted(TT, c['E'], 'right') - 1                                  # the newest kept trade with T <= E of the hour
                tr = [(int(TT[k]), int(tc['t'][tix[k]]), CV.num(tc['p_m'][tix[k]], tc['p_e'][tix[k]])) for k in np.unique(j[j >= 0])]
                if (j < 0).any() and sym in carry:
                    tr = [carry[sym]] + tr                                                    # none yet in the hour: the hours before
                if sym not in text:
                    text[sym] = Text(CV.HEADERS['derivative_ticker'])
                rows = CV.rows_derivative_ticker(c, sym, oi.get(sym, []), tr); text[sym].add(rows); text[sym].rows += len(rows)
            if len(TT):
                k = len(TT) - 1; carry[sym] = (int(TT[k]), int(tc['t'][tix[k]]), CV.num(tc['p_m'][tix[k]], tc['p_e'][tix[k]]))
        del tc, ti, mc, mi
    return text, [files[(s, H)][1] for H in range(NH) for s in STREAMS], unread


def pack(R, sym, D, raw, tsha, ml):
    """the reader's _parse of the day's text -> (arrays with meta, meta)"""
    arr, scales, counts = R._parse(raw, sym)
    meta = dict(symbol=sym, day=D, file='derivative_ticker_%s_%s.csv.gz' % (sym, R.ymd(D)), module=os.path.basename(THIS), module_sha16=MODULE_SHA16,
                manifest=ml, status='EMPTY' if counts['rows'] == 0 else 'OK', part=False, scales=scales, source='feed', text_sha16=tsha,
                reader_sha16=SHA.get('prod_reader_derivative_ticker_v2'), converter_sha16=SHA.get('converter_v2_1'), **counts)
    meta['arrays_sha16'] = R._arrays_sha16(arr); arr['meta'] = np.array(json.dumps(meta, sort_keys=True))
    return arr, meta


def out_path(R, out_root, sym, D, tsha):
    return os.path.join(out_root, R.PACKDIR, sym, '%s_%s_%s.npz' % (D, tsha, MODULE_SHA16))


def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('D'); ap.add_argument('--feed', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--home-code', required=True); ap.add_argument('--coins', default=None); a = ap.parse_args(argv)
    R = reader(a.home_code); CV = converter(); coins = set(a.coins.split(',')) if a.coins else None; t0 = time.time()
    text, ml, unread = read_day(CV, a.feed, a.D, coins); t1 = time.time(); made = reused = 0
    for sym in sorted(text):
        raw, tsha = text.pop(sym).done(); out = out_path(R, a.out, sym, a.D, tsha)
        if os.path.exists(out):
            reused += 1; continue
        arr, meta = pack(R, sym, a.D, raw, tsha, ml); del raw
        os.makedirs(os.path.dirname(out), exist_ok=True); R._write_npz(out, arr); made += 1
        if coins:
            print('PACK %s %s rows %d bad %d dup %d same %d fresh %d scales %s has %s -> %s' % (sym, a.D, meta['rows'], meta['bad'], meta['dup'], meta['same'],
                  meta['fresh'], json.dumps(meta['scales'], sort_keys=True), {f: int(arr['has_' + f].sum()) for f in R.VF}, os.path.basename(out)))
    print('FEEDPACK derivative_ticker %s: %d packs made, %d reused; read and text %.1f s, total %.1f s; module %s reader %s converter %s; '
          'MANIFEST files of the streams not read: %d' % (a.D, made, reused, t1 - t0, time.time() - t0, MODULE_SHA16, SHA['prod_reader_derivative_ticker_v2'],
                                                         SHA['converter_v2_1'], len(unread)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
