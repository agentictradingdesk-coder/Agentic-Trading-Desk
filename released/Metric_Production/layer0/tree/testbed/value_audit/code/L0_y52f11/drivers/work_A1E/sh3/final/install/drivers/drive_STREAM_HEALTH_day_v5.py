#!/usr/bin/env python3
"""drive_STREAM_HEALTH_day_v5.py (A1E for the JUDGE, 7 Oct 2026, PAPER F258; FOR A1E 08:18:22Z: SH3's install row and day driver) =
drive_STREAM_HEALTH_day_v4.py (c62a19be86c0f623) on code/prod_STREAM_HEALTH_v4.py (STREAM_HEALTH edition 3, card rule 28: an event
stream is never DOWN by its own silence; DOWN when any source stream with a value is DOWN, OPEN-8 B; GDELT never DOWN, OPEN-9 A), with
T3's recompute reading rule 28 again (written here from registers/CARD_STREAM_HEALTH_V3.md, never through the producer): the
liquidations, gdelt and fires after rules 6a, 6b: ALIVE on a row of their own within alive_s, else DOWN when any of their source
streams with a value is DOWN (liquidations: trades, book_ticker, derivative_ticker; fires: engine; gdelt: none), else QUIET, flagged
NO_SOURCE (fires: NO_HEARTBEAT) when no source stream has a value; nothing else changed (argv as v4). The v4 docstring follows.
drive_STREAM_HEALTH_day_v4.py (SHP for the JUDGE lane, 5 Oct 2026 22:0xZ, board 1z). PAPER F258. = drive_STREAM_HEALTH_day_v3.py
(9670c48e118f647f) on code/prod_STREAM_HEALTH_v3.py: the variant of the minute closed at e is not written (the JUDGE, FOR SHP 21:53:32Z),
so the recompute and the counts leave it out too; nothing else changed. The v3 docstring follows.
drive_STREAM_HEALTH_day_v3.py: = drive_STREAM_HEALTH_day_v2.py
(SHL, 19ff052fbc9b9226) with the producer of edition 2 (code/prod_STREAM_HEALTH_v2.py: S06 to S08, the partial-outage alarm) and the
klines root (--klines, default the producer's: VOLAT_KLINES, else ${DATA_DRIVE}/judge_scratch/extcheck); and so that its checks cover
the new names: T4 knows their kinds; T3's recompute writes rules 17 to 25 again (the counts read with numpy straight from the trades
pack files the producer used, the candles straight from the klines JSON; never through the producer); --census <KLINE_CMP_V2.tsv>
compares S06, S07 and S08 at every minute end with TRF's census (the coins short in the minute closed at e - 60 s and their trades
short); --ed1 <edition 1's built l0b file> compares every row of S01 to S05 and S01.own_silence_off with it (O3 A). The l0b file is
written only when T3, the census and the edition 1 checks (those asked) have 0 differences and T4 0 faults. Arguments as v2 (DB2's argv
unchanged: {D} --ro <root> --own <root> --workers 4 --t3 --l0b-root <root>). The v2 docstring follows.
drive_STREAM_HEALTH_day_v2.py = edition 1 (a186bd1daccecf7c) with the spot check read by measure_silence_v1.raw (edition 1 held a BTC book_ticker day as 25 million Python strings). drive_STREAM_HEALTH_day_v1.py (SHL for the JUDGE lane, 5 Oct 2026). PAPER F258. One day D of STREAM_HEALTH on the runner:
(1) the packs: each coin stream reads a read-only root (--ro: packs_l0b, or another lane's pack folder) only when every roster coin's
pack of D-1 and D is there and fresh by its reader's own rule (book_ticker, quotes, the derivative tickers write nothing for a missing
file, so a missing file needs no pack), else its own folder (--own, where the reader builds); GDELT and the fire list always --own;
(2) day() through the producer, timed; its T5 hash (sha256 of repr(sorted(out.items())), as the l0b drivers);
(3) T4: every row stamped through stamp_rows (the stamper refuses a value beside a reason and a known_at after as_of), every
value checked against its kind (a state word, seconds, a count, names, empty with a reason);
(4) T3: every row against an independent recompute (the card's rules written again here, the arrivals read with numpy straight from
the pack files the producer used and from the raw logs and GDELT lines, never through the readers or the producer);
(5) the raw spot check: for BTC and the roster's last coin, every coin stream's pack arrivals equal the raw file's local_timestamp;
(6) with --l0b-root: the l0b file through code/l0b_write_v1.py (only when T3 has 0 differences and T4 0 faults).
  python3 drive_STREAM_HEALTH_day_v3.py <D> --ro <root> --own <root> [--t3] [--spot] [--klines <root>] [--census <tsv>] [--ed1 <file>]
          [--l0b-root <root>] [--t5-recorded <h>] [--workers 4]"""
