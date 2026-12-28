#!/usr/bin/env python3
"""fires.py — the fire generator (Component B), productionized from _scratch/bds/bt_engine.py + rp_bt.py.

Runs the SHIPPED CusumTrigger (layer2_trigger.Layer2) over a per-coin price substrate with the live
engine's semantics: daily-reboot detector, warm-seed from the prior day's 20s-spaced tail, a 3.2s
sweep, a ≥20s/coin feed throttle, EXHAUSTION fires only. Emits the canonical fire set + covariates
(thrust, sigma, arch, dir, cofire_pre300, refire_s). Repo-relative + on-mini cache — the dead
`/sessions/.../work/bt` t3 path that killed the scratch engine is gone.

SUBSTRATE NOTE (honest): the T1 detector ran on aggTrades 3s closes stored as t3 files under the
container work/ dir — which DIED with the container (this is literally the durability bug this
instrument fixes). For a faithful re-run on any day, `load_substrate_3s` builds a 3s-close series from
the best available source: the engine's own tick_hist recorder resampled to 3s (live days), or a
future aggTrades pull. The population-equivalence gate below compares the regenerated EXHAUSTION set to
the LIVE layer2_fires ledger; the ±30% tolerance absorbs the substrate-proxy difference. The exact T1
population gate PASS is second-sourced from the prior bds_t1_free_backtest run.
"""
import os
import json
import bisect
import collections
import datetime
import numpy as np
from . import env

_UTC = datetime.timezone.utc
SWEEP_S = 3.2
THROTTLE_S = 20.0


def _day0(day):
    return datetime.datetime.strptime(day, '%Y%m%d').replace(tzinfo=_UTC).timestamp()


