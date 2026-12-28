"""L5 after the renames and the receipt of old_day_part_swap_v1_1.

Second names (other hard links of a replaced file) are found before the renames. After them: built_marker_v2 per day,
the newest day's inputs read as lab3 checks them (STALE_INPUT), the dry look at build_raw and the pack maker, the receipt.
"""
import datetime
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

import rs_plan
import rs_read

OUT_COLUMNS = ['day', 'place', 'path', 'link', 'verdict', 'reason', 'old_sha256', 'new_sha256', 'old_bytes',
               'new_bytes', 'aside', 'check', 'stamp']
PASS = 'PASS'
SECOND = 'SECOND_NAME_OLD_BYTES'
MARKER_NAME = 'built_marker_v2.py'
CHILD_SECONDS = 1800


def second_names(ctx):
    """rows for every other hard link, under --second-names, of a live feed or build_raw file the stop replaces"""
    inodes = {}
    for it in rs_plan_moves(ctx):
        if it.place in ('feed_file', 'build_raw') and it.dst.is_file() and it.dst.stat().st_nlink > 1:
            st = it.dst.stat()
            inodes[(st.st_dev, st.st_ino)] = it
    if not inodes:
        return
    for here, _dirs, names in os.walk(ctx.args.second_names):
        for name in names:
            p = Path(here) / name
            st = p.lstat()
            it = inodes.get((st.st_dev, st.st_ino))
            if it is not None and p != it.dst:
                sha, size = rs_read.file_sha(p)
                ctx.items.append(rs_plan.Item(it.day, it.place, p, new_sha=sha, new_bytes=size, old_sha=sha,
                                              old_bytes=size, verdict='SAME', check=SECOND))


def rs_plan_moves(ctx):
    """the items that the stop copies and renames"""
    return [it for it in ctx.items if it.src is not None and not it.verdict]


def find_marker_tool(built):
    """built_marker_v2.py searched at run time near the BUILT folder (tools/<name>/ of an ancestor)"""
    for top in list(Path(built).resolve().parents)[:4]:
        found = sorted(top.glob('tools/*/' + MARKER_NAME))
        if found:
            return found[0]
    return None


def run_child(cmd):
    """a child's rc as a check text: PASS, or the rc and its last words"""
    done = subprocess.run(cmd, capture_output=True, text=True, timeout=CHILD_SECONDS, check=False)
    if done.returncode == 0:
        return PASS
    tail = (done.stderr or done.stdout).strip().splitlines()[-1:] or ['']
    return 'rc %d: %s' % (done.returncode, tail[0][:300])


def run_markers(ctx, dry):
    """BUILT_D.ok rewritten by built_marker_v2 run(D) for each row day"""
    tool = find_marker_tool(ctx.args.built)
    for day in ctx.days:
        it = rs_plan.Item(day, 'marker', Path(ctx.args.built) / ('BUILT_%s.ok' % day), verdict='PLANNED' if dry else 'SWAPPED')
        if not dry:
            it.check = run_child([sys.executable, '-B', str(tool), day]) if tool else (
                'built_marker_v2 not found near %s' % ctx.args.built)
        ctx.items.append(it)


def read_newest_pct(ctx):
    """every input of every part of the newest day names the part standing now by sha16 (lab3 STALE_INPUT)"""
    day = ctx.days[-1]
    real = ctx.real[day]
    stale = []
    for part, pdir in rs_read.parts_of(real).items():
        for key, sha in rs_read.index_inputs(pdir).items():
            full = key if '/' in key else '%s/%s' % (day, key)
            if rs_plan.standing_sha16(ctx, full, {}) != sha:
                stale.append('%s names %s' % (part, full))
    check = PASS if not stale else 'STALE_INPUT: ' + ', '.join(sorted(stale))
    ctx.items.append(rs_plan.Item(day, 'built', real, verdict='SAME', check=check))


def dry_roll_check(ctx):
    """the next day's dry look: every swapped build_raw copy equals its feed file, and the pack maker per file day"""
    nxt = rs_plan.from_date(rs_plan.to_date(ctx.days[-1]) + datetime.timedelta(days=1))
    year = Path(ctx.args.year_root)
    feed = {it.dst.name: it for it in ctx.items if it.place == 'feed_file' and it.verdict == 'SWAPPED'}
    bad = [str(it.dst) for it in ctx.items if it.place == 'build_raw' and it.verdict == 'SWAPPED'
           and it.dst.name in feed and rs_read.file_sha(it.dst)[0] != rs_read.file_sha(feed[it.dst.name].dst)[0]]
    check = PASS if not bad else 'build_raw differs from feed_union: ' + ', '.join(bad)
    ctx.items.append(rs_plan.Item(nxt, 'built', year / 'build_raw', verdict='SAME', check=check))


def next_day(ctx):
    """N, the day after the row's last day M"""
    return rs_plan.from_date(rs_plan.to_date(ctx.days[-1]) + datetime.timedelta(days=1))


def ready_call(ctx, mode, day, tag):
    """one year_ready_v2 call the nightly's way (ruling 7 d3): mode, --day, the settings, --out under OLD/ready;
    returns (rc, the READY_D_mode.tsv path)"""
    out = Path(ctx.args.old) / 'ready' / ('%s_%s' % (ctx.stamp, tag))
    cmd = [ctx.ready.get('py', sys.executable), str(ctx.args.pack_maker), mode, '--day', day]
    for name, value in ctx.ready.items():
        if name != 'py':
            cmd += ['--' + name, value]
    cmd += ['--out', str(out)]
    done = subprocess.run(cmd, capture_output=True, text=True, timeout=CHILD_SECONDS, check=False)
    return done.returncode, out / ('READY_%s_%s.tsv' % (day, mode))


