"""L1 base: loads the released seal twin from --twin, the one-batch reader and the names every layer shares.

Copied from av_l0_base.py of the present edition (LIVE_FEED_V1_10_6); the twin's folder is an argument here."""
import hashlib
import importlib
import os
import sys
from typing import NamedTuple

os.environ.setdefault('ARROW_DEFAULT_MEMORY_POOL', 'system')       # before pyarrow: freed memory goes back to the system
import pyarrow as pa

TWIN_FILE = 'feed_v16_seal.py'
HEAD = ('stream', 'hour', 'kind', 'file', 'sha16', 'rows', 'keys_signed', 'keys_avail', 'keys_missing', 'keys_extra', 'signed_file',
        'signed_sha16', 'code_sha16', 'written_utc')
DONE, FAILED, REFUSED_TAR = 'DONE', 'FAILED', 'REFUSED_TAR'
NOT_READY, NO_PARTS, NOTHING = 'ARCHIVE_NOT_READY', 'NO_LIVE_PARTS', 'NOTHING_MISSING'


class Signed(NamedTuple):
    """one line of the signed MANIFEST, the columns this tool reads"""
    stream: str
    hour: str
    kind: str
    file: str
    sha16: str
    source_parts: str


class Stop(NamedTuple):
    """why a stream-hour is not made: the result word and the reason"""
    word: str
    reason: str


def file_sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 22), b''):
            digest.update(block)
    return digest.hexdigest()


def load_twin(folder):
    """the released seal of that folder, unchanged but for its part reader (one declared batch in memory, as in the present edition)"""
    sys.dont_write_bytecode = True                                  # nothing is written into the release
    sys.path.insert(0, os.path.abspath(folder))
    sys.modules.pop('feed_v16_seal', None)
    twin = importlib.import_module('feed_v16_seal')
    vars(twin)['_stamped_batches'] = batch_reader(twin.R)
    return twin


def batch_reader(reader):
    def stamp(batch, declared, role):
        rows = batch.num_rows
        return batch.append_column('declared_ns', declared).append_column('role', pa.repeat(pa.scalar(role, pa.string()), rows))

    def stamped_batches(path, role):
        """declared batches first, each with the wall time of the fsync line that declared it, then complete undeclared ones with null"""
        state = reader.new_state()
        with pa.OSFile(path, 'rb') as source:
            for wall, through, _rows, _held in reader.new_fsync_lines(path, state):
                while state['batches'] < through:
                    found, state['schema'], state['off'] = reader.read_declared_batches(source, state['off'], 1, state['schema'])
                    state['batches'] += 1
                    yield stamp(found[0], pa.repeat(pa.scalar(wall, pa.int64()), found[0].num_rows), role)
        for n, batch in enumerate(reader.iter_segment_batches(path)):
            if n >= state['batches']:
                yield stamp(batch, pa.nulls(batch.num_rows, pa.int64()), role)
    return stamped_batches
