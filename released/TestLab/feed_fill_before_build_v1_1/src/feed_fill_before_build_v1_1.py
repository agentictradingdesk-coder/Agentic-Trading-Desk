"""feed_fill_before_build 1.1: late and union, and fill and check passed on to edition 1.0.

late D --out-root DIR --feed FEED_ROOT [--late-s SECONDS] | union D --out-root DIR --union-root DIR --settings FILE |
fill D or check D with the arguments of edition 1.0, and --fill-tool FILE. Exit 0 done, 2 REFUSED, 3 a proof or a program failed."""
import argparse
import os
import subprocess
import sys

import ffb_store as store
from ffb_late import run_late
from ffb_store import Failed, Refused
from ffb_union import run_union

FILL_TOOL = "--fill-tool"


def a_day(text):
    if len(text) != 8 or not text.isdigit():
        raise argparse.ArgumentTypeError("D must be YYYYMMDD, got %r" % text)
    store.day_start(text)
    return text


def parse(argv):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    late, union = commands.add_parser("late", allow_abbrev=False), commands.add_parser("union", allow_abbrev=False)
    for command in (late, union):
        command.add_argument("day", type=a_day)
        command.add_argument("--out-root", required=True)
    late.add_argument("--feed", required=True)
    late.add_argument("--late-s", type=float, default=1.0)
    union.add_argument("--union-root", required=True)
    union.add_argument("--settings", required=True)
    return parser.parse_args(argv)


def pass_on(argv):
    """fill and check: edition 1.0's own program with every other argument unchanged; gives back its exit code."""
    if argv.count(FILL_TOOL) != 1 or argv[-1] == FILL_TOOL:
        raise Refused("%s needs %s FILE once, the program of the released edition" % (argv[0], FILL_TOOL))
    at = argv.index(FILL_TOOL)
    tool = store.need(argv[at + 1])
    if "current" in os.path.abspath(tool).split(os.sep):
        raise Refused("%s must name a version folder, not current: %s" % (FILL_TOOL, tool))
    print("%s is done by %s, sha16 %s" % (argv[0], tool, store.sha16(tool)), flush=True)
    return subprocess.run([sys.executable, "-B", tool, *argv[:at], *argv[at + 2:]], check=False).returncode


def main(argv):
    try:
        if argv and argv[0] in ("fill", "check"):
            return pass_on(argv)
        a = parse(argv)
        if a.command == "late":
            run_late(a.day, a.out_root, a.feed, a.late_s)
        else:
            run_union(a.day, a.out_root, a.union_root, a.settings)
    except Refused as why:
        print("REFUSED: %s" % why, file=sys.stderr)
        return 2
    except Failed as why:
        print("FAILED: %s" % why, file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
