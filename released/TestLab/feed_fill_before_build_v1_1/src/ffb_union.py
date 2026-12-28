"""union: the day files of a finished late day by the nightly's own programs, then the receipts (FEEDDAY_V3.job.sh lines 57 to 82)."""
import os
import shutil
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import ffb_store as store
import numpy as np
import pyarrow.parquet as pq
from ffb_late import COUNTS, ESTIMATE, LAGS
from ffb_store import Failed, Refused

KEYS = ("NIGHTLY_TOOLS", "HOME_CODE", "ROSTER", "PYTHON")
BOOK_GROUPS = 4
REFUSED_BY_BOOK = 2         # feedbook_v3 refused and wrote nothing: the nightly hands the group to feedbook_v2
QUOTE_LETTERS = 4           # the nightly cuts the quote off as the last four letters of a symbol
DAY_FILES = "binance-futures"
KINDS = {"trades": ("trade",), "book_ticker": ("bookTicker",), "liquidations": ("forceOrder",), "derivative_ticker": ("markPrice",),
         "book_snapshot_25": ("depth", "depth5"), "quotes": ("depth", "depth5")}
OPEN_INTEREST = "open_interest of a moved row is the newest received by its new arrival"
COINS = ("import sys; sys.path.insert(0, sys.argv[1]); import feedunion_v2 as U; "
         "print('\\n'.join(U.coins_of(sys.argv[2], sys.argv[3])))")


def read_settings(path):
    """KEY=VALUE lines, read as text and never executed."""
    with open(store.need(path)) as f:
        pairs = [line.strip().split("=", 1) for line in f if line.strip() and not line.startswith("#")]
    values = {pair[0].strip(): pair[-1].strip() for pair in pairs}
    for key in KEYS:
        if not os.path.exists(values.get(key, "")):
            raise Refused("the settings file %s: %s is missing or leads to no file (%s)" % (path, key, values.get(key)))
    if set(values) - set(KEYS):
        raise Refused("the settings file %s has unknown keys: %s" % (path, ", ".join(sorted(set(values) - set(KEYS)))))
    return values


class Nightly:
    """Runs the nightly's programs at its own priority; when one fails the others are ended and waited for."""

    def __init__(self, settings, work):
        self.settings, self.work = settings, work
        self.live, self.lock, self.stopped = [], threading.Lock(), False

    def run(self, name, argv, allowed=()):
        """Starts one program, waits, prints its seconds; its output is kept in a log beside its work."""
        logs, start = [os.path.join(self.work, name + end) for end in (".out", ".err")], time.monotonic()
        with open(logs[0], "w") as out, open(logs[1], "w") as err, self.lock:
            if self.stopped:
                raise Failed("%s was not started, another program had failed" % name)
            child = subprocess.Popen(["nice", "-n", "10", self.settings["PYTHON"], "-B", *argv], stdout=out, stderr=err)
            self.live.append(child)
        code = child.wait()
        print("%s: %.0f s, exit %d" % (name, time.monotonic() - start, code))
        texts = []
        for log in logs:
            with open(log) as f:
                texts.append(f.read())
        if code and code not in allowed:
            self.stop()
            raise Failed("%s ended with exit %d:\n%s" % (name, code, "\n".join(x for t in texts for x in t.splitlines()[-15:])))
        return code, texts[0]

    def stop(self):
        with self.lock:
            self.stopped = True
            for child in self.live:
                child.terminate()

    def program(self, folder, name):
        return os.path.join(self.settings["NIGHTLY_TOOLS"], folder, name + ".py")


def book_group(nightly, day, feed, coins, quote, k):
    """The book of one coin group; returns its folder."""
    out, home = os.path.join(nightly.work, "book%d" % k), nightly.settings["HOME_CODE"]
    same = [day, "--feed", feed, "--out", out, "--home-code", home, "--coins", ",".join(coins), "--no-pack"]
    code, _ = nightly.run("feedbook_v3 group %d" % k, [nightly.program("feedbook_v1", "feedbook_v3"), *same, "--quote", quote, "--depth5",
                                                     os.path.join(feed, "sealed")], allowed=(REFUSED_BY_BOOK,))
    if code == REFUSED_BY_BOOK:
        nightly.run("feedbook_v2 group %d" % k, [nightly.program("feedbook_v1", "feedbook_v2"), *same])
    return out


