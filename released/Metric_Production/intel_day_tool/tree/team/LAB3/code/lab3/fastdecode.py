"""lab3/fastdecode.py (LAB2 took it in, 19 Oct 2026, as LAB1 asked 13:45:49Z): the numpy path of binfmt.decode_block. The code below this
head is LAB1's team/LAB3/LAB1/code/fastdecode_v2.py f8e55ef31989b5b6 byte for byte (its head kept as the comment lines below). Tests:
tests/test_fastdecode_v1.py (equal to decode_block cell for cell, nulls in every column). numpy only; the stdlib path stays binfmt."""
# LAB1 head: fastdecode_v2.py (LAB1, phase 4, 19 Oct 2026; LAB4 R3 VERDICT 13:37:54Z: 5 s codes 132 to 361 ms, 'numpy frombuffer + cumsum when numpy
# is present', ARCH 6.1). The numpy path of LAB2's lab3/binfmt.py decode_block (live edition 13c5fe24), same block format as the LIVE lab3/binfmt.py 13c5fe24 (team/LAB3/code/lab3: value_bits has its own null bitmap), only the fields asked:
# decode_np(block, fields=('as_of_us', 'value_f64')) -> dict of numpy arrays, nulls as a bool mask '<field>_null' (as_of, known_at, kind,
# stale) and text as (codes uint32, words list). Equal to binfmt.decode_block cell for cell (test in check_fastdecode_v1.py). numpy only;
# the stdlib path stays LAB2's (the VM has no numpy).
import struct, zlib
import numpy as np
BHEAD = struct.Struct('<2sI')
ALL = ('as_of_us', 'known_at_us', 'value_f64', 'value_bits', 'value_kind', 'stale', 'value_txt', 'empty_reason', 'flags')

def _bitmap(b, n, at):
    if b[at] == 0:
        return None, at + 1
    m = np.frombuffer(b, np.uint8, (n + 7) // 8, at + 1)
    return np.unpackbits(m, bitorder='little')[:n].astype(bool), at + 1 + (n + 7) // 8

def decode_np(block, fields=('as_of_us', 'value_f64')):
    magic, n = BHEAD.unpack_from(block, 0)
    if magic != b'B1':
        raise ValueError('not a lab3 block')
    b = zlib.decompress(block[BHEAD.size:]); at = 0; out = {'rows': n}; want = set(fields)
    nul, at = _bitmap(b, n, at); st = np.frombuffer(b, '<i8', n, at); at += 8 * n
    a0 = np.cumsum(st, dtype=np.int64)
    if want & {'as_of_us', 'known_at_us'}:
        out['as_of_us'] = a0
        if nul is not None: out['as_of_us_null'] = nul
    nul, at = _bitmap(b, n, at)
    if 'known_at_us' in want:
        out['known_at_us'] = np.frombuffer(b, '<i8', n, at) + a0
        if nul is not None: out['known_at_us_null'] = nul
    at += 8 * n
    nul, at = _bitmap(b, n, at)
    if want & {'value_f64', 'value_bits'} and nul is not None:
        out['value_null'] = nul
    if want & {'value_f64', 'value_bits'}:
        vb = np.frombuffer(b, '<u8', n, at)
        if 'value_bits' in want: out['value_bits'] = vb
        if 'value_f64' in want: out['value_f64'] = vb.view('<f8')
    at += 8 * n
    for c in ('value_kind', 'stale'):
        nul, at = _bitmap(b, n, at)
        if c in want:
            out[c] = np.frombuffer(b, np.int8, n, at)
            if nul is not None: out[c + '_null'] = nul
        at += n
    for c in ('value_txt', 'empty_reason', 'flags'):
        (nw,) = struct.unpack_from('<I', b, at); at += 4
        lens = np.frombuffer(b, '<u4', nw, at); at += 4 * nw
        if c in want:
            words = [None]; p = at
            for ln in lens.tolist():
                words.append(b[p:p + ln].decode('utf-8')); p += ln
        at += int(lens.sum()) if nw else 0
        if c in want:
            out[c] = (np.frombuffer(b, '<u4', n, at), words)
        at += 4 * n
    if at != len(b):
        raise ValueError('block has %d trailing bytes' % (len(b) - at))
    return out
