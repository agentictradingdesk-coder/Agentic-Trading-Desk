#!/usr/bin/env python3
"""A MADE-UP exchange hour, recorded by the lab's released recorder, unchanged.

usage: <python with pyarrow> mock_exchange.py <the recorder's home> <new folder> [<fault>] [--market <file>]
why: book chapter 28
The recorder's home (released/Live/feed) ships its own fake exchange: a websocket server on 127.0.0.1 and a planted REST answer,
and a planted clock (tests/fa/equality_scenario_v1.py, binance_fake_ws_v1.py). This program borrows that machinery and
plays its own script through it: three made-up coins (BTCUSDT, ETHUSDT, SOLUSDT, made-up prices) from 00:00 to 01:05 of
1 January 2026, a frame on every stream every 30 seconds, a closed one-minute bar every minute, open interest from the
planted REST answer, the order book's changes and its snapshots, and before it the Hyperliquid side (mock_hl.py, the
Hyperliquid recorder, into the same record root). The recorder's own entry, main(['record', ...]), runs against it, in this process, with no network.
Nothing in it was ever measured.
Planted on purpose, so the later steps have something to show:
  00:20:00  an aggregated trade sent twice on the same connection     (the recorder keeps one)
  00:31:00  SOLUSDT jumps 4% for one 30 s step and comes back            (a spike in the trades and the bars)
  00:40:00  BTCUSDT aggregated trades skip 3 ids                        (the recorder asks the REST answer and marks FILLED)
  00:45:00  ETHUSDT raw trades skip 2 ids                                (no REST for raw trades: a GAP mark)
A fault (a drill, book chapters 28 and 31) adds one more thing that goes wrong:
  outage       00:50:00 to 00:56:00 nothing arrives on any stream; the exchange goes on trading (its ids go on), so
               every coin comes back with skipped ids, and no REST answer is planted for them
  silent_coin  00:50:00 to 01:00:00 SOLUSDT alone sends nothing; it comes back with skipped ids
At 01:05 the recorder seals hour 00 (H end + 60 s + seal_grace_s 60 s), then stops.
Writes <new folder>/recorder_root (the record root: live, sealed, marks, health, state) and RUN.txt (the recorder's output).
--market <file>: the hour of a made-up market instead ({"BTCUSDT": {"open", "close", "low"}, ...}: world A of examples/four_markets, so
that the market recorded here is the market studied there): each coin's recorded trades open at its open, end at its close (the
hour's last trade, 00:59:29.95) and touch its low exactly once; prices to 4 decimals.
Same seed, same frames; exit 0 when the recorder ended with rc 0 and hour 00 has its SEALED marker.
"""
import calendar, json, os, random, shutil, subprocess, sys, tempfile

ARGS = sys.argv[1:]
MARKET = None
if "--market" in ARGS:
    i = ARGS.index("--market")
    with open(ARGS[i + 1]) as f:
        MARKET = json.load(f)
    ARGS = ARGS[:i] + ARGS[i + 2:]
if len(ARGS) not in (2, 3) or (len(ARGS) == 3 and ARGS[2] not in ("outage", "silent_coin")):
    sys.exit(__doc__)
HOME, OUT = os.path.abspath(ARGS[0]), os.path.abspath(ARGS[1])
FAULT = ARGS[2] if len(ARGS) == 3 else None
if os.path.exists(OUT):
    sys.exit("refused: %s exists" % OUT)
HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.join(HOME, "tests", "fa")
sys.argv = [os.path.join(TESTS, "equality_scenario_v1.py"), os.path.join(HOME, "code"), OUT + ".unused"]
sys.path.insert(0, TESTS)
import equality_scenario_v1 as SC  # noqa: E402  (its import plants the clock and loads the recorder from <home>/code)

DAY = (2026, 1, 1)
SC.W0_NS = calendar.timegm(DAY + (0, 0, 0)) * 10**9
SC.at(0)
COINS = {"BTCUSDT": (50000.0, 1, 3), "ETHUSDT": (3000.0, 2, 3), "SOLUSDT": (150.0, 3, 2)}   # start price, price decimals, qty decimals
if MARKET:      # the made-up market of examples/four_markets (world A): this hour opens at its 00:00 price, closes at its 01:00 price
    COINS = {s: (MARKET[s]["open"], 4, 3) for s in COINS}
