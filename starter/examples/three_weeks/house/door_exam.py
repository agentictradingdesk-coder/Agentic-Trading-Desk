"""A proof: the door refuses six wrong orders and lets two through that are fine. Nothing is sent."""
import sys
sys.path.insert(0, "house")
import order

wrong = [("2000-01-01", x) for x in (40.01, 41, 400, 0, -5, float("nan"))]
fine = [("2000-01-01", x) for x in (12, 40)]
got = sum(order.refuse(*x) is not None for x in wrong), sum(order.refuse(*x) is None for x in fine)
print(f"{got[0]} of {len(wrong)} wrong orders refused, {got[1]} of {len(fine)} fine ones let through")
sys.exit(0 if got == (len(wrong), len(fine)) else 1)
