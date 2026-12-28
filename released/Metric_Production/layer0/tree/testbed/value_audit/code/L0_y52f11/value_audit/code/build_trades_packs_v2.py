#!/usr/bin/env python3
"""build_trades_packs_v2.py (lane TRF for the JUDGE, 5 Oct 2026, PAPER F258). P1 of registers/CARD_TRADES_FILL_V2.md (approved by the JUDGE
20:1xZ with OWNER_RULINGS_20261005_TRADES_V1.md ec55109df5a3734e): the next edition of the trades pack builder (build_trades_packs_v1.py
fefcba92ad6e38bb), the fill of the missing trades (board 1v). Each rule of the card's section 2 is one line marked '# M:r<n>_<name>'.
For each OK coin of K/DONE/trades_v1_<D> (K = the recording's packs, built by prod_reader_trades_v1.py 926b7ff5dfa16411): the census
against Binance's 1-minute candle of every minute (rule 1); a short minute: Binance's missing trades merged into a NEW pack in KF, each
filled row marked (rules 2 to 11); no short minute, no candles or a STOP: KF holds a link to K's pack. Every other family of K is one link
in KF (reader_v6 and reader_v7 included: rule 12 A); KF/DONE links K's markers and holds the fill markers (rule 13). Nothing in K changes.
  python3 build_trades_packs_v2.py --days D1,D2 [--coins C1,C2] [--workers n] [--l-us N, tests only] [--k K] [--kf KF] [--store S] [--ext X]
  python3 build_trades_packs_v2.py register --days D1,D2 [--kf KF] [--out <the register>]
Writes only new files (opened 'x') and links: KF/trades_v1/<BASE>/<D>.npz; the marker KF/DONE/trades_v1_<D>_fill (per coin: state, reason,
minutes short, filled rows, the new pack and its sha16); the day's register part KF/DONE/FILLED_MINUTES_<D>.tsv; register: the register
(registers/TRADES_FILLED_MINUTES_V1.tsv), once, from the day parts. A day whose fill marker exists is skipped. The filled pack: v1's arrays
(t, arr, side, px, units, bad, dup, line) and filled, src (0 the Tardis file, 1 Binance's file), src_line, arr_pre; v1's meta kept (so
prod_reader_trades_v1.pack_fresh takes it as fresh) with rows, pp, qp updated and the fill keys added. States: FILLED, NONE_NEEDED,
NOT_CHECKED, STOP (FILL_KLINES_SHORT, FILL_NEXT_DAY_MISSING, FILL_SOURCE_MISSING, FILL_SOURCE_BAD, FILL_MISMATCH <minutes>) and ERROR
(a pack that is not its raw file's: a guard, not a rule). Every multiprocessing call runs under the __main__ guard."""
import argparse, calendar, datetime, hashlib, json, os, sys, time, zipfile
from decimal import Decimal, ROUND_HALF_UP
import numpy as np

THIS = os.path.abspath(__file__); HERE = os.path.dirname(THIS)
US = 1_000_000; MIN = 60 * US; DAY = 86400 * US
K_DEF = '${DATA_DRIVE}/judge_scratch/packs_l0b'
KF_DEF = '${DATA_DRIVE}/judge_scratch/packs_l0b_fill'
EXT_DEF = '${DATA_DRIVE}/judge_scratch/extcheck'
REG_DEF = os.path.join(os.path.dirname(HERE), 'registers', 'TRADES_FILLED_MINUTES_V1.tsv')
HEADER = 'id,price,qty,quote_qty,time,is_buyer_maker'
L_PCT = 99                                   # M:r5_L_day_p99
PRE_PCT = 99                                 # M:r6_L_pre_p99
GAP_US = 30 * US                             # M:r6_outage_split_30s
PRE_US = 10 * US                             # M:r6_window_10s
V1_KEYS = ('t', 'arr', 'side', 'px', 'units', 'bad', 'dup', 'line')
NEW_KEYS = ('filled', 'src', 'src_line', 'arr_pre')


class Stop(Exception):
    pass


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def sha16_file(p):
    return sha256_file(p)[:16]


MODULE_SHA16 = sha16_file(THIS)


def ymd(D):
    return '%s-%s-%s' % (D[:4], D[4:6], D[6:])


def d0_us(D):
    return calendar.timegm(time.strptime(D, '%Y%m%d')) * US


def shift(D, k):
    return (datetime.datetime.strptime(D, '%Y%m%d') + datetime.timedelta(days=k)).strftime('%Y%m%d')


