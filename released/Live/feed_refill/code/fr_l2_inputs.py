"""fr_l2_inputs.py (Live/feed_refill V1.2, LIVE4 31 Oct 2026; layer L2): what the refill reads: the pinned signed library and the gate
(loaded by path from tree/), the marks file's aggTrade holes, the network (each daily file behind the gate) and the daily zips.
V1.1's load, gated_opener (run_vision_refill_v1.py), agg_holes, fetch_agg, rows_from_zip_agg (run_vision_aggrefill_v1.py), verbatim."""
import csv
import hashlib
import importlib.util
import io
import os
import zipfile

from fr_l0_base import VISION_AGG, sha16


def load(path, pin=None):
    if pin and sha16(path) != pin: raise RuntimeError('pin moved: %s is %s, want %s' % (path, sha16(path), pin))
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
    if spec is None or spec.loader is None: raise ImportError('cannot load %s' % path)      # V1.2: typed (a .py path always has both)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); return m


def gated_opener(gate_wait, opener, log):
    def op(url):
        if url.endswith('.CHECKSUM'):
            w = gate_wait(log=log)
            if w: log('GATE waited %d s before %s' % (w, url.rsplit('/', 1)[-1]))
        return opener(url)
    return op


def agg_holes(marks_path):
    """GAP rows of stream aggTrade minus the ids of FILLED/PARTIAL rows of the same symbol -> {sym: [(from, to, seen_ns)]}."""
    gaps, done = {}, {}
    with open(marks_path) as fh:
        for l in fh.read().split('\n')[1:]:
            f = l.split('\t')
            if len(f) < 6 or f[2] != 'aggTrade' or f[1] not in ('GAP', 'FILLED', 'PARTIAL'): continue
            (gaps if f[1] == 'GAP' else done).setdefault(f[3], []).append((int(f[4]), int(f[5]), int(f[0])))
    out = {}
    for s, gs in gaps.items():
        cov = sorted((a, b) for a, b, _ in done.get(s, []))
        for a, b, seen in sorted(gs):
            cur = a
            for c, d in cov:
                if d < cur or c > b: continue
                if c > cur: out.setdefault(s, []).append((cur, c - 1, seen))
                cur = max(cur, d + 1)
                if cur > b: break
            if cur <= b: out.setdefault(s, []).append((cur, b, seen))
    return out


def fetch_agg(symbol, day, cache_dir, opener):
    """-> local path of the checked zip, or None when not published (HTTP 404). Raises on a checksum mismatch."""
    url = VISION_AGG % (symbol, symbol, day); p = os.path.join(cache_dir, os.path.basename(url))
    try: want = opener(url + '.CHECKSUM').read().decode().split()[0]
    except Exception as e:
        if getattr(e, 'code', None) == 404: return None
        raise
    if not os.path.exists(p):
        tmp = p + '.part'
        with opener(url) as r, open(tmp, 'wb') as f:
            for b in iter(lambda: r.read(1 << 20), b''): f.write(b)
        os.replace(tmp, p)
    if hashlib.sha256(open(p, 'rb').read()).hexdigest() != want: raise IOError('vision checksum mismatch: %s' % p)
    return p


def rows_from_zip_agg(path, symbol, ranges, known_ns, dec):
    with zipfile.ZipFile(path) as z, z.open(z.namelist()[0]) as raw:
        for f in csv.reader(io.TextIOWrapper(raw, 'ascii')):
            if not f or not f[0].isdigit(): continue
            i = int(f[0])
            if i not in ranges: continue
            ranges.found.add(i); pm, pe = dec(f[1]); qm, qe = dec(f[2])
            yield {'symbol': symbol, 'a': i, 'p_m': pm, 'p_e': pe, 'q_m': qm, 'q_e': qe, 'f': int(f[3]), 'l': int(f[4]), 'T': int(f[5]),
                   'E': None, 'm': f[6].strip().lower() == 'true', 'src': 'vision_refill', 'recv_wall_ns': None, 'feed_known_ns': known_ns}
