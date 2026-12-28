"""livelayer_v1_engine_v17.py (LIVE4, 26 Nov 2026) = livelayer_v1_engine_v16.py 0978af12ad1d8f81 (LIVE_LIVE_LAYER_V1_4_2) with ONE change: the live alarm set
has the A02N setting a02n_G1_Q30 and the default alarms module is livelayer_v1_alarms_v5 (its v4 states load). Checkpoints of v11-v16 load.
v16 text follows.
livelayer_v1_engine_v16.py (BUILD1 for LIVE4, the owner of the live layer; 23 Oct 2026) = livelayer_v1_engine_v15.py 57118953 with TWO
additions, values of everything else unchanged:
 (1) THE FLOW BLOCK (team/LIVELAYER/flow/livelayer_v1_flow_v1, its README and test: B1, B2, B3 = the producers on every test row, 4
     mutants): cfg 'flow' true: every trade row (after v15's NA drop) is handed to it beside A1 and the indicators; minute P opens once the
     clock passes P + w(trade) and its work is SPREAD, flow_coins_a_step coins (default 8) at each advance(), so no step carries a whole
     minute; when the minute closes its rows go to flow_store (typed, per day, per code and coin).
 (2) THE BANDS (team/LIVELAYER/flow/livelayer_v1_band_v1: lab3 Bands.p_window against the NEWEST BUILT PCT part, LAB1 09:18:31Z): cfg
     'bands' true (bands_root = the own day store, no default: V1.4.1): each A1 step's S01 and S02 and each flow row get their band p (int8, -128 NO_BAND) and
     the table day beside; no table built yet: NO_BAND with table day 0. A failing band source turns bands OFF, named (bands_refused).
A v15, v14 or v13 checkpoint is taken: the flow block starts fresh at the restore. The flow rows and bands are NOT sealed yet (a later
seal edition, named). v15 text follows.
livelayer_v1_engine_v15.py (BUILD1, 23 Oct 2026) = livelayer_v1_engine_v14.py bfa2128d with ONE change, found live at 08:58Z: Binance's trade
stream carries rows of type X = 'NA' with price 0 and amount 0 (49 of 47,328 rows in 90 s, mostly BTC, ETH, DOGE, ZEC); the Tardis files
every producer reads hold none (BTC 21 Oct: 0 of 3,145,816 rows with price or amount <= 0; 22 Oct: 0 of 3,482,310). They reached A1's live
spans and minute counts (the thin rule) and the indicators' candle (BAD_INPUT in 12 coins' minutes live, a candle in the build). A trade
row with price exactly 0 AND amount exactly 0 is now dropped at feed() before A1, the indicators and PRICE (PRICE already dropped amount 0
rows, so its bins are unchanged), counted 'na_trades_dropped'. Any other row is handled as before. v14 text follows.
livelayer_v1_engine_v14.py (BUILD1, 23 Oct 2026) = livelayer_v1_engine_v13.py e635fc1c with ONE addition, THE INDICATORS BLOCK
(team/LIVELAYER/indicators: README.md design note, livelayer_v1_ind_v2 (rows into minute buckets) + its test, ALL PASS with 5 mutants): NAUTILUS.S01, S02, S09 of
every coin at every minute end P, = prod_NAUTILUS_v4 (pinned by sha16). cfg 'ind' (True or {'producer': path}; off when absent): every
trade row is handed to the block before the id dedupe (the producer counts a repeated row), beside A1; minute P is computed in advance()
once the clock passes P + w(trade), the thin state from A1's own Thin (the reader rule C13 reads); values kept per day in typed arrays
(ind_store), sealed by seal v9 as part IND_LIVE (CLOCK 60 s), freed by release_sealed. A producer whose sha16 is not the pin: the block is
OFF with a named line (ind_refused), never a crash loop (LAB1 MUST (2)). A v13, v12 or v11 checkpoint is taken: everything restored as
before, the block starts fresh at the restore (its chains NOT COMPLETE: LIVE_WARMUP until a chain that saw every minute, 2 to 3 days;
or warmed by the shadow from its hour candle files). PRICE, A1 and the alarms are unchanged. v13 text follows.
livelayer_v1_engine_v13.py (BUILD1, 23 Oct 2026) = livelayer_v1_engine_v12.py 93a2ce42 with ONE change: the output and metric stores are
livelayer_v1_out_v3 (the metric hour spilled to .tmp then os.replace'd, LAB1 MUST 06:08:56Z); a restored v12 or v11 checkpoint's stores
(out_v2 classes, the same fields) are moved to the v3 classes at restore. Values unchanged. v12 text follows.
livelayer_v1_engine_v12.py (BUILD1, 23 Oct 2026) = livelayer_v1_engine_v11.py 2cf5fb69 with ONE change, MEMORY after a day's seal (LAB1 MUST
00:04:48Z; the live night of 22 to 23 Oct held day 22's whole outputs until the 24 Oct seal, and its minute checkpoint carried the day's
62,191 LATE rows): release_sealed(D) now keeps of day D only what day D+1's seal reads, D's last hour of A1 steps (C1 reads D-1's
last hour); D's PRICE bins, LIVE metrics, alarm metrics, LATE rows, holed fires and fires are freed (they are in D's sealed parts).
A checkpoint of engine v11 is taken (the same state), so installing v12 is a WARM restart. Values unchanged: E24 seals D+1 equal by part sha16 with and without the release. v11 text follows.
livelayer_v1_engine_v11.py (BUILD1, 22 Oct 2026) = livelayer_v1_engine_v10.py 465600d3 with ONE change: its seal is seal v8 (METRICS_LIVE's
6.75 M daily alarm metric rows in typed arrays, made coin by coin; E23 every part equal to seal v7). Values unchanged. v10 text follows.
livelayer_v1_engine_v10.py (BUILD1, 22 Oct 2026) = livelayer_v1_engine_v9.py 8d98e341 with ONE change, FIRES SURVIVE A RESTORE (daycross v4,
the live shadow's real seal child sealed an EMPTY ALARM_LIVE): alarms_v4's state() holds no fires (its fires() list lives outside the
checkpoint), so a seal child or a WARM restart lost the day's fires. The engine now keeps every fire it drains from the module (drain()
returns the new ones each advance) in its own list _fired, which rides in its checkpoint and is freed with the sealed days; fires() drains
first and returns that list (a module without drain(): its own fires(), as before). E22: fires and ALARM_LIVE equal across a restore.
v9 text follows.
livelayer_v1_engine_v9.py (BUILD1, 22 Oct 2026) = livelayer_v1_engine_v8.py a4926e1e with TWO changes, both MEMORY, values unchanged. (2) its seal is
seal v7 (rows built coin by coin; E21 every part equal to seal v6). (1) MEMORY under a burst (smoke 2 on the real
feed 16:48Z: 150,000 trades a minute, RSS 395 to 1,482 MB in 11 min): a kept trade (the open bin and the last `keep` closed bins, for LATE
corrections) is held as a 5-tuple (t_ex_us, id, px, qty, buyer_maker) instead of the adapter's dict (8 keys), about a third of the bytes.
The PRICE rule reads exactly those five fields: bin_row_t below is livelayer_v1_price.bin_row on tuples (same sort by (t_ex_us, id), same
first-of-each-id, same amount-0 drop, the same bins_3s_v2 by sha16); E20 proves every bin equal to v8's. v8 text follows.
livelayer_v1_engine_v8.py (BUILD1, 22 Oct 2026) = livelayer_v1_engine_v7.py 908f70db with TWO changes. (1) MEMORY, no value changes: A1's
live-span heap (a1_v3 A1Live.alive, one entry per trade) was popped only in value(), which runs for coins on roster(D); a coin outside it
kept every trade's entry (J477006: 32 of 84 coins, 9.6 GB). Every step now drains it for every coin (is_alive(c, t_k)): the state after any
later call is the same (it keeps the largest span end among entries started by then), so values are v7's. (2) seal v6: a replay that
stops early names its end (cfg replay_end_us) in the seal, so a part holding only a day's first cells says so. v7 text follows.
livelayer_v1_engine_v7.py (BUILD1, 22 Oct 2026) = livelayer_v1_engine_v6.py 6b3f989a with the LAB1 ruling 14:25:07Z on holes: a hole found
after its bin closed leaves the bin AS USED, is listed (gaps_late) and enters LATE (a LATE PRICE row, hole=True: the seal writes it
FEED_HOLE); a C0 fire whose input bin (the bin holding the fire's as_of) is or becomes holed after use is listed in fires_holed (coin,
fire as_of, bin te, known_at), sealed as METRICS LIVE.C0_FIRE_INPUT_HOLED. Seal v5, catalog v3. The default alarm module is BUILD2's
alarms_v4 c9f1aae6 (the card files by sha16 and the cards' windows at a live start; LAB1 14:37:31Z). v6 text follows.
livelayer_v1_engine_v6.py (BUILD1, 22 Oct 2026) = livelayer_v1_engine_v5.py 727f22ab with ONE change, LAB1 RULING 14:08:49Z (1): a PRICE
bin whose window holds a hole of the raw trade stream (the feed's GAP: ids missing between two kept trades, never filled live) is written
stale=1 and never fed to C0 (on_price stale: BUILD2's module skips it). gap(coin, t0_us, t1_us): the missing trades lie in [t0, t1]
(exchange times of the trades either side of the hole); bin [te - 3 s, te) of that coin is stale when t0 < te and t1 >= te - 3 s. A hole
made known after its bin closed changes nothing as used: counted (gap_after_close) and listed in gaps_late for the DATA TIE. v5 text
follows.
livelayer_v1_engine_v5.py (BUILD1, 22 Oct 2026) = livelayer_v1_engine_v4.py 32aeb41e with ONE change: the open-day outputs in
livelayer_v1_out_v2 (fixed chunks, never re-allocated: J477005 E11 on the Mac, RSS twice the store from array growth). Values unchanged.
v4 text follows.
livelayer_v1_engine_v4.py (BUILD1, 22 Oct 2026) = livelayer_v1_engine_v3.py c93273af with ONE change, LAB1 RULING 13:46:26Z: A1 by
livelayer_v1_a1_v3, whose coins and rule-16 set are the A1 producer's roster(D) file (cfg a1_roster: a folder of ROSTER_<monday>.csv;
default for a LIVE start: root_year52r's, the file the build reads; default otherwise 'coins' = the engine's own coins, the planted
roster TEST2 writes). A coin outside it gets PRICE and C0, no A1 row and no A1 alarm call. v3 text follows.
livelayer_v1_engine_v3.py (BUILD1, 22 Oct 2026) = livelayer_v1_engine_v2.py 0135db01 with TWO changes (LAB1 MUST 13:28:13Z): BUILD2's
livelayer_v1_alarms_v2 (8fcf532c) is the default module, and a live start hands it require='live' (the module refuses to start on any
gap); the engine names its own code files for the seal (CODE_FILES, seal v3). v2 text follows.
livelayer_v1_engine_v2.py (BUILD1, 22 Oct 2026) = livelayer_v1_engine.py 3749a509 with ONE change: A1 by livelayer_v1_a1_v2 (the
A1 producer prod_A1_v3's rules as a stream, LAB1 Q1 12:25:02Z): liquidation rows step by EXCHANGE time (t_k - 5 s, t_k], counted only when
received by t_k; every trade feeds the coin's live spans and minute counts; a step value is whole dollars or None with its reason; the card's
stale (rule 16) rides with the value, the feed's STALE stays its own flag. Seal: livelayer_v1_seal_v2. v1's text follows.
livelayer_v1_engine.py (BUILD1, 22 Oct 2026; ARCH_LIVE_LAYER_V3 716edd7fed95a3b3 s1, s2, s3, s5, s6; kanban L2a).
THE LIVE ENGINE: rows in, steps out, as used. Interface = TEST2's team/LIVELAYER/tests/livelayer_iface_v1.py (make_engine(cfg)).
Plan: team/BUILDTEST/BUILD1/BUILD_PLAN_LIVE_ENGINE_V1.md. Paper mode: nothing trades.

DESIGN NOTE (research-tool-design s1):
1. QUESTION: what value does PRICE (3 s) and A1.S01/S02 (5 s) have at each step, as soon as its rows are visible, and when was it known?
2. UNIT: code x coin x step (PRICE bin j: te = 3 s x j; A1 step k: t_k = 5 s x k). A late correction is one LATE row.
3. KNOWN AT: a step closes at its end + w (w per stream, V3 s3.2) and holds ONLY rows whose KEY time is in it (exchange time for PRICE,
   receive time for A1): a row with a later key never enters it. known_at = the engine clock when computed ('replay': the instant
   advance() was called with; 'wall': that instant plus the time the engine really took). A value is written once, AS USED, never
   changed (V3 s3.4); a row arriving after its step closed gives a LATE row (the corrected value, a second row).
4. INPUTS: rows by feed(stream, rows, watermark_us) (adapter (a) livelayer_v1_tardis, or TEST2's planted cases); the PRICE rule
   px3s_v2 c835e40a by sha16 (livelayer_v1_price); A1 = prod_A1_v3 98349a4f's rules as a stream (livelayer_v1_a1_v2, a named DEVIATION:
   proven equal on a planted 3-day world with 4 planted faults caught; the REAL proof on 20 and 21 Oct is J477002 on; LAYERS 12:54:21Z
   confirmed prod_A1_v3 is the year build's A1).
   Settings: coins, w_us, start_us, clock, keep. STALE: a step whose end is past the stream's watermark is flagged (a column, V3 s3.5),
   its value still computed from what is there, never NaN, never the last value.
5. NOT IN IT: no alarm logic (BUILD2's module plugs in by the ALARMS hook below), no outcome, no trade, no new definition.

ALARMS HOOK: team/LIVELAYER/HOOKS_V1.md (LAB1 ruling 12:27:37Z: BUILD2's plan s1 table). cfg['alarms'] or env LIVELAYER_ALARMS = a .py
exposing AlarmModule(cfg, clock). Without one, NoAlarms (no fires, no blocks): the value tests run on the engine alone."""
import collections, hashlib, importlib.util, os, pickle, sys, tempfile, time
from array import array

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import ll_l3_price as PRC          # noqa: E402
import livelayer_v1_a1_v3 as A1B          # noqa: E402
import livelayer_v1_out_v3 as OUT           # noqa: E402
import ll_l4_seal_flow as SF          # noqa: E402,F401  (V1.4: loaded by the service itself, as every CODE_FILES file: the gate's LOADED rule)

