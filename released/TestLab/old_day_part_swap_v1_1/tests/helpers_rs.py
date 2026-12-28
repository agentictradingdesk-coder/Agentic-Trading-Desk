"""The planted store of the T2 tests of old_day_part_swap_v1_1 (tester, 15 Dec 2026).

Written from SCOPE.md, answers.toml, decisions.toml and ARCHITECTURE.md only, and from the real layout as the lab
stores it (read 15 Dec 2026 from ${DATA_DRIVE}/judge_scratch/drt_row/root_20261209 and the live stores):
- a root holds lab_days/day=D/<part> (index.json and lz4 blocks), chain_state/CHAIN_STATE.tsv (day path bytes sha256 from,
  earlier days too) with the chain files under chain_state/<path>, RECEIPT.parquet (the real sample's 27 columns, day
  text, file_day YYYY-MM-DD, bytes int64) and fu/<exchange>/<kind>_<symbol>_<YYYY-MM-DD>.csv.gz with fu/UNION_FD_FD.tsv,
  FILL_D_<kind>.tsv and LATE_D_<kind>.tsv;
- FEED_UNION holds binance-futures/ and hyperliquid/ day files, UNION_FD_FD.tsv and UNION_FD_FD.from.txt at its top;
- YEAR_ROOT holds build_raw/<exchange>/<file> and packs/DONE; STREAM_WINDOWS_V2.tsv has the columns venue, stream,
  held_back; BUILT_D.ok markers mark built days.

Row days 20230101..20230103 (days the real lab does not hold); day=20230104 is a later stored day with no marker.
"""
import contextlib
import fcntl
import hashlib
import inspect
import json
import os
import random
import shutil
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

HOME = Path(__file__).resolve().parents[1]
CODEC = pa.Codec('lz4')
DAYS = ['20230101', '20230102', '20230103']
LATER = '20230104'
COINS = ['BTC', 'ETH']
PARTS = ['BASE', 'X1.ALPHA', 'BAND.X1.ALPHA']
OUT_COLUMNS = ['day', 'place', 'path', 'link', 'verdict', 'reason', 'old_sha256', 'new_sha256', 'old_bytes',
               'new_bytes', 'aside', 'check', 'stamp']
EX = 'binance-futures'
IN_WINDOW = 'trades_BTCUSDT_2023-01-03.csv.gz'
SAME_FILE = 'trades_ETHUSDT_2023-01-02.csv.gz'
OUT_WINDOW = 'trades_BTCUSDT_2022-12-30.csv.gz'
# ruling 6 What to do and the builder's dispute (15 Dec 06:22Z): every planted root holds COMPARE_<D>.tsv (the real
# columns of root_20261212/COMPARE_20261212.tsv), NOT_RECORDED_<D>.tsv (also in the store's fu) and empty-exchange
# RECEIPT input rows for its own tables; ruling 7 d2-d3: the pack maker keeps year_ready_v2's make|check --day D --out
# DIR interface and the call gives --ready-settings.
COMPARE_HEAD = 'part\tverdict\tcells_changed\tcompare_file\tcarry_root\tcarry_fp\n'
READY_MAKER = '''"""planted year_ready: logs its call, writes READY_<D>_<mode>.tsv, exit from rc_<mode> beside it"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[1:]
mode = argv[0]
day = argv[argv.index('--day') + 1]
out = argv[argv.index('--out') + 1]
with open(os.path.join(here, 'calls.jsonl'), 'a') as f:
    f.write(json.dumps({'mode': mode, 'day': day, 'out': out}) + '\\n')
rc_file = os.path.join(here, 'rc_' + mode)
rc = int(open(rc_file).read()) if os.path.exists(rc_file) else 0
os.makedirs(out, exist_ok=True)
state = 'OK' if rc == 0 else ('MISSING' if mode == 'check' else 'FAILED')
with open(os.path.join(out, 'READY_%s_%s.tsv' % (day, mode)), 'w') as f:
    f.write('step\\twhat\\tday\\tstate\\trc\\tseconds\\tdetail\\n')
    f.write('check_packs\\ttrades_v1\\t%s\\t%s\\t-\\t-\\tplanted\\n' % (day, state))
sys.exit(rc)
'''


def sha256_bytes(data):
    """sha256 hex of bytes"""
    return hashlib.sha256(data).hexdigest()


def sha_file(path):
    """sha256 hex of a file"""
    return sha256_bytes(Path(path).read_bytes())


