"""L4 store: the side files, the rows of AVAIL.tsv, the run record and the list of refused tars.

Copied from av_l4_store.py of the present edition (what a side file holds and how it is written); here each file comes by a rename."""
import os
import time

import pyarrow as pa
import pyarrow.parquet as pq
from faa_base import FAILED, HEAD, REFUSED_TAR, file_sha256

RUN_SCHEMA = pa.schema([
    ('run_utc_s', pa.int64()), ('stream', pa.string()), ('hour', pa.string()), ('source', pa.string()), ('result', pa.string()), ('reason', pa.string()),
    ('tar_files', pa.string()), ('tar_bytes_read', pa.int64()), ('rows', pa.int64()), ('keys_missing', pa.int64()), ('keys_extra', pa.int64()),
    ('seconds_parts', pa.float64()), ('seconds_compute', pa.float64()), ('peak_memory_bytes', pa.int64()), ('hours_behind', pa.int64()),
    ('code_sha16', pa.string()), ('parts_unchecked', pa.int64())])
REFUSED_SCHEMA = pa.schema([
    ('tar', pa.string()), ('bytes', pa.int64()), ('modified_s', pa.int64()), ('member', pa.string()), ('refused_utc_s', pa.int64())])


def put_file(path, fill):
    """writes beside the file and renames, so a reader never sees half of it"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    part = path + '.part'
    with open(part, 'wb') as f:
        fill(f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(part, path)


def read_rows(path, columns):
    if not os.path.isfile(path):
        return []
    with pq.ParquetFile(path) as f:
        return f.read(columns=columns).to_pylist()


def put_rows(path, rows, schema):
    put_file(path, lambda f: pq.write_table(pa.Table.from_pylist(rows, schema=schema), f, compression='zstd'))


class Store:
    def __init__(self, out, lists, now):
        self.out, self.lists, self.now = out, lists, int(now)
        self.waiting = []                                           # run rows not yet on disk
        self.refused_path = os.path.join(out, 'REFUSED.parquet')
        self.refused = read_rows(self.refused_path, REFUSED_SCHEMA.names)

    def side_file(self, twin_path, signed, key, clocks, writer):
        """projects the twin's file to the key and clock columns: (name below out, sha16, rows)"""
        hour = 'hour=' + signed.hour[8:]
        name = os.path.join('day=' + signed.hour[:8], signed.stream, os.path.basename(signed.file).replace(hour, hour + '.avail', 1))
        # ParquetDataset is what read_table calls: the same chunks in memory, so the same bytes as the present edition
        table = pq.ParquetDataset(twin_path).read(columns=[*key, *clocks])
        path = os.path.join(self.out, name)
        put_file(path, lambda f: pq.write_table(table, f, **writer))
        return name, file_sha256(path)[:16], table.num_rows

    def add_row(self, signed, cells, code_sha16, note=''):
        """one line after those of the day; the old lines stay as they are"""
        day = signed.hour[:8]
        stamp = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(self.now)) + note
        row = [signed.stream, signed.hour, signed.kind, *[str(c) for c in cells], signed.file, signed.sha16, code_sha16, stamp]
        path = os.path.join(self.out, 'day=' + day, 'AVAIL.tsv')
        old = '\t'.join(HEAD) + '\n'
        if os.path.isfile(path):
            with open(path, encoding='utf-8') as f:
                old = f.read()
        data = old + ('' if old.endswith('\n') else '\n') + '\t'.join(row) + '\n'
        put_file(path, lambda f: f.write(data.encode()))
        self.lists.index(day).append(row)

    def run_rows(self, rows):
        self.waiting += [{'run_utc_s': self.now, **r} for r in rows]

    def write_runs(self):
        path = os.path.join(self.out, 'RUNS', 'day=%s.parquet' % time.strftime('%Y%m%d', time.gmtime(self.now)))
        put_rows(path, read_rows(path, RUN_SCHEMA.names) + self.waiting, RUN_SCHEMA)
        self.waiting = []

    def failed_hours(self, since_s):
        """{hour: when it last failed or had its tar refused} from the run records since then"""
        folder = os.path.join(self.out, 'RUNS')
        first = 'day=%s.parquet' % time.strftime('%Y%m%d', time.gmtime(since_s))
        names = [n for n in sorted(os.listdir(folder)) if n >= first and n.endswith('.parquet')] if os.path.isdir(folder) else []
        rows = [r for n in names for r in read_rows(os.path.join(folder, n), ['run_utc_s', 'hour', 'result'])]
        return {r['hour']: r['run_utc_s'] for r in rows if r['result'] in (FAILED, REFUSED_TAR)}

    def passed_over(self, tars):
        """{hour: member} of the tars on the refused list whose size and time are still the same"""
        known = {(r['tar'], r['bytes'], r['modified_s']): r['member'] for r in self.refused}
        marks = {hour: tar_mark(path) for hour, path in tars.items()} if known else {}
        return {hour: known[mark] for hour, mark in marks.items() if mark in known}

    def mark_tar(self, path, member):
        """puts a tar on the refused list, or takes it off when it was read well (member None)"""
        tar, size, modified_s = tar_mark(path)
        rows = [r for r in self.refused if r['tar'] != tar]
        if member is not None:
            rows.append({'tar': tar, 'bytes': size, 'modified_s': modified_s, 'member': member, 'refused_utc_s': self.now})
        if rows != self.refused:
            put_rows(self.refused_path, rows, REFUSED_SCHEMA)
            self.refused = rows


def tar_mark(path):
    found = os.stat(path)
    return os.path.basename(path), found.st_size, int(found.st_mtime)