def make_day_files(nightly, day, feed, out):
    tools = nightly.settings["NIGHTLY_TOOLS"]
    _, text = nightly.run("feedunion_v2 coins_of", ["-c", COINS, os.path.join(tools, "feedunion_v1"), feed, day])
    symbols = text.split()
    quotes = {symbol[-QUOTE_LETTERS:] for symbol in symbols}
    if len(quotes) != 1:
        raise Failed("feedunion_v2 coins_of gave %d coins with the quotes %s, one quote wanted" % (len(symbols), sorted(quotes)))
    names, quote = [symbol[:-QUOTE_LETTERS] for symbol in symbols], quotes.pop()
    groups = [names[k::BOOK_GROUPS] for k in range(min(BOOK_GROUPS, len(names)))]
    with ThreadPoolExecutor(BOOK_GROUPS) as pool:
        books = list(pool.map(lambda k: book_group(nightly, day, feed, groups[k], quote, k), range(len(groups))))
    nightly.run("feedunion_v2", [nightly.program("feedunion_v1", "feedunion_v2"), day, "--feed", feed, "--out", out, "--workers",
                                 str(store.WORKERS), "--book", ",".join(books), "--derivative", "--home-code",
                                 nightly.settings["HOME_CODE"], "--roster", nightly.settings["ROSTER"]])


# ---------- receipts ----------
def write_receipt(path, notes, names, rows):
    with open(path, "w") as f:
        f.writelines("# %s\n" % note for note in notes)
        f.writelines("\t".join(str(x) for x in row) + "\n" for row in [names, *rows])


def lag_text(cells, name):
    """The worst of the hours, or the middle of the hour medians, each hour weighted by its rows; empty when there is none."""
    held = sorted((c[name], c["rows"]) for c in cells if c[name] is not None)
    if not held:
        return ""
    if name.startswith("worst"):
        return "%.6f" % held[-1][0]
    weight = np.cumsum([n for _, n in held])
    return "%.6f" % held[int(np.searchsorted(weight, weight[-1] / 2))][0]


def write_receipts(day, root, cells, caught):
    ending = "_%s-%s-%s.csv.gz" % (day[:4], day[4:6], day[6:])
    made = [name[:-len(ending)] for name in sorted(os.listdir(os.path.join(root, DAY_FILES))) if name.endswith(ending)]
    coins = {kind: [m[len(kind) + 1:] for m in made if m.startswith(kind + "_")] for kind in KINDS}
    medians = "a median lag here is the middle of the medians per hour, each hour weighted by its rows; filled rows are left out"
    for kind, streams in KINDS.items():
        rows = []
        for coin in coins[kind]:
            own = [c for c in cells if c["symbol"] == coin and c["stream"] in streams]
            total = {name: sum(c[name] for c in own) for name in COUNTS}
            status = "FIXED" if total["changed"] + total["folded"] else "NO_LATE"
            rows.append([kind, coin, status, *total.values(), *(lag_text(own, name) for name in LAGS)])
        notes = [ESTIMATE, medians] + ([OPEN_INTEREST] if kind == "derivative_ticker" else [])
        write_receipt(os.path.join(root, "LATE_%s_%s.tsv" % (day, kind)), notes, ["stream", "symbol", "status", *COUNTS, *LAGS], rows)
    for kind, filled in (("trades", caught), ("book_ticker", None)):
        rows = [[kind, coin, "NOT_FILLED" if filled is None else "FILLED" if coin in filled else "NO_GAP"] for coin in coins[kind]]
        write_receipt(os.path.join(root, "FILL_%s_%s.tsv" % (day, kind)), [ESTIMATE], ["stream", "symbol", "status"], rows)


def coins_filled(path):
    """Coins with more ids after the fill than the recorder had, in at least one hour (ruling 3 point 1)."""
    with open(store.need(path)) as f:
        rows = [line.rstrip("\n").split("\t") for line in f if line.strip()]
    lines = [dict(zip(rows[0], row, strict=False)) for row in rows[1:]]
    return {line["coin"] for line in lines if int(line["ids_after_fill"]) > int(line["ids_recorder"])}


def run_union(day, out_root, union_root, settings_path):
    start = time.monotonic()
    out_root, root = os.path.abspath(out_root), os.path.abspath(union_root)
    home, part = os.path.join(out_root, "late_" + day), root + ".part"
    feed = os.path.join(home, "feed")
    store.check_root(root, home)
    store.need(os.path.join(home, "LATE_%s.ok" % day))
    if os.path.lexists(part) or (os.path.lexists(root) and (not os.path.isdir(root) or os.listdir(root))):
        raise Refused("%s must be a new, empty folder, with no %s beside it" % (root, part))
    settings = read_settings(settings_path)
    store.files_below(feed)
    caught = coins_filled(os.path.join(out_root, "fill_" + day, "CAUGHT_%s.tsv" % day))
    cells = pq.ParquetFile(os.path.join(home, "LATE_%s.parquet" % day)).read().to_pylist()
    nightly = Nightly(settings, os.path.join(part, "work"))
    os.makedirs(nightly.work)
    called = time.monotonic()
    make_day_files(nightly, day, feed, part)
    called = time.monotonic() - called
    write_receipts(day, part, cells, caught)
    for name in ("work", "chunks"):
        shutil.rmtree(os.path.join(part, name), ignore_errors=True)
    os.rename(part, root)
    print("UNION %s done: %d day files in %s; the nightly's programs %.0f s, its own work %.0f s" % (
        day, len(os.listdir(os.path.join(root, DAY_FILES))), root, called, time.monotonic() - start - called))
