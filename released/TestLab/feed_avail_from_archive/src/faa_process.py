"""L4 one stream-hour: the released twin seals it again from the run's view, its clocks become the side files and rows.

Copied from av_l5_process.py of the present edition: the parts' root (the view) is apart from the sealed root, and nothing is written
before every signed file of the stream has its twin."""
import os
import shutil

from faa_base import file_sha256
from faa_inputs import key_counts

SETTINGS = '{"avail": "v17_3"}'


def make(twin, store, sealed, run, hour, signed, code_sha16):
    """writes the side file and then the row of each signed file of one stream: {rows, keys_missing, keys_extra} summed over them"""
    stream = signed[0].stream
    key = list(twin.B.BLOCKS[stream].key)
    clocks = [name for name, _ in twin.NEW_COLS]
    for s in signed:
        if file_sha256(os.path.join(sealed, s.file))[:16] != s.sha16:
            raise RuntimeError('the signed file %s differs from its sha16 in the MANIFEST' % s.file)
    made = os.path.join(run, 'twin')
    try:
        twin.seal_hour_v16(os.path.join(run, 'view'), made, stream, hour, SETTINGS, code_sha16, os.path.join(run, 'spill'))
        files = {s: os.path.join(made, 'sealed', s.file) for s in signed}
        for s, path in files.items():
            if not os.path.isfile(path):
                raise RuntimeError('the twin made no file for the signed file ' + s.file)
        total = {'rows': 0, 'keys_missing': 0, 'keys_extra': 0}
        for s, path in files.items():
            keys_signed, keys_made, missing, extra = key_counts(os.path.join(sealed, s.file), path, key)
            name, sha16, rows = store.side_file(path, s, key, clocks, twin.S0.WRITER)
            store.add_row(s, (name, sha16, rows, keys_signed, keys_made, missing, extra), code_sha16)
            total = {'rows': total['rows'] + rows, 'keys_missing': total['keys_missing'] + missing, 'keys_extra': total['keys_extra'] + extra}
        return total
    finally:
        shutil.rmtree(made, ignore_errors=True)