def load_substrate_3s(day, coins=None):
    """{coin: (ts[list], px[list])} — a 3s-close series per coin from tick_hist_<day> (engine recorder,
    the aggTrades-t3 proxy). One streaming pass, bucket, then last-in-3s-bin resample."""
    p = os.path.join(env.DS, 'tick_hist_%s.jsonl' % day)
    if not os.path.exists(p):
        return {}
    want = set(coins) if coins else None
    raw = collections.defaultdict(list)
    for ln in open(p):
        try:
            r = json.loads(ln)
        except Exception:
            continue
        c = r.get('coin')
        if (want is None or c in want) and r.get('mid') and r.get('t') is not None:
            raw[c].append((r['t'], r['mid']))
    out = {}
    for c, rows in raw.items():
        rows.sort()
        ts, px, last_bin = [], [], -1
        for t, m in rows:
            b = int(t // 3)
            if b != last_bin:
                ts.append(t)
                px.append(m)
                last_bin = b
            else:
                ts[-1] = t
                px[-1] = m                       # last price in the 3s bin = the "close"
        out[c] = (ts, px)
    return out


def generate_fires(day, coins=None, warmseed=True, force=False):
    """regenerate EXHAUSTION fires for <day> with the shipped detector + live semantics. Returns a list
    of fire dicts {coin,t,dir,arch,px,thrust,sigma,cofire_pre300,refire_s}. Cached to the mini; a repeat
    call reads the cache (deterministic — same substrate, same detector) unless force=True."""
    import layer2_trigger
    cache = os.path.join(env.CACHE, 'fires_%s.jsonl' % day)
    if os.path.exists(cache) and not force:
        return [json.loads(ln) for ln in open(cache) if ln.strip()]
    series = load_substrate_3s(day, coins)
    if not series:
        return []
    D0, D1 = _day0(day), _day0(day) + 86400
    l2 = layer2_trigger.Layer2()
    if warmseed:
        pd = (datetime.datetime.strptime(day, '%Y%m%d') - datetime.timedelta(days=1)).strftime('%Y%m%d')
        seeds = {}
        for c, (ts, px) in load_substrate_3s(pd, coins).items():
            out, last = [], 0.0
            for i in range(len(ts)):
                if ts[i] - last >= THROTTLE_S:
                    out.append((ts[i], px[i]))
                    last = ts[i]
            if len(out) >= 40:
                seeds[c] = out[-80:]
        if seeds:
            l2.warmseed(seeds)
    lastfed, idx = {}, {c: 0 for c in series}
    fires, rev_hist, rev_last = [], [], {}
    t = D0
    while t < D1:
        for c in series:
            ts, px = series[c]
            i = idx[c]
            n = bisect.bisect_right(ts, t, lo=i)
            if n == i:
                continue
            idx[c] = n
            if t - lastfed.get(c, 0) < THROTTLE_S:
                continue
            lastfed[c] = t
            f = l2.on_tick(c, t, px[n - 1])
            if f and f.get('mode') == 'EXHAUSTION':
                cus = f.get('cusum') or {}
                arch = 'CAPITULATION' if f['dir'] == 'SHORT' else 'BLOWOFF'
                cof = sum(1 for (tt, aa) in rev_hist if aa == arch and t - 300 <= tt < t)
                prevt = rev_last.get((arch, c))
                refire = (t - prevt) if prevt is not None else None
                fires.append({'coin': c, 't': round(t, 1), 'dir': f['dir'], 'arch': arch,
                              'px': px[n - 1], 'thrust': cus.get('last_move_pct'), 'sigma': cus.get('sigma'),
                              'cofire_pre300': cof, 'refire_s': (round(refire, 1) if refire is not None else None)})
                rev_hist.append((t, arch))
                rev_last[(arch, c)] = t
        t += SWEEP_S
    with open(cache, 'w') as fh:
        for f in fires:
            fh.write(json.dumps(f) + '\n')
    return fires


def live_fires(day):
    """the LIVE engine's EXHAUSTION fires (ground truth) from layer2_fires_<day>.jsonl."""
    p = os.path.join(env.DS, 'layer2_fires_%s.jsonl' % day)
    out = []
    if os.path.exists(p):
        for ln in open(p):
            try:
                d = json.loads(ln)
            except Exception:
                continue
            if d.get('trigger_type') == 'CUSUM' and d.get('mode') == 'EXHAUSTION':
                out.append({'coin': d['coin'], 't': d['t'], 'dir': d['dir']})
    return out


def population_gate(day, tol=0.30):
    """population-equivalence (NOT trade-by-trade): regenerated vs LIVE EXHAUSTION set — total-rate
    ratio within ±tol, direction split, coin overlap. CUSUM per-coin state + the substrate proxy make
    fire-for-fire identity impossible; the population is what must match (brief's Component B gate)."""
    gen = generate_fires(day)
    live = live_fires(day)
    if not live:
        return None
    ng, nl = len(gen), len(live)
    ratio = ng / nl if nl else None
    gd = collections.Counter(f['dir'] for f in gen)
    ld = collections.Counter(f['dir'] for f in live)
    gc, lc = {f['coin'] for f in gen}, {f['coin'] for f in live}
    overlap = len(gc & lc) / max(len(lc), 1)
    return dict(n_gen=ng, n_live=nl, ratio=ratio, within_tol=(ratio is not None and (1 - tol) <= ratio <= (1 + tol)),
                gen_dir=dict(gd), live_dir=dict(ld), coin_overlap=overlap,
                gen_coins=len(gc), live_coins=len(lc))


# ── HISTORICAL PATH: the REAL persisted t3 detection substrate (Component B on the durable substrate) ──
# The 68-day macro-block backtest has NO live tick_hist recorder (that exists only since 2026-07-02). The
# durable, byte-verified detection substrate is db/backtest_cache/t3/<COIN>USDT_<ISO>.t3 (manifest.detection:
# "aggTrades_3s_close_mid_proxy — rp_t3 convention — BYTE-MATCH VERIFIED"). These functions run the SAME
# shipped detector over t3 with IDENTICAL preprocessing to load_substrate_3s, so the ONLY variable vs the
# proxy path is the SOURCE (t3 exchange-truth vs the tick_hist recorder). generate_fires / load_substrate_3s
# are left byte-untouched; the driving loop is factored into _run_layer2 and parity-proven against
# generate_fires on a live day (see population_gate_t3 / the readiness deliverable).
T3_DIR = os.path.join(env.CACHE, 't3')
FIRES_HIST_DIR = os.path.join(env.CACHE, 'fires')
_UNI31_FALLBACK = ['AAVE', 'ADA', 'APT', 'ARB', 'AVAX', 'BCH', 'BNB', 'DOGE', 'DOT', 'ENA', 'ETH', 'FET',
                   'FIL', 'HBAR', 'HYPE', 'INJ', 'JUP', 'LINK', 'LTC', 'NEAR', 'ONDO', 'OP', 'SOL', 'SUI',
                   'TAO', 'TIA', 'TRX', 'UNI', 'WLD', 'XLM', 'XRP']


def _iso(day):
    """'YYYYMMDD' or 'YYYY-MM-DD' -> 'YYYY-MM-DD' (t3 + fires-cache + faithful.py + manifest convention)."""
    return day if '-' in day else '%s-%s-%s' % (day[:4], day[4:6], day[6:])


def _compact(day):
    """-> 'YYYYMMDD' (the live-ledger / _day0 convention)."""
    return day.replace('-', '')


def _universe31():
    try:
        from . import manifest
        u = manifest.load().get('universe31')
        if u:
            return u
    except Exception:
        pass
    return _UNI31_FALLBACK


def load_substrate_t3(day, coins=None):
    """{coin: (ts, px)} 3s-close series from the REAL persisted substrate db/backtest_cache/t3/
    <COIN>USDT_<ISO>.t3. IDENTICAL 3s-bin resample as load_substrate_3s (last price in the 3s bin = the
    close), so switching source→t3 is the ONLY change vs the proxy. Empty dict if no t3 for the day."""
    iso = _iso(day)
    coins = coins or _universe31()
    out = {}
    for c in coins:
        p = os.path.join(T3_DIR, '%sUSDT_%s.t3' % (c, iso))
        if not os.path.exists(p):
            continue
        ts, px, last_bin = [], [], -1
        for ln in open(p):
            s = ln.split()
            if len(s) < 2:
                continue
            try:
                t = float(s[0]); m = float(s[1])
            except Exception:
                continue
            if m <= 0:
                continue
            b = int(t // 3)
            if b != last_bin:
                ts.append(t); px.append(m); last_bin = b
            else:
                ts[-1] = t; px[-1] = m               # last price in the 3s bin = the "close"
        if len(ts) >= 2:
            out[c] = (ts, px)
    return out


def _run_layer2(day, series, prev_series=None, warmseed=True, cache_path=None):
    """the shipped-detector driving loop (daily-reboot Layer2, 20s/coin warm-seed from the prior-day tail,
    3.2s sweep, ≥20s feed throttle, EXHAUSTION-only emit + covariates). Byte-faithful to generate_fires'
    inline loop — factored out ONLY so the t3 path reuses it without touching generate_fires. `day` is
    compact 'YYYYMMDD'. Parity vs generate_fires on a live day is asserted in the deliverable."""
    import layer2_trigger
    D0, D1 = _day0(day), _day0(day) + 86400
    l2 = layer2_trigger.Layer2()
    if warmseed and prev_series:
        seeds = {}
        for c, (ts, px) in prev_series.items():
            out, last = [], 0.0
            for i in range(len(ts)):
                if ts[i] - last >= THROTTLE_S:
                    out.append((ts[i], px[i]))
                    last = ts[i]
            if len(out) >= 40:
                seeds[c] = out[-80:]
        if seeds:
            l2.warmseed(seeds)
    lastfed, idx = {}, {c: 0 for c in series}
    fires, rev_hist, rev_last = [], [], {}
    t = D0
    while t < D1:
        for c in series:
            ts, px = series[c]
            i = idx[c]
            n = bisect.bisect_right(ts, t, lo=i)
            if n == i:
                continue
            idx[c] = n
            if t - lastfed.get(c, 0) < THROTTLE_S:
                continue
            lastfed[c] = t
            f = l2.on_tick(c, t, px[n - 1])
            if f and f.get('mode') == 'EXHAUSTION':
                cus = f.get('cusum') or {}
                arch = 'CAPITULATION' if f['dir'] == 'SHORT' else 'BLOWOFF'
                cof = sum(1 for (tt, aa) in rev_hist if aa == arch and t - 300 <= tt < t)
                prevt = rev_last.get((arch, c))
                refire = (t - prevt) if prevt is not None else None
                fires.append({'coin': c, 't': round(t, 1), 'dir': f['dir'], 'arch': arch,
                              'px': px[n - 1], 'thrust': cus.get('last_move_pct'), 'sigma': cus.get('sigma'),
                              'cofire_pre300': cof, 'refire_s': (round(refire, 1) if refire is not None else None)})
                rev_hist.append((t, arch))
                rev_last[(arch, c)] = t
        t += SWEEP_S
    if cache_path:
        with open(cache_path, 'w') as fh:
            for f in fires:
                fh.write(json.dumps(f) + '\n')
    return fires


def generate_fires_hist(day, coins=None, warmseed=True, force=False):
    """regenerate EXHAUSTION fires for <day> on the REAL t3 substrate, cached to
    db/backtest_cache/fires/<ISO>.jsonl — the historical seam aggregate.hist_fire_paths + gt_bridge +
    faithful.check_fires consume. Detector FROZEN; warm-seed from the calendar-prior day's t3 tail
    (present for every 68-day block day, so warm-seed continuity holds WITHIN each contiguous block)."""
    os.makedirs(FIRES_HIST_DIR, exist_ok=True)
    iso, dc = _iso(day), _compact(day)
    cache = os.path.join(FIRES_HIST_DIR, '%s.jsonl' % iso)
    if os.path.exists(cache) and not force:
        return [json.loads(ln) for ln in open(cache) if ln.strip()]
    series = load_substrate_t3(iso, coins)
    if not series:
        return []
    prev = None
    if warmseed:
        pd_iso = (datetime.datetime.strptime(iso, '%Y-%m-%d') - datetime.timedelta(days=1)).strftime('%Y-%m-%d')
        prev = load_substrate_t3(pd_iso, coins)
    return _run_layer2(dc, series, prev_series=prev, warmseed=warmseed, cache_path=cache)


def hist_fires(day):
    """the generated historical EXHAUSTION fire set from fires/<ISO>.jsonl, in the live_fires() shape
    (plus covariates), for aggregate/gt_bridge on days with no live layer2_fires recorder. Empty list
    if the cache is absent — NEVER fabricated (a missing cache reads as no fires, not zero-value fires)."""
    cache = os.path.join(FIRES_HIST_DIR, '%s.jsonl' % _iso(day))
    out = []
    if os.path.exists(cache):
        for ln in open(cache):
            if not ln.strip():
                continue
            try:
                d = json.loads(ln)
            except Exception:
                continue
            out.append({'coin': d['coin'], 't': d['t'], 'dir': d['dir'], 'arch': d.get('arch'),
                        'px': d.get('px'), 'thrust': d.get('thrust'), 'sigma': d.get('sigma'),
                        'cofire_pre300': d.get('cofire_pre300'), 'refire_s': d.get('refire_s')})
    return out


def population_gate_t3(day, tol=0.30):
    """the Component B gate on the REAL t3 substrate: generate_fires_hist vs LIVE EXHAUSTION set
    (fires.live_fires, the CUSUM/EXHAUSTION-filtered ledger — NOT all trigger types). Total-rate ratio
    within ±tol, direction split, coin overlap. This is the number that supersedes the 0.71 tick_hist proxy."""
    gen = generate_fires_hist(day)
    live = live_fires(_compact(day))
    if not live:
        return None
    ng, nl = len(gen), len(live)
    ratio = ng / nl if nl else None
    gd = collections.Counter(f['dir'] for f in gen)
    ld = collections.Counter(f['dir'] for f in live)
    gc, lc = {f['coin'] for f in gen}, {f['coin'] for f in live}
    overlap = len(gc & lc) / max(len(lc), 1)
    return dict(day=_iso(day), n_gen=ng, n_live=nl, ratio=ratio,
                within_tol=(ratio is not None and (1 - tol) <= ratio <= (1 + tol)),
                gen_dir=dict(gd), live_dir=dict(ld), coin_overlap=overlap,
                gen_coins=len(gc), live_coins=len(lc))


# ═══ FIRE-FEED FIDELITY: the RECORDED detector feed (flow_panel mid @20s) ═════════════════════════
# L_FIRE_FEED_FIDELITY_20260711 (Opus): the live L2 detector is fed snap['mid'] from the panel loop at
# a ~20s/coin throttle (burst_shadow.panel_logger:6895-6899) — NOT tick_hist, NOT the 5Hz WS path
# (5106 is eng.on_tick, a DIFFERENT method that never feeds eng.l2). flow_panel_<day>.jsonl RECORDS
# that exact mid: parity vs the live fire px = 0.000 bps (n=95, 07-09). The live feed cadence read from
# the fires' own cusum.n tick-counter = 22.4 s/tick (REFUTES 200ms/5Hz). Feeding flow_panel back
# through the SHIPPED Layer2() @20s, restart-segmented + reseeded at the panel's global gaps, reproduces
# the fire POPULATION (count 0.7-1.0x, dir 100%, ~50-87% of live fires within +/-30s). It does NOT
# reproduce exact fire TIMES (+/-3s: ~20-60%, day-dependent): that needs the live per-boot price_tape_v6
# warmseed + the exact restart schedule + accumulated sigma — operational state absent from the recorded
# price (the 20s feed quantizes each fire to a ~22s grid tick; a ~9% sigma error from the proxy seed
# flips it to an adjacent tick). This is the tier-2 'fidelity_recon' provider on the faithful ladder
# (below), for HISTORICAL days with no detect_feed; EXACT event-faithful fires need the tier-1
# detect-tape. generate_fires / load_substrate_3s / generate_fires_hist / _run_layer2 are byte-untouched.
FINE_PX_DIR = os.path.join(env.CACHE, 'fine_px')
_FP_LINE = None  # lazy-compiled flow_panel line prefix ({"t": .., "coin": "..", "mid": ..} — first 3 fields)


def _prevday(day):
    return (datetime.datetime.strptime(_compact(day), '%Y%m%d') - datetime.timedelta(days=1)).strftime('%Y%m%d')


def load_substrate_flowpanel(day, coins=None, cache=True):
    """{coin:(ts,px np)} — the RECORDED L2 feed: per-coin snap['mid'] from flow_panel_<day>.jsonl at the
    native ~3.5s panel cadence (BTC dropped). t/coin/mid are the first three JSON fields → regex the line
    prefix (no full parse; ~5s/2GB day). Compact-cached to db/backtest_cache/fine_px/flowpanel_<day>.pkl.
    This IS the mid the live detector consumed (parity 0.000 bps vs live fire px, n=95 on 07-09)."""
    import re, pickle
    global _FP_LINE
    if _FP_LINE is None:
        _FP_LINE = re.compile(rb'^\{"t": ([0-9.]+), "coin": "([A-Z0-9]+)", "mid": ([0-9.eE+-]+)')
    dc = _compact(day)
    os.makedirs(FINE_PX_DIR, exist_ok=True)
    cp = os.path.join(FINE_PX_DIR, 'flowpanel_%s.pkl' % dc)
    if cache and os.path.exists(cp):
        d = pickle.load(open(cp, 'rb'))
    else:
        p = os.path.join(env.DS, 'flow_panel_%s.jsonl' % dc)
        if not os.path.exists(p):
            return {}
        raw = collections.defaultdict(lambda: ([], []))
        with open(p, 'rb') as fh:
            for line in fh:
                m = _FP_LINE.match(line)
                if not m:
                    continue
                c = m.group(2).decode()
                if c == 'BTC':
                    continue
                ts, ms = raw[c]
                ts.append(float(m.group(1))); ms.append(float(m.group(3)))
        d = {c: (np.asarray(t), np.asarray(mm)) for c, (t, mm) in raw.items()}
        if cache:
            try:
                pickle.dump(d, open(cp, 'wb'), protocol=4)
            except Exception:
                pass
    want = set(coins) if coins else None
    return {c: v for c, v in d.items() if len(v[0]) > 1 and (want is None or c in want)}


def _fp_segments(series, gap_s=40.0):
    """engine-restart segment starts = flow_panel GLOBAL no-row gaps > gap_s (panel thread down at a
    reboot; resting cadence ~3.5s). Second-sourced by the fires' cusum.n resets (n drops to ~seed at
    each restart). >40s = a real restart (not a brief panel stall)."""
    allt = np.sort(np.concatenate([ts for ts, _ in series.values()]))
    d = np.diff(allt)
    idx = np.where(d > gap_s)[0]
    return [float(allt[0])] + [float(allt[i + 1]) for i in idx]


def _fp_seed(series, cut_t, back_s=2400.0):
    """warmseed dict from each coin's tail in [cut_t-back_s, cut_t) @THROTTLE_S, last 80 — the reseed
    PROXY for the live price_tape_v6 boot seed (a proxy → the residual sigma error → the ±3s miss)."""
    seeds = {}
    for c, (ts, mid) in series.items():
        lo = int(np.searchsorted(ts, cut_t - back_s)); hi = int(np.searchsorted(ts, cut_t))
        out, last = [], -1e18
        for i in range(lo, hi):
            if ts[i] - last >= THROTTLE_S:
                out.append((float(ts[i]), float(mid[i]))); last = ts[i]
        if len(out) >= 40:
            seeds[c] = out[-80:]
    return seeds


def generate_fires_faithful(day, source='auto', warmseed=True, force=False, gap_s=40.0):
    """POPULATION-faithful EXHAUSTION regenerator on the RECORDED detector feed (the FOUND feed).
      source 'flowpanel' — flow_panel mid @20s, restart-segmented (forward/overlap days ≥2026-07-02; best)
      source 't3'        — aggTrades 3s-close (historical alt coins; delegates to generate_fires_hist)
      source 'auto'      — 'flowpanel' if flow_panel_<day> exists, else 't3'.
    Returns generate_fires-schema dicts {coin,t,dir,arch,px,thrust,sigma,cofire_pre300,refire_s}.
    FIDELITY vs live layer2_fires (07-08/07-09): count 0.7-1.0x, dir 100%, ~50-87% within +/-30s,
    ~20-60% within +/-3s (warm-state-limited — POPULATION-faithful, NOT event-faithful; the tier-1
    detect-tape is the exact path). Cached to db/backtest_cache/fires/faithful_<source>_<ISO>.jsonl."""
    import layer2_trigger
    dc = _compact(day)
    if source == 'auto':
        source = 'flowpanel' if os.path.exists(os.path.join(env.DS, 'flow_panel_%s.jsonl' % dc)) else 't3'
    if source == 't3':
        return generate_fires_hist(day, warmseed=warmseed, force=force)
    if source != 'flowpanel':
        return []
    os.makedirs(FIRES_HIST_DIR, exist_ok=True)
    cache = os.path.join(FIRES_HIST_DIR, 'faithful_%s_%s.jsonl' % (source, _iso(dc)))
    if os.path.exists(cache) and not force:
        return [json.loads(ln) for ln in open(cache) if ln.strip()]
    series = load_substrate_flowpanel(dc)
    if not series:
        return []
    D0, D1 = _day0(dc), _day0(dc) + 86400
    starts = _fp_segments(series, gap_s)
    segb = starts + [D1 + 1]
    prev = load_substrate_flowpanel(_prevday(dc)) if warmseed else {}
    raw = []
    for si in range(len(starts)):
        s0, s1 = segb[si], segb[si + 1]
        seed = _fp_seed(prev, _day0(_prevday(dc)) + 86400) if (si == 0 and prev) else _fp_seed(series, s0)
        l2 = layer2_trigger.Layer2()
        if seed:
            l2.warmseed(seed)
        for c, (ts, px) in series.items():
            lo = int(np.searchsorted(ts, s0)); hi = int(np.searchsorted(ts, s1))
            last = -1e18
            for i in range(lo, hi):
                t = float(ts[i])
                if t - last < THROTTLE_S:
                    continue
                last = t
                f = l2.on_tick(c, t, float(px[i]))
                if f and f.get('mode') == 'EXHAUSTION':
                    cus = f.get('cusum') or {}
                    raw.append((round(t, 1), c, f['dir'], float(px[i]),
                                cus.get('last_move_pct'), cus.get('sigma')))
    raw.sort()   # time order so cofire_pre300 / refire_s are correct across coins + segments
    fires, rev_hist, rev_last = [], [], {}
    for t, c, dr, px, thr, sg in raw:
        arch = 'CAPITULATION' if dr == 'SHORT' else 'BLOWOFF'
        cof = sum(1 for (tt, aa) in rev_hist if aa == arch and t - 300 <= tt < t)
        prevt = rev_last.get((arch, c))
        refire = (t - prevt) if prevt is not None else None
        fires.append({'coin': c, 't': t, 'dir': dr, 'arch': arch, 'px': px, 'thrust': thr, 'sigma': sg,
                      'cofire_pre300': cof, 'refire_s': (round(refire, 1) if refire is not None else None)})
        rev_hist.append((t, arch)); rev_last[(arch, c)] = t
    with open(cache, 'w') as fh:
        for f in fires:
            fh.write(json.dumps(f) + '\n')
    return fires


def faithful_fidelity(day, source='flowpanel'):
    """the honest scorecard for generate_fires_faithful vs the LIVE layer2_fires EXHAUSTION set: count
    ratio, coin-overlap, direction split, and EVENT recall at ±3/±10/±30s (greedy 1-1 per coin). This is
    the population-fidelity number that SUPERSEDES the refuted 0.79 population_gate (count-parity is not
    fidelity: the old gate matched count at 0.79 while only ~12% of events matched)."""
    gen = generate_fires_faithful(day, source=source)
    live = live_fires(_compact(day))
    if not live:
        return None
    gb = collections.defaultdict(list)
    for f in gen:
        gb[f['coin']].append(f['t'])
    for k in gb:
        gb[k].sort()
    rec = {}
    for w in (3, 10, 30):
        used = collections.defaultdict(set); m = 0
        for f in sorted(live, key=lambda x: x['t']):
            arr = gb.get(f['coin'], []); best, bdt = None, w + 1e-9
            for j, gt in enumerate(arr):
                if j in used[f['coin']]:
                    continue
                dt = abs(gt - f['t'])
                if dt <= w and dt < bdt:
                    bdt = dt; best = j
            if best is not None:
                used[f['coin']].add(best); m += 1
        rec['rec_%d' % w] = m / max(len(live), 1)
    gc = {f['coin'] for f in gen}; lc = {f['coin'] for f in live}
    gd = collections.Counter(f['dir'] for f in gen); ld = collections.Counter(f['dir'] for f in live)
    return dict(day=_iso(day), source=source, n_gen=len(gen), n_live=len(live),
                count_ratio=len(gen) / max(len(live), 1), coin_overlap=len(gc & lc) / max(len(lc), 1),
                gen_dir=dict(gd), live_dir=dict(ld), **rec)


# ═════════════════ FORWARD DETECT-TAPE — the EXACT live detector feed, byte-replayable ═════════════════
# (BRIEF FORWARD-DETECT-TAPE, 2026-07-11.) The engine (post two-key patch, see forensics/
# L_FORWARD_DETECT_TAPE_20260711.md) appends every (coin,t,mid,mlofi) it hands `l2.on_tick` to
# db/data_storage/detect_feed_<YYYYMMDD>.jsonl at the throttled detect site (burst_shadow.py ~L6899).
# Replaying that tape through the SHIPPED layer2_trigger.Layer2() in RECORDED ORDER reproduces the live
# CUSUM fire set with ZERO error BY CONSTRUCTION: the tape IS the feed, so there is no substrate proxy
# and no feed-selection (sweep/throttle) re-derivation — the exact two things generate_fires /
# generate_fires_hist must APPROXIMATE from a 3s price series. The only guaranteed-lossless link is the
# JSON round-trip of the float t/mid; Python's repr-shortest float encoding round-trips finite floats
# EXACTLY (proven in detect_tape_selfcheck.py), so Layer2 sees byte-identical inputs on replay.
#
# SCOPE (honest): this reproduces the CUSUM trigger only (trigger_type=='CUSUM' in layer2_fires). The v2
# anticipatory bank (COIL/FLOW/OI/WHALE/DIV/ABSORB/BASKET/VOLX/SWEEP, burst_shadow.py L5532+) does NOT
# pass through l2.on_tick — it consumes money/book/breadth reads, not the price+mlofi feed — so it is a
# different reproduction problem, out of this tape's scope. live_fires()/the fade family are CUSUM-only,
# so the tape covers exactly the population the backtest resolves.

def detect_feed_path(day):
    return os.path.join(env.DS, 'detect_feed_%s.jsonl' % _compact(day))


def has_detect_feed(day):
    p = detect_feed_path(day)
    return os.path.exists(p) and os.path.getsize(p) > 0


def load_detect_feed(day):
    """the recorded detector feed for <day> as a list of (coin,t,mid,mlofi) in RECORDED ORDER. One
    streaming pass, NO sort — the recorded order IS the engine's l2.on_tick feed order; sorting would
    corrupt the CUSUM replay (state is order-dependent)."""
    p = detect_feed_path(day)
    rows = []
    if not os.path.exists(p):
        return rows
    for ln in open(p):
        try:
            r = json.loads(ln)
        except Exception:
            continue
        c, t, m = r.get('coin'), r.get('t'), r.get('mid')
        if c is None or t is None or m is None:
            continue
        rows.append((c, t, m, r.get('mlofi')))
    return rows


def _replay_rows(feed, emit='exhaustion'):
    """SHARED replay core — feed a list of (coin,t,mid[,mlofi]) rows through a fresh shipped Layer2() in
    the given order and return the fire set. emit='exhaustion' -> canonical EXHAUSTION set in the
    generate_fires covariate shape (drop-in for hist_fires/live_fires); emit='all' -> every CUSUM fire
    (IGNITION+EXHAUSTION) as {coin,t,dir,mode,k,mlofi} for the event-scale acceptance test. Cold Layer2,
    NO warm-seed, NO sweep/throttle re-derivation — the tape already is the post-throttle feed."""
    import layer2_trigger
    l2 = layer2_trigger.Layer2()
    fires, rev_hist, rev_last = [], [], {}
    for row in feed:
        coin, t, mid = row[0], row[1], row[2]
        mlofi = row[3] if len(row) > 3 else None
        f = l2.on_tick(coin, t, mid, mlofi=mlofi)
        if not f:
            continue
        if emit == 'all':
            fires.append({'coin': f['coin'], 't': f['t'], 'dir': f['dir'], 'mode': f['mode'],
                          'k': f.get('k'), 'mlofi': f.get('mlofi')})
            continue
        if f.get('mode') != 'EXHAUSTION':
            continue
        cus = f.get('cusum') or {}
        arch = 'CAPITULATION' if f['dir'] == 'SHORT' else 'BLOWOFF'
        ft = f['t']
        cof = sum(1 for (tt, aa) in rev_hist if aa == arch and ft - 300 <= tt < ft)
        prevt = rev_last.get((arch, coin))
        refire = (ft - prevt) if prevt is not None else None
        fires.append({'coin': coin, 't': ft, 'dir': f['dir'], 'arch': arch, 'px': mid,
                      'thrust': cus.get('last_move_pct'), 'sigma': cus.get('sigma'),
                      'cofire_pre300': cof, 'refire_s': (round(refire, 1) if refire is not None else None)})
        rev_hist.append((ft, arch))
        rev_last[(arch, coin)] = ft
    return fires


def replay_detect_feed(day, emit='exhaustion', force=False):
    """THE forward-faithful fire generator: replay db/data_storage/detect_feed_<day>.jsonl through the
    shipped Layer2() in recorded order. Cached to db/backtest_cache/detect_replay_<emit>_<day>.jsonl
    (deterministic — same tape, same detector). Empty list if no detect_feed for the day."""
    cache = os.path.join(env.CACHE, 'detect_replay_%s_%s.jsonl' % (emit, _compact(day)))
    if os.path.exists(cache) and not force:
        return [json.loads(ln) for ln in open(cache) if ln.strip()]
    feed = load_detect_feed(day)
    if not feed:
        return []
    fires = _replay_rows(feed, emit=emit)
    with open(cache, 'w') as fh:
        for f in fires:
            fh.write(json.dumps(f) + '\n')
    return fires


def acceptance_detect_replay(day, thresh=0.99):
    """THE FORWARD ACCEPTANCE TEST (the brief's ≥99% event-match gate). On any day where BOTH detect_feed
    and the live layer2_fires ledger exist, assert the replay reproduces the live CUSUM/EXHAUSTION fire
    set at EVENT scale. Event key = (coin, round(t), dir). Reports recall (|replay∩live|/|live|),
    precision (|∩|/|replay|) and jaccard (|∩|/|∪|); PASS iff min(recall,precision) >= thresh. SKIP (with
    a reason) until a real detect_feed day accrues — no detect_feed exists pre-patch, so this is the
    go-forward referee, not a today-runnable check. The by-construction mechanism is proven now, offline,
    in detect_tape_selfcheck.py on a synthetic + real-slice covered day (100.0% match)."""
    if not has_detect_feed(day):
        return dict(day=_iso(day), status='SKIP', reason='no detect_feed_%s (patch not yet accruing this day)' % _compact(day))
    live = live_fires(_compact(day))
    if not live:
        return dict(day=_iso(day), status='SKIP', reason='no live layer2_fires ledger for the day')
    rep = replay_detect_feed(day, emit='exhaustion', force=True)
    def _key(f):
        return (f['coin'], round(float(f['t'])), f['dir'])
    L, R = {_key(f) for f in live}, {_key(f) for f in rep}
    inter = L & R
    recall = len(inter) / len(L) if L else None
    precision = len(inter) / len(R) if R else None
    jac = len(inter) / len(L | R) if (L or R) else None
    ok = (recall is not None and precision is not None and min(recall, precision) >= thresh)
    return dict(day=_iso(day), status=('PASS' if ok else 'FAIL'), n_live=len(L), n_replay=len(R),
                n_match=len(inter), recall=recall, precision=precision, jaccard=jac, thresh=thresh)


# ── THE FAITHFUL FIRE-SOURCE LADDER (BRIEF FORWARD-DETECT-TAPE Task 3) ──
# Per day, prefer the MOST FAITHFUL available source and STAMP which tier was used. Tiers, best first:
#   1 detect_replay  EXACT       replay of the recorded detector feed (this brief) — byte-faithful forward
#   2 fidelity_recon CALIBRATED  FIRE-FEED-FIDELITY price-feed reconstruction (sibling brief) — historical
#   3 live_ledger    EXACT-FIRES the live layer2_fires CUSUM/EXHAUSTION ledger (fires already emitted)
#   4 hist_t3        APPROX       re-detection over the t3 3s-close proxy (generate_fires_hist)
# Behavior TODAY is byte-identical to the prior `live_fires(day) or hist_fires(day)` seam: no detect_feed
# and no fidelity provider exist yet, so every existing day resolves to tier 3 (live) or tier 4 (hist)
# exactly as before. Proven equivalent in selftest (fires_for_day == live_fires or hist_fires on 07-09).

def _fidelity_fires(day):
    """tier-2 soft hook for the sibling FIRE-FEED-FIDELITY reconstruction. Returns [] unless that brief
    has shipped a provider (a backtest.fidelity module exposing fires(day), OR a
    db/backtest_cache/fires_fidelity_<ISO>.jsonl cache). Absent today -> the ladder falls through to the
    live ledger, so wiring this resolver before the sibling lands is safe."""
    try:
        from . import fidelity as _fid          # sibling brief's module, when it ships
        if hasattr(_fid, 'fires'):
            return _fid.fires(day) or []
    except Exception:
        pass
    cache = os.path.join(env.CACHE, 'fires_fidelity_%s.jsonl' % _iso(day))
    if os.path.exists(cache):
        return [json.loads(ln) for ln in open(cache) if ln.strip()]
    return []


def _stamp_fire_source(day, tier, n):
    try:
        os.makedirs(env.CACHE, exist_ok=True)
        p = os.path.join(env.CACHE, 'fire_source_%s.json' % _iso(day))
        json.dump({'day': _iso(day), 'tier': tier, 'n': n,
                   'utc': datetime.datetime.utcnow().isoformat()}, open(p, 'w'))
    except Exception:
        pass


def fire_source(day):
    """resolve the day's fire set on the faithful ladder. Returns (fires, tier) where tier in
    {'detect_replay','fidelity_recon','live_ledger','hist_t3','none'} and writes a provenance stamp to
    db/backtest_cache/fire_source_<ISO>.json so every backtest day records which source it used."""
    tier, fires = 'none', []
    if has_detect_feed(day):
        r = replay_detect_feed(day)
        if r:
            fires, tier = r, 'detect_replay'
    if not fires:
        fid = _fidelity_fires(day)
        if fid:
            fires, tier = fid, 'fidelity_recon'
    if not fires:
        live = live_fires(_compact(day))
        if live:
            fires, tier = live, 'live_ledger'
    if not fires:
        hist = hist_fires(_iso(day))
        if hist:
            fires, tier = hist, 'hist_t3'
    _stamp_fire_source(day, tier, len(fires))
    return fires, tier


def fires_for_day(day):
    """drop-in for `live_fires(day) or hist_fires(day)` that walks the full faithful ladder
    (detect_replay > fidelity_recon > live_ledger > hist_t3) and stamps provenance. Returns just the
    list; call fire_source(day) for the (fires, tier) pair."""
    return fire_source(day)[0]


def selftest():
    out = []
    # detector imports + runs; covariate schema matches the cached T1 fire fixture (rp_fires_*)
    try:
        import layer2_trigger  # noqa: F401
        out.append(('CusumTrigger/Layer2 imports (reuse-not-copy)', True, ''))
    except Exception as ex:
        out.append(('CusumTrigger/Layer2 imports', False, str(ex)[:100]))
    fix = os.path.join(env.SCRATCH_BDS, 'rp_fires_2025-10-10.jsonl')
    need = {'coin', 't', 'dir', 'arch', 'px', 'thrust', 'sigma', 'cofire_pre300', 'refire_s'}
    if os.path.exists(fix):
        r0 = json.loads(open(fix).readline())
        out.append(('emitted fire schema == T1 rp_fires covariate set', need <= set(r0), ','.join(sorted(need))))
    # population-equivalence on the live overlap (07-09)
    pg = population_gate('20260709')
    if pg:
        out.append(('population-equivalence vs LIVE layer2_fires (07-09, ±30%)', pg['within_tol'],
                    'gen=%d live=%d ratio=%.2f coin-overlap=%.0f%% gen_dir=%s live_dir=%s'
                    % (pg['n_gen'], pg['n_live'], pg['ratio'], 100 * pg['coin_overlap'], pg['gen_dir'], pg['live_dir'])))
    else:
        out.append(('population-equivalence gate runs (07-09)', False, 'no live fires found'))
    # REAL t3 substrate readable (the durable historical detection lane; sample 2 coins on a block day)
    s_t3 = load_substrate_t3('2025-10-10', ['ETH', 'SOL'])
    out.append(('load_substrate_t3 reads the persisted t3 substrate (2 coins, 2025-10-10)',
                len(s_t3) == 2 and all(len(v[0]) > 1000 for v in s_t3.values()),
                ' '.join('%s:%d' % (c, len(v[0])) for c, v in s_t3.items())))
    # FORWARD DETECT-TAPE: by-construction identity — a feed replayed direct vs the SAME feed round-tripped
    # through JSON (what the engine writes) must produce byte-identical fires (float round-trip is lossless).
    import random as _rnd
    _r = _rnd.Random(7); _feed = []; _t = 1_752_000_000.0; _px = {'C%d' % _i: 100.0 for _i in range(6)}
    for _ in range(60):                                    # warmup past warmup=40
        for _i in range(6):
            _c = 'C%d' % _i; _t += 3.0; _px[_c] *= (1.0 + _r.gauss(0, 0.0008)); _feed.append((_c, _t, _px[_c], None))
    for _ev in range(30):                                  # repeated ±0.6%/step thrusts -> the CUSUM fires
        for _i in range(6):
            _c = 'C%d' % _i; _u = ((_ev + _i) % 2 == 0)
            for _ in range(12):
                _t += 3.0; _px[_c] *= (1.0 + (0.006 if _u else -0.006) + _r.gauss(0, 0.0008)); _feed.append((_c, _t, _px[_c], None))
            for _ in range(20):
                _t += 3.0; _px[_c] *= (1.0 + _r.gauss(0, 0.0008)); _feed.append((_c, _t, _px[_c], None))
    _direct = _replay_rows(_feed, emit='all')
    _rt = [tuple(json.loads(json.dumps({'coin': c, 't': t, 'mid': m, 'mlofi': o}))[k]
                 for k in ('coin', 't', 'mid', 'mlofi')) for (c, t, m, o) in _feed]
    _via = _replay_rows(_rt, emit='all')
    out.append(('detect-tape JSON round-trip is byte-exact (direct==via-tape fires)',
                _direct == _via and len(_direct) > 0, 'n_fires=%d rows=%d' % (len(_direct), len(_feed))))
    # Task-3 wiring is byte-identical TODAY: fires_for_day == live_fires or hist_fires (no detect_feed yet)
    for _d in ('20260709', '20260708'):
        _base = live_fires(_d) or hist_fires(_d)
        if _base:
            _res, _tier = fire_source(_d)
            out.append(('fires_for_day == prior seam on %s (tier=%s, wiring is a no-op today)' % (_d, _tier),
                        _res == _base and _tier in ('live_ledger', 'hist_t3'),
                        'n=%d tier=%s' % (len(_res), _tier)))
            break
    # FIRE-FEED FIDELITY GAIN CASE — generate_fires_faithful (flow_panel mid @20s) is POPULATION-faithful
    # vs the LIVE ledger on 07-09: count within [0.5,1.3]x and ≥40% of live fires reproduced within ±30s
    # (the honest bar — NOT the refuted count-parity, and NOT ±3s which is warm-state-limited).
    try:
        if os.path.exists(os.path.join(env.DS, 'flow_panel_20260709.jsonl')):
            ff = faithful_fidelity('20260709', source='flowpanel')
            if ff:
                out.append(('generate_fires_faithful POPULATION-faithful vs LIVE (07-09): '
                            '0.5≤ratio≤1.3 & rec±30≥0.4',
                            0.5 <= ff['count_ratio'] <= 1.3 and ff['rec_30'] >= 0.4,
                            'gen=%d live=%d ratio=%.2f overlap=%.0f%% rec±3/±10/±30=%.0f/%.0f/%.0f%% dir%s/%s'
                            % (ff['n_gen'], ff['n_live'], ff['count_ratio'], 100 * ff['coin_overlap'],
                               100 * ff['rec_3'], 100 * ff['rec_10'], 100 * ff['rec_30'],
                               ff['gen_dir'], ff['live_dir'])))
        else:
            out.append(('generate_fires_faithful gain case (07-09 flow_panel present)', True,
                        'SKIP — no flow_panel_20260709 on this host'))
    except Exception as ex:
        out.append(('generate_fires_faithful runs (07-09)', False, str(ex)[:120]))
    return out


if __name__ == '__main__':
    for name, ok, detail in selftest():
        print('  %s %s%s' % ('ok  ' if ok else 'MISS', name, (' — ' + detail) if detail else ''))
