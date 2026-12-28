"""late: the arrival step on a filled day. Plan, then measure, move, look again; proof; rename; mark (ARCHITECTURE.md 6.2)."""
import hashlib
import math
import multiprocessing
import os
import re
import time
import tomllib
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import ffb_arrival as arrival
import ffb_store as store
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from ffb_store import BEFORE, LAST, STREAM_ID, Failed, Refused

CONTRACT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "answers.toml")
NS_PER_S = 1_000_000_000
COUNTS = ("rows", "late", "changed", "kept", "filled", "folded", "double")
LAGS = ("worst_lag_before_ms", "median_lag_before_ms", "worst_lag_after_ms", "median_lag_after_ms")
ESTIMATE = "the new arrival of a late row is an estimate (E plus the normal lag of its stream, coin and hour), not a measured time"
TABLE = pa.schema([("stream", pa.string()), ("symbol", pa.string()), ("hour", pa.int64())] + [(c, pa.int64()) for c in COUNTS]
                  + [(c, pa.float64()) for c in ("normal_lag_ms", *LAGS)], metadata={"note": ESTIMATE})
MOVED = pa.schema([("symbol", pa.string()), ("id", pa.int64()), ("E", pa.int64()), ("recv_before_ns", pa.int64()),
                   ("recv_after_ns", pa.int64())])


@dataclass
class Plan:
    """What the checks found; made before anything is written."""
    day: str
    before: str
    feed: str
    out_root: str
    late_ns: int
    marks: dict         # relative path -> sha16 of FILLED_(D).ok
    before_sha: str     # sha16 of the filled trade hour 23 of the day before, or empty when it comes from the recorder
    day_files: list     # relative paths in the day folder of the fill
    head: list
    day_lines: list
    before_lines: list

    @property
    def part(self):
        return os.path.join(self.out_root, "late_%s.part" % self.day)

    def fill_root(self, day):
        return os.path.join(self.out_root, "fill_" + day)

    def fill_day(self):
        return store.day_folder(os.path.join(self.fill_root(self.day), "feed"), self.day)


# ---------- checks, nothing written ----------
def first_day():
    """The first day allowed: the first date in real_days of the tool's contract. Rule R7 lets no date stand in the code."""
    with open(store.need(CONTRACT), "rb") as f:
        found = re.search(r"from (\d{8}) to today", tomllib.load(f).get("real_days", ""))
    if found is None:
        raise Refused("%s names no first day in real_days" % CONTRACT)
    return found.group(1)


def make_plan(day, out_root, feed, late_s):
    if not (math.isfinite(late_s) and late_s > 0):
        raise Refused("--late-s must be above 0, got %s" % late_s)
    first = first_day()
    if not first <= day <= datetime.now(timezone.utc).strftime("%Y%m%d"):
        raise Refused("%s is not a day from %s to today" % (day, first))
    out_root, feed, before = os.path.abspath(out_root), os.path.abspath(feed), store.shift(day, -1)
    store.check_root(out_root, feed)
    for name in ("late_" + day, "late_%s.part" % day):
        if os.path.lexists(os.path.join(out_root, name)):
            raise Refused("%s is there already; put it away first" % os.path.join(out_root, name))
    root, before_sha = os.path.join(out_root, "fill_" + day), ""
    marks = store.read_marks(os.path.join(root, "FILLED_%s.ok" % day))
    for rel, sha in marks.items():
        store.check_mark(root, rel, sha)
    for d, hours in ((day, range(24)), (before, (LAST,))):
        for hour in hours:
            store.need(os.path.join(store.day_folder(feed, d), "SEALED_%s%02d.ok" % (d, hour)))
    if os.path.exists(os.path.join(out_root, "fill_" + before, "FILLED_%s.ok" % before)):
        rel = os.path.join(store.day_folder("feed", before), store.hour_name("trade", LAST))
        before_sha = store.read_marks(os.path.join(out_root, "fill_" + before, "FILLED_%s.ok" % before)).get(rel, "none")
        store.check_mark(os.path.join(out_root, "fill_" + before), rel, before_sha)
    head, day_lines = store.read_manifest(feed, day)
    _, lines = store.read_manifest(feed, before)
    plan = Plan(day, before, feed, out_root, round(late_s * NS_PER_S), marks, before_sha,
                store.files_below(store.day_folder(os.path.join(root, "feed"), day)), head, day_lines,
                [line for line in lines if line["hour"] == "%s%02d" % (before, LAST)])
    for line in plan.before_lines:
        if line["kind"] == "main" or line["stream"] in STREAM_ID:
            store.need(os.path.join(feed, "sealed", line["file"]))
    for stream in STREAM_ID:
        for hour in (BEFORE, *range(24)):
            for path in hour_paths(plan, stream, hour):
                store.need(path)
    return plan


