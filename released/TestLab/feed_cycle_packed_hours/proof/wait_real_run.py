"""Wait until no real run is open or asked for (read-only: it looks at the keeper's two marks), then print its result."""

import datetime as dt
import sys
import time
from pathlib import Path

KEEPER = Path(__file__).resolve().parents[1] / ".keeper"
MARKS = (KEEPER / "real_runner.lock", KEEPER / "real_run_request")
LIMIT_S, STEP_S = 570.0, 10.0


def main() -> int:
    """0 when both marks are gone, 1 at the time limit."""
    end = time.monotonic() + LIMIT_S
    while any(m.exists() for m in MARKS):
        if time.monotonic() > end:
            print("still open:", [m.name for m in MARKS if m.exists()])
            return 1
        time.sleep(STEP_S)
    print("no real run open at", dt.datetime.now(dt.UTC).strftime("%H:%M:%SZ"))
    print((KEEPER / "real_run.json").read_text(encoding="utf-8")[:4000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
