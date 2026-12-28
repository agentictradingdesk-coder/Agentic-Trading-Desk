"""ll_selffill_v2.py (live_inputs V0_14_2, LIVE4 27 Nov 2026) = ll_selffill_v1 reading the typed binary first (ll_store_v2.newest: the
sidecars and sealed parquet hours), then the text files (ll_selffill_v1), the newest of both: TEXT=0 writes no text, a restart still finds its
newest minute. V0_14_4: and the newest minute of the binary TICKS (flush writes an export row only at a fire)."""
import os
import ll_selffill_v1 as V1, ll_store_v2 as ST


def ticks_newest(d):
    """V0_14_4: the newest minute stamp of the binary TICKS of a day folder (flush writes an export row only at a fire: its TICKS say where it is)"""
    import glob
    best = None
    for p in sorted(glob.glob(os.path.join(d, 'TICKS_[0-9][0-9].parquet')) + glob.glob(os.path.join(d, 'TICKS_[0-9][0-9].r*.arrow')))[-3:]:
        try: T = ST.read_hour(d, os.path.basename(p).split('.')[0])
        except Exception: continue
        if T is None or 'c0' not in T.column_names: continue
        for a in T.column('c0').to_pylist():
            if a and a.isdigit() and int(a) % 60_000_000 == 0: best = int(a) if best is None or int(a) > best else best
    return best


def minute_newest(d):
    """V0_14_5: the newest MINUTE stamp (as_of a multiple of 60 s) of the binary export of a day folder: the sidecars (per code) and the newest
    sealed hour; main also writes 5 s rows (C1_fine), and a 5 s stamp must never set the loop's minute"""
    import glob, json
    import pyarrow.parquet as pq, pyarrow.compute as pc
    out = []
    for q in glob.glob(os.path.join(d, 'export_*.last.json')):
        try: j = json.load(open(q))
        except Exception: continue
        m = [x['as_of_us'] for x in j.get('codes', {}).values() if x['as_of_us'] % 60_000_000 == 0]
        if m: out.append(max(m))
    for p in sorted(glob.glob(os.path.join(d, 'export_[0-9][0-9].parquet')))[-1:]:
        a = pq.read_table(p, columns=['as_of_us']).column('as_of_us')
        v = [x for x in pc.unique(a).to_pylist() if x % 60_000_000 == 0]
        if v: out.append(max(v))
    return max(out) if out else None


def last_published(out, D):
    """the newest minute this runner published today: binary export minutes, binary TICKS minutes, and (text off: older days only) the text
    file's stamp when it is a minute"""
    d = os.path.join(out, 'day=%s' % D); a = minute_newest(d); b = V1.last_published(out, D); c = ticks_newest(d)
    if b is not None and b % 60_000_000: b = None                     # V0_14_5: a 5 s stamp never counts
    xs = [x for x in (a, b, c) if x is not None]
    return max(xs) if xs else None
