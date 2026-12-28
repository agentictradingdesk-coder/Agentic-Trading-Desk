#!/usr/bin/env python3
"""ll_inputs_run_v5.py = ll_inputs_run_v4.py + its export written as text AND typed binary (ll_store_v1: Arrow hour parts sealed to parquet;
live_inputs V0_14_1, LIVE4 27 Nov 2026: parquet only, text off after the one-hour comparison) + the restart self-fill
(ll_selffill_v1: the loop starts at the minute after main's newest published row of today, at most 6 h back; known late).
ll_inputs_run_v4.py = v3 on the shared kit, WARM in seconds (LIVE4 lane KIT2, live_inputs V0_14; LIVE4 judge 22:4xZ design B): (1) every start named by the kit's slot rule (ll_warm_v1.Warm: a whole slot of this edition not older than 120 s, 7,200 s after a planned stop note), with its downtime row and warm-up mark; (2) the SEALED HOURS of the state (each coin's C4 samples and blocks, the held tops, today's context input columns of that hour) are parts written ONCE per hour by the slot's forked child from the values as held (ll_parts_v1, one lineage per COLD start); (3) the rest (the live tickers, books, depth, trades, liquidations, A1, the recorder positions, the 24 h market values, E1 hours, RETX, the market sheet, the partial hour) is the slot, written every LL_SLOT_S (60) s by that child, the loop never waits; (4) a WARM start loads the sealed hours and the newest slot, then reads only the rows since the slot (the recorder positions are in the slot) and the first tick fills the minutes between, as v3 did for the minutes after its start's read; a COLD start is v3's start; (5) the day clock, the seal child (a SpawnTask running ll_ownday_v2 seal, its pid file and lock) and the guard are the kit's. v3 text follows.
ll_inputs_run_v3.py = V0_12_7's ll_inputs_run_v2.py run 24/7 and independent (LIVE4 6 Nov 2026, LIVE_CHANGE T4; the owner D202611060548_live "on 24/7", D202611061410_b4e8 "FULLY INDEPENDENT FROM ANY BACKTEST"): (1) no loop end at the UTC day end (minutes <= 0: forever); (2) at the first tick of a new day roll() moves every day-held object in place (tickers and books keep yesterday, older days let go; depth books' day origin; C4 samples rebased, 26 h kept, ll_c4_live_v2; E1's hour list and RETX's 5-day grid shifted one day; the context arrays rolled, ll_ctx_live_v3.roll_day and roll_market); (3) at 00:02Z a child at nice 10 seals yesterday's own rows into OWN_DAYS (ll_ownday_v1), and a start seals the last 3 days that have none; (4) past days from the one-time SEED copy up to its last day, then from this tool's own rows, never lab_days; (5) the roster from the release table (ll_roster_v1), never the dev tree; (6) yesterday's ticker tail from the recorder's sealed hours, never the Daily_Build feed union; (7) every start named WARM or COLD (ll_state_v1); (8) GAPS.tsv counts minute ticks only (a 5 s C1_fine stamp hid the 00:00-00:20Z gap on 4 and 6 Nov). v2 text follows.
ll_inputs_trial_v28.py = v27 + C4 restart hole fixed: an hour sealed while the start was reading (its live parts already gone) is read from its sealed file before the start's own rows are sampled; before, C4 S01-S11 read TOP_HOLE on every coin for about an hour after each start (07:55Z start: to 08:49Z; J20267714). v27 = v26 + the recorder read between ticks every $LL_READ_S seconds (default 2, was 5), so a tick finishes at most 2 s of rows, in a burst too (busy moments must not go over 1 s). v26 = v25 on ll_ctx_live_v2 (past days' context inputs as memory maps of their own bytes in $LL_MM_DIR; unset: as v25) + a memory map of the big holders (numpy bytes per global, LL_SIZES=1) before the loop and at the 5th tick (8 GB is key). v25 = v24 + the first read of the recorder's parts in a child too, its state handed back; v24 = v23 + the start's big reads (funding rows, C4 hours, sealed tops, the context's past days) run in forked children that hand back only what is held (about 13 GB, steady); + the minutes between the start's read and the first tick are held too (C1 and RETX empties after each restart); + C7 S01 to S08 on C4's samples, C5 S01 to S10 by its released compute on the live C1 rows of now and 30 minutes before (J20267315: 0 values differ on research's coins for S01 to S06, S09, S10); + A1 S07 span seen: moments asked too early are asked again; + trades sorted (stamp, id) and price 0 amount 0 rows left out, as the converter; v20 = v19 + RETX reads yesterday from the held tops when the table is not built; v19 = v18 + a day the tables do not hold yet is read from this tool's own export; v18 = v17 + C4 S01 to S11 by ll_c4_live_v1 (J20267216), past hours from the sealed files; v17 = v16 with the tops cache per roster size; v16 = v15 + the context market family (163 names), past days loaded and the context step run once before the first tick; v15 = v14 + start objects frozen for the collector; v14 = v13 + the context producer's nine one-minute families (ll_ctx_live_v1), today hydrated from this day's export; v13 = v12 + D2.S05 and D3.S17 by the producers' own z, on the 24 h of market values (lab_days for past days, this day's export and ticks since), stops at the end of the UTC day; v12 = v11 + A1 S03 to S13 by prod_A1's own Coin on the live rows (replaces the re-coded S08 to S11), C13 S02 to S04, E2 S07, E3 S02, S03; v11 = v10 + funding clock rows held for E1 + X1.RETX S01 to S04 (ll_retx_v1: released twin and r2; past C1 S25 from lab_days, today from the held tops); v10 = v9 + E1 S01 to S10 by the released coin job, market rows on the live ticker; S07, S08 on the 504 hours of lab_days BASE.E1 S05, today's hours as they pass; v9 = v8 + C2 every setting (released compute on the live C1 rows), X1.COST.S01 at 5 s (released k1_points), D3 S01 to S16 (released coin_job on ll_live_depth_v1); the start holds at most a few million rows; v8 = v7 + C1 returns by prod_C1's own Tops and ret on held tops (ll_held_tops_v1): every 60 s setting at the minute, S01, S02, S08, S09 on their 5 s and 30 s ticks; market medians over the live list; v7 = v5 + trades and liquidations: the live layer's Follower and A1Live (alive, thin), C13.Coin.trades_at on a tail for C13.S01, A1.S08-S11 by prod_A1's window rule; v5 = v4 + bookTicker: released C13.S05 and D2 S01-S04 by their own book rules on ll_live_book_v1, on the year roster; v4 = v3 with ll_live_ticker_v2 (no gzip round trip); v3 = v2 + Hyperliquid (hl_ctx, by feedpack_hl_v1 dec_hl and its change rule, released reader _parse and at); v2 = v1 + the feed read every 5 s between ticks, so a tick only finishes the last seconds (LIVE4 V72, 2 Nov 2026; plan PLAN_LIVE_CLASSIFICATION_METRICS_20261102; rule ARCHITECTURE 3.5): THE FIRST NEW METRICS LIVE, a timed trial. The recorder's live parts (markPrice, openInterest, by the feed's own follow_declared) -> the released converter's row (rows_derivative_ticker) -> LiveTicker (the released reader's _parse and at) -> released E2 and E3, unchanged, at each minute end + wait. Writes export_inputs/day=D/export_HH.tsv (the export's columns) and TICKS_HH.tsv. Binance readings only here: Hyperliquid's are not fed yet and are not written.
  python3 -B ll_inputs_trial_v1.py <layer0 code> <feed code> <converter dir> <here> <FEED_ROOT> <FU> <forensics> <out> <wait s> <minutes to run>"""
import ll_store_v2 as ST
import calendar, gzip, os, pickle, select, sys, time, resource
def in_child(fn):
    """fn() in a forked child; its answer comes back pickled. The reads' temporary memory dies with the child, so the service keeps only what it holds"""
    r, w = os.pipe(); pid = os.fork()
    if pid == 0:
        os.close(r)
        try:
            b = pickle.dumps(('ok', fn()), protocol=pickle.HIGHEST_PROTOCOL)
        except BaseException as e:
            b = pickle.dumps(('err', repr(e)))
        with os.fdopen(w, 'wb') as f:
            f.write(b)
        os._exit(0)
    os.close(w)
    with os.fdopen(r, 'rb') as f:
        st, v = pickle.loads(f.read())
    os.waitpid(pid, 0)
    if st != 'ok':
        raise RuntimeError('child: ' + v)
    return v
