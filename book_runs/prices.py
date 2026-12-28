#!/usr/bin/env python3
"""The public prices behind the small experiments of the book: fetched from where they are published, kept on your computer, never in this repository.

usage: python3 book_runs/prices.py                 what is here, and what is missing
       python3 book_runs/prices.py get all         everything below, one after the other
       python3 book_runs/prices.py get shares      505 American companies, one line a day, February 2013 to February 2018 (30 MB)
       python3 book_runs/prices.py get bitcoin     Bitcoin, one line a minute, August 2017 to August 2025 (210 MB)
       python3 book_runs/prices.py get coins       the same for Ether, Solana and Zcash (400 MB)
       python3 book_runs/prices.py get seconds     Bitcoin, one line a second, January to August 2024 (720 MB)
       python3 book_runs/prices.py get quotes      Bitcoin's two best prices around 48 sharp falls, May 2023 to March 2024 (4 GB pass through your line, 300 MB stay)
       python3 book_runs/prices.py get all_coins   every coin that the exchange had in January 2022, two months of days for each (600 small files)
       python3 book_runs/prices.py get index       who came into the S&P 500 and who left it, since 1996 (0.4 MB)
why: book chapter 27: before a price is used, somebody says where it comes from, what it means and what is missing in it.
They lie in ~/book_prices, or in the folder that BOOK_PRICES names. Delete the folder when you are done.

shares   https://github.com/plotly/datasets, all_stocks_5yr.csv: the companies that were in the S&P 500 in February 2018. Whoever left the index before is not
         in it, prices are corrected for splits and not always for parts of a company that were split off (NO_FALLS below names the 22 nights where that matters).
index    https://github.com/fja05680/sp500, inputs/sp500_changes.csv: put together by hand by its author, and still corrected now and then.
coins    https://data.binance.vision, the exchange's own files, prices in USDT. Minutes in which the exchange was down are missing (chapter 31 counts them).
Whoever fetches them has agreed to what their owners ask for: book_runs/README.md, "Whose prices these are", and the cards in docs/ORIGIN.toml.
"""
import concurrent.futures
import contextlib
import csv
import datetime
import glob
import http.client
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import zlib

HOME = os.environ.get("BOOK_PRICES") or os.path.join(os.path.expanduser("~"), "book_prices")
MONTHS = os.path.join(HOME, "all_coins", "months.json")
SHARES = "https://raw.githubusercontent.com/plotly/datasets/master/all_stocks_5yr.csv"
COINS = ["https://data.binance.vision/data/spot/monthly/klines",
         "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/data/spot/monthly/klines"]      # the same files, when the first door is closed
TERMS = ("These files belong to the exchange Binance. Whoever fetches them has agreed to its terms: https://data.binance.vision/Binance_Vision-Terms_of_Use.pdf\n"
         "In short: study with them, show what you find free of charge with the name Binance Vision beside it, sell nothing that is made from them.")
