#!/usr/bin/env python3
"""One hour of data, from a made-up exchange to the first readings, through four of the lab's own released programs.

usage: python3 examples/data_hour/example.py <new folder> [--fault outage|silent_coin|not_published|bad_checksum]
why: book chapters 27 to 33
  0. market     an hour of a made-up market (tools/simulator.py): what the exchange will play
  1. record     the lab's recorder listens to a made-up exchange from 00:00 to 01:05, three coins, and seals the hour. Planted: a message sent
                twice, a price spike, a hole the recorder can fill itself, and one it cannot
  2. refill     the lab's refill fills that hole from a made-up "daily file" of the exchange
  3. day files  the lab's program for the day turns the sealed hour into one file per coin and kind
  4. price      the lab's price program makes the price of every three seconds
  5. can build  can_build.py says which readings these files are enough for, and why not the rest
--fault adds one more thing that goes wrong. The answer is written beside the folder, <new folder>.answer.json, never inside it: whoever
looks for the fault does not find it there.
Every step leaves its files in <new folder>. The released programs run as they are. One of them, the price program, asks a table which days
it may read; the lab's table stays at home, so step 4 works with a copy of the program that gets a table with this one day.
Needs git, bash, and a Python with pyarrow, pandas and numpy (pip install pyarrow pandas numpy). No network, no account, no real price.
"""
import csv
import gzip
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(os.path.dirname(HERE))
HOME = {tool: os.path.join(LAB, "released", *where.split("/")) for tool, where in (
    ("recorder", "Live/feed"), ("refill", "Live/feed_refill"), ("day files", "Daily_Build/feed_day"), ("price", "Metric_Production/price"))}
DAY, ISO = "20260101", "2026-01-01"
WORLD = ["--planted", "1", "--effect", "20", "--first-seed", "4", "--subjects", "BTC,ETH,SOL,HYPE,ZEC"]      # market A of examples/four_markets
ANSWERS = {
    "outage": "00:50:00 to 00:56:00 nothing arrived on any stream for any coin; the recorder marked GAP on every coin's aggregated and raw "
              "trades and bars, and RESYNC on every order book; the refill fills the raw trades only; the aggregated trades and the bars of "
              "those minutes stay open",
    "silent_coin": "00:50:00 to 01:00:00 SOLUSDT alone sent nothing; GAP on its aggregated and raw trades and bars, RESYNC on its book; the "
                   "refill fills its raw trades only; the other coins are whole",
    "not_published": "the daily files were not published yet (404): the refill filled nothing; the 2 raw trades of ETHUSDT stay open until "
                     "the files appear",
    "bad_checksum": "the daily file's checksum did not match: the refill must refuse it and fill nothing; the 2 raw trades of ETHUSDT stay "
                    "open; download again later",
}


def stop(why):
    sys.exit("example: " + why)


def find_python():
    for p in (os.environ.get("LAB_PYTHON"), sys.executable, shutil.which("python3.11")):
        if p and os.path.exists(p) and subprocess.run([p, "-c", "import pyarrow, pandas, numpy"], capture_output=True).returncode == 0:
            return p
    stop("no Python with pyarrow, pandas and numpy here: pip install pyarrow pandas numpy")


def step(n, name, command, show, may_stop=False):
    began = time.time()
    r = subprocess.run(command, capture_output=True, text=True, env=dict(os.environ, ARROW_DEFAULT_MEMORY_POOL="system", PYTHONDONTWRITEBYTECODE="1"))
    lines = [line for line in (r.stdout + r.stderr).splitlines() if line.strip()]
    print(f"{n}. {name:<10} {time.time() - began:5.1f} s  {'done' if r.returncode == 0 else 'STOPPED (exit %d)' % r.returncode}", flush=True)
    for line in ([x for x in lines if any(word in x for word in show)] or lines[-4:]) if r.returncode == 0 else lines[-6:]:
        print("     " + line[:200], flush=True)
    if r.returncode and may_stop:
        print("     (a drill: this program stopped, as it should when its input is wrong; the rest goes on without it)")
    elif r.returncode:
        stop(f"step {n} did not work")


def settings(path, **keys):
    with open(path, "w") as f:
        f.write("".join(f"{k}={v}\n" for k, v in keys.items()))
    return path


def market(out):
    """The hour 00:00 to 01:00 of the made-up market: for each coin the price at both ends and the lowest one in between."""
    run = os.path.join(out, "0_market")
    r = subprocess.run([sys.executable, "-B", os.path.join(LAB, "tools", "simulator.py"), "setup", run, "--worlds", "1", "--keys", os.path.join(out, "0_market_keys"),
                        "--question", "docs/simulator/QUESTION_FORECAST.md"] + WORLD, capture_output=True, text=True)
    if r.returncode:
        stop("the market was not made: " + (r.stdout + r.stderr)[-1500:])
    seen = {}
    with open(os.path.join(run, "w01", "project", "data", "tables", "prices_2026-01.csv"), newline="") as f:
        for row in csv.DictReader(f):
            seen[(row["time"], row["coin"])] = (float(row["price"]), float(row["low"]))
    hour = {c + "USDT": {"open": seen[(ISO + "T00:00:00", c)][0], "close": seen[(ISO + "T01:00:00", c)][0], "low": seen[(ISO + "T01:00:00", c)][1]}
            for c in ("BTC", "ETH", "SOL")}
    path = os.path.join(run, "HOUR.json")
    with open(path, "w") as f:
        json.dump(hour, f, indent=1, sort_keys=True)
    print("0. market     an hour of a made-up market: " + "; ".join(f"{s} {v['open']:.2f} to {v['close']:.2f}" for s, v in sorted(hour.items())), flush=True)
    return path, hour