RSS = lambda: '%.2f GB' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**30)
os.environ['VOLAT_CODE'] = sys.argv[1]
code, feedc, conv, here, root, state_dir, forensics, out, wait_s, run_min, fpk, llc, fbk, costd, addon, l3, lab, retxd, ctxd, layer_out, own_root, seed_last = sys.argv[1:]   # v3: fu -> state_dir, forensics = the roster table, lab = the SEED copy
sys.path[:0] = [code, feedc, conv, here, fpk, llc, fbk, costd, addon, l3, retxd, ctxd]; sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import feed_v2_read as R
import converter_v2_1 as C
import prod_E2_v1 as E2, prod_E3_v1 as E3
import ll_live_ticker_v3 as LT
import ll_live_book_v1 as LB
import livelayer_v1_feed_v5 as FV, livelayer_v1_a1_v3 as AL
from decimal import Decimal
import prod_D2_v2 as D2, prod_C13_v3 as C13, prod_C1_v5 as C1
import ll_held_tops_v1 as HT
import ll_roster_v1 as RO, ll_ownday_v2 as OD, ll_warm_v1 as W
import lk_l0_time as DR, lk_l4_dayclock as DCK, lk_l4_child as KC          # V0_14: the kit's clock words, day clock and seal child (vendored)
W.guard([root, state_dir, forensics, out, lab, layer_out, own_root, os.environ.get('LL_MM_DIR') or ''] + [p for p in sys.path if not p.startswith(os.path.dirname(here))], os.path.join(os.path.dirname(here), 'settings', 'data', 'ROOTS.tsv'))
import prod_C2_v8 as C2M, prod_D3_v4 as D3, feedbook_v1 as FB, ll_live_depth_v2 as LD, prod_COST_v1 as COST
import pyarrow as pa
import prod_E1_v3 as E1
import prod_A1_v3 as A1P
import prod_C5_v3 as C5, prod_C7_v1 as C7
import prod_C4_v1 as C4, ll_c4_live_v3 as C4L                 # V0_14_15: v3 keeps the samples on their clock (Scribe 8 Dec)
import pyarrow.parquet as pq
import ctxp_build_v1 as CB, ctxp_kernels_v1 as CK, ctxp_registry_v1 as CR, ll_ctx_live_v4 as CL
from lab3.days import NotBuilt
import prod_RETX_v1 as RX, ll_retx_v1 as LR
from lab3.days import Days
from fractions import Fraction
E1V1 = E1.V1; HOUR_ = 3_600_000_000
C2 = C2M.V1; V1D = D3.V1; BX = COST.BX
import feedpack_hl_v1 as FP
RB, RH = E2.RB, E2.RH; LT.no_gzip(RB, RH); MIN = 60_000_000; wait = int(float(wait_s) * 1e6); TAIL = 15 * MIN
now = lambda: time.time_ns() // 1000
RO.patch(forensics, E2, E3, E1, E1V1)                                  # v3: every producer's roster(D, folder) is the release's table
D = time.strftime('%Y%m%d', time.gmtime()); Dp = RB.day_before(D); d0 = RB.d0_us(D); ro = E2.roster(D, forensics); assert ro, 'no roster'
VERSION = 'LIVE_LIVE_INPUTS_V0_14 main 1'; warm = W.Warm(state_dir, 'main', VERSION, float(os.environ.get('LL_SLOT_S') or 60), int(os.environ.get('LL_MAX_GAP_S') or 120), int(os.environ.get('LL_PLANNED_GAP_S') or 7200))
T_START = time.time(); WST, WINFO = warm.start(time.time_ns())
if WST is not None:                                      # V0_14_15 (Scribe 8 Dec 2026): a slot whose C4 samples are off their clock (S0 + E s != C4T;
    off_ = sorted({(t_['S0'] + t_['E'] * 1_000_000 - WST['C4T']) // 1_000_000 for t_ in WST['c4'].values()})   # 7 Dec 12:43Z to 8 Dec: +3,180 s)
    if off_ != [0]:                                      # holds no true C4 sample: the whole start runs COLD (C4 read again from the sealed hours)
        print('WARM SLOT REFUSED main: C4 samples off their clock by %s s: this start runs COLD' % off_[:5], flush=True); WST = None
if WST is not None:
    D = WST['D']; Dp = RB.day_before(D); d0 = RB.d0_us(D)                # V0_14 WARM: the day the slot holds (a slot of yesterday rolls at the first tick)
rd_seed = Days(lab, 'build'); past = None                              # past: ll_ownday_v2.Past, made once the coin list is known
live = {c: LT.LiveTicker(RB, c, s, TAIL) for c, s in ro[2]}; bysym = {s: c for c, s in ro[2]}
HLC = RH.HlDerivativeTickerReader; hln = {c: RH.hl_name(s) for c, s in ro[2]}; byhl = {n: c for c, n in hln.items()}
hll = {c: LT.LiveTicker(RH, c, hln[c], TAIL, cls=HLC) for c, s in ro[2]}; hlast = {}
def tail_hl(dd, n=300):
    """v3: the last n changed rows of day dd per coin from the recorder's sealed hl_ctx hours, made as feed_hl makes them live (it was the
    Daily_Build feed union's day file; the same converter rule)"""
    t = R.read_sealed(root, dd, 'hl_ctx', coins=sorted(byhl))
    if t is None:
        return {}
    d = t.to_pydict(); per = {}; last = {}; o = sorted(range(len(d['symbol'])), key=lambda i: d['recv_wall_ns'][i])
    for i in o:
        c = byhl.get(d['symbol'][i])
        if c is None:
            continue
        v = tuple(FP.dec_hl(d[m][i], d[e][i]) for m, e in FP.VALS)
        if last.get(c) == v:
            continue
        last[c] = v; a = d['recv_wall_ns'][i] // 1000
        per.setdefault(c, []).append('hyperliquid,%s,%d,%d,,%s,,%s,,%s,%s' % (hln[c].upper(), a, a, v[0], v[1], v[2], v[3]))
    return {c: L[-n:] for c, L in per.items()}
def tail_bn(dd, n=300):
    """v3: the last n derivative-ticker rows of day dd per coin from the recorder's sealed markPrice and openInterest hours, by the converter's
    rows_derivative_ticker as feed() makes them live (it was the Daily_Build feed union's day file)"""
    cols = ['E', 'recv_wall_ns', 'T_next_funding', 'r_m', 'r_e', 'i_m', 'i_e', 'p_m', 'p_e', 'symbol']
    t = R.read_sealed(root, dd, 'markPrice', coins=sorted(bysym), columns=cols); oi = R.read_sealed(root, dd, 'openInterest', coins=sorted(bysym), columns=['recv_wall_ns', 'time', 'oi_m', 'oi_e', 'symbol'])
    if t is None:
        return {}
    ois_ = {}
    if oi is not None:
        q = oi.to_pydict()
        for i in sorted(range(len(q['symbol'])), key=lambda i: q['recv_wall_ns'][i]):
            ois_.setdefault(q['symbol'][i], []).append((q['recv_wall_ns'][i], q['time'][i], C.num(q['oi_m'][i], q['oi_e'][i])))
    d = t.to_pydict(); per = {}
    for i, s_ in enumerate(d['symbol']):
        per.setdefault(s_, []).append(i)
    out_ = {}
    for s_, ix in per.items():
        ix.sort(key=lambda i: d['recv_wall_ns'][i]); ix = ix[-n:]; c_ = {k: [d[k][i] for i in ix] for k in cols[:-1]}
        lo = c_['recv_wall_ns'][0]; o_ = [x for x in ois_.get(s_, []) if x[0] < lo][-1:] + [x for x in ois_.get(s_, []) if x[0] >= lo]
        out_[bysym[s_]] = [','.join(r) for r in C.rows_derivative_ticker(c_, s_, o_, [])][-n:]
    return out_
for c, L in (in_child(lambda: tail_hl(Dp)).items() if WST is None else ()):     # V0_14 WARM: the tickers are in the slot
    hll[c].add(Dp, L)
def seed_steps(dd):
    """the rows where the funding clock stepped, from the recorder's sealed hours of day dd: E1's interval needs them; they are older than the tail"""
    cols = ['E', 'recv_wall_ns', 'T_next_funding', 'r_m', 'r_e', 'i_m', 'i_e', 'p_m', 'p_e', 'symbol']; t = R.read_sealed(root, dd, 'markPrice', coins=sorted(bysym), columns=cols); n = 0
    out_ = []
    if t is None:
        return out_
    d = t.to_pydict(); per = {}
    for i, s in enumerate(d['symbol']):
        per.setdefault(s, []).append(i)
    for s, ix in per.items():
        ix.sort(key=lambda i: d['recv_wall_ns'][i]); keep = sorted({j for a, b in zip(ix, ix[1:]) if d['T_next_funding'][a] != d['T_next_funding'][b] for j in (a, b)})
        if keep:
            c = {k: [d[k][i] for i in keep] for k in cols[:-1]}; out_.append((bysym[s], [','.join(r) for r in C.rows_derivative_ticker(c, s, [], [])])); n += len(keep)
    return out_
def seed_apply(dd):
    got = in_child(lambda: seed_steps(dd))
    for c_, lines_ in got:
        live[c_].add(dd, lines_)
    return sum(len(x) for c_, x in got)
if WST is None:
    print('funding clock rows', seed_apply(Dp), flush=True)
    for c, L in in_child(lambda: tail_bn(Dp)).items():
        live[c].add(Dp, L)
    print('funding clock rows today', seed_apply(D), flush=True)
RB.DerivativeTickerReader = lambda coin, store=None, symbol=None, packs=None, expected=None: live[coin]
RH.HlDerivativeTickerReader = lambda coin, store=None, symbol=None, packs=None, expected=None: hll[coin]
H0 = time.strftime('%Y%m%d%H', time.gmtime(time.time() - 3600))
class Tail:
    """one stream's parts from hour H0 on, by the feed's own reader"""
    def __init__(self, stream):
        self.s, self.parts, self.h = stream, {}, H0
    def poll(self):
        last = time.strftime('%Y%m%d%H', time.gmtime()); out_ = []; h = self.h
        while True:
            for p in R.live_parts(root, h, self.s):
                self.parts.setdefault(p, R.new_state())
            if h >= last:
                break
            h = time.strftime('%Y%m%d%H', time.gmtime(calendar.timegm(time.strptime(h, '%Y%m%d%H')) + 3600))
        ps = sorted(self.parts); newest = ps[-1] if ps else None
        for p in ps:
            for wall, b in R.follow_declared(p, self.parts[p], finished=p != newest, batch_s=0.1):
                out_.append(b)
        return out_
tm, to = Tail('markPrice'), Tail('openInterest'); ois = {s: [] for s in bysym}
tb = Tail('bookTicker'); books = {c: LB.Book(c, s, 2 * 60_000_000) for c, s in ro[2]}
none = {c: LB.Book(c, s, 60_000_000) for c, s in ro[2]}
D2.READER['bt'] = lambda coin, store=None, symbol=None, packs=None, expected=None: books[coin]
D2.READER['qt'] = lambda coin, store=None, symbol=None, packs=None, expected=None: none[coin]
C13.RB.BookTickerReader = lambda coin, store=None, symbol=None, packs=None, expected=None: books[coin]
hist = {c: LB.Book(c, s, 60_000_000) for c, s in ro[2]}; hraw = []; hn = [0]; hl = [None]
C4S0 = (now() // 3_600_000_000 - 26) * 3_600_000_000; c4 = {c: C4L.C4Coin(C4, C4S0, d0, 52 * 3600) for c, s in ro[2]}; C4T = [C4S0]
def c4_to(tau, bk):
    """the minutes up to tau for every coin, from the Books given"""
    t_ = C4T[0] + MIN
    while t_ <= tau:
        for c in coins:
            c4_align(c, t_ - MIN)
            c4[c].minute({d_: bk[c].pack(d_) for d_ in sorted(bk[c]._d)})
        C4T[0] = t_; t_ += MIN
def c4_align(c, T):
    """V0_14_15 (Scribe 8 Dec 2026): a coin's samples end at T before the minute after T is sampled (S0 + E s = T); ahead (7 Dec 12:43Z
    to 8 Dec: 3,180 s ahead, every C4 window TOP_HOLE) they are cut back, behind they are padded with unknown samples; said once each time"""
    x = c4[c]; a = x.ahead_s(T)
    if a > 0:
        k = x.cut(x.E - a); print('C4 CLOCK %s: samples %d s ahead of %d: cut %d blocks' % (c, a, T, k), flush=True)
    elif a < 0:
        k = x.pad(x.E - a); print('C4 CLOCK %s: samples %d s behind %d: padded %d unknown minutes' % (c, -a, T, k), flush=True)
def c4_load(h=None, upto=None):
    """the sealed hours from h (default 26 h behind the first tick) to upto (default this hour), stopping at the first hour not sealed yet"""
    bk = {c: LB.Book(c, s, 120_000_000) for c, s in ro[2]}; h = C4S0 if h is None else h; a_ = time.time(); upto = now() // 3_600_000_000 * 3_600_000_000 if upto is None else upto
    while h < upto:
        dd, hh = time.strftime('%Y%m%d', time.gmtime(h / 1e6)), int(time.strftime('%H', time.gmtime(h / 1e6))); d_ = os.path.join(root, 'sealed', 'day=%s' % dd, 'bookTicker'); f_ = os.path.join(d_, 'hour=%02d.parquet' % hh)
        if not os.path.exists(os.path.join(root, 'sealed', 'day=%s' % dd, 'SEALED_%s%02d.ok' % (dd, hh))) or not os.path.exists(f_):
            break
        t_ = pq.read_table(f_, columns=list(HT.COLS) + ['symbol'], filters=[('symbol', 'in', sorted(bysym))]); HT.add_table(bk, bysym, {k: t_.column(k).to_numpy(zero_copy_only=False) for k in HT.COLS}, np.asarray(t_.column('symbol').to_pylist(), dtype=object)); del t_
        c4_to(h + 3_600_000_000, bk); h += 3_600_000_000
        for b_ in bk.values():
            for dd_ in sorted(b_._d)[:-1]:
                del b_._d[dd_]
            for dd_ in list(b_._d):
                b_.trim(dd_, h)
    print('C4 past hours to', h, '%.1f s' % (time.time() - a_), flush=True)
C4SIDS = lambda c: ('S01', 'S02', 'S03', 'S04', 'S05') + (('S06', 'S07', 'S08', 'S09', 'S10', 'S11') if c == 'BTC' else ())
def c4_lines(u):
    lines = []
    if u < C4T[0]:                                            # V0_14_15 (Scribe 8 Dec 2026): a minute ticked after C4's samples passed it (a start's
        for c in coins:                                       # SELF-FILL, 7 Dec 12:10Z: 11:40 to 12:42 ticked at 12:43) has no window left: LATE_TICK.
            for sid in C4SIDS(c):                             # Before, C4T was set back to u and the samples taken again: 3,180 s ahead of their clock
                lines.append(('C4.' + sid, c, C4.row(c, u, (None, 'LATE_TICK', None, False))))   # from then on, every window TOP_HOLE
        for sid, Wd in C7.DIALS:
            lines.append(('C7.' + sid, 'MARKET', ('MARKET', u, None, u, False, 'LATE_TICK', '')))
        lines.append(('C7.S08', 'MARKET', ('MARKET', u, None, u, False, 'NO_HISTORY', '')))
        return lines
    c4_to(u, books)                                           # every minute up to u once: never a minute twice (the clock of the samples)
    for c in coins:
        for sid in ('S01', 'S02', 'S03', 'S04', 'S05') + (('S06', 'S07', 'S08', 'S09', 'S10', 'S11') if c == 'BTC' else ()):
            lines.append(('C4.' + sid, c, C4.row(c, u, c4[c].value(sid))))
    C4T[0] = u; got = [] if c4[coins[0]].E < C7.WMAX else [(c, C7.coin_ranges(c4[c].T, c4[c].taus, d0, [c4[c].E])) for c in coins]          # C7: the dials on C4's own samples
    for sid, Wd in C7.DIALS:
        lines.append(('C7.' + sid, 'MARKET', ('MARKET', u, None, u, False, 'LIVE_WARMUP', '') if not got else C7.market([g[sid][0] for c, g in got], [c for c, g in got], u)))
    lines.append(('C7.S08', 'MARKET', ('MARKET', u, None, u, False, 'NO_HISTORY', '')))
    return lines
def flush_hist():
    global hraw
    if not hraw:
        return
    c = {k: np.concatenate([x[0][k] for x in hraw]) for k in hraw[0][0]}; sy = np.concatenate([x[1] for x in hraw]); hraw = []; hn[0] = 0
    HT.add_table(hist, bysym, c, sy); hi = int(c['recv_wall_ns'].max()) // 1000 // MIN * MIN
    if hl[0] is None:
        hl[0] = int(c['recv_wall_ns'].min()) // 1000 // MIN * MIN
    if hi > hl[0]:
        if C4T[0] % 3_600_000_000 == 0 and C4T[0] + MIN < hi:     # hours sealed meanwhile (their live parts gone): from the sealed files first, never sampled from an empty book
            c4_load(C4T[0], hi // 3_600_000_000 * 3_600_000_000)
        held.tops(hist, list(range(hl[0] + MIN, hi + 1, MIN))); hl[0] = hi; c4_to(hi, hist)
        for b_ in hist.values():
            for dd in list(b_._d):
                b_.trim(dd, hi)
def feed_book():
    n = 0; lo = now() - 180_000_000
    for b in tb.poll():
        c = {k: b.column(k).to_numpy(zero_copy_only=False) for k in ('T', 'recv_wall_ns', 'u', 'b_m', 'b_e', 'B_m', 'B_e', 'a_m', 'a_e', 'A_m', 'A_e')}
        sy = np.asarray(b.column('symbol').to_pylist(), dtype=object); arr = c['recv_wall_ns'] // 1000
        if hist is not None:
            keep_ = np.isin(sy, list(bysym)); hraw.append(({k: v[keep_] for k, v in c.items()}, sy[keep_]))   # the start's old hours: held once for their minute ends, then let go
            hn[0] += int(keep_.sum())
            if hn[0] > 2_000_000:
                flush_hist()
        if hist is not None and arr.max() < lo:
            continue                                          # the start's old hours (they went to hist): only the tail is held. After the start every row is held: the read after the start's child came 6 min later, so its rows older than 3 min were dropped and C4 had no top for those minutes, TOP_HOLE on every coin for an hour (J20267910: BTC unknown 14:41:37-14:47:21)
        for s in set(sy.tolist()):
            if s not in bysym:
                continue
            i = np.flatnonzero(sy == s); i = i[np.lexsort((c['u'][i], c['T'][i]))]
            f = lambda k: c[k][i].astype('int64')
            dd = time.strftime('%Y%m%d', time.gmtime(int(c['T'][i[0]]) / 1000))
            books[bysym[s]].add(dd, f('T') * 1000, arr[i], f('b_m'), f('b_e'), f('B_m'), f('B_e'), f('a_m'), f('a_e'), f('A_m'), f('A_e')); n += len(i)
    return n
coins = [c for c, s in ro[2]]
past = OD.Past(rd_seed, own_root, (out, layer_out), coins, seed_last, NotBuilt)
class RosterAll:
    def coins(self, d):
        return frozenset(coins)
a1 = AL.A1Live(coins, now() - 7200_000_000, roster=RosterAll())
fol = FV.Follower(root, {c: (s, c + 'USDC') for c, s in ro[2]}, (now() - 3600_000_000) * 1000, feed_code=feedc)
trades = {c: [] for c in coins}; liqs = {c: [] for c in coins}
def feed_tl():
    got = fol.poll(); n = 0
    for r in got['trade'][0]:
        a1.on_trade(r); n += 1
        if not (r['px'] == 0 and r['qty'] == 0):           # the converter: a row with price 0 and amount 0 is not a trade
            trades[r['coin']].append((r['t_ex_us'], r.get('id') or 0, r['t_recv_us'], r['px'], int(Decimal(repr(r['px'])).scaleb(10))))   # the price in 1e-10 units once, when the row comes, not at every tick (a crash minute held millions)
    for r in got['liq'][0]:
        a1.on_liq(r); liqs[r['coin']].append(r); n += 1
    return n
A1SET = {s['setting']: A1P.blank(s) for s in A1P.COIN_SET}; seen = {c: {} for c in coins}
class _Rd:
    def __init__(self, c):
        self.c = c
    def alive(self, P):
        v = a1.is_alive(self.c, P); seen[self.c][P] = v
        return v
    def alive_all(self, a_, b_):
        d_ = seen[self.c]
        for P in [P for P, v in d_.items() if not v and a_ <= P <= b_]:   # a tick asked before that moment's rows had arrived: ask again, the producer reads the whole span
            d_[P] = a1.is_alive(self.c, P)
        for P in [P for P in d_ if P < a_]:
            del d_[P]
        return all(v for P, v in d_.items() if a_ <= P <= b_)
    def usdc_expected(self, d):
        return False
def a1_coin(c, u):
    k = A1P.Coin.__new__(A1P.Coin); L = sorted(liqs[c], key=lambda r: r['t_ex_us']); k.coin, k.D, k.d0, k.Dp = c, D, d0, Dp
    k.rd = _Rd(c); k.pk = {D: dict(has_usdt=True, has_usdc=True), Dp: dict(has_usdt=True, has_usdc=True)}
    k.t = np.array([r['t_ex_us'] for r in L], 'int64'); k.arr = np.array([r['t_recv_us'] for r in L], 'int64'); k.side = np.array([1 if r['side'] == 'SELL' else -1 for r in L], 'int64')
    k.q = np.array([1 if r['contract'] == 'USDC' else 0 for r in L], 'int64'); k.bad = np.zeros(len(L), bool); k.dup = np.zeros(len(L), bool); k.dol = [AL.dollars(r) for r in L]
    oa = np.argsort(k.arr, kind='stable'); k.oa, k.arr_a = oa, k.arr[oa]
    k.thin_at = lambda P: a1.thin[c].thin_at(P)
    return k
def a1_lines(u, sids, market=False):
    lines = []; silent = a1.silent(u); res = {}
    for c in coins:
        k = a1_coin(c, u)
        for sid in sids:
            r = k.ev(u, A1SET[sid]); res.setdefault(sid, []).append((c, r, r)); lines.append(('A1.' + sid, c, A1P.coin_row(c, u, r, silent)))
    if market:
        for sid, base in (('S12', 'S08'), ('S13', 'S09')):
            lines.append(('A1.' + sid, 'MARKET', A1P.market_rows(u, res[base])[0]))
    return lines
zs = {'D2': {}, 'D3': {}}
def z_start():
    got = 0
    for g, code_, cast in (('D2', 'D2.S04', None), ('D3', 'D3.S16', None)):
        try:
            v = past.market(code_, Dp)                                   # v3: SEED up to its last day, then own rows
            if v is None:
                raise NotBuilt('%s %s: not in the seed or own rows' % (code_, Dp))
            v = np.asarray(v, float); d_ = RB.d0_us(Dp); step = 86400_000_000 / len(v)
            for k in range(1440):
                x = v[int(k * MIN / step)]
                if np.isfinite(x):
                    zs[g][d_ + k * MIN] = (None, Fraction(repr(float(x))), '', d_ + k * MIN, False, 0); got += 1
        except Exception as e:
            print('z base', code_, repr(e)[:120], flush=True)
        for h in range(24):
            q = '%s/day=%s/export_%02d.tsv' % (out, D, h)
            if os.path.exists(q):
                with open(q) as f:
                    for l in f:
                        if l.startswith(code_ + '\tMARKET\t'):
                            a_ = l.rstrip('\n').split('\t')
                            if a_[4] != 'NaN':
                                zs[g].setdefault(int(a_[2]), (None, Fraction(a_[4]), '', int(a_[2]), False, 0)); got += 1
    print('24 h market values held', got, flush=True)
if WST is None:
    z_start()
else:
    zs = WST['zs']
CL.MM_DIR = os.environ.get('LL_MM_DIR') or None; CL.SEED_LAST = seed_last; CL.OWN_ROOT = own_root; CL.TODAY[0] = D; ctx = CL.CtxLive(CB, CK, CR, rd_seed, NotBuilt, D, coins, (out, layer_out)); ctx_codes = set(CL.COIN) | {x[0] for x in CL.ROW}
def ctx_put(lines):
    for code_, who, r in lines:
        if code_ in ctx_codes:
            ctx.put(code_, who, (r[1] - d0) // MIN, r[2], r[5] is None)
def ctx_hydrate():
    n = 0
    for h in range(24):
        q = '%s/day=%s/export_%02d.tsv' % (out, D, h)
        if os.path.exists(q):
            with open(q) as f:
                for l in f:
                    code_ = l[:l.index('\t')] if '\t' in l else ''
                    if code_ in ctx_codes:
                        a_ = l.rstrip('\n').split('\t'); ku = int(a_[2])
                        if (ku - d0) % MIN == 0:
                            ctx.put(code_, a_[1], (ku - d0) // MIN, None if a_[4] == 'NaN' else a_[4], not a_[7]); n += 1
    print('today hydrated', n, flush=True)
if WST is None:
    ctx_hydrate()
def gap_record(u):
    """at the first tick: the minutes of this day before it that this tool never wrote (a start, a stop), one row in day=<D>/GAPS.tsv; never backfilled"""
    import glob as g_
    import ll_store_v2 as ST                                             # V0_14_2: the binary TICKS and GAPS.parquet (a local import: the function is also run alone by the tests)
    last = d0 - MIN
    for f_ in g_.glob('%s/day=%s/TICKS_*.tsv' % (out, D)):
        for l_ in open(f_):
            a_ = l_.split('\t', 1)[0]
            if a_.isdigit() and int(a_) < u and int(a_) % MIN == 0:          # v3: minute ticks only (a 5 s C1_fine stamp hid the gap)
                last = max(last, int(a_))
    for f_ in sorted(g_.glob('%s/day=%s/TICKS_*.parquet' % (out, D))) + sorted(g_.glob('%s/day=%s/TICKS_*.r*.arrow' % (out, D))):   # V0_14_2: the binary TICKS
        try: t_ = ST.read_hour(os.path.dirname(f_), os.path.basename(f_).split('.')[0])
        except Exception: t_ = None
        if t_ is not None and 'c0' in t_.column_names:
            for a_ in t_.column('c0').to_pylist():
                if a_ and a_.isdigit() and int(a_) < u and int(a_) % MIN == 0: last = max(last, int(a_))
    if u - last > MIN:
        a_, b_ = last + MIN, u - MIN; z_ = lambda x: time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(x / 1e6))   # V0_14_2: GAPS.parquet (ll_store_v2)
        ST.append_table('%s/day=%s/GAPS.parquet' % (out, D), dict(from_minute_us=a_, to_minute_us=b_, from_utc=z_(a_), to_utc=z_(b_), minutes=(b_ - a_) // MIN + 1,
                        cause='not running: a start (the first tick of this run is %s)' % z_(u), written_utc=z_(time.time() * 1e6)))
TN = {}
def tl_flush(c=None):
    """the trades read since the last call, as array chunks: done after each read between ticks, so a tick converts only its last second of rows"""
    for c_ in ([c] if c is not None else coins):
        new = trades[c_]
        if new:
            trades[c_] = []
            TN.setdefault(c_, []).append((np.array([x[0] for x in new], 'int64'), np.array([x[1] for x in new], 'int64'), np.array([x[2] for x in new], 'int64'), np.array([x[3] for x in new], 'float64'), np.array([x[4] for x in new], 'int64')))
TA = {}
def tl_tick(u):
    lines = a1_lines(u, ['S03', 'S04', 'S05', 'S06', 'S07', 'S08', 'S09', 'S10', 'S11'], True); W = 60_000_000
    for c, s in ro[2]:
        tl_flush(c); lim = u - 2 * W           # the held window as arrays: only the new rows are turned into arrays each tick (a 10 Oct 2025 minute held millions of tuples; 6x stress J20267969: 180-355 ms)
        o = TA.get(c); ch = TN.pop(c, [])
        if ch:
            nw = tuple(np.concatenate([x[i] for x in ch]) for i in range(5)); nw = tuple(x[np.lexsort((nw[4], nw[3], nw[2], nw[1], nw[0]))] for x in nw)
            if o is None or not len(o[0]) or not len(nw[0]) or nw[0][0] > o[0][-1]:
                o = nw if o is None else tuple(np.concatenate([o[i], nw[i]]) for i in range(5))   # the new rows all later: already in order, no sort of the whole window
            else:
                o = tuple(np.concatenate([o[i], nw[i]]) for i in range(5)); o = tuple(x[np.lexsort((o[4], o[3], o[2], o[1], o[0]))] for x in o)   # the order sorted() gave the tuples: stamp, id, arrival, price   # the order sorted() gave the tuples: stamp, id, arrival, price
        if o is None:
            o = tuple(np.zeros(0, t_) for t_ in ('int64', 'int64', 'int64', 'float64', 'int64'))
        n_ = len(o[0]); j = max(min(int(np.searchsorted(o[0], lim, 'left')), n_) - 1, 0) if n_ else 0   # as before: keep from the last row before lim
        o = TA[c] = tuple(x[j:] for x in o)
        alive = a1.is_alive(c, u); thin, nobase = a1.thin[c].thin_at(u)
        reason = 'TRADES_HOLE' if not alive else 'THIN_FEED' if thin else None
        liqs[c] = [r for r in liqs[c] if r['t_ex_us'] > u - 700_000_000]
        k = C13.Coin.__new__(C13.Coin); k.coin, k.sym, k.D, k.Dp, k.d0 = c, s, D, Dp, d0; k.pp = 10; k.has = {D: True, Dp: True}
        k.T = o[0]; k.A = o[2]; k.BAD = np.zeros(len(o[0]), bool); k.DUP = np.zeros(len(o[0]), bool); k.PX = o[4]
        k.rl = type('R', (), {'alive': lambda self, P, a=alive: a})()
        k.thin_at = lambda P, t=(thin, nobase): t
        ta = k.trades_at(u)
        for sid_ in ('S01', 'S02', 'S03', 'S04'):
            lines.append(('C13.' + sid_, c, C13.trade_row(c, u, ta, sid_)))
    return lines
def book_tick(u):
    lines = []; st = []
    for c, s in ro[2]:
        r = D2.coin_tops(c, s, D, 'bt', [u])[0][0]; st.append((c, r))
        for sid in ('S01', 'S02', 'S03'):
            lines.append(('D2.' + sid, c, D2.coin_row(c, u, r, sid)))
        x = C13.Coin.__new__(C13.Coin); x.coin, x.sym, x.D, x.Dp, x.store, x.packs, x.expected = c, s, D, Dp, 'live', None, None
        lines.append(('C13.S05', c, C13.book_row(c, u, x.book_at(C13.RB.BookTickerReader, 'book_ticker_v2', [u])[0][0])))
    m = D2.market_at(st)
    zs['D2'][u] = m; hs_ = sorted(k for k in zs['D2'] if k > u - 86_400_000_000); lines.append(('D2.S05', 'MARKET', D2.market_rows(hs_, [u], zs['D2'])['S05'][0]))
    lines.append(('D2.S04', 'MARKET', ('MARKET', u, None if m[1] is None else D2.fixed(m[1].numerator, m[1].denominator, 4), m[3] or u, bool(m[4]), m[0], m[2])))
    return lines, st
th = Tail('hl_ctx')
held = HT.HeldTops(C1, LB, root, ro[2], os.path.join(os.path.dirname(out), 'held_tops_%d' % len(ro[2]))); SET60 = [s for s in C1.SET if s['step_s'] == '60']; SETG = [s for s in C1.SET if s['step_s'] != '60']; recent = {c: {} for c in coins}
def hold_past(u):
    """minute ends of the last 25 h: sealed hours from the cache or the files, the hours not sealed yet from the rows just read"""
    h = u // 3600_000_000 * 3600_000_000 - 25 * 3600_000_000; last = None
    while h < u:
        dd, hh = time.strftime('%Y%m%d', time.gmtime(h / 1e6)), int(time.strftime('%H', time.gmtime(h / 1e6)))
        if held.sealed_hour(dd, hh):
            last = h + 3600_000_000
        h += 3600_000_000
    return last
FB.DAY0 = RB.d0_us; FB.DAY = 40 * 86_400_000_000; depth = {c: LD.Depth(FB, c, s, d0 - 86_400_000_000, 180_000_000) for c, s in ro[2]}; nq = LD.NoQuotes()
V1D.BK.BookReader = lambda coin, **k: depth[coin]; V1D.QT.QuotesReader = lambda coin, **k: nq
td, tsn = Tail('depth'), Tail('depthSnapshot')
def feed_depth(first=False):
    for b in tsn.poll():
        d = b.to_pydict(); per = {}
        for i, s in enumerate(d['symbol']):
            if s in bysym:
                per.setdefault(s, []).append({k: d[k][i] for k in FB.SCOLS})
        for s, rows in per.items():
            depth[bysym[s]].snaps(rows)
    buf = []; n = [0]; tot = 0
    def go():
        if buf:
            t = pa.Table.from_batches(buf); buf.clear(); n[0] = 0
            t = t.select(list(FB.MCOLS) + ['symbol'])
            for s, x in LD.split(None, t, bysym).items():
                depth[bysym[s]].table(x)
            for x in depth.values():
                x.trim(now())                                  # the start's book rows are text: only the tail stays
    for b in td.poll():
        buf.append(b); n[0] += b.num_rows; tot += b.num_rows
        if n[0] > 200_000:
            go()
    go()
    return tot
def d3_tick(u):
    for x in depth.values():
        x.trim(u)
    got = [(c, *V1D.coin_job((c, s_, D, [u - MIN, u], None, None, None))[1:]) for c, s_ in ro[2]]; o = V1D._assemble(got, ro, [u], [u]); lines = []
    for sid, rows in o.items():
        if '.' not in sid and sid != 'S17':
            lines += [('D3.' + sid, r[0], r) for r in rows]
    zs['D3'][u] = V1D.market_at([(g[0], (lambda r: (r[0], r[1]['S01'] if r[0] is None else None, r[2]))(g[1][u])) for g in got]); hs_ = sorted(k for k in zs['D3'] if k > u - 86_400_000_000)
    lines.append(('D3.S17', 'MARKET', V1D.z_rows(hs_, [u], zs['D3'])[0]))
    return lines
def cost_rows(c, u):
    R_ = BX._bt_rows(books[c].pack(D)); t, a = BX._fill(R_) if len(R_['t']) else (R_['t'], R_['arr'])
    k = COST.k1_points(R_, t, a, np.array([u], 'int64'), d0, True, True); cd = int(k['code'][0])
    rs = COST.R1[cd - 1] if cd else None
    return ('X1.COST.S01', c, (c, u, None if cd else repr(float(k['v'][0])), u, rs == 'BOOK_HOLE', rs, ''))
c1hist = {}
def c5_lines(rows, u):
    c1hist[u] = {k: v for k, v in rows.items() if k in ('S10', 'S11', 'S12', 'S13', 'S14')}
    for k in [k for k in c1hist if k < u - 1_860_000_000]:
        del c1hist[k]
    r5 = {k: list(v) + list(c1hist.get(u - 1_800_000_000, {}).get(k, [])) for k, v in c1hist[u].items()}; X5 = C5.C1Rows(r5); lines = []
    for s in C5.SET:
        o = C5.compute(s, coins, X5, 'B', u); lines.append(('C5.' + s['setting'], 'MARKET', C5.row(u, o)))
    return lines
def c2_lines(rows, u):
    X = C2.C1Rows(rows); lines = []
    for s in C2.SET:
        for who in (coins if s['scope'] == 'coin' else ['MARKET']):
            v, ka, rs, st, cov, strict = C2.compute(s['setting'], who, coins, X, 'B', u)
            lines.append(('C2.' + s['setting'], who, (who, u, v, ka, st, rs, '')))
            if s['setting'] == 'S02':
                lines.append(('C2.S02.coverage', who, (who, u, cov, u, False, None, '')))
    return lines
E1H0 = RB.d0_us(E1V1.shift(D, -E1V1.HIST_DAYS)); nh = 24 * (E1V1.HIST_DAYS + 1); empty = dict(reason='NOT_BUILT', q=None, ka=0, stale=False, cov=0, flags=[]); s05b = [empty] * nh
def load_s05():
    got = 0
    for k in range(1, E1V1.HIST_DAYS + 1):
        dd = E1V1.shift(D, -k); d_ = RB.d0_us(dd)
        try:
            v = past.market('E1.S05', dd)                                 # v3: SEED up to its last day, then own rows
            if v is None:
                raise NotBuilt('E1.S05 %s: not in the seed or own rows' % dd)
            v = np.asarray(v, float)
        except Exception as e:
            print('E1 base', dd, repr(e)[:120], flush=True); continue
        step = 86400_000_000 / len(v)
        for h in range(24):
            x = v[int(h * HOUR_ / step)]
            if np.isfinite(x):
                s05b[(d_ + h * HOUR_ - E1H0) // HOUR_] = dict(reason=None, q=Fraction(repr(float(x))), ka=d_ + h * HOUR_, stale=False, cov=0, flags=[]); got += 1
    print('E1 base hours from the tables', got, flush=True)
if WST is None:
    load_s05()
else:
    s05b = WST['s05b']; E1H0 = WST['E1H0']
def e1_tick(u):
    lines = []; B = {}; pts = [u]
    for c, s_ in ro[2]:
        cc, rows, hl, src = E1.V2.coin_job((c, s_, D, pts, [], 'live', 'live', None, None, True))
        for sid, rr in rows.items():
            if '.' not in sid:
                lines.append(('E1.' + sid, c, rr[0]))
        B[c] = (E1.b_reads(c, s_, pts, 'live', None, None)[0], [])
    x5 = E1.market_b('S05', u, [(c, B[c][0][0]) for c in coins])
    if u % HOUR_ == 0:
        s05b[(u - E1H0) // HOUR_] = x5
    Hc = E1.HoursC(E1H0, s05b); m = E1.market_rows_b(ro, B, Hc, 0, u)
    for sid in ('S05', 'S06', 'S07', 'S08'):
        lines.append(('E1.' + sid, 'MARKET', m[sid]))
    return lines
SET25 = next(s for s in C1.SET if s['setting'] == 'S25'); retx = None; RS25 = {}
def s25_at(c, P):
    r = C1.ret(held.at(c, P), held.at(c, C1.window_start(SET25, P)), 'frac')
    return None if r[1] is None else r[1]
def retx_start(un):
    global retx
    def s25(dd, c):
        x_ = past.coin('C1.S25', dd) if not past.seed(dd) else None      # v3: own rows (sealed or the export files) for a day after the seed
        if x_ is not None:
            return x_[coins.index(c)]
        q_ = {}
        for h in range(24):
            f_ = '%s/day=%s/export_%02d.tsv' % (out, dd, h)
            if os.path.exists(f_):
                q_.setdefault(dd, []).append(f_)
        if dd not in RS25:
            a_ = {x: np.full(1440, np.nan) for x in coins}
            for f_ in q_.get(dd, []):
                with open(f_) as f:
                    for l in f:
                        if l.startswith('C1.S25\t'):
                            b_ = l.split('\t')
                            if b_[1] in a_ and b_[4] != 'NaN':
                                a_[b_[1]][int(b_[2]) // 1_000_000 % 86400 // 60] = float(b_[4])
            RS25[dd] = a_ if q_.get(dd) else None
        return None if RS25[dd] is None else RS25[dd][c]
    retx = LR.Retx(RX, rd_seed, coins, D, C1.shift, s25)
    for k in range((un - d0) // MIN):
        retx.put(k, {c: s25_at(c, d0 + k * MIN) for c in coins})
    y0 = d0 - 86_400_000_000                                  # yesterday, table not built: from the held tops, the same code as today's
    for i, c in enumerate(retx.coins):
        for k in range(1440):
            if retx.val[i, 4320 + k] != retx.val[i, 4320 + k]:
                x = s25_at(c, y0 + k * MIN)
                if x is not None:
                    retx.val[i, 4320 + k] = float(x)
        if np.isfinite(retx.val[i, 4320:5760]).any() and np.isfinite(retx.val[i, 1440:4320]).any():
            retx.ok[i] = True
def retx_tick(u, c1r):
    k = (u - d0) // MIN; retx.put(k, {r[0]: r[2] for r in c1r['S25']})
    f = lambda s: dict(k=k, who={r[0]: r[2] for r in c1r[s]})
    o = retx.tick(k, {s: f(s) for s in ('S12', 'S13', 'S16', 'S18')}); lines = []
    for sid, v in o.items():
        for c, (x, rs) in v.items():
            lines.append(('X1.RETX.' + sid, c, (c, u, None if x is None else repr(x), u, False, rs, '')))
    return lines
def c1_tick(u):
    held.cur = books; lines = []; g = {c: C1.Tops(c, s, 'B', 'live').get([u])[u] for c, s in ro[2]}
    for c in coins:
        held.put(c, u, g[c])
    held.cut(u - 86_460_000_000)
    c1r = {}
    for s in SET60:
        who = coins if s['scope'] in ('coin', 'market') else ['BTC']; sid = s['setting']; R_ = []
        for c in who:
            r = C1.ret(g[c], held.at(c, C1.window_start(s, u)), s['unit']); R_.append((c, r))
            if s['scope'] != 'market':
                lines.append(('C1.' + sid, c, C1.coin_row(c, u, r))); c1r.setdefault(sid, []).append(C1.coin_row(c, u, r))
        if s['scope'] == 'market':
            lines.append(('C1.' + sid, 'MARKET', C1.market_rows(u, R_, s['unit'])[0]))
    return lines, c1r
def c1_fine(u):
    """the 5 s and 30 s settings at grid moment u"""
    held.cur = books; lines = []
    for c, s_ in ro[2]:
        recent[c][u] = C1.Tops(c, s_, 'B', 'live').get([u])[u]
        for k in [k for k in recent[c] if k < u - 40_000_000]:
            del recent[c][k]
        for s in SETG:
            if (u - d0) % (int(s['step_s']) * 1_000_000) == 0:
                st = recent[c].get(C1.window_start(s, u), ('BOOK_HOLE',))
                lines.append(('C1.' + s['setting'], c, C1.coin_row(c, u, C1.ret(recent[c][u], st, s['unit']))))
        lines.append(cost_rows(c, u))
    if (u - d0) % 30_000_000 == 0 and (u - d0) % MIN:
        feed_tl(); lines += a1_lines(u, ['S03', 'S04', 'S07'])
    return lines
def feed_hl():
    n = 0; per = {}
    for b in th.poll():
        d = b.to_pydict(); r = d['recv_wall_ns']
        for i, s in enumerate(d['symbol']):
            c = byhl.get(s)
            if c is None:
                continue
            v = tuple(FP.dec_hl(d[m][i], d[e][i]) for m, e in FP.VALS)
            if hlast.get(c) == v:
                continue
            hlast[c] = v; a = r[i] // 1000
            per.setdefault(c, []).append((a, 'hyperliquid,%s,%d,%d,,%s,,%s,,%s,%s' % (hln[c].upper(), a, a, v[0], v[1], v[2], v[3])))
    for c, L in per.items():
        dd = time.strftime('%Y%m%d', time.gmtime(L[0][0] / 1e6)); hll[c].add(dd, [l for a, l in L]); n += len(L)
    return n
def feed():
    for b in to.poll():
        d = b.to_pydict()
        for i, s in enumerate(d['symbol']):
            if s in ois:
                ois[s].append((d['recv_wall_ns'][i], d['time'][i], C.num(d['oi_m'][i], d['oi_e'][i])))
    n = 0
    for b in tm.poll():
        d = b.to_pydict(); syms = d['symbol']; cols = ('E', 'recv_wall_ns', 'T_next_funding', 'r_m', 'r_e', 'i_m', 'i_e', 'p_m', 'p_e'); per = {}
        for i, s in enumerate(syms):
            if s in bysym:
                per.setdefault(s, []).append(i)
        for s, ix in per.items():
            c = {k: [d[k][i] for i in ix] for k in cols}; rows = C.rows_derivative_ticker(c, s, ois[s], [])
            dd = time.strftime('%Y%m%d', time.gmtime(c['E'][0] / 1000))
            live[bysym[s]].add(dd, [','.join(r) for r in rows]); n += len(rows)
            rc = c['recv_wall_ns'][-1]; k = [o for o in ois[s] if o[0] > rc]; old = [o for o in ois[s] if o[0] <= rc]
            ois[s] = old[-1:] + k
    return n
def fh(u, name):
    day = time.strftime('%Y%m%d', time.gmtime(u / 1e6)); hh = time.strftime('%H', time.gmtime(u / 1e6)); p = '%s/day=%s' % (out, day); os.makedirs(p, exist_ok=True)
    return ST.TeeFile('%s/%s_%s.tsv' % (p, name, hh))                   # V0_14_1: text + typed binary (ll_store_v1)
def c4_child():
    c4_load(); keys = ('fday', 't', 'arr', 'num', 'known', 'unk')
    return C4T[0], {c: ({k: getattr(c4[c], k) for k in keys}, c4[c].E, c4[c].bsum, c4[c].s60, c4[c].p60, c4[c].bmax) for c in coins}
def c4_apply():
    t_, st_ = in_child(c4_child); C4T[0] = t_
    for c, (arrs, E_, bs_, s6_, p6_, bm_) in st_.items():
        x = c4[c]
        for k, v in arrs.items():
            getattr(x, k)[:] = v
        x.E = E_; x.g.E = E_; x.g.J = E_ // 60; x.bsum[:] = bs_; x.s60[:] = s6_; x.p60[:] = p6_; x.bmax[:] = bm_; x.g.cache = {}
import ll_c4_parts_v1 as C4P                                     # V0_14: C4's sealed hours and live tail (pure split and exact restore)
c4_hour = lambda H: C4P.c4_hour(c4, coins, H)
c4_tail = lambda HB: C4P.c4_tail(c4, coins, HB)
if WST is None:
    print('rss before C4 load', RSS(), flush=True); c4_apply(); print('rss after C4 load', RSS(), flush=True)
else:
    a0 = time.time(); HPC = {}
    def hpart(H):
        if H not in HPC:
            p_ = warm.parts.get('hour', W.hkey(H), 'main'); HPC[H] = p_
        return HPC[H]
    class _HP:
        get = staticmethod(lambda H: (hpart(H) or {}).get('c4'))
    if not C4P.c4_restore(c4, coins, WST['c4'], WST['hb'], _HP.get, lambda S0_: C4L.C4Coin(C4, S0_, d0, 52 * 3600)):
        print('WARM C4: an hour part is missing (%s): C4 read from the sealed hours as a COLD start' % warm.parts.seen, flush=True)
        c4 = {c: C4L.C4Coin(C4, C4S0, d0, 52 * 3600) for c, s in ro[2]}; C4T[0] = C4S0; c4_apply()
    else:
        C4T[0] = WST['C4T']
    print('WARM C4 from %d hour parts and the slot %.1f s' % (len(HPC), time.time() - a0), flush=True)
import types
STATE = ('live', 'hll', 'hlast', 'books', 'ois', 'tm', 'to', 'tb', 'th', 'td', 'tsn', 'depth', 'a1', 'fol', 'trades', 'liqs')
TAILS = ('tm', 'to', 'tb', 'th', 'td', 'tsn')
def to_plain(st):
    """V0_14 (J20270411: a slot held objects of this script's own classes, Tail and RosterAll; a start loads the slot before they exist, so
    every slot read failed with AttributeError and B main started COLD): in the slot child, the Tails become plain tuples, A1Live's roster
    is dropped; from_plain puts them back after the classes exist"""
    for k in TAILS:
        if k in st and isinstance(st[k], Tail):
            st[k] = ('TAIL', st[k].s, st[k].parts, st[k].h)
    if st.get('a1') is not None:
        st['a1'].roster = None
    return st
def from_plain(st):
    for k in TAILS:
        v = st.get(k)
        if isinstance(v, tuple) and len(v) == 4 and v[0] == 'TAIL':
            t = Tail(v[1]); t.parts, t.h = v[2], v[3]; st[k] = t
    if st.get('a1') is not None:
        st['a1'].roster = RosterAll()
    return st
DEPTH_S = float(os.environ.get('LL_DEPTH_S') or 300)          # V0_14: the depth books (about 40 M python items: too big for the 60 s slot) in their own two slots, every DEPTH_S
DSTATE = ('depth', 'td', 'tsn')
dslots = W.SL.Slots(warm.dir, 'main_depth_%s.pkl', version=VERSION, fork=True, nice=10, log=lambda m: print(m, flush=True), max_s=300); DNEXT = [time.time() + DEPTH_S]
def make_depth():
    """V0_14: the depth slot, in its forked child: the books and the two recorder positions they were read to"""
    st = to_plain({k: globals()[k] for k in DSTATE}); strip(st, set(), [])
    return st
def strip(o, seen, mods):
    """module references inside the objects handed back (a pickle cannot carry a module): set aside, put back in the parent"""
    if id(o) in seen or isinstance(o, (str, bytes, int, float, np.ndarray)):
        return
    seen.add(id(o))
    if isinstance(o, dict):
        for v in list(o.values()):
            strip(v, seen, mods)
    elif isinstance(o, (list, tuple, set)):
        for v in list(o):
            strip(v, seen, mods)
    elif hasattr(o, '__dict__'):
        for k, v in list(vars(o).items()):
            if isinstance(v, types.ModuleType):
                mods.append((id(o), k, v.__name__)); setattr(o, k, None)
            else:
                strip(v, seen, mods)
ATB, ATH = next(iter(live.values()))._at, next(iter(hll.values()))._at
def first_child():
    t0 = time.time(); n_ = (feed(), feed_hl(), feed_book(), feed_tl(), feed_depth(True)); lim_ = now() - 180_000_000
    for c in coins:
        trades[c] = [x for x in trades[c] if x[0] >= lim_] or trades[c][-1:]
    flush_hist()
    for x in list(live.values()) + list(hll.values()):
        x._at = None                                         # a function of a patched class: put back in the parent
    st = {k: globals()[k] for k in STATE}; mods = []; strip(st, set(), mods)
    keys = ('fday', 't', 'arr', 'num', 'known', 'unk')
    return n_, time.time() - t0, st, mods, held.m, hl[0], C4T[0], {c: ({k: getattr(c4[c], k) for k in keys}, c4[c].E, c4[c].bsum, c4[c].s60, c4[c].p60, c4[c].bmax) for c in coins}
def restore(st, mods):
    ids = {}
    def walk(o, seen):
        if id(o) in seen or isinstance(o, (str, bytes, int, float, np.ndarray)):
            return
        seen.add(id(o)); ids.setdefault('objs', []).append(o)
        if isinstance(o, dict):
            for v in o.values():
                walk(v, seen)
        elif isinstance(o, (list, tuple, set)):
            for v in o:
                walk(v, seen)
        elif hasattr(o, '__dict__'):
            for v in vars(o).values():
                walk(v, seen)
    return ids
t0 = time.time(); print('start, reading the parts of the last hours', flush=True)
if WST is None:
    n_, sec_, st_, mods_, hm_, hl0_, c4t_, c4s_ = in_child(first_child)
else:                                                    # V0_14 WARM: the live state from the slot, the held tops from the hour parts and the slot
    a0 = time.time(); st_ = from_plain(dict(WST['st'], **WST['mins'])); mods_ = []; hl0_ = WST['lastu']; c4t_ = C4T[0]; c4s_ = {}; hm_ = {c: {} for c in coins}
    for H in range((WST['hb'] - 25 * HOUR_) // HOUR_ * HOUR_, WST['hb'], HOUR_):
        for c_, d_ in ((hpart(H) or {}).get('tops') or {}).items():
            hm_.setdefault(c_, {}).update(d_)
    for c_, d_ in WST['held'].items():
        hm_.setdefault(c_, {}).update(d_)
    n_ = (0,); sec_ = time.time() - a0
if WST is not None and DEPTH_S > 0:                       # V0_14 WARM: the depth books from their own slot (written every DEPTH_S), the rows since by the replay below
    gd_ = dslots.newest(time.time_ns(), int(DEPTH_S) + warm.max_gap_s, warm.planned)   # the start's planned limit (its note is closed by then: J20270522)
    if gd_ is not None:
        dslots.take(gd_[0]); st_ = dict(st_, **from_plain(dict(depth=gd_[0]['depth'], td=gd_[0]['td'], tsn=gd_[0]['tsn']))); print('WARM depth from %s, %.0f s old' % (os.path.basename(gd_[1]), (time.time_ns() - gd_[0]['wall_ns']) / 1e9), flush=True)
    else:
        print('WARM depth: no depth slot (%s): the books read from the recorder as a COLD start' % '; '.join(dslots.seen), flush=True); feed_depth(True)
globals().update(st_); hl[0] = hl0_
for c_, d_ in hm_.items():
    held.m[c_].update(d_)
C4T[0] = c4t_
for c, (arrs, E_, bs_, s6_, p6_, bm_) in c4s_.items():
    x = c4[c]
    for k, v in arrs.items():
        getattr(x, k)[:] = v
    x.E = E_; x.g.E = E_; x.g.J = E_ // 60; x.bsum[:] = bs_; x.s60[:] = s6_; x.p60[:] = p6_; x.bmax[:] = bm_; x.g.cache = {}
del st_, hm_, c4s_
for x in live.values():
    x.RB = RB; x._at = ATB
for x in hll.values():
    x.RB = RH; x._at = ATH
for x in depth.values():
    x.FB = FB
FVm = FV.feed_modules(feedc); fol.RD, fol.BL = FVm[0], FVm[1]
hist = None; FIRST = [True]
print('first feed rows', n_, '%.1f s' % sec_, 'module refs put back', len(mods_), sorted({m[1] + ':' + m[2] for m in mods_})[:8], flush=True)
print('rss after first feed', RSS(), flush=True)
def held_child():
    l_ = hold_past(now()); return l_, held.m
if WST is None:
    a0 = time.time(); ls, hm_ = in_child(held_child)
    for c_, d_ in hm_.items():
        held.m[c_].update(d_)
    del hm_; flush_hist(); retx_start(now() // MIN * MIN); print('held tops of sealed hours to', ls, '%.1f s' % (time.time() - a0), flush=True)
else:                                                    # V0_14 WARM: RETX as held (its grid in the slot)
    retx = LR.Retx.__new__(LR.Retx); retx.RX, retx.coins = RX, list(coins); retx.b = retx.coins.index('BTC'); retx.val, retx.ok, retx.D = WST['retx']['val'], WST['retx']['ok'], WST['retx']['D']
    RS25.update(WST['RS25']); hist = None
tl_tick(now() // MIN * MIN)                                 # the first pass over the start's rows, before the first tick
def ctx_child():
    ctx.market_start(k0); return ctx.mdays, ctx.mhist, ctx.mtoday
def ctx_cols(H):
    """V0_14: today's context input columns of hour H (minutes k of that hour, k = minute of the tick), as held"""
    k_ = (H - d0) // MIN
    if k_ < 0 or k_ >= 1440:
        return None
    sl = slice(k_, min(k_ + 60, 1440))
    return dict(day=D, k=k_, v={c: a[:, sl].copy() for c, a in ctx.v.items()}, e={c: a[:, sl].copy() for c, a in ctx.e.items()}, rv={x: a[sl].copy() for x, a in ctx.rv.items()}, re={x: a[sl].copy() for x, a in ctx.re.items()})
def ctx_cols_put(p_):
    sl = slice(p_['k'], p_['k'] + next(iter(p_['rv'].values())).shape[0])
    for c, a in p_['v'].items():
        ctx.v[c][:, sl] = a
    for c, a in p_['e'].items():
        ctx.e[c][:, sl] = a
    for x, a in p_['rv'].items():
        ctx.rv[x][sl] = a
    for x, a in p_['re'].items():
        ctx.re[x][sl] = a
a0 = time.time(); k0 = min((now() - d0) // MIN, 1439)                  # V0_14: a WARM start on a slot of yesterday stays in its day
if WST is None:
    ctx.mdays, ctx.mhist, ctx.mtoday = in_child(ctx_child)
else:                                                    # V0_14 WARM: today's columns from the hour parts and the slot, the market sheet from the slot
    for H in range(d0, WST['hb'], HOUR_):
        p_ = (hpart(H) or {}).get('ctx')
        if p_ is not None and p_['day'] == D:
            ctx_cols_put(p_)
    if WST['ctx'] is not None:
        ctx_cols_put(WST['ctx'])
    dp_ = warm.parts.get('day', D, 'ctx')                                # the sealed-day part: the market sheet's 31 past days and the context caches of past days
    if dp_ is not None:
        ctx.mdays, ctx.mhist = dp_['mdays'], dp_['mhist']; n_ = CL.put_day_part(ctx, dp_['part'])
    else:
        n_ = -1; ctx.mdays, ctx.mhist, ctx.mtoday = in_child(ctx_child)               # no day part: the market sheet rebuilt as a COLD start does
    ctx.mtoday = WST['mtoday'] if dp_ is not None else ctx.mtoday
    print('WARM day part: caches put back %d' % n_, flush=True)
    print('WARM hour parts read', len(HPC), 'unreadable', warm.parts.seen, flush=True); HPC.clear()   # the parts' copies let go: the state holds what it needs
ctx.step(k0); print('context loaded %.1f s' % (time.time() - a0), flush=True)
import gc
gc.collect(); gc.freeze(); gc.set_threshold(200000, 50, 1000)   # the start's objects stay out of every later collection: a full pass over them stops a tick for a second
a0 = time.time(); nf0 = feed() + feed_hl() + feed_book() + feed_tl() + feed_depth(); print('rows read since the child', nf0, '%.1f s' % (time.time() - a0), flush=True)   # so the first tick reads only its last seconds
def sizes(tag):
    if not os.environ.get('LL_SIZES'):
        return
    seen = set()
    def nb(o, dep=0):
        if id(o) in seen or dep > 6:
            return 0
        seen.add(id(o))
        if isinstance(o, np.memmap):
            return 0
        if isinstance(o, np.ndarray):
            return o.nbytes if o.base is None or not isinstance(o.base, np.memmap) else 0
        if isinstance(o, dict):
            return sum(nb(v, dep + 1) for v in list(o.values()))
        if isinstance(o, (list, tuple, set)):
            return sum(nb(v, dep + 1) for v in list(o)[:200000])
        if hasattr(o, '__dict__') and not isinstance(o, type) and type(o).__module__ not in ('builtins',) and not hasattr(o, '__file__'):
            return nb(vars(o), dep + 1)
        return 0
    r = sorted(((nb(v), k) for k, v in list(globals().items()) if not k.startswith('__')), reverse=True)[:25]
    print('SIZES', tag, ' '.join('%s=%.0fMB' % (k, b / 2**20) for b, k in r if b > 20 * 2**20), flush=True)
def subprocess_fp():
    import subprocess
    o = subprocess.run(['footprint', '-p', str(os.getpid())], capture_output=True, text=True).stdout; i = o.find('Footprint: ')
    return o[i + 11:].split('(')[0].strip() if i >= 0 else '?'
READ_S = float(os.environ.get('LL_READ_S') or 1); 
def counts():
    def sh(o, dep=0):
        b = n = 0
        if isinstance(o, np.ndarray) and not isinstance(o, np.memmap):
            return o.nbytes, 0
        if isinstance(o, (list, tuple, set)):
            return 0, len(o)
        if isinstance(o, dict):
            n = len(o)
            if dep < 2:
                for v in list(o.values()):
                    b_, n_ = sh(v, dep + 1); b += b_; n += n_
            return b, n
        if hasattr(o, '__dict__') and dep < 2:
            for v in list(vars(o).values()):
                b_, n_ = sh(v, dep + 1); b += b_; n += n_
        return b, n
    def deep(o, seen_, dep=0):
        if dep > 5 or id(o) in seen_:
            return 0, 0
        seen_.add(id(o))
        if isinstance(o, np.ndarray):
            return (0 if isinstance(o, np.memmap) or isinstance(o.base, np.memmap) else o.nbytes), 1
        if isinstance(o, dict):
            b = n = 0
            for v in list(o.values())[:5000]:
                b_, n_ = deep(v, seen_, dep + 1); b += b_; n += n_
            return b, n + len(o)
        if isinstance(o, (list, tuple)):
            b = n = 0
            for v in list(o[:2000]) if isinstance(o, list) else list(o)[:2000]:
                b_, n_ = deep(v, seen_, dep + 1); b += b_; n += n_
            return b, n + len(o)
        if hasattr(o, '__dict__') and not isinstance(o, type) and not hasattr(o, '__file__'):
            return deep(vars(o), seen_, dep + 1)
        return 0, 0
    out = []; sn = set()
    for k in ('live', 'hll', 'books', 'hist', 'none', 'depth', 'c4', 'held', 'retx', 'zs', 'a1', 'trades', 'liqs', 'seen', 'ois', 'ctx'):
        if k in globals():
            b, n = deep(globals()[k], sn); out.append('%s=%.0fMB/%d' % (k, b / 2**20, n))
    mods = []
    for mn, m in list(sys.modules.items()):
        if m is not None and mn.split('.')[0].startswith(('prod_', 'll_', 'ctxp_', 'livelayer', 'feed', 'v1_', 'BX', 'rawcheck')):
            b, n = deep(vars(m), sn)
            if b > 5 * 2**20:
                mods.append((b, mn))
    out += ['mod:%s=%.0fMB' % (mn, b / 2**20) for b, mn in sorted(mods, reverse=True)[:8]]
    return ' '.join(out)
TR = os.environ.get('LL_TRACE'); TS = [None]
if TR:
    import tracemalloc; tracemalloc.start(3)
sizes('before loop'); NTK = [0]
print('rss before loop', RSS(), flush=True); lastf = time.time(); fed = 0; fedms = []; gnext = (now() // 5_000_000 + 1) * 5_000_000; GW = 2_000_000
nextm = (now() // MIN + 1) * MIN; end = time.time() + float(run_min) * 60 if float(run_min) > 0 else float('inf')   # v3: no stop at the day end
if WST is not None and WST.get('lastu') is not None:                     # V0_14 WARM: the minute that ended while down is ticked now (late, not a gap); older ones are gaps
    nextm = max(WST['lastu'] + MIN, now() // MIN * MIN)
clock = DCK.DayClock(D) if WST is None else WST['clock']; seals = {}; C4KEEP = 26 * 3600; LASTU = [None if WST is None else WST.get('lastu')]
def seal_missing(days):
    """the own days (ll_ownday_v2) that have export rows and no sealed ARRAYS.npz yet, sealed by the kit's SpawnTask at nice 10: the loop never waits"""
    todo = [x for x in days if not os.path.exists(os.path.join(own_root, 'day=%s' % x, 'ARRAYS.npz')) and os.path.isdir(os.path.join(out, 'day=%s' % x))]
    for x in todo:                                                       # V0_14: the kit's SpawnTask (a fresh process, its pid file and lock, retried once, named)
        if x not in seals:
            seals[x] = KC.SpawnTask(x, [sys.executable, '-B', os.path.abspath(OD.__file__), 'seal', own_root, x, forensics, out, layer_out], os.path.join(warm.dir, 'seal'), word='SEAL', ok_text='SEALED', nice=10, log=lambda m: print(m, flush=True), max_s=1800)
            seals[x].start(); print('SEAL started', x, flush=True)
def roll(u):
    """the day roll in place at the first tick of a new day (live_layer's pattern: the day in RAM, the older day let go, no restart)"""
    global D, Dp, d0, E1H0, s05b
    t_ = time.perf_counter(); old = D
    D = DR.day_of(u); Dp = old; d0 = RB.d0_us(D)
    for x in list(live.values()) + list(hll.values()) + list(books.values()):
        x.trim(Dp, u)
        for dd in [dd for dd in list(x._d) if dd < Dp]:
            del x._d[dd]
    for x in depth.values():
        x.d0 = d0 - 86_400_000_000
        if x.eng is not None:
            x.eng.d0 = x.d0
    nb = sum(c4[c].rebase(C4KEEP, d0) for c in coins)
    for g in zs.values():
        for k in [k for k in g if k <= u - 2 * 86_400_000_000]:
            del g[k]
    E1H0 = RB.d0_us(E1V1.shift(D, -E1V1.HIST_DAYS)); s05b = s05b[24:] + [empty] * 24
    retx.val[:, :5760] = retx.val[:, 1440:]; retx.val[:, 5760:] = np.nan; retx.D = D; RS25.clear()
    retx.ok[:] = np.isfinite(retx.val[:, 4320:5760]).any(axis=1) & np.isfinite(retx.val[:, 1440:4320]).any(axis=1)
    gone = ctx.roll_day(int(D)); t2 = time.perf_counter(); nm = ctx.roll_market(int(old)); past.forget(DR.shift(D, -45))
    print('ROLL main %s -> %s: C4 blocks dropped %d, context caches let go %d, market days %d (%.0f ms), %.0f ms in all' % (old, D, nb, gone, nm, (time.perf_counter() - t2) * 1e3, (time.perf_counter() - t_) * 1e3), flush=True)
def day_step(t):
    for w_ in clock.events(t):                                           # V0_14: the kit's day clock
        if w_ == 'roll':
            roll(t)
        elif w_ == 'gap':
            print('DAY GAP main: days never held', clock.gap_days, flush=True)
        elif w_ == 'seal':
            seal_missing([clock.prev])                                   # 00:02Z: the held day settled, sealed by a child
seal_missing([DR.shift(D, -k) for k in (3, 2, 1)])
def val(x):
    return '' if x is None else str(x)
def hb_now():
    """V0_14: the newest hour boundary up to which every hour-held part is whole: the last minute tick and C4's samples both past it"""
    if LASTU[0] is None:
        return None
    return min(LASTU[0], C4T[0]) // HOUR_ * HOUR_
def make_state():
    """V0_14: the slot, in the forked child on its frozen copy (so it may strip module references): first the sealed hours not yet on disk
    (each written once), then the live state"""
    HB = hb_now()
    if HB is None:
        raise RuntimeError('no minute tick yet: no slot')
    lo = min(c4[c].S0 for c in coins)                                     # every hour since the C4 origin (it moves only at a roll)
    for H in range(lo // HOUR_ * HOUR_, HB, HOUR_):
        if not warm.parts.have('hour', W.hkey(H), 'main'):
            try:
                c4p = c4_hour(H)
                if c4p is not None:
                    warm.parts.put('hour', W.hkey(H), 'main', dict(c4=c4p, tops={c: {t_: v_ for t_, v_ in held.m[c].items() if H < t_ <= H + HOUR_} for c in coins}, ctx=ctx_cols(H)))
            except Exception as e_:                                          # a part never blocks the slot: named, tried again at the next write
                print('PART hour %s NOT written: %r' % (W.hkey(H), e_), flush=True)
    if not warm.parts.have('day', D, 'ctx'):                              # the sealed-day part, once a day (the market sheet's past days change only at a roll)
        try:
            dp_ = CL.day_part(ctx); warm.parts.put('day', D, 'ctx', dict(mdays=ctx.mdays, mhist=ctx.mhist, part=dp_)); print('PART day %s written, %d caches, skipped %s' % (D, len(dp_['cache']), dp_['skipped'][:5]), flush=True)
        except Exception as e_:
            print('PART day %s NOT written: %r' % (D, e_), flush=True)
    for x in list(live.values()) + list(hll.values()):
        x._at = None
    st = to_plain({k: globals()[k] for k in STATE if not (DEPTH_S > 0 and k in DSTATE)}); mods = []; strip(st, set(), mods)
    return dict(D=D, clock=clock, lastu=LASTU[0], hb=HB, st=st, mins=dict(TA=TA, TN=TN, seen=seen, recent=recent, c1hist=c1hist), held={c: {t_: v_ for t_, v_ in held.m[c].items() if t_ > HB} for c in coins}, c4=c4_tail(HB), C4T=C4T[0],
                ctx=ctx_cols(HB) if HB >= d0 else ctx_cols(d0), mtoday=ctx.mtoday, retx=dict(val=retx.val, ok=retx.ok, D=retx.D), RS25=RS25,
                zs=zs, s05b=s05b, E1H0=E1H0)
FIRSTT = [True]
import ll_selffill_v2 as SF                                              # V0_14_1: the restart self-fill (at most 6 h back, within the day)
SF_LAST = SF.last_published(out, D)
if SF_LAST is not None and SF_LAST >= max(d0, now() - 6 * 3600 * 1_000_000) and SF_LAST + MIN < nextm:
    print('SELF-FILL main: missed minutes %s to %s ticked now (known late)' % (time.strftime('%H:%M', time.gmtime((SF_LAST + MIN) / 1e6)), time.strftime('%H:%M', time.gmtime((nextm - MIN) / 1e6))), flush=True)
    nextm = SF_LAST + MIN
if SF_LAST is not None and SF_LAST >= d0 and nextm <= SF_LAST:                       # V0_14_5: never a minute this runner already published
    print('SELF-FILL floor: the loop starts at %s (minute %s already published)' % (time.strftime('%H:%M', time.gmtime((SF_LAST + MIN) / 1e6)), time.strftime('%H:%M', time.gmtime(SF_LAST / 1e6))), flush=True)
    nextm = SF_LAST + MIN
print('READY main %s %.1f s after the start; first minute due %s' % (WINFO['kind'], time.time() - T_START, time.strftime('%H:%M', time.gmtime(nextm / 1e6))), flush=True)   # V0_14: the load done; the first tick follows when its minute is due
while time.time() < end:
    select.select([], [], [], 0.2)
    u = nextm
    if LASTU[0] is not None:
        warm.step(time.time_ns(), make_state)
        if DEPTH_S > 0 and time.time() >= DNEXT[0]:
            a_ = time.perf_counter(); p_ = dslots.write(time.time_ns(), make_depth, sync=False); DNEXT[0] = time.time() + DEPTH_S
            print('SLOT main depth write %s in %.0f ms, counts %s' % ('started' if p_ else 'not started', (time.perf_counter() - a_) * 1e3, dslots.n), flush=True)
        else:
            dslots.reap()
    for x_, t_ in list(seals.items()):
        r_ = t_.check()
        if r_ != 'RUNNING':
            print('SEAL', r_, x_, flush=True); del seals[x_]
    if now() >= gnext + GW and gnext != u:
        day_step(gnext)
        a = time.perf_counter(); feed_book(); gl = c1_fine(gnext); ms = (time.perf_counter() - a) * 1e3; pub = now()
        with fh(gnext, 'export') as f:
            for code_, c, r in gl:
                f.write('%s\t%s\t%d\t%d\t%s\t%d\t\t%s\n' % (code_, c, gnext, pub, 'NaN' if r[2] is None else r[2], int(bool(r[4])), r[5] or ''))
        with fh(gnext, 'TICKS') as f:
            f.write('%d\tC1_fine\t%d\t%.1f\t%d\n' % (gnext, len(gl), ms, pub))
        gnext += 5_000_000
    if now() < u + wait:
        if time.time() - lastf > READ_S:
            a = time.perf_counter(); fed += feed() + feed_hl() + feed_book() + feed_tl() + feed_depth(); tl_flush(); lastf = time.time(); fedms.append((time.perf_counter() - a) * 1e3)
        continue
    day_step(u)
    a = time.perf_counter(); nf = feed() + feed_hl() + feed_book() + feed_tl()
    if FIRST[0]:
        try:
            gap_record(u)
        except Exception as e_:                               # a gap row must never stop the tick
            print('gap row not written', repr(e_), flush=True)
    if FIRST[0]:                                             # the minutes between the start's read and the first tick: held from the Books, not trimmed before this tick
        FIRST[0] = False; held.tops(books, list(range((hl[0] or u - MIN) + MIN, u, MIN))); held.cur = books; c4_to(u - MIN, books)
        for i_, cr_ in enumerate(retx.coins):                 # and RETX's minutes of that gap
            for k_ in range((u - d0) // MIN):
                if retx.val[i_, 5760 + k_] != retx.val[i_, 5760 + k_]:
                    x_ = s25_at(cr_, d0 + k_ * MIN)
                    if x_ is not None:
                        retx.val[i_, 5760 + k_] = float(x_)
    for x in list(live.values()) + list(hll.values()) + list(books.values()):
        x.trim(D, u)
    b = time.perf_counter(); g3 = E3._run(D, [u], '', '', forensics, 1, None); c_ = time.perf_counter(); g2 = E2._run(D, [u], ro, '', '', '', 1, None)[0]; d_ = time.perf_counter()
    bl, bst = book_tick(u); e_ = time.perf_counter(); tl = tl_tick(u); f_ = time.perf_counter()
    h_ = time.perf_counter(); fl = c1_fine(u); cl, c1r = c1_tick(u); gnext = u + 5_000_000; i_ = time.perf_counter(); c2l = c2_lines(c1r, u) + c5_lines(c1r, u); j_ = time.perf_counter(); nd = feed_depth(); k_ = time.perf_counter(); d3l = d3_tick(u); l_ = time.perf_counter(); e1l = e1_tick(u); n_ = time.perf_counter(); rxl = retx_tick(u, c1r); o_ = time.perf_counter(); c4l = c4_lines(u); o2_ = time.perf_counter(); lines = list(bl) + tl + fl + cl + c2l + d3l + e1l + rxl + c4l
    m_ = E2.market_row(u, [(c, mk[0]) for c, o, mk, f in g2]); lines.append(('E2.S07', 'MARKET', m_[0]))
    for sid_ in E3.WIN:
        lines.append(('E3.' + sid_, 'MARKET', E3.market_row(u, [(c, sp_[sid_][0]) for c, r_, sp_, f in g3[1]])[0]))
    for c, o, mk, f in g2:
        for s, rr in o.items():
            r = rr[0]; lines.append(('E2.' + s, c, r))
    for c, o, sp, f in g3[1]:
        for s, rr in o.items():
            lines.append(('E3.' + s, c, rr[0]))
    ctx_put(lines); p_ = time.perf_counter()
    for code_, v_, rs_ in ctx.step((u - d0) // MIN):
        lines.append((code_, 'MARKET', ('MARKET', u, None if v_ is None else (v_ if isinstance(v_, str) else repr(v_)), u, False, rs_, '')))
    q_ = time.perf_counter()
    print('ctx', ctx.ms, flush=True)
    NTK[0] += 1
    if TR and NTK[0] == 5:
        TS[0] = tracemalloc.take_snapshot(); print('trace base at tick 5, footprint', subprocess_fp(), flush=True)
    if TR and NTK[0] % 20 == 5 and NTK[0] > 5:
        s2 = tracemalloc.take_snapshot(); print('trace tick %d footprint %s' % (NTK[0], subprocess_fp()), flush=True)
        for st in s2.compare_to(TS[0], 'traceback')[:12]:
            print('GROW %+.1f MB %d blocks' % (st.size_diff / 2**20, st.count_diff), ' | '.join('%s:%d' % (f.filename.split('/')[-1], f.lineno) for f in st.traceback), flush=True)
        del s2
    if os.environ.get('LL_COUNTS') and NTK[0] % 10 == 1:
        print('COUNTS tick %d footprint %s' % (NTK[0], subprocess_fp()), counts(), flush=True)
    if NTK[0] % 15 == 5:
        sizes('tick %d' % NTK[0]); print('footprint', subprocess_fp(), flush=True)
    pub = now()
    with fh(u, 'export') as f:
        for code_, c, r in lines:
            f.write('%s\t%s\t%d\t%d\t%s\t%d\t\t%s\n' % (code_, c, u, pub, 'NaN' if r[2] is None else r[2], int(bool(r[4])), r[5] or ''))
    with fh(u, 'TICKS') as f:
        f.write('%d\tfeed\t%d\t%.1f\t%d\n%d\tE3\t%d\t%.1f\t%d\n%d\tE2\t%d\t%.1f\t%d\n%d\tbook\t%d\t%.1f\t%d\n%d\ttrades_liq\t%d\t%.1f\t%d\n%d\tC1\t%d\t%.1f\t%d\n%d\tC2\t%d\t%.1f\t%d\n%d\tdepth_feed\t%d\t%.1f\t%d\n%d\tD3\t%d\t%.1f\t%d\n%d\tE1\t%d\t%.1f\t%d\n%d\tRETX\t%d\t%.1f\t%d\n%d\tCTX\t%d\t%.1f\t%d\n%d\tC4\t%d\t%.1f\t%d\n' % (u, nf, (b - a) * 1e3, pub, u, len(ro[2]), (c_ - b) * 1e3, pub, u, len(ro[2]), (d_ - c_) * 1e3, pub, u, len(ro[2]), (e_ - d_) * 1e3, pub, u, len(ro[2]), (f_ - e_) * 1e3, pub, u, len(ro[2]), (i_ - h_) * 1e3, pub, u, len(ro[2]), (j_ - i_) * 1e3, pub, u, nd, (k_ - j_) * 1e3, pub, u, len(ro[2]), (l_ - k_) * 1e3, pub, u, len(ro[2]), (n_ - l_) * 1e3, pub, u, len(ro[2]), (o_ - n_) * 1e3, pub, u, len(ro[2]), (q_ - p_) * 1e3, pub, u, len(ro[2]), (o2_ - o_) * 1e3, pub))
    print('between ticks: reads', len(fedms), 'rows', fed, 'ms each p50 %.0f max %.0f' % (np.median(fedms or [0]), max(fedms or [0])), flush=True); fed = 0; fedms = []
    LASTU[0] = u
    if FIRSTT[0]:
        FIRSTT[0] = False; print('FIRST TICK main %s %.1f s after the start' % (WINFO['kind'], time.time() - T_START), flush=True)
    print('rss', RSS(), end=' '); print('tick', u, 'rows fed', nf, 'lines', len(lines), 'feed %.0f E3 %.0f E2 %.0f book %.0f trades_liq %.0f C1 %.0f C2 %.0f depth %.0f D3 %.0f E1 %.0f RETX %.0f CTX %.0f C4 %.0f ms, publish delay %.2f s' % ((b - a) * 1e3, (c_ - b) * 1e3, (d_ - c_) * 1e3, (e_ - d_) * 1e3, (f_ - e_) * 1e3, (i_ - h_) * 1e3, (j_ - i_) * 1e3, (k_ - j_) * 1e3, (l_ - k_) * 1e3, (n_ - l_) * 1e3, (o_ - n_) * 1e3, (q_ - p_) * 1e3, (o2_ - o_) * 1e3, (pub - u) / 1e6), flush=True)
    nextm += MIN
warm.stop(); dslots.reap(block=True); print('END slots', warm.slots.n, 'depth slots', dslots.n, flush=True)
