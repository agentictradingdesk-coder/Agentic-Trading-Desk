"""L3 checks and plan of old_day_part_swap_v1_1: every reason found before any change, then the plan of copies.

Nothing here changes a store. Locks are taken (hourly mkdir lock, flock on RAWROLL.lock and part locks) and checked.
"""
import datetime
import fcntl
import importlib
import io
import os
import resource
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path

import rs_read

GB = 10 ** 9
UTC = datetime.timezone.utc
NOT_BUILT = 'NOT BUILT'
# ruling 7 decision 3: the names of --ready-settings; the tool adds mode, --day and --out itself
READY_NAMES = ('producers', 'reader-map', 'for', 'k', 'kf', 'seller', 'ext', 'first-day', 'day-build', 'pk',
               'fire-reader', 'fill', 'workers', 'fire-kinds')
READY_OPTIONAL = ('py',)
READY_PATHS = ('producers', 'reader-map', 'for', 'k', 'kf', 'seller', 'ext', 'day-build', 'pk', 'fire-reader', 'fill',
               'py')
PACKS_MODULE = 'drt_packs'
NOFILE_MARGIN = 64  # ruling 13 decision 3: files of the tool's own reads beside the part locks


@dataclass
class Item:
    """one receipt row: a part or file put in place, left, or a check"""
    day: str
    place: str
    dst: Path
    src: Path | None = None
    is_dir: bool = False
    link: str = ''
    rel: str = ''
    along: list = field(default_factory=list)
    size: int = 0
    new_sha: str = ''
    new_bytes: int = -1
    old_sha: str = ''
    old_bytes: int = -1
    verdict: str = ''
    aside: str = ''
    check: str = ''
    tmp: Path | None = None
    note: str = ''
    move: bool = False


@dataclass
class Ctx:
    """the call: arguments, stamp, row, reasons and the plan"""
    args: object
    stamp: str
    days: list = field(default_factory=list)
    roots: dict = field(default_factory=dict)
    real: dict = field(default_factory=dict)
    links: dict = field(default_factory=dict)
    reasons: list = field(default_factory=list)
    items: list = field(default_factory=list)
    disks: list = field(default_factory=list)
    room_short: bool = False
    held: list = field(default_factory=list)
    hourly_made: bool = False
    swapped_days: set = field(default_factory=set)
    ready: dict = field(default_factory=dict)
    feed: dict = field(default_factory=dict)
    stale: list = field(default_factory=list)
    missing_n: set = field(default_factory=set)
    left_nightly: set = field(default_factory=set)


def arg(ctx, name):
    """one argument of the call as a Path"""
    return Path(getattr(ctx.args, name))


def to_date(day):
    """a YYYYMMDD day as a date"""
    return datetime.datetime.strptime(day, '%Y%m%d').replace(tzinfo=UTC).date()


def from_date(date):
    """a date as YYYYMMDD"""
    return date.strftime('%Y%m%d')


def flock_free(path, held):
    """take an exclusive flock without waiting on an existing file; True when taken (kept open in held)"""
    fh = io.FileIO(path, 'r')
    try:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        fh.close()
        return False
    held.append(fh)
    return True


def take_locks(ctx):
    """the hourly move lock by mkdir, RAWROLL.lock, and the --busy-lock locks; reasons for each one not free"""
    hourly = arg(ctx, 'hourly_lock')
    try:
        os.mkdir(hourly)
        ctx.hourly_made = True
    except FileExistsError:
        ctx.reasons.append('hourly move running (%s)' % hourly)
    except OSError as exc:
        ctx.reasons.append('hourly move lock %s cannot be taken: %s' % (hourly, exc.strerror))
    rawroll = arg(ctx, 'year_root') / 'build_raw' / 'RAWROLL.lock'
    if not rawroll.is_file() or not flock_free(rawroll, ctx.held):
        ctx.reasons.append('RAWROLL.lock not obtainable (%s)' % rawroll)
    for lock in ctx.args.busy_lock or []:
        lock = Path(lock)
        if lock.is_dir() or (lock.is_file() and not flock_free(lock, ctx.held)):
            ctx.reasons.append('nightly build running (%s)' % lock)


