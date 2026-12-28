"""Planted recorder roots, a stand-in for edition 1.0's fill, and a separate recount, for the tests of this tool.

The schemas are copied from the real hour 17 of 20261211 (read 13 Dec 2026). One row group per symbol, zstd, as the recorder.
Nothing here is taken from the tool's code: the recount follows rulings 1, 3 and 12 and ARCHITECTURE.md 6.2.
"""
import contextlib
import datetime
import hashlib
import importlib.util
import io
import os
import runpy
import sys

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

TOOL = "feed_fill_before_build_v1_1"
STREAMS = ("trade", "bookTicker", "depth", "depth5", "markPrice", "forceOrder")
ID_OF = {"trade": "t", "bookTicker": "u", "depth": "u", "depth5": "u", "markPrice": "arrival_seq", "forceOrder": "arrival_seq"}
KIND_OF = {"trades": ["trade"], "book_ticker": ["bookTicker"], "liquidations": ["forceOrder"], "derivative_ticker": ["markPrice"],
           "book_snapshot_25": ["depth", "depth5"], "quotes": ["depth", "depth5"]}
MS = 1_000_000
SEC = 1_000_000_000
HEAD = ["stream", "hour", "kind", "file", "sha16", "rows", "ids", "late_rows", "code_sha16", "settings_sha16", "schema",
        "source_parts"]
A = "AAAUSDT"
B = "BBBUSDT"


def _fields(text):
    kinds = {"s": pa.string(), "i": pa.int64(), "b": pa.int8(), "o": pa.bool_(), "y": pa.binary(),
             "I": pa.list_(pa.int64()), "B": pa.list_(pa.int8())}
    return [pa.field(w.split(":")[0], kinds[w.split(":")[1]]) for w in text.split()]


TAIL = ("recv_wall_ns:i recv_mono_ns:i conn:s frame_seq:i other_recv_mono_ns:i arrival_seq:i write_wall_ns:i src:s "
        "req_sent_ns:i used_weight:i")
BOOK = ("symbol:s U:i u:i pu:i T:i E:i b_px_m:I b_px_e:B b_q_m:I b_q_e:B a_px_m:I a_px_e:B a_q_m:I a_q_e:B " + TAIL)
SCHEMA = {
    "trade": pa.schema(_fields("symbol:s t:i p_m:i p_e:b q_m:i q_e:b T:i E:i m:o X:s " + TAIL)),
    "bookTicker": pa.schema(_fields("symbol:s u:i b_m:i b_e:b B_m:i B_e:b a_m:i a_e:b A_m:i A_e:b T:i E:i " + TAIL)),
    "depth": pa.schema(_fields(BOOK)),
    "depth5": pa.schema(_fields(BOOK)),
    "markPrice": pa.schema(_fields("symbol:s p_m:i p_e:b i_m:i i_e:b P_m:i P_e:b r_m:i r_e:b T_next_funding:i E:i "
                                   + TAIL + " raw:y")),
    "forceOrder": pa.schema(_fields("symbol:s S:s o_type:s tif:s X:s p_m:i p_e:b ap_m:i ap_e:b q_m:i q_e:b l_m:i l_e:b "
                                    "z_m:i z_e:b T:i E:i " + TAIL + " raw:y")),
    "topLongShort": pa.schema(_fields("symbol:s recv_wall_ns:i arrival_seq:i")),
}
NULLS = ("other_recv_mono_ns", "req_sent_ns", "used_weight")


def day_s(day):
    """Start of a day YYYYMMDD in unix seconds, UTC."""
    moment = datetime.datetime.strptime(day, "%Y%m%d").replace(tzinfo=datetime.timezone.utc)
    return int(moment.timestamp())


def shift(day, n):
    return (datetime.datetime.strptime(day, "%Y%m%d") + datetime.timedelta(days=n)).strftime("%Y%m%d")


def at(day, clock):
    """Unix ms of 'HH:MM:SS.mmm' on a day."""
    h, m, s = clock.split(":")
    return day_s(day) * 1000 + int(h) * 3_600_000 + int(m) * 60_000 + round(float(s) * 1000)