def hour_paths(plan, stream, hour):
    """The main file of a file hour, then its late parts."""
    day, name = (plan.before, store.hour_name(stream, LAST)) if hour == BEFORE else (plan.day, store.hour_name(stream, hour))
    lines = plan.before_lines if hour == BEFORE else plan.day_lines
    wanted = "%s%02d" % (day, LAST if hour == BEFORE else hour)
    parts = [os.path.join(plan.feed, "sealed", line["file"]) for line in lines
             if line["stream"] == stream and line["kind"] == "late" and line["hour"] == wanted]
    if hour != BEFORE:
        return [os.path.join(plan.fill_day(), name), *parts]
    filled = stream == "trade" and plan.before_sha
    feed = os.path.join(plan.fill_root(day), "feed") if filled else plan.feed
    return [os.path.join(store.day_folder(feed, day), name), *parts]


# ---------- tasks, each in a worker ----------
def rows_of(tab, stream, hour, day_ms):
    """The light columns of some rows as arrays, with lag, cell and the filled mark.

    A filled trade has no E: it counts in the UTC hour of its T, and its lag is never used (ruling 12 point 1)."""
    x: dict[str, Any] = {name: store.numbers(tab, column) for name, column in (
        ("e", "E"), ("recv", "recv_wall_ns"), ("seq", "arrival_seq"))}
    x["lag"] = x["recv"] - x["e"] * store.NS_PER_MS
    x["filled"], clock = np.zeros(len(x["e"]), dtype=bool), x["e"]
    if stream == "trade":
        t = store.numbers(tab, "T")
        x["filled"] = arrival.filled_rows(x["recv"], t)
        clock = np.where(x["filled"], t, x["e"])
    x["cell"] = arrival.cells_of(clock, hour, day_ms)
    x["no_clock"] = store.empty(tab, "E") & ~x["filled"]
    return x


def stop_without_e(source, symbol, packs):
    """Ruling 12 point 2: only a filled trade may have an empty E; any other row would get an arrival in 1970."""
    n = sum(int(x["no_clock"].sum()) for x in packs)
    if n:
        hour = "%d of the day before" % LAST if source.hour == BEFORE else source.hour
        raise Failed("%s %s file hour %s: rows with an empty E that are not filled trades: %d" % (source.stream, symbol, hour, n))


def sharing(sources, cell, day_ms, symbol):
    """The file hours that can hold rows of a coin in this cell: its own, and a neighbour whose E reaches in.

    A filled trade needs no look at the neighbours: trade files are cut by T, so it stands in the file hour it counts in."""
    low = store.ANY[0] if cell == 0 else day_ms + cell * arrival.HOUR_MS
    high = store.ANY[1] if cell == LAST - 1 else day_ms + (cell + 1) * arrival.HOUR_MS - 1
    return [s for s in sources if s.hour == cell or (cell not in (BEFORE, LAST) and s.hour not in (BEFORE, LAST)
                                                     and s.reaches(symbol, "E", low, high))]


