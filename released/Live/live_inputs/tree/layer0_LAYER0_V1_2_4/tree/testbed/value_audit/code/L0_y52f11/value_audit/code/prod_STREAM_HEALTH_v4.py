#!/usr/bin/env python3
"""prod_STREAM_HEALTH_v4.py (A1E for the JUDGE, 7 Oct 2026, PAPER F258; FOR A1E 06:09:26Z). DRAFT, not installed. STREAM_HEALTH edition 3 =
prod_STREAM_HEALTH_v3.py (6a726e4aa225de79, edition 2) with ONE rule change, card rule 28 (registers/CARD_STREAM_HEALTH_V3.md, draft):
an EVENT stream (liquidations, fires, gdelt) is never DOWN by its own silence. Its S01: ALIVE when its own row arrived in
[e - alive_s, e] (rule 6d); else DOWN only when its source is DOWN at e: any one of its source streams that has a value at e is DOWN
(liquidations: the same recording's Binance continuous streams trades, book_ticker, derivative_ticker; fires: the engine's heartbeat,
as rule 8 already did; gdelt: no source in the recording, so never DOWN) (OPEN-8 B: on 14 Jul the recorded liquidations outage came
with the derivative ticker DOWN and the trades alive); else QUIET, flagged NO_SOURCE when no source stream has a value (fires:
NO_HEARTBEAT, as before). Rules 6a and 6b (NO_ROSTER, NO_FILE) come first,
unchanged. The continuous streams (trades, book_ticker, quotes, book_snapshot_25, derivative_ticker, hl_derivative_ticker, engine)
keep their silence thresholds; S02 to S08, the settings file (V3), the variant S01.own_silence_off of fires and every stamp rule are
edition 2's; stale is still S01 DOWN. The v3 docstring follows.
prod_STREAM_HEALTH_v3.py (SHP for the JUDGE lane, 5 Oct 2026 22:0xZ, board 1z). PAPER F258. = prod_STREAM_HEALTH_v2.py (7ba23dd2f6bb1592)
without the variant of the minute closed at e (S06.minute_at_e_off and its twins): the JUDGE's FOR SHP 21:53:32Z, "variant B is NOT
written at all: its candle is known only after e, so no honest stamp exists at as_of = e"; every other line as v2. The v2 docstring
follows, its variant sentence void. prod_STREAM_HEALTH_v2.py: THE PRODUCER STREAM_HEALTH, edition 2 = edition 1
(code/prod_STREAM_HEALTH_v1.py 5cb06f2907a8bf59, every line of S01 to S05 unchanged: O3 A) plus S06, S07 and S08, the partial-outage alarm
(owner O5 A; the minute closed at e - 60 s: O-D A), from registers/CARD_STREAM_HEALTH_V2.md (its part 3 rules, marked '# M:r<n>_<name>';
rules 17 to 27 are edition 2's) and registers/SETTINGS_STREAM_HEALTH_V2.tsv.
S06: the roster coins whose recorded trades in the minute closed at e - 60 s are fewer than Binance's 1-minute candle count of that
minute; S07: their names, ',' joined, NONE; S08: the trades short (the sum of candle count less recorded count). Beside, switched off
(O-D B): S06.minute_at_e_off, S07.minute_at_e_off, S08.minute_at_e_off, the minute closed at e. The trades are read through
prod_reader_trades_v1 from the recording's packs (packs_l0b, never packs_l0b_fill); the candles from X/<D>/klines/<SYM>_<day>.json
(X: the klines argument, else VOLAT_KLINES, else ${DATA_DRIVE}/judge_scratch/extcheck, else ~/mnt/WDBLACK/judge_scratch/extcheck).
The edition 1 docstring follows.
Is each stream alive at a moment e. 10 streams: trades, book_ticker, quotes, book_snapshot_25, derivative_ticker, liquidations,
hl_derivative_ticker (the 7 coin streams, over the week's roster), gdelt, fires, engine (market streams). Each stream is read only
through its reader (code/prod_reader_<stream>_v<n>.py), and only the arrival of each row; the engine's heartbeat log
(VA/db/data_storage/feed_health_<D>.jsonl) has no reader yet and is read here (card OPEN-3).
THE TWO CALLS (one function under both, so they cannot disagree):
  day(D, ...)  -> ({name: [row]}, manifest): every setting at the 1,440 minute ends of D (as_of D 00:00 + k minutes)
  at(e_us, ...) -> ({name: [row]}, manifest): every setting at the moment e itself (the call a live system makes)
  name: S01 (state ALIVE, QUIET or DOWN), S02 (seconds since the stream's last row), S03 (roster coins silent beyond the coin gap;
  continuous coin streams), S04 (their names, ',' joined, NONE), S05 (MARKET: streams DOWN), S01.own_silence_off (fires, switched off),
  S06, S07, S08 and their 3 variants (the stream trades)
  row: (stream id or MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags)
  stamp_rows(name, rows, manifest, D) gives the 8 stamps through code/prod_stamper_v2.py.
ROOTS: store (binance-futures), hl_store (hyperliquid), forensics (the roster; VA = its parent: the engine's logs, the GDELT pull),
klines (edition 2) and packs: {stream: folder} or one root holding the readers' folders (trades_v1, book_ticker_v2, quotes_v2,
book_snapshot_25_v1, derivative_ticker_v2, reader_v7, hl_derivative_ticker_v1, news_v1, fire_list_v1). No clock, no randomness, no
file written but the readers' packs: the same files give the same rows.
  python3 -c "import prod_STREAM_HEALTH_v4 as P; out, man = P.day('20260917', packs='${DATA_DRIVE}/...', workers=4)" (from code/)"""