US = 1_000_000
BIN_US = 3 * US
A1_US = 5 * US
DAY_US = 86_400 * US
KEEP_BINS = 200           # closed steps kept for LATE corrections: 600 s of PRICE, 1,000 s of A1 (bounded, V3 s6.2)
VERSION = 'livelayer_v1_engine_v17'
MIN_US = 60 * US
IND_DIR = HERE
FLOW_DIR = HERE
LIVE_BAND_CODES = ('A1.S01', 'A1.S02', 'B1.', 'B2.', 'B3.')       # the codes this engine bands (only their table rows are kept)
FLOW_FILE = 'livelayer_v1_flow_v1.py'; BAND_FILE = 'livelayer_v1_band_v1.py'
IND_KEEP_US = 2 * 3600 * US      # the block's candles kept 2 hours (the shadow writes each closed hour's file)
IND_FILE = 'livelayer_v1_ind_v2.py'
IND_SHA_NOTE = 'pinned 2ad9df92f9f4f82f'


def bin_row_t(rows):
    """v9: livelayer_v1_price.bin_row on kept 5-tuples (t_ex_us, id, px, qty, buyer_maker): sort by (t_ex_us, id), keep the first of each id,
    drop amount 0, then bins_3s_v2 (the rule by sha16); None when no trade is kept"""
    if not rows:
        return None
    V = PRC.load_rule()
    seen = set(); g = []
    for t, i, px, q, bm in sorted(rows, key=lambda r: (r[0], r[1])):
        if q == 0 or i in seen:
            continue
        seen.add(i)
        g.append((t // 1000, float(px), float(q), bool(bm)))
    if not g:
        return None
    out = V.bins_3s_v2(g)
    if len(out) != 1:
        raise AssertionError('one bin gave %d rows: rows of two bins were handed' % len(out))
    return out[0]


class NoAlarms:
    """the stub until BUILD2's alarms land (HOOKS_V1 calls, nothing in them): no fires, no state, no blocks"""
    silent_until = None

    def on_price(self, *a):
        pass

    def sweep_c0(self, *a):
        pass

    def on_a1(self, *a):
        pass

    def add_coin(self, *a):
        pass

    def fires(self):
        return []

    def state(self):
        return None

    def load(self, st):
        pass

    def metrics(self):
        return []

    def blocks(self):
        return []

    def state_size(self):
        return {}

    def fire_fields(self):
        return []

    def settings(self):
        return {}

    def metric_codes(self):
        return []


LIVE_ALARMS = {'C0': ['ALARM'], 'A01': ['card'], 'A02': ['card_G3_Q15', 'main_G2_Q30', 'a02n_G1_Q30']}   # V3 s2 L2, L3: the live set
ALARMS_DEFAULT = 'livelayer_v1_alarms_v5.py'      # BUILD2's module beside this file (c9f1aae6, LAB1 14:37:31Z), unless cfg/env name another
CODE_FILES = ('livelayer_v1_engine_v17.py', 'll_l0_base.py', 'll_l1_paths.py', 'll_l2_pins.py', 'll_l3_price.py', 'livelayer_v1_a1_v3.py',
              'livelayer_v1_seal_v9.py', 'll_l4_catalog.py', 'livelayer_v1_out_v3.py', 'll_l4_seal_flow.py', ALARMS_DEFAULT)   # V1.2 (D4): the files that now hold V1.1's price and catalog; V1.4: ll_l4_seal_flow (FLOW_LIVE, BAND_LIVE)


IND_REASONS = ['', 'TRADES_HOLE', 'THIN_FEED', 'BAD_INPUT', 'WARMUP', 'NO_VOLUME', 'LIVE_WARMUP', 'NO_FILE']
def ind_cols():
    """v14: one coin's indicator rows of a day, typed (8 bytes a value; LAB1 MUST 12:39:57Z: never a day of tuples)"""
    from array import array
    x = {'P': array('q'), 'kn': array('q'), 'pk': array('q'), 'fl': array('h')}
    for i in range(3):
        x['v%d' % i] = array('d'); x['why%d' % i] = array('b'); x['st%d' % i] = array('b')
    return x


def ind_reason(why):
    w = why or ''
    if w not in IND_REASONS:
        raise ValueError('indicator reason %r is not named' % (w,))
    return IND_REASONS.index(w)


def ind_nbytes(store):
    return sum(a.itemsize * len(a) for seg in store.values() for x in seg.values() for a in x.values())


def load_alarms(cfg, clock):
    """HOOKS_V1 s1: cfg['alarms'] or env LIVELAYER_ALARMS (a .py path; 'none' = no alarms), else BUILD2's module beside this file"""
    p = cfg.get('alarms') or os.environ.get('LIVELAYER_ALARMS') or os.path.join(HERE, ALARMS_DEFAULT)
    if p == 'none' or not os.path.isfile(p):
        return NoAlarms()
    sp = importlib.util.spec_from_file_location('livelayer_alarms', p); m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    c = dict(cfg)
    if cfg.get('live'):
        c['require'] = 'live'                           # alarms_v2: refuses to start with an expected alarm off (LAB1 13:28:13Z)
    return m.AlarmModule(c, clock)


class LateStore:
    """V1.6.4 (LIVE4 4 Dec 2026, go: RAM): the LATE rows, in the order they came, without a dict per row.
    V1.6.3 kept a list of dicts: 5,403,905 PRICE rows by 12:37Z on 4 Dec (~3.6 GB of the shadow, growing until the seal; checkpoints
    of ~620 MB). A row dict(code='PRICE', coin, k, v=(tl int, px float, n int) or (None, None, 0), known_at_us) with exactly those keys
    and types goes into fixed-type columns (~42 bytes); every other row (A1, dropped, hole, any other key or type) is kept whole. Reading
    gives back equal dicts, same keys in the same order, same value types. The checkpoint holds it as builtin arrays only
    (state(): the order column under '_late', so len() still counts rows for any reader, the rest under '_late_cols')."""
    KEYS = ['code', 'coin', 'k', 'v', 'known_at_us']
    I64 = 1 << 63
    __slots__ = ('_f', '_ci', '_k', '_tl', '_px', '_n', '_kn', '_side', '_coins', '_cid')

    def __init__(self):
        self._f = array('b'); self._ci = array('h'); self._k = array('q'); self._tl = array('q'); self._px = array('d')
        self._n = array('q'); self._kn = array('q'); self._side = []; self._coins = []; self._cid = {}

    @classmethod
    def from_rows(cls, rows):
        s = cls()
        for r in rows:
            s.append(r)
        return s

    def _fits(self, r):
        if type(r) is not dict or list(r) != self.KEYS or r['code'] != 'PRICE' or type(r['coin']) is not str \
                or type(r['k']) is not int or type(r['known_at_us']) is not int or type(r['v']) is not tuple or len(r['v']) != 3:
            return 0
        if not (-self.I64 <= r['k'] < self.I64 and -self.I64 <= r['known_at_us'] < self.I64):
            return 0
        tl, px, n = r['v']
        if tl is None and px is None and type(n) is int and n == 0:
            return 2
        if type(tl) is int and type(px) is float and type(n) is int and -self.I64 <= tl < self.I64 and -self.I64 <= n < self.I64:
            return 1
        return 0

    def append(self, r):
        f = self._fits(r)
        if not f:
            self._f.append(0); self._side.append(r); return
        c = r['coin']; i = self._cid.get(c)
        if i is None:
            if len(self._coins) >= 32767:
                self._f.append(0); self._side.append(r); return
            i = self._cid[c] = len(self._coins); self._coins.append(c)
        tl, px, n = r['v']
        self._f.append(f); self._ci.append(i); self._k.append(r['k']); self._kn.append(r['known_at_us'])
        self._tl.append(tl if f == 1 else 0); self._px.append(px if f == 1 else 0.0); self._n.append(n)

    def __len__(self):
        return len(self._f)

    def __iter__(self):
        j = s = 0; coins = self._coins
        for f in self._f:
            if f == 0:
                yield self._side[s]; s += 1
            else:
                v = (self._tl[j], self._px[j], self._n[j]) if f == 1 else (None, None, 0)
                yield dict(code='PRICE', coin=coins[self._ci[j]], k=self._k[j], v=v, known_at_us=self._kn[j]); j += 1

    def keep_from(self, d1):
        """keeps the rows whose step starts at or after d1 (V1.6.3: [r for r in rows if r['k'] * step >= d1])"""
        o = LateStore(); o._coins = self._coins; o._cid = self._cid
        j = s = 0
        for f in self._f:
            if f == 0:
                r = self._side[s]; s += 1
                if r['k'] * (BIN_US if r['code'] == 'PRICE' else A1_US) >= d1:
                    o._f.append(0); o._side.append(r)
            else:
                if self._k[j] * BIN_US >= d1:
                    o._f.append(f); o._ci.append(self._ci[j]); o._k.append(self._k[j]); o._tl.append(self._tl[j])
                    o._px.append(self._px[j]); o._n.append(self._n[j]); o._kn.append(self._kn[j])
                j += 1
        for a in self.__slots__:
            setattr(self, a, getattr(o, a))

    def state(self):
        """(order column, the rest): builtin types only (array, list, dict), so any reader unpickles a checkpoint without this class"""
        return self._f, {'ci': self._ci, 'k': self._k, 'tl': self._tl, 'px': self._px, 'n': self._n, 'kn': self._kn,
                         'side': self._side, 'coins': self._coins}

    @classmethod
    def from_state(cls, f, cols):
        s = cls(); s._f = f
        for a in ('ci', 'k', 'tl', 'px', 'n', 'kn'):
            setattr(s, '_' + a, cols[a])
        s._side = cols['side']; s._coins = cols['coins']; s._cid = {c: i for i, c in enumerate(s._coins)}
        return s

    def __getstate__(self):
        return self.state()

    def __setstate__(self, st):
        o = LateStore.from_state(*st)
        for a in self.__slots__:
            setattr(self, a, getattr(o, a))


class Engine:
    def __init__(self, cfg, _alarms=None):
        self.cfg = dict(cfg)
        self.coins = list(cfg['coins'])
        self.w = {'trade': 250_000, 'liq': 250_000}
        self.w.update(cfg.get('w_us') or {})
        self.start = int(cfg['start_us'])
        self.clock = cfg.get('clock', 'replay')
        if self.clock not in ('replay', 'wall'):
            raise ValueError('clock %r: replay or wall' % (self.clock,))
        self.keep = int(cfg.get('keep_bins', KEEP_BINS))
        self.now = self.start
        self.wm = {'trade': self.start, 'liq': self.start}
        self.bins = {c: {} for c in self.coins}            # coin -> j -> [trade rows]  (open and the last `keep` closed bins)
        self.steps = {c: {} for c in self.coins}           # coin -> k -> [liq rows]
        self.ids = {c: {} for c in self.coins}             # coin -> trade id -> j (the dedupe window: the bins held)
        self.next_j = self.start // BIN_US + 1             # the first bin closed is the first whose end is after start
        self.next_k = self.start // A1_US + 1
        self.asused = {}; self.order = collections.deque()
        self.silent_until = None
        self.counts = {'roster_unknown': 0, 'dup_ids': 0, 'late_rows': 0, 'late_dropped': 0, 'liq_received_after_step': 0,
                       'gaps': 0, 'gap_bins_stale': 0, 'gap_after_close': 0}
        self.gaps = {c: [] for c in self.coins}            # coin -> [(t0_us, t1_us)]: holes of the raw trade stream (LAB1 14:08:49Z)
        self.gaps_late = []                                # (coin, j): a hole made known after its bin closed (as used unchanged)
        self.holed = set()                                 # (coin, j) of gaps_late within the keep: a later C0 fire on it is listed too
        self.fires_holed = []                              # (coin, fire as_of_us, bin te_us, known_at_us)
        self._nfires = 0; self._c0_seen = set()
        # outputs (the open day; the seal reads them): compact tuples, dicts built on read
        self.out = OUT.Outputs()   # the open days AS USED in fixed-type arrays (LAB1 MUST 12:39:57Z: never a day of tuples)
        self.mstore = OUT.MetricStore(cfg.get('spill_dir'))   # the alarms' METRICS, drained every advance (LAB1 MUST 12:52:09Z)
        ar = cfg.get('a1_roster') or (None if cfg.get('live') else 'coins')
        self.a1 = A1B.A1Live(self.coins, self.start, cfg.get('has_usdt'),
                             A1B.Roster(coins_ref=self.coins) if ar == 'coins' else A1B.Roster(folder=ar))
        for c, dd in sorted((cfg.get('trade_counts') or {}).items()):          # history minute counts (a day before the start: the base)
            for d, cnt in sorted(dd.items()):
                self.a1.thin[c].set_counts(int(d), cnt)
        self._late = LateStore()      # dict(code, coin, k, v, known_at_us[, dropped]) rows (V1.6.4: LateStore, not a list)
        self._fired = []     # v10: every fire drained from the module (rides in the checkpoint; freed with the sealed days)
        self._t0w = time.perf_counter(); self.code_files = CODE_FILES
        self.alarms = _alarms if _alarms is not None else load_alarms(self.cfg, self.clock_us)
        self.ind = None; self.ind_refused = None; self.ind_store = {}; self.ind_flagnames = ['']; self.next_m = self.start // MIN_US + 1
        if cfg.get('ind'):
            self._ind_start(self.start)
        self.flow = None; self.flow_store = {}; self.flow_names = ['']; self.next_f = self.start // MIN_US + 1; self.flow_refused = None
        self.bands = None; self.bands_refused = None; self.a1_band = {}; self._bday = {}
        if cfg.get('flow'):
            self._flow_start(self.start)
        if cfg.get('bands'):
            self._bands_start()
        if cfg.get('live'):
            self._refuse_unless_whole()

    # ---------------------------------------------------------------- v14: the indicators block
    def _ind_start(self, start_us):
        if IND_DIR not in sys.path:
            sys.path.insert(0, IND_DIR)
        import livelayer_v1_ind_v2 as IND
        o = self.cfg.get('ind'); prod = o.get('producer') if isinstance(o, dict) else None
        try:
            self.ind = IND.Ind(self.coins, int(start_us), producer=prod)
            self.ind_refused = None
        except IND.Refused as x:                                          # LAB1 MUST (2): named, the engine runs on without it
            self.ind = None; self.ind_refused = str(x)
        if self.ind is not None and IND_FILE not in self.code_files:
            self.code_files = tuple(self.code_files) + (IND_FILE,)

    def _ind_minute(self, P, kn):
        b = self.ind; th = self.a1.thin
        b.minute(P, lambda c, Pm: th[c].thin_at(Pm))
        d = (P // DAY_US) * DAY_US                                         # the producer's day_of(P): 00:00 belongs to its own day
        seg = self.ind_store.setdefault(d, {})
        for c in self.coins:
            x = seg.get(c)
            if x is None:
                x = seg[c] = ind_cols()
            R = b.rows(c, P)
            x['P'].append(P // MIN_US); x['kn'].append(kn)
            for i, s in enumerate(('S01', 'S02', 'S09')):
                v, why, st, fl, pk = R[s]
                x['v%d' % i].append(float('nan') if v is None else float(v))
                x['why%d' % i].append(ind_reason(why)); x['st%d' % i].append(1 if st else 0)
            x['pk'].append(int(R['S01'][4])); x['fl'].append(self._ind_flag(R['S01'][3]))
        b.release_before(P - IND_KEEP_US)

    # ---------------------------------------------------------------- v16: flow and bands
    def _flow_start(self, start_us):
        if FLOW_DIR not in sys.path:
            sys.path.insert(0, FLOW_DIR)
        import livelayer_v1_flow_v1 as FL
        try:
            self.flow = FL.Flow(self.coins, int(start_us)); self.flow_refused = None
        except FL.Refused as x:
            self.flow = None; self.flow_refused = str(x)
        if self.flow is not None and FLOW_FILE not in self.code_files:
            self.code_files = tuple(self.code_files) + (FLOW_FILE,)

    def _bands_start(self):
        if FLOW_DIR not in sys.path:
            sys.path.insert(0, FLOW_DIR)
        try:
            import ll_l4_bandtable as BT                                   # V1.4: the live layer's OWN table (own days + the release seed)
            self.bands = BT.OwnBands(self.cfg.get('bands_root') or '', self.cfg.get('bands_cache') or os.path.join(tempfile.gettempdir(), 'livelayer_pct_cache'),
                                     self.cfg.get('bands_seed') or '', codes=self.cfg.get('bands_codes') or LIVE_BAND_CODES,
                                     seed_days=self.cfg.get('bands_seed_days'))       # V1.4.1: the OWN seed DAYS store
            self.bands_refused = None
            d0 = self.bands.table_day(int(time.strftime('%Y%m%d', time.gmtime(max(self.now, self.start) // US))))
            if d0 is not None:
                self.bands.load(d0)                                        # a start: the one table load, before any step
            if BAND_FILE not in self.code_files:
                self.code_files = tuple(self.code_files) + (BAND_FILE, 'll_l4_bandtable.py')
        except Exception as x:                                             # named, the engine runs on without bands
            self.bands = None; self.bands_refused = '%s: %s' % (type(x).__name__, str(x)[:160])

    def _band(self, code, coin, v, why, t_us):
        """(p, data day) of a live value: the own band table (ll_l4_bandtable.OwnBands; the day is the metric's own, carried or seed day, V1.4.1)"""
        if self.bands is None:
            return -128, 0
        D = int(time.strftime('%Y%m%d', time.gmtime(t_us // US)))
        key = self.now // MIN_US                                           # the ENGINE's minute (rows of one close carry many stamps:
        if self._bday.get('key') != key:                                   # keyed on them, the folder scan ran 7 times a close)
            self._bday = {'key': key, 'days': {}}
        got = self._bday['days'].get(D)
        if got is None:                                                    # once a minute and day: a newer built table? made by a
            newest = self.bands.table_day(D)                               # forked child, taken when whole; never loaded on the step
            if newest is not None and newest != self.bands.loaded():
                self.bands.prefetch(newest, self.cfg.get('bands_cache') or os.path.join(tempfile.gettempdir(), 'livelayer_pct_cache'))
            got = self._bday['days'][D] = [self.bands.loaded()]
        d = got[0]
        if d is None:
            return -128, 0
        try:
            p, td, w = self.bands.band(code, coin, v, why or '', D, table_day=d)
        except KeyError:
            return -128, d                                                 # a code with no none-value row: no band, never guessed
        return p, td or 0

    def _flow_name(self, x):
        x = x or ''
        if x not in self.flow_names:
            self.flow_names.append(x)
        return self.flow_names.index(x)

    def _flow_close(self, P, kn):
        """the closed minute's rows into flow_store, each with its band"""
        from array import array
        for g, out in self.flow.out.items():
            for (code, coin, t), (v, why, st, fl, pk) in out.items():
                if t > P or t <= P - MIN_US:
                    continue
                name = '%s.%s' % (g, code)
                seg = self.flow_store.setdefault(int(t // DAY_US) * DAY_US, {}).setdefault(name, {})
                x = seg.get(coin)
                if x is None:
                    x = seg[coin] = dict(t=array('q'), v=array('d'), why=array('h'), st=array('b'), kn=array('q'), pk=array('q'),
                                         fl=array('h'), p=array('b'), bd=array('i'))
                fv = float('nan') if v is None else float(v)
                b, bd = self._band(name, coin, None if v is None else float(v), why, t) if not code.endswith('.coverage') else (-128, 0)
                x['t'].append(int(t)); x['v'].append(fv); x['why'].append(self._flow_name(why)); x['st'].append(1 if st else 0)
                x['kn'].append(kn); x['pk'].append(int(pk) if pk is not None else int(t)); x['fl'].append(self._flow_name(fl))
                x['p'].append(int(b)); x['bd'].append(int(bd))
        self.flow.release_before(P - 2 * MIN_US)

    def _ind_flag(self, fl):
        """the index of a flag text (e.g. 'DUPLICATE_ROW:BTC') in ind_flagnames (checkpointed with the store)"""
        if fl not in self.ind_flagnames:
            self.ind_flagnames.append(fl)
        return self.ind_flagnames.index(fl)

    def _refuse_unless_whole(self):
        """LAB1 MUST 13:08:07Z: a LIVE start names the alarms expected (C0, A01, A02 both settings) and is REFUSED when one is off or a
        pin fails (the PRICE rule is loaded now, by sha16; the module refuses its own pins at import); tests may run without (C0 off
        without c22), a live run never silently"""
        PRC.load_rule()
        got = {a: sorted(s) for a, s in (self.alarms.settings() or {}).items() if s}
        want = {a: sorted(s) for a, s in LIVE_ALARMS.items()}
        if got != want:
            raise RuntimeError('REFUSED live start: alarms %s, the live set is %s (cfg c22, alarms, a02)' % (got, want))

    # ---------------------------------------------------------------- input
    def feed(self, stream, rows, watermark_us):
        if stream == 'trade':
            for r in rows:
                c = r['coin']; b = self.bins.get(c)
                if b is None:
                    self.counts['roster_unknown'] += 1; continue
                if r['px'] == 0 and r['qty'] == 0:
                    self.counts['na_trades_dropped'] = self.counts.get('na_trades_dropped', 0) + 1; continue   # v15: the venue's NA rows
                self.a1.on_trade(r)                                       # every trade row: live spans and minute counts (reader v6)
                if self.ind is not None:
                    self.ind.on_trade(r)                                  # v14: before the id dedupe (the producer counts a repeat)
                if self.flow is not None:
                    self.flow.on_trade(r)                                 # v16: the same rows, before the id dedupe
                j = PRC.bin_of(r['t_ex_us'])
                if j < self.next_j - self.keep:      # its bucket is gone: counted and named, never a guessed value
                    self._late_dropped('PRICE', c, j); continue
                ids = self.ids[c]; tid = r['id']
                if tid in ids:
                    self.counts['dup_ids'] += 1; continue
                ids[tid] = j
                b.setdefault(j, []).append((r['t_ex_us'], tid, r['px'], r['qty'], r['buyer_maker']))   # v9: a 5-tuple
                if j < self.next_j:
                    self._late_row('PRICE', c, j)
        elif stream == 'liq':
            for r in rows:
                self.a1.on_liq(r)                     # every row with times, of EVERY roster coin, also outside this engine's coin group:
                c = r['coin']; s = self.steps.get(c)  # the market's silence (rule 16) is market-wide (V3 s6.1: one engine per coin group)
                if s is None:
                    self.counts['roster_unknown'] += 1; continue
                k = A1B.step_of(r)
                if r.get('t_recv_us', 0) > k * A1_US:                     # received after its window ended: lost to every window (rule 1)
                    self.counts['liq_received_after_step'] += 1; continue
                if k < self.next_k - self.keep:
                    self._late_dropped('A1', c, k); continue
                s.setdefault(k, []).append(r)
                if k < self.next_k:
                    self._late_row('A1', c, k)
        else:
            raise ValueError('stream %r: trade or liq' % (stream,))
        w = int(watermark_us)
        if w > self.wm[stream]:
            self.wm[stream] = w

    def _late_dropped(self, kind, c, k):
        self.counts['late_dropped'] += 1
        self._late.append(dict(code=kind, coin=c, k=k, v=None, known_at_us=self.now, dropped=True))

    def _late_row(self, kind, c, k):
        """a row for a CLOSED step: the corrected value is a second row (LATE) when it differs from the value as used"""
        self.counts['late_rows'] += 1
        if kind == 'PRICE':
            v = PRC.iface_value(bin_row_t(self.bins[c][k]))
            if self.asused.get(('PRICE', c, k)) != v:
                self._late.append(dict(code='PRICE', coin=c, k=k, v=v, known_at_us=self.now))
        else:
            if ('A1.reason', c, k) not in self.asused or self.asused[('A1.reason', c, k)] is not None:
                return                                                    # an empty step stays empty: its reason is not a row's
            P = k * A1_US
            rows = [r for r in self.steps[c][k] if r['t_recv_us'] <= P]
            s01, s02, why, _ = self.a1.value_rows(rows, P)
            for code, v in (('A1.S01', s01), ('A1.S02', s02)):
                if self.asused.get((code, c, k)) != v:
                    self._late.append(dict(code=code, coin=c, k=k, v=v, known_at_us=self.now, reason=why))

    # ---------------------------------------------------------------- steps
    def _known(self, t0w):
        if self.clock == 'wall':
            return self.now + int((time.perf_counter() - t0w) * US)
        return self.now

    def clock_us(self):
        """HOOKS_V1 clock(): replay = the instant of the current advance(); wall = that instant + the time taken so far"""
        return self._known(self._t0w)

    def _used(self, key, v):
        self.asused[key] = v; self.order.append(key)
        lim = self.keep * max(1, len(self.coins)) * 3
        while len(self.order) > lim:
            self.asused.pop(self.order.popleft(), None)

    def _quiet(self, as_of):
        return self.silent_until is not None and as_of <= self.silent_until

    def gap(self, coin, t0_us, t1_us):
        """a hole of the raw trade stream for coin: the missing trades' exchange times lie in [t0_us, t1_us]"""
        g = self.gaps.get(coin)
        if g is None:
            self.counts['roster_unknown'] += 1; return
        t0 = int(t0_us); t1 = int(t1_us); g.append((t0, t1)); self.counts['gaps'] += 1
        j0 = t0 // BIN_US + 1; j1 = t1 // BIN_US + 1                       # the bins [te - 3 s, te) holding t0 .. t1
        for j in range(max(j0, self.next_j - self.keep), min(j1, self.next_j - 1) + 1):
            self.counts['gap_after_close'] += 1; self.gaps_late.append((coin, j)); self.holed.add((coin, j))
            self._late.append(dict(code='PRICE', coin=coin, k=j, v=None, known_at_us=self.now, hole=True))
        self._check_fires()

    def _in_gap(self, c, te):
        lo = te - BIN_US
        for t0, t1 in self.gaps[c]:
            if t0 < te and t1 >= lo:
                return True
        return False

    def _prune_gaps(self):
        lo = (self.next_j - 1) * BIN_US - BIN_US
        for c, g in self.gaps.items():
            if g:
                self.gaps[c] = [x for x in g if x[1] >= lo]
        jlo = self.next_j - self.keep
        self.holed = {x for x in self.holed if x[1] >= jlo}

    def _check_fires(self):
        """every C0 fire whose as_of lies in a holed bin [te - 3 s, te) of its coin, listed once (fires seen before or after the hole)"""
        if not self.holed:
            return
        for f in self._all_fires():
            if f.get('alarm') != 'C0':
                continue
            j = int(f['as_of_us']) // BIN_US + 1; key = (f['coin'], int(f['as_of_us']), f.get('side'))
            if (f['coin'], j) in self.holed and key not in self._c0_seen:
                self._c0_seen.add(key); self.fires_holed.append((f['coin'], int(f['as_of_us']), j * BIN_US, self.now))

    def advance(self, now_us):
        if int(now_us) > self.now:
            self.now = int(now_us)
        t0w = self._t0w = time.perf_counter()
        wt, wl = self.w['trade'], self.w['liq']
        j_done = None
        while self.next_j * BIN_US + wt <= self.now:
            j = self.next_j; te = j * BIN_US; stale = self.wm['trade'] < te; n_rows = 0
            for c in self.coins:
                b = self.bins[c]; rows = b.get(j, ())
                n_rows += len(rows)
                full = bin_row_t(rows)
                v = PRC.iface_value(full)
                kn = self._known(t0w)
                st_c = stale or self._in_gap(c, te)
                if st_c and not stale:
                    self.counts['gap_bins_stale'] += 1
                if not self._quiet(te):
                    self.out.add_px(c, j, te, full, kn, st_c)
                self._used(('PRICE', c, j), v)
                self.alarms.on_price(c, j, te, v, st_c)
                old = j - self.keep
                if old in b:
                    ids = self.ids[c]
                    for r in b.pop(old):
                        if ids.get(r[1]) == old:
                            del ids[r[1]]
            if not self._quiet(te):
                self.out.add_ml('trade', j, te, te + wt, self._known(t0w), stale, n_rows)
            j_done = j
            self.next_j += 1
            if j % 100 == 0:
                self._prune_gaps()
        if self.ind is not None:                                           # v14: the indicators' minute ends, on PRICE's wait
            while self.next_m * MIN_US + wt <= self.now:
                P = self.next_m * MIN_US
                if not self._quiet(P):
                    self._ind_minute(P, self._known(t0w))
                else:
                    self.ind.minute(P, lambda c, Pm: self.a1.thin[c].thin_at(Pm)); self.ind.release_before(P - IND_KEEP_US)
                self.next_m += 1
        if self.flow is not None:                                          # v16: the flow minute, spread over the steps
            n = int(self.cfg.get('flow_coins_a_step') or 8)
            if self.flow.busy():
                if self.flow.work(n):
                    self._flow_close(self.next_f * MIN_US, self._known(t0w)); self.next_f += 1
            elif self.next_f * MIN_US + wt <= self.now:
                self.flow.begin(self.next_f * MIN_US, self.a1.thin)
                if self.flow.work(n):
                    self._flow_close(self.next_f * MIN_US, self._known(t0w)); self.next_f += 1
        self.alarms.sweep_c0((self.next_j - 1) * BIN_US, self.now)
        if self.holed:
            self._check_fires()
        while self.next_k * A1_US + wl <= self.now:
            k = self.next_k; tk = k * A1_US; stale = self.wm['liq'] < tk; n_rows = 0
            silent = self.a1.silent(tk)
            for c in self.coins:
                s = self.steps[c]; rows = s.get(k, ())
                n_rows += len(rows)
                if not self.a1.in_roster(c, tk):               # outside roster(D): no A1, no A1 alarm call (LAB1 13:46:26Z)
                    self.a1.is_alive(c, tk)                    # v8: drain its live spans (memory; the state any later call sees is equal)
                    s.pop(k - self.keep, None); continue
                s01, s02, why, cst = self.a1.value(c, tk, rows, silent)
                kn = self._known(t0w)
                if not self._quiet(tk):
                    self.out.add_a1(c, k, tk, s01, s02, kn, stale, why, cst)
                    if self.bands is not None:                             # v16: A1's bands (the newest built PCT)
                        p1, bd = self._band('A1.S01', c, s01, why, tk); p2, _ = self._band('A1.S02', c, s02, why, tk)
                        dd = int(tk // DAY_US) * DAY_US; x = self.a1_band.setdefault(dd, {}).get(c)
                        if x is None:
                            from array import array
                            x = self.a1_band[dd][c] = dict(k=array('q'), p1=array('b'), p2=array('b'), bd=array('i'))
                        x['k'].append(k); x['p1'].append(p1); x['p2'].append(p2); x['bd'].append(bd)
                self._used(('A1.S01', c, k), s01); self._used(('A1.S02', c, k), s02); self._used(('A1.reason', c, k), why)
                t_in = max([r['t_ex_us'] for r in rows] or [tk])
                self.alarms.on_a1(c, k, tk, s01, s02, stale, t_in, tk + wl, len(rows))
                s.pop(k - self.keep, None)
            if not self._quiet(tk):
                self.out.add_ml('liq', k, tk, tk + wl, self._known(t0w), stale, n_rows)
            self.next_k += 1
        self._drain()
        return j_done

    def _drain(self):
        """HOOKS_V1 + LAB1 MUST 12:52:09Z: take the module's METRICS rows every advance into the typed store (closed hours spilled)"""
        dr = getattr(self.alarms, 'drain', None)
        if dr is None:
            return
        f, m = dr()
        self._fired.extend(f)                                              # v10: the engine keeps the fires (checkpointed)
        self.mstore.add(m)
        self.mstore.spill_before(self.now // 3_600_000_000)

    # ---------------------------------------------------------------- outputs (TEST2's interface)
    @property
    def _px(self):
        return list(self.out.iter_px())

    @property
    def _a1(self):
        return list(self.out.iter_a1())

    @property
    def _ml(self):
        return list(self.out.iter_ml())

    def values(self):
        out = [dict(code='PRICE', coin=c, k=j, as_of_us=te, v=v, known_at_us=kn, stale=st, reason=None if v[2] else 'EMPTY_BIN', vstale=False)
               for c, j, te, v, _, kn, st in self.out.iter_px()]
        for c, k, tk, s01, s02, kn, st, why, cst in self.out.iter_a1():
            out.append(dict(code='A1.S01', coin=c, k=k, as_of_us=tk, v=s01, known_at_us=kn, stale=st, reason=why, vstale=cst))
            out.append(dict(code='A1.S02', coin=c, k=k, as_of_us=tk, v=s02, known_at_us=kn, stale=st, reason=why, vstale=cst))
        return out

    def _all_fires(self):
        """v10: the fires drained so far plus any the module wrote since (drained now); a module without drain(): its own list"""
        if getattr(self.alarms, 'drain', None) is None:
            return list(self.alarms.fires())
        self._drain()
        return list(self._fired)

    def fires(self):
        return sorted(self._all_fires(), key=lambda f: (f['as_of_us'], f['coin'], f['alarm'], f.get('setting', '')))

    def late(self):
        return list(self._late)

    def metrics(self):
        out = [dict(code='LIVE.STEP.%s' % ('PRICE' if s == 'trade' else 'A1'), coin='MARKET', k=k, as_of_us=a, close_us=cl,
                    known_at_us=kn, stale=st, n_rows=n) for s, k, a, cl, kn, st, n in self.out.iter_ml()]
        if getattr(self.alarms, 'drain', None) is None:
            return out + list(self.alarms.metrics() or [])
        return out + list(self.mstore.rows())

    def add_coin(self, coin, at_us):
        """a coin joins the roster at at_us: its rows count from then; the alarms are told how many A1 steps before it are NOT VALID"""
        if coin in self.bins:
            return
        self.coins.append(coin); self.bins[coin] = {}; self.steps[coin] = {}; self.ids[coin] = {}; self.a1.add_coin(coin)
        self.gaps[coin] = []
        self.alarms.add_coin(coin, int(at_us))

    # ---------------------------------------------------------------- restart
    _STATE = ('cfg', 'coins', 'w', 'start', 'clock', 'keep', 'now', 'wm', 'bins', 'steps', 'ids', 'next_j', 'next_k', 'asused',
              'order', 'silent_until', 'counts', 'a1', 'mstore', 'gaps', 'gaps_late', 'holed',
              'fires_holed', '_c0_seen', '_late', '_fired')

    def checkpoint(self):
        st = {k: getattr(self, k) for k in self._STATE}
        st['alarms'] = self.alarms.state()
        st['ind'] = None if self.ind is None else self.ind.state()
        st['ind_store'], st['next_m'], st['ind_refused'], st['ind_flagnames'] = self.ind_store, self.next_m, self.ind_refused, self.ind_flagnames
        st['flow'] = None if self.flow is None else self.flow.state()
        st['flow_store'], st['flow_names'], st['next_f'], st['a1_band'] = self.flow_store, self.flow_names, self.next_f, self.a1_band
        st['_late'], st['_late_cols'] = self._late.state()               # V1.6.4: builtin arrays (len(st['_late']) = rows)
        st['version'] = VERSION
        return pickle.dumps(st, protocol=4)

    def restore(self, blob):
        st = pickle.loads(blob)
        if st.get('version') not in (VERSION, 'livelayer_v1_engine_v16', 'livelayer_v1_engine_v15', 'livelayer_v1_engine_v14', 'livelayer_v1_engine_v13', 'livelayer_v1_engine_v12', 'livelayer_v1_engine_v11'):        # v12: v11's state layout is the same (a WARM install)
            raise ValueError('checkpoint of %r, this engine is %s: refused' % (st.get('version'), VERSION))
        ver = st.pop('version'); al = st.pop('alarms')
        ind = st.pop('ind', None); ind_store = st.pop('ind_store', None); next_m = st.pop('next_m', None); st.pop('ind_refused', None)
        flagnames = st.pop('ind_flagnames', None) or ['']
        flow = st.pop('flow', None); flow_store = st.pop('flow_store', None); flow_names = st.pop('flow_names', None); next_f = st.pop('next_f', None)
        a1_band = st.pop('a1_band', None)
        lc = st.pop('_late_cols', None)                                    # V1.6.4; a V1.6.3 (v17) slot holds a list of dicts
        st['_late'] = LateStore.from_state(st['_late'], lc) if lc is not None else LateStore.from_rows(st.get('_late') or [])
        want_flow, want_bands, bands_root = self.cfg.get('flow'), self.cfg.get('bands'), self.cfg.get('bands_root')
        bands_own = {k: self.cfg.get(k) for k in ('bands_cache', 'bands_seed', 'bands_seed_days')}   # V1.4: this start's, never the slot's (a V1_3_6 slot has no seed)
        want_ind = self.cfg.get('ind')
        for k, v in st.items():
            setattr(self, k, v)
        self.cfg = dict(self.cfg); self.cfg['ind'] = want_ind                # v14: this start's setting wins over the checkpoint's cfg
        self.cfg['flow'], self.cfg['bands'], self.cfg['bands_root'] = want_flow, want_bands, bands_root   # v16 the same
        self.cfg.update(bands_own)                                         # V1.4
        self.ind = None; self.ind_store = ind_store or {}; self.ind_flagnames = flagnames
        if self.cfg.get('ind'):                                            # v14: the block from its state, or fresh at the restore
            if ind is not None:
                self._ind_start(ind['start'])
                if self.ind is not None:
                    self.ind.load(ind)
                self.next_m = next_m
            else:
                self._ind_start(self.now)                                  # an older checkpoint: chains NOT COMPLETE (LIVE_WARMUP)
                self.next_m = self.now // MIN_US + 1
        self.flow = None; self.flow_store = flow_store or {}; self.flow_names = flow_names or ['']; self.a1_band = a1_band or {}; self._bday = {}
        self.bands = None; self.flow_refused = None; self.bands_refused = None
        if self.cfg.get('flow'):                                           # v16: the flow block from its state, or fresh at the restore
            if flow is not None:
                self._flow_start(flow['start'])
                if self.flow is not None:
                    self.flow.load(flow)
                self.next_f = next_f
            else:
                self._flow_start(self.now); self.next_f = self.now // MIN_US + 1
        if self.cfg.get('bands'):
            self._bands_start()
        if type(self.mstore) is not OUT.MetricStore:                     # v13: a v12/v11 checkpoint's out_v2 store, the same fields
            self.mstore.__class__ = OUT.MetricStore
        self.alarms.load(al)

    def restart_from_record(self, record, now_us):
        """a NEW engine warm-started from the record (V3 s3.7): start at D-1 00:00 of now (A01's chain, G4) or the configured start
        if later, the record's rows replayed whole, nothing emitted up to now"""
        c = dict(self.cfg); d = (int(now_us) // DAY_US) * DAY_US - DAY_US
        c['start_us'] = max(d, int(self.cfg['start_us']))
        e = Engine(c)
        for coin in self.coins:
            if coin not in e.bins:
                e.add_coin(coin, c['start_us'])
        e.silent_until = int(now_us); e.alarms.silent_until = int(now_us)
        for stream in ('trade', 'liq'):
            rows = [r for r in record if r['_stream'] == stream and r['_key'] >= c['start_us']]
            rows.sort(key=lambda r: r['_key'])
            e.feed(stream, rows, int(now_us))
        e.advance(int(now_us))
        return e

    # ---------------------------------------------------------------- sizes, blocks, seal
    def state_size(self):
        z = {'price_buckets_rows': sum(len(v) for b in self.bins.values() for v in b.values()),
             'a1_buckets_rows': sum(len(v) for s in self.steps.values() for v in s.values()),
             'trade_ids': sum(len(x) for x in self.ids.values()),
             'asused_index': len(self.asused), 'outputs_bytes': self.out.nbytes(), 'metrics_bytes': self.mstore.nbytes()}
        z.update(self.a1.state_size())
        if self.ind is not None:
            z.update(self.ind.state_size()); z['ind_store_bytes'] = ind_nbytes(self.ind_store)
        z.update(self.alarms.state_size() or {})
        return z

    def blocks(self):
        b = [dict(code='PRICE', step_s=3, kind='CLOCK', dtype='te,tl:<i8;px,hi,lo,buy,sell:<f8;n:<i4', inputs='trades S2', card='',
                  rule='px3s_v2.bins_3s_v2 %s (make_price_past_v1 %s)' % (PRC.PX3S_V2_SHA16, PRC.MAKE_PRICE_PAST_SHA16)),
             dict(code='A1.S01', step_s=5, kind='CLOCK', dtype='<f8', inputs='forceOrder S3, trades S2 (seen rule)', card='', rule=A1B.RULE),
             dict(code='A1.S02', step_s=5, kind='CLOCK', dtype='<f8', inputs='forceOrder S3, trades S2 (seen rule)', card='', rule=A1B.RULE)]
        if self.ind is not None:
            for code, s in (('NAUTILUS.S01', 'SMA 20 of the close'), ('NAUTILUS.S02', 'EMA 20 of the close'),
                            ('NAUTILUS.S09', 'VWAP of the typical price from the 00:00 candle')):
                b.append(dict(code=code, step_s=60, kind='CLOCK', dtype='<f8', inputs='trades S2 (the 1-minute candle), A1 thin', card='',
                              rule='prod_NAUTILUS_v4 %s %s, live by livelayer_v1_ind_v2' % (self.ind.N.__name__, IND_SHA_NOTE), block='ind',
                              unit='price'))
        return b + list(self.alarms.blocks() or [])

    def seal(self, day, root):
        import livelayer_v1_seal_v9 as SEAL
        import ll_l4_seal_flow as SF                                       # V1.4: FLOW_LIVE and BAND_LIVE first, so a day with A1 has them (V4-R5)
        try:                                                               # V1.4.1 (R1 A6): a failed flow seal never stops the value parts
            got = SF.seal_flow(self, str(day), root)
        except Exception as x:
            import traceback; traceback.print_exc()
            got = {'FLOW_LIVE': 'FAILED %s: %s' % (type(x).__name__, str(x)[:200])}
        got.update(SEAL.seal_day(self, str(day), root))
        return got

    def release_sealed(self, day):
        """after a seal of day D (v12): keep of D only its last hour of A1 steps (D+1's seal reads it); free the rest of D and all before"""
        import livelayer_v1_seal_v9 as SEAL
        d0 = SEAL.day_start_us(day); d1 = d0 + DAY_US; keep_from = d1 - 3600 * US
        o = self.out
        for store in (o.px, o.ml):                                   # PRICE segment d0 holds te in (d0, d1]; ML by as_of's day
            for d in [x for x in store if x < d1]:
                del store[d]
        for d in [x for x in o.a1 if x < d0]:
            del o.a1[d]
        seg = o.a1.get(d0)
        if seg is not None:                                          # D's A1 segment rebuilt with its last hour only (fixed chunks)
            new = {}
            for c, x in seg.items():
                y = OUT._a1_cols()
                for i in range(len(x['k'])):
                    if x['k'][i] * A1_US >= keep_from:
                        for f in y:
                            y[f].append(x[f][i])
                new[c] = y
            o.a1[d0] = new
        self.mstore.release_before(d1 // 3_600_000_000)
        self._late.keep_from(d1)     # D's LATE rows are sealed (V1.6.4: the same rule, LateStore.keep_from)
        self.fires_holed = [x for x in self.fires_holed if x[1] >= d1]
        self._fired = [f for f in self._fired if int(f['as_of_us']) >= d1]
        for d in [x for x in self.ind_store if x < d1]:                    # v14: D's indicator values are in IND_LIVE
            del self.ind_store[d]
        for store in (self.flow_store, self.a1_band):                      # v16: D's flow rows and bands (not sealed yet: named)
            for d in [x for x in store if x < d1]:
                del store[d]


def make_engine(cfg):
    return Engine(cfg)