def measure(job):
    """One stream and cell: counts and lags as they came, and the normal lag of every coin."""
    sources, cell, day_ms, late_ns = job
    store.low_priority()
    reader, rows, on_time, late_coins = store.Reader(), {}, {}, []
    for symbol in sorted(set().union(*(s.symbols() for s in sources))):
        lags: list[np.ndarray] = []
        row: dict[str, Any] = {name: 0 for name in (*COUNTS, "over")}
        for source in sharing(sources, cell, day_ms, symbol):
            columns = store.light_columns(source.stream, bool(source.parts))
            tab, main_rows, doubles = reader.folded(source, symbol, columns)
            x = rows_of(tab, source.stream, source.hour, day_ms)
            twice = [rows_of(d, source.stream, source.hour, day_ms) for d in doubles]
            if source.hour == cell:
                stop_without_e(source, symbol, [x, *twice])
            here, late = x["cell"] == cell, (x["lag"] > late_ns) & ~x["filled"]
            if source.hour == cell and late.any():
                late_coins.append(symbol)
            row["rows"] += int(here.sum())
            row["late"] += int((here & late).sum())
            row["filled"] += int((here & x["filled"]).sum())
            row["folded"] += int(here[main_rows:].sum())
            row["double"] += sum(int((d["cell"] == cell).sum()) for d in twice)
            row["over"] += int((here & late & (x["recv"] >= (day_ms + 24 * arrival.HOUR_MS) * store.NS_PER_MS)).sum())
            lags.append(x["lag"][here & ~x["filled"]])
        if row["rows"] or row["double"]:
            own = np.concatenate(lags)
            row["worst_lag_before_ms"], row["median_lag_before_ms"] = arrival.worst_and_median_ms(own)
            rows[symbol], on_time[symbol] = row, own[own <= late_ns]
    for symbol, normal in arrival.normal_lags(on_time).items():
        rows[symbol]["normal_ns"] = normal
    return rows, late_coins


def new_arrivals(reader, sources, source, symbol, normal, day_ms, late_ns):
    """{place in the folded hour: new arrival} of one coin's moved rows, and the number of moved rows per cell.

    Only a late row can be held back by rows in front of it, so from the neighbours only arrivals in the span of the late rows count."""
    def read(s):
        tab, _, _ = reader.folded(s, symbol, store.light_columns(s.stream, bool(s.parts)))
        x = rows_of(tab, s.stream, s.hour, day_ms)
        lag = np.full(len(x["e"]), arrival.NO_LAG, dtype=np.int64)
        for cell in np.unique(x["cell"]).tolist():
            if normal.get((cell, symbol)) is not None:
                lag[x["cell"] == cell] = normal[(cell, symbol)]
        x["wanted"], x["go"] = arrival.wanted_arrival(x["e"], x["recv"], (x["lag"] > late_ns) & ~x["filled"], lag)
        return x

    x = read(source)
    if not x["go"].any():
        return None
    low, high = int(x["wanted"][x["go"]].min()), int(x["recv"][x["go"]].max())
    span = np.flatnonzero(~x["filled"] & (x["recv"] >= low) & (x["recv"] <= high))
    packs = [[x[c][span] for c in ("wanted", "recv", "seq")]]
    for other in sources if source.hour != BEFORE else []:
        if other is not source and other.reaches(symbol, "recv_wall_ns", low, high):
            y = read(other)
            near = ~y["filled"] & (y["recv"] >= low) & (y["recv"] <= high)
            packs.append([y[c][near] for c in ("wanted", "recv", "seq")])
    new = arrival.settle(*(np.concatenate(column) for column in zip(*packs, strict=True)))[:len(span)]
    whole, own = x["recv"].copy(), ~x["filled"]
    whole[span] = new
    if not arrival.order_holds(whole[own], x["recv"][own], x["seq"][own]):
        raise Failed("%s %s file hour %s: the order of the recorder's rows does not hold" % (source.stream, symbol, source.hour))
    moved = new != x["recv"][span]
    cells, counts = np.unique(x["cell"][span][moved], return_counts=True)
    return span[moved], new[moved],dict(zip(cells.tolist(), counts.tolist(), strict=True))