def release_locks(ctx):
    """release every lock this call holds; remove the hourly lock folder only when this call made it"""
    for fh in ctx.held:
        fh.close()
    ctx.held.clear()
    hourly = arg(ctx, 'hourly_lock')
    if ctx.hourly_made and hourly.is_dir():
        os.rmdir(hourly)
        ctx.hourly_made = False


def newest_built_day(lab, built):
    """the highest day=D in the lab days with BUILT_D.ok"""
    days = [p.name[4:] for p in lab.iterdir() if p.name.startswith('day=') and rs_read.is_day(p.name[4:])]
    done = [d for d in days if (built / ('BUILT_%s.ok' % d)).is_file()]
    return max(done) if done else ''


def check_row(ctx, verdicts, newest):
    """no gap, every day ACCEPTED, the row ends at the newest built day"""
    days = ctx.days
    if not days:
        ctx.reasons.append('the row file names no day')
        return
    for a, b in zip(days, days[1:], strict=False):
        if not (rs_read.is_day(a) and rs_read.is_day(b)) or to_date(b) - to_date(a) != datetime.timedelta(days=1):
            ctx.reasons.append('gap in the row: %s then %s' % (a, b))
    for day in days:
        word = verdicts.get(day)
        if word is None:
            ctx.reasons.append('day %s has no verdict line, not ACCEPTED' % day)
        elif word != 'ACCEPTED':
            ctx.reasons.append('day %s is not ACCEPTED (verdict %s)' % (day, word))
    if days[-1] != newest:
        ctx.reasons.append('the row ends at %s, the newest built day is %s' % (days[-1], newest))


def check_work_listed(ctx, day, listed):
    """every live WORK file of the day beside a listed file or in a day=D folder must be in CHAIN_STATE.tsv"""
    work = arg(ctx, 'work')
    dirs = {work / Path(rel).parent for rel in listed} | set(work.glob('*/day=%s' % day))
    for d in sorted(dirs):
        if not d.is_dir():
            continue
        for p in sorted(d.iterdir()):
            rel = str(p.relative_to(work))
            if p.is_file() and day in p.name and rel not in listed:
                ctx.reasons.append('root of %s: CHAIN_STATE.tsv does not list the live WORK file %s' % (day, rel))


def left_as_stored(ctx, day, pdir, why):
    """ruling 6 decision 2: a live part the root does not hold and its COMPARE does not claim stays as stored"""
    sha, size = rs_read.part_sha(pdir)
    ctx.items.append(Item(day, 'lab_part', pdir, None, True, ctx.links.get(day, ''), new_sha=sha, new_bytes=size,
                          old_sha=sha, old_bytes=size, verdict='LEFT_AS_STORED',
                          note='live part %s left as stored: the root COMPARE_%s.tsv %s' % (pdir.name, day, why)))


def check_root(ctx, day):
    """the root of a day: every live part, chain state of the day (files present), RECEIPT.parquet"""
    root = ctx.roots[day]
    live = ctx.real[day]
    new_parts = rs_read.parts_of(root / 'lab_days' / ('day=%s' % day))
    if not new_parts:
        ctx.reasons.append('root of %s has no lab_days/day=%s parts (%s)' % (day, day, root))
    compare_file = root / ('COMPARE_%s.tsv' % day)
    compare = rs_read.read_compare(compare_file) if compare_file.is_file() else None
    if compare is None:
        ctx.reasons.append('root of %s has no COMPARE_%s.tsv (%s)' % (day, day, root))
    for part, pdir in rs_read.parts_of(live).items():
        if part in new_parts:
            continue
        if compare is not None and compare.get(part, NOT_BUILT) == NOT_BUILT:
            left_as_stored(ctx, day, pdir, 'names it %s' % NOT_BUILT if part in compare else 'does not list it')
        else:
            ctx.reasons.append('root of %s misses the live part %s' % (day, part))
    for part, pdir in new_parts.items():
        ctx.items.append(Item(day, 'lab_part', live / part, pdir, True, ctx.links.get(day, ''),
                              size=rs_read.part_size(pdir)))
    cs = root / 'chain_state' / 'CHAIN_STATE.tsv'
    if not cs.is_file():
        ctx.reasons.append('root of %s has no chain_state/CHAIN_STATE.tsv' % day)
    else:
        rows = rs_read.read_chain_state(cs, day)
        for rel, size, sha in rows:
            src = root / 'chain_state' / rel
            if not src.is_file():
                ctx.reasons.append('root of %s misses the chain file %s' % (day, rel))
            ctx.items.append(Item(day, 'chain_state', arg(ctx, 'work') / rel, src, rel='chain_state/' + rel,
                                  size=size, new_sha=sha, new_bytes=size))
        check_work_listed(ctx, day, {rel for rel, _, _ in rows})
    if not (root / 'RECEIPT.parquet').is_file():
        ctx.reasons.append('root of %s has no RECEIPT.parquet' % day)


