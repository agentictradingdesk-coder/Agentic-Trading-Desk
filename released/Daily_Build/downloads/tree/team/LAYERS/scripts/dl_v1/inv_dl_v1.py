#!/usr/bin/env python3
"""inv_dl_v1.py (LAYERS, 20 Oct 2026, PAPER F258; kanban 6.5. The owner 08:43 Berlin: YES for the downloads 20 Jul to 19 Oct; 08:44 Berlin:
the year's 52 coins to 5 Oct, the live 80-coin roster from 6 Oct and every day after). READ ONLY: every file is looked for by its EXACT
path (os.stat), no folder is listed, nothing is downloaded; it writes only its own out files (opened 'x', never over a file).
WHAT IT ANSWERS: which raw files the build days A..B need that are not on the drives, per source:
  T  Seller (binance-futures: the 6 streams and the USDC liquidations; hyperliquid derivative_ticker): the names the year's raw roll
     (raw_roll_year_v5, pinned: its windows(), groups(), names(), the same names its check asks, the onboard guard and the bad raw list)
     gives for every build day D of A..B, the coins of D = the year roster's coins PLUS, when the week of D+1 is the week of --switch or
     later, that week's live roster (a superset of the roll's union of the weeks a window touches; the live lists never drop a coin).
     A named file of a day after B is TOMORROW (counted, not asked); of a day before A, BEFORE_A (named, outside the yes).
     Absent: NOSUCH (the ledger's NOSUCH row or a --nosuch file names it: Seller has none), NOT_ON_SELLER (the symbol is not in the
     exchange details or the day is outside its window), else MISSING: a row of MANIFEST_T.csv (seller_pull_v6's form). A USDC or HL
     file absent and not on Seller is only counted (not every coin has one).
  D  Deribit DVOL (VOLX): <seller>/deribit/deribit_dvol_<CUR>_<YYYY-MM-DD>.csv.gz, each --dvol currency, each day of A..B.
  G  aggTrades (FLOWX, LIQX): <agg>/<SYM>-aggTrades-<YYYY-MM-DD>.zip or the month's <SYM>-aggTrades-<YYYY-MM>.zip, per coin-day of the
     day's roster (the year's coins before --switch, the live roster of D's week from it; the onboard guard), days A..B.
  M  Binance metrics (POSX): <metrics>/<SYM>-metrics-<YYYY-MM-DD>.zip, the same coin-days as G.
  F  the trades fill's Binance files (extcheck_fetch_v1's kinds klines, trades_checksum, trades) for every trades coin-day of T in A..B:
     <root>/<D>/klines/<SYM>_<D-1>.json and <SYM>_<D>.json, <root>/<D>/trades/<SYM>-trades-<YYYY-MM-DD>.zip and its .CHECKSUM, in any
     --extcheck root (comma list).
  N  news: a day of A-7..B is WHOLE with 96 or more OK stamps in the year archive's news manifest (the chain's news guard, V21) or a
     stamp of the known news gaps file (V31B).
OUT (in --out, made new): MANIFEST_T.csv, NEED_D.tsv, NEED_G.tsv, NEED_M.tsv, NEED_F.tsv, NEED_N.tsv, SUMMARY.tsv (source, status, files,
est_bytes, first_day, last_day, coins) and one line a source on stdout. rc 0 done; 2 a bad input (said why).
Usage: inv_dl_v1.py --a YYYYMMDD --b YYYYMMDD --switch YYYYMMDD --raw-roll RR --year-manifests YM --year-roster ROSTER_YEAR_V1.tsv
       --live-rosters DIR --seller ROOT --ledger CSV --details-dir DIR --agg DIR --metrics DIR --extcheck R1[,R2] --dvol BTC,ETH
       --news-manifest CSV --known-news TSV --out DIR [--nosuch F1[,F2]]"""
import argparse, collections, csv, datetime, hashlib, importlib.util, os, sys

RR_SHA16 = '93700ef3d84a9ae4'    # team/LAYERS/scripts/raw_v1/raw_roll_year_v5.py
YM_SHA16 = '773122f64b700c1f'    # team/ARCH/tools/year_manifests_v1.py (details(), ledger())
EXCH = {'binance-futures': 'binance-futures', 'hyperliquid': 'hyperliquid'}


class Bad(Exception):
    pass


def load(path, want, name):
    h = hashlib.sha256(open(path, 'rb').read()).hexdigest()[:16]
    if h != want:
        raise Bad('%s is %s, not the pinned %s' % (path, h, want))
    sp = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


def ymd(d):
    return datetime.date(int(d[:4]), int(d[4:6]), int(d[6:8]))


def s8(x):
    return x.strftime('%Y%m%d')


