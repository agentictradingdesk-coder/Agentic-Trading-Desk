"""Endpoint and known-answer tests for window_share (run: python3 -m unittest discover -s <folder>)."""
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from window_share import window_share  # noqa: E402

T0 = datetime(2025, 9, 10, 12, 0, 0)
START, END = datetime(2025, 9, 1), datetime(2026, 5, 31, 23, 59, 59)
W = timedelta(days=30)


def one(follow_at, subject="A", t=T0):
    return window_share([(subject, t)], [("A", follow_at)], W, START, END)[(subject, t.strftime("%Y-%m"))]


class Edges(unittest.TestCase):
    def test_follow_up_at_the_event_itself_does_not_count(self):
        self.assertEqual(one(T0), [1, 0, 0])

    def test_follow_up_one_second_after_counts(self):
        self.assertEqual(one(T0 + timedelta(seconds=1)), [1, 1, 0])

    def test_follow_up_at_the_window_end_counts(self):
        self.assertEqual(one(T0 + W), [1, 1, 0])

    def test_follow_up_one_second_after_the_window_does_not_count(self):
        self.assertEqual(one(T0 + W + timedelta(seconds=1)), [1, 0, 0])

    def test_another_subject_does_not_count(self):
        self.assertEqual(one(T0 + timedelta(days=1), subject="B"), [1, 0, 0])

    def test_window_reaching_past_the_data_is_left_out_and_counted(self):
        t = END - timedelta(days=10)
        self.assertEqual(one(t + timedelta(days=1), t=t), [0, 0, 1])

    def test_event_before_the_data_start_is_left_out(self):
        t = START - timedelta(seconds=1)
        self.assertEqual(one(t + timedelta(days=1), t=t), [0, 0, 1])

    def test_month_is_the_month_the_event_happens(self):
        t = datetime(2025, 9, 30, 23, 59, 59)
        res = window_share([("A", t)], [], W, START, END)
        self.assertIn(("A", "2025-09"), res)


class KnownAnswer(unittest.TestCase):
    def test_four_of_ten_followed(self):
        events = [("A", T0 + timedelta(days=i)) for i in range(10)]
        follow = [("A", T0 + timedelta(days=i, hours=1)) for i in range(4)]       # followed: days 0-3 only
        # each later event (days 4-9) must not reach the early follow-ups: they are before it
        n, k, left = window_share(events, follow, timedelta(minutes=30), START, END)[("A", "2025-09")]
        self.assertEqual((n, k, left), (10, 0, 0))     # 1 hour later is outside a 30-minute window
        n, k, left = window_share(events, follow, timedelta(hours=1), START, END)[("A", "2025-09")]
        self.assertEqual((n, k, left), (10, 4, 0))

    def test_command_line_writes_unknown_not_zero_for_a_month_with_no_counted_event(self):
        d = tempfile.mkdtemp()
        ev, fo, out = (os.path.join(d, x) for x in ("e.csv", "f.csv", "o.csv"))
        open(ev, "w").write("subject,time\nA,2026-05-30T10:00:00\n")         # window passes the data end
        open(fo, "w").write("subject,time\n")
        prog = os.path.join(os.path.dirname(os.path.abspath(__file__)), "window_share.py")
        r = subprocess.run([sys.executable, prog, "--events", ev, "--follow", fo, "--window", "30", "--unit", "days",
                            "--data-start", "2025-09-01T00:00:00", "--data-end", "2026-05-31T23:59:59", "--out", out],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(open(out).read().splitlines()[1], "A,2026-05,0,0,,1")


if __name__ == "__main__":
    unittest.main()