def sha16_file(path):
    """sha16 as lab3 writes it: the first 16 hex of the file's sha256"""
    return sha_file(path)[:16]


def receipt_schema():
    """the schema of the real root RECEIPT.parquet, from the keeper's real sample"""
    rows = pq.ParquetFile(HOME / 'receipts' / 'real_sample_schema.parquet').read().to_pylist()
    return pa.schema([(r['column'], pa.type_for_alias(r['type'])) for r in rows])


def write_part(day_dir, part, day, seed, inputs=None):
    """one lab3 part folder: two lz4 blocks, then index.json last; returns the index sha16"""
    pdir = Path(day_dir) / part
    pdir.mkdir(parents=True)
    rng = random.Random('%s/%s/%s' % (day, part, seed))
    readings = {}
    code = part + '.S01'
    files = {}
    for field, size in (('v', 8), ('a', 4)):
        data = CODEC.compress(rng.randbytes(len(COINS) * 60 * size), asbytes=True)
        (pdir / ('%s.%s.lz4' % (code, field))).write_bytes(data)
        files[field] = sha256_bytes(data)[:16]
    readings[code] = {'coins_with_rows': COINS, 'dtypes': {'a': '<i4', 'v': '<f8'}, 'exact_k': False,
                      'fields': ['v', 'a'], 'files': files, 'kind': 'CLOCK', 'shape': [len(COINS), 60], 'step': 60,
                      'value_kind': 'NUMBER'}
    index = {'aside': None, 'built_utc': '2023-01-05T00:00:00Z', 'coins': COINS, 'day': int(day),
             'format': {'block': '(coins, steps) C order', 'codec': 'pyarrow lz4 frame', 'edition': 3,
                        'store': 'lab_days'},
             'inputs': inputs or {}, 'part': part, 'readings': readings, 'seal': None, 'sources': {}}
    (pdir / 'index.json').write_text(json.dumps(index, sort_keys=True))
    (Path(day_dir) / ('.lock_' + part)).touch()
    return sha16_file(pdir / 'index.json')


def write_day(day_dir, day, seed, prev_alpha=None):
    """BASE, X1.ALPHA (reads BASE, and the X1.ALPHA of the day before) and BAND.X1.ALPHA; returns their sha16"""
    out = {'BASE': write_part(day_dir, 'BASE', day, 'base')}
    inputs = {'%s/BASE' % day: out['BASE']}
    if prev_alpha:
        inputs[prev_alpha[0]] = prev_alpha[1]
    out['X1.ALPHA'] = write_part(day_dir, 'X1.ALPHA', day, seed, inputs)
    out['BAND.X1.ALPHA'] = write_part(day_dir, 'BAND.X1.ALPHA', day, seed + 'b',
                                      {'%s/X1.ALPHA' % day: out['X1.ALPHA']})
    return out


def chain_paths(day):
    """the WORK files of one day, as the real chain names them"""
    return ['X1_FLOWX/carry/FLOWX/%s.npz' % day, 'X1_FLOWX/day=%s/MANIFEST_X1_%s_FLOWX.tsv' % (day, day)]


def receipt_row(day, name, data, root_fu):
    """one input row of a root RECEIPT.parquet in the real sample's columns"""
    kind, symbol, file_day = name[:-len('.csv.gz')].rsplit('_', 2)
    return {'day': day, 'stamp': '20230105T000000Z', 'tool_edition': 'day_rebuild_seller V0.1', 'result': 'DONE',
            'reason': '', 'row_kind': 'input', 'exchange': EX, 'kind': kind, 'symbol': symbol, 'file_day': file_day,
            'source': 'seller_fu', 'source_root': str(root_fu), 'sha256': sha256_bytes(data), 'bytes': len(data)}