FIRST = {"BTC": "2017-08", "ETH": "2017-08", "SOL": "2020-08", "ZEC": "2019-03"}
LAST = "2025-08"
SECONDS = [f"2024-{m:02d}" for m in range(1, 9)]
COLUMNS = {"open": 1, "high": 2, "low": 3, "close": 4, "traded": 5, "money": 7, "trades": 8, "bought_coins": 9, "bought": 10}     # traded: coins; money and bought: dollars
INDEX = "https://raw.githubusercontent.com/fja05680/sp500/master/inputs/sp500_changes.csv"
KINDS = ("shares", "bitcoin", "coins", "seconds", "quotes", "all_coins", "index")
QUOTES = ["https://data.binance.vision/data/futures/um/daily/bookTicker/BTCUSDT", "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/data/futures/um/daily/bookTicker/BTCUSDT"]
QUOTES_FROM, QUOTES_LAST = "2023-05-16", "2024-03"               # the exchange published this file for no other months
BEFORE, AFTER = 1800, 965                                        # the seconds around a fall that are kept
SHELF = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?"      # the list of all files of the exchange
THEN = "2022-01"
# dollars, euros and others under another name, and papers that only multiply the move of a coin
NO_COINS = {f"{x}USDT" for x in ("USDC BUSD TUSD USDP PAX DAI UST USTC SUSD USDS USDSB FDUSD EUR GBP AUD EURI AEUR PAXG BVND BIDR IDRT TRY RUB BRL NGN UAH XUSD USD1 USDE BFUSD").split()}
MULTIPLIED = re.compile(r"(?<!^J)(?<!^S)(UP|DOWN|BULL|BEAR)USDT$")          # and not the coins JUP and SUP
# nights that look like a crash in shares.csv and were none: the company had split a part off, or the line is broken. Every fall of more than 18 in 100 was looked through by hand.
NO_FALLS = {tuple(x.split()) for x in ("NI 2015-07-02, EBAY 2015-07-20, DISCK 2014-08-07, DISCA 2014-08-07, BAX 2015-07-01, CHD 2014-05-19, NWL 2017-09-14, BHGE 2017-07-05, "
                                      "YUM 2016-11-01, A 2014-11-03, MRO 2017-09-15, XRX 2017-01-03, DHR 2016-07-05, HPE 2017-04-03, HPE 2017-09-01, CAG 2016-11-10, "
                                      "ARNC 2016-11-01, IR 2013-12-02, VNO 2017-07-18, FLR 2017-09-15, MPC 2017-09-15, KLAC 2014-11-26").split(", ")}


# ---------- fetching ----------
def months(first, last=LAST):
    return [f"{y}-{m:02d}" for y in range(2017, 2026) for m in range(1, 13) if first <= f"{y}-{m:02d}" <= last]


def wanted(kind):
    """[(the file, the addresses to try)] of one kind."""
    if kind == "shares":
        return [(os.path.join(HOME, "shares.csv"), [SHARES])]
    if kind == "index":
        return [(os.path.join(HOME, "index_changes.csv"), [INDEX])]
    if kind == "quotes":
        return [(os.path.join(HOME, "quotes", f"BTC-{day}.npz"), [f"{door}/BTCUSDT-bookTicker-{day}.zip" for door in QUOTES], falls) for day, falls in days_with_falls().items()]
    if kind == "all_coins":
        if not os.path.isfile(MONTHS):
            return [(MONTHS, [])]
        with open(MONTHS, encoding="utf-8") as fh:
            files = [(coin, m) for coin, ms in coins_of(json.load(fh)).items() for m in {THEN, max(m for m in ms if m <= LAST)}]
        return [(os.path.join(HOME, "all_coins", f"{c}-{m}.zip"), [f"{door}/{c}/1d/{c}-1d-{m}.zip" for door in COINS]) for c, m in [*files, ("LUNAUSDT", "2022-05")]]
    if kind == "seconds":
        return [(os.path.join(HOME, "seconds", f"BTC-{m}.zip"), [f"{door}/BTCUSDT/1s/BTCUSDT-1s-{m}.zip" for door in COINS]) for m in SECONDS]
    coins = ["BTC"] if kind == "bitcoin" else ["ETH", "SOL", "ZEC"]
    return [(os.path.join(HOME, "minutes", f"{c}-{m}.zip"), [f"{door}/{c}USDT/1m/{c}USDT-1m-{m}.zip" for door in COINS]) for c in coins for m in months(FIRST[c])]


def ask(address, times=5):
    """Opens an address. When the line breaks, it is tried again after a short wait."""
    for n in range(times):
        try:
            return urllib.request.urlopen(address, timeout=60)
        except OSError as e:
            if isinstance(e, urllib.error.HTTPError) or n == times - 1:
                raise
            time.sleep(1 + 2 * n)


def shelf(where, pattern):
    """Everything that lies in one place of the exchange's shelf. It hands out a thousand names at a time."""
    names, after = [], ""
    while True:
        with ask(f"{SHELF}delimiter=/&prefix={urllib.parse.quote(where)}&marker={urllib.parse.quote(after)}") as answer:      # one coin has a Chinese name
            page = answer.read().decode()
        names += re.findall(pattern, page)
        after = "".join(re.findall(r"<NextMarker>([^<]+)", page))
        if not after:
            return names


