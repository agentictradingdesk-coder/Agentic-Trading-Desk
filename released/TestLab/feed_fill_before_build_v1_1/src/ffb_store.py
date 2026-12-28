"""Files of the recorder, the fill and the late day: layouts, coin by coin reading, late parts, marks, MANIFEST.tsv, links."""
import ctypes
import hashlib
import os
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

# stream of the recorder -> its id column (ARCHITECTURE.md 5.2: the two without an id of their own go by arrival_seq)
STREAM_ID = {"trade": "t", "bookTicker": "u", "depth": "u", "depth5": "u", "markPrice": "arrival_seq", "forceOrder": "arrival_seq"}
LIVE_FOLDERS = ("feed_union_y26", "lab_days")
WORKERS = 4
NS_PER_MS = 1_000_000
BEFORE = -1             # the cell and file hour that stands for hour 23 of the day before
LAST = 23
ANY = (-(1 << 63), (1 << 63) - 1)
QOS_CLASS = (0x15, -4)     # ruling metrics_complete_check_9: just under the live jobs, disk not braked


class Refused(Exception):
    """Input or a root that does not fit: exit 2, nothing written."""


class Failed(Exception):
    """A proof or a called program failed: exit 3, the .part folder stays."""


def low_priority():
    """Puts the calling thread just under every live job."""
    answer = ctypes.CDLL("/usr/lib/libSystem.B.dylib").pthread_set_qos_class_self_np(*QOS_CLASS)
    if answer != 0:
        raise Failed("the priority call gave %s, not 0" % answer)


def day_start(day):
    return datetime.strptime(day, "%Y%m%d").replace(tzinfo=timezone.utc)


def shift(day, n):
    return (day_start(day) + timedelta(days=n)).strftime("%Y%m%d")


def day_ms(day):
    return int(day_start(day).timestamp()) * 1000