import argparse, csv, datetime, glob, gzip, hashlib, io, json, os, subprocess, sys, time
from decimal import Decimal
import numpy as np
CODE = next(p for p in ('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code',
                        os.path.expanduser('~/mnt/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')) if os.path.isdir(p))
sys.path.insert(0, CODE)
US = 1_000_000; MIN = 60 * US; DAY = 86400 * US


def sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def resolve(D, ro, own, P):
    """{stream: pack folder} and a report line per coin stream"""
    import prod_reader_trades_v1 as TR, prod_reader_book_ticker_v2 as BT, prod_reader_quotes_v2 as QU, prod_reader_book_snapshot_25_v1 as BS
    import prod_reader_derivative_ticker_v2 as DT, prod_reader_hl_derivative_ticker_v1 as HL, prod_reader_liquidations_v7 as LQ
    st = TR.STORE; hs = os.path.join(os.path.dirname(st), 'hyperliquid'); ro_ = P.roster(D)[2]; out = {}; rep = []
    for s in P.COIN_STREAMS:
        d = os.path.join(ro, P.PACKDIR[s]); bad = []
        for c, sym in ro_:
            base = sym[:-4]
            for day in (P.shift(D, -1), D):
                if s == 'trades':
                    ok = TR.pack_fresh(os.path.join(d, base, day + '.npz'), base, day, st)
                elif s in ('book_ticker', 'quotes'):
                    M = BT if s == 'book_ticker' else QU; p = M.path_of(st, sym, day)
                    ok = (not os.path.exists(p)) or M.pack_fresh(os.path.join(d, sym, day + '.npz'), p)
                elif s == 'book_snapshot_25':
                    ok = BS.pack_fresh(os.path.join(d, base, day + '.npz'), base, day, st)
                elif s in ('derivative_ticker', 'hl_derivative_ticker'):
                    M = DT if s == 'derivative_ticker' else HL; name = sym if s == 'derivative_ticker' else HL.hl_name(sym)
                    p = M.path_of(st if s == 'derivative_ticker' else hs, name, day)
                    ok = (not os.path.exists(p)) or os.path.exists(os.path.join(d, name, '%s_%s_%s.npz' % (day, M.sha16_bytes(open(p, 'rb').read()), M.MODULE_SHA16)))
                else:
                    ok = LQ.pack_fresh(os.path.join(d, base, day + '.npz'), base, day, st)
                if not ok:
                    bad.append('%s/%s' % (c, day))
        out[s] = d if not bad else os.path.join(own, P.PACKDIR[s])
        rep.append('PACKS %s: %s%s' % (s, out[s], (' (not in the read-only root: %s)' % ','.join(bad[:6])) if bad else ''))
    out['gdelt'] = os.path.join(own, 'news_v1'); out['fires'] = os.path.join(own, 'fire_list_v1')
    return out, rep


def t5_hash(out):
    return hashlib.sha256(repr(sorted(out.items())).encode()).hexdigest()[:16]


