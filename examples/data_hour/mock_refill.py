#!/usr/bin/env python3
"""Fill the recorder's holes of the made-up day from a MADE-UP "daily download", with the lab's released refill, unchanged.

usage: <python with pyarrow> mock_refill.py <the refill's home> <record root> <new out folder> [<fault>]
why: book chapter 31
The real refill downloads Binance's published daily trade files the next morning. Here the web is planted, as the refill's own
scenario plants it (tests/equality_scenario_v1.py): a daily trades file for every coin with a raw-trade hole in the day's marks,
holding the missing ids at the price of the trades around them, with its CHECKSUM file. The refill's own run() reads the marks,
asks the planted web, checks the checksum and writes its parts and its report. No network, nothing else planted.
A fault (a drill, book chapter 31): not_published, the daily files are not out yet (every URL answers 404);
bad_checksum, each zip arrives with a checksum that does not match it.
Prints the report's line: rows filled, holes still open, holes that cannot be filled.
"""
import hashlib, io, json, os, sys, urllib.error, zipfile

if len(sys.argv) not in (4, 5) or (len(sys.argv) == 5 and sys.argv[4] not in ("not_published", "bad_checksum")):
    sys.exit(__doc__)
HOME, ROOT, OUT = (os.path.abspath(x) for x in sys.argv[1:4])
FAULT = sys.argv[4] if len(sys.argv) == 5 else None
if os.path.exists(OUT):
    sys.exit("refused: %s exists" % OUT)
sys.path.insert(0, os.path.join(HOME, "code"))
import run_vision_refill_v1 as V  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

DAY, ISO = "20260101", "2026-01-01"
TURL = "https://data.binance.vision/data/futures/um/daily/trades/%s/%s-trades-%s.zip"
TH = "id,price,qty,quote_qty,time,is_buyer_maker\n"


class Web(object):
    """the planted download site: a zip and its CHECKSUM per URL; anything else is 'not published' (HTTP 404)"""
    def __init__(self):
        self.files = {}

    def put(self, url, rows):
        b = io.BytesIO()
        with zipfile.ZipFile(b, "w") as z:
            z.writestr(zipfile.ZipInfo(url.rsplit("/", 1)[-1][:-4] + ".csv", date_time=(2026, 1, 2, 8, 0, 0)),
                       TH + "".join(",".join(map(str, r)) + "\n" for r in rows))
        self.files[url] = b.getvalue()
        good = hashlib.sha256(self.files[url]).hexdigest()
        self.files[url + ".CHECKSUM"] = (good if FAULT != "bad_checksum" else "0" * 64).encode() + b"  x.zip\n"

    def __call__(self, url):
        if url not in self.files or FAULT == "not_published":
            raise urllib.error.HTTPError(url, 404, "not published", None, None)
        return io.BytesIO(self.files[url])


def main():
    marks = os.path.join(ROOT, "marks", "marks_%s.tsv" % ISO)
    with open(marks) as f:
        holes = [l.split("\t") for l in f.read().splitlines()[1:]]
    holes = [(h[3], int(h[4]), int(h[5])) for h in holes if h[1] == "GAP" and h[2] == "trade"]
    t = pq.read_table(os.path.join(ROOT, "sealed", "day=" + DAY, "trade", "hour=00.parquet"), columns=["symbol", "t", "p_m", "p_e", "T"]).to_pylist()
    web = Web()
    rows_of = {}                                                   # one daily file per coin, holding every hole of it
    for sym, a, b in holes:
        near = min((r for r in t if r["symbol"] == sym), key=lambda r: abs(r["t"] - a))
        px = "%.*f" % (-near["p_e"], near["p_m"] * 10 ** near["p_e"])
        rows_of.setdefault(sym, []).extend((i, px, "0.100", 0, near["T"] + (i - near["t"]) * 10, "false") for i in range(a, b + 1))
    for sym, rows in rows_of.items():
        web.put(TURL % (sym, sym, ISO), sorted(rows))
    os.makedirs(OUT)
    logs = []
    rep = V.run(marks, DAY, os.path.join(OUT, "cache"), os.path.join(OUT, "refill"), opener=web, gate_wait=lambda log=None: 0,
                log=logs.append)
    with open(os.path.join(OUT, "RUN.txt"), "w") as f:
        f.write("\n".join(logs) + "\n")
    print(logs[-1].split(", report")[0] if logs else json.dumps(rep)[:300])
    if FAULT:                      # a drill: the refill must say what it could not fill, and still end
        return 0
    return 0 if rep["rows"] == sum(b - a + 1 for _, a, b in holes) else 1


if __name__ == "__main__":
    sys.exit(main())