def compare(day_files, hour):
    """Does the recording say what the market did? First, last and lowest trade of every coin."""
    said = []
    for symbol, want in sorted(hour.items()):
        with gzip.open(os.path.join(day_files, "binance-futures", f"trades_{symbol}_{ISO}.csv.gz"), "rt", newline="") as f:
            prices = [float(r["price"]) for r in sorted(csv.DictReader(f), key=lambda r: (int(r["timestamp"]), int(r["id"])))]
        same = (prices[0], prices[-1], min(prices)) == (want["open"], want["close"], want["low"])
        said.append(f"{symbol} {'the same' if same else 'DIFFERENT'}")
    print("   the recorded hour beside the market itself (first, last and lowest price): " + "; ".join(said), flush=True)


def price_program(work):
    """A copy of the lab's price program that may read this one day. The table is pinned by its check sum, so the copy gets the new sum too."""
    home = os.path.join(work, "price_program")
    shutil.copytree(HOME["price"], home)
    lab_code = os.path.join(home, "tree", "team", "LAB3", "code", "lab")
    with open(os.path.join(lab_code, "periods_v5.py"), encoding="utf-8") as f:
        code = f.read()
    table = "period_id\tstart_utc\tend_utc\tstatus\nEXAMPLE\t2026-01-01T00:00\t2026-01-02T00:00\tOPEN\n"
    folder = os.path.join(home, "tree", "team", "BED", "scripts", "bench", "config")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "ALLOWED_PERIODS_V5.tsv"), "w") as f:
        f.write(table)
    code, n = re.subn(r"(PINS_V5 = \{'periods_file': ')[0-9a-f]{16}'", lambda m: m.group(1) + hashlib.sha256(table.encode()).hexdigest()[:16] + "'", code)
    if n != 1:
        stop("the price program pins its table in another way now: look at price_program()")
    with open(os.path.join(lab_code, "periods_v5.py"), "w", encoding="utf-8") as f:
        f.write(code)
    with open(os.path.join(home, "price.sh"), encoding="utf-8") as f:
        keys = re.search(r'^KEYS="([^"]*)"', f.read(), re.M).group(1).split()
    return home, next(k for k in keys if k.endswith("_ROOT"))              # the setting that names the folder of the day files


def main(out, fault):
    out = os.path.abspath(out)
    if os.path.exists(out):
        stop(f"{out} is there already: name a new folder")
    py = find_python()
    os.makedirs(out)
    if fault:
        with open(out + ".answer.json", "w") as f:
            json.dump({"fault": fault, "answer": ANSWERS[fault]}, f, indent=1)
    path, hour = market(out)
    record = os.path.join(out, "1_record")
    step(1, "record", [py, "-B", os.path.join(HERE, "mock_exchange.py"), HOME["recorder"], record, "--market", path] + ([fault] if fault in ("outage", "silent_coin") else []),
         ("recorded a MADE-UP exchange",))
    root = os.path.join(record, "recorder_root")
    late = fault in ("not_published", "bad_checksum")
    step(2, "refill", [py, "-B", os.path.join(HERE, "mock_refill.py"), HOME["refill"], root, os.path.join(out, "2_refill")] + ([fault] if late else []), ("REFILL",), late)
    work, day_files, prices = os.path.join(out, "work"), os.path.join(out, "3_day_files"), os.path.join(out, "4_price")
    for d in ("rosters", "fu", "tu", "day_work", "tmp", "day_runs", "price_disk", "price_state", "price_runs"):
        os.makedirs(os.path.join(work, d))
    os.makedirs(prices)
    shutil.copy(os.path.join(HERE, "ROSTER_20251229.csv"), os.path.join(work, "rosters"))
    at = {d: os.path.join(work, d) for d in os.listdir(work)}
    never = os.path.join(work, "no_program_may_open_this")
    s = settings(os.path.join(work, "day_files.env"), PYTHON=py, FEED=root, FU=at["fu"], TU=at["tu"], WORK=at["day_work"], ROSTERS=at["rosters"], TMP=at["tmp"],
                 OUT=at["day_runs"], FORBID=never, QUIET="")
    step(3, "day files", ["bash", os.path.join(HOME["day files"], "feed_day.sh"), "partday", s, DAY, "01", day_files], ("UNITS", "DAY FILES", "ISOLATION"))
    compare(day_files, hour)
    home, day_files_key = price_program(work)
    s = settings(os.path.join(work, "price.env"), PYTHON=py, LAB_DAYS=prices, ROSTER_DIR=at["rosters"], LAB_WD=at["price_disk"], STATE=at["price_state"],
                 OUT=at["price_runs"], FORBID=never, QUIET="", RSS_MB=16000, RELIEF_GIB=3.6, **{day_files_key: day_files})
    step(4, "price", ["bash", os.path.join(home, "price.sh"), "run", s, DAY, "publish"], ("COMPLETE", "PRICE rows", "ISOLATION"))
    step(5, "can build", [py, "-B", os.path.join(HERE, "can_build.py"), os.path.join(HERE, "NEEDS.tsv"), day_files, DAY, "--out", os.path.join(out, "5_CAN_BUILD.tsv")],
         ("CAN BUILD  ", "CAN BUILD:"))
    print(f"ALL DONE: every step's files are in {out}" + (f"; what went wrong stands in {out}.answer.json" if fault else ""))


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 1 and not a[0].startswith("-"):
        main(a[0], None)
    elif len(a) == 3 and a[1] == "--fault" and a[2] in ANSWERS:
        main(a[0], a[2])
    else:
        sys.exit(__doc__)