def digest(tab, stream):
    """One number for the ids, E, arrival and order of a coin's rows."""
    mark = hashlib.sha256()
    for column in dict.fromkeys((STREAM_ID[stream], "E", "recv_wall_ns", "arrival_seq")):
        mark.update(store.numbers(tab, column).tobytes())
    return mark.hexdigest()


def move(job):
    """One file hour with late rows or late parts: its new arrivals, the hour written anew and read back. None when nothing moved."""
    sources, hour, late_coins, normal, day_ms, late_ns, path, side_path = job
    store.low_priority()
    reader, source = store.Reader(), next(s for s in sources if s.hour == hour)
    found = {c: new_arrivals(reader, sources, source, c, normal, day_ms, late_ns) for c in late_coins}
    plans = {symbol: got for symbol, got in found.items() if got is not None and len(got[0])}
    reader, marks, side, folded_rows = store.Reader(), {}, [], 0
    if not plans and not any(reader.folded(source, s, store.light_columns(source.stream, True))[0].num_rows
                             > reader.coin(source.main, s, ["symbol"]).num_rows for p in source.parts for s in p_symbols(p)):
        return None
    schema = pq.ParquetFile(source.main.path).schema_arrow
    with store.hour_writer(path, schema) as out:
        for symbol in sorted(source.symbols()):
            tab, main_rows, _ = reader.folded(source, symbol)
            folded_rows += tab.num_rows - main_rows
            if symbol in plans:
                places, new, _ = plans[symbol]
                recv = store.numbers(tab, "recv_wall_ns")
                picked = tab.select(list(dict.fromkeys(("E", STREAM_ID[source.stream])))).take(pa.array(places))
                side.append(pa.table([pa.array([symbol] * len(places), pa.string()), store.numbers(picked, STREAM_ID[source.stream]),
                                      store.numbers(picked, "E"), recv[places], new], schema=MOVED))
                recv[places] = new
                at = schema.get_field_index("recv_wall_ns")
                tab = tab.set_column(at, schema.field(at), pa.array(recv))
            marks[symbol] = digest(tab, source.stream)
            out.write_table(tab, row_group_size=max(tab.num_rows, 1))
    layout = prove(path, source, marks)
    if side:
        with store.hour_writer(side_path, MOVED) as out:
            out.write_table(pa.concat_tables(side).combine_chunks())
    changed = {(cell, symbol): n for symbol, (_, _, cells) in plans.items() for cell, n in cells.items()}
    return layout, store.sha16(path), folded_rows, changed


def p_symbols(layout):
    return sorted({symbol for symbol, _ in layout.spans})


def prove(path, source, marks):
    """Reads an hour back from the disk: every coin's ids, count, arrivals and order are what was worked out."""
    layout, reader = store.layout_of(path), store.Reader()
    for symbol, mark in marks.items():
        if digest(reader.coin(layout, symbol, store.light_columns(source.stream, True)), source.stream) != mark:
            raise Failed("%s %s file hour %s: the rows on the disk are not the rows worked out, %s" % (
                source.stream, symbol, source.hour, path))
    return layout


def look_again(job):
    """The lags after the move, for the coins of one cell in which a row moved."""
    sources, cell, symbols, day_ms = job
    store.low_priority()
    reader, out = store.Reader(), {}
    for symbol in symbols:
        lags = []
        for source in sharing(sources, cell, day_ms, symbol):
            columns = store.light_columns(source.stream, False)
            x = rows_of(reader.coin(source.main, symbol, columns), source.stream, source.hour, day_ms)
            lags.append(x["lag"][(x["cell"] == cell) & ~x["filled"]])
        out[symbol] = arrival.worst_and_median_ms(np.concatenate(lags))
    return out