def resolve_days(ctx):
    """each day=D of the row resolved once by realpath; the link noted when it is one"""
    lab = arg(ctx, 'lab_days')
    for day in ctx.days:
        live = lab / ('day=%s' % day)
        if not live.exists():
            ctx.reasons.append('the live lab has no day=%s' % day)
        ctx.real[day] = Path(os.path.realpath(live))
        if live.is_symlink():
            ctx.links[day] = str(live)


def standing_sha16(ctx, key, new):
    """the sha16 of the part named by key D/PART that stands after the swap"""
    if key in new:
        return new[key]
    day, part = key.split('/', 1)
    pdir = Path(os.path.realpath(arg(ctx, 'lab_days') / ('day=%s' % day))) / part
    return rs_read.index_sha16(pdir) if (pdir / 'index.json').is_file() else 'none'


def check_inputs_sha16(ctx):
    """every input named by a new index.json matches the part standing after the swap; no later day names a swapped part"""
    parts = [it for it in ctx.items if it.place == 'lab_part' and it.src is not None]
    new = {'%s/%s' % (it.day, it.dst.name): rs_read.index_sha16(it.src) for it in parts}
    for it in parts:
        for key, sha in rs_read.index_inputs(it.src).items():
            full = key if '/' in key else '%s/%s' % (it.day, key)
            after = standing_sha16(ctx, full, new)
            if after != sha:
                ctx.reasons.append('new part %s/%s names input %s by sha16 %s, after the swap it is %s'
                                   % (it.day, it.dst.name, full, sha, after))
    swapped = {k for k, v in new.items() if (ctx.real[k[:8]] / k[9:] / 'index.json').is_file()
               and rs_read.index_sha16(ctx.real[k[:8]] / k[9:]) != v}
    lab = arg(ctx, 'lab_days')
    later = sorted(p.name[4:] for p in lab.iterdir() if p.name.startswith('day=') and rs_read.is_day(p.name[4:])
                   and ctx.days and p.name[4:] > ctx.days[-1])
    for day in later:
        for part, pdir in rs_read.parts_of(Path(os.path.realpath(lab / ('day=%s' % day)))).items():
            for key in rs_read.index_inputs(pdir):
                if key in swapped:
                    ctx.reasons.append('stored day %s part %s names the swapped part %s' % (day, part, key))


def feed_rows(ctx):
    """{(exchange, name): (row day, row, source path)} from the roots' RECEIPT input rows; two days with other bytes refused"""
    got = {}
    for day in ctx.days:
        receipt = ctx.roots[day] / 'RECEIPT.parquet'
        if not receipt.is_file():
            continue
        for r in rs_read.read_receipt_inputs(receipt):
            if not r['exchange']:
                continue
            name = '%s_%s_%s.csv.gz' % (r['kind'], r['symbol'], r['file_day'])
            key = (r['exchange'], name)
            src = Path(r['source_root'] or ctx.roots[day] / 'fu') / r['exchange'] / name
            if not src.is_file():
                src = ctx.roots[day] / 'fu' / r['exchange'] / name
            if key in got and got[key][1]['sha256'] != r['sha256']:
                ctx.reasons.append('days %s and %s name other bytes for %s/%s' % (got[key][0], day, key[0], name))
            got[key] = (day, r, src)
    return got


def in_window(ctx, windows, r):
    """True when the file day is read by the build of the day after the row (STREAM_WINDOWS_V2.tsv held_back)"""
    held = windows.get((r['exchange'], r['kind']))
    if held is None or not ctx.days:
        return False
    nxt = to_date(ctx.days[-1]) + datetime.timedelta(days=1)
    fd = to_date(r['file_day'].replace('-', ''))
    return nxt - datetime.timedelta(days=held) <= fd <= nxt