def sha16(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def load_rows(path, columns=None):
    return pq.ParquetFile(path).read(columns=columns)


# ---------- running the tool ----------
def script():
    spec = importlib.util.find_spec(TOOL)
    assert spec is not None and spec.origin, "no code: src/%s.py is not there" % TOOL
    return spec.origin


def run(*argv):
    """Runs the one command in this process; returns (exit code, stdout, stderr)."""
    path, out, err, old, code = script(), io.StringIO(), io.StringIO(), sys.argv, 0
    sys.argv = [path] + [str(a) for a in argv]
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                runpy.run_path(path, run_name="__main__")
            except SystemExit as end:
                if isinstance(end.code, str):
                    err.write(end.code)
                code = end.code if isinstance(end.code, int) else (0 if end.code is None else 1)
    finally:
        sys.argv = old
    return code, out.getvalue(), err.getvalue()


def tree(root):
    """{relative path: sha16, or the target of a link} of everything below a folder."""
    out = {}
    for top, dirs, files in os.walk(root):
        for name in files + dirs:
            path = os.path.join(top, name)
            rel = os.path.relpath(path, root)
            if os.path.islink(path):
                out[rel] = "link " + os.readlink(path)
            else:
                out[rel] = "dir" if os.path.isdir(path) else sha16(path)
    return out


# ---------- a planted recorder root ----------
def table_of(stream, rows):
    """Rows {sym, id, E, recv, T, seq} as a table of the real schema; the other columns carry values made from the id."""
    cols = {}
    for f in SCHEMA[stream]:
        if f.name in NULLS:
            vals = [None] * len(rows)
        elif f.name == "symbol":
            vals = [r["sym"] for r in rows]
        elif f.name == "recv_wall_ns":
            vals = [r["recv"] for r in rows]
        elif f.name == "arrival_seq":
            vals = [r["seq"] for r in rows]
        elif f.name in ("E", "T"):
            vals = [r[f.name] for r in rows]
        elif f.name == ID_OF[stream] if stream in ID_OF else False:
            vals = [r["id"] for r in rows]
        elif f.type == pa.string():
            vals = ["%s%d" % (f.name, r["id"] % 3) for r in rows]
        elif f.type == pa.bool_():
            vals = [r["id"] % 2 == 0 for r in rows]
        elif f.type == pa.binary():
            vals = [b"raw%d" % r["id"] for r in rows]
        elif f.type == pa.int8():
            vals = [-(r["id"] % 7) for r in rows]
        elif f.type == pa.int64():
            vals = [r["id"] * 10 + len(f.name) for r in rows]
        else:
            vals = [[r["id"] % 100, 7] for r in rows]
        cols[f.name] = pa.array(vals, type=f.type)
    return pa.table(cols, schema=SCHEMA[stream])


def write_sealed(tab, path):
    """One row group per symbol in symbol order, zstd, as the recorder's sealer."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    names = np.array(tab["symbol"].to_pylist(), dtype=object)
    with pq.ParquetWriter(path, tab.schema, compression="zstd", use_dictionary=False) as w:
        for sym in sorted(set(names.tolist())):
            idx = np.flatnonzero(names == sym)
            w.write_table(tab.take(pa.array(idx, type=pa.int64())))


_KEPT = {}


def put_hour(stream, rows, path):
    """write_sealed of planted rows; the bytes of equal rows are made once, since most hours of every world are the same."""
    key = (stream, tuple((r["sym"], r["id"], r["E"], r["T"], r["recv"], r["seq"]) for r in rows))
    if key not in _KEPT:
        write_sealed(table_of(stream, rows), path)
        with open(path, "rb") as f:
            _KEPT[key] = f.read()
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(_KEPT[key])


class World:
    """A recorder root with whole days, hour 23 of the day before the first, and the out-root of fill."""

    def __init__(self, base, days=("20261211",), coins=(A, B), streams=STREAMS, quiet=True):
        self.base, self.days, self.coins = str(base), list(days), list(coins)
        self.feed, self.out = os.path.join(self.base, "feed_v2"), os.path.join(self.base, "out")
        self.first = shift(self.days[0], -1)
        self.hours = [(self.first, 23)] + [(d, h) for d in self.days for h in range(24)]
        self.rows = {(s, d, h): [] for s in STREAMS for d, h in self.hours}
        self.parts, self.lost, self.n = {}, {}, 1000
        os.makedirs(self.out)
        if quiet:
            for s in streams:
                for d, h in self.hours:
                    for k, coin in enumerate(self.coins):
                        self.add(s, coin, at(d, "%02d:29:%02d" % (h, 10 + k)))

    def row(self, coin, e_ms, lag_s=0.1, t_ms=None, seq=None, ident=None):
        self.n += 1
        recv = e_ms * MS + round(lag_s * 1_000_000) * 1000
        return {"sym": coin, "id": self.n if ident is None else ident, "E": e_ms, "T": e_ms if t_ms is None else t_ms,
                "recv": recv, "seq": (recv - day_s("20261201") * SEC) // 1000 * 10_000 + self.n % 10_000 if seq is None else seq}

    def add(self, stream, coin, e_ms, lag_s=0.1, file=None, part=None, **more):
        """Adds one row; file (day, hour) defaults to the hour of E, part names the hour a late part was sealed with.

        With part=True that hour is the one the row was received in."""
        r = self.row(coin, e_ms, lag_s, **more)
        if part is True:
            part = datetime.datetime.fromtimestamp(r["recv"] // SEC, tz=datetime.timezone.utc).strftime("%Y%m%d%H")
        stamp = datetime.datetime.fromtimestamp(e_ms // 1000, tz=datetime.timezone.utc)
        key = (stream,) + (file or (stamp.strftime("%Y%m%d"), stamp.hour))
        (self.parts.setdefault(key + (part,), []) if part else self.rows[key]).append(r)
        return r

    def many(self, stream, coin, e_ms, n, lag_s=0.1, step_ms=1000, **more):
        return [self.add(stream, coin, e_ms + k * step_ms, lag_s, **more) for k in range(n)]

    def lose(self, coin, t_ms, ident=None):
        """A trade the recorder lost and fill puts back with recv = T x 1,000,000 and an empty E, as the refill writes it."""
        r = self.row(coin, t_ms, 0.0, ident=ident)
        r["E"] = None
        day = datetime.datetime.fromtimestamp(t_ms // 1000, tz=datetime.timezone.utc)
        self.lost.setdefault((day.strftime("%Y%m%d"), day.hour), []).append(r)
        return r

    def path(self, stream, day, hour, part=None, root=None):
        name = "hour=%02d%s.parquet" % (hour, ".late_by_" + part if part else "")
        return os.path.join(root or self.feed, "sealed", "day=" + day, stream, name)

    def _line(self, stream, day, hour, part, late):
        path = self.path(stream, day, hour, part)
        n = pq.ParquetFile(path).metadata.num_rows
        return [stream, "%s%02d" % (day, hour), "late" if part else "main", os.path.relpath(path, self.feed + "/sealed"),
                sha16(path), str(n), '{"AAAUSDT": [%d, %d, 0]}' % (hour, n) if stream == "trade" else "{}", str(late),
                "c0de%012d" % hour, "5e77%012d" % hour, "2", "live/%s%02d/%s.arrow:%d" % (day, hour, stream, n)]

    def seal(self):
        """Writes hours, late parts, marks and MANIFEST.tsv of every day."""
        lines = {}
        for (stream, day, hour), rows in self.rows.items():
            put_hour(stream, sorted(rows, key=lambda r: (r["sym"], r["recv"], r["seq"])), self.path(stream, day, hour))
            lines.setdefault((day, hour), []).append(self._line(stream, day, hour, None, 0))
        for day, hour in self.hours:
            extra = [self.row(A, at(day, "%02d:10:00" % hour), ident=hour)]
            put_hour("topLongShort", extra, self.path("topLongShort", day, hour))
            lines[(day, hour)].append(self._line("topLongShort", day, hour, None, 0))
            if hour in (17, 23):
                part = "%s%02d" % ((day, hour + 1) if hour < 23 else (shift(day, 1), 0))
                put_hour("topLongShort", extra, self.path("topLongShort", day, hour, part))
                lines[(day, hour)].append(self._line("topLongShort", day, hour, part, 1))
        for (stream, day, hour, part), rows in self.parts.items():
            put_hour(stream, rows, self.path(stream, day, hour, part))
            lines[(day, hour)].append(self._line(stream, day, hour, part, len(rows)))
        for day in {d for d, _ in self.hours}:
            folder = os.path.join(self.feed, "sealed", "day=" + day)
            own = [ln for d, h in self.hours if d == day for ln in lines[(d, h)]]
            with open(os.path.join(folder, "MANIFEST.tsv"), "w") as f:
                f.write("".join("\t".join(ln) + "\n" for ln in [HEAD] + own))
            for hour in [h for d, h in self.hours if d == day]:
                with open(os.path.join(folder, "SEALED_%s%02d.ok" % (day, hour)), "w") as f:
                    f.write("%s\tc0de\tall 7 streams\n" % day)
        return self

    def fill(self, day, apart=False):
        """What edition 1.0's fill leaves for a day: filled trade hours, links, CAUGHT and FILLED (read from its code, 13 Dec).

        With apart=True the filled trades of an hour stand in a row group of their own, where every E is empty."""
        root = os.path.join(self.out, "fill_" + day)
        src, dst = os.path.join(self.feed, "sealed", "day=" + day), os.path.join(root, "feed", "sealed", "day=" + day)
        seen, written, caught = set(), [], ["coin\thour\tids_binance\tids_recorder\tids_after_fill\tpct_after_fill"]
        for hour in range(24):
            tab = load_rows(self.path("trade", day, hour))
            keep = []
            for k, key in enumerate(zip(tab["symbol"].to_pylist(), tab["t"].to_pylist())):
                if key not in seen:
                    keep.append(k)
                seen.add(key)
            tab = tab.take(pa.array(keep, type=pa.int64()))
            lost = sorted(self.lost.get((day, hour), []), key=lambda r: (r["T"], r["id"]))
            last = max(tab["arrival_seq"].to_pylist() or [0])
            lost = [dict(r, seq=last + 1 + k, recv=r["T"] * MS) for k, r in enumerate(lost)]
            path = os.path.join(dst, "trade", "hour=%02d.parquet" % hour)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            names = tab["symbol"].to_pylist()
            added = table_of("trade", lost)
            with pq.ParquetWriter(path, tab.schema) as out:
                for group in [tab, added] if apart and lost else [pa.concat_tables([tab, added]).combine_chunks()]:
                    out.write_table(group)
            written.append(path)
            for coin in self.coins:
                held, plus = names.count(coin), sum(r["sym"] == coin for r in lost)
                if held + plus:
                    caught.append("%s\t%d\t%d\t%d\t%d\t100.0" % (coin, hour, held + plus, held, held + plus))
        for top, _, files in os.walk(src):
            for name in files:
                rel = os.path.relpath(os.path.join(top, name), src)
                if not (rel.startswith("trade/") and "late_by" not in rel):
                    _link(os.path.join(src, rel), os.path.join(dst, rel))
        before = shift(day, -1)
        _link(self.path("trade", before, 23), self.path("trade", before, 23, root=os.path.join(root, "feed")))
        table = os.path.join(root, "CAUGHT_%s.tsv" % day)
        with open(table, "w") as f:
            f.write("\n".join(caught) + "\n")
        with open(os.path.join(root, "FILLED_%s.ok" % day), "w") as f:
            f.write("".join("%s  %s\n" % (sha16(p), os.path.relpath(p, root)) for p in written + [table]))
        return self

    def late(self, day, *more):
        return run("late", day, "--out-root", self.out, "--feed", self.feed, *more)

    def late_ok(self, day, *more):
        code, out, err = self.late(day, *more)
        assert code == 0, "late %s: exit %s\n%s\n%s" % (day, code, out, err)
        return out

    def done(self, day, *rel):
        return os.path.join(self.out, "late_" + day, *rel)

    def result(self, stream, day, hour, run_day=None):
        return os.path.join(self.done(run_day or day, "feed"), "sealed", "day=" + day, stream, "hour=%02d.parquet" % hour)

    def arrivals(self, stream, day, hour, run_day=None):
        """{id: new arrival} of one hour of a finished run."""
        tab = load_rows(self.result(stream, day, hour, run_day), [ID_OF[stream], "recv_wall_ns"])
        return dict(zip(tab[0].to_pylist(), tab[1].to_pylist()))

    def cell(self, stream, coin, hour, day):
        rows = load_rows(self.done(day, "LATE_%s.parquet" % day)).to_pylist()
        hits = [r for r in rows if (r["stream"], r["symbol"], r["hour"]) == (stream, coin, hour)]
        assert len(hits) == 1, "%d rows for %s %s %s" % (len(hits), stream, coin, hour)
        return hits[0]

    def received_in(self, day, run_day):
        """Trade ids of the day file of `day` by the union's own cut (d0 <= arrival < d0 + 86400 s), from the run of run_day."""
        lo = day_s(day) * SEC
        out = []
        for d, h in [(shift(day, -1), 23)] + [(day, h) for h in range(24)]:
            tab = load_rows(self.result("trade", d, h, run_day), ["t", "recv_wall_ns"])
            out += [t for t, r in zip(tab[0].to_pylist(), tab[1].to_pylist()) if lo <= r < lo + 86400 * SEC]
        return sorted(out)


def _link(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    os.symlink(os.path.abspath(src), dst)


def manifest(path):
    with open(path) as f:
        lines = [ln.rstrip("\n").split("\t") for ln in f if ln.strip()]
    return lines[0], [dict(zip(lines[0], ln)) for ln in lines[1:]]


def lag_name(names, which, when):
    """The contract names the four lag columns by words only: worst and median lag, before and after."""
    hits = [n for n in names if which in n.lower() and when in n.lower()]
    assert len(hits) == 1, "one column with %s and %s wanted, got %s of %s" % (which, when, hits, list(names))
    return hits[0]


# ---------- the separate recount ----------
def _source(feed, out, day, stream):
    """[(file hour, main path, [late part paths])] of a run of late; file hour -1 is hour 23 of the day before."""
    prev, found = shift(day, -1), []
    for d, h in [(prev, 23)] + [(day, h) for h in range(24)]:
        root = feed
        if stream == "trade" and os.path.exists(os.path.join(out, "fill_" + d, "FILLED_%s.ok" % d)):
            root = os.path.join(out, "fill_" + d, "feed")
        _, lines = manifest(os.path.join(feed, "sealed", "day=" + d, "MANIFEST.tsv"))
        parts = [os.path.join(feed, "sealed", ln["file"]) for ln in lines
                 if ln["stream"] == stream and ln["kind"] == "late" and ln["hour"] == "%s%02d" % (d, h)]
        main = os.path.join(root, "sealed", "day=" + d, stream, "hour=%02d.parquet" % h)
        found.append((-1 if d == prev else h, main, parts))
    return found


def _light(tab, stream, file_hour, folded):
    """The columns the recount needs. "no_e" marks an empty E, whose number in "E" is 0 and never counts; "clock" is the time
    that gives a row its hour: T for a filled trade, E for every other row (ruling 12 point 1)."""
    no_e = np.array(tab["E"].is_null().to_numpy(), dtype=bool, copy=True)
    tab = tab.set_column(tab.schema.get_field_index("E"), "E", pc.call_function("coalesce", [tab["E"], pa.scalar(0, pa.int64())]))
    seq = np.array(pc.call_function("coalesce", [tab["arrival_seq"], pa.scalar(-1, pa.int64())]).to_numpy(), copy=True)
    coded = tab["symbol"].combine_chunks().dictionary_encode()
    syms = np.array(coded.dictionary.to_pylist(), dtype=object)[np.array(coded.indices.to_numpy(), dtype=np.int64)]
    e, recv = (np.array(tab[c].to_numpy(), dtype=np.int64, copy=True) for c in ("E", "recv_wall_ns"))
    n = tab.num_rows
    t = np.array(tab["T"].to_numpy(), dtype=np.int64, copy=True) if stream == "trade" else e
    filled = recv == t * MS if stream == "trade" else np.zeros(n, dtype=bool)
    assert not (no_e & ~filled).any(), "%s file hour %s: a row with an empty E that is not a filled trade" % (stream, file_hour)
    return {"sym": syms, "id": np.array(tab[ID_OF[stream]].to_numpy(), copy=True),
            "E": e, "no_e": no_e, "clock": np.where(filled, t, e), "recv": recv, "seq": seq, "filled": filled, "fh": np.full(n, file_hour), "folded": np.full(n, folded)}


def _fold(main, part, stream):
    """Which rows of a late part are new: by (symbol, t) for trade, by symbol, arrival, seq and id for the others."""
    names = ("sym", "id") if stream == "trade" else ("sym", "recv", "seq", "id")
    held = set(zip(*[main[n].tolist() for n in names]))
    new = []
    for key in zip(*[part[n].tolist() for n in names]):
        new.append(key not in held)
        held.add(key)
    return np.array(new, dtype=bool)


def _cells(x, day):
    hour = (x["clock"] // 1000 - day_s(day)) // 3600
    return np.where(np.isin(x["fh"], (-1, 23)), x["fh"], np.clip(hour, 0, 22))


def _pass(x, late_ns):
    """New arrivals of one run over the rows given, per coin in the recorder's order; filled rows stay.

    x["target"] is the normal lag of the row's cell in ns, -1 when there is none."""
    new = x["recv"].copy()
    lag = x["recv"] - x["E"] * MS
    late = (lag > late_ns) & ~x["filled"]
    wanted = np.where(late & (x["target"] >= 0), np.minimum(x["E"] * MS + x["target"], x["recv"]), x["recv"])
    mine = np.flatnonzero(~x["filled"])
    mine = mine[np.lexsort((x["seq"][mine], x["recv"][mine], x["code"][mine]))]
    for own in np.split(mine, np.flatnonzero(np.diff(x["code"][mine])) + 1):
        if not len(own):
            continue
        top = np.maximum.accumulate(wanted[own])
        back = np.flatnonzero((x["seq"][own][1:] < x["seq"][own][:-1]) & (top[1:] == top[:-1]))
        if len(back):
            seqs, high, last = x["seq"][own].tolist(), -1, None
            for k, want in enumerate(wanted[own].tolist()):
                before, high = high, max(high, want)
                if last is not None and seqs[k] < last and high == before:
                    high += 1
                last, top[k] = seqs[k], high
        new[own] = top
    return new


def _median(v):
    """The middle lag; of an even count the mean of the two middle ones, rounded down to a whole ns."""
    v = np.sort(v)
    return int((int(v[(len(v) - 1) // 2]) + int(v[len(v) // 2])) // 2)


def recount_stream(feed, out, day, stream, late_s=1.0):
    """(rows with new arrivals, {(symbol, hour): counts and lags}) of one stream."""
    need = list(dict.fromkeys(["symbol", ID_OF[stream], "E", "recv_wall_ns", "arrival_seq"] + (["T"] if stream == "trade" else [])))
    packs, doubles = [], []
    for fh, main_path, part_paths in _source(feed, out, day, stream):
        held = _light(load_rows(main_path, need), stream, fh, False)
        for p in part_paths:
            part = _light(load_rows(p, need), stream, fh, True)
            new = _fold(held, part, stream)
            doubles.append({k: v[~new] for k, v in part.items()})
            held = {k: np.concatenate([v, part[k][new]]) for k, v in held.items()}
        packs.append(held)
    x = {k: np.concatenate([p[k] for p in packs]) for k in packs[0]}
    x["cell"] = _cells(x, day)
    late_ns, lag = round(late_s * SEC), x["recv"] - x["E"] * MS
    ontime, normal, stats = (lag <= late_ns) & ~x["filled"], {}, {}
    coded = pa.array(x["sym"], type=pa.string()).dictionary_encode()
    x["code"], x["target"] = np.array(coded.indices.to_numpy(), dtype=np.int64), np.full(len(lag), -1, dtype=np.int64)
    both = (x["cell"] + 1) * (len(coded.dictionary) + 1) + x["code"]
    order = np.argsort(both, kind="stable")
    groups = {(int(x["cell"][idx[0]]), x["sym"][idx[0]]): idx
              for idx in np.split(order, np.flatnonzero(np.diff(both[order])) + 1) if len(idx)}
    pool = {c: lag[ontime & (x["cell"] == c)] for c in {key[0] for key in groups}}
    for key, idx in groups.items():
        own = lag[idx[ontime[idx]]]
        use = own if len(own) >= 20 else pool[key[0]]
        normal[key] = _median(use) if len(use) >= 20 else None
        x["target"][idx] = -1 if normal[key] is None else normal[key]
    prev = x["fh"] == -1
    x["new"] = _pass(x, late_ns)
    x["new"][prev] = _pass({k: v[prev] for k, v in x.items()}, late_ns)
    after = x["new"] - x["E"] * MS
    for key, idx in groups.items():
        own = idx[~x["filled"][idx]]
        late = int((lag[own] > late_ns).sum())
        stats[(key[1], key[0])] = {
            "rows": len(idx), "late": late, "changed": int((x["new"][idx] != x["recv"][idx]).sum()),
            "kept": late if normal[key] is None else 0, "filled": int(x["filled"][idx].sum()),
            "folded": int(x["folded"][idx].sum()), "double": 0,
            "normal_lag_ms": None if normal[key] is None else normal[key] / 1e6,
            "lags": None if not len(own) else (lag[own].max() / 1e6, float(np.median(lag[own])) / 1e6, after[own].max() / 1e6,
                                               float(np.median(after[own])) / 1e6)}
    for d in doubles:
        for key in zip(d["sym"].tolist(), _cells(d, day).tolist()):
            stats.setdefault(key, {"rows": 0, "double": 0})["double"] += 1
    return x, stats


def check_day(feed, out, day, late_s=1.0):
    """Asserts a finished run of late against the recount, all six streams, files, side files and counts. Returns changed rows."""
    home, total = os.path.join(out, "late_" + day), 0
    prev = shift(day, -1)
    cells = {(r["stream"], r["symbol"], r["hour"]): r
             for r in load_rows(os.path.join(home, "LATE_%s.parquet" % day)).to_pylist()}
    wanted_keys = set()
    for stream in STREAMS:
        x, stats = recount_stream(feed, out, day, stream, late_s)
        for fh, main_path, part_paths in _source(feed, out, day, stream):
            here = x["fh"] == fh
            d, h = (prev, 23) if fh == -1 else (day, fh)
            path = os.path.join(home, "feed", "sealed", "day=" + d, stream, "hour=%02d.parquet" % h)
            got = load_rows(path)
            assert got.schema.equals(pq.ParquetFile(main_path).schema_arrow), "%s %s: schema" % (stream, fh)
            have = {k: got[c].combine_chunks() for k, c in (("sym", "symbol"), ("id", ID_OF[stream]), ("E", "E"), ("new", "recv_wall_ns"))}
            want = {k: pa.array(x[k][here], type=v.type, mask=x["no_e"][here] if k == "E" else None) for k, v in have.items()}
            order = [(k, "ascending") for k in have]
            one, two = pa.table(have).sort_by(order), pa.table(want).sort_by(order)
            if not one.equals(two):
                a, b = (set(zip(*[t[k].to_pylist() for k in have])) for t in (one, two))
                raise AssertionError("%s file hour %s: %d rows, %d wanted; first not wanted %s; first missing %s" % (
                    stream, fh, one.num_rows, two.num_rows, sorted(a - b, key=str)[:2], sorted(b - a, key=str)[:2]))
            anew = bool((x["new"][here] != x["recv"][here]).any() or x["folded"][here].any())
            assert os.path.islink(path) != anew, "%s file hour %s: link %s, written anew wanted %s" % (
                stream, fh, os.path.islink(path), anew)
        check_moved(home, stream, x)
        total += int((x["new"] != x["recv"]).sum())
        for (sym, hour), want in stats.items():
            wanted_keys.add((stream, sym, hour))
            check_cell(cells.get((stream, sym, hour)), want, (stream, sym, hour))
    assert set(cells) == wanted_keys, "cells not wanted: %s" % sorted(set(cells) - wanted_keys)[:3]
    return total


def check_moved(home, stream, x):
    """LATE_ROWS holds one row per moved row (hour 23 of the day before included, in whatever file), and no other."""
    folder, got = os.path.join(home, "LATE_ROWS", stream), []
    for top, _, files in os.walk(folder):
        for name in files:
            tab = load_rows(os.path.join(top, name))
            got += list(zip(*[tab[c].to_pylist() for c in ("symbol", "id", "E", "recv_before_ns", "recv_after_ns")]))
    moved = x["new"] != x["recv"]
    want = list(zip(*[x[c][moved].tolist() for c in ("sym", "id", "E", "recv", "new")]))
    assert sorted(got) == sorted(want), "LATE_ROWS of %s: %d rows, %d wanted" % (stream, len(got), len(want))


def check_cell(got, want, key):
    assert got is not None, "no row in LATE_ for %s" % (key,)
    if "late" not in want:
        assert got["double"] == want["double"], key
        return
    for name in ("rows", "late", "changed", "kept", "filled", "folded", "double"):
        assert got[name] == want[name], "%s %s: %s, recount %s" % (key, name, got[name], want[name])
    columns = [lag_name(got, a, b) for b in ("before", "after") for a in ("worst", "median")]
    if want["lags"] is None:
        assert [got[c] for c in columns] == [None] * 4, "%s holds filled rows only: lag columns must be empty" % (key,)
        return
    if want["normal_lag_ms"] is None:
        assert got["normal_lag_ms"] is None, key
    else:
        assert abs(got["normal_lag_ms"] - want["normal_lag_ms"]) < 2e-6, (key, got["normal_lag_ms"], want["normal_lag_ms"])
    for c, w in zip(columns, want["lags"]):
        assert abs(got[c] - w) < 2e-6, "%s %s: %s, recount %s" % (key, c, got[c], w)