class Store:
    """a planted store: live lab_days, WORK, FEED_UNION, YEAR_ROOT, built markers, and one root per row day"""

    def __init__(self, base, day_link=False):
        self.base = Path(base).resolve()
        b = self.base
        self.lab, self.work, self.built = b / 'lab_days', b / 'work_P1', b / 'built'
        self.fu, self.year = b / 'feed_union', b / 'year_root'
        self.wl, self.old, self.out = b / 'wl' / 'feedday', b / 'old', b / 'out' / 'RECEIPT.parquet'
        self.hourly = b / 'locks' / '.hourly_move.lock'
        self.windows = b / 'STREAM_WINDOWS_V2.tsv'
        self.pack_maker = b / 'ready' / 'year_ready_fake.py'
        self.calls = b / 'ready' / 'calls.jsonl'
        self.settings_file = b / 'ready_settings.tsv'
        self.rowfile, self.verdicts = b / 'ROW.tsv', b / 'VERDICTS.tsv'
        for d in (self.built, self.wl, self.out.parent, self.hourly.parent, self.fu / EX, self.fu / 'hyperliquid',
                  self.year / 'build_raw' / EX, self.year / 'packs' / 'DONE'):
            d.mkdir(parents=True)
        (self.year / 'build_raw' / 'RAWROLL.lock').touch()
        self.windows.write_text('venue\tstream\theld_back\n%s\ttrades\t2\nhyperliquid\ttrades\t2\n' % EX)
        self.put(self.pack_maker, READY_MAKER.encode())
        self.write_settings(self.ready_values())
        self.link_target = None
        prev_live, prev_new = None, None
        for day in DAYS + [LATER]:
            live_dir = self.lab / ('day=%s' % day)
            if day_link and day == DAYS[-1]:
                self.link_target = b / 'real_days' / ('day=%s' % day)
                self.link_target.parent.mkdir()
                live_dir.symlink_to(self.link_target, target_is_directory=True)
                live_dir = self.link_target
            if day == LATER:
                self.later = write_day(live_dir, day, 'old')
                break
            got = write_day(live_dir, day, 'old', prev_live)
            prev_live = ('%s/X1.ALPHA' % day, got['X1.ALPHA'])
            (self.built / ('BUILT_%s.ok' % day)).write_text('# BUILT %s planted\n' % day)
            for rel in chain_paths(day):
                self.put(self.work / rel, b'old chain %s %s' % (day.encode(), rel.encode()))
            new = write_day(self.root_days(day) / ('day=%s' % day), day, 'new', prev_new)
            prev_new = ('%s/X1.ALPHA' % day, new['X1.ALPHA'])
            self.write_chain_state(day)
        self.write_feed()
        self.write_root_tables()
        self.write_row(DAYS)
        self.write_verdicts({d: 'ACCEPTED' for d in DAYS})
        self.stale_copies()

    @staticmethod
    def put(path, data):
        """write a file and its folder"""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def root(self, day):
        """the rebuild root of a day"""
        return self.base / 'roots' / ('root_%s' % day)

    def root_days(self, day):
        """lab_days of a root"""
        return self.root(day) / 'lab_days'

    def write_chain_state(self, day):
        """the root's chain files and CHAIN_STATE.tsv (header day path bytes sha256 from)"""
        lines = ['day\tpath\tbytes\tsha256\tfrom']
        for rel in chain_paths(day):
            data = b'new chain %s %s' % (day.encode(), rel.encode())
            self.put(self.root(day) / 'chain_state' / rel, data)
            lines.append('%s\t%s\t%d\t%s\t%s' % (day, rel, len(data), sha256_bytes(data), self.root(day)))
        self.put(self.root(day) / 'chain_state' / 'CHAIN_STATE.tsv', ('\n'.join(lines) + '\n').encode())

    def write_feed(self):
        """live feed files, build_raw copies, a second name; the repaired copies, UNION tables and receipts in the roots"""
        files = {IN_WINDOW: (b'old btc 0103', b'new btc 0103'), OUT_WINDOW: (b'old btc 1230', b'new btc 1230'),
                 SAME_FILE: (b'eth 0102 kept', b'eth 0102 kept')}
        last = DAYS[-1]
        rfu = self.root(last) / 'fu'
        rows = []
        for name, (old, new) in files.items():
            self.put(self.fu / EX / name, old)
            self.put(self.year / 'build_raw' / EX / name, old)
            self.put(rfu / EX / name, new)
            rows.append(receipt_row(last, name, new, rfu))
        os.link(self.fu / EX / IN_WINDOW, self.wl / IN_WINDOW)
        for fd in ('20230103', '20230102', '20221230'):
            self.put(self.fu / ('UNION_%s_%s.tsv' % (fd, fd)), b'venue\tname\troot\tbytes\tmtime_ns\nold\n')
            self.put(self.fu / ('UNION_%s_%s.from.txt' % (fd, fd)), b'old from\n')
            union = 'venue\tname\troot\tbytes\tmtime_ns\n%s\tx_%s\tfeed\t1\t1\n' % (EX, fd)
            self.put(rfu / ('UNION_%s_%s.tsv' % (fd, fd)), union.encode())
            self.put(rfu / ('UNION_%s_%s.from.txt' % (fd, fd)), b'%s\n' % str(rfu).encode())
        self.put(rfu / ('FILL_%s_trades.tsv' % last), b'fill new\n')
        self.put(rfu / ('LATE_%s_trades.tsv' % last), b'late new\n')
        self.put(self.fu / ('FILL_%s_trades.tsv' % last), b'fill old\n')
        self.put(self.fu / ('LATE_%s_trades.tsv' % last), b'late old\n')
        for day in DAYS:
            self.write_receipt(day, rows if day == last else [])

    def write_receipt(self, day, rows):
        """a root RECEIPT.parquet with the real sample's schema"""
        schema = receipt_schema()
        full = [{name: r.get(name) for name in schema.names} for r in rows]
        pq.write_table(pa.Table.from_pylist(full, schema=schema), self.root(day) / 'RECEIPT.parquet')

    def ready_values(self):
        """the 14 names of --ready-settings (ruling 7 d3), each file or folder on disk, k not kf"""
        env = self.base / 'ready_base'
        values = {'first-day': '20220101', 'workers': '1', 'fire-kinds': 'engine'}
        for name in ('producers', 'reader-map', 'day-build', 'fire-reader', 'fill'):
            values[name] = str(self.put(env / (name + '.txt'), b'# planted\n'))
        for name in ('for', 'k', 'kf', 'seller', 'ext', 'pk'):
            (env / name).mkdir(parents=True)
            values[name] = str(env / name)
        return values

    def write_settings(self, values):
        """the two-column settings file, name and value"""
        self.settings = dict(values)
        self.settings_file.write_text(''.join('%s\t%s\n' % kv for kv in values.items()))

    def write_compare(self, day, verdicts):
        """root COMPARE_D.tsv in the real columns, one row per part"""
        lines = [COMPARE_HEAD] + ['%s\t%s\t0\t\t%s\t%s\n' % (p, v, self.root(day), '0' * 64)
                                  for p, v in verdicts.items()]
        (self.root(day) / ('COMPARE_%s.tsv' % day)).write_text(''.join(lines))

    def write_root_tables(self):
        """ruling 6: per root a COMPARE_D.tsv listing every part it builds, a NOT_RECORDED_D.tsv equal in the root fu and
        the store, and one empty-exchange RECEIPT input row per table file of the root fu (its true sha256 and bytes)"""
        schema = receipt_schema()
        for day in DAYS:
            self.write_compare(day, {p: 'CHANGED' for p in PARTS})
            table = b'venue\tname\nbinance-futures\tnone_%s\n' % day.encode()
            self.put(self.fu / ('NOT_RECORDED_%s.tsv' % day), table)
            rfu = self.root(day) / 'fu'
            self.put(rfu / ('NOT_RECORDED_%s.tsv' % day), table)
            path = self.root(day) / 'RECEIPT.parquet'
            rows = pq.ParquetFile(path).read().to_pylist()
            for p in sorted(rfu.iterdir()):
                if not p.is_file():
                    continue
                data = p.read_bytes()
                rows.append({'day': day, 'stamp': '20230105T000000Z', 'tool_edition': 'day_rebuild_seller V0.1',
                             'result': 'DONE', 'reason': '', 'row_kind': 'input', 'exchange': '',
                             'kind': 'NOT_RECORDED' if p.name.startswith('NOT_RECORDED_') else p.name.split('_')[0],
                             'symbol': '',
                             'file_day': '%s-%s-%s' % (day[:4], day[4:6], day[6:]), 'source': 'table',
                             'source_root': str(rfu), 'sha256': sha256_bytes(data), 'bytes': len(data)})
            full = [{name: r.get(name) for name in schema.names} for r in rows]
            pq.write_table(pa.Table.from_pylist(full, schema=schema), path)

    def maker_calls(self):
        """every call the planted maker logged"""
        if not self.calls.exists():
            return []
        return [json.loads(line) for line in self.calls.read_text().splitlines() if line]

    def stale_copies(self):
        """root_20230102 also holds an older copy of day 20230101 (parts and chain rows), as real roots do"""
        r2 = self.root(DAYS[1])
        write_day(r2 / 'lab_days' / ('day=%s' % DAYS[0]), DAYS[0], 'stale')
        lines = (r2 / 'chain_state' / 'CHAIN_STATE.tsv').read_text().splitlines()
        for rel in chain_paths(DAYS[0]):
            data = b'stale chain %s' % rel.encode()
            self.put(r2 / 'chain_state' / rel, data)
            lines.insert(1, '%s\t%s\t%d\t%s\t%s' % (DAYS[0], rel, len(data), sha256_bytes(data), r2))
        (r2 / 'chain_state' / 'CHAIN_STATE.tsv').write_text('\n'.join(lines) + '\n')

    def write_row(self, days):
        """ROW.tsv: day and root, one line per day"""
        self.rowfile.write_text(''.join('%s\t%s\n' % (d, self.root(d)) for d in days))

    def write_verdicts(self, verdicts):
        """VERDICTS.tsv: day and the verdict word"""
        self.verdicts.write_text(''.join('%s\t%s\n' % kv for kv in verdicts.items()))

    def live_day(self, day):
        """the real folder of a live day"""
        return Path(os.path.realpath(self.lab / ('day=%s' % day)))

    def argv(self, dry=False, min_free_gb=None, busy=()):
        """the one command's arguments"""
        a = ['--row', str(self.rowfile), '--verdicts', str(self.verdicts), '--old', str(self.old),
             '--lab-days', str(self.lab), '--work', str(self.work), '--built', str(self.built),
             '--feed-union', str(self.fu), '--year-root', str(self.year), '--stream-windows', str(self.windows),
             '--second-names', str(self.wl), '--pack-maker', str(self.pack_maker), '--hourly-lock', str(self.hourly)]
        for lock in busy:
            a += ['--busy-lock', str(lock)]
        if min_free_gb is not None:
            a += ['--min-free-gb', str(min_free_gb)]
        if dry:
            a.append('--dry')
        return a + ['--ready-settings', str(self.settings_file), '--out', str(self.out)]

    def run(self, **kw):
        """one call in-process; returns (exit code, receipt rows)"""
        if self.out.exists():
            self.out.unlink()
        rc = call_tool(self.argv(**kw))
        assert self.out.exists(), 'the receipt is written on every run'
        return rc, pq.ParquetFile(self.out).read().to_pylist()

    def stores(self):
        """every live store the tool may change"""
        return [self.lab, self.base / 'real_days', self.work, self.fu, self.year, self.wl, self.built]

    def snapshot(self):
        """sha of every file and every folder name under the live stores and the roots (lock files left out)"""
        got = {}
        for top in self.stores() + [self.base / 'roots']:
            for here, dirs, files in os.walk(top):
                got[here] = 'dir'
                for name in files:
                    if name.startswith('.lock_') or name == 'RAWROLL.lock':
                        continue
                    p = os.path.join(here, name)
                    got[p] = 'link:' + os.readlink(p) if os.path.islink(p) else sha_file(p)
                for name in dirs:
                    p = os.path.join(here, name)
                    if os.path.islink(p):
                        got[p] = 'link:' + os.readlink(p)
        return got


