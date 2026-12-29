"""All the files of a person together: what each one is, what stands in two of them, and what could not be used."""
import itertools
import os
import re
from collections import Counter

from .books import FINE, compare, same_trades
from .files import CannotRead, read
from .pair import pair
from .what import Ask, pair_of, understand

TABLES = (".csv", ".tsv", ".txt", ".xlsx", ".xlsm", ".htm", ".html", ".zip", ".gz")


class Data:
    def __init__(self):
        self.trades, self.prices, self.orders, self.positions, self.news = [], {}, [], [], []
        self.twins = []                                                      # two lists of the same buys and sells: (one, the other, how they fit)
        self.sources, self.asks, self.unused, self.left, self.still, self.notes, self.doubts, self.other = [], [], [], Counter(), [], [], [], Counter()


def paths_of(given):
    out = []
    for g in given:
        if os.path.isdir(g):
            for root, dirs, files in os.walk(g):
                dirs[:] = sorted(d for d in dirs if not d.startswith((".", "__")))
                out += [os.path.join(root, f) for f in sorted(files) if f.lower().endswith(TABLES) and not f.startswith((".", "~"))]
        elif os.path.exists(g):
            out.append(g)
        else:
            raise CannotRead(f"there is no file {g}")
    return out


def ours(name, say):
    """what somebody said about this file: {'price': 'Avg', 'kind': 'fills'}"""
    out = {}
    for where, what in say:
        if not where or where.lower() in name.lower():
            out.update(what)
    return out


def parse_say(texts):
    """'trades.csv: price=Avg Px; side=Way' becomes ('trades.csv', {'price': 'Avg Px', 'side': 'Way'})"""
    out = []
    for text in texts or ():
        m = re.fullmatch(r"\s*(?:([^=]*?)\s*:\s*)?((?:\w+\s*=[^;]*;?\s*)+)", text)
        if not m:
            raise CannotRead(f"--say {text!r} is not of the form 'file.csv: price=Title; side=Title'")
        out.append((m[1] or "", {k.strip(): v.strip() for k, v in (p.split("=", 1) for p in m[2].split(";") if p.strip())}))
    return out


def load(given, say=()):
    d, seen = Data(), {}
    for path in paths_of(given):
        name = os.path.basename(path)
        try:
            tables = read(path)
        except (CannotRead, OSError, KeyError, ValueError) as e:
            d.unused.append((name, str(e)))
            continue
        found, asks = [], []
        for t in tables:
            twice = 0                                                        # two exports that overlap: the same row in another file is the same trade
            before = seen.setdefault(tuple(t.titles), {})
            keep = []
            for k, r in t.rows:
                if before.get(tuple(r), path) != path:
                    twice += 1
                else:
                    keep.append((k, r))
            for _, r in keep:
                before.setdefault(tuple(r), path)
            if twice:
                d.left["also in another file of yours, so counted once"] += twice
                t.rows = keep
            if not t.rows:
                continue
            try:
                found.append(understand(t, ours(t.name, say)))
            except Ask as e:
                asks.append((t.name, str(e)))
        best = {f.kind for f in found}
        if "trades" in best and "fills" in best:                             # the same trades once more, as single buys and sells
            found = [f for f in found if f.kind != "fills"]
        if not found:
            d.asks += asks
        else:
            d.unused += [(n, "not needed" if "trades" in best or "fills" in best else a.split("\n")[0]) for n, a in asks]
        for f in found:
            take(d, f, path)
    once(d)
    return d


def same_results(a, b):
    """two lists of whole trades: on how many days of the shorter one does the other say the same result?"""
    def by(v):
        out = {}
        for t in v:
            x = out.setdefault((pair_of(t.name)[0], (t.t_out or t.t_in).date()), [0.0, 0.0])
            x[0], x[1] = x[0] + t.net, x[1] + t.gross
        return out
    small, big = sorted((by(a), by(b)), key=len)
    if len(small) < 5:
        return 0.0
    return sum(k in big and any(abs(p - q) <= 0.02 * abs(p) + 0.02 for p in v for q in big[k]) for k, v in small.items()) / len(small)


def once(d):
    """the same trades can stand in two files, such as the list of the broker and your own. They are counted once"""
    have, gone = [s for s in d.sources if s.get("list")], set()
    money = Counter(t.cur for s in have for t in s["list"] if t.cur not in ("", "%"))
    for s in have:                                                           # a file that does not say what money it is
        if money and not any(t.cur for t in s["list"]):
            for t in s["list"]:
                t.cur = money.most_common(1)[0][0]
            d.doubts.append(f"{s['file']} does not say what money it is. I counted it as {money.most_common(1)[0][0]}")

    def knows(s):
        """how many trades it has, and how much it says about each"""
        t = s["list"]
        return len({(pair_of(x.name)[0], (x.t_out or x.t_in).date()) for x in t}), sum(sum(1 for x in t if test(x)) / len(t) for test in (lambda x: x.t_in and x.t_out, lambda x: x.size, lambda x: x.fee, lambda x: (x.t_in or x.t_out).minute))
    for a, b in itertools.combinations(have, 2):
        if a["file"] in gone or b["file"] in gone:
            continue
        lines = a.get("fills") and b.get("fills")
        if (same_trades(a["fills"], b["fills"]) if lines else same_results(a["list"], b["list"])) <= 0.5:
            continue
        (many_a, k_a), (many_b, k_b) = knows(a), knows(b)
        keep, drop = (a, b) if (many_a > 1.1 * many_b or many_b <= 1.1 * many_a and k_a >= k_b) else (b, a)
        why = f"the same trades as in {keep['file']}, so counted once"
        if lines:
            r = compare(a["fills"], b["fills"])
            bad = [c for c in r["cases"] if any(w not in FINE for w in c["what"].split(" + "))]
            if len(bad) <= 0.25 * min(r["ours"], r["theirs"]):
                d.twins.append((a, b, r))
                why = ""
            elif all(c["what"] == "only in one list" and c["ours" if keep is a else "theirs"] for c in bad):
                why = f"its trades stand in {keep['file']} too, so counted once"
            else:
                why = f"looks like the same trades as {keep['file']}, but {len(bad):,} lines do not fit. I used only {keep['file']}"
        d.unused += [(drop["file"], why)] if why else []
        gone.add(drop["file"])
    for s in have:
        if s["file"] not in gone:
            d.trades += s["list"]
            d.still += s["still"]


def take(d, f, path):
    row = {"file": f.table.name, "kind": f.kind, "rows": len(f.table.rows), "columns": {k: v for k, v in f.use.items() if v}, "path": path}
    d.sources.append(row)
    d.left.update(f.left)
    d.doubts += [f"{f.table.name}: {x}" for x in f.doubts]
    if f.kind == "trades":
        row["list"], row["still"] = f.data, []
        d.notes += f.notes
    elif f.kind == "fills":
        trades, left, still, notes = pair(f)
        row["list"], row["still"], row["fills"] = trades, still, f.data
        d.left.update(left)
        d.notes += f.notes + notes
        d.other.update(getattr(f, "extra", {}))
    elif f.kind == "prices":
        for name, rows in f.data.items():
            have = d.prices.setdefault(name, [])
            have += rows
            have.sort(key=lambda r: r[0])
    elif f.kind in ("orders", "positions", "news"):
        getattr(d, f.kind).extend(f.data)
    row["kind"] = {"trades": "whole trades", "fills": "single buys and sells"}.get(f.kind, f.kind)