STEPS = 119     # the trades of hour 00 the day files hold, one every 30 s: t = 30, 60, ..., 3570 (stamped 50 ms earlier)


def market_path(sym, rng):
    """The hour's trade prices for one coin of the market: a random walk tied to the market's open (the first trade the
    record holds, stamped 00:00:29.95) and close (the hour's last trade, 00:59:29.95), scaled so that its lowest trade is the
    market's low of the hour, exactly."""
    import math
    m = MARKET[sym]
    w = [0.0]
    for _ in range(STEPS - 1):
        w.append(w[-1] + rng.gauss(0, 1))
    b = [w[k] - k / (STEPS - 1) * w[-1] for k in range(STEPS)]                 # 0 at both ends
    line = [m["open"] * (m["close"] / m["open"]) ** (k / (STEPS - 1)) for k in range(STEPS)]
    path = lambda c: [line[k] * math.exp(c * b[k]) for k in range(STEPS)]
    if m["low"] < min(m["open"], m["close"]) and min(b) < 0:
        lo, hi = 0.0, 1.0
        while min(path(hi)) > m["low"]:
            hi *= 2
        for _ in range(100):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if min(path(mid)) > m["low"] else (lo, mid)
        p = path(hi)
    else:
        p = path(0.0)
    k = min(range(STEPS), key=lambda i: p[i])
    if m["low"] < min(m["open"], m["close"]):
        p[k] = m["low"]
    p[0], p[-1] = m["open"], m["close"]
    return p


END_S = 3600 + 60 + 60 + 30           # past hour 00's ready time: H end + 60 s + seal_grace_s


def fmt(x, d):
    return "%.*f" % (d, x)


def kline(sym, t_open_s, o, h, lo, c, d):
    t = SC.W0_NS // 10**6 + int(t_open_s * 1000)
    k = {"t": t, "T": t + 59999, "s": sym, "i": "1m", "f": 100, "L": 200, "o": fmt(o, d), "c": fmt(c, d), "h": fmt(h, d),
         "l": fmt(lo, d), "v": "12.500", "n": 101, "x": True, "q": "850000.00", "V": "6.000", "Q": "408000.00", "B": "0"}
    return SC.env(sym.lower() + "@kline_1m", {"e": "kline", "E": SC.ms(), "s": sym, "k": k})


DEPTH_U = {}                                                  # the last diff-book update id of each coin (its chain)
_REST = SC.rest_answer


def rest_answer(path):
    """the planted REST answer, plus the order book snapshot (the recorder asks for one at start + 300 s and on a broken chain)"""
    if path.startswith("/fapi/v1/depth?"):
        sym = dict(x.split("=", 1) for x in path.split("?", 1)[1].split("&"))["symbol"]
        p, d = PX[sym], COINS[sym][1]
        w0 = SC.W0_NS // 10**6                                       # the start's snapshot stays inside the day: its clock
        # runs a few ms before 00:00, and a snapshot stamped 23:59:59.96 of the day before was sealed into no hour of the
        # day, so the day's book of BTCUSDT had no snapshot and was refused (found by Baker's control drill, 4 Dec 2026);
        # its lastUpdateId lies inside the next update's U..u, as Binance's rule for the first applied update asks
        bids = [fmt(p - 10 ** -d * k, d) for k in range(1, 6)]; asks = [fmt(p + 10 ** -d * k, d) for k in range(1, 6)]
        LEVELS.setdefault(sym, set()).update([("b", x) for x in bids] + [("a", x) for x in asks])
        return 200, {}, SC.j({"lastUpdateId": DEPTH_U[sym] + 1, "E": max(SC.ms(), w0), "T": max(SC.ms(-0.01), w0),
                              "bids": [[x, "1.000"] for x in bids], "asks": [[x, "1.000"] for x in asks]})
    return _REST(path)


SC.rest_answer = rest_answer
PX = {}
LEVELS = {}       # the levels a book of each coin may hold now: every update removes the ones it does not set again, so the
                  # made-up book follows the price and never crosses (before, old levels stayed and the book crossed)