# ---------- the run ----------
def timed(task, job):
    """(what the task gives, its seconds, its CPU seconds)."""
    wall, cpu = time.monotonic(), time.thread_time()
    return task(job), time.monotonic() - wall, time.thread_time() - cpu


class Crew:
    """Four worker processes; threads where no process can be started."""

    def __init__(self):
        try:
            self.pool = ProcessPoolExecutor(store.WORKERS, mp_context=multiprocessing.get_context("spawn"))
            self.pool.submit(store.low_priority).result()
        except OSError as error:
            print("no worker process can start (%s): going on in threads" % error)
            self.pool = ThreadPoolExecutor(store.WORKERS)

    def run(self, task, jobs, weights):
        """{key: result} of {key: job}, the heaviest first; prints what the stage took (rule R6)."""
        start = time.monotonic()
        waiting = {key: self.pool.submit(timed, task, jobs[key]) for key in sorted(jobs, key=lambda k: -weights[k])}
        done = {key: waiting[key].result() for key in jobs}
        print("%s: %d tasks, %.0f s; in the workers %.0f s, CPU %.0f s" % (
            task.__name__, len(jobs), time.monotonic() - start, sum(d[1] for d in done.values()), sum(d[2] for d in done.values())),
            flush=True)
        return {key: got for key, (got, _, _) in done.items()}

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.pool.shutdown(cancel_futures=True)


def run_late(day, out_root, feed, late_s):
    start = time.monotonic()
    plan = make_plan(day, out_root, feed, late_s)
    day_ms = store.day_ms(day)
    os.environ["MallocLargeCache"] = "0"        # for the workers: macOS kept 1.4 GB of freed arrays in the largest one (ruling 8 point 7)
    with Crew() as crew:
        paths = {(s, h): hour_paths(plan, s, h) for s in STREAM_ID for h in (BEFORE, *range(24))}
        each = {p: p for files in paths.values() for p in files}
        layouts = crew.run(store.layout_of, each, {p: os.path.getsize(p) for p in each})
        sources = {s: [store.Source(s, h, layouts[paths[(s, h)][0]], [layouts[p] for p in paths[(s, h)][1:]])
                       for h in (BEFORE, *range(24))] for s in STREAM_ID}
        weights = {key: sum(os.path.getsize(p) for p in files) for key, files in paths.items()}
        measured = crew.run(measure, {(s, h): (near(sources[s], h), h, day_ms, plan.late_ns) for s, h in paths}, weights)
        os.makedirs(plan.part)
        written = move_hours(plan, crew, sources, measured, weights, day_ms)
        after(plan, crew, sources, measured, written, weights, day_ms)
    table = cells_table(measured)
    sizes = lay_out(plan, written, table)
    done = os.path.join(plan.out_root, "late_" + day)
    known = {os.path.relpath(layout.path, plan.part): sha for layout, sha, _, _ in written.values()}
    marks = [(known.get(rel) or store.sha16(os.path.join(plan.part, rel)), rel) for rel in sizes]
    os.rename(plan.part, done)
    with open(os.path.join(done, "LATE_%s.ok" % day), "w") as f:
        f.writelines("%s  %s\n" % pair for pair in marks)
    tell(plan, late_s, measured, table, done)
    total = {c: sum(table[c].to_pylist()) for c in COUNTS}
    print("LATE %s done: %s; %d hours written anew, %.2f GB written, %.0f s" % (
        day, ", ".join("%s %d" % pair for pair in total.items()), len(written), sum(sizes.values()) / 1e9, time.monotonic() - start))


def near(sources, hour):
    """Hour 23 of either day stands alone; the other hours can share rows with each other."""
    return [s for s in sources if s.hour == hour] if hour in (BEFORE, LAST) else [s for s in sources if 0 <= s.hour < LAST]


def new_path(plan, stream, hour):
    day, hour = (plan.before, LAST) if hour == BEFORE else (plan.day, hour)
    return os.path.join(store.day_folder(os.path.join(plan.part, "feed"), day), store.hour_name(stream, hour))