def live_file_sha(path):
    """(sha256, bytes) of a live file, ('', -1) when there is none"""
    return rs_read.file_sha(path) if Path(path).is_file() else ('', -1)


def pick_feed_files(ctx):
    """feed files that differ from the live file inside the window, their build_raw copies, UNION tables, FILL and LATE"""
    fu, year = arg(ctx, 'feed_union'), arg(ctx, 'year_root')
    windows = rs_read.read_windows(arg(ctx, 'stream_windows'))
    swapped_days, fu_dirs = set(), set()
    ctx.feed = feed_rows(ctx)
    for (ex, name), (_day, r, src) in sorted(ctx.feed.items()):
        fd = r['file_day'].replace('-', '')
        dst = fu / ex / name
        old_sha, old_bytes = live_file_sha(dst)
        it = Item(fd, 'feed_file', dst, src, rel='feed_file/%s/%s' % (ex, name), size=int(r['bytes']),
                  new_sha=r['sha256'], new_bytes=int(r['bytes']), old_sha=old_sha, old_bytes=old_bytes)
        if not in_window(ctx, windows, r):
            it.verdict, it.src = 'LEFT_OUT_OF_WINDOW', None
        elif old_sha == r['sha256']:
            it.verdict, it.src = 'SAME', None
        elif not src.is_file():
            ctx.reasons.append('the root has no repaired feed file %s/%s (%s)' % (ex, name, src))
        else:
            swapped_days.add(fd)
            fu_dirs.add(src.parent.parent)
            raw = year / 'build_raw' / ex / name
            if raw.exists():
                ctx.items.append(Item(fd, 'build_raw', raw, src, rel='build_raw/%s/%s' % (ex, name),
                                      size=it.size, new_sha=it.new_sha, new_bytes=it.new_bytes))
        ctx.items.append(it)
    for src_fu in sorted(fu_dirs):
        pick_union_and_fill(ctx, src_fu, swapped_days)
    return swapped_days


def pick_union_and_fill(ctx, src_fu, swapped_days):
    """the root's UNION_FD_FD.tsv (with .from.txt) for each swapped file day, and its FILL and LATE receipts"""
    fu = arg(ctx, 'feed_union')
    for fd in sorted(swapped_days):
        name = 'UNION_%s_%s.tsv' % (fd, fd)
        if not (src_fu / name).is_file():
            ctx.reasons.append('the root has no %s for a swapped file day (%s)' % (name, src_fu))
            continue
        it = Item(fd, 'union', fu / name, src_fu / name, rel='union/' + name, size=(src_fu / name).stat().st_size)
        along = name[:-len('.tsv')] + '.from.txt'
        if (src_fu / along).is_file():
            it.along.append((src_fu / along, fu / along, 'union/' + along))
        ctx.items.append(it)
    for p in sorted(src_fu.iterdir()):
        if p.is_file() and p.name.startswith(('FILL_', 'LATE_')) and p.name.endswith('.tsv'):
            day = p.name.split('_')[1]
            ctx.items.append(Item(day, 'fill', fu / p.name, p, rel='fill/' + p.name, size=p.stat().st_size))


def check_settings(ctx):
    """ruling 7 decision 3: --ready-settings names every value once, no unknown name, paths on disk, k not kf"""
    if not ctx.args.ready_settings or not arg(ctx, 'ready_settings').is_file():
        ctx.reasons.append('no --ready-settings file given or on disk (%s): year_ready cannot be called'
                           % ctx.args.ready_settings)
        return
    pairs = rs_read.read_settings(arg(ctx, 'ready_settings'))
    values = dict(pairs)
    for name in READY_NAMES:
        if name not in values:
            ctx.reasons.append('ready settings %s miss the name %s' % (ctx.args.ready_settings, name))
    for name, value in pairs:
        if name not in READY_NAMES + READY_OPTIONAL:
            ctx.reasons.append('ready settings name an unknown name %s' % name)
        elif name in READY_PATHS and not Path(value).exists():
            ctx.reasons.append('ready settings %s: %s is not on disk' % (name, value))
    if 'k' in values and values.get('kf') == values['k']:
        ctx.reasons.append('ready settings: k equals kf (%s)' % values['k'])
    maker = arg(ctx, 'pack_maker')
    if not maker.is_file():
        ctx.reasons.append('the pack maker %s is not on disk' % maker)
    if not ctx.reasons:
        ctx.ready = values


