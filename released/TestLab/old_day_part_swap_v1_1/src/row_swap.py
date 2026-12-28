"""old_day_part_swap_v1_1: put a whole row of rebuilt, ACCEPTED days into the store in one all-or-nothing stop.

L1 settings and L6 entry. Every path is an argument. Exit 0 done, 2 refused (nothing changed), 3 an after check failed.
"""
import argparse
import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import rs_after  # noqa: E402
import rs_move  # noqa: E402
import rs_plan  # noqa: E402


def parse_args(argv):
    """the one command's arguments"""
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('--row', '--verdicts', '--old', '--lab-days', '--work', '--built', '--feed-union', '--year-root',
                 '--stream-windows', '--second-names', '--pack-maker', '--hourly-lock', '--out'):
        p.add_argument(name, required=True)
    p.add_argument('--ready-settings', default=None, help='required: without it the call is refused with a receipt')
    p.add_argument('--busy-lock', action='append', default=[])
    p.add_argument('--min-free-gb', type=float, default=100.0)
    p.add_argument('--dry', action='store_true')
    return p.parse_args(argv)


def print_plan(ctx):
    """the --dry plan on stdout: counts per place and verdict, and the disk rows"""
    counts = {}
    for it in ctx.items:
        counts[(it.place, it.verdict)] = counts.get((it.place, it.verdict), 0) + 1
    for (place, verdict), n in sorted(counts.items()):
        print('%s %s %d' % (place, verdict, n))
    for d in ctx.disks:
        print('disk %s copies %d bytes, free %d, %s' % (d.dst, d.new_bytes, d.old_bytes, d.check))


def plan(ctx):
    """checks and plan; True when nothing refuses"""
    rs_plan.take_locks(ctx)
    try:
        rs_plan.build_plan(ctx)
    except (OSError, ValueError, KeyError, IndexError) as exc:
        ctx.reasons.append('the inputs cannot be read: %s' % exc)
    if not ctx.reasons:
        rs_after.ready_before(ctx)
    if not ctx.reasons:
        rs_plan.hash_plan(ctx)
    return not ctx.reasons


def finish(ctx, dry):
    """dry: PLANNED rows and disk rows; else swap, after checks; the receipt rows and exit code"""
    if dry:
        for it in rs_move.to_move(ctx):
            it.verdict = 'PLANNED'
        rs_after.run_markers(ctx, True)
        rs_after.planned_packs(ctx)
        print_plan(ctx)
        rows = [rs_after.to_row(ctx, it) for it in ctx.items + ctx.disks]
        return rows, 0
    rs_after.second_names(ctx)
    try:
        rs_move.swap(ctx)
    except (OSError, rs_move.SwapError) as exc:
        ctx.reasons.append('the swap failed and every old file was put back: %s' % exc)
        return rs_after.refused_rows(ctx), 2
    rs_after.packs_aside(ctx)
    rs_after.run_markers(ctx, False)
    rs_after.read_newest_pct(ctx)
    rs_after.dry_roll_check(ctx)
    rs_after.ready_after(ctx)
    rows = [rs_after.to_row(ctx, it) for it in ctx.items]
    return rows, rs_after.exit_code(rows)


def main(argv=None):
    """the one command"""
    args = parse_args(argv)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    ctx = rs_plan.Ctx(args, stamp)
    try:
        if plan(ctx):
            rows, rc = finish(ctx, args.dry)
        else:
            rows, rc = rs_after.refused_rows(ctx), 2
    finally:
        rs_plan.release_locks(ctx)
    rs_after.write_receipt(ctx, rows, args.out)
    return rc


if __name__ == '__main__':
    sys.exit(main())
