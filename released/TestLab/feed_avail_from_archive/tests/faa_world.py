"""A small record in the real layout for the tests: live parts with fsync logs, files sealed by the signed sealer, hour tars with receipts.

Schemas come from the released blocks (feed_v2_segment.schema_of), the receipt's layout from a real receipt
(feed_v2_hour=2026121203.tar.sha256.tsv), the MANIFEST and the sealed files from the signed feed_v2_seal itself."""
import contextlib
import hashlib
import importlib
import io
import os
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.ipc as ipc
import pyarrow.parquet as pq
import zstandard

RELEASE_HOME = Path('${HOME_DIR}/volat_release/Live/feed/LIVE_FEED_V1_10_6')
TWIN = RELEASE_HOME / 'tree/team/FEED/release_v17_3_2'
PRESENT = RELEASE_HOME / 'code/feed_v17_3_avail.py'
TOOL = Path(__file__).resolve().parent.parent / 'src' / 'feed_avail_from_archive.py'
FIVE = ('trade', 'bookTicker', 'forceOrder', 'markPrice', 'openInterest')
HEAD = ['stream', 'hour', 'kind', 'file', 'sha16', 'rows', 'keys_signed', 'keys_avail', 'keys_missing', 'keys_extra', 'signed_file',
        'signed_sha16', 'code_sha16', 'written_utc']
CLOCKS = ['first_declared_ns', 'feed_known_ns', 'role_first_declared', 'min_recv_wall_ns_audit', 'role_first_received_audit', 'audit_known_ns']
SEC = 1_000_000_000


def released(name):
    """a module of the release, loaded the way the release loads it"""
    if str(TWIN) not in sys.path:
        sys.path.insert(0, str(TWIN))
    importlib.import_module('feed_v16_seal')
    return importlib.import_module(name)


def add(hour, n):
    return released('feed_v2_seal').hour_add(hour, n)


def start_ns(hour):
    return released('feed_v2_seal').hour_start_ms(hour) * 1_000_000


def ago(k):
    """the hour k hours before the present one: it ended between k-1 and k hours ago"""
    return time.strftime('%Y%m%d%H', time.gmtime(time.time() - 3600 * k))


