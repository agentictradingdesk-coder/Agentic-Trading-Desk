"""TEST2 planted_v2 (= planted_v1 + the exchange strings p_s/q_s of a liquidation and px_s/qty_s of a trade, so the producers' exact
Decimal dollars (prod_reader_liquidations_v6: Decimal(price) x Decimal(amount)) are defined; LAB1 Q1 12:25:02Z). planted_v1 text: small planted cases for the L-T tests (one coin, one to eight hours), all times integer microseconds.
Trades: key = exchange time t_ex_us; liquidations: key = receive time t_recv_us (V3 s3.2). Every row also has t_vis_us (visible to
the engine: the feed's 100 ms batch plus write), never more than VIS_MAX_US after its key, so a watermark of now - VIS_MAX_US is honest."""
import numpy as np

US = 1_000_000; VIS_MAX_US = 200_000
D20 = 1792454400 * US          # 2026-10-20 00:00Z
D21 = D20 + 86_400 * US        # 2026-10-21 00:00Z


def trades(coin, t0, t1, seed, rate=4.0, runs=(), px0=100.0, id0=1):
    """Poisson trades at `rate` a second; log walk sd 2e-5 a trade; runs: (t_start_us, seconds, total log move) planted"""
    rng = np.random.default_rng(seed); n = int(rate * (t1 - t0) / US)
    t = np.sort(rng.integers(t0, t1, n)); r = rng.normal(0, 2e-5, n)
    for ts, secs, mv in runs:
        m = (t >= ts) & (t < ts + secs * US); c = int(m.sum())
        if c:
            r[m] += mv / c
    px = px0 * np.exp(np.cumsum(r)); out = []
    vis = rng.integers(20_000, 150_000, n)
    for i in range(n):
        te = int(t[i]); te = te - te % 1000                               # exchange times are milliseconds
        ps = '%.6f' % px[i]; qs = '%.4f' % max(0.0001, rng.exponential(1.0))
        out.append(dict(coin=coin, id=id0 + i, t_ex_us=te, t_recv_us=te + 30_000, t_vis_us=te + int(vis[i]), px=float(ps), px_s=ps,
                        qty=float(qs), qty_s=qs, buyer_maker=bool(rng.random() < 0.5)))
    return out


def liqs(coin, t0, t1, seed, every_s=40.0, usd_mean=400.0, bursts=()):
    """background liquidations (both sides, small), plus bursts: (t_start_us, side 'SELL'|'BUY', [usd per 5 s step ...])"""
    rng = np.random.default_rng(seed); out = []
    n = int((t1 - t0) / US / every_s); ts = np.sort(rng.integers(t0, t1, n))
    for t in ts:
        out.append(_liq(coin, int(t), 'SELL' if rng.random() < 0.5 else 'BUY', float(rng.exponential(usd_mean)) + 1.0, rng))
    for t_start, side, prof in bursts:
        for i, usd in enumerate(prof):
            if usd > 0:
                out.append(_liq(coin, t_start + i * 5 * US + 1_200_000, side, float(usd), rng))
    out.sort(key=lambda r: r['t_recv_us'])
    return out


def _liq(coin, t_recv, side, usd, rng):
    p_s = '100.00'; q_s = '%.3f' % max(0.001, usd / 100.0); p = float(p_s); q = float(q_s); t_recv = t_recv - t_recv % 1000
    return dict(coin=coin, t_ex_us=t_recv - 25_000, t_recv_us=t_recv, t_vis_us=t_recv + int(rng.integers(20_000, 150_000)), side=side,
                p=p, ap=p, q=q, z=q, p_s=p_s, ap_s=p_s, q_s=q_s, z_s=q_s)


def a01_background(coin, t0, t1, seed, bursts=(), trades_rate=0.5, runs=()):
    """the A01/A02 planted day: small background liquidations (A01's bar stays at its 20,000 floor) plus bursts; trades optional"""
    out = {'liq': liqs(coin, t0, t1, seed, every_s=40.0, usd_mean=300.0, bursts=bursts)}
    if trades_rate:
        out['trade'] = trades(coin, t0, t1, seed + 1000, rate=trades_rate, runs=runs, id0=1 + (sum(map(ord, coin)) % 1000) * 10 ** 7)
    return out


def alive_trades(coin, t0, t1, seed, rate=0.5):
    """a thin trade flow so the coin is SEEN (A1 card rule 5: a trade stamped in [e - 60 s, e] received by e), else A1 is empty"""
    return trades(coin, t0, t1, seed, rate=rate, id0=1 + (sum(map(ord, coin)) % 1000) * 10 ** 7 + 5 * 10 ** 6)




def burst(peak, grow=(0.2, 0.5, 1.0, 1.0, 0.6), quiet_steps=0, tail=()):
    """a 5 s profile: a ramp to `peak` USD a step, then zeros for quiet_steps, then tail steps"""
    return [peak * g for g in grow] + [0.0] * quiet_steps + list(tail)


def deliver(engine, streams, t0, t1, tick_us=1_000_000, stall=None, after_tick=None, t_skip=None):
    """the live follower simulated: at every tick, rows with t_vis_us <= now are fed (in visible order) with watermark now - VIS_MAX_US.
    stall = (stream, t_from, t_to[, 'hold'|'wm']): 'hold' (default) the stream delivers nothing and its watermark stays put in
    [t_from, t_to), then catches up; 'wm' rows still arrive but the watermark stays put (the follower reports itself behind).
    t_skip: rows visible at or before t_skip were already fed (a restart continues after them)."""
    rows = {s: sorted(v, key=lambda r: (r['t_vis_us'], r.get('id', 0))) for s, v in streams.items()}
    ptr = {s: 0 for s in rows}
    if t_skip is not None:
        for s, rr in rows.items():
            while ptr[s] < len(rr) and rr[ptr[s]]['t_vis_us'] <= t_skip:
                ptr[s] += 1
    wm = {s: t0 for s in streams}; now = t0
    while now <= t1:
        for s, rr in rows.items():
            mode = (stall[3] if len(stall) > 3 else 'hold') if stall and stall[0] == s and stall[1] <= now < stall[2] else None
            if mode == 'hold':
                engine.feed(s, [], wm[s]); continue
            i = ptr[s]; j = i
            while j < len(rr) and rr[j]['t_vis_us'] <= now:
                j += 1
            if mode != 'wm':
                wm[s] = max(wm[s], now - VIS_MAX_US)
            engine.feed(s, rr[i:j], wm[s]); ptr[s] = j
        engine.advance(now)
        if after_tick:
            after_tick(now)
        now += tick_us
    return engine


def record_until(streams, t_until):
    """the record as written by t_until (rows visible by then)"""
    return record({s: [r for r in v if r['t_vis_us'] <= t_until] for s, v in streams.items()})


def record(streams):
    """the record (the feed's own rows) as the restart reads it"""
    out = []
    for s, rr in streams.items():
        for r in rr:
            x = dict(r); x['_stream'] = s; x['_key'] = r['t_ex_us'] if s == 'trade' else r['t_recv_us']; out.append(x)
    return out