def write_months():
    """Which coin has files for which months? Asked once, written down in months.json."""
    place = "data/spot/monthly/klines/"
    pairs = shelf(place, f"<Prefix>{place}([^/<]+USDT)/<")
    with concurrent.futures.ThreadPoolExecutor(16) as pool:
        found = dict(zip(pairs, pool.map(lambda c: sorted(shelf(f"{place}{c}/1d/", r"-1d-(\d{4}-\d{2})\.zip</Key>")), pairs)))
    os.makedirs(os.path.dirname(MONTHS), exist_ok=True)
    with open(MONTHS + ".part", "w", encoding="utf-8") as fh:
        json.dump(found, fh)
    os.replace(MONTHS + ".part", MONTHS)


def coins_of(months_, month=THEN):
    """The coins that were there in that month."""
    return {c: ms for c, ms in months_.items() if month in ms and c not in NO_COINS and not MULTIPLIED.search(c)}


def days_with_falls():
    """{day: [the second in which the minute of a sharp fall of Bitcoin begins]}, as far as there are quotes."""
    if not here("bitcoin"):
        return {}
    minute, close = minutes("BTC", "close", since=QUOTES_FROM[:7], until=QUOTES_LAST)
    out = {}
    for m in minute[sharp_falls(minute, close)]:
        if as_text(m // 1440) >= QUOTES_FROM:
            out.setdefault(as_text(m // 1440), []).append(int(m) * 60)
    return out


def cut(answer, path, falls):
    """One day of quotes is a gigabyte of text. It is read while it comes through the line, and only the lines around the falls are kept: time in thousandths of a second, bid, its size, ask, its size.
    On some days the exchange has written the lines in the wrong order (11 December 2023 begins with 00:06 and goes on with 19:34), so all of it is read, and what is kept is sorted."""
    import numpy as np
    head = answer.read(30)
    answer.read(int.from_bytes(head[26:28], "little") + int.from_bytes(head[28:30], "little"))        # the name of the file inside
    around = [(1000 * (f - BEFORE), 1000 * (f + AFTER)) for f in falls]
    beginnings = {b",%d" % k for start, end in around for k in range(start // 10**6, end // 10**6 + 1)}      # how a time begins that could be one of them: a quick look
    unpack, rest, kept = zlib.decompressobj(-15), b"", []
    while chunk := answer.read(1 << 20):
        text, _, rest = (rest + unpack.decompress(chunk)).rpartition(b"\n")
        if text.startswith(b"update_id"):                         # the names of the columns
            text = text.partition(b"\n")[2]
        if any(b in text for b in beginnings):
            rows = np.loadtxt(io.BytesIO(text), delimiter=",", usecols=(5, 1, 2, 3, 4), ndmin=2)
            kept.append(rows[np.any([(rows[:, 0] >= start) & (rows[:, 0] <= end) for start, end in around], axis=0)])
    rows = np.concatenate(kept)
    with open(path, "wb") as fh:
        np.savez_compressed(fh, rows=rows[np.argsort(rows[:, 0], kind="stable")])


def copy(answer, path):
    with open(path, "wb") as fh:
        while chunk := answer.read(1 << 20):
            fh.write(chunk)


def fetch(job):
    path, doors, *falls = job
    if os.path.isfile(path):
        return ""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    why = ""
    for door in doors * 2:
        try:
            with urllib.request.urlopen(door, timeout=120) as answer:
                cut(answer, path + ".part", *falls) if falls else copy(answer, path + ".part")
            os.replace(path + ".part", path)
            return ""
        except (OSError, http.client.HTTPException, zlib.error) as e:
            why = f"{os.path.basename(path)}: {e}"
    return why


def get(kind):
    if kind == "quotes" and not here("bitcoin"):
        sys.exit("The quotes are cut out around the falls of Bitcoin. First: python3 book_runs/prices.py get bitcoin")
    if kind not in ("shares", "index"):
        print(TERMS)
    if kind == "all_coins" and not os.path.isfile(MONTHS):
        write_months()
    jobs = wanted(kind)
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        wrong = [w for w in pool.map(fetch, jobs) if w]
    print(f"{kind}: {len(jobs) - len(wrong)} of {len(jobs)} files are in {HOME}" + "".join(f"\n  {w}" for w in wrong[:5]))
    return 1 if wrong else 0


def here(kind):
    return all(os.path.isfile(path) for path, *_ in wanted(kind))


def need(kind):
    if not here(kind):
        sys.exit(f"This experiment needs prices that are not here yet. First: python3 book_runs/prices.py get {kind}")


# ---------- the companies ----------
def share_lines():
    """Every line of the file as it is, as {column: text}: date, open, high, low, close, volume, Name."""
    need("shares")
    with open(os.path.join(HOME, "shares.csv"), encoding="utf-8", newline="") as fh:
        yield from csv.DictReader(fh)


def share_rows(*columns):
    """{company: [(day, number, number ...)]}, the oldest day first. A line in which one of the numbers is missing is left out."""
    out = {}
    for row in share_lines():
        cells = [row[c] for c in columns]
        if all(cells):
            out.setdefault(row["Name"], []).append((row["date"], *map(float, cells)))
    return {name: sorted(rows) for name, rows in out.items()}


def share_closes():
    """{company: [(day, closing price)]}"""
    return share_rows("close")


def average_day(shares):
    """(the days, the change of the average company on each of them in 100)"""
    import numpy as np
    changes = {}
    for rows in shares.values():
        for (_, before), (day, after) in zip(rows, rows[1:]):
            changes.setdefault(day, []).append(100 * (after / before - 1))
    days = sorted(changes)
    return days, np.array([np.mean(changes[d]) for d in days])


# ---------- the coins ----------
def table(path, columns):
    """The columns of one of the exchange's files, the time in milliseconds first. From 2025 on it is written in millionths of a second."""
    import numpy as np
    with zipfile.ZipFile(path) as z, z.open(z.namelist()[0]) as raw:
        rows = np.loadtxt(io.TextIOWrapper(raw), delimiter=",", usecols=(0, *columns), ndmin=2)
    rows[:, 0] = np.where(rows[:, 0] > 1e14, rows[:, 0] // 1000, rows[:, 0])
    return rows


def minutes(coin, *names, since="", until=LAST):
    """The minutes of a coin: [the minute since 1970, then each of the columns asked for, by the names in COLUMNS].
    The first time, the files are read once and kept as numbers, because reading them takes a minute."""
    import numpy as np
    need("bitcoin" if coin == "BTC" else "coins")
    ready = os.path.join(HOME, "ready")
    if not all(os.path.isfile(os.path.join(ready, f"{coin}_{name}.npy")) for name in ("minute", *COLUMNS)):
        os.makedirs(ready, exist_ok=True)
        paths = sorted(glob.glob(os.path.join(HOME, "minutes", f"{coin}-*.zip")))
        with concurrent.futures.ProcessPoolExecutor() as pool:
            whole = np.concatenate(list(pool.map(table, paths, [tuple(COLUMNS.values())] * len(paths))))
        for i, name in enumerate(COLUMNS, 1):
            np.save(os.path.join(ready, f"{coin}_{name}.npy"), whole[:, i])
        np.save(os.path.join(ready, f"{coin}_minute.npy"), (whole[:, 0] // 60000).astype(np.int64))      # last: when it is there, all are there
    minute = np.load(os.path.join(ready, f"{coin}_minute.npy"))
    low = np.searchsorted(minute, first_minute(since)) if since else 0
    high = np.searchsorted(minute, first_minute(next_month(until)))
    return [minute[low:high]] + [np.load(os.path.join(ready, f"{coin}_{name}.npy"))[low:high] for name in names]


def every_minute(coin, *names):
    """The columns of a coin with one number for every minute from 1 August 2017 to the end, nothing (nan) where the file has none: four coins side by side."""
    import numpy as np
    first, last = first_minute("2017-08"), first_minute(next_month(LAST))
    minute, *columns = minutes(coin, *names)
    out = np.full((len(names), last - first), np.nan)
    out[:, minute - first] = columns
    return out


def seconds(month):
    """One month of Bitcoin by the second: (the first second since 1970, last price, dollars traded, dollars bought, trades), one number for every second of the month.
    In a second that is missing in the file the price stays what it was, and the rest is nothing."""
    import numpy as np
    need("seconds")
    rows = table(os.path.join(HOME, "seconds", f"BTC-{month}.zip"), [COLUMNS[c] for c in ("close", "money", "bought", "trades")])
    second = (rows[:, 0] // 1000).astype(np.int64)
    at = second - second[0]
    out = np.zeros((4, at[-1] + 1))
    out[:, at] = rows[:, 1:].T
    there = np.zeros(at[-1] + 1, np.int64)
    there[at] = at
    out[0] = out[0][np.maximum.accumulate(there)]
    return (int(second[0]), *out)


def sharp_falls(minute, close, fall=0.8, hold=15):
    """The places at which the price lost `fall` in 100 or more within one minute. While one is watched, for the next `hold` minutes, no other is counted, and all minutes until one after that are there."""
    import numpy as np
    at = 1 + np.flatnonzero((100 * (close[1:] / close[:-1] - 1) <= -fall) & (np.diff(minute) == 1))
    at = at[at + hold + 1 < len(minute)]
    out, free = [], 0
    for i in at[minute[at + hold + 1] - minute[at] == hold + 1]:
        if minute[i] >= free:
            out.append(i)
            free = minute[i] + hold
    return np.array(out)


def all_coins():
    """{coin: (the last month with a file, the last price of January 2022, the last price of all, dollars traded in January 2022, in the last month)}, as far as August 2025."""
    need("all_coins")
    with open(MONTHS, encoding="utf-8") as fh:
        months_ = coins_of(json.load(fh))
    out = {}
    for coin, own in sorted(months_.items()):
        end = max(m for m in own if m <= LAST)
        first, last = (table(os.path.join(HOME, "all_coins", f"{coin}-{m}.zip"), (COLUMNS["close"], COLUMNS["money"])) for m in (THEN, end))
        out[coin.removesuffix("USDT")] = (end, first[-1, 1], last[-1, 1], first[:, 2].sum(), last[:, 2].sum())
    return out


def next_month(month):
    y, m = map(int, month.split("-"))
    return f"{y + m // 12}-{m % 12 + 1:02d}"


def first_minute(month):
    y, m = map(int, month.split("-"))
    return int(datetime.datetime(y, m, 1, tzinfo=datetime.timezone.utc).timestamp()) // 60


def daily(coin, since="", until=LAST, midnight=0):
    """(the days as numbers since 1970, the last price of each). midnight: how many hours after midnight in London the day ends."""
    import numpy as np
    minute, close = minutes(coin, "close", since=since, until=until)
    day = (minute - 60 * midnight) // 1440
    last = np.r_[np.flatnonzero(np.diff(day)), len(day) - 1]
    return day[last], close[last]


def bitcoin_days(until="2024-10"):
    """(the days as text, the change on each in 100): August 2017 to October 2024, the years that the book works with."""
    import numpy as np
    day, close = daily("BTC", until=until)
    return [as_text(d) for d in day[1:]], 100 * (close[1:] / close[:-1] - 1) if len(day) else np.array([])


def as_text(day):
    return (datetime.date(1970, 1, 1) + datetime.timedelta(int(day))).isoformat()


def main(words):
    if words[:1] == ["get"] and len(words) == 2 and words[1] in (*KINDS, "all"):
        return max(get(kind) for kind in (KINDS if words[1] == "all" else words[1:]))
    if words:
        sys.exit(__doc__)
    for kind in KINDS:
        jobs = wanted(kind)
        n = sum(os.path.isfile(path) for path, *_ in jobs)
        print(f"{kind:<8} {'all here' if n == len(jobs) else f'{n} of {len(jobs)} files: python3 book_runs/prices.py get {kind}'}")
    with contextlib.suppress(OSError):
        print(f"in {HOME}: {sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(HOME) for f in fs) / 1e6:,.0f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