def quiet_clock():
    """tests that count hours from now must not cross a full hour"""
    left = 3600 - time.time() % 3600
    if left < 25:
        time.sleep(left + 1)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def make_row(stream, symbol, n, exch_ns, recv_ns):
    """one row with every column of the stream's live schema"""
    seal = released('feed_v2_seal')
    segment = released('feed_v2_segment')
    out = {}
    for field in segment.schema_of(stream):
        if pa.types.is_int8(field.type):
            out[field.name] = -2
        elif pa.types.is_boolean(field.type):
            out[field.name] = n % 2 == 0
        elif pa.types.is_string(field.type):
            out[field.name] = 'SELL'
        elif pa.types.is_binary(field.type):
            out[field.name] = b'{"n":%d}' % n
        else:
            out[field.name] = 1000 + n
    out.update({'symbol': symbol, seal.EXCH_TIME[stream]: exch_ns // 1_000_000, 'recv_wall_ns': recv_ns, 'recv_mono_ns': recv_ns - 10**17,
                'conn': 'A', 'src': 'ws', 'other_recv_mono_ns': None, 'req_sent_ns': None, 'used_weight': None, 'arrival_seq': n,
                'write_wall_ns': recv_ns + SEC // 10})
    return out


def hour_batches(stream, hour, late=False):
    """three batches of one receive hour, each with the second its fsync line was written (None: a crash tail, never declared)"""
    at = start_ns(hour)
    ident = int(hour) * 100
    first = [make_row(stream, 'BTCUSDT', ident + 90, at - SEC // 10, at + SEC // 5)]          # exchange hour before, inside the grace
    first += [make_row(stream, s, ident + j, at + (j * 100 + 5) * SEC, at + (j * 100 + 5) * SEC + SEC // 4) for s in ('BTCUSDT', 'ETHUSDT') for j in range(4)]
    if late:
        first.append(make_row(stream, 'ETHUSDT', ident + 91, at - 5 * SEC, at + 300 * SEC))      # after the grace: a late row
    second = [make_row(stream, s, ident + 10 + j, at + (j * 100 + 1205) * SEC, at + (j * 100 + 1205) * SEC + SEC // 2) for s in ('BTCUSDT', 'ETHUSDT') for j in range(3)]
    tail = [make_row(stream, 'BTCUSDT', ident + 20, at + 3000 * SEC, at + 3001 * SEC)]
    return [(first, at + 500 * SEC), (second, at + 1500 * SEC), (tail, None if stream == 'trade' else at + 3002 * SEC)]


def write_part(folder, stream, batches, role='a', run=1):
    """one live part and its fsync log, as the recorder writes them"""
    folder.mkdir(parents=True, exist_ok=True)
    schema = released('feed_v2_segment').schema_of(stream)
    name = '%s%s.r%d' % (stream, '' if role == 'a' else '.b', run)
    lines = ['wall_ns\tbatches_through\trows_through\toldest_held_ns']
    rows = 0
    with open(folder / (name + '.arrow'), 'wb') as f, ipc.new_stream(f, schema, options=ipc.IpcWriteOptions(compression='lz4')) as w:
        for n, (batch, wall) in enumerate(batches, 1):
            w.write_batch(pa.RecordBatch.from_pylist(batch, schema=schema))
            rows += len(batch)
            if wall is not None:
                lines.append('%d\t%d\t%d\t' % (wall, n, rows))
    (folder / (name + '.fsync.tsv')).write_text('\n'.join(lines) + '\n')


class World:
    """the five folders of one test and the calls on them"""

    def __init__(self, tmp, hours, streams=('openInterest',), seal=None, late=()):
        self.tmp = Path(tmp)
        self.root, self.out, self.work = self.tmp / 'record', self.tmp / 'avail', self.tmp / 'work'
        self.tars, self.held = self.tmp / 'tars', self.tmp / 'held'
        self.hours, self.streams = list(hours), list(streams)
        self.tars.mkdir(parents=True)
        for hour in self.hours:
            for stream in self.streams:
                write_part(self.live(hour), stream, hour_batches(stream, hour, hour in late))
        for hour in (self.hours[1:-1] if seal is None else seal):
            self.seal(hour)

    def live(self, hour):
        return self.root / 'live' / ('hour=' + hour)

    def seal(self, hour):
        for stream in self.streams:
            released('feed_v2_seal').seal_hour(str(self.root), stream, hour, '{}', 'planted', str(self.tmp / 'sealspill'))
        day = self.root / 'sealed' / ('day=' + hour[:8])
        (day / ('SEALED_%s.ok' % hour)).write_text('2026-12-12T00:00:00Z\tplanted\n')

    def tar_path(self, hour, zst=False):
        return self.tars / ('feed_v2_hour=%s.tar%s' % (hour, '.zst' if zst else ''))

    def receipt_path(self, hour, zst=False):
        return Path(str(self.tar_path(hour, zst)) + '.sha256.tsv')

    def archive(self, *hours, zst=False, source=None, skip_receipt=(), skip_tar=(), changed=None, extra=None):
        """the hour's tar and receipt; skip_* leave a member out, changed flips the last byte of one after its sha256 was taken"""
        for hour in hours:
            folder = (source or self.live(hour))
            members = [('live/hour=%s/%s' % (hour, p.name), p.read_bytes()) for p in sorted(folder.iterdir())]
            members.append(('sealed/day=%s/note.parquet' % hour[:8], b'not for this tool'))
            lines = ['# copy_feed_v2_day_v1 %s src planted hours 1 utc 2026-12-12T04:28:14Z' % hour]
            lines += ['%s\t%d\t%s' % (n, len(b), hashlib.sha256(b).hexdigest()) for n, b in members if os.path.basename(n) not in skip_receipt]
            plain = io.BytesIO()
            with tarfile.open(fileobj=plain, mode='w') as t:
                for name, data in members + (extra or []):
                    if os.path.basename(name) in skip_tar:
                        continue
                    if os.path.basename(name) == changed:
                        data = data[:-1] + bytes([data[-1] ^ 1])
                    info = tarfile.TarInfo(name)
                    info.size = len(data)
                    t.addfile(info, io.BytesIO(data))
            data = plain.getvalue()
            data = zstandard.ZstdCompressor().compress(data) if zst else data
            self.tar_path(hour, zst).write_bytes(data)
            lines.append('# tar_sha256\t' + hashlib.sha256(data).hexdigest())
            self.receipt_path(hour, zst).write_text('\n'.join(lines) + '\n')

    def drop_live(self, *hours):
        for hour in hours:
            shutil.rmtree(self.live(hour))

    def hold(self, *hours):
        for hour in hours:
            shutil.copytree(self.live(hour), self.held / 'live' / ('hour=' + hour))

    def no_parts_rows(self, hour):
        """the rows the present edition leaves when it comes too late"""
        path = self.out / ('day=' + hour[:8]) / 'AVAIL.tsv'
        path.parent.mkdir(parents=True, exist_ok=True)
        text = '' if path.exists() else '\t'.join(HEAD) + '\n'
        for c in self.manifest(hour):
            text += '\t'.join([c[0], hour, 'main', '-', '-', '0', '-', '-', '-', '-', c[3], c[4], 'OLD', '2026-12-12T14:18:40Z NO_LIVE_PARTS']) + '\n'
        with open(path, 'a') as f:
            f.write(text)

    def manifest(self, hour, kind='main'):
        text = (self.root / 'sealed' / ('day=' + hour[:8]) / 'MANIFEST.tsv').read_text()
        return [c for c in (line.split('\t') for line in text.splitlines()[1:]) if c[1] == hour and c[2] == kind]

    def argv(self, *extra, hours=None, held=False, **change):
        use = {'root': self.root, 'out': self.out, 'archive': self.tars, 'work': self.work, 'twin': TWIN, 'streams': ','.join(self.streams)}
        use.update(change)
        out = [x for k, v in use.items() for x in ('--' + k, str(v))]
        out += ['--held', str(self.held)] if held else []
        out += ['--hours', ','.join(hours)] if hours else ['--auto']
        return out + ['--code-sha16', 'TESTCODE', *[str(x) for x in extra]]

    def rows(self, day=None):
        """AVAIL.tsv as dicts, of one day or of all"""
        found = []
        for p in sorted(self.out.glob('day=%s/AVAIL.tsv' % (day or '*'))):
            lines = p.read_text().splitlines()
            assert lines[0].split('\t') == HEAD
            found += [dict(zip(HEAD, line.split('\t'), strict=True)) for line in lines[1:]]
        return found

    def data_rows(self, hour=None):
        return [r for r in self.rows() if r['file'] != '-' and hour in (None, r['hour'])]

    def side(self, row):
        return pq.ParquetFile(self.out / row['file']).read()

    def runs(self):
        found = []
        for p in sorted((self.out / 'RUNS').glob('day=*.parquet')):
            found += pq.ParquetFile(p).read().to_pylist()
        return found

    def done(self):
        """the hours made, in the order they were made (AVAIL.tsv is one file a day, so it cannot show that across midnight)"""
        return [r['hour'] for r in self.runs() if r['result'] == 'DONE']

    def refused(self):
        return pq.ParquetFile(self.out / 'REFUSED.parquet').read().to_pylist()

    def work_left(self):
        """files left in the work folder, the kept hours apart"""
        return sorted(str(p.relative_to(self.work)) for p in self.work.rglob('*') if p.is_file() and 'kept' not in p.parts and 'lock' not in p.name.lower())

    def kept(self):
        folder = self.work / 'kept'
        return sorted(p.name for p in folder.iterdir()) if folder.is_dir() else []


def call(argv):
    """the tool's main in this process: (exit code, everything it printed)"""
    tool = importlib.import_module('feed_avail_from_archive')
    said = io.StringIO()
    with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        try:
            code = tool.main([str(a) for a in argv])
        except SystemExit as e:
            code = e.code
    return code or 0, said.getvalue()


def start(argv):
    """the tool as its own process"""
    return subprocess.Popen([sys.executable, '-B', str(TOOL), *[str(a) for a in argv]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


def spawn(argv):
    p = start(argv)
    said, _ = p.communicate(timeout=120)
    return p.returncode, said


def planted_twin(folder, body):
    """a twin folder whose seal_hour_v16 first runs body (it sees stream and H), then the released one"""
    folder.mkdir()
    (folder / 'feed_v16_seal.py').write_text(
        'import importlib.util, os, signal, sys, time\n'
        'sys.path.insert(0, %r)\n'
        'spec = importlib.util.spec_from_file_location("released_seal", %r)\n'
        'real = importlib.util.module_from_spec(spec)\n'
        'spec.loader.exec_module(real)\n'
        'globals().update({k: v for k, v in vars(real).items() if not k.startswith("__")})\n'
        'def seal_hour_v16(root, out_root, stream, H, *rest, **named):\n'
        '    %s\n'
        '    return real.seal_hour_v16(root, out_root, stream, H, *rest, **named)\n' % (str(TWIN), str(TWIN / 'feed_v16_seal.py'), body))
    return folder


def snapshot(*folders):
    """every file below the folders, lock files apart: name, size, time of change, content"""
    return {str(p): (p.stat().st_size, p.stat().st_mtime_ns, sha(p)) for d in folders for p in sorted(Path(d).rglob('*'))
            if p.is_file() and 'lock' not in p.name.lower()}


def flip(path):
    data = path.read_bytes()
    path.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))


def recount(world, stream, hour):
    """the clocks of one stream-hour by other code: plain Python over the raw parts; {key: the six clock values}"""
    blocks, seal = released('feed_v2_blocks'), released('feed_v2_seal')
    key = list(blocks.BLOCKS[stream].key)
    begin = start_ns(hour)
    copies = {}
    for h in (add(hour, -1), hour, add(hour, 1)):
        for part in sorted(world.live(h).glob('*.arrow')):
            bits = part.name.split('.')
            if bits[0] != stream:
                continue
            log = [line.split('\t') for line in part.with_name(part.name[:-6] + '.fsync.tsv').read_text().splitlines()[1:]]
            with open(part, 'rb') as f:
                batches = list(ipc.open_stream(f))
            for n, batch in enumerate(batches, 1):
                wall = next((int(c[0]) for c in log if int(c[1]) >= n), None)
                for r in batch.to_pylist():
                    exch = r[seal.EXCH_TIME[stream]] * 1_000_000
                    if begin <= exch < begin + 3600 * SEC and r['recv_wall_ns'] <= begin + 3660 * SEC:
                        copies.setdefault(tuple(r[k] for k in key), []).append((wall, r['recv_wall_ns'], 'B' if bits[1] == 'b' else 'A'))
    out = {}
    for k, found in copies.items():
        told = min(found, key=lambda c: (c[0] is None, c[0] or 0, c[1]))
        seen = min(found, key=lambda c: c[1])
        last = None if any(c[0] is None for c in found) else max(c[0] for c in found)
        out[k] = (told[0], told[0], told[2], seen[1], seen[2], last)
    return out


def clocks(table, stream):
    """the side file as {key: the six clock values}"""
    key = list(released('feed_v2_blocks').BLOCKS[stream].key)
    assert table.column_names == key + CLOCKS
    rows = table.to_pylist()
    got = {tuple(r[k] for k in key): tuple(r[c] for c in CLOCKS) for r in rows}
    assert len(got) == len(rows)
    return got