def pick_not_recorded(ctx):
    """ruling 6 decision 1: the root's NOT_RECORDED_D.tsv must be the store's table; listed SAME, place fill"""
    fu = arg(ctx, 'feed_union')
    for day in ctx.days:
        name = 'NOT_RECORDED_%s.tsv' % day
        src = ctx.roots[day] / 'fu' / name
        if not src.is_file():
            continue
        sha, size = rs_read.file_sha(src)
        old_sha, old_bytes = live_file_sha(fu / name)
        if sha != old_sha:
            ctx.reasons.append('root of %s has another %s' % (day, name))
            continue
        ctx.items.append(Item(day, 'fill', fu / name, rel='fill/' + name, new_sha=sha, new_bytes=size,
                              old_sha=old_sha, old_bytes=old_bytes, verdict='SAME'))


def load_packs_module():
    """day_rebuild_seller's drt_packs (stale_day_packs), searched at run time in the lab's tools (B4 import)"""
    for top in Path(__file__).resolve().parents:
        found = sorted(top.glob('tools/*/src/%s.py' % PACKS_MODULE))
        if found:
            sys.path.insert(0, str(found[0].parent))
            return importlib.import_module(PACKS_MODULE)
    return None


def pack_place(path):
    """the receipt place of a stale pack file: marker (a DONE file), fill, or pack"""
    if 'DONE' in path.parent.parts[-1:]:
        return 'marker'
    return 'fill' if 'fill' in path.parts else 'pack'


def pick_packs(ctx):
    """ruling 7 decision 2c: the stale packs of every swapped file day with their DONE markers, fire lists and fill,
    plus the KF fill marker of a stale trades_v1 day; the window of M decides SWAPPED, LEFT_FOR_NIGHTLY or left out"""
    reader_map = Path(ctx.ready['reader-map'])
    if not ctx.swapped_days or not rs_read.has_data_rows(reader_map):
        return
    packs = load_packs_module()
    if packs is None:
        ctx.reasons.append('%s.py not found in the lab tools: the stale packs cannot be named' % PACKS_MODULE)
        return
    year, kf = arg(ctx, 'year_root'), Path(ctx.ready['kf'])
    newest = ctx.days[-1]
    held = max(rs_read.read_windows(arg(ctx, 'stream_windows')).values(), default=0)
    first = from_date(to_date(newest) - datetime.timedelta(days=held))
    inputs = [r for _day, r, _src in ctx.feed.values()]
    for fd in sorted(ctx.swapped_days):
        stale = set(packs.stale_day_packs(year, reader_map, fd, inputs, []))
        fill_marker = kf / 'DONE' / ('%s_%s_fill' % (packs.FILL_READER, fd))
        if year / 'packs' / 'DONE' / ('%s_%s' % (packs.FILL_READER, fd)) in stale and fill_marker.is_file():
            stale.add(fill_marker)
        verdict = 'LEFT_FOR_NIGHTLY' if fd > newest else ('LEFT_OUT_OF_WINDOW' if fd < first else 'SWAPPED')
        for p in sorted(stale):
            p = Path(p)
            under = ('packs_year', p.relative_to(year)) if p.is_relative_to(year) else ('packs_kf', p.relative_to(kf))
            sha, size = rs_read.file_sha(p)
            ctx.stale.append(Item(fd, pack_place(p), p, rel='%s/%s' % under, old_sha=sha, old_bytes=size,
                                  verdict=verdict, move=verdict != 'LEFT_OUT_OF_WINDOW'))
            if verdict == 'LEFT_FOR_NIGHTLY' and p.parent.name == 'DONE':
                ctx.left_nightly.add((p.name[:-len(fd) - 1] if p.name.endswith('_' + fd) else p.name, fd))


def mount_of(path):
    """the mount point of a path: the highest parent on the same device"""
    p = Path(os.path.realpath(path))
    while not p.exists():
        p = p.parent
    dev = p.stat().st_dev
    while p.parent != p and p.parent.stat().st_dev == dev:
        p = p.parent
    return str(p)