def sha16(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()[:16]


def hour_name(stream, hour):
    return os.path.join(stream, "hour=%02d.parquet" % hour)


def day_folder(feed, day):
    return os.path.join(feed, "sealed", "day=" + day)


def need(path):
    """The path, when it leads to something; a link to no file is a refusal."""
    if not os.path.exists(path):
        raise Refused("%s is not there" % path)
    return path


def files_below(root):
    """Relative paths of every file or link to a file below a folder, sorted; a link to no file is a refusal."""
    found = [os.path.relpath(os.path.join(top, name), root) for top, _, names in os.walk(root) for name in names]
    for rel in sorted(found):
        need(os.path.join(root, rel))
    return sorted(found)


def check_root(path, feed=None):
    """Refuses a root in a live folder, and one in or around the recorder's."""
    real = os.path.realpath(path)
    if set(real.split(os.sep)) & set(LIVE_FOLDERS):
        raise Refused("%s lies in a live folder" % path)
    if feed is not None:
        other = os.path.realpath(feed)
        if os.path.commonpath([real, other]) in (real, other):
            raise Refused("%s lies in, or around, the recorder's root %s" % (path, feed))


def link(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    os.symlink(os.path.realpath(src), dst)


def read_marks(path):
    """{relative path: sha16} of a FILLED_ or LATE_ mark."""
    with open(need(path)) as f:
        pairs = [line.rstrip("\n").split(None, 1) for line in f if line.strip()]
    return {rel: sha for sha, rel in pairs}


def check_mark(root, rel, sha):
    path = need(os.path.join(root, rel))
    got = sha16(path)
    if got != sha:
        raise Refused("%s has sha16 %s, its mark says %s" % (path, got, sha))
    return path


def read_manifest(feed, day):
    """(column names, one dict per line) of a day's MANIFEST.tsv."""
    with open(need(os.path.join(day_folder(feed, day), "MANIFEST.tsv"))) as f:
        rows = [line.rstrip("\n").split("\t") for line in f if line.strip()]
    return rows[0], [dict(zip(rows[0], row, strict=False)) for row in rows[1:]]


def write_manifest(path, head, lines):
    with open(path, "w") as f:
        f.writelines("\t".join(row) + "\n" for row in [head] + [[line[c] for c in head] for line in lines])


# ---------- one parquet file ----------
@dataclass
class Layout:
    """Which row groups hold a coin, and the span of E and of the arrival there. groups is None when coins share a group."""
    path: str
    rows: int
    groups: dict | None
    spans: dict = field(default_factory=dict)

    def reaches(self, symbol, column, low, high):
        """Can the coin have a value of the column in [low, high]?"""
        first, last = self.spans.get((symbol, column), (1, 0))
        return first <= last and first <= high and last >= low


@dataclass
class Source:
    """One file hour of a stream: its main file and its late parts."""
    stream: str
    hour: int
    main: Layout
    parts: list

    def files(self):
        return [self.main, *self.parts]

    def symbols(self):
        return {symbol for layout in self.files() for symbol, _ in layout.spans}

    def reaches(self, symbol, column, low, high):
        return any(layout.reaches(symbol, column, low, high) for layout in self.files())


def _ends(group, place, other):
    """(smallest, largest) of a column in a row group by the footer; None when every value is empty; other when it does not say."""
    stats = group.column(place).statistics
    if stats is not None and stats.has_null_count and stats.null_count == group.num_rows:
        return None
    return (stats.min, stats.max) if stats is not None and stats.has_min_max else other


def layout_of(path):
    """Reads the footer, and the symbol column only when coins share a row group."""
    pf = pq.ParquetFile(path)
    meta = [(k, pf.metadata.row_group(k)) for k in range(pf.metadata.num_row_groups)]
    meta = [(k, group) for k, group in meta if group.num_rows]
    ends = {k: _ends(group, _flat_place(pf, "symbol"), (None, "")) or (None, "") for k, group in meta}
    spans, groups = {}, {}
    if all(low == high for low, high in ends.values()):
        owner = {k: [low] for k, (low, _) in ends.items()}
        for k, (low, _) in ends.items():
            groups.setdefault(low, []).append(k)
    else:
        groups, names = None, pf.read(columns=["symbol"], use_threads=False)["symbol"].unique().to_pylist()
        owner = {k: names for k, _ in meta}
    for column in ("E", "recv_wall_ns"):
        place = _flat_place(pf, column)
        for k, group in meta:
            span = _ends(group, place, ANY)
            if span is None:        # filled trades only: their E is empty, they count by T in their own file hour
                continue
            low, high = span
            for symbol in owner[k]:
                old = spans.get((symbol, column), (low, high))
                spans[(symbol, column)] = (min(old[0], low), max(old[1], high))
    return Layout(path, pf.metadata.num_rows, groups, spans)


def _flat_place(pf, column):
    """Place of a column among the stored leaves; list columns make it differ from its place in the schema."""
    return next(k for k in range(len(pf.schema)) if pf.schema.column(k).path == column)


class Reader:
    """Reads the rows of one coin; keeps files open, and a file whose coins share groups in memory, as long as it lives."""

    def __init__(self):
        self.open, self.split = {}, {}

    def coin(self, layout, symbol, columns=None):
        if layout.path not in self.open:
            self.open[layout.path] = pq.ParquetFile(layout.path)
        pf = self.open[layout.path]
        if layout.groups is not None:
            return pf.read_row_groups(layout.groups.get(symbol, []), columns=columns, use_threads=False)
        key = (layout.path, tuple(columns or ()))
        if key not in self.split:
            tab = pf.read(columns=columns, use_threads=False).combine_chunks()
            coded = tab["symbol"].combine_chunks().dictionary_encode()
            codes = np.array(coded.indices.to_numpy(zero_copy_only=False), dtype=np.int64, copy=True)
            order = np.argsort(codes, kind="stable")
            cuts = np.searchsorted(codes[order], np.arange(len(coded.dictionary) + 1))
            places = {name: order[cuts[k]:cuts[k + 1]] for k, name in enumerate(coded.dictionary.to_pylist())}
            self.split[key] = (tab, places)
        tab, places = self.split[key]
        return tab.take(pa.array(places.get(symbol, np.zeros(0, dtype=np.int64))))

    def folded(self, source, symbol, columns=None):
        """(rows of the hour with the new rows of its late parts behind them, rows of the main file, the doubled rows)."""
        tab, doubles = self.coin(source.main, symbol, columns), []
        n = tab.num_rows
        for part in source.parts:
            extra = self.coin(part, symbol, columns)
            new = pa.array(_is_new(_keys(tab, source.stream), _keys(extra, source.stream)), type=pa.bool_())
            doubles.append(extra.filter(pc.call_function("invert", [new])))
            tab = pa.concat_tables([tab, extra.filter(new)])
        return tab, n, doubles


def numbers(tab, column):
    """An int64 column as its own array; an empty arrival_seq counts as -1, as the nightly's union does."""
    full = pc.call_function("coalesce", [tab[column], pa.scalar(-1, tab.schema.field(column).type)])
    return np.array(full.to_numpy(), dtype=np.int64, copy=True)


def empty(tab, column):
    """Which values of a column are empty, as an array."""
    return np.array(pc.call_function("is_null", [tab[column]]).to_numpy(), dtype=bool, copy=True)


def _keys(tab, stream):
    """What makes a row the same row (ruling 1 point 3b), the id first."""
    names = [STREAM_ID[stream]] + ([] if stream == "trade" else ["recv_wall_ns", "arrival_seq"])
    return [numbers(tab, name) for name in names]


def _is_new(held, part):
    near = np.isin(held[0], part[0])
    seen, new = set(zip(*(key[near].tolist() for key in held), strict=True)), []
    for row in zip(*(key.tolist() for key in part), strict=True):
        new.append(row not in seen)
        seen.add(row)
    return new


def light_columns(stream, with_id):
    names = ["symbol", "E", "recv_wall_ns", "arrival_seq"] + (["T"] if stream == "trade" else [])
    return names + ([STREAM_ID[stream]] if with_id and STREAM_ID[stream] not in names else [])


def hour_writer(path, schema):
    """The sealer's own settings (feed_v2_seal.py): zstd level 3, no dictionary, statistics on."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return pq.ParquetWriter(path, schema, compression="zstd", compression_level=3, use_dictionary=False, write_statistics=True)
