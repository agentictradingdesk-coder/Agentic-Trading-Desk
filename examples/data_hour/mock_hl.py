#!/usr/bin/env python3
"""The MADE-UP Hyperliquid side of the mock exchange, recorded by the lab's released recorder of that exchange, unchanged.

usage: <python with pyarrow> mock_hl.py <the recorder's home> <record root>
why: book chapter 28
Borrows the recorder's own fake Hyperliquid server and planted clock (tests/hl/equality_scenario_v1.py, hl_fake_ws_v1.py) and
plays its own script: BTC, ETH and SOL from 00:00 to 01:00:30 of 1 January 2026, a trade, the asset context (mark, funding, open
interest) and the book of each coin every 30 seconds, made-up prices from a fixed seed. Writes into <record root>/live, where the
Binance recorder's hourly seal (mock_exchange.py, run after this) seals it with the rest. Exit 0 when the recorder ended with rc 0.
"""
import calendar, json, os, random, sys, tempfile

if len(sys.argv) != 3:
    sys.exit(__doc__)
HOME, ROOT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
TESTS = os.path.join(HOME, "tests", "hl")
sys.argv = [os.path.join(TESTS, "equality_scenario_v1.py"), os.path.join(HOME, "code"), ROOT + ".unused"]
sys.path.insert(0, TESTS)
import equality_scenario_v1 as SC  # noqa: E402  (its import plants the clock and loads the recorder from <home>/code)

SC.W0_NS = calendar.timegm((2026, 1, 1, 0, 0, 0)) * 10**9
SC.at(0)
COINS = {"BTC": (50000.0, 1), "ETH": (3000.0, 2), "SOL": (150.0, 3)}
END_S = 3600 + 30


def drive(ws, root):
    rng = random.Random(20260102)
    px = {c: v[0] for c, v in COINS.items()}
    tid = 1000
    ws.wait_conn(0, 3 * len(COINS))          # its subscriptions: 3 a coin
    SC.STEPS.step()
    t = 0
    while t <= END_S:
        SC.at(t)
        frames = []
        for c, (_, d) in COINS.items():
            px[c] *= 1 + rng.gauss(0, 0.0006)
            p, tick = "%.*f" % (d, px[c]), 10 ** -d
            tid += 1
            frames.append(SC.trades(SC.trade(c, tid, SC.ms(t + 0.1), px=p, sz="%.3f" % rng.uniform(0.01, 2), side=rng.choice("AB"))))
            frames.append(SC.ctx(c, mark=p, midPx=p, oraclePx=p, impactPxs=["%.*f" % (d, px[c] - tick), "%.*f" % (d, px[c] + tick)],
                                 openInterest="%.3f" % (10000 + t / 10), funding="0.0000125"))
            frames.append(SC.book(c, SC.ms(t + 0.2), bids=(("%.*f" % (d, px[c] - tick), "1.5", 3),), asks=(("%.*f" % (d, px[c] + tick), "1.2", 2),)))
        SC.group(ws, 0, frames)
        SC.STEPS.step()
        t += 30
    SC.at(END_S + 30); SC.STEPS.step()


def main():
    signed, seen, bad = SC.origin()
    if bad:
        sys.exit("refused: the Hyperliquid recorder's code is not from %s: %s" % (HOME, "; ".join(bad)))
    st = os.path.join(tempfile.mkdtemp(prefix="mock_hl_"), "settings.json")
    SC.settings(st, ROOT, ["BTCUSDT", "ETHUSDT", "SOLUSDT"])
    SC.META[:] = [{"universe": [{"name": c} for c in COINS]}]
    keep = os.path.join(os.path.dirname(st), "keep.csv")
    with open(keep, "w") as f:
        f.write("symbol\n")                                      # no coins kept beyond the three
    rc, fail = SC.run("record", ["--settings", st, "--keep", keep, "--run-s", str(END_S + 30)], drive, ROOT)
    os.makedirs(ROOT, exist_ok=True)
    with open(os.path.join(ROOT, "RUN_HL.txt"), "w") as f:
        f.write("\n".join(SC.LOG) + "\n")
    print("recorded the MADE-UP Hyperliquid side (BTC, ETH, SOL; 2026-01-01 00:00 to 01:00) into %s: rc %s%s"
          % (ROOT, rc, "" if not fail else " DRIVER " + "; ".join(fail)))
    return 0 if rc == 0 and not fail else 1


if __name__ == "__main__":
    sys.exit(main())