def check_room(ctx):
    """bytes to copy per disk against --min-free-gb; disk rows; refuse naming a short disk"""
    per = {}
    for it in ctx.items:
        if it.src is not None:
            m = mount_of(it.dst.parent)
            per[m] = per.get(m, 0) + it.size + sum(Path(s).stat().st_size for s, _, _ in it.along)
    floor = int(ctx.args.min_free_gb * GB)
    for m, need in sorted(per.items()):
        free = shutil.disk_usage(m).free
        after = free - need
        ok = after >= floor
        ctx.disks.append(Item('', 'disk', Path(m), new_bytes=need, old_bytes=free,
                              check='%s: %d bytes free after the copies, floor %d' % ('PASS' if ok else 'SHORT', after, floor)))
        if not ok:
            ctx.room_short = True
            ctx.reasons.append('room short on disk %s: %d bytes free after the copies, below the floor of %d'
                               % (m, after, floor))


def nofile_room(need):
    """ruling 13 decision 3: raise the soft open-file limit to min(hard, need) when below need; a reason when hard is short"""
    soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    if soft == resource.RLIM_INFINITY or soft >= need:
        return ''
    if hard != resource.RLIM_INFINITY and hard < need:
        return 'open-file limit %d below the %d files the part locks need' % (hard, need)
    resource.setrlimit(resource.RLIMIT_NOFILE, (need, hard))
    return ''


def take_part_locks(ctx):
    """flock every .lock_PART of the row days' live parts without waiting; first make room for them (ruling 13)"""
    locks = []
    for day in ctx.days:
        for part in rs_read.parts_of(ctx.real[day]):
            lock = ctx.real[day] / ('.lock_' + part)
            if lock.is_file():
                locks.append(lock)
    reason = nofile_room(len(locks) + NOFILE_MARGIN)
    if reason:
        ctx.reasons.append(reason)
        return
    for lock in locks:
        if not flock_free(lock, ctx.held):
            ctx.reasons.append('part lock held: %s' % lock)


def build_plan(ctx):
    """steps 1-5: every check, every reason; the items to copy"""
    lab = arg(ctx, 'lab_days')
    rows = rs_read.read_row(arg(ctx, 'row'))
    ctx.days = [d for d, _ in rows]
    ctx.roots = dict(rows)
    old = arg(ctx, 'old')
    if old.exists() and [p for p in old.iterdir() if p.name != 'ready']:
        ctx.reasons.append('the old folder %s is not empty' % old)
    check_settings(ctx)
    check_row(ctx, rs_read.read_verdicts(arg(ctx, 'verdicts')), newest_built_day(lab, arg(ctx, 'built')))
    resolve_days(ctx)
    take_part_locks(ctx)
    for day in ctx.days:
        check_root(ctx, day)
    check_inputs_sha16(ctx)
    ctx.swapped_days = pick_feed_files(ctx)
    pick_not_recorded(ctx)
    if ctx.ready:
        pick_packs(ctx)
    check_room(ctx)


def hash_plan(ctx):
    """sha256 of every new and old copy: SAME when equal (nothing moves), else to swap; chain files read back as listed"""
    for it in ctx.items:
        if it.src is None or it.verdict:
            continue
        if it.is_dir:
            it.new_sha, it.new_bytes = rs_read.part_sha(it.src)
            it.old_sha, it.old_bytes = rs_read.part_sha(it.dst) if it.dst.is_dir() else ('', -1)
        else:
            sha, size = rs_read.file_sha(it.src)
            if it.new_sha and (sha, size) != (it.new_sha, it.new_bytes):
                ctx.reasons.append('%s of %s: the root copy has sha256 %s and %d bytes, the list says %s and %d'
                                   % (it.rel or it.dst, it.day, sha, size, it.new_sha, it.new_bytes))
            it.new_sha, it.new_bytes = sha, size
            it.old_sha, it.old_bytes = live_file_sha(it.dst)
        if it.old_sha == it.new_sha and all(live_file_sha(d)[0] == rs_read.file_sha(s)[0] for s, d, _ in it.along):
            it.verdict, it.src, it.along = 'SAME', None, []
