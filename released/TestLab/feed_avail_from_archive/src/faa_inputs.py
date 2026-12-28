"""L2 inputs: the signed MANIFEST, AVAIL.tsv, the archive folder with its receipts, and the key counts. Read only.

signed rows and key counts are copied from av_l2_inputs.py of the present edition; a row without a file is not done here."""
import contextlib
import os
import re

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from faa_base import HEAD, Signed

MANIFEST_COLUMNS = 12
TAR_NAME = re.compile(r'feed_v2_hour=(\d{10})\.tar(\.zst)?')
RECEIPT_END = '.sha256.tsv'


def read_lines(path, columns):
    """the whole lines of a tab separated file without its header; [] when it is not there"""
    if not os.path.isfile(path):
        return []
    with open(path, encoding='utf-8') as f:
        cells = [line.rstrip('\n').split('\t') for line in f][1:]
    return [c for c in cells if len(c) == columns]


class Lists:
    """the MANIFEST and AVAIL.tsv of each day, each read once a run"""

    def __init__(self, root, out):
        self.sealed, self.out = os.path.join(root, 'sealed'), out
        self.manifests, self.indexes = {}, {}

    def manifest(self, day):
        if day not in self.manifests:
            lines = read_lines(os.path.join(self.sealed, 'day=' + day, 'MANIFEST.tsv'), MANIFEST_COLUMNS)
            self.manifests[day] = [Signed._make([*c[:5], c[11]]) for c in lines]
        return self.manifests[day]

    def index(self, day):
        if day not in self.indexes:
            self.indexes[day] = read_lines(os.path.join(self.out, 'day=' + day, 'AVAIL.tsv'), len(HEAD))
        return self.indexes[day]

    def is_sealed(self, hour):
        return os.path.isfile(os.path.join(self.sealed, 'day=' + hour[:8], 'SEALED_%s.ok' % hour))

    def signed(self, hour, before):
        """the files the seal of this hour wrote: its main files and the late files of earlier hours (before: the hour before)"""
        late = '.late_by_%s.parquet' % hour
        rows = [r for day in sorted({hour[:8], before[:8]}) for r in self.manifest(day)]
        return [r for r in rows if (r.kind == 'main' and r.hour == hour) or (r.kind == 'late' and r.file.endswith(late))]

    def has_row(self, signed, with_data):
        """True when AVAIL.tsv has a line for this signed file (with_data: a line that names a side file)"""
        at, file = HEAD.index('signed_file'), HEAD.index('file')
        return any(c[at] == signed.file and (c[file] != '-' or not with_data) for c in self.index(signed.hour[:8]))


class Archive:
    """what the tar folder holds at the start of the run; empty when it cannot be read (the drive is away)"""

    def __init__(self, folder):
        self.folder, self.tars, self.receipts, self.read = folder, {}, {}, {}
        names = []
        with contextlib.suppress(OSError):
            names = os.listdir(folder)
        for name in sorted(names, reverse=True):                    # .tar after .tar.zst: the plain one is taken when both are there
            found = TAR_NAME.fullmatch(name.removesuffix(RECEIPT_END))
            if found:
                (self.receipts if name.endswith(RECEIPT_END) else self.tars)[found[1]] = os.path.join(folder, name)

    def receipt(self, hour):
        if hour not in self.read:
            self.read[hour] = read_receipt(self.receipts[hour]) if hour in self.receipts else None
        return self.read[hour]

    def changed_s(self, hour):
        """when the hour's tar was last changed, 0 without one"""
        return os.stat(self.tars[hour]).st_mtime if hour in self.tars else 0


def read_receipt(path):
    """{member: (bytes, sha256)} of one receipt, None when it cannot be read or its last line is not written yet"""
    lines = ['']
    with contextlib.suppress(OSError), open(path, encoding='utf-8') as f:
        lines = f.read().rstrip('\n').split('\n')
    cells = [line.split('\t') for line in lines if not line.startswith('#')]
    return {c[0]: (int(c[1]), c[2]) for c in cells} if lines[-1].startswith('# tar_sha256') else None


def distinct_keys(path, key):
    """the file's distinct keys; an empty cell is its own value: a flag column beside the filled one"""
    with pq.ParquetFile(path) as f:
        table = f.read(columns=key)
    columns = {}
    for name in key:
        cells = table.column(name)
        text = pa.types.is_string(cells.type) or pa.types.is_large_string(cells.type) or pa.types.is_binary(cells.type)
        columns['n|' + name] = cells.is_null()
        columns['v|' + name] = pc.call_function('coalesce', [cells, pa.scalar('' if text else 0).cast(cells.type)])
    return pa.table(columns).group_by(list(columns)).aggregate([])


def key_counts(signed_path, twin_path, key):
    """(keys signed, keys in the twin's file, signed keys the twin lacks, keys only the twin has)"""
    signed, made = distinct_keys(signed_path, key), distinct_keys(twin_path, key)
    names = signed.column_names
    return (signed.num_rows, made.num_rows, signed.join(made, keys=names, join_type='left anti').num_rows,
            made.join(signed, keys=names, join_type='left anti').num_rows)