def dash(d):
    return '%s-%s-%s' % (d[:4], d[4:6], d[6:8])


def days(a, b):
    x, y, out = ymd(a), ymd(b), []
    while x <= y:
        out.append(s8(x)); x += datetime.timedelta(days=1)
    return out


def shift(d, k):
    return s8(ymd(d) + datetime.timedelta(days=k))


def monday(d):
    x = ymd(d)
    return s8(x - datetime.timedelta(days=x.weekday()))


def ob8(ob, where):
    ob = (ob or '').strip()
    if len(ob) != 10 or ob[4] != '-' or ob[7] != '-' or not (ob[:4] + ob[5:7] + ob[8:]).isdigit():
        raise Bad('%s: no onboard_date YYYY-MM-DD (%r)' % (where, ob))
    return ob.replace('-', '')


def year_roster(p):
    """{binance symbol: (coin, onboard YYYYMMDD)} of ROSTER_YEAR_V1 (tab, '#' comments)"""
    out = {}
    for r in csv.DictReader((l for l in open(p) if not l.startswith('#')), delimiter='\t'):
        sym = (r.get('binance_symbol') or '').strip()
        if not sym.endswith('USDT'):
            raise Bad('%s: %r is not <base>USDT' % (p, sym))
        out[sym] = (r['coin'].strip(), ob8(r.get('onboard_date'), '%s %s' % (p, r.get('coin'))))
    if not out:
        raise Bad('%s: no coin' % p)
    return out


def live_roster(dirp, wk):
    """{binance symbol: (coin, onboard)} of <dir>/ROSTER_<wk>.csv, or None"""
    p = os.path.join(dirp, 'ROSTER_%s.csv' % wk)
    if not os.path.isfile(p):
        return None
    out = {}
    for r in csv.DictReader(l for l in open(p) if not l.startswith('#')):
        sym = (r.get('binance_symbol') or '').strip() or r['coin'].strip() + 'USDT'
        if not sym.endswith('USDT'):
            raise Bad('%s: %r is not <base>USDT' % (p, sym))
        out[sym] = (r['coin'].strip(), ob8(r.get('onboard_date'), '%s %s' % (p, r.get('coin'))))
    return out


class Rosters:
    def __init__(self, year, live_dir, switch, b):
        self.year, self.dir, self.sw = year, live_dir, switch
        self._c = {}
        for wk in sorted({monday(d) for d in days(monday(switch), shift(b, 1))}):   # every live week the run can touch must exist
            if self.live(wk) is None:
                raise Bad('no live roster ROSTER_%s.csv in %s' % (wk, live_dir))

    def live(self, wk):
        if wk not in self._c:
            self._c[wk] = live_roster(self.dir, wk)
        return self._c[wk]

    def seller_coins(self, D):
        """the year's coins + the live roster of the week of D+1 when that week is the switch's week or later"""
        out = dict(self.year)
        wk = monday(shift(D, 1))
        if wk >= monday(self.sw):
            for s, v in self.live(wk).items():
                if s in out and out[s][1] != v[1]:
                    raise Bad('%s has two onboard dates (%s, %s)' % (s, out[s][1], v[1]))
                out[s] = v
        return out

    def day_coins(self, D):
        """the day's own roster: the year's before the switch, the live roster of D's week from it"""
        return dict(self.year) if D < self.sw else dict(self.live(monday(D)))


def nosuch_names(files):
    out = set()
    for f in files:
        if not f:
            continue
        if not os.path.isfile(f):
            raise Bad('no nosuch file %s' % f)
        for line in open(f, errors='replace'):
            for tok in line.replace(',', ' ').replace('\t', ' ').split():
                b = tok.rsplit('/', 1)[-1]
                if b.endswith('.csv.gz'):
                    out.add(b)
    return out


def exists(p):
    try:
        return os.stat(p).st_size > 0
    except OSError:
        return False


def news_whole(manifest, known):
    st = collections.defaultdict(set)
    if not os.path.isfile(manifest):
        raise Bad('no news manifest %s' % manifest)
    for r in csv.reader(open(manifest)):
        if len(r) > 1 and r[0][:2] == '20' and r[1] == 'OK':
            st[r[0][:8]].add(r[0])
    if known:
        if not os.path.isfile(known):
            raise Bad('no known news gaps file %s' % known)
        for l in open(known):
            c = l.rstrip('\n').split('\t')
            if c[0][:2] == '20' and len(c[0]) == 14:
                st[c[0][:8]].add(c[0])
    return st