import csv, datetime, gzip, hashlib, json, os
from decimal import Decimal
import numpy as np
import paths_v1 as PT
import prod_stamper_v2 as ST
import prod_reader_trades_v1 as R_TR
import prod_reader_book_ticker_v2 as R_BT
import prod_reader_quotes_v2 as R_QU
import prod_reader_book_snapshot_25_v1 as R_BS
import prod_reader_derivative_ticker_v2 as R_DT
import prod_reader_liquidations_v7 as R_LQ
import prod_reader_hl_derivative_ticker_v1 as R_HL
import prod_reader_news_v1 as R_NW
import prod_reader_fire_list_v1 as R_FL

US = 1_000_000; MIN = 60 * US; DAY = 86400 * US
HERE = os.path.dirname(os.path.abspath(__file__))
SETTINGS = os.path.join(HERE, '..', 'registers', 'SETTINGS_STREAM_HEALTH_V3.tsv')
COIN_STREAMS = ['trades', 'book_ticker', 'quotes', 'book_snapshot_25', 'derivative_ticker', 'liquidations', 'hl_derivative_ticker']
CONT = ['trades', 'book_ticker', 'quotes', 'book_snapshot_25', 'derivative_ticker', 'hl_derivative_ticker']
MARKET_STREAMS = ['gdelt', 'engine', 'fires']                                 # the engine before the fires: rule 8 reads it
EVENT = ['liquidations', 'gdelt', 'fires']                                   # M:r28_event_streams (edition 3)
SOURCE = {'liquidations': ['trades', 'book_ticker', 'derivative_ticker'], 'fires': ['engine'], 'gdelt': []}   # M:r28_source_of_each
STREAMS = COIN_STREAMS + MARKET_STREAMS
PACKDIR = dict(trades='trades_v1', book_ticker='book_ticker_v2', quotes='quotes_v2', book_snapshot_25='book_snapshot_25_v1',
               derivative_ticker='derivative_ticker_v2', liquidations='reader_v7', hl_derivative_ticker='hl_derivative_ticker_v1',
               gdelt='news_v1', fires='fire_list_v1')
GDELT_LAG = 15 * MIN                                                                         # M:r0_gdelt_stamp_plus_15_min
THIS = os.path.abspath(__file__)
PRODUCER = [THIS, os.path.abspath(ST.__file__)] + [os.path.abspath(m.__file__) for m in (R_TR, R_BT, R_QU, R_BS, R_DT, R_LQ, R_HL, R_NW, R_FL)]