def t4(P, out, man, D):
    """every row stamped; every value of its kind; returns (rows stamped, faults)"""
    faults = []; n = 0
    kinds = {'S01': lambda v: v in ('ALIVE', 'QUIET', 'DOWN'), 'S01.own_silence_off': lambda v: v in ('ALIVE', 'QUIET', 'DOWN'),
             'S02': lambda v: isinstance(v, str) and Decimal(v) >= 0, 'S03': lambda v: isinstance(v, int) and v >= 0,
             'S04': lambda v: isinstance(v, str) and len(v) > 0, 'S05': lambda v: isinstance(v, int) and 0 <= v <= 10}
    for x in ('', '.minute_at_e_off'):                                                      # v3: edition 2's names
        kinds['S06' + x] = lambda v: isinstance(v, int) and v >= 0; kinds['S08' + x] = lambda v: isinstance(v, int) and v >= 0
        kinds['S07' + x] = lambda v: isinstance(v, str) and len(v) > 0
    for name, rows in out.items():
        try:
            st = P.stamp_rows(name, rows, man, D)
        except Exception as e:
            faults.append('%s: the stamper refused: %r' % (name, e)); continue
        n += len(st)
        for r, s in zip(rows, st):
            who, as_of, v, ka, stale, why, fl = r
            if (v is None) != (why is not None):
                faults.append('%s %s %d: value and reason' % (name, who, as_of))
            elif v is not None and not kinds[name](v):
                faults.append('%s %s %d: the value %r is not of its kind' % (name, who, as_of, v))
            if ka is None or ka > as_of:
                faults.append('%s %s %d: known_at %r' % (name, who, as_of, ka))
            if not all(s.get(k) not in (None, '') for k in ('producer', 'source', 'as_of', 'known_at')):
                faults.append('%s %s %d: a stamp missing' % (name, who, as_of))
    return n, faults


def _gz_or(p):
    if os.path.exists(p):
        return open(p, 'rb')
    if os.path.exists(p + '.gz'):
        return gzip.open(p + '.gz', 'rb')
    return None


def arrivals_t3(P, packs, s, coin, sym, day, store, hs, va):
    """(has file, sorted arrivals) read straight from the files: the raw file says whether there is a file; the pack's arr (numpy)"""
    base = sym[:-4]
    if s == 'liquidations':
        has = any(os.path.exists('%s/liquidations_%s%s_%s-%s-%s.csv.gz' % (store, base, q, day[:4], day[4:6], day[6:])) for q in ('USDT', 'USDC'))
        if not has:
            return False, np.zeros(0, np.int64)
        a = np.load(os.path.join(packs[s], base, day + '.npz'))['liq_arr']
    elif s == 'hl_derivative_ticker':
        b = sym[:-4]; name = 'k' + b[4:] if b.startswith('1000') else b
        p = '%s/derivative_ticker_%s_%s-%s-%s.csv.gz' % (hs, name, day[:4], day[4:6], day[6:])
        if not os.path.exists(p):
            return False, np.zeros(0, np.int64)
        g = sorted(glob.glob(os.path.join(packs[s], name, '%s_%s_*.npz' % (day, hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]))))
        a = np.load(g[-1])['arr']
    else:
        p = '%s/%s_%s_%s-%s-%s.csv.gz' % (store, s, sym, day[:4], day[4:6], day[6:])
        if not os.path.exists(p):
            return False, np.zeros(0, np.int64)
        if s == 'derivative_ticker':
            g = sorted(glob.glob(os.path.join(packs[s], sym, '%s_%s_*.npz' % (day, hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]))))
            a = np.load(g[-1])['arr']
        else:
            a = np.load(os.path.join(packs[s], base if s in ('trades', 'book_snapshot_25') else sym, day + '.npz'))['arr']
    a = np.asarray(a, np.int64)
    return True, np.sort(a[a >= 0])


