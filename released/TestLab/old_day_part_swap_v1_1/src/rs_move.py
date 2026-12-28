"""L4 move of old_day_part_swap_v1_1: copy beside under an unfinished name, read back, rename; all or nothing.

Old parts go aside as PART.aside_STAMP beside the day, every other old file into the old folder. A failure during the
renames undoes every rename made, in reverse, and removes the unfinished copies this call made.
"""
import os
import shutil
from pathlib import Path

import rs_read


class SwapError(Exception):
    """a copy that does not read back, or a day folder that changed under the stop"""


def to_move(ctx):
    """the items that are copied and renamed"""
    return [it for it in ctx.items if it.src is not None and not it.verdict]


def stage_copies(ctx, made):
    """copy every new part and file beside its place under .tmp_STAMP_NAME; made lists each unfinished copy"""
    for it in to_move(ctx):
        it.tmp = it.dst.parent / ('.tmp_%s_%s' % (ctx.stamp, it.dst.name))
        made.append(it.tmp)
        if it.is_dir:
            shutil.copytree(it.src, it.tmp, symlinks=True)
        else:
            it.dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(it.src, it.tmp)
        for src, dst, _rel in it.along:
            tmp = Path(dst).parent / ('.tmp_%s_%s' % (ctx.stamp, Path(dst).name))
            made.append(tmp)
            shutil.copyfile(src, tmp)


def read_back(ctx):
    """every unfinished copy read back: sha256 of files, sha256 over the files of parts"""
    for it in to_move(ctx):
        got = rs_read.part_sha(it.tmp) if it.is_dir else rs_read.file_sha(it.tmp)
        if got != (it.new_sha, it.new_bytes):
            raise SwapError('the copy %s does not read back as %s' % (it.tmp, it.new_sha))


def guard_days(ctx):
    """each day=D still resolves to the folder found at the plan"""
    for day, real in ctx.real.items():
        now = Path(os.path.realpath(Path(ctx.args.lab_days) / ('day=%s' % day)))
        if now != real:
            raise SwapError('day=%s now resolves to %s, not %s' % (day, now, real))


def aside_path(ctx, it):
    """where the old part or file goes: beside the day, or in the old folder"""
    if it.is_dir:
        return it.dst.parent / ('%s.aside_%s' % (it.dst.name, ctx.stamp))
    return Path(ctx.args.old) / it.rel


def move(done, src, dst):
    """one rename, recorded so it can be undone"""
    Path(dst).parent.mkdir(parents=True, exist_ok=True)
    os.rename(src, dst)
    done.append((Path(src), Path(dst)))


def rename_all(ctx, done):
    """old ones aside, unfinished copies into place"""
    guard_days(ctx)
    for it in to_move(ctx):
        if it.dst.exists():
            aside = aside_path(ctx, it)
            move(done, it.dst, aside)
            it.aside = str(aside)
        move(done, it.tmp, it.dst)
        for _src, dst, rel in it.along:
            dst = Path(dst)
            if dst.exists():
                move(done, dst, Path(ctx.args.old) / rel)
            move(done, dst.parent / ('.tmp_%s_%s' % (ctx.stamp, dst.name)), dst)
        it.verdict = 'SWAPPED'


def put_back(done, made):
    """undo every rename in reverse, then remove the unfinished copies this call made"""
    for src, dst in reversed(done):
        os.rename(dst, src)
    done.clear()
    for tmp in made:
        if tmp.is_dir() and not tmp.is_symlink():
            shutil.rmtree(tmp)
        elif tmp.is_file():
            tmp.unlink()


def swap(ctx):
    """stage, read back and rename; on any failure everything is put back and the error raised again"""
    done, made = [], []
    try:
        stage_copies(ctx, made)
        read_back(ctx)
        rename_all(ctx, done)
    except (OSError, SwapError):
        put_back(done, made)
        for it in ctx.items:
            it.aside = ''
        raise
