"""Proof: test_real_example1_hype_17_feb_day_edge asks today_high(HYPE 17 Feb 01:05Z) == 31.237, which no code can give.

1. ASK.md step 1 names 31.237 as the OLD, wrong C11.S06 yesterday-high ("HYPE 16 Feb: 31.237 vs true 31.253").
2. Example 1 gives the close at 01:05Z as 31.245. A running high over (d0, t] holds the price at t, so it is at least about the
   close, and it can never be 31.237, which is below that close.
3. The keeper's own real run (.keeper/real_run.log) shows that check_real_recount passed for every minute. So the tool's
   today_high equals the test's own G.prices recount, and the recount's today_high at 00:01Z is already above 31.237.
Run: python3 proof/today_high_31237_is_old_yday_high.py (from the tool home, or anywhere)
"""

import os
import re
import sys

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T0001 = 1771286460  # 17 Feb 2026 00:01Z minute end
ASKED = 31.237


def ask_lines() -> list[str]:
    """the ASK.md lines that name 31.237 or the 01:05Z close"""
    with open(os.path.join(HOME, "ASK.md")) as fh:
        return [ln.rstrip() for ln in fh if "31.237" in ln]


def first_today_high() -> float | None:
    """today_high of the 00:01Z row in the keeper's real run log (None when the log is gone)"""
    path = os.path.join(HOME, ".keeper", "real_run.log")
    if not os.path.exists(path):
        return None
    pat = re.compile(r"'today_high': ([0-9.]+)")
    with open(path) as fh:
        seen = False
        for ln in fh:
            if f" {T0001}: " in ln:
                seen = True
            m = pat.search(ln)
            if seen and m:
                return float(m.group(1))
    return None


def main() -> int:
    """print the proof; exit 0"""
    print("ASK.md lines holding 31.237:")
    for ln in ask_lines():
        print("  ", ln)
    print("-> step 1 calls 31.237 the old faulty yesterday-high, and Example 1's close at 01:05Z is 31.245 > 31.237.")
    print("   A today high over (d0, t] includes the price at t, so it cannot sit below the close at t.")
    th = first_today_high()
    if th is not None:
        print(f"keeper real run: today_high at 00:01Z (t={T0001}) = {th} > {ASKED}: {th > ASKED}.")
        print("   A running high never falls, so today_high at 01:05Z >= that value. check_real_recount passed for every minute,")
        print("   so the tool equals the test's own G.prices recount, and the literal 31.237 contradicts the test's recount.")
    print("Fix asked: drop the literal assert or compare to rc['th'] at T0105 (the test's own recount).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