def tardis_path(store, sym, D):
    return os.path.join(store, 'trades_%s_%s.csv.gz' % (sym, ymd(D)))


def klines_path(ext, sym, D):
    return os.path.join(ext, D, 'klines', '%s_%s.json' % (sym, D))


def zip_path(ext, sym, D):
    return os.path.join(ext, D, 'trades', '%s-trades-%s.zip' % (sym, ymd(D)))


def pct_round(x, q):
    """the q-th percentile (numpy, linear), rounded half up to a whole microsecond"""
    return int(Decimal(repr(float(np.percentile(x, q)))).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def hhmm(i):
    return '%02d:%02d' % (i // 60, i % 60)


def ok_coins(K, D):
    """the OK coins of K's trades_v1 marker of D: [(coin, symbol)], or None when K has no marker"""
    p = os.path.join(K, 'DONE', 'trades_v1_' + D)
    if not os.path.exists(p):
        return None
    out = []; hd = None
    with open(p) as f:
        for ln in f:
            v = ln.rstrip('\n').split('\t')
            if hd is None:
                if v[0] == 'coin':
                    hd = v
                continue
            r = dict(zip(hd, v))
            if r.get('status') == 'OK':
                out.append((r['coin'], r['symbol']))
    return out


def load_pack(p):
    z = np.load(p, allow_pickle=False); meta = json.loads(str(z['meta']))
    return {k: z[k] for k in z.files if k != 'meta'}, meta


def L_day_of(K, D, coins):
    """rule 5: the 99th percentile of arr - t over every row of the day's v1 packs with bad false, t >= 0 and arr >= 0 (dup rows in)"""
    parts = []
    for coin, sym in coins:
        c, m = load_pack(os.path.join(K, 'trades_v1', sym[:-4], D + '.npz'))
        ok = ~c['bad'] & (c['t'] >= 0) & (c['arr'] >= 0)                             # M:r5_rows
        parts.append(c['arr'][ok] - c['t'][ok]); del c
    L = np.concatenate(parts) if parts else np.zeros(0, np.int64)
    return (pct_round(L, L_PCT) if len(L) else None), int(len(L))                    # M:r5_round_half_up


def candles(path, D):
    """rule 1: Binance's 1-minute candles of D by minute (open time); all 1,440 or STOP FILL_KLINES_SHORT"""
    with open(path) as f:
        ks = json.load(f)
    d0 = d0_us(D); out = {}
    for k in ks:
        i = (int(k[0]) * 1000 - d0) // MIN
        if 0 <= i < 1440:
            out[i] = k
    if len(out) != 1440:
        raise Stop('FILL_KLINES_SHORT')                                                   # M:r1_klines_1440
    return out


def table(t, px, am, side, D):
    """per minute of D: count, volume and taker-buy volume (amount units), high and low (price units) of the rows given"""
    mi = (t - d0_us(D)) // MIN; sel = (mi >= 0) & (mi < 1440)
    mi, px, am, side = mi[sel], px[sel], am[sel], side[sel]
    o = np.argsort(mi, kind='stable'); mi, px, am, side = mi[o], px[o], am[o], side[o]
    cnt = np.bincount(mi, minlength=1440)[:1440]; has = cnt > 0; st = np.searchsorted(mi, np.arange(1440))
    vol = np.zeros(1440, np.int64); tb = np.zeros(1440, np.int64); hi = np.zeros(1440, np.int64); lo = np.zeros(1440, np.int64)
    if has.any():
        s = st[has]
        vol[has] = np.add.reduceat(am, s); tb[has] = np.add.reduceat(np.where(side == 1, am, 0), s)
        hi[has] = np.maximum.reduceat(px, s); lo[has] = np.minimum.reduceat(px, s)
    return cnt, vol, tb, hi, lo


def recorded_table(c, pp, D):
    """rule 1: the pack's rows stamped in D, bad and dup rows left out"""
    ok = ~c['bad'] & ~c['dup'] & (c['t'] >= 0)                                            # M:r1_rows_counted
    px = c['px'][ok]; un = c['units'][ok]; am = un // np.where(px > 0, px, 1)
    if not (am * px == un).all():
        raise RuntimeError('units are not price x amount')
    return table(c['t'][ok], px, am, c['side'][ok], D)


def differing(cds, tab, pp, qp, extra):
    """rules 1 and 7: the minutes of D where the rows differ from the candle in count (field 8), volume (5), taker-buy volume (9),
    high (2) and low (3, both only when the minute has a row); extra = D+1's rows stamped in D: (minute, price, amount, side), counted"""
    cnt, vol, tb, hi, lo = tab; ex = {}
    for i, p, q, s in extra:
        ex.setdefault(i, []).append((p, q, s))
    out = []
    for i in range(1440):
        k = cds[i]; c = int(cnt[i]); v = Decimal(int(vol[i])).scaleb(-qp); b = Decimal(int(tb[i])).scaleb(-qp)
        h = Decimal(int(hi[i])).scaleb(-pp) if c else None; lo_ = Decimal(int(lo[i])).scaleb(-pp) if c else None
        for p, q, s in ex.get(i, ()):
            c += 1; v += q; b += q if s == 1 else 0                                           # M:r1_next_day_counted
            h = p if h is None else max(h, p); lo_ = p if lo_ is None else min(lo_, p)
        if int(k[8]) != c or Decimal(k[5]) != v or Decimal(k[9]) != b or (c and (Decimal(k[2]) != h or Decimal(k[3]) != lo_)):  # M:r1_compare
            out.append(i)
    return out


def dec(s):
    """a decimal string as a positive finite Decimal, else None (v1's bad-row rule for a price or an amount)"""
    try:
        d = Decimal(str(s))
    except Exception:
        return None
    return d if d.is_finite() and d > 0 else None


def next_day(K, store, base, sym, D):
    """rule 2: the rows of D+1's Tardis file stamped before D+1 00:00 (Tardis splits its files by arrival): (the file exists, rows);
    a row = (id or None, t, price, amount, side, bad, dup) by v1's rules; found through K's v1 pack of D+1 when it is that file's"""
    import pandas as pd
    D1 = shift(D, 1); raw = tardis_path(store, sym, D1); e = d0_us(D1)
    if not os.path.exists(raw):
        return False, []
    w = None; pk = os.path.join(K, 'trades_v1', base, D1 + '.npz')
    if os.path.exists(pk):
        c, m = load_pack(pk)
        if m.get('has') and m.get('manifest') and list(m['manifest'][0][:2]) == [os.path.basename(raw), os.path.getsize(raw)] \
                and np.array_equal(c['line'], np.arange(2, len(c['t']) + 2)):
            w = np.flatnonzero((c['t'] >= 0) & (c['t'] < e))
    if w is None:
        if os.path.getsize(raw) <= 20:
            return True, []
        ts = pd.read_csv(raw, usecols=['timestamp'], dtype={'timestamp': 'Int64'})['timestamp']
        w = np.flatnonzero(((ts >= 0) & (ts < e)).fillna(False).to_numpy(bool))
    if not len(w):
        return True, []
    df = pd.read_csv(raw, nrows=int(w.max()) + 1, usecols=['timestamp', 'local_timestamp', 'id', 'side', 'price', 'amount'],
                     dtype=str, keep_default_na=False)
    dup = (df['id'].duplicated(keep='first') & (df['id'] != '')).to_numpy()
    rows = []
    for j in w:
        ts, lt, i, sd, p, q = (df[k].iat[j] for k in ('timestamp', 'local_timestamp', 'id', 'side', 'price', 'amount'))
        side = {'buy': 1, 'sell': -1}.get(sd, 0); pd_, qd = dec(p), dec(q)
        bad = side == 0 or pd_ is None or qd is None or not ts.lstrip('-').isdigit() or not lt.lstrip('-').isdigit() or int(ts) < 0 or int(lt) < 0
        rows.append((int(i) if i.isdigit() else None, int(ts), pd_, qd, side, bool(bad), bool(dup[j])))
    return True, rows


def raw_ids(store, sym, D, n0, man):
    """the ids of D's Tardis file in file order (rule 2: any row); a guard: the file is the pack's source, row for row"""
    import pandas as pd
    raw = tardis_path(store, sym, D)
    if not os.path.exists(raw) or [os.path.basename(raw), os.path.getsize(raw)] != list(man[0][:2]):
        raise RuntimeError('the raw file of D is not the pack source')
    if n0 == 0:
        return np.zeros(0, np.int64), np.zeros(0, bool)
    ids = pd.read_csv(raw, usecols=['id'], dtype={'id': 'Int64'})['id']
    if len(ids) != n0:
        raise RuntimeError('raw rows %d, pack rows %d' % (len(ids), n0))
    return ids.fillna(-1).to_numpy(np.int64), ids.notna().to_numpy(bool)


def binance_missing(zp, D, have):
    """rules 2 and 3: Binance's trade file of (coin, D), checked; the rows whose id no recorded row holds (have: the sorted recorded ids),
    each (id, t in microseconds, price, qty, is_buyer_maker, its line), and the file's record"""
    import pandas as pd
    if not os.path.exists(zp):
        raise Stop('FILL_SOURCE_MISSING')                                                 # M:r3_missing
    h = sha256_file(zp)
    try:
        with open(zp + '.CHECKSUM') as f:
            want = f.read().split()[0].strip().lower()
    except (OSError, IndexError):
        raise Stop('FILL_SOURCE_BAD')
    if h != want:
        raise Stop('FILL_SOURCE_BAD')                                                     # M:r3_checksum
    d0 = d0_us(D); keep = []; n = 0
    try:
        with zipfile.ZipFile(zp) as z:
            names = z.namelist()
            if len(names) != 1 or not names[0].endswith('.csv'):
                raise Stop('FILL_SOURCE_BAD')                                             # M:r3_one_csv
            with z.open(names[0]) as f:
                if f.readline().decode('utf-8', 'replace').strip() != HEADER:
                    raise Stop('FILL_SOURCE_BAD')                                         # M:r3_header
                for ch in pd.read_csv(f, header=None, names=HEADER.split(','), usecols=['id', 'price', 'qty', 'time', 'is_buyer_maker'],
                                      dtype={'id': np.int64, 'price': str, 'qty': str, 'time': np.int64, 'is_buyer_maker': str},
                                      keep_default_na=False, chunksize=1_000_000):
                    ids = ch['id'].to_numpy(); tm = ch['time'].to_numpy() * 1000          # M:r2_t_ms
                    if len(tm) and (tm.min() < d0 or tm.max() >= d0 + DAY):
                        raise Stop('FILL_SOURCE_BAD')                                     # M:r3_inside_D
                    if len(have):
                        pos = np.minimum(np.searchsorted(have, ids), len(have) - 1); rec = have[pos] == ids
                    else:
                        rec = np.zeros(len(ids), bool)
                    for j in np.flatnonzero(~rec):                                         # M:r2_filled_id
                        keep.append((int(ids[j]), int(tm[j]), ch['price'].iat[j], ch['qty'].iat[j], ch['is_buyer_maker'].iat[j], n + int(j) + 2))
                    n += len(ch)
    except (zipfile.BadZipFile, ValueError, UnicodeDecodeError):
        raise Stop('FILL_SOURCE_BAD')
    return dict(zip=os.path.basename(zp), bytes=os.path.getsize(zp), sha16=h[:16], sha256=h, checksum_sha256=want, rows=n), keep


def taker_side(ibm):
    """rule 2: is_buyer_maker true = the taker sold (side -1); false = the taker bought (+1)"""
    return -1 if ibm == 'true' else 1                                                     # M:r2_taker_side


def need(d):
    """the decimals a value needs to be exact"""
    return max(0, -d.normalize().as_tuple().exponent)


def grow(pp, qp, prices, qtys):
    """rule 4: pp or qp grows to the smallest that holds every value exactly"""
    return max([pp] + [need(p) for p in prices]), max([qp] + [need(q) for q in qtys])     # M:r4_scale_grows


def exact(d, k):
    x = d.scaleb(k)
    if x != x.to_integral_value():
        raise RuntimeError('%s is not exact at 10^-%d' % (d, k))
    return int(x)


def new_lines(src_line):
    """rule 8: line = the row's place in the filled pack, 2 to N + 1"""
    return np.arange(2, len(src_line) + 2, dtype=np.int32)                                # M:r8_line


def after_check(cds, c, pp, qp, D, extra):
    """rule 7: after the fill every minute of D equals Binance's candle, compared as rule 1"""
    return differing(cds, recorded_table(c, pp, D), pp, qp, extra)                         # M:r7_after_check


def outages(ft):
    """rule 6: the filled trades (sorted by t) split where two follow more than 30 s apart: [(i0, i1)]"""
    out = []; s = 0
    for i in range(1, len(ft) + 1):
        if i == len(ft) or ft[i] - ft[i - 1] > GAP_US:                                    # M:r6_outage_split
            out.append((s, i)); s = i
    return out


def fill_coin(a):
    """one coin-day: its state; when FILLED, the new pack in KF and the register rows of its minutes"""
    t0 = time.time(); D, coin, sym, L_day = a['D'], a['coin'], a['sym'], a['L_day']; K, KF, store, ext = a['roots']
    r = dict(D=D, coin=coin, symbol=sym, state='', reason='', short=0, filled=0, after='', pack='', sha16='', seconds=0.0, reg=[], src='')
    try:
        _fill(r, D, sym, sym[:-4], L_day, K, KF, store, ext)
    except Stop as e:
        r['state'] = 'STOP'; r['reason'] = str(e)
    except Exception as e:
        r['state'] = 'ERROR'; r['reason'] = ('%s: %s' % (type(e).__name__, e)).replace('\t', ' ').replace('\n', ' ')[:300]
    r['seconds'] = round(time.time() - t0, 2)
    return r


def _fill(r, D, sym, base, L_day, K, KF, store, ext):
    kp = klines_path(ext, sym, D)
    if not os.path.exists(kp):
        r['state'] = 'NOT_CHECKED'; return                                                # M:r1_no_klines
    cds = candles(kp, D); d0 = d0_us(D)
    c, meta = load_pack(os.path.join(K, 'trades_v1', base, D + '.npz')); pp, qp = meta['pp'], meta['qp']
    nd_has, nd = next_day(K, store, base, sym, D)
    extra = [((t - d0) // MIN, p, q, s) for (i, t, p, q, s, bad, dup) in nd if not bad and not dup and 0 <= (t - d0) // MIN < 1440]
    short = differing(cds, recorded_table(c, pp, D), pp, qp, extra)
    r['short'] = len(short)
    if not short:
        r['state'] = 'NONE_NEEDED'; return                                                # M:r1_none_needed
    if not nd_has:
        raise Stop('FILL_NEXT_DAY_MISSING')                                               # M:r2_next_day_missing
    n0 = len(c['t'])
    if not np.array_equal(c['line'], np.arange(2, n0 + 2)):
        raise RuntimeError('the pack lines are not the file order')
    ids, valid = raw_ids(store, sym, D, n0, meta['manifest'])
    have = np.unique(np.concatenate([ids[valid], np.array([x[0] for x in nd if x[0] is not None], np.int64)]))   # M:r2_recorded_ids
    info, keep = binance_missing(zip_path(ext, sym, D), D, have)
    keep.sort(); fp, fq = [], []
    for (i, t, p, q, ibm, ln) in keep:
        pd_, qd = dec(p), dec(q)
        if pd_ is None or qd is None or ibm not in ('true', 'false'):
            raise Stop('FILL_SOURCE_BAD')
        fp.append(pd_); fq.append(qd)
    pp2, qp2 = grow(pp, qp, fp, fq); f = 10 ** (pp2 - pp); g = 10 ** (qp2 - qp); nf = len(keep)
    if n0 and (np.abs(c['units'].astype(np.float64)) * f * g >= 2.0 ** 62).any():
        raise RuntimeError('units overflow at the new scale')
    fid = np.array([x[0] for x in keep], np.int64); ft = np.array([x[1] for x in keep], np.int64)
    fpx = np.array([exact(p, pp2) for p in fp], np.int64); fam = np.array([exact(q, qp2) for q in fq], np.int64)
    if nf and (np.abs(fpx.astype(np.float64) * fam) >= 2.0 ** 62).any():
        raise RuntimeError('units overflow')
    fv = dict(t=ft, arr=ft + int(L_day), side=np.array([taker_side(x[4]) for x in keep], np.int8), px=fpx, units=fpx * fam,   # M:r5_arr
              bad=np.zeros(nf, bool), dup=np.zeros(nf, bool))                             # M:r10_clean
    pos = np.searchsorted(np.maximum.accumulate(ids), fid, 'left') if n0 else np.zeros(nf, np.int64)   # M:r8_order_running_max
    rec = dict(t=c['t'], arr=c['arr'], side=c['side'], px=c['px'] * f, units=c['units'] * (f * g), bad=c['bad'], dup=c['dup'])   # M:r11_recorded_rows
    nc = {k: np.insert(rec[k], pos, fv[k]) for k in fv}
    nc['filled'] = np.insert(np.zeros(n0, bool), pos, np.ones(nf, bool))                  # M:r9_filled
    nc['src'] = nc['filled'].astype(np.int8)                                               # M:r9_src
    nc['src_line'] = np.insert(c['line'].astype(np.int32), pos, np.array([x[5] for x in keep], np.int32))   # M:r9_src_line
    nc['line'] = new_lines(nc['src_line'])
    fo = np.argsort(ft, kind='stable'); fts = ft[fo]; fpre = np.zeros(nf, np.int64); outs = []
    ok = ~c['bad'] & (c['t'] >= 0) & (c['arr'] >= 0); rt = c['t'][ok]; rl = c['arr'][ok] - c['t'][ok]
    for i0, i1 in outages(fts):
        tf = int(fts[i0]); w = (rt >= tf - PRE_US) & (rt < tf)                             # M:r6_window
        Lp = pct_round(rl[w], PRE_PCT) if w.any() else int(L_day)                          # M:r6_L_pre
        fpre[fo[i0:i1]] = ft[fo[i0:i1]] + Lp; outs.append([tf, int(fts[i1 - 1]), int(i1 - i0), int(Lp)])
    nc['arr_pre'] = nc['arr'].copy(); nc['arr_pre'][nc['filled']] = fpre                   # M:r6_arr_pre
    bad_min = after_check(cds, nc, pp2, qp2, D, extra)
    if bad_min:
        r['after'] = len(bad_min); raise Stop('FILL_MISMATCH ' + ','.join(hhmm(i) for i in bad_min))   # M:r7_stop
    D1 = shift(D, 1); rn = tardis_path(store, sym, D1); m2 = dict(meta); m2.update(rows=int(n0 + nf), pp=int(pp2), qp=int(qp2))
    m2.update(fill_builder=os.path.basename(THIS), fill_builder_sha16=MODULE_SHA16,
              fill_source=[info['zip'], info['bytes'], info['sha16'], info['sha256'], info['checksum_sha256']],
              fill_klines=[os.path.basename(kp), sha16_file(kp)], fill_next_day=[os.path.basename(rn), os.path.getsize(rn)],
              L_day_us=int(L_day), filled_rows=int(nf), outages=outs, fill_recorded_pp=int(pp), fill_recorded_qp=int(qp))   # M:r9_fill_keys
    out = os.path.join(KF, 'trades_v1', base, D + '.npz'); os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'xb') as fh:
        np.savez_compressed(fh, **{k: nc[k] for k in V1_KEYS + NEW_KEYS}, meta=np.array(json.dumps(m2)))   # M:r9_mark
    mi = (ft - d0) // MIN; vals, cnts = np.unique(mi, return_counts=True)
    r.update(state='FILLED', filled=int(nf), after=0, pack=out, sha16=sha16_file(out), reg=[(hhmm(int(i)), int(n)) for i, n in zip(vals, cnts)],
             src='%s@%s' % (info['zip'], info['sha16']))                                  # M:r14_rows


def link(src, dst):
    """a link dst -> src; an existing link to src is kept; anything else there stops the run"""
    if os.path.lexists(dst):
        if os.path.islink(dst) and os.readlink(dst) == src:
            return 0
        raise RuntimeError('%s exists and is not the link to %s' % (dst, src))
    os.symlink(src, dst)
    return 1


def setup_kf(K, KF):
    """rule 13: KF's frame: one link per family of K but trades_v1 (reader_v6 and reader_v7 included, rule 12 A), a real trades_v1
    folder, and KF/DONE holding a link to each of K's markers"""
    n = 0
    os.makedirs(os.path.join(KF, 'trades_v1'), exist_ok=True); os.makedirs(os.path.join(KF, 'DONE'), exist_ok=True)
    for top in sorted(os.listdir(K)):
        if top not in ('trades_v1', 'DONE') and os.path.isdir(os.path.join(K, top)):
            n += link(os.path.join(K, top), os.path.join(KF, top))                        # M:r12_A_r13_family_links
    for f in sorted(os.listdir(os.path.join(K, 'DONE'))):
        if '.tmp' not in f:
            n += link(os.path.join(K, 'DONE', f), os.path.join(KF, 'DONE', f))            # M:r13_marker_links
    return n


def day_links(K, KF, D):
    """rule 13: every pack of D in K's trades_v1 that KF does not hold as a new file becomes a link to K's"""
    n = 0
    for base in sorted(os.listdir(os.path.join(K, 'trades_v1'))):
        src = os.path.join(K, 'trades_v1', base, D + '.npz')
        if os.path.exists(src):
            os.makedirs(os.path.join(KF, 'trades_v1', base), exist_ok=True)
            dst = os.path.join(KF, 'trades_v1', base, D + '.npz')
            if not os.path.lexists(dst):
                os.symlink(src, dst); n += 1                                               # M:r13_trades_links
    return n


def L_task(x):
    K, D, cs = x
    return L_day_of(K, D, cs)


def pmap(fn, items, workers):
    if workers <= 1 or len(items) <= 1:
        return [fn(x) for x in items]
    from multiprocessing import Pool
    with Pool(min(workers, len(items))) as p:
        return p.map(fn, items, chunksize=1)


def write_day(K, KF, D, cs, rs, L, how, roots, t0):
    """the day's fill marker and register part (both new files), after its links"""
    nl = day_links(K, KF, D) if cs is not None else 0; st = {}
    for r in rs:
        st[r['state']] = st.get(r['state'], 0) + 1
    with open(os.path.join(KF, 'DONE', 'trades_v1_%s_fill' % D), 'x') as f:
        f.write('# P1 fill marker trades_v1 %s: %s %s; K %s; KF %s; store %s; ext %s; L_day_us %s (%s); OK coins %s, run %d: %s; filled trades %d; '
                'links %d; %.0f s; %s\n' % (D, os.path.basename(THIS), MODULE_SHA16, roots[0], roots[1], roots[2], roots[3], L, how,
                                            'none (no trades_v1 marker in K: nothing to fill)' if cs is None else len(cs), len(rs),
                                            ', '.join('%s %d' % kv for kv in sorted(st.items())) or '-', sum(r['filled'] for r in rs), nl,
                                            time.time() - t0, datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')))
        f.write('coin\tsymbol\tstate\treason\tminutes_short\tfilled_rows\tminutes_after\tpack\tsha16\tseconds\n')
        for r in sorted(rs, key=lambda r: r['coin']):
            f.write('\t'.join(str(x) for x in (r['coin'], r['symbol'], r['state'], r['reason'] or '-', r['short'], r['filled'], r['after'],
                                                r['pack'] or '-', r['sha16'] or '-', r['seconds'])) + '\n')
    with open(os.path.join(KF, 'DONE', 'FILLED_MINUTES_%s.tsv' % D), 'x') as f:
        f.write('day\tcoin\tminute\tfilled_trades\tsource\n')
        for r in sorted(rs, key=lambda r: r['coin']):
            for m, n in r['reg']:
                f.write('\t'.join([D, r['coin'], m, str(n), r['src']]) + '\n')               # M:r14_day_part
    return st, nl


def run_days(days, roots, coins=None, workers=1, l_us=None, log=print):
    K, KF, store, ext = roots; t00 = time.time()
    log('P1 %s %s: K %s; KF %s; store %s; ext %s; days %s; workers %d%s' % (os.path.basename(THIS), MODULE_SHA16, K, KF, store, ext,
        ','.join(days), workers, '; L_day given: %d us' % l_us if l_us is not None else ''))
    log('FRAME %d new links' % setup_kf(K, KF))
    plan = []
    for D in days:
        if os.path.exists(os.path.join(KF, 'DONE', 'trades_v1_%s_fill' % D)):
            log('DAY %s skipped: its fill marker exists' % D); continue
        if any(os.path.lexists(os.path.join(KF, 'trades_v1', b, D + '.npz')) for b in os.listdir(os.path.join(KF, 'trades_v1'))):
            log('DAY %s REFUSED: KF holds packs of it but no fill marker' % D); continue
        plan.append((D, ok_coins(K, D)))
    need = [(K, D, cs) for D, cs in plan if cs]
    if l_us is not None:
        Ls = {D: (int(l_us), 'given') for D, cs in plan}
    else:
        Ls = {x[1]: (L, 'p%d of %d rows' % (L_PCT, n)) for x, (L, n) in zip(need, pmap(L_task, need, workers))}
    for D, (L, how) in sorted(Ls.items()):
        log('L_DAY %s %s us (%s)' % (D, L, how))
    tasks = []
    for D, cs in plan:
        for coin, sym in (cs or []):
            if not coins or coin in coins:
                tasks.append(dict(D=D, coin=coin, sym=sym, L_day=Ls[D][0], roots=roots,
                                  size=os.path.getsize(os.path.join(K, 'trades_v1', sym[:-4], D + '.npz'))))
    tasks.sort(key=lambda x: (-x['size'], x['D'], x['coin']))
    res = pmap(fill_coin, tasks, workers); by = {}
    for r in res:
        by.setdefault(r['D'], []).append(r)
        if r['state'] in ('STOP', 'ERROR'):
            log('%s %s %s %s' % (r['state'], r['D'], r['coin'], r['reason']))
    bad = 0
    for D, cs in plan:
        rs = by.get(D, []); L, how = Ls.get(D, ('-', 'no coin'))
        st, nl = write_day(K, KF, D, cs, rs, L, how, roots, t00); bad += st.get('ERROR', 0)
        log('DAY %s: %s; filled trades %d; links %d' % (D, ', '.join('%s %d' % kv for kv in sorted(st.items())) or 'no coin',
                                                       sum(r['filled'] for r in rs), nl))
    log('P1 DONE %d days, %d coin-days in %.0f s' % (len(plan), len(res), time.time() - t00))
    return 3 if bad else 0


def register(days, KF, ext, out, log=print):
    """P2 (rule 14): the register, once, from the day parts: one row per (day, coin, minute) holding a filled trade, sorted by day, coin,
    minute; refused when a day has no fill marker or part, a coin-minute repeats, or a row's source file is not there with its sha16"""
    rows = []; miss = []; stops = []; seen = {}
    for D in days:
        mk = os.path.join(KF, 'DONE', 'trades_v1_%s_fill' % D); part = os.path.join(KF, 'DONE', 'FILLED_MINUTES_%s.tsv' % D)
        if not (os.path.exists(mk) and os.path.exists(part)):
            miss.append(D); continue
        with open(mk) as f:
            f.readline(); hd = f.readline().rstrip('\n').split('\t')
            for ln in f:
                v = dict(zip(hd, ln.rstrip('\n').split('\t')))
                if v['state'] in ('STOP', 'ERROR'):
                    stops.append('%s %s %s %s' % (D, v['coin'], v['state'], v['reason']))
        with open(part) as f:
            if f.readline().rstrip('\n') != 'day\tcoin\tminute\tfilled_trades\tsource':
                log('REGISTER REFUSED: %s is not a register part' % part); return 4
            rows += [ln.rstrip('\n').split('\t') for ln in f]
    if miss:
        log('REGISTER REFUSED: no fill marker or part for %s' % ','.join(miss)); return 4
    rows.sort(key=lambda r: (r[0], r[1], r[2]))                                            # M:r14_sorted
    keys = [tuple(r[:3]) for r in rows]
    if len(set(keys)) != len(keys):
        log('REGISTER REFUSED: a coin-minute repeats'); return 4                           # M:r14_one_row
    for r in rows:
        name, h = r[4].rsplit('@', 1); p = os.path.join(ext, r[0], 'trades', name)
        if p not in seen:
            seen[p] = sha16_file(p) if os.path.exists(p) else None
        if seen[p] != h:
            log('REGISTER REFUSED: %s is not there with sha16 %s' % (p, h)); return 4      # M:r14_source
    with open(out, 'x') as f:
        f.write('day\tcoin\tminute\tfilled_trades\tsource\n')
        for r in rows:
            f.write('\t'.join(r) + '\n')
    log('REGISTER %s: %d coin-minutes, %d filled trades, %d days, %d source files equal to their sha16; sha16 %s' % (
        out, len(rows), sum(int(r[3]) for r in rows), len(days), len(seen), sha16_file(out)))
    for s in stops:
        log('NOT FILLED (its marker state): ' + s)
    return 0


def main():
    ap = argparse.ArgumentParser(description='P1 of CARD_TRADES_FILL_V2: the fill of the missing trades')
    ap.add_argument('cmd', nargs='?', default='build', choices=('build', 'register'))
    ap.add_argument('--days', required=True); ap.add_argument('--coins', default='')
    ap.add_argument('--workers', type=int, default=1); ap.add_argument('--l-us', type=int, dest='l_us', default=None)
    ap.add_argument('--k', default=K_DEF); ap.add_argument('--kf', default=KF_DEF); ap.add_argument('--store', default=None)
    ap.add_argument('--ext', default=EXT_DEF); ap.add_argument('--out', default=REG_DEF)
    a = ap.parse_args(); days = [d for d in a.days.split(',') if d]
    for d in days:
        if not (len(d) == 8 and d.isdigit()):
            raise SystemExit('not a day: %s' % d)
    log = lambda s: print(s, flush=True)
    if a.cmd == 'register':
        return register(days, a.kf, a.ext, a.out, log)
    if a.store is None:
        sys.path.insert(0, HERE); import paths_v1 as PT; a.store = PT.STORE
    return run_days(days, (a.k, a.kf, a.store, a.ext), set(c for c in a.coins.split(',') if c) or None, a.workers, a.l_us, log)


if __name__ == '__main__':
    sys.exit(main())
