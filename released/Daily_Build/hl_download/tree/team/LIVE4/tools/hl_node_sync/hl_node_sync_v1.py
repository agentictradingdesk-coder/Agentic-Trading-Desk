#!/usr/bin/env python3
"""hl_node_sync_v1 (LIVE4, 23 Oct 2026; the owner 16:09Z: keep recording the Hyperliquid node data from now on; PAPER F258).

DESIGN NOTE (TOOL_DESIGN V4; RAW RECORD exception 3b: the files are Hyperliquid's own, copied byte for byte)
1. QUESTION: does our archive hold yesterday's Hyperliquid node files (every fill with both accounts, start position and liquidations;
   the funding events that give every account's position per coin each hour), complete, the same way as STRATEGY's history?
2. UNIT: one UTC day: two folders (node_fills_by_block, misc_events_by_block) of hour files <H>.lz4, H = 0..23.
3. KNOWN AT: a day is synced the next day (03:40Z run); never used live. The research seal applies through law.py (LAB1) to every reader.
4. INPUTS: s3://hl-mainnet-node-data (requester pays, the owner's AWS user hl_data; this tool never reads keys) through STRATEGY's
   downloader hl_download_v2.sh f4c1be7e, copied here as hl_download_v3.sh (only its config path and PATH lines changed): 10 MB/s cap,
   waits while BACKFILL_GATE reads PAUSE, resumable (aws s3 sync). SETTINGS: --day (default yesterday UTC), --dest, --script.
5. NOT IN IT: no parsing, no reader, no value; a reader is a separate registered tool. Never runs before STRATEGY's backfill has
   logged its last END (the two must not download the same days at once).
6. DELIVERABLES: per day, <dest>/MANIFEST_<D>.tsv (folder, hour, file, bytes, sha16 or MISSING) written whole; one result line.
   Done when: tests pass, LAB1 PASS, the owner's plist line, and the first two nights' manifests complete.
Exit 0: synced (or skipped by a named guard); 1: hours missing after the sync; 2: refused (archive drive absent)."""
import argparse, datetime as dt, hashlib, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = '/Volumes/SEAGATE8/volat_archive/hl_node_data'
SCRIPT = os.path.join(HERE, 'hl_download_v4.sh')   # v4: reads RECORDER_STATE.txt (LIVE4 24 Oct)
FOLDERS = ('misc_events_by_block', 'node_fills_by_block')
BACKFILL_END = 'END 2026-03-01..2026-10-22'          # STRATEGY's phase 2 (16:09:23Z): the daily job starts after it
BACKFILL_END_V8 = ('END v8 misc_events_by_block 202603..202610', 'END v8 node_fills_by_block 202603..202610')   # STRATEGY's v8 log (24 Oct 06:18Z): both parts


def sha16(p, chunk=1 << 20):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(chunk), b''): h.update(b)
    return h.hexdigest()[:16]


def manifest(dest, day):
    """[(folder, hour, file, bytes, sha16)]: every expected hour of both folders; a missing file has bytes -1 and sha16 MISSING."""
    out = []
    for fo in FOLDERS:
        d = os.path.join(dest, fo, day)
        for h in range(24):
            p = os.path.join(d, '%d.lz4' % h)
            out.append((fo, h, '%s/%s/%d.lz4' % (fo, day, h)) + ((os.path.getsize(p), sha16(p)) if os.path.isfile(p) else (-1, 'MISSING')))
    return out


def write_manifest(dest, day, rows):
    p = os.path.join(dest, 'MANIFEST_%s.tsv' % day); tmp = p + '.tmp'
    with open(tmp, 'w') as f:
        f.write('folder\thour\tfile\tbytes\tsha16\n')
        for r in rows: f.write('\t'.join(str(x) for x in r) + '\n')
        f.flush(); os.fsync(f.fileno())
    os.replace(tmp, p)
    return p


def backfill_done(dest, end=BACKFILL_END):
    p = os.path.join(dest, 'DOWNLOAD_LOG.txt')
    try:
        with open(p) as f: lines = f.read().split('\n')
    except OSError:
        return False
    return any(end in l for l in lines) or all(any(e in l for l in lines) for e in BACKFILL_END_V8)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--day', help='YYYY-MM-DD (default: yesterday UTC)'); ap.add_argument('--dest', default=DEST)
    ap.add_argument('--script', default=SCRIPT); ap.add_argument('--no-backfill-check', action='store_true')
    a = ap.parse_args(argv)
    day = a.day or (dt.datetime.now(dt.timezone.utc).date() - dt.timedelta(days=1)).isoformat()
    D = day.replace('-', '')
    if not os.path.isdir(os.path.dirname(a.dest.rstrip('/'))):
        print('REFUSED %s: archive drive absent (%s)' % (day, a.dest), flush=True); return 2
    if not a.no_backfill_check and not backfill_done(a.dest):
        print('SKIP %s: STRATEGY backfill not finished (no "%s" in DOWNLOAD_LOG.txt)' % (day, BACKFILL_END), flush=True); return 0
    r = subprocess.run(['/bin/zsh', a.script, day, day, day])            # misc and fills of the one day; the script logs per folder
    rows = manifest(a.dest, D); p = write_manifest(a.dest, D, rows)
    miss = [r_[2] for r_ in rows if r_[4] == 'MISSING']
    gb = sum(r_[3] for r_ in rows if r_[3] > 0) / 1e9
    print('%s %s: %d of %d hour files, %.2f GB, script exit %d, manifest %s%s' % (
        'GAP' if miss else 'OK', day, len(rows) - len(miss), len(rows), gb, r.returncode, p, ('; missing ' + ', '.join(miss[:6])) if miss else ''), flush=True)
    return 1 if miss else 0


if __name__ == '__main__':
    sys.exit(main())