def move_hours(plan, crew, sources, measured, weights, day_ms):
    """{(stream, file hour): (layout, sha16, folded rows, moved rows per cell and coin)} of the hours written anew."""
    jobs = {}
    for (stream, hour), (_, late_coins) in measured.items():
        source = next(s for s in sources[stream] if s.hour == hour)
        if late_coins or source.parts:
            normal = {(h, c): row["normal_ns"] for (s, h), (rows, _) in measured.items() if s == stream for c, row in rows.items()}
            side = os.path.join(plan.part, "LATE_ROWS", store.hour_name(stream, hour))
            jobs[(stream, hour)] = (sources[stream], hour, late_coins, normal, day_ms, plan.late_ns, new_path(plan, stream, hour), side)
    return {key: got for key, got in crew.run(move, jobs, weights).items() if got is not None}


def after(plan, crew, sources, measured, written, weights, day_ms):
    """Adds kept, changed and the lags after the move to the measured cells."""
    for rows, _ in measured.values():
        for row in rows.values():
            row["kept"] = row["late"] if row["normal_ns"] is None else 0
            row["worst_lag_after_ms"], row["median_lag_after_ms"] = row["worst_lag_before_ms"], row["median_lag_before_ms"]
    again = {}
    for (stream, _), (_, _, _, changed) in written.items():
        for (cell, symbol), n in changed.items():
            measured[(stream, cell)][0][symbol]["changed"] += n
            again.setdefault((stream, cell), set()).add(symbol)
    fresh = {s: [store.Source(s, x.hour, written[(s, x.hour)][0] if (s, x.hour) in written else x.main, []) for x in sources[s]]
             for s in sources}
    jobs = {key: (near(fresh[key[0]], key[1]), key[1], sorted(symbols), day_ms) for key, symbols in again.items()}
    for key, lags in crew.run(look_again, jobs, weights).items():
        for symbol, pair in lags.items():
            measured[key][0][symbol]["worst_lag_after_ms"], measured[key][0][symbol]["median_lag_after_ms"] = pair


def cells_table(measured):
    rows = []
    for (stream, hour), (cells, _) in measured.items():
        for symbol, row in cells.items():
            normal = None if row["normal_ns"] is None else row["normal_ns"] / store.NS_PER_MS
            rows.append(dict(row, stream=stream, symbol=symbol, hour=hour, normal_lag_ms=normal))
    rows.sort(key=lambda r: (r["stream"], r["symbol"], r["hour"]))
    return pa.Table.from_pylist(rows, schema=TABLE)


def lay_out(plan, written, table):
    """Links, the two MANIFEST.tsv, the marks and LATE_(D).parquet; gives {relative path: bytes} of every file written."""
    sealed = os.path.join(plan.part, "feed", "sealed")
    folder = store.day_folder(os.path.join(plan.part, "feed"), plan.day)
    late_lines = [line for line in plan.day_lines if line["kind"] == "late" and line["stream"] in STREAM_ID]
    left_out = {line["file"] for line in late_lines}
    own_manifest = bool(late_lines) or any(hour != BEFORE for _, hour in written)
    for rel in plan.day_files:
        name = os.path.join("day=" + plan.day, rel)
        if name not in left_out and not (own_manifest and rel == "MANIFEST.tsv") and not os.path.exists(os.path.join(sealed, name)):
            store.link(os.path.join(plan.fill_day(), rel), os.path.join(folder, rel))
    if own_manifest:
        lines = [dict(line) for line in plan.day_lines if line["file"] not in left_out]
        for line in lines:
            sha = plan.marks.get(os.path.join("feed", "sealed", line["file"]))
            if sha is not None:
                line.update(sha16=sha, rows=str(pq.ParquetFile(os.path.join(sealed, line["file"])).metadata.num_rows))
            correct(line, written, int(line["hour"][-2:]))
        store.write_manifest(os.path.join(folder, "MANIFEST.tsv"), plan.head, lines)
    folder = store.day_folder(os.path.join(plan.part, "feed"), plan.before)
    lines = [dict(line) for line in plan.before_lines if line["kind"] == "main"]
    for line in lines:
        path, source = os.path.join(sealed, line["file"]), os.path.join(plan.feed, "sealed", line["file"])
        if line["stream"] in STREAM_ID:
            source = hour_paths(plan, line["stream"], BEFORE)[0]
        if not os.path.exists(path):
            store.link(source, path)
        if line["stream"] == "trade" and plan.before_sha:
            line.update(sha16=plan.before_sha, rows=str(pq.ParquetFile(source).metadata.num_rows))
        correct(line, written, BEFORE)
    store.write_manifest(os.path.join(folder, "MANIFEST.tsv"), plan.head, lines)
    mark = "SEALED_%s%02d.ok" % (plan.before, LAST)
    store.link(os.path.join(store.day_folder(plan.feed, plan.before), mark), os.path.join(folder, mark))
    pq.write_table(table, os.path.join(plan.part, "LATE_%s.parquet" % plan.day), compression="zstd")
    return {rel: os.path.getsize(os.path.join(plan.part, rel)) for rel in store.files_below(plan.part)
            if not os.path.islink(os.path.join(plan.part, rel))}