def market_t3(s, day, va):
    """(has file, sorted arrivals) of gdelt, engine (heartbeat) and fires, read from the raw files"""
    ds = os.path.join(va, 'db', 'data_storage')
    if s in ('fires', 'engine'):
        fh = _gz_or(os.path.join(ds, ('layer2_fires_%s.jsonl' if s == 'fires' else 'feed_health_%s.jsonl') % day))
        if fh is None:
            return False, np.zeros(0, np.int64)
        ts = []
        for line in fh:
            try:
                ts.append(int(Decimal(str(json.loads(line)['t'])) * US))
            except Exception:
                pass
        fh.close()
        return True, np.sort(np.array(ts, np.int64))
    p = os.path.join(va, 'volat_archive', 'pulled_20260807', 'gdelt_raw', 'gdelt_gkg_filtered_%s.csv' % day)
    if not os.path.exists(p):
        return False, np.zeros(0, np.int64)
    d0 = int(datetime.datetime(int(day[:4]), int(day[4:6]), int(day[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US
    ok = set()
    with open(p, 'rb') as fh:
        for line in fh:
            rid = line.split(b'\t', 1)[0]; b = rid.split(b'-')[0] if b'-' in rid else b''
            if len(b) == 14 and b.isdigit():
                t = int(datetime.datetime.strptime(b.decode(), '%Y%m%d%H%M%S').replace(tzinfo=datetime.timezone.utc).timestamp()) * US
                if d0 <= t < d0 + DAY and (t - d0) % (900 * US) == 0:
                    ok.add(t)
    return True, np.array(sorted(x + 900 * US for x in ok), np.int64)


def secs(x):
    q, r = divmod(int(x), US)
    return str(q) if r == 0 else ('%d.%06d' % (q, r)).rstrip('0')


def recompute(P, D, packs, store, hs, va, sfile, kroot=None):
    """the card's rules on the arrivals of arrivals_t3 and market_t3: {name: {(who, as_of): (value, reason, known_at, stale, flags)}}"""
    rows = {r['setting']: r for r in csv.DictReader((l for l in open(sfile) if not l.startswith('#')), delimiter='\t')}
    kv = lambda c: {a.split('=')[0]: int(Decimal(a.split('=')[1]) * US) for a in c.split(';') if a}
    AL, DN, GP = kv(rows['S01']['alive_s']), kv(rows['S01']['down_s']), kv(rows['S03']['coin_gap_s'])
    d0 = int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US
    Dm = (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) - datetime.timedelta(days=1)).strftime('%Y%m%d')
    E = d0 + np.arange(1440, dtype=np.int64) * MIN
    ro = [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in csv.DictReader(l for l in open(P.roster(D)[0]) if not l.startswith('#'))]
    def last(a):
        i = np.searchsorted(a, E, side='right') - 1
        return np.where(i >= 0, a[np.maximum(i, 0)] if len(a) else 0, -1)
    R = {k: {} for k in ('S01', 'S02', 'S03', 'S04', 'S05', 'S01.own_silence_off')}; ST = {}
    for s in P.COIN_STREAMS + ['gdelt', 'engine', 'fires']:
        per = []
        for c, sym in (ro if s in P.COIN_STREAMS else [(None, None)]):
            hm, am = (arrivals_t3(P, packs, s, c, sym, Dm, store, hs, va) if c else market_t3(s, Dm, va))
            hd, ad = (arrivals_t3(P, packs, s, c, sym, D, store, hs, va) if c else market_t3(s, D, va))
            per.append((c, hm, hd, np.maximum(last(am), last(ad))))
        if not any(x[2] for x in per):
            for k in range(1440):
                for nm in ('S01', 'S02') + (('S03', 'S04') if s in GP else ()):
                    R[nm][(s, int(E[k]))] = (None, 'NO_FILE', int(E[k]), False, '')
                if s == 'fires':
                    R['S01.own_silence_off'][(s, int(E[k]))] = (None, 'NO_FILE', int(E[k]), False, '')
            ST[s] = ['EMPTY:NO_FILE'] * 1440; continue
        L = np.max(np.vstack([x[3] for x in per]), axis=0); B = (d0 - DAY) if any(x[1] for x in per) else d0
        sil = np.where(L >= 0, E - L, E - B)
        state = np.where(sil > DN[s], 'DOWN', np.where((L >= 0) & (sil <= AL[s]), 'ALIVE', 'QUIET')).astype(object)
        fl = [''] * 1440
        if s in ('liquidations', 'gdelt', 'fires'):                                          # v5: rule 28 (edition 3), read again
            own = state.copy(); src = {'liquidations': ('trades', 'book_ticker', 'derivative_ticker'), 'gdelt': (), 'fires': ('engine',)}[s]
            for k in range(1440):
                if L[k] >= 0 and sil[k] <= AL[s]:
                    state[k] = 'ALIVE'; continue                                             # 28a
                if not src:
                    state[k] = 'QUIET'; continue                                             # 28d: no source, never DOWN
                vals = [ST[x][k] for x in src if not ST[x][k].startswith('EMPTY:')]
                if not vals:
                    state[k] = 'QUIET'; fl[k] = 'NO_HEARTBEAT' if s == 'fires' else 'NO_SOURCE'; continue   # 28c
                state[k] = 'DOWN' if 'DOWN' in vals else 'QUIET'                             # 28b: any source stream DOWN
            if s == 'fires':
                for k in range(1440):
                    R['S01.own_silence_off'][(s, int(E[k]))] = (own[k], None, int(L[k]) if L[k] >= 0 else int(E[k]), own[k] == 'DOWN', '')
        ST[s] = list(state)
        for k in range(1440):
            ka = int(L[k]) if L[k] >= 0 else int(E[k]); dn = state[k] == 'DOWN'
            R['S01'][(s, int(E[k]))] = (state[k], None, ka, dn, fl[k])
            R['S02'][(s, int(E[k]))] = (secs(sil[k]), None, ka, dn, '') if L[k] >= 0 else (None, 'NO_ROW', ka, dn, '')
        if s in GP:
            miss = ','.join('NO_FILE:%s' % c for c in sorted(x[0] for x in per if not x[2]))
            for k in range(1440):
                bey = sorted(x[0] for x in per if x[2] and (E[k] - (x[3][k] if x[3][k] >= 0 else ((d0 - DAY) if x[1] else d0))) > GP[s])
                ka = int(L[k]) if L[k] >= 0 else int(E[k]); dn = state[k] == 'DOWN'
                R['S03'][(s, int(E[k]))] = (len(bey), None, ka, dn, miss)
                R['S04'][(s, int(E[k]))] = (','.join(bey) if bey else 'NONE', None, ka, dn, miss)
    for k in range(1440):
        n = 0; f = []; kn = []
        for s in P.COIN_STREAMS + ['gdelt', 'engine', 'fires']:
            v = ST[s][k]
            if v.startswith('EMPTY:'):
                f.append('%s:%s' % (v[6:], s)); continue
            n += v == 'DOWN'; kn.append(R['S01'][(s, int(E[k]))][2])
        R['S05'][('MARKET', int(E[k]))] = (n, None, max(kn) if kn else int(E[k]), n >= 1, ','.join(sorted(f)))
    if kroot is not None:
        recompute_s06(P, D, packs, store, kroot, R)                                          # v3: rules 17 to 25
    return R


def recompute_s06(P, D, packs, store, kroot, R):
    """rules 17 to 25 written again for the 1,440 minute ends: per coin, every counted row (bad and dup left out) of its trades packs of
    D-1 and D is put on the minute end that reads its minute (A: minute end = the minute's start + 120 s; B: + 60 s) when it arrived by
    that minute end; the candles straight from the klines JSON; writes R['S06'] .. R['S08.minute_at_e_off']"""
    d0 = int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US
    Dm = (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) - datetime.timedelta(days=1)).strftime('%Y%m%d')
    E = d0 + np.arange(1440, dtype=np.int64) * MIN
    ro = [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in csv.DictReader(l for l in open(P.roster(D)[0]) if not l.startswith('#'))]
    ymd = lambda d: '%s-%s-%s' % (d[:4], d[4:6], d[6:])
    have = []; nofile = []
    for c, sym in ro:
        if not os.path.exists('%s/trades_%s_%s.csv.gz' % (store, sym, ymd(D))):
            nofile.append(c); continue
        cnt = {'A': np.zeros(1440, np.int64), 'B': np.zeros(1440, np.int64)}
        for day in (Dm, D):
            if not os.path.exists('%s/trades_%s_%s.csv.gz' % (store, sym, ymd(day))):
                continue
            z = np.load(os.path.join(packs['trades'], sym[:-4], day + '.npz'), allow_pickle=False)
            ok = ~z['bad'].astype(bool) & ~z['dup'].astype(bool); t = z['t'].astype(np.int64)[ok]; a = z['arr'].astype(np.int64)[ok]
            j = (t - (d0 - DAY)) // MIN
            for tag, lag in (('A', 1438), ('B', 1439)):
                k = j - lag; sel = (k >= 0) & (k < 1440)
                k = k[sel]; sel2 = a[sel] <= d0 + k * MIN
                cnt[tag] += np.bincount(k[sel2], minlength=1440)
        kl = {}
        for day in (Dm, D):
            p = os.path.join(kroot, D, 'klines', '%s_%s.json' % (sym, day))
            try:
                js = json.load(open(p)) if os.path.exists(p) else None
            except ValueError:
                js = None
            kl.update({int(x[0]) * 1000: int(x[8]) for x in js} if isinstance(js, list) else {})
        cand = {tag: [kl.get(int(d0 - DAY + (k + lag) * MIN)) for k in range(1440)] for tag, lag in (('A', 1438), ('B', 1439))}
        have.append((c, cnt, cand))
    names = {'A': ('S06', 'S07', 'S08'), 'B': ('S06.minute_at_e_off', 'S07.minute_at_e_off', 'S08.minute_at_e_off')}
    for tag in ('A',):
        for nm in names[tag]:
            R[nm] = {}
        for k in range(1440):
            e = int(E[k])
            if not have:
                for nm in names[tag]:
                    R[nm][('trades', e)] = (None, 'NO_FILE', e, False, '')
                continue
            miss = [c for c, cnt, cand in have if cand[tag][k] is None]
            if len(miss) == len(have):
                for nm in names[tag]:
                    R[nm][('trades', e)] = (None, 'NO_KLINES', e, False, '')
                continue
            sh = sorted((c, cand[tag][k] - int(cnt[tag][k])) for c, cnt, cand in have if cand[tag][k] is not None and int(cnt[tag][k]) < cand[tag][k])
            fl = ','.join(sorted(['NO_FILE:%s' % c for c in nofile] + ['NO_KLINES:%s' % c for c in miss]))
            R[names[tag][0]][('trades', e)] = (len(sh), None, e, False, fl)
            R[names[tag][1]][('trades', e)] = (','.join(c for c, _ in sh) if sh else 'NONE', None, e, False, fl)
            R[names[tag][2]][('trades', e)] = (sum(x for _, x in sh), None, e, False, fl)
    return R

def census_cmp(P, D, out, path):
    """S06, S07, S08 at every minute end against TRF's census (KLINE_CMP_V2.tsv: one row per coin-minute that differs from Binance's
    candle; count_short = the candle's count less the recorded count): the roster coins with count_short > 0 in the minute closed at
    e - 60 s, their names and their trades short. Returns (rows compared, [differences])"""
    cs = {}
    with open(path) as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if int(r['count_short']) > 0:
                cs[(r['day'], r['coin'], r['minute'])] = int(r['count_short'])
    days = {k[0] for k in cs}
    ro = [r['coin'] for r in csv.DictReader(l for l in open(P.roster(D)[0]) if not l.startswith('#'))]
    by = {nm: {r[1]: r for r in out[nm] if r[0] == 'trades'} for nm in ('S06', 'S07', 'S08')}
    n = 0; diffs = []
    for e in sorted(by['S06']):
        s = datetime.datetime.fromtimestamp((e - 2 * MIN) // US, datetime.timezone.utc)
        dd, hm = s.strftime('%Y%m%d'), s.strftime('%H:%M')
        if dd not in days:
            diffs.append('CENSUS %s: the census holds no row of day %s' % (hm, dd)); continue
        sh = sorted((c, cs[(dd, c, hm)]) for c in ro if (dd, c, hm) in cs)
        want = (len(sh), ','.join(c for c, _ in sh) if sh else 'NONE', sum(x for _, x in sh))
        got = (by['S06'][e][2], by['S07'][e][2], by['S08'][e][2]); n += 1
        if got != want:
            diffs.append('CENSUS minute %s %s (read at %s): producer %r, census %r' % (dd, hm, datetime.datetime.fromtimestamp(e // US, datetime.timezone.utc).strftime('%H:%M'), got, want))
    return n, diffs


def ed1_cmp(out, path):
    """every row of S01 to S05 and S01.own_silence_off against edition 1's built l0b file, both in the l0b writer's own text form
    (l0b_write_v1._row). Returns (rows compared, [differences], rows only in edition 1's file)"""
    from l0b_write_v1 import _row
    names = ('S01', 'S02', 'S03', 'S04', 'S05', 'S01.own_silence_off'); old = {}
    with gzip.open(path, 'rt') as f:
        f.readline(); f.readline()
        for line in f:
            t = tuple(line.rstrip('\n').split('\t'))
            if t[0] in names:
                old[t[:3]] = t
    n = 0; diffs = []; seen = set()
    for nm in names:
        for r in out.get(nm, []):
            t = _row(nm, r); n += 1; seen.add(t[:3])
            if old.get(t[:3]) != t:
                diffs.append('ED1 %s: edition 2 %r, edition 1 %r' % ('/'.join(t[:3]), t[3:], (old.get(t[:3]) or ('MISSING',))[3:]))
    return n, diffs, len(set(old) - seen)

def compare(out, R):
    diffs = []; n = 0
    for name, rows in out.items():
        for who, as_of, v, ka, stale, why, fl in rows:
            n += 1; want = R.get(name, {}).get((who, as_of))
            got = (v, why, ka, bool(stale), fl or '')
            if want is None or tuple(want) != got:
                diffs.append('%s %s %s: producer %r, recompute %r' % (name, who, datetime.datetime.fromtimestamp(as_of // US, datetime.timezone.utc).strftime('%H:%M'), got, want))
    missing = sum(len(v) for v in R.values()) - n
    return n, diffs, missing


def raw_arr(p):
    """the raw file's local_timestamp column (measure_silence_v1.raw: gzip -dc | cut, read by pandas in chunks), sorted"""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import measure_silence_v1 as MS
    r = MS.raw(p)
    return np.sort(r[1]) if r is not None else np.zeros(0, np.int64)


def spot(P, D, packs, store, hs, va):
    ro = P.roster(D)[2]; coins = [ro[0], ro[-1]] if ro[0][0] == 'BTC' else [x for x in ro if x[0] == 'BTC'] + [ro[-1]]
    out = []
    for c, sym in coins:
        for s in P.COIN_STREAMS:
            has, a = arrivals_t3(P, packs, s, c, sym, D, store, hs, va)
            if s == 'liquidations':
                ps = ['%s/liquidations_%s%s_%s-%s-%s.csv.gz' % (store, sym[:-4], q, D[:4], D[4:6], D[6:]) for q in ('USDT', 'USDC')]
            elif s == 'hl_derivative_ticker':
                b = sym[:-4]; ps = ['%s/derivative_ticker_%s_%s-%s-%s.csv.gz' % (hs, 'k' + b[4:] if b.startswith('1000') else b, D[:4], D[4:6], D[6:])]
            else:
                ps = ['%s/%s_%s_%s-%s-%s.csv.gz' % (store, s, sym, D[:4], D[4:6], D[6:])]
            r = np.sort(np.concatenate([raw_arr(p) for p in ps if os.path.exists(p) and os.path.getsize(p) > 20] or [np.zeros(0, np.int64)]))
            out.append('SPOT %s %s: pack %d arrivals, raw %d: %s' % (c, s, len(a), len(r), 'EQUAL' if np.array_equal(a, r) else 'DIFFERENT'))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('D'); ap.add_argument('--ro', required=True); ap.add_argument('--own', required=True)
    ap.add_argument('--workers', type=int, default=4); ap.add_argument('--t3', action='store_true'); ap.add_argument('--spot', action='store_true')
    ap.add_argument('--l0b-root'); ap.add_argument('--t5-recorded'); ap.add_argument('--klines'); ap.add_argument('--census'); ap.add_argument('--ed1')
    a = ap.parse_args(); D = a.D; t0 = time.time()
    import prod_STREAM_HEALTH_v4 as P, prod_reader_trades_v1 as TR
    kroot = a.klines or P.KLINES
    store = TR.STORE; hs = os.path.join(os.path.dirname(store), 'hyperliquid'); va = os.path.dirname(P.PT.FOR); sfile = P.SETTINGS
    print('drive_STREAM_HEALTH_day_v5.py@%s; prod_STREAM_HEALTH_v4.py@%s; settings %s@%s; klines %s; day %s' % (sha16(__file__), sha16(P.THIS), os.path.basename(sfile), sha16(sfile), kroot, D), flush=True)
    packs, rep = resolve(D, a.ro, a.own, P)
    print('\n'.join(rep), flush=True)
    t1 = time.time(); out, man = P.day(D, store=store, hl_store=hs, packs=packs, va=va, workers=a.workers, klines=kroot); secs_day = time.time() - t1
    h = t5_hash(out); nrows = sum(len(v) for v in out.values())
    print('DAY %s: %d rows, %d names, %.1f s, T5 hash %s' % (D, nrows, len(out), secs_day, h), flush=True)
    for nm in ('S01', 'S05'):
        cnt = {}
        for r in out[nm]:
            cnt[(r[0], r[2] if r[2] is not None else 'EMPTY:' + r[5])] = cnt.get((r[0], r[2] if r[2] is not None else 'EMPTY:' + r[5]), 0) + 1
        print('COUNTS %s: %s' % (nm, '; '.join('%s %s %d' % (k[0], k[1], v) for k, v in sorted(cnt.items(), key=lambda x: (x[0][0], str(x[0][1]))))), flush=True)
    for x in ('',):                                                                         # v3: the alarm's day in one line (v4: no variant)
        s6 = [r for r in out['S06' + x] if r[2] is not None]; s8 = [r for r in out['S08' + x] if r[2] is not None]
        print('COUNTS S06%s: %d minute ends with a value, %d with a coin short, %d coin-minutes short, %d trades short, max %d coins; empty %s' % (x, len(s6), sum(1 for r in s6 if r[2] > 0), sum(r[2] for r in s6), sum(r[2] for r in s8), max([r[2] for r in s6] or [0]), sorted(set(r[5] for r in out['S06' + x] if r[2] is None))), flush=True)
    n4, f4 = t4(P, out, man, D)
    print('T4 %s: %d rows stamped, %d faults%s' % (D, n4, len(f4), (': ' + '; '.join(f4[:5])) if f4 else ''), flush=True)
    nd = None
    if a.t3:
        R = recompute(P, D, packs, store, hs, va, sfile, kroot); n3, d3, miss = compare(out, R); nd = len(d3) + miss
        print('T3 %s: %d rows compared, %d differences, %d rows only in the recompute' % (D, n3, len(d3), miss), flush=True)
        for x in d3[:25]:
            print('  ' + x)
    nc = ne = 0
    if a.census:
        n5, d5 = census_cmp(P, D, out, a.census); nc = len(d5)
        print('CENSUS %s: %d minute ends compared (S06, S07, S08 against %s), %d differences' % (D, n5, os.path.basename(a.census), nc), flush=True)
        for x in d5[:25]:
            print('  ' + x)
    if a.ed1:
        n6, d6, only6 = ed1_cmp(out, a.ed1); ne = len(d6) + only6
        print('ED1 %s: %d rows of S01 to S05 and S01.own_silence_off compared with %s (sha16 %s), %d differences, %d rows only in edition 1' % (D, n6, a.ed1, sha16(a.ed1), len(d6), only6), flush=True)
        for x in d6[:25]:
            print('  ' + x)
    if a.spot:
        print('\n'.join(spot(P, D, packs, store, hs, va)), flush=True)
    if a.l0b_root:
        if nd != 0 or f4 or nc or ne:
            raise SystemExit('NOT WRITTEN: T3 %s differences, T4 %d faults, census %d, edition 1 %d' % (nd, len(f4), nc, ne))
        from l0b_write_v1 import write_day_file
        info = write_day_file(D, 'STREAM_HEALTH', P.THIS, out, seconds=secs_day, t5_hash=h, t5_recorded=a.t5_recorded, root=a.l0b_root)
        print('L0B %s' % json.dumps(info, sort_keys=True), flush=True)
    print('DONE %s in %.1f s' % (D, time.time() - t0))


if __name__ == '__main__':
    main()
