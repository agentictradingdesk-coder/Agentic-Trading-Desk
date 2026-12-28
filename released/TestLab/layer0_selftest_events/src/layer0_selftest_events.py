"""layer0_selftest_events (L3, the entry): stage makes the next edition of a released layer 0 home, whose self-tests wait for events.

Exit 0: STAGED. Exit 2: REFUSED with the reason, before any write. Exit 3: FAILED, a fault while copying; no edition is left.
"""

import argparse
import sys

import lse_stage


class Parser(argparse.ArgumentParser):
    """a wrong argument is a refusal, said in the contract's words"""

    def error(self, message):
        print(f"REFUSED {message}", flush=True)
        sys.exit(2)


def arguments(argv):
    """the command line of the contract"""
    top = Parser(prog="layer0_selftest_events", allow_abbrev=False)
    sub = top.add_subparsers(dest="do", required=True)
    p = sub.add_parser("stage", allow_abbrev=False, help="copy BASE_DIR into EDITION_DIR with the changed self-tests")
    p.add_argument("--base", required=True, help="a released layer 0 home; only read")
    p.add_argument("--edition", required=True, help="a new or empty folder")
    p.add_argument("--wait-limit-s", type=int, default=600, help="the longest wait for an event, whole seconds")
    a = top.parse_args(argv)
    if a.wait_limit_s < 1:
        top.error(f"--wait-limit-s {a.wait_limit_s} is under 1")
    return a


def main(argv=None):
    a = arguments(argv)
    try:
        row = lse_stage.stage(a.base, a.edition, a.wait_limit_s)
    except lse_stage.RefusedError as e:
        print(f"REFUSED {e}", flush=True)
        return 2
    except OSError as e:
        print(f"FAILED {type(e).__name__}: {e}", flush=True)
        return 3
    print("STAGED " + " ".join(f"{k}={v}" for k, v in row.items()), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