def call_tool(argv):
    """main() of src/row_swap.py in-process (main(argv) or sys.argv), its exit code"""
    import row_swap as tool
    old_argv = sys.argv
    sys.argv = ['row_swap.py'] + list(argv)
    try:
        rc = tool.main(list(argv)) if inspect.signature(tool.main).parameters else tool.main()
    except SystemExit as exc:
        rc = exc.code
    finally:
        sys.argv = old_argv
    return 0 if rc is None else rc


def part_files(pdir):
    """(name, sha256, bytes) of every file of a part folder, sorted by name"""
    return [(p.name, sha_file(p), p.stat().st_size) for p in sorted(Path(pdir).iterdir()) if p.is_file()]


def same_part(a, b):
    """two part folders hold the same files with the same bytes"""
    return [(n, s) for n, s, _ in part_files(a)] == [(n, s) for n, s, _ in part_files(b)]


@contextlib.contextmanager
def held_flock(path):
    """an exclusive flock held by the test on a file while the block runs (the tool's own LOCK_NB then fails)"""
    with Path(path).open('a+') as f:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield f


def mount_of(path):
    """the mount point of a path: the highest parent on the same device"""
    p = Path(os.path.realpath(path))
    dev = p.stat().st_dev
    while p.parent != p and p.parent.stat().st_dev == dev:
        p = p.parent
    return str(p)


def copy_tree(src, dst):
    """a plain copy of a folder (used to build a second, broken root)"""
    shutil.copytree(src, dst, symlinks=True)
