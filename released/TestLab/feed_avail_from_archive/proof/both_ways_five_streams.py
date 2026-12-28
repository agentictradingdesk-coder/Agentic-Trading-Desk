"""Ruling 3, "What to do", builder5: both comparisons of part A with all five streams, once, before handing over.

Hour 03 of the proof day from its tar against the sha16 in the stored AVAIL.tsv; hour 14 from the held parts and from its tar, byte for
byte. Each run is its own process with empty --out and --work in a temporary folder that is removed at the end. One argument: 03 or 14."""
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pyarrow.parquet as pq

HOME = Path(__file__).resolve().parent.parent
FEED = Path('${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd')
PROOF = '${DATA_DRIVE}/research/current/feed_avail_tar_proof_20261212'
STORE = Path('${DATA_DRIVE}/research/current/feed_avail')
TWIN = '${HOME_DIR}/volat_release/Live/feed/LIVE_FEED_V1_10_6/tree/team/FEED/release_v17_3_2'
FIVE = 'trade,bookTicker,forceOrder,markPrice,openInterest'


def run(folder, hour, *more):
    argv = [sys.executable, '-B', str(HOME / 'src/feed_avail_from_archive.py'), '--root', str(FEED / 'feed_v2'), '--out', str(folder / 'out'), '--archive', PROOF,
            '--work', str(folder / 'work'), '--twin', TWIN, '--streams', FIVE, '--hours', hour, '--code-sha16', 'PROOF', *more]
    begin = time.monotonic()
    done = subprocess.run(argv, capture_output=True, text=True, check=False)
    print(done.stdout + done.stderr[-1500:], 'exit', done.returncode, 'seconds %.0f' % (time.monotonic() - begin), flush=True)
    for path in (folder / 'out/RUNS').glob('*.parquet'):
        with pq.ParquetFile(path) as f:
            for r in f.read(columns=['stream', 'result', 'source', 'seconds_parts', 'seconds_compute', 'peak_memory_bytes', 'parts_unchecked']).to_pylist():
                print(r, flush=True)
    return rows(folder / 'out', hour)


def rows(out, hour):
    """{signed file: its line without the code's mark and the write time} of the hour's seal"""
    found = [line.split('\t') for p in out.glob('day=%s/AVAIL.tsv' % hour[:8]) for line in p.read_text().splitlines()[1:]]
    return {c[10]: c[:12] for c in found if c[3] != '-' and (c[1] == hour or 'late_by_' + hour in c[10])}


def main(which):
    with tempfile.TemporaryDirectory() as tmp:
        one, two = Path(tmp) / 'one', Path(tmp) / 'two'
        hour = '20261212' + which
        if which == '03':
            made, want = run(one, hour), rows(STORE, hour)
        else:
            made, want = run(one, hour, '--held', str(FEED / 'avail_rescue_20261212')), run(two, hour)
            for c in made.values():
                print(c[3], 'same bytes', (one / 'out' / c[3]).read_bytes() == (two / 'out' / c[3]).read_bytes())
        for file in sorted(set(made) | set(want)):
            print(file, 'EQUAL' if made.get(file) == want.get(file) else 'DIFFERS %s %s' % (made.get(file), want.get(file)))
        print('files', len(made), len(want), 'missing and extra keys', [c[8:10] for c in made.values()])


if __name__ == '__main__':
    main(sys.argv[1])