def d0(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def shift(D, k):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)
    return d.strftime('%Y%m%d')


def day_of(us):
    return datetime.datetime.fromtimestamp(us // US, datetime.timezone.utc).strftime('%Y%m%d')


def secs(us):
    """microseconds as exact seconds, no trailing zeros: 125500000 -> '125.5', 60000000 -> '60'"""
    q, r = divmod(int(us), US)
    return str(q) if r == 0 else ('%d.%06d' % (q, r)).rstrip('0')


def us_of(s):
    return int(Decimal(str(s)) * US)


def _kv(cell):
    out = {}
    for x in (cell or '').split(';'):
        if x.strip():
            k, _, v = x.partition('='); out[k.strip()] = v.strip()
    return out


def settings(path=None):
    """{'alive': {stream: us}, 'down': {stream: us}, 'gap': {stream: us}, 'status': ..., 'file': path, 'sha16': ...}"""
    p = path or SETTINGS
    rows = {r['setting']: r for r in csv.DictReader((l for l in open(p) if not l.startswith('#')), delimiter='\t')}
    for s in ('S01', 'S02', 'S03', 'S04', 'S05', 'S06', 'S07', 'S08'):
        if s not in rows:
            raise SystemExit('SETTINGS %s has no %s: refused' % (p, s))
    al, dn, gp = _kv(rows['S01']['alive_s']), _kv(rows['S01']['down_s']), _kv(rows['S03']['coin_gap_s'])
    for s in STREAMS:
        if s not in al or s not in dn:
            raise SystemExit('SETTINGS %s: no alive_s or down_s for %s: refused' % (p, s))
    for s in CONT:
        if s not in gp:
            raise SystemExit('SETTINGS %s: no coin_gap_s for %s: refused' % (p, s))
    return dict(alive={s: us_of(al[s]) for s in STREAMS}, down={s: us_of(dn[s]) for s in STREAMS}, gap={s: us_of(gp[s]) for s in CONT},
                down_s={s: dn[s] for s in STREAMS}, status=rows['S01'].get('status', ''), file=p, sha16=ST.sha16(p))


def monday(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:]))
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


def roster(D, forensics=None):
    """(path, sha16, [(coin, binance symbol)]) of the week's roster, or None (A1's rule)"""
    p = os.path.join(forensics or PT.FOR, 'knowledge', 'roster', 'ROSTER_%s.csv' % monday(D))
    if not os.path.exists(p):
        return None                                                                          # M:r6a_no_roster
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return p, ST.sha16(p), [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in rows]   # M:r14_roster_symbols


def pdir(packs, stream):
    if isinstance(packs, dict):
        return packs.get(stream)
    if packs:
        return os.path.join(packs, PACKDIR[stream])
    return None


S6 = ('S06', 'S07', 'S08')


def _first(env, *cands):
    v = os.environ.get(env)
    if v:
        return v
    for c in cands:
        c = os.path.expanduser(c)
        if os.path.isdir(c):
            return c
    return os.path.expanduser(cands[-1])


KLINES = _first('VOLAT_KLINES', '${DATA_DRIVE}/judge_scratch/extcheck', '~/mnt/WDBLACK/judge_scratch/extcheck')


def klines(sym, D, root=None, expected=None):
    """rule 20: {day: {open_us: trade count} or None (no file)} of the coin's klines files of D-1 and D in X/<D>/klines, {path: sha16}"""
    X = root or KLINES; ex = expected or {}; out, src = {}, {}
    for day in (shift(D, -1), D):
        p = os.path.join(X, D, 'klines', '%s_%s.json' % (sym, day))
        if not os.path.exists(p):
            out[day] = None; continue                                                        # M:r20_no_klines_file
        h = ST.sha16(p); n = os.path.basename(p)
        if n in ex and ex[n] != h:
            raise R_TR.ChecksumError('%s is %s, expected %s' % (n, h, ex[n]))               # M:r20_checksum
        src[p] = h
        try:
            with open(p) as f:
                js = json.load(f)
        except ValueError:
            js = None
        out[day] = {int(c[0]) * 1000: int(c[8]) for c in js} if isinstance(js, list) else {}   # M:r20_open_time_field_0_count_field_8
    return out, src


