"""Proof: tests/test_together_check.py lines 396 and 495 ask n_b_events == every B event, which no code can give
together with tests/test_ruling3.py line 86 (n_b_events == the B events left after pyunicorn's end cut).

Ruling 4 (testlab/rulings/together_check_4.md) makes n_b_events the trigger rate's denominator, l2 - n22, and
reopened six stale lines (199, 210, 222, 249; test_ruling2 34, 51). Lines 396 (test_recount_rate_and_counts_on_
bursty_streams) and 495 (test_real_sol_cut_through_the_real_guard) are the same stale count, left out of that list.
Whenever window + lag > 0 the last B event is always cut (it is at or after last B - lag - window), so the kept count
is below the full count and one number cannot satisfy both lines.
"""
import random


def bursty(rnd, n, bursts, length):
    """The locked file's own helper (tests/test_together_check.py)."""
    s = [0] * n
    for _ in range(bursts):
        start = rnd.randrange(0, n - length)
        for k in range(start, start + length):
            s[k] = 1
    return s


def n_kept(b_times, window, lag):
    """tests/test_ruling3.py's own helper: pyunicorn 1.0.0's trigger denominator l2 - n22."""
    b_times = sorted(b_times)
    if not b_times:
        return 0
    if lag == 0 and window == 0:
        return len(b_times)
    return sum(1 for tb in b_times if tb < b_times[-1] - lag - window)


def main():
    rnd = random.Random(21)
    cols = {c: {"a01": bursty(rnd, 600, 20, 4), "b01": bursty(rnd, 600, 15, 2)} for c in ("AAA", "BBB", "CCC")}
    clash = 0
    for coin, c in cols.items():
        b = [i for i, x in enumerate(c["b01"]) if x]
        for w in (0, 2, 7):
            for g in (0, 4):
                full, kept = len(b), n_kept(b, w, g)
                if full != kept:
                    clash += 1
                print(f"{coin} window {w} lag {g}: line 396 wants {full}, ruling 3 line 86 / ruling 4 want {kept}")
    print(f"{clash} of 18 rows of test_recount ask two different numbers for one n_b_events field.")
    print("Line 495 (real SOL cut, windows 5,15, lags 0,5: window + lag > 0 in all four rows) asks len(b_ev),")
    print("the full count, so it clashes in every row the same way. Fix: replace len(b) / len(b_ev) by the kept")
    print("count, as ruling 4 did for lines 199, 210, 222, 249 and test_ruling2 34, 51.")


if __name__ == "__main__":
    main()