def depth(sym, p, d):
    u0 = DEPTH_U[sym]; DEPTH_U[sym] = u0 + 3
    w0 = SC.W0_NS // 10**6                                           # inside the day and after the start snapshot (rest_answer)
    bid, ask = fmt(p - 10 ** -d, d), fmt(p + 10 ** -d, d)
    old = LEVELS.get(sym, set()) - {("b", bid), ("a", ask)}
    LEVELS[sym] = {("b", bid), ("a", ask)}
    return SC.env(sym.lower() + "@depth@100ms", {"e": "depthUpdate", "E": max(SC.ms(), w0 + 1), "T": max(SC.ms(-0.01), w0 + 1), "s": sym, "U": u0 + 1,
                                                  "u": u0 + 3, "pu": u0,
                                                  "b": [[bid, "1.500"]] + [[x, "0"] for sd, x in sorted(old) if sd == "b"],
                                                  "a": [[ask, "1.250"]] + [[x, "0"] for sd, x in sorted(old) if sd == "a"]})


def drive(ws, root):
    G, rng = SC.GATES, random.Random(20260101)
    px = PX; px.update({s: v[0] for s, v in COINS.items()})
    paths = {s: market_path(s, random.Random("%s-%s" % (20260101, s))) for s in COINS} if MARKET else {}
    DEPTH_U.update({s: 700000 * (i + 1) for i, s in enumerate(COINS)})
    agg_id = {s: 10000 * (i + 1) for i, s in enumerate(COINS)}
    trd_id = {s: 50000 * (i + 1) for i, s in enumerate(COINS)}
    bar = {s: [px[s]] * 4 for s in COINS}                     # o, h, l, c of the minute being built
    book_u = 1000
    SC.start(ws)
    G["lane"].step(); SC.writers_drained()
    t = 0
    while t <= END_S:
        if t:
            SC.at(t); SC.refresh(ws)
        down = set(COINS) if FAULT == "outage" and 50 * 60 <= t < 56 * 60 else (
            {"SOLUSDT"} if FAULT == "silent_coin" and 50 * 60 <= t < 60 * 60 else set())      # the drill: nothing arrives
        if t and t % 60 == 0 and t <= 3600 + 60 and set(COINS) - down:      # the bar of the minute that just ended
            SC.send(ws, "KL1", [kline(s, t - 60, *bar[s], COINS[s][1]) for s in COINS if s not in down])
            bar = {s: [px[s]] * 4 for s in COINS}
        aggs, trds, books, marks, deps = [], [], [], [], []
        for s, (_, d, qd) in COINS.items():
            step_ = rng.gauss(0, 0.0006)
            if paths and t // 30 <= STEPS:                                            # the market's own hour: the trades the
                px[s] = paths[s][max(0, t // 30 - 1)]                                 # record holds, 00:00:30 to 00:59:30
            else:
                px[s] *= 1 + step_
            p = px[s] * (1.04 if s == "SOLUSDT" and t == 31 * 60 else 1.0)            # the planted spike: one step only
            o, h, lo, _ = bar[s]; bar[s] = [o, max(h, p), min(lo, p), p]
            if s == "BTCUSDT" and t == 40 * 60:                                       # the planted aggregated-trade gap: 3 ids
                skipped = [agg_id[s] + k for k in (1, 2, 3)]
                SC.PLANT["/fapi/v1/aggTrades?symbol=BTCUSDT&fromId=%d" % skipped[0]] = [
                    (200, {}, SC.j([{"a": a, "p": fmt(p, d), "q": "0.010", "f": a * 3, "l": a * 3 + 2, "T": SC.ms(-1), "m": True} for a in skipped]))]
                agg_id[s] += 3
            if s == "ETHUSDT" and t == 45 * 60:                                       # the planted raw-trade gap: 2 ids, GAP only
                trd_id[s] += 2
            agg_id[s] += 1; trd_id[s] += 1; book_u += 1
            q = fmt(rng.uniform(0.01, 2.0), qd)
            if s in down:                                                             # traded, never sent
                depth(s, p, d)                                                        # the book changed too: its chain jumps
                continue
            aggs.append(SC.agg(s, agg_id[s], fmt(p, d), q, m=rng.random() < 0.5))
            trds.append(SC.trd(s, trd_id[s], fmt(p, d), q, m=rng.random() < 0.5))
            tick = 10 ** -d
            books.append(SC.book(s, book_u, fmt(p - tick, d), fmt(p + tick, d)))
            marks.append(SC.mark(s, fmt(p, 8)))
            deps.append(depth(s, p, d))
        if t <= 3600 + 60 and aggs:
            SC.pair(ws, "AGG1", aggs)
            if t == 20 * 60:
                SC.send(ws, "AGG1A", [aggs[0]])                                        # the planted duplicate, same connection
            SC.pair(ws, "TRD1", trds)
            SC.send(ws, "BOOK1", books)
            SC.send(ws, "MARK1", marks)
            SC.send(ws, "DEP1", deps)
        if t == 25 * 60:
            SC.pair(ws, "FORCE", [SC.force("ETHUSDT", "SELL", fmt(px["ETHUSDT"] * 0.998, 2), "1.500")])
        G["lane"].step(); SC.writers_drained()
        G["main"].step()
        if t % 60 == 0:
            G["pulse"].step()
        SC.seal_child_done()
        t += 30
    SC.at(END_S + 30); SC.refresh(ws); G["main"].step(); SC.seal_child_done()
    SC.at(END_S + 40); SC.stop_held(ws)
    SC.at(END_S + 60); SC.finish(ws)


def main():
    signed, formats, seen, bad = SC.origin()
    if bad:
        sys.exit("refused: the recorder's code is not from %s: %s" % (HOME, "; ".join(bad)))
    os.environ["PYTHONPATH"] = SC.CHILD_CLOCK + (os.pathsep + os.environ["PYTHONPATH"] if os.environ.get("PYTHONPATH") else "")
    tmp = tempfile.mkdtemp(prefix=".mock_exchange_", dir=os.path.dirname(OUT))   # beside OUT, removed at the end
    A = os.path.join(tmp, "A")
    try:
        hl = subprocess.run([sys.executable, "-B", os.path.join(HERE, "mock_hl.py"), HOME, A], capture_output=True, text=True)
        print(hl.stdout.strip().replace(tmp, "<run folder>"))
        if hl.returncode:
            sys.exit("the Hyperliquid side failed: %s" % (hl.stdout + hl.stderr)[-1500:])
        os.makedirs(os.path.join(A, "state"), exist_ok=True)
        with open(os.path.join(A, "state", "last_ids.json"), "w") as f:
            json.dump({"aggTrade": {s: [10000 * (i + 1), SC.ms(-30)] for i, s in enumerate(COINS)},
                       "trade": {s: [50000 * (i + 1), SC.ms(-30)] for i, s in enumerate(COINS)}}, f, sort_keys=True)
        ws = SC.server()
        st = os.path.join(tmp, "settings.json")
        SC.settings(st, A, ws.base, symbols=sorted(COINS), run_s=END_S + 60, silent_s=100000,
                    ws_streams=["aggTrade", "trade", "forceOrder", "bookTicker", "depth", "markPrice", "kline1m"])
        SC.NAMES = SC.NAMES + ("DEP1",)
        rc, fail = SC.run("record", ["record", "--settings", st, "--fill-ceil", "1800"], ws, drive, A)
        os.makedirs(OUT)
        shutil.copytree(A, os.path.join(OUT, "recorder_root"))
        with open(os.path.join(OUT, "RUN.txt"), "w") as f:
            f.write("\n".join(SC.LOG).replace(tmp, "<TMP>") + "\n")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    hour = "%04d%02d%02d00" % DAY
    sealed = os.path.exists(os.path.join(OUT, "recorder_root", "sealed", "day=" + hour[:8], "SEALED_%s.ok" % hour))
    print("recorded a MADE-UP exchange (%s, 00:00 to 01:05) into %s: rc %s%s; hour 00 %s"
          % ("-".join("%02d" % x for x in DAY), OUT, rc, "" if not fail else " DRIVER " + "; ".join(fail), "SEALED" if sealed else "NOT SEALED"))
    return 0 if rc == 0 and not fail and sealed else 1


if __name__ == "__main__":
    sys.exit(main())