def _minutes(P):
    """per point e: the close of the minute read (rule 18): the latest minute close at or before e - 60 s"""
    return [((int(e) - MIN) // MIN) * MIN for e in P]                                         # M:r18_closed_by_e_less_60


def _ok_rows(keep, day):
    """rule 21: one file's rows, bad and dup left out, sorted by stamp: (t, arr)"""
    k = keep.get(day)
    if k is None:
        return np.zeros(0, np.int64), np.zeros(0, np.int64)
    t, arr, bad, dup = k
    ok = ~np.asarray(bad, bool)                                                               # M:r21_bad_left_out
    ok &= ~np.asarray(dup, bool)                                                              # M:r21_dup_left_out
    t = np.asarray(t, np.int64)[ok]; a = np.asarray(arr, np.int64)[ok]
    o = np.argsort(t, kind='stable')
    return t[o], a[o]


def _count(F, c, e):
    """rule 21: the rows of one file stamped in the minute [c - 60 s, c), received by e"""
    t, a = F
    lo = np.searchsorted(t, c - MIN, side='left')                                             # M:r21_from_the_minute_start
    hi = np.searchsorted(t, c, side='left')                                                   # M:r21_before_the_next_minute
    return int(np.count_nonzero(a[lo:hi] <= e))                                               # M:r21_received_by_e


def _short_task(coin, sym, D, P, keep, kw):
    """rules 18 to 21 for one coin at each point: the candle count (None: no candle) and the recorded count of the minute read (A)"""
    kl, src = klines(sym, D, kw.get('klines'), kw.get('expected'))
    F = [_ok_rows(keep, shift(D, -1)), _ok_rows(keep, D)]
    cA = _minutes(P); out = {}
    for tag, cs in (('A', cA),):
        K, R = [], []
        for c, e in zip(cs, P):
            f = kl.get(day_of(c - MIN))
            K.append(None if f is None else f.get(c - MIN))                                   # M:r20_candle_opening_at_a
            R.append(_count(F[0], c, int(e)) + _count(F[1], c, int(e)))                       # M:r21_both_files_next_day_counted
        out['k' + tag] = K; out['r' + tag] = R
    return out, src

def _arr(a):
    a = np.asarray(a, dtype=np.int64)
    return np.sort(a[a >= 0])                                                                # M:r1_every_row_that_arrived


def coin_day(stream, coin, sym, D, store=None, hl_store=None, packs=None, expected=None, keep=None):
    """(has_file, sorted arrivals, {source path: sha16}) of one coin's stream on day D, through the stream's reader"""
    st = store or R_TR.STORE; pk = pdir(packs, stream); ex = expected or {}
    if stream == 'trades':
        rd = R_TR.TradesReader(coin, store=st, expected=ex, symbol=sym, packs=pk); d = rd.pack(D)
        if keep is not None:
            keep[D] = (d['t'], d['arr'], d['bad'], d['dup'])                                  # M:r17_trades_through_its_reader
        return bool(d['meta']['has']), _arr(d['arr']), dict(rd.sources)
    if stream in ('book_ticker', 'quotes'):
        M = R_BT if stream == 'book_ticker' else R_QU
        rd = (M.BookTickerReader if stream == 'book_ticker' else M.QuotesReader)(coin, store=st, expected=ex, symbol=sym, packs=pk)
        d = rd.pack(D); a = _arr(d['arr']); h = d['meta']['status'] != 'NO_FILE'; src = dict(rd.sources); rd.forget(D)
        return h, a, src
    if stream == 'book_snapshot_25':
        rd = R_BS.BookReader(coin, store=st, expected=ex, symbol=sym, packs=pk); d = rd.pack(D)
        return d['meta']['state'] != 'NO_FILE', _arr(d['arr']), dict(rd.sources)
    if stream == 'derivative_ticker':
        rd = R_DT.DerivativeTickerReader(coin, store=st, expected=ex, symbol=sym, packs=pk); d = rd.pack(D)
        return d['meta']['status'] != 'NO_FILE', _arr(d['arr']), dict(rd.sources)
    if stream == 'hl_derivative_ticker':
        hs = hl_store or os.path.join(os.path.dirname(st), 'hyperliquid')
        rd = R_HL.HlDerivativeTickerReader(coin, store=hs, expected=ex, symbol=sym, packs=pk); d = rd.pack(D)
        return d['meta']['status'] != 'NO_FILE', _arr(d['arr']), dict(rd.sources)
    if stream == 'liquidations':
        rd = R_LQ.LiqReader(coin, store=st, expected=ex, symbol=sym, packs=pk); d = rd.liquidations(D)
        return bool(d['has_usdt'] or d['has_usdc']), _arr(d['arr']), dict(rd.sources)
    raise ValueError(stream)


def market_day(stream, D, forensics=None, va=None, packs=None, expected=None):
    """(has_file, sorted arrivals, {source path: sha16}) of a market stream on day D"""
    fo = forensics or PT.FOR; ex = expected or {}
    if stream == 'gdelt':
        pull = os.path.join(va or os.path.dirname(os.path.abspath(fo)), 'volat_archive', 'pulled_20260807')
        rd = R_NW.NewsReader(for_root=fo, pull=pull, packs=pdir(packs, 'gdelt'), expected=ex); g = rd.gdelt(D)
        if not g['meta']['has']:
            return False, np.zeros(0, np.int64), dict(rd.sources)
        st = np.asarray(g['s_t'], dtype=np.int64)[np.asarray(g['s_rows']) > 0]
        return True, np.sort(st + GDELT_LAG), dict(rd.sources)                                # M:r0_gdelt_batch_with_rows_readable_at_plus_15
    if stream == 'fires':
        rd = R_FL.FireListReader(for_root=fo, packs=pdir(packs, 'fires'), expected=ex); d = rd.pack('engine', D)
        a = d['arr'] if 'arr' in d else d['t']
        return bool(d['meta']['has']), _arr(a), dict(rd.sources)
    if stream == 'engine':
        return heartbeat(D, va or os.path.dirname(os.path.abspath(fo)), ex)
    raise ValueError(stream)


def heartbeat(D, va, expected=None):
    """the engine's heartbeat log of D (no reader yet, card OPEN-3): every line's t, in microseconds; a line with no readable t is
    no row. (has_file, sorted arrivals, {path: sha16})"""
    ds = os.path.join(va, 'db', 'data_storage')
    for n in ('feed_health_%s.jsonl' % D, 'feed_health_%s.jsonl.gz' % D):
        p = os.path.join(ds, n)
        if os.path.exists(p):
            h = ST.sha16(p)
            if n in (expected or {}) and expected[n] != h:
                raise R_FL.ChecksumError('%s is %s, expected %s' % (n, h, expected[n]))       # M:r15_checksum
            fh = gzip.open(p, 'rt') if n.endswith('.gz') else open(p)
            ts = []
            for line in fh:
                try:
                    ts.append(int(Decimal(repr(float(json.loads(line)['t']))) * US))
                except Exception:
                    pass
            fh.close()
            return True, np.sort(np.array(ts, dtype=np.int64)), {os.path.realpath(p) if os.path.islink(p) else p: h}
    return False, np.zeros(0, np.int64), {}


def _last(arr, P):
    """the latest arrival at or before each point of P, -1 when none"""
    if len(arr) == 0:
        return np.full(len(P), -1, np.int64)
    i = np.searchsorted(arr, P, side='right') - 1                                           # M:r1_received_by_e
    return np.where(i >= 0, arr[np.maximum(i, 0)], -1).astype(np.int64)


def _task(args):
    """one coin of one coin stream, or one market stream: its D-1 and D read once, the last arrival at each point"""
    stream, coin, sym, D, P, kw = args; P = np.asarray(P, dtype=np.int64); out = dict(stream=stream, coin=coin, src={})
    keep = {} if stream == 'trades' else None
    for k, day in (('m1', shift(D, -1)), ('d', D)):
        if stream in COIN_STREAMS:
            h, a, s = coin_day(stream, coin, sym, day, kw.get('store'), kw.get('hl_store'), kw.get('packs'), kw.get('expected'), keep)
        else:
            h, a, s = market_day(stream, day, kw.get('forensics'), kw.get('va'), kw.get('packs'), kw.get('expected'))
        out['has_' + k] = h; out['last_' + k] = _last(a, P); out['src'].update(s)
    out['last'] = np.maximum(out['last_m1'], out['last_d'])                                 # M:r2_last_row_of_D1_and_D
    del out['last_m1'], out['last_d']
    if stream == 'trades':
        sh, s = _short_task(coin, sym, D, [int(x) for x in P], keep, kw); out.update(sh); out['src'].update(s)   # M:r17_s06_from_the_trades_task
    return out


def _silence(P, last, has_m1, D):
    """rule 4: e - L(e), or e - B when no row is known (B = D-1 00:00 when D-1 has a file, else D 00:00)"""
    B = d0(shift(D, -1)) if has_m1 else d0(D)                                               # M:r3_start_of_read
    return np.where(last >= 0, P - last, P - B)                                             # M:r4_silence


def _state(s, last, alive_us, down_us):
    """rule 6c to 6e: DOWN beyond down_s; ALIVE when a row arrived in [e - alive_s, e]; QUIET otherwise"""
    return ['DOWN' if x > down_us else ('ALIVE' if (l >= 0 and x <= alive_us) else 'QUIET') for x, l in zip(s, last)]   # M:r6c_down_beyond M:r6d_alive_closed M:r6e_quiet


def event_state(s, alive, src):
    """rule 28 (edition 3): an event stream's S01 at e (rules 6a, 6b first), never DOWN by its own silence. alive: its own row arrived in
    [e - alive_s, e]; src: [(source stream, its S01 at e or 'EMPTY')]; DOWN when any source stream with a value is DOWN (OPEN-8 B).
    (state, flags)"""
    if alive:
        return 'ALIVE', ''                                                                    # M:r28a_own_row_alive
    if not SOURCE[s]:
        return 'QUIET', ''                                                                    # M:r28d_no_source_never_down
    have = [(x, v) for x, v in src if v != 'EMPTY']
    if not have:
        return 'QUIET', ('NO_HEARTBEAT' if s == 'fires' else 'NO_SOURCE')                     # M:r28c_source_empty
    down = sorted(x for x, v in have if v == 'DOWN')
    if down:
        return 'DOWN', ''                                                                     # M:r28b_any_source_down
    return 'QUIET', ''                                                                        # M:r28d_source_alive_quiet


def evaluate(D, P, kw, workers=1):
    """every setting at the points P (sorted microseconds inside D): {name: [row]}, manifest text"""
    cfg = settings(kw.get('settings_file')); ro = roster(D, kw.get('forensics'))
    tasks = []
    if ro is not None:
        for s in COIN_STREAMS:
            tasks += [(s, c, sym, D, list(P), kw) for c, sym in ro[2]]
    tasks += [(s, None, None, D, list(P), kw) for s in MARKET_STREAMS]
    if workers > 1 and len(tasks) > 1:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(workers) as ex:
            res = list(ex.map(_task, tasks, chunksize=1))
    else:
        res = [_task(t) for t in tasks]
    src = {}
    for r in res:
        src.update(r['src'])
    P = np.asarray(P, dtype=np.int64); n = len(P); out = {k: [] for k in ('S01', 'S02', 'S03', 'S04', 'S05', 'S01.own_silence_off') + S6}
    st_of = {}
    for s in STREAMS:
        mine = [r for r in res if r['stream'] == s]
        dn, al = cfg['down'][s], cfg['alive'][s]
        if s in COIN_STREAMS and ro is None:
            for k in range(n):
                for name in ('S01', 'S02') + (('S03', 'S04') if s in CONT else ()) + (S6 if s == 'trades' else ()):
                    out[name].append((s, int(P[k]), None, int(P[k]), False, 'NO_ROSTER', ''))  # M:r6a_no_roster
            st_of[s] = [('EMPTY', 'NO_ROSTER', int(P[k])) for k in range(n)]
            continue
        has_d = any(r['has_d'] for r in mine); has_m1 = any(r['has_m1'] for r in mine)
        if not has_d:
            for k in range(n):
                for name in ('S01', 'S02') + (('S03', 'S04') if s in CONT else ()) + (S6 if s == 'trades' else ()):
                    out[name].append((s, int(P[k]), None, int(P[k]), False, 'NO_FILE', ''))   # M:r6b_no_file_of_D
                if s == 'fires':
                    out['S01.own_silence_off'].append((s, int(P[k]), None, int(P[k]), False, 'NO_FILE', ''))
            st_of[s] = [('EMPTY', 'NO_FILE', int(P[k])) for k in range(n)]
            continue
        last = np.max(np.vstack([r['last'] for r in mine]), axis=0)                         # M:r2_market_wide_last_row
        sil = _silence(P, last, has_m1, D); state = _state(sil, last, al, dn)
        ka = [int(last[k]) if last[k] >= 0 else int(P[k]) for k in range(n)]
        flags = [''] * n; own = list(state)
        if s in EVENT:
            for k in range(n):
                state[k], flags[k] = event_state(s, bool(last[k] >= 0 and sil[k] <= al),
                                                 [(x, st_of[x][k][0]) for x in SOURCE[s]])   # M:r28_by_its_source M:r8b_fire_proves_alive
                if s == 'fires':
                    out['S01.own_silence_off'].append((s, int(P[k]), own[k], ka[k], own[k] == 'DOWN', None, ''))   # M:r8_v_own_silence
        for k in range(n):
            out['S01'].append((s, int(P[k]), state[k], ka[k], state[k] == 'DOWN', None, flags[k]))   # M:r12_stamps
            out['S02'].append((s, int(P[k]), secs(sil[k]) if last[k] >= 0 else None, ka[k], state[k] == 'DOWN',
                               None if last[k] >= 0 else 'NO_ROW', ''))                       # M:r5_seconds_exact M:r5_no_row
        st_of[s] = [(state[k], None, ka[k]) for k in range(n)]
        if s in CONT:
            gap = cfg['gap'][s]; missing = sorted(r['coin'] for r in mine if not r['has_d'])
            fl = ','.join('NO_FILE:%s' % c for c in missing)                                 # M:r9_coin_no_file_flagged
            for k in range(n):
                beyond = sorted(r['coin'] for r in mine if r['has_d'] and
                                (P[k] - (r['last'][k] if r['last'][k] >= 0 else (d0(shift(D, -1)) if r['has_m1'] else d0(D))) > gap))   # M:r7_coin_silence M:r9_beyond_coin_gap
                out['S03'].append((s, int(P[k]), len(beyond), ka[k], state[k] == 'DOWN', None, fl))
                out['S04'].append((s, int(P[k]), ','.join(beyond) if beyond else 'NONE', ka[k], state[k] == 'DOWN', None, fl))   # M:r10_names
        if s == 'trades':
            _s06(out, mine, P)                                                                # M:r19_to_r25
    for k in range(n):
        cnt = 0; fl = []; kn = []
        for s in STREAMS:
            v, why, ka = st_of[s][k]
            if v == 'EMPTY':
                fl.append('%s:%s' % (why, s)); continue                                     # M:r11_empty_stream_flagged
            cnt += v == 'DOWN'; kn.append(ka)                                                 # M:r11_count_down
        out['S05'].append(('MARKET', int(P[k]), cnt, max(kn) if kn else int(P[k]), cnt >= 1, None, ','.join(sorted(fl))))
    return out, manifest(D, cfg, ro, src)


def _s06(out, mine, P):
    """rules 19 to 24: S06 to S08 of the stream trades (it has a file of D), from the coins' task results"""
    nofile = ['NO_FILE:%s' % r['coin'] for r in mine if not r['has_d']]                       # M:r19_no_file_left_out
    have = [r for r in mine if r['has_d']]
    for tag, names in (('A', S6),):
        for k in range(len(P)):
            e = int(P[k]); nok = []; short = []
            for r in have:
                kk = r['k' + tag][k]
                if kk is None:
                    nok.append('NO_KLINES:%s' % r['coin']); continue                         # M:r20_no_candle_left_out
                if r['r' + tag][k] < kk:                                                     # M:r22_short
                    short.append((r['coin'], kk - r['r' + tag][k]))
            if len(nok) == len(have):
                for nm in names:
                    out[nm].append(('trades', e, None, e, False, 'NO_KLINES', ''))           # M:r23_no_candle_empty
                continue
            fl = ','.join(sorted(nofile + nok))                                               # M:r24_flags
            who = sorted(c for c, _ in short)                                                  # M:r23_names_sorted
            out[names[0]].append(('trades', e, len(short), e, False, None, fl))               # M:r23_s06 M:r24_known_at_e_not_stale
            out[names[1]].append(('trades', e, ','.join(who) if who else 'NONE', e, False, None, fl))   # M:r23_s07
            out[names[2]].append(('trades', e, sum(x for _, x in short), e, False, None, fl))  # M:r23_s08

def manifest(D, cfg, ro, src):
    """the day's manifest text: the settings file, the roster and every file read, each with sha16"""
    L = ['settings\t%s\t%s' % (os.path.basename(cfg['file']), cfg['sha16']), 'status\t%s' % cfg['status']]
    L.append('roster\t%s\t%s' % ((os.path.basename(ro[0]), ro[1]) if ro else ('NONE', '')))
    L += sorted('source\t%s\t%s' % (os.path.basename(p), h) for p, h in src.items())
    return '\n'.join(L) + '\n'


def _kw(store, hl_store, packs, forensics, va, expected, settings_file, klines=None):
    return dict(store=store, hl_store=hl_store, packs=packs, forensics=forensics, va=va, expected=expected, settings_file=settings_file, klines=klines)


def day(D, store=None, hl_store=None, packs=None, forensics=None, va=None, workers=1, expected=None, settings_file=None, klines=None):
    """every setting at the 1,440 minute ends of D: ({name: [row]}, manifest text)"""
    P = [d0(D) + k * MIN for k in range(1440)]                                               # M:r13_day_call
    return evaluate(D, P, _kw(store, hl_store, packs, forensics, va, expected, settings_file, klines), workers)


def at(e_us, store=None, hl_store=None, packs=None, forensics=None, va=None, workers=1, expected=None, settings_file=None, klines=None):
    """every setting at the moment e itself: ({name: [row]}, manifest text); at a minute end it equals day()"""
    D = day_of(int(e_us))
    return evaluate(D, [int(e_us)], _kw(store, hl_store, packs, forensics, va, expected, settings_file, klines), workers)   # M:r13_at_the_moment


def stamp_rows(name, rows, manifest_text, D, entry_us=None, settings_file=None):
    """the 8 stamps of each row through the stamper: max_staleness = the stream's down_s (S05: none)"""
    cfg = settings(settings_file)
    src = [('SOURCE_STREAM_HEALTH_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    out = []
    for who, P, v, ka, st, rs, fl in rows:
        ms = None if who == 'MARKET' else float(Decimal(cfg['down_s'][who]))
        out.append(ST.stamp('%s:%s' % (name, who), v, PRODUCER + [cfg['file']], src, P, ka, entry_us, ms, st, rs, [x for x in fl.split(',') if x]))
    return out


if __name__ == '__main__':
    import sys, time
    t0 = time.time(); a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    if a[0] == 'day':
        out, man = day(a[1], packs=a[2] if len(a) > 2 else None, workers=int(a[3]) if len(a) > 3 else 1)
    else:
        out, man = at(int(a[1]), packs=a[2] if len(a) > 2 else None)
    for k in sorted(out):
        print(k, len(out[k]), out[k][:2])
    print('%.1f s' % (time.time() - t0))
