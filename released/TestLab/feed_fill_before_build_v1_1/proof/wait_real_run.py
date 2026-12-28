"""Waits until the keeper's outside run of test_real_* has ended for the code it was asked for, then prints its result.

Usage: wait_real_run.py [SECONDS, default 560]. Reads only .keeper/real_run_request and .keeper/real_run.json. Exit 1 when time is up."""
import json
import os
import sys
import time

KEEPER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".keeper")


def main():
    end = time.monotonic() + (int(sys.argv[1]) if len(sys.argv) > 1 else 560)
    asked, first = os.path.join(KEEPER, "real_run_request"), None
    while time.monotonic() < end:
        with open(os.path.join(KEEPER, "real_run.json")) as f:
            said = json.load(f)
        first = first or said["at"]
        if said["at"] != first or not os.path.exists(asked):
            print(said)
            return 0
        time.sleep(5)
    print("still open after the wait; last result is of %s" % first)
    return 1


if __name__ == "__main__":
    sys.exit(main())