def ready_before(ctx):
    """ruling 9 d2 (in place of ruling 7 d2b) and ruling 7 d2e: check --day N before any change (and on --dry); a
    MISSING item whose day is not N itself refuses; N's MISSING list is kept for the after check"""
    n = next_day(ctx)
    _rc, tsv = ready_call(ctx, 'check', n, 'before_check_' + n)
    ctx.missing_n = rs_read.ready_missing(tsv)
    if [w for w in ctx.missing_n if w[1] != n]:
        ctx.reasons.append('year ready check of %s misses items before %s: %s' % (n, n, tsv))
        return
    ctx.items.append(ready_row(n, tsv, before_pass(n)))


def before_pass(n):
    """ruling 9 d6: the receipt's check text of a passed check --day N before the swap"""
    return 'year_ready check of %s before: %s' % (n, PASS)


def packs_aside(ctx):
    """ruling 7 d2c: every stale pack, marker and fill to be remade goes to the old folder (never deleted)"""
    for it in ctx.stale:
        if it.move:
            it.aside = str(Path(ctx.args.old) / it.rel)
            try:
                Path(it.aside).parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(it.dst), it.aside)
            except OSError as exc:
                it.check = 'not moved to the old folder: %s' % exc
        ctx.items.append(it)


def ready_after(ctx):
    """ruling 7 d2d, d2e, d2g: make --day M once, then check --day M rc 0, and check --day N with no new MISSING
    beyond LEFT_FOR_NIGHTLY; never make --day N"""
    m, n = ctx.days[-1], next_day(ctx)
    year = Path(ctx.args.year_root) / 'packs'
    rc, tsv = ready_call(ctx, 'make', m, 'make_' + m)
    check = PASS if rc == 0 else 'year ready make of %s rc %d: %s' % (m, rc, tsv)
    ctx.items.append(rs_plan.Item(m, 'pack', year, verdict='SWAPPED', check=check, note=str(tsv)))
    rc, tsv = ready_call(ctx, 'check', m, 'after_check_' + m)
    check = PASS if rc == 0 else 'year ready check of %s after the make rc %d: %s' % (m, rc, tsv)
    ctx.items.append(ready_row(m, tsv, check))
    _rc, tsv = ready_call(ctx, 'check', n, 'after_check_' + n)
    new = sorted(ready_missing_new(ctx, tsv))
    check = PASS if not new else 'year ready check of %s: new MISSING %s (%s)' % (
        n, ', '.join('%s %s' % w for w in new), tsv)
    ctx.items.append(ready_row(n, tsv, check))


def ready_row(day, tsv, check):
    """the receipt row of one after check: the READY tsv with its sha256 and bytes (empty, -1 when not written)"""
    sha, size = rs_read.file_sha(tsv) if tsv.is_file() else ('', -1)
    return rs_plan.Item(day, 'pack', tsv, verdict='SAME', check=check, new_sha=sha, new_bytes=size, old_sha=sha,
                        old_bytes=size)


def ready_missing_new(ctx, tsv):
    """the MISSING items of N after the stop that were not MISSING before and are not LEFT_FOR_NIGHTLY"""
    return rs_read.ready_missing(tsv) - ctx.missing_n - ctx.left_nightly


def planned_packs(ctx):
    """on --dry: the stale packs with their window verdicts (PLANNED when they would move) and the planned make of M"""
    for it in ctx.stale:
        if it.move:
            it.verdict = 'PLANNED'
        ctx.items.append(it)
    ctx.items.append(rs_plan.Item(ctx.days[-1], 'pack', Path(ctx.args.year_root) / 'packs', verdict='PLANNED'))


def to_row(ctx, it, reason=''):
    """one receipt row of an item"""
    return {'day': it.day, 'place': it.place, 'path': str(it.dst), 'link': it.link, 'verdict': it.verdict,
            'reason': reason or it.note,'old_sha256': it.old_sha, 'new_sha256': it.new_sha, 'old_bytes': int(it.old_bytes),
            'new_bytes': int(it.new_bytes), 'aside': it.aside, 'check': it.check, 'stamp': ctx.stamp}


def refused_rows(ctx):
    """one REFUSED row per row day with every reason, plus the disk rows when room was short"""
    reason = '\n'.join(sorted(set(ctx.reasons)))
    rows = [to_row(ctx, rs_plan.Item(day, 'row', ctx.roots[day], link=ctx.links.get(day, ''), verdict='REFUSED'),
                   reason) for day in sorted(set(ctx.days))]
    if ctx.room_short:
        rows += [to_row(ctx, d) for d in ctx.disks]
    return rows


def write_receipt(ctx, rows, out):
    """the receipt parquet, rows sorted by day, place, path; written last"""
    rows = sorted(rows, key=lambda r: (r['day'], r['place'], r['path']))
    schema = pa.schema([(c, pa.int64() if c in ('old_bytes', 'new_bytes') else pa.string()) for c in OUT_COLUMNS])
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pylist(rows, schema=schema), out)


def exit_code(rows):
    """0 when every check is PASS (or a second name), 3 when an after check failed"""
    bad = [r for r in rows if r['check'] not in ('', PASS, SECOND, before_pass(r['day'])) and r['place'] != 'disk']
    return 3 if bad else 0
