"""L2 readers of old_day_part_swap_v1_1: the row, the verdicts, a root's chain state and receipt, the windows, sha256.

Read only. Every value is returned as stored (days as 8 digit text, bytes as int).
"""
import hashlib
import json
import os
from pathlib import Path

import pyarrow.parquet as pq

CHUNK = 1 << 20
DAY_LEN = 8
RECEIPT_COLUMNS = ['row_kind', 'exchange', 'kind', 'symbol', 'file_day', 'source_root', 'sha256', 'bytes']


def is_day(text):
    """True for an 8 digit day YYYYMMDD"""
    return len(text) == DAY_LEN and text.isdigit()


def read_pairs(path):
    """(first, second) fields of a tab separated text file; a first line whose first field is no day is a header"""
    out = []
    for i, line in enumerate(Path(path).read_text().splitlines()):
        cells = [c.strip() for c in line.split('\t')]
        if not line.strip() or (i == 0 and not is_day(cells[0])):
            continue
        out.append((cells[0], cells[1] if len(cells) > 1 else ''))
    return out


def read_row(path):
    """the row file: [(day, root folder)] in file order"""
    return [(day, Path(root)) for day, root in read_pairs(path)]


def read_verdicts(path):
    """the verdicts file: {day: verdict word}"""
    return dict(read_pairs(path))


def read_chain_state(path, day):
    """the rows of CHAIN_STATE.tsv (day path bytes sha256 from) whose day is `day`: [(path, bytes, sha256)]"""
    out = []
    for line in Path(path).read_text().splitlines()[1:]:
        cells = [c.strip() for c in line.split('\t')]
        if len(cells) >= 4 and cells[0] == day:
            out.append((cells[1], int(cells[2]), cells[3]))
    return out


def read_receipt_inputs(path):
    """the rows of a root RECEIPT.parquet whose row_kind is input, as dicts of RECEIPT_COLUMNS"""
    rows = pq.ParquetFile(path).read(columns=RECEIPT_COLUMNS).to_pylist()
    return [r for r in rows if r['row_kind'] == 'input']


def read_windows(path):
    """STREAM_WINDOWS_V2.tsv (venue stream held_back): {(venue, stream): held back days}"""
    lines = Path(path).read_text().splitlines()
    head = [c.strip() for c in lines[0].split('\t')]
    out = {}
    for line in lines[1:]:
        cells = dict(zip(head, [c.strip() for c in line.split('\t')], strict=False))
        if cells.get('held_back', '').isdigit():
            out[(cells['venue'], cells['stream'])] = int(cells['held_back'])
    return out


def table_rows(path):
    """the rows of a tab separated table with a header line, as dicts; comment and blank lines left out"""
    lines = [ln for ln in Path(path).read_text().splitlines() if ln.strip() and not ln.startswith('#')]
    if not lines:
        return []
    head = [c.strip() for c in lines[0].split('\t')]
    return [dict(zip(head, [c.strip() for c in ln.split('\t')], strict=False)) for ln in lines[1:]]


def read_compare(path):
    """a root's COMPARE_D.tsv (part verdict ...): {part: verdict}"""
    return {r['part']: r.get('verdict', '') for r in table_rows(path) if r.get('part')}


def read_settings(path):
    """the --ready-settings file: [(name, value)] in file order, two tab separated columns, no header"""
    out = []
    for line in Path(path).read_text().splitlines():
        if line.strip() and not line.startswith('#'):
            cells = [c.strip() for c in line.split('\t')]
            out.append((cells[0], cells[1] if len(cells) > 1 else ''))
    return out


def ready_missing(path):
    """the items a year_ready READY_D_mode.tsv (step what day state rc seconds detail) reads MISSING: {(what, day)}"""
    if not Path(path).is_file():
        return set()
    return {(r.get('what', ''), r.get('day', '')) for r in table_rows(path) if r.get('state') == 'MISSING'}


def has_data_rows(path):
    """True when a table file holds a header and at least one row (comment lines left out)"""
    return Path(path).is_file() and bool(table_rows(path))


def file_sha(path):
    """(sha256 hex, bytes) of a file, read in chunks"""
    h = hashlib.sha256()
    size = 0
    with open(path, 'rb') as fh:
        for block in iter(lambda: fh.read(CHUNK), b''):
            h.update(block)
            size += len(block)
    return h.hexdigest(), size


def part_files(pdir):
    """the files of a part folder: sorted relative names"""
    out = []
    for here, _dirs, names in os.walk(pdir):
        out += [os.path.relpath(os.path.join(here, n), pdir) for n in names]
    return sorted(out)


def part_sha(pdir):
    """(sha256 over the sorted file names and file sha256, sum of the file bytes) of a part folder"""
    h = hashlib.sha256()
    total = 0
    for name in part_files(pdir):
        sha, size = file_sha(os.path.join(pdir, name))
        h.update(('%s\t%s\n' % (name, sha)).encode())
        total += size
    return h.hexdigest(), total


def part_size(pdir):
    """the bytes of a part folder, by stat only"""
    return sum(os.path.getsize(os.path.join(pdir, n)) for n in part_files(pdir))


def index_sha16(pdir):
    """sha16 of a part as lab3 names it: the first 16 hex of its index.json sha256"""
    return file_sha(Path(pdir) / 'index.json')[0][:16]


def index_inputs(pdir):
    """the inputs of a part's index.json (the store's metadata): {key: sha16}"""
    meta = json.loads((Path(pdir) / 'index.json').read_text())
    return {str(k): str(v) for k, v in (meta.get('inputs') or {}).items()}


def parts_of(day_dir):
    """{part name: folder} of the lab3 parts in a day folder (folders with index.json, no aside or unfinished copy)"""
    day_dir = Path(day_dir)
    if not day_dir.is_dir():
        return {}
    return {p.name: p for p in sorted(day_dir.iterdir())
            if p.is_dir() and not p.name.startswith('.') and '.aside_' not in p.name and (p / 'index.json').is_file()}
