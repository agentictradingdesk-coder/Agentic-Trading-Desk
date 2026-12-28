"""guard_open_check.py - the one command of guard_compact_log (DAY_GUARD_V9G_V1_3), answers.toml command.

    python -B guard_open_check.py --coin COIN --day YYYY-MM-DD

Imports guard_v9g by name, opens the coin-day through the guard with open_table(coin, day), so this process writes its header line and
one "o" line (or an "x" line when refused) to LOGD/<program>_<YYYYMMDDTHH>.jsonl, then calls flush() (the footer) and prints the file
path it returns as its last line. Exit 0 when the open was allowed, 2 when the guard refused it (raised exactly as V1_2 raises it, its
text on stderr), 2 on bad arguments (usage on stderr, nothing opened, nothing logged). argparse is not on the B4 list, so sys.argv is
read here.
"""
import sys

USAGE = 'usage: guard_open_check.py --coin COIN --day YYYY-MM-DD'


def parse(argv):
    """-> (coin, day) from exactly '--coin COIN --day DAY' in either order, or None"""
    if len(argv) != 4:
        return None
    pairs = dict(zip(argv[0::2], argv[1::2], strict=True))
    if set(pairs) != {'--coin', '--day'} or not all(pairs.values()):
        return None
    return pairs['--coin'], pairs['--day']


def main(argv):
    got = parse(argv)
    if got is None:
        print(USAGE, file=sys.stderr)
        return 2
    import guard_v9g                                         # imported only after the arguments hold: bad arguments log nothing
    coin, day = got
    try:
        guard_v9g.open_table(coin, day)
        rc = 0
    except (guard_v9g.NotAllowedDay, guard_v9g.Superseded) as e:
        print(e, file=sys.stderr)
        rc = 2
    print(guard_v9g.flush())
    return rc


if __name__ == '__main__':  # pragma: no cover: run only as a command, the tests start it as a child process
    sys.exit(main(sys.argv[1:]))