def correct(line, written, hour):
    """The MANIFEST line of an hour written anew: its own sha16 and rows, late_rows = the rows folded in."""
    if line["kind"] == "main" and (line["stream"], hour) in written:
        layout, sha, folded, _ = written[(line["stream"], hour)]
        line.update(sha16=sha, rows=str(layout.rows), late_rows=str(folded))


# ---------- the printed lines ----------
def tell(plan, late_s, measured, table, done):
    """What the caller must know and what changes no exit code (rulings 3 and 4)."""
    home = os.path.join(plan.out_root, "late_" + plan.before)
    if not os.path.exists(os.path.join(home, "LATE_%s.ok" % plan.before)):
        print("NOTE: LATE_%s.ok is not there: the day before did not go through late in this out-root" % plan.before)
    if not plan.before_sha:
        path = os.path.join(store.day_folder(os.path.join(done, "feed"), plan.before), store.hour_name("trade", LAST))
        recv = store.numbers(pq.ParquetFile(path).read(columns=["recv_wall_ns"]), "recv_wall_ns")
        print("NOTE: trade hour %d of %s was read from the recorder, FILLED_%s.ok is not there; trades of that hour that now arrive at or "
              "after midnight and can be in both days: %d" % (LAST, plan.before, plan.before,
                                                             int((recv >= store.day_ms(plan.day) * store.NS_PER_MS).sum())))
    for stream in STREAM_ID:
        for symbol, row in measured[(stream, LAST - 1)][0].items():
            if row["kept"] and row["over"]:
                print("NOTE: %s %s: rows of hour %d with no normal lag that keep an arrival at or after midnight: %d" % (
                    stream, symbol, LAST - 1, row["over"]))
    path = os.path.join(home, "LATE_%s.parquet" % plan.before)
    if os.path.exists(path):
        names = ("folded", "double", "normal_lag_ms")
        then, now = ({(r["stream"], r["symbol"]): r for r in rows if r["hour"] == hour} for rows, hour in (
            (pq.ParquetFile(path).read(columns=["stream", "symbol", "hour", *names]).to_pylist(), LAST), (table.to_pylist(), BEFORE)))
        for key in sorted(set(then) | set(now)):
            old, new = ([side[key][n] for n in names] if key in side else ["none"] * len(names) for side in (then, now))
            if old != new:
                pairs = [x for x in zip(names, old, new, strict=True) if x[1] != x[2]]
                print("NOTE: hour %d of %s differs for %s %s: %s (this run has --late-s %s)" % (
                    LAST, plan.before, *key, "; ".join("%s was %s, is %s" % x for x in pairs), late_s))