def main(argv=None):
    ap = argparse.ArgumentParser()
    for k in ('a', 'b', 'switch', 'raw-roll', 'year-manifests', 'year-roster', 'live-rosters', 'seller', 'ledger', 'details-dir', 'agg',
              'metrics', 'extcheck', 'dvol', 'news-manifest', 'known-news', 'out'):
        ap.add_argument('--' + k, required=True)
    ap.add_argument('--nosuch', default='')
    a = ap.parse_args(argv)
    try:
        return run(a)
    except Bad as e:
        print('BAD', e, flush=True)
        return 2


def run(a):
    A, B, SW = a.a, a.b, a.switch
    for x in (A, B, SW):
        ymd(x)
    if B < A:
        raise Bad('bad range %s %s' % (A, B))
    RR = load(a.raw_roll, RR_SHA16, '_rr5_inv')
    YM = load(a.year_manifests, YM_SHA16, '_ym1_inv')
    win = RR.windows()
    R = Rosters(year_roster(a.year_roster), a.live_rosters, SW, B)
    NOS, OKB = YM.ledger(a.ledger)
    NOSN = nosuch_names([x for x in a.nosuch.split(',') if x])
    DT = {ex: YM.details(a.details_dir, ex) for ex in ('binance-futures', 'hyperliquid')}
    if not DT['binance-futures']:
        raise Bad('no binance-futures details in %s' % a.details_dir)
    if os.path.exists(a.out):
        raise Bad('out %s exists' % a.out)
    os.makedirs(a.out)
    W = lambda n: open(os.path.join(a.out, n), 'x')

    # T: the raw roll's names over every build day
    named = {}                                   # (venue, name) -> (group, kind, coin)
    for D in days(A, B):
        syms = R.seller_coins(D)
        gs = RR.groups(D, win)
        for v, name, g, kind in RR.names(gs, {s: ob for s, (c, ob) in syms.items()}, [0], []):
            if (v, name) not in named:
                sym = name.split('_')[-2]
                coin = syms.get(sym, (sym,))[0] if v == 'binance-futures' and kind == 'coin' else None
                named[(v, name)] = (g, kind, coin)
    cnt = collections.Counter(); est = collections.Counter(); span = {}
    coins_t = collections.defaultdict(set)
    man = []; tcoin_days = set()
    for (v, name), (g, kind, coin) in sorted(named.items(), key=lambda x: (x[1][0][2], x[0])):
        venue, stream, d = g
        sym = name[len(stream) + 1:-len('_YYYY-MM-DD.csv.gz')]
        if kind == 'coin' and stream == 'trades' and A <= d <= B:
            tcoin_days.add((sym, coin or sym[:-4], d))
        if d > B:
            st = 'TOMORROW'
        elif d < A:
            st = 'BEFORE_A_ON_STORE' if exists(os.path.join(a.seller, v, name)) else 'BEFORE_A_ABSENT'
        elif exists(os.path.join(a.seller, v, name)):
            st = 'ON_STORE'
        elif (dash(d), v, stream, sym.upper()) in NOS or name in NOSN:
            st = 'NOSUCH'
        else:
            info = DT[v].get(sym.upper())
            ok = info is not None and (info[1] is None or info[1] <= ymd(d)) and (info[2] is None or ymd(d) <= info[2])
            if not ok:
                st = 'NOT_ON_SELLER'
            else:
                st = 'MISSING'
                man.append((dash(d), v, stream, sym, coin or (sym[:-4] if v == 'binance-futures' else sym), 'LAYERS 6.5 %s' % kind))
                mb = OKB.get((v, stream, sym.upper())) or [x for (e2, s2, _), xs in OKB.items() if e2 == v and s2 == stream for x in xs]
                est[(kind, v, stream)] += int(sum(mb) / len(mb)) if mb else 0
        k = (kind, v, stream, st)
        cnt[k] += 1
        lo, hi = span.get(k, (d, d)); span[k] = (min(lo, d), max(hi, d))
        coins_t[k].add(sym)
    with W('MANIFEST_T.csv') as f:
        f.write('# MANIFEST_T (inv_dl_v1.py, LAYERS): the Seller files MISSING for the build days %s to %s (switch %s); NOTHING DOWNLOADED\n' % (A, B, SW))
        f.write('day,exchange,stream,symbol,coin,why\n')
        for x in man:
            f.write(','.join(x) + '\n')
    summ = []
    for k in sorted(cnt):
        kind, v, stream, st = k
        summ.append(('T.%s.%s.%s' % (kind, v, stream), st, cnt[k], est.get((kind, v, stream), 0) if st == 'MISSING' else 0,
                     span[k][0], span[k][1], len(coins_t[k])))

    # D: DVOL
    need = []
    for D in days(A, B):
        for cur in [x for x in a.dvol.split(',') if x]:
            p = os.path.join(a.seller, 'deribit', 'deribit_dvol_%s_%s.csv.gz' % (cur, dash(D)))
            if not exists(p):
                need.append(('D', D, cur, p))
    summ += side('D', need, len(days(A, B)) * len([x for x in a.dvol.split(',') if x]))
    with W('NEED_D.tsv') as f:
        f.write('source\tday\tcoin\tpath\n'); f.writelines('\t'.join(x) + '\n' for x in need)

    # G, M: aggTrades and metrics per coin-day of the day's roster
    needg, needm, n = [], [], 0
    for D in days(A, B):
        for sym, (coin, ob) in sorted(R.day_coins(D).items()):
            if D < ob:
                continue
            n += 1
            dp = os.path.join(a.agg, '%s-aggTrades-%s.zip' % (sym, dash(D)))
            mp = os.path.join(a.agg, '%s-aggTrades-%s-%s.zip' % (sym, D[:4], D[4:6]))
            if not exists(dp) and not exists(mp):
                needg.append(('G', D, coin, dp))
            p = os.path.join(a.metrics, '%s-metrics-%s.zip' % (sym, dash(D)))
            if not exists(p):
                needm.append(('M', D, coin, p))
    summ += side('G', needg, n) + side('M', needm, n)
    with W('NEED_G.tsv') as f:
        f.write('source\tday\tcoin\tpath\n'); f.writelines('\t'.join(x) + '\n' for x in needg)
    with W('NEED_M.tsv') as f:
        f.write('source\tday\tcoin\tpath\n'); f.writelines('\t'.join(x) + '\n' for x in needm)

    # F: the trades fill's Binance files, every trades coin-day of T in A..B
    roots = [x for x in a.extcheck.split(',') if x]
    needf = []
    for sym, coin, D in sorted(tcoin_days, key=lambda x: (x[2], x[0])):
        rels = [os.path.join(D, 'klines', '%s_%s.json' % (sym, shift(D, -1))), os.path.join(D, 'klines', '%s_%s.json' % (sym, D)),
                os.path.join(D, 'trades', '%s-trades-%s.zip' % (sym, dash(D))), os.path.join(D, 'trades', '%s-trades-%s.zip.CHECKSUM' % (sym, dash(D)))]
        miss = [r for r in rels if not any(exists(os.path.join(rt, r)) for rt in roots)]
        if miss:
            needf.append(('F', D, coin, ';'.join(os.path.basename(m) for m in miss)))
    summ += side('F', needf, len(tcoin_days))
    with W('NEED_F.tsv') as f:
        f.write('source\tday\tcoin\tmissing\n'); f.writelines('\t'.join(x) + '\n' for x in needf)

    # N: news
    st = news_whole(a.news_manifest, a.known_news)
    nd = days(shift(A, -7), B)
    needn = [('N', D, '-', str(len(st.get(D, ())))) for D in nd if len(st.get(D, ())) < 96]
    summ += side('N', needn, len(nd))
    with W('NEED_N.tsv') as f:
        f.write('source\tday\tcoin\tok_stamps\n'); f.writelines('\t'.join(x) + '\n' for x in needn)

    with W('SUMMARY.tsv') as f:
        f.write('source\tstatus\tfiles\test_bytes\tfirst_day\tlast_day\tcoins\n')
        for x in summ:
            f.write('\t'.join(str(v) for v in x) + '\n')
    tot = collections.Counter()
    for x in summ:
        tot[(x[0].split('.')[0], x[1])] += x[2]
    eb = sum(x[3] for x in summ if x[1] == 'MISSING')
    print('INV %s..%s switch %s: T MISSING %d (est %.2f GB), ON_STORE %d, NOSUCH %d, NOT_ON_SELLER %d, TOMORROW %d, BEFORE_A_ABSENT %d; '
          'D %d; G %d; M %d; F %d; N %d days' % (A, B, SW, tot[('T', 'MISSING')], eb / 1e9, tot[('T', 'ON_STORE')], tot[('T', 'NOSUCH')],
                                                 tot[('T', 'NOT_ON_SELLER')], tot[('T', 'TOMORROW')], tot[('T', 'BEFORE_A_ABSENT')],
                                                 len(need), len(needg), len(needm), len(needf), len(needn)), flush=True)
    return 0


def side(src, need, total):
    """SUMMARY rows of a side source: MISSING and ON_DRIVE"""
    dd = [x[1] for x in need]
    return [(src, 'MISSING', len(need), 0, min(dd) if dd else '', max(dd) if dd else '', len({x[2] for x in need})),
            (src, 'ON_DRIVE', total - len(need), 0, '', '', '')]


if __name__ == '__main__':
    sys.exit(main())
